"""Chapter 3's four CAD stills: the #409 bench fixings that v4's renders predate.

    xvfb-run -a python render_stills.py            # writes assets/b10-knee-braces.png, b2-b3-feet.png, ...
    xvfb-run -a python render_stills.py b4-chocks.png   # one still

The geometry is ft_model.py's own S1 state (cad/ft_model.py at this commit, no vendor CAD), tessellated once and
cached in /tmp/es/ch3/work/mesh-S1.pkl. Each still follows the visibility rules of autonomous-cnt-growth issue 41:
the parts this step fits are drawn in full color (orange, their screws and nuts yellow), the parts they mate to in
their own color, what is already fitted muted gray, and anything in the line of sight ghosted at low opacity, with a
small legend. Labels are drawn after the render at 28 px or more on a 1300 x 880 picture.
"""
from __future__ import annotations

import os
import pickle
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
ES = HERE.parent
sys.path.insert(0, os.environ.get("ES_DIR", str(ES)))     # es.py: the every-step folder (ES_DIR to point elsewhere)
from es import heavy_slot, FONT, FONTB, BG, FG, DIM  # noqa: E402

CACHE = Path("/tmp/es/ch3/work/mesh-S1.pkl")
OUT = HERE / "assets"
W, H, SS = 1300, 880, 2                       # picture size, supersampling

ACTIVE, FIX, MUTE, GHOST = "#f0883e", "#ffd33d", "#59616b", "#8b949e"


def load_parts():
    if CACHE.exists():
        return pickle.load(open(CACHE, "rb"))
    FT = ROOT / "desktop-lpbf/fast-track"
    for d in (FT / "cad", FT, FT.parent / "cad"):
        sys.path.insert(0, str(d))
    import ft_model as M
    out = []
    for p in M.build("S1"):
        try:
            vs, ts = p.shape.tessellate(0.4, 0.5)
        except Exception:  # noqa: BLE001
            continue
        if not ts:
            continue
        out.append(dict(name=p.name, pid=p.pid, sub=p.sub, group=p.group, color=p.color,
                        V=np.array([(v.x, v.y, v.z) for v in vs], np.float32),
                        F=np.array(ts, np.int32).reshape(-1, 3)))
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    pickle.dump(out, open(CACHE, "wb"))
    return out


def has(*keys):
    return lambda m: any(m["name"].startswith(k) for k in keys)


def pid(*ps):
    return lambda m: m["pid"] in ps


BENCH_TOP = has("Bench top")
FRAME_BASE = has("T-slot base and support rails", "Gantry uprights")

