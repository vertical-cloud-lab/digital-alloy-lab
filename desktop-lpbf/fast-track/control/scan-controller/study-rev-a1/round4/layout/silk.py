#!/usr/bin/env python3
"""Round 4's top silkscreen: every text placed where it is readable, and no two texts touching.

Called by build_round4.py as silk.apply(board, say). What it places, in this order:
  1. connector pin numbers and names (J1, J3, J4, J9), "5 V max" at IN4, RESET at SW2, the two jumpers' names;
  2. each test point's reference and, beside it, the name of the signal on it;
  3. every other reference designator;
  4. the block and domain names the board already had (moved only when something above needs their spot).
Text is JLCPCB's 1.0 mm tall with 0.15 mm lines wherever a free spot exists near the part; if not, 0.8 mm with
0.15 mm lines. A text never lies on a pad's solder-mask opening, on a footprint's silkscreen outline, under a part's
body, within 0.5 mm of the board edge, under a mounting screw's washer, or on another text. Sizes used for the
tests are the drawn strokes' (KiCad's text box is looser).
"""
import math

import pcbnew
from shapely import STRtree
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

MM, mm = pcbnew.FromMM, pcbnew.ToMM
SIZES = [(1.0, 0.15), (0.8, 0.15)]      # (height, line width): JLCPCB's standard legend first
DIGITS = [(1.0, 0.15), (0.8, 0.15), (0.7, 0.15)]   # pin numbers behind a connector's pads
PAD_GAP = 0.15        # text to a pad's copper (the mask opening is 0.05 mm outside the copper)
SILK_GAP = 0.10       # text to a footprint's silkscreen outline
TEXT_GAP = 0.12       # text to text (drawn strokes' boxes)
ALONG = 0.30          # more room at each end of a text along its reading direction, so two never read as one
BARRIER_IN = 0.5      # a text may reach this far into a 3.5 mm isolation band, no further
EDGE_GAP = 0.6        # text to the board edge
WASHER_R = 3.7        # mm: a 7 mm washer with 0.2 mm of play

PIN_NAMES = {
    "J1": {"1": "+24V", "2": "GND"},
    "J3": {"1": "GATE", "2": "GND", "3": "AOUT", "4": "GND"},
    "J4": {"1": "IN1", "2": "IN2", "3": "IN3", "4": "IN4", "5": "0V", "6": "IN5"},
    "J9": {"1": "RESET", "2": "GND"},
}
# block names that move on purpose: (dx, dy) from where rev A had them
BLOCK_SHIFT = {
    # the three lines stay together, above the two pin names that now sit left of J9
    "GATE PERMIT": (0.0, -3.4), "logic only, no code": (0.0, -3.4), "RP2350 reads it only": (0.0, -3.4),
    # up into the open middle of the island: beside "5 V max" it would read as the whole island's limit
    "FIELD (isolated)": (0.0, -13.0),
}
# rev A's "USB" stood beside the SERVICE jumper JP1, where it reads as the jumper's name; the Pico's socket needs none
BLOCK_DROP = {"USB"}
# what a person at the bench calls each test point's signal: the net name, without the leading "+"
TP_NAME = lambda net: net.lstrip("+")       # noqa: E731


def V(x, y):
    return pcbnew.VECTOR2I(MM(x), MM(y))


def to_shapely(ps):
    out = []
    for i in range(ps.OutlineCount()):
        o = ps.Outline(i)
        pts = [(mm(o.CPoint(k).x), mm(o.CPoint(k).y)) for k in range(o.PointCount())]
        if len(pts) < 3:
            continue
        holes = []
        for j in range(ps.HoleCount(i)):
            h = ps.Hole(i, j)
            hp = [(mm(h.CPoint(k).x), mm(h.CPoint(k).y)) for k in range(h.PointCount())]
            if len(hp) >= 3:
                holes.append(hp)
        g = Polygon(pts, holes)
        out.append(g if g.is_valid else g.buffer(0))
    return out


