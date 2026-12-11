"""McMaster 4396K21 (FT-1V's rotary-vane pump) fitted to McMaster's product image (#363, child 4).

McMaster offers no CAD or drawing for the pump, only its overall size (14-1/2 x 5-5/8 x 12 in.) and one product image.
gv_parts.PUMP_FIT holds the sizes that fit that image with the camera below: its silhouette (the image's plain
background flood-filled from the border) and eight keypoints read off it by hand (KP). The listing's length and height
are held; the feet span the width.

    python gv_pump_fit.py IMAGE              # score PUMP_FIT and the drawn pump against the image -> out/pump_fit.json
    python gv_pump_fit.py IMAGE profiles     # and each value's +- (about 5 min)
    python gv_pump_fit.py IMAGE refit        # rounds of stages A and B from PUMP_FIT; prints, writes nothing

IMAGE: McMaster's product image, 726 x 688 px (row mcm_4396K21 of ../../../../cad/oem/photo-manifest.csv has its URL
and the file's sha256). McMaster serves it only to a browser: it was opened in Chrome through a lab Pi (CLAUDE.md's
Onshape section has the tunnel) at 1:1 and cropped out of a screenshot, so the PNG's bytes differ from the manifest's
file. It is McMaster's image: keep it and anything drawn on it in /tmp, never commit them.

Method. Stage A fits the camera and the small features to the keypoints (least squares, with a soft prior on each
feature toward its start, 1 sigma = 1/16 of its range); stage B fits the camera and the big masses to
1 - IoU + 0.25 (keypoint RMS / 50 px)^2 (Powell, bounded). The silhouette is rasterized from the primitives' triangles
(no depth test: a silhouette needs none). PUMP_FIT came out of rounds of the two stages started from P0 by hand, first
with the grip free to turn in plan (it settled 24 deg off the pump's axis, beyond the listed width, at IoU 0.896: the
motor then fit at R 61.7 on an axis 110 up), then with the grip held along the axis (IoU 0.910, the motor R 53.0 at
82.5); `refit` re-runs the rounds from PUMP_FIT, so it refines that result rather than retracing it. Each +- (`profiles`)
is how far one value moves before the cost rises by 0.004, the rest held. The focal length can't be told from the
distance in one view of a part this size: the fit ran to the long-lens end of the bounds (f / d = 2.05 px per mm at
the target), so only that ratio means anything.

Not in the view: the far (-y) face, the depth of the motor's ring and end bell, and which of the intake's three flare
branches is 3/8 in. (gv_parts takes the +x one and draws the other two capped).
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
import gv_parts as GP_  # noqa: E402

OUT = HERE / "out"
L, W, H = 368.3, 142.9, 304.8
R_TUBE, R_GRIP = 9.5, 16.0
SIZE = (726, 688)

# image keypoints (px), read off 2x zooms with a 10 px grid; +-3 px unless noted
KP = {
    "grip_left_end": (240.0, 20.0),      # the foam grip's far end, its axis (+-5)
    "grip_right_end": (450.0, 82.0),     # the foam grip's near end, at the bend (+-4)
    "post_base": (506.0, 262.0),         # the handle post's axis where it meets the block top (+-4)
    "intake_top": (384.0, 135.0),        # top of the intake's vertical cap, its axis
    "oil_cap_top": (568.0, 270.0),       # top of the knurled oil-fill cap, its axis
    "sight_glass": (700.0, 392.0),       # the sight glass's center on the block's end face (+-5)
    "motor_foot_hole": (172.0, 565.0),   # the motor foot's front mounting hole (+-4)
    "block_foot_pad": (455.0, 676.0),    # the block's front foot pad, its bottom center (+-6)
}
P0 = dict(Lb=150.0, Wb=125.0, zb0=28.0, zb1=212.0, Rm=62.0, zm=110.0, ring=22.0, bell=22.0, sbx0=30.0, sbx1=165.0,
          sbw=72.0, sbh=42.0, xh=-120.0, yh=-20.0, rb=34.0, phi=-12.0, Lg=165.0, xi=-62.0, yi=22.0, zi=62.0,
          xo=-160.0, yo=12.0, ys=5.0, zs=150.0, xf1=70.0, xf2=-95.0, rv=18.0, rt=20.0, rbt=10.0)
PB = dict(Lb=(110, 210), Wb=(100, 142.9), zb0=(10, 70), zb1=(170, 245), Rm=(48, 71.4), zm=(80, 150), ring=(8, 45),
          bell=(8, 45), sbx0=(5, 80), sbx1=(100, 220), sbw=(40, 110), sbh=(20, 70), xh=(-184, -30), yh=(-60, 60),
          rb=(15, 60), phi=(-50, 50), Lg=(100, 240), xi=(-184, 0), yi=(-60, 60), zi=(30, 110), xo=(-184, -20),
          yo=(-60, 60), ys=(-60, 60), zs=(60, 230), xf1=(-20, 160), xf2=(-180, -20), rv=(2, 50), rt=(1, 50),
          rbt=(1, 40))
CB = dict(az=(95.0, 175.0), el=(3.0, 50.0), roll=(-15.0, 15.0), d=(500.0, 8000.0), f=(500.0, 20000.0),
          cx=(-200.0, 200.0), cy=(-200.0, 200.0))
# the camera that goes with PUMP_FIT: the eye's azimuth and elevation about TARGET (deg), roll (deg), distance (mm),
# focal length (px) and the principal point's offset from the image center (px)
CAMERA = dict(az=121.22, el=26.24, roll=-0.88, d=7974.61, f=16316.41, cx=-2.01, cy=-25.25)
TARGET = np.array([0.0, 0.0, 150.0])
SMALL = ["xh", "yh", "rb", "Lg", "xi", "yi", "zi", "zb1", "xo", "yo", "ys", "zs", "xf1", "xf2"]
BIG = ["Lb", "Wb", "zb0", "zb1", "Rm", "zm", "ring", "bell", "sbx0", "sbx1", "sbw", "sbh", "xf1", "xf2", "rv", "rt",
       "rbt"]


# ---------------------------------------------------------------------------------------------------------------------
# the fit's pump, in primitives (gv_parts.mcm_4396K21 draws the same sizes in detail)
# ---------------------------------------------------------------------------------------------------------------------
def primitives(p):
    xe, xj = -L / 2, -L / 2 + p["Lb"]
    xm0, xm1 = xj + p["ring"], L / 2 - p["bell"]
    zt = p["zm"] + p["Rm"]
    out = [("rbox", (xe, xj, -p["Wb"] / 2, p["Wb"] / 2, p["zb0"], p["zb1"], p["rv"], p["rt"], p["rbt"])),
           ("cyl", (p["Rm"] + 6.0, (xj, 0, p["zm"]), (1, 0, 0), p["ring"])),
           ("cyl", (p["Rm"], (xm0, 0, p["zm"]), (1, 0, 0), xm1 - xm0)),
           ("cyl", (p["Rm"] + 2.0, (xm1, 0, p["zm"]), (1, 0, 0), p["bell"])),
           ("box", (xj + p["sbx0"], xj + p["sbx1"], -p["sbw"] / 2, p["sbw"] / 2, zt - 12.0, zt + p["sbh"]))]
    out += [("box", (xf - 18.0, xf + 18.0, -W / 2, W / 2, 0.0, 22.0)) for xf in (p["xf1"], p["xf2"])]
    out += [("box", (p["xf2"], p["xf1"], -16.0, 16.0, 0.0, 22.0)),
            ("box", (p["xf1"] - 25.0, p["xf1"] + 25.0, -40.0, 40.0, 0.0, p["zm"] - p["Rm"] + 8.0))]
    zp1 = H - R_GRIP - p["rb"]
    u = _u(p)
    c = np.array([p["xh"], p["yh"], zp1]) + u * p["rb"]
    g0 = c + np.array([0, 0, p["rb"]])
    zb = p["zb1"]
    zc = zb + p["zi"] - 34.0
    out += [("cyl", (R_TUBE, (p["xh"], p["yh"], zb - 2.0), (0, 0, 1), zp1 - zb + 2.0)),
            ("arc", (p["rb"], R_TUBE, tuple(c), tuple(-u), (0, 0, 1), 0.0, 90.0)),
            ("cyl", (R_GRIP, tuple(g0 + u * 4.0), tuple(u), p["Lg"])),
            ("cyl", (13.0, (p["xi"], p["yi"], zb - 2.0), (0, 0, 1), 14.0)),
            ("cyl", (8.0, (p["xi"], p["yi"], zb), (0, 0, 1), p["zi"] - 22.0)),
            ("cyl", (7.0, (p["xi"] - 26.0, p["yi"], zc), (1, 0, 0), 52.0)),
            ("cyl", (10.0, (p["xi"] - 26.0, p["yi"], zc), (-1, 0, 0), 16.0)),
            ("cyl", (10.0, (p["xi"] + 26.0, p["yi"], zc), (1, 0, 0), 16.0)),
            ("cyl", (11.0, (p["xi"], p["yi"], zb + p["zi"] - 24.0), (0, 0, 1), 24.0)),
            ("cyl", (14.0, (p["xo"], p["yo"], zb - 2.0), (0, 0, 1), 16.0)),
            ("cyl", (20.0, (xe + 2.0, p["ys"], p["zs"]), (-1, 0, 0), 5.0))]
    return out


def _u(p):
    ph = math.radians(p.get("phi", 0.0))
    return np.array([math.cos(ph), math.sin(ph), 0.0])


def keypoints3d(p):
    u = _u(p)
    g0 = np.array([p["xh"], p["yh"], H - R_GRIP - p["rb"]]) + u * p["rb"] + np.array([0, 0, p["rb"]]) + u * 4.0
    return {"grip_left_end": g0 + u * p["Lg"], "grip_right_end": g0,
            "post_base": np.array([p["xh"], p["yh"], p["zb1"]]),
            "intake_top": np.array([p["xi"], p["yi"], p["zb1"] + p["zi"]]),
            "oil_cap_top": np.array([p["xo"], p["yo"], p["zb1"] + 14.0]),
            "sight_glass": np.array([-L / 2 - 3.0, p["ys"], p["zs"]]),
            "motor_foot_hole": np.array([p["xf1"], W / 2 - 14.0, 22.0]),
            "block_foot_pad": np.array([p["xf2"], W / 2 - 14.0, 0.0])}


_RB = {}


def _tris(kind, a, res=28):
    """A primitive's triangles, (n, 3, 3)."""
    if kind == "rbox":
        key = tuple(round(v, 1) for v in a)
        if key not in _RB:
            import cadquery as cq
            x0, x1, y0, y1, z0, z1, rv, rt, rbt = key
            rv = min(rv, (y1 - y0) / 2 - 0.5, (x1 - x0) / 2 - 0.5)
            b = cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0).translate(
                ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)).edges("|Z").fillet(rv)
            if rt > 0.5:
                b = b.faces(">Z").edges().fillet(min(rt, rv - 0.2, (z1 - z0) / 2 - 1))
            if rbt > 0.5:
                b = b.faces("<Z").edges().fillet(min(rbt, rv - 0.2, (z1 - z0) / 2 - 1))
            vs, ts = b.val().tessellate(0.5, 0.3)
            if len(_RB) > 200:
                _RB.clear()
            _RB[key] = np.array([(v.x, v.y, v.z) for v in vs])[np.array(ts)]
        return _RB[key]
    if kind == "box":
        x0, x1, y0, y1, z0, z1 = a
        c = np.array([[x, y, z] for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)])
        f = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6),
             (0, 6, 4), (1, 5, 7), (1, 7, 3)]
        return c[np.array(f)]
    if kind == "cyl":
        r, p0, d, h = a
        d = np.array(d, float) / np.linalg.norm(d)
        e1 = np.cross(d, [1, 0, 0] if abs(d[0]) < 0.9 else [0, 1, 0])
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(d, e1)
        t = np.linspace(0, 2 * math.pi, res, endpoint=False)
        ring = r * (np.cos(t)[:, None] * e1 + np.sin(t)[:, None] * e2)
        a0, a1 = np.array(p0) + ring, np.array(p0) + ring + d * h
        n = np.roll(np.arange(res), -1)
        c0, c1 = np.array(p0, float), np.array(p0) + d * h
        return np.concatenate([np.stack([a0, a0[n], a1[n]], 1), np.stack([a0, a1[n], a1], 1),
                               np.stack([np.repeat(c0[None], res, 0), a0, a0[n]], 1),
                               np.stack([np.repeat(c1[None], res, 0), a1, a1[n]], 1)])
    if kind == "arc":
        R, r, c, u, v, t0, t1 = a
        c, u, v = (np.array(x, float) for x in (c, u, v))
        ts = np.radians(np.linspace(t0, t1, 13))
        pts = c + R * (np.cos(ts)[:, None] * u + np.sin(ts)[:, None] * v)
        return np.concatenate([_tris("cyl", (r, tuple(p), tuple(q - p), float(np.linalg.norm(q - p))), res)
                               for p, q in zip(pts[:-1], pts[1:])])
    raise ValueError(kind)


