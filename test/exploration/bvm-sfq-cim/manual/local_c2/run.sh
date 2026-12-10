#!/usr/bin/env bash
set -euo pipefail
# 各 case 的 run.sh 链接到本文件；按调用位置选择工作网表。
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
repo=$(git -C "$here" rev-parse --show-toplevel)
JOSIM=$(realpath -m -- "${JOSIM:-$repo/build/josim-cli}")
PLOTTER=$(realpath -m -- "${PLOTTER:-$repo/scripts/josim-plot2.py}")
usage() { echo '用法: bash run.sh | bash run.sh --html | bash run.sh --html-only results/运行目录' >&2; exit 2; }

make_html() {
  local raw=$1 dest=$2 header r c cell cb
  local -a stimulus=() weights=() readout=() path=() outputs=()
  IFS= read -r header < "$raw"
  # 旧 85 列工作副本只采集了 SE；新短实验同时采集 WL/BL/SE。
  if [[ "$header" == *'I(I_WL_'* || "$header" == *'I(I_BL_'* ]]; then
    for r in {0..3}; do stimulus+=("I(I_WL_R$r)"); done
    for c in {0..3}; do stimulus+=("I(I_BL_C$c)"); done
  else
    echo '当前 CSV 未采集 WL/BL；激励页仅显示实际采集的 SE。'
  fi
  for r in {0..3}; do
    stimulus+=("I(I_SE_R$r)")
    for c in {0..3}; do weights+=("I(L_M2|XBVM_R${r}C$c)"); done
  done
  # 封装同一条经典 CLI；所有图读取同一 raw.csv。
  plot_group() {
    local file=$1 layout=$2 title=$3
    shift 3
    python3 "$PLOTTER" "$raw" -x "$dest/$file.html" -t "$layout" -c dark -j 2pi -w "$title" -s "$@" &&
      test -s "$dest/$file.html"
  }
  plot_group stimulus square 'Measured bus source currents | WL/BL write · SE activation' "${stimulus[@]}" || return
  plot_group weights square 'Measured L_M2 storage currents | rows R0–R3, columns C0–C3' "${weights[@]}" || return
  for r in {0..3}; do
    cell="XBVM_R${r}C0"
    readout=("P(B_JM1|$cell)" "P(B_JM2|$cell)" "P(B_JS1|$cell)" "P(B_JS2|$cell)" "I(R_SE|$cell)" "I(L_SL|$cell)")
    if ((r==0 || r==3)); then readout+=("P(B_SE|$cell)" "V(SL_R${r}C0)"); fi
    for c in 1 2 3; do readout+=("P(BJ$c|XBQ_R${r}C0)"); done
    plot_group "bvm_read_R$r" sep_comb "R${r}C0 | BVM read path and QB" "${readout[@]}" || return
  done
  for r in {0..3}; do
    if ((r==3)); then path+=('I(L3|XBQ_R3C0)'); fi
    path+=("V(MERGE_${r}_C0)" "P(BJ1|XSJTL_${r}_C0)")
    if ((r==1)); then path+=('P(BJ1|XSJTL_1_S2_C0)'); fi
    if ((r==2)); then path+=('V(LINK_2_C0)'); fi
    cb="XCB_${r}_C0"; path+=("P(BJ1|$cb)" "P(BJ2|$cb)")
    if ((r==2)); then path+=('I(L4|XCB_2_C0)'); fi
  done
  path+=('V(OUT_C0)')
  plot_group local_path grid 'C0 propagation | R0 to column output' "${path[@]}" || return
  for c in {0..3}; do outputs+=("V(OUT_C$c)"); done
  plot_group res stacked 'Measured column outputs | C0–C3' "${outputs[@]}"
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
cp -RL -- "$here"/{deck.cir,stimulus.inc,sources_work,run.sh} .
find deck.cir stimulus.inc sources_work run.sh -type f -print0 | sort -z | xargs -0 sha256sum > inputs.sha256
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
  rc=0; make_html "$result/raw.csv" "$result" 2>&1 | tee plot.log || rc=$?
  echo "plot_exit=$rc" >> run.txt
  ((rc == 0)) || exit "$rc"
  echo "HTML: $result/res.html"
else
  echo 'plot_exit=not_requested' >> run.txt
fi
stage=完成
