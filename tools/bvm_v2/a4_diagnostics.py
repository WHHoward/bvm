"""A4 descriptive screens. No acceptance, event detector, resampling or solver."""

from collections import Counter, defaultdict
import json
from pathlib import Path
import sys
import numpy as np

from a4 import csv_bytes, pretty
from vault import A4, need, sha

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"scripts"))
from bvmtools.sfq import PHI0
from bvmtools.waveform import trapezoid_integral

TABLES = ("voltage.csv","state.csv","weights.csv","flags.csv","summary.json")


def fmt(x):
    return float(f"{float(x):.9g}")


def vector(v):
    return ";".join(f"{x:.8g}" for x in v)


def numbers(row,key):
    return [int(v) for v in row[key].split(";")]


def voltage_slots(rows):
    """Each group gets its own nonoverlapping windows. Complements are checked too."""
    by_signal=defaultdict(list)
    for e in rows:
        mod,op=e["module"],e["action"].split("_")[0]
        side=mod[-1]
        t,stop=int(e["source_start_ps"]),int(e["end_ps_exclusive"])
        def add(family,name,expected,lo=t,hi=stop):
            by_signal[(family,"V("+name+")")].append((lo,hi,e,expected))
        if mod.startswith("Local") or mod=="Reducer":
            prefix="" if mod=="Reducer" else "L"+side+"_"
            kind="R" if not prefix else "L"
            for bit,(count,carry) in enumerate(zip(numbers(e,"arrivals_LSB"),numbers(e,"carry_out_LSB"))):
                add(kind+"_input",f"{prefix}T1_I_B{bit}",count)
                add(kind+"_carry",f"{prefix}C_B{bit}",carry)
            add("overflow",prefix+"OVF_OUT",0)
            if prefix:
                add("spill",prefix+"SHIFT_SPILL",0)
        if op=="COUNT":
            for bit,count in enumerate(numbers(e,"columns_C0_to_C3")):
                add("column",f"L{side}_LINK_3_C{bit}",count)
        elif op=="ACCEPT":
            for bit in range(10):
                add("operand",f"{e['action'][-1]}_B{bit}",int(e["expected_handoff"])>>bit&1)
        elif op=="REDUCE":
            for bit in range(11):
                add("REDUCE_READ",f"REDUCE_READ_B{bit}",1)
                add("output",f"OUT_B{bit}",int(e["expected_OUT"])>>bit&1,t-60,t+60)
        elif op in ("READ","SHIFT","DONE","SAMPLE") and not (mod.startswith("Result") and op=="DONE"):
            port=dict(READ="READ",SHIFT="SHIFT_D2",DONE="DONE_D2",SAMPLE="SAMPLE_RESULT")[op]
            for bit in range(10):
                add(op,f"L{side}_{port}_B{bit}",1)
    return by_signal


