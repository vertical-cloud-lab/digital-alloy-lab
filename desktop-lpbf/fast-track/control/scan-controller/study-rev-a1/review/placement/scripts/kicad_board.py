#!/usr/bin/env python3
"""Read a KiCad board into plain Python and measure it: pad-to-pad gaps, and the copper path between two pads.

Needs only KiCad's own `pcbnew` module and the standard library, so it runs wherever KiCad runs. Used by
placement_check.py (the gate) and by the review scripts in this folder.

    from kicad_board import Board
    b = Board.load("board.kicad_pcb")
    b.gap("C4", "+5V", "L1", "+5V")                    # pad edge to pad edge, mm
    b.net("+5V").path(("L1", "2"), ("C4", "1"))        # copper path: length, resistance, inductance, narrowest width

Lengths are in mm, in KiCad's board frame (y down).

Copper path model (Net.path): the net's tracks and vias are a graph; a pad joins every track end and via inside it;
a filled zone joins everything inside one of its islands along straight lines (so a path across a pour or plane is
the straight-line distance between where it enters and leaves, a lower bound). Each track segment gets
R = rho * L / (w * t) and L = L' * length, where L' is the inductance per length of a strip of width w at height h
above its return plane (Hammerstad's microstrip formula in air; inductance does not depend on the dielectric). The
height is the distance to the nearest plane layer named in the stackup (see Stackup). A via gets the usual
0.2 h (ln(4h/d) + 1) nH. Plane spans get the sheet's spreading resistance and no inductance of their own (the loop
closes under the track). These are estimates good to a few tens of percent, which is enough to tell 3 mm from 130.
"""
from __future__ import annotations

import heapq
import math

RHO_CU = 1.72e-8 * 1.10          # ohm m at 20 C, plus 10 % for plated and treated foil
C0 = 299792458.0


# ---------------------------------------------------------------------------------------------- geometry
def _seg_seg(p1, p2, p3, p4):
    """Smallest distance between segments p1-p2 and p3-p4 (0 if they cross)."""
    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    d1, d2, d3, d4 = cross(p3, p4, p1), cross(p3, p4, p2), cross(p1, p2, p3), cross(p1, p2, p4)
    if ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0)):
        return 0.0
    return min(pt_seg(p1, p3, p4), pt_seg(p2, p3, p4), pt_seg(p3, p1, p2), pt_seg(p4, p1, p2))


