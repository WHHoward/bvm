"""Recompute descriptive table from the immutable raw in a second code path."""
import math
from pathlib import Path
import sys

import numpy as np
import pandas as pd

STAGE = Path(__file__).resolve().parent
ROOT = STAGE.parents[2]
sys.path.insert(0, str(ROOT/"scripts"))
from cim import check, load, sha


def audit(run):
    manifest = load(run/"manifest.json")
    stats = pd.read_csv(run/"window_stats.csv", float_precision="round_trip")
    raw = pd.read_csv(run/"raw.csv", float_precision="round_trip")
    digest = sha(run/"raw.csv")
    check(set(stats.raw_sha256) == {manifest["raw"]["sha256"]} == {digest}, "raw provenance")
    check(sha(run/"window_stats.csv")==manifest["window_statistics"]["sha256"], "metric digest")
    check(not stats.duplicated(["event_number","window","signal","metric"]).any(), "duplicate metric")
    events = manifest["event_schedule"]["events"]
    duration = 100
    count = 0
    for i,event in enumerate(events,1):
        t = event["start_ps"]
        main = "read" if event["kind"]=="read" else "event"
        for name, bounds in (("pre",event["pre_ps"]),("post",event["post_ps"]),(main,[t,t+duration])):
            a,b = bounds
            frame = raw[(raw.time >= a/1e12) & (raw.time < b/1e12)]
            group = stats[(stats.event_number==i)&(stats.window==name)]
            # All 16 cells, including three unselected rows in each read slot.
            expected_count = 80 if name in ("pre","post") else (124 if main=="read" else 76)
            check(len(group)==expected_count and len(set(group.cell))==16, "metric coverage")
            check(set(group.kind)=={event["kind"]} and set(group.label)=={event["label"]}, "event mapping")
            for row in group.itertuples():
                v = frame[row.signal]
                check(row.samples == len(v) and row.first_sample_s == frame.time.iloc[0] and
                      row.last_sample_s == frame.time.iloc[-1], "sample support")
                if row.metric=="voltage_area_over_phi0":
                    trapezoid = getattr(np, "trapezoid", None) or np.trapz
                    ref = trapezoid(v, x=frame.time)/2.067833831170082e-15
                elif row.metric=="delta":
                    ref = (v.iloc[-1]-v.iloc[0])/math.tau
                elif row.metric=="span":
                    ref = (v.max()-v.min())/math.tau
                elif row.metric=="peak_abs":
                    ref = max(abs(v.min()),abs(v.max()))
                else:
                    check(row.metric in ("mean","min","max"),"unknown metric")
                    ref = getattr(v,row.metric)()
                check(math.isfinite(row.value) and math.isclose(row.value,ref,rel_tol=1e-12,abs_tol=1e-18),
                      f"statistic mismatch {row.signal} {row.metric}")
            count += len(group)
    check(count==len(stats), "extra statistics")
    return count


if __name__ == "__main__":
    for case in ("U0","U1","S_PLUS","S_MINUS"):
        run = ROOT/"runs"/f"C2_SW4X4_{case}_A01"
        print(run.name, audit(run))
