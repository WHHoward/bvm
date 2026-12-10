"""Sample-only window arithmetic for the C2 shared-write 4x4 batch."""
import csv
import math

import numpy as np
import pandas as pd

from cim import check, sha

PHI0 = 2.067833831170082e-15  # V s, include/JoSIM/Constants.hpp


def extract(run, schedule, raw_sha):
    frame = pd.read_csv(run / "raw.csv", float_precision="round_trip")
    time = frame["time"].to_numpy()
    path = run / "window_stats.csv"
    rows = 0
    with path.open("x", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("raw_sha256", "event_number", "kind", "label", "cell", "window",
                         "start_ps", "stop_ps_exclusive", "samples", "first_sample_s", "last_sample_s",
                         "signal", "metric", "unit", "value"))
        for number, event in enumerate(schedule["events"], 1):
            t = event["start_ps"]
            bounds = {"pre": event["pre_ps"], "post": event["post_ps"], "event": [t, t+100]}
            if event["kind"] == "read":
                bounds["read"] = bounds.pop("event")
            for window, (a, b) in bounds.items():
                lo, hi = time.searchsorted([a/1e12, b/1e12])
                ts = time[lo:hi]
                check(len(ts) >= 2, "empty window")
                def emit(signal, metric, unit, value):
                    nonlocal rows
                    writer.writerow((raw_sha, number, event["kind"], event["label"], cell, window, a, b,
                                     len(ts), ts[0], ts[-1], signal, metric, unit, value))
                    rows += 1

                def values(signal):
                    return frame[signal].to_numpy()[lo:hi]

                for r in range(4):
                    for c in range(4):
                        cell = f"R{r}C{c}"
                        bvm = "XBVM_"+cell
                        if window in ("pre", "post"):
                            signal = f"I(L_M2|{bvm})"
                            emit(signal, "mean", "A", values(signal).mean())
                        # Pre/post also describe phase motion during the hold windows.
                        phases = [f"P({dev}|{bvm})" for dev in ("B_JM1", "B_JM2")]
                        if cell == "R0C0" and window in ("read", "event"):
                            phases += [f"P({dev}|{bvm})" for dev in ("B_JS1", "B_JS2", "B_SE")]
                            for dev in ("R_SE", "L_SL"):
                                signal = f"I({dev}|{bvm})"
                                v = values(signal)
                                for metric, value in (("min", v.min()), ("max", v.max()), ("peak_abs", np.abs(v).max())):
                                    emit(signal, metric, "A", value)
                        if window == "read":
                            phases.append(f"P(BJ3|XBQ_{cell})")
                            signal = f"V(OUT_{cell})"
                            v = values(signal)
                            area = np.sum((v[:-1]+v[1:]) * 0.5 * np.diff(ts))
                            emit(signal, "voltage_area_over_phi0", "Phi0", area / PHI0)
                        for signal in phases:
                            v = values(signal)
                            emit(signal, "delta", "turn", (v[-1]-v[0])/(2*math.pi))
                            emit(signal, "span", "turn", np.ptp(v)/(2*math.pi))
    return {"file": path.name, "rows": rows, "sha256": sha(path), "raw_sha256": raw_sha,
            "phi0_Vs": PHI0, "phase": "unwrapped stored rad / (2*pi); span = (max-min)/(2*pi)",
            "integration": "trapezoids between stored samples in [a,b); no endpoint padding"}
