"""Move vias out of the SMD pads of a routed KiCad 9 board, keeping parts and pad nets as they are.

    <KiCad's python> move_vias_off_pads.py in.kicad_pcb out.kicad_pcb [--route-layers F.Cu,In2.Cu,B.Cu] [--title OLD=NEW]

Each via goes to the nearest spot that is clear on every copper layer, joined to its pad by a short F.Cu track. Boxed-in
vias get a maze route on --route-layers (leave plane layers out), and may push other tracks aside. Vias with no way out
are listed and stay put. Lock any via that belongs in a pad (thermal vias): locked vias are left alone.
Assumes SMD parts on the top side. Writes out.moves.json. Run DRC, a netlist comparison and the layout-dependent
simulations on the result: this script checks clearances, not current, return paths or signal timing.
"""
import argparse
import heapq
import json
import math
import pathlib
import shutil
import time

import pcbnew

ap = argparse.ArgumentParser()
ap.add_argument("src", type=pathlib.Path)
ap.add_argument("dst", type=pathlib.Path)
ap.add_argument("--route-layers", default="F.Cu,In2.Cu,B.Cu")
ap.add_argument("--title", help="OLD=NEW: replace a board text containing OLD, to mark a study copy")
ARGS = ap.parse_args()
SRC, DST = ARGS.src, ARGS.dst
if SRC.resolve() == DST.resolve():
    raise SystemExit("write to a new file, not over the input")
MM, mm = pcbnew.FromMM, pcbnew.ToMM
LAYERS = tuple(pcbnew.LoadBoard(str(SRC)).GetEnabledLayers().CuStack())
REACH = 3.5          # mm, how far a via may move
STEP = 0.1           # mm, search grid
GAPS = (0.10,)       # mm of solder mask web between the via ring and any pad. No fallback: JLCDFM marks less as red
HOLE_TO_HOLE = 0.25  # mm
HOLE_TO_PAD = 0.10   # mm, a via hole nearer than this to an SMD pad counts as in the pad (same as the DRC rule)
ROUNDS = 1           # vias that got stuck go first in the next pass
EPS = 0.002          # mm, margin so rounding never lands exactly on a rule


