"""Seal four raw run packages and one raw-free offline review package."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zipfile

STAGE=Path(__file__).resolve().parent
ROOT=STAGE.parents[2]
sys.path.insert(0,str(ROOT/"scripts"))
from cim import check, check_frozen, load, sha, write
from local_array import CASES
from package_batch import relative, verify_commit, TOTAL_MANIFEST


def build(dry):
    head=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
    files_by_package={}
    review={"index.html":STAGE/"review_index.html","README.md":STAGE/"REVIEW.md"}
    commits={STAGE/"experiment.yaml",STAGE/"SOURCE_MANIFEST.json",STAGE/"EVENT_INDEX.csv",STAGE/"REVIEW.md",STAGE/"review_index.html",
             STAGE/"analysis/output_qa.json",STAGE/"analysis/browser_qa.json",STAGE/"README.md",
             *[ROOT/"scripts"/f for f in ("local_array.py","local_measure.py","local_review.py","cim.py","shared_write.py")]}
    for case in CASES:
        run=ROOT/"runs"/f"C2_LOCAL4X4_{case}_A01"
        _,_,inputs=check_frozen(run)
        m=load(run/"manifest.json"); plots=load(run/"review_manifest.json")
        check(sha(run/"raw.csv")==m["raw"]["sha256"] and load(run/"metadata.json")["artifact_status"]=="VALID","raw identity")
        files={name:run/name for name in (*inputs,"preflight.json","raw.csv","manifest.json","metadata.json","run.log",
                   "measurement_qa.json","programming.csv","cells.csv","columns.csv","excursions.csv","landmarks.csv")}
        for n,h in load(run/"measurement_qa.json")["tables"].items():
            check(sha(run/n)==h["sha256"],f"metric table drift: {n}")
        files["output_qa.json"]=STAGE/"analysis/output_qa.json"
        files["experiment.yaml"]=STAGE/"experiment.yaml"
        files["SOURCE_MANIFEST.json"]=STAGE/"SOURCE_MANIFEST.json"
        files["EVENT_INDEX.csv"]=STAGE/"EVENT_INDEX.csv"
        files_by_package[run.name]=files
        commits.update(v for k,v in files.items() if k!="raw.csv")
        for p in plots["pages"]:
            path=run/p["file"]
            check(sha(path)==p["sha256"],"review page changed")
            review[run.name+"/"+p["file"]]=path
    check(len(review)==9,"seven pages, index, README")
    files_by_package["C2_LOCAL4X4_HTML_REVIEW"]=review
    if dry:
        print({k:len(v) for k,v in files_by_package.items()});return
    verify_commit(head,commits)
    inventory=[]
    for name,files in files_by_package.items():
        path=STAGE/"handoff"/(name+".zip")
        hashes={k:sha(v) for k,v in files.items()}
        manifest=dict(batch="C2_LOCAL4X4",id=name,github_commit=head,base_commit=load_base(),
             profile="OFFLINE_HTML_REVIEW" if name.endswith("REVIEW") else "RAW_ANALYSIS_ONLY",
             members={n:dict(sha256=hashes[n],bytes=v.stat().st_size,repository_relative_path=relative(v)) for n,v in files.items()})
        contents=(json.dumps(manifest,indent=2)+"\n").encode()
        hashes[TOTAL_MANIFEST]=hashlib.sha256(contents).hexdigest()
        with zipfile.ZipFile(path,"x",zipfile.ZIP_DEFLATED,compresslevel=6) as bundle:
            bundle.writestr(TOTAL_MANIFEST,contents)
            for n,v in files.items():bundle.write(v,n)
        with zipfile.ZipFile(path) as bundle:
            check(len(bundle.namelist())==len(hashes) and set(bundle.namelist())==set(hashes) and bundle.testzip() is None,"ZIP restore CRC")
            for n,val in hashes.items():
                with bundle.open(n) as stream:
                    check(hashlib.file_digest(stream,"sha256").hexdigest()==val,"restored member digest")
        record=dict(archive=path.name,bytes=path.stat().st_size,sha256=sha(path),members=len(hashes))
        write(STAGE/"handoff"/(name+"_PACKAGE_QA.json"),dict(**record,github_commit=head,status="PASS",member_sha256=hashes))
        inventory.append(record);print(record,flush=True)
    with (STAGE/"PACKAGE_INDEX.csv").open("x",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(inventory[0]),lineterminator="\n");w.writeheader();w.writerows(inventory)


def load_base():
    import yaml
    return yaml.safe_load((STAGE/"experiment.yaml").read_text())["base_commit"]


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--dry-run",action="store_true")
    build(p.parse_args().dry_run)
