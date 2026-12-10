"""Offline full-sample Local review pages using the pinned classic sep_comb layout."""
import base64
import csv
import html
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
import zlib

import numpy as np
import pandas as pd
from plotly.offline import get_plotlyjs

from cim import ROOT, binaries, check, load, sha, write
from local_array import CASES

STAGE = ROOT/"experiments/E3_local_array/07_C2_Local_Integration"
STYLE = """body{margin:20px auto;padding:0 24px;max-width:1650px;background:#14191e;color:#edf0f4;font:16px system-ui}h1{font-size:24px}button,a{color:#89d4ef}button{background:#24313d;border:1px solid #738596;border-radius:4px;padding:5px;cursor:pointer}td,th{text-align:left;padding:4px 10px;border-bottom:1px solid #46515c}code{overflow-wrap:anywhere}#g{height:78vh;min-height:640px}"""
JS = """
async function unpack(s){const bytes=Uint8Array.from(atob(s),x=>x.charCodeAt(0));
return new Float64Array(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer())}
const g=document.querySelector('#g');
function zoom(a,b){let u={};for(const k of Object.keys(layout).filter(k=>/^xaxis[0-9]*$/.test(k)))u[k+'.range']=[a,b];return Plotly.relayout(g,u)}
async function draw(){const x=await unpack(payload.x); const traces=[];
for(const d of payload.traces){let y=await unpack(d.packed);traces.push({name:d.name,x,y,
xaxis:d.xaxis,yaxis:d.yaxis,type:'scattergl',mode:'lines',hovertemplate:'%{x:.3f} ps · %{y:.7g} '+d.unit+'<extra>%{fullData.name}</extra>'});}
await Plotly.newPlot(g,traces,layout,{responsive:true,scrollZoom:true,displaylogo:false});
document.body.dataset.ready='1'}
draw().catch(e=>document.body.dataset.error=String(e));
"""


def packed(a):
    raw=np.ascontiguousarray(a,dtype="<f8").tobytes()
    compressed=zlib.compress(raw,6)
    check(zlib.decompress(compressed)==raw,"trace compression")
    return base64.b64encode(compressed).decode()