def bbox_of(geoms):
    xs0, ys0, xs1, ys1 = zip(*(g.bounds for g in geoms))
    return (min(xs0), min(ys0), max(xs1), max(ys1))


class Silk:
    def __init__(self, board, say):
        self.b, self.say = board, say
        self.hard, self.hard_tag = [], []          # geometry, (kind, ref)
        self.cores, self.core_ref = [], []         # each part's pads and body as one box
        self.court, self.court_ref = [], []
        self.vias = []
        self.placed = []                           # (x0, y0, x1, y1, label), grown by ALONG in the reading direction
        self.reserved = []                         # boxes of the block names, which other texts avoid if they can
        self.core = {}
        self._ink = {}
        self.log = {"texts": [], "not_placed": [], "notes": []}
        self._statics()

    # ---------------------------------------------------------------- static obstacles
    def _statics(self):
        b = self.b
        ps = pcbnew.SHAPE_POLY_SET()
        b.GetBoardPolygonOutlines(ps)
        self.inside = unary_union(to_shapely(ps)).buffer(-EDGE_GAP)
        for fp in b.GetFootprints():
            ref = fp.GetReference()
            geoms, body = [], []
            for pad in fp.Pads():
                if pad.IsOnLayer(pcbnew.F_Cu) or pad.IsOnLayer(pcbnew.F_Mask):
                    q = pcbnew.SHAPE_POLY_SET()
                    pad.TransformShapeToPolygon(q, pcbnew.F_Cu, MM(PAD_GAP), MM(0.01), pcbnew.ERROR_OUTSIDE)
                    for g in to_shapely(q):
                        self._hard(g, "pad", ref)
                        geoms.append(g)
                elif pad.GetDrillSize().x > 0:
                    p = pad.GetPosition()
                    g = Point(mm(p.x), mm(p.y)).buffer(mm(pad.GetDrillSize().x) / 2 + 0.25)
                    self._hard(g, "hole", ref)
                    geoms.append(g)
            for g_ in fp.GraphicalItems():
                if g_.GetClass() != "PCB_SHAPE":
                    continue
                if g_.GetLayer() == pcbnew.F_SilkS:
                    q = pcbnew.SHAPE_POLY_SET()
                    g_.TransformShapeToPolygon(q, pcbnew.F_SilkS, MM(SILK_GAP), MM(0.01), pcbnew.ERROR_OUTSIDE)
                    for g in to_shapely(q):
                        self._hard(g, "outline", ref)
                elif g_.GetLayer() == pcbnew.F_Fab:
                    bb = g_.GetBoundingBox()
                    body.append(box(mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())))
            if body and fp.GetLayer() == pcbnew.F_Cu:
                bx = box(*bbox_of(body))
                self._hard(bx, "body", ref)
                geoms.append(bx)
            if ref.startswith("MH"):
                p = fp.GetPosition()
                self._hard(Point(mm(p.x), mm(p.y)).buffer(WASHER_R + 0.1), "washer", ref)
            if geoms:
                self.core[ref] = bbox_of(geoms)
                self.cores.append(box(*self.core[ref]))
                self.core_ref.append(ref)
            cy = fp.GetCourtyard(fp.GetLayer()).BBox()
            if cy.GetWidth() > 0 and fp.GetLayer() == pcbnew.F_Cu:
                self.court.append(box(mm(cy.GetLeft()), mm(cy.GetTop()), mm(cy.GetRight()), mm(cy.GetBottom())))
                self.court_ref.append(ref)
        for d in b.GetDrawings():
            if d.GetLayer() == pcbnew.F_SilkS and d.GetClass() == "PCB_SHAPE":
                q = pcbnew.SHAPE_POLY_SET()
                d.TransformShapeToPolygon(q, pcbnew.F_SilkS, MM(SILK_GAP), MM(0.01), pcbnew.ERROR_OUTSIDE)
                for g in to_shapely(q):
                    self._hard(g, "line", "board")
        self.top_tracks = []
        for t in b.GetTracks():
            if t.GetClass() == "PCB_VIA":
                p = t.GetPosition()
                self.vias.append(Point(mm(p.x), mm(p.y)).buffer(mm(t.GetDrillValue()) / 2 + 0.05))
            elif t.GetLayer() == pcbnew.F_Cu:
                a, e = t.GetStart(), t.GetEnd()
                self.top_tracks.append(LineString([(mm(a.x), mm(a.y)), (mm(e.x), mm(e.y))]).buffer(mm(t.GetWidth()) / 2 + 0.15))
        self.track_tree = STRtree(self.top_tracks)
        for z in b.Zones():
            if z.GetIsRuleArea() and "barrier" in z.GetZoneName().lower():
                for g in to_shapely(z.Outline()):
                    g = g.buffer(-BARRIER_IN)
                    if not g.is_empty:
                        self._hard(g, "barrier", "board")
        self.tree = STRtree(self.hard)
        self.core_tree = STRtree(self.cores)
        self.court_tree = STRtree(self.court)
        self.via_tree = STRtree(self.vias)

    def _hard(self, g, kind, ref):
        self.hard.append(g)
        self.hard_tag.append((kind, ref))

    # ---------------------------------------------------------------- text metrics
    def ink(self, s, size, thick, ang):
        """The drawn strokes' box relative to the text's position: (dx0, dy0, dx1, dy1)."""
        key = (s, size, thick, ang)
        if key not in self._ink:
            t = pcbnew.PCB_TEXT(self.b)
            t.SetText(s)
            t.SetLayer(pcbnew.F_SilkS)
            t.SetTextSize(V(size, size))
            t.SetTextThickness(MM(thick))
            t.SetTextAngleDegrees(ang)
            t.SetPosition(V(50, 50))
            q = pcbnew.SHAPE_POLY_SET()
            t.TransformTextToPolySet(q, 0, MM(0.005), pcbnew.ERROR_OUTSIDE)
            e = q.BBox()
            self._ink[key] = (mm(e.GetLeft()) - 50, mm(e.GetTop()) - 50, mm(e.GetRight()) - 50, mm(e.GetBottom()) - 50)
        return self._ink[key]

    # ---------------------------------------------------------------- tests
    @staticmethod
    def grown(bx, ang):
        x0, y0, x1, y1 = bx
        return (x0, y0 - ALONG, x1, y1 + ALONG) if ang else (x0 - ALONG, y0, x1 + ALONG, y1)

    def blockers(self, bx, ignore=(), ang=0):
        """What a text box would touch: [(kind, ref)]; empty when the spot is free."""
        out = []
        g = box(*bx)
        if not self.inside.contains(g):
            out.append(("edge", "board"))
        for i in self.tree.query(g, predicate="intersects"):
            if self.hard_tag[i] not in ignore:
                out.append(self.hard_tag[i])
        x0, y0, x1, y1 = self.grown(bx, ang)
        for (a0, b0, a1, b1, lab) in self.placed:
            if x0 - TEXT_GAP < a1 and a0 - TEXT_GAP < x1 and y0 - TEXT_GAP < b1 and b0 - TEXT_GAP < y1:
                out.append(("text", lab))
        return out

    def soft(self, bx, own):
        g = box(*bx)
        pen = 0.0
        for i in self.court_tree.query(g, predicate="intersects"):
            if self.court_ref[i] != own:
                pen += 2.5 * self.court[i].intersection(g).area
        pen += 0.6 * len(self.via_tree.query(g, predicate="intersects"))
        x0, y0, x1, y1 = bx
        if any(x0 < a1 and a0 < x1 and y0 < b1 and b0 < y1 for (a0, b0, a1, b1) in self.reserved):
            pen += 3.0
        return pen

    def owner_ok(self, bx, own, slack=0.0):
        """True when the text is nearer to its own part than to any other part."""
        if own not in self.core:
            return True
        g = box(*bx)
        d_own = g.distance(box(*self.core[own]))
        for i in self.core_tree.query(g.buffer(d_own + 0.05 + slack), predicate="intersects"):
            r = self.core_ref[i]
            if r != own and self.cores[i].distance(g) < d_own - slack - 1e-6:
                return False
        return True

    # ---------------------------------------------------------------- placing
    def commit(self, obj, s, x, y, size, thick, ang, label, kind):
        obj.SetTextSize(V(size, size))
        obj.SetTextThickness(MM(thick))
        obj.SetTextAngleDegrees(ang)
        obj.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
        obj.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
        obj.SetPosition(V(x, y))
        obj.SetVisible(True)
        i = self.ink(s, size, thick, ang)
        bx = (x + i[0], y + i[1], x + i[2], y + i[3])
        self.placed.append((*self.grown(bx, ang), label))
        self.log["texts"].append({"text": s, "for": label, "kind": kind, "x": round(x, 3), "y": round(y, 3), "angle": ang,
                                  "height": size, "line": thick})
        return bx

    def new_text(self, s):
        t = pcbnew.PCB_TEXT(self.b)
        t.SetText(s)
        t.SetLayer(pcbnew.F_SilkS)
        self.b.Add(t)
        return t

    def try_at(self, s, x, y, ang, sizes=SIZES, ignore=()):
        """The first size that is free at exactly (x, y): (size, thick) or None."""
        for size, thick in sizes:
            i = self.ink(s, size, thick, ang)
            if not self.blockers((x + i[0], y + i[1], x + i[2], y + i[3]), ignore, ang):
                return size, thick
        return None

    def fixed(self, s, spots, label, kind, sizes=SIZES, ignore=(), obj=None):
        """Place text `s` at the first free spot of `spots` [(x, y, angle)]. Returns the box, or None."""
        for (x, y, ang) in spots:
            got = self.try_at(s, x, y, ang, sizes, ignore)
            if got:
                return self.commit(obj or self.new_text(s), s, x, y, got[0], got[1], ang, label, kind)
        return None

    def around(self, s, anchor, label, kind, own=None, sizes=SIZES, gaps=None, angles=(0, 90), ignore=(), obj=None,
               size_cost=2.0, need_owner=True, prefer=None):
        """Place text `s` beside the box `anchor`, as near as a free spot allows. Returns the box, or None."""
        gaps = gaps or (0.15, 0.4, 0.7, 1.0, 1.4, 1.8, 2.3, 2.8)
        x0, y0, x1, y1 = anchor
        acx, acy = (x0 + x1) / 2, (y0 + y1) / 2
        cands = []
        for k, (size, thick) in enumerate(sizes):
            for ang in angles:
                i = self.ink(s, size, thick, ang)
                w, h = i[2] - i[0], i[3] - i[1]
                ox, oy = -(i[0] + i[2]) / 2, -(i[1] + i[3]) / 2        # text position for a centered ink box
                for g in gaps:
                    spots = []
                    n = max(1, int((x1 - x0 + w) / 0.25))
                    for q in range(n + 1):
                        cx = x0 - w / 2 + (x1 - x0 + w) * q / n
                        spots += [(cx, y0 - g - h / 2, "above"), (cx, y1 + g + h / 2, "below")]
                    n = max(1, int((y1 - y0 + h) / 0.25))
                    for q in range(n + 1):
                        cy = y0 - h / 2 + (y1 - y0 + h) * q / n
                        spots += [(x0 - g - w / 2, cy, "left"), (x1 + g + w / 2, cy, "right")]
                    for cx, cy, side in spots:
                        cost = math.hypot(cx - acx, cy - acy) + k * size_cost + (0.35 if ang else 0.0)
                        if prefer and side in prefer:
                            cost -= prefer[side]
                        cands.append((cost, cx, cy, w, h, ox, oy, size, thick, ang))
        cands.sort(key=lambda c: c[0])
        best = None
        for (cost, cx, cy, w, h, ox, oy, size, thick, ang) in cands:
            if best and cost >= best[0]:
                break
            bx = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
            if self.blockers(bx, ignore, ang):
                continue
            if need_owner and own and not self.owner_ok(bx, own):
                continue
            total = cost + self.soft(bx, own)
            if best is None or total < best[0]:
                best = (total, cx + ox, cy + oy, size, thick, ang)
        if best is None:
            return None
        _, x, y, size, thick, ang = best
        return self.commit(obj or self.new_text(s), s, x, y, size, thick, ang, label, kind)