def pt_seg(p, a, b):
    """Distance from point p to segment a-b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    L2 = dx * dx + dy * dy
    if L2 == 0:
        return math.hypot(p[0] - a[0], p[1] - a[1])
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L2))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def pt_in_poly(p, poly):
    x, y = p
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


def poly_gap(a, b):
    """Smallest distance between two simple polygons (0 if they touch or overlap)."""
    if not a or not b:
        return float("inf")
    if pt_in_poly(a[0], b) or pt_in_poly(b[0], a):
        return 0.0
    best = float("inf")
    na, nb = len(a), len(b)
    for i in range(na):
        for j in range(nb):
            d = _seg_seg(a[i], a[(i + 1) % na], b[j], b[(j + 1) % nb])
            if d < best:
                best = d
                if best == 0.0:
                    return 0.0
    return best


def pt_poly_gap(p, poly):
    if pt_in_poly(p, poly):
        return 0.0
    n = len(poly)
    return min(pt_seg(p, poly[i], poly[(i + 1) % n]) for i in range(n))


# ---------------------------------------------------------------------------------------------- stackup
class Stackup:
    """Copper thickness per layer and the dielectric between neighbors, in mm, top to bottom.

    Default: JLCPCB's standard 1.6 mm four-layer stackup JLC04161H-7628 (1 oz outer, 0.5 oz inner, 0.2104 mm prepreg,
    1.065 mm core), and for two layers 1 oz on a 1.5 mm core. `planes` names the layers that carry return planes; a
    track's inductance is taken against the nearest of them. Pass your own for another board."""

    def __init__(self, layers, copper, gaps, planes):
        self.layers, self.copper, self.gaps, self.planes = list(layers), dict(copper), list(gaps), set(planes)
        z, self.z = 0.0, {}
        for i, l in enumerate(self.layers):
            self.z[l] = z + self.copper[l] / 2
            z += self.copper[l] + (self.gaps[i] if i < len(self.gaps) else 0.0)
        self.thickness = z

    @classmethod
    def default(cls, layer_names, planes=None):
        n = len(layer_names)
        if n == 4:
            cu = dict(zip(layer_names, (0.035, 0.0152, 0.0152, 0.035)))
            gaps = [0.2104, 1.065, 0.2104]
            pl = planes if planes is not None else [layer_names[1], layer_names[2]]
        elif n == 2:
            cu = dict(zip(layer_names, (0.035, 0.035)))
            gaps = [1.5]
            pl = planes if planes is not None else [layer_names[1]]
        else:   # even split of 1.6 mm
            cu = {l: (0.035 if i in (0, n - 1) else 0.0175) for i, l in enumerate(layer_names)}
            gaps = [(1.6 - sum(cu.values())) / (n - 1)] * (n - 1)
            pl = planes if planes is not None else layer_names[1:-1]
        return cls(layer_names, cu, gaps, pl)

    def height(self, layer):
        """Distance from this layer's copper to the nearest plane layer that is not itself."""
        others = [abs(self.z[layer] - self.z[p]) for p in self.planes if p != layer and p in self.z]
        return min(others) if others else self.thickness

    def strip_L_nH_per_mm(self, layer, width):
        h = max(self.height(layer) - (self.copper[layer] + 0.0152) / 2, 0.02)
        u = width / h
        if u <= 1:
            z_air = 60.0 * math.log(8.0 / u + u / 4.0)
        else:
            z_air = 120.0 * math.pi / (u + 1.393 + 0.667 * math.log(u + 1.444))
        return z_air / C0 * 1e6          # H/m -> nH/mm

    def strip_C_pF_per_mm(self, layer, width, er=4.4):
        """Capacitance to the return plane, from the same strip model (C' = eps_eff / (c^2 L'))."""
        h = max(self.height(layer) - (self.copper[layer] + 0.0152) / 2, 0.02)
        outer = layer in (self.layers[0], self.layers[-1])
        eeff = (er + 1) / 2 + (er - 1) / 2 / math.sqrt(1 + 12 * h / width) if outer else er
        return eeff / (C0 * C0 * self.strip_L_nH_per_mm(layer, width) * 1e-6) * 1e9      # F/m -> pF/mm

    def strip_R_mohm_per_mm(self, layer, width):
        return RHO_CU / (width * 1e-3 * self.copper[layer] * 1e-3) * 1e-3 * 1e3

    def via_L_nH(self, la, lb, drill):
        h = abs(self.z[la] - self.z[lb])
        if h <= 0:
            return 0.0
        return 0.2 * h * (math.log(4.0 * h / max(drill, 0.05)) + 1.0)

    def via_R_mohm(self, la, lb, drill, plating=0.018):
        h = abs(self.z[la] - self.z[lb])
        area = math.pi * (drill + plating) * plating      # mm^2 of barrel
        return RHO_CU * (h * 1e-3) / (area * 1e-6) * 1e3

    def sheet_mohm(self, layer):
        return RHO_CU / (self.copper[layer] * 1e-3) * 1e3


# ---------------------------------------------------------------------------------------------- board items
class Pad:
    __slots__ = ("ref", "num", "net", "x", "y", "layers", "poly", "bbox", "smd", "drill", "pintype", "pinfunc", "dnp")

    def __repr__(self):
        return f"{self.ref}.{self.num}[{self.net}]"

    @property
    def name(self):
        return f"{self.ref}.{self.num}"

    @property
    def xy(self):
        return (self.x, self.y)


class Part:
    __slots__ = ("ref", "value", "fpid", "x", "y", "rot", "side", "dnp", "pads", "court", "bbox", "fields", "smd")

    def pad(self, num):
        hits = [p for p in self.pads if p.num == str(num)]
        if not hits:
            raise KeyError(f"{self.ref} has no pad {num}")
        return hits[0]

    def pads_on(self, net):
        return [p for p in self.pads if p.net == net]

    @property
    def nets(self):
        return {p.net for p in self.pads if p.net}

    @property
    def prefix(self):
        return "".join(c for c in self.ref if c.isalpha())


