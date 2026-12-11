#!/usr/bin/env bash
set -euo pipefail
# 各 case 的 run.sh 链接到本文件；按调用位置选择工作网表。
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
repo=$(git -C "$here" rev-parse --show-toplevel)
JOSIM=$(realpath -m -- "${JOSIM:-$repo/build/josim-cli}")
PLOTTER=$(realpath -m -- "${PLOTTER:-$repo/scripts/josim-plot2.py}")
usage() { echo '用法: bash run.sh | bash run.sh --html | bash run.sh --html-only results/运行目录' >&2; exit 2; }

# 连读工况使用结果快照；静默槽来自调度表，实际激活行和脉宽来自 PWL。
sequence_title() {
  python3 - "$1" <<'PYSEQ'
import csv, re, sys
from pathlib import Path
root = Path(sys.argv[1])
with (root / "read_schedule.csv").open(newline="") as f:
    schedule = list(csv.DictReader(f))
slots = [row for row in schedule if row["round"] != "tail"]
starts = [int(row["start_ps"]) for row in slots]
text = (root / "stimulus.inc").read_text()
weights = re.search(r"^\* Target rows: (.+)$", text, re.M)[1]
stop = re.search(r"^\.tran\s+\S+\s+(\d+)p", (root / "deck.cir").read_text(), re.M | re.I)[1]
active = {t: set() for t in starts}
ends = {}
shapes = set()
for r in range(4):
    pattern = rf"^I_SE_R{r}\s+0\s+SE_R{r}\s+PWL\(([^)]+)\)"
    tokens = re.search(pattern, text, re.M | re.I)[1].split()
    pts = [(float(t.removesuffix("p")), float(a.removesuffix("u"))) for t, a in zip(tokens[::2], tokens[1::2], strict=True)]
    if pts[0] != (0, 0) or pts[-1] != (float(stop), 0) or (len(pts)-2) % 4:
        raise SystemExit(f"R{r}: SE PWL 端点或四拐点脉冲不完整")
    for k in range(1, len(pts)-1, 4):
        (t,a),(u,b),(v,c),(z,e) = pts[k:k+4]
        if t not in active or r in active[t] or not (t < u <= v < z) or a or e or b != c or b <= 0:
            raise SystemExit(f"R{r}: SE PWL 与读槽不符")
        active[t].add(r)
        ends.setdefault(t,set()).add(z)
        shapes.add((b,u-t,v-u,z-v))
xs = ["".join(str(int(r in active[t])) for r in range(4)) for t in starts]
for row, t, x in zip(slots, starts, xs):
    end = row["pulse_end_ps"]
    if row["X_R0_to_R3"] != x or ends.get(t,set()) != ({float(end)} if end else set()):
        raise SystemExit(f"读槽 {t} ps: 调度记录与实际 SE 不符")
pulses = ", ".join(f"{b:g} µA {up:g}/{hold:g}/{down:g} ps" for b,up,hold,down in sorted(shapes))
print(f"target W={weights} · X={','.join(xs)} (R0→R3)</sup><br><sup>snapshot slots {','.join(map(str,starts))} ps · SE {pulses} per selected row · stop {stop} ps")
PYSEQ
}

