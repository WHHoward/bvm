#!/usr/bin/env python3
"""Render, seal, and execute one manual CIM column case."""
import argparse
import csv
from datetime import datetime
from decimal import Decimal
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.parent.parent.parent
SOURCE = ROOT / "template/SOURCE_MANIFEST.json"
V9_TEMPLATE = REPO / "test/exploration/sfq_clock_two_read_v1/template"
V9_BVM = V9_TEMPLATE / "sources_frozen/01_bvm_cell_0923.cir"
ZONE = ZoneInfo("Asia/Shanghai")
ENV_KEYS = ("WEIGHTS", "SELECTION", "SJTL_COUNTS", "WRITE_START_PS", "FIRST_READ_PS",
            "DT_PS", "STOP_PS", "PROBE_PROFILE")
MULTI_KEYS = ("READ_INTERVAL_PS", "SELECTION_SEQUENCE")
ARRAY_LAYOUT = "E3_4X4"
ARRAY_KEYS = ("LAYOUT", "ROW_SE_UA")
SHARED_ROW_LAYOUT = "E3_SE_ONLY_SHARED_1X4"
SE_NETWORK_KEY = "SE_NETWORK_VARIANT"
SE_NETWORK_ROOT = ROOT / "experiments/E3_local_array/04_SE_Only_Shared_Row"
SE_NETWORK_CHANGES = {
    "L1": (("L_PSE", "0.5P", "2P"),),
    "L2": (("L_PSE", "0.5P", "5P"),),
    "J1": (("B_SE", "area=1.0", "area=0.8"),),
    "J2": (("B_SE", "area=1.0", "area=1.2"),),
    "D1": (("R_BSE", "15", "5"),),
    "D2": (("R_BSE", "15", "30"),),
    "R1": (("R_SE", "20.0", "40"),),
    "C1": (("B_SE", "area=1.0", "area=1.2"), ("L_PSE", "0.5P", "5P")),
    "C2": (("R_BSE", "15", "5"), ("L_PSE", "0.5P", "5P")),
    "C3": (("B_SE", "area=1.0", "area=0.8"), ("L_PSE", "0.5P", "5P")),
}
SHARED_ROW_KEYS = ("SE_ROW_CURRENT", "SE_PULSE_PROFILE")
SHARED_ROW_PULSES = {"P1": ("420", 9), "P2": ("440", 5), "SILENT": ("0", None)}
CURRENT_MARGIN_PROFILE = "P2_MARGIN"
FINAL_SELECTION_PROFILE = "P2_FINAL"
CONTINUOUS_PROFILE = "P2_CONTINUOUS"
REWRITE_PROFILE = "P2_REWRITE"
SHARED_ROW_TIMELINES = {CONTINUOUS_PROFILE, REWRITE_PROFILE}
SHARED_ROW_EVENT_KEYS = ("READ_SEQUENCE", "ROUNDS", "WEIGHT_SEQUENCE", "WRITE_INTERVAL_PS")
GATING_LAYOUT = "E1_READ_GATING"
GATING_KEYS = ("BVM_VARIANT", "WL_READ", "SE_READ")
READ_JUNCTION_KEY = "READ_JUNCTION_VARIANT"
READ_JUNCTION_SOURCES = ROOT / "experiments/E1_weight_resident/04_Read_Junction_Optimization/sources"
READ_JUNCTION_AREAS = {"B1": ("0.80", "0.80"), "B2": ("0.85", "0.74"), "B3": ("0.74", "0.85")}
SE_READ_HOLD_KEY = "SE_READ_HOLD_PS"
SE_READ_HOLD_OPTIONS = {"3", "5", "7"}
DEFAULT_PULSE_HOLD_PS = 9
GATING_AMPLITUDES = ("WL_READ_AMPLITUDE", "SE_READ_AMPLITUDE") # microamps
RUN_ID = re.compile(
    r"(?:C2_LOCAL4X4_(?:U[01]|DIAG|MIX)|C2_SW4X4_(?:U[01]|S_PLUS|S_MINUS)|C2_SW2X4_(?:S00|S11|W01|W10|W00|W11|P_PLUS|P_MINUS)|(?:SJTL[0-9-]+_W[01]{4}|E3_SJTL[0-9-]+_W[0-9]{1,2}(?:-[0-9]{1,2}){3})_"
    r"(?:X[01]{4}|R[0-9]+(?:p[0-9]+)?_N[0-9]+_S[0-9a-f]{12})(?:_SE[1-9][0-9]*)?"
    r"|E3_SHARED1X4_(?:4JJ|5JJ)_(?:P1|P2|SILENT)_W[01]{4}"
    r"|E3_SHARED1X4_5JJ_(?:L[12]|J[12]|D[12]|R1|C[123])_P2_W[01]{4}"
    r"|E3_SHARED1X4_5JJ_(?:V9|L2|C[123])_P2_SE(?:420|440|460)_W[01]{4}"
    r"|E3_SHARED1X4_(?:4JJ|5JJ_V9|5JJ_C2)_FINAL_SE(?:420|440|460|480|500|520)_W[01]{4}"
    r"|E3_SHARED1X4_5JJ_(?:V9|C[12])_P2_SE(?:440|460)_(?:CONT_W[01]{4}|REWRITE)_S[0-9a-f]{12}"
    r"|E1_GATING_5JJ_W[01]_WL0_SE1_WLA100_SEA(?:90|95|100|105|110|115|120|125|130)_SEH[579]_SESRC"
    r"|E1_GATING_5JJ_C[12]_W[01]_WL0_SE1_WLA100_SEA(?:100|105|115|130)_SEH5_SESRC"
    r"|E1_GATING_(?:4JJ(?:_B[123])?|5JJ)_W[01]_WL[01]_SE[01](?:_WLA[0-9]+(?:p[0-9]+)?_SEA[0-9]+(?:p[0-9]+)?)?(?:_SEH[357])?)_A[0-9]{2,}"
)
FIELDS = ("signal", "positive_from", "negative_to", "unit", "role")
FOCUS = [*(f"I(L3|XBQ_{i})" for i in range(4)), "V(OUT)"]
GATING_FOCUS = ["I(R_WL|XBVM_0)", "I(R_SE|XBVM_0)", "I(L_M2|XBVM_0)",
                "I(L_SL|XBVM_0)", "I(L3|XBQ_0)", "V(OUT)"]
ATTEMPT_SCRIPT = ('#!/usr/bin/env bash\nset -euo pipefail\n'
                  'here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"\n'
                  'exec bash "$here/../../run.sh" --execute "${here##*/}"\n')


