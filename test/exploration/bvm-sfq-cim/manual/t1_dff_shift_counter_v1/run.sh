#!/usr/bin/env bash
set -euo pipefail
# 各 case 的 run.sh 链接到本文件；按调用位置选择工作网表。
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
repo=$(git -C "$here" rev-parse --show-toplevel)
JOSIM=$(realpath -m -- "${JOSIM:-$repo/build/josim-cli}")
PLOTTER=$(realpath -m -- "${PLOTTER:-$repo/scripts/josim-plot2.py}")
usage() { echo '批次目录 bash run.sh --all | 单例 bash run.sh | bash run.sh --html | bash run.sh --html-only results/运行目录' >&2; exit 2; }

make_html() {
  local raw=$1 dest=$2
  local case_name
  case_name=$(basename -- "$(dirname -- "$(dirname -- "$(dirname -- "$raw")")")")
  if [[ $case_name == D0 ]]; then
    python3 "$PLOTTER" "$raw" -x "$dest/res.html" -t stacked -c dark -j 2pi \
      -w "$case_name | DFF data, clock and Q" -s \
      "V(RAW_DATA)" \
      "V(DATA_PIN)" \
      "V(RAW_CLK)" \
      "V(CLK_PIN)" \
      "I(L3|XD0)" \
      "I(L2|XD0)" \
      "V(Q)" \
      "V(Q_LOAD)"
  else
    python3 "$PLOTTER" "$raw" -x "$dest/res.html" -t stacked -c dark -j 2pi \
      -w "$case_name | T1 and DFF | SERIAL_OUT = D2.q | ARITH_OVF = B2.C" -s \
      "V(RAW_COUNT)" \
      "V(T1_I_B0)" \
      "V(READ_B0)" \
      "V(SHIFT_D0)" \
      "I(L9|XT1_B0)" \
      "V(C_B0)" \
      "V(A_D0)" \
      "I(L3|XD0)" \
      "V(Q_D0)" \
      "V(READ_B1)" \
      "V(SHIFT_D1)" \
      "V(T1_I_B1)" \
      "I(L9|XT1_B1)" \
      "V(C_B1)" \
      "V(A_D1)" \
      "I(L3|XD1)" \
      "V(Q_D1)" \
      "V(READ_B2)" \
      "V(SHIFT_D2)" \
      "V(T1_I_B2)" \
      "I(L9|XT1_B2)" \
      "V(ARITH_OVF)" \
      "V(A_D2)" \
      "I(L3|XD2)" \
      "V(SERIAL_OUT)"
  fi
}

if [[ ${1:-} == --all ]]; then
  [[ $# == 1 && -d $here/D0 ]] || usage
  for case_dir in D0 S0 S1 S2 S3 S4; do
    (cd "$here/$case_dir" && bash run.sh --html)
  done
  exit 0
fi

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
inputs=(deck.cir stimulus.inc sources_work run.sh EVENT_INDEX.csv PROBE_MAP.csv)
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
