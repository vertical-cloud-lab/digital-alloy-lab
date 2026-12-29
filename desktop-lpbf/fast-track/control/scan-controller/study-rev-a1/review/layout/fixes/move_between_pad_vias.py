#!/usr/bin/env python3
"""Move vias out of the gap between the two pads of a two-pad part (finding 4 of ../REPORT.md).

    python3 move_between_pad_vias.py in.kicad_pcb out.kicad_pcb [--other-gap 0.30] [--reach 1.6] [--all-parts]
                                     [--soft-corners]

Why a second tool: the pcb-design skill's move_vias_off_pads.py keeps a via `--gap` away from pads of its own net,
but only the copper clearance (0.15 mm on this board) away from another net's pad. A via that leaves a 0603's pad
therefore often lands between that part's two pads, 0.15 mm from the pad of the other net and under the body.

What this does, for each via with half or more of its ring between the pads of a fitted two-pad part and its ring
nearer than --other-gap to the pad on the other net:
  - looks for the nearest spot (to the via's own pad) where the ring is --other-gap or more from every pad of another
    net, 0.10 mm or more from pads of its own net, and clear of other copper, holes, keep-outs and the edge by the
    board's own rules on every layer; a spot whose via or tracks would cut a piece off another net's pour is passed
    over while a spot that doesn't exists;
  - joins the pad to the new spot with one straight top-layer track, and extends every track that ended at the old
    spot to the new one on its own layer, in its own width. With --soft-corners, where that straight piece would
    leave a corner sharper than 90 degrees, the track is cut back and joined from there (corner 135 or 90 degrees),
    shortened when the new spot lies on it, or turned toward the new spot from its far end. Round 2b as committed
    was built without the option;
  - removes the old pad-to-via stub when nothing else used it;
  - refills the pours and writes out.kicad_pcb and out.moves.json. Vias it cannot place stay put and are listed.
Nothing else on the board is touched. Run the checks on the result (../scripts/check_board.sh).
"""
import argparse
import json
import math
import pathlib
import shutil

import pcbnew
from shapely.geometry import LineString, Point, Polygon

ap = argparse.ArgumentParser()
ap.add_argument("src", type=pathlib.Path)
ap.add_argument("dst", type=pathlib.Path)
ap.add_argument("--other-gap", type=float, default=0.30, help="mm from the via's ring to any pad of another net")
ap.add_argument("--own-gap", type=float, default=0.10, help="mm from the via's ring to pads of its own net")
ap.add_argument("--reach", type=float, default=1.6, help="mm the via may move")
ap.add_argument("--all-parts", action="store_true", help="also parts that are not fitted")
ap.add_argument("--soft-corners", action="store_true", help="cut a track back rather than leave a corner under 90 degrees")
A = ap.parse_args()
if A.src.resolve() == A.dst.resolve():
    raise SystemExit("write to a new file, not over the input")
MM, mm = pcbnew.FromMM, pcbnew.ToMM
EPS = MM(0.005)
STEP = 0.05

board = pcbnew.LoadBoard(str(A.src))
DS = board.GetDesignSettings()
LAYERS = tuple(board.GetEnabledLayers().CuStack())
OUTER = (pcbnew.F_Cu, pcbnew.B_Cu)
HOLE_TO_HOLE = max(DS.m_HoleToHoleMin, MM(0.25))
HOLE_CLEAR = max(DS.m_HoleClearance, MM(0.25))
EDGE = board.GetBoardEdgesBoundingBox()
EDGE_IN = max(DS.m_CopperEdgeClearance, MM(0.5)) + MM(0.3)


def clr(item):
    return item.GetNet().GetNetClassSlow().GetClearance() if item.GetNetCode() > 0 else MM(0.15)


def is_via(t):
    return t.GetClass() == "PCB_VIA"


def two_pad_gaps():
    """(footprint, pads, gap rectangle in mm) for every two-pad surface-mount part."""
    for fp in board.GetFootprints():
        pads = [p for p in fp.Pads() if p.GetNumber() and p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD
                and (p.IsOnLayer(pcbnew.F_Cu) or p.IsOnLayer(pcbnew.B_Cu))]
        if len(pads) != 2 or pads[0].GetNumber() == pads[1].GetNumber():
            continue
        a, b = (p.GetBoundingBox() for p in pads)
        ax0, ay0, ax1, ay1 = mm(a.GetLeft()), mm(a.GetTop()), mm(a.GetRight()), mm(a.GetBottom())
        bx0, by0, bx1, by1 = mm(b.GetLeft()), mm(b.GetTop()), mm(b.GetRight()), mm(b.GetBottom())
        if ax1 <= bx0 or bx1 <= ax0:
            g = (min(ax1, bx1), min(ay0, by0), max(ax0, bx0), max(ay1, by1))
        elif ay1 <= by0 or by1 <= ay0:
            g = (min(ax0, bx0), min(ay1, by1), max(ax1, bx1), max(ay0, by0))
        else:
            continue
        yield fp, pads, g


