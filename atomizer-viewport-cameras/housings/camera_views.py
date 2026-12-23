#!/usr/bin/env python3
"""What the cameras see from where the housings hold them, rendered on the machine model (viz3d/):

* renders/front_views.png: the front unit's two cameras, the Camera Module 3 Wide (square to the glass) and the HQ
  Camera with its 16 mm lens (tilted at the landing spot), in each of the three stack set-ups in viz3d/model.py, looking
  through the measured LED ring, its 65 mm hole, the casing's spigot and the DN100 nut. The hole is drawn running the
  full 35 mm down to the glass (the worst case: what's under the ring's lip is not measured). Each picture is rendered
  twice, the second time with only the ring, the nut and the casing drawn, in black, to measure how much of the
  picture they cut off. Numbers in renders/front_views.json.
* renders/camera_views.png: the top unit's Camera Module 3 through the lid window, next to the HQ Camera it replaced.

    xvfb-run -a -s "-screen 0 1920x1080x24" python camera_views.py          # both figures
    xvfb-run -a -s "-screen 0 1920x1080x24" python camera_views.py front    # only the front one
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SETUPS = [("measured", "8 Oct set-up (how the lab runs it now)"), ("training", "training set-up"),
          ("oct6", "6 Oct set-up (the melt landed on the upper sonotrode)")]
# (horizontal, vertical) field of view in degrees, and the rendered size
WIDE = (102.0, 67.0, (1280, 686))       # Camera Module 3 Wide (Raspberry Pi's figures)
HQ16 = (22.2, 16.75, (960, 720))        # IMX477, 6.29 x 4.71 mm, behind a 16 mm lens
CM3 = (66.0, 41.0, (1280, 720))         # Camera Module 3, standard lens


def tess(shape, tol=0.2):
    import pyvista as pv
    vs, fs = shape.tessellate(tol, 0.2)
    v = np.array([[p.x, p.y, p.z] for p in vs])
    return pv.PolyData(v, np.hstack([[3, *t] for t in fs])).compute_normals(split_vertices=True, feature_angle=35)


# ------------------------------------------------------------------------------------------- one set-up (a subprocess)
def render(sc, cam, fov, near=0.15):
    """The scene from cam = (eye, look direction, up), with a near clipping plane close enough for the hole's edge."""
    hfov, vfov, size = fov
    eye, look, up = (np.asarray(v, float) for v in cam)
    sc.apply()
    pl = sc.pl
    pl.window_size = size
    pl.camera_position = [tuple(eye), tuple(eye + look * 100.0), tuple(up)]
    pl.camera.view_angle = vfov
    pl.camera.clipping_range = (near, 4000.0)
    pl.render()
    return pl.screenshot(return_img=True)


def mask(sc, cam, fov, occluders):
    """The same view with only the occluders drawn, flat black on white: True where they cut the picture off."""
    saved = {}
    for name, actor in sc.actors.items():
        pr = actor.GetProperty()
        saved[name] = (pr.GetColor(), pr.GetOpacity(), pr.GetAmbient(), pr.GetDiffuse(), pr.GetSpecular())
        if name in occluders and sc.alpha.get(name, 1.0) > 0:
            pr.SetColor(0, 0, 0)
            pr.SetAmbient(1.0), pr.SetDiffuse(0.0), pr.SetSpecular(0.0)
        else:
            pr.SetOpacity(0.0)
    hfov, vfov, size = fov
    eye, look, up = (np.asarray(v, float) for v in cam)
    pl = sc.pl
    pl.window_size = size
    pl.camera_position = [tuple(eye), tuple(eye + look * 100.0), tuple(up)]
    pl.camera.view_angle = vfov
    pl.camera.clipping_range = (0.15, 4000.0)
    pl.render()
    img = pl.screenshot(return_img=True)
    for name, actor in sc.actors.items():
        c, o, a, d, s = saved[name]
        pr = actor.GetProperty()
        pr.SetColor(*c), pr.SetOpacity(o), pr.SetAmbient(a), pr.SetDiffuse(d), pr.SetSpecular(s)
    return img.mean(axis=2) < 60


