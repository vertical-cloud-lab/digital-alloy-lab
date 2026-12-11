"""PicoScope 4824A (MON8): every number mon_parts.PICO draws, measured from Pico's own figures (#363, child 7).

    python -m vendor.monitoring.fit.picoscope_4824a        # from desktop-lpbf/fast-track/cad -> fit/out/*.json
    (python3 fetch.py first: the files below land in /tmp/ft-vcad/monitoring/pico/; none is committed)

Sources (sha256 in sources.csv):
  ps4000a.en-9.pdf (Pico's user's guide), p. 17: to-scale orthographic line drawings of the 4824A's front panel
      (image xref 70) and the rear panel (xref 76), 3,673 x 1,115 px, raster, undimensioned. Scaled by Pico's 190 mm
      width = the outline's full ink width (3,671 px): 0.05176 mm/px.
  picoscope-4000a-series-oscilloscope-data-sheet.pdf: p. 24 "190 x 170 x 40 mm (including connectors)"; p. 2 BNCs
      "a minimum 20 mm" apart.
  4824a-frei-1667x1000-White-min.jpg (Batronix's product photo, top-front, on white): one view; its camera (focal
      length, principal point, pose) and the depths along y are solved together (a bundle fit) from features whose x
      and z the drawing gives: the 8 BNC rims (ellipse fits), the 15 top grooves' ends, the frames' edges on the
      center column, the LED. The rim ellipses' aspect constrains the view angle (sigma 0.025, as its spread over the
      arc used is that large); Pico's 170 over the connectors, with the rear generator BNC taken as proud as the front
      ones, is a prior (sigma 1.5).
Frames: the drawing's x across (channel A at -x), z up from the feet's soles. The fit: y from the front frame's face
toward the back. mon_parts' local frame: the same x and z, y centered on the frames (the front face at -D/2).
Uncertainties are 1 sigma. Drawing: an edge is located to +-1 px (0.052 mm; the lines are 3-4 px wide and the
outline is read at a line's outer edge), plus the scale's 0.26 % (190 read as 190 +- 0.5) of the distance from the
datum. Photo: the bundle's covariance scaled by its residual, and the spread of the alternatives (systematic).
"""
from __future__ import annotations

import json
import pathlib
import sys

import cv2
import numpy as np
import pymupdf as fitz
from scipy.optimize import least_squares

HERE = pathlib.Path(__file__).resolve().parent
SRC = pathlib.Path("/tmp/ft-vcad/monitoring/pico")
OUT = HERE / "out" / "fit_picoscope_4824a.json"
DIAG = pathlib.Path("/tmp/work/fit2")                     # diagnostic overlays (not in the repo)
FILES = dict(
    guide=("ps4000a.en-9.pdf", "https://www.picotech.com/download/manuals/ps4000a.en-9.pdf",
           "413bb07511734eadcf969b9bdc30a2236f6c7d3035fdde4449c55b2d879f24e0"),
    datasheet=("picoscope-4000a-series-oscilloscope-data-sheet.pdf",
               "https://www.picotech.com/download/datasheets/picoscope-4000a-series-oscilloscope-data-sheet.pdf",
               "5d6557445661b8b99bece713158da8adcfb9765b976e66c64cf6eda9e4b1a7e1"),
    photo=("4824a-frei-1667x1000-White-min.jpg", "https://www.batronix.com/images/generated/4824a-frei-1667x1000-White-min.jpg",
           "33ef751ddd5e4f381986d65ab7ef00f584bc1e28b1006a196eefeddf6d0eeff8"))
W_MM, SCALE_REL = 190.0, 0.5 / 190.0


# ------------------------------------------------------------------ (a) the drawing
def drawing(xref, smask):
    d = fitz.open(SRC / FILES["guide"][0])
    pix, m = fitz.Pixmap(d, xref), fitz.Pixmap(d, smask)
    rgb = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[..., :3].astype(float)
    a = np.frombuffer(m.samples, np.uint8).reshape(m.height, m.width).astype(float)[..., None] / 255.0
    return (rgb * a + 255.0 * (1 - a)).mean(axis=2)          # composited on white, gray


