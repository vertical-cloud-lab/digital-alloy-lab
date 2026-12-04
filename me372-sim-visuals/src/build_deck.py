"""Build me372-sim-visuals/index.html and README.md from slides/*.json.

    python me372-sim-visuals/src/build_deck.py

Each slides/<topic>.json is a list of
  {"clip", "title", "notes": [...], "sources": [{"path", "pr", "commit"}], "script"}.
Slides whose clip file is missing are skipped.
"""
import html
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOPICS = [
    ("heat", "Heat transfer"),
    ("fluids", "Fluid dynamics (CFD)"),
    ("stress", "Structural FEA: stress"),
    ("modal", "Modal FEA: vibration"),
    ("materials", "Materials science"),
    ("extra", "Optics and laser safety"),
    ("robot", "Automation: robot module swap"),
]
REPO = "https://github.com/vertical-cloud-lab/digital-alloy-lab"


def load():
    out = []
    for key, name in TOPICS:
        p = os.path.join(ROOT, "slides", f"{key}.json")
        if not os.path.exists(p):
            continue
        try:
            slides = json.load(open(p))
        except Exception as e:  # half-written file
            print("skip", p, e)
            continue
        slides = [s for s in slides if os.path.exists(os.path.join(ROOT, s["clip"]))
                  and os.path.getsize(os.path.join(ROOT, s["clip"])) > 20000]
        if slides:
            out.append((key, name, slides))
    return out


CSS = """
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:100%;height:100%;background:#000;overflow:hidden;font-family:"Helvetica Neue",Helvetica,Arial,"DejaVu Sans",sans-serif}
#stage{position:absolute;left:50%;top:50%;width:1920px;height:1080px;transform-origin:center center;background:#fff;color:#1d1d1f}
.slide{position:absolute;inset:0;display:none;background:#fff}
.slide.active{display:block}
.slide video{position:absolute;left:0;top:0;width:1920px;height:1080px;object-fit:contain;background:#fff}
.slide h2{position:absolute;left:96px;right:96px;top:34px;font-size:64px;line-height:80px;font-weight:700;letter-spacing:-0.5px;z-index:2;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.slide.cover,.slide.section{display:none;padding:0 120px}
.slide.cover.active,.slide.section.active{display:flex;flex-direction:column;justify-content:center}
.cover h1{font-size:88px;line-height:104px;font-weight:700;letter-spacing:-1px;max-width:1600px}
.cover p,.section p{font-size:48px;line-height:64px;color:#5b5b5b;margin-top:36px}
.section .kicker{font-size:48px;color:#1f5aa6;font-weight:700}
.section h1{font-size:96px;line-height:112px;font-weight:700;margin-top:12px}
.section ol{margin-top:40px;font-size:48px;line-height:72px;color:#3a3a3c;padding-left:60px}
aside.notes{display:none}
#notes{position:fixed;left:0;right:0;bottom:0;max-height:45vh;overflow:auto;background:rgba(20,20,22,.94);color:#f2f2f2;font-size:20px;line-height:1.45;padding:16px 28px;display:none;z-index:10}
#notes.show{display:block}
#notes .n{color:#9ab;font-size:15px;margin-bottom:6px}
#notes p{margin:4px 0}
#hint{position:fixed;right:12px;bottom:10px;color:#666;font-size:13px;z-index:5;transition:opacity 1s}
"""

