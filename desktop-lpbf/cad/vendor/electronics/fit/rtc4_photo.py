"""SCANLAB RTC4 PCIe: SCANLAB's product photo, solved as a calibrated camera on the PCI Express CEM's card datums
(#363, PR 364, child 6 resumed).

    python -m vendor.electronics.fit.rtc4_photo      # from desktop-lpbf/cad -> fit/out/rtc4_photo.json; overlays in /tmp

The photo is the one on SCANLAB's RTC4 data sheet (11/2026; sources.py "rtc4_datasheet", image xref 47, 1328 x 887,
"non-binding"). It shows the RTC4 PCIe from its component side, about 35 deg off the card's normal, beside the RTC4
Ethernet board, which hides the card's lower right corner.

What is known without the photo (B: PCI Express CEM r2.0, Figures 5-3, 6-1, 6-2, 6-4; sources.py "pcie_cem_r2"):
  - the card's top edge is 106.65 above its lowest edge (the bracket end's block), the fingers' tips 4.50 below it;
  - datum A (the x1 key's center) is 57.15 from the card's end, 59.05 +-0.25 from the bracket's outside face;
  - the x1 edge runs 12.15 before datum A and 8.15 after it; pads 0.70 wide on 1.00 centers, pins 1-11 on the
    bracket's side of the key at 1.50-11.50 from it, pins 12-18 at 1.50-7.50 past it;
  - the CEM's bracket-tab holes would be 7.50 from the card's end, 4.85 and 90.25 above its lowest edge (85.40 apart;
    the flange's top is 10.11 above the upper one, 100.36 above the lowest edge);
  - SCANLAB gives the card as 161 x 106 mm.

The fit: the plane's homography is solved by least squares on 310 edge samples, each of which must lie on a line the
CEM or SCANLAB fixes (the top edge, z 106.65; the far end, u 161; the main bottom edge past the tab, z 8.25; the
bracket end's block, z 0; the pads' lower edge, z -4.20), plus three points (the PCB's top corner at the bracket end,
the outermost pads' outer bottom corners); residuals in the card's plane, in mm. A first try on six points that took
the two white holes by the card's end as the CEM's tab holes did not close (7.56 px RMS, up to 305 px left out one at
a time): those holes are elsewhere, so they are measured here, not assumed. With the principal point at the image's
center and square pixels the homography is decomposed for the focal length (Zhang's two constraints, least squares)
and the pose. Then:
  - three check points the fit doesn't use (the key's gap at datum A, the bracket end's block's outer bottom corner,
    the PCI blocker's corner by the notch) are reprojected;
  - the D-subs' jackscrew axes are found as the rays through their front posts and their rear (red-locked) nuts,
    each cut with the plane x = 7.32 that holds the D-subs' center line (the CEM's opening is centered on the
    bracket): z of each axis, and y as a check of depth (front posts should come out ahead of the bracket's face);
  - the earlier read of the headers and chips (c5ba7b9a's catalog, kept here as EARLIER_*) is carried onto the
    CEM's datums:
    that read's homography took the fingers' tips at u 44.0 and 64.3 (CEM: 45.00 and 65.30 from the card's end), so
    each of its (u, v) is mapped back to the photo through it and forward through this fit's;
  - the PCB's silhouette is scored against the photo's foreground (white background removed; the Ethernet board,
    the bracket and the shadow under the edge masked out of both).

Pixel points were read off the photo at 3x-6x zoom and refined: the top edge from 132 background-to-board
transitions (line fit, 0.42 px RMS), the right edge from 44, the pads' bottom from 60 gold-to-background ones
(0.48 px RMS), the holes as the centroids of the white blobs seen through them.
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out" / "rtc4_photo.json"
sys.path.insert(0, str(HERE.parents[2]))

IMG_SIZE = (1328, 887)
# CEM datums in the card's plane: u from the card's end (bracket end), z up from its lowest edge
CEM = dict(H=106.65, tips=-4.50, A=57.15, before=12.15, after=8.15, pad_w=0.70, holes_u=7.50, holes_z=(4.85, 90.25),
           flange_top=100.36, length=161.0)
PAD_LO = CEM["tips"] + 0.30          # the pads' visible lower edge: 0.30 above the tips (the 20 deg bevel; est. +-0.3)
# points whose card coordinates the CEM fixes (photo px +-1, read at 6x zoom and refined on the gold mask)
POINTS = {
    "PCB top corner, bracket end (+-1.5 px)": ((187.0, 256.3), (0.0, CEM["H"])),
    "pin 1's pad, outer bottom corner": ((415.5, 662.79), (CEM["A"] - 11.85, PAD_LO)),
    "pin 18's pad, outer bottom corner": ((497.5, 653.69), (CEM["A"] + 7.85, PAD_LO)),
}
# edges: sampled from the photo by edge_samples(); each must lie on a line the CEM (or SCANLAB's 161) fixes
EDGES = {
    "top edge (z 106.65)": ("z", CEM["H"]),
    "far end (u 161)": ("u", CEM["length"]),
    "main bottom edge, past the tab (z 8.25)": ("z", 8.25),
    "bracket end's block, bottom (z 0)": ("z", 0.0),
    "pads' lower edge (z -4.20)": ("z", PAD_LO),
}
CHECKS = {
    "the key's gap, centered on datum A, pads' lower edge": ((464.5, 657.3), (CEM["A"], PAD_LO)),
    "the bracket end's block, outer bottom corner (u 15.00, z 0)": ((291.0, 658.0), (15.0, 0.0)),
    "the PCI blocker's bottom corner by the notch (u 41.35, z 0)": ((399.0, 648.0), (41.35, 0.0)),
}
# holes seen as white blobs: where the fit puts them (they are not at the CEM's bracket-tab holes, 7.50 / 4.85 and
# 90.25: SCANLAB holds the bracket by the D-subs' screws, so the tabs' holes are not needed, note 3 of Fig. 6-1)
HOLES = {"hole by the top corner": (205.92, 288.55), "hole by the bracket end's block": (231.79, 627.08)}
# the D-subs' jackscrew axes: (front post's end, rear nut), px +-2; which D-sub and which end
POSTS = {
    "DB-25 (SCAN HEAD), top post": ((172.0, 312.0), (215.0, 309.0)),
    "DB-25 (SCAN HEAD), bottom post": ((197.0, 500.0), (236.0, 499.0)),
    "DE-9 (LASER), top post": ((198.0, 528.0), (237.0, 526.0)),
    "DE-9 (LASER), bottom post": ((212.0, 630.0), (249.0, 629.0)),
}
X_COMPONENT = 1.57    # the component face: card x (solder side at 0)
Y_END = 0.86 + 1.03   # card y of the card's end: the bracket's thickness + the CEM's 1.03 to its inside
X_DSUB = 7.32         # the D-subs' center line: the bracket's (and the CEM opening's) center
# the earlier read's own datums (c5ba7b9a): fingers' tips at u 44.0 / 64.3, top corners at 0 / 161
OLD_TIPS = (44.0, 64.3)

# The earlier read (c5ba7b9a: catalog.SPEC["rtc4"] before this fit) that main() carries onto the CEM's datums. The
# catalog now holds the carried values, so the carry starts from these: running this again gives the same JSON.
EARLIER_HEADERS = {"EXTENSION 1": (100.19, 99.28), "MARKING ON THE FLY": (46.25, 99.03), "2. SCANHEAD": (53.44, 89.15),
                   "LASER EXTENSION": (141.63, 90.03), "EXTENSION 2": (144.63, 98.78), "J1": (122.37, 65.53),
                   "J401": (62.19, 58.78), "X5": (37.8, 35.6)}          # label: (u of the center, v of the base)
EARLIER_CHIPS = {                                                      # label: (u0, u1, v0, v1)
    "U600 Cyclone IV E (BGA)": (73.0, 90.4, 49.1, 66.3), "U5 TI DSP (LQFP-144)": (105.3, 127.6, 40.7, 62.3),
    "U2 (LQFP)": (79.9, 101.0, 14.1, 37.0), "U401": (65.5, 77.4, 9.6, 22.1), "U209": (72.1, 85.5, 86.1, 96.7),
    "U210": (92.4, 105.4, 86.1, 96.7), "U23": (124.0, 137.5, 72.1, 83.3), "U208": (111.0, 119.7, 89.2, 96.1),
    "U12a": (32.1, 40.2, 75.4, 87.7), "U12b": (41.7, 49.8, 75.4, 87.7), "U14": (51.7, 63.6, 77.3, 85.9),
    "U215": (17.5, 30.2, 61.6, 70.3), "U9": (14.4, 25.8, 48.0, 56.0), "U13": (17.5, 30.1, 95.8, 102.6)}

def _card_to_3d(u, z, x=X_COMPONENT):
    return np.array([x, Y_END + u, z], float)


def homography(src, dst):
    """DLT with Hartley normalization: dst ~ H src (both N x 2)."""
    src, dst = np.asarray(src, float), np.asarray(dst, float)

    def norm(p):
        c = p.mean(0)
        s = np.sqrt(2) / np.mean(np.linalg.norm(p - c, axis=1))
        T = np.array([[s, 0, -s * c[0]], [0, s, -s * c[1]], [0, 0, 1]])
        return T, (np.c_[p, np.ones(len(p))] @ T.T)
    Ts, ps = norm(src)
    Td, pd = norm(dst)
    A = []
    for (x, y, w), (u, v, t) in zip(ps, pd):
        A.append([0, 0, 0, -t * x, -t * y, -t * w, v * x, v * y, v * w])
        A.append([t * x, t * y, t * w, 0, 0, 0, -u * x, -u * y, -u * w])
    _, _, Vt = np.linalg.svd(np.array(A))
    Hn = Vt[-1].reshape(3, 3)
    H = np.linalg.inv(Td) @ Hn @ Ts
    return H / H[2, 2]


def apply(H, p):
    p = np.atleast_2d(np.asarray(p, float))
    q = np.c_[p, np.ones(len(p))] @ H.T
    return q[:, :2] / q[:, 2:3]


def focal_from_h(H, pp):
    """Zhang's two constraints on one plane's homography (image <- plane), principal point pp, square pixels."""
    T = np.array([[1, 0, -pp[0]], [0, 1, -pp[1]], [0, 0, 1.0]])
    h = T @ H
    h1, h2 = h[:, 0], h[:, 1]
    # with w = diag(1/f^2, 1/f^2, 1): h1' w h2 = 0 ; h1' w h1 = h2' w h2  -> linear in a = 1/f^2
    a1 = -(h1[2] * h2[2]) / (h1[0] * h2[0] + h1[1] * h2[1])
    a2 = -(h1[2] ** 2 - h2[2] ** 2) / ((h1[0] ** 2 + h1[1] ** 2) - (h2[0] ** 2 + h2[1] ** 2))
    fs = [1 / np.sqrt(a) for a in (a1, a2) if a > 0]
    return fs


def pose(H, f, pp):
    K = np.array([[f, 0, pp[0]], [0, f, pp[1]], [0, 0, 1.0]])
    M = np.linalg.inv(K) @ H
    lam = 2.0 / (np.linalg.norm(M[:, 0]) + np.linalg.norm(M[:, 1]))
    r1, r2, t = M[:, 0] * lam, M[:, 1] * lam, M[:, 2] * lam
    if t[2] < 0:
        r1, r2, t = -r1, -r2, -t
    R = np.c_[r1, r2, np.cross(r1, r2)]
    U, _, Vt = np.linalg.svd(R)
    return K, U @ Vt, t


def main():
    pp = (IMG_SIZE[0] / 2, IMG_SIZE[1] / 2)
    samples = edge_samples()
    H, stats = fit_h(samples)
    fs = focal_from_h(H, pp)
    f = float(np.mean(fs))
    K, R, t = pose(H, f, pp)
    Hi = np.linalg.inv(H)
    res = {}
    res["camera"] = dict(focal_px=round(f, 1), focal_px_from_each_constraint=[round(float(x), 1) for x in fs],
                         principal_point_px=pp, tilt_deg=round(float(np.degrees(np.arccos(abs(R[2, 2])))), 1),
                         distance_mm=round(float(np.linalg.norm(t)), 1))
    res["fit"] = stats
    mm = {}
    for n, (p, _q) in {**POINTS, **CHECKS}.items():
        a_ = apply(Hi, [p, np.add(p, (1, 0)), np.add(p, (0, 1))])
        mm[n] = float(np.mean([np.linalg.norm(a_[1] - a_[0]), np.linalg.norm(a_[2] - a_[0])]))
    res["mm_per_px"] = {n: round(v, 3) for n, v in mm.items()}
    chk = {}
    for n, (p, q) in CHECKS.items():
        d = apply(H, [q])[0] - np.array(p)
        chk[n] = dict(px=round(float(np.linalg.norm(d)), 2), mm=round(float(np.linalg.norm(d)) * mm[n], 2))
    res["check_points"] = chk
    res["check_rms_px"] = round(float(np.sqrt(np.mean([v["px"] ** 2 for v in chk.values()]))), 2)
    res["holes_at_uz"] = {n: [round(float(x), 1) for x in apply(Hi, [p])[0]] for n, p in HOLES.items()}
    # D-subs: rays through the posts' front ends and rear nuts, cut with the plane x = X_DSUB (card frame). The
    # plane-to-camera transform: card 3D (x, y, z) -> plane coords: u = y - Y_END, z = z, offset x - X_COMPONENT
    # along the plane's normal. Build the camera in card 3D coordinates.
    # plane basis in card 3D: e_u = (0, 1, 0), e_z = (0, 0, 1), origin (X_COMPONENT, Y_END, 0); normal n = e_u x e_z
    o = np.array([X_COMPONENT, Y_END, 0.0])
    Bm = np.c_[[0, 1, 0], [0, 0, 1], np.cross([0, 1, 0], [0, 0, 1])]   # columns: e_u, e_z, n (= +x)
    Rc = R @ Bm.T                                                       # camera <- card 3D (rotation)
    tc = t - Rc @ o
    C = -Rc.T @ tc                                                      # camera center in card 3D
    Kinv = np.linalg.inv(K)

    def cut_x(p, x0):
        d = Rc.T @ (Kinv @ np.array([p[0], p[1], 1.0]))
        s = (x0 - C[0]) / d[0]
        return C + s * d
    posts = {}
    for n, (front, rear) in POSTS.items():
        a, b = cut_x(front, X_DSUB), cut_x(rear, X_DSUB)
        posts[n] = dict(front_yz=[round(float(a[1]), 1), round(float(a[2]), 2)],
                        rear_yz=[round(float(b[1]), 1), round(float(b[2]), 2)],
                        z=round(float((a[2] + b[2]) / 2), 2))
    z25 = [posts[k]["z"] for k in posts if k.startswith("DB-25")]
    z9 = [posts[k]["z"] for k in posts if k.startswith("DE-9")]
    res["dsubs"] = dict(posts=posts,
                        db25=dict(center_z=round(float(np.mean(z25)), 2), spacing=round(float(abs(z25[0] - z25[1])), 2),
                                  spacing_standard=47.04),
                        de9=dict(center_z=round(float(np.mean(z9)), 2), spacing=round(float(abs(z9[0] - z9[1])), 2),
                                 spacing_standard=24.99))
    # the earlier read carried onto the CEM datums (EARLIER_*: c5ba7b9a's catalog, before the carried values
    # replaced it)
    # its homography: the same top corners; the tips' corners where this fit puts the tab's physical corners
    tab_l = apply(H, [(CEM["A"] - CEM["before"], CEM["tips"])])[0]
    tab_r = apply(H, [(CEM["A"] + CEM["after"], CEM["tips"])])[0]
    tl = apply(H, [(0.0, CEM["H"])])[0]
    tr = apply(H, [(CEM["length"], CEM["H"])])[0]
    px_old = np.array([tl, tr, tab_l, tab_r])
    uz_old = np.array([(0.0, CEM["H"]), (CEM["length"], CEM["H"]), (OLD_TIPS[0], CEM["tips"]), (OLD_TIPS[1], CEM["tips"])])
    H_old = homography(uz_old, px_old)
    T = Hi @ H_old                                                      # old (u, v) -> new (u, z)

    def carry(u, v):
        q = apply(T, [(u, v)])[0]
        return round(float(q[0]), 2), round(float(q[1]), 2)
    hdr = {}
    for label, (uc, vlow) in EARLIER_HEADERS.items():
        nu, nv = carry(uc, vlow)
        hdr[label] = dict(old=(uc, vlow), new=(nu, nv), shift=round(float(np.hypot(nu - uc, nv - vlow)), 2))
    chips = {}
    for label, (u0, u1, v0, v1) in EARLIER_CHIPS.items():
        a, b = carry(u0, v0), carry(u1, v1)
        chips[label] = dict(old=(u0, u1, v0, v1), new=(a[0], b[0], a[1], b[1]))
    res["headers_carried"] = hdr
    res["chips_carried"] = chips
    res["carry_max_shift_mm"] = round(max(v["shift"] for v in hdr.values()), 2)
    # silhouette: the model's PCB outline (CEM outline, 161 long) projected, against the photo's board pixels
    try:
        res["silhouette"] = silhouette(H)
    except FileNotFoundError as e:
        res["silhouette"] = f"skipped: {e}"
    res["H_image_from_plane"] = [[float(x) for x in r] for r in H]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k not in ("chips_carried", "H_image_from_plane")}, indent=1))
    return res


def edge_samples():
    """Edge points read off the photo: (image px array, kind, value) per EDGES entry, and the POINTS."""
    import cv2                                                          # noqa: PLC0415
    im = cv2.imread(str(photo()))
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    Hh, S, V = [hsv[..., i].astype(int) for i in range(3)]
    bg = (V > 200) & (S < 30)
    green = (Hh > 35) & (Hh < 95) & (S > 50) & (V > 35)
    gold = (Hh > 12) & (Hh < 35) & (S > 70) & (V > 110)
    out = {}
    top = [(x, 180 + np.where(~bg[180:300, x])[0][0]) for x in range(262, 790, 4) if (~bg[180:300, x]).any()]
    right = [(780 + np.where(~bg[y, 780:870])[0][-1], y) for y in range(214, 345, 3) if (~bg[y, 780:870]).any()]
    main = [(x, 540 + np.where(green[540:700, x])[0][-1] + 0.5) for x in range(505, 776, 5) if green[540:700, x].any()]
    block = [(x, 600 + np.where(green[600:700, x])[0][-1] + 0.5) for x in range(236, 289, 4) if green[600:700, x].any()]
    pads = [(x, 620 + np.where(gold[620:690, x])[0][-1] + 0.5) for x in range(418, 496) if gold[620:690, x].sum() > 3]
    for (name, pts) in zip(EDGES, (top, right, main, block, pads)):
        out[name] = _clean(np.array(pts, float), EDGES[name][0])
    return out


def _clean(p, kind):
    """Drop outliers from a sampled edge: 3 passes of a line fit, residuals over 2 px out."""
    a, b = (0, 1) if kind == "z" else (1, 0)                           # fit b-coordinate as a line in a
    for _ in range(3):
        A = np.c_[p[:, a], np.ones(len(p))]
        c, *_ = np.linalg.lstsq(A, p[:, b], rcond=None)
        r = p[:, b] - A @ c
        p = p[np.abs(r) < 2.0]
    return p


def fit_h(samples):
    """H (image <- card plane) by least squares: edge samples land on their lines, points on their places (mm)."""
    from scipy.optimize import least_squares                           # noqa: PLC0415
    pn = list(POINTS)
    H0 = homography([POINTS[n][1] for n in pn] + [(CEM["length"], CEM["H"])],
                    [POINTS[n][0] for n in pn] + [_corner(samples)])
    w_pt = 1.0 / 0.25                                                   # a point's +-1 px is about +-0.25 mm

    def resid(h):
        Hm = np.append(h, 1.0).reshape(3, 3)
        Hinv = np.linalg.inv(Hm)
        r = []
        for name, p in samples.items():
            kind, val = EDGES[name]
            q = apply(Hinv, p)
            r.append((q[:, 0] if kind == "u" else q[:, 1]) - val)
        for n in pn:
            q = apply(Hinv, [POINTS[n][0]])[0]
            r.append(w_pt * 0.25 * (q - np.array(POINTS[n][1])) / 1.0)
        return np.concatenate([np.ravel(x) for x in r])
    sol = least_squares(resid, (H0 / H0[2, 2]).ravel()[:8], x_scale="jac")
    H = np.append(sol.x, 1.0).reshape(3, 3)
    Hinv = np.linalg.inv(H)
    stats = {}
    for name, p in samples.items():
        kind, val = EDGES[name]
        q = apply(Hinv, p)
        d = (q[:, 0] if kind == "u" else q[:, 1]) - val
        # the same in px: the model line's points projected, distance to the sampled points
        stats[name] = dict(n=int(len(p)), rms_mm=round(float(np.sqrt(np.mean(d ** 2))), 3),
                           max_mm=round(float(np.abs(d).max()), 3))
    for n in pn:
        d = apply(H, [POINTS[n][1]])[0] - np.array(POINTS[n][0])
        stats[n] = dict(px=round(float(np.linalg.norm(d)), 2))
    allp = np.concatenate([apply(H, apply(Hinv, p)) - p for p in samples.values()])
    # reprojection: each edge sample's distance to the model line, in px
    px = []
    for name, p in samples.items():
        kind, val = EDGES[name]
        q = apply(Hinv, p)
        q[:, 0 if kind == "u" else 1] = val
        px.append(np.linalg.norm(apply(H, q) - p, axis=1))
    px = np.concatenate(px)
    stats["all edge samples"] = dict(n=int(len(px)), rms_px=round(float(np.sqrt(np.mean(px ** 2))), 2),
                                     p95_px=round(float(np.percentile(px, 95)), 2), max_px=round(float(px.max()), 2))
    del allp
    return H, stats


def _corner(samples):
    """The top edge's and the far end's lines intersected (px)."""
    t = samples["top edge (z 106.65)"]
    r = samples["far end (u 161)"]
    a, b = np.polyfit(t[:, 0], t[:, 1], 1)
    c, d = np.polyfit(r[:, 1], r[:, 0], 1)
    y = (a * d + b) / (1 - a * c)
    return (c * y + d, y)


def outline_uz():
    """The card's outline in (u, z) per the CEM (Fig. 6-1, 5-3) at the RTC4's 161 length: the bracket end's block
    (u 0-15.00) down to z 0, the main edge at z 8.25, the PCI blocker (u 33.35-41.35) down to z 0, the x1 tab
    (u 45.00-65.30) down to the tips (z -4.50) with its key (u 56.20-58.10) cut 8.40 up from them."""
    A, b, a = CEM["A"], CEM["before"], CEM["after"]
    tips = CEM["tips"]
    key = (A - 0.95, A + 0.95)
    return [(0.0, CEM["H"]), (0.0, 0.0), (15.0, 0.0), (15.0, 8.25), (33.35, 8.25), (33.35, 0.0), (41.35, 0.0),
            (41.35, 7.25), (A - b, 7.25), (A - b, tips + 0.5), (A - b + 0.5, tips), (key[0], tips), (key[0], tips + 8.40),
            (key[1], tips + 8.40), (key[1], tips), (A + a - 0.5, tips), (A + a, tips + 0.5), (A + a, 8.25),
            (CEM["length"], 8.25), (CEM["length"], CEM["H"])]


def photo():
    """The data sheet's photo, extracted from the PDF (fetched and checked by sources.py) into /tmp."""
    from vendor.electronics.fit.sources import DIR, fetch                # noqa: PLC0415
    p = DIR / "rtc4_datasheet_photo.png"
    if not p.exists():
        import pymupdf                                                  # noqa: PLC0415
        d = pymupdf.open(str(fetch("rtc4_datasheet")))
        pix = pymupdf.Pixmap(d, 47)
        if (pix.width, pix.height) != IMG_SIZE:
            raise RuntimeError("the data sheet's photo is not the 1328 x 887 one this fit read")
        pix.save(str(p))
    return p