def ring_fit(ink, cx, cy, r0, r1, skip=((70, 110), (250, 290)), it=4):
    for _ in range(it):
        y0, x0 = int(cy - r1 - 2), int(cx - r1 - 2)
        ys, xs = np.nonzero(ink[y0:int(cy + r1 + 3), x0:int(cx + r1 + 3)])
        xs, ys = xs + x0, ys + y0
        r = np.hypot(xs - cx, ys - cy)
        a = (np.degrees(np.arctan2(-(ys - cy), xs - cx)) + 360) % 360
        k = (r >= r0) & (r <= r1)
        for lo, hi in skip:
            k &= ~((a >= lo) & (a <= hi))
        A = np.c_[2 * xs[k], 2 * ys[k], np.ones(k.sum())]
        (cx, cy, c), *_ = np.linalg.lstsq(A, xs[k] ** 2 + ys[k] ** 2, rcond=None)
        rr = np.sqrt(c + cx ** 2 + cy ** 2)
        r0, r1 = rr - 4, rr + 4
    return float(cx), float(cy), float(rr)


def measure_drawings():
    out = {}
    for key, (xref, sm) in dict(front=(70, 69), rear=(76, 75)).items():
        g = drawing(xref, sm)
        ink = g < 110
        cols = np.nonzero(ink[:800].any(axis=0))[0]
        xl, xr = int(cols.min()), int(cols.max())
        s = W_MM / (xr - xl + 1)
        xc = (xl + xr) / 2.0
        foot = [int(np.nonzero(ink[700:760, int(round(xc + sx * 71.05 / s))])[0].max()) + 700 for sx in (-1, 1)]
        zb = float(np.mean(foot)) - 0.5                       # the soles' line (its center row)
        X = lambda px: (px - xc) * s
        Z = lambda row: (zb - row) * s
        sig = lambda v: float(np.hypot(s, abs(v) * SCALE_REL))
        top, bot = {}, {}
        for xm in np.arange(-95.0, -77.0, 0.5):
            c = int(round(xm / s + xc))
            ys = np.nonzero(ink[:500, c])[0]; yb = np.nonzero(ink[500:760, c])[0] + 500
            if len(ys): top[round(float(xm), 1)] = round(Z(ys.min()), 2)
            if len(yb): bot[round(float(xm), 1)] = round(Z(yb.max()), 2)
        mid = [Z(np.nonzero(ink[:120, int(round(xm / s + xc))])[0].min()) for xm in np.arange(-70, 71, 5)]
        r = dict(mm_per_px=s, x_center_px=xc, soles_row=zb, corner_top=top, corner_bottom=bot,
                 top_bar=(round(float(np.median(mid)), 2), sig(37.0)),
                 pad_crest=(max(top.values()), sig(38.8)), bottom_pad=(min(bot.values()), sig(1.4)),
                 # the side between the corner pads stands in from the pads' +-95 (z 13-25, x mirrored to -x)
                 side_x=(round(float(np.mean([X(np.nonzero(ink[int(zb - z / s), :200])[0].min())
                                              for z in np.arange(13.0, 25.5, 0.5)])), 2), sig(93.0)))
        if key == "front":
            rows = [np.nonzero(ink[:800, int(round(xm / s + xc))])[0] for xm in (-60, -40, -20, 20, 40, 60)]
            def run_near(ys, lo, hi):
                v = ys[(ys >= lo) & (ys <= hi)]
                return float(v.mean()) if len(v) else np.nan
            r["opening_top"] = (round(Z(np.nanmedian([run_near(y, 150, 170) for y in rows])), 2), sig(30.6))
            r["opening_bottom"] = (round(Z(np.nanmedian([run_near(y, 565, 585) for y in rows])), 2), sig(9.0))
            bnc = [ring_fit(ink, ax, 360.0, 80, 110) for ax in (480.5, 864.5, 1254.5, 1638.5, 2027.5, 2417.5, 2804.5, 3189.5)]
            cx = np.array([b[0] for b in bnc])
            r["bnc_x"] = [round(X(v), 2) for v in cx]
            r["bnc_pitch"] = (round(float(np.polyfit(np.arange(8), cx, 1)[0] * s), 3),
                              round(float(np.std(np.diff(cx)) * s / np.sqrt(7)), 3))
            r["bnc_collar_z"] = (round(Z(np.mean([b[1] for b in bnc])), 2), sig(20.0))
            # the outer collar circles sit 2-8 px off the contact's in no common direction (the lugs, the eccentric
            # rear outline): the axis is the center contact's, which the 1.4 mm circle around it shares to 0.1 px
            pins = [ring_fit(ink, ax + 6, 354.0, 3, 22, skip=()) for ax in (480.5, 864.5, 1254.5, 1638.5, 2027.5,
                                                                            2417.5, 2804.5, 3189.5)]
            pz = [Z(b[1]) for b in pins]
            r["bnc_axis_z"] = (round(float(np.mean(pz)), 2), round(float(np.hypot(np.std(pz) / np.sqrt(8), sig(20.5))), 3))
            r["bnc_axis_x"] = [round(X(b[0]), 2) for b in pins]
            r["bnc_d"] = (round(float(np.mean([2 * b[2] for b in bnc]) * s), 2), round(float(np.std([2 * b[2] for b in bnc]) * s), 2))
            lx, ly, lr = ring_fit(ink, 1836.0, 437.0, 22, 36, skip=())
            r["led"] = dict(x=round(X(lx), 2), z=round(Z(ly), 2), d=round(2 * lr * s, 2))
            gray = (g > 150) & (g < 215)
            n, lab, st, _ = cv2.connectedComponentsWithStats(gray.astype(np.uint8), 8)
            pads = sorted([st[i] for i in range(1, n) if st[i, 4] > 20000], key=lambda v: v[0])
            r["label_pads"] = [dict(x0=round(X(p[0]), 2), x1=round(X(p[0] + p[2] - 1), 2), z0=round(Z(p[1] + p[3] - 1), 2),
                                    z1=round(Z(p[1]), 2)) for p in pads]
        else:
            gx, gy, gr = ring_fit(ink, 490.0, 358.0, 84, 100)
            mx, my, mr = ring_fit(ink, 1834.0, 377.0, 70, 95, skip=())
            sub = ink[170:480, 2130:2430]
            uc = np.nonzero(sub.sum(axis=0) > 150)[0] + 2130; ur = np.nonzero(sub.sum(axis=1) > 150)[0] + 170
            sq = ink[250:480, 1740:1940]
            qc = np.nonzero(sq.sum(axis=0) > 40)[0] + 1740; qr = np.nonzero(sq.sum(axis=1) > 40)[0] + 250
            # seen from behind: the drawing's x is mon_parts' -x
            r["gen_bnc"] = dict(x=round(-X(gx), 2), z=round(Z(gy), 2), d=round(2 * gr * s, 2))   # its outer collar
            cx_, cy_, _ = ring_fit(ink, 490.0, 352.0, 3, 22, skip=())
            r["gen_contact"] = dict(x=round(-X(cx_), 2), z=round(Z(cy_), 2))                  # its axis
            r["m4_head"] = dict(x=round(-X(mx), 2), z=round(Z(my), 2), d=round(2 * mr * s, 2),
                                base=round(float((qc.max() - qc.min()) * s), 2))
            r["usb"] = dict(x=round(-X((uc.min() + uc.max()) / 2), 2), z=round(Z((ur.min() + ur.max()) / 2), 2),
                            w_outer=round(float((uc.max() - uc.min()) * s), 2), h_outer=round(float((ur.max() - ur.min()) * s), 2))
        out[key] = r
    f, rr = out["front"], out["rear"]
    out["front_rear_outline_same"] = bool(f["corner_top"] == rr["corner_top"] and f["corner_bottom"] == rr["corner_bottom"])
    return out


