"""Before/after stills of this subsystem's parts (#349): each group as the fast-track model drew it before this work
(mp_model.ENABLED off, the same as FT_MP_HIFI=0) and as it is now, from the same camera, side by side.

Run (headless, from the repo root):
  xvfb-run -a -s "-screen 0 1920x1080x24" python desktop-lpbf/fast-track/cad/vendor/motion-powder/mp_render.py [view ...]
  view: the keys of VIEWS (default: all) or of SWEEPS (sweep-ft1, sweep-ft1v: the recoater over its travel, a GIF).
  Writes img/<view>.png (or .gif) next to this file.
"""
from __future__ import annotations

import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
CAD = HERE.parent.parent
sys.path.insert(0, str(CAD))
sys.path.insert(0, str(HERE))
import ft_model as M  # noqa: E402
import ft_render as R  # noqa: E402  (tess, plotter, caption helpers)
import mp_model as MP  # noqa: E402

IMG = HERE / "img"
W, H = 780, 640
CONTEXT_COLOR = "#c9ced4"

STAGE150 = ("Zaber X-LSM150B", "X-LSM carriage", "Recoater M8 cordset plug", "Recoater M8 data and power cable")
STAGE100 = ("Zaber X-LSM100B", "X-LSM carriage", "Recoater M8 cordset plug", "Recoater M8 data and power cable")
VSR = ("Zaber X-VSR20A", "X-VSR20A", "Piston-stage bracket plate", "Rod-end block")
RECOATER = ("Hopper", "Cord clamp", "Cord-clamp screws", "Carriage bracket and arm", "Arm screws", "Bracket screws",
            "Vibration motor", "Silicone-cord blade", "X-LSM carriage")
BED = ("Well block", "Heater plate", "Substrate", "Overflow cup", "Macor standoffs", "Well-block heaters", "Plate heater",
       "Piston rod", "Rod gland plate", "Gland O-rings", "Ø25 sleeve", "Rod-end block", "FT-0 rod collar",
       "FT-0 lead terminal bracket")
CABLES = ("Recoater M8", "Vibration motor cable", "X-VSR20A M8 cable", "X-VSR20A power plug", "X-VSR20A chain plug",
          "IP68 cable glands", "Zaber X-", "X-LSM carriage", "X-VSR20A platform", "Vibration motor, QFF", "Vibration motor")