def share_in_box(x, y, r, g, n=24):
    """Share of the disk's area inside the rectangle, by sampling."""
    hit = tot = 0
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            dx, dy = i * r / n, j * r / n
            if dx * dx + dy * dy <= r * r:
                tot += 1
                hit += g[0] <= x + dx <= g[2] and g[1] <= y + dy <= g[3]
    return hit / tot


def targets():
    vias = [t for t in board.GetTracks() if is_via(t) and not t.IsLocked()]
    out = []
    for fp, pads, g in two_pad_gaps():
        if fp.IsDNP() and not A.all_parts:
            continue
        for v in vias:
            p, r = v.GetPosition(), v.GetWidth(pcbnew.F_Cu) / 2
            if not (g[0] - mm(r) <= mm(p.x) <= g[2] + mm(r) and g[1] - mm(r) <= mm(p.y) <= g[3] + mm(r)):
                continue
            if share_in_box(mm(p.x), mm(p.y), mm(r), g) < 0.5:
                continue
            own = [q for q in pads if q.GetNetCode() == v.GetNetCode()]
            oth = [q for q in pads if q.GetNetCode() != v.GetNetCode()]
            if len(own) != 1 or len(oth) != 1:
                continue
            disk = pcbnew.SHAPE_CIRCLE(p, int(r))
            if not oth[0].GetEffectiveShape(pcbnew.F_Cu).Collide(disk, MM(A.other_gap) - EPS):
                continue
            out.append((v, fp, own[0], oth[0]))
    return out


def obstacles(p0, reach):
    """Everything within reach of p0: (kind, layer, shape, net, clearance, item)."""
    box = pcbnew.BOX2I(pcbnew.VECTOR2I(p0.x - reach, p0.y - reach), pcbnew.VECTOR2I(2 * reach, 2 * reach))
    obs = []
    for p in board.GetPads():
        if not p.GetBoundingBox().Intersects(box):
            continue
        for l in LAYERS:
            if p.IsOnLayer(l):
                obs.append(("pad", l, p.GetEffectiveShape(l), p.GetNetCode(), clr(p), p))
        if p.GetDrillSize().x:
            obs.append(("hole", None, p.GetEffectiveHoleShape(), p.GetNetCode(), 0, p))
        for m in (pcbnew.F_Paste, pcbnew.B_Paste):      # a stencil opening drawn as its own pad
            if p.IsOnLayer(m) and not (p.IsOnLayer(pcbnew.F_Cu) or p.IsOnLayer(pcbnew.B_Cu)):
                obs.append(("paste", None, p.GetEffectiveShape(m), -1, 0, p))
    for t in board.GetTracks():
        if not t.GetBoundingBox().Intersects(box):
            continue
        if is_via(t):
            for l in LAYERS:
                obs.append(("cu", l, t.GetEffectiveShape(l), t.GetNetCode(), clr(t), t))
            obs.append(("hole", None, t.GetEffectiveHoleShape(), t.GetNetCode(), 0, t))
        else:
            obs.append(("cu", t.GetLayer(), t.GetEffectiveShape(t.GetLayer()), t.GetNetCode(), clr(t), t))
    for z in board.Zones():
        if z.GetIsRuleArea() and z.GetBoundingBox().Intersects(box):
            obs.append(("keep", None, z.Outline(), -1, 0, z))
    return obs