def scene(p):
    return np.concatenate([_tris(k, a) for k, a in primitives(p)])


def model_tris():
    """gv_parts.mcm_4396K21 as drawn, as triangles."""
    out = []
    for b in GP_.mcm_4396K21().bodies.values():
        vs, ts = b.tessellate(0.3, 0.3)
        out.append(np.array([(v.x, v.y, v.z) for v in vs])[np.array(ts)])
    return np.concatenate(out)


# ---------------------------------------------------------------------------------------------------------------------
# camera, silhouette, cost
# ---------------------------------------------------------------------------------------------------------------------
def cam_frame(c):
    az, el = math.radians(c["az"]), math.radians(c["el"])
    eye = TARGET + c["d"] * np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
    fwd = (TARGET - eye) / np.linalg.norm(TARGET - eye)
    right = np.cross(fwd, [0, 0, 1.0])
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    r = math.radians(c["roll"])
    return eye, fwd, right * math.cos(r) + up * math.sin(r), -right * math.sin(r) + up * math.cos(r)


def project(c, P):
    eye, fwd, right, up = cam_frame(c)
    P = np.atleast_2d(P) - eye
    z = P @ fwd
    return np.stack([SIZE[0] / 2 + c["cx"] + c["f"] * (P @ right) / z,
                     SIZE[1] / 2 + c["cy"] - c["f"] * (P @ up) / z], 1)


