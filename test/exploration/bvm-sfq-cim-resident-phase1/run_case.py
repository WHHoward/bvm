#!/usr/bin/env python3
"""Run one sealed deck and prepare its mechanical evidence."""
import argparse
import base64
import csv
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
ZONE = ZoneInfo("Asia/Shanghai")
INPUTS = ("deck.cir", "stimulus.inc", "config.snapshot.json",
          "probe_manifest.csv", "plot_signals.txt", "run.sh", "sources_frozen")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load(path):
    return json.loads(path.read_text())


def write(path, data):
    with path.open("x") as stream:
        json.dump(data, stream, indent=2)
        stream.write("\n")


def machine_check(run, registered):
    config = load(run / "config.snapshot.json")
    files = load(ROOT / "analysis/preflight.json")["runs"][registered]["inputs"]
    require(all(sha(run / name) == digest for name, digest in files.items()), "frozen input mismatch")
    authority = load(ROOT / "SOURCE_MANIFEST.json")
    paths = [run / item["snapshot"] for item in authority["executed_sources"]
             if item["snapshot"] in files]
    require(all(sha(ROOT / key) == val for key, val in authority["fixture"].items()), "fixture hash mismatch")
    require(all(sha(run / item["snapshot"]) == item["sha256"]
                for item in authority["executed_sources"] if item["snapshot"] in files), "source mismatch")
    with (run / "probe_manifest.csv").open() as stream:
        probes = list(csv.DictReader(stream))
    signals = [p["signal"] for p in probes]
    deck = (run / "deck.cir").read_text().splitlines()
    require([line.split()[1] for line in deck if line.startswith(".include ")] ==
            [str(p.relative_to(run)) for p in paths] + ["stimulus.inc"], "include closure mismatch")
    require([line for line in deck if line.startswith(".tran ")] ==
            [f'.tran {config["timestep_ps"]}p {config["stop_ps"]}p'], "transient settings mismatch")
    require([line.split()[1] for line in deck if line.startswith(".print ")] == signals
            and len(set(signals)) == len(signals), "probe declaration mismatch")
    cells = range(len(config["weights_left_to_right"]))
    column = len(cells) == 4
    terminal = "OUT" if column else "MERGE_0"
    expected = [f"R_TERM {terminal} 0 {config['terminal_ohm']}"]
    sources = {}
    for i in cells:
        expected.extend([f"XBVM_{i} WL_{i} BL_{i} SE_{i} SL_{i} BVM",
                         f"XBQ_{i} SL_{i} MERGE_{i} BQ"])
        if column:
            dest = "OUT" if i == 3 else f"MERGE_{i+1}"
            expected.extend([f"XSJTL_{i} MERGE_{i} LINK_{i} sJTL",
                             f"XCB_{i} LINK_{i} {dest} CB"])
        write_pulse = [(50, config["write"]["WL_BL_uA"][i])]
        read_pulses = [(slot["start_ps"], 100) for slot in config["read_slots"] if slot["selection"][i] == "1"]
        for pin, pulses in (("WL", write_pulse + read_pulses), ("BL", write_pulse), ("SE", read_pulses)):
            times = [(0, 0)]
            for start, current in pulses:
                times.extend([(start, 0), (start + 1, current), (start + 10, current), (start + 11, 0)])
            times.append((config["stop_ps"], 0))
            sources[f"{pin}_{i}"] = times
    model = {}
    for path in paths:
        name = None
        for line in path.read_text().splitlines():
            fields = line.split()
            if not fields or fields[0].startswith("*"):
                continue
            if fields[0].lower() == ".subckt":
                name = fields[1]
                model[name] = (fields[2:], {})
            elif fields[0].lower() == ".ends":
                name = None
            elif name and not fields[0].startswith("."):
                model[name][1][fields[0].upper()] = fields[1:3]
    require(sorted(line for line in deck if line[:1] in {"X", "R"}) == sorted(expected), "topology mismatch")
    instances = {}
    for line in expected[1:]:
        name, *nets, model_name = line.split()
        ports, devices = model[model_name]
        instances[name] = (dict(zip(ports, nets, strict=True)), devices)
    nodes = {node for ports, _ in instances.values() for node in ports.values()} | {"0"}
    for probe in probes:
        kind, subject = re.fullmatch(r"([IVP])\(([^()]*)\)", probe["signal"]).groups()
        if "|" in subject:
            element, inst = subject.split("|")
            ports, devices = instances[inst]
            ends = [ports.get(node, node if node == "0" else f"{node}|{inst}") for node in devices[element.upper()]]
            require(kind == "I" or element.startswith("B"), "non-junction phase or voltage probe")
        elif kind == "I":
            require(subject == "R_TERM", "unknown top-level current probe")
            ends = [terminal, "0"]
        else:
            require(kind == "V" and subject in nodes, "unknown node probe")
            ends = [subject, "0"]
        require(ends == [probe["positive_from"], probe["negative_to"]]
                and probe["unit"] == {"I": "A", "V": "V", "P": "rad"}[kind], "probe endpoints/unit mismatch")
    actual = {}
    for line in (run / "stimulus.inc").read_text().splitlines():
        name, net, values = re.fullmatch(r"I_(\w+) 0 (\w+) PWL\(([^)]+)\)", line).groups()
        require(name == net and name not in actual, "stimulus wiring mismatch")
        pairs = list(zip(*[iter(values.split())] * 2, strict=True))
        actual[name] = [(int(t.removesuffix("p")), int(i.removesuffix("u"))) for t, i in pairs]
    require(actual == sources, "stimulus schedule/amplitude mismatch")
    focus = (run / "plot_signals.txt").read_text().splitlines()
    require(len(focus) == len(set(focus)) and all(s in signals for s in focus), "focus signal mismatch")
    return config, files, signals, focus