class Board:
    def __init__(self):
        self.parts, self.tracks, self.vias, self.zones = {}, [], [], []
        self.layers, self.stackup, self.path, self.bbox = [], None, "", None
        self._nets = {}

    # ------------------------------------------------------------------ loading
    @classmethod
    def load(cls, path, stackup=None, planes=None, fill_zones=False):
        import pcbnew
        mm = pcbnew.ToMM
        kb = pcbnew.LoadBoard(str(path))
        if fill_zones:
            pcbnew.ZONE_FILLER(kb).Fill(kb.Zones())
        b = cls()
        b.path = str(path)
        cu = [l for l in kb.GetEnabledLayers().CuStack()]
        b.layers = [kb.GetLayerName(l) for l in cu]
        lname = {l: kb.GetLayerName(l) for l in cu}

        def pts(chain):
            return [(mm(chain.CPoint(i).x), mm(chain.CPoint(i).y)) for i in range(chain.PointCount())]

        for fp in kb.GetFootprints():
            p = Part()
            p.ref, p.value = fp.GetReference(), fp.GetValue()
            p.fpid = fp.GetFPID().GetUniStringLibId()
            p.x, p.y, p.rot = mm(fp.GetPosition().x), mm(fp.GetPosition().y), fp.GetOrientationDegrees()
            p.side = "B" if fp.GetLayer() == pcbnew.B_Cu else "F"
            p.dnp = bool(fp.IsDNP())
            p.fields = {}
            try:
                for f in fp.GetFields():
                    p.fields[f.GetName()] = f.GetText()
            except Exception:
                pass
            lay = pcbnew.B_CrtYd if p.side == "B" else pcbnew.F_CrtYd
            p.court = []
            try:
                cy = fp.GetCourtyard(lay)
                for i in range(cy.OutlineCount()):
                    p.court.append(pts(cy.COutline(i)))
            except Exception:
                pass
            bb = fp.GetBoundingBox(False) if not p.court else None
            if p.court:
                xs = [q[0] for o in p.court for q in o]
                ys = [q[1] for o in p.court for q in o]
                p.bbox = (min(xs), min(ys), max(xs), max(ys))
            else:
                p.bbox = (mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))
            p.pads = []
            smd = 0
            for kp in fp.Pads():
                q = Pad()
                q.ref, q.num, q.net = p.ref, kp.GetNumber(), kp.GetNetname()
                q.x, q.y = mm(kp.GetPosition().x), mm(kp.GetPosition().y)
                q.layers = {lname[l] for l in kp.GetLayerSet().CuStack() if l in lname}
                q.smd = kp.GetAttribute() == pcbnew.PAD_ATTRIB_SMD
                smd += q.smd
                d = kp.GetDrillSize()
                q.drill = mm(max(d.x, d.y))
                q.pintype, q.pinfunc, q.dnp = kp.GetPinType(), kp.GetPinFunction(), p.dnp
                q.poly = []
                first = next((l for l in kp.GetLayerSet().CuStack()), pcbnew.F_Cu)
                try:
                    ps = kp.GetEffectivePolygon(first, pcbnew.ERROR_INSIDE)
                    if ps.OutlineCount():
                        q.poly = pts(ps.COutline(0))
                except Exception:
                    pass
                kb_ = kp.GetBoundingBox()
                q.bbox = (mm(kb_.GetLeft()), mm(kb_.GetTop()), mm(kb_.GetRight()), mm(kb_.GetBottom()))
                if not q.poly:
                    x0, y0, x1, y1 = q.bbox
                    q.poly = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
                p.pads.append(q)
            p.smd = smd > 0 and smd == len(p.pads)
            if p.ref in b.parts:            # duplicate references (panels): keep the first
                continue
            b.parts[p.ref] = p
        for t in kb.GetTracks():
            if t.GetClass() == "PCB_VIA":
                ls = [lname[l] for l in cu if t.IsOnLayer(l)]
                b.vias.append(dict(net=t.GetNetname(), x=mm(t.GetPosition().x), y=mm(t.GetPosition().y),
                                   dia=mm(t.GetWidth(pcbnew.F_Cu)), drill=mm(t.GetDrillValue()), layers=ls))
            else:
                s, e = t.GetStart(), t.GetEnd()
                length = mm(t.GetLength())
                b.tracks.append(dict(net=t.GetNetname(), layer=lname.get(t.GetLayer(), "?"), a=(mm(s.x), mm(s.y)),
                                     b=(mm(e.x), mm(e.y)), w=mm(t.GetWidth()), len=length))
        for z in kb.Zones():
            if z.GetIsRuleArea():
                continue
            for l in z.GetLayerSet().CuStack():
                if l not in lname or not z.HasFilledPolysForLayer(l):
                    continue
                ps = z.GetFilledPolysList(l)
                for i in range(ps.OutlineCount()):
                    outer = pts(ps.COutline(i))
                    holes = [pts(ps.CHole(i, h)) for h in range(ps.HoleCount(i))]
                    xs, ys = [q[0] for q in outer], [q[1] for q in outer]
                    b.zones.append(dict(net=z.GetNetname(), layer=lname[l], outer=outer, holes=holes,
                                        bbox=(min(xs), min(ys), max(xs), max(ys)), name=z.GetZoneName()))
        bb = kb.GetBoardEdgesBoundingBox()
        b.bbox = (mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))
        if stackup is None:
            if planes is None:      # layers that carry a zone over more than 40 % of the board count as planes
                area = max((b.bbox[2] - b.bbox[0]) * (b.bbox[3] - b.bbox[1]), 1e-9)
                cov = {}
                for z in b.zones:
                    cov[z["layer"]] = cov.get(z["layer"], 0.0) + abs(_area(z["outer"])) - sum(abs(_area(h)) for h in z["holes"])
                planes = [l for l in b.layers if cov.get(l, 0.0) / area > 0.4] or None
            stackup = Stackup.default(b.layers, planes)
        b.stackup = stackup
        return b

    # ------------------------------------------------------------------ lookups
    def part(self, ref):
        if ref not in self.parts:
            raise KeyError(f"no part {ref} on the board")
        return self.parts[ref]

    def pads_of_net(self, net):
        return [q for p in self.parts.values() for q in p.pads if q.net == net]

    def nets(self):
        out = {}
        for p in self.parts.values():
            for q in p.pads:
                if q.net:
                    out.setdefault(q.net, []).append(q)
        return out

    def find_pads(self, ref, pad=None, net=None):
        """Pads of `ref` picked by number or by net (either may be a list)."""
        p = self.part(ref)
        out = p.pads
        if pad is not None:
            want = {str(x) for x in (pad if isinstance(pad, (list, tuple)) else [pad])}
            out = [q for q in out if q.num in want]
        if net is not None:
            want = set(net if isinstance(net, (list, tuple)) else [net])
            out = [q for q in out if q.net in want]
        return out

    def gap(self, ref_a, net_a, ref_b, net_b):
        """Smallest pad-edge to pad-edge distance between ref_a's pads on net_a and ref_b's pads on net_b."""
        return min((poly_gap(a.poly, b.poly) for a in self.find_pads(ref_a, net=net_a)
                    for b in self.find_pads(ref_b, net=net_b)), default=float("inf"))

    def net(self, name):
        if name not in self._nets:
            self._nets[name] = Net(self, name)
        return self._nets[name]


