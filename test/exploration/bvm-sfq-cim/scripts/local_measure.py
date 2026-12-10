"""Stored-sample measurements; threshold excursions are descriptive, not a decoder."""
import csv
import math
from pathlib import Path

import numpy as np
import pandas as pd

from cim import check, load, sha, write
from shared_write_metrics import PHI0

MARKER_V = 10e-6


def save(run, name, rows):
    with (run/name).open("x",newline="") as f:
        w = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return {"rows":len(rows),"sha256":sha(run/name)}


def phase(x, prefix):
    return {prefix+"_delta_turn": (x[-1]-x[0])/math.tau,
            prefix+"_span_turn": np.ptp(x)/math.tau}


def areas(v, t):
    # Linear segments; split a sign-crossing trapezoid at its zero for polarity areas.
    a,b=v[:-1],v[1:]
    dt=np.diff(t)
    crossing=(a*b)<0
    correction=np.zeros_like(a)
    correction[crossing]=0.5*dt[crossing]*abs(a[crossing]*b[crossing])/(abs(a[crossing])+abs(b[crossing]))
    pos=(np.maximum(a,0)+np.maximum(b,0))*dt/2-correction
    neg=(np.minimum(a,0)+np.minimum(b,0))*dt/2+correction
    net=np.sum((a+b)*dt/2)/PHI0
    check(abs(net-(pos.sum()+neg.sum())/PHI0)<1e-10,"signed area closure")
    return dict(net_phi0=net,positive_phi0=pos.sum()/PHI0,negative_phi0=neg.sum()/PHI0)


def measure(run):
    manifest=load(run/"manifest.json"); digest=sha(run/"raw.csv")
    check(digest==manifest["raw"]["sha256"],"raw provenance")
    df=pd.read_csv(run/"raw.csv",float_precision="round_trip")
    t=df.time.to_numpy()
    def bounds(a,b): return slice(*t.searchsorted([a/1e12,b/1e12]).tolist())
    cells,outputs,activities,writes=[],[],[],[]
    for e in manifest["event_schedule"]["events"]:
        a,b=e["start_ps"],e["end_ps"]
        during=bounds(a,b);pre=bounds(*e["pre_ps"]);post=bounds(*e["post_ps"])
        ts=t[during]
        read=e["kind"]=="read"
        key=dict(run_id=run.name,event=e["number"],kind=e["kind"],label=e["label"],start_ps=a,end_ps=b,
                 samples=len(ts),last_sample_ps=ts[-1]*1e12)
        for r in range(4):
            for c in range(4):
                cell=f"R{r}C{c}"
                cur=df[f"I(L_M2|XBVM_{cell})"].to_numpy()
                row=dict(**key,cell=cell,expected_bit=e["expected_rows"][r][c],pre_samples=len(cur[pre]),
                         post_samples=len(cur[post]),lm2_pre_A=cur[pre].mean(),lm2_post_A=cur[post].mean(),
                         lm2_post_min_A=cur[post].min(),lm2_post_max_A=cur[post].max())
                for dev in ("JM1","JM2"):
                    row.update(phase(df[f"P(B_{dev}|XBVM_{cell})"].to_numpy()[during],dev))
                if read:
                    row.update(phase(df[f"P(BJ3|XBQ_{cell})"].to_numpy()[during],"QB_BJ3"))
                    cells.append(row)
                else: writes.append(row)
        if not read: continue
        for c in range(4):
            v=df[f"V(OUT_C{c})"].to_numpy()[during]
            markers=[]
            for sign in (1,-1):
                y=sign*v
                edges=np.diff(np.r_[False,y>=MARKER_V,False].astype(int))
                for start,end in zip(np.flatnonzero(edges==1),np.flatnonzero(edges==-1)):
                    peak=start+int(np.argmax(y[start:end]))
                    peaks=int(np.count_nonzero((y[start+1:end-1]>y[start:end-2]) & (y[start+1:end-1]>=y[start+2:end]))) if end-start>=3 else 0
                    sl=slice(start,end)
                    markers.append(dict(**key,column=c,sign=sign,first_ps=ts[start]*1e12,last_ps=ts[end-1]*1e12,
                        peak_ps=ts[peak]*1e12,peak_V=v[peak],samples_above=end-start,
                        marker_area_phi0=areas(v[sl],ts[sl])["net_phi0"],local_maxima=peaks,
                        touches_edge=start==0 or end==len(v)))
            markers.sort(key=lambda m:m["first_ps"])
            activities.extend(markers)
            flags=[]
            if any(m['touches_edge'] for m in markers): flags.append("marker_at_boundary")
            if {m["sign"] for m in markers}=={-1,1}: flags.append("both_polarities")
            if any(m["local_maxima"]>1 for m in markers): flags.append("multi_peak_excursion")
            # Separate measurable activity timing from inferred SFQ events.
            intervals=[] if flags else np.diff([m["peak_ps"] for m in markers]).tolist()
            row=dict(**key,column=c,expected=e["expected_counts"][c],**areas(v,ts),
                     max_V=max(v),min_V=min(v),positive_markers=sum(m["sign"]==1 for m in markers),
                     negative_markers=sum(m["sign"]==-1 for m in markers),
                     first_activity_ps=markers[0]["first_ps"] if markers else "",
                     last_activity_ps=markers[-1]["last_ps"] if markers else "",
                     first_peak_ps=markers[0]["peak_ps"] if markers else "",
                     last_peak_ps=markers[-1]["peak_ps"] if markers else "",
                     resolved_marker_spacing_ps=" ".join(f"{x:.8g}" for x in intervals),
                     first_V=v[0],last_V=v[-1],tail5ps_abs_max_V=max(abs(v[ts>=(b-5)/1e12])),
                     flags=" ".join(flags),sfq_count="PENDING_REVIEW")
            for dev in ("BJ1","BJ2"):
                row.update(phase(df[f"P({dev}|XCB_3_C{c})"].to_numpy()[during],"CB_"+dev))
            outputs.append(row)
    tables={n:save(run,n,rows) for n,rows in (("cells.csv",cells),("columns.csv",outputs),("programming.csv",writes))}
    if activities: tables["excursions.csv"]=save(run,"excursions.csv",activities)
    else:
        (run/"excursions.csv").write_text("run_id,event,kind,label,start_ps,end_ps,samples,last_sample_ps,column,sign,first_ps,last_ps,peak_ps,peak_V,samples_above,marker_area_phi0,local_maxima,touches_edge\n")
        tables["excursions.csv"]={"rows":0,"sha256":sha(run/"excursions.csv")}
    check(len(cells)==4*len(outputs) and sha(run/"raw.csv")==digest,"coverage or provenance")
    write(run/"measurement_qa.json",dict(raw_sha256=digest,tables=tables,marker_V=MARKER_V,phi0_Vs=PHI0,
          notes="Signed areas on stored time. Excursion start/end and integral use threshold-active samples only. First/last timing describes activity. Multiple peaks or polarities require manual decomposition. Pre/post LM2 and phase span retain evidence of return motion."))


