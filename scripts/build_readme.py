"""Build self-contained SVG images for GitHub. No JavaScript runs in the README."""
from collections import Counter, defaultdict
from datetime import date
from html import escape
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/readme"
DATA = json.loads((OUT / "public-data.json").read_text())
PORTRAIT = json.loads((OUT / "portrait.json").read_text())
ICONS = json.loads((OUT / "icons.json").read_text())
W = 780
CSS = """
:root{--bg:#0b1510;--edge:#234b34;--text:#e4f8e9;--dim:#a9c8b3;--grid:#172e20;--tile:#101f16;--accent:#4bef87;--soft:#28ad61;--shadow:#1b623b;--hl:#a0ffbd}
@media(prefers-color-scheme:light){:root{--bg:#f0faf2;--edge:#b8d8c2;--text:#13281b;--dim:#45644f;--grid:#d9ebde;--tile:#e7f5eb;--accent:#08773a;--soft:#186638;--shadow:#8fbd9e;--hl:#064d25}}
.bg{fill:var(--bg);stroke:var(--edge)} .tile{fill:var(--tile);stroke:var(--edge)} .grid{fill:var(--grid)} .accent{fill:var(--accent)} .soft{fill:var(--soft)} .shadow{fill:var(--shadow)} .highlight{fill:var(--hl)}
.label{fill:var(--text)} .dim{fill:var(--dim)} .accent-text{fill:var(--accent)} .rail{fill:none;stroke:var(--soft);stroke-width:2}
text{font-family:ui-monospace,SFMono-Regular,Consolas,Liberation Mono,monospace}
@keyframes cycle{0%,4%{opacity:.17} 22%,83%{opacity:1} 94%,100%{opacity:.17}}
@keyframes spark{0%,11%,90%,100%{opacity:0} 4%,7%{opacity:.64}}
@keyframes flips{0%,8%{opacity:.22;transform:scaleX(.25)} 24%,83%{opacity:1;transform:scaleX(1)} 95%,100%{opacity:.22;transform:scaleX(.25)}}
@keyframes meter{0%,5%{transform:scaleX(.04)} 27%,86%{transform:scaleX(1)} 100%{transform:scaleX(.04)}}
.anim{animation:cycle 13s infinite both}.spark{animation:spark 13s infinite both}.flip{transform-box:fill-box;transform-origin:center;animation:flips 13s infinite both}.meter{transform-box:fill-box;transform-origin:left;animation:meter 13s infinite both}
@media(prefers-reduced-motion:reduce){.anim,.flip,.meter,.spark{animation:none}.spark{opacity:0}}
"""

def rect(x,y,w,h,cls="",rx=2,attrs=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" class="{cls}" {attrs}/>'

def square(x,y,size,cls="",attrs=""):
    return rect(x,y,size,size,cls,max(0,round(size/9,1)),attrs)

def text(x,y,value,size=16,cls="label",bold=False,anchor="start"):
    return f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" text-anchor="{anchor}"'+ (' font-weight="700"' if bold else '')+'>'+escape(str(value))+'</text>'

def animated(body, delay=0, cls="anim"):
    return f'<g class="{cls}" style="animation-delay:{delay:.2f}s">{body}</g>'

def section(title, command):
    return square(22,18,9,"accent")+text(40,28,title,16,bold=True)+text(758,28,command,13,"dim",anchor="end")

def svg(name, title, body, h, w=W):
    (OUT / (name+".svg")).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="title"><title id="title">{escape(title)}</title><style>{CSS}</style>'
        +rect(.5,.5,w-1,h-1,"bg",10)+body+"</svg>\n"
    )

def block_word(word,x,y):
    glyphs={
    "K":["10001","10010","10100","11000","10100","10010","10001"],
    "E":["11111","10000","10000","11110","10000","10000","11111"],
    "V":["10001","10001","10001","10001","10001","01010","00100"],
    "I":["11111","00100","00100","00100","00100","00100","11111"],
    "N":["10001","11001","10101","10011","10001","10001","10001"]}
    return "".join(square(x+i*16,y+j*16,13,"grid") for i in range(31) for j in range(7))+ "".join(
       animated(square(x+(n*6+k)*16,y+j*16,13,"accent"), ((n*5+k+j*3)%15)*.055)
       if c=="1" else animated(square(x+(n*6+k)*16,y+j*16,13,"shadow"),((n+k+j)%6)*.065,"spark") if (n*11+k*5+j*3)%7==0 else ""
       for n,a in enumerate(word) for j,row in enumerate(glyphs[a]) for k,c in enumerate(row))

