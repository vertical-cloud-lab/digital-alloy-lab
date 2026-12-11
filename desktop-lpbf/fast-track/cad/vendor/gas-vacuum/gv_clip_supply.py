"""The before-and-after clip of #363's child 3 (fidelity wave 2, the gas supply's cylinder side): the supply as drawn at
--base (left) beside today's model (right), under one camera turning about the same point, with each part's grade
and source. Wide shots of FT-1's and FT-0's supply, then close-ups of the valve, the header, the stand's bracket and
the two hose connections at the panel.

    python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_clip_supply.py [--out /tmp/gv-clip3] [--base 184e3951]

Same method as gv_clip.py (child 4): the old model is built from a detached git worktree of --base under --out (removed
afterwards), each side in its own Python process; frames are rendered off screen by PyVista (Xvfb works) and encoded by
ffmpeg to <out>/gv_clip_supply.mp4 (1280 x 720, 30 fps, H.264).
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[4]
W, H, FPS = 1280, 720, 30
KEEP = ("Argon supply", "Gas panel: RMC-104 inlet", "Gas panel: inlet", "Gas panel: argon flowmeter")

# (state, title, the part whose box (today's model) the shot frames, margin mm, seconds, before, now, now's source)
SHOTS = [
    ("FT-1", "FT-1: two cylinders, the header, the 25GX and the hose to the RMC-104", None, 60.0, 7.0,
     "strut rack (D), class valve, hose and adapters (D)",
     "B/C stand, B valve, A hose and adapters", "Justrite 35306, Sherwood GSV58061, McMaster 7915A3"),
    ("FT-0", "FT-0 and FT-1V: one cylinder, the 78595A5 and the 10 ft hose that comes with it", None, 60.0, 7.0,
     "strut rack (D), class hose and adapters (D)",
     "B/C stand, B valve, A hose and adapter", "the stand moved to -y, clear of FT-1V's pump"),
    ("FT-1", "Cylinder valve, CGA 580 (Sherwood GSV58061), and the pigtail's nut", "size 300 cylinder 1", -1.0, 6.0,
     "D: threads only, body estimated",
     "B", "Sherwood's drawing; 13.9 mm down the neck, under the 152 mm cap"),
    ("FT-1", "Harris 9103310 header on its 9103308 bracket, the NPS adapter and the 25GX",
     "Harris two-cylinder header", 140.0, 6.0, "C valves, D bracket (right-hand 9103309)",
     "B/C", "left-hand, so the 25GX's knob faces the room; bracket from a photo"),
    ("FT-1", "The stand's cylinder bracket and straps (Justrite 35306)", "cylinder stand", -2.0, 6.0,
     "D: 1-5/8 in. strut and a chain bar",
     "B/C", "the maker's envelope (B); members scaled from its brochure photo (C)"),
    ("FT-1", "RMC-104 inlet: McMaster 50785K66 bushing, 79215A713 (CGA 022), the 7915A3's nut",
     "RMC-104 inlet adapter", 45.0, 6.0, "D: a class adapter, 1/2 MNPT x 9/16-18",
     "A", "from McMaster's STEP files, IoU 0.82 and 0.89"),
    ("FT-0", "Panel inlet: McMaster 7919A26 (CGA 032) and the 78595A5 hose's male nut",
     "Gas panel: inlet adapter", 45.0, 6.0, "D: a class adapter in a coupling",
     "A", "from McMaster's STEP file, IoU 0.92"),
]


def export(which, src, out):
    """Tessellate the supply's parts of FT-1 and FT-0 from the model at src into out/<which>_<state>_<n>.vtp, with
    out/<which>_meta.json (name, color, bounding box)."""
    sys.path[:0] = [str(src), str(src.parents[1])]                # gas-vacuum, then fast-track/cad
    import numpy as np
    import pyvista as pv
    import ft_model as M
    meta = {}
    for st in ("FT-1", "FT-0"):
        meta[st] = []
        for i, p in enumerate(q for q in M.build(st) if q.name.startswith(KEEP)):
            vs, ts = p.shape.tessellate(0.2, 0.2)
            if not ts:
                continue
            pts = np.array([(v.x, v.y, v.z) for v in vs], float)
            faces = np.hstack([np.full((len(ts), 1), 3), np.array(ts)]).ravel()
            m = pv.PolyData(pts, faces).compute_normals(split_vertices=True, feature_angle=35)
            fn = out / f"{which}_{st}_{i:03d}.vtp"
            m.save(str(fn))
            meta[st].append(dict(file=fn.name, name=p.name, color=p.color, bounds=list(m.bounds)))
    (out / f"{which}_meta.json").write_text(json.dumps(meta, indent=1))


def render(out, base):
    import numpy as np
    import pyvista as pv
    from PIL import Image, ImageDraw, ImageFont
    fonts = pathlib.Path("/usr/share/fonts/truetype/dejavu")
    f_big = ImageFont.truetype(str(fonts / "DejaVuSans-Bold.ttf"), 30)
    f_mid = ImageFont.truetype(str(fonts / "DejaVuSans.ttf"), 22)
    f_sm = ImageFont.truetype(str(fonts / "DejaVuSans.ttf"), 18)
    meta = {w: json.loads((out / f"{w}_meta.json").read_text()) for w in ("old", "new")}
    frames = out / "frames"
    shutil.rmtree(frames, ignore_errors=True)
    frames.mkdir()
    n = [0]

    def save(img):
        img.save(frames / f"{n[0]:05d}.png")
        n[0] += 1

    def card(lines, secs):
        img = Image.new("RGB", (W, H), (250, 250, 248))
        d = ImageDraw.Draw(img)
        y = H // 2 - 30 * len(lines)
        for i, t in enumerate(lines):
            d.text((W // 2, y), t, font=f_big if i == 0 else f_mid, fill=(25, 25, 25), anchor="mm")
            y += 60 if i == 0 else 40
        for _ in range(int(secs * FPS)):
            save(img)

    card(["Desktop LPBF fast track: the argon supply, cylinder side",
          f"as drawn at {base} (left) and now (right), one camera for both",
          "issue #363, fidelity wave 2, child 3"], 3.0)
    for st, title, key, margin, secs, before, g_new, why in SHOTS:
        # the shot's box: today's parts (all of the state's supply, or the one part named), grown by margin mm (a
        # negative margin: the top or the middle of a tall part, see below); the same box crops both sides
        new_b = [b for b in meta["new"][st] if key is None or key in b["name"]]
        bb = np.array([b["bounds"] for b in new_b])
        lo, hi = bb[:, 0::2].min(0), bb[:, 1::2].max(0)
        if margin == -1.0:                         # the cylinder's top: the valve, the neck ring, the pigtail's start
            lo, hi = np.array([lo[0] - 60, lo[1] - 60, hi[2] - 215]), np.array([hi[0] + 120, hi[1] + 60, hi[2] + 25])
        elif margin == -2.0:                       # the stand's bracket band, 600 to 850 mm up, the left cylinder
            lo, hi = np.array([lo[0] - 10, lo[1] - 10, lo[2] + 600]), np.array([hi[0] + 60, lo[1] + 400, lo[2] + 850])
        else:
            lo, hi = lo - margin, hi + margin
        c, r = (lo + hi) / 2, float(np.linalg.norm(hi - lo)) / 2
        dist = 1.25 * r / math.sin(math.radians(15))
        pl = pv.Plotter(shape=(1, 2), off_screen=True, window_size=(W, H), border=False)
        pl.set_background((0.98, 0.98, 0.97))
        for i, w in enumerate(("old", "new")):
            pl.subplot(0, i)
            for b in meta[w][st]:
                bl = np.array(b["bounds"])
                if (bl[1] < lo[0] or bl[0] > hi[0] or bl[3] < lo[1] or bl[2] > hi[1] or bl[5] < lo[2]
                        or bl[4] > hi[2]):
                    continue
                m = pv.read(str(out / b["file"]))
                if key is not None:
                    m = m.clip_box([lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]], invert=False).extract_surface(algorithm='dataset_surface')
                    if m.n_points == 0:
                        continue
                op = 0.3 if "argon flowmeter" in b["name"] else 1.0      # the RMC-104 behind its inlet fittings
                pl.add_mesh(m, color=b["color"], smooth_shading=True, specular=0.35, specular_power=18, opacity=op)
        nf = int(secs * FPS)
        for f in range(nf):
            az = math.radians(-60 + 360.0 * f / nf)
            el = math.radians(20)
            eye = c + dist * np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
            for i in range(2):
                pl.subplot(0, i)
                pl.camera_position = [tuple(eye), tuple(c), (0.0, 0.0, 1.0)]
                pl.camera.view_angle = 30
                pl.renderer.ResetCameraClippingRange()
            pl.render()                      # PyVista 0.49: screenshot() alone doesn't redraw after a camera move
            img = Image.fromarray(pl.screenshot(return_img=True))
            d = ImageDraw.Draw(img)
            d.rectangle((0, 0, W, 58), fill=(250, 250, 248))
            d.text((W // 2, 30), title, font=f_mid, fill=(20, 20, 20), anchor="mm")
            d.line((W // 2, 70, W // 2, H - 80), fill=(200, 200, 200), width=2)
            d.rectangle((0, H - 74, W, H), fill=(250, 250, 248))
            d.text((W // 4, H - 50), f"at {base}", font=f_mid, fill=(120, 60, 40), anchor="mm")
            d.text((W // 4, H - 22), before, font=f_sm, fill=(90, 90, 90), anchor="mm")
            d.text((3 * W // 4, H - 50), f"now: {g_new}", font=f_mid, fill=(30, 90, 40), anchor="mm")
            d.text((3 * W // 4, H - 22), why, font=f_sm, fill=(60, 60, 60), anchor="mm")
            save(img)
        pl.close()
    card(["Sources: the makers' drawings, tables and STEP files",
          "fetched and checked by vendor/gas-vacuum/fetch_vendor.py (sha256), never committed",
          "grades and uncertainties: vendor/gas-vacuum/FIDELITY.md"], 3.0)
    mp4 = out / "gv_clip_supply.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frames / "%05d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", str(mp4)],
                   check=True)
    print("wrote", mp4, f"({n[0]} frames, {n[0] / FPS:.1f} s)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/tmp/gv-clip3")
    ap.add_argument("--base", default="184e3951")
    ap.add_argument("--export", choices=("old", "new"), help=argparse.SUPPRESS)
    ap.add_argument("--src", help=argparse.SUPPRESS)
    ap.add_argument("--render-only", action="store_true", help="reuse the meshes already exported under --out")
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if a.export:
        export(a.export, pathlib.Path(a.src), out)
        return
    if not a.render_only:
        wt = out / "base-worktree"
        if not wt.exists():
            subprocess.run(["git", "-C", str(REPO), "worktree", "add", "-q", "--detach", str(wt), a.base], check=True)
        try:
            for which, src in (("old", wt / HERE.relative_to(REPO)), ("new", HERE)):
                subprocess.run([sys.executable, __file__, "--out", str(out), "--export", which, "--src", str(src)],
                               check=True)
        finally:
            subprocess.run(["git", "-C", str(REPO), "worktree", "remove", "--force", str(wt)], check=False)
    render(out, a.base)


if __name__ == "__main__":
    main()