# ------------------------------------------------------------------ (b) the photo: features
BNC_SEEDS = [(228, 853), (402, 853), (575, 853), (748, 855), (922, 855), (1096, 853), (1270, 851), (1444, 851)]
# The grooves' centerlines at image rows 230 and 520 (the light and dark edge pairs' midpoints, found by a row
# profile), and the center column's edges read on 2-5x crops: (u, v, sigma px, what)
GROOVE_C230 = [280.5, 359.5, 439, 518, 597, 676.5, 755.5, 834.5, 914, 993.5, 1072.5, 1151.5, 1230.5, 1310, 1389]
GROOVE_C520 = [249, 332.5, 416.5, 500.5, 584.5, 668, 751.5, 835.5, 919.5, 1003.5, 1087.5, 1170.5, 1254.5, 1338.5, 1421.5]
HAND = dict(front_back_edge=(835.0, 601.0, 1.0), led=(836.0, 823.0, 1.0), panel_floor=(836.0, 874.0, 1.5),
            opening_top=(835.0, 726.0, 1.0), rear_junction=(835.0, 142.0, 1.0), rear_silhouette=(835.0, 57.5, 2.0))


def rim_ellipses(g):
    """Each BNC rim's outer edge: rays from a seed over the lower half and sides, the outermost bright-to-dark step,
    an ellipse with outliers dropped; rims D and E (the warning label beside them) refit with the others' shape."""
    gf = cv2.GaussianBlur(g, (3, 3), 0).astype(np.float32)
    H, W = gf.shape
    res = []
    for cx, cy in BNC_SEEDS:
        pts = []
        for a in np.radians(np.arange(-40, 220.1, 4.0)):
            r = np.arange(25, 60, 0.25)
            xs, ys = cx + r * np.cos(a), cy + r * np.sin(a)
            v = cv2.remap(gf, xs.astype(np.float32)[None], ys.astype(np.float32)[None], cv2.INTER_LINEAR)[0]
            d = np.diff(v)
            idx = np.where(d < -max(0.35 * (-d.min()), 4))[0]
            if len(idx):
                pts.append((xs[idx.max()], ys[idx.max()]))
        pts = np.array(pts, np.float32)
        keep = np.ones(len(pts), bool)
        for _ in range(6):
            (ex, ey), (A, B), ang = cv2.fitEllipse(pts[keep])
            t = np.radians(ang); dx, dy = pts[:, 0] - ex, pts[:, 1] - ey
            rr = np.hypot((dx * np.cos(t) + dy * np.sin(t)) / (A / 2), (-dx * np.sin(t) + dy * np.cos(t)) / (B / 2))
            new = np.abs(rr - 1) < max(0.03, 2.5 * np.median(np.abs(rr - 1)[keep]))
            if (new == keep).all():
                break
            keep = new
        res.append(dict(cx=float(ex), cy=float(ey), minor=float(min(A, B)), major=float(max(A, B)), pts=pts))
    good = [r for i, r in enumerate(res) if i not in (3, 4)]
    A, B = np.median([r["minor"] for r in good]), np.median([r["major"] for r in good])
    for i in (3, 4):
        pts = res[i]["pts"].astype(float)
        f = lambda p, q: np.hypot((q[:, 0] - p[0]) / (B / 2), (q[:, 1] - p[1]) / (A / 2)) - 1
        p, keep = np.array(BNC_SEEDS[i], float), np.ones(len(pts), bool)
        for _ in range(8):
            p = least_squares(f, p, args=(pts[keep],), loss="soft_l1", f_scale=0.02).x
            e = np.abs(f(p, pts)); keep = e < max(0.025, 2.5 * np.median(e))
        res[i].update(cx=float(p[0]), cy=float(p[1]), minor=float(A), major=float(B), shared_shape=True)
    for r in res:
        r.pop("pts")
    return res


