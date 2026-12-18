"""Render the visual README strips. Edit assets/layout.json, then run this file."""
from html import escape
import json
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, tostring

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
D = json.loads((ASSETS / "layout.json").read_text())
W = 794
MONO = "ui-monospace, Consolas, Liberation Mono, monospace"
SANS = "system-ui, Microsoft YaHei, PingFang SC, Noto Sans CJK SC, sans-serif"
INK, GREEN, MUTED = "#222b25", "#315f48", "#506258"
PAPER, PANEL, TOP, EDGE = "#f8faf7", "#eff4ef", "#e4eee6", "#d1ddd2"


class Strip:
    def __init__(self, height, alt):
        self.svg = Element("svg", dict(xmlns="http://www.w3.org/2000/svg",width=str(W),
                                       height=str(height),viewBox=f"0 0 {W} {height}",role="img"))
        SubElement(self.svg, "title").text = alt

    def node(self, tag, **attrs):
        return SubElement(self.svg, tag, {k.replace("_","-"):str(v) for k,v in attrs.items()})

    def box(self, x, y, w, h, fill, rx=0, stroke="none"):
        self.node("rect",x=x,y=y,width=w,height=h,rx=rx,fill=fill,stroke=stroke)

    def rule(self, y, x1=18, x2=776):
        self.node("line",x1=x1,y1=y,x2=x2,y2=y,stroke=EDGE)

    def text(self, x, y, value, *, fill=INK, size=16, mono=True, bold=False, anchor="start"):
        self.node("text",x=x,y=y,fill=fill,font_size=size,font_family=MONO if mono else SANS,
                  font_weight="700" if bold else "400",text_anchor=anchor).text = value

    def save(self, name):
        (ASSETS / name).write_bytes(tostring(self.svg,encoding="utf-8",xml_declaration=True))


s = Strip(38, "$ ls projects/")
s.box(0,0,794,38,PAPER,5)
s.text(18,26,"$ ls projects/",fill=GREEN,size=17)
s.save("projects-label.svg")
for i,(name,url,desc,lang) in enumerate(D["projects"],1):
    s = Strip(51, f"{name} · {desc} · {lang}")
    s.box(0,0,794,51,PAPER)
    s.text(18,33,f"{i:02d}",fill=GREEN,size=13)
    s.text(58,33,name,size=19,mono=False,bold=True)
    s.text(253,32,desc,fill=MUTED,size=15,mono=False)
    s.text(742,32,lang,fill=GREEN,size=12,anchor="end")
    s.text(775,32,"↗",fill=GREEN,size=16,anchor="end")
    s.rule(50)
    s.save(f"project-{i}.svg")

s = Strip(151, "开发流程：从界面到上线。" + D["interests"])
s.box(1,1,792,149,PANEL,10,EDGE)
s.box(2,2,790,38,TOP,9)
s.box(2,24,790,16,TOP)
s.text(18,27,"$ cat workflow.log",fill=GREEN,size=17)
s.text(775,27,"从界面到上线",fill=MUTED,size=14,mono=False,anchor="end")
s.rule(40,1,793)
for i,(name,stack) in enumerate(D["workflow"]):
    x=18+i*194
    s.text(x,67,f"{i+1:02d}  {name}",fill=GREEN,size=15)
    s.text(x,92,stack,fill=MUTED,size=11.5)
    if i<3:
        s.node("line",x1=x+177,y1=52,x2=x+177,y2=101,stroke=EDGE)
s.rule(110)
s.text(18,135,"interests",fill=GREEN,size=13)
s.text(122,135,D["interests"],fill=MUTED,size=14,mono=False)
s.save("workflow-panel.svg")

tool_alt="完整技术栈和开发环境：" + "；".join(f"{k}: {v}" for k,v in D["toolbox"])
s = Strip(262,tool_alt)
s.box(1,1,792,260,PANEL,10,EDGE)
s.box(2,2,790,40,TOP,9)
s.box(2,24,790,18,TOP)
s.text(18,29,"$ ls ~/toolbox",fill=GREEN,size=17)
s.text(775,29,"完整技术栈与开发环境",fill=MUTED,size=14,mono=False,anchor="end")
s.rule(42,1,793)
for i,(label,values) in enumerate(D["toolbox"]):
    y=65+i*30
    s.text(18,y,label,fill=GREEN,size=14)
    s.text(172,y,values,size=14)
    if i<6:
        s.rule(y+10)
s.save("toolbox.svg")

label,uri=D["blog"]
s=Strip(62,f"{label} · {uri}")
s.box(1,1,792,60,PAPER,8,EDGE)
s.text(18,36,"$ ls links/",fill=GREEN,size=15)
s.text(174,36,label,fill=INK,size=17,bold=True,mono=False)
s.text(365,36,uri.removeprefix("https://").rstrip("/"),fill=MUTED,size=13)
s.text(775,36,"↗",fill=GREEN,size=16,anchor="end")
s.save("blog-link.svg")

def img(name,alt):
    return f'<img src="assets/{name}" width="794" alt="{escape(alt)}">'
def link(url,body):
    return f'<a href="{escape(url)}">{body}</a>'
workflow_alt="开发流程："+"；".join(f"{k}: {v}" for k,v in D["workflow"])+"。"+D["interests"]
project_lines=[img("projects-label.svg","$ ls projects/")]
for i,(name,url,desc,lang) in enumerate(D["projects"],1):
    project_lines.append(link(url,img(f"project-{i}.svg",f"{name} · {desc} · {lang}")))
sections=[
    img("terminal.png","Nian · 一只卡皮巴拉，写代码，也折腾 AI。"),
    "<br>\n  ".join(project_lines),
    img("workflow-panel.svg",workflow_alt),
    img("toolbox.svg",tool_alt),
    link("https://github.com/niancapy#js-contribution-activity",img("github-activity.svg","GitHub 公开统计与近 16 周贡献图")),
    link(uri,img("blog-link.svg",label+" ↗"))
]
readme="<!-- Edit assets/layout.json; run python3 scripts/render_layout.py. GitHub Actions updates only the activity SVG. -->\n"
readme+="\n\n".join(f"<p>\n  {section}\n</p>" for section in sections)+"\n"
(ROOT/"README.md").write_text(readme)