def extract(frame, m, rows, qa, meta):
    case=meta["case"]
    rules=m["diagnostics"]
    from vault import A6
    scope="Six directed cases only"
    if case in A6:
        # Only after V2 registration. No new solver call or change of A4 screens.
        from a6_ii1440 import check_review
        check_review(m,rows,qa,meta)
        scope=rules["scope"]
    else:
        need(case in A4,"A4_SCOPE")
    need(rules["phi0_Wb"]==PHI0 and rules["raw_mutation"] is False,"A4_SCOPE")
    times=frame.time.to_numpy()
    ps=(times*1e12).round(9)
    need(len(frame)==qa["rows"] and frame.shape[1]==325 and qa["nonfinite"]==0,"A4_COVERAGE")
    end=m["stop_ps"]
    def bounds(a,b):
        i,j=map(int,np.searchsorted(ps,[a,b]))
        need(0<=i<j-1<=len(ps) and ps[i]>=a and ps[j-1]<b,"A4_WINDOW")
        return i,j
    def context(e,a,b):
        return dict(event=e.get("event",""),tx=e.get("transaction",""),resource=e["module"],
                    op=e["action"],plane=e.get("plane",""),lo_ps=a,hi_ps=b)
    flags=[]
    def flag(where,k,signal,reason,expected,value,severity="review"):
        flags.append(dict(**where,row_1based=int(k)+1,time_ps=float(ps[k]),signal=signal,
                          issue=reason,expected=expected,observed=value,severity=severity))
    volts,states,weights=[],[],[]
    checks=Counter()
    terminals=defaultdict(list)
    outside=[]
    all_v=voltage_slots(rows)
    need({n for _,n in all_v}=={n for n in frame.columns if n.startswith("V(")}, "A4_PORT_COVERAGE")

    def measure(x,name,family,lo,hi,e,expect):
        i,j=bounds(lo,hi)
        w=context(e,lo,hi)
        v=x[i:j]
        t=times[i:j]
        cut=rules["thresholds_mV"][family]*1e-3
        above=v>=cut
        starts=np.flatnonzero(above & ~np.r_[False,above[:-1]])
        ends=np.flatnonzero(above & ~np.r_[above[1:],False])+1
        segments=len(starts)
        peak=int(v.argmax())
        trough=int(v.argmin())
        area=float(np.trapezoid(v,t))
        positive=float(np.trapezoid(np.maximum(v,0),t))
        net=area/PHI0
        if family=="output" and w["op"]=="REDUCE_READ":
            need(abs(trapezoid_integral(v,t)-area)<1e-22,"A4_INTEGRAL")
        residual=net-expect
        ok=abs(residual)<=rules["area_tolerance_phi0"]
        status="consistent" if expect else "quiet"
        init=w["op"]=="INIT"
        if init:
            status="initialization"
        elif not ok or segments!=expect or (not expect and v[trough]<=-cut):
            if not expect:
                status="unexpected_activity" if segments or v[trough]<=-cut else "nonzero_area"
            elif not segments and abs(net)<=rules["area_tolerance_phi0"]:
                status="missing_response"
            elif not ok:
                status="excess_area" if residual>0 else "short_area"
            else:
                status="extra_segments" if segments>expect else "fewer_segments"
            k=j-1
            if segments>expect:
                k=i+int(starts[expect])
            if not expect and v[trough]<=-cut:
                k=min(k,i+int(np.flatnonzero(v<=-cut)[0]))
            flag(w,k,name,status,expect,f"{net:.6g} Phi0 / {segments} regions",
                 "segment_only" if ok and expect else "review")
        checks[status]+=1
        maxima=[float(ps[i+int(a)+int(v[a:b].argmax())]) for a,b in zip(starts,ends)]
        row=dict(**w,group=family,signal=name,expected=expect,first_row=i+1,last_row=j,
                 threshold_mV=rules["thresholds_mV"][family],peak_mV=fmt(v[peak]*1e3),
                 peak_ps=float(ps[i+peak]),min_mV=fmt(v[trough]*1e3),positive_segments=segments,
                 segment_peaks_ps=vector(maxima),area_Wb=fmt(area),net_phi0=fmt(net),
                 positive_phi0=fmt(positive/PHI0),negative_phi0=fmt((area-positive)/PHI0),
                 residual_phi0=fmt(residual),screen=status)
        volts.append(row)
        if family=="output":
            if w["op"]=="REDUCE_READ":
                terminals[int(w["tx"])].append(row)
            else:
                outside.append(row)

    for (family,name),windows in all_v.items():
        x=frame[name].to_numpy()
        module=windows[0][2]["module"]
        if family=="operand":
            module="Result"+name[2]
        if family=="output":
            module="OUT"
        measure(x,name,family,0,350,dict(module=module,action="INIT"),0)
        last=350
        prev=None
        for lo,hi,e,n in windows:
            need(lo>=last,"A4_WINDOW_OVERLAP")
            if lo>last:
                gap=dict(module=module,action="OUTSIDE",transaction=prev["transaction"] if prev else "")
                measure(x,name,family,last,lo,gap,0)
            measure(x,name,family,lo,hi,e,n)
            last,prev=hi,e
        if last<end:
            measure(x,name,family,last,end,dict(module=module,action="OUTSIDE",
                    transaction=prev["transaction"]),0)

    def state(names,kind,expected,e,lo,hi,mode):
        i,j=bounds(lo,hi)
        v=frame.iloc[i:j,[frame.columns.get_loc(n) for n in names]].to_numpy()*1e6
        center=np.asarray(rules["state_centers_uA"][kind])
        sep=center[1]-center[0]
        bits=np.array([(expected>>b)&1 for b in range(len(names))])
        med=np.median(v,axis=0)
        bad=abs(v-center[bits])>sep/3
        invalid=(abs(med-center[0])>sep/3)&(abs(med-center[1])>sep/3)
        observed=sum(1<<b for b,x in enumerate(med) if x>center.mean())
        decoded="ambiguous" if invalid.any() else observed
        where=context(e,lo,hi)
        for b in np.flatnonzero(bad.any(axis=0)):
            k=int(np.argmax(bad[:,b]))
            reason="unstable_window" if decoded==expected else (
                "ambiguous_state" if invalid[b] else "state_mismatch" if bits[b]!=(med[b]>center.mean())
                else "unstable_window")
            flag(where,i+k,names[b],reason,int(bits[b]),f"{v[k,b]:.7g} uA")
        states.append(dict(**where,kind=kind,window=mode,first_row=i+1,last_row=j,
                     expected=expected,median_word=decoded,bad_samples=int(bad.any(axis=1).sum()),
                     min_uA_LSB=vector(v.min(axis=0)),median_uA_LSB=vector(med),
                     max_uA_LSB=vector(v.max(axis=0)),screen="review" if bad.any() else "consistent"))

    def check_storage(e,kind,sigs,word):
        lo=int(e["checkpoint_start_ps"])
        hi=int(e["checkpoint_end_ps_exclusive"])
        state(sigs,kind,word,e,lo,hi,"checkpoint")
        tail=int(e["next_related_ps"])-10
        if tail>hi:
            state(sigs,kind,word,e,hi,tail,"hold")

    for e in rows:
        mod=e["module"]
        side=mod[-1]
        if mod=="Reducer":
            check_storage(e,"T1",[f"I(L9|XT1_B{i})" for i in range(11)],int(e["expected_REDUCER"]))
        elif mod.startswith("Result"):
            check_storage(e,"Result",[f"I(L3|XL{side}_RESULT_B{i})" for i in range(10)],
                          int(e["expected_RESULT"]))
        else:
            check_storage(e,"T1",[f"I(L9|XL{side}_T1_B{i})" for i in range(10)],int(e["expected_T1"]))
            check_storage(e,"D2",[f"I(L7|XL{side}_D2_B{i})" for i in range(10)],int(e["expected_D2"]))

    # Weights are resident across all transactions. Measure read excursions separately
    # from the full settled windows. Index the currents as bit 4*row + column.
    for side,words in zip("AB",m["weights"]):
        names=[f"I(L_M2|XL{side}_BVM_R{i}C{j})" for i in range(4) for j in range(4)]
        packed=sum(v<<(4*i) for i,v in enumerate(words))
        initial=dict(module="Local"+side,action="WEIGHT_CHECK")
        state(names,"BVM",packed,initial,350,390,"initial")
        i,j=bounds(350,390)
        reference=[np.median(frame[n].to_numpy()[i:j]) for n in names]
        events=[r for r in rows if r["module"]=="Local"+side]
        for e in events:
            check_storage(e,"BVM",names,packed)
            if e["operation"]!="PLANE_COUNT":
                continue
            t=int(e["source_start_ps"])
            lo,hi=bounds(t,int(e["end_ps_exclusive"]))
            for bit,n in enumerate(names):
                v=frame[n].to_numpy()[lo:hi]
                row,col=divmod(bit,4)
                before=reference[bit]
                delta=v-before
                k=int(np.abs(delta).argmax())
                weights.append(dict(**context(e,t,int(e["end_ps_exclusive"])),signal=n,
                       row=row,column=col,expected=(packed>>bit)&1,selected=int(e["SE_R0_to_R3"][row]),
                       reference_uA=fmt(before*1e6),min_uA=fmt(v.min()*1e6),max_uA=fmt(v.max()*1e6),
                       largest_change_uA=fmt(delta[k]*1e6),time_ps=float(ps[lo+k]),
                       row_1based=lo+k+1,sign_crossing_samples=int(np.count_nonzero(v*before<=0))))

    outputs=[]
    for word in m["prediction"]["transactions"]:
        tx=word["tx"]
        group=terminals[tx]
        need(len(group)==11,"A4_OUT_MISSING")
        high=[r for r in group if r["positive_segments"]]
        value=sum(1<<int(r["signal"].split("_B")[-1][:-1]) for r in high)
        peak=max(high,key=lambda x:x["peak_mV"])["peak_ps"] if high else None
        issues=[r for r in group if r["screen"] not in ("quiet","consistent")]
        label="consistent" if word["expected_OUT"] else "legal_zero_screen"
        if issues:
            label="missing_activity" if not high and word["expected_OUT"] else (
                  "unexpected_activity" if not word["expected_OUT"] else "review")
        outputs.append(dict(tx=tx,expected=word["expected_OUT"],diagnostic_word=value,screen=label,
                            predicted_peak_fs=word["nominal_peak_fs"],observed_peak_ps=peak,
                            all_segment_counts=[r["positive_segments"] for r in group],
                            signed_area_phi0_by_bit=[r["net_phi0"] for r in group],
                            flagged_bits=[r["signal"] for r in issues]))
    flags.sort(key=lambda x:(x["row_1based"],x["signal"]))
    body={"voltage.csv":csv_bytes(volts),"state.csv":csv_bytes(states),"weights.csv":csv_bytes(weights)}
    body["flags.csv"]=csv_bytes(flags) if flags else (
        b"event,tx,resource,op,plane,lo_ps,hi_ps,row_1based,time_ps,signal,issue,expected,observed,severity\n")
    summary=dict(case=case,run_id=meta["server_run"],input_commit=meta["execution_head"],
        raw_sha256=qa["raw_sha256"],raw_rows=qa["rows"],raw_columns=qa["columns"],
        raw_path=f"{case}/results/{meta['server_run']}/raw.csv",
        method="A4-v1, signed node-to-ground native trapezoids. Activity regions are not SFQ counts.",
        units_and_direction="Frozen PROBE_MAP.csv. Rows counted from one after header. Windows [lo,hi) ps.",
        authorization="SCIENTIFIC_REVIEW_AUTHORIZED, diagnostics only",scope=scope,
        physical_review="PENDING",evidence="DERIVED",solver_by_analysis=False,raw_mutation=False,
        transformations=[],area_threshold_phi0=rules["area_tolerance_phi0"],
        unknown=["individual QB activity","same-JJ phase/area","SFQ transmission","mechanism",
                 "hardware behavior","timing margin","convergence"],
        outputs=outputs,voltage_screens=dict(checks),
        nonstartup_outside_positive_segments=sum(r["positive_segments"] for r in outside if r["op"]!="INIT"),
        startup_out_positive_segments=sum(r["positive_segments"] for r in outside if r["op"]=="INIT"),
        state_windows=len(states),state_flags=sum(s["screen"]=="review" for s in states),
        weight_cell_slots=len(weights),weight_sign_excursion_slots=sum(r["sign_crossing_samples"]>0 for r in weights),
        groups_with_flags=dict(Counter(r["issue"] for r in flags)),flag_count=len(flags),
        earliest=flags[0] if flags else None,
        earliest_nonsegment=next((r for r in flags if r["severity"]!="segment_only"),None),
        data_sha256={name:sha(v) for name,v in body.items()})
    body["summary.json"]=pretty(summary)
    return body
