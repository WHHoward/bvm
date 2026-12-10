"""Check registered decks, pins, per-event expectations and PWL against the case specification."""
import csv
import json
from pathlib import Path
import sys

import yaml

STAGE = Path(__file__).resolve().parent
ROOT = STAGE.parents[2]
sys.path.insert(0, str(ROOT/"scripts"))
from cim import binaries, check, check_frozen

CELLS = [f"R{r}C{c}" for r in range(4) for c in range(4)]
POSITIONS = [0, 0, 3, 3, 12, 12, 15, 15, 5, 10]
PLUS_BITS = "1110101011"
ADDRESSES = "AABBCCDDEF"


def inspect(case):
    run = ROOT / "runs" / f"C2_SW4X4_{case}_A01"
    config, signals, frozen = check_frozen(run)
    selective = case.startswith("S_")
    initial = int(case in ("U1", "S_MINUS"))
    stop = 1515 if selective else 515
    events = json.loads((run/"event_schedule.json").read_text())["events"]
    nodes = {f"{pin}_{axis}{i}": [] for pin, axis in (("WL","R"),("BL","C"),("SE","R")) for i in range(4)}
    parts = (run/"deck.cir").read_text().splitlines()
    topology = []
    expected_probes = {}
    for cell in CELLS:
        r, c = cell[1], cell[3]
        bvm, qb = "XBVM_"+cell, "XBQ_"+cell
        sl, out = "SL_"+cell, "OUT_"+cell
        topology.extend([f"{bvm} WL_R{r} BL_C{c} SE_R{r} {sl} BVM", f"{qb} {sl} {out} BQ",
                         f"R_TERM_{cell} {out} 0 2"])
        def branch(sig, start, end):
            expected_probes[sig] = (start, end, {"I":"A","P":"rad","V":"V"}[sig[0]])
        branch(f"I(L_M2|{bvm})","2|"+bvm,"3|"+bvm)
        branch(f"P(B_JM1|{bvm})","2|"+bvm,"7|"+bvm)
        branch(f"P(B_JM2|{bvm})","3|"+bvm,"4|"+bvm)
        branch(f"P(BJ3|{qb})","4|"+qb,"0")
        branch(f"V({out})",out,"0")
        if cell == "R0C0":
            for dev, a, b in (("L_M1","7","0"),("L_M3","4","8"),("L_PM","8","0"),
                              ("B_JS1","5","6"),("B_JS2","9","10"),("B_SE","SE_R0","SE_IN"),
                              ("R_SE","SE_IN","14"),("L_SL","12",sl)):
                def endpoint(n):
                    return n if n in ("0", sl, "SE_R0") else n+"|"+bvm
                branch(f"{'P' if dev.startswith('B') else 'I'}({dev}|{bvm})",endpoint(a),endpoint(b))
    check([s for s in parts if s and s[0] not in ".*"] == topology, "topology difference")
    check([s for s in parts if s.startswith(".tran")] == [f".tran 0.01p {stop}p"], "tran")
    check([s[7:] for s in parts if s.startswith(".print ")] == signals, "prints")
    rows = list(csv.DictReader((run/"probe_manifest.csv").open()))
    check(len(signals) == len(set(signals)) == 88 and {p["signal"]:(p["positive_from"],p["negative_to"],p["unit"])
          for p in rows} == expected_probes, "endpoint or probe profile mismatch")

    state = [str(initial)]*16
    records = []
    check(len(events) == (15 if selective else 5), "event count")
    for i, event in enumerate(events):
        t = 15 + 100*i
        row_half, col_half = [], []
        if i == 0:
            label, kind, target = f"INIT{initial}", "initialize", CELLS
            amps = {n:400*(2*initial-1) for n in nodes if not n.startswith("SE")}
        elif selective and i <= 10:
            pos = POSITIONS[i-1]
            bit = int(PLUS_BITS[i-1]) ^ initial
            label, kind, target = ADDRESSES[i-1]+str(bit), "write", [CELLS[pos]]
            state[pos] = str(bit)
            r,c = divmod(pos,4)
            amps = {f"WL_R{r}":400*(2*bit-1), f"BL_C{c}":400*(2*bit-1)}
            row_half = [s for s in CELLS if s[1]==str(r) and s not in target]
            col_half = [s for s in CELLS if s[3]==str(c) and s not in target]
        else:
            r = i-(11 if selective else 1)
            label, kind = f"READ_R{r}", "read"
            target = [s for s in CELLS if s[1]==str(r)]
            amps = {f"SE_R{r}":460}
            check(event["read_window_ps"] == [t,t+100], "read window")
        expected = ["".join(state[k:k+4]) for k in range(0,16,4)]
        check([event[k] for k in ("kind","label","start_ps","expected_rows","source_uA","pre_ps","post_ps")] ==
              [kind,label,t,expected,amps,[t-15,t-5],[t+40,t+80]], "event mismatch")
        for node,amp in amps.items():
            end = t + (6 if kind=="read" else 10)
            nodes[node].extend([f"{t}p 0",f"{t+1}p {amp}u",f"{end}p {amp}u",f"{end+1}p 0"])
        unselected = [s for s in CELLS if s not in target+row_half+col_half]
        records.append([run.name,i,kind,label,t,t-15,t-5,t+40,t+80,
                        t if kind=="read" else "", t+100 if kind=="read" else "", "/".join(expected),
                        " ".join(target)," ".join(row_half)," ".join(col_half)," ".join(unselected)])
    pwls = {f"I_{n} 0 {n} PWL("+" ".join(["0 0",*points,f"{stop}p 0"])+")" for n,points in nodes.items()}
    actual = (run/"stimulus.inc").read_text().splitlines()
    check(len(actual)==12 and set(actual)==pwls, "PWL")
    check("".join(state) == {"U0":"0"*16,"U1":"1"*16,"S_PLUS":"1000010000100000",
                            "S_MINUS":"0111101111011111"}[case], "final expected map")
    return records


if __name__ == "__main__":
    binaries()
    rows = [row for case in ("U0","U1","S_PLUS","S_MINUS") for row in inspect(case)]
    columns = "run_id event_number kind label start_ps pre_start_ps pre_end_ps post_start_ps post_end_ps read_start_ps read_end_ps expected_rows target row_half col_half unselected".split()
    index = STAGE/"EVENT_INDEX.csv"
    if not index.exists():
        with index.open("x",newline="") as stream:
            writer = csv.writer(stream,lineterminator="\n")
            writer.writerows([columns,*rows])
    with index.open() as stream:
        check(list(csv.reader(stream)) == [columns,*[list(map(str,row)) for row in rows]], "event index")
    print("PASS: 4 decks, 40 events, 12 shared buses, 16 independent outputs, 88 probe endpoints per deck")