def hero():
    palette=("#0c2317","#17412a","#22613d","#2f8553","#3eb269","#57d684","#87eea4","#d7ffe2")
    light=("#1c4930","#286742","#338458","#409f66","#57b87b","#79cc94","#a3dfb5","#d0f1da")
    style="<style>"+ "".join(f".p{i}{{fill:{c}}}" for i,c in enumerate(palette))+"@media(prefers-color-scheme:light){"+ "".join(f".p{i}{{fill:{c}}}" for i,c in enumerate(light))+"}</style>"
    bands = []
    for y, row in enumerate(PORTRAIT):
        by_color = defaultdict(str)
        for x, val in enumerate(row):
            by_color[val] += f"M{23+x*4.65:.2f} {20+y*4.65:.2f}h4.15v4.15h-4.15z"
        bands.append(animated("".join(f'<path class="p{value}" d="{path}"/>' for value,path in by_color.items()), (y%13)*.05))
    grid = "".join(bands)
    svg("hero","Kevin. Backend-focused full-stack engineer. Applied AI. Seoul, South Korea.", style+grid+block_word("KEVIN",239,24)+
        text(239,162,"Backend-focused full-stack engineer",23,bold=True)+square(239,180,9,"accent")+text(257,189,"Applied AI   /   Seoul, South Korea   /   @kazakov7",15,"dim"),225)

def about():
    lines=[
        ("HEAD","AURORA: marketplace, booking logic and AI-assisted search"),
        ("build","NestJS + GraphQL backend; React / Next.js interfaces"),
        ("train","EMILIA: Korean AI tutor for Uzbek speakers"),
        ("detect","YOLO / ONNX traffic signs; OpenCV drowsiness prototype"),
        ("ship","Docker and AWS deployment; Stripe payments in test mode"),
    ]
    out=section("about","git log --oneline")+ '<path class="rail anim" d="M28 62 V202"/>'
    for i,(tag,line) in enumerate(lines):
        y=65+i*34
        out+=animated(square(22,y-10,12,"accent")+text(48,y,tag,15,"accent-text",True)+text(115,y,line,16),i*.16)
    svg("about","About Kevin: full-stack projects, AI prototypes, and deployment",out,225)

def stack():
    groups = [
        ("01", "Frontend", (
            "React · Next.js · TypeScript · Redux · Apollo Client",
        ), (
            ("FAMORA", "Timed TOPIK exams with pause/resume and listening audio."),
            ("FAMORA", "Learner UI in Uzbek, English and Korean; exam admin."),
            ("AURORA", "Travel search and booking across languages."),
        )),
        ("02", "Backend & Data", (
            "Node.js · NestJS · Express · GraphQL · REST",
            "PostgreSQL · Prisma · MongoDB · Mongoose · Aggregation",
            "JWT · RBAC · WebSocket · Socket.IO",
        ), (
            ("FAMORA", "In-progress attempts stay on their original exam version."),
            ("FAMORA", "Transactional TOPIK imports; reruns don't duplicate exams."),
            ("AURORA", "Booking rules, live chat and Stripe test payments."),
        )),
        ("03", "Cloud, Auth & Media", (
            "AWS EC2 · Docker · NGINX · Linux · PM2",
            "Vercel · Cloudflare R2 · API testing",
        ), (
            ("FAMORA", "Signed media URLs and Google / Telegram sign-in."),
            ("AURORA", "Containerized API on EC2; Next.js frontend on Vercel."),
        )),
        ("04", "LLM, NLP & RAG", (
            "Python · Hugging Face Transformers · FastAPI",
            "NLP · LLM APIs · RAG · AI agents",
            "Fine-tuning · Gemma · LoRA / QLoRA · PEFT",
        ), (
            ("RAG", "Document Q&A: chunk, embed, retrieve and generate."),
            ("FASTAPI", "Async inference APIs with request validation."),
            ("EMILIA", "Fine-tuned Gemma adapters for a Korean tutor."),
            ("AURORA", "LLM extracts search filters; backend validates them."),
        )),
        ("05", "Machine Learning & Computer Vision", (
            "PyTorch · CNNs · OpenCV · YOLO · ONNX",
            "NumPy · Pandas · preprocessing & evaluation",
        ), (
            ("ROAD SIGN", "Fine-tuned YOLO runs in the browser with ONNX."),
            ("LUMINA", "OpenCV prototype detects prolonged eye closure."),
        )),
    ]
    out = section("stack / what I built", "$ show --stack --evidence")
    y = 46
    for i, (index, title, technologies, examples) in enumerate(groups):
        h = 63 + (len(technologies) - 1) * 22 + len(examples) * 26
        out += rect(22,y,736,h,"tile",7)
        out += animated(square(36,y+15,11,"accent"),i*.12)
        out += text(56,y+25,index,14,"accent-text",True) + text(91,y+25,title,20,bold=True)
        for j, tech in enumerate(technologies):
            out += text(38,y+51+j*22,tech,17,bold=True)
        for j,(project, proof) in enumerate(examples):
            baseline = y+77+(len(technologies)-1)*22+j*26
            out += rect(38,baseline-14,102,20,"grid",4)
            out += text(89,baseline,project,13,"accent-text",True,anchor="middle")
            out += text(155,baseline,proof,16)
        y += h+10
    svg("stack","Stack: frontend, backend and data, infrastructure, LLM and RAG, machine learning and computer vision. Examples from FAMORA, AURORA and EMILIA.",out,y+7)