# ------------------------------------------------------------------------------------------------ the board's labels
def pad_xy(board, ref, num):
    fp = board.FindFootprintByReference(ref)
    for p in fp.Pads():
        if p.GetNumber() == num:
            return mm(p.GetPosition().x), mm(p.GetPosition().y)
    raise SystemExit(f"no pad {ref}.{num}")


def pad_box(board, ref, num):
    fp = board.FindFootprintByReference(ref)
    for p in fp.Pads():
        if p.GetNumber() == num:
            bb = p.GetBoundingBox()
            return (mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))
    raise SystemExit(f"no pad {ref}.{num}")


def connector_labels(S, board, parts):
    miss = []

    def need(bx, what):
        if bx is None:
            miss.append(what)
        return bx

    # --- J3 (laser): the parts behind its pins leave no room for names there, so the names are a list beside the
    #     connector, and each pin carries its number behind its pad.
    j3 = S.core["J3"]
    names = PIN_NAMES["J3"]
    lines = [f"{n} {names[n]}" for n in sorted(names)]
    w = max(S.ink(s, 1.0, 0.15, 0)[2] - S.ink(s, 1.0, 0.15, 0)[0] for s in lines)
    x_mid = j3[2] + 0.45 + w / 2
    for k, s in enumerate(lines):
        need(S.fixed(s, [(x_mid, 94.0 + 1.6 * k, 0), (x_mid + 0.2, 94.0 + 1.6 * k, 0), (x_mid, 93.7 + 1.55 * k, 0)], "J3", "pin name"),
             f"J3 list line {s!r}")
    pin_digits(S, board, "J3")
    # --- J4 (status inputs): each pin's name heads its column, above the pin's series resistor; numbers behind the pads
    j4 = board.FindFootprintByReference("J4")
    names = {n: v for n, v in PIN_NAMES["J4"].items() if any(p.GetNumber() == n for p in j4.Pads())}
    tops = []
    for n in sorted(names):
        x, y = pad_xy(board, "J4", n)
        top = pad_box(board, "J4", n)[1]
        for r, c in S.core.items():
            if r != "J4" and c[0] - 0.3 < x < c[2] + 0.3 and 80.0 < c[3] < top + 0.1:
                top = min(top, c[1])
        for v in S.vias:
            vx, vy = v.centroid.x, v.centroid.y
            if abs(vx - x) < 1.3 and 80.0 < vy < top + 0.5:
                top = min(top, vy - 0.45)
        tops.append(top)
    y_name = min(tops) - 0.95
    for n in sorted(names):
        x, _ = pad_xy(board, "J4", n)
        need(S.fixed(names[n], [(x, y_name, 0), (x, y_name - 0.3, 0), (x, y_name - 0.6, 0)], "J4", "pin name"), f"J4 pin {n} name")
    x4, _ = pad_xy(board, "J4", "4")
    need(S.fixed("5 V\nmax", [(x4, y_name - 2.5, 0), (x4, y_name - 2.8, 0), (x4, y_name - 3.1, 0)], "J4", "limit"), "5 V max at IN4")
    pin_digits(S, board, "J4")
    # --- J1 (24 V in): pin 1's name runs up beside the fuse above it, pin 2's sits above its pad
    j1 = S.core["J1"]
    x1, _ = pad_xy(board, "J1", "1")
    x2, _ = pad_xy(board, "J1", "2")
    f1 = S.core.get("F1", (x1 - 1, j1[1] - 5, x1 + 1, j1[1]))
    need(S.fixed("1 +24V", [(f1[0] - 0.85, j1[1] - 3.2, 90), (f1[0] - 1.0, j1[1] - 3.4, 90), (f1[0] - 1.2, j1[1] - 3.6, 90)], "J1", "pin name")
         or S.around("1 +24V", (f1[0], f1[1], f1[2], j1[1]), "J1", "pin name", need_owner=False, prefer={"left": 1.0}), "J1 pin 1")
    need(S.fixed("2 GND", [(x2 + 0.3, j1[1] - 0.95, 0), (x2 + 0.6, j1[1] - 1.1, 0), (x2 + 1.0, j1[1] - 1.3, 0)], "J1", "pin name")
         or S.around("2 GND", (x2 - 1, j1[1] - 0.5, x2 + 1, j1[1]), "J1", "pin name", need_owner=False, prefer={"above": 1.0}), "J1 pin 2")
    # --- J9 (remote RESET button), if this board has it: names left of the two pins
    if "J9" in parts:
        for n in ("1", "2"):
            bx = pad_box(board, "J9", n)
            s = f"{PIN_NAMES['J9'][n]} {n}"
            need(S.around(s, bx, "J9", "pin name", angles=(0,), need_owner=False, prefer={"left": 3.0}), f"J9 pin {n}")
    # --- RESET at SW2, and the two jumpers by name
    for ref, s in (("SW2", "RESET"), ("JP2", "T_MAX 430 ms"), ("JP1", "SERVICE")):
        if ref in S.core:
            need(S.around(s, S.core[ref], ref, "name", own=ref, need_owner=False), f"{s} at {ref}")
    return miss