def project(p, cam, fov):
    """(horizontal, vertical) angle of world point p from the camera's axis in degrees, and its pixel, or None if it
    is behind the camera."""
    eye, look, up = (np.asarray(v, float) for v in cam)
    look = look / np.linalg.norm(look)
    right = np.cross(look, up)
    right /= np.linalg.norm(right)
    upv = np.cross(right, look)
    v = np.asarray(p, float) - eye
    z = v @ look
    if z <= 0:
        return None
    tx, ty = (v @ right) / z, (v @ upv) / z
    hfov, vfov, (w, h) = fov
    px = w / 2 + tx / math.tan(math.radians(vfov / 2)) * h / 2
    py = h / 2 - ty / math.tan(math.radians(vfov / 2)) * h / 2
    return math.degrees(math.atan(tx)), math.degrees(math.atan(ty)), px, py


def one_setup(setup: str, out: Path):
    os.environ["VIZ3D_STACK"] = setup
    sys.path.insert(0, str(HERE / "viz3d"))
    sys.path.insert(0, str(HERE))
    import cadquery as cq
    import pyvista as pv
    import housings as H
    import model as MD
    import scene as S
    pl = H.placements(MD)["front"]
    inv = np.linalg.inv(pl)
    w = lambda p: (pl @ np.append(np.asarray(p, float), 1.0))[:3]            # noqa: E731 - ring frame to world
    wd = lambda d: pl[:3, :3] @ np.asarray(d, float)                          # noqa: E731
    imp = np.asarray(MD.IMPACT, float)
    imp_l = (inv @ np.append(imp, 1.0))[:3]
    lo, hi = H.F2_TILT_RANGE
    tilt = float(np.clip(round(H.f2_aim(imp_l) * 2) / 2, lo, hi))
    sc = S.Scene("fv", "", size=WIDE[2], gif=False, mp4=False)
    S.load_machine(sc, hide=("viewport_flange", "viewport_glass", "door_glass"))
    occ = []
    for p in H.front_unit_dual(tilt) + H.front_context():
        if p.name in ("port_glass", "display_5in_hdmi", "front_bezel", "pi5"):
            continue                                                          # the glass is clear; the rest is behind
        name = f"u:{p.name}"
        sc.add(name, tess(H.moved(p.shape, pl)), p.color, "unit")
        occ.append(name)
    # the worst case under the ring's lip: its 65 mm hole running all the way down to the glass
    liner = H.ngon(12, H.M["ring_hole"] + 8.0, -H.M["ring_glass"], -19.0).cut(
        H.ngon(12, H.M["ring_hole"], -H.M["ring_glass"] - 1, -18.0)).val()
    sc.add("u:liner", tess(H.moved(liner, pl)), (0.30, 0.31, 0.34), "unit")
    occ.append("u:liner")
    sc.add("stream", pv.Line((0, 0, MD.NOZZLE_EXIT_Z), imp).tube(radius=1.4, n_sides=12), (1.0, 0.45, 0.05), "marks")
    sc.add("landing", pv.Sphere(radius=3.0, center=imp), (0.9, 0.05, 0.05), "marks")
    y_l = np.array([0, 1.0, 0])
    cams = {
        "wide": ((w((H.F2_W_X, 0, H.F2_W_LENS - 0.05)), wd((0, 0, -1.0)), wd(y_l)), WIDE, "u:cm3_wide"),
    }
    lens, d = H.f2_hq_lens(tilt)
    up_hq = H.f2_tilt_matrix(tilt)[:3, :3] @ y_l
    cams["hq"] = ((w(lens + d * 0.05), wd(d), wd(up_hq)), HQ16, "u:hq_camera_m12")
    pts = {"landing": imp, "upper_end": np.asarray(MD.UPPER_END, float), "plate_c": np.asarray(MD.PLATE_C, float)}
    al, ac = MD.plate_dirs(MD.SETUP.clock)
    face = MD.TIP + MD.STACK_DIR * MD.PLATE_T
    for k, (a, b) in enumerate([(-MD.HOLE_E, 0.0), (MD.PLATE_L - MD.HOLE_E, 0.0)]):
        pts[f"plate_end{k}"] = face + al * a + ac * b
    res = dict(setup=setup, tilt=tilt, aim=round(H.f2_aim(imp_l), 1), lands_on=MD.IMPACT_ON,
               landing_dist_hq=round(float(np.linalg.norm(imp - cams["hq"][0][0])), 0))
    for key, (cam, fov, own) in cams.items():
        sc.alpha[own] = 0.0                                                   # not its own lens
        img = render(sc, cam, fov)
        m = mask(sc, cam, fov, [o for o in occ if o != own])
        sc.alpha[own] = 1.0
        Image.fromarray(img).save(out / f"{setup}_{key}.png")
        r = dict(blocked_pct=round(100.0 * float(m.mean()), 1))
        h, wpx = m.shape
        # how far in from each edge the ring's edge reaches, as a share of the picture's width or height
        cols, rows = m.mean(axis=0), m.mean(axis=1)
        r["cut_from_left_pct"] = round(100.0 * float(np.argmax(cols < 0.5)) / wpx, 1) if cols[0] >= 0.5 else 0.0
        r["cut_from_right_pct"] = round(100.0 * float(np.argmax(cols[::-1] < 0.5)) / wpx, 1) if cols[-1] >= 0.5 else 0.0
        r["corners_blocked"] = [bool(m[y, x]) for y, x in ((2, 2), (2, wpx - 3), (h - 3, 2), (h - 3, wpx - 3))]
        for n, p in pts.items():
            pr = project(p, cam, fov)
            if pr is None:
                r[n] = dict(in_picture=False)
                continue
            ax, ay, px, py = pr
            inside = 0 <= px < wpx and 0 <= py < h
            r[n] = dict(deg=[round(ax, 1), round(ay, 1)], in_picture=bool(inside),
                        blocked=bool(m[int(py), int(px)]) if inside else None)
        res[key] = r
    (out / f"{setup}.json").write_text(json.dumps(res, indent=1, default=float))
    sc.pl.close()