class Obstacles:
    """Copper, holes and keep-outs, in 2 mm bins."""
    def __init__(self, board):
        self.bins, self.n, self.trk = {}, 0, {}
        for t in board.GetTracks():
            self.add_track(t)
        for p in board.GetPads():
            hole = p.GetDrillSize().x / 2 if p.GetDrillSize().x else 0
            for l in LAYERS:
                if p.IsOnLayer(l):
                    self.put(p.GetBoundingBox(), ("cu", l, p.GetEffectiveShape(l), p.GetNetCode(), clr(p), "pad"))
            if hole:
                self.put(p.GetBoundingBox(), ("hole", None, p.GetEffectiveHoleShape(), p.GetNetCode(), 0, "pad"))
            if paste_only(p):
                self.put(p.GetBoundingBox(), ("paste", None, p.GetEffectiveShape(pcbnew.F_Paste), -1, 0, "pad"))
        for z in board.Zones():
            if z.GetIsRuleArea():
                self.put(z.GetBoundingBox(), ("keep", None, z.Outline(), -1, 0, "keep"))

    def put(self, bb, item):
        self.n += 1
        item = (self.n,) + item
        for i in range(int(mm(bb.GetLeft()) // 2), int(mm(bb.GetRight()) // 2) + 1):
            for j in range(int(mm(bb.GetTop()) // 2), int(mm(bb.GetBottom()) // 2) + 1):
                self.bins.setdefault((i, j), {})[self.n] = item
        return self.n

    def add_track(self, t):
        ids = []
        if t.GetClass() == "PCB_VIA":
            for l in LAYERS:
                ids.append(self.put(t.GetBoundingBox(), ("cu", l, t.GetEffectiveShape(l), t.GetNetCode(), clr(t), "via")))
            ids.append(self.put(t.GetBoundingBox(), ("hole", None, t.GetEffectiveHoleShape(), t.GetNetCode(), 0, "via")))
        else:
            ids.append(self.put(t.GetBoundingBox(), ("cu", t.GetLayer(), t.GetEffectiveShape(t.GetLayer()), t.GetNetCode(), clr(t), "trk")))
            self.trk[ids[-1]] = t
        return ids

    def drop(self, ids):
        for b in self.bins.values():
            for i in ids:
                b.pop(i, None)

    def near(self, x, y, r):
        out = {}
        for i in range(int((x - r) // 2), int((x + r) // 2) + 1):
            for j in range(int((y - r) // 2), int((y + r) // 2) + 1):
                out.update(self.bins.get((i, j), {}))
        return list(out.values())


def paste_only(p):
    """A stencil opening drawn as its own pad (the Pico's castellations): no via may sit under it."""
    return p.IsOnLayer(pcbnew.F_Paste) and not p.IsOnLayer(pcbnew.F_Cu)


def clr(item):
    return item.GetNet().GetNetClassSlow().GetClearance() if item.GetNetCode() > 0 else MM(0.15)


def seg_ok(near, a, b, w, layer, net, c0):
    s = pcbnew.SHAPE_SEGMENT(a, b, w)
    for _n, kind, l, shape, onet, c, _w in near:
        if kind == "cu" and l == layer and onet != net:
            if shape.Collide(s, max(c, c0) + MM(EPS)):
                return False
        elif kind == "hole" and onet != net and shape.Collide(s, MM(0.25 + EPS)):
            return False
        elif kind == "keep" and shape.Collide(s, w // 2):
            return False
    return True


def via_ok(near, q, r, drill, net, c0, gap):
    disk = pcbnew.SHAPE_CIRCLE(q, r)
    for _n, kind, l, shape, onet, c, what in near:
        if kind == "cu":
            if onet != net:
                if shape.Collide(disk, max(c, c0) + MM(EPS)):
                    return False
            elif what == "pad" and l in (pcbnew.F_Cu, pcbnew.B_Cu) and shape.Collide(disk, MM(gap)):
                return False
        elif kind == "paste":
            if shape.Collide(disk, MM(gap)):
                return False
        elif kind == "hole":
            if shape.Collide(pcbnew.SHAPE_CIRCLE(q, drill // 2), MM(HOLE_TO_HOLE + EPS)):
                return False
        elif shape.Collide(q, r):
            return False
    return True


def paths(a, b):
    """Straight, then the two 45-degree doglegs."""
    yield [a, b]
    dx, dy = b.x - a.x, b.y - a.y
    k = min(abs(dx), abs(dy))
    if k and abs(dx) != abs(dy):
        sx, sy = int(math.copysign(k, dx)), int(math.copysign(k, dy))
        yield [a, pcbnew.VECTOR2I(a.x + sx, a.y + sy), b]
        yield [a, pcbnew.VECTOR2I(b.x - sx, b.y - sy), b]


def route(near, a, b, widths, layer, net, c0):
    for w in widths:
        for p in paths(a, b):
            if all(seg_ok(near, p[i], p[i + 1], w, layer, net, c0) for i in range(len(p) - 1)):
                return w, p
    return None


OFFS = sorted(((i * STEP, j * STEP) for i in range(-35, 36) for j in range(-35, 36)
               if 0.3 <= math.hypot(i * STEP, j * STEP) <= REACH), key=lambda o: math.hypot(*o))


def plan(ob, v, own, pads, tracks):
    p0, r, d, net = v.GetPosition(), v.GetWidth(pcbnew.F_Cu) // 2, v.GetDrillValue(), v.GetNetCode()
    c0 = clr(v)
    near = [o for o in ob.near(mm(p0.x), mm(p0.y), REACH + 1.5) if o[0] not in own]
    cls = v.GetNet().GetNetClassSlow().GetTrackWidth()
    pad = pads[0]
    start = p0 if pad.GetEffectiveShape(pcbnew.F_Cu).Collide(p0, 0) else pad.GetPosition()
    need = {}
    for t in tracks:
        if t.GetLayer() != pcbnew.F_Cu:
            need[t.GetLayer()] = max(need.get(t.GetLayer(), 0), t.GetWidth())
    fw = sorted({w for w in (cls, MM(0.3), MM(0.25), MM(0.2)) if w <= cls}, reverse=True)
    for gap in GAPS:
        for ox, oy in OFFS:
            q = pcbnew.VECTOR2I(p0.x + MM(ox), p0.y + MM(oy))
            if not via_ok(near, q, r, d, net, c0, gap):
                continue
            f = route(near, start, q, fw, pcbnew.F_Cu, net, c0)
            if not f:
                continue
            legs = [(pcbnew.F_Cu,) + f]
            for l, w in need.items():
                g = route(near, p0, q, [w] if w <= MM(0.2) else [w, MM(0.2)], l, net, c0)
                if not g:
                    break
                legs.append((l,) + g)
            else:
                return dict(q=q, gap=gap, legs=legs, dist=math.hypot(ox, oy))
    return None


GRID, WIN = 0.1, 7.0  # mm, the maze router's grid and half window
SOFT = 1.5             # cost added per grid cell where another net's track would have to give way
MARGINS = (3.0, 6.0, 10.0)  # mm of a displaced track rerouted on each side of the conflict: shortest first
_B = pcbnew.LoadBoard(str(SRC))
RL = tuple(_B.GetLayerID(n) for n in ARGS.route_layers.split(","))


class Maze:
    """A* on the routing layers for one net, in a window around a pad. Cells are tested against the real shapes."""
    def __init__(self, ob, own, p0, net, c0, w, r, drill, gap, soft=False, fixed=()):
        self.soft, self.fixed = soft, fixed
        self.p0, self.net, self.c0, self.w, self.r, self.drill, self.gap = p0, net, c0, w, r, drill, gap
        self.near, self.t, self.v, self.ob, self.own = {}, {}, {}, ob, own

    def pt(self, i, j):
        return pcbnew.VECTOR2I(self.p0.x + MM(i * GRID), self.p0.y + MM(j * GRID))

    def local(self, i, j):
        k = (i // 10, j // 10)
        if k not in self.near:
            c = self.pt(k[0] * 10 + 5, k[1] * 10 + 5)
            self.near[k] = [o for o in self.ob.near(mm(c.x), mm(c.y), 1.9) if o[0] not in self.own]
        return self.near[k]

    def test(self, i, j, ok):
        """0 = clear, SOFT = only other tracks in the way (soft mode), None = blocked."""
        near = self.local(i, j)
        if ok(near):
            return 0.0
        if self.soft and ok([o for o in near if o[6] != "trk" or o[4] in self.fixed]):
            return SOFT
        return None

    def track(self, i, j, l):
        k = (i, j, l)
        if k not in self.t:
            q = self.pt(i, j)
            self.t[k] = self.test(i, j, lambda near: seg_ok(near, q, q, self.w, l, self.net, self.c0))
        return self.t[k]

    def via(self, i, j):
        if (i, j) not in self.v:
            q = self.pt(i, j)
            self.v[i, j] = self.test(i, j, lambda near: via_ok(near, q, self.r, self.drill, self.net, self.c0, self.gap))
        return self.v[i, j]

    def run(self, starts, goal, win=WIN):
        """starts: cells (i, j, layer); goal(i, j, layer) -> bool. Returns the cell path, or None."""
        n = int(win / GRID)
        heap = [(0.0, c) for c in starts]
        cost, prev = {c: 0.0 for c in starts}, {}
        while heap:
            g, c = heapq.heappop(heap)
            if g > cost[c]:
                continue
            i, j, l = c
            if goal(i, j, l):
                path = [c]
                while c in prev:
                    c = prev[c]
                    path.append(c)
                return path[::-1]
            nxt = [((i + a, j + b, l), math.hypot(a, b)) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
            nxt = [(k, s + self.track(*k)) for k, s in nxt
                   if abs(k[0]) <= n and abs(k[1]) <= n and self.track(*k) is not None]
            if self.via(i, j) is not None:
                nxt += [((i, j, m), 8.0 + 8 * self.via(i, j) + self.track(i, j, m)) for m in RL
                        if m != l and self.track(i, j, m) is not None]
            for k, s in nxt:
                if g + s < cost.get(k, 1e9):
                    cost[k], prev[k] = g + s, c
                    heapq.heappush(heap, (g + s, k))
        return None


def maze(ob, v, own, pad, tracks, segs, soft=False, fixed=()):
    """Join the pad to the copper its old via reached (or, for a plane net, to a new via)."""
    p0, net, c0 = v.GetPosition(), v.GetNetCode(), clr(v)
    drill = v.GetDrillValue()
    shape = pad.GetEffectiveShape(pcbnew.F_Cu)
    inner = [t for t in tracks if t.GetLayer() != pcbnew.F_Cu]
    if len({t.GetLayer() for t in inner}) > 1:
        return None
    cls = v.GetNet().GetNetClassSlow().GetTrackWidth()
    full = v.GetWidth(pcbnew.F_Cu) // 2
    for r, gap in [(full, g) for g in GAPS]:
        for w in sorted({min(cls, MM(0.3)), MM(0.2)}, reverse=True):
            m = Maze(ob, own, p0, net, c0, w, r, drill, gap, soft, fixed)
            box = [(i, j) for i in range(-25, 26) for j in range(-25, 26)]
            starts = [(i, j, pcbnew.F_Cu) for i, j in box if shape.Collide(m.pt(i, j), 0) and m.track(i, j, pcbnew.F_Cu) is not None]
            if not starts:
                continue
            if inner:
                lay = inner[0].GetLayer()
                shapes = [t.GetEffectiveShape(lay) for t in segs if t.GetLayer() == lay and t.GetNetCode() == net]

                def goal(i, j, l):
                    return l == lay and any(s.Collide(m.pt(i, j), 0) for s in shapes)
                path = m.run(starts, goal)
            else:
                path = m.run(starts, lambda i, j, l: l == pcbnew.F_Cu and m.via(i, j) is not None)
            if path:
                return m, w, gap, path, not inner
    return None


def chain(t, segs):
    """The run of same-net, same-layer tracks through t, as points, up to the first via, pad or junction."""
    board = t.GetBoard()
    same = [s for s in segs if s.GetNetCode() == t.GetNetCode() and s.GetLayer() == t.GetLayer()]
    stops = [v.GetPosition() for v in board.GetTracks() if v.GetClass() == "PCB_VIA" and v.GetNetCode() == t.GetNetCode()]
    pads = [p for p in board.GetPads() if p.GetNetCode() == t.GetNetCode() and p.IsOnLayer(t.GetLayer())]
    used, pts = [t], [t.GetStart(), t.GetEnd()]
    for end in (0, -1):
        while True:
            e = pts[end]
            nxt = [s for s in same if s not in used and e in (s.GetStart(), s.GetEnd())]
            if len(nxt) != 1 or e in stops or any(p.HitTest(e) for p in pads) or nxt[0].GetWidth() != t.GetWidth():
                break
            used.append(nxt[0])
            o = nxt[0].GetEnd() if nxt[0].GetStart() == e else nxt[0].GetStart()
            pts = [o] + pts if end == 0 else pts + [o]
    return used, pts


def cut(pts, bad, margin):
    """Split a polyline into (kept head, removed ends a and b, kept tail) around the points where bad() is true."""
    fine = []
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(mm((b - a).EuclideanNorm()) / 0.05))
        fine += [(pcbnew.VECTOR2I(int(a.x + (b.x - a.x) * k / n), int(a.y + (b.y - a.y) * k / n)), k == 0) for k in range(n)]
    fine.append((pts[-1], True))
    hit = [i for i, (q, _) in enumerate(fine) if bad(q)]
    if not hit:
        return None
    k = int(margin / 0.05)
    i, j = max(0, hit[0] - k), min(len(fine) - 1, hit[-1] + k)
    head = [q for q, c in fine[:i] if c] + ([fine[i][0]] if i else [])
    tail = ([fine[j][0]] if j < len(fine) - 1 else []) + [q for q, c in fine[j + 1:] if c]
    return head, fine[i][0], fine[j][0], tail


def rip(board, ob, v, hit, trk, segs, ids, margin, fixed):
    """Give a boxed-in via its path, then reroute the tracks it displaced. All or nothing."""
    p = v.GetPosition()
    own = ids[(p.x, p.y)]
    z = maze(ob, v, own, hit[0], trk, segs, soft=True, fixed=fixed)
    if not z:
        return None
    m, w, gap, path, plane = z
    net, c0, cs = v.GetNetCode(), clr(v), corners(path)
    holes = [m.pt(a[0], a[1]) for a, b in zip(cs, cs[1:]) if a[2] != b[2]] + ([m.pt(*cs[-1][:2])] if plane else [])
    legs = [(m.pt(*a[:2]), m.pt(*b[:2]), w, a[2]) for a, b in zip(cs, cs[1:]) if a[2] == b[2]]

    def hurts(q, half, l, c):
        g = half + max(c, c0) + MM(EPS)
        return any(ll == l and seg_dist(q, a, b) < g + ww / 2 for a, b, ww, ll in legs) or \
            any(math.hypot(q.x - h.x, q.y - h.y) < g + m.r for h in holes)
    saved = {k: dict(b) for k, b in ob.bins.items()}

    def undo():
        ob.bins = saved
        return None
    victims, work = [], []
    for t in list(segs):
        if t.GetNetCode() != net and t not in victims and any(
                hurts(q, t.GetWidth() // 2, t.GetLayer(), clr(t)) for q in along(t)):
            used, pts = chain(t, segs)
            c = cut(pts, lambda q: hurts(q, t.GetWidth() // 2, t.GetLayer(), clr(t)), margin)
            victims += used
            work.append((t, used, c))
    if any(u.IsLocked() for u in victims):
        return undo()
    ob.drop(own)
    ob.drop([n for n, t in ob.trk.items() if t in victims])
    new = []

    def track(a, b, ww, l, n):
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(a); t.SetEnd(b); t.SetWidth(ww); t.SetLayer(l); t.SetNet(n)
        new.append(t)
        ob.add_track(t)

    def via(q, r, like):
        nv = pcbnew.PCB_VIA(board)
        nv.SetPosition(q); nv.SetWidth(2 * r); nv.SetDrill(like.GetDrillValue()); nv.SetNet(like.GetNet())
        new.append(nv)
        ids[(q.x, q.y)] = set(ob.add_track(nv))
    for h in holes:
        via(h, m.r, v)
    for a, b, ww, l in legs:
        track(a, b, ww, l, v.GetNet())
    log = []
    for t, used, (head, a, b, tail) in work:
        for pts in (head, tail):
            for x, y in zip(pts, pts[1:]):
                track(x, y, t.GetWidth(), t.GetLayer(), t.GetNet())
    for t, used, (head, a, b, tail) in work:
        for ww in [t.GetWidth()] + [x for x in (MM(0.8), MM(0.5), MM(0.3), MM(0.2)) if x < t.GetWidth() and x * 2 >= t.GetWidth()]:
            mz = Maze(ob, (), a, t.GetNetCode(), clr(t), ww, v.GetWidth(pcbnew.F_Cu) // 2, v.GetDrillValue(), GAPS[0])
            r2 = mz.run([(0, 0, t.GetLayer())],
                        lambda i, j, l: l == t.GetLayer() and (mz.pt(i, j) - b).EuclideanNorm() <= MM(0.08),
                        max(WIN, mm(max(abs(b.x - a.x), abs(b.y - a.y))) + 3))
            if r2:
                break
        else:
            print("    cannot reroute", t.GetNetname(), "for", label(hit), [round(mm(x), 2) for x in (a.x, a.y, b.x, b.y)])
            fixed.add(t.GetNetCode())
            return undo()
        c2 = corners(r2)
        for x, y in zip(c2, c2[1:]):
            if x[2] == y[2]:
                track(mz.pt(*x[:2]), mz.pt(*y[:2]), ww, x[2], t.GetNet())
            else:
                via(mz.pt(*x[:2]), mz.r, v)
        track(mz.pt(*c2[-1][:2]), b, ww, t.GetLayer(), t.GetNet())
        log.append(dict(net=t.GetNetname(), layer=board.GetLayerName(t.GetLayer()), width_mm=mm(ww), was_mm=mm(t.GetWidth()),
                        vias_added=sum(x[2] != y[2] for x, y in zip(c2, c2[1:]))))
    for t in victims + [v]:
        KEEP.append(t)
        board.Remove(t)
        if t in segs:
            segs.remove(t)
    for t in new:
        board.Add(t)
        if t.GetClass() != "PCB_VIA":
            segs.append(t)
    return dict(pad=label(hit), net=v.GetNetname(), moved_mm=round(mm((holes[0] - p).EuclideanNorm()), 2), web_mm=gap,
                width_mm=mm(w), narrow=w < v.GetNet().GetNetClassSlow().GetTrackWidth(), maze=True, vias=len(holes), displaced=log)


KEEP = []  # removed items stay referenced, or KiCad's Python bindings can crash


def seg_dist(q, a, b):
    dx, dy = b.x - a.x, b.y - a.y
    n = dx * dx + dy * dy
    k = max(0.0, min(1.0, ((q.x - a.x) * dx + (q.y - a.y) * dy) / n)) if n else 0.0
    return math.hypot(q.x - a.x - k * dx, q.y - a.y - k * dy)


def along(t):
    a, b = t.GetStart(), t.GetEnd()
    n = max(1, int(mm((b - a).EuclideanNorm()) / 0.1))
    return [pcbnew.VECTOR2I(int(a.x + (b.x - a.x) * k / n), int(a.y + (b.y - a.y) * k / n)) for k in range(n + 1)]


def corners(path):
    out = [path[0]]
    for a, b, c in zip(path, path[1:], path[2:]):
        if (b[0] - a[0], b[1] - a[1], b[2] - a[2]) != (c[0] - b[0], c[1] - b[1], c[2] - b[2]):
            out.append(b)
    return out + [path[-1]]


def label(hit):
    return f"{hit[0].GetParentFootprint().GetReference()}.{hit[0].GetNumber()}"


def attempt(first):
    """One pass over a fresh copy of the released board; pads named in `first` choose their spots first."""
    board = pcbnew.LoadBoard(str(SRC))
    ob = Obstacles(board)
    smd = [p for p in board.GetPads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD and p.IsOnLayer(pcbnew.F_Cu)]
    segs = [t for t in board.GetTracks() if t.GetClass() != "PCB_VIA"]
    ids = {}
    for b in ob.bins.values():
        for n, it in b.items():
            if it[6] == "via":
                bb = it[3].BBox().Centre()
                ids.setdefault((bb.x, bb.y), set()).add(n)
    todo = []
    for v in [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA" and not t.IsLocked()]:
        p = v.GetPosition()
        hit = [q for q in smd if q.GetEffectiveShape(pcbnew.F_Cu).Collide(p, v.GetDrillValue() // 2 + MM(HOLE_TO_PAD))]
        if hit:
            todo.append((v, hit, [s for s in segs if p in (s.GetStart(), s.GetEnd())]))
    # the most constrained first: vias carrying tracks, then the rest
    todo.sort(key=lambda x: (first.index(label(x[1])) if label(x[1]) in first else len(first),
                             -len({s.GetLayer() for s in x[2]} - {pcbnew.F_Cu}), -len(x[2])))
    done, failed, left = [], [], []
    for v, hit, trk in todo:
        p = v.GetPosition()
        own = ids[(p.x, p.y)]
        name = label(hit)
        s = plan(ob, v, own, hit, trk)
        z = None if s else maze(ob, v, own, hit[0], trk, segs)
        if z:
            m, w, gap, path, plane = z
            cs = corners(path)
            holes = [m.pt(a[0], a[1]) for a, b in zip(cs, cs[1:]) if a[2] != b[2]] + ([m.pt(*cs[-1][:2])] if plane else [])
            ob.drop(own)
            for k, q in enumerate(holes):
                nv = v if k == 0 else pcbnew.PCB_VIA(board)
                nv.SetPosition(q)
                nv.SetWidth(2 * m.r)
                if k:
                    nv.SetDrill(m.drill); nv.SetNet(v.GetNet()); board.Add(nv)
                ids[(q.x, q.y)] = set(ob.add_track(nv))
            length = 0
            for a, b in zip(cs, cs[1:]):
                if a[2] == b[2]:
                    t = pcbnew.PCB_TRACK(board)
                    t.SetStart(m.pt(*a[:2])); t.SetEnd(m.pt(*b[:2])); t.SetWidth(w); t.SetLayer(a[2]); t.SetNet(v.GetNet())
                    board.Add(t)
                    ob.add_track(t)
                    length += mm(t.GetLength())
            done.append(dict(pad=name, net=v.GetNetname(), moved_mm=round(mm((holes[0] - p).EuclideanNorm()), 2), web_mm=gap,
                             width_mm=mm(w), narrow=w < v.GetNet().GetNetClassSlow().GetTrackWidth(), maze=True,
                             new_track_mm=round(length, 2), vias=len(holes), via_mm=mm(2 * m.r)))
            continue
        if not s:
            left.append((v, hit, trk))
            continue
        ob.drop(own)
        v.SetPosition(s["q"])
        ids[(s["q"].x, s["q"].y)] = set(ob.add_track(v))
        for l, w, pts in s["legs"]:
            for a, b in zip(pts, pts[1:]):
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(a); t.SetEnd(b); t.SetWidth(w); t.SetLayer(l); t.SetNet(v.GetNet())
                board.Add(t)
                ob.add_track(t)
        done.append(dict(pad=name, net=v.GetNetname(), moved_mm=round(s["dist"], 2), web_mm=s["gap"],
                         width_mm=mm(s["legs"][0][1]),
                         narrow=s["legs"][0][1] < v.GetNet().GetNetClassSlow().GetTrackWidth()))
    print(f"  boxed in after moves and maze: {[label(h) for _, h, _ in left]}", flush=True)
    segs = [t for t in board.GetTracks() if t.GetClass() != "PCB_VIA"]
    for v, hit, _ in left:
        p = v.GetPosition()
        trk = [s for s in segs if p in (s.GetStart(), s.GetEnd())]
        # a net that cannot be rerouted counts as fixed on the next try, so the via looks for another way out
        fixed, r = set(), None
        for g in MARGINS * 2:
            r = r or rip(board, ob, v, hit, trk, segs, ids, g, fixed)
        if r:
            done.append(r)
        else:
            failed.append(dict(pad=label(hit), net=v.GetNetname(), at=[mm(p.x), mm(p.y)],
                               layers=sorted({board.GetLayerName(t.GetLayer()) for t in trk})))
    return board, len(todo), done, failed


def trim(board):
    """Shorten or drop the track ends left behind where a via used to be."""
    n = 0
    while True:
        items = list(board.GetTracks()) + list(board.GetPads())
        for t in [x for x in items if x.GetClass() in ("PCB_TRACK", "TRACK")]:
            near = [o for o in items if o.GetNetCode() == t.GetNetCode() and o.IsOnLayer(t.GetLayer())
                    and o.m_Uuid.AsString() != t.m_Uuid.AsString() and o.GetBoundingBox().Intersects(t.GetBoundingBox())]
            shapes = [o.GetEffectiveShape(t.GetLayer()) for o in near]
            pts = along(t)
            touch = [any(s.Collide(q, 0) for s in shapes) for q in pts]
            if touch[0] and touch[-1]:
                continue
            n += 1
            on = [i for i, x in enumerate(touch) if x]
            if len(on) < 2 or on[0] == on[-1]:
                KEEP.append(t)
                board.Remove(t)
            else:
                t.SetStart(pts[on[0]]); t.SetEnd(pts[on[-1]])
            break
        else:
            return n


def main():
    t0, first, best = time.time(), [], None
    for ext in (".kicad_pro", ".kicad_dru"):
        if SRC.with_suffix(ext).exists():
            shutil.copy(SRC.with_suffix(ext), DST.with_suffix(ext))
    for n in range(1, ROUNDS + 1):
        r = attempt(first)
        stuck = [f["pad"] for f in r[3]]
        print(f"pass {n}: moved {len(r[2])} of {r[1]}, stuck {len(stuck)} {stuck}  ({time.time() - t0:.0f} s)", flush=True)
        if best is None or len(stuck) < len(best[3]):
            best = r
        if not stuck:
            break
        first = [p for p in stuck if p not in first] + first
    board, n_in, done, failed = best
    print("track ends trimmed:", trim(board))
    if ARGS.title:
        old, new = ARGS.title.split("=", 1)
        for g in board.GetDrawings():
            if g.GetClass() == "PCB_TEXT" and old in g.GetText():
                g.SetText(new)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(str(DST), board)
    rep = dict(in_pads=n_in, moved=len(done), stuck=len(failed), failed=failed, moves=done)
    DST.with_suffix(".moves.json").write_text(json.dumps(rep, indent=1) + "\n")
    if not done:
        print("nothing to move")
        return
    dist = sorted(d["moved_mm"] for d in done)
    print("median/max move", dist[len(dist) // 2], dist[-1], "| no mask web:", sum(d["web_mm"] == 0 for d in done),
          "| stub under class width:", sum(d["narrow"] for d in done))
    for d in done:
        if d.get("maze"):
            print("  maze", d)
    for f in failed:
        print("  stuck", f)


if __name__ == "__main__":
    main()
