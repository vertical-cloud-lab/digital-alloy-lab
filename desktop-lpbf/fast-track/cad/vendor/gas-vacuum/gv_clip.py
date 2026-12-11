"""The before-and-after clip of #363's child 4 (fidelity wave 2): each rebuilt part as it was drawn at --base (left)
beside today's model (right), turning together under one camera so their sizes compare, with each grade and its source.

    python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_clip.py [--out /tmp/gv-clip] [--base 184e3951]

The old parts are built from a detached git worktree of --base made under --out (removed afterwards), each side in its
own Python process so the two gv_parts modules never meet. Frames are rendered off screen by PyVista (VTK needs an X
display or OSMesa; Xvfb works) and encoded by ffmpeg to <out>/gv_clip.mp4 (1280 x 720, 30 fps, H.264).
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
W, H, FPS, SEG = 1280, 720, 30, 5.0

# key: (title, grade at --base, today's grade and source)
ITEMS = {
    "kf25_elbow": ("KF25 90 deg elbow, 304 (Ideal Vacuum P101225)", "C",
                   "A: from Ideal Vacuum's STEP, IoU 1.000"),
    "kf25_tube_ft_025": ("1/4 in. tube welded through a KF25 blank (Ideal Vacuum P104210)", "D",
                         "A: from Ideal Vacuum's STEP, IoU 0.995"),
    "kf25_tube_ft_0375": ("3/8 in. tube welded through a KF25 blank (Ideal Vacuum P103462)", "D",
                          "B: the blank from its STEP (IoU 0.999), the tube and weld drawn"),
    "kf25_flare_adapter": ("Pump intake: Parker 664FHD-6-4 + 208P-8-4 + Ideal Vacuum P101972", "D",
                           "B: Parker 3501E tables + P101972's STEP (IoU 0.93), 17 mm shorter"),
    "cb75": ("Check valve, 3/4 NPT, cast brass (Control Devices CB75)", "C",
             "B: Control Devices' catalog p. 13 (A, B, width), the rest +-3 to 5 mm"),
    "hex_nipple": ("Hex nipple reducer, 3/4 x 1/2 NPT, brass (Parker 216P-12-8)", "D",
                   "B: Parker's table (hex, length, bore), the thread lengths +-2 mm"),
    "air_filter": ("Sintered-bronze breather, 1/4 NPT (Parker EM25)", "D",
                   "B: Parker's EM table (length, hex), the element +-1.5 mm"),
    "dixon_barb_half": ("1 in. hose barb x 1/2 NPTF, brass (Dixon 1021608C)", "C",
                        "B: Dixon's dimensioned drawing, the barb's ramps +-0.5 mm"),
}


def export(which, src, out):
    """Tessellate ITEMS from the gas-vacuum folder src into out/<which>_<key>_<body>.vtp and out/<which>_meta.json."""
    sys.path[:0] = [str(src), str(src.parents[1])]                # gas-vacuum, then fast-track/cad
    import numpy as np
    import pyvista as pv
    import gv_model as GVm
    import gv_parts as P
    new = which == "new"
    build = {
        "kf25_elbow": lambda: P.kf25_elbow(),
        "kf25_tube_ft_025": lambda: P.kf25_blank_feedthrough(0.25, stub_out=25.0, stub_in=60.0),
        "kf25_tube_ft_0375": lambda: P.kf25_blank_feedthrough(0.375, stub_out=32.6 if new else 25.0, stub_in=60.0),
        "kf25_flare_adapter": lambda: GVm.kf25_flare_adapter(),
        "cb75": lambda: P.cb75(),
        "hex_nipple": lambda: P.hex_nipple(),
        "air_filter": lambda: P.breather(),
        "dixon_barb_half": lambda: P.dixon_1021608C() if new else P.dixon_barb(npt=0.5),
    }
    meta = {}
    for k in ITEMS:
        g = build[k]()
        meta[k] = []
        for name, body in g.bodies.items():
            vs, ts = body.tessellate(0.05, 0.15)
            pts = np.array([(v.x, v.y, v.z) for v in vs], float)
            faces = np.hstack([np.full((len(ts), 1), 3), np.array(ts)]).ravel()
            m = pv.PolyData(pts, faces).compute_normals(split_vertices=True, feature_angle=35)
            fn = out / f"{which}_{k}_{name}.vtp"
            m.save(str(fn))
            meta[k].append(dict(file=fn.name, color=g.colors.get(name, "#b0b0b0")))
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
            f = f_big if i == 0 else f_mid
            d.text((W // 2, y), t, font=f, fill=(25, 25, 25), anchor="mm")
            y += 60 if i == 0 else 40
        for _ in range(int(secs * FPS)):
            save(img)

    card(["Desktop LPBF fast track: gas, vacuum and sample-side parts",
          f"as drawn at {base} (left) and now (right), one camera for both",
          "issue #363, fidelity wave 2, child 4"], 3.0)
    nf = int(SEG * FPS)
    for k, (title, g_old, g_new) in ITEMS.items():
        # a fresh plotter for each part: one reused after clear_actors() drew the later parts magnified, though its
        # cameras read back as set (PyVista 0.49, VTK 9.6)
        pl = pv.Plotter(shape=(1, 2), off_screen=True, window_size=(W, H), border=False)
        pl.set_background((0.98, 0.98, 0.97))
        # each part laid on its side (its own z along x) before it turns about z: most are bodies of revolution about
        # their z, which looked the same from every side (the KF25 feedthroughs moved 0.01/255 a frame standing up)
        ms = {w: [(pv.read(str(out / b["file"])).rotate_y(90.0, point=(0.0, 0.0, 0.0)), b["color"])
                  for b in meta[w][k]] for w in ("old", "new")}
        bb = np.array([m.bounds for w in ms for m, _ in ms[w]])
        lo, hi = bb[:, 0::2].min(0), bb[:, 1::2].max(0)
        c, r = (lo + hi) / 2, float(np.linalg.norm(hi - lo)) / 2
        dist = 1.45 * r / math.sin(math.radians(15))
        for i, w in enumerate(("old", "new")):
            pl.subplot(0, i)
            for m, col in ms[w]:
                pl.add_mesh(m, color=col, smooth_shading=True, specular=0.35, specular_power=18)
        for f in range(nf):
            az = math.radians(30 + 360.0 * f / nf)
            el = math.radians(22)
            eye = c + dist * np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
            for i in range(2):
                pl.subplot(0, i)
                pl.camera_position = [tuple(eye), tuple(c), (0.0, 0.0, 1.0)]
                pl.camera.view_angle = 30
                pl.renderer.ResetCameraClippingRange()
            pl.render()            # PyVista 0.49's screenshot() renders only on its first call: without this, no turn
            img = Image.fromarray(pl.screenshot(return_img=True))
            d = ImageDraw.Draw(img)
            d.rectangle((0, 0, W, 58), fill=(250, 250, 248))
            d.text((W // 2, 30), title, font=f_mid, fill=(20, 20, 20), anchor="mm")
            d.line((W // 2, 70, W // 2, H - 80), fill=(200, 200, 200), width=2)
            d.rectangle((0, H - 74, W, H), fill=(250, 250, 248))
            d.text((W // 4, H - 50), f"at {base}: grade {g_old}", font=f_mid, fill=(120, 60, 40), anchor="mm")
            d.text((3 * W // 4, H - 50), f"now: grade {g_new.split(':')[0]}", font=f_mid, fill=(30, 90, 40),
                   anchor="mm")
            d.text((3 * W // 4, H - 22), g_new.split(": ", 1)[1], font=f_sm, fill=(60, 60, 60), anchor="mm")
            d.text((W // 4, H - 22), f"same scale both sides ({2 * r:.0f} mm across)", font=f_sm, fill=(90, 90, 90),
                   anchor="mm")
            save(img)
        pl.close()
    card(["Sources: the makers' tables and STEP files",
          "fetched and checked by vendor/gas-vacuum/fetch_vendor.py (sha256), never committed",
          "grades and uncertainties: vendor/gas-vacuum/FIDELITY.md"], 3.0)
    mp4 = out / "gv_clip.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frames / "%05d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", str(mp4)],
                   check=True)
    print("wrote", mp4, f"({n[0]} frames, {n[0] / FPS:.1f} s)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/tmp/gv-clip")
    ap.add_argument("--base", default="184e3951")
    ap.add_argument("--export", choices=("old", "new"), help=argparse.SUPPRESS)
    ap.add_argument("--src", help=argparse.SUPPRESS)
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if a.export:
        export(a.export, pathlib.Path(a.src), out)
        return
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