# ---------------------------------------------------------------------------------------------------------- figures
def font(size, bold=False):
    sys.path.insert(0, str(HERE / "viz3d"))
    import scene as S
    return S.font(size, bold=bold)


def tile(img: Image.Image, title: str, notes: list[str], w=640, warn=False, h=None) -> Image.Image:
    img = img.resize((round(img.width * h / img.height), h) if h else (w, round(img.height * w / img.width)))
    w = img.width
    top = 40 + 26 * len(notes)
    out = Image.new("RGB", (w, img.height + top), "white")
    out.paste(img, (0, top))
    d = ImageDraw.Draw(out)
    d.text((8, 6), title, font=font(22, bold=True), fill=(20, 20, 24))
    for k, n in enumerate(notes):
        d.text((8, 38 + 26 * k), n, font=font(18), fill=(170, 40, 30) if (warn and k == len(notes) - 1)
               else (60, 60, 66))
    return out


def side(p):
    h, v = p["deg"]
    s = []
    if abs(h) >= 0.5:
        s.append(f"{abs(h):.0f} deg left" if h < 0 else f"{abs(h):.0f} deg right")
    if abs(v) >= 0.5:
        s.append(f"{abs(v):.0f} deg down" if v < 0 else f"{abs(v):.0f} deg up")
    return ": " + ", ".join(s) + " from the center" if s else " at the center"


