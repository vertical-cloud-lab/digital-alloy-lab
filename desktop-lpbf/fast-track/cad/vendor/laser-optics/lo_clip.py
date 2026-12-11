"""The before-and-after clip of #363's child 1 (fidelity wave 2, the fiber side). Each rebuilt part is drawn as it was
at --base (left) and as it is now (right), both turning under one camera so their sizes compare. Each carries its
grade and its source.

    xvfb-run -a -s "-screen 0 1920x1080x24" python desktop-lpbf/fast-track/cad/vendor/laser-optics/lo_clip.py \
        [--out /tmp/lo-clip] [--base 184e3951]

The old parts are built from a detached git worktree of --base, made under --out and removed afterwards. Each side
runs in its own Python process so the two lo_parts modules never meet. PyVista renders the frames off screen and
ffmpeg encodes them to <out>/lo_clip.mp4 (1280 x 720, 30 fps, H.264).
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

# key: (title, seconds, grade at --base, grade now, what changed)
ITEMS = {
    "chassis": ("IPG YLR-400-SM-EOS (L1), the whole chassis", 6.0, "B overall, C details", "B overall, C details",
                "details measured on two calibrated listing photos"),
    "strip": ("L1's rear connector strip", 7.0, "C (scaled, frontal)", "C (calibrated pose, +-1.5 to 5 mm)",
              "connectors 6-18 mm higher; BNC under INTERLOCK; D-subs rear-mounted"),
    "restrictor": ("The fiber's gland and bend restrictor, and the cable leaving it", 6.0, "C (ribbed estimate)",
                   "B: Lapp SKINTOP BS-M 16",
                   "SW 19, C 86, D 8 (Lapp's table); size fitted: IoU 0.916 (M12 0.80, M20 0.71); cable 5.7"),
    "collimator": ("IPG collimator seated in MK-22b, half section", 6.0, "C (Ø27 est.)",
                   "C (Ø27.4 +2.1/-1.8 measured)", "unchanged: Ø27 in the Ø27.1 bore, 34 mm engaged"),
    "front": ("L1's front panel (screw heads and LEDs darkened)", 7.0, "C (3 screws a row + 2 at the sides)",
              "C (calibrated photo, +-1.5 mm)",
              "4 screws a row; a triangle over three 52 x 26 labels, 11-17 mm higher; the LEDs 43 mm further left"),
}
COLORS = dict(chassis="#c9ccd0", black="#1d1d1f", screw="#202328", label="#e8b400", cable="#f2c200", steel="#aeb4ba",
              adapter="#5a5f66")


def export(which, src, out):
    """Tessellate the ITEMS from the laser-optics folder src into out/<which>_<key>_<n>.vtp and out/<which>_meta.json."""
    sys.path[:0] = [str(src), str(src.parents[1])]
    import cadquery as cq
    import numpy as np
    import pyvista as pv
    import lo_parts as LO
    V = cq.Vector
    y = LO.ylr_sm_6u("L1")
    S = y["spec"]
    D = S["depth"]
    cy, zf = S["conn_y"], S["strip_z"]["fiber"]

    def box(x0, x1, y0, y1, z0, z1):
        return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))

    def crop(shape, b):
        return shape.intersect(b)

    (fp, fd) = y["fiber_exit"]
    cable = cq.Solid.makeCylinder(S["cable_d"] / 2, 90.0, V(*fp), V(*fd))
    if which == "old":                                   # the gland's 27 mm hex was part of the old chassis' compound
        hexb = crop(y["body"], box(D + 0.01, D + 12.1, cy - 16, cy + 16, zf - 16, zf + 16))
        restr = [(hexb, "black"), (y["restrictor"], "black")]
    else:
        restr = [(y["restrictor"], "black")]
    strip_box = box(D - 30, D + 100, -241.3, -110, 0, 266)
    body, labels = y["body"], y["labels"]
    cb, cboot, _ = LO.ipg_collimator()
    half = box(-60, 60, 0, 60, -260, 60)
    groups = {
        "chassis": [(body, "chassis"), (labels, "label")] + restr + [(cable, "cable")],
        "strip": [(crop(body, strip_box), "chassis"), (crop(labels, strip_box), "label")] + restr + [(cable, "cable")],
        "restrictor": restr + [(cable, "cable")],
        "collimator": [(cb.translate(V(0, 0, -3.0)).cut(half), "steel"),           # output face on the 3 mm lip
                       (cboot.translate(V(0, 0, -3.0)).cut(half), "black"),
                       (LO.collimator_adapter().cut(half), "adapter")],
        "front": [(crop(body, box(-45, 12, -241.3, 241.3, 0, 266)), "chassis"),
                  (crop(labels, box(-5, 1, -241.3, 241.3, 0, 266)), "label"),
                  # what stands 1.5 mm proud of the panel inside the handles: the screw heads and the 3 LEDs, darkened
                  (crop(body, box(-1.6, -0.01, -222, 222, 0, 266)), "screw")],
    }
    meta = {}
    for k, parts in groups.items():
        meta[k] = []
        for i, (shape, col) in enumerate(parts):
            if shape is None or shape.Volume() <= 0:
                continue
            tol = 0.4 if k in ("chassis", "strip", "front") else 0.05
            vs, ts = shape.tessellate(tol, 0.2)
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

    card(["Desktop LPBF fast track: the laser's fiber side",
          f"as drawn at {base} (left) and now (right), one camera for both",
          "issue #363, fidelity wave 2, child 1"], 3.0)
    for k, (title, secs, g_old, g_new, note) in ITEMS.items():
        pl = pv.Plotter(shape=(1, 2), off_screen=True, window_size=(W, H), border=False)
        pl.set_background((0.98, 0.98, 0.97))
        ms = {w: [(pv.read(str(out / b["file"])), b["color"]) for b in meta[w][k]] for w in ("old", "new")}
        bb = np.array([m.bounds for w in ms for m, _ in ms[w]])
        lo, hi = bb[:, 0::2].min(0), bb[:, 1::2].max(0)
        c, r = (lo + hi) / 2, float(np.linalg.norm(hi - lo)) / 2
        dist = 1.35 * r / math.sin(math.radians(15))
        for i, w in enumerate(("old", "new")):
            pl.subplot(0, i)
            for m, col in ms[w]:
                pl.add_mesh(m, color=col, smooth_shading=True, specular=0.3, specular_power=15)
        nf = int(secs * FPS)
        # the whole chassis turns once from its rear quarter; the strip (facing +x) and the front panel (facing -x)
        # swing +-35 deg about their normals
        az0, swing = {"strip": (-20.0, 35.0), "front": (160.0, 35.0)}.get(k, (-60.0, None))
        for f in range(nf):
            t = f / max(1, nf - 1)
            az = math.radians(az0 + (360.0 * t if swing is None else swing * math.sin(math.pi * (t - 0.5))))
            el = math.radians(18)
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
            d.text((W // 2, H - 24), f"{note}   (same scale both sides, {2 * r:.0f} mm across)", font=f_sm,
                   fill=(60, 60, 60), anchor="mm")
            save(img)
        pl.close()
    card(["Sources: Lapp's SKINTOP BS-M table and drawing, IPG's guides,",
          "the listing photos calibrated in vendor/laser-optics/recon/ (fetched, sha256-checked, never committed)",
          "grades and uncertainties: vendor/laser-optics/FIDELITY.md, recon/results.json"], 4.0)
    mp4 = out / "lo_clip.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frames / "%05d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", str(mp4)],
                   check=True)
    print("wrote", mp4, f"({n[0]} frames, {n[0] / FPS:.1f} s)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/tmp/lo-clip")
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
