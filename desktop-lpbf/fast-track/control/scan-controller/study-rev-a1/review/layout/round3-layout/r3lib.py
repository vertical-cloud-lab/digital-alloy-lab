"""Helpers for build_round3.py: board edits with KiCad's pcbnew, one net's connectivity, and a small maze router.

The router is an A* search on a 0.05 mm grid over F.Cu, In2.Cu and B.Cu (In1.Cu is the ground plane: vias pass through
it, tracks never use it). Copper that is already on the board is fixed: it is rasterized by net and never moved. The
clearances are round 2's net-class values (0.15 mm, 0.2 mm to an RS-422 net, 0.6 mm to the 24 V entry nets) plus a
margin, tracks are 0.2 mm (0.4 mm for +3V3, 0.3 mm for ground stubs), vias are 0.6/0.3 mm, and a new via's hole stays
0.25 mm or more from every SMD pad (round 2's .kicad_dru rule asks for 0.10 mm). Rule areas (the isolation barriers, the
edge bands and the notch) are closed on every layer. The build script can ask for more room between named nets (APART:
0.5 mm copper to copper on the same layer), and every new via stays 0.5 mm from another net's test point pad (TP_GAP).
"""
import heapq
import math

import numpy as np
import pcbnew
from matplotlib.path import Path as MplPath
from scipy import ndimage

MM, mm = pcbnew.FromMM, pcbnew.ToMM
R = 0.05                         # grid, mm
LAYERS = ["F.Cu", "In2.Cu", "B.Cu"]
ALL_CU = ["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"]
LID = {"F.Cu": pcbnew.F_Cu, "In1.Cu": pcbnew.In1_Cu, "In2.Cu": pcbnew.In2_Cu, "B.Cu": pcbnew.B_Cu}
SLACK = 0.06                     # margin on top of every clearance, mm (covers the grid's rounding)
VIA_D, VIA_DRILL = 0.6, 0.3
VIA_PAD_GAP = 0.25               # new via hole to SMD pad edge, mm
NEAR = 0.30                      # a track closer than clearance + NEAR to other copper costs NEAR_COST per cell more
NEAR_COST = 1.0
APART = {}                       # net -> nets its new copper stays APART_GAP away from on the same layer (set by the build)
APART_GAP = 0.5                  # mm, copper to copper
APART_FREE = {}                  # net -> [(x, y, radius)]: where its tracks (not vias) may come closer, down to the rule
TP_GAP = 0.5                     # a new via stays this far (copper to copper) from another net's test point pad
ENTRY = {"+24V_IN", "+24V_F", "+24V", "BUCK_SW"}
RS422 = {"CLK_N", "CLK_P", "SYNC_N", "SYNC_P", "X_N", "X_P", "Y_N", "Y_P", "Z_N", "Z_P", "ST_N", "ST_P"}


def V(x, y):
    return pcbnew.VECTOR2I(MM(x), MM(y))


def xy_of(p):
    return (round(mm(p.x), 4), round(mm(p.y), 4))


def pt_seg(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L2))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


# ------------------------------------------------------------------------------------------------ board items
def pad_of(board, name):
    ref, num = name.split(".")
    fp = board.FindFootprintByReference(ref)
    if fp is None:
        raise SystemExit(f"no footprint {ref}")
    for p in fp.Pads():
        if p.GetNumber() == num:
            return p
    raise SystemExit(f"no pad {name}")


def tracks_of(board, net=None):
    for t in board.GetTracks():
        if net is None or t.GetNetname() == net:
            yield t


def is_via(t):
    return t.GetClass() == "PCB_VIA"


def describe(board, t):
    if is_via(t):
        return {"kind": "via", "net": t.GetNetname(), "pos": xy_of(t.GetPosition())}
    return {"kind": "track", "net": t.GetNetname(), "layer": board.GetLayerName(t.GetLayer()),
            "start": xy_of(t.GetStart()), "end": xy_of(t.GetEnd()), "width": round(mm(t.GetWidth()), 4)}


def find_track(board, layer, a, b, net=None, tol=0.003):
    for t in board.GetTracks():
        if is_via(t) or board.GetLayerName(t.GetLayer()) != layer or (net and t.GetNetname() != net):
            continue
        s, e = xy_of(t.GetStart()), xy_of(t.GetEnd())
        if (math.dist(s, a) < tol and math.dist(e, b) < tol) or (math.dist(s, b) < tol and math.dist(e, a) < tol):
            return t
    raise SystemExit(f"no track on {layer} from {a} to {b}")


