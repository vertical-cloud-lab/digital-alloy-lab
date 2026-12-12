"""Contact sheets of every chart and simulation-result slide, one still per panel state, pulled from the rendered
video, and a checklist of what each one shows (version 3, Sterling's ask on PR 378).

    DV_SCRATCH=/tmp/dv /tmp/venv/bin/python contact.py [video.mp4]

Writes out/contact-charts-<n>.jpg (twelve stills a sheet, each labeled with its slide, panel state and time) and
out/contact-charts.md: for every chart slide, the panel headings and labels shown across its states, the reference
line, and the estimate tags, with a check that it names the tool and setup, says how to read it, and has a source.
The stills come from the video itself (ffmpeg at the middle of each passage), not from the slide renderer, so the
sheet shows what a viewer sees.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import story

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
SCRATCH = Path(os.environ.get("DV_SCRATCH", "/tmp/dv"))
COLS, ROWS, W, H, LAB = 3, 4, 640, 360, 40

READ_WORDS = ("read", "axes", "bars", "colors", "line", "how")
TOOL_WORDS = ("tool", "model", "mesh", "setup", "method", "calibration", "what it rests on", "inputs", "basis",
              "computed")


def font(px, bold=False):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",):
        if Path(p).exists():
            return ImageFont.truetype(p, px)
    return ImageFont.load_default()


# Result tables with no side panel: where their tool and reading guide are instead (checked by eye on the sheet)
TABLES = {
    "sims-intro": ("the table itself: each model's tool, and what it rests on",
                   "the footnote: how every chart in the chapter reads"),
    "config-perf": ("the source line: the Eagar-Tsai, thermal and power results by laser",
                    "column units and the footnote (316L and oxygen are estimates)"),
}


def chart_slides():
    """Slides that show a chart or a simulation result: kind 'chart', any state carrying a method panel, or one of
    the result tables above."""
    out = []
    for s in story.slides():
        states = [s["spec"]] + [dict(s["spec"], **b) for b in s.get("beats", []) if isinstance(b, dict)]
        if s["kind"] == "chart" or any(st.get("panel") for st in states) or s["id"] in TABLES:
            out.append((s, states))
    return out


def mmss(t):
    return f"{int(t // 60)}:{int(t % 60):02d}"


def times(seg, n):
    """The middle of passage k for state k (passage k shows beat k); extra states share the last passage."""
    ps = seg["passages"]
    out = []
    for k in range(n):
        p = ps[min(k, len(ps) - 1)]
        out.append(seg["start"] + p["at"] + 0.5 * p["dur"])
    return out


def grab(video, t, path):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1",
                    "-q:v", "3", str(path)], check=True)


def check(states, sid=""):
    heads, labels, est = [], [], 0
    seen = set()
    for st in states:
        p = st.get("panel")
        if p and id(p) not in seen:
            seen.add(id(p))
            heads.append(p.get("head", ""))
            labels += [it.get("k", "") for it in p.get("items", [])]
            est += sum(1 for it in p.get("items", []) if it.get("est"))
    if sid in TABLES:
        heads = [f"(table) tool: {TABLES[sid][0]}", f"reading: {TABLES[sid][1]}"]
        ref = next((st.get("ref") for st in states if st.get("ref")), "")
        return heads, labels, est, True, True, ref
    hl = " ".join(heads + labels).lower()
    tool = any(w in hl for w in TOOL_WORDS)
    read = any(h.lower().startswith("how to read") for h in heads) or any(w in hl for w in READ_WORDS)
    ref = states[0].get("ref") or next((st.get("ref") for st in states if st.get("ref")), "")
    return heads, labels, est, tool, read, ref


def main():
    video = Path(sys.argv[1]) if len(sys.argv) > 1 else SCRATCH / "out" / "decision.mp4"
    tl = json.loads((OUT / "timeline.json").read_text())
    if tl.get("estimated"):
        raise SystemExit(f"the timeline is still estimated for {len(tl['estimated'])} slides; run compose.py plan "
                         "after the narration")
    segs = {s["id"]: s for s in tl["segments"]}
    stills_dir = SCRATCH / "contact"
    stills_dir.mkdir(parents=True, exist_ok=True)
    stills, rows = [], []
    for s, states in chart_slides():
        seg = segs[s["id"]]
        ts = times(seg, len(states))
        for k, t in enumerate(ts):
            p = stills_dir / f"{s['id']}-b{k}.jpg"
            grab(video, t, p)
            stills.append((p, f"{s['id']} · state {k + 1}/{len(states)} · {mmss(t)}"))
        heads, labels, est, tool, read, ref = check(states, s["id"])
        rows.append((s["id"], mmss(seg["start"]), len(states), heads, labels, est, tool, read, ref))
    # sheets
    per = COLS * ROWS
    sheets = []
    for i in range(0, len(stills), per):
        chunk = stills[i:i + per]
        rows_used = (len(chunk) + COLS - 1) // COLS
        g = Image.new("RGB", (COLS * W + (COLS - 1) * 8, rows_used * (H + LAB) + (rows_used - 1) * 8), "white")
        d = ImageDraw.Draw(g)
        for j, (p, lab) in enumerate(chunk):
            x, y = (j % COLS) * (W + 8), (j // COLS) * (H + LAB + 8)
            d.text((x + 6, y + 8), lab, fill="black", font=font(22, True))
            g.paste(Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS), (x, y + LAB))
        name = f"contact-charts-{len(sheets) + 1}.jpg"
        g.save(OUT / name, quality=88)
        sheets.append(name)
    # checklist
    yes = lambda b: "yes" if b else "**no**"
    md = ["# Decision video v3.1: every chart slide, checked", "",
          f"Stills from `{video.name}` at the middle of each panel state's passage, in "
          + ", ".join(f"[`{n}`]({n})" for n in sheets) + ". Built by `contact.py`.", "",
          "| Slide | At | States | Panel headings | Panel labels | Estimate tags | Tool and setup | How to read | "
          "Source line |", "|---|---|---|---|---|---|---|---|---|"]
    bad = []
    for sid, at, n, heads, labels, est, tool, read, ref in rows:
        md.append(f"| `{sid}` | {at} | {n} | {' / '.join(heads) or '(none)'} | {', '.join(labels) or '(none)'} | "
                  f"{est} | {yes(tool)} | {yes(read)} | {ref.replace('|', '/') if ref else '**none**'} |")
        if not (tool and read and ref):
            bad.append(sid)
    md += ["", f"{len(rows)} chart slides, {len(stills)} stills. "
           + ("Every one names its tool and setup, says how to read it, and has a source line." if not bad
              else "Missing something: " + ", ".join(bad) + ".")]
    (OUT / "contact-charts.md").write_text("\n".join(md) + "\n")
    print(f"{len(rows)} chart slides, {len(stills)} stills, sheets: {', '.join(sheets)}; missing: {bad or 'none'}")


if __name__ == "__main__":
    main()