def groove_tips(g):
    """The grooves' ends along each centerline: the far ends where the lit far wall starts (steepest rise), the near
    ends at the shadow line (the darkest point); the short grooves' inner ends likewise."""
    gf = cv2.GaussianBlur(g, (3, 3), 0).astype(np.float32)
    tips = {}
    for k in range(15):
        ys = np.arange(150, 620, 0.5)
        xs = GROOVE_C230[k] + (ys - 230) * (GROOVE_C520[k] - GROOVE_C230[k]) / 290.0
        p = np.mean([cv2.remap(gf, (xs + dx).astype(np.float32)[None], ys.astype(np.float32)[None], cv2.INTER_LINEAR)[0]
                     for dx in (-4, -2, 0, 2, 4)], axis=0)
        gr = np.gradient(p, ys)

        def pick(v, lo, hi, sign):
            m = (ys > lo) & (ys < hi)
            w = np.where(m, sign * v, -1e9)
            i = int(np.argmax(w))
            a, b, c = w[i - 1], w[i], w[i + 1]
            den = a - 2 * b + c
            y = ys[i] + (0.5 * (a - c) / den if den else 0.0) * 0.5
            return (float(xs[0] + (y - ys[0]) * (xs[-1] - xs[0]) / (ys[-1] - ys[0])), float(y))
        rec = dict(far=pick(gr, 190, 210, 1), near=pick(p, 545, 565, -1))
        if 4 <= k <= 10:
            rec.update(st_near=pick(p, 295, 315, -1), sb_far=pick(gr, 425, 445, 1))
        tips[k] = rec
    return tips


