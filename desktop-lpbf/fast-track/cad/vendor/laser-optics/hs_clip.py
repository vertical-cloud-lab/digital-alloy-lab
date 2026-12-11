"""The before-and-after clip of #363's child 2 (fidelity wave 2: the hurrySCAN 25 and its input stack). Each rebuilt
group is drawn as it was at --base (left) and as it is now (right), both turning under one camera so their sizes
compare. Each carries its grade and what changed.

    xvfb-run -a -s "-screen 0 1920x1080x24" python desktop-lpbf/fast-track/cad/vendor/laser-optics/hs_clip.py \
        [--out /tmp/hs-clip] [--base a1b61787]

Made from child 1's lo_clip.py. The old parts are built from a detached git worktree of --base, made under --out and
removed afterwards. Each side runs in its own Python process so the two lo_parts modules never meet. PyVista renders
the frames off screen and ffmpeg (the system's, or imageio-ffmpeg's) encodes them to <out>/hs_clip.mp4 (1280 x 720, 30 fps,
H.264).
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

# key: (title, seconds, grade at --base, grade now, what changed, (azimuth0, swing or None, elevation))
ITEMS = {
    "whole": ("The hurrySCAN 25 (SN 28805) with its input stack", 9.0, "housing B, stack C (scaled)",
              "housing B, holes drawn; stack fitted (IoU 0.94 / 0.93)",
              "input axis 30.0 above the bottom (was 43.5); stack reaches 163 mm out (was 126)", (-60.0, None, 20.0)),
    "entrance": ("The entrance face: SCANLAB's holes, the sockets and their labels", 7.0,
                 "B layout, C places", "B (2002 and 2003 sheets); labels C, +-1.5 mm",
                 "M39 x 1, 4 x M4, 2 x 4H7, 3 x M6, 2 x 6H7, 5 heads; DB-25 over DE-9 at y +29.12",
                 (180.0, 35.0, 12.0)),
    "stack": ("The input stack, with MK-22b on its port", 9.0, "C (scaled from the 140 and 180 mm faces)",
              "fitted: block +-0.7 to 1.7 mm, plate +-2.0 to 2.8",
              "block 83 x 83 x 86, port Ø48.8 at 110.3 out (was Ø35 at 75), 4 springs, rail; flange holes on Ø70",
              (-60.0, None, 25.0)),
    "bottom": ("The bottom face: the objective plate and SCANLAB's second mounting pattern", 6.0,
               "B outline, no holes", "B (the sheets)", "R65 plate 4.6 proud (the lens seats on it), 6 x M6, 4 x 6H7",
               (-90.0, 35.0, -55.0)),
}
COLORS = dict(housing="#646972", alu="#c9ccd0", black="#1d1d1f", brass="#b08d57", label="#e8e2c8", glass="#9cc3e6",
              steel="#aeb4ba", adapter="#5a5f66")


def export(which, src, out):
    """Tessellate the ITEMS from the laser-optics folder src into out/<which>_<key>_<n>.vtp and out/<which>_meta.json."""
    sys.path[:0] = [str(src), str(src.parents[1])]
    import numpy as np
    import pyvista as pv
    import lo_parts as LO
    h = LO.hurryscan25()
    st = LO.input_stack()
    s_, u_, v_ = st["axes"]
    pp, pd_ = st["port"]
    import cadquery as cq
    dB = cq.Vector(*pd_)
    ad = LO.place(LO.collimator_adapter(), pp, s_, dB.cross(s_))
    head = [(h["body"], "housing"), (h["connectors"], "black"), (h["fittings"], "brass"), (h["labels"], "label")]
    stack = [(st["base"], "alu"), (st["turret"], "alu"), (st.get("cell"), "black"), (st["block"], "alu"),
             (st.get("mirror_glass"), "glass"), (st["mount"], "steel"), (st["plate"], "alu"), (st.get("rail"), "alu"),
             (ad, "adapter")]
    groups = {"whole": head + stack, "entrance": head, "stack": stack, "bottom": [(h["body"], "housing")]}
    meta = {}
    for k, parts in groups.items():
        meta[k] = []
        for i, (shape, col) in enumerate(parts):
            if shape is None or shape.Volume() <= 0:
                continue
            vs, ts = shape.tessellate(0.15, 0.2)
            if not ts:
                continue
            pts = np.array([(v.x, v.y, v.z) for v in vs], float)
            faces = np.hstack([np.full((len(ts), 1), 3), np.array(ts)]).ravel()
            m = pv.PolyData(pts, faces).compute_normals(split_vertices=True, feature_angle=35)
            fn = out / f"{which}_{k}_{i}.vtp"
            m.save(str(fn))
            meta[k].append(dict(file=fn.name, color=COLORS[col]))
    (out / f"{which}_meta.json").write_text(json.dumps(meta, indent=1))


def render(out, base):
    import numpy as np
    import pyvista as pv
    from PIL import Image, ImageDraw, ImageFont
    fonts = pathlib.Path("/usr/share/fonts/truetype/dejavu")
    f_big = ImageFont.truetype(str(fonts / "DejaVuSans-Bold.ttf"), 30)
    f_mid = ImageFont.truetype(str(fonts / "DejaVuSans.ttf"), 22)
    f_sm = ImageFont.truetype(str(fonts / "DejaVuSans.ttf"), 17)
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
        yy = H // 2 - 30 * len(lines)
        for i, t in enumerate(lines):
            d.text((W // 2, yy), t, font=f_big if i == 0 else f_mid, fill=(25, 25, 25), anchor="mm")
            yy += 60 if i == 0 else 40
        for _ in range(int(secs * FPS)):
            save(img)

    card(["Desktop LPBF fast track: the scan head and its input stack",
          f"as drawn at {base} (left) and now (right), one camera for both",
          "issue #363, fidelity wave 2, child 2"], 3.0)
    for k, (title, secs, g_old, g_new, note, (az0, swing, el_deg)) in ITEMS.items():
        pl = pv.Plotter(shape=(1, 2), off_screen=True, window_size=(W, H), border=False)
        pl.set_background((0.98, 0.98, 0.97))
        ms = {w: [(pv.read(str(out / b["file"])), b["color"]) for b in meta[w][k]] for w in ("old", "new")}
        bb = np.array([m.bounds for w in ms for m, _ in ms[w]])
        lo, hi = bb[:, 0::2].min(0), bb[:, 1::2].max(0)
        c, r = (lo + hi) / 2, float(np.linalg.norm(hi - lo)) / 2
        dist = 1.3 * r / math.sin(math.radians(15))
        for i, w in enumerate(("old", "new")):
            pl.subplot(0, i)
            for m, col in ms[w]:
                pl.add_mesh(m, color=col, smooth_shading=True, specular=0.3, specular_power=15)
        nf = int(secs * FPS)
        for f in range(nf):
            t = f / max(1, nf - 1)
            az = math.radians(az0 + (360.0 * t if swing is None else swing * math.sin(math.pi * (t - 0.5))))
            el = math.radians(el_deg)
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
            d.line((W // 2, 70, W // 2, H - 92), fill=(200, 200, 200), width=2)
            d.rectangle((0, H - 88, W, H), fill=(250, 250, 248))
            d.text((W // 4, H - 62), f"at {base}: {g_old}", font=f_mid, fill=(120, 60, 40), anchor="mm")
            d.text((3 * W // 4, H - 62), f"now: {g_new}", font=f_mid, fill=(30, 90, 40), anchor="mm")
            d.text((W // 2, H - 24), f"{note}   ({2 * r:.0f} mm across)", font=f_sm, fill=(60, 60, 60), anchor="mm")
            save(img)
        pl.close()
    card(["Sources: SCANLAB's hurrySCAN 25 sheets (2002, 2003; Wayback Machine),",
          "the seller's photos 04, 06 and 08, two of them calibrated on the drawn housing",
          "(fetched, sha256-checked, never committed); fits: vendor/laser-optics/recon/hs25/"], 4.0)
    mp4 = out / "hs_clip.mp4"
    ff = shutil.which("ffmpeg")
    if ff is None:                                       # no system ffmpeg: imageio-ffmpeg's static build
        import imageio_ffmpeg
        ff = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frames / "%05d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", str(mp4)],
                   check=True)
    print("wrote", mp4, f"({n[0]} frames, {n[0] / FPS:.1f} s)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/tmp/hs-clip")
    ap.add_argument("--base", default="a1b61787")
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