def pin_digits(S, board, ref):
    """A digit behind each pin (the side away from the board edge): one size for the whole connector, the largest
    that fits behind every pin."""
    fp = board.FindFootprintByReference(ref)
    pads = sorted(fp.Pads(), key=lambda p: int(p.GetNumber()))

    def spot(pad, size, thick):
        n = pad.GetNumber()
        i = S.ink(n, size, thick, 0)
        x, top = mm(pad.GetPosition().x), mm(pad.GetBoundingBox().GetTop())
        y = top - PAD_GAP - 0.01 - i[3]              # the digit's foot just behind the pad
        best = None
        for k, dx in enumerate((0.0, -0.75, 0.75, -0.9, 0.9, -1.05, 1.05)):
            px = x + dx - (i[0] + i[2]) / 2
            bx = (px + i[0], y + i[1], px + i[2], y + i[3])
            if S.blockers(bx):
                continue
            g = box(*bx)            # a digit beside the pin's track reads better than one printed across it
            on_track = sum(S.top_tracks[j].intersection(g).area for j in S.track_tree.query(g, predicate="intersects"))
            cost = (round(on_track, 2), k)
            if best is None or cost < best[0]:
                best = (cost, px, y)
        return best[1:] if best else None

    for size, thick in DIGITS:
        spots = [spot(p, size, thick) for p in pads]
        if all(spots):
            for p, (x, y) in zip(pads, spots):
                S.commit(S.new_text(p.GetNumber()), p.GetNumber(), x, y, size, thick, 0, ref, "pin number")
            if size < 1.0:
                S.log["notes"].append(f"{ref}: pin numbers are {size} mm tall, the largest that fits behind every pad")
            return
    for p in pads:
        for size, thick in DIGITS:
            got = spot(p, size, thick)
            if got:
                S.commit(S.new_text(p.GetNumber()), p.GetNumber(), got[0], got[1], size, thick, 0, ref, "pin number")
                break
        else:
            S.log["notes"].append(f"{ref} pin {p.GetNumber()}: no room for a digit behind the pad")


