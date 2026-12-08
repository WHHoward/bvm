"""Mechanical QA for the two preregistered E3 multiround batches."""
import csv
from itertools import product
from pathlib import Path
import re
import subprocess
import numpy as np
import yaml
from cim import ROOT, REPO, check_frozen, inspect_raw, load, read_config, sha, write

BASE = ROOT / "experiments/E3_local_array/04_SE_Only_Shared_Row"
REG = "ef1a6c8c6762dd65917846a70e96ff16baff0fd1"
for stage in ("05_Continuous_Read", "06_Repeated_Write_Read"):
    batch = BASE / stage
    a = stage.startswith("05")
    cfg = yaml.safe_load((batch/"experiment.yaml").read_text())
    for spec in [*cfg["frozen_versions"].values(), *cfg["common_sources"].values()]:
        assert sha(REPO/spec["path"]) == spec["sha256"]
    rows = cfg["run_matrix"]
    weights = ["0000","1000","1100","1110","1111"] if a else ["1000"]
    assert {(r["source_version"],r["se_current_ua"],r["initial_weight"]) for r in rows} == set(product(("V9","C1","C2"),(440,460),weights))
    assert len({r["id"] for r in rows}) == len(rows) == (30 if a else 6)
    qraw, qdeck, prov, viz, tails = {}, {}, {}, {}, {}
    result = ["# "+stage, "", "机械 QA：PASS。无功能判位或物理结论。", "",
              "|运行 ID|源|SE (µA)|原始数据行数|末时间 (ps)|SE PWL 最大绝对误差 (A)|",
              "|---|---|---:|---:|---:|---:|"]
    for row in rows:
        rid = row["id"]
        r = ROOT/"runs"/rid
        c, signals, frozen = check_frozen(r)
        assert c == read_config(batch/row["config"])
        for f, h in frozen.items():
            path = (r/f).relative_to(REPO)
            assert subprocess.check_output(["git","show",f"{REG}:{path}"],cwd=REPO) == (r/f).read_bytes()
        assert len(signals)==len(set(signals))==106
        assert c["DT_PS"]=="0.01" and float(c["STOP_PS"])==(450 if a else 1050)
        assert c.get("SE_NETWORK_VARIANT","V9")==row["source_version"]
        assert int(c["SE_ROW_CURRENT"])==row["se_current_ua"]
        spec = cfg["frozen_versions"][row["source_version"]]
        assert frozen["sources_frozen/01_bvm_cell_0923.cir"] == row["source_sha256"] == spec["sha256"]
        for f, rec in cfg["common_sources"].items():
            assert frozen[f]==rec["sha256"]
        deck=(r/"deck.cir").read_text()
        assert re.findall(r"^\.tran .+$",deck,re.M)==[f".tran 0.01p {450 if a else 1050}p"]
        assert sum(f"R_TERM_{i} OUT_{i} 0 2" in deck for i in range(4)) == 4
        m, md, events = load(r/"manifest.json"),load(r/"metadata.json"),load(r/"event_schedule.json")
        assert md["artifact_status"]=="VALID" and md["command"]["exit_code"]==0 and not md["model_warning"]
        assert m["mechanical_qa"]=="PASS" and m["frozen_sha256"]==frozen
        assert m["event_schedule"]==events==row["event_schedule"]
        raw=r/"raw.csv"; digest=sha(raw)
        assert digest==m["raw"]["sha256"]==md["hashes"]["raw_sha256"]
        assert sha(r/"run.log")==md["hashes"]["log_sha256"] and frozen["deck.cir"]==md["hashes"]["deck_sha256"]
        raw_info, _=inspect_raw(raw, signals, c)
        assert raw_info["rows"]==m["raw"]["rows"]==(44999 if a else 104998)
        writes = [(15,row["initial_weight"])] if a else [(15+150*i,w) for i,w in enumerate(("1000","0111","0000","1111","1010","0101","1000"))]
        reads = [(50+50*i,b=="1") for i,b in enumerate("01110110")] if a else [(s+150*i,True) for i in range(7) for s in (50,100)]
        assert [(w["start_ps"],w["weights"]) for w in events["writes"]]==writes
        assert [(w["start_ps"],w["enabled"]) for w in events["reads"]]==reads
        stim={}
        for name,n1,n2,vals in re.findall(r"^(I_\w+) (0) (\w+) PWL\((.+)\)$",(r/"stimulus.inc").read_text(),re.M):
            assert n2==name[2:]
            v=vals.split()
            stim[name]=[(float(t.removesuffix("p")),float(i.removesuffix("u"))) for t,i in zip(v[::2],v[1::2],strict=True)]
        assert len(stim)==9
        def expected(pulses,hold):
            return [(0,0)]+[(t+d,i) for t,height in pulses for d,i in ((0,0),(1,height),(1+hold,height),(2+hold,0))]+[(float(c["STOP_PS"]),0)]
        assert stim["I_SE_ROW"]==expected([(t,row["se_current_ua"]) for t,on in reads if on],5)
        for n in range(4):
            ref=expected([(t,100 if w[n]=="1" else -100) for t,w in writes],9)
            assert stim[f"I_WL_{n}"]==stim[f"I_BL_{n}"]==ref
        measured=np.loadtxt(raw,delimiter=",",skiprows=1,usecols=(0,1+signals.index("I(I_SE_ROW)")))
        xp,yp=np.array(stim["I_SE_ROW"]).T
        delta=float(np.max(np.abs(measured[:,1]-np.interp(measured[:,0]*1e12,xp,yp)*1e-6)))
        assert delta <= cfg["se_source_pwl_abs_tolerance_A"]
        for start,en in reads:
            assert (measured[:,0]*1e12 < start+7).sum()-(measured[:,0]*1e12 < start).sum()>=699
        with (r/"probe_manifest.csv").open() as f:
            probes=list(csv.DictReader(f))
        assert [p["signal"] for p in probes]==signals
        for probe in probes:
            sig=probe["signal"]
            assert probe["unit"]=={"I":"A","V":"V","P":"rad"}[sig[0]]
            instance=re.findall(r"XB(?:VM|Q)_\d",sig)
            for key in ("role","positive_from","negative_to"):
                assert all(x in instance for x in re.findall(r"XB(?:VM|Q)_\d",probe[key]))
        for fn,key,focus in [("res.html","visualization","plot_signals.txt"),("res_se_currents.html","diagnostic_visualization","plot_se_current_signals.txt")]:
            v=m[key]
            assert v["status"]=="PASS" and v["input_raw_sha256"]==digest and sha(r/fn)==v["html_sha256"]
            assert v["plot_signals"]==(r/focus).read_text().splitlines()
        qraw[rid]=dict(raw_info,sha256=digest,actual_pwl_ps_ua=stim,se_pwl_max_abs_error_A=delta)
        qdeck[rid]={"status":"PASS","frozen_sha256":frozen,"registration_commit":REG,"event_schedule":events}
        prov[rid]={k:md[k] for k in ("solver","git_commit_before_run","hashes")}
        if "qa_recovery" in md:
            assert sha(r/"metadata.original_qa.json")==md["qa_recovery"]["original_metadata_sha256"]
            prov[rid]["qa_recovery"]=md["qa_recovery"]
        viz[rid]={"out":m["visualization"],"se":m["diagnostic_visualization"]}
        tails[rid]=m["tail_record"]
        result.append(f"|{rid}|{row['source_version']}|{row['se_current_ua']}|{raw_info['rows']}|{raw_info['end_s']*1e12:.2f}|{delta:.3g}|")
    d=batch/"analysis"; d.mkdir(exist_ok=False)
    for key,value in [("raw_qa",qraw),("deck_diff_qa",qdeck),("provenance",prov),("visualization_manifest",viz),("visualization_qa",viz)]:
        write(d/f"{key}.json",{"status":"PASS","runs":value})
    write(d/"tail_record.json",{"record_type":"DESCRIPTIVE_ONLY","runs":tails})
    write(d/"execution_summary.json",{"status":"PASS","physics_solve_count":len(rows),"scientific_analysis_performed":False,"convergence":"UNKNOWN","sensitivity":"UNKNOWN","overclaim_review":"PASS_EXECUTION_FACTS_ONLY"})
    write(d/"transformation_registry.json",{"status":"PASS","raw_immutable":True,"raw_transformations":[],"html":"declared channels on full stored grid"})
    (batch/"RESULT_BRIEF.md").write_text("\n".join(result)+"\n")
    (batch/"README.md").write_text("# "+stage+"\n\n[预注册](PREFLIGHT.md) · [实验矩阵及事件表](experiment.yaml) · [运行及机械 QA 索引](RESULT_BRIEF.md)\n")
    print(stage,len(rows),"PASS; SE error",max(x["se_pwl_max_abs_error_A"] for x in qraw.values()),flush=True)
