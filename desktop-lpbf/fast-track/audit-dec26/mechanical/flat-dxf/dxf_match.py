"""For the single-layer flat pieces on the Jan 4 list: match the DXF's circles to the fab piece's face holes under
the 8 rotations and mirrors of the outline, keep the best, and list what does not match.
Usage: dxf_match.py <fast-track dir> > dxf_match.json"""
import sys, json, math, itertools
import ezdxf
ft = sys.argv[1]
pieces = json.load(open(f"{ft}/fab/out/pieces.json")); pieces = pieces.get("pieces", pieces)
pieces = {p["pid"]: p for p in (pieces if isinstance(pieces, list) else pieces.values())}
PIDS = ["MK-01", "MK-09a", "MK-09d", "MK-09f", "MK-09e", "MK-02c", "MK-02e", "MK-15a", "MK-18b", "MK-08d", "MK-28d"]

def dxf_read(f):
    msp = ezdxf.readfile(f).modelspace(); xs, ys, circ = [], [], []
    for e in msp:
        t = e.dxftype()
        if t == "CIRCLE": circ.append((e.dxf.center.x, e.dxf.center.y, 2 * e.dxf.radius))
        elif t == "LINE": xs += [e.dxf.start.x, e.dxf.end.x]; ys += [e.dxf.start.y, e.dxf.end.y]
        elif t == "LWPOLYLINE":
            for p in e.get_points("xy"): xs.append(p[0]); ys.append(p[1])
        elif t == "ARC":
            a0, a1 = math.radians(e.dxf.start_angle), math.radians(e.dxf.end_angle)
            if a1 < a0: a1 += 2 * math.pi
            for k in range(25):
                a = a0 + (a1 - a0) * k / 24
                xs.append(e.dxf.center.x + e.dxf.radius * math.cos(a)); ys.append(e.dxf.center.y + e.dxf.radius * math.sin(a))
    if not xs:
        for x, y, d in circ: xs += [x - d / 2, x + d / 2]; ys += [y - d / 2, y + d / 2]
    return circ, (min(xs), min(ys), max(xs), max(ys))

out = {}
for pid in PIDS:
    p = pieces[pid]; f = f"{ft}/flat/out/dxf/{pid}.dxf"
    circ, b = dxf_read(f)
    W, H = b[2] - b[0], b[3] - b[1]
    c0 = [(x - b[0], y - b[1], d) for x, y, d in circ]                    # DXF circles from its lower-left corner
    bb = p["bbox"]
    # the fab piece's plate plane: the two largest extents; holes along the third axis
    ext = [bb[1] - bb[0], bb[3] - bb[2], bb[5] - bb[4]]
    thin = ext.index(min(ext)); ax = [i for i in range(3) if i != thin]
    fab = []
    for h in p.get("holes", []):
        if h.get("axis", "")[-1:] != "xyz"[thin]: continue
        for pt in h["pts"]:
            fab.append((pt[ax[0]] - bb[2 * ax[0]], pt[ax[1]] - bb[2 * ax[1]], h["id"], h["size"], h["kind"]))
    fw, fh = ext[ax[0]], ext[ax[1]]
    best = None
    for swap, mx, my in itertools.product((0, 1), (0, 1), (0, 1)):
        pts = []
        for x, y, hid, size, kind in fab:
            u, v, w_, h_ = (y, x, fh, fw) if swap else (x, y, fw, fh)
            if mx: u = w_ - u
            if my: v = h_ - v
            pts.append((u, v, hid, size, kind))
        w_, h_ = (fh, fw) if swap else (fw, fh)
        hit = [(q, min(c0, key=lambda c: math.hypot(c[0] - q[0], c[1] - q[1]))) for q in pts] if c0 else []
        n = sum(1 for q, c in hit if math.hypot(c[0] - q[0], c[1] - q[1]) <= 0.3)
        score = (n, -abs(w_ - W) - abs(h_ - H))
        if best is None or score > best[0]:
            best = (score, dict(swap=swap, mx=mx, my=my), pts, hit, (w_, h_))
    _, tf, pts, hit, (w_, h_) = best
    miss = [dict(hole=q[2], size=q[3], kind=q[4], fab_at=[round(q[0], 2), round(q[1], 2)], nearest_dxf=[round(c[0], 2), round(c[1], 2), round(c[2], 2)],
                 off_mm=round(math.hypot(c[0] - q[0], c[1] - q[1]), 2)) for q, c in hit if math.hypot(c[0] - q[0], c[1] - q[1]) > 0.3]
    used = {(round(c[0], 2), round(c[1], 2)) for q, c in hit if math.hypot(c[0] - q[0], c[1] - q[1]) <= 0.3}
    extra = [dict(d=round(d, 2), at=[round(x, 2), round(y, 2)]) for x, y, d in c0 if (round(x, 2), round(y, 2)) not in used]
    out[pid] = dict(dxf_size=[round(W, 2), round(H, 2)], fab_size=[round(w_, 2), round(h_, 2)], fab_thickness=round(min(ext), 2),
                    transform=tf, fab_face_holes=len(pts), matched=len(pts) - len(miss), fab_holes_not_in_dxf=miss, dxf_circles_not_in_fab=extra,
                    fab_holes_on_other_faces=[dict(hole=h["id"], n=h["n"], size=h["size"], axis=h.get("axis"), what=h["callout"][:90]) for h in p.get("holes", []) if h.get("axis", "")[-1:] != "xyz"[thin]])
json.dump(out, sys.stdout, indent=1)