def inspect_raw(run, signals, config):
    previous = None
    minimum = math.inf
    maximum = 0
    dt = float(config["timestep_ps"]) * 1e-12
    tolerance = 2e-15
    gaps = []
    with (run / "raw.csv").open(newline="") as stream:
        reader = csv.reader(stream)
        header = [token.strip() for token in next(reader)]
        require(header[0].lower() in {"time", "time (s)", "time(s)"} and header[1:] == signals, "raw header mismatch")
        for count, row in enumerate(reader, 1):
            samples = list(map(float, row))
            require(len(samples) == len(header) and all(map(math.isfinite, samples)), f"invalid row {count}")
            t = samples[0]
            if previous is None:
                start = t
            else:
                step = t - previous
                require(step > 0, f"non-monotonic timestamp at row {count}")
                minimum = min(step, minimum)
                maximum = max(step, maximum)
                if abs(step - dt) > tolerance:
                    require(not gaps and abs(previous - 14.7e-12) <= tolerance
                            and abs(t - 14.9e-12) <= tolerance, f"unexpected stored-grid gap at row {count}")
                    gaps.append({"previous_s": previous, "next_s": t})
            previous = t
    require(previous is not None, "missing raw samples")
    stop = config["stop_ps"] * 1e-12
    require(abs(start) <= tolerance and abs(previous - (stop - dt)) <= tolerance
            and count + len(gaps) == round(stop / dt), "stored endpoints/count outside registration")
    return {"rows": count, "columns": header, "start_s": start, "end_s": previous,
            "dt_min_s": minimum, "dt_max_s": maximum,
            "irregular_intervals": gaps,
            "nominal_dt_s": dt, "grid_absolute_tolerance_s": tolerance}


def html_sample(values, index):
    if isinstance(values, list):
        return len(values), values[index]
    fmt = {"f8": "d", "f4": "f"}[values["dtype"]]
    data = base64.b64decode(values["bdata"])
    size = struct.calcsize(fmt)
    return len(data) // size, struct.unpack_from("<" + fmt, data, index * size)[0]


def plot_and_check(run, config, selected, raw_digest, data):
    require(not (run / "res.html").exists(), "res.html already exists")
    title = f"{run.name} | raw.csv | SHA-256 {raw_digest} | currents in A"
    command = [sys.executable, str(ROOT / "fixture/josim-plot2.py"), "raw.csv", "-t", "stacked",
               "-c", "dark", "-j", "2pi", "-w", title, "-s", *selected, "-x", "res.html"]
    subprocess.run(command, cwd=run, check=True)
    html = (run / "res.html").read_text()
    require(not re.search(r"<script\b[^>]*\bsrc\s*=", html, re.I), "external script in HTML")
    start = html.rfind("Plotly.newPlot(")
    require(start >= 0, "missing Plotly dataset")
    args = html[start + len("Plotly.newPlot("):].lstrip()
    decoder = json.JSONDecoder()
    _, end = decoder.raw_decode(args)
    args = args[end:].lstrip().removeprefix(",").lstrip()
    traces, end = decoder.raw_decode(args)
    layout = decoder.raw_decode(args[end:].lstrip().removeprefix(",").lstrip())[0]
    require([trace["name"] for trace in traces] == selected, "unexpected HTML traces")
    require(raw_digest in json.dumps(layout.get("title")) and "Time (seconds)" in json.dumps(layout), "HTML title or provenance missing")
    require(not any(axis.get("title", {}).get("text") == "Unknown" for name, axis in layout.items()
                    if name.startswith("yaxis")), "unknown y-axis unit")
    idx = int((config["read_slots"][0]["start_ps"] + 5) / float(config["timestep_ps"]))
    with (run / "raw.csv").open() as stream:
        reader = csv.reader(stream)
        header = next(reader)
        for _ in range(idx + 1):
            row = next(reader)
    for trace in traces:
        for axis, pos in (("x", 0), ("y", header.index(trace["name"]))):
            size, value = html_sample(trace[axis], idx)
            require(size == data["rows"] and math.isclose(value, float(row[pos]), rel_tol=1e-12, abs_tol=1e-18),
                    f"HTML sample mismatch for {trace['name']}")
    require(sha(run / "raw.csv") == raw_digest, "raw changed during QA/plot")
    return {"status": "PASS", "layout": "stacked", "theme": "dark", "plot_signals": selected,
            "spot_check_zero_based_row": idx, "html_sha256": sha(run / "res.html"),
            "input_raw_sha256": raw_digest,
            "renderer_sha256": sha(ROOT / "fixture/josim-plot2.py"), "subprocess_argv": command}