def raster(c, tris):
    from PIL import Image, ImageDraw
    uv = project(c, tris.reshape(-1, 3)).reshape(-1, 3, 2)
    im = Image.new("1", SIZE, 0)
    d = ImageDraw.Draw(im)
    for t in uv:
        d.polygon([tuple(t[0]), tuple(t[1]), tuple(t[2])], fill=1)
    return np.array(im, bool)


def mask_of(path):
    """The pump's silhouette: all but the plain background (grey 230 +-5) reached from the border, opened once, holes
    filled, the largest piece."""
    from PIL import Image
    from scipy import ndimage as ndi
    im = np.array(Image.open(path).convert("L")).astype(int)
    if im.shape[::-1] != SIZE:
        raise SystemExit(f"{path}: {im.shape[1]} x {im.shape[0]} px, not McMaster's {SIZE[0]} x {SIZE[1]}")
    lab, _ = ndi.label(np.abs(im - 230) <= 5)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    fg = ndi.binary_fill_holes(ndi.binary_opening(~np.isin(lab, list(border)), iterations=1))
    lab2, n = ndi.label(fg)
    return lab2 == (np.argmax(ndi.sum(fg, lab2, range(1, n + 1))) + 1)


def iou(a, b):
    return float((a & b).sum() / max((a | b).sum(), 1))


