"""Stills of the merged fast-track model for the decision video's slides (PR 294).

The slides need one clear picture of each configuration, on a white background, at most 1760 x 820 (the area under a
slide's title band). The renders under `img/cad-*.png` were drawn before the reconstruction of 2026-12-10/11 merged,
so these are drawn from the meshes the progression video cached from the merged model
(`/tmp/ft-video3/cache/v2-<state>-<model hash>.pkl`, written by `video/v3/story3.py`'s `meshes(key)`): the same parts,
colors and opacities, with nothing drawn on top. Model frame: origin at the substrate's top center, +X the recoat
direction, +Y back, +Z up.

    xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/venv/bin/python render_stills.py            # every view
    xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/venv/bin/python render_stills.py ft1t3-bed  # one view
    ... --preview      # half size, no supersampling, into /tmp/dv/evidence/prev-<name>.png

Each view's camera is fitted to what the view draws (`fit`), or borrowed from another view (`cam_of`) so that pictures
meant to be compared share one camera. What each view hides is listed in VIEWS and repeated in manifest.csv.
"""
from __future__ import annotations

import glob
import os
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VID = HERE.parents[1]                      # desktop-lpbf/fast-track/video
sys.path.insert(0, str(VID))
CACHE = Path(os.environ.get("FT_VIDEO", "/tmp/ft-video3")) / "cache"
W, H = 1760, 820
MAT = dict(smooth_shading=True, specular=0.3, specular_power=18, ambient=0.25, diffuse=0.85)


def load(key):
    """{name: dict(V, F, color, opacity, pid, sub, group)}: the newest cached build of a variant, keep-outs dropped."""
    files = sorted(glob.glob(str(CACHE / f"v2-{key}-*.pkl")), key=os.path.getmtime)
    if not files:
        raise SystemExit(f"no cached meshes for {key} under {CACHE}: run video/v3/story3.py's meshes('{key}') first")
    m = pickle.loads(Path(files[-1]).read_bytes())
    return {k: v for k, v in m.items() if not k.startswith("Keep-out") and v.get("sub") != "keepout"}, Path(files[-1]).name


