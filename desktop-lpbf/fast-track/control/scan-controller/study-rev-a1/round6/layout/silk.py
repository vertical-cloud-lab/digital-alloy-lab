#!/usr/bin/env python3
"""Round 4's top silkscreen: every text placed where it is readable, and no two texts touching.

Round 6 (this copy): build_round6.py does NOT call apply(). Round 6 starts from round 4's final board, which carries
everything apply() places, and apply() is not made to run twice: on that board it prints 46 texts a second time and
moves 53 references (tried on a scratch copy, 2026-12-26), so apply() now stops on a board that already has its
texts. Round 6 keeps round 4's silkscreen and uses the pieces below (Silk, tp_halos, references, text_middle) only to
place the reference of a part it adds, with every text already printed as an obstacle (build_round6.py,
place_references). The rest of this file is round 4's, unchanged.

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
BLOCK_ALONG = 1.0     # the same for a block's title, which must not read as part of a signal name beside it
BARRIER_IN = 0.5      # a text may reach this far into a 3.5 mm isolation band, no further
EDGE_GAP = 0.6        # text to the board edge
WASHER_R = 3.7        # mm: a 7 mm washer with 0.2 mm of play
TP_NEAR = 1.0         # a test point's name sits within this of its pad when a spot allows it (2.0 at most)
TP_OWN = 0.5          # and is nearer to its own pad than to any other test point's pad by this much
TP_HALO = 0.35        # no other text comes nearer to a test point's pad than its name plus this
TP_RING = 0.65        # how near a text can come to a test point's pad: its footprint's silkscreen ring is in the way

PIN_NAMES = {
    "J1": {"1": "+24V", "2": "GND"},
    "J3": {"1": "GATE", "2": "GND", "3": "AOUT", "4": "GND"},
    "J4": {"1": "IN1", "2": "IN2", "3": "IN3", "4": "IN4", "5": "0V", "6": "RESET"},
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
        self.halos = []                            # (circle around a test point's pad, its reference): only its own texts go in
        self.held = []                             # (box, reference): where a test point's reference would stand; names keep off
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

    def blockers(self, bx, ignore=(), ang=0, along=0.0):
        """What a text box would touch: [(kind, ref)]; empty when the spot is free. `along` asks for that much more
        room at each end of the text."""
        out = []
        g = box(*bx)
        if not self.inside.contains(g):
            out.append(("edge", "board"))
        for i in self.tree.query(g, predicate="intersects"):
            if self.hard_tag[i] not in ignore:
                out.append(self.hard_tag[i])
        for (hg, href) in self.halos:
            if ("halo", href) not in ignore and ("halo", "*") not in ignore and hg.intersects(g):
                out.append(("halo", href))
        if ("held", "*") not in ignore:
            for (hg, href) in self.held:
                if hg.intersects(g):
                    out.append(("held", href))
        x0, y0, x1, y1 = self.grown(bx, ang)
        if along:
            x0, y0, x1, y1 = (x0, y0 - along, x1, y1 + along) if ang else (x0 - along, y0, x1 + along, y1)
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

    def try_at(self, s, x, y, ang, sizes=SIZES, ignore=(), along=0.0):
        """The first size that is free at exactly (x, y): (size, thick) or None."""
        for size, thick in sizes:
            i = self.ink(s, size, thick, ang)
            if not self.blockers((x + i[0], y + i[1], x + i[2], y + i[3]), ignore, ang, along):
                return size, thick
        return None

    def fixed(self, s, spots, label, kind, sizes=SIZES, ignore=(), obj=None, along=0.0):
        """Place text `s` at the first free spot of `spots` [(x, y, angle)]. Returns the box, or None."""
        for (x, y, ang) in spots:
            got = self.try_at(s, x, y, ang, sizes, ignore, along)
            if got:
                return self.commit(obj or self.new_text(s), s, x, y, got[0], got[1], ang, label, kind)
        return None

    def around(self, s, anchor, label, kind, own=None, sizes=SIZES, gaps=None, angles=(0, 90), ignore=(), obj=None,
               size_cost=2.0, need_owner=True, prefer=None, accept=None, cost_to=None, owner_slack=0.0, dry=False):
        """Place text `s` beside the box `anchor`, as near as a free spot allows. Returns the box, or None.
        `accept(box)` can refuse a spot; with `cost_to` (a shape) the nearest spot is the one whose box is nearest to
        that shape, not the one whose middle is nearest to the anchor's middle."""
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
                        if cost_to is not None:
                            cost = box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2).distance(cost_to) + \
                                0.05 * math.hypot(cx - acx, cy - acy) + k * size_cost + (0.35 if ang else 0.0)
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
            if need_owner and own and not self.owner_ok(bx, own, owner_slack):
                continue
            if accept is not None and not accept(bx):
                continue
            total = cost + self.soft(bx, own)
            if best is None or total < best[0]:
                best = (total, cx + ox, cy + oy, size, thick, ang)
        if best is None:
            return None
        _, x, y, size, thick, ang = best
        if dry:
            i = self.ink(s, size, thick, ang)
            return (x + i[0], y + i[1], x + i[2], y + i[3])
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
    # one start and one line spacing for the whole list: the first that is free for every line (the later ones start
    # lower, to keep the list clear of the test point beside the connector)
    for (x0, y0, dy) in ((x_mid, 94.0, 1.6), (x_mid + 0.2, 94.0, 1.6), (x_mid, 94.3, 1.5), (x_mid, 94.6, 1.4),
                         (x_mid + 0.2, 94.6, 1.4), (x_mid, 94.75, 1.35), (x_mid, 93.7, 1.55)):
        if all(S.try_at(s, x0, y0 + dy * k, 0, [(1.0, 0.15)]) for k, s in enumerate(lines)):
            for k, s in enumerate(lines):
                S.fixed(s, [(x0, y0 + dy * k, 0)], "J3", "pin name", sizes=[(1.0, 0.15)])
            break
    else:
        for s in lines:
            need(None, f"J3 list line {s!r}")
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
    if "6" in names:        # item 6: the terminal reads "24 V / PERMIT / RESET" down its column (PR 505 calls the button PERMIT RESET)
        x6, _ = pad_xy(board, "J4", "6")
        need(S.fixed("24 V\nPERMIT", [(x6 - dx, y_name - dy, 0) for dy in (2.5, 2.8, 3.1) for dx in (0.0, 0.2, 0.4)],
                     "J4", "pin name"), "24 V PERMIT above RESET at J4 pin 6")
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
    return miss