JS = """
const slides=[...document.querySelectorAll('.slide')];
const stage=document.getElementById('stage');
const notes=document.getElementById('notes');
let i=Math.max(0,Math.min(slides.length-1,parseInt((location.hash||'#1').slice(1))-1||0));
function fit(){const s=Math.min(innerWidth/1920,innerHeight/1080);stage.style.transform=`translate(-50%,-50%) scale(${s})`;}
function show(k){
  i=Math.max(0,Math.min(slides.length-1,k));
  slides.forEach((s,j)=>{s.classList.toggle('active',j===i);const v=s.querySelector('video');
    if(v){if(j===i){v.currentTime=0;v.play().catch(()=>{});}else{v.pause();}}});
  const h=slides[i].querySelector('h2'); if(h){let fs=64; h.style.fontSize=fs+'px'; while(h.scrollWidth>h.clientWidth&&fs>52){fs-=2; h.style.fontSize=fs+'px';}}
  const a=slides[i].querySelector('aside.notes');
  notes.innerHTML=`<div class="n">${i+1} / ${slides.length}</div>`+(a?a.innerHTML:'');
  history.replaceState(null,'','#'+(i+1));
  // preload the next clip
  const nx=slides[i+1]&&slides[i+1].querySelector('video'); if(nx&&nx.preload!=='auto'){nx.preload='auto';nx.load();}
}
addEventListener('keydown',e=>{
  if(['ArrowRight','ArrowDown','PageDown',' ','Enter'].includes(e.key)){e.preventDefault();show(i+1);}
  else if(['ArrowLeft','ArrowUp','PageUp','Backspace'].includes(e.key)){e.preventDefault();show(i-1);}
  else if(e.key==='Home'){show(0);} else if(e.key==='End'){show(slides.length-1);}
  else if(e.key==='n'||e.key==='N'){notes.classList.toggle('show');}
  else if(e.key==='f'||e.key==='F'){document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();}
  else if(e.key==='r'||e.key==='R'){const v=slides[i].querySelector('video');if(v){v.currentTime=0;v.play();}}
});
stage.addEventListener('click',e=>{ (e.clientX<innerWidth/4)?show(i-1):show(i+1); });
addEventListener('resize',fit); fit(); show(i); setTimeout(()=>{document.getElementById('hint').style.opacity=0},5000);
"""


def notes_html(lines, extra=None):
    ps = "".join(f"<p>{html.escape(l)}</p>" for l in lines)
    if extra:
        ps += f"<p>{extra}</p>"
    return f'<aside class="notes">{ps}</aside>'