# ------------------------------------------------------------------ (b) the photo: bundle fit
def bundle(rims, tips, zs, free_pp=True, free_d=True, ellipse=True, spec=True, d_fixed=170.0, ell_sig=0.025):
    """Unknowns: f, the pose (6), the principal point (2, if free), and the case's y_panel, y_bnc (the rims), the
    groove pitch p, the grooves' end lines (y_gf, y_gn, y_stn, y_sbf), z_top, Lb, D (if free)."""
    Wimg, Himg = 1667, 1000
    pitch, z_bnc, z_open, z_bar, z_led, z_floor = (zs[k] for k in ("pitch", "bnc", "open", "bar", "led", "floor"))
    P0 = dict(y_panel=5.0, y_bnc=3.0, p=10.0, y_gf=150.0, y_gn=25.0, y_stn=120.0, y_sbf=60.0, z_top=34.0, Lb=20.0)
    if free_d:
        P0["D"] = 170.0
    names = list(P0)
    Dq = lambda q: q.get("D", d_fixed)
    th_r = np.radians(20)
    obs = []
    for i, b in enumerate(rims):
        obs.append((f"bnc{'ABCDEFGH'[i]}", b["cx"], b["cy"], 0.5, lambda q, x=(i - 3.5) * pitch: (x, q["y_bnc"], z_bnc)))
    for k, rec in tips.items():
        xk = lambda q, k=k: (k - 7) * q["p"]
        for key, yk in (("far", "y_gf"), ("near", "y_gn"), ("st_near", "y_stn"), ("sb_far", "y_sbf")):
            if key in rec:
                obs.append((f"g{k}_{key}", *rec[key], 1.0, lambda q, xk=xk, yk=yk: (xk(q), q[yk], q["z_top"])))
    hand = dict(front_back_edge=lambda q: (0.0, q["Lb"] - 0.43, z_bar - 0.18),     # its rounded edge's tangent point
                led=lambda q: (0.0, q["y_panel"], z_led),
                panel_floor=lambda q: (0.0, q["y_panel"], z_floor),
                opening_top=lambda q: (0.0, 0.0, z_open),
                rear_junction=lambda q: (0.0, Dq(q) - q["Lb"], q["z_top"]),
                rear_silhouette=lambda q: (0.0, Dq(q) - 2 * (1 - np.sin(th_r)), z_bar - 2 * (1 - np.cos(th_r))))
    for k, (u, v, sg) in HAND.items():
        obs.append((k, u, v, sg, hand[k]))
    n_cam = 9 if free_pp else 7

    def unpack(v):
        cx, cy = (v[7], v[8]) if free_pp else ((Wimg - 1) / 2, (Himg - 1) / 2)
        return v[0], v[1:4], v[4:7], cx, cy, dict(zip(names, v[n_cam:]))

    def proj(v, X):
        f, r, t, cx, cy, _ = unpack(v)
        R, _ = cv2.Rodrigues(np.asarray(r, float)); Xc = (R @ np.asarray(X, float).T).T + t
        return np.c_[f * Xc[:, 0] / Xc[:, 2] + cx, f * Xc[:, 1] / Xc[:, 2] + cy]

    o = np.array([(u, w) for _, u, w, _, _ in obs]); sg = np.array([s for *_, s, _ in obs])

    def resid(v):
        f, r, t, cx, cy, q = unpack(v)
        out = ((proj(v, [fn(q) for *_, fn in obs]) - o) / sg[:, None]).ravel()
        if ellipse:
            R, _ = cv2.Rodrigues(np.asarray(r, float)); C = -R.T @ t
            ex = []
            for i, b in enumerate(rims):
                ray = np.array([(i - 3.5) * pitch, q["y_bnc"], z_bnc]) - C
                ex.append((abs(ray[1]) / np.linalg.norm(ray) - b["minor"] / b["major"]) / ell_sig)
            out = np.r_[out, ex]
        if spec:
            out = np.r_[out, (Dq(q) - 2 * q["y_bnc"] - 170.0) / 1.5]
        return out
    X0 = np.array([fn(P0) for *_, fn in obs], float)
    best = None
    for f0 in (1200, 1800, 2500, 3500, 5000):
        K = np.array([[f0, 0, (Wimg - 1) / 2], [0, f0, (Himg - 1) / 2], [0, 0, 1]])
        _, rv, tv = cv2.solvePnP(X0, o, K, None, flags=cv2.SOLVEPNP_ITERATIVE)
        v0 = np.r_[f0, rv.ravel(), tv.ravel(), ([(Wimg - 1) / 2, (Himg - 1) / 2] if free_pp else []), list(P0.values())]
        s = least_squares(resid, v0, x_scale="jac", max_nfev=20000)
        if best is None or s.cost < best.cost:
            best = s
    r = resid(best.x)
    sig2 = (r @ r) / (len(r) - len(best.x))
    sd = np.sqrt(np.diag(np.linalg.pinv(best.jac.T @ best.jac) * sig2))
    f, rv, tv, cx, cy, q = unpack(best.x)
    e = np.linalg.norm(proj(best.x, [fn(q) for *_, fn in obs]) - o, axis=1)
    keys = ["f", "rx", "ry", "rz", "tx", "ty", "tz"] + (["cx", "cy"] if free_pp else []) + names
    R, _ = cv2.Rodrigues(np.asarray(rv, float))
    return dict(params={k: (round(float(a), 4), round(float(b), 4)) for k, a, b in zip(keys, best.x, sd)},
                sigma0=round(float(np.sqrt(sig2)), 3), n_points=len(obs), rms_px=round(float(np.sqrt(np.mean(e ** 2))), 3),
                max_px=round(float(e.max()), 3), per_point_px={nm: round(float(v), 2) for (nm, *_), v in zip(obs, e)},
                camera=dict(f=float(f), cx=float(cx), cy=float(cy), R=R.tolist(), t=list(map(float, tv)),
                            center=(-R.T @ tv).tolist()),
                options=dict(free_pp=free_pp, free_d=free_d, ellipse=ellipse, spec=spec, d_fixed=None if free_d else d_fixed))


