"""The KT-CP0013 cartridge's leads measured off LulzBot's product photo (#363, fidelity wave 2, child 8 of 8).

LulzBot's listing (https://buy.lulzbot.com/products/24v-50w-heater-cartridge-215mm) gives the cartridge as Ø6 x 20
with 215 mm leads and 22-24 AWG pins, but not the leads' diameters. Its second photo shows the cartridge and both leads
flat on a white ground. This scales the photo from the body's Ø6 and measures, along each lead's centerline, the
width of the outer sleeve next to the cartridge, of the braided lead after it, and of the heat-shrink behind the pin.

  scale     the body's silhouette square to its axis (50 % crossings between the ground and the steel, averaged over
            the body's middle); its length along the axis is not used for the scale, because the body is tilted out
            of the picture's plane (its 20 mm comes out shorter: the tilt is reported)
  widths    the leads' mask (dark, closed, holes filled), its skeleton, the path from the body's end to each lead's tip,
            and twice the distance to the mask's edge along it (median over each section)

The photo is LulzBot's and is not committed: it is fetched to /tmp/mp-photos and its sha256 checked.

    python fit_leads.py          # prints the fit (px and mm, with one standard uncertainty)
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import urllib.request

import numpy as np

URL = "https://cdn.shopify.com/s/files/1/0872/6514/9242/files/kt-cp0013-b-19183.jpg?v=1740615663"
SHA256 = "507a6b92f62cbb92b6e06b9aa835fc513b6317c2177f299fd9a6401f025c6fbf"   # 42,221 bytes, read 2026-12-11
DEST = pathlib.Path("/tmp/mp-photos")
BODY = (6.0, 20.0)                      # the listing's Ø and length (mm)


def fetch():
    DEST.mkdir(parents=True, exist_ok=True)
    p = DEST / "kt-cp0013-b-19183.jpg"
    if not p.exists():
        req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            p.write_bytes(r.read())
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    if h != SHA256:
        raise SystemExit(f"{p.name}: sha256 {h} is not the one read on 2026-12-11")
    return p


def _cross(t, v, lo, hi):
    """where v first crosses (lo + hi) / 2, interpolated, scanning t in order"""
    m = (lo + hi) / 2
    for i in range(len(v) - 1):
        if (v[i] - m) * (v[i + 1] - m) <= 0 and v[i] != v[i + 1]:
            return t[i] + (m - v[i]) / (v[i + 1] - v[i]) * (t[i + 1] - t[i])
    return None


def body(g):
    """the steel body's axis (PCA of its grey pixels near the photo's right edge), width and length in px"""
    import cv2
    from scipy.ndimage import map_coordinates
    x0, y0, x1, y1 = 1250, 740, 1500, 940
    c = g[y0:y1, x0:x1]
    m = (c < 238) & ~(c < 70)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
    m = lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    ys, xs = np.nonzero(m)
    P = np.c_[xs + x0, ys + y0].astype(float)
    mu = P.mean(0)
    _, _, vt = np.linalg.svd(P - mu, full_matrices=False)
    ax, nr = vt[0] * np.sign(vt[0][0]), vt[1]
    # along the axis: the mean across +-15 px; the steel is bright, the lead dark, the ground white
    ss = np.arange(-140.0, 160.0, 0.5)
    prof = np.array([map_coordinates(g, [(mu + s * ax + np.outer(np.arange(-15, 16), nr))[:, 1],
                                         (mu + s * ax + np.outer(np.arange(-15, 16), nr))[:, 0]], order=1).mean()
                     for s in ss])
    steel = float(np.median(prof[(ss > -40) & (ss < 60)]))
    lead = float(np.median(prof[ss < -100]))
    s0 = _cross(ss, prof, lead, steel)                                   # the lead's end into the steel
    k1 = int(np.argmax(ss > 60))
    s1 = _cross(ss[k1:], prof[k1:], steel, 255.0)                        # the closed end, to the ground
    # across the axis, averaged over the body's middle (s -40 .. 60): the silhouette's 50 % crossings
    tt = np.arange(-60.0, 60.25, 0.25)
    rows = []
    for s in np.arange(-40.0, 60.5, 1.0):
        pts = mu + s * ax + np.outer(tt, nr)
        rows.append(map_coordinates(g, [pts[:, 1], pts[:, 0]], order=1))
    across = np.mean(rows, axis=0)
    inner = float(np.median(across[np.abs(tt) < 12]))
    e1 = _cross(tt, across, 255.0, inner)
    e2 = -_cross(-tt[::-1], across[::-1], 255.0, inner)
    # the spread of the per-row widths (one per s) is the width's uncertainty
    w_rows = []
    for v in rows:
        a, b = _cross(tt, v, 255.0, inner), _cross(-tt[::-1], v[::-1], 255.0, inner)
        if a is not None and b is not None:
            w_rows.append(-b - a)
    return dict(mu=mu, ax=ax, nr=nr, s_lead_end=s0, s_closed_end=s1, width_px=e2 - e1,
                width_px_sd=float(np.std(w_rows)), length_px=s1 - s0, edges=(e1, e2))


def leads(g, b):
    """each lead's width along its centerline, from the body's end to its tip"""
    import cv2
    import networkx as nx
    from scipy.ndimage import binary_fill_holes, distance_transform_edt, median_filter
    from skimage.morphology import skeletonize
    fg = (g < 170).astype(np.uint8)
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    fg = binary_fill_holes(fg)
    n, lab, st, _ = cv2.connectedComponentsWithStats(fg.astype(np.uint8), 8)
    m = lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    dt = distance_transform_edt(m)
    ys, xs = np.nonzero(skeletonize(m))
    pts = set(zip(xs.tolist(), ys.tolist()))
    G = nx.Graph()
    for (x, y) in pts:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if (dx or dy) and (x + dx, y + dy) in pts:
                    G.add_edge((x, y), (x + dx, y + dy), weight=math.hypot(dx, dy))
    start = b["mu"] + b["s_lead_end"] * b["ax"]
    near = min(G.nodes, key=lambda q: math.hypot(q[0] - start[0], q[1] - start[1]))
    tips = [q for q in G.nodes if G.degree(q) == 1 and q[0] < 250]
    out = []
    for tip in tips:
        path = np.array(nx.shortest_path(G, near, tip, weight="weight"))
        s = np.r_[0.0, np.cumsum(np.hypot(*np.diff(path, axis=0).T))]
        w = median_filter(np.array([2 * dt[y, x] for x, y in path]), 41)
        out.append(dict(tip=tip, s=s, w=w))
    # the two leads: the tips with the longest and the shortest paths on either side (upper, lower)
    out.sort(key=lambda d: d["tip"][1])
    return [out[0], out[-1]]


def main():
    import cv2
    g = cv2.imread(str(fetch()), 0).astype(float)
    b = body(g)
    k = b["width_px"] / BODY[0]                                       # px per mm
    u_k = k * math.hypot(b["width_px_sd"], 1.0) / b["width_px"]       # + 1 px for the soft lower edge
    tilt = math.degrees(math.acos(min(1.0, b["length_px"] / k / BODY[1])))
    res = dict(photo=URL, sha256=SHA256,
               body=dict(width_px=round(b["width_px"], 1), width_px_sd=round(b["width_px_sd"], 2),
                         length_px=round(b["length_px"], 1), px_per_mm=round(k, 3), px_per_mm_u=round(u_k, 3),
                         length_mm_at_that_scale=round(b["length_px"] / k, 2), tilt_deg=round(tilt, 1)))
    secs = dict(sleeve=(24.0, 36.0), braid=(15.0, 21.0))
    for i, L in enumerate(leads(g, b)):
        s, w = L["s"], L["w"]
        d = {}
        for name, (lo, hi) in secs.items():
            sel = (w >= lo) & (w <= hi)
            if name == "sleeve":
                sel &= (s > 60) & (s < 500)            # past the first 60 px, where the two sleeves touch
            if name == "braid":
                sel &= (s > 450) & (s < s[-1] - 150)
            px = float(np.median(w[sel]))
            u_px = float(np.std(w[sel])) + 0.5
            d[name] = dict(px=round(px, 1), mm=round(px / k, 2), u_mm=round(math.hypot(u_px / k, px / k * u_k / k), 2))
        # the sleeve's end: the first place past 150 px where the width stays under 23 px for 30 px
        under = w < 23.0
        j = next(j for j in range(len(s)) if s[j] > 150 and under[j:j + 30].all())
        d["sleeve_len"] = dict(px=round(float(s[j]), 1), mm=round(float(s[j]) / k, 1))
        d["dark_len_mm"] = round(float(s[-1]) / k, 1)
        res[f"lead_{i}"] = d
    print(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    main()
