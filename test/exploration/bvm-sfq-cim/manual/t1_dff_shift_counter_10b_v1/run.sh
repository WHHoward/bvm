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
  # 两种入口只使用 raw.csv 同目录中的分组、探针与事件快照。
  python3 - "$PLOTTER" "$raw" "$dest" <<'PY'
from pathlib import Path
import csv, json, subprocess, sys

plotter, raw, dest = map(Path, sys.argv[1:])
snapshot = raw.parent
events = snapshot / "EVENT_INDEX.csv"
groups = json.loads((snapshot / "PLOT_GROUPS.json").read_text())["plot_groups"]
with (snapshot / "PROBE_MAP.csv").open() as f:
    probes = {row["signal"] for row in csv.DictReader(f)}
with raw.open() as f:
    columns = set(next(csv.reader(f)))
frames = {}
with events.open() as f:
    for e in csv.DictReader(f):
        if e["role"] == "result" and e["operation"] == "SHIFT":
            frames.setdefault(e["frame"], []).append(e["expected_Q_or_serial"])
expected = " | ".join("".join(bits) for bits in frames.values())
case = snapshot.parent.parent.name
for group in groups:
    signals = group["signals"]
    missing = set(signals) - (columns & probes)
    if missing:
        raise ValueError(f"Missing in CSV or probe map: {missing}")
    filename = group["filename"]
    if Path(filename).name != filename or not filename.endswith(".html"):
        raise ValueError(filename)
    title = f"{case} | {group['title']}<br>expected {expected} · source triggers (ps)"
    print(filename, flush=True)
    subprocess.run([sys.executable, plotter, raw, "-x", dest / filename,
                    "-t", "stacked", "-c", "dark", "--source-events", events,
                    "-w", title, "-s", *signals], check=True)
PY
}

if [[ ${1:-} == --all ]]; then
  [[ $# == 1 && -d $here/N0 ]] || usage
  for case_dir in N0 N1 N2 N3 N4; do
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
inputs=(deck.cir stimulus.inc sources_work run.sh EVENT_INDEX.csv PROBE_MAP.csv PLOT_GROUPS.json CASE_PLAN.json)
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
