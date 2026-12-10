#!/usr/bin/env bash
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")" && pwd)
JOSIM=$(realpath -m -- "${JOSIM:-$here/../../../../../../build/josim-cli}")
export PLOTTER=$(realpath -m -- "${PLOTTER:-$here/../../../../../../scripts/josim-plot2.py}")

# 每次在独立结果目录运行，只复制当前工作文件。
mkdir -p "$here/results"
result=$(mktemp -d "$here/results/$(date +%Y%m%d_%H%M%S)_XXXXXX")
echo "本次结果目录: $result"
cd "$result"
printf 'started=%s\ncommand=%q -m -o raw.csv deck.cir\n' "$(date -Iseconds)" "$JOSIM" > run.txt
stage=准备输入
trap 'code=$?; printf "finished=%s\nstage=%s\nexit=%d\n" "$(date -Iseconds)" "$stage" "$code" >> run.txt; if ((code)); then echo "$stage（退出码 $code）。结果保留在 $result" >&2; fi' EXIT
cp -RL -- "$here"/{deck.cir,stimulus.inc,sources_work,run.sh,plot.sh,plot_signals.txt} .
find deck.cir stimulus.inc sources_work run.sh plot.sh plot_signals.txt -type f -print0 | sort -z | xargs -0 sha256sum > inputs.sha256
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
rc=0; "$JOSIM" -m -o raw.csv deck.cir > josim.log 2>&1 || rc=$?
echo "solver_exit=$rc" >> run.txt
(( rc == 0 )) || exit "$rc"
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
stage=仿真成功但绘图失败
rc=0; bash ./plot.sh raw.csv res.html > plot.log 2>&1 || rc=$?
echo "plot_exit=$rc" >> run.txt
if ((rc)); then cat plot.log >&2; exit "$rc"; fi
stage=仿真与绘图完成
printf 'CSV: %s/raw.csv\nHTML: %s/res.html\n' "$result" "$result"