def check(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load(path):
    return json.loads(path.read_text())


def write(path, data):
    with path.open("x") as stream:
        json.dump(data, stream, indent=2)
        stream.write("\n")


def read_schedule(config):
    first = Decimal(config["FIRST_READ_PS"])
    if "SELECTION" in config:
        return [(first, config["SELECTION"])]
    interval = Decimal(config["READ_INTERVAL_PS"])
    return [(first + index * interval, selection)
            for index, selection in enumerate(config["SELECTION_SEQUENCE"].split(","))]


def read_windows(config):
    schedule = read_schedule(config)
    ends = [start for start, _ in schedule[1:]] + [Decimal(config["STOP_PS"])]
    return {"unit": "ps", "window_interval": "left_closed_right_open",
            "rounds": [{"round": index, "selection": selection, "source_start_ps": float(start),
                        "window_ps": [float(start), float(end)],
                        "selected_cells": [f"C{i}" for i, bit in enumerate(selection) if bit == "1"]}
                       for index, ((start, selection), end) in enumerate(zip(schedule, ends, strict=True), 1)]}


def validate_column_inputs(config):
    required = set(ENV_KEYS) - {"SELECTION"}
    check(required.issubset(config), f"missing settings: {sorted(required - config.keys())}")
    mode = set(config) - required - set(ARRAY_KEYS)
    check(mode in ({"SELECTION"}, set(MULTI_KEYS)),
          "set either SELECTION or READ_INTERVAL_PS with SELECTION_SEQUENCE")
    if "LAYOUT" in config:
        check(config["LAYOUT"] == ARRAY_LAYOUT, "unsupported LAYOUT")
        check(re.fullmatch(r"[0-9]{1,2}(,[0-9]{1,2}){3}", config["WEIGHTS"])
              and all(int(w) < 16 for w in config["WEIGHTS"].split(",")),
              "E3 WEIGHTS must contain four decimal values from 0 to 15")
        check(config["PROBE_PROFILE"] == "STANDARD", "E3 requires the STANDARD array probes")
    else:
        check(re.fullmatch(r"[01]{4}", config["WEIGHTS"]), "WEIGHTS must contain four bits")
    if "ROW_SE_UA" in config:
        check(config.get("LAYOUT") == ARRAY_LAYOUT and re.fullmatch(r"[1-9][0-9]*", config["ROW_SE_UA"]),
              "ROW_SE_UA requires LAYOUT=E3_4X4 and a positive integer row-source amplitude")
    if "SELECTION" in config:
        check(re.fullmatch(r"[01]{4}", config["SELECTION"]), "SELECTION must contain four bits")
    else:
        check(re.fullmatch(r"[01]{4}(,[01]{4})*", config["SELECTION_SEQUENCE"]), "invalid SELECTION_SEQUENCE")
        check(re.fullmatch(r"\d+(?:\.\d+)?", config["READ_INTERVAL_PS"])
              and Decimal(config["READ_INTERVAL_PS"]) > 11, "READ_INTERVAL_PS must exceed the 11 ps read pulse")
    check(re.fullmatch(r"[1-9][0-9]*(,[1-9][0-9]*){3}", config["SJTL_COUNTS"]), "invalid sJTL counts")
    check(config["PROBE_PROFILE"] in {"STANDARD", "DEBUG"}, "invalid probe profile")


def read_config(path):
    config = {}
    for line in path.read_text().splitlines():
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        key, value = line.split("=", 1)
        keys = ("CASE", *ENV_KEYS, *MULTI_KEYS, *ARRAY_KEYS, *GATING_KEYS, *GATING_AMPLITUDES,
                READ_JUNCTION_KEY, SE_READ_HOLD_KEY, *SHARED_ROW_KEYS, *SHARED_ROW_EVENT_KEYS, SE_NETWORK_KEY)
        check(key in keys and key not in config and value,
              f"invalid or duplicate setting {key}")
        config[key] = value
    if config.get("LAYOUT") == "C2_LOCAL4X4":
        from local_array import validate
        validate(config)
        return config
    if config.get("LAYOUT") in ("C2_SHARED_WRITE_2X4", "C2_SHARED_WRITE_4X4"):
        from shared_write import validate
        validate(config)
        return config
    check("CASE" not in config, "CASE requires the shared-write layout")
    if config.get("LAYOUT") == SHARED_ROW_LAYOUT:
        required = (set(ENV_KEYS) - {"SELECTION", "SJTL_COUNTS"}) | {
            "LAYOUT", "BVM_VARIANT", *SHARED_ROW_KEYS}
        mode = config.get("SE_PULSE_PROFILE")
        if mode == CONTINUOUS_PROFILE:
            required.update(("READ_INTERVAL_PS", "READ_SEQUENCE", "ROUNDS"))
        elif mode == REWRITE_PROFILE:
            required.remove("WEIGHTS")
            required.update(("READ_INTERVAL_PS", "WEIGHT_SEQUENCE", "WRITE_INTERVAL_PS"))
        check(required <= set(config) <= required | {SE_NETWORK_KEY}, "unexpected or missing shared-row settings")
        check(config["BVM_VARIANT"] in {"4JJ", "5JJ"} and config["PROBE_PROFILE"] == "STANDARD",
              "shared-row baseline needs a frozen BVM variant and STANDARD probes")
        if mode in SHARED_ROW_TIMELINES:
            validate_shared_row_timeline(config)
        elif mode == FINAL_SELECTION_PROFILE:
            variant = config.get(SE_NETWORK_KEY)
            check(variant is None or (variant == "C2" and config["BVM_VARIANT"] == "5JJ"),
                  "final selection requires the original 4JJ, original V9 5JJ or frozen C2")
            check(config["SE_ROW_CURRENT"] in {"420", "440", "460", "480", "500", "520"}
                  and config["WEIGHTS"] in {"0000", "1000", "1100", "1110", "1111"},
                  "unregistered final-selection current or weight")
        elif mode == CURRENT_MARGIN_PROFILE:
            current = config["SE_ROW_CURRENT"]
            variant = config.get(SE_NETWORK_KEY)
            check(config["BVM_VARIANT"] == "5JJ" and variant in {None, "L2", "C1", "C2", "C3"}
                  and current in {"420", "440", "460"}, "invalid frozen version or current for P2 margin")
            check(current != "440" or variant is not None, "original V9 already has a 440 uA baseline")
            weights = {"1100"} if current == "440" else {"0000", "1000", "1100", "1110", "1111"}
            check(config["WEIGHTS"] in weights, "unregistered shared-row weight")
        else:
            check(mode in SHARED_ROW_PULSES and config["SE_ROW_CURRENT"] == SHARED_ROW_PULSES[mode][0],
                  "invalid shared-row profile/current combination")
            weights = {"1010"} if mode == "SILENT" else {"0000", "1000", "1100", "1010", "1110", "1111"}
            if SE_NETWORK_KEY in config:
                check(config[SE_NETWORK_KEY] in SE_NETWORK_CHANGES and config["BVM_VARIANT"] == "5JJ" and mode == "P2",
                      "SE network candidate requires frozen 5JJ/P2 and a registered version")
                weights = {"0000", "1000", "1110", "1111"}
            check(config["WEIGHTS"] in weights, "unregistered shared-row weight")
    elif config.get("LAYOUT") == GATING_LAYOUT:
        required = (set(ENV_KEYS) - {"SELECTION", "SJTL_COUNTS"}) | {"LAYOUT", *GATING_KEYS}
        check(required <= set(config) <= required.union(
              GATING_AMPLITUDES, {READ_JUNCTION_KEY, SE_READ_HOLD_KEY, SE_NETWORK_KEY}),
              "unexpected or missing single-cell gating settings")
        if SE_NETWORK_KEY in config:
            check(config[SE_NETWORK_KEY] in {"C1", "C2"} and config["BVM_VARIANT"] == "5JJ"
                  and config["PROBE_PROFILE"] == "SE_SOURCE"
                  and config["WL_READ"] == "0" and config["SE_READ"] == "1"
                  and config.get(SE_READ_HOLD_KEY) == "5"
                  and config.get("WL_READ_AMPLITUDE", "100") == "100"
                  and config.get("SE_READ_AMPLITUDE") in {"100", "105", "115", "130"},
                  "optimized single-cell comparison requires a registered C1/C2 SE-only case")
        if READ_JUNCTION_KEY in config:
            check(config["BVM_VARIANT"] == "4JJ" and config[READ_JUNCTION_KEY] in READ_JUNCTION_AREAS,
                  "READ_JUNCTION_VARIANT requires 4JJ and one of B1, B2, B3")
        if SE_READ_HOLD_KEY in config:
            check(config[SE_READ_HOLD_KEY] in SE_READ_HOLD_OPTIONS, "SE_READ_HOLD_PS must be 3, 5, or 7")
        for key in GATING_AMPLITUDES:
            if key in config:
                check(re.fullmatch(r"[0-9]+(?:[.][0-9]+)?", config[key]) and Decimal(config[key]) > 0,
                      f"{key} must be a positive amplitude in microamps")
        if config["PROBE_PROFILE"] == "SE_SOURCE":
            check(config["BVM_VARIANT"] == "5JJ" and config["WL_READ"] == "0" and config["SE_READ"] == "1"
                  and config.get(SE_READ_HOLD_KEY, "9") in {"5", "7", "9"}, "SE_SOURCE requires frozen 5JJ SE-only with 5/7/9 ps hold")
        else:
            check(config["BVM_VARIANT"] in {"4JJ", "5JJ"} and config["PROBE_PROFILE"] == "STANDARD",
                  "E1 gating requires a frozen 4JJ or 5JJ BVM and the STANDARD profile")
        check(all(config[key] in {"0", "1"} for key in ("WEIGHTS", "WL_READ", "SE_READ")),
              "E1 gating requires one bit each for WEIGHTS, WL_READ, SE_READ")
    else:
        check(not any(key in config for key in (*GATING_AMPLITUDES, READ_JUNCTION_KEY, SE_READ_HOLD_KEY,
                                                *SHARED_ROW_KEYS, *SHARED_ROW_EVENT_KEYS, SE_NETWORK_KEY)),
              "read overrides are only supported for single-cell gating")
        validate_column_inputs(config)
    for key in ("WRITE_START_PS", "FIRST_READ_PS", "DT_PS", "STOP_PS"):
        check(re.fullmatch(r"\d+(?:\.\d+)?", config[key]), f"invalid numeric setting {key}")
    w, r, dt, stop = (Decimal(config[key]) for key in ("WRITE_START_PS", "FIRST_READ_PS", "DT_PS", "STOP_PS"))
    last_start = read_schedule(config)[-1][0] if "SELECTION_SEQUENCE" in config else r
    pulse_length = 11
    if config.get("SE_PULSE_PROFILE") in SHARED_ROW_TIMELINES:
        _, reads = shared_row_schedule(config)
        last_start = reads[-1][0]
        pulse_length = 7
        if config["SE_PULSE_PROFILE"] == REWRITE_PROFILE:
            period = Decimal(config["WRITE_INTERVAL_PS"])
            check(r + Decimal(config["READ_INTERVAL_PS"]) + pulse_length < period
                  and period * len(config["WEIGHT_SEQUENCE"].split(",")) == stop,
                  "each rewrite stage must contain two complete reads and the full schedule")
    check(w > 0 and w + 11 < r and last_start + pulse_length < stop and 0 < dt < 1,
          "overlapping pulses, insufficient stop time, or invalid step")
    return config


def run_name(config, attempt):
    check(re.fullmatch(r"A[0-9]{2,}", attempt), "attempt must be A01, A02, ...")
    if config.get("LAYOUT") == "C2_LOCAL4X4":
        return f"C2_LOCAL4X4_{config['CASE']}_{attempt}"
    if config.get("LAYOUT") == "C2_SHARED_WRITE_4X4":
        return f"C2_SW4X4_{config['CASE']}_{attempt}"
    if config.get("LAYOUT") == "C2_SHARED_WRITE_2X4":
        return f"C2_SW2X4_{config['CASE']}_{attempt}"
    if config.get("LAYOUT") == SHARED_ROW_LAYOUT:
        if config["SE_PULSE_PROFILE"] == FINAL_SELECTION_PROFILE:
            version = "4JJ" if config["BVM_VARIANT"] == "4JJ" else f"5JJ_{config.get(SE_NETWORK_KEY, 'V9')}"
            return f"E3_SHARED1X4_{version}_FINAL_SE{config['SE_ROW_CURRENT']}_W{config['WEIGHTS']}_{attempt}"
        if config["SE_PULSE_PROFILE"] in SHARED_ROW_TIMELINES:
            version = config.get(SE_NETWORK_KEY, "V9")
            mode = f"CONT_W{config['WEIGHTS']}" if config["SE_PULSE_PROFILE"] == CONTINUOUS_PROFILE else "REWRITE"
            signature = hashlib.sha256(encode_config(config).encode()).hexdigest()[:12]
            return (f"E3_SHARED1X4_5JJ_{version}_P2_SE{config['SE_ROW_CURRENT']}"
                    f"_{mode}_S{signature}_{attempt}")
        if config["SE_PULSE_PROFILE"] == CURRENT_MARGIN_PROFILE:
            version = config.get(SE_NETWORK_KEY, "V9")
            return (f"E3_SHARED1X4_5JJ_{version}_P2_SE{config['SE_ROW_CURRENT']}"
                    f"_W{config['WEIGHTS']}_{attempt}")
        label = config["BVM_VARIANT"]
        if SE_NETWORK_KEY in config:
            label += "_" + config[SE_NETWORK_KEY]
        return f"E3_SHARED1X4_{label}_{config['SE_PULSE_PROFILE']}_W{config['WEIGHTS']}_{attempt}"
    if config.get("LAYOUT") == GATING_LAYOUT:
        suffix = ""
        if any(key in config for key in GATING_AMPLITUDES):
            wl, se = [format(Decimal(config.get(key, "100")).normalize(), "f").replace(".", "p")
                      for key in GATING_AMPLITUDES]
            suffix = f"_WLA{wl}_SEA{se}"
        if SE_READ_HOLD_KEY in config:
            suffix += f"_SEH{config[SE_READ_HOLD_KEY]}"
        if config["PROBE_PROFILE"] == "SE_SOURCE":
            if SE_READ_HOLD_KEY not in config:
                suffix += "_SEH9"
            suffix += "_SESRC"
        variant = config["BVM_VARIANT"]
        if READ_JUNCTION_KEY in config:
            variant += "_" + config[READ_JUNCTION_KEY]
        if SE_NETWORK_KEY in config:
            variant += "_" + config[SE_NETWORK_KEY]
        return (f"E1_GATING_{variant}_W{config['WEIGHTS']}"
                f"_WL{config['WL_READ']}_SE{config['SE_READ']}{suffix}_{attempt}")
    counts = config["SJTL_COUNTS"].split(",")
    pattern = ("" if all(len(n) == 1 for n in counts) else "-").join(counts)
    if "SELECTION" in config:
        suffix = f"X{config['SELECTION']}"
    else:
        interval = format(Decimal(config["READ_INTERVAL_PS"]).normalize(), "f").replace(".", "p")
        sequence = config["SELECTION_SEQUENCE"]
        digest = hashlib.sha256(sequence.encode()).hexdigest()[:12]
        suffix = f"R{interval}_N{sequence.count(',') + 1}_S{digest}"
    prefix = "E3_" if "LAYOUT" in config else ""
    weights = config["WEIGHTS"].replace(",", "-")
    if "ROW_SE_UA" in config:
        suffix += f"_SE{config['ROW_SE_UA']}"
    return f"{prefix}SJTL{pattern}_W{weights}_{suffix}_{attempt}"


def pwl(pin, i, pulses, stop, *, hold_ps=DEFAULT_PULSE_HOLD_PS):
    points = ["0 0"]
    for start, amp in pulses:
        points.extend(f"{start + offset:f}p {value}" for offset, value in ((0, "0"), (1, amp), (1 + hold_ps, amp), (2 + hold_ps, "0")))
    return f"I_{pin}_{i} 0 {pin}_{i} PWL({' '.join(points)} {stop:f}p 0)"


def encode_config(config):
    return "".join(f"{key}={config[key]}\n"
                   for key in (*ENV_KEYS, *MULTI_KEYS, *ARRAY_KEYS, *GATING_KEYS, *GATING_AMPLITUDES,
                               READ_JUNCTION_KEY, SE_READ_HOLD_KEY, *SHARED_ROW_KEYS, SE_NETWORK_KEY,
                               *SHARED_ROW_EVENT_KEYS) if key in config)


def encode_probes(probes):
    manifest = io.StringIO()
    writer = csv.DictWriter(manifest, FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(probes)
    return manifest.getvalue()


def render_column(config):
    source = load(SOURCE)
    check(all(sha(ROOT / name) == digest for name, digest in source["template_files"].items()), "template hash mismatch")
    counts = [int(n) for n in config["SJTL_COUNTS"].split(",")]
    template = ROOT / "template"
    deck = (template / "column_base.cir").read_text().splitlines()
    body = [line for line in deck if line and not line.startswith(("*", ".tran", ".print", ".end"))]
    with (template / "probes_debug.csv").open(newline="") as stream:
        probes = list(csv.DictReader(stream))
    check(len(probes) == 98, "phase 1 probe basis mismatch")
    extras = []
    for i, count in enumerate(counts):
        if count == 1:
            continue
        merge, link, mid = f"MERGE_{i}", f"LINK_{i}", f"SJTL_MID_{i}"
        idx = body.index(f"XSJTL_{i} {merge} {link} sJTL")
        chain = [f"XSJTL_{i} {merge} {mid} sJTL"]
        original_exit = next(p for p in probes if p["signal"] == f"I(L2|XSJTL_{i})")
        original_exit.update(negative_to=mid, role=f"C{i} first sJTL output to second stage")
        for stage in range(2, count + 1):
            inst = f"XSJTL_{i}_S{stage}"
            dest = link if stage == count else f"SJTL_MID_{i}_S{stage}"
            chain.append(f"{inst} {mid} {dest} sJTL")
            for signal, a, b, unit, role in (
                (f"I(L1|{inst})", mid, f"1|{inst}", "A", "input current"),
                (f"I(L2|{inst})", f"1|{inst}", dest, "A", "output current"),
                (f"V({mid})", mid, "0", "V", "input voltage"),
                (f"V(BJ1|{inst})", f"1|{inst}", "0", "V", "BJ1 voltage"),
                (f"P(BJ1|{inst})", f"1|{inst}", "0", "rad", "BJ1 phase"),
            ):
                extras.append(dict(zip(FIELDS, (signal, a, b, unit, f"C{i} sJTL {stage} {role}"), strict=True)))
            mid = dest
        body[idx:idx+1] = chain
    probes.extend(extras)
    if config["PROBE_PROFILE"] == "STANDARD":
        selected = set(FOCUS) | {"I(R_TERM)"}
        for i in range(4):
            selected.update((f"I(R_SE|XBVM_{i})", f"I(L_M2|XBVM_{i})", f"V(MERGE_{i})",
                             f"P(BJ1|XSJTL_{i})", f"P(BJ2|XCB_{i})"))
            selected.update(f"P(BJ1|XSJTL_{i}_S{s})" for s in range(2, counts[i] + 1))
        probes = [p for p in probes if p["signal"] in selected]
        check({p["signal"] for p in probes} == selected, "STANDARD probe missing")
    signals = [p["signal"] for p in probes]
    check(len(set(signals)) == len(signals) and set(FOCUS).issubset(signals), "invalid probe set")
    w, stop = (Decimal(config[key]) for key in ("WRITE_START_PS", "STOP_PS"))
    schedule = read_schedule(config)
    stimulus = []
    for i, weight in enumerate(config["WEIGHTS"]):
        write_pulse = [(w, "100u" if weight == "1" else "-100u")]
        read_pulse = [(start, "100u") for start, selection in schedule if selection[i] == "1"]
        for pin, pulses in (("WL", write_pulse + read_pulse), ("BL", write_pulse), ("SE", read_pulse)):
            stimulus.append(pwl(pin, i, pulses, stop))
    multi = "SELECTION_SEQUENCE" in config
    title = "* CIM E2 column continuous read" if multi else "* CIM E2 column single read"
    rendered = {
        "deck.cir": "\n".join([title, *body, f".tran {config['DT_PS']}p {stop:f}p",
                               *(f".print {name}" for name in signals), ".end", ""]),
        "stimulus.inc": "\n".join(stimulus) + "\n",
        "probe_manifest.csv": encode_probes(probes),
        "config.snapshot.env": encode_config(config),
        "plot_signals.txt": "\n".join(FOCUS) + "\n",
        "run.sh": ATTEMPT_SCRIPT,
    }
    if multi:
        rendered["read_windows.json"] = json.dumps(read_windows(config), indent=2) + "\n"
    files = {f"template/{entry['snapshot']}": entry for entry in source["executed_sources"]}
    return {**{name: value.encode() for name, value in rendered.items()},
            **{entry["snapshot"]: (ROOT / name).read_bytes() for name, entry in files.items()}}, signals


def render_array(config):
    weights = [int(value) for value in config["WEIGHTS"].split(",")]
    row_se = config.get("ROW_SE_UA")
    column_config = {key: value for key, value in config.items() if key not in ARRAY_KEYS}
    columns = []
    for bit in range(4):
        bits = "".join(str((weight >> bit) & 1) for weight in weights)
        files, _ = render_column(dict(column_config, WEIGHTS=bits))
        columns.append(files)

    first_deck = columns[0]["deck.cir"].decode().splitlines()
    includes = [line for line in first_deck if line.startswith(".include ")]
    body, stimulus, probes = [], [], []
    se_probes = []
    for col, files in enumerate(columns):
        def in_column(name):
            return name if name == "0" else f"{name}_C{col}"

        for line in files["deck.cir"].decode().splitlines():
            if not line or line.startswith(("*", ".include ", ".tran ", ".print ")) or line == ".end":
                continue
            name, *nodes, model = line.split()
            check(name.startswith(("X", "R")), f"unsupported E2 column element: {name}")
            ports = list(map(in_column, nodes))
            if row_se and model == "BVM":
                row = name.removeprefix("XBVM_")
                ports[2] = f"SE_R{row}"
            body.append(" ".join((in_column(name), *ports, model)))
        for line in files["stimulus.inc"].decode().splitlines():
            source, ground, node, pulse = line.split(maxsplit=3)
            if not (row_se and source.startswith("I_SE_")):
                stimulus.append(f"{in_column(source)} {ground} {in_column(node)} {pulse}")
        for probe in csv.DictReader(io.StringIO(files["probe_manifest.csv"].decode())):
            signal = probe["signal"]
            if signal.startswith(("I(L_M2|", "I(L3|", "V(MERGE_")) or signal == "V(OUT)":
                expr, arg = signal[:-1].split("(")
                role = f"C{col} {probe['role']}"
                if arg != "OUT":
                    row = arg.rsplit("_", 1)[1]
                    role = f"R{row}C{col} {probe['role'].split(' ', 1)[1]}"
                probes.append(dict(probe, signal=f"{expr}({in_column(arg)})",
                                   positive_from=in_column(probe["positive_from"]),
                                   negative_to=in_column(probe["negative_to"]),
                                   role=role))
            if row_se and signal.startswith("I(R_SE|"):
                row = probe["positive_from"].removeprefix("SE_")
                se_probes.append(dict(probe, signal=signal[:-1] + f"_C{col})",
                                      positive_from=f"SE_R{row}",
                                      negative_to=in_column(probe["negative_to"]),
                                      role=f"R{row}C{col} R_SE branch current"))
    if row_se:
        schedule = read_schedule(config)
        stop = Decimal(config["STOP_PS"])
        for row in range(4):
            pulses = [(start, f"{row_se}u") for start, pattern in schedule if pattern[row] == "1"]
            stimulus.append(pwl("SE", f"R{row}", pulses, stop))
        probes.extend(se_probes)
    signals = [probe["signal"] for probe in probes]
    focus = [f"V(OUT_C{col})" for col in range(4)]
    expected_count = 68 if row_se else 52
    check(len(signals) == len(set(signals)) == expected_count and set(focus).issubset(signals), "invalid E3 probe set")
    tran, = [line for line in first_deck if line.startswith(".tran ")]
    title = "* CIM E3 4x4 shared row SE" if row_se else "* CIM E3 4x4 independent drive"
    deck = [title, *includes, *body, tran,
            *(f".print {signal}" for signal in signals), ".end", ""]
    return {**columns[0], "deck.cir": "\n".join(deck).encode(),
            "stimulus.inc": ("\n".join(stimulus) + "\n").encode(),
            "probe_manifest.csv": encode_probes(probes).encode(),
            "config.snapshot.env": encode_config(config).encode(),
            "plot_signals.txt": ("\n".join(focus) + "\n").encode()}, signals


def read_junction_source(original, variant):
    """Load the named source only if its complete bytes match the two allowed substitutions."""
    expected = original
    for device, area in zip((b"B_JS1", b"B_JS2"), READ_JUNCTION_AREAS[variant], strict=True):
        pattern = rb"(?m)^(" + device + rb"[^\r\n]*[ \t]area=)0[.]74(?=[ \t]*\r?$)"
        expected, count = re.subn(pattern, lambda match: match[1] + area.encode("ascii"), expected)
        check(count == 1, f"expected one frozen 4JJ area declaration for {device.decode()}")
    path = READ_JUNCTION_SOURCES / f"{variant}.cir"
    actual = path.read_bytes()
    check(actual == expected, f"candidate source differs outside authorized JS1/JS2 areas: {path}")
    return actual


def render_gating(config):
    model, bvm, qb = ("sources_frozen/00_jjmit.cir", "sources_frozen/01_bvm_cell_0923.cir",
                      "sources_frozen/02_BQ_0928.cir")
    source_hashes = load(SOURCE)["template_files"]
    frozen = {}
    for name in (model, bvm, qb):
        path = ROOT / "template" / name
        checksum = source_hashes[f"template/{name}"]
        if name == bvm and config["BVM_VARIANT"] == "5JJ":
            path = V9_BVM
            v9_sources = load(V9_TEMPLATE / "source_manifest.json")["source_closure"]
            checksum = next(entry["sha256"] for entry in v9_sources if entry["file"] == path.name)
        contents = path.read_bytes()
        check(hashlib.sha256(contents).hexdigest() == checksum, f"frozen source hash mismatch: {path}")
        if name == bvm and READ_JUNCTION_KEY in config:
            contents = read_junction_source(contents, config[READ_JUNCTION_KEY])
        if name == bvm and config.get("LAYOUT") == GATING_LAYOUT and SE_NETWORK_KEY in config:
            contents = frozen_se_network_source(contents, config[SE_NETWORK_KEY])
        frozen[name] = contents

    instances = {
        "XBVM_0": (bvm, {"WL": "WL_0", "BL": "BL_0", "SE": "SE_0", "SL": "SL_0"}),
        "XBQ_0": (qb, {"IN": "SL_0", "OUT": "OUT"}),
    }
    devices = {}
    for instance, (source, _) in instances.items():
        branches = [line.split() for line in frozen[source].decode().splitlines() if line[:1] in ("B", "L", "R")]
        devices[instance] = {name.upper(): (a, b) for name, a, b, *_ in branches}
    probes = []

    def branch(instance, device, kinds, role):
        ports = instances[instance][1]
        a, b = [ports.get(node, f"{node}|{instance}" if node != "0" else node)
                for node in devices[instance][device]]
        for kind in kinds:
            probes.append(dict(zip(FIELDS, (f"{kind}({device}|{instance})", a, b,
                                          {"I": "A", "V": "V", "P": "rad"}[kind], role), strict=True)))

    for pin in ("WL", "BL", "SE"):
        branch("XBVM_0", f"R_{pin}", "I", f"{pin} actual BVM branch current")
    for coil in ("L_M1", "L_M2", "L_M3"):
        branch("XBVM_0", coil, "I", "BVM storage loop branch")
    branch("XBVM_0", "L_SL", "I", "BVM SL output")
    probes.append(dict(zip(FIELDS, ("V(SL_0)", "SL_0", "0", "V", "BVM SL / QB IN"), strict=True)))
    for coil, role in (("LIN", "QB input"), ("L3", "QB output")):
        branch("XBQ_0", coil, "I", role)
    for instance in instances:
        for junction in devices[instance]:
            if junction.startswith("B"):
                branch(instance, junction, "VP", f"{instance} junction {junction}")
    if config["BVM_VARIANT"] == "5JJ":
        branch("XBVM_0", "B_SE", "I", "SE junction branch")
        branch("XBVM_0", "R_BSE", "IV", "SE junction parallel resistor")
    probes.append(dict(zip(FIELDS, ("V(OUT)", "OUT", "0", "V", "QB output / 2 ohm terminal"), strict=True)))
    signals = [probe["signal"] for probe in probes]
    expected = 30 if config["BVM_VARIANT"] == "5JJ" else 25
    if config["PROBE_PROFILE"] == "SE_SOURCE":
        for fields in (("I(I_SE_0)", "0", "SE_0", "A", "positive ideal-source current injected into SE port"),
                       ("V(SE_0)", "SE_0", "0", "V", "SE-port voltage relative to ground")):
            probes.append(dict(zip(FIELDS, fields, strict=True)))
        signals = [probe["signal"] for probe in probes]
        expected += 2
    check(len(signals) == len(set(signals)) == expected and set(GATING_FOCUS).issubset(signals),
          "invalid E1 gating probe set")

    write_start, read_start, stop = map(Decimal, (config["WRITE_START_PS"], config["FIRST_READ_PS"], config["STOP_PS"]))
    write_pulse = [(write_start, "100u" if config["WEIGHTS"] == "1" else "-100u")]
    wl_amp = config.get("WL_READ_AMPLITUDE", "100")
    se_amp = config.get("SE_READ_AMPLITUDE", "100")
    wl_read = [(read_start, f"{wl_amp}u")] if config["WL_READ"] == "1" else []
    se_read = [(read_start, f"{se_amp}u")] if config["SE_READ"] == "1" else []
    se_hold = int(config.get(SE_READ_HOLD_KEY, DEFAULT_PULSE_HOLD_PS))
    stimulus = [pwl("WL", 0, write_pulse + wl_read, stop),
                pwl("BL", 0, write_pulse, stop),
                pwl("SE", 0, se_read, stop, hold_ps=se_hold)]
    deck = ["* CIM E1 single-cell read gating", *(f".include {name}" for name in frozen), ".include stimulus.inc",
            "XBVM_0 WL_0 BL_0 SE_0 SL_0 BVM", "XBQ_0 SL_0 OUT BQ", "R_TERM OUT 0 2",
            f".tran {config['DT_PS']}p {stop:f}p", *(f".print {sig}" for sig in signals), ".end", ""]
    files = {"deck.cir": "\n".join(deck), "stimulus.inc": "\n".join(stimulus) + "\n",
             "probe_manifest.csv": encode_probes(probes), "config.snapshot.env": encode_config(config),
             "plot_signals.txt": "\n".join(GATING_FOCUS) + "\n", "run.sh": ATTEMPT_SCRIPT}
    return {**{name: text.encode() for name, text in files.items()}, **frozen}, signals


def se_network_source_path(variant):
    stage = "03_Combined_Optimization" if variant in {"C1", "C2", "C3"} else "02_Input_Network_Optimization"
    return SE_NETWORK_ROOT / stage / "sources" / f"{variant}.cir"


def expected_se_network_source(original, variant):
    expected = original
    for change in SE_NETWORK_CHANGES[variant]:
        device, old, new = (field.encode("ascii") for field in change)
        pattern = rb"(?m)^(" + device + rb"[ \t]+[^\r\n]*[ \t])" + re.escape(old) + rb"(?=[ \t]*\r?$)"
        expected, count = re.subn(pattern, lambda match: match[1] + new, expected)
        check(count == 1, f"expected one frozen V9 declaration for {device.decode()}")
    return expected


def frozen_se_network_source(original, variant):
    path = se_network_source_path(variant)
    actual = path.read_bytes()
    check(actual == expected_se_network_source(original, variant),
          f"unapproved change in SE-network candidate: {path}")
    return actual


def validate_shared_row_timeline(config):
    check(config["BVM_VARIANT"] == "5JJ" and config.get(SE_NETWORK_KEY) in {None, "C1", "C2"}
          and config["SE_ROW_CURRENT"] in {"440", "460"}, "invalid version or current for the shared-row timeline")
    interval = config["READ_INTERVAL_PS"]
    check(re.fullmatch(r"\d+(?:\.\d+)?", interval) and Decimal(interval) > 7,
          "read intervals must exceed the 7 ps P2 pulse")
    if config["SE_PULSE_PROFILE"] == CONTINUOUS_PROFILE:
        check(re.fullmatch(r"[01]{4}", config["WEIGHTS"])
              and re.fullmatch(r"[01]+", config["READ_SEQUENCE"])
              and config["ROUNDS"] == str(len(config["READ_SEQUENCE"])),
              "continuous read requires one weight and one bit per registered slot")
    else:
        check(re.fullmatch(r"[01]{4}(,[01]{4})+", config["WEIGHT_SEQUENCE"])
              and re.fullmatch(r"\d+(?:\.\d+)?", config["WRITE_INTERVAL_PS"])
              and Decimal(config["WRITE_INTERVAL_PS"]) > 0, "invalid rewrite-stage sequence or interval")


def shared_row_schedule(config):
    write, read = map(Decimal, (config["WRITE_START_PS"], config["FIRST_READ_PS"]))
    if config["SE_PULSE_PROFILE"] == CONTINUOUS_PROFILE:
        interval = Decimal(config["READ_INTERVAL_PS"])
        return [(write, config["WEIGHTS"])], [(read + i * interval, bit == "1")
                                             for i, bit in enumerate(config["READ_SEQUENCE"])]
    if config["SE_PULSE_PROFILE"] == REWRITE_PROFILE:
        period = Decimal(config["WRITE_INTERVAL_PS"])
        interval = Decimal(config["READ_INTERVAL_PS"])
        sequence = config["WEIGHT_SEQUENCE"].split(",")
        return ([(write + i * period, weight) for i, weight in enumerate(sequence)],
                [(read + i * period + j * interval, True) for i in range(len(sequence)) for j in range(2)])
    return [(write, config["WEIGHTS"])], [(read, config["SE_PULSE_PROFILE"] != "SILENT")]


def shared_row_event_manifest(config, writes, reads):
    rewrite = config["SE_PULSE_PROFILE"] == REWRITE_PROFILE
    return {
        "unit": "ps",
        "write_pulse_shape_ps": [1, 9, 1],
        "read_pulse_shape_ps": [1, 5, 1],
        "writes": [{"stage": i, "weights": weight, "start_ps": float(start),
                    "end_ps": float(start + 11)} for i, (start, weight) in enumerate(writes)],
        "reads": [{"slot": i, "stage": i // 2 if rewrite else 0, "start_ps": float(start),
                   "enabled": enabled, "pulse_end_ps": float(start + 7) if enabled else None}
                  for i, (start, enabled) in enumerate(reads)],
    }


def render_shared_row(config):
    # Reuse the E1 byte-verified source selection and physical pin names.
    single, _ = render_gating(dict(config, WEIGHTS="0", WL_READ="0", SE_READ="0"))
    sources = {k: v for k, v in single.items() if k.startswith("sources_frozen/")}
    margin = config["SE_PULSE_PROFILE"] == CURRENT_MARGIN_PROFILE
    timeline = config["SE_PULSE_PROFILE"] in SHARED_ROW_TIMELINES
    final_selection = config["SE_PULSE_PROFILE"] == FINAL_SELECTION_PROFILE
    if SE_NETWORK_KEY in config:
        variant = config[SE_NETWORK_KEY]
        bvm_source = "sources_frozen/01_bvm_cell_0923.cir"
        sources[bvm_source] = frozen_se_network_source(sources[bvm_source], variant)
    mapping = list(csv.DictReader(io.StringIO(single["probe_manifest.csv"].decode())))
    bvm = {"R_WL": "I", "R_BL": "I", "R_SE": "I", "L_M2": "I", "L_SL": "I",
           "B_JS1": "VP", "B_JS2": "VP"}
    if config["BVM_VARIANT"] == "5JJ":
        bvm.update(B_SE="IVP", R_BSE="I")
    qb = {"BJ1": "P", "BJ2": "P", "BJ3": "P", "L3": "I"}
    body, probes, stimulus = [], [], []
    stop = Decimal(config["STOP_PS"])
    writes, reads = shared_row_schedule(config)
    for col in range(4):
        body.extend((f"XBVM_{col} WL_{col} BL_{col} SE_ROW SL_{col} BVM",
                     f"XBQ_{col} SL_{col} OUT_{col} BQ", f"R_TERM_{col} OUT_{col} 0 2"))
        pulses = [(start, "100u" if weight[col] == "1" else "-100u") for start, weight in writes]
        stimulus.extend(pwl(pin, col, pulses, stop) for pin in ("WL", "BL"))
        for row in mapping:
            sig = row["signal"]
            if sig == "V(OUT)":
                probes.append(dict(row, signal=f"V(OUT_{col})", positive_from=f"OUT_{col}"))
                continue
            if "|" not in sig:
                continue
            expr, _, right = sig.partition("(")
            device, instance = right[:-1].split("|")
            accepted = bvm if instance == "XBVM_0" else qb
            if expr not in accepted.get(device, ""):
                continue
            def endpoint(node):
                if node == "SE_0":
                    return "SE_ROW"
                if node in {"WL_0", "BL_0", "SL_0"}:
                    return node[:-1] + str(col)
                if node == "OUT":
                    return f"OUT_{col}"
                if "|" in node:
                    return node[:-1] + str(col)
                return node
            target = instance[:-1] + str(col)
            role = row["role"].replace(instance, target) if margin or timeline or final_selection else row["role"]
            probes.append(dict(row, signal=f"{expr}({device}|{target})",
                               positive_from=endpoint(row["positive_from"]),
                               negative_to=endpoint(row["negative_to"]), role=role))
    _, hold = SHARED_ROW_PULSES["P2" if margin or timeline or final_selection else config["SE_PULSE_PROFILE"]]
    amplitude = config["SE_ROW_CURRENT"]
    events = [(read, f"{amplitude}u") for read, enabled in reads if enabled]
    stimulus.append(pwl("SE", "ROW", events, stop, hold_ps=hold or DEFAULT_PULSE_HOLD_PS))
    for fields in (("V(SE_ROW)", "SE_ROW", "0", "V", "shared SE bus voltage relative to ground"),
                   ("I(I_SE_ROW)", "0", "SE_ROW", "A", "positive ideal source current injected into shared SE bus")):
        probes.append(dict(zip(FIELDS, fields, strict=True)))
    if timeline:
        active_elements = {parts[0]: parts[1:3]
                           for line in sources["sources_frozen/01_bvm_cell_0923.cir"].decode().splitlines()
                           if (parts := line.split()) and parts[0][0] in "BLR"}
        for col in range(4):
            instance = f"XBVM_{col}"
            for device, kinds in (("B_JM1", "VP"), ("B_JM2", "VP"), ("L_M1", "I"),
                                  ("L_M3", "I"), ("R_S", "I"), ("L_S3", "I")):
                a, b = [f"{node}|{instance}" if node != "0" else node for node in active_elements[device]]
                for kind in kinds:
                    fields = (f"{kind}({device}|{instance})", a, b, {"I": "A", "V": "V", "P": "rad"}[kind],
                              f"{instance} {device}")
                    probes.append(dict(zip(FIELDS, fields, strict=True)))
    signals = [probe["signal"] for probe in probes]
    focus = [f"V(OUT_{col})" for col in range(4)]
    se_focus = [f"I(R_SE|XBVM_{col})" for col in range(4)]
    expected = 74 if config["BVM_VARIANT"] == "5JJ" else 58
    if timeline:
        expected += 32
    check(len(signals) == len(set(signals)) == expected and set(focus + se_focus) <= set(signals),
          "invalid shared-row baseline probes")
    deck = ["* CIM E3 1x4 SE-only shared row baseline", *(f".include {name}" for name in sources),
            ".include stimulus.inc", *body, f".tran {config['DT_PS']}p {stop:f}p",
            *(f".print {sig}" for sig in signals), ".end", ""]
    files = {"deck.cir": "\n".join(deck),
             "stimulus.inc": "\n".join(stimulus) + "\n",
             "probe_manifest.csv": encode_probes(probes),
             "config.snapshot.env": encode_config(config),
             "plot_signals.txt": "\n".join(focus) + "\n",
             "plot_se_current_signals.txt": "\n".join(se_focus) + "\n", "run.sh": ATTEMPT_SCRIPT}
    if timeline:
        files["event_schedule.json"] = json.dumps(shared_row_event_manifest(config, writes, reads), indent=2) + "\n"
    return {**{name: value.encode() for name, value in files.items()}, **sources}, signals


def render(config):
    if config.get("LAYOUT") in ("C2_SHARED_WRITE_2X4", "C2_SHARED_WRITE_4X4", "C2_LOCAL4X4"):
        from shared_write import render as render_shared_write
        return render_shared_write(config)
    layout = config.get("LAYOUT")
    if layout == GATING_LAYOUT:
        return render_gating(config)
    if layout == SHARED_ROW_LAYOUT:
        return render_shared_row(config)
    if layout == ARRAY_LAYOUT:
        return render_array(config)
    return render_column(config)


def prepare(config_path, attempt):
    config = read_config(config_path)
    files, _ = render(config)
    run = ROOT / "runs" / run_name(config, attempt)
    run.mkdir()
    for name, data in files.items():
        path = run / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    (run / "run.sh").chmod(0o755)
    write(run / "preflight.json", {"status": "PASS", "run_id": run.name,
          "template_manifest_sha256": sha(SOURCE),
          "frozen_sha256": {name: sha(run / name) for name in files}})
    return run


def binaries():
    source = load(SOURCE)
    archive = ROOT / "fixture"
    if archive.is_dir():
        solver, qa, plotter = [archive / f for f in ("josim-cli", "reference_plot_qa.py", "josim-plot2.py")]
    else:
        solver = REPO / source["solver"]["path"]
        qa = REPO / source["reference_plot_qa"]["path"]
        plotter = qa.parent / "fixture/josim-plot2.py"
    for path, key in ((solver, "solver"), (qa, "reference_plot_qa"), (plotter, "plotter")):
        check(sha(path) == source[key]["sha256"], f"tool hash mismatch: {path}")
    spec = importlib.util.spec_from_file_location("reference_plot_qa", qa)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.ROOT = plotter.parent.parent
    return solver, module


def inspect_raw(path, signals, config):
    import numpy as np

    with path.open(newline="") as stream:
        header = next(csv.reader(stream))
        check(header == ["time", *signals], "unexpected raw header")
        data = np.loadtxt(stream, delimiter=",", ndmin=2)
    check(data.shape[1] == len(header) and len(data) > 1 and np.isfinite(data).all(), "invalid raw dimensions or values")
    times = data[:, 0]
    dt = float(config["DT_PS"]) / 1e12
    stop = float(config["STOP_PS"]) / 1e12
    step = np.diff(times)
    grid = np.rint(times / dt)
    grid_ok = abs(times[0]) <= 2e-16 and np.all(step > 0) and np.all(np.abs(times - grid * dt) <= 2e-16)
    policy = "legacy_endpoint_1dt"
    if config.get("LAYOUT") in ("C2_SHARED_WRITE_2X4", "C2_SHARED_WRITE_4X4", "C2_LOCAL4X4") or (config.get("SE_PULSE_PROFILE"), config["STOP_PS"], config["DT_PS"]) == (REWRITE_PROFILE, "1050", "0.01"):
        # Frozen JoSIM binary: Transient::simsize truncates the scaled
        # floating point quotient. Output::write_output then advances its
        # print clock by repeated addition, unlike Simulation's i * step.
        fixed_step = float(config["DT_PS"]) * 1e-12
        fixed_stop = float(config["STOP_PS"]) * 1e-12
        next_print = fixed_step
        expected = [0]
        for i in range(1, int(fixed_stop / fixed_step)):
            if i * fixed_step >= next_print:
                expected.append(i)
                next_print += fixed_step
        check(grid_ok and np.array_equal(grid, expected), "unexpected JoSIM rewrite output index sequence")
        policy = "josim_truncated_steps_accumulated_print_clock"
    else:
        check(grid_ok and 0 < stop - times[-1] <= dt + 2e-16, "unexpected raw time grid")
    gaps = [[float(times[i]), float(times[i+1])] for i in np.flatnonzero(np.diff(grid) > 1)]
    raw = {"rows": len(times), "columns": header, "start_s": float(times[0]), "end_s": float(times[-1]),
           "nominal_dt_s": dt, "stored_dt_min_s": float(step.min()), "stored_dt_max_s": float(step.max()),
           "irregular_intervals_s": gaps, "grid_absolute_tolerance_s": 2e-16, "grid_policy": policy}
    first = float(config["FIRST_READ_PS"])
    end = float(config["STOP_PS"])
    ref_start = max(first-10, float(config["WRITE_START_PS"])+11)
    base = (times >= ref_start/1e12) & (times < first/1e12)
    tail = (times >= (end-10)/1e12) & (times < stop)
    limit = 10e-6
    check(base.any() and tail.any(), "missing recorded samples in descriptive windows")
    waves = {}
    for i, name in enumerate(signals, 1):
        voltage = name.startswith("V(")
        storage = name.startswith(("I(L_M1|XBVM_", "I(L_M2|XBVM_", "I(L_M3|XBVM_", "I(L_PM|XBVM_"))
        if not voltage and not storage:
            continue
        values = data[:, i]
        before = float(values[base].mean())
        samples = values[tail]
        record = {"unit": "V" if voltage else "A", "pre_read_mean": before,
                  "tail_min": float(samples.min()), "tail_max": float(samples.max()),
                  "last_sample": float(values[-1]),
                  "tail_peak_abs_deviation": float(np.abs(samples - before).max())}
        if voltage:
            excursions = times[(times >= first/1e12) & (np.abs(values) > limit)]
            record["last_stored_abs_above_10uV_ps"] = float(excursions[-1]*1e12) if excursions.size else None
        waves[name] = record
    tail_record = {"reference_ps": [ref_start, first], "tail_ps": [end-10, end], "interval": "left_closed_right_open",
                   "reference_rows": int(base.sum()), "tail_rows": int(tail.sum()), "voltage_marker_V": limit,
                   "signals": waves}
    return raw, tail_record


def check_frozen(run):
    config = read_config(run / "config.snapshot.env")
    files, signals = render(config)
    before = load(run / "preflight.json")
    check(before["run_id"] == run.name and before["template_manifest_sha256"] == sha(SOURCE), "preflight identity mismatch")
    hashes = {name: sha(run / name) for name in files}
    check(hashes == before["frozen_sha256"] and all((run / name).read_bytes() == data for name, data in files.items()),
          "sealed deck, stimulus or probes differ from the registered configuration")
    return config, signals, hashes


def execute(run):
    config, signals, hashes = check_frozen(run)
    solver, plotter = binaries()
    head = None
    if (REPO / ".git").exists() and not (ROOT / "fixture").is_dir():
        status = ["git", "status", "--porcelain"]
        if config.get("LAYOUT") == SHARED_ROW_LAYOUT or config.get("PROBE_PROFILE") == "SE_SOURCE":
            # Prior private, untracked handoffs do not belong in the public repository.
            # Still require all current run inputs to be tracked at the registration commit.
            status.append("--untracked-files=no")
            subprocess.run(["git", "ls-files", "--error-unmatch", "--",
                            *[str(run / name) for name in (*hashes, "preflight.json")]],
                           cwd=REPO, check=True, stdout=subprocess.DEVNULL)
        check(not subprocess.check_output(status, cwd=REPO, text=True).strip(),
              "commit registered inputs before solving")
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip()
    check(not any((run / name).exists() for name in ("raw.csv", "res.html", "res_se_currents.html", "run.log", "metadata.json", "manifest.json")),
          "attempt already has output")
    version = subprocess.check_output([str(solver), "--version"], text=True).strip().splitlines()[-1]
    (run / ".attempt.lock").touch(exist_ok=False)
    argv = [str(solver), "-m", "-o", "raw.csv", "deck.cir"]
    start = datetime.now(ZONE)
    result = subprocess.run(argv, cwd=run, capture_output=True, check=False)
    end = datetime.now(ZONE)
    with (run / "run.log").open("xb") as stream:
        stream.write(f"command={argv!r}\nstarted={start.isoformat()}\nfinished={end.isoformat()}\nexit_code={result.returncode}\n[stdout]\n".encode())
        stream.write(result.stdout + b"\n[stderr]\n" + result.stderr)
    warnings = result.stderr.decode(errors="replace").splitlines()
    warnings.extend(re.findall(r"(?im)^\s*(?:W:|Warning|Error|E:).*$", result.stdout.decode(errors="replace")))
    raw_path = run / "raw.csv"
    raw_sha = sha(raw_path) if raw_path.is_file() else None
    metadata = {"schema": "bvm-sfq-cim-run-v1", "condition": run.name, "created_at": start.isoformat(),
                "state": "SOLVER_EXECUTED", "source_class": "frozen_source_snapshot",
                "git_commit_before_run": head, "duration_seconds": (end-start).total_seconds(),
                "solver": {"path": str(solver), "version": version, "sha256": sha(solver)},
                "command": {"argv": argv, "exit_code": result.returncode}, "model_warning": [w for w in warnings if w.strip()],
                "paths": {"deck": "deck.cir", "raw": "raw.csv", "log": "run.log"},
                "hashes": {"raw_sha256": raw_sha, "deck_sha256": hashes["deck.cir"], "log_sha256": sha(run / "run.log")},
                "numerics": {"timestep_ps": config["DT_PS"], "stop_ps": config["STOP_PS"], "save_start_ps": 0},
                "artifact_status": "ARTIFACT_INVALID"}
    finalize(run, config, signals, hashes, plotter, metadata)


def finalize(run, config, signals, hashes, plotter, metadata):
    raw_path = run / "raw.csv"
    raw_sha = metadata["hashes"]["raw_sha256"]
    try:
        check(metadata["command"]["exit_code"] == 0 and not metadata["model_warning"], "solver exit/warning check failed")
        raw, tail = inspect_raw(raw_path, signals, config)
        if config.get("LAYOUT") == "C2_LOCAL4X4":
            write(run / "manifest.json", {"mechanical_qa":"PASS", "frozen_sha256":hashes,
                  "raw":{**raw, "sha256":raw_sha, "bytes":raw_path.stat().st_size},
                  "event_schedule":load(run/"event_schedule.json"), "scientific_interpretation_performed":False})
            metadata["artifact_status"] = "VALID"
            print(f"{run.name}: raw mechanical QA PASS")
            return
        if config.get("LAYOUT") == "C2_SHARED_WRITE_4X4":
            from shared_write_metrics import extract
            schedule = load(run / "event_schedule.json")
            statistics = extract(run, schedule, raw_sha)
            check(sha(raw_path) == raw_sha, "raw changed during extraction")
            write(run / "manifest.json", {"mechanical_qa": "PASS", "frozen_sha256": hashes,
                  "raw": {**raw, "sha256": raw_sha, "bytes": raw_path.stat().st_size},
                  "event_schedule": schedule, "window_statistics": statistics,
                  "visualization": {"status": "OMITTED_BY_REQUEST"}, "raw_hash_unchanged": True,
                  "scientific_interpretation_performed": False})
            metadata["artifact_status"] = "VALID"
            print(f"{run.name}: JoSIM exit 0, mechanical QA PASS")
            return
        if config.get("LAYOUT") == "C2_SHARED_WRITE_2X4":
            from shared_write import review_raw
            schedule = load(run / "event_schedule.json")
            plots, statistics = review_raw(run, raw, raw_sha, schedule, plotter)
            write(run / "manifest.json", {"mechanical_qa": "PASS", "frozen_sha256": hashes,
                  "raw": {**raw, "sha256": raw_sha, "bytes": raw_path.stat().st_size},
                  "event_schedule": schedule, "window_statistics": statistics, "review_plots": plots,
                  "visualization": plots["outputs"], "raw_hash_unchanged": True,
                  "scientific_interpretation_performed": False})
            metadata["artifact_status"] = "VALID"
            print(f"{run.name}: JoSIM exit 0, mechanical and visualization QA PASS")
            return
        active_start = Decimal(config["FIRST_READ_PS"])
        if "SELECTION_SEQUENCE" in config:
            active_start = next((start for start, pattern in read_schedule(config) if "1" in pattern), active_start)
        if "event_schedule.json" in hashes:
            event_schedule = load(run / "event_schedule.json")
            active_start = next((event["start_ps"] for event in event_schedule["reads"] if event["enabled"]), active_start)
        plot_config = {"read_slots": [{"start_ps": float(active_start)}], "timestep_ps": config["DT_PS"]}
        focus = (run / "plot_signals.txt").read_text().splitlines()
        viz = plotter.plot_and_check(run, plot_config, focus, raw_sha, raw)
        check(sha(raw_path) == raw_sha, "raw changed during QA")
        manifest = {"mechanical_qa": "PASS", "frozen_sha256": hashes,
              "raw": {**raw, "sha256": raw_sha, "bytes": raw_path.stat().st_size},
              "visualization": viz, "tail_record": tail, "raw_hash_unchanged": True,
              "scientific_interpretation_performed": False}
        if "plot_se_current_signals.txt" in hashes:
            se_focus = (run / "plot_se_current_signals.txt").read_text().splitlines()
            with TemporaryDirectory(prefix=".se-plot-", dir=run) as temporary:
                diagnostic = Path(temporary) / run.name
                diagnostic.mkdir()
                (diagnostic / "raw.csv").hardlink_to(raw_path)
                secondary = plotter.plot_and_check(diagnostic, plot_config, se_focus, raw_sha, raw)
                (diagnostic / "res.html").rename(run / "res_se_currents.html")
            check(sha(run / "res_se_currents.html") == secondary["html_sha256"] and sha(raw_path) == raw_sha,
                  "diagnostic artifact hash mismatch")
            manifest["diagnostic_visualization"] = dict(secondary, output_file="res_se_currents.html")
        if "read_windows.json" in hashes:
            manifest["read_windows"] = load(run / "read_windows.json")
        if "event_schedule.json" in hashes:
            manifest["event_schedule"] = event_schedule
        write(run / "manifest.json", manifest)
        metadata["artifact_status"] = "VALID"
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        metadata["qa_error"] = str(error)
        raise
    finally:
        write(run / "metadata.json", metadata)
    print(f"{run.name}: JoSIM exit 0, mechanical and visualization QA PASS")


def recover_rewrite_qa(run):
    """Finish QA of the original, byte-identical solver output after the endpoint false rejection."""
    config, signals, hashes = check_frozen(run)
    solver, plotter = binaries()
    metadata = load(run / "metadata.json")
    check(config.get("SE_PULSE_PROFILE") == REWRITE_PROFILE and metadata["condition"] == run.name
          and metadata["artifact_status"] == "ARTIFACT_INVALID"
          and metadata.get("qa_error") == "unexpected raw time grid"
          and metadata["solver"]["sha256"] == sha(solver)
          and metadata["hashes"] == {"raw_sha256": sha(run / "raw.csv"),
                                    "deck_sha256": hashes["deck.cir"], "log_sha256": sha(run / "run.log")}
          and not any((run / f).exists() for f in ("manifest.json", "res.html", "res_se_currents.html", "metadata.original_qa.json")),
          "recovery requires original isolated endpoint rejection with no completed artifacts")
    (run / "metadata.json").rename(run / "metadata.original_qa.json")
    metadata["qa_recovery"] = {"original_metadata_sha256": sha(run / "metadata.original_qa.json"),
                               "original_error": metadata.pop("qa_error"), "solver_rerun": False}
    finalize(run, config, signals, hashes, plotter, metadata)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--prepare", action="store_true")
    mode.add_argument("--check", metavar="RUN_ID")
    mode.add_argument("--execute", metavar="RUN_ID")
    mode.add_argument("--recover-rewrite-qa", metavar="RUN_ID")
    parser.add_argument("--config", type=Path, default=ROOT / "USER_CASE.env")
    parser.add_argument("--attempt", default="A01")
    args = parser.parse_args()
    selected = args.execute or args.check or args.recover_rewrite_qa
    if selected:
        check(RUN_ID.fullmatch(selected), "invalid run ID")
        run = ROOT / "runs" / selected
        if args.execute:
            execute(run)
        elif args.recover_rewrite_qa:
            recover_rewrite_qa(run)
        else:
            config, signals, _ = check_frozen(run)
            binaries()
            profile = config.get("PROBE_PROFILE", config.get("LAYOUT"))
            print(f"{run.name}: static preflight PASS ({profile}, {len(signals)} probes)")
    elif args.prepare:
        print(prepare(args.config, args.attempt))
    else:
        config = read_config(args.config)
        files, signals = render(config)
        preview = {"run": run_name(config, args.attempt), "config": config, "signals": signals,
                   "deck": files["deck.cir"].decode(), "stimulus": files["stimulus.inc"].decode()}
        if "read_windows.json" in files:
            preview["read_windows"] = json.loads(files["read_windows.json"])
        if "event_schedule.json" in files:
            preview["event_schedule"] = json.loads(files["event_schedule.json"])
        print(json.dumps(preview, indent=2))


if __name__ == "__main__":
    main()
