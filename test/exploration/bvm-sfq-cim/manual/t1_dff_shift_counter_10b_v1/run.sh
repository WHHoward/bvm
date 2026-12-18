#!/usr/bin/env bash
set -euo pipefail
# 各 case 的 run.sh 链接到本文件；按调用位置选择工作网表。
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
repo=$(git -C "$here" rev-parse --show-toplevel)
JOSIM=$(realpath -m -- "${JOSIM:-$repo/build/josim-cli}")
PLOTTER=$(realpath -m -- "${PLOTTER:-$repo/scripts/josim-plot2.py}")
usage() { echo '批次目录 bash run.sh --all | 单例 bash run.sh | bash run.sh --html | bash run.sh --html-only results/运行目录 [--plot-groups 文件.json]' >&2; exit 2; }

make_html() {
  local raw=$1 dest=$2
  # 重画只允许替换分组，事件和探针定义始终取自原运行。
  python3 - "$PLOTTER" "$raw" "$dest" "${3:-}" <<'PY'
from pathlib import Path
import csv, json, subprocess, sys

plotter, raw, dest = map(Path, sys.argv[1:4])
snapshot = raw.parent
events = snapshot / "EVENT_INDEX.csv"
group_file = Path(sys.argv[4]) if sys.argv[4] else snapshot / "PLOT_GROUPS.json"
group_bytes = group_file.read_bytes()
groups = json.loads(group_bytes)["plot_groups"]
with (snapshot / "PROBE_MAP.csv").open(newline="") as f:
    rows = list(csv.DictReader(f))
with raw.open(newline="") as f:
    header = next(csv.reader(f))
probes = {row["signal"] for row in rows}
if len(probes) != len(rows) or len(set(header)) != len(header):
    raise ValueError("Duplicate probe or CSV column")
pages = {signal: [] for signal in probes}
files = set()
for group in groups:
    filename, signals = group["filename"], group["signals"]
    if Path(filename).name != filename or not filename.endswith(".html") or filename in files:
        raise ValueError(filename)
    files.add(filename)
    missing = set(signals) - (set(header) & probes)
    if missing or not signals or len(signals) != len(set(signals)):
        raise ValueError(f"{filename}: missing {missing}, empty list or duplicate signal")
    for signal in signals:
        pages[signal].append(filename)

if dest != snapshot:
    (dest / "PLOT_GROUPS.json").write_bytes(group_bytes)
    with (dest / "PROBE_MAP.csv").open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        for row in rows:
            row["html_pages"] = "|".join(pages[row["signal"]])
            writer.writerow(row)
frames = {}
with events.open() as f:
    for e in csv.DictReader(f):
        if e["role"] == "result" and e["operation"] == "SHIFT":
            frames.setdefault(e["frame"], []).append(e["expected_Q_or_serial"])
expected = " | ".join("".join(bits) for bits in frames.values())
case = snapshot.parent.parent.name
for group in groups:
    signals = group["signals"]
    filename = group["filename"]
    note = {
        "res_t1_input.html": "实际 I 端 · COUNT、低位 carry 或 SHIFT 回填",
        "res_dff_output.html": "SHIFT 送出",
    }.get(filename, "")
    subtitle = f"expected {expected} · 源触发时刻 (ps)"
    if note:
        subtitle += f" · {note}"
    title = f"{case} | {group['title']}<br><span style='font-size:18px'>{subtitle}</span>"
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
  [[ $# == 2 || ( $# == 4 && $3 == --plot-groups && -f $4 ) ]] || usage
  result=$(realpath -- "$2")
  [[ -s "$result/raw.csv" ]] || { echo "缺少 $result/raw.csv" >&2; exit 1; }
  dest=$(mktemp -d "$result/plots_XXXXXX")
  echo "重画目录: $dest"
  make_html "$result/raw.csv" "$dest" "${4:-}" 2>&1 | tee "$dest/plot.log"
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
  rc=0; make_html "$result/raw.csv" "$result" 2>&1 | tee plot.log || rc=$?
  echo "plot_exit=$rc" >> run.txt
  ((rc == 0)) || exit "$rc"
  echo "HTML: $result/res.html"
else
  echo 'plot_exit=not_requested' >> run.txt
fi
stage=完成