# role, selector, opacity (None: the role's default). First match wins.
STILLS = {
    "b10-knee-braces.png": dict(
        title="B10: eight base-frame knee braces",
        sub="two at each support post, 2 × M8 × 16 SHCS each into T-nuts",
        roles=[("active", has("Base-frame knee braces:")),
               ("fix", has("Base-frame knee brace screws", "Base-frame knee brace T-nuts")),
               ("mate", FRAME_BASE),
               ("mute", BENCH_TOP),
               ("mute", pid("E4", "B2", "B3")),
               ("ghost", lambda m: True)],
        focal=(-28, 45, -170), eye=(-700, -1150, 520), angle=30,
        calls=[("knee brace (8)", has("Base-frame knee braces:"), (230, 230)),
               ("M8 × 16 + T-nut (16)", has("Base-frame knee brace screws"), (1010, 650)),
               ("base rail", has("T-slot base and support rails"), (720, 200))]),
    "b2-b3-feet.png": dict(
        title="B2 and B3: the frame bolted through the bench",
        sub="bench top drawn see-through, so the bolts and nuts under it show",
        roles=[("active", has("Front-post foot plates", "Front-post brackets on the foot plates")),
               ("fix", pid("B2", "B3")),
               ("mate", FRAME_BASE),
               ("ghost2", BENCH_TOP),
               ("mute", pid("E4", "B10")),
               ("ghost", lambda m: True)],
        focal=(-30, -20, -280), eye=(520, -1250, 330), angle=30,
        calls=[("foot plate, 5/8 in. (2)", has("Front-post foot plates"), (230, 300)),
               ("M8 × 80 through-bolts (8)", has("Foot-plate through-bolts"), (300, 700)),
               ("M6 hold-downs up into the rails (6)", has("Base-frame hold-down:"), (900, 680))]),
    "b4-chocks.png": dict(
        title="B4: chocks around the laser",
        sub="6061 angle, 2 mm off the chassis; laser drawn see-through",
        roles=[("active", has("Laser chocks")),
               ("fix", has("Laser chock screws")),
               ("ghost3", has("IPG YLR-400")),
               ("mute", BENCH_TOP),
               ("ghost", lambda m: True)],
        focal=(-600, 175, -240), eye=(-1150, -900, 650), angle=30,
        calls=[("chock (6)", has("Laser chocks"), (250, 250)),
               ("screws into bench inserts (12)", has("Laser chock screws"), (850, 700)),
               ("laser chassis, see-through", has("IPG YLR-400"), (900, 180))]),
    "b9-cabinet-stand.png": dict(
        title="B9: the cabinet stand's base plates",
        sub="cabinet and bench top drawn see-through; 12 × M8 × 80 through the bench",
        roles=[("active", has("Cabinet stand base plates", "Cabinet stand brackets on the base plates")),
               ("fix", pid("B9")),
               ("mate", has("Cabinet stand: two 30 mm T-slot uprights", "Cabinet table (#408): two 30 mm")),
               ("ghost2", BENCH_TOP),
               ("mute", pid("C6b")),
               ("ghost", lambda m: True)],
        focal=(520, 90, -230), eye=(1250, -950, 450), angle=30,
        calls=[("base plate, 1/2 in. (4)", has("Cabinet stand base plates"), (230, 300)),
               ("M8 × 80 through-bolts (12)", has("Cabinet stand base plate through-bolts"), (330, 700)),
               ("stand upright", has("Cabinet stand: two 30 mm T-slot uprights"), (1000, 200))]),
}

STYLE = {"active": (ACTIVE, 1.0), "fix": (FIX, 1.0), "mate": (None, 1.0), "mute": (MUTE, 1.0),
         "ghost": (GHOST, 0.12), "ghost2": ("#c8b28a", 0.28), "ghost3": ("#e6e8ea", 0.22)}
OUTLINE = {"ghost2", "ghost3"}                 # occluders that also get their outline drawn


def poly(m):
    import pyvista as pv
    F = np.hstack([np.full((len(m["F"]), 1), 3, np.int32), m["F"]]).ravel()
    return pv.PolyData(m["V"].astype(np.float64), F)


BARY = np.array([(0.5, 0), (0, 0.5), (0.5, 0.5), (1 / 3, 1 / 3), (0.25, 0), (0.75, 0), (0, 0.25), (0, 0.75),
                 (0.25, 0.75), (0.75, 0.25)])


def sample(m):
    """Points spread over a part's triangles (a long extrusion has vertices only at its ends)."""
    V = m["V"].astype(float)
    a, b, c = V[m["F"][:, 0]], V[m["F"][:, 1]], V[m["F"][:, 2]]
    pts = [V] + [a + (b - a) * t + (c - a) * u for t, u in BARY]
    return np.vstack(pts)


def project(pl, p):
    r = pl.renderer
    r.SetWorldPoint(float(p[0]), float(p[1]), float(p[2]), 1.0)
    r.WorldToDisplay()
    x, y, _ = r.GetDisplayPoint()
    return x / SS, (pl.window_size[1] - y) / SS