def test_points(S, board, parts):
    miss = []
    for ref in sorted((r for r in parts if r.startswith("TP")), key=lambda r: int(r[2:])):
        fp = board.FindFootprintByReference(ref)
        name = TP_NAME(parts[ref].pins["1"])
        core = S.core[ref]
        # reference and name as one line "TPnn NAME" when a spot allows it, else each on its own
        whole = f"{ref} {name}"
        done = False
        for size, thick in SIZES:
            iw = S.ink(whole, size, thick, 0)
            ir = S.ink(ref, size, thick, 0)
            inm = S.ink(name, size, thick, 0)
            w, h = iw[2] - iw[0], iw[3] - iw[1]
            wr, wn = ir[2] - ir[0], inm[2] - inm[0]
            gap = w - wr - wn
            cx, cy = (core[0] + core[2]) / 2, (core[1] + core[3]) / 2
            spots = []
            for g in (0.15, 0.4, 0.7, 1.0):
                spots += [(core[2] + g, cy), (core[0] - g - w, cy), (cx - w / 2, core[1] - g - h / 2), (cx - w / 2, core[3] + g + h / 2),
                          (core[0], core[1] - g - h / 2), (core[2] - w, core[1] - g - h / 2), (core[0], core[3] + g + h / 2),
                          (core[2] - w, core[3] + g + h / 2)]
            for (lx, my) in spots:                      # lx: left end of the line, my: its middle height
                bx = (lx, my - h / 2, lx + w, my + h / 2)
                if S.blockers(bx) or not S.owner_ok(bx, ref, slack=0.3):
                    continue
                xr = lx - ir[0]
                yr = my - (ir[1] + ir[3]) / 2
                S.commit(fp.Reference(), ref, xr, yr, size, thick, 0, ref, "test point reference")
                xn = lx + wr + gap - inm[0]
                yn = my - (inm[1] + inm[3]) / 2
                S.commit(S.new_text(name), name, xn, yn, size, thick, 0, ref, "test point signal")
                done = True
                break
            if done:
                break
        if done:
            continue
        # stacked: the reference beside the pad and the name beside the reference, away from the pad
        r_box = S.around(ref, core, ref, "test point reference", own=ref, obj=fp.Reference())
        if r_box is None:
            r_box = S.around(ref, core, ref, "test point reference", own=ref, obj=fp.Reference(), need_owner=False,
                             gaps=(0.15, 0.4, 0.7, 1.0, 1.4, 1.8, 2.3, 2.8, 3.5, 4.5))
        if r_box is None:
            miss.append(f"{ref} reference")
            continue
        both = (min(core[0], r_box[0]), min(core[1], r_box[1]), max(core[2], r_box[2]), max(core[3], r_box[3]))
        n_box = S.around(name, r_box, ref, "test point signal", need_owner=False, gaps=(0.15, 0.3, 0.5)) or \
            S.around(name, both, ref, "test point signal", need_owner=False, gaps=(0.15, 0.4, 0.7, 1.0, 1.4, 1.8, 2.3, 2.8, 3.5))
        if n_box is None:
            miss.append(f"{ref} signal name {name}")
    return miss