def peak_landmarks(run):
    """Catalogue resolved and ambiguous voltage extrema separately from SFQ counts."""
    from scipy.signal import find_peaks
    meta=load(run/"manifest.json")
    names=[f"V(OUT_C{c})" for c in range(4)]
    df=pd.read_csv(run/"raw.csv",usecols=["time",*names],float_precision="round_trip")
    time=df.time.to_numpy()
    records=[]
    for e in meta["event_schedule"]["events"]:
        if e["kind"]!="read": continue
        ix=slice(*time.searchsorted([e["start_ps"]/1e12,e["end_ps"]/1e12]))
        t=time[ix]
        for c,name in enumerate(names):
            v=df[name].to_numpy()[ix]
            for polarity in (1,-1):
                oriented=v*polarity
                peaks,props=find_peaks(oriented,height=MARKER_V,prominence=MARKER_V)
                for j,k in enumerate(peaks):
                    prior=peaks[j-1] if j else None
                    valley=min(oriented[prior:k+1]) if j else None
                    separation=(t[k]-t[prior])*1e12 if j else None
                    ratio=valley/min(oriented[prior],oriented[k]) if j else None
                    records.append(dict(event=e["number"],input=e["label"],column=c,polarity=polarity,
                        peak_ps=t[k]*1e12,peak_V=v[k],prominence_V=props["prominences"][j],
                        previous_landmark_spacing_ps=separation,valley_to_smaller_peak=ratio,
                        deep_valley_spacing_ps=separation if j and ratio<=0.5 else None))
    columns="event input column polarity peak_ps peak_V prominence_V previous_landmark_spacing_ps valley_to_smaller_peak deep_valley_spacing_ps".split()
    with (run/"landmarks.csv").open("x",newline="") as f:
        w=csv.DictWriter(f,fieldnames=columns,lineterminator="\n");w.writeheader();w.writerows(records)


if __name__=="__main__":
    import sys
    run=Path(sys.argv[1])
    measure(run)
    peak_landmarks(run)