PART_NAMES = {"SW2": "RESET", "JP2": "T_MAX 430 ms", "JP1": "SERVICE"}


def part_names(S, refs):
    """A part's name beside it: RESET at SW2 and the two jumpers' names. Placed after the test points' names, which
    have less choice, and off the spots held for the test points' references."""
    miss = []
    for ref in refs:
        s = PART_NAMES[ref]
        if ref in S.core and S.around(s, S.core[ref], ref, "name", own=ref, need_owner=False) is None:
            miss.append(f"{s} at {ref}")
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
            if S.blockers(bx, ignore=(("halo", "*"),)):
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


def tp_pads(board, parts):
    out = {}
    for ref in sorted((r for r in parts if r.startswith("TP")), key=lambda r: int(r[2:])):
        p = next(iter(board.FindFootprintByReference(ref).Pads()))
        out[ref] = Point(mm(p.GetPosition().x), mm(p.GetPosition().y)).buffer(mm(max(p.GetSize().x, p.GetSize().y)) / 2)
    return out


def tp_halos(S, board, parts):
    """Before any text is placed: a circle around every test point's pad that only its own name and reference may
    enter (pin numbers behind a connector's pads apart). TP_RING is how near a name can come: the footprint's own
    silkscreen ring is in the way."""
    S.tp_pad = tp_pads(board, parts)
    S.tp_name_d = {}
    S.halos = [(g.buffer(TP_RING + TP_HALO), ref) for ref, g in S.tp_pad.items()]