def references(S, board, skip):
    fps = [fp for fp in board.GetFootprints() if fp.GetReference() not in skip]

    def crowd(fp):
        c = box(*S.core[fp.GetReference()]) if fp.GetReference() in S.core else None
        return -len(S.core_tree.query(c.buffer(3.0), predicate="intersects")) if c is not None else 0

    miss = []
    for fp in sorted(fps, key=lambda f: (crowd(f), f.GetReference())):
        ref = fp.GetReference()
        if ref not in S.core:
            continue
        txt = fp.Reference()
        if txt.GetLayer() != pcbnew.F_SilkS:
            continue
        core = S.core[ref]
        bx = S.around(ref, core, ref, "reference", own=ref, obj=txt)
        if bx is None:      # nothing nearer to this part than to a neighbor: take the nearest free spot
            bx = S.around(ref, core, ref, "reference", own=ref, obj=txt, need_owner=False,
                          gaps=(0.15, 0.4, 0.7, 1.0, 1.4, 1.8, 2.3, 2.8, 3.5, 4.5, 5.5))
            if bx is not None:
                S.log["notes"].append(f"{ref}: its reference is as near to a neighbor as to its own part")
        if bx is None:
            miss.append(ref)
    return miss


def text_middle(t):
    """Where a text's drawn strokes are centered now."""
    q = pcbnew.SHAPE_POLY_SET()
    t.TransformTextToPolySet(q, 0, MM(0.005), pcbnew.ERROR_OUTSIDE)
    e = q.BBox()
    return ((mm(e.GetLeft()) + mm(e.GetRight())) / 2, (mm(e.GetTop()) + mm(e.GetBottom())) / 2,
            (mm(e.GetLeft()), mm(e.GetTop()), mm(e.GetRight()), mm(e.GetBottom())))