def render(name, cfg, parts):
    import pyvista as pv
    from PIL import Image, ImageDraw, ImageFont
    pl = pv.Plotter(off_screen=True, window_size=(W * SS, H * SS))
    pl.set_background(BG)
    # no depth peeling: under Xvfb's Mesa it drops translucent actors altogether (checked 2026-12-16)
    groups: dict = {}
    for m in parts:
        for role, sel in cfg["roles"]:
            if sel(m):
                groups.setdefault(role, []).append(m)
                break
    for role in ("ghost", "ghost2", "ghost3", "mute", "mate", "fix", "active"):
        col, op = STYLE[role]
        for m in groups.get(role, []):
            c = col or m["color"]
            mesh = poly(m)
            pl.add_mesh(mesh, color=c, opacity=op, smooth_shading=False, specular=0.25 if op == 1 else 0.0,
                        show_edges=False, lighting=True)
            if role in OUTLINE:
                pl.add_mesh(mesh.extract_feature_edges(40, boundary_edges=True, non_manifold_edges=False,
                                                       manifold_edges=False), color=c, opacity=0.8, line_width=3)
    f = np.array(cfg["focal"], float)
    pl.camera.focal_point = tuple(f)
    pl.camera.position = tuple(f + np.array(cfg["eye"], float))
    pl.camera.up = (0, 0, 1)
    pl.camera.view_angle = cfg["angle"]
    pl.render()
    img = Image.fromarray(pl.screenshot(return_img=True)).resize((W, H), Image.LANCZOS)
    cam = pl.renderer.GetActiveCamera()
    Mx = cam.GetCompositeProjectionTransformMatrix(W / H, -1, 1)
    Mn = np.array([[Mx.GetElement(i, j) for j in range(4)] for i in range(4)])
    pts = []
    for text, sel, (lx, ly) in cfg["calls"]:
        V = np.vstack([sample(m) for m in parts if sel(m)])
        P = np.c_[V, np.ones(len(V))] @ Mn.T
        ndc = P[:, :3] / P[:, 3:4]
        xy = np.c_[(ndc[:, 0] + 1) / 2 * W, (1 - (ndc[:, 1] + 1) / 2) * H]
        d2 = ((xy - (lx, ly)) ** 2).sum(1)
        d2[(xy[:, 0] < 10) | (xy[:, 0] > W - 10) | (xy[:, 1] < 120) | (xy[:, 1] > H - 112)] = np.inf  # on screen
        k = int(np.argmin(d2))
        pts.append((text, tuple(xy[k]), (lx, ly)))
    pl.close()

    band = Image.new("RGBA", img.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    bd.rectangle([0, 0, W, 112], fill=(13, 17, 23, 205))
    bd.rectangle([0, H - 104, W, H], fill=(13, 17, 23, 205))
    img = Image.alpha_composite(img.convert("RGBA"), band).convert("RGB")
    d = ImageDraw.Draw(img)
    ft = ImageFont.truetype(FONTB, 34)
    fs = ImageFont.truetype(FONT, 28)
    fl = ImageFont.truetype(FONT, 28)
    d.text((28, 22), cfg["title"], font=ft, fill=FG)
    d.text((28, 66), cfg["sub"], font=fs, fill=DIM)
    for text, (x, y), (lx, ly) in pts:
        tw = d.textlength(text, font=fl)
        bx = lx - tw / 2 - 12
        bx = min(max(bx, 12), W - tw - 36)
        d.line([(x, y), (bx + tw / 2 + 12, ly)], fill=FG, width=3)
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=FG)
        d.rounded_rectangle([bx, ly - 22, bx + tw + 24, ly + 22], radius=8, fill="#161b22", outline=FG, width=2)
        d.text((bx + 12, ly - 17), text, font=fl, fill=FG)
    # legend
    leg = [(ACTIVE, "fitted now"), (FIX, "its screws, nuts"), (MUTE, "fitted before"), (GHOST, "see-through")]
    x0, y0 = 28, H - 92
    x = x0
    for col, lab in leg:
        d.rectangle([x, y0 + 8, x + 30, y0 + 38], fill=col if col != GHOST else None, outline=col, width=3)
        d.text((x + 40, y0 + 4), lab, font=fs, fill=FG)
        x += 40 + d.textlength(lab, font=fs) + 34
    d.text((x0, y0 + 50), "ft_model.py S1, after #409 (model)", font=ImageFont.truetype(FONT, 24), fill=DIM)
    OUT.mkdir(exist_ok=True)
    img.save(OUT / name, optimize=True)
    return OUT / name


def main():
    import pyvista as pv
    if not os.environ.get("DISPLAY"):
        pv.start_xvfb()
    only = sys.argv[1:]
    with heavy_slot("ch3 stills"):
        t = time.time()
        parts = load_parts()
        for name, cfg in STILLS.items():
            if only and name not in only:
                continue
            print("wrote", render(name, cfg, parts).relative_to(ROOT), round(time.time() - t, 1), "s", flush=True)


if __name__ == "__main__":
    main()
