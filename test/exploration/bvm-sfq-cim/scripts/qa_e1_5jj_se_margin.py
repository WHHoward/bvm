"""Mechanical evidence check for E1 V9 single-cell SE-only current/hold matrix."""
import csv
from itertools import product
import json
import re
import subprocess
import numpy as np
import yaml
from cim import ROOT, REPO, check_frozen, inspect_raw, load, sha, write

B = ROOT/"experiments/E1_weight_resident/05_5JJ_SE_Only_Margin/01_Baseline"
rows=yaml.safe_load((B/"experiment.yaml").read_text())["run_matrix"]
assert len(rows)==len({x["id"] for x in rows})==54
assert {(x["se_read_ua"],x["se_hold_ps"],x["weight"]) for x in rows}==set(product(range(90,131,5),(5,7,9),(0,1)))
raw,deck,prov,viz,tails={},{},{},{},{}
for x in rows:
    rid=x["id"]
    r=ROOT/"runs"/rid
    c,signals,f=check_frozen(r)
    assert (c.get("WL_READ"),c.get("SE_READ"),c["DT_PS"],c["STOP_PS"],c["WRITE_START_PS"],c["FIRST_READ_PS"])==("0","1","0.01","100","15","50")
    assert (int(c["WEIGHTS"]),int(c["SE_READ_AMPLITUDE"]),int(c.get("SE_READ_HOLD_PS",9)))==(x["weight"],x["se_read_ua"],x["se_hold_ps"])
    assert f["sources_frozen/01_bvm_cell_0923.cir"]==x["source_sha256"]==sha(REPO/x["source_file"])
    old=ROOT/"runs"/f"E1_GATING_5JJ_W{x['weight']}_WL0_SE1_A01"
    _,osig,of=check_frozen(old)
    assert all(f[n]==of[n] for n in of if n.startswith("sources_frozen/"))
    assert signals==osig+["I(I_SE_0)","V(SE_0)"] and len(set(signals))==32
    assert (r/"probe_manifest.csv").read_bytes().startswith((old/"probe_manifest.csv").read_bytes())
    with (r/"probe_manifest.csv").open() as h: probes=list(csv.DictReader(h))
    assert [(p["positive_from"],p["negative_to"],p["unit"]) for p in probes[-2:]]==[("0","SE_0","A"),("SE_0","0","V")]
    olddeck=(old/"deck.cir").read_text().splitlines()
    assert [s for s in (r/"deck.cir").read_text().splitlines() if s not in (".print I(I_SE_0)",".print V(SE_0)")]==olddeck
    sp=(r/"stimulus.inc").read_text().splitlines()
    assert sp==x["actual_pwl"] and sp[:2]==(old/"stimulus.inc").read_text().splitlines()[:2]
    amp=x["se_read_ua"]; hold=x["se_hold_ps"]
    assert sp[2]==f"I_SE_0 0 SE_0 PWL(0 0 50p 0 51p {amp}u {51+hold}p {amp}u {52+hold}p 0 100p 0)"
    runraw=r/"raw.csv"; digest=sha(runraw)
    m,md=load(r/"manifest.json"),load(r/"metadata.json")
    assert m["frozen_sha256"]==f and m["mechanical_qa"]=="PASS" and m["raw"]["sha256"]==digest and m["raw_hash_unchanged"]
    assert md["artifact_status"]=="VALID" and md["command"]["exit_code"]==0 and md["model_warning"]==[]
    assert md["hashes"]=={"raw_sha256":digest,"deck_sha256":f["deck.cir"],"log_sha256":sha(r/"run.log")}
    info,_=inspect_raw(runraw,signals,c)
    assert info["rows"]==9999
    assert m["visualization"]["status"]=="PASS" and sha(r/"res.html")==m["visualization"]["html_sha256"] and digest==m["visualization"]["input_raw_sha256"]
    y=np.loadtxt(runraw,delimiter=",",skiprows=1,usecols=(0,1+signals.index("I(I_SE_0)")))
    expected=np.interp(y[:,0]*1e12,[0,50,51,51+hold,52+hold,100],[0,0,amp,amp,0,0])*1e-6
    err=float(np.max(np.abs(y[:,1]-expected)))
    assert err<=1e-9
    assert ((y[:,0]>=50e-12)&(y[:,0]<(52+hold)*1e-12)).sum()>=100*(hold+2)-1
    raw[rid]=dict(info,sha256=digest,se_source_pwl_abs_error_A=err,actual_pwl=sp)
    deck[rid]={"status":"PASS","frozen_sha256":f,"comparison":"original V9 E1 same-W deck plus two SE source probes only"}
    prov[rid]={k:md[k] for k in ("git_commit_before_run","solver","hashes")}
    viz[rid]=m["visualization"];tails[rid]=m["tail_record"]
d=B/"analysis";d.mkdir(exist_ok=False)
for name,items in (("raw_qa",raw),("deck_diff_qa",deck),("provenance",prov),("visualization_manifest",viz),("visualization_qa",viz)):
    write(d/f"{name}.json",{"status":"PASS","runs":items})
write(d/"tail_record.json",{"record_type":"DESCRIPTIVE_ONLY","runs":tails})
write(d/"execution_summary.json",{"status":"PASS","physics_solve_count":54,"historical_runs_reused":0,"scientific_analysis_performed":False,"convergence":"UNKNOWN","sensitivity":"UNKNOWN"})
write(d/"transformation_registry.json",{"status":"PASS","raw_immutable":True,"raw_transformations":[]})
lines=["# 机械验收：54/54 PASS","", "每例 32 路探针、9,999 个原始样本。没有判位、计算源供能或筛选窗口。","","|运行 ID|W|SE µA|保持 ps|SE PWL 最大绝对误差 (A)|","|---|---:|---:|---:|---:|"]
for x in rows: lines.append(f"|{x['id']}|{x['weight']}|{x['se_read_ua']}|{x['se_hold_ps']}|{raw[x['id']]['se_source_pwl_abs_error_A']:.3g}|")
(B/"RESULT_BRIEF.md").write_text("\n".join(lines)+"\n")
(B/"README.md").write_text("# 原始 V9 5JJ 单元 SE-only 读取裕量\n\n[预注册](PREFLIGHT.md) · [实验矩阵及 PWL](experiment.yaml) · [机械 QA 与运行索引](RESULT_BRIEF.md)\n")
print(len(raw),"PASS; SE PWL max abs error A:",max(z["se_source_pwl_abs_error_A"] for z in raw.values()),flush=True)