make_html() {
  local raw=$1 dest=$2 header
  IFS= read -r header < "$raw"
  local snapshot case_name label="" details mode=${3:-redraw}
  snapshot=$(dirname -- "$raw")
  case_name=$(basename -- "$(dirname -- "$(dirname -- "$snapshot")")")
  if [[ "$case_name" == ACC6_* ]]; then
    python3 "$PLOTTER" "$raw" -x "$dest/stimulus.html" -t stacked -c dark -j 2pi \
      -w "$case_name | write, row SE and six clock trigger sources" -s \
      "I(I_WL_R0)" \
      "I(I_WL_R1)" \
      "I(I_WL_R2)" \
      "I(I_WL_R3)" \
      "I(I_BL_C0)" \
      "I(I_BL_C1)" \
      "I(I_BL_C2)" \
      "I(I_BL_C3)" \
      "I(I_SE_R0)" \
      "I(I_SE_R1)" \
      "I(I_SE_R2)" \
      "I(I_SE_R3)" \
      "V(CLK_RAW_B0)" \
      "V(CLK_RAW_B1)" \
      "V(CLK_RAW_B2)" \
      "V(CLK_RAW_B3)" \
      "V(CLK_RAW_B4)" \
      "V(CLK_RAW_B5)" || return

    python3 "$PLOTTER" "$raw" -x "$dest/weights.html" -t stacked -c dark -j 2pi \
      -w "$case_name | storage currents, R0 to R3" -s \
      "I(L_M2|XBVM_R0C0)" \
      "I(L_M2|XBVM_R0C1)" \
      "I(L_M2|XBVM_R0C2)" \
      "I(L_M2|XBVM_R0C3)" \
      "I(L_M2|XBVM_R1C0)" \
      "I(L_M2|XBVM_R1C1)" \
      "I(L_M2|XBVM_R1C2)" \
      "I(L_M2|XBVM_R1C3)" \
      "I(L_M2|XBVM_R2C0)" \
      "I(L_M2|XBVM_R2C1)" \
      "I(L_M2|XBVM_R2C2)" \
      "I(L_M2|XBVM_R2C3)" \
      "I(L_M2|XBVM_R3C0)" \
      "I(L_M2|XBVM_R3C1)" \
      "I(L_M2|XBVM_R3C2)" \
      "I(L_M2|XBVM_R3C3)" || return

    python3 "$PLOTTER" "$raw" -x "$dest/qb_inputs.html" -t stacked -c dark -j 2pi \
      -w "$case_name | individual QB input junctions" -s \
      "P(BJ1|XBQ_R0C0)" \
      "P(BJ1|XBQ_R0C1)" \
      "P(BJ1|XBQ_R0C2)" \
      "P(BJ1|XBQ_R0C3)" \
      "P(BJ1|XBQ_R1C0)" \
      "P(BJ1|XBQ_R1C1)" \
      "P(BJ1|XBQ_R1C2)" \
      "P(BJ1|XBQ_R1C3)" \
      "P(BJ1|XBQ_R2C0)" \
      "P(BJ1|XBQ_R2C1)" \
      "P(BJ1|XBQ_R2C2)" \
      "P(BJ1|XBQ_R2C3)" \
      "P(BJ1|XBQ_R3C0)" \
      "P(BJ1|XBQ_R3C1)" \
      "P(BJ1|XBQ_R3C2)" \
      "P(BJ1|XBQ_R3C3)" || return

    python3 "$PLOTTER" "$raw" -x "$dest/local_outputs.html" -t stacked -c dark -j 2pi \
      -w "$case_name | Local output CBs and loaded column nodes" -s \
      "P(BJ1|XCB_3_C0)" \
      "P(BJ2|XCB_3_C0)" \
      "V(OUT_C0)" \
      "P(BJ1|XCB_3_C1)" \
      "P(BJ2|XCB_3_C1)" \
      "V(OUT_C1)" \
      "P(BJ1|XCB_3_C2)" \
      "P(BJ2|XCB_3_C2)" \
      "V(OUT_C2)" \
      "P(BJ1|XCB_3_C3)" \
      "P(BJ2|XCB_3_C3)" \
      "V(OUT_C3)" || return

    local bit prev data_node
    for bit in 0 1 2 3 4 5; do
      data_node="T1_I_B$bit"
      if (( bit == 0 )); then data_node=OUT_C0; fi
    python3 "$PLOTTER" "$raw" -x "$dest/t1_B${bit}.html" -t stacked -c dark -j 2pi \
      -w "$case_name | T1 B${bit}: I, CLK, S, C and internal state" -s \
      "V(${data_node})" \
      "V(CLK_B${bit})" \
      "V(S_B${bit})" \
      "V(C_B${bit})" \
      "I(L9|XT1_B${bit})" \
      "P(B_J4|XT1_B${bit})" \
      "P(B_J5|XT1_B${bit})" \
      "P(B_J9|XT1_B${bit})" \
      "P(B_J11|XT1_B${bit})" || return
    done

    local -a merge_signals
    for bit in 1 2 3 4 5; do
      prev=$((bit - 1))
      merge_signals=()
      if (( bit <= 3 )); then
        merge_signals=("V(CARRY_IN_B$bit)" "V(OUT_C$bit)" "P(B1|XMERGE_B$bit)" "P(B4|XMERGE_B$bit)" "P(B7|XMERGE_B$bit)")
      fi
    python3 "$PLOTTER" "$raw" -x "$dest/carry_to_B${bit}.html" -t stacked -c dark -j 2pi \
      -w "$case_name | Carry B${prev} to B${bit}" -s \
      "V(C_B${prev})" \
      "P(BJ1|XSJTL_CARRY_B${bit})" \
      "P(BJ1|XCB_CARRY_B${bit})" \
      "P(BJ2|XCB_CARRY_B${bit})" \
      "${merge_signals[@]}" \
      "V(T1_I_B${bit})" || return
    done

    python3 "$PLOTTER" "$raw" -x "$dest/res.html" -t stacked -c dark -j 2pi \
      -w "$case_name | buffered SUM B0–B5 and last carry" -s \
      "V(SUM_OUT_B0)" \
      "V(SUM_OUT_B1)" \
      "V(SUM_OUT_B2)" \
      "V(SUM_OUT_B3)" \
      "V(SUM_OUT_B4)" \
      "V(SUM_OUT_B5)" \
      "V(C_B5)" \
      "V(OVF_OUT)" || return
    return 0
  fi
  if [[ "$case_name" == T1_C1_N*_X* || "$case_name" == T1_C1_READ_RESET_REPEAT ]]; then
    python3 "$PLOTTER" "$raw" -x "$dest/stimulus.html" -t stacked -c dark -j 2pi \
      -w "$case_name | WL, BL, SE and clock trigger" -s \
      "I(I_WL_R0)" \
      "I(I_WL_R1)" \
      "I(I_WL_R2)" \
      "I(I_WL_R3)" \
      "I(I_BL_C0)" \
      "I(I_BL_C1)" \
      "I(I_BL_C2)" \
      "I(I_BL_C3)" \
      "I(I_SE_R0)" \
      "I(I_SE_R1)" \
      "I(I_SE_R2)" \
      "I(I_SE_R3)" \
      "V(CLK_RAW_C1)" || return

    python3 "$PLOTTER" "$raw" -x "$dest/res.html" -t stacked -c dark -j 2pi \
      -w "$case_name | Local columns and buffered SUM / CARRY" -s \
      "V(OUT_C0)" \
      "V(OUT_C1)" \
      "V(OUT_C2)" \
      "V(OUT_C3)" \
      "V(SUM_OUT_C1)" \
      "V(CARRY_OUT_C1)" || return

    python3 "$PLOTTER" "$raw" -x "$dest/t1_c1.html" -t stacked -c dark -j 2pi \
      -w "$case_name | T1 input, clock pin, storage and outputs" -s \
      "V(OUT_C1)" \
      "V(CLK_C1)" \
      "P(B02|XJTL_CLK_C1)" \
      "I(L9|XT1_C1)" \
      "P(B_J4|XT1_C1)" \
      "P(B_J5|XT1_C1)" \
      "P(B_J9|XT1_C1)" \
      "P(B_J11|XT1_C1)" \
      "V(S_C1)" \
      "P(B02|XJTL_S2_C1)" \
      "V(SUM_OUT_C1)" \
      "V(C_C1)" \
      "P(B02|XJTL_C2_C1)" \
      "V(CARRY_OUT_C1)" || return

    python3 "$PLOTTER" "$raw" -x "$dest/local_path_c1.html" -t stacked -c dark -j 2pi \
      -w "$case_name | C1 QB, final CB and T1 input" -s \
      "P(BJ1|XBQ_R0C1)" \
      "P(BJ3|XBQ_R0C1)" \
      "P(BJ1|XBQ_R1C1)" \
      "P(BJ3|XBQ_R1C1)" \
      "P(BJ1|XBQ_R2C1)" \
      "P(BJ3|XBQ_R2C1)" \
      "P(BJ1|XBQ_R3C1)" \
      "P(BJ3|XBQ_R3C1)" \
      "P(BJ1|XCB_3_C1)" \
      "P(BJ2|XCB_3_C1)" \
      "V(OUT_C1)" || return

    local c
    for c in 0 1 2 3; do
      python3 "$PLOTTER" "$raw" -x "$dest/bvmc${c}.html" -t stacked -c dark -j 2pi \
        -w "$case_name | C${c} storage currents | R0–R3" -s \
        "I(L_M2|XBVM_R0C${c})" \
        "I(L_M2|XBVM_R1C${c})" \
        "I(L_M2|XBVM_R2C${c})" \
        "I(L_M2|XBVM_R3C${c})" || return
    done
    return 0
  fi
  local focus=""
  case "$case_name" in
    DIAG_R[123]_T50_SE480_LOCAL) focus=${case_name:6:1} ;;
    U0_ALL_T50_SE480_LOCAL) focus=0 ;;
  esac
  local mc_topology="" merge_topology=""
  if [[ "$case_name" == MC_*_J* || "$case_name" == RW_*_J* ]]; then
    if grep -q "^XSJTL_2_S2_C1 " "$snapshot/deck.cir"; then mc_topology=1221; else mc_topology=1211; fi
  fi
  if [[ "$case_name" == COL0_ALL1_*_J* ]]; then
    if grep -q "^XSJTL_2_S2_C0 " "$snapshot/deck.cir"; then merge_topology=1221; else merge_topology=1211; fi
  fi
  if [[ "$case_name" == DIAG_R0_T50_SE* || -n "$focus" || -n "$merge_topology" || -n "$mc_topology" ]]; then
    # 从本次结果的网表、激励副本读取标注；读取时刻与终点取自文件。
    if [[ -f "$snapshot/read_schedule.csv" ]]; then
      details=$(sequence_title "$snapshot") || return
    else
      details=$(awk '
        /^\* R0 target weight:/ {weight="R0 target " $5}
        /^\* Target rows:/ {weight="target rows " $4}
        /^I_SE_R[0-3] / {bits=bits (($9+0)>0 ? "1" : "0"); if (($9+0)>0) {amp=$9; sub(/u$/, "", amp); start=$6; sub(/p$/, "", start)}}
        /^\.tran / {stop=$3; sub(/p$/, "", stop)}
        END {printf "SE %s µA per selected row · %s · X=%s · read %s ps · stop %s ps",amp,weight,bits,start,stop}
      ' "$snapshot/stimulus.inc" "$snapshot/deck.cir")
    fi
    if [[ -n "$merge_topology$mc_topology" ]]; then details="J$merge_topology$mc_topology · R0→R3 · $details"; fi
    label="<br><sup>$case_name · $details</sup>"
  fi
  # 85 列的 DIAG/U1 历史 CSV 只含 SE；有写线探针时同时画出 WL 和 BL。
  local -a write_currents=()
  if [[ -n "$mc_topology" || "$header" == *'I(I_WL_'* || "$header" == *'I(I_BL_'* ]]; then
    write_currents=(
      'I(I_WL_R0)'
      'I(I_WL_R1)'
      'I(I_WL_R2)'
      'I(I_WL_R3)'
      'I(I_BL_C0)'
      'I(I_BL_C1)'
      'I(I_BL_C2)'
      'I(I_BL_C3)'
    )
  else
    echo "当前 CSV 未采集 WL/BL；激励页仅显示实际采集的 SE。"
  fi

  python3 "$PLOTTER" "$raw" -x "$dest/stimulus.html" -t stacked -c dark -j 2pi \
    -w "Measured bus source currents | WL/BL write · SE activation${label}" -s \
    "${write_currents[@]}" \
    'I(I_SE_R0)' \
    'I(I_SE_R1)' \
    'I(I_SE_R2)' \
    'I(I_SE_R3)' || return

  python3 "$PLOTTER" "$raw" -x "$dest/weights.html" -t stacked -c dark -j 2pi \
    -w "Measured L_M2 storage currents | rows R0–R3, columns C0–C3${label}" -s \
    'I(L_M2|XBVM_R0C0)' \
    'I(L_M2|XBVM_R0C1)' \
    'I(L_M2|XBVM_R0C2)' \
    'I(L_M2|XBVM_R0C3)' \
    'I(L_M2|XBVM_R1C0)' \
    'I(L_M2|XBVM_R1C1)' \
    'I(L_M2|XBVM_R1C2)' \
    'I(L_M2|XBVM_R1C3)' \
    'I(L_M2|XBVM_R2C0)' \
    'I(L_M2|XBVM_R2C1)' \
    'I(L_M2|XBVM_R2C2)' \
    'I(L_M2|XBVM_R2C3)' \
    'I(L_M2|XBVM_R3C0)' \
    'I(L_M2|XBVM_R3C1)' \
    'I(L_M2|XBVM_R3C2)' \
    'I(L_M2|XBVM_R3C3)' || return

  if [[ -n "$mc_topology" ]]; then
    local row
    local -a extra_c1=()
    if [[ "$mc_topology" == 1221 ]]; then extra_c1=('P(BJ1|XSJTL_2_S2_C1)'); fi
    for row in 0 1 2 3; do
      python3 "$PLOTTER" "$raw" -x "$dest/bvm_R${row}_currents.html" -t stacked -c dark -j 2pi \
        -w "R${row} | SE branches, SL and storage currents${label}" -s \
        "I(R_SE|XBVM_R${row}C0)" \
        "I(R_SE|XBVM_R${row}C1)" \
        "I(R_SE|XBVM_R${row}C2)" \
        "I(R_SE|XBVM_R${row}C3)" \
        "I(L_SL|XBVM_R${row}C0)" \
        "I(L_SL|XBVM_R${row}C1)" \
        "I(L_SL|XBVM_R${row}C2)" \
        "I(L_SL|XBVM_R${row}C3)" \
        "I(L_M2|XBVM_R${row}C0)" \
        "I(L_M2|XBVM_R${row}C1)" \
        "I(L_M2|XBVM_R${row}C2)" \
        "I(L_M2|XBVM_R${row}C3)" || return
    done

    python3 "$PLOTTER" "$raw" -x "$dest/qb_input_output.html" -t stacked -c dark -j 2pi \
      -w "QB BJ1 and BJ3 | paired by cell${label}" -s \
      "P(BJ1|XBQ_R0C0)" \
      "P(BJ3|XBQ_R0C0)" \
      "P(BJ1|XBQ_R0C1)" \
      "P(BJ3|XBQ_R0C1)" \
      "P(BJ1|XBQ_R0C2)" \
      "P(BJ3|XBQ_R0C2)" \
      "P(BJ1|XBQ_R0C3)" \
      "P(BJ3|XBQ_R0C3)" \
      "P(BJ1|XBQ_R1C0)" \
      "P(BJ3|XBQ_R1C0)" \
      "P(BJ1|XBQ_R1C1)" \
      "P(BJ3|XBQ_R1C1)" \
      "P(BJ1|XBQ_R1C2)" \
      "P(BJ3|XBQ_R1C2)" \
      "P(BJ1|XBQ_R1C3)" \
      "P(BJ3|XBQ_R1C3)" \
      "P(BJ1|XBQ_R2C0)" \
      "P(BJ3|XBQ_R2C0)" \
      "P(BJ1|XBQ_R2C1)" \
      "P(BJ3|XBQ_R2C1)" \
      "P(BJ1|XBQ_R2C2)" \
      "P(BJ3|XBQ_R2C2)" \
      "P(BJ1|XBQ_R2C3)" \
      "P(BJ3|XBQ_R2C3)" \
      "P(BJ1|XBQ_R3C0)" \
      "P(BJ3|XBQ_R3C0)" \
      "P(BJ1|XBQ_R3C1)" \
      "P(BJ3|XBQ_R3C1)" \
      "P(BJ1|XBQ_R3C2)" \
      "P(BJ3|XBQ_R3C2)" \
      "P(BJ1|XBQ_R3C3)" \
      "P(BJ3|XBQ_R3C3)" || return

    python3 "$PLOTTER" "$raw" -x "$dest/bvm_sources_C1.html" -t stacked -c dark -j 2pi \
      -w "C1 | four BVM and QB sources${label}" -s \
      "V(SL_R0C1)" \
      "P(B_JS1|XBVM_R0C1)" \
      "P(B_JS2|XBVM_R0C1)" \
      "P(B_JM1|XBVM_R0C1)" \
      "P(B_JM2|XBVM_R0C1)" \
      "P(BJ1|XBQ_R0C1)" \
      "P(BJ2|XBQ_R0C1)" \
      "P(BJ3|XBQ_R0C1)" \
      "V(SL_R1C1)" \
      "P(B_JS1|XBVM_R1C1)" \
      "P(B_JS2|XBVM_R1C1)" \
      "P(B_JM1|XBVM_R1C1)" \
      "P(B_JM2|XBVM_R1C1)" \
      "P(BJ1|XBQ_R1C1)" \
      "P(BJ2|XBQ_R1C1)" \
      "P(BJ3|XBQ_R1C1)" \
      "V(SL_R2C1)" \
      "P(B_JS1|XBVM_R2C1)" \
      "P(B_JS2|XBVM_R2C1)" \
      "P(B_JM1|XBVM_R2C1)" \
      "P(B_JM2|XBVM_R2C1)" \
      "P(BJ1|XBQ_R2C1)" \
      "P(BJ2|XBQ_R2C1)" \
      "P(BJ3|XBQ_R2C1)" \
      "V(SL_R3C1)" \
      "P(B_JS1|XBVM_R3C1)" \
      "P(B_JS2|XBVM_R3C1)" \
      "P(B_JM1|XBVM_R3C1)" \
      "P(B_JM2|XBVM_R3C1)" \
      "P(BJ1|XBQ_R3C1)" \
      "P(BJ2|XBQ_R3C1)" \
      "P(BJ3|XBQ_R3C1)" || return

    python3 "$PLOTTER" "$raw" -x "$dest/local_path_C1.html" -t stacked -c dark -j 2pi \
      -w "C1 | row injections and column chain${label}" -s \
      "P(BJ3|XBQ_R0C1)" \
      "P(BJ1|XSJTL_0_C1)" \
      "P(BJ1|XCB_0_C1)" \
      "P(BJ2|XCB_0_C1)" \
      "P(BJ3|XBQ_R1C1)" \
      "P(BJ1|XSJTL_1_C1)" \
      "P(BJ1|XSJTL_1_S2_C1)" \
      "P(BJ1|XCB_1_C1)" \
      "P(BJ2|XCB_1_C1)" \
      "P(BJ3|XBQ_R2C1)" \
      "V(MERGE_2_C1)" \
      "P(BJ1|XSJTL_2_C1)" \
      "${extra_c1[@]}" \
      "V(LINK_2_C1)" \
      "P(BJ1|XCB_2_C1)" \
      "P(BJ2|XCB_2_C1)" \
      "P(BJ3|XBQ_R3C1)" \
      "V(MERGE_3_C1)" \
      "P(BJ1|XSJTL_3_C1)" \
      "P(BJ1|XCB_3_C1)" \
      "P(BJ2|XCB_3_C1)" \
      "V(OUT_C1)" || return
  fi

  if [[ -n "$merge_topology" ]]; then
    local -a stage2_extra=()
    if [[ "$merge_topology" == 1221 ]]; then stage2_extra=('P(BJ1|XSJTL_2_S2_C0)'); fi
    python3 "$PLOTTER" "$raw" -x "$dest/bvm_R2_currents.html" -t stacked -c dark -j 2pi \
      -w "R2 | SE branches, SL and storage currents${label}" -s \
      'I(R_SE|XBVM_R2C0)' \
      'I(R_SE|XBVM_R2C1)' \
      'I(R_SE|XBVM_R2C2)' \
      'I(R_SE|XBVM_R2C3)' \
      'I(L_SL|XBVM_R2C0)' \
      'I(L_SL|XBVM_R2C1)' \
      'I(L_SL|XBVM_R2C2)' \
      'I(L_SL|XBVM_R2C3)' \
      'I(L_M2|XBVM_R2C0)' \
      'I(L_M2|XBVM_R2C1)' \
      'I(L_M2|XBVM_R2C2)' \
      'I(L_M2|XBVM_R2C3)' || return

    python3 "$PLOTTER" "$raw" -x "$dest/bvm_R3_currents.html" -t stacked -c dark -j 2pi \
      -w "R3 | SE branches, SL and storage currents${label}" -s \
      'I(R_SE|XBVM_R3C0)' \
      'I(R_SE|XBVM_R3C1)' \
      'I(R_SE|XBVM_R3C2)' \
      'I(R_SE|XBVM_R3C3)' \
      'I(L_SL|XBVM_R3C0)' \
      'I(L_SL|XBVM_R3C1)' \
      'I(L_SL|XBVM_R3C2)' \
      'I(L_SL|XBVM_R3C3)' \
      'I(L_M2|XBVM_R3C0)' \
      'I(L_M2|XBVM_R3C1)' \
      'I(L_M2|XBVM_R3C2)' \
      'I(L_M2|XBVM_R3C3)' || return

    python3 "$PLOTTER" "$raw" -x "$dest/bvm_sources.html" -t stacked -c dark -j 2pi \
      -w "R2C0 and R3C0 | BVM and QB${label}" -s \
      'V(SL_R2C0)' \
      'P(B_JS1|XBVM_R2C0)' \
      'P(B_JS2|XBVM_R2C0)' \
      'P(B_JM1|XBVM_R2C0)' \
      'P(B_JM2|XBVM_R2C0)' \
      'P(BJ1|XBQ_R2C0)' \
      'P(BJ2|XBQ_R2C0)' \
      'P(BJ3|XBQ_R2C0)' \
      'V(SL_R3C0)' \
      'P(B_JS1|XBVM_R3C0)' \
      'P(B_JS2|XBVM_R3C0)' \
      'P(B_JM1|XBVM_R3C0)' \
      'P(B_JM2|XBVM_R3C0)' \
      'P(BJ1|XBQ_R3C0)' \
      'P(BJ2|XBQ_R3C0)' \
      'P(BJ3|XBQ_R3C0)' || return

    # 老 CSV 缺少 R0C0/R1C0 的完整观测时，跳过相应的新增页面。
    local cell probe
    for cell in R0C0 R1C0; do
      local -a cell_signals=(
        "I(L_M2|XBVM_${cell})"
        "I(R_SE|XBVM_${cell})"
        "I(L_SL|XBVM_${cell})"
        "V(SL_${cell})"
        "P(B_JS1|XBVM_${cell})"
        "P(B_JS2|XBVM_${cell})"
        "P(B_JM1|XBVM_${cell})"
        "P(B_JM2|XBVM_${cell})"
        "P(BJ1|XBQ_${cell})"
        "P(BJ2|XBQ_${cell})"
        "P(BJ3|XBQ_${cell})"
      )
      for probe in "${cell_signals[@]}"; do
        if [[ "$header" != *'"'"$probe"'"'* ]]; then
          echo "当前 CSV 缺少 $probe；跳过 cell_${cell}.html"
          continue 2
        fi
      done
      python3 "$PLOTTER" "$raw" -x "$dest/cell_${cell}.html" -t stacked -c dark -j 2pi \
        -w "${cell} | storage, read path and QB${label}" -s "${cell_signals[@]}" || return
    done

    python3 "$PLOTTER" "$raw" -x "$dest/local_path_C0.html" -t stacked -c dark -j 2pi \
      -w "C0 | R0–R3 QB injections and propagation${label}" -s \
      'P(BJ3|XBQ_R0C0)' \
      'P(BJ1|XSJTL_0_C0)' \
      'P(BJ1|XCB_0_C0)' \
      'P(BJ2|XCB_0_C0)' \
      'P(BJ3|XBQ_R1C0)' \
      'P(BJ1|XSJTL_1_C0)' \
      'P(BJ1|XSJTL_1_S2_C0)' \
      'P(BJ1|XCB_1_C0)' \
      'P(BJ2|XCB_1_C0)' \
      'P(BJ3|XBQ_R2C0)' \
      'V(MERGE_2_C0)' \
      'P(BJ1|XSJTL_2_C0)' \
      "${stage2_extra[@]}" \
      'V(LINK_2_C0)' \
      'P(BJ1|XCB_2_C0)' \
      'P(BJ2|XCB_2_C0)' \
      'P(BJ3|XBQ_R3C0)' \
      'V(MERGE_3_C0)' \
      'P(BJ1|XSJTL_3_C0)' \
      'P(BJ1|XCB_3_C0)' \
      'P(BJ2|XCB_3_C0)' \
      'V(OUT_C0)' || return
  fi

  if [[ -n "$focus" ]]; then
    python3 "$PLOTTER" "$raw" -x "$dest/bvm_R${focus}_currents.html" -t stacked -c dark -j 2pi \
      -w "R${focus} | SE, SL and storage currents${label}" -s \
      "I(R_SE|XBVM_R${focus}C0)" \
      "I(R_SE|XBVM_R${focus}C1)" \
      "I(R_SE|XBVM_R${focus}C2)" \
      "I(R_SE|XBVM_R${focus}C3)" \
      "I(L_SL|XBVM_R${focus}C0)" \
      "I(L_SL|XBVM_R${focus}C1)" \
      "I(L_SL|XBVM_R${focus}C2)" \
      "I(L_SL|XBVM_R${focus}C3)" \
      "I(L_M2|XBVM_R${focus}C0)" \
      "I(L_M2|XBVM_R${focus}C1)" \
      "I(L_M2|XBVM_R${focus}C2)" \
      "I(L_M2|XBVM_R${focus}C3)" || return

    python3 "$PLOTTER" "$raw" -x "$dest/bvm_R${focus}_read.html" -t stacked -c dark -j 2pi \
      -w "R${focus} | SL voltage, JS1, JS2 and QB BJ3${label}" -s \
      "V(SL_R${focus}C0)" \
      "V(SL_R${focus}C1)" \
      "V(SL_R${focus}C2)" \
      "V(SL_R${focus}C3)" \
      "P(B_JS1|XBVM_R${focus}C0)" \
      "P(B_JS1|XBVM_R${focus}C1)" \
      "P(B_JS1|XBVM_R${focus}C2)" \
      "P(B_JS1|XBVM_R${focus}C3)" \
      "P(B_JS2|XBVM_R${focus}C0)" \
      "P(B_JS2|XBVM_R${focus}C1)" \
      "P(B_JS2|XBVM_R${focus}C2)" \
      "P(B_JS2|XBVM_R${focus}C3)" \
      "P(BJ3|XBQ_R${focus}C0)" \
      "P(BJ3|XBQ_R${focus}C1)" \
      "P(BJ3|XBQ_R${focus}C2)" \
      "P(BJ3|XBQ_R${focus}C3)" || return

    python3 "$PLOTTER" "$raw" -x "$dest/cell_R${focus}C${focus}.html" -t stacked -c dark -j 2pi \
      -w "R${focus}C${focus} | storage and QB phases${label}" -s \
      "P(B_JM1|XBVM_R${focus}C${focus})" \
      "P(B_JM2|XBVM_R${focus}C${focus})" \
      "P(BJ1|XBQ_R${focus}C${focus})" \
      "P(BJ2|XBQ_R${focus}C${focus})" \
      "P(BJ3|XBQ_R${focus}C${focus})" || return

    python3 "$PLOTTER" "$raw" -x "$dest/local_path_C${focus}.html" -t stacked -c dark -j 2pi \
      -w "C${focus} | QB injection and 1211 propagation${label}" -s \
      "P(BJ3|XBQ_R0C${focus})" \
      "P(BJ1|XSJTL_0_C${focus})" \
      "P(BJ1|XCB_0_C${focus})" \
      "P(BJ2|XCB_0_C${focus})" \
      "P(BJ3|XBQ_R1C${focus})" \
      "P(BJ1|XSJTL_1_C${focus})" \
      "P(BJ1|XSJTL_1_S2_C${focus})" \
      "P(BJ1|XCB_1_C${focus})" \
      "P(BJ2|XCB_1_C${focus})" \
      "P(BJ3|XBQ_R2C${focus})" \
      "P(BJ1|XSJTL_2_C${focus})" \
      "P(BJ1|XCB_2_C${focus})" \
      "P(BJ2|XCB_2_C${focus})" \
      "P(BJ3|XBQ_R3C${focus})" \
      "P(BJ1|XSJTL_3_C${focus})" \
      "P(BJ1|XCB_3_C${focus})" \
      "P(BJ2|XCB_3_C${focus})" \
      "V(OUT_C${focus})" || return
  fi

  if [[ "$header" == *'V(OUT_R0C0)'* ]]; then
    python3 "$PLOTTER" "$raw" -x "$dest/res.html" -t stacked -c dark -j 2pi \
      -w "Measured independent QB outputs | 2 Ω each${label}" -s \
      'V(OUT_R0C0)' \
      'V(OUT_R0C1)' \
      'V(OUT_R0C2)' \
      'V(OUT_R0C3)' \
      'V(OUT_R1C0)' \
      'V(OUT_R1C1)' \
      'V(OUT_R1C2)' \
      'V(OUT_R1C3)' \
      'V(OUT_R2C0)' \
      'V(OUT_R2C1)' \
      'V(OUT_R2C2)' \
      'V(OUT_R2C3)' \
      'V(OUT_R3C0)' \
      'V(OUT_R3C1)' \
      'V(OUT_R3C2)' \
      'V(OUT_R3C3)' || return
  elif [[ -z "$focus" && -z "$merge_topology$mc_topology" ]]; then
    python3 "$PLOTTER" "$raw" -x "$dest/bvm_read_R0.html" -t stacked -c dark -j 2pi \
      -w "R0C0 | BVM read path and QB${label}" -s \
      'V(SL_R0C0)' \
      'P(B_JM1|XBVM_R0C0)' \
      'P(B_JM2|XBVM_R0C0)' \
      'P(B_JS1|XBVM_R0C0)' \
      'P(B_JS2|XBVM_R0C0)' \
      'P(B_SE|XBVM_R0C0)' \
      'P(BJ1|XBQ_R0C0)' \
      'P(BJ2|XBQ_R0C0)' \
      'P(BJ3|XBQ_R0C0)' \
      'I(R_SE|XBVM_R0C0)' \
      'I(L_SL|XBVM_R0C0)' || return

    python3 "$PLOTTER" "$raw" -x "$dest/bvm_read_R1.html" -t stacked -c dark -j 2pi \
      -w "R1C0 | BVM read path and QB${label}" -s \
      'P(B_JM1|XBVM_R1C0)' \
      'P(B_JM2|XBVM_R1C0)' \
      'P(B_JS1|XBVM_R1C0)' \
      'P(B_JS2|XBVM_R1C0)' \
      'P(BJ1|XBQ_R1C0)' \
      'P(BJ2|XBQ_R1C0)' \
      'P(BJ3|XBQ_R1C0)' \
      'I(R_SE|XBVM_R1C0)' \
      'I(L_SL|XBVM_R1C0)' || return

    python3 "$PLOTTER" "$raw" -x "$dest/bvm_read_R2.html" -t stacked -c dark -j 2pi \
      -w "R2C0 | BVM read path and QB${label}" -s \
      'P(B_JM1|XBVM_R2C0)' \
      'P(B_JM2|XBVM_R2C0)' \
      'P(B_JS1|XBVM_R2C0)' \
      'P(B_JS2|XBVM_R2C0)' \
      'P(BJ1|XBQ_R2C0)' \
      'P(BJ2|XBQ_R2C0)' \
      'P(BJ3|XBQ_R2C0)' \
      'I(R_SE|XBVM_R2C0)' \
      'I(L_SL|XBVM_R2C0)' || return

    python3 "$PLOTTER" "$raw" -x "$dest/bvm_read_R3.html" -t stacked -c dark -j 2pi \
      -w "R3C0 | BVM read path and QB${label}" -s \
      'V(SL_R3C0)' \
      'P(B_JM1|XBVM_R3C0)' \
      'P(B_JM2|XBVM_R3C0)' \
      'P(B_JS1|XBVM_R3C0)' \
      'P(B_JS2|XBVM_R3C0)' \
      'P(B_SE|XBVM_R3C0)' \
      'P(BJ1|XBQ_R3C0)' \
      'P(BJ2|XBQ_R3C0)' \
      'P(BJ3|XBQ_R3C0)' \
      'I(R_SE|XBVM_R3C0)' \
      'I(L_SL|XBVM_R3C0)' || return

    python3 "$PLOTTER" "$raw" -x "$dest/local_path.html" -t stacked -c dark -j 2pi \
      -w "C0 propagation | R0 to column output${label}" -s \
      'V(MERGE_0_C0)' \
      'P(BJ1|XSJTL_0_C0)' \
      'P(BJ1|XCB_0_C0)' \
      'P(BJ2|XCB_0_C0)' \
      'V(MERGE_1_C0)' \
      'P(BJ1|XSJTL_1_C0)' \
      'P(BJ1|XSJTL_1_S2_C0)' \
      'P(BJ1|XCB_1_C0)' \
      'P(BJ2|XCB_1_C0)' \
      'V(MERGE_2_C0)' \
      'P(BJ1|XSJTL_2_C0)' \
      'V(LINK_2_C0)' \
      'P(BJ1|XCB_2_C0)' \
      'P(BJ2|XCB_2_C0)' \
      'I(L4|XCB_2_C0)' \
      'I(L3|XBQ_R3C0)' \
      'V(MERGE_3_C0)' \
      'P(BJ1|XSJTL_3_C0)' \
      'P(BJ1|XCB_3_C0)' \
      'P(BJ2|XCB_3_C0)' \
      'V(OUT_C0)' || return
  fi

  if [[ "$header" != *'V(OUT_R0C0)'* ]]; then
    python3 "$PLOTTER" "$raw" -x "$dest/res.html" -t stacked -c dark -j 2pi \
      -w "Measured column outputs | C0–C3${label}" -s \
      'V(OUT_C0)' \
      'V(OUT_C1)' \
      'V(OUT_C2)' \
      'V(OUT_C3)' || return
  fi

  if [[ -n "$focus" || -n "$merge_topology$mc_topology" ]]; then return 0; fi

  # 旧 CSV 可能缺少整行分流探针；仅在历史重画时跳过新页。
  local col sig missing=""
  for col in 0 1 2 3; do
    for sig in "I(R_SE|XBVM_R0C$col)" "I(L_SL|XBVM_R0C$col)" "I(L_M2|XBVM_R0C$col)" \
               "V(SL_R0C$col)" "P(B_JS1|XBVM_R0C$col)" "P(B_JS2|XBVM_R0C$col)" "P(BJ3|XBQ_R0C$col)"; do
      [[ "$header" == *'"'"$sig"'"'* ]] || missing+=" $sig"
    done
  done
  if [[ -n "$missing" ]]; then
    if [[ "$mode" == solve && "$case_name" == DIAG_R0_T50_SE* ]]; then
      echo "本次新实验缺少 R0 探针:$missing" >&2; return 1
    fi
    echo "CSV 缺少以下 R0 探针，跳过两份整行诊断页:$missing"; return 0
  fi

  python3 "$PLOTTER" "$raw" -x "$dest/bvm_R0_currents.html" -t stacked -c dark -j 2pi \
    -w "R0 | SE branches, SL and storage currents${label}" -s \
    'I(R_SE|XBVM_R0C0)' \
    'I(R_SE|XBVM_R0C1)' \
    'I(R_SE|XBVM_R0C2)' \
    'I(R_SE|XBVM_R0C3)' \
    'I(L_SL|XBVM_R0C0)' \
    'I(L_SL|XBVM_R0C1)' \
    'I(L_SL|XBVM_R0C2)' \
    'I(L_SL|XBVM_R0C3)' \
    'I(L_M2|XBVM_R0C0)' \
    'I(L_M2|XBVM_R0C1)' \
    'I(L_M2|XBVM_R0C2)' \
    'I(L_M2|XBVM_R0C3)' || return

  python3 "$PLOTTER" "$raw" -x "$dest/bvm_R0_read.html" -t stacked -c dark -j 2pi \
    -w "R0 | SL voltage, JS1, JS2 and QB BJ3${label}" -s \
    'V(SL_R0C0)' \
    'V(SL_R0C1)' \
    'V(SL_R0C2)' \
    'V(SL_R0C3)' \
    'P(B_JS1|XBVM_R0C0)' \
    'P(B_JS1|XBVM_R0C1)' \
    'P(B_JS1|XBVM_R0C2)' \
    'P(B_JS1|XBVM_R0C3)' \
    'P(B_JS2|XBVM_R0C0)' \
    'P(B_JS2|XBVM_R0C1)' \
    'P(B_JS2|XBVM_R0C2)' \
    'P(B_JS2|XBVM_R0C3)' \
    'P(BJ3|XBQ_R0C0)' \
    'P(BJ3|XBQ_R0C1)' \
    'P(BJ3|XBQ_R0C2)' \
    'P(BJ3|XBQ_R0C3)' || return

}