# key: (state, bed, show, context (faded), view direction (camera from focal), zoom, section plane y or None,
#       title, sub)
VIEWS = {
    "x-lsm150b": ("FT-1", None, STAGE150, ("Deck plate",), (-0.55, -0.75, 0.5), 1.0, None,
                  "Zaber X-LSM150B-E03 (FT-1): envelope -> rebuilt from Zaber's STEP",
                  "channel, end caps, motor, controller with its knob, two M8 receptacles, terminal block and LED; "
                  "the right-angle M8 cordset up to the back-wall gland (R 25)"),
    "x-lsm100b": ("FT-1V", None, STAGE100, ("Cassette deck",), (-0.55, -0.75, 0.5), 1.0, None,
                  "Zaber X-LSM100B-E03 (FT-1V): envelope -> rebuilt from Zaber's STEP",
                  "the same rebuild on FT-1V's 245 mm cassette deck; the cordset plug and cable as in FT-1"),
    "x-vsr20a": ("FT-1", None, VSR + ("Piston rod",), (), (-0.6, -0.7, 0.35), 1.35, None,
                 "Zaber X-VSR20A-E01 piston stage (FT-1): envelope -> rebuilt from Zaber's STEP",
                 "body, platform, knob, M8 receptacles, terminal block; fab's bracket plate, riser (MK-15a/b) and "
                 "rod-end block (MK-15c); X-USBDC on 'prev', 48 V into the terminal block, the cordset on 'next'"),
    "recoater-t3": ("FT-1", None, RECOATER, ("Zaber X-LSM150B",), (-0.5, -0.8, 0.55), 1.0, None,
                    "FT-1T3 recoater: solid hopper -> bent 0.79 mm 304 (MK-28a/b), fab's clamp, arm and bracket",
                    "rivets, M2 clamp screws, M3 arm and bracket screws; QFF-130DHVZ-12290 vibration motor on a 4 mm "
                    "saddle, its swept weight (faint) and cable"),
    "recoater-d40": ("FT-1", "d40", RECOATER, ("Zaber X-LSM150B",), (-0.5, -0.8, 0.55), 1.0, None,
                     "Ø40 recoater (bed d40): solid hopper -> bent 0.79 mm 304 (MK-08a/b) and fab's made parts",
                     "the corrected flat patterns fold to 46 mm inside; the clamp's M2 at z 9 onto wall A's holes"),
    "bed-t3": ("FT-1", None, BED, (), (-0.45, -0.85, 0.42), 1.25, 0.0,
               "FT-1T3 bed, sectioned at its centre: envelopes -> fab's block, plate, substrate, rod, gland and cup",
               "KT-CP0013 cartridges (Ø6 x 20) with their PTFE leads down the rod; AS568-112 rod seals and the -031 "
               "face seal in the gland; Macor standoffs at fab's 5/16 in."),
    "bed-d40": ("FT-1", "d40", BED, (), (-0.45, -0.85, 0.42), 1.25, 0.0,
                "Ø40 bed (bed d40), sectioned: envelopes -> fab's block, plate, disc, rod, gland and cup",
                "two plate cartridges and four block cartridges with their leads; the gland's seals"),
    "bed-d25": ("FT-1", "d25", BED, (), (-0.45, -0.85, 0.42), 1.25, 0.0,
                "Ø25 sleeve (bed d25), sectioned: envelopes -> fab's sleeve, disc and plate (MK-29a/b/c)",
                "one plate cartridge; the Ø40 block, rod and gland as in d40"),
    "recoater-ft1v": ("FT-1V", None, RECOATER + ("Stage shield",), ("Zaber X-LSM100B",), (-0.5, -0.8, 0.55), 1.0,
                      None, "FT-1V recoater (cube): solid hopper -> bent MK-08a/b on the cube's arm (MK-08f) and shield "
                      "(MK-12b)", "the motor cable's loop runs to the cube's KF-25 electrical feedthrough, beside the "
                      "cordset and the block's heater and TC leads"),
    "bed-ft0": ("FT-0", None, BED, (), (-0.45, -0.85, 0.42), 1.25, 0.0,
                "FT-0 bed, sectioned: envelopes -> fab's Ø40 block, plate, disc, rod and cup",
                "no piston stage: a Ruland CL-8-A collar on the rod sets the plate; fab's lead terminal bracket; the "
                "gland's AS568 seals; KT-CP0013 cartridges with their leads down the rod"),
    "cables": ("FT-1", None, CABLES, ("Saginaw",), (-0.35, -0.9, 0.45), 1.0, None,
               "FT-1's motion cables: the Zaber daisy chain and the vibration motor's loop",
               "PC - X-USBDC - X-VSR20A 'prev'; 'next' - cordset - M16 gland - right-angle plug - X-LSM150B; 48 V into "
               "the X-VSR20A; the motor cable's rolling loop out through the same gland"),
}


def _select(parts, show, context):
    sel, ctx = [], []
    for p in parts:
        if p.name.startswith(show):
            sel.append(p)
        elif context and p.name.startswith(context):
            ctx.append(p)
    return sel, ctx


def _bbox(parts):
    bs = [p.shape.BoundingBox() for p in parts]
    lo = np.array([min(b.xmin for b in bs), min(b.ymin for b in bs), min(b.zmin for b in bs)])
    hi = np.array([max(b.xmax for b in bs), max(b.ymax for b in bs), max(b.zmax for b in bs)])
    return lo, hi


def _render(sel, ctx, cam, section_y):
    pl = R.plotter((W, H))
    for group, faded in ((ctx, True), (sel, False)):
        for p in group:
            m = R.tess(p.shape, 0.08, 0.2)
            if m is None:
                continue
            if section_y is not None and not faded:
                m = m.clip(normal="-y", origin=(0, section_y, 0), invert=True)
                if not m.n_points:
                    continue
            col = R.hex2rgb(CONTEXT_COLOR if faded else p.color)
            o = 0.18 if faded else p.opacity
            if section_y is not None and not faded and o > 0.3:
                o = 1.0
            pl.add_mesh(m, color=col, opacity=o, **R.MAT)
            if not faded and o > 0.3:
                fe = m.extract_feature_edges(feature_angle=40, boundary_edges=section_y is not None,
                                             non_manifold_edges=False, manifold_edges=False)
                if fe.n_points:
                    pl.add_mesh(fe, color=(0.12, 0.13, 0.15), line_width=1.0, opacity=0.5)
    R.cam(pl, cam)
    return R.shot(pl)