def silhouette(H):
    import cv2                                                          # noqa: PLC0415
    im = cv2.imread(str(photo()))
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    S, V = hsv[..., 1].astype(int), hsv[..., 2].astype(int)
    board = ~((V > 200) & (S < 30))                                     # not the white background
    poly = apply(H, outline_uz())
    model = np.zeros(board.shape, np.uint8)
    cv2.fillPoly(model, [np.round(poly * 8).astype(np.int32)], 1, shift=3)
    # scored only where the photo can tell: off the Ethernet board (x > 770 and y > 330), off the bracket (the
    # band left of the card's end: x < the end line + 6 px), and off the shadow under the bottom edge (below the
    # model's lowest edge + 3 px there is grey shadow, not board)
    yy, xx = np.mgrid[0:board.shape[0], 0:board.shape[1]]
    end = apply(H, [(0.0, CEM["H"]), (0.0, -20.0)])
    xe = end[0, 0] + (yy - end[0, 1]) * (end[1, 0] - end[0, 0]) / (end[1, 1] - end[0, 1])
    valid = ~((xx > 770) & (yy > 330)) & (xx > xe + 6)
    bot = apply(H, [(15.0, 0.0), (160.0, 8.25)])
    yb = bot[0, 1] + (xx - bot[0, 0]) * (bot[1, 1] - bot[0, 1]) / (bot[1, 0] - bot[0, 0])
    valid &= ~((yy > yb + 3) & (model == 0))
    valid &= (yy > 150) & (yy < 720)
    m, b = model.astype(bool) & valid, board & valid
    inter, union = (m & b).sum(), (m | b).sum()
    over = im.copy()
    over[(m & ~b)] = (0, 0, 255)
    over[(b & ~m) & (yy < 720)] = (255, 0, 0)
    cv2.polylines(over, [np.round(poly).astype(np.int32)], True, (0, 255, 255), 1)
    cv2.imwrite("/tmp/rtc4_photo_overlay.png", over)
    return dict(iou=round(float(inter / union), 4), model_px=int(m.sum()), photo_px=int(b.sum()),
                note="the card's own outline; the Ethernet board's area, the bracket's band and the shadow masked")


if __name__ == "__main__":
    main()