def test_points(S, board, parts):
    """Each test point's signal name goes beside its own pad: nearer to it than to any other test point's pad, and
    nearer to the pad than any other text on the board. The reference (TPnn) goes beside the name, on the side away
    from the pad when that is free. A circle around each pad (its halo: out to the name's distance plus TP_HALO)
    keeps every other text out, before and after."""
    miss = []
    refs = sorted((r for r in parts if r.startswith("TP")), key=lambda r: int(r[2:]))
    pad = S.tp_pad

    def crowd(ref):         # the most hemmed-in pads choose first
        near_tp = sum(1 for r in refs if r != ref and pad[r].distance(pad[ref]) < 3.0)
        near_tx = sum(1 for (a0, b0, a1, b1, _) in S.placed if box(a0, b0, a1, b1).distance(pad[ref]) < 1.5)
        return -(2 * near_tx + near_tp)

    name_box, side_of = {}, {}
    for ref in sorted(refs, key=lambda r: (crowd(r), int(r[2:]))):
        name = TP_NAME(parts[ref].pins["1"])
        g_pad, core = pad[ref], S.core[ref]
        # texts already on the board (the connectors' pin names and numbers): the name has to be nearer than they are
        others = [box(a0, b0, a1, b1).distance(g_pad) for (a0, b0, a1, b1, lab) in S.placed if lab != ref]
        limit = min(others + [99.0]) - TP_HALO

        def ok(bx, far, _g=g_pad, _ref=ref, _limit=limit):
            g = box(*bx)
            d = g.distance(_g)
            if d > far or d > _limit:
                return False
            return all(g.distance(pad[r]) >= d + TP_OWN for r in refs if r != _ref)

        n_box = None
        tries = [(TP_NEAR, (0.02, 0.15, 0.3, 0.5, 0.75), (0,)), (TP_NEAR, (0.02, 0.15, 0.3, 0.5, 0.75), (90,)),
                 (2.0, (1.0, 1.3, 1.6), (0, 90))]
        own = (("halo", ref),)
        for far, gaps, angles in tries:
            n_box = S.around(name, core, ref, "test point signal", need_owner=False, gaps=gaps, angles=angles, ignore=own,
                             accept=lambda bx, far=far: ok(bx, far), cost_to=g_pad, prefer={"right": 0.10, "left": 0.05})
            if n_box is not None:
                break
        if n_box is None:       # a pin number stands as near as a name can: the nearest free spot, and say how it reads
            n_box = S.around(name, core, ref, "test point signal", need_owner=False, ignore=own,
                             gaps=(0.02, 0.15, 0.3, 0.5, 0.75, 1.0, 1.3, 1.6, 2.0, 2.5, 3.0), cost_to=g_pad,
                             accept=lambda bx: all(box(*bx).distance(pad[r]) >= box(*bx).distance(pad[ref]) + TP_OWN
                                                   for r in refs if r != ref))
            if n_box is not None:
                d = box(*n_box).distance(g_pad)
                nearest = min(others + [99.0])
                S.log["notes"].append(f"{ref}: its name {name} is {d:.2f} mm from its pad; the nearest other text, a "
                                      f"connector's pin label, is {nearest:.2f} mm from it")
        if n_box is None:
            miss.append(f"{ref} signal name {name}")
            continue
        d_own = box(*n_box).distance(g_pad)
        S.tp_name_d[ref] = d_own
        S.halos = [(hg, hr) for (hg, hr) in S.halos if hr != ref] + [(g_pad.buffer(max(d_own, TP_RING) + TP_HALO), ref)]
        name_box[ref] = n_box
        nx, ny = (n_box[0] + n_box[2]) / 2, (n_box[1] + n_box[3]) / 2
        cx, cy = g_pad.centroid.x, g_pad.centroid.y
        if abs(nx - cx) >= abs(ny - cy):
            side_of[ref] = "right" if nx > cx else "left"
        else:
            side_of[ref] = "below" if ny > cy else "above"
        S.log.setdefault("test_points", {})[ref] = {"name": name, "name_to_pad_mm": round(d_own, 3), "side": side_of[ref]}
    S.tp_name_box, S.tp_side = name_box, side_of
    return miss