def block_labels(S, board, keep):
    """The free texts the board already had: left where they are if still free, else moved to the nearest free spot."""
    miss, moved = [], []
    for t, s in keep:
        size = max(1.0, round(mm(t.GetTextSize().y), 2))
        thick = max(0.15, round(mm(t.GetTextThickness()), 3))
        ang = int(round(t.GetTextAngleDegrees())) % 180
        t.SetTextSize(V(size, size))
        t.SetTextThickness(MM(thick))
        mx, my, _ = text_middle(t)
        dx, dy = BLOCK_SHIFT.get(s.strip(), (0.0, 0.0))
        mx, my = mx + dx, my + dy
        i = S.ink(s, size, thick, ang)
        cx, cy = mx - (i[0] + i[2]) / 2, my - (i[1] + i[3]) / 2
        spots = [(cx, cy, ang)]
        for r in (0.4, 0.8, 1.2, 1.6, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0, 15.0):
            for a in range(0, 360, 15):
                spots.append((cx + r * math.cos(math.radians(a)), cy + 0.6 * r * math.sin(math.radians(a)), ang))
        ignore = (("barrier", "board"),) if "BARRIER" in s else ()
        bx = S.fixed(s, spots, "board", "block name", sizes=[(size, thick)], ignore=ignore, obj=t)
        if bx is None:
            say = S.say
            i0 = S.ink(s, size, thick, ang)
            say(f"   block name {s!r} has no free spot within 15 mm; at its old place it meets", sorted(set(S.blockers((cx + i0[0], cy + i0[1], cx + i0[2], cy + i0[3]), ignore, ang)))[:6])
        if bx is None and size > 1.0:
            bx = S.fixed(s, spots, "board", "block name", sizes=[(1.0, 0.15)], ignore=ignore, obj=t)
        if bx is None:
            miss.append(s)
            board.RemoveNative(t)
        else:
            d = math.hypot((bx[0] + bx[2]) / 2 - mx, (bx[1] + bx[3]) / 2 - my)
            if d > 0.05:
                moved.append({"text": s, "moved_mm": round(d, 2)})
    S.log["block_names_moved"] = moved
    return miss


