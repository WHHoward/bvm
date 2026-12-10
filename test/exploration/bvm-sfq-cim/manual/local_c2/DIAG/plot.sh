#!/usr/bin/env bash
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")" && pwd)
PLOTTER=${PLOTTER:-"$here/../../../../../../scripts/josim-plot2.py"}
# 第三个参数可指定另一份曲线清单，复用同一个 CSV。
raw=${1:?用法: bash plot.sh raw.csv 输出.html [曲线清单.txt]}
out=${2:?请指定输出 HTML}
list=${3:-"$here/plot_signals.txt"}
mapfile -t signals < <(sed 's/\r$//; /^[[:space:]]*$/d' "$list")
[[ -f "$list" && ${#signals[@]} -gt 0 ]] || { echo "曲线清单缺失或为空: $list" >&2; exit 1; }
python3 - "$raw" "${signals[@]}" <<'PY'
import csv, sys
with open(sys.argv[1], newline="") as stream:
    header = next(csv.reader(stream))
missing = [name for name in sys.argv[2:] if name not in header]
if missing:
    sys.exit("CSV 缺少绘图列: " + ", ".join(missing))
PY
[[ ! -e "$out" ]] || { echo "输出已存在，请换一个 HTML 文件名: $out" >&2; exit 1; }
python3 "$PLOTTER" "$raw" -x "$out" -t sep_comb -j 2pi -c dark -s "${signals[@]}"
test -s "$out"