def kp_errors(c, p):
    k3 = keypoints3d(p)
    uv = project(c, np.array([k3[n] for n in KP]))
    return {n: float(np.hypot(*(uv[i] - np.array(KP[n])))) for i, n in enumerate(KP)}


def cost(p, c, mask):
    e = np.array(list(kp_errors(c, p).values()))
    rms = float(math.sqrt((e ** 2).mean()))
    i = iou(raster(c, scene(p)), mask)
    return (1.0 - i) + 0.25 * (rms / 50.0) ** 2, i, rms


# ---------------------------------------------------------------------------------------------------------------------
def refit(mask, p, c, rounds=2):
    from scipy.optimize import least_squares, minimize
    ck = list(CAMERA)
    for _ in range(rounds):
        ref = dict(p)

        def res_a(v):
            cc, pp = dict(zip(ck, v[:len(ck)])), {**p, **dict(zip(SMALL, v[len(ck):]))}
            k3 = keypoints3d(pp)
            r = (project(cc, np.array([k3[n] for n in KP])) - np.array(list(KP.values()))).ravel()
            return np.concatenate([r, [(pp[k] - ref[k]) / (0.25 * (PB[k][1] - PB[k][0])) * 4.0 for k in SMALL]])
        lo = [CB[k][0] for k in ck] + [PB[k][0] for k in SMALL]
        hi = [CB[k][1] for k in ck] + [PB[k][1] for k in SMALL]
        r = least_squares(res_a, np.clip([c[k] for k in ck] + [p[k] for k in SMALL], lo, hi), bounds=(lo, hi),
                          max_nfev=3000)
        c, p = dict(zip(ck, r.x[:len(ck)])), {**p, **dict(zip(SMALL, r.x[len(ck):]))}
        lo = [CB[k][0] for k in ck] + [PB[k][0] for k in BIG]
        hi = [CB[k][1] for k in ck] + [PB[k][1] for k in BIG]

        def f_b(v):
            return cost({**p, **dict(zip(BIG, v[len(ck):]))}, dict(zip(ck, v[:len(ck)])), mask)[0]
        r = minimize(f_b, np.clip([c[k] for k in ck] + [p[k] for k in BIG], lo, hi), method="Powell",
                     bounds=list(zip(lo, hi)), options=dict(maxfev=1500, xtol=0.05, ftol=1e-4))
        c, p = dict(zip(ck, r.x[:len(ck)])), {**p, **dict(zip(BIG, r.x[len(ck):]))}
        print("round: cost %.4f, IoU %.4f, keypoints %.1f px RMS" % cost(p, c, mask), flush=True)
    return p, c