def front_figure(tmp: Path):
    rows, info = [], {}
    for setup, label in SETUPS:
        r = json.loads((tmp / f"{setup}.json").read_text())
        info[setup] = r
        wv, hq = r["wide"], r["hq"]
        seen = [k for k in ("landing", "upper_end", "plate_c") if wv[k]["in_picture"] and not wv[k]["blocked"]]
        miss = [k for k in ("landing", "upper_end", "plate_c") if k not in seen]
        names = {"landing": "landing spot", "upper_end": "upper sonotrode", "plate_c": "plate"}
        cut = wv["blocked_pct"]
        edge = [n for n, k in (("left", "cut_from_left_pct"), ("right", "cut_from_right_pct")) if wv[k] > 0]
        wn = [f"landing spot{side(wv['landing'])}",
              ("plate, landing spot and upper sonotrode all in view" if not miss else
               "not in view: " + ", ".join(names[k] for k in miss)),
              (f"cut off: {cut:.0f}% of the picture, at its {' and '.join(edge) or 'corners'} edge (the ring)"
               if cut >= 0.5 else "nothing cut off")]
        hn = ["",
              f"lens to landing spot {r['landing_dist_hq']:.0f} mm",
              (f"cut off: {hq['blocked_pct']:.0f}% of the picture" if hq["blocked_pct"] >= 0.5 else "nothing cut off")]
        hn[0] = f"landing spot{side(hq['landing'])}"
        t1 = tile(Image.open(tmp / f"{setup}_wide.png"), "Camera Module 3 Wide, square to the glass", wn,
                  warn=cut >= 0.5, h=340)
        t2 = tile(Image.open(tmp / f"{setup}_hq.png"), f"HQ + 16 mm, tilted {r['tilt']:+.1f} deg", hn,
                  warn=hq["blocked_pct"] >= 0.5, h=340)
        rows.append((label, t1, t2))
    w = rows[0][1].width + rows[0][2].width + 30
    hs = [max(a.height, b.height) + 44 for _, a, b in rows]
    head = 74
    fig = Image.new("RGB", (w, sum(hs) + 10 * len(rows) + head + 10), "white")
    d = ImageDraw.Draw(fig)
    d.text((10, 8), "Front unit: what each camera sees through the LED ring's 65 mm hole",
           font=font(26, bold=True), fill=(20, 20, 24))
    d.text((10, 42), "Red dot: where the stream lands. The hole is drawn running all the way down to the glass "
           "(the worst case).", font=font(18), fill=(60, 60, 66))
    y = head
    for (label, a, b), hgt in zip(rows, hs):
        d.rectangle((10, y, w - 10, y + 34), fill=(232, 236, 244))
        d.text((18, y + 5), label[0].upper() + label[1:], font=font(22, bold=True), fill=(30, 50, 110))
        fig.paste(a, (10, y + 44))
        fig.paste(b, (20 + a.width, y + 44))
        y += hgt + 10
    fig.save(HERE / "renders" / "front_views.png", optimize=True)
    (HERE / "renders" / "front_views.json").write_text(json.dumps(info, indent=1) + "\n")
    print("front_views.png", {k: (v["tilt"], v["wide"]["blocked_pct"], v["hq"]["blocked_pct"]) for k, v in info.items()})


def top_figure():
    """The top unit's two tiles (unchanged from 22 Dec): Camera Module 3 through the lid window, and the HQ it replaced."""
    os.environ["VIZ3D_STACK"] = "measured"
    sys.path.insert(0, str(HERE / "viz3d"))
    sys.path.insert(0, str(HERE))
    import pyvista as pv  # noqa: F401
    import housings as H
    import model as MD
    import scene as S
    import cadquery as cq
    outer = MD.hexframe(MD.HOOD_R0, MD.HOOD_R1, MD.HOOD_Z0, MD.HOOD_H1, MD.HOOD_H2)
    inner = MD.hexframe(MD.HOOD_R0 - 5, MD.HOOD_R1 - 5, MD.HOOD_Z0 - 1, MD.HOOD_H1 + 1, MD.HOOD_H2 - 6)
    a0, a1 = MD.HOOD_R0 * math.cos(math.pi / 6), MD.HOOD_R1 * math.cos(math.pi / 6)
    zc = MD.HOOD_Z0 + MD.HOOD_H1 + MD.HOOD_H2 / 2
    tl = math.atan2(a0 - a1, MD.HOOD_H2)
    n = np.array([0, -math.cos(tl), math.sin(tl)])
    c = np.array([0, -(a0 + a1) / 2, zc])
    plane = cq.Plane(origin=tuple(c - n * 30.0), xDir=(1, 0, 0), normal=tuple(n))
    hood = outer.cut(inner).cut(cq.Workplane(plane).rect(MD.LID_WIN_W, MD.LID_WIN_H).extrude(60).val())
    g = H.top_geometry(MD)
    tiles = []
    for fov, title in ((HQ16, "Top: HQ Camera + 16 mm (October design)"), (CM3, "Top: Camera Module 3 (this design)")):
        sc = S.Scene("cv", "", size=fov[2], gif=False, mp4=False)
        S.load_machine(sc, hide=("viewport_flange", "viewport_glass", "door_glass", "hood_window", "hood"))
        sc.add("hood_open", tess(hood, 0.3), MD.STEEL, "hood")
        img = Image.fromarray(render(sc, (g["lens"], g["look"], g["ey"]), fov, near=1.0))
        sc.pl.close()
        if fov is CM3:
            corners = [project(c + sx * MD.LID_WIN_W / 2 * np.array([1.0, 0, 0]) + sy * MD.LID_WIN_H / 2
                               * np.cross(n, [1.0, 0, 0]), (g["lens"], g["look"], g["ey"]), fov)[2:]
                       for sx in (-1, 1) for sy in (-1, 1)]
            screen_figure(img, corners)
        f = 16.0 if fov is HQ16 else 4.74
        px = 57.1 * f / g["melt_dist"] / (1.55e-3 if fov is HQ16 else 1.4e-3)
        tiles.append(tile(img, title, [f"crucible bore about {px:.0f} px across at full resolution"]))
    w = tiles[0].width
    fig = Image.new("RGB", (2 * w + 30, max(t.height for t in tiles) + 20), "white")
    for k, t in enumerate(tiles):
        fig.paste(t, (k * (w + 10) + 10, 10))
    fig.save(HERE / "renders" / "camera_views.png", optimize=True)
    print("camera_views.png")