def find_via(board, x, y, tol=0.003):
    for t in board.GetTracks():
        if is_via(t) and math.dist(xy_of(t.GetPosition()), (x, y)) < tol:
            return t
    raise SystemExit(f"no via at {(x, y)}")


def new_track(board, net, layer, a, b, w):
    t = pcbnew.PCB_TRACK(board)
    t.SetStart(V(*a))
    t.SetEnd(V(*b))
    t.SetWidth(MM(w))
    t.SetLayer(LID[layer])
    t.SetNet(board.FindNet(net))
    board.Add(t)
    return t


def new_via(board, net, x, y, template):
    """A via like round 2's (0.6/0.3 mm, through, same tenting): a copy of an existing one."""
    v = pcbnew.Cast_to_PCB_VIA(template.Duplicate())
    v.SetPosition(V(x, y))
    v.SetNet(board.FindNet(net))
    v.SetLocked(False)
    board.Add(v)
    return v


def net_items(board, net):
    items = []
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            if pad.GetNetname() == net:
                items.append({"kind": "pad", "name": f"{fp.GetReference()}.{pad.GetNumber()}", "xy": xy_of(pad.GetPosition()),
                              "layers": [L for L in ALL_CU if pad.IsOnLayer(LID[L])], "obj": pad})
    for t in board.GetTracks():
        if t.GetNetname() != net:
            continue
        if is_via(t):
            items.append({"kind": "via", "xy": xy_of(t.GetPosition()), "layers": ALL_CU,
                          "r": mm(t.GetWidth(pcbnew.F_Cu)) / 2, "obj": t})
        else:
            items.append({"kind": "track", "a": xy_of(t.GetStart()), "b": xy_of(t.GetEnd()),
                          "layers": [board.GetLayerName(t.GetLayer())], "w": mm(t.GetWidth()), "obj": t})
    return items


def touch(i, j):
    if not set(i["layers"]) & set(j["layers"]):
        return False
    ki, kj = i["kind"], j["kind"]
    e = 2e-4
    if ki == "track" and kj == "track":
        return any(pt_seg(p, j["a"], j["b"]) <= j["w"] / 2 + e for p in (i["a"], i["b"])) or \
            any(pt_seg(p, i["a"], i["b"]) <= i["w"] / 2 + e for p in (j["a"], j["b"]))
    if ki == "track" and kj == "via":
        return any(math.dist(p, j["xy"]) <= j["r"] + e for p in (i["a"], i["b"])) or \
            pt_seg(j["xy"], i["a"], i["b"]) <= i["w"] / 2 + e
    if ki == "track" and kj == "pad":
        return any(j["obj"].HitTest(V(*p), MM(0.002)) for p in (i["a"], i["b"])) or \
            pt_seg(j["xy"], i["a"], i["b"]) <= i["w"] / 2 + e
    if ki == "via" and kj == "via":
        return math.dist(i["xy"], j["xy"]) < 1e-3
    if ki == "via" and kj == "pad":
        return j["obj"].HitTest(V(*i["xy"]), MM(0.002))
    if (ki, kj) in (("via", "track"), ("pad", "track"), ("pad", "via")):
        return touch(j, i)
    return False


