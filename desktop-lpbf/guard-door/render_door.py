"""Render the laser guard's sliding door opening, seen from the CB 154 installation animation's camera at 1:00.

The camera, bench and walls are byu-vcl's (lpbf-videos/video2_install.py, beat 7, camera CAM_GUARD; lpbf-videos/lpbfvid/stage.py, layout
"enclosure"). They are given below in the room's frame (mm, z up) and moved into the model's frame, where the scene is built.
The machine stands on the bench as world = T(1600, -2709.44, 857 - Z_TRAY) @ Rz(180 deg) @ model: its feet (model z = Z_TRAY,
-352) stand on the bench top (z 857), its front faces the aisle. The animation's machine was 140 mm lower (its base 212 mm under
the powder plane, not 352); the camera stays where the animation had it in the room, so this is the same viewpoint.

Run from the repo root (about 1 min, most of it building and tessellating the model):
  xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/venv/bin/python desktop-lpbf/guard-door/render_door.py --tag before \
      --title "Before: the door rides a 1,060 mm rail, 410 mm past the guard"
Writes to desktop-lpbf/guard-door/renders/ (or --out):
  <tag>_closed.png, <tag>_half.png, <tag>_open.png   gdoor = 0, hi / 2 and hi (lpbf_low.MOTION["gdoor"]), 1600 x 900, no text
  <tag>_strip.png                                     the three side by side, 2400 px wide, with captions and a title
  <tag>_slide.gif                                     the door sliding open and shut: 24 frames, 800 x 450
  <tag>_open_wide.png                                 only if the door or its rail leaves the frame (or with --wide): 44 deg view
Hidden, as in the animation: the VLM tray and every part tagged "context". Parts are posed with lpbf_low.part_location(p,
{"gdoor": v}), so whatever the model moves with the door (its window, the robot's handle, any carriage) moves with it here.
"""
from __future__ import annotations

import argparse
import pathlib
import sys
import time

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cad"))
import render_low as R  # noqa: E402  (imports lpbf_low)

M = R.M
OUT = HERE / "renders"
W, H = 1600, 900                  # single frames
GIF_W, GIF_H = 800, 450
GIF_POSES = 13                    # 13 poses opening, the 11 between them again closing: 24 frames
STRIP_W = 2400
PNG_LIMIT = 1.5e6                 # bytes; a PNG over this is saved again as 256 colors

# ------------------------------------------------------------------ the room (world frame, mm, z up)
ORIGIN = (1600.0, -2709.44, 857.0 - M.Z_TRAY)          # where the model's origin stands; the model is turned 180 deg about z
CAM_POS = (2450.0, -1330.0, 1600.0)
CAM_FOCAL = (1450.0, -2450.0, 1150.0)
CAM_ANGLE = 36.0                                       # vertical view angle, deg
WIDE_ANGLE = 44.0
BENCH = dict(x=(250.0, 2950.0), y=(-3109.44, -2169.44), top=857.0, t=40.0, leg=60.0)
WALL_BACK_Y = -3139.44                                 # the booth wall behind the bench (30 mm behind it)
WALL_WEST_X = 0.0                                      # the room's west wall (250 mm past the bench's west end)
ROOM = dict(x=(0.0, 3000.0), y=(-3139.44, -139.44), h=2600.0, t=20.0)   # walls and floor drawn 3 m wide, 2.6 m tall
COL = dict(wall="#dcddda", floor="#c2c3bf", bench="#d6c4a4", leg="#9aa0a6")
# mostly ambient, so the two walls come out as two light grays (about #e7e8e5 and #d4d5d2) whatever their angle to the camera lights
ROOM_MAT = dict(smooth_shading=False, specular=0.0, ambient=0.85, diffuse=0.2)
BENCH_MAT = dict(smooth_shading=False, specular=0.0, ambient=0.6, diffuse=0.45)
EDGE = dict(color=(0.12, 0.13, 0.15), opacity=0.45)    # as render_low.Scene draws the parts' feature edges

