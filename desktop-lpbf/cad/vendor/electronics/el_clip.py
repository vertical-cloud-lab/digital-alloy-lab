"""The before-and-after clip of #363's child 6 (fidelity wave 2, electronics part 2): each rebuilt part as it was drawn
at --base (left) beside today's model (right), turning together under one camera so their sizes compare, with each
grade and its source.

    xvfb-run -a python desktop-lpbf/cad/vendor/electronics/el_clip.py [--out /tmp/el-clip] [--base 184e3951]

The old parts are built from a detached git worktree of --base made under --out (removed afterwards), each side in its
own Python process so the two vendor.electronics packages never meet. Both sides are the drawn models (DAL_VENDOR_CAD=0:
the makers' solids are not in the repo). Frames are rendered off screen by PyVista and encoded by ffmpeg (or
imageio-ffmpeg's binary) to <out>/el_clip.mp4 (1280 x 720, 30 fps, H.264).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import pathlib
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
W, H, FPS, SEG = 1280, 720, 30, 6.0

# key: (title, grade at --base, today's grade and source, camera)
ITEMS = {
    "rtc4": ("SCANLAB RTC4 PCIe board", "B outline, C connectors and headers",
             "B card, x1 edge, bracket and D-subs (PCI Express CEM r2.0); C the D-subs' and headers' positions, "
             "from SCANLAB's photo (IoU 0.915)", "turn"),
    "pc_rear": ("The RTC4 in the tower's x16 slot, from behind", "the bracket at the rear panel, its flange bent in",
                "the slot plane 10.57 mm inside the panel (Dell's Figs. 34-35, est. +-0.8), "
                "the CEM flange bent out to reach it", "rear"),
    "pc_tower": ("Dell Pro Tower QCT1250", "B envelope and slots, C rear and front features",
                 "same grades, every feature read off Dell's views: back openings IoU 0.874 (445 matched, "
                 "0.09 mm median), front inset 0.931", "turn"),
    "pi_node": ("Raspberry Pi 5 with the MCC 128 and MCC 134 HATs", "B outline, C terminals",
                "B as drawn here, A with Digilent's MCC 134 STEP fetched: against Digilent's files, "
                "boards IoU 0.973 / 0.991, blocks 0.914 / 0.935", "turn"),
}


def build(key):
    from vendor.electronics import catalog as CAT                        # noqa: PLC0415
    from vendor.electronics import computing as COMP                     # noqa: PLC0415
    if key == "rtc4":
        return [COMP.rtc4_card("rtc4")]
    if key == "pi_node":
        return [COMP.pi_node("pi_node")]
    tw = COMP.pc_tower("pc")
    if key == "pc_tower":
        return [tw]
    s = CAT.SPEC["pc"]
    card = COMP.rtc4_card("rtc4")
    zc = s["slot_z0"] + s["card_slot"] * 20.32
    if "card_y" in tw.meta:                                              # today's seat (ft_electrical.pc())
        org = (tw.meta["card_x"], tw.meta["card_y"], zc + card.meta["xc"])
    else:                                                                # --base's ft_electrical.pc()
        org = (tw.meta["mb_x"], s["D"], zc + card.meta["xc"])
    return [tw, card.placed(org, (0, 0, -1), (-1, 0, 0))]


def export(which, src, out):
    """Tessellate ITEMS from the cad folder src into out/<which>_<key>_<n>.vtp and out/<which>_meta.json."""
    sys.path.insert(0, str(src))
    import numpy as np                                                   # noqa: PLC0415
    import pyvista as pv                                                 # noqa: PLC0415
    from vendor.electronics.geom import COLORS                           # noqa: PLC0415
    meta = {}
    for k in ITEMS:
        meta[k] = []
        n = 0
        for it in build(k):
            for name, sh, col in it.bodies:
                vs, ts = sh.tessellate(0.05, 0.2)
                if not ts:
                    continue
                pts = np.array([(v.x, v.y, v.z) for v in vs], float)
                faces = np.hstack([np.full((len(ts), 1), 3), np.array(ts)]).ravel()
                m = pv.PolyData(pts, faces).compute_normals(split_vertices=True, feature_angle=35)
                fn = out / f"{which}_{k}_{n}.vtp"
                n += 1
                m.save(str(fn))
                meta[k].append(dict(file=fn.name, color=COLORS.get(col, col if str(col).startswith("#") else "#9a9a9a"),
                                    name=name))
    (out / f"{which}_meta.json").write_text(json.dumps(meta, indent=1))


def ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    import imageio_ffmpeg                                                # noqa: PLC0415
    return imageio_ffmpeg.get_ffmpeg_exe()


def render(out, base):
    import numpy as np                                                   # noqa: PLC0415
    import pyvista as pv                                                 # noqa: PLC0415
    from PIL import Image, ImageDraw, ImageFont                          # noqa: PLC0415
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

    def wrap(text, font, width=600):
        lines, cur = [], ""
        for w in text.split():
            t = f"{cur} {w}".strip()
            if cur and font.getlength(t) > width:
                lines.append(cur)
                cur = w
            else:
                cur = t
        return lines + [cur]

    def card(lines, secs):
        img = Image.new("RGB", (W, H), (250, 250, 248))
        d = ImageDraw.Draw(img)
        y = H // 2 - 30 * len(lines)
        for i, t in enumerate(lines):
            d.text((W // 2, y), t, font=f_big if i == 0 else f_mid, fill=(25, 25, 25), anchor="mm")
            y += 60 if i == 0 else 40
        for _ in range(int(secs * FPS)):
            save(img)

    card(["Desktop LPBF fast track: electronics, part 2",
          f"as drawn at {base} (left) and now (right), one camera for both",
          "issue #363, fidelity wave 2, child 6"], 3.0)
    nf = int(SEG * FPS)
    for k, (title, g_old, g_new, cam) in ITEMS.items():
        pl = pv.Plotter(shape=(1, 2), off_screen=True, window_size=(W, H), border=False)
        pl.set_background((0.98, 0.98, 0.97))
        ms = {w: [(pv.read(str(out / b["file"])), b["color"]) for b in meta[w][k]] for w in ("old", "new")}
        bb = np.array([m.bounds for w in ms for m, _ in ms[w]])
        lo, hi = bb[:, 0::2].min(0), bb[:, 1::2].max(0)
        c, r = (lo + hi) / 2, float(np.linalg.norm(hi - lo)) / 2
        if cam == "rear":                                                # the slot: x 26-153, z 102-124, at y = D
            c, r = np.array([86.0, 285.0, 113.0]), 50.0
        dist = 1.45 * r / math.sin(math.radians(15))
        for i, w in enumerate(("old", "new")):
            pl.subplot(0, i)
            for m, col in ms[w]:
                pl.add_mesh(m, color=col, smooth_shading=True, specular=0.3, specular_power=18)
        for f in range(nf):
            if cam == "rear":                                            # swing across the back, 55 deg each way
                az = math.radians(90 + 55 * math.sin(2 * math.pi * f / nf))
                el = math.radians(18 + 10 * math.sin(4 * math.pi * f / nf))
                eye = c + dist * np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
            else:
                az = math.radians(30 + 360.0 * f / nf)
                el = math.radians(22)
                eye = c + dist * np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
            for i in range(2):
                pl.subplot(0, i)
                pl.camera_position = [tuple(eye), tuple(c), (0.0, 0.0, 1.0)]
                pl.camera.view_angle = 30
                pl.renderer.ResetCameraClippingRange()
            # PyVista 0.49: screenshot() alone doesn't redraw after a camera move (#364: the uploaded clip was frozen)
            pl.render()
            img = Image.fromarray(pl.screenshot(return_img=True))
            d = ImageDraw.Draw(img)
            d.rectangle((0, 0, W, 58), fill=(250, 250, 248))
            d.text((W // 2, 30), title, font=f_mid, fill=(20, 20, 20), anchor="mm")
            d.line((W // 2, 70, W // 2, H - 106), fill=(200, 200, 200), width=2)
            d.rectangle((0, H - 100, W, H), fill=(250, 250, 248))
            for x0, head, col, text in ((W // 4, f"at {base}", (120, 60, 40), g_old),
                                        (3 * W // 4, "now", (30, 90, 40), g_new)):
                d.text((x0, H - 80), head, font=f_mid, fill=col, anchor="mm")
                for j, t in enumerate(wrap(text, f_sm)[:2]):
                    d.text((x0, H - 52 + 24 * j), t, font=f_sm, fill=(70, 70, 70), anchor="mm")
            save(img)
        pl.close()
    card(["Sources",
          "PCI Express CEM r2.0; SCANLAB's RTC4 data sheet and manual; Dell's owner's manual;",
          "Digilent's drawings and STEP files (fetched and sha256-checked, never committed)",
          "grades and uncertainties: cad/vendor/electronics/FIDELITY.md"], 3.0)
    mp4 = out / "el_clip.mp4"
    subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frames / "%05d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", str(mp4)],
                   check=True)
    print("wrote", mp4, f"({n[0]} frames, {n[0] / FPS:.1f} s)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/tmp/el-clip")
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
    env = dict(os.environ, DAL_VENDOR_CAD="0")
    try:
        for which, src in (("old", wt / "desktop-lpbf" / "cad"), ("new", REPO / "desktop-lpbf" / "cad")):
            subprocess.run([sys.executable, __file__, "--out", str(out), "--export", which, "--src", str(src)],
                           check=True, env=env)
    finally:
        subprocess.run(["git", "-C", str(REPO), "worktree", "remove", "--force", str(wt)], check=False)
    render(out, a.base)


if __name__ == "__main__":
    main()
