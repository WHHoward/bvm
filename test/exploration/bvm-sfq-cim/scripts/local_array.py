"""Registered C2 shared-write Local, driven by physical row-major programming."""
import json
from decimal import Decimal

from cim import check

LAYOUT = "C2_LOCAL4X4"
CASES = {
    "U0": ([0,0,0,0], "1111 0000 1111"),
    "DIAG": ([1,2,4,8], "1000 0100 0010 0001 1111 1010 0101 0000"),
    "U1": ([15]*4, "0000 1000 0100 0010 0001 1100 1010 1001 0110 0101 0011 1110 1101 1011 0111 1111 0000 1111"),
    "MIX": ([13,6,9,3], "0000 1000 0100 0010 0001 1011 1111 1111 0000 1111"),
}
TIMES = {"U0": (115,415), "DIAG": (515,1315), "U1": (115,1915), "MIX": (1015,2015)}


def config_for(case):
    first,stop = TIMES[case]
    return dict(CASE=case, LAYOUT=LAYOUT, DT_PS="0.01", WRITE_START_PS="15",
                FIRST_READ_PS=str(first), STOP_PS=str(stop), SJTL_COUNTS="1,2,1,1")


def validate(config):
    check(config["CASE"] in CASES and config == config_for(config["CASE"]), "unregistered Local condition")


def schedule(case):
    from shared_write import BUSES4
    weights, patterns = CASES[case]
    initial = int(case == "U1")
    state = [[initial]*4 for _ in range(4)]
    events = []

    def add(kind, label, amps, **extra):
        t = 15 + 100*len(events)
        events.append(dict(number=len(events)+1, kind=kind, label=label, start_ps=t, end_ps=t+100,
                           source_uA=amps, expected_rows=["".join(map(str,row)) for row in state],
                           pre_ps=[t-15,t-5], post_ps=[t+40,t+80], **extra))

    add("initialize", f"INIT{initial}", {n:400*(2*initial-1) for n in BUSES4 if not n.startswith("SE")})
    for r,w in enumerate(weights):
        for c in range(4):
            if not initial and w & (1<<c):
                state[r][c] = 1
                add("write", f"R{r}C{c}=1", {f"WL_R{r}":400, f"BL_C{c}":400})
    for x in patterns.split():
        counts = [sum(int(x[r])*state[r][c] for r in range(4)) for c in range(4)]
        add("read", x, {f"SE_R{r}":460 for r in range(4) if x[r]=="1"}, expected_counts=counts,
            expected_y=sum(w*int(b) for b,w in zip(x,weights)))
    return dict(unit="ps", interval="left_closed_right_open", row_weights=weights,
                zero_source_default_uA=0, events=events)


def add_chains(config, sources, lines, probe):
    """Replicate the actual 1211 template chain; the C2 front end supplies its MERGE nodes."""
    from cim import render_column
    files,_ = render_column(dict(WEIGHTS="1111",SELECTION="1111",PROBE_PROFILE="STANDARD",
                                 **{k:config[k] for k in ("SJTL_COUNTS","DT_PS","STOP_PS","FIRST_READ_PS","WRITE_START_PS")}))
    for name, data in files.items():
        if name.startswith("sources_frozen/") and "bvm_cell" not in name:
            check(name not in sources or sources[name]==data, "inconsistent downstream frozen source")
            sources[name] = data
    stages = [s.split() for s in files["deck.cir"].decode().splitlines() if s.startswith(("XSJTL","XCB","R_TERM"))]
    for c in range(4):
        for inst,a,b,value in stages:
            inst = f"{inst}_C{c}"
            a = f"{a}_C{c}"
            b = "0" if b=="0" else f"{b}_C{c}"
            lines.append(" ".join((inst,a,b,value)))
            devices = []
            if inst.startswith("XCB_3"):
                devices = [("BJ1","1","0"),("BJ2","2","3")]
            elif c==0 and inst.startswith("XCB"):
                devices = [("BJ2","2","3")]
            elif c==0 and inst.startswith("XSJTL"):
                devices = [("BJ1","1","0")]
            for dev,node1,node2 in devices:
                probe(f"P({dev}|{inst})", f"{node1}|{inst}", "0" if node2=="0" else f"{node2}|{inst}",inst+" "+dev)
        probe(f"V(OUT_C{c})",f"OUT_C{c}","0",f"C{c} column output")