def apply(board, say):
    import design as D
    parts = {p.ref: p for p in D.PARTS}
    S = Silk(board, say)
    # the board's own free texts: the old pin label at J1 goes (replaced below); the rest are placed last, and
    # until then other texts keep off their spots if they can
    keep = []
    for d in list(board.GetDrawings()):
        if d.GetClass() == "PCB_TEXT" and d.GetLayer() == pcbnew.F_SilkS:
            s = d.GetText()
            if s.strip() == "+24V  GND" or s.strip() in BLOCK_DROP:
                board.RemoveNative(d)
                S.log["notes"].append(f"rev A's text {s.strip()!r} is not on round 4")
                continue
            keep.append((d, s))
            S.reserved.append(text_middle(d)[2])
    miss = connector_labels(S, board, parts)
    miss += test_points(S, board, parts)
    dropped = block_labels(S, board, keep)
    S.reserved = []
    done = {r for r in parts if r.startswith("TP")}
    miss += [f"{r} reference" for r in references(S, board, done)]
    sizes = {}
    for t in S.log["texts"]:
        sizes[t["height"]] = sizes.get(t["height"], 0) + 1
    S.log["summary"] = {"texts": len(S.log["texts"]), "by_height_mm": {str(k): v for k, v in sorted(sizes.items(), reverse=True)},
                        "not_placed": miss, "block_names_dropped": dropped}
    S.log["not_placed"] = miss
    say(f"   silkscreen: {len(S.log['texts'])} texts, by height {S.log['summary']['by_height_mm']}; not placed: {miss}; "
        f"block names dropped: {dropped}; moved: {S.log['block_names_moved']}")
    for n in S.log["notes"]:
        say("   note:", n)
    return S.log
