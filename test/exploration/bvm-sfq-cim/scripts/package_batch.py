#!/usr/bin/env python3
"""Create a commit-bound CIM RAW_ANALYSIS_ONLY Drive archive."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import zipfile

import yaml
from cim import (ROOT, REPO, RUN_ID, SOURCE, V9_BVM, V9_TEMPLATE, check, check_frozen,
                 load, read_config, se_network_source_path, sha, write)


PROFILE = "RAW_ANALYSIS_ONLY"
DRIVE_LIMIT = 100 * 1024 * 1024
TOTAL_MANIFEST = "RAW_ANALYSIS_HANDOFF_MANIFEST.json"
RUN_MEMBERS = ("raw.csv", "probe_manifest.csv", "manifest.json")
REPOSITORY_URL = "https://github.com/WHHoward/bvm"


def relative(path):
    return path.relative_to(REPO).as_posix()


def verify_commit(head, paths):
    names = sorted(map(relative, paths))
    indexed = subprocess.check_output(
        ["git", "ls-tree", "-rz", "--name-only", head, "--", *names], cwd=REPO, text=True)
    check(set(names).issubset(indexed.split("\0")), "commit is missing required reproducibility files")
    result = subprocess.run(["git", "diff", "--quiet", head, "--", *names], cwd=REPO, check=False)
    check(result.returncode == 0, "reproducibility files differ from the evidence commit")


def run_record(batch, entry):
    run_id = entry["id"]
    check(RUN_ID.fullmatch(run_id), "invalid run ID")
    run = ROOT / "runs" / run_id
    cfg, signals, frozen = check_frozen(run)
    config_file = (batch / entry["config"]).resolve()
    check(config_file.is_relative_to(batch) and cfg == read_config(config_file),
          f"{run_id} config differs from registration")
    metadata = load(run / "metadata.json")
    manifest = load(run / "manifest.json")
    four = cfg.get("LAYOUT") == "C2_SHARED_WRITE_4X4"
    info = manifest["raw"]
    check(metadata["condition"] == run_id and metadata["artifact_status"] == "VALID"
          and metadata["command"]["exit_code"] == 0 and not metadata["model_warning"]
          and manifest["mechanical_qa"] == "PASS" and manifest["raw_hash_unchanged"]
          and manifest["visualization"]["status"] == ("OMITTED_BY_REQUEST" if four else "PASS")
          and metadata["solver"]["sha256"] == load(SOURCE)["solver"]["sha256"]
          and manifest["frozen_sha256"] == frozen, f"{run_id} execution or QA provenance mismatch")
    raw = run / "raw.csv"
    digest = sha(raw)
    check(digest == info["sha256"] == metadata["hashes"]["raw_sha256"]
          and (four or digest == manifest["visualization"]["input_raw_sha256"]) and raw.stat().st_size == info["bytes"]
          and info["columns"] == ["time", *signals], f"{run_id} raw evidence mismatch")
    check(metadata["hashes"]["deck_sha256"] == frozen["deck.cir"]
          and metadata["hashes"]["log_sha256"] == sha(run / "run.log"),
          f"{run_id} deck or log provenance mismatch")
    with (run / "probe_manifest.csv").open(newline="") as stream:
        mapping = list(csv.DictReader(stream))
    check([probe["signal"] for probe in mapping] == signals and
          all(probe["unit"] == {"I": "A", "V": "V", "P": "rad"}[probe["signal"][0]] for probe in mapping),
          f"{run_id} probe order or units mismatch")
    files = {f"runs/{run_id}/{name}": run / name for name in RUN_MEMBERS}
    raw_key, probe_key, manifest_key = files
    hashes = {raw_key: digest, probe_key: frozen["probe_manifest.csv"],
              manifest_key: sha(run / "manifest.json")}
    sampling_keys = ("rows", "start_s", "end_s", "nominal_dt_s", "stored_dt_min_s", "stored_dt_max_s",
                     "irregular_intervals_s")
    record = {
        "repository_path": relative(run),
        "configuration": cfg,
        "raw": {"member_path": raw_key, "bytes": info["bytes"], "sha256": digest,
                "time_column": "time", "time_unit": "s", "sampling": {k: info[k] for k in sampling_keys}},
        "probe_manifest": {"member_path": probe_key, "sha256": hashes[probe_key], "signals": mapping},
        "run_manifest": {"member_path": manifest_key, "sha256": hashes[manifest_key]},
    }
    if "read_windows.json" in frozen:
        windows = load(run / "read_windows.json")
        check(manifest.get("read_windows") == windows, f"{run_id} round windows mismatch")
        record["read_windows"] = windows
    if "event_schedule.json" in frozen:
        events = load(run / "event_schedule.json")
        check(manifest.get("event_schedule") == events, f"{run_id} event schedule mismatch")
        record["event_schedule"] = events
    tracked = {config_file, *(run / name for name in frozen),
               *(run / name for name in ("metadata.json", "manifest.json", "preflight.json", "run.log"))}
    if "READ_JUNCTION_VARIANT" in cfg:
        variant = cfg["READ_JUNCTION_VARIANT"]
        candidate = batch / "sources" / f"{variant}.cir"
        if not candidate.is_file():
            candidate = batch.parent / "sources" / f"{variant}.cir"
        candidate_digest = frozen["sources_frozen/01_bvm_cell_0923.cir"]
        check(entry.get("source_version") == variant and candidate.is_file()
              and entry.get("source_file") in (candidate.relative_to(ROOT).as_posix(),
                                               candidate.relative_to(REPO).as_posix())
              and sha(candidate) == candidate_digest == entry.get("source_sha256"),
              f"{run_id} candidate source provenance mismatch")
        record["candidate_source"] = {"repository_path": relative(candidate), "sha256": candidate_digest}
        tracked.add(candidate)
    if "SE_NETWORK_VARIANT" in cfg:
        variant = cfg["SE_NETWORK_VARIANT"]
        candidate = se_network_source_path(variant)
        candidate_digest = frozen["sources_frozen/01_bvm_cell_0923.cir"]
        check(entry.get("source_version") == variant and candidate.is_file()
              and entry.get("source_file") in (candidate.relative_to(ROOT).as_posix(),
                                               candidate.relative_to(REPO).as_posix())
              and sha(candidate) == candidate_digest == entry.get("source_sha256"),
              f"{run_id} SE network candidate provenance mismatch")
        record["candidate_source"] = {"repository_path": relative(candidate), "sha256": candidate_digest}
        tracked.add(candidate)
    if cfg.get("BVM_VARIANT") == "5JJ":
        tracked.update((V9_BVM, V9_TEMPLATE / "source_manifest.json"))
    if four or cfg.get("LAYOUT") == "C2_SHARED_WRITE_2X4":
        baseline = ROOT / "BVM_STAGE_BASELINE.yaml"
        identity = yaml.safe_load(baseline.read_text())["frozen_sources"]
        for source in identity.values():
            path = REPO / source["path"]
            check(sha(path) == frozen["sources_frozen/" + path.name] == source["sha256"], "baseline source drift")
            tracked.add(path)
        stats = run / manifest["window_statistics"]["file"]
        check(sha(stats) == manifest["window_statistics"]["sha256"], "window statistics drift")
        tracked.update((baseline, stats, ROOT / "scripts/shared_write.py"))
        record["frozen_sources"] = identity
    if four:
        check(manifest["window_statistics"]["raw_sha256"] == digest, "metric source mismatch")
        tracked.add(ROOT / "scripts/shared_write_metrics.py")
        for name in ("deck.cir", "stimulus.inc", "config.snapshot.env", "event_schedule.json",
                     "preflight.json", "metadata.json", "run.log", "window_stats.csv",
                     *(n for n in frozen if n.startswith("sources_frozen/"))):
            key = f"runs/{run_id}/{name}"
            files[key] = run / name
            hashes[key] = sha(files[key])
        record["member_sha256"] = hashes.copy()
    return record, files, hashes, tracked


def package(batch, experiment_id, registered, ids, part):
    where = batch / "handoff"
    suffix = f"_part{part:02d}" if part else ""
    filename = f"{experiment_id}{suffix}_raw_analysis.zip"
    target = where / filename
    prefix = f"part{part:02d}_" if part else ""
    qa_path = where / f"{prefix}PACKAGE_QA.json"
    manifest_path = where / f"{prefix}{TOTAL_MANIFEST}"
    check(not any(path.exists() for path in (target, qa_path, manifest_path, where / "archive_receipt.json")),
          "archive already built or published")
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip()

    files, hashes, runs = {}, {}, {}
    qa_files = ("raw_qa.json", "deck_diff_qa.json", "provenance.json", "execution_summary.json",
                "visualization_manifest.json", "visualization_qa.json", "transformation_registry.json")
    tracked = {batch / "experiment.yaml", batch / "PREFLIGHT.md", batch / "RESULT_BRIEF.md",
               ROOT / "run.sh", ROOT / "scripts/cim.py", SOURCE,
               *(ROOT / name for name in load(SOURCE)["template_files"]),
               *(batch / "analysis" / name for name in qa_files)}
    four = all(read_config(batch / registered[k]["config"]).get("LAYOUT") == "C2_SHARED_WRITE_4X4" for k in ids)
    if four:
        check(len(ids) == 1, "one shared-write 4x4 run per ZIP")
        tracked.update((batch / "EVENT_INDEX.csv", batch / "check_inputs.py", ROOT / "scripts/package_batch.py"))
    for name in ("raw_qa.json", "deck_diff_qa.json", "visualization_qa.json", "execution_summary.json"):
        check(load(batch / "analysis" / name)["status"] == ("OMITTED_BY_REQUEST" if four and name=="visualization_qa.json" else "PASS"), f"{name} status mismatch")
    for run_id in ids:
        record, members, digests, required = run_record(batch, registered[run_id])
        runs[run_id] = record
        files.update(members)
        hashes.update(digests)
        tracked.update(required)
    verify_commit(head, tracked)

    manifest = {"schema": "cim-raw-analysis-handoff-v1", "archive_profile": PROFILE,
                "experiment_id": experiment_id, "repository_url": REPOSITORY_URL, "github_commit": head,
                "experiment_repository_path": relative(batch), "archive_name": filename,
                "runs": runs}
    manifest_data = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode()
    hashes[TOTAL_MANIFEST] = hashlib.sha256(manifest_data).hexdigest()
    where.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=where, prefix=".raw-analysis-") as temp:
        archive = Path(temp) / filename
        with zipfile.ZipFile(archive, "x", zipfile.ZIP_DEFLATED, compresslevel=6) as bundle:
            bundle.writestr(TOTAL_MANIFEST, manifest_data)
            for member, path in files.items():
                bundle.write(path, member)
        check(archive.stat().st_size < DRIVE_LIMIT, "archive is at least 100 MiB; select smaller parts")
        with zipfile.ZipFile(archive) as bundle:
            names = bundle.namelist()
            check(len(names) == len(set(names)) == len(hashes)
                  and set(names) == hashes.keys(), "ZIP does not match the exact RAW_ANALYSIS_ONLY member set")
            check(bundle.testzip() is None, "ZIP CRC check failed")
            for name in names:
                with bundle.open(name) as stream:
                    check(hashlib.file_digest(stream, "sha256").hexdigest() == hashes[name],
                          f"archived checksum mismatch: {name}")
        check(all(sha(path) == hashes[member] for member, path in files.items()),
              "source member hash changed during packaging")
        archive_hash = sha(archive)
        os.link(archive, target)
        check(sha(target) == archive_hash, "final ZIP hash mismatch")
        qa = {
            "schema": "cim-raw-analysis-package-qa-v1", "status": "PASS", "archive_profile": PROFILE,
            "github_commit": head, "package_path": target.relative_to(batch).as_posix(),
            "package_repository_relative_path": relative(target), "package_sha256": archive_hash,
            "package_bytes": target.stat().st_size, "package_file_count": len(hashes),
            "authorized_runs": ids, "raw_source_hashes_unchanged": True, "reopened_zip_crc_pass": True,
            "archived_member_sha256": hashes,
            "archived_raw_sha256": {run_id: record["raw"]["sha256"] for run_id, record in runs.items()},
            "reproducibility_files_verified_in_commit": True,
        }
        with manifest_path.open("xb") as stream:
            stream.write(manifest_data)
        write(qa_path, qa)
    print(f"{target.name} {qa['package_bytes']} {qa['package_sha256']} ({len(hashes)} members)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch", type=Path)
    parser.add_argument("--part", type=int)
    parser.add_argument("--run-id", action="append")
    args = parser.parse_args()
    batch = args.batch.resolve()
    check(batch.is_relative_to(ROOT / "experiments"), "batch must be under experiments/")
    cfg = yaml.safe_load((batch / "experiment.yaml").read_text())
    check(cfg.get("archive_profile", PROFILE) == PROFILE, "unsupported archive profile")
    check(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", cfg["id"]), "invalid experiment ID")
    registered = {entry["id"]: entry for entry in cfg["run_matrix"]}
    check(len(registered) == len(cfg["run_matrix"]), "duplicate run IDs in experiment definition")
    ids = args.run_id or list(registered)
    check(ids and len(ids) == len(set(ids)) and set(ids).issubset(registered), "unknown or duplicate run IDs")
    check(bool(args.run_id) == (args.part is not None), "use --part with --run-id for a split")
    check(args.part is None or args.part > 0, "part numbers start at 1")
    package(batch, cfg["id"], registered, ids, args.part)


if __name__ == "__main__":
    main()