def page(run, df, manifest, classic, kind):
    ev=manifest["event_schedule"]["events"]
    reads=[e for e in ev if e["kind"]=="read"]
    all_names=list(df.columns[1:])
    if kind=="overview":
        names=[s for s in all_names if s.startswith(("I(I_SE","V(OUT","P(BJ1|XCB_3","P(BJ2|XCB_3"))]
        view=df; filename="res.html"
    elif kind=="column":
        names=[s for s in all_names if (s.startswith("P(BJ3|XBQ") and s.endswith("C0)")) or
               ("|XSJTL_" in s or "|XCB_" in s) and s.endswith("C0)") or s=="V(OUT_C0)"]
        # Last five read slots include consecutive full selections and a quiet slot.
        view=df.loc[df.time>=reads[-5]["start_ps"]/1e12]; filename="res_column_C0.html"
    else:
        names=[s for s in all_names if s.startswith("I(L_M2|") or s.endswith("|XBVM_R0C0)") and s.startswith(("P(B_JM","I(L_M1","I(L_M3","I(L_PM"))]
        start=reads[0]["start_ps"]-100
        stop=reads[1]["end_ps"]
        view=df.loc[(df.time>=start/1e12)&(df.time<stop/1e12)]; filename="res_storage.html"
    xx=view.time.to_numpy()*1e12
    proto=classic.seperate_combined_layout(view.iloc[:1],SimpleNamespace(subset=names,jump="2pi"))
    proto.update_layout(template="plotly_dark",margin=dict(l=85,r=30,t=20,b=50),hovermode="closest")
    for annotation in proto.layout.annotations:
        if annotation.text=="Time (seconds)": annotation.text="Time (ps)"
    payload=dict(x=packed(xx),traces=[])
    for trace in proto.data:
        s=trace.name
        unit={"I":"A","V":"V","P":"turn (rad/2π)"}[s[0]]
        yy=view[s].to_numpy()
        if s.startswith("P("): yy=yy*classic.pfact("2pi")
        payload["traces"].append(dict(name=s,xaxis=trace.xaxis,yaxis=trace.yaxis,unit=unit,packed=packed(yy)))
        axis=trace.yaxis.replace("y","yaxis")
        proto.layout[axis].title.text={"V":"Voltage (V)","P":"Phase (turn, rad/2π)","I":"Current (A)"}[s[0]]
    layout=json.loads(proto.to_json())["layout"]
    for k in list(layout):
        if k.startswith("xaxis") and k!="xaxis": layout[k]["matches"]="x"
    ticks=[e for e in ev if xx[0]-1e-6<=e["start_ps"]<=xx[-1]]
    layout["shapes"]=[dict(type="line",x0=e["start_ps"],x1=e["start_ps"],xref="x",yref="paper",y0=0,y1=1,
                       line=dict(color="#81919f",width=1,dash="dot"),layer="below") for e in ticks]
    cols=pd.read_csv(run/"columns.csv")
    prog=pd.read_csv(run/"programming.csv"); cells=pd.read_csv(run/"cells.csv")
    content="<table><thead><tr><th>事件 · 窗口 ps</th><th>激励 / 物理位图</th><th>预期 C0…C3 · Y</th><th>实测 OUT 净面积 / Φ₀，C0…C3</th></tr></thead><tbody>"
    for e in ticks:
        a,b=e['start_ps'],e['end_ps']; row=cols[cols.event==e["number"]]
        exp=" ".join(map(str,e.get("expected_counts",[])))
        obs=" · ".join(f"{x:.5g}" for x in row.net_phi0)
        content+=f"<tr><td><button onclick='zoom({a},{b})'>#{e['number']} [{a},{b})</button></td><td>{e['label']} · {'/'.join(e['expected_rows'])}</td><td>{exp}　{e.get('expected_y','')}</td><td>{obs}</td></tr>"
    content+="</tbody></table>"
    if kind=="storage":
        content+="<h2>事件后 L_M2 窗均值（µA）</h2><p>每行按 R0…R3、组内 C0…C3。上图为连续波形。</p><table>"
        for e in ev:
            table=cells if e["kind"]=="read" else prog
            v=table.loc[table.event==e["number"],"lm2_post_A"].to_numpy().reshape(4,4)*1e6
            content+=f"<tr><td>#{e['number']} · {e['label']} · {'/'.join(e['expected_rows'])}</td>"+"".join("<td>"+" ".join(f"{x:.3f}" for x in r)+"</td>" for r in v)+"</tr>"
        content+="</table>"
    digest=manifest["raw"]["sha256"]
    title=f"{run.name} · {kind}"
    text=(f"<!doctype html><meta charset=utf-8><title>{title}</title><style>{STYLE}</style><h1>{title}</h1>"
          f"<p>行权重 {manifest['event_schedule']['row_weights']} · 显示 {xx[0]:.2f}–{xx[-1]:.2f} ps · {len(xx):,} 个实存样点。"
          f"虚线标记事件起点，可点表格定位。<button onclick='zoom({xx[0]},{xx[-1]})'>还原视图</button></p>"
          f"<small>raw SHA-256 <code>{digest}</code></small><div id=g></div>{content}"
          "<script>"+get_plotlyjs()+"</script><script>const payload="+json.dumps(payload,separators=(",",":"))+
          ";const layout="+json.dumps(layout,ensure_ascii=False)+";"+JS+"</script>")
    path=run/filename
    with path.open("x") as out: out.write(text)
    return dict(file=filename,bytes=path.stat().st_size,sha256=sha(path),raw_sha256=digest,
                start_ps=xx[0],last_ps=xx[-1],samples=len(xx),signals=names)


def main():
    _,plotter=binaries()
    src=plotter.ROOT/"fixture/josim-plot2.py"
    spec=importlib.util.spec_from_file_location("classic",src)
    classic=importlib.util.module_from_spec(spec);spec.loader.exec_module(classic)
    nav=[]
    for case in CASES:
        run=ROOT/"runs"/f"C2_LOCAL4X4_{case}_A01"
        m=load(run/"manifest.json")
        df=pd.read_csv(run/"raw.csv",float_precision="round_trip")
        kinds=["overview"]
        if case in ("U1","MIX"): kinds+=["column"]
        if case=="MIX": kinds+=["storage"]
        pages=[page(run,df,m,classic,k) for k in kinds]
        check(sha(run/"raw.csv")==m["raw"]["sha256"],"raw drift")
        write(run/"review_manifest.json",dict(classic_sha256=sha(src),pages=pages))
        for p in pages: nav.append((run.name,p["file"]))
    # Relative navigation matches the unpacked review ZIP and local run tree via local index.
    for filename,prefix in (("index.html","../../../runs/"),("review_index.html","")):
        links="".join(f'<li><a href="{prefix}{r}/{f}">{r} · {f}</a></li>' for r,f in nav)
        (STAGE/filename).write_text("<!doctype html><meta charset=utf-8><title>C2 Local</title><style>"+STYLE+
            "</style><h1>C2 Local 4×4 · 波形索引</h1><ul>"+links+"</ul>")


if __name__=="__main__": main()
