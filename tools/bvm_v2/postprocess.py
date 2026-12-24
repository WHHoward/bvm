"""Process only already-solved JoSIM CSVs. No registration or solver entry points."""
import csv
from concurrent.futures import ProcessPoolExecutor
import io
import json
import multiprocessing as mp
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys
import tempfile
import re

from vault import JS, PAGE, need, opened, sha
from registry import PINNED_JS

BLOCK = 16 * 1024**2
MAX_ROW = 1024**2


def workers():
    """Bound the pool by the scheduler and avoid fork from multithreaded hosts."""
    if len(os.listdir('/proc/self/task')) != 1:
        return 1
    return min(8, len(os.sched_getaffinity(0)))


def plan(run_path,override=None):
    groups = override or json.loads((run_path/'PLOT_GROUPS.json').read_bytes())
    pages = groups['default_pages']
    all_groups = {g['filename']:g for g in groups['plot_groups']}
    selected = [all_groups[n] for n in pages]
    scales = {g['y_group'] for g in selected if g.get('y_group')}
    members = [g for g in all_groups.values() if g.get('y_group') in scales]
    columns = list(dict.fromkeys(['time']+[s for g in selected+members for s in g['signals']]))
    return groups, selected, members, columns


def partitions(f, size):
    header = f.readline(MAX_ROW+1)
    need(len(header)<=MAX_ROW and header.endswith(b'\n'), 'RAW_HEADER')
    start = len(header)
    while start<size:
        end = min(size, start+BLOCK)
        if end<size:
            f.seek(end-1)
            need(len(f.readline(MAX_ROW+1))<=MAX_ROW, 'RAW_ROW_SIZE')
            end = f.tell()
        yield start,end,header
        start = end


def _block(args):
    """Bounded binary ranges, each starting and ending on JoSIM row boundaries."""
    import numpy as np
    import pandas as pd
    root,run,pin,names,cols,span = args
    start,end,header = span
    with opened(root,run+'/raw.csv',pin) as (f,_):
        f.seek(start)
        data=f.read(end-start)
    need(len(data)==end-start and b'"' not in data and b'\0' not in data,'RAW_BLOCK')
    rows=data.count(b'\n')+int(not data.endswith(b'\n'))
    need(data.count(b',')==rows*(len(names)-1),'RAW_WIDTH')
    frame=pd.read_csv(io.BytesIO(header+data),dtype=np.float64,
                      float_precision='round_trip',skip_blank_lines=False)
    need(list(frame)==names and len(frame)==rows and isinstance(frame.index,pd.RangeIndex)
         and np.isfinite(frame.to_numpy()).all(),'RAW_INVALID')
    return frame[cols].to_numpy(dtype=np.float64,copy=True)


def read_checked(root,run,pin,names,cols):
    """Check every column, returning only the data needed by QA and plotting."""
    import numpy as np
    import pandas as pd
    with opened(root,run+'/raw.csv',pin) as (f,_):
        jobs=[(root,run,pin,names,cols,x) for x in partitions(f,pin['size'])]
        need(jobs,'RAW_EMPTY')
        count=min(workers(),len(jobs))
        if count>1:
            with ProcessPoolExecutor(count,mp_context=mp.get_context('fork')) as pool:
                blocks=list(pool.map(_block,jobs))
        else:
            blocks=list(map(_block,jobs))
    return pd.DataFrame(np.concatenate(blocks),columns=cols)


def set_ranges(data, members):
    import numpy as np
    ps=(data.time*1e12).round(9)
    for scale in {g['y_group'] for g in members}:
        shared=[g for g in members if g['y_group']==scale]
        kinds={s[0] for g in shared for s in g['signals']}
        need(kinds in ({'I'},{'V'}),'SCALE_UNITS')
        factor,unit=(1e6,'µA') if kinds=={'I'} else (1e3,'mV')
        lo,hi=float('inf'),float('-inf')
        for g in shared:
            start,end=g['window_ps']
            vals=data.loc[(ps>=start)&(ps<end),g['signals']].to_numpy()
            need(vals.size and np.isfinite(vals).all(),'SCALE_WINDOW')
            lo=min(lo,float(vals.min())*factor)
            hi=max(hi,float(vals.max())*factor)
        pad=0.05*(hi-lo if hi>lo else max(abs(lo),1.0))
        for g in shared:
            g.update(y_unit=unit,y_range=[lo-pad,hi+pad])


def export_csv(frame, path, plateau):
    """Retain the original %.17g export, exact edge check and bitwise readback."""
    import numpy as np
    import pandas as pd
    bits=frame.to_numpy(dtype=np.float64).view(np.uint64)
    if plateau:
        changed=(bits[:-1,1:]!=bits[1:,1:]).any(axis=1)
        keep=np.r_[True,changed] | np.r_[changed,True]
        idx=np.flatnonzero(keep)
        cumulative=np.r_[0,np.cumsum(changed)]
        need(not np.any(np.diff(cumulative[idx])[np.diff(idx)>1]),'PLATEAU_EDGE')
        frame=frame.iloc[keep]
        bits=bits[keep]
    frame.to_csv(path,index=False,float_format='%.17g')
    recovered=pd.read_csv(path,dtype=np.float64,float_precision='round_trip')
    need(list(recovered)==list(frame) and np.array_equal(
        recovered.to_numpy().view(np.uint64),bits),'CSV_ROUNDTRIP')
    return len(frame)


