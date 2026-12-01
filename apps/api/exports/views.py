from __future__ import annotations

import html
import json


def _safe_html(data: object) -> str:
    return html.escape(json.dumps(data, ensure_ascii=False, default=str)).replace("</", "<\\/")


def graph_view(graph: dict) -> str:
    return (
        "<!doctype html><html lang='zh'><meta charset='utf-8'><title>Cairn 图谱</title>"
        "<style>body{background:#0b1020;color:#e8eef7;font:14px system-ui;margin:24px}"
        "svg{width:100%;height:80vh}line{stroke:#3dd6c355}circle{fill:#6c7cff}"
        "text{fill:#e8eef7;font-size:11px}</style><svg id='g'></svg><script>const d="
        + _safe_html(graph)
        + ";const s=document.getElementById('g'),ns='http://www.w3.org/2000/svg';"
        "d.nodes.forEach((n,i)=>{const a=i/Math.max(1,d.nodes.length)*Math.PI*2,"
        "x=innerWidth/2+Math.cos(a)*innerWidth*.35,y=innerHeight/2+Math.sin(a)*innerHeight*.3;"
        "n.x=x;n.y=y;const c=document.createElementNS(ns,'circle');"
        "c.setAttribute('cx',x);c.setAttribute('cy',y);c.setAttribute('r',6);s.appendChild(c);"
        "const t=document.createElementNS(ns,'text');t.textContent=n.label;"
        "t.setAttribute('x',x+9);t.setAttribute('y',y+4);s.appendChild(t)});"
        "const m=new Map(d.nodes.map(n=>[n.id,n]));d.links.forEach(e=>{"
        "const a=m.get(e.source),b=m.get(e.target);if(!a||!b)return;"
        "const l=document.createElementNS(ns,'line');"
        "for(const[k,v]of Object.entries({x1:a.x,y1:a.y,x2:b.x,y2:b.y}))l.setAttribute(k,v);"
        "s.appendChild(l)});</script></html>"
    )


def drift_view(data: dict) -> str:
    return (
        "<!doctype html><html lang='zh'><meta charset='utf-8'><title>Cairn 画像变化</title>"
        "<style>body{background:#0b1020;color:#e8eef7;font:14px system-ui;margin:24px}"
        "pre{white-space:pre-wrap;line-height:1.8}</style><h1>画像变化</h1><pre>"
        + html.escape(json.dumps(data, ensure_ascii=False, default=str))
        + "</pre></html>"
    )