def profiles(mask, p, c, dc=0.004):
    c0 = cost(p, c, mask)[0]
    out = {}
    for k in [k for k in P0 if k not in ("phi", "rbt")]:
        lim = []
        for sgn in (-1, 1):
            step, d = 0.5, 0.0
            while d < 60:
                d += step
                if cost({**p, k: p[k] + sgn * d}, c, mask)[0] - c0 > dc:
                    break
                step = min(step * 1.5, 5.0)
            lim.append(round(d, 1))
        out[k] = dict(value=round(p[k], 1), minus=lim[0], plus=lim[1])
        print(k, out[k], flush=True)
    return out


def main():
    img = sys.argv[1]
    mode = sys.argv[2] if len(sys.argv) > 2 else "check"
    mask = mask_of(img)
    p, c = {k: float(v) for k, v in GP_.PUMP_FIT.items()}, dict(CAMERA)
    if mode == "refit":
        p, c = refit(mask, p, c)
        print(json.dumps(dict(camera={k: round(v, 2) for k, v in c.items()},
                              sizes={k: round(v, 1) for k, v in p.items()}), indent=1))
        return
    OUT.mkdir(exist_ok=True)
    path = OUT / "pump_fit.json"
    prev = json.loads(path.read_text()) if path.exists() else {}
    tot, i, rms = cost(p, c, mask)
    res = dict(image="McMaster's 4396K21 product image, 726 x 688 px (photo-manifest.csv row mcm_4396K21)",
               silhouette_px=int(mask.sum()), camera=c, f_over_d_px_per_mm=round(c["f"] / c["d"], 3),
               sizes=GP_.PUMP_FIT,
               fit=dict(cost=round(tot, 4), silhouette_iou=round(i, 4), keypoint_rms_px=round(rms, 2),
                        keypoint_px={k: round(v, 1) for k, v in kp_errors(c, p).items()}),
               drawn=dict(silhouette_iou=round(iou(raster(c, model_tris()), mask), 4),
                          note="gv_parts.mcm_4396K21 as drawn, at the same camera"),
               profiles=profiles(mask, p, c) if mode == "profiles" else prev.get("profiles", {}),
               profile_rise=0.004)
    path.write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: res[k] for k in ("fit", "drawn")}, indent=1))


if __name__ == "__main__":
    main()