def test_point_refs(S, board, parts, hold=False):
    """The test points' references (TPnn), once every halo is known and the parts' own references stand: beside the
    name, away from the pad if that is free. A test point is found by its name, so its reference gives way to a
    part's reference and is left off where no spot reads as this pad's. With `hold`, nothing is placed: the spot
    each reference would take is held, so that the names and block titles placed next keep off it."""
    miss = []
    refs = sorted((r for r in parts if r.startswith("TP")), key=lambda r: int(r[2:]))
    pad, name_box, side_of = S.tp_pad, S.tp_name_box, S.tp_side
    if not hold:
        S.held = []
    for ref in refs:
        fp = board.FindFootprintByReference(ref)
        own = (("halo", ref), ("held", "*"))

        def mine(bx, _ref=ref):         # nearer to its own pad than to any other test point's
            g = box(*bx)
            d = g.distance(pad[_ref])
            return d <= 4.0 and all(g.distance(pad[r]) >= d + 0.3 for r in refs if r != _ref)

        r_box = None
        if ref in name_box:
            r_box = S.around(ref, name_box[ref], ref, "test point reference", obj=fp.Reference(), need_owner=False,
                             gaps=(0.25, 0.4, 0.6), ignore=own, prefer={side_of[ref]: 3.0}, angles=(0,), accept=mine,
                             dry=hold)
            both = (min(S.core[ref][0], name_box[ref][0]), min(S.core[ref][1], name_box[ref][1]),
                    max(S.core[ref][2], name_box[ref][2]), max(S.core[ref][3], name_box[ref][3]))
        else:
            both = S.core[ref]
        if r_box is None:
            r_box = S.around(ref, both, ref, "test point reference", obj=fp.Reference(), need_owner=False, ignore=own,
                             gaps=(0.15, 0.4, 0.7, 1.0, 1.4, 1.8, 2.3), accept=mine, dry=hold)
        if hold:
            if r_box is not None:
                S.held.append((box(*r_box), ref))
            continue
        if r_box is None and ref in name_box:
            # no spot that reads as this pad's: the name alone is printed, which is what a person probes by
            fp.Reference().SetVisible(False)
            S.log.setdefault("test_point_references_not_printed", []).append(ref)
            S.log["notes"].append(f"{ref}: no free spot for its reference beside its own pad; its name is printed alone")
        elif r_box is None:
            miss.append(f"{ref} reference")
    return miss


REF_NEAR = (0.15, 0.4, 0.7, 1.0)      # a reference's box stands within 1.0 mm of its own part ...
REF_FAR = (1.4, 1.8)                  # ... or, where it is still nearer to its own part than to any other, within 1.8 mm
REF_SLACK = 0.25                      # in a tight spot a neighbor may be this much nearer than the reference's own part
REF_CLOSE = (0.15, 0.4, 0.7)          # last: right beside its own part (0.7 mm at most), however near a neighbor is
REF_TIERS = [                         # tried in this order; the first that has a free spot wins
    dict(sizes=[(1.0, 0.15)], gaps=REF_NEAR),
    dict(sizes=[(0.8, 0.15)], gaps=REF_NEAR),
    dict(sizes=[(1.0, 0.15), (0.8, 0.15)], gaps=REF_FAR),
    dict(sizes=[(1.0, 0.15), (0.8, 0.15)], gaps=REF_NEAR, owner_slack=REF_SLACK, tight=True),
    dict(sizes=[(1.0, 0.15), (0.8, 0.15)], gaps=REF_NEAR, in_halo=True),
    dict(sizes=[(0.8, 0.15)], gaps=REF_NEAR, owner_slack=REF_SLACK, in_halo=True, tight=True),
    dict(sizes=[(1.0, 0.15), (0.8, 0.15)], gaps=REF_CLOSE, any_owner=True),
]