# ------------------------------------------------------------------ (c) silhouettes
def model_mesh(bumpers=True):
    sys.path.insert(0, str(HERE.parent))
    import mon_parts
    v, t = mon_parts.picoscope_4824a(bumpers=bumpers).tessellate(0.05, 0.3)
    return np.array([(p.x, p.y, p.z) for p in v]), np.array(t), mon_parts.PICO


def bumpers(cam):
    """How far the frames' corners stand proud of their faces (the photo-only band at all four corners without them):
    the model without its bumpers, plus the frames' outline where |x| > x0 extruded pf ahead of the front face and pr
    behind the rear one, through the solved camera against the photo's mask. A grid over x0 and 0.5 mm steps of pf
    and pr; for each x0 the best IoU, and the range of pf (pr) within 0.0005 of it with the other at its best."""
    import mon_parts
    X, T, PICO = model_mesh(bumpers=False)
    img = cv2.imread(str(SRC / FILES["photo"][0]))
    photo = filled(img.min(axis=2) < 235, 7)
    R = np.array(cam["R"])
    proj = lambda X_: (lambda Xc: np.c_[cam["f"] * Xc[:, 0] / Xc[:, 2] + cam["cx"],
                                       cam["f"] * Xc[:, 1] / Xc[:, 2] + cam["cy"]])((X_ + [0.0, PICO["D"] / 2, 0.0]) @ R.T + cam["t"])
    base = raster(proj(X), T, photo.shape)
    D, ol, memo = PICO["D"], mon_parts.pico_outline(), {}

    def blocks(p, side, x0):
        if (p, side, x0) not in memo:
            y0, y1 = (-D / 2 - p, -D / 2) if side == "front" else (D / 2, D / 2 + p)
            sh = mon_parts._xz_prism(ol, y0, y1).cut(mon_parts._box(-x0, x0, y0 - 1, y1 + 1, -1, 50))
            v, t = sh.tessellate(0.1, 0.3)
            memo[(p, side, x0)] = raster(proj(np.array([(q.x, q.y, q.z) for q in v])), np.array(t), photo.shape)
        return memo[(p, side, x0)]

    res = {}
    for x0 in (72.0, 75.0, 77.5, 80.0, 82.5):
        g = {}
        for pf in np.arange(9.0, 15.01, 0.5):
            for pr in np.arange(7.0, 13.01, 0.5):
                m = base | blocks(float(pf), "front", x0) | blocks(float(pr), "rear", x0)
                g[(float(pf), float(pr))] = float((photo & m).sum() / (photo | m).sum())
        b = max(g, key=g.get)
        fr = [k[0] for k, v in g.items() if k[1] == b[1] and v >= g[b] - 0.0005]
        rr = [k[1] for k, v in g.items() if k[0] == b[0] and v >= g[b] - 0.0005]
        res[str(x0)] = dict(front=b[0], rear=b[1], iou=round(g[b], 5), front_range=[min(fr), max(fr)],
                            rear_range=[min(rr), max(rr)])
    m0 = base
    res["without"] = round(float((photo & m0).sum() / (photo | m0).sum()), 5)
    return res