def git_before_run(new_attempt):
    # An extracted ZIP runs independently of a checkout.
    source_repo = ROOT.parents[2]
    if not (source_repo / ".git").exists():
        return None
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=source_repo, text=True).strip()
    dirty = subprocess.check_output(["git", "status", "--porcelain"], cwd=source_repo, text=True)
    if not new_attempt:
        require(not dirty.strip(), "worktree must be clean before a registered solve")
    return head


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--new-attempt", metavar="A02")
    args = parser.parse_args()
    run = args.run.resolve()
    require(run.parent == ROOT / "runs", "run must be beneath this series")
    registered = run.name
    config, hashes, signals, selected = machine_check(run, registered)
    if args.check:
        print(f"{registered} static preflight PASS")
        return
    head = git_before_run(args.new_attempt)
    if args.new_attempt:
        require(re.fullmatch(r"A(?:0[2-9]|[1-9][0-9]+)", args.new_attempt), "choose a new attempt A02 or higher")
        target = run.with_name(f"{config['case']}_{args.new_attempt}")
        target.mkdir(exist_ok=False)
        for name in INPUTS:
            if (run / name).is_dir():
                shutil.copytree(run / name, target / name)
            else:
                shutil.copy2(run / name, target / name)
        run = target
        machine_check(run, registered)
    with (run / ".attempt.lock").open("x"):
        pass
    require(not any((run / name).exists() for name in ("raw.csv", "run.log", "metadata.json", "res.html")),
            "attempt contains output")
    repo_solver = ROOT.parents[2] / "build/josim-cli"
    solver = repo_solver if repo_solver.is_file() else ROOT / "fixture/josim-cli"
    solver_hash = sha(solver)
    require(solver_hash == load(ROOT / "SOURCE_MANIFEST.json")["fixture"]["fixture/josim-cli"], "solver binary mismatch")
    version = subprocess.check_output([str(solver), "--version"], text=True).strip().splitlines()[-1]
    command = [str(solver), "-m", "-o", "raw.csv", "deck.cir"]
    start = datetime.now(ZONE)
    result = subprocess.run(command, cwd=run, capture_output=True, check=False)
    end = datetime.now(ZONE)
    with (run / "run.log").open("xb") as log:
        log.write((f"command={command!r}\nstarted={start.isoformat()}\nfinished={end.isoformat()}\n"
                   f"exit_code={result.returncode}\n[stdout]\n").encode())
        log.write(result.stdout + b"\n[stderr]\n" + result.stderr)
    raw = run / "raw.csv"
    raw_digest = sha(raw) if raw.is_file() else None
    warnings = [line for line in result.stderr.decode(errors="replace").splitlines() if line.strip()]
    stdout_warnings = re.findall(r"(?im)^\s*(?:W:|Warning|Error|E:).*$", result.stdout.decode(errors="replace"))
    meta = {"schema": "cim-phase1-run-v1", "condition": config["case"], "run_id": run.name,
            "input_registration": registered, "git_commit_before_run": head, "state": "SOLVER_EXECUTED",
            "source_class": "frozen_source_snapshot", "created_at": start.isoformat(),
            "duration_seconds": (end - start).total_seconds(),
            "solver": {"path": str(solver), "version": version, "sha256": solver_hash},
            "command": {"argv": command, "exit_code": result.returncode},
            "paths": {"deck": "deck.cir", "raw": "raw.csv", "log": "run.log"},
            "hashes": {"deck_sha256": hashes["deck.cir"], "raw_sha256": raw_digest,
                       "log_sha256": sha(run / "run.log")},
            "numerics": {key: config[key] for key in ("timestep_ps", "stop_ps", "save_start_ps")},
            "model_warning": warnings + stdout_warnings, "artifact_status": "ARTIFACT_INVALID"}
    try:
        require(result.returncode == 0 and not meta["model_warning"], "JoSIM exit/warning check failed")
        raw_info = inspect_raw(run, signals, config)
        viz = plot_and_check(run, config, selected, raw_digest, raw_info)
        meta["artifact_status"] = "VALID"
        write(run / "manifest.json", {
            "metadata_file": "metadata.json", "frozen_sha256": hashes, "mechanical_qa": "PASS",
            "raw": {**raw_info, "bytes": raw.stat().st_size, "sha256": raw_digest},
            "visualization": viz, "raw_hash_unchanged": True, "scientific_interpretation_performed": False,
        })
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        meta["qa_error"] = str(exc)
        raise
    finally:
        write(run / "metadata.json", meta)
    print(f"{run.name} JoSIM exit 0, mechanical and visualization QA PASS")


if __name__ == "__main__":
    main()