def via_ok(obs, me, q, r, drill, net, c0):
    disk, hole = pcbnew.SHAPE_CIRCLE(q, int(r)), pcbnew.SHAPE_CIRCLE(q, int(drill // 2))
    if not (EDGE.GetLeft() + EDGE_IN + r <= q.x <= EDGE.GetRight() - EDGE_IN - r
            and EDGE.GetTop() + EDGE_IN + r <= q.y <= EDGE.GetBottom() - EDGE_IN - r):
        return False
    for kind, l, shape, onet, c, item in obs:
        if item is me or (hasattr(item, "m_Uuid") and item.m_Uuid == me.m_Uuid):
            continue
        if kind == "pad":
            if onet != net:
                need = max(c, c0) + EPS
                if l in OUTER:
                    need = max(need, MM(A.other_gap))
            else:
                need = MM(A.own_gap) if l in OUTER else 0
            if need and shape.Collide(disk, int(need)):
                return False
        elif kind == "cu":
            if onet != net and shape.Collide(disk, int(max(c, c0) + EPS)):
                return False
        elif kind == "hole":
            if shape.Collide(hole, int(HOLE_TO_HOLE + EPS)):
                return False
            if onet != net and shape.Collide(disk, int(HOLE_CLEAR + EPS)):
                return False
        elif kind == "paste":
            if shape.Collide(disk, MM(A.other_gap)):
                return False
        elif kind == "keep":
            if shape.Collide(disk, MM(0.05)):
                return False
    return True


def seg_ok(obs, me, a, b, w, layer, net, c0):
    s = pcbnew.SHAPE_SEGMENT(a, b, int(w))
    for kind, l, shape, onet, c, item in obs:
        if hasattr(item, "m_Uuid") and item.m_Uuid == me.m_Uuid:
            continue
        if kind in ("pad", "cu"):
            if l == layer and onet != net and shape.Collide(s, int(max(c, c0) + EPS)):
                return False
        elif kind == "hole":
            if onet != net and shape.Collide(s, int(HOLE_CLEAR + EPS)):
                return False
        elif kind == "keep":
            if shape.Collide(s, MM(0.05)):
                return False
    return True


def pour_pieces():
    """Every filled piece of every pour, per copper layer: (net, shapely polygon in mm)."""
    out = {l: [] for l in LAYERS}
    for z in board.Zones():
        if z.GetIsRuleArea():
            continue
        for l in LAYERS:
            if not z.IsOnLayer(l):
                continue
            ps = z.GetFilledPolysList(l)
            for i in range(ps.OutlineCount()):
                o = ps.Outline(i)
                ext = [(mm(o.CPoint(j).x), mm(o.CPoint(j).y)) for j in range(o.PointCount())]
                holes = []
                for k in range(ps.HoleCount(i)):
                    h = ps.Hole(i, k)
                    holes.append([(mm(h.CPoint(j).x), mm(h.CPoint(j).y)) for j in range(h.PointCount())])
                if len(ext) >= 3:
                    poly = Polygon(ext, [h for h in holes if len(h) >= 3])
                    out[l].append((z.GetNetCode(), poly if poly.is_valid else poly.buffer(0)))
    return out


POUR_GAP = 0.3     # mm a pour pulls back from other copper here (the zones' clearance), for the cut test only
ORPHAN = 1.5       # mm2: a cut-off piece of pour smaller than this is not counted
NECK = 0.09        # mm: half the pours' smallest width (0.2 mm), a little under; thinner necks are not filled
_PIECES = {}


def pieces(poly):
    """Pieces of a pour that stay joined by necks the filler would keep."""
    g = poly.buffer(-NECK)
    return sum(1 for x in getattr(g, "geoms", [g]) if x.area > ORPHAN)


def cuts_a_pour(pours, q, r, net, segs):
    """Would a via at q and these new tracks [(layer, a, b, width)] split a piece off another net's pour?"""
    for l in LAYERS:
        cutter = Point(mm(q.x), mm(q.y)).buffer(mm(r) + POUR_GAP)
        for sl, a, b, w in segs:
            if sl == l:
                cutter = cutter.union(LineString([(mm(a.x), mm(a.y)), (mm(b.x), mm(b.y))]).buffer(mm(w) / 2 + POUR_GAP))
        for i, (znet, poly) in enumerate(pours[l]):
            if znet == net or not poly.intersects(cutter):
                continue
            if (l, i) not in _PIECES:
                _PIECES[(l, i)] = pieces(poly)
            if pieces(poly.difference(cutter)) > _PIECES[(l, i)]:
                return True
    return False


def stub_chain(p0, pad, net):
    """Top-layer segments that lead from the old via spot into the pad and serve nothing else, or None."""
    segs = [t for t in board.GetTracks() if not is_via(t) and t.GetLayer() == pcbnew.F_Cu and t.GetNetCode() == net]
    chain, at = [], p0
    pad_shape = pad.GetEffectiveShape(pcbnew.F_Cu)
    for _ in range(8):
        ends = [t for t in segs if t not in chain and at in (t.GetStart(), t.GetEnd())]
        if len(ends) != 1:
            return None
        t = ends[0]
        chain.append(t)
        at = t.GetEnd() if t.GetStart() == at else t.GetStart()
        if pad_shape.Collide(pcbnew.SHAPE_CIRCLE(at, 1), 0):
            return chain
    return None


def gap_to(shape, disk):
    """Distance in mm between a pad's copper and a via's ring, to 0.005 mm (4.0 when farther than that)."""
    lo, hi = 0.0, 4.0
    if not shape.Collide(disk, MM(hi)):
        return hi
    while hi - lo > 0.005:
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if shape.Collide(disk, MM(mid)) else (mid, hi)
    return round(lo, 2)


def add_track(a, b, w, layer, net):
    t = pcbnew.PCB_TRACK(board)
    t.SetStart(a)
    t.SetEnd(b)
    t.SetWidth(int(w))
    t.SetLayer(layer)
    t.SetNetCode(net)
    board.Add(t)
    return t


def angle_at(p, a, b):
    """Angle in degrees at p between the directions to a and to b."""
    v1, v2 = (a.x - p.x, a.y - p.y), (b.x - p.x, b.y - p.y)
    n1, n2 = math.hypot(*v1), math.hypot(*v2)
    if n1 < 1 or n2 < 1:
        return 180.0
    return math.degrees(math.acos(max(-1.0, min(1.0, (v1[0] * v2[0] + v1[1] * v2[1]) / (n1 * n2)))))


def join_carried(obs, pours, v, t, p0, q, r, net, c0):
    """Bring a track that ended at the old via spot p0 to the new spot q without leaving a sharp corner."""
    w, layer = t.GetWidth(), t.GetLayer()
    at_start = t.GetStart() == p0
    f = pcbnew.VECTOR2I(t.GetEnd() if at_start else t.GetStart())
    if angle_at(p0, f, q) >= 89.5:
        add_track(p0, q, w, layer, net)
        return "straight piece from the old spot"
    length = math.hypot(f.x - p0.x, f.y - p0.y)
    ux, uy = (f.x - p0.x) / length, (f.y - p0.y) / length
    along = (q.x - p0.x) * ux + (q.y - p0.y) * uy          # foot of q on the track, measured from p0
    off = abs((q.x - p0.x) * uy - (q.y - p0.y) * ux)       # q's distance from the track's line

    def set_end(pt):
        (t.SetStart if at_start else t.SetEnd)(pt)

    if off < MM(0.002) and along < length - MM(0.05):      # the new spot lies on the track
        set_end(q)
        return "shortened to the new spot"
    for back, corner in ((off, 135), (off / 2, 117), (0.0, 90)):
        d = along + back
        if d > length - MM(0.05):
            continue
        m = pcbnew.VECTOR2I(int(round(p0.x + ux * d)), int(round(p0.y + uy * d)))
        if seg_ok(obs, v, m, q, w, layer, net, c0) and not cuts_a_pour(pours, q, r, net, [(layer, m, q, w)]):
            set_end(m)
            add_track(m, q, w, layer, net)
            return "cut back %.2f mm and joined, corner %d degrees" % (mm(d), corner)
    # too short to cut back: turn the whole segment toward the new spot, if that leaves no sharp corner at its far end
    others = [u for u in board.GetTracks() if not is_via(u) and u.m_Uuid.AsString() != t.m_Uuid.AsString()
              and u.GetLayer() == layer and u.GetNetCode() == net and f in (u.GetStart(), u.GetEnd())]
    if (all(angle_at(f, u.GetEnd() if u.GetStart() == f else u.GetStart(), q) >= 89.5 for u in others)
            and seg_ok(obs, v, f, q, w, layer, net, c0) and not cuts_a_pour(pours, q, r, net, [(layer, f, q, w)])):
        set_end(q)
        return "turned toward the new spot from its far end"
    add_track(p0, q, w, layer, net)
    return "straight piece from the old spot, corner %.0f degrees" % angle_at(p0, f, q)


def main():
    moves, stuck = [], []
    pours = pour_pieces()
    for v, fp, own, oth in targets():
        p0, r, drill, net, c0 = pcbnew.VECTOR2I(v.GetPosition()), v.GetWidth(pcbnew.F_Cu) / 2, v.GetDrillValue(), v.GetNetCode(), clr(v)
        reach = MM(A.reach)
        obs = obstacles(p0, reach + MM(3))
        ends = [t for t in board.GetTracks() if not is_via(t) and t.GetNetCode() == net and p0 in (t.GetStart(), t.GetEnd())]
        chain = stub_chain(p0, own, net)
        chain_ids = {t.m_Uuid.AsString() for t in chain} if chain else set()
        carry = [t for t in ends if t.m_Uuid.AsString() not in chain_ids]   # tracks that must follow the via
        cls_w = v.GetNet().GetNetClassSlow().GetTrackWidth()
        stub_w = [w for w in dict.fromkeys([max([t.GetWidth() for t in chain], default=cls_w), cls_w, MM(0.3), MM(0.25), MM(0.2)])
                  if w <= max(cls_w, MM(0.3))]
        pc = own.GetPosition()
        n = int(A.reach / STEP)
        cands = []
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                dx, dy = i * STEP, j * STEP
                if math.hypot(dx, dy) <= A.reach and (i or j):
                    q = pcbnew.VECTOR2I(p0.x + MM(dx), p0.y + MM(dy))
                    cands.append((math.hypot(mm(q.x - pc.x), mm(q.y - pc.y)), math.hypot(dx, dy), q))
        cands.sort(key=lambda c: (round(c[0], 3), c[1]))
        done = fallback = None
        tried = 0
        for d_pad, d_old, q in cands:
            if not via_ok(obs, v, q, r, drill, net, c0):
                continue
            w_ok = next((w for w in stub_w if seg_ok(obs, v, pc, q, w, pcbnew.F_Cu, net, c0)), None)
            if w_ok is None:
                continue
            if not all(seg_ok(obs, v, p0, q, t.GetWidth(), t.GetLayer(), net, c0) for t in carry):
                continue
            new_segs = [(pcbnew.F_Cu, pc, q, w_ok)] + [(t.GetLayer(), p0, q, t.GetWidth()) for t in carry]
            tried += 1
            if cuts_a_pour(pours, q, r, net, new_segs):
                fallback = fallback or (q, w_ok, d_pad, d_old, True)
                if tried < 400:
                    continue
                break
            done = (q, w_ok, d_pad, d_old, False)
            break
        done = done or fallback
        name = f"{fp.GetReference()}.{own.GetNumber()}"
        if not done:
            stuck.append(dict(part=fp.GetReference(), pad=name, net=v.GetNetname(), at=[mm(p0.x), mm(p0.y)]))
            print("  stuck", name, v.GetNetname(), flush=True)
            continue
        q, w_ok, d_pad, d_old, cut = done
        disk0, disk1 = pcbnew.SHAPE_CIRCLE(p0, int(r)), pcbnew.SHAPE_CIRCLE(q, int(r))
        oth_shape = oth.GetEffectiveShape(pcbnew.F_Cu)
        before, after = (gap_to(oth_shape, d) for d in (disk0, disk1))
        for t in chain or []:
            board.Remove(t)
        v.SetPosition(q)
        add_track(pc, q, w_ok, pcbnew.F_Cu, net)
        if A.soft_corners:
            how = [join_carried(obs, pours, v, t, p0, q, r, net, c0) for t in carry]
        else:
            how = ["straight piece from the old spot" for t in carry if add_track(p0, q, t.GetWidth(), t.GetLayer(), net)]
        moves.append(dict(part=fp.GetReference(), value=fp.GetValue(), pad=name, net=v.GetNetname(),
                          other_pad=f"{fp.GetReference()}.{oth.GetNumber()}", other_net=oth.GetNetname(),
                          was=[mm(p0.x), mm(p0.y)], now=[mm(q.x), mm(q.y)], moved_mm=round(d_old, 2),
                          ring_to_other_pad_was=before, ring_to_other_pad_now=after,
                          stub_width_mm=mm(w_ok), old_stub_segments_removed=len(chain or []), cuts_a_pour=cut,
                          tracks_extended=[dict(layer=board.GetLayerName(t.GetLayer()), width_mm=mm(t.GetWidth()), how=h)
                                           for t, h in zip(carry, how)]))
        print(f"  moved {name} {v.GetNetname()} by {d_old:.2f} mm: ring to {fp.GetReference()}.{oth.GetNumber()} "
              f"({oth.GetNetname()}) {before:.2f} -> {after:.2f} mm" + (" (cuts a piece off a pour)" if cut else ""), flush=True)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    board.Save(str(A.dst))
    for ext in (".kicad_pro", ".kicad_dru"):          # the project carries the net classes; keep it with the board
        if A.src.with_suffix(ext).exists():
            shutil.copy(A.src.with_suffix(ext), A.dst.with_suffix(ext))
    rep = dict(source=A.src.name, other_gap_mm=A.other_gap, own_gap_mm=A.own_gap, reach_mm=A.reach, moved=len(moves),
               stuck=stuck, moves=moves)
    A.dst.with_suffix(".moves.json").write_text(json.dumps(rep, indent=1))
    print(f"moved {len(moves)}, stuck {len(stuck)} {[s['pad'] for s in stuck]}")


main()