def main():
    topics = load()
    n_clips = sum(len(s) for _, _, s in topics)
    secs = []
    secs.append(
        '<section class="slide cover">'
        '<h1>The simulations behind a desktop metal printer</h1>'
        '<p>Heat transfer · CFD · stress · modes · materials · optics · robot</p>'
        '<p>ME EN 372 · December 4, 2026</p>'
        + notes_html([
            "Course idea: every slide is a model with inputs you can defend, the same job as your oral defense.",
            "One machine from the Digital Alloy Lab: a desktop laser powder-bed fusion (LPBF) printer. Each simulation method gets its own section, and an optional last section shows the robot that tends the machine.",
            "Keys: arrows or click to move, N toggles these notes, F fullscreen, R replays the clip.",
        ])
        + "</section>"
    )
    for t, (key, name, slides) in enumerate(topics, 1):
        items = "".join(f"<li>{html.escape(s['title'])}</li>" for s in slides)
        secs.append(
            f'<section class="slide section"><div class="kicker">Part {t} of {len(topics)}</div>'
            f"<h1>{html.escape(name)}</h1><ol>{items}</ol>"
            + notes_html([f"Section: {name}, {len(slides)} slide{'s' if len(slides) != 1 else ''}."])
            + "</section>"
        )
        for s in slides:
            src = "; ".join(f"{x['path']} (PR {x['pr']}, {x['commit']})" for x in s.get("sources", []))
            secs.append(
                f'<section class="slide" data-topic="{key}">'
                f'<video src="{html.escape(s["clip"])}" muted loop playsinline preload="metadata"></video>'
                f"<h2>{html.escape(s['title'])}</h2>"
                + notes_html(s.get("notes", []), extra=html.escape("Source: " + src) if src else None)
                + "</section>"
            )
    doc = (
        "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
        "<title>ME EN 372: the simulations behind a desktop metal printer</title>"
        f"<style>{CSS}</style></head><body><div id=\"stage\">"
        + "\n".join(secs)
        + "</div><div id=\"notes\"></div><div id=\"hint\">← → move · N notes · F fullscreen</div>"
        f"<script>{JS}</script></body></html>\n"
    )
    open(os.path.join(ROOT, "index.html"), "w").write(doc)

    # README
    rows = []
    k = 1  # cover is slide 1
    for key, name, slides in topics:
        k += 1  # section divider
        for s in slides:
            k += 1
            src = "<br>".join(
                f"`{x['path']}` (PR {x['pr']}, [`{x['commit']}`]({REPO}/blob/{x['commit']}/{x['path']}))"
                for x in s.get("sources", [])
            )
            course = next((l for l in s.get("notes", []) if l.lower().startswith("course idea")), "")
            course = course.split(":", 1)[1].strip() if ":" in course else course
            rows.append(
                f"| {k} | {name} | {s['title']} | [`{os.path.basename(s['clip'])}`]({s['clip']}) | {src} | "
                f"[`{os.path.basename(s.get('script', ''))}`]({os.path.relpath(os.path.join(os.path.dirname(ROOT), s.get('script', '')), ROOT) if s.get('script') else ''}) | {course} |"
            )
    readme = f"""# ME EN 372: animated simulation visuals

A click-through deck for ME EN 372 (machine design), December 4, 2026
([issue 324]({REPO}/issues/324)). {n_clips} animated slides go one level deeper into the
simulations behind the Digital Alloy Lab's desktop laser powder-bed fusion (LPBF) machine, one
section per simulation method: heat transfer, fluid dynamics (CFD), structural FEA (stress), modal
FEA (vibration), materials science, and optics and laser safety.

## Presenting

Open `index.html` in a browser (Chrome or Firefox) from a local copy of this folder; the clips
load by relative path, so keep `clips/` next to it. Keys: arrows, space or click to move, **N**
toggles the speaker notes, **F** fullscreen, **R** replays the current clip. Each slide's
`<aside class="notes">` holds one line naming the course idea (Kt, modes or buckling,
boundary-condition assumptions, hand calc vs. FEA), what the clip shows, and the caveats.

Every clip is 1920×1080 H.264, 24 fps, and loops. The top 150 px of each clip is left blank for
the slide title, which the deck draws in HTML so it can be edited without re-rendering. All text
inside the clips is at least 48 px at 1080p.

## Slides

Source files are pinned to the PR head commit they were read from (PR 266 `61c286c`,
PR 281 `6d1a786`, PR 294 `555a01d`, PR 249 `cc25b6f`, PR 312 `8c6f035`).

| # | Topic | Title | Clip | Source (PR, commit) | Script | Course idea |
|---|---|---|---|---|---|---|
{chr(10).join(rows)}

Slide 1 is the cover, and each topic opens with a section slide.

## Rebuilding

```bash
pip install matplotlib numpy scipy imageio-ffmpeg pillow
# the scripts read the PR branches' committed outputs from worktrees under /tmp/src
for n in 249 266 281 294; do
  git fetch origin pull/$n/head:pr$n && git worktree add --detach /tmp/src/pr$n pr$n
done
python me372-sim-visuals/src/<clip script>.py      # writes clips/<name>.mp4
python me372-sim-visuals/src/build_deck.py         # rewrites index.html and this README
```

`src/me372style.py` holds the shared frame size, fonts (35 pt minimum = 48.6 px at dpi 100),
colours, the reserved title band and the H.264 writer. `slides/<topic>.json` holds each slide's
title, speaker notes, sources and script; `build_deck.py` turns them into the deck and this table.
"""
    open(os.path.join(ROOT, "README.md"), "w").write(readme)
    print(f"deck: {k} slides, {n_clips} clips")


if __name__ == "__main__":
    main()