def raster(P2, T, shape):
    m = np.zeros(shape, np.uint8)
    for tri in np.round(P2[T] * 16).astype(np.int32):
        cv2.fillConvexPoly(m, tri, 1, cv2.LINE_8, 4)
    return m.astype(bool)


def filled(mask, k):
    m = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((k, k), np.uint8))
    ff = np.pad(m, 1)
    cv2.floodFill(ff, None, (0, 0), 2)
    return ff[1:-1, 1:-1] != 2


def iou(a, b, name, base):
    o = (np.dstack([base] * 3) // 2 + 127).astype(np.uint8)
    o[a & ~b], o[b & ~a] = (0, 0, 255), (255, 0, 0)          # red: the source only; blue: the model only
    DIAG.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(DIAG / name), o)
    return round(float((a & b).sum() / (a | b).sum()), 4)


def silhouettes(cam, dwm):
    """The model drawn as mon_parts draws it: through the photo's solved camera (its y moved by D/2 into the fit's
    frame), and orthographically onto x-z against the drawings' filled outlines (rows below the soles + 9 px, the
    leader lines and labels, dropped; the rear seen from behind, so x mirrored)."""
    X, T, PICO = model_mesh()
    img = cv2.imread(str(SRC / FILES["photo"][0]))
    photo = filled(img.min(axis=2) < 235, 7)
    R = np.array(cam["R"]); Xc = (X + [0.0, PICO["D"] / 2, 0.0]) @ R.T + cam["t"]
    P2 = np.c_[cam["f"] * Xc[:, 0] / Xc[:, 2] + cam["cx"], cam["f"] * Xc[:, 1] / Xc[:, 2] + cam["cy"]]
    res = dict(photo=iou(photo, raster(P2, T, photo.shape), "iou_pico_photo.png", cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)))
    for key, (xref, sm), sx in (("front", (70, 69), 1), ("rear", (76, 75), -1)):
        g, d = drawing(xref, sm), dwm[key]
        ink = g < 110
        ink[int(d["soles_row"]) + 9:] = False
        P2 = np.c_[d["x_center_px"] + sx * X[:, 0] / d["mm_per_px"], d["soles_row"] - X[:, 2] / d["mm_per_px"]]
        res[key] = iou(filled(ink, 5), raster(P2, T, g.shape), f"iou_pico_{key}.png", g)
    return res, PICO


