#!/usr/bin/env python3
"""Stills for chapter 2, drawn from the repository's own files into assets/:

- drw-<pid>.png: the views of fab/drawings/<pid>.pdf (title block, notes and change notes cropped off), turned to the
  video's dark theme;
- flat-<pid>.png: the laser-cut layers of flat/out/dxf/<pid>[-N].dxf side by side, bend lines dashed;
- clips-contact.jpg: the last frame of each toolpath clip in /tmp/es/ch2/ (run gcode_anim.py --all first).

    /tmp/venv/bin/python make_assets.py            # all of them, inside es.py's heavy slot
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
FT = ROOT / "desktop-lpbf/fast-track"
ASSETS = HERE / "assets"
ES_DIR = HERE.parent
W, H = 1300, 880
BG, LINE, DIM, AMBER = (13, 17, 23), (201, 209, 217), (139, 148, 158), (210, 153, 34)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def storyboard_assets():
    sb = json.loads((HERE / "storyboard.json").read_text())
    names = set()
    for b in sb["beats"]:
        v = b["visual"]
        if v["type"] == "image":
            names.add(Path(v["path"]).name)
    return sorted(names)


def fit(img: Image.Image, w=W, h=H) -> Image.Image:
    s = min(w / img.width, h / img.height, 1.0 if img.width >= w * 0.6 else 2.0)
    return img.resize((max(1, round(img.width * s)), max(1, round(img.height * s))), Image.LANCZOS)


def drawing(pid: str) -> Path:
    import fitz
    doc = fitz.open(FT / f"fab/drawings/{pid}.pdf")
    pg = doc[0]
    r = pg.rect
    clip = fitz.Rect(r.x0, r.y0 + 0.045 * r.height, r.x0 + 0.655 * r.width, r.y0 + 0.745 * r.height)
    pix = pg.get_pixmap(dpi=220, clip=clip, colorspace=fitz.csGRAY)
    a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width).astype(np.float32)
    ink = a < 235
    ys, xs = np.where(ink)
    if len(xs):
        m = 12
        a = a[max(0, ys.min() - m):ys.max() + m, max(0, xs.min() - m):xs.max() + m]
    t = (a / 255.0)[..., None]                    # 0 = ink, 1 = paper
    rgb = np.array(LINE, np.float32) * (1 - t) + np.array(BG, np.float32) * t
    img = fit(Image.fromarray(rgb.clip(0, 255).astype(np.uint8), "RGB"))
    out = ASSETS / f"drw-{pid}.png"
    img.quantize(colors=32, method=Image.Quantize.MEDIANCUT).save(out, optimize=True)
    return out


def flat(pid: str) -> Path:
    import ezdxf
    from ezdxf import path as ezpath
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    files = sorted((FT / "flat/out/dxf").glob(f"{pid}-[0-9].dxf")) or [FT / f"flat/out/dxf/{pid}.dxf"]
    parts = []
    for f in files:
        msp = ezdxf.readfile(f).modelspace()
        segs = []
        for e in msp:
            try:
                p = ezpath.make_path(e)
            except (TypeError, ValueError):
                continue
            pts = np.array([(v.x, v.y) for v in p.flattening(0.05)])
            if len(pts) > 1:
                segs.append((pts, e.dxf.layer.upper() == "BEND"))
        allp = np.vstack([s for s, _ in segs])
        parts.append((f.stem, segs, allp.min(0), allp.max(0)))
    gap = max(p[3][0] - p[2][0] for p in parts) * 0.12
    hmax = max(p[3][1] - p[2][1] for p in parts)
    row_w = sum(p[3][0] - p[2][0] for p in parts) + gap * (len(parts) - 1)
    per_row = (len(parts) + 1) // 2 if len(parts) >= 3 and row_w / hmax > 2.6 else len(parts)
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=np.array(BG) / 255)
    ax = fig.add_axes([0.02, 0.06, 0.96, 0.9])
    ax.set_facecolor(np.array(BG) / 255)
    for i, (name, segs, lo, hi) in enumerate(parts):
        if i % per_row == 0:
            x = 0.0
        y0 = -(i // per_row) * hmax * 1.45
        dx = x - lo[0]
        for pts, bend in segs:
            ax.plot(pts[:, 0] + dx, pts[:, 1] - lo[1] + y0, color=np.array(AMBER if bend else LINE) / 255,
                    lw=1.6 if bend else 1.4, ls=(0, (6, 4)) if bend else "-")
        if len(parts) > 1:
            ax.text(x + (hi[0] - lo[0]) / 2, y0 - 0.06 * hmax, name.replace(pid, "layer").replace("layer-", "layer "),
                    color=np.array(DIM) / 255, ha="center", va="top", fontsize=15)
        x += hi[0] - lo[0] + gap
    ax.set_aspect("equal")
    ax.axis("off")
    ax.margins(0.04)
    out = ASSETS / f"flat-{pid}.png"
    fig.savefig(out, facecolor=fig.get_facecolor())
    plt.close(fig)
    img = Image.open(out).convert("RGB")
    a = np.asarray(img).astype(int)
    ys, xs = np.where(np.abs(a - np.array(BG)).sum(2) > 30)
    if len(xs):
        m = 16
        img = img.crop((max(0, xs.min() - m), max(0, ys.min() - m), min(img.width, xs.max() + m),
                        min(img.height, ys.max() + m)))
    img = fit(img)
    img.quantize(colors=32, method=Image.Quantize.MEDIANCUT).save(out, optimize=True)
    return out


def contact() -> Path:
    clips = sorted(Path("/tmp/es/ch2").glob("MK-*.mp4"), key=lambda p: p.stem)
    tw, th, cols = 325, 220, 8
    rows = (len(clips) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 26)), BG)
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(FONT, 17)
    for i, c in enumerate(clips):
        png = Path(f"/tmp/es/ch2/_last_{c.stem}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.5", "-i", str(c), "-frames:v", "1", str(png)],
                       check=True)
        im = Image.open(png).convert("RGB").resize((tw - 6, th - 4), Image.LANCZOS)
        x, y = (i % cols) * tw, (i // cols) * (th + 26)
        sheet.paste(im, (x + 3, y + 2))
        d.text((x + 6, y + th + 2), c.stem, fill=DIM, font=f)
    out = ASSETS / "clips-contact.jpg"
    sheet.save(out, quality=82, optimize=True)
    return out


def main():
    ASSETS.mkdir(exist_ok=True)
    sys.path.insert(0, str(ES_DIR))
    from es import heavy_slot
    names = storyboard_assets()
    with heavy_slot("ch2 assets"):
        for n in names:
            if not (n.startswith("drw-") or n.startswith("flat-")):
                continue                      # composed stills and charts: build_storyboard.py draws those
            pid = n.split("-", 1)[1].rsplit(".", 1)[0]
            out = drawing(pid) if n.startswith("drw-") else flat(pid)
            print(f"{out.name}: {Image.open(out).size}, {out.stat().st_size // 1024} kB")
        if "--no-contact" not in sys.argv:
            out = contact()
            print(f"{out.name}: {out.stat().st_size // 1024} kB")


if __name__ == "__main__":
    main()