def stats():
    counts=DATA["counts"]
    out=section("stats","public GitHub activity  /  "+DATA["as_of"])
    max_count=max(counts.values(),default=1) or 1
    for i,(label,n) in enumerate(counts.items()):
        x=22+i*148
        out+=rect(x,46,140,134,"tile",7)+text(x+13,160,label,16,"dim")+text(x+13,139,f"{n:,}",25,bold=True)
        rows=min(6,max(1,round(6*(n/max_count)**.35))) if n else 0
        for j in range(6):
            for k in range(8):
                out+=square(x+14+k*14,55+j*10,8,"grid") if j<6-rows else animated(square(x+14+k*14,55+j*10,8,"accent"),(.1*i+(5-j)*.09))
    svg("stats","Public commits, pull requests, issues, received stars and owned repositories",out,201)

def language():
    rows=list(DATA["languages"].items())
    top=rows[:5]
    if len(rows)>5: top.append(("Other",sum(v for k,v in rows[5:])))
    total=sum(n for k,n in top)
    slots=[n*100//total for k,n in top]
    for i in sorted(range(len(top)),key=lambda i: (top[i][1]*100)%total,reverse=True)[:100-sum(slots)]:
        slots[i]+=1
    colors={"TypeScript":"#3178c6","JavaScript":"#d9a718","Python":"#3c85c0","CSS":"#8b68c8","HTML":"#e34c26","Jupyter Notebook":"#e68b3f","Other":"#926e73"}
    out=section("languages","public non-fork repos  /  source bytes")
    tiles=[colors.get(k,"#ad4259") for (k,n),rounded in zip(top,slots) for _ in range(rounded)]
    assert len(tiles)==100
    for i,color in enumerate(tiles):
        out+=animated(square(23+(i%50)*14.75,54+(i//50)*17,11,attrs=f'fill="{color}"'),(i%50)*.025)
    for i,((k,n),rounded) in enumerate(zip(top,slots)):
        x=23+(i%3)*249
        y=110+(i//3)*27
        out+=square(x,y-10,9,attrs=f'fill="{colors.get(k,"#ad4259")}"')+text(x+16,y,k+"  "+(str(rounded)+"%" if rounded else "<1%"),15,"label")
    svg("languages","Public repository language mix by GitHub-reported source bytes, not proficiency",out,161 if len(top)>3 else 135)

def streak():
    calendar=DATA["calendar"]
    levels=calendar["levels"]
    dates=sorted(date.fromisoformat(d) for d in levels)
    best=set(calendar["longest"])
    offset=(dates[0].weekday()+1)%7
    first={"month":None}
    out=section("streak","GitHub contribution calendar")
    for i,d in enumerate(dates):
        col,row=divmod(i+offset,7)
        x=24+col*13.65
        level=levels[d.isoformat()]
        if d.day<=7 and d.month!=first["month"] and (row==0 or i==0):
            out+=text(x,53,d.strftime("%b"),11,"dim")
            first["month"]=d.month
        cls=["grid","shadow","soft","accent","highlight"][max(0,min(4,level))]
        sq=square(x,65+row*13.65,10,cls)
        out+=animated(sq,i*.004) if d.isoformat() in best else sq
    out+=text(24,183,f"Longest streak in this calendar: {len(best)} days",17,bold=True)
    if calendar.get("total") is not None:
        out+=text(757,183,f'{calendar["total"]:,} contributions shown',15,"dim",anchor="end")
    svg("streak","GitHub public contribution heatmap. Longest observed daily streak: "+str(len(best))+" days",out,206)

PROJECTS=[
  ("01","aurora","AURORA","Full-stack travel marketplace","NestJS / GraphQL / Next.js"),
  ("02","emilia","EMILIA AI","Korean tutor for Uzbek learners","LLM / Gemma / LoRA"),
  ("03","road-signs","Korean Road Sign Studio","Bilingual sign detection dashboard","YOLO / ONNX / React"),
  ("04","lumina","Lumina Eye","Eye-closure detection prototype","Python / OpenCV / MediaPipe")
]

def projects():
    svg("projects","Projects",section("projects","git remote -v"),42)
    for index,key,title,desc,tags in PROJECTS:
        body=animated(square(17,16,9,"accent"))+text(34,26,index,13,"accent-text",True)+text(364,24,"VIEW REPO >",12,"dim",anchor="end")+text(17,57,title,20,bold=True)+text(17,82,desc,14)+text(17,108,tags,12,"dim")
        svg("project-"+key,title+": "+desc,body,124,380)

def links_footer():
    svg("links","Find Kevin on GitHub and view projects and portfolio",section("links","open profiles & demos"),42)
    for key,label in [("github","GitHub"),("portfolio","Portfolio"),("live","AURORA demo")]:
        svg("link-"+key,label,animated(square(16,20,11,"accent"))+text(37,31,label,19,bold=True)+text(230,31,"↗",20,"accent-text",anchor="end"),52,245)
    out=section("git push origin main","profile ready")
    out+="".join(square(22+k*18,48,14,"grid") for k in range(41))
    out+=animated("".join(square(22+k*18,48,14,"accent") for k in range(41)),0,"meter")
    out+=text(22,90,"Everything up-to-date",17,bold=True)
    svg("footer","Everything up-to-date",out,106)

hero(); about(); stack(); stats(); language(); streak(); projects(); links_footer()