if [[ ${1:-} == --html-only ]]; then
  [[ $# == 2 ]] || usage
  result=$(realpath -- "$2")
  [[ -s "$result/raw.csv" ]] || { echo "缺少 $result/raw.csv" >&2; exit 1; }
  dest=$(mktemp -d "$result/plots_XXXXXX")
  echo "重画目录: $dest"
  make_html "$result/raw.csv" "$dest" 2>&1 | tee "$dest/plot.log"
  exit 0
fi
[[ $# == 0 || ( $# == 1 && $1 == --html ) ]] || usage
[[ -f "$here/deck.cir" ]] || { echo '请从含 deck.cir 的 case 目录运行。' >&2; exit 1; }
mkdir -p "$here/results"
result=$(mktemp -d "$here/results/$(date +%Y%m%d_%H%M%S)_XXXXXX")
echo "本次结果目录: $result"
cd "$result"
printf 'started=%s\ncommand=%q -m -o raw.csv deck.cir\n' "$(date -Iseconds)" "$JOSIM" > run.txt
stage=准备输入
trap 'rc=$?; printf "finished=%s\nstage=%s\nexit=%s\n" "$(date -Iseconds)" "$stage" "$rc" >> run.txt; if ((rc)); then echo "$stage，退出码 $rc；结果保留在 $result" >&2; fi' EXIT
inputs=(deck.cir stimulus.inc sources_work run.sh)
if [[ -f "$here/read_schedule.csv" ]]; then inputs+=(read_schedule.csv); fi
for input in "${inputs[@]}"; do cp -RL -- "$here/$input" .; done
find "${inputs[@]}" -type f -print0 | sort -z | xargs -0 sha256sum > inputs.sha256
# 按引用文件所在目录解析 .include，确保所有引用都在本次副本中。
python3 - <<'PY'
from pathlib import Path
import shlex
root = Path.cwd()
def verify(path, ancestors):
    if not path.is_file() or not path.is_relative_to(root) or path in ancestors:
        raise SystemExit(f"缺失、外部或循环引用: {path}")
    for line in path.read_text().splitlines():
        parts = line.split(maxsplit=1)
        if parts and parts[0].lower() in (".include", "include"):
            name = shlex.split(parts[1])[0]
            verify((path.parent / name).resolve(), ancestors | {path})
verify(root / "deck.cir", set())
PY
stage=仿真失败
echo "JoSIM: $JOSIM -m -o raw.csv deck.cir"
set +e
"$JOSIM" -m -o raw.csv deck.cir 2>&1 | tee josim.log
status=("${PIPESTATUS[@]}")
set -e
printf 'solver_exit=%s\n' "${status[0]}" >> run.txt
(( status[0] == 0 )) || exit "${status[0]}"
(( status[1] == 0 )) || { stage=仿真成功但日志写入失败; exit "${status[1]}"; }
stage=仿真成功但探针记录失败
python3 - <<'PY'
import csv
with open("raw.csv", newline="") as src, open("probe_manifest.csv","x",newline="") as dst:
    header = next(csv.reader(src))
    writer = csv.writer(dst)
    writer.writerow(["column", "signal", "unit"])
    for i, name in enumerate(header, 1):
        writer.writerow([i, name, "s" if name=="time" else {"I":"A","V":"V","P":"rad"}.get(name[:1],"")])
PY
echo "CSV: $result/raw.csv"
if [[ ${1:-} == --html ]]; then
  stage=仿真成功但绘图失败
  rc=0; make_html "$result/raw.csv" "$result" solve 2>&1 | tee plot.log || rc=$?
  echo "plot_exit=$rc" >> run.txt
  ((rc == 0)) || exit "$rc"
  echo "HTML: $result/res.html"
else
  echo 'plot_exit=not_requested' >> run.txt
fi
stage=完成