def _rgb(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def _pd(V, F):
    import pyvista as pv
    F = np.asarray(F, np.int64).reshape(-1, 3)
    return pv.PolyData(np.asarray(V, float), np.c_[np.full(len(F), 3), F].ravel())


def _match(name, v, keys):
    for k in keys:
        if v["sub"] == k or v.get("group") == k or name.startswith(k):
            return k
    return None


def geometry(key, ghost=None, solid=None, hide=None, cut=None, lift=None, mute=None, box=None, keep=None,
             fit_skip=None):
    """What a view draws. ghost / solid = {sub or name prefix: opacity} (lower it / set it). hide = (sub or name
    prefix, ...). box = (lo, hi): only parts lying wholly inside it are drawn. keep = names that hide and box leave
    alone. cut = (normal, origin, (subs or name prefixes ...)): the side the normal points into is removed, and the cut
    parts are drawn opaque and capped. lift = {key: (dx, dy, dz)}. mute = subs drawn 60 % toward light gray.
    Returns (opaque {color: [(V, F)]}, clear [(polydata, color, opacity, was_cut)], points to fit a camera to, file)."""
    import visibility as VZ
    parts, src = load(key)
    ghost, solid, hide, lift = ghost or {}, solid or {}, tuple(hide or ()), lift or {}
    mute, keep, fit_skip = tuple(mute or ()), tuple(keep or ()), tuple(fit_skip or ())
    opaque, clear, pts = {}, [], []
    for name, v in parts.items():
        kept = _match(name, v, keep)
        if _match(name, v, hide) and not kept:
            continue
        V, F = np.asarray(v["V"], float), np.asarray(v["F"], np.int64).reshape(-1, 3)
        if not len(F):
            continue
        if box is not None and not kept:
            if (V.min(0) < np.asarray(box[0], float)).any() or (V.max(0) > np.asarray(box[1], float)).any():
                continue
        k = _match(name, v, lift)
        if k:
            V = V + np.asarray(lift[k], float)
        op = float(v["opacity"])
        g = _match(name, v, ghost)
        if g:
            op = min(op, ghost[g])
        s = _match(name, v, solid)
        if s:
            op = solid[s]
        col = _rgb(v["color"])
        if _match(name, v, mute):
            col = tuple(0.4 * c + 0.6 * 0.86 for c in col)
        capped = None
        if cut is not None and _match(name, v, cut[2]):
            n, o = np.asarray(cut[0], float), np.asarray(cut[1], float)
            side = (V - o) @ n
            if side.min() >= 0:                 # wholly on the removed side
                continue
            if side.max() > 0:                  # crosses the plane: cut it, capped where the mesh is closed
                capped = VZ.section([_pd(V, F)], cut[0], cut[1], cap=True)[0]
                if capped.n_cells == 0:
                    continue
                capped = capped.triangulate()
        if capped is not None:
            clear.append((capped, col, 1.0 if op >= 0.3 else op, True))
            P = np.asarray(capped.points)
        elif op >= 0.999:
            opaque.setdefault(col, []).append((V, F))
            P = V
        else:
            clear.append((_pd(V, F), col, op, False))
            P = V
        if not _match(name, v, fit_skip):
            pts.append(P)
    return opaque, clear, np.vstack(pts), src


def fit(P, direction, angle, size, margin=1.04):
    """The camera along `direction` (subject -> camera) with vertical view angle `angle` that just holds the points P
    in a picture of `size`, centered: (position, focal point, angle)."""
    d = np.asarray(direction, float)
    d = d / np.linalg.norm(d)
    r = np.cross(-d, (0.0, 0.0, 1.0))
    r = r / np.linalg.norm(r)
    u = np.cross(r, -d)
    c0 = 0.5 * (P.min(0) + P.max(0))
    a, b, w = (P - c0) @ r, (P - c0) @ u, (P - c0) @ d
    tv = np.tan(np.radians(angle) / 2.0)
    th = tv * size[0] / size[1]
    dist = margin * max(0.5 * ((w + a / th).max() + (w - a / th).max()), 0.5 * ((w + b / tv).max() + (w - b / tv).max()))

    def center(q):                              # the shift that puts the picture's extremes at equal and opposite angles
        lo, hi = q.min() - 1.0, q.max() + 1.0
        for _ in range(60):
            m = 0.5 * (lo + hi)
            t = (q - m) / (dist - w)
            if t.max() + t.min() > 0:
                lo = m
            else:
                hi = m
        return 0.5 * (lo + hi)

    c = c0 + center(a) * r + center(b) * u
    return (tuple(c + dist * d), tuple(c), angle)


def draw(geo, cam, out, size=(W, H), ss=2):
    import pyvista as pv
    from PIL import Image
    opaque, clear, _, src = geo
    pl = pv.Plotter(off_screen=True, window_size=(size[0] * ss, size[1] * ss), lighting="three lights")
    pl.set_background("white")
    for col, lst in opaque.items():
        off, Vs, Fs = 0, [], []
        for V, F in lst:
            Vs.append(V)
            Fs.append(F + off)
            off += len(V)
        pl.add_mesh(_pd(np.vstack(Vs), np.vstack(Fs)), color=col, **MAT)
    for pd, col, op, was_cut in clear:
        if was_cut:
            pl.add_mesh(pd, color=col, opacity=op, split_sharp_edges=True, feature_angle=35.0, **MAT)
        else:
            pl.add_mesh(pd, color=col, opacity=op, **MAT)
    # No depth peeling: on this runner (Mesa under Xvfb, VTK 9.6) it was reported as used and drew none of the
    # translucent parts (checked on FT-1V's cube plates, 2026-12-11). Plain alpha blending draws them; the translucent
    # shells are few and pale, so the unsorted blending does not show.
    pos, focal, angle = cam
    pl.camera.position, pl.camera.focal_point, pl.camera.up = pos, focal, (0.0, 0.0, 1.0)
    pl.camera.view_angle = angle
    pl.camera.clipping_range = (20.0, 14000.0)
    pl.render()
    img = pl.screenshot(return_img=True)
    pl.close()
    im = Image.fromarray(img[:, :, :3])
    if ss != 1:
        im = im.resize(size, Image.LANCZOS)
    im.save(out)
    return src


FRONT = (-0.28, -0.86, 0.42)                 # the operator's side of the bench, a little left of square and above
FRONT_LEFT = (-0.56, -0.72, 0.41)            # the progression video's side of the bench
# Off the bench, on the floor at its left end: the argon cylinder stand (FT-0 on) and FT-1V's pump. Left out of the
# whole-machine pictures so that the bench fills them; FT-1V's bellows hose runs off the picture toward the pump.
OFF_BENCH = ("Argon supply", "FT-1V rotary-vane pump", "FT-1V pump intake adapter", "FT-1V bellows on the pump",
             "FT-1V bellows hose ends")
WHOLE = dict(size=(1280, 820), hide=OFF_BENCH, cam_of="ft1-d40")
BED_BOX = ((-240.0, -135.0, -250.0), (200.0, 262.0, 200.0))     # the enclosure's volume and the piston stage under it
BED_HIDE = ("enclosure", "frame", "electrical", "safety", "monitoring", "bench", "optics")
BED = dict(size=(1100, 820), hide=BED_HIDE, box=BED_BOX, fit_skip=("drive", "gas"), cam_of="ft1t3-bed")
ALL_SUBS = ("enclosure", "cassette", "optics", "drive", "recoater", "frame", "gas", "monitoring", "safety",
            "electrical", "bench")
CORE_BOX = ((-420.0, -260.0, -330.0), (420.0, 330.0, 620.0))    # the gantry, the box and the stage: no laser or cabinet
SEC_HIDE = ("electrical", "safety", "monitoring", "Cabinet stand", "Process fiber", "Fiber supports", "PC with")
SIDE = dict(size=(760, 820), hide=SEC_HIDE, box=CORE_BOX, keep=("Bench top",), fit_skip=("Bench top",),
            cut=((-1.0, 0.0, 0.0), (0.0, 0.0, 0.0), ALL_SUBS), fit=((-1.0, -0.05, 0.10), 20, 1.05))
FRONT_CUT = dict(size=(900, 820), hide=SEC_HIDE, box=CORE_BOX, keep=("Bench top",), fit_skip=("Bench top",),
                 cut=((0.0, -1.0, 0.0), (0.0, 0.0, 0.0), ALL_SUBS), fit=((0.05, -1.0, 0.10), 20, 1.05))
VIEWS = {
    # the whole machine on its bench: one camera (fitted to FT-1) for all six states
    "s1": dict(key="S1", **WHOLE),
    "s2": dict(key="S2", **WHOLE),
    "ft0": dict(key="FT-0", **WHOLE),
    "ft1-d40": dict(key="FT-1", size=(1280, 820), hide=OFF_BENCH, fit=(FRONT, 24, 1.03)),
    "ft1t3": dict(key="FT-1T3", **WHOLE),
    "ft1v": dict(key="FT-1V", **WHOLE),
    # the bed alone: deck, well or T3 block, recoater, hopper, gas nozzle and collector, stage; box and frame hidden
    "ft1-d40-bed": dict(key="FT-1", **BED),
    "ft1t3-bed": dict(key="FT-1T3", size=(1100, 820), hide=BED_HIDE, box=BED_BOX, fit_skip=("drive", "gas"),
                      fit=((-0.48, -0.62, 0.62), 24, 1.10)),
    # FT-1V's vacuum cube with what bolts to it; the gantry, cabinet, laser and beam tube hidden, and the cube's
    # aluminum plates drawn opaque (the model draws them 45 % clear to show the bed inside)
    "ft1v-cube": dict(key="FT-1V", size=(1100, 820), fit=((-0.50, -0.74, 0.45), 24, 1.05),
                      hide=("electrical", "safety", "bench", "frame", "monitoring", "optics", "Beam-tube",
                            "Beam tube") + OFF_BENCH,
                      box=((-520.0, -420.0, -300.0), (420.0, 460.0, 560.0)), keep=("Bench top", "T-slot base"),
                      fit_skip=("Bench top",), solid={"Cube": 1.0, "Ideal Vacuum": 1.0}),
    # cut through the bed's center: on x = 0 seen along the recoat axis, and on y = 0 seen from the front
    "ft1-d40-section-side": dict(key="FT-1", **SIDE),
    "ft1t3-section-side": dict(key="FT-1T3", **SIDE),
    "ft1-d40-section-front": dict(key="FT-1", **FRONT_CUT),
    "ft1t3-section-front": dict(key="FT-1T3", **FRONT_CUT),
    # the frame that carries the scan head (S1, before the box): laser, fiber, cabinet, PC and cables hidden
    "gantry": dict(key="S1", size=(900, 820), fit=(FRONT_LEFT, 24, 1.05), box=CORE_BOX, keep=("Bench top",),
                   fit_skip=("Bench top",),
                   hide=("electrical", "safety", "monitoring", "gas", "enclosure", "IPG", "Process fiber",
                         "Fiber supports", "Cabinet stand", "PC with")),
}
_CAMS = {}


def camera(name):
    """The camera of a view: fitted to what it draws, or the camera of the view it names in `cam_of`."""
    if name not in _CAMS:
        v = dict(VIEWS[name])
        if "cam_of" in v:
            _CAMS[name] = camera(v["cam_of"])
        else:
            direction, angle, margin = v["fit"]
            geo = geometry(v["key"], **{k: v[k] for k in v if k not in ("key", "size", "fit", "cam_of")})
            _CAMS[name] = fit(geo[2], direction, angle, v.get("size", (W, H)), margin)
    return _CAMS[name]


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    preview = "--preview" in sys.argv
    for name in (args or list(VIEWS)):
        v = dict(VIEWS[name])
        size = v.get("size", (W, H))
        cam = camera(name)
        geo = geometry(v["key"], **{k: v[k] for k in v if k not in ("key", "size", "fit", "cam_of")})
        if preview:
            out = Path("/tmp/dv/evidence") / f"prev-{name}.png"
            src = draw(geo, cam, out, size=(size[0] // 2, size[1] // 2), ss=1)
        else:
            out = HERE / f"machine-{name}.png"
            src = draw(geo, cam, out, size=size)
        print(name, "->", out, "from", src, "| camera", [round(x) for x in cam[0]], [round(x) for x in cam[1]],
              cam[2], flush=True)
