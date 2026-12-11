#!/usr/bin/env bash
set -euo pipefail
# 各 case 的 run.sh 链接到本文件；按调用位置选择工作网表。
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
repo=$(git -C "$here" rev-parse --show-toplevel)
JOSIM=$(realpath -m -- "${JOSIM:-$repo/build/josim-cli}")
PLOTTER=$(realpath -m -- "${PLOTTER:-$repo/scripts/josim-plot2.py}")
usage() { echo '用法: bash run.sh | bash run.sh --html | bash run.sh --html-only results/运行目录' >&2; exit 2; }

make_html() {
  local raw=$1 dest=$2
  local case_name
  case_name=$(basename -- "$(dirname -- "$(dirname -- "$(dirname -- "$raw")")")")
  python3 "$PLOTTER" "$raw" -x "$dest/res.html" -t stacked -c dark -j 2pi \
    -w "$case_name | Buffered SUM | B0 to B5" -s \
    "V(SUM_OUT_B0)" \
    "V(SUM_OUT_B1)" \
    "V(SUM_OUT_B2)" \
    "V(SUM_OUT_B3)" \
    "V(SUM_OUT_B4)" \
    "V(SUM_OUT_B5)" || return

  python3 "$PLOTTER" "$raw" -x "$dest/bvm_res.html" -t stacked -c dark -j 2pi \
    -w "$case_name | Local columns | before final CB" -s \
    "V(LINK_3_C0)" \
    "V(LINK_3_C1)" \
    "V(LINK_3_C2)" \
    "V(LINK_3_C3)" || return

  python3 "$PLOTTER" "$raw" -x "$dest/t1_in.html" -t stacked -c dark -j 2pi \
    -w "$case_name | Total T1 inputs | B0 to B5" -s \
    "V(OUT_C0)" \
    "V(T1_I_B1)" \
    "V(T1_I_B2)" \
    "V(T1_I_B3)" \
    "V(T1_I_B4)" \
    "V(T1_I_B5)" || return

  python3 "$PLOTTER" "$raw" -x "$dest/carry.html" -t stacked -c dark -j 2pi \
    -w "$case_name | Raw T1 carry pins | B0 to B5" -s \
    "V(C_B0)" \
    "V(C_B1)" \
    "V(C_B2)" \
    "V(C_B3)" \
    "V(C_B4)" \
    "V(C_B5)" || return

  python3 "$PLOTTER" "$raw" -x "$dest/t1_merge.html" -t stacked -c dark -j 2pi \
    -w "$case_name | Carry branch before CB | to B1 through B5" -s \
    "V(CARRY_MID_B1)" \
    "V(CARRY_MID_B2)" \
    "V(CARRY_MID_B3)" \
    "V(CARRY_MID_B4)" \
    "V(CARRY_MID_B5)" || return

  python3 "$PLOTTER" "$raw" -x "$dest/control.html" -t stacked -c dark -j 2pi \
    -w "$case_name | Write, row SE and B0 clock source / pin" -s \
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
    "V(CLK_B0)" || return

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
