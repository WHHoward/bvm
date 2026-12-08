#!/usr/bin/env python3
"""Package a CIM batch with the repository evidence builder."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

import yaml
from cim import ROOT, REPO, SOURCE, check, load, sha, write

sys.path.insert(0, str(REPO / "scripts"))
from build_experiment_package import build_package

DRIVE_LIMIT = 100 * 1024 * 1024


def copy_file(src, dst):
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def prepare_stage(stage, batch, config, selected, head, filename):
    run_ids = {entry["id"] for entry in selected}
    source = load(SOURCE)
    (stage / "analysis").mkdir()
    (stage / "fixture").mkdir()
    (stage / "runs").mkdir()
    (stage / "scripts").mkdir()
    for name in ("run.sh", "USER_CASE.env"):
        copy_file(ROOT / name, stage / name)
    copy_file(ROOT / "scripts/cim.py", stage / "scripts/cim.py")
    shutil.copytree(ROOT / "template", stage / "template", copy_function=copy_file)
    copy_file(SOURCE, stage / "SOURCE_MANIFEST.json")
    copy_file(batch / "PREFLIGHT.md", stage / "PREFLIGHT.md")
    shutil.copytree(batch / "configs", stage / "configs", copy_function=copy_file)
    copy_file(batch.parent / "FUNCTIONAL_MATRIX.csv", stage / "FUNCTIONAL_MATRIX.csv")
    for name, dest in (("solver", "josim-cli"), ("plotter", "josim-plot2.py"),
                       ("reference_plot_qa", "reference_plot_qa.py")):
        path = REPO / source[name]["path"]
        check(sha(path) == source[name]["sha256"], f"invalid tool snapshot {path}")
        copy_file(path, stage / "fixture" / dest)
    for run_id in sorted(run_ids):
        shutil.copytree(ROOT / "runs" / run_id, stage / "runs" / run_id,
                        copy_function=copy_file, ignore=shutil.ignore_patterns(".attempt.lock"))
    for path in sorted((batch / "analysis").glob("*.json")):
        doc = load(path)
        if "runs" in doc:
            doc["runs"] = {key: entry for key, entry in doc["runs"].items() if key in run_ids}
        if "standalone_entries" in doc:
            doc["standalone_entries"] = [entry for entry in doc["standalone_entries"] if entry["run_id"] in run_ids]
        if path.name == "execution_summary.json":
            doc["whole_batch_physics_solve_count"] = doc["physics_solve_count"]
            doc["physics_solve_count"] = len(run_ids)
        write(stage / "analysis" / path.name, doc)
    (stage / "experiment.yaml").write_text(yaml.safe_dump({**config, "run_matrix": selected}, sort_keys=False))
    if (batch / "RESULT_BRIEF.md").is_file():
        lines = (batch / "RESULT_BRIEF.md").read_text().splitlines(keepends=True)
        (stage / "RESULT_BRIEF.md").write_text("".join(
            line.replace("../../../../runs/", "runs/") for line in lines
            if "](" not in line or "runs/" not in line or any(f"runs/{run_id}/" in line for run_id in run_ids)))
    examples = sorted(run_ids)
    (stage / "README.md").write_text(
        "# CIM evidence and replay\n\n"
        f"The archive contains {len(examples)} registered runs from commit `{head}`.\n\n"
        + "".join(f"- [{run_id}](runs/{run_id}/)\n" for run_id in examples)
        + "\nLinux x86-64. Use Python 3.11+ with NumPy, pandas and Plotly. "
          "Set executable permissions on fixture/josim-cli.\n\n"
        + "```bash\n"
        + f"bash run.sh --check {examples[0]}\n"
        + f"bash run.sh --prepare --config runs/{examples[0]}/config.snapshot.env --attempt A02\n"
        + f"bash run.sh --execute {examples[0].rsplit('_', 1)[0]}_A02\n"
        + "```\n")
    (stage / "EVIDENCE_MANIFEST.md").write_text(
        f"# CIM evidence manifest\n\nEvidence commit `{head}`. Archive `handoff/{filename}`.\n\n"
        + "".join(f"- `{run_id}`\n" for run_id in examples))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch", type=Path)
    parser.add_argument("--part", type=int)
    parser.add_argument("--run-id", action="append")
    args = parser.parse_args()
    batch = args.batch.resolve()
    check(batch.is_relative_to(ROOT / "experiments"), "batch must be under experiments/")
    config = yaml.safe_load((batch / "experiment.yaml").read_text())
    registered = {entry["id"]: entry for entry in config["run_matrix"]}
    ids = args.run_id or list(registered)
    check(len(ids) == len(set(ids)) and set(ids).issubset(registered), "unknown or duplicate run IDs")
    check(bool(args.run_id) == (args.part is not None), "use --part with --run-id for a split")
    check(args.part is None or args.part > 0, "part numbers start at 1")
    part = f"_part{args.part:02d}" if args.part else ""
    filename = f"{config['id']}{part}_raw_handoff.zip"
    location = batch / "handoff"
    target = location / filename
    sidecar = location / (f"part{args.part:02d}_PACKAGE_QA.json" if args.part else "PACKAGE_QA.json")
    check(not target.exists() and not sidecar.exists(), "archive or QA already registered")
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip()
    with tempfile.TemporaryDirectory(prefix="cim-batch-") as work:
        stage = Path(work)
        prepare_stage(stage, batch, config, [registered[run_id] for run_id in ids], head, filename)
        # The package builder uses the staged paths. Run metadata binds the original solve commits.
        qa = build_package(stage, package_path=f"handoff/{filename}", physics_solve_count=len(ids), include_plots=True)
        archive = stage / "handoff" / filename
        check(archive.stat().st_size < DRIVE_LIMIT, "archive is at least 100 MiB; select smaller parts")
        members = {}
        with zipfile.ZipFile(archive) as bundle:
            names = bundle.namelist()
            check(len(names) == len(set(names)) == qa["package_file_count"], "unexpected archive members")
            for run_id in ids:
                prefix = f"runs/{run_id}/"
                required = ("deck.cir", "raw.csv", "res.html", "run.log", "stimulus.inc", "manifest.json",
                            "config.snapshot.env", "probe_manifest.csv", "preflight.json", "run.sh")
                check(all(prefix + file in names for file in required), "missing archive inputs")
                check(sum(n.startswith(prefix + "sources_frozen/") for n in names) == 5, "missing frozen sources")
            for name in names:
                with bundle.open(name) as stream:
                    digest = hashlib.file_digest(stream, "sha256").hexdigest()
                check(digest == sha(stage / name), f"archived checksum mismatch: {name}")
                members[name] = digest
            for run_id in ids:
                subprocess.run(["bash", str(stage / "run.sh"), "--check", run_id], cwd=stage, check=True)
        location.mkdir(exist_ok=True)
        with archive.open("rb") as source_stream, target.open("xb") as target_stream:
            shutil.copyfileobj(source_stream, target_stream)
        check(sha(target) == qa["package_sha256"], "final ZIP hash mismatch")
        qa.update(evidence_commit=head, package_absolute_path=str(target),
                  package_repository_relative_path=str(target.relative_to(REPO)),
                  storage_policy="GOOGLE_DRIVE_BATCH_ARCHIVE",
                  reopened_zip_crc_pass=True, archived_member_sha256=members,
                  replay_input_static_preflight=ids, qa_path=str(sidecar.relative_to(batch)))
        write(sidecar, qa)
        for name in ("EVIDENCE_MANIFEST.md", "RAW_ANALYSIS_HANDOFF_MANIFEST.json"):
            dest = location / (f"part{args.part:02d}_{name}" if args.part else name)
            check(not dest.exists(), f"refusing to replace {dest}")
            if name.endswith(".json"):
                index = load(stage / name)
                index.update(head=head, repository=str(REPO))
                write(dest, index)
            else:
                copy_file(stage / name, dest)
        print(f"{target.name} {qa['package_bytes']} {qa['package_sha256']}")


if __name__ == "__main__":
    main()
