"""One-batch, read-only checks and event-relative summaries. Run after JoSIM."""
import base64
import csv
import hashlib
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
CASE = HERE.parent
RUN = CASE/"results/20261210_190151_XLlouR"
REG = json.loads((HERE/"preflight.json").read_text())
REF = CASE.parent/REG["reference"]
PHI0 = 2.067833831170082e-15  # JoSIM Constants.hpp, V s
EVENTS = ("INIT0", "WRITE_R0C0", "WRITE_R1C1", "WRITE_R2C2", "WRITE_R3C3", "READ_R0")


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def table(name, rows):
    with (HERE/name).open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def summarize():
    assert digest(REF/"raw.csv") == REG["reference_raw_sha256"]
    assert digest(RUN/"deck.cir")==REG["actual_deck_sha256"] and digest(RUN/"stimulus.inc")==REG["actual_stimulus_sha256"]
    for line in (RUN/"inputs.sha256").read_text().splitlines():
        h,n=line.split(maxsplit=1)
        assert digest(RUN/n)==h==digest(CASE/n)
    out = pd.read_csv(RUN/"raw.csv",float_precision="round_trip")
    old = pd.read_csv(REF/"raw.csv",float_precision="round_trip")
    assert out.columns.tolist()==["time",*REG["signals"]] and out.shape[1]==out.columns.nunique()==93
    actual=list(csv.DictReader((RUN/"probe_manifest.csv").open()))
    assert [p["signal"] for p in actual]==out.columns.tolist()
    assert old.shape[1]==85 and list(out.columns[:85])==list(old.columns)
    log=(RUN/"run.txt").read_text()
    assert all(x in log.splitlines() for x in ("solver_exit=0","plot_exit=0","exit=0"))
    assert np.isfinite(out).all().all()
    t=out.time.to_numpy()
    grid=np.rint(t*1e14).astype(int)
    assert np.all(np.diff(t)>0) and np.allclose(t,grid*1e-14,rtol=0,atol=1e-23)
    assert np.array_equal(grid,np.delete(np.arange(31500),18))  # recorded JoSIM output clock
    errors={}
    for bus,knots in REG["actual_pwl_ps_uA"].items():
        ts,ua=np.array(knots).T
        expect=np.interp(t*1e12,ts,ua)*1e-6
        errors[bus]=float(np.max(np.abs(out[f"I(I_{bus})"]-expect)))
    assert max(errors.values())<1e-12
    storage=[]; read_features=[]; outputs=[]
    for label,df,spacing in (("T50",out,50),("reference",old,100)):
        time=df.time.to_numpy()
        ticks=np.rint(time*1e14).astype(int)
        for i,event in enumerate(EVENTS):
            start=15+spacing*i
            rel=ticks-start*100
            pre=(rel>=-1500)&(rel< -500)
            post=(rel>=3000)&(rel<4500)
            assert pre.sum() in (999,1000) and post.sum()==1500
            key=dict(dataset=label,event=event,start_ps=start,pre_samples=int(pre.sum()),post_samples=int(post.sum()))
            for sig in (s for s in df if s.startswith("I(L_M2|")):
                y=df[sig].to_numpy()
                record=dict(**key,signal=sig)
                for window,mask in (("pre",pre),("post",post)):
                    v=y[mask]
                    for field,val in (("mean",v.mean()),("min",v.min()),("max",v.max()),("span",np.ptp(v))):
                        record[f"{window}_{field}_A"]=val
                storage.append(record)
            if i!=5: continue
            use=(rel>=0)&(rel<5000)
            for sig in (s for s in df if s.startswith(("I(R_SE|","I(L_SL|","P("))):
                y=df[sig].to_numpy()
                unit="turn" if sig.startswith("P(") else "A"
                factor=math.tau if unit=="turn" else 1.
                v=y[use]/factor
                read_features.append(dict(dataset=label,start_ps=start,signal=sig,unit=unit,
                    post_minus_pre_mean=(y[post].mean()-y[pre].mean())/factor,
                    first50_end_minus_start=v[-1]-v[0],first50_span=np.ptp(v),
                    first50_abs_peak_current_A=np.max(np.abs(v)) if unit=="A" else ""))
            for a,b in ([(0,50),(50,100)] if label=="reference" else [(0,50)]):
                ix=(rel>=a*100)&(rel<b*100)
                tt=time[ix]
                for c in range(4):
                    v=df[f"V(OUT_C{c})"].to_numpy()[ix]
                    # Linear trapezoid, split contributions at sign crossings.
                    left,right=v[:-1],v[1:]
                    cross=left*right<0
                    dt=np.diff(tt);corr=np.zeros_like(dt)
                    corr[cross]=dt[cross]*abs(left[cross]*right[cross])/(2*(abs(left[cross])+abs(right[cross])))
                    pos=(np.trapezoid(np.maximum(v,0),tt)-corr.sum())/PHI0
                    neg=(np.trapezoid(np.minimum(v,0),tt)+corr.sum())/PHI0
                    net=np.trapezoid(v,tt)/PHI0
                    assert abs(net-pos-neg)<1e-11
                    outputs.append(dict(dataset=label,event=event,start_ps=start,rel_start_ps=a,rel_end_ps=b,column=c,
                        samples=len(v),first_sample_ps=tt[0]*1e12,last_sample_ps=tt[-1]*1e12,
                        min_V=v.min(),max_V=v.max(),max_abs_V=np.max(np.abs(v)),net_phi0=net,positive_phi0=pos,negative_phi0=neg))
    table("storage_windows.csv",storage); table("first_read_path.csv",read_features);table("first_read_outputs.csv",outputs)
    assert len(storage)==192 and len(outputs)==12
    # Decode the classic renderer output for QA only; never replace the renderer.
    pages={}
    for f in sorted(RUN.glob("*.html")):
        text=f.read_text()
        body=text[text.rindex('Plotly.newPlot(')+len('Plotly.newPlot('):].lstrip()
        dec=json.JSONDecoder();_,idx=dec.raw_decode(body)
        traces,_=dec.raw_decode(body[idx:].lstrip().removeprefix(',').lstrip())
        names=[tr["name"] for tr in traces]
        for tr in traces:
            def unpack(x):
                return np.frombuffer(base64.b64decode(x['bdata']),dtype=x['dtype']) if isinstance(x,dict) else np.asarray(x)
            y=out[tr['name']].to_numpy()
            if tr['name'].startswith('P('): y=y/math.tau
            assert np.allclose(unpack(tr['x']),t,rtol=1e-12,atol=1e-23) and np.allclose(unpack(tr['y']),y,rtol=1e-12,atol=1e-18)
        pages[f.name]=dict(bytes=f.stat().st_size,sha256=digest(f),signals=names)
    assert set(pages)=={'stimulus.html','weights.html','local_path.html','res.html',*(f'bvm_read_R{i}.html' for i in range(4))}
    assert pages['weights.html']['signals']==[f'I(L_M2|XBVM_R{r}C{c})' for r in range(4) for c in range(4)]
    assert pages['stimulus.html']['signals']==[f'I(I_{bus}{i})' for bus in ('WL_R','BL_C','SE_R') for i in range(4)]
    assert pages['res.html']['signals']==[f'V(OUT_C{c})' for c in range(4)]
    assert set.union(*(set(p['signals']) for p in pages.values()))==set(REG['signals'])
    info=dict(result=RUN.relative_to(CASE).as_posix(),solver_exit=0,plot_exit=0,rows=len(t),columns=len(out.columns),
        finite=True,time_monotonic=True,actual_first_ps=t[0]*1e12,actual_last_ps=t[-1]*1e12,nominal_dt_ps=.01,
        stored_gap_ps=[0.17,0.19],source_max_abs_error_A=errors,raw_bytes=(RUN/'raw.csv').stat().st_size,
        raw_sha256=digest(RUN/'raw.csv'),reference_raw_sha256=digest(REF/'raw.csv'),pages=pages)
    (HERE/'run_qa.json').write_text(json.dumps(info,indent=2)+'\n')


if __name__=="__main__":
    summarize()