def view(key):
    st, bed, show, context, d, zoom, section, title, sub = VIEWS[key]
    hx = M.T3["park"][1] if bed is None and st == "FT-1" else None
    MP.ENABLED = False
    before = M.build(st, bed=bed, hx=hx)
    MP.ENABLED = True
    after = M.build(st, bed=bed, hx=hx)
    sel_a, ctx_a = _select(after, show, context)
    sel_b, ctx_b = _select(before, show, context)
    core = sel_a + sel_b
    if key != "cables":         # frame the parts, not the cables running off to the box wall or the PC
        core = [q for q in core if not any(w in q.name.lower() for w in ("cable", "cordset outside"))] or core
    lo, hi = _bbox(core)
    focal = (lo + hi) / 2
    diag = float(np.linalg.norm(hi - lo))
    d = np.array(d, dtype=float)
    d /= np.linalg.norm(d)
    dist = 0.5 * diag * 1.12 / math.tan(math.radians(15.0)) / zoom
    cam = dict(pos=tuple(focal + d * dist), focal=tuple(focal), view_angle=30)
    sy = None if section is None else float(section)     # section planes: on the rod axis (y 0)
    imgs = []
    for lab, sel, ctx in (("before (PR #294's model)", sel_b, ctx_b), ("after (#349)", sel_a, ctx_a)):
        img = Image.fromarray(_render(sel, ctx, cam, sy))
        dr = ImageDraw.Draw(img)
        dr.rectangle((0, 0, 260, 26), fill="#ffffffcc")
        dr.text((8, 5), lab, fill="#26323f", font=ImageFont.truetype(R.FONT, 15))
        imgs.append(np.asarray(img))
    gap = np.full((H, 6, 3), 255, dtype=np.uint8)
    both = np.hstack([imgs[0][:, :, :3], gap, imgs[1][:, :, :3]])
    out = R.caption(both, title, sub)
    IMG.mkdir(exist_ok=True)
    Image.fromarray(out).save(IMG / f"{key}.png")
    print("wrote", f"img/{key}.png", len(sel_b), "->", len(sel_a), "parts", flush=True)


SWEEPS = {
    "sweep-ft1": ("FT-1", None, "FT-1T3's recoater over the X-LSM150B's 152.4 mm travel",
                  "0 clashes at 13 positions (exact) and in the fcl sweep; the motor cable's R 30 loop rolls on the shield"),
    "sweep-ft1v": ("FT-1V", None, "FT-1V's recoater over the X-LSM100B's 101.6 mm travel",
                   "the same in the cube: the loop on MK-12b, its fixed end to the KF-25 feedthrough"),
}
SWEEP_SHOW = RECOATER + ("Vibration motor cable", "Stage shield", "Zaber X-LSM", "Recoater M8")
SWEEP_CONTEXT = ("Well block", "Substrate", "Overflow cup", "Slot nozzle", "Exhaust collector", "Deck plate",
                 "Cassette deck")


def sweep(key, n=13):
    """the recoater over its stage's whole travel and back, a frame per position: img/<key>.gif"""
    st, bed, title, sub = SWEEPS[key]
    rc = M.rc_of(st)
    lo_x, hi_x = rc["x0"] - rc["travel"] / 2, rc["x0"] + rc["travel"] / 2
    xs = [lo_x + (hi_x - lo_x) * k / (n - 1) for k in range(n)]
    builds = [(hx, M.build(st, bed=bed, hx=hx)) for hx in (xs[0], xs[-1])]
    core = [q for _, b in builds for q in b if q.name.startswith(SWEEP_SHOW) and "cable" not in q.name.lower()]
    lo, hi = _bbox(core)
    focal = (lo + hi) / 2
    diag = float(np.linalg.norm(hi - lo))
    d = np.array((-0.45, -0.85, 0.5))
    d /= np.linalg.norm(d)
    cam = dict(pos=tuple(focal + d * (0.5 * diag * 0.8 / math.tan(math.radians(15.0)))), focal=tuple(focal),
               view_angle=30)
    frames = []
    for hx in xs + xs[-2:0:-1]:
        parts = M.build(st, bed=bed, hx=hx)
        sel, ctx = _select(parts, SWEEP_SHOW, SWEEP_CONTEXT)
        img = Image.fromarray(_render(sel, ctx, cam, None))
        dr = ImageDraw.Draw(img)
        mc = MP.LAST_CTX.get("motor_cable", {})
        dr.rectangle((0, 0, 330, 26), fill="#ffffffcc")
        dr.text((8, 5), f"hopper x {hx:+.1f} mm   loop R {mc.get('r_loop_used', 0):.1f}",
                fill="#26323f", font=ImageFont.truetype(R.FONT, 15))
        frames.append(Image.fromarray(R.caption(np.asarray(img)[:, :, :3], title, sub)))
        print(f"{key}: hx {hx:+.1f}", flush=True)
    pal = [f.convert("P", palette=Image.ADAPTIVE, colors=128) for f in frames]
    IMG.mkdir(exist_ok=True)
    pal[0].save(IMG / f"{key}.gif", save_all=True, append_images=pal[1:], duration=180, loop=0, optimize=True)
    print("wrote", f"img/{key}.gif", len(frames), "frames", flush=True)


if __name__ == "__main__":
    R._warm_up()
    for k in sys.argv[1:] or list(VIEWS):
        if k in SWEEPS:
            sweep(k)
        else:
            view(k)