def _area(poly):
    s = 0.0
    n = len(poly)
    for i in range(n):
        s += poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1]
    return s / 2


# ---------------------------------------------------------------------------------------------- one net's copper
class Net:
    """The copper of one net as a graph. Nodes: ('pt', layer, x, y) track ends, ('via', i), ('pad', ref, num) and
    ('isl', k) zone islands (entered and left through 'ent' nodes that carry a position)."""

    def __init__(self, board, name):
        self.b, self.name = board, name
        st = board.stackup
        self.adj = {}
        self.pads = {}                                  # (ref, num) -> every pad of that pin (a tab and its lead, ...)
        for q in board.pads_of_net(name):
            self.pads.setdefault((q.ref, q.num), []).append(q)
        tracks = [t for t in board.tracks if t["net"] == name]
        vias = [v for v in board.vias if v["net"] == name]
        zones = [z for z in board.zones if z["net"] == name]
        self.n_tracks, self.n_vias, self.n_zones = len(tracks), len(vias), len(zones)
        pts = {}          # (layer, xr, yr) -> node

        def node(layer, p):
            k = (layer, round(p[0] * 1e6), round(p[1] * 1e6))      # KiCad's own nm grid: no half-way cases
            if k not in pts:
                pts[k] = ("pt", layer, p[0], p[1])
                self.adj.setdefault(pts[k], [])
            return pts[k]

        def link(a, b, length, r, l, w, kind):
            self.adj.setdefault(a, []).append((b, length, r, l, w, kind))
            self.adj.setdefault(b, []).append((a, length, r, l, w, kind))

        # Tracks. Two pieces of copper on one layer are joined wherever they overlap, as KiCad sees it: a track end
        # (or a via, or a pad) within half a track width of another track joins that track at the nearest point, which
        # splits the track there. This covers shared end points, T junctions, and ends that stop just short of each
        # other but still overlap by their width (the vias moved off the pads left many of those).
        pad_list = [q for qs in self.pads.values() for q in qs]
        ends = {}          # layer -> [(point, reach)]: reach = how far this copper extends around the point
        for t in tracks:
            for p in (t["a"], t["b"]):
                ends.setdefault(t["layer"], []).append((p, t["w"] / 2))
        for v in vias:
            for l in v["layers"]:
                ends.setdefault(l, []).append(((v["x"], v["y"]), v["dia"] / 2))
        joins = []          # (layer, point on the other copper, point on this track)
        reach_at = {}       # (layer, x nm, y nm) -> how far the copper reaches around that node (half a track width)
        for l, lst in ends.items():
            for (p, r) in lst:
                k = (l, round(p[0] * 1e6), round(p[1] * 1e6))
                reach_at[k] = max(reach_at.get(k, 0.0), r)
        for t in tracks:
            a, b_, w, layer = t["a"], t["b"], t["w"], t["layer"]
            L = math.hypot(a[0] - b_[0], a[1] - b_[1])
            cuts = [(0.0, a), (1.0, b_)]                 # (position along the track, the point itself)
            if L > 0:
                for (p, reach) in ends.get(layer, ()):
                    if p == a or p == b_:
                        continue
                    if min(a[0], b_[0]) - 1 > p[0] or max(a[0], b_[0]) + 1 < p[0] or min(a[1], b_[1]) - 1 > p[1] \
                            or max(a[1], b_[1]) + 1 < p[1]:
                        continue
                    u = ((p[0] - a[0]) * (b_[0] - a[0]) + (p[1] - a[1]) * (b_[1] - a[1])) / (L * L)
                    u = max(0.0, min(1.0, u))
                    pc = (a[0] + (b_[0] - a[0]) * u, a[1] + (b_[1] - a[1]) * u)
                    gap = math.hypot(pc[0] - p[0], pc[1] - p[1])
                    if gap <= w / 2 + reach - 0.005:
                        if gap < 1e-6:
                            pc = p                      # the end lies on this track: cut exactly there
                        pc = a if u * L < 1e-6 else (b_ if (1 - u) * L < 1e-6 else pc)
                        cuts.append((u, pc))
                        joins.append((layer, p, pc))
                for q in pad_list:          # the track (with its width) crosses this pad: cut it at the point nearest the pad's center
                    if layer not in q.layers or max(a[0], b_[0]) + w / 2 < q.bbox[0] or min(a[0], b_[0]) - w / 2 > q.bbox[2] \
                            or max(a[1], b_[1]) + w / 2 < q.bbox[1] or min(a[1], b_[1]) - w / 2 > q.bbox[3]:
                        continue
                    u = ((q.x - a[0]) * (b_[0] - a[0]) + (q.y - a[1]) * (b_[1] - a[1])) / (L * L)
                    u = max(0.0, min(1.0, u))
                    pc = (a[0] + (b_[0] - a[0]) * u, a[1] + (b_[1] - a[1]) * u)
                    if 1e-6 < u * L and (1 - u) * L > 1e-6 and pt_poly_gap(pc, q.poly) <= max(w / 2 - 0.005, 0.01):
                        cuts.append((u, pc))
                        k = (layer, round(pc[0] * 1e6), round(pc[1] * 1e6))
                        reach_at[k] = max(reach_at.get(k, 0.0), w / 2)
            cuts.sort(key=lambda c: c[0])
            length = t["len"] if t["len"] > 0 else L       # arcs: KiCad's own length
            rl, ll = st.strip_R_mohm_per_mm(layer, w), st.strip_L_nH_per_mm(layer, w)
            prev, u0 = node(layer, a), 0.0
            for (u1, p1) in cuts[1:]:
                nxt = node(layer, p1)
                seg = length * (u1 - u0)
                if nxt is not prev:
                    link(prev, nxt, seg, rl * seg, ll * seg, w, layer)
                prev, u0 = nxt, u1
        for (layer, p, pc) in joins:
            na, nb = node(layer, p), node(layer, pc)
            if na is not nb:
                link(na, nb, math.hypot(p[0] - pc[0], p[1] - pc[1]), 0.0, 0.0, 0.0, "land")
        by_layer = {}
        for k, n in pts.items():
            by_layer.setdefault(k[0], []).append(n)
        # vias: a chain down the layers they span
        for i, v in enumerate(vias):
            ls = [l for l in board.layers if l in v["layers"]]
            ns = [node(l, (v["x"], v["y"])) for l in ls]
            for la, lb, na, nb in zip(ls, ls[1:], ns, ns[1:]):
                link(na, nb, abs(st.z[la] - st.z[lb]), st.via_R_mohm(la, lb, v["drill"]), st.via_L_nH(la, lb, v["drill"]),
                     v["drill"], "via")
            for n in ns:
                by_layer.setdefault(n[1], [])
                if n not in by_layer[n[1]]:
                    by_layer[n[1]].append(n)
            # a via also catches track ends that stop inside its land
            for l, n in zip(ls, ns):
                for m in by_layer.get(l, ()):
                    if m is not n and math.hypot(m[2] - v["x"], m[3] - v["y"]) <= v["dia"] / 2:
                        link(n, m, 0.0, 0.0, 0.0, v["dia"], "land")
        # pads: join every node inside the pad's copper, on the pad's layers. A track that only crosses a pad (no end
        # inside it) was split at the pad above, so it has a node there too.
        for key, qs in self.pads.items():
            pn = ("pad",) + key
            self.adj.setdefault(pn, [])
            for q in qs:
                for l in q.layers:
                    for n in by_layer.get(l, ()):
                        r = max(reach_at.get((l, round(n[2] * 1e6), round(n[3] * 1e6)), 0.0) - 0.005, 0.01)
                        if q.bbox[0] - r <= n[2] <= q.bbox[2] + r and q.bbox[1] - r <= n[3] <= q.bbox[3] + r \
                                and pt_poly_gap((n[2], n[3]), q.poly) <= r:
                            link(pn, n, 0.0, 0.0, 0.0, 0.0, "pad")
                if len(q.layers) > 1 and q.drill > 0:      # a plated hole joins its layers
                    for l in board.layers:
                        if l in q.layers:
                            link(pn, node(l, (q.x, q.y)), 0.0, 0.0, 0.0, 0.0, "pad")
        # zone islands: every node or pad of the net that lies in the island's copper can cross it in a straight line
        self.islands = []
        for k, z in enumerate(zones):
            ent = []
            x0, y0, x1, y1 = z["bbox"]
            for n in by_layer.get(z["layer"], ()):
                if x0 <= n[2] <= x1 and y0 <= n[3] <= y1 and self._in_zone((n[2], n[3]), z):
                    ent.append((n, (n[2], n[3])))
            for key, qs in self.pads.items():
                for q in qs:
                    if z["layer"] in q.layers and q.bbox[0] <= x1 + 0.05 and q.bbox[2] >= x0 - 0.05 \
                            and q.bbox[1] <= y1 + 0.05 and q.bbox[3] >= y0 - 0.05 and self._pad_touches_zone(q, z):
                        ent.append((("pad",) + key, (q.x, q.y)))
                        break
            if ent:
                self.islands.append(dict(layer=z["layer"], ent=ent, sheet=st.sheet_mohm(z["layer"])))
        self._isl_of = {}
        for i, isl in enumerate(self.islands):
            for n, _ in isl["ent"]:
                self._isl_of.setdefault(n, []).append(i)

    @staticmethod
    def _in_zone(p, z):
        return pt_in_poly(p, z["outer"]) and not any(pt_in_poly(p, h) for h in z["holes"])

    def _pad_touches_zone(self, q, z):
        """A pad meets a pour when the pour's copper reaches it: solid (pad center inside the fill) or through thermal
        spokes (the fill comes within 0.02 mm of the pad's edge)."""
        if self._in_zone((q.x, q.y), z):
            return True
        x0, y0, x1, y1 = q.bbox
        zx0, zy0, zx1, zy1 = z["bbox"]
        if x1 < zx0 or x0 > zx1 or y1 < zy0 or y0 > zy1:
            return False
        for ring in [z["outer"]] + z["holes"]:
            n = len(ring)
            for i in range(n):
                a, b_ = ring[i], ring[(i + 1) % n]
                if max(a[0], b_[0]) < x0 - 0.05 or min(a[0], b_[0]) > x1 + 0.05 or max(a[1], b_[1]) < y0 - 0.05 \
                        or min(a[1], b_[1]) > y1 + 0.05:
                    continue
                m = len(q.poly)
                for j in range(m):
                    if _seg_seg(a, b_, q.poly[j], q.poly[(j + 1) % m]) <= 0.02:
                        return True
        return False

    # ------------------------------------------------------------------ shortest path
    def path(self, src, dst, weight="length", use_zones=True):
        """Shortest copper path between two pads, each given as (ref, pad number). Returns None if they are not
        joined by this net's copper, else a dict: length_mm, r_mohm, l_nH, min_width_mm, vias, plane_mm (the part of
        the length that crosses pours or planes, as straight lines), layers (track length per layer)."""
        s, d = ("pad", src[0], str(src[1])), ("pad", dst[0], str(dst[1]))
        if s not in self.adj or d not in self.adj:
            raise KeyError(f"{src} or {dst} is not a pad of net {self.name}")
        wi = {"length": 1, "r": 2, "l": 3}[weight]
        dist, prev = {s: 0.0}, {}
        pq, c = [(0.0, 0, s)], 1
        done = set()
        while pq:
            dd, _, u = heapq.heappop(pq)
            if u in done:
                continue
            done.add(u)
            if u == d:
                break
            for (v, length, r, l, w, kind) in self.adj.get(u, ()):
                nd = dd + (length, r, l)[wi - 1] + 1e-9
                if nd < dist.get(v, float("inf")):
                    dist[v] = nd
                    prev[v] = (u, length, r, l, w, kind)
                    heapq.heappush(pq, (nd, c, v))
                    c += 1
            if use_zones:
                for i in self._isl_of.get(u, ()):
                    isl = self.islands[i]
                    pu = next(p for n, p in isl["ent"] if n == u)
                    for (v, pv) in isl["ent"]:
                        if v == u or v in done:
                            continue
                        length = math.hypot(pu[0] - pv[0], pu[1] - pv[1])
                        r = isl["sheet"] / math.pi * math.log(max(length, 0.3) / 0.15) if length > 0 else 0.0
                        nd = dd + (length, r, 0.0)[wi - 1] + 1e-9
                        if nd < dist.get(v, float("inf")):
                            dist[v] = nd
                            prev[v] = (u, length, r, 0.0, 99.0, "plane:" + isl["layer"])
                            heapq.heappush(pq, (nd, c, v))
                            c += 1
        if d not in dist:
            return None
        out = dict(length_mm=0.0, r_mohm=0.0, l_nH=0.0, min_width_mm=99.0, vias=0, plane_mm=0.0, layers={}, nodes=[])
        u = d
        while u in prev:
            pu, length, r, l, w, kind = prev[u]
            out["nodes"].append(u)
            if kind == "pad" or kind == "land":
                pass
            elif kind == "via":
                out["vias"] += 1
                out["r_mohm"] += r
                out["l_nH"] += l
            elif kind.startswith("plane:"):
                out["plane_mm"] += length
                out["length_mm"] += length
                out["r_mohm"] += r
            else:
                out["length_mm"] += length
                out["r_mohm"] += r
                out["l_nH"] += l
                out["min_width_mm"] = min(out["min_width_mm"], w)
                out["layers"][kind] = out["layers"].get(kind, 0.0) + length
            u = pu
        out["nodes"].append(s)
        out["nodes"].reverse()
        if out["min_width_mm"] == 99.0:
            out["min_width_mm"] = None
        return out

    def stub(self, a, via, b):
        """How far pad `via` hangs off the copper path from pad a to pad b: (d(a,via) + d(via,b) - d(a,b)) / 2."""
        ab, av, vb = self.path(a, b), self.path(a, via), self.path(via, b)
        if not (ab and av and vb):
            return None
        return max(0.0, (av["length_mm"] + vb["length_mm"] - ab["length_mm"]) / 2)


if __name__ == "__main__":
    import sys
    bd = Board.load(sys.argv[1])
    print(len(bd.parts), "parts,", len(bd.tracks), "tracks,", len(bd.vias), "vias,", len(bd.zones), "zone islands; layers",
          bd.layers, "planes", sorted(bd.stackup.planes))
    if len(sys.argv) >= 5:
        n = bd.net(sys.argv[2])
        a, b2 = sys.argv[3].split("."), sys.argv[4].split(".")
        print(n.path(tuple(a), tuple(b2)))