def render_page(data, run_path, dest, env, group):
    import numpy as np
    name=group['filename']
    need(re.fullmatch(PAGE,name),'INVALID_PAGE')
    lo,hi=group['window_ps']
    cols=['time',*group['signals']]
    ps=(data.time*1e12).round(9)
    frame=data.loc[(ps>=lo)&(ps<hi),cols]
    need(len(frame),'EMPTY_WINDOW')
    title=f"{run_path.parent.parent.name} | {group['title']}"
    plateau=bool(group.get('merge_exact_plateaus'))
    if plateau:
        title+=(f"<span style='font-size:16px'>　[{lo:g}, {hi:g}) ps · 源触发时刻 · "
                "仅合并完全恒定平台；所有变化段保留原始采样。</span>")
    else:
        title+=f"<br><span style='font-size:18px'>[{lo:g}, {hi:g}) ps · 源触发时刻</span>"
    limits=['--y-range',*map(np.format_float_positional,group['y_range'])] if group.get('y_group') else []
    # Each plotter gets its own JS directory. Publish one verified copy afterwards.
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        d=Path(tmp)
        source=(dest if plateau else d)/Path(name).with_suffix('.csv')
        n=export_csv(frame,source,plateau)
        event_file=run_path/'EVENT_INDEX.csv'
        if group.get('ct_triggers'):
            with event_file.open() as src, (d/'ct_markers.csv').open('x') as out:
                reader=csv.DictReader(src)
                writer=csv.DictWriter(out,reader.fieldnames)
                writer.writeheader()
                writer.writerows(e for e in reader if e['source_start_ps'])
            event_file=d/'ct_markers.csv'
        if 'a3_markers' in group:
            from a3_pipeline import markers
            event_file=markers(event_file,d/'markers.csv',group['a3_markers'])
        res=sp.run([sys.executable,env['PLOTTER'],str(source),'-x',str(d/name),
                    '-t','stacked','-c','dark','-j','rad' if 'a5_scale' in group else '2pi','--source-events',str(event_file),
                    '--time-start-ps',str(lo),'--time-end-ps',str(hi),'--share-plotly',
                    *limits,'-w',title,'-s',*group['signals']],env=env,
                   stdout=sp.PIPE,stderr=sp.STDOUT)
        if res.returncode:
            (dest/(name+'.error.log')).write_bytes(res.stdout)
            raise RuntimeError('PLOT_FAILED_KEEP_RAW: '+name)
        js=(d/JS).read_bytes()
        need(sha(js)==PINNED_JS,'WRONG_JS')
        try:
            with (dest/JS).open('xb') as f:
                f.write(js)
        except FileExistsError:
            pass
        if 'a5_scale' in group:
            from a5 import apply_limits
            apply_limits(d/name,group)
        (d/name).rename(dest/name)
        return name.encode()+b'\n'+res.stdout, (f"{source.name}: {len(frame)} -> {n}" if plateau else None)


# Forked children share the read-only projection by copy-on-write. No persistent cache.
def _init_page(data,run_path,dest,env):
    global _context
    _context=(data,run_path,dest,env)


def _render(group):
    return render_page(*_context,group)


def draw(run_path,env,data,read_reference,override=None):
    spec,selected,members,cols=plan(run_path,override)
    if selected and selected[0].get("unwrap_rad"):
        import numpy as np
        data=data.copy()
        for k in data:
            if k.startswith("P("):
                data[k]=np.unwrap(data[k].to_numpy())
    if selected and 'a5_scale' in selected[0]:
        from a5 import scales
        scales(data,selected)
    need(list(data)==cols and len(data)>0,'PLOT_COLUMNS')
    set_ranges(data,members)
    spec['plot_groups']=selected
    dest=Path(tempfile.mkdtemp(prefix='plots_',dir=run_path))
    (dest/'PLOT_GROUPS.json').write_text(json.dumps(spec,ensure_ascii=False,indent=2)+'\n')
    shutil.copyfile(run_path/'EVENT_INDEX.csv',dest/'EVENT_INDEX.csv')
    with (run_path/'PROBE_MAP.csv').open() as f:
        rows=list(csv.DictReader(f))
    with (dest/'PROBE_MAP.csv').open('x') as f:
        fields=list(rows[0])
        if 'html_pages' not in fields:
            fields.append('html_pages')
        writer=csv.DictWriter(f,fields,lineterminator='\n')
        writer.writeheader()
        for row in rows:
            row['html_pages']='|'.join(g['filename'] for g in selected if row['signal'] in g['signals'])
            writer.writerow(row)
    # Start workers before the independent reference read. The reference
    # never enters the render processes, even via fork.
    available=workers()
    count=min(len(selected),max(1,available-1),4)
    args=(data,run_path,dest,env)
    if available>1:
        with ProcessPoolExecutor(count,mp_context=mp.get_context('fork'),
                                 initializer=_init_page,initargs=args) as pool:
            pending=[pool.submit(_render,g) for g in selected]
            reference=read_reference()
            results=[f.result() for f in pending]
    else:
        results=[render_page(*args,g) for g in selected]
        reference=read_reference()
    need(sha((dest/JS).read_bytes())==PINNED_JS,'WRONG_JS')
    (dest/'plot.log').write_bytes(b''.join(log for log,_ in results))
    return dest,reference, ('\n'.join([str(dest)]+[line for _,line in results if line])+'\n').encode()