def screen_figure(pic: Image.Image, corners: list) -> dict:
    """renders/top_screen_orientation.png: the Camera Module 3's picture on the 5 in Touch Display 2 (720 x 1280),
    sideways and upright, whole and cropped to the lid window (its corners' pixels, plus 4% each way)."""
    xs, ys = [c[0] for c in corners], [c[1] for c in corners]
    mx, my = 0.04 * (max(xs) - min(xs)), 0.04 * (max(ys) - min(ys))
    box = (max(0, round(min(xs) - mx)), max(0, round(min(ys) - my)), min(pic.width, round(max(xs) + mx)),
           min(pic.height, round(max(ys) + my)))
    crop = pic.crop(box)
    tiles, fills = [], {}
    for (name, size), (what, im) in [(o, w) for o in (("sideways", (1280, 720)), ("upright", (720, 1280)))
                                     for w in (("whole picture", pic), ("window crop", crop))]:
        sw, sh = round(size[0] * 0.4), round(size[1] * 0.4)
        k = min(sw / im.width, sh / im.height)
        fit = im.resize((round(im.width * k), round(im.height * k)))
        scr = Image.new("RGB", (sw + 28, sh + 28), (22, 22, 26))                      # the display's black border
        scr.paste(Image.new("RGB", (sw, sh), (0, 0, 0)), (14, 14))
        scr.paste(fit, (14 + (sw - fit.width) // 2, 14 + (sh - fit.height) // 2))
        fills[f"{name}, {what}"] = round(fit.width * fit.height / (sw * sh), 2)
        pad = Image.new("RGB", (max(scr.width, 330), scr.height), "white")             # room for the title
        pad.paste(scr, ((pad.width - scr.width) // 2, 0))
        tiles.append(tile(pad, f"{name.capitalize()}, {what}",
                          [f"fills {fit.width * fit.height / (sw * sh):.0%} of the screen"], w=pad.width))
    fig = Image.new("RGB", (sum(t.width for t in tiles) + 10 * len(tiles) + 10, max(t.height for t in tiles) + 20),
                    "white")
    x = 10
    for t in tiles:
        fig.paste(t, (x, 10))
        x += t.width + 10
    fig.save(HERE / "renders" / "top_screen_orientation.png", optimize=True)
    info = dict(crop_px=list(box), crop_aspect=round(crop.width / crop.height, 2), fills=fills)
    print("top_screen_orientation.png", info)
    return info


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["--setup"]:
        one_setup(args[1], Path(args[2]))
        sys.exit(0)
    tmp = Path(os.environ.get("TMPDIR", "/tmp")) / "front_views"
    tmp.mkdir(parents=True, exist_ok=True)
    if not args or "front" in args:
        for setup, _ in SETUPS:
            subprocess.run([sys.executable, __file__, "--setup", setup, str(tmp)], check=True, cwd=HERE)
        front_figure(tmp)
    if not args or "top" in args:
        top_figure()