FONTS = ["/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]


def to_model(p):
    """A room point in the model's frame."""
    return (ORIGIN[0] - p[0], ORIGIN[1] - p[1], p[2] - ORIGIN[2])


def box_model(x0, x1, y0, y1, z0, z1):
    """A room-frame box as pv.Box bounds in the model's frame."""
    a, b = to_model((x0, y0, z0)), to_model((x1, y1, z1))
    return tuple(v for k in range(3) for v in (min(a[k], b[k]), max(a[k], b[k])))


def add_room(sc):
    """Floor, the two walls and the bench, understated: flat-lit light grays and a pale wood top."""
    (x0, x1), (y0, y1), h, t = ROOM["x"], ROOM["y"], ROOM["h"], ROOM["t"]
    sc.put("floor", pv.Box(box_model(x0, x1, y0, y1, -t, 0.0)), color=R.hex2rgb(COL["floor"]), **ROOM_MAT)
    sc.put("wall_back", pv.Box(box_model(x0, x1, WALL_BACK_Y - t, WALL_BACK_Y, 0.0, h)), color=R.hex2rgb(COL["wall"]), **ROOM_MAT)
    sc.put("wall_west", pv.Box(box_model(WALL_WEST_X - t, WALL_WEST_X, y0 - t, y1, 0.0, h)), color=R.hex2rgb(COL["wall"]), **ROOM_MAT)
    # the room's corner and the walls' feet, as faint lines
    corner = [to_model((WALL_WEST_X, WALL_BACK_Y, z)) for z in (0.0, h)]
    feet = [to_model(p) for p in ((x1, WALL_BACK_Y, 0.0), (WALL_WEST_X, WALL_BACK_Y, 0.0), (WALL_WEST_X, y1, 0.0))]
    sc.put("room_lines", pv.Line(*corner).merge(pv.lines_from_points(np.array(feet))), color=EDGE["color"], opacity=0.18,
           line_width=R.EDGE_W)
    (bx0, bx1), (by0, by1), bz1, l = BENCH["x"], BENCH["y"], BENCH["top"], BENCH["leg"]
    bz0 = bz1 - BENCH["t"]
    slab = pv.Box(box_model(bx0, bx1, by0, by1, bz0, bz1))
    legs = [pv.Box(box_model(x, x + l, y, y + l, 0.0, bz0)) for x in (bx0, bx1 - l) for y in (by0, by1 - l)]
    legs = legs[0].merge(legs[1:])
    sc.put("bench", slab, color=R.hex2rgb(COL["bench"]), **BENCH_MAT)
    sc.put("legs", legs, color=R.hex2rgb(COL["leg"]), **BENCH_MAT)
    sc.put("bench_edges", slab.extract_feature_edges(feature_angle=40).merge(legs.extract_feature_edges(feature_angle=40)),
           line_width=R.EDGE_W, **EDGE)


def camera(sc, angle=CAM_ANGLE):
    sc.cam(to_model(CAM_POS), to_model(CAM_FOCAL), (0, 0, 1), angle)


def pose(sc, v):
    """The door at gdoor = v. Scene.set poses each group with group_location; part_location goes through the model's own rules
    for what rides with what, so any part the model moves with the door follows it."""
    state = {"gdoor": float(v)}
    sc.set(state=state)
    for a, e, s, p in sc.actors.values():
        loc = M.part_location(p, state)
        m = np.eye(4) if loc is None else R.loc_matrix(loc)
        for act in (a, e, s):
            if act is not None and not isinstance(act, str):
                act.user_matrix = m


def moving(p):
    return M.moves_with(p, "gdoor")


def is_rail(p):
    n = p.name.lower()
    return not moving(p) and "rail" in n and ("door" in n or "guard" in n)


def corners(shapes):
    bb = None
    for s in shapes:
        b = s.BoundingBox()
        bb = b if bb is None else bb.add(b)
    if bb is None:
        return None, None
    pts = np.array([(x, y, z) for x in (bb.xmin, bb.xmax) for y in (bb.ymin, bb.ymax) for z in (bb.zmin, bb.zmax)])
    return pts, bb


def to_px(sc, pts):
    """Model points to image pixels (x right, y down) for the camera as set."""
    ren, (_, h) = sc.pl.renderer, sc.pl.window_size
    out = []
    for x, y, z in pts:
        ren.SetWorldPoint(float(x), float(y), float(z), 1.0)
        ren.WorldToDisplay()
        dx, dy, _ = ren.GetDisplayPoint()
        out.append((dx, h - dy))
    return np.array(out)


def frame_check(sc, parts, values):
    """Print where the door (with everything riding on it) and the fixed rail land in the frame; True if all inside."""
    w, h = sc.pl.window_size
    ok = True
    rails = [p for p in parts if is_rail(p)]
    checks = []
    for v in values:
        st = {"gdoor": v}
        shapes = [p.shape if M.part_location(p, st) is None else p.shape.moved(M.part_location(p, st)) for p in parts if moving(p)]
        checks.append((f"door group at gdoor = {v:g}", *corners(shapes)))
    checks.append(("fixed rail (" + ", ".join(p.name for p in rails) + ")" if rails else "fixed rail: none found", *corners(p.shape for p in rails)))
    for label, pts, bb in checks:
        if pts is None:
            print(f"  {label}")
            continue
        px = to_px(sc, pts)
        inside = (px[:, 0] >= 0).all() and (px[:, 0] <= w).all() and (px[:, 1] >= 0).all() and (px[:, 1] <= h).all()
        margin = min(px[:, 0].min(), w - px[:, 0].max(), px[:, 1].min(), h - px[:, 1].max())
        ok &= bool(inside)
        print(f"  {label}: model x {bb.xmin:.0f}..{bb.xmax:.0f}, z {bb.zmin:.0f}..{bb.zmax:.0f} -> px x {px[:, 0].min():.0f}..{px[:, 0].max():.0f}, "
              f"y {px[:, 1].min():.0f}..{px[:, 1].max():.0f} of {w} x {h}: {'in frame' if inside else 'OUT OF FRAME'} "
              f"(closest edge {margin:.0f} px)")
    return ok


def font(px):
    for path in FONTS:
        try:
            return ImageFont.truetype(path, px)
        except OSError:
            continue
    return ImageFont.load_default(size=px)


def save_png(im, path):
    im.save(path, optimize=True)
    if path.stat().st_size > PNG_LIMIT:
        im.convert("RGB").quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(path, optimize=True)
    print(f"wrote {path.name}: {im.width} x {im.height}, {path.stat().st_size / 1e6:.2f} MB")


def strip(shots, captions, title, path, gutter=15, top=64, band=50):
    n = len(shots)
    w = (STRIP_W - gutter * (n + 1)) // n
    h = round(w * H / W)
    out = Image.new("RGB", (STRIP_W, top + h + band), "white")
    d = ImageDraw.Draw(out)
    d.text((gutter, top / 2 + 2), title, font=font(30), fill=(78, 88, 100), anchor="lm")
    for k, (im, cap) in enumerate(zip(shots, captions)):
        x = gutter + k * (w + gutter)
        out.paste(Image.fromarray(im).resize((w, h), Image.LANCZOS), (x, top))
        d.text((x + w / 2, top + h + band / 2), cap, font=font(24), fill=(40, 48, 58), anchor="mm")
    save_png(out, path)


def slide_gif(sc, hi, path):
    sc.pl.window_size = (GIF_W, GIF_H)
    camera(sc)
    shots = []
    for k in range(GIF_POSES):
        pose(sc, hi * R.ease(k / (GIF_POSES - 1)))
        shots.append(sc.shot())
    hold = 8                                           # 8 x 90 ms shut and open (repeated frames merge into one, longer)
    frames = [shots[0]] * hold + shots[1:] + [shots[-1]] * (hold - 1) + shots[-2:0:-1]
    R.save_gif(frames, path, ms=90, hold_last=0)
    sc.pl.window_size = (W, H)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tag", default="before", help="file name prefix, e.g. before or after")
    ap.add_argument("--title", default=None, help="title over the strip (default: the tag)")
    ap.add_argument("--wide", action="store_true", help=f"also render <tag>_open_wide.png ({WIDE_ANGLE:g} deg) even if all is in frame")
    ap.add_argument("--out", type=pathlib.Path, default=OUT, help="output folder (default: guard-door/renders)")
    a = ap.parse_args()
    t0 = time.time()
    out = a.out
    out.mkdir(parents=True, exist_ok=True)
    parts = [p for p in M.build() if p.module != "tray" and "context" not in p.tags]
    t1 = time.time()
    hi = float(M.MOTION["gdoor"]["hi"])
    print(f"model: {len(parts)} parts shown, {sum(moving(p) for p in parts)} move with the door, gdoor 0..{hi:g} mm ({t1 - t0:.0f} s)")
    sc = R.Scene(parts, (W, H))
    add_room(sc)
    camera(sc)
    print(f"scene tessellated ({time.time() - t1:.0f} s)")
    states = [("closed", 0.0, "closed"), ("half", hi / 2, "half open"), ("open", hi, f"open, {hi:g} mm")]
    shots = []
    for key, v, _ in states:
        pose(sc, v)
        im = sc.shot()
        shots.append(im)
        save_png(Image.fromarray(im), out / f"{a.tag}_{key}.png")
    print(f"framing ({CAM_ANGLE:g} deg vertical view angle):")
    in_frame = frame_check(sc, parts, [v for _, v, _ in states])
    if a.wide or not in_frame:
        camera(sc, WIDE_ANGLE)
        pose(sc, hi)
        save_png(Image.fromarray(sc.shot()), out / f"{a.tag}_open_wide.png")
        print(f"framing ({WIDE_ANGLE:g} deg):")
        frame_check(sc, parts, [hi])
        camera(sc)
    strip(shots, [c for _, _, c in states], a.title or a.tag, out / f"{a.tag}_strip.png")
    slide_gif(sc, hi, out / f"{a.tag}_slide.gif")
    print(f"total {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