def main():
    import hashlib
    dw = measure_drawings()
    f, rr = dw["front"], dw["rear"]
    g = cv2.cvtColor(cv2.imread(str(SRC / FILES["photo"][0])), cv2.COLOR_BGR2GRAY).astype(float)
    rims, tips = rim_ellipses(g), groove_tips(g)
    zs = dict(pitch=f["bnc_pitch"][0], bnc=f["bnc_axis_z"][0], open=f["opening_top"][0], bar=f["top_bar"][0],
              led=f["led"]["z"], floor=f["opening_bottom"][0])
    zs_first = dict(pitch=20.02, bnc=20.05, open=30.4, bar=37.0, led=16.0, floor=9.0)   # what the first fit read
    fit = bundle(rims, tips, zs)
    alts = dict(no_spec=bundle(rims, tips, zs, spec=False), d_fixed_170=bundle(rims, tips, zs, free_d=False, spec=False),
                first_inputs=bundle(rims, tips, zs_first))
    iou_res, PICO = silhouettes(fit["camera"], dw)
    bump = bumpers(fit["camera"])
    P = fit["params"]
    case = {k: dict(value=P[k][0], sd=P[k][1], **{f"delta_{a}": round(alts[a]["params"][k][0] - P[k][0], 3)
                                                  for a in alts if k in alts[a]["params"]})
            for k in ("y_panel", "y_bnc", "p", "y_gf", "y_gn", "y_stn", "y_sbf", "z_top", "Lb", "D")}
    sg = lambda v: round(float(np.hypot(f["mm_per_px"], abs(v) * SCALE_REL)), 3)
    ph = lambda k, sgn=1: (round(sgn * P[k][0], 3), P[k][1])
    B = PICO["bnc"]; Gr = PICO["grooves"]
    rows = [("D", PICO["D"], "photo", ph("D")), ("Lb", PICO["Lb"], "photo", ph("Lb")),
            ("top", PICO["top"], "drawing", f["top_bar"]), ("H", PICO["H"], "drawing", f["pad_crest"]),
            ("outline side bar x (PICO_SIDE at z 17)", -93.27, "drawing", f["side_x"]),
            ("z_top", PICO["z_top"], "photo", ph("z_top")), ("panel", PICO["panel"], "photo", ph("y_panel")),
            ("opening[1] z0", PICO["opening"][1], "drawing", f["opening_bottom"]),
            ("opening[2] z1", PICO["opening"][2], "drawing", f["opening_top"]),
            ("bnc.pitch", B["pitch"], "drawing", f["bnc_pitch"]), ("bnc.z", B["z"], "drawing: center contact", f["bnc_axis_z"]),
            ("bnc.d", B["d"], "drawing: outer collar", f["bnc_d"]), ("bnc.out", B["out"], "photo", ph("y_bnc", -1)),
            ("grooves.pitch", Gr["pitch"], "photo", ph("p")), ("grooves.long[0]", Gr["long"][0], "photo", ph("y_gn")),
            ("grooves.long[1]", Gr["long"][1], "photo", ph("y_gf")), ("grooves.top[0]", Gr["top"][0], "photo", ph("y_stn")),
            ("grooves.bot[1]", Gr["bot"][1], "photo", ph("y_sbf")),
            ("pad_z[0]", PICO["pad_z"][0], "drawing", (round(float(np.mean([p["z0"] for p in f["label_pads"]])), 2), sg(14))),
            ("pad_z[1]", PICO["pad_z"][1], "drawing", (round(float(np.mean([p["z1"] for p in f["label_pads"]])), 2), sg(30))),
            ("led z", PICO["led"][1], "drawing", (f["led"]["z"], sg(16))), ("led d", PICO["led"][2], "drawing", (f["led"]["d"], sg(3))),
            ("gen z", PICO["gen"][1], "rear drawing: contact", (rr["gen_contact"]["z"], sg(20))),
            ("m4 z", PICO["m4"][1], "rear drawing", (rr["m4_head"]["z"], sg(19))),
            ("usb x", PICO["usb"][0], "rear drawing", (rr["usb"]["x"], sg(23))), ("usb z", PICO["usb"][1], "rear drawing", (rr["usb"]["z"], sg(22)))]
    bb = bump[str(PICO["bumper"]["x0"])]                     # half the range within 0.0005 IoU, as its spread
    rows += [("bumper.front", PICO["bumper"]["front"], "photo: silhouette", (bb["front"], (bb["front_range"][1] - bb["front_range"][0]) / 2)),
             ("bumper.rear", PICO["bumper"]["rear"], "photo: silhouette", (bb["rear"], (bb["rear_range"][1] - bb["rear_range"][0]) / 2))]
    drawn = [dict(key=k, drawn=v, source=src, measured=m[0], sd=m[1], differs=bool(abs(v - m[0]) > m[1]))
             for k, v, src, m in rows]
    srcs = {k: dict(file=fn, url=u, sha256=hashlib.sha256((SRC / fn).read_bytes()).hexdigest()) for k, (fn, u, _) in FILES.items()}
    assert all(srcs[k]["sha256"] == FILES[k][2] for k in FILES), "a source file differs from sources.csv"
    to_f = lambda o: (o.item() if isinstance(o, np.generic) else str(o))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out = dict(part="PicoScope 4824A (MON8)", sources=srcs, drawing=dw, photo=dict(
        rims=rims, tips={str(k): v for k, v in tips.items()}, inputs_from_drawing=zs, adopted=fit, case=case,
        alternatives={a: {k: v for k, v in b.items() if k != "per_point_px"} for a, b in alts.items()}),
        bumpers=bump, iou=iou_res, drawn=drawn)
    OUT.write_text(json.dumps(out, indent=1, default=to_f) + "\n")
    print(json.dumps(dict(case=case, iou=iou_res, rms=fit["rms_px"], max=fit["max_px"], sigma0=fit["sigma0"],
                          differs=[d for d in drawn if d["differs"]]), indent=1, default=to_f))


if __name__ == "__main__":
    main()