def components(board, net):
    """Connected groups of one net's pads, tracks and vias (copper pours are not counted)."""
    items = net_items(board, net)
    parent = list(range(len(items)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    boxes = []
    for it in items:
        if it["kind"] == "track":
            xs, ys = (it["a"][0], it["b"][0]), (it["a"][1], it["b"][1])
            m = it["w"] / 2 + 0.01
        elif it["kind"] == "via":
            xs, ys, m = (it["xy"][0],) * 2, (it["xy"][1],) * 2, it["r"] + 0.01
        else:
            bb = it["obj"].GetBoundingBox()
            xs, ys, m = (mm(bb.GetLeft()), mm(bb.GetRight())), (mm(bb.GetTop()), mm(bb.GetBottom())), 0.01
        boxes.append((min(xs) - m, min(ys) - m, max(xs) + m, max(ys) + m))
    for a in range(len(items)):
        for b in range(a + 1, len(items)):
            A, B = boxes[a], boxes[b]
            if A[0] > B[2] or B[0] > A[2] or A[1] > B[3] or B[1] > A[3]:
                continue
            if find(a) != find(b) and touch(items[a], items[b]):
                parent[find(a)] = find(b)
    groups = {}
    for k, it in enumerate(items):
        groups.setdefault(find(k), []).append(it)
    return list(groups.values())


def component_of(groups, obj_name=None, pt=None):
    for g in groups:
        for it in g:
            if obj_name and it["kind"] == "pad" and it["name"] == obj_name:
                return g
            if pt and it["kind"] == "via" and math.dist(it["xy"], pt) < 0.003:
                return g
            if pt and it["kind"] == "track" and (math.dist(it["a"], pt) < 0.003 or math.dist(it["b"], pt) < 0.003):
                return g
    raise SystemExit(f"no component for {obj_name or pt}")


def anchors(items, step=R):
    """Exact points where a new track may end on these items: (layer, x, y)."""
    out = []
    for it in items:
        if it["kind"] in ("pad", "via"):
            out += [(L, it["xy"][0], it["xy"][1]) for L in it["layers"] if L in LAYERS]
        else:
            a, b = it["a"], it["b"]
            n = max(1, int(math.dist(a, b) / step))
            out += [(it["layers"][0], a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n + 1)]
    return out


# ------------------------------------------------------------------------------------------------ raster
def clearance_of(net):
    return 0.6 if net in ENTRY else 0.2 if net in RS422 else 0.15


class Grid:
    """Net-code rasters of a window of the board, one per copper layer, plus SMD pads, holes and rule areas."""

    def __init__(self, board, x0, y0, x1, y1):
        self.b = board
        self.x0, self.y0 = math.floor(x0 / R) * R, math.floor(y0 / R) * R
        self.W, self.H = int(round((x1 - self.x0) / R)) + 2, int(round((y1 - self.y0) / R)) + 2
        self.x1, self.y1 = self.x0 + (self.W - 1) * R, self.y0 + (self.H - 1) * R
        self.net = {L: np.zeros((self.H, self.W), dtype=np.int32) for L in ALL_CU}
        self.keep = np.zeros((self.H, self.W), dtype=bool)
        self.smd = np.zeros((self.H, self.W), dtype=bool)
        self.hole = np.zeros((self.H, self.W), dtype=bool)
        self.body = np.zeros((self.H, self.W), dtype=bool)        # courtyards of parts with 3 or more pads
        self.tp = np.zeros((self.H, self.W), dtype=np.int32)      # test point pads, by net code
        self.codes = {}
        self.yy, self.xx = np.mgrid[0:self.H, 0:self.W]
        self._cache = {}
        self.rasterize()

    def ij(self, x, y):
        return int(round((y - self.y0) / R)), int(round((x - self.x0) / R))

    def xy(self, i, j):
        return round(self.x0 + j * R, 4), round(self.y0 + i * R, 4)

    def code(self, name):
        if name not in self.codes:
            self.codes[name] = len(self.codes) + 1
        return self.codes[name]

    def _box(self, xa, ya, xb, yb):
        i0 = max(0, int(math.floor((ya - self.y0) / R)) - 1)
        i1 = min(self.H, int(math.ceil((yb - self.y0) / R)) + 2)
        j0 = max(0, int(math.floor((xa - self.x0) / R)) - 1)
        j1 = min(self.W, int(math.ceil((xb - self.x0) / R)) + 2)
        return i0, i1, j0, j1

    def disc(self, arr, x, y, r, val):
        i0, i1, j0, j1 = self._box(x - r, y - r, x + r, y + r)
        if i1 <= i0 or j1 <= j0:
            return
        X = self.x0 + self.xx[i0:i1, j0:j1] * R
        Y = self.y0 + self.yy[i0:i1, j0:j1] * R
        arr[i0:i1, j0:j1][(X - x) ** 2 + (Y - y) ** 2 <= (r + 0.036) ** 2] = val

    def seg(self, arr, a, b, w, val):
        (xa, ya), (xb, yb) = a, b
        h = w / 2
        i0, i1, j0, j1 = self._box(min(xa, xb) - h, min(ya, yb) - h, max(xa, xb) + h, max(ya, yb) + h)
        if i1 <= i0 or j1 <= j0:
            return
        X = self.x0 + self.xx[i0:i1, j0:j1] * R
        Y = self.y0 + self.yy[i0:i1, j0:j1] * R
        dx, dy = xb - xa, yb - ya
        L2 = dx * dx + dy * dy
        t = np.zeros_like(X) if L2 == 0 else np.clip(((X - xa) * dx + (Y - ya) * dy) / L2, 0, 1)
        arr[i0:i1, j0:j1][(X - xa - t * dx) ** 2 + (Y - ya - t * dy) ** 2 <= (h + 0.036) ** 2] = val

    def poly(self, arr, pts, val):
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        i0, i1, j0, j1 = self._box(min(xs), min(ys), max(xs), max(ys))
        if i1 <= i0 or j1 <= j0:
            return
        X = self.x0 + self.xx[i0:i1, j0:j1] * R
        Y = self.y0 + self.yy[i0:i1, j0:j1] * R
        P = np.column_stack([X.ravel(), Y.ravel()])
        path = MplPath(pts)
        m = path.contains_points(P, radius=0.036) | path.contains_points(P, radius=-0.036)
        arr[i0:i1, j0:j1][m.reshape(X.shape)] = val

    def rasterize(self):
        b = self.b
        for fp in b.GetFootprints():
            bb = fp.GetBoundingBox(False)
            if mm(bb.GetRight()) < self.x0 - 1 or mm(bb.GetLeft()) > self.x1 + 1 or mm(bb.GetBottom()) < self.y0 - 1 \
                    or mm(bb.GetTop()) > self.y1 + 1:
                continue
            if len(fp.Pads()) >= 3 and not fp.GetReference().startswith(("A", "J", "MH")):
                cb = fp.GetCourtyard(fp.GetLayer()).BBox()
                if cb.GetWidth() > 0:
                    i0, i1, j0, j1 = self._box(mm(cb.GetLeft()), mm(cb.GetTop()), mm(cb.GetRight()), mm(cb.GetBottom()))
                    self.body[i0:i1, j0:j1] = True
            for pad in fp.Pads():
                c = self.code(pad.GetNetname() or f"<no net {fp.GetReference()}.{pad.GetNumber()}>")
                is_smd = pad.GetAttribute() in (pcbnew.PAD_ATTRIB_SMD, pcbnew.PAD_ATTRIB_CONN)
                on = [L for L in ALL_CU if pad.IsOnLayer(LID[L])]
                for L in on:
                    ps = pcbnew.SHAPE_POLY_SET()
                    pad.TransformShapeToPolygon(ps, LID[L], 0, MM(0.005), pcbnew.ERROR_OUTSIDE)
                    for k in range(ps.OutlineCount()):
                        o = ps.COutline(k)
                        pts = [(mm(o.CPoint(n).x), mm(o.CPoint(n).y)) for n in range(o.PointCount())]
                        if len(pts) >= 3:
                            self.poly(self.net[L], pts, c)
                            if is_smd and L == "F.Cu":
                                self.poly(self.smd, pts, True)
                                if fp.GetReference().startswith("TP"):
                                    self.poly(self.tp, pts, c)
                if pad.GetDrillSize().x > 0:
                    p = pad.GetPosition()
                    r = max(mm(pad.GetDrillSize().x), mm(pad.GetDrillSize().y)) / 2
                    self.disc(self.hole, mm(p.x), mm(p.y), r, True)
                    if not on:                      # a hole with no copper: keep copper 0.25 mm away
                        for L in ALL_CU:
                            self.disc(self.net[L], mm(p.x), mm(p.y), r + 0.1, self.code("<npth>"))
        for t in b.GetTracks():
            c = self.code(t.GetNetname())
            if is_via(t):
                p = t.GetPosition()
                x, y = mm(p.x), mm(p.y)
                if x < self.x0 - 1 or x > self.x1 + 1 or y < self.y0 - 1 or y > self.y1 + 1:
                    continue
                for L in ALL_CU:
                    self.disc(self.net[L], x, y, mm(t.GetWidth(LID[L])) / 2, c)
                self.disc(self.hole, x, y, mm(t.GetDrillValue()) / 2, True)
            else:
                L = b.GetLayerName(t.GetLayer())
                self.seg(self.net[L], xy_of(t.GetStart()), xy_of(t.GetEnd()), mm(t.GetWidth()), c)
        for z in b.Zones():
            if z.GetIsRuleArea():
                o = z.Outline().COutline(0)
                self.poly(self.keep, [(mm(o.CPoint(n).x), mm(o.CPoint(n).y)) for n in range(o.PointCount())], True)

    def maps(self, netname, width=0.2):
        key = (netname, width)
        if key in self._cache:
            return self._cache[key]
        me = self.code(netname)
        ent = np.array([c for n, c in self.codes.items() if n in ENTRY] or [-1], dtype=np.int32)
        r422 = np.array([c for n, c in self.codes.items() if n in RS422] or [-1], dtype=np.int32)
        own_clr = clearance_of(netname)
        apart = np.array([c for n, c in self.codes.items() if n in APART.get(netname, ())] or [-1], dtype=np.int32)
        track_ok, near, via_all = {}, {}, np.ones((self.H, self.W), dtype=bool)
        for L in ALL_CU:
            n = self.net[L]
            other = (n != 0) & (n != me)
            e = other & np.isin(n, ent)
            r4 = other & np.isin(n, r422)
            plain = other & ~e & ~r4
            okt = np.ones(n.shape, dtype=bool)
            okv = np.ones(n.shape, dtype=bool)
            nr = np.zeros(n.shape, dtype=bool)
            for mask, clr in ((plain, max(0.15, own_clr)), (r4, max(0.2, own_clr)), (e, 0.6)):
                if mask.any():
                    d = ndimage.distance_transform_edt(~mask) * R
                    okt &= d >= clr + width / 2 + SLACK
                    okv &= d >= clr + VIA_D / 2 + SLACK
                    nr |= d < clr + width / 2 + NEAR
            far = other & np.isin(n, apart)
            if far.any():       # the other gate channel's copper: more than the rule asks, so no two are neighbors
                d = ndimage.distance_transform_edt(~far) * R
                no_track = d < APART_GAP + width / 2 + SLACK
                for fx, fy, fr in APART_FREE.get(netname, ()):
                    no_track &= (self.x0 + self.xx * R - fx) ** 2 + (self.y0 + self.yy * R - fy) ** 2 > fr ** 2
                okt &= ~no_track
                okv &= d >= APART_GAP + VIA_D / 2 + SLACK
            own = n == me
            if own.any():       # a track that stays inside this net's own copper adds none (0.036 = the raster's growth)
                okt |= ndimage.distance_transform_edt(own) * R >= width / 2 + 0.03 + 0.036
            okt &= ~self.keep
            okv &= ~self.keep
            if L in LAYERS:
                track_ok[L] = okt
                near[L] = nr
            via_all &= okv
        if self.smd.any():
            via_all &= ndimage.distance_transform_edt(~self.smd) * R >= VIA_DRILL / 2 + VIA_PAD_GAP + 0.04
        if self.hole.any():
            via_all &= ndimage.distance_transform_edt(~self.hole) * R >= VIA_DRILL / 2 + 0.25 + SLACK
        tp = (self.tp != 0) & (self.tp != me)
        if tp.any():
            via_all &= ndimage.distance_transform_edt(~tp) * R >= TP_GAP + VIA_D / 2 + SLACK
        via_all &= ~self.body
        self._cache[key] = (track_ok, via_all, near)
        return track_ok, via_all, near


def astar(grid, netname, starts, goals, layers=LAYERS, width=0.2, via_cost=60.0, turn_cost=1.0, hweight=1.15,
          max_expand=4_000_000, allow_via=True):
    """starts, goals: (layer, i, j) cells. Returns the cell path, or None."""
    track_ok, via_ok, near = grid.maps(netname, width)
    H, W = grid.H, grid.W
    HW = H * W
    penb = [near[L].tobytes() for L in LAYERS]
    okb = []
    for L in LAYERS:
        a = track_ok[L].copy() if L in layers else np.zeros((H, W), dtype=bool)
        a[0, :] = a[-1, :] = False
        a[:, 0] = a[:, -1] = False
        okb.append(a.tobytes())
    vb = via_ok.tobytes() if allow_via else bytes(HW)
    gm = np.ones((H, W), dtype=bool)
    goalset = set()
    for (L, i, j) in goals:
        if L in layers and 0 < i < H - 1 and 0 < j < W - 1:
            gm[i, j] = False
            goalset.add(LAYERS.index(L) * HW + i * W + j)
    if not goalset:
        return None
    hf = (ndimage.distance_transform_edt(gm) * hweight).ravel().tolist()
    moves = [(-W, 1.0), (W, 1.0), (-1, 1.0), (1, 1.0), (-W - 1, 1.4142), (-W + 1, 1.4142), (W - 1, 1.4142), (W + 1, 1.4142)]
    dist, prev, pq = {}, {}, []
    for (L, i, j) in starts:
        if L in layers and 0 < i < H - 1 and 0 < j < W - 1:
            s = (LAYERS.index(L) * HW + i * W + j) * 9 + 8
            dist[s] = 0.0
            heapq.heappush(pq, (hf[i * W + j], 0.0, s))
    n = 0
    while pq:
        f, g, s = heapq.heappop(pq)
        if dist.get(s, 1e18) < g - 1e-9:
            continue
        c, d = divmod(s, 9)
        if c in goalset:
            cells = [c]
            while s in prev:
                s = prev[s]
                if s // 9 != cells[-1]:
                    cells.append(s // 9)
            cells.reverse()
            return [(LAYERS[c // HW], (c % HW) // W, (c % HW) % W) for c in cells]
        n += 1
        if n > max_expand:
            return None
        l, idx = divmod(c, HW)
        ok = okb[l]
        pen = penb[l]
        base = l * HW
        for k in range(8):
            dm, cost = moves[k]
            t = idx + dm
            if not ok[t] and (base + t) not in goalset:
                continue
            ng = g + cost + (turn_cost if (d != 8 and d != k) else 0.0) + (NEAR_COST if pen[t] else 0.0)
            ts = (base + t) * 9 + k
            if ng < dist.get(ts, 1e18):
                dist[ts] = ng
                prev[ts] = s
                heapq.heappush(pq, (ng + hf[t], ng, ts))
        if vb[idx]:
            for l2 in range(3):
                if l2 == l or not okb[l2][idx]:
                    continue
                ng = g + via_cost
                ts = (l2 * HW + idx) * 9 + 8
                if ng < dist.get(ts, 1e18):
                    dist[ts] = ng
                    prev[ts] = s
                    heapq.heappush(pq, (ng + hf[idx], ng, ts))
    return None


def path_to_items(grid, path, a_xy=None, b_xy=None):
    """Cell path -> ([(layer, (x, y), (x, y))], [(x, y) of new vias])."""
    runs, vias, cur = [], [], [path[0]]
    for p in path[1:]:
        if p[0] != cur[-1][0]:
            runs.append(cur)
            vias.append(grid.xy(p[1], p[2]))
            cur = [p]
        else:
            cur.append(p)
    runs.append(cur)
    segs = []
    for k, run in enumerate(runs):
        pts = [grid.xy(i, j) for (_, i, j) in run]
        if k == 0 and a_xy:                 # the two end cells give way to the exact anchor points
            pts[0] = a_xy
        if k == len(runs) - 1 and b_xy:
            pts[-1] = b_xy
        v = [pts[0]]
        for q in range(1, len(pts) - 1):
            ax, ay = pts[q][0] - pts[q - 1][0], pts[q][1] - pts[q - 1][1]
            bx, by = pts[q + 1][0] - pts[q][0], pts[q + 1][1] - pts[q][1]
            if abs(ax * by - ay * bx) > 1e-9:
                v.append(pts[q])
        if len(pts) > 1:
            v.append(pts[-1])
        # the step from an anchor to the grid is under 0.1 mm: fold it into the leg beside it, so that no stub is so
        # short that both of its ends touch the same neighbor (KiCad reports such a stub as dangling)
        if k == len(runs) - 1 and len(v) >= 3 and math.dist(v[-1], v[-2]) < 0.12 and math.dist(v[-2], v[-3]) >= 0.3:
            del v[-2]
        if k == 0 and len(v) >= 3 and math.dist(v[0], v[1]) < 0.12 and math.dist(v[1], v[2]) >= 0.3:
            del v[1]
        segs += [(run[0][0], v[q], v[q + 1]) for q in range(len(v) - 1) if math.dist(v[q], v[q + 1]) > 1e-4]
    return segs, sorted(set(vias))
