#!/usr/bin/env bash
set -euo pipefail
# 全程状态图共用脚本。直接快照当前工作副本，重画只读运行目录。
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
repo=$(git -C "$here" rev-parse --show-toplevel)
JOSIM=$(realpath -m -- "${JOSIM:-$repo/build/josim-cli}")
PLOTTER=$(realpath -m -- "${PLOTTER:-$repo/scripts/josim-plot2.py}")
usage() {
  echo 'bash run.sh [--html] | --html-only results/ID [--page res_t1_state.html] [--time-start-ps 3140 --time-end-ps 3260]' >&2
  exit 2
}

# 所有图按实际运行快照生成，时间窗为绝对 ps，左闭右开。
make_html() {
  local result=$1
  shift
  python3 - "$PLOTTER" "$result" "$@" <<'PYTHON'
from pathlib import Path
import argparse, csv, json, math, shutil, subprocess, sys, tempfile
import numpy as np
import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument('plotter')
parser.add_argument('result', type=Path)
parser.add_argument('--page', action='append', help='可重复指定页面文件名')
parser.add_argument('--time-start-ps', type=float)
parser.add_argument('--time-end-ps', type=float)
args = parser.parse_args()
r = args.result.resolve()
spec = json.loads((r/'PLOT_GROUPS.json').read_text())
pages = {g['filename']: g for g in spec['plot_groups']}
selected = list(dict.fromkeys(args.page or spec['default_pages']))
if any(f not in pages or Path(f).name != f or not f.endswith('.html') for f in selected):
    parser.error('可选页面 ' + ', '.join(pages))
spec['plot_groups'] = [pages[f] for f in selected]
for group in spec['plot_groups']:
    lo, hi = group['window_ps']
    if args.time_start_ps is not None:
        lo = args.time_start_ps
    if args.time_end_ps is not None:
        hi = args.time_end_ps
    if not 0 <= lo < hi or not math.isfinite(hi):
        parser.error('需要 0 ≤ start < end，单位 ps')
    group['window_ps'] = [lo, hi]
with (r/'PROBE_MAP.csv').open() as src:
    rows = list(csv.DictReader(src))
with (r/'raw.csv').open() as src:
    columns = next(csv.reader(src))
known = {row['signal'] for row in rows} & set(columns)
for group in spec['plot_groups']:
    missing = set(group['signals']) - known
    if missing:
        parser.error(f'探针缺失 {missing}')

# 按组从完整窗口计算显示范围。单独重画某一笔时也纳入另一笔的输出窗。
scales = {g['y_group'] for g in spec['plot_groups'] if g.get('y_group')}
if scales:
    members = [g for g in pages.values() if g.get('y_group') in scales]
    cols = {s for g in members for s in g['signals']}
    data = pd.read_csv(r/'raw.csv', usecols=['time', *cols], float_precision='round_trip')
    ps = (data.time * 1e12).round(9)
    for scale in scales:
        shared = [g for g in members if g['y_group'] == scale]
        kinds = {s[0] for g in shared for s in g['signals']}
        if kinds not in ({'I'}, {'V'}):
            parser.error('统一纵轴仅支持同类电流或电压')
        factor, unit = (1e6, 'µA') if kinds == {'I'} else (1e3, 'mV')
        ymin, ymax = math.inf, -math.inf
        for g in shared:
            start, end = g['window_ps']
            values = data.loc[(ps >= start) & (ps < end), g['signals']].to_numpy()
            if not values.size or not np.isfinite(values).all():
                parser.error(f"空窗口或非有限值: {g['filename']}")
            ymin = min(ymin, float(values.min()) * factor)
            ymax = max(ymax, float(values.max()) * factor)
        pad = 0.05 * (ymax - ymin if ymax > ymin else max(abs(ymin), 1.0))
        for g in shared:
            g.update(y_unit=unit, y_range=[ymin - pad, ymax + pad])
    del data
dest = Path(tempfile.mkdtemp(prefix='plots_', dir=r))
print(dest, flush=True)
(dest/'PLOT_GROUPS.json').write_text(json.dumps(spec, ensure_ascii=False, indent=2)+'\n')
shutil.copyfile(r/'EVENT_INDEX.csv', dest/'EVENT_INDEX.csv')
with (dest/'PROBE_MAP.csv').open('x') as f:
    writer = csv.DictWriter(f, rows[0], lineterminator='\n')
    writer.writeheader()
    for row in rows:
        row['html_pages'] = '|'.join(f for f in selected if row['signal'] in pages[f]['signals'])
        writer.writerow(row)
def state_csv(group):
    # 只去掉十路同时完全不变的平台内部点。比较键为原始 float64 位模式。
    lo, hi = group['window_ps']
    cols = ['time', *group['signals']]
    frame = pd.read_csv(r/'raw.csv', usecols=cols, float_precision='round_trip')[cols]
    ps = (frame.time * 1e12).round(9)
    frame = frame[(ps >= lo) & (ps < hi)]
    if frame.empty:
        parser.error('窗口内没有采样点')
    bits = frame.to_numpy(dtype=np.float64).view(np.uint64)
    changed = (bits[:-1, 1:] != bits[1:, 1:]).any(axis=1)
    keep = np.r_[True, changed] | np.r_[changed, True]
    selected = frame.iloc[keep]
    path = dest / Path(group['filename']).with_suffix('.csv')
    selected.to_csv(path, index=False, float_format='%.17g')
    recovered = pd.read_csv(path, dtype=np.float64, float_precision='round_trip')
    if not np.array_equal(recovered.to_numpy().view(np.uint64), bits[keep]):
        raise ValueError('派生 CSV 浮点回读不一致')
    # 相邻保留点跨过原行时，区间内（含左右端）必须没有变化边。
    idx = np.flatnonzero(keep)
    cumulative = np.r_[0, np.cumsum(changed)]
    if np.any(np.diff(cumulative[idx])[np.diff(idx) > 1]):
        raise ValueError('合并区间内存在变化')
    print(f"{path.name}: {len(frame)} -> {len(selected)}")
    return path

for group in spec['plot_groups']:
    name = group['filename']
    lo, hi = group['window_ps']
    title = f"{r.parent.parent.name} | {group['title']}<br><span style='font-size:18px'>[{lo:g}, {hi:g}) ps · 源触发时刻</span>"
    source = r/'raw.csv'
    if group.get('merge_exact_plateaus'):
        source = state_csv(group)
        # 单行标题留出空间给全程图的 13 个纵向源事件标签。
        title = (f"{r.parent.parent.name} | {group['title']}"
                 f"<span style='font-size:16px'>　[{lo:g}, {hi:g}) ps · 源触发时刻 · "
                 "仅合并完全恒定平台；所有变化段保留原始采样。</span>")
    with (dest/'plot.log').open('a') as log:
        print(name, file=log, flush=True)
        limits = ['--y-range', *map(np.format_float_positional, group['y_range'])] if group.get('y_group') else []
        subprocess.run([sys.executable, args.plotter, source, '-x', dest/name,
                        '-t', 'stacked', '-c', 'dark', '-j', '2pi', '--source-events', r/'EVENT_INDEX.csv',
                        '--time-start-ps', str(lo), '--time-end-ps', str(hi), '--share-plotly',
                        *limits, '-w', title, '-s', *group['signals']], check=True, stdout=log, stderr=log)
PYTHON
}

if [[ ${1:-} == --html-only ]]; then
  [[ $# -ge 2 && -s "$2/raw.csv" ]] || usage
  make_html "$2" "${@:3}"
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
inputs=(deck.cir stimulus.inc sources_work run.sh EVENT_INDEX.csv PROBE_MAP.csv PLOT_GROUPS.json CASE_MANIFEST.json SOURCE_MANIFEST.json WRITE_INDEX.csv)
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
# 将求解与后处理作为整个函数预先解析，避免求解期间脚本更新影响状态记录。
solve_snapshot() {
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
    writer = csv.writer(dst, lineterminator='\n')
    writer.writerow(["column", "signal", "unit"])
    for i, name in enumerate(header, 1):
        writer.writerow([i, name, "s" if name=="time" else {"I":"A","V":"V","P":"rad"}.get(name[:1],"")])
PY
echo "CSV: $result/raw.csv"
if [[ ${1:-} == --html ]]; then
  stage=仿真成功但绘图失败
  rc=0; make_html "$result" || rc=$?
  echo "plot_exit=$rc" >> run.txt
  ((rc == 0)) || exit "$rc"

else
  echo 'plot_exit=not_requested' >> run.txt
fi
stage=完成
}
solve_snapshot "$@"; exit "$?"