def references(S, board, skip, first=()):
    """Each part's reference beside its own part, the most crowded parts first; `first` names references that choose
    before all others (those an earlier pass found no spot for). A reference is never printed nearer to another part
    than to its own (REF_SLACK apart, within 1.0 mm): one that finds no such spot is returned, not moved away."""
    fps = [fp for fp in board.GetFootprints() if fp.GetReference() not in skip]

    def crowd(fp):
        c = box(*S.core[fp.GetReference()]) if fp.GetReference() in S.core else None
        return -len(S.core_tree.query(c.buffer(3.0), predicate="intersects")) if c is not None else 0

    def clear(b_):      # inside a test point's circle, but still farther from that pad than the test point's own name
        g = box(*b_)
        return all(g.distance(S.tp_pad[r]) >= S.tp_name_d.get(r, TP_RING) + 0.15 for r in S.tp_pad)

    miss = []
    for fp in sorted(fps, key=lambda f: (f.GetReference() not in first, crowd(f), f.GetReference())):
        ref = fp.GetReference()
        if ref not in S.core:
            continue
        txt = fp.Reference()
        if txt.GetLayer() != pcbnew.F_SilkS:
            continue
        core = S.core[ref]
        bx = None
        # in each tier, first a spot that leaves the test points' references theirs, then one that takes such a spot
        for tier, take in ((t, k) for t in REF_TIERS for k in (False, True)):
            ignore = ((("held", "*"),) if take else ()) + ((("halo", "*"),) if tier.get("in_halo") else ())
            kw = dict(sizes=tier["sizes"], gaps=tier["gaps"], owner_slack=tier.get("owner_slack", 0.0),
                      need_owner=not tier.get("any_owner"), ignore=ignore)
            if tier.get("in_halo"):
                kw.update(accept=clear)
            bx = S.around(ref, core, ref, "reference", own=ref, obj=txt, **kw)
            if bx is not None:
                if tier.get("in_halo"):
                    S.log["notes"].append(f"{ref}: its reference stands inside a test point's circle, farther from "
                                          f"that pad than the test point's own name")
                if tier.get("any_owner"):
                    S.log["notes"].append(f"{ref}: its reference is right beside its own part (0.7 mm at most) and "
                                          f"nearer still to a neighbor")
                if tier.get("tight"):
                    S.log["notes"].append(f"{ref}: its reference is within {REF_SLACK} mm of as near to a neighbor as "
                                          f"to its own part")
                break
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
        bx = S.fixed(s, spots, "board", "block name", sizes=[(size, thick)], ignore=ignore, obj=t, along=BLOCK_ALONG - ALONG) or \
            S.fixed(s, spots, "board", "block name", sizes=[(size, thick)], ignore=ignore, obj=t)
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
    if any(d.GetClass() == "PCB_TEXT" and d.GetLayer() == pcbnew.F_SilkS and d.GetText() == "1 " + PIN_NAMES["J1"]["1"]
           for d in board.GetDrawings()):
        raise SystemExit("silk.apply() has already run on this board (J1's pin label is printed): a second run prints "
                         "its texts twice. Start from a board without them, or place single texts (build_round6.py)")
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
    tp_halos(S, board, parts)
    miss = connector_labels(S, board, parts)
    miss += test_points(S, board, parts)
    test_point_refs(S, board, parts, hold=True)
    miss += part_names(S, ("SW2", "JP2", "JP1"))
    dropped = block_labels(S, board, keep)
    S.reserved = []
    done = {r for r in parts if r.startswith("TP")}
    # a reference that finds no spot gets first choice in the next pass (at most eight passes)
    snap = (list(S.placed), list(S.log["texts"]), list(S.log["notes"]))
    first, missed = [], []
    for _ in range(8):
        S.placed, S.log["texts"], S.log["notes"] = list(snap[0]), list(snap[1]), list(snap[2])
        missed = references(S, board, done, first)
        if not missed:
            break
        first = missed + [r for r in first if r not in missed]
    if first:
        S.log["notes"].append(f"references placed before the others, for want of a spot otherwise: {', '.join(first)}")
    # a reference with no spot beside its own part is left off the board rather than printed beside another part
    for r in missed:
        board.FindFootprintByReference(r).Reference().SetVisible(False)
        S.log["notes"].append(f"{r}: no free spot beside its own part; its reference is not printed")
    S.log["references_not_printed"] = list(missed)
    miss += test_point_refs(S, board, parts)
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
