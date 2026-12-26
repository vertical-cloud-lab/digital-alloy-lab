#!/usr/bin/env python3
"""Shared code of the round 6 order-file review: load the order files, rebuild the copper nets, name the pads
from footprint geometry, and compare with the schematic netlist.

Connectivity comes from the Gerber copper and the plated drill hits only. Pad names come from the placement
file (designator, point, side), the KiCad footprint named for the part (stock library or the project's lib/),
and a fit of that footprint's pads onto copper flashes. Nothing here reads a net from the board file.
"""
from __future__ import annotations

import csv
import math
import os
import re
from collections import defaultdict

import numpy as np
import shapely
from shapely.strtree import STRtree

import gerberlib as G

CU_ORDER = ["L1", "L2", "L3", "L4"]


# ------------------------------------------------------------------------------------------------------------
# s-expressions (KiCad netlist, footprints, and the few board-file fields the review is allowed to read)
# ------------------------------------------------------------------------------------------------------------
_SX = re.compile(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+')


def sx_parse(text: str):
    stack = [[]]
    for m in _SX.finditer(text):
        t = m.group(0)
        if t == "(":
            new = []
            stack[-1].append(new)
            stack.append(new)
        elif t == ")":
            stack.pop()
        elif t[0] == '"':
            stack[-1].append(t[1:-1].replace('\\"', '"').replace("\\\\", "\\"))
        else:
            stack[-1].append(t)
    return stack[0][0]


def sx_find(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]


def sx_get(node, key, default=None):
    for c in node:
        if isinstance(c, list) and c and c[0] == key:
            return c
    return default


# ------------------------------------------------------------------------------------------------------------
# schematic netlist (kicad-cli sch export netlist, kicadsexpr format)
# ------------------------------------------------------------------------------------------------------------
def load_netlist(path):
    root = sx_parse(open(path, encoding="utf-8").read())
    comps = {}
    for c in sx_find(sx_get(root, "components"), "comp"):
        ref = sx_get(c, "ref")[1]
        props = {p[1][1]: (p[2][1] if len(p) > 2 else True) for p in sx_find(c, "property")}
        fields = {}
        fl = sx_get(c, "fields")
        if fl:
            for f in sx_find(fl, "field"):
                fields[f[1][1]] = f[2] if len(f) > 2 else ""
        fp = sx_get(c, "footprint")
        comps[ref] = dict(ref=ref, value=sx_get(c, "value")[1], footprint=fp[1] if fp else "",
                          dnp="dnp" in props, exclude_from_bom="exclude_from_bom" in props,
                          exclude_from_board="exclude_from_board" in props, lcsc=fields.get("LCSC", ""),
                          fields=fields, sheet=(sx_get(c, "sheetpath") or [0, [0, ""]])[1][1], pins={})
    nets = {}
    for n in sx_find(sx_get(root, "nets"), "net"):
        name = sx_get(n, "name")[1]
        nodes = []
        for nd in sx_find(n, "node"):
            ref, pin = sx_get(nd, "ref")[1], sx_get(nd, "pin")[1]
            pt = sx_get(nd, "pintype")
            nodes.append((ref, pin))
            comps[ref]["pins"].setdefault(pin, name)
            comps[ref].setdefault("pintype", {})[pin] = pt[1] if pt else ""
        nets[name] = nodes
    return comps, nets


# ------------------------------------------------------------------------------------------------------------
# footprints
# ------------------------------------------------------------------------------------------------------------
def find_footprint(fpid, libdirs):
    lib, _, name = fpid.partition(":")
    for d in libdirs:
        p = os.path.join(d, lib + ".pretty", name + ".kicad_mod")
        if os.path.isfile(p):
            return p
    return None


def load_footprint(path):
    root = sx_parse(open(path, encoding="utf-8").read())
    pads = []
    for p in sx_find(root, "pad"):
        num, typ, shape = p[1], p[2], p[3]
        at = sx_get(p, "at")
        size = sx_get(p, "size")
        layers = sx_get(p, "layers")[1:]
        drill = sx_get(p, "drill")
        dr = None
        px, py = float(at[1]), float(at[2])
        prot = float(at[3]) if len(at) > 3 else 0.0
        hx, hy = px, py
        if drill:
            vals = [v for v in drill[1:] if isinstance(v, str)]
            if vals and vals[0] == "oval":
                dr = (float(vals[1]), float(vals[2]) if len(vals) > 2 else float(vals[1]))
            elif vals:
                dr = (float(vals[0]), float(vals[0]))
            off = sx_get(drill, "offset")
            if off:
                # the copper shape sits at the pad position plus this offset, turned by the pad's own angle;
                # KiCad flashes the pad there, and the hole (if any) stays at the pad position
                a = math.radians(prot)
                ox, oy = float(off[1]), float(off[2])
                px += ox * math.cos(a) + oy * math.sin(a)
                py += -ox * math.sin(a) + oy * math.cos(a)
        cu = [l for l in layers if l.endswith(".Cu")]
        pads.append(dict(num=num, type=typ, shape=shape, x=px, y=py, hole_x=hx, hole_y=hy,
                         rot=prot, w=float(size[1]), h=float(size[2]),
                         layers=layers, drill=dr,
                         f_cu=any(l in ("F.Cu", "*.Cu", "F&B.Cu") for l in cu),
                         b_cu=any(l in ("B.Cu", "*.Cu", "F&B.Cu") for l in cu),
                         paste=any(l in ("F.Paste", "*.Paste", "F&B.Paste") for l in layers),
                         mask=any(l in ("F.Mask", "*.Mask", "F&B.Mask") for l in layers)))
    attr = sx_get(root, "attr")
    return dict(name=root[1], pads=pads, attr=attr[1:] if attr else [])


def rot_pt(x, y, deg):
    """Footprint-local point (KiCad, y down) -> offset in the Gerber frame (y up) for a footprint turned deg
    counterclockwise as seen from the top."""
    a = math.radians(deg)
    X, Y = x, -y
    return X * math.cos(a) - Y * math.sin(a), X * math.sin(a) + Y * math.cos(a)


# ------------------------------------------------------------------------------------------------------------
# the order: Gerbers + drills
# ------------------------------------------------------------------------------------------------------------
class Board:
    pass


def classify(gf):
    ff = gf.file_attrs.get(".FileFunction", "")
    p = ff.split(",")
    if p[0] == "Copper":
        return p[1]                      # L1..L4
    if p[0] == "Soldermask":
        return "mask_" + p[1].lower()
    if p[0] == "Paste":
        return "paste_" + p[1].lower()
    if p[0] == "Legend":
        return "silk_" + p[1].lower()
    if p[0] == "Profile":
        return "outline"
    if p[0] == "Drillmap":
        return "drillmap"
    return "other:" + ff


def load_board(gdir, want=("L1", "L2", "L3", "L4")) -> Board:
    b = Board()
    b.dir = gdir
    b.files = {}
    b.layers = {}
    b.drills = []
    for f in sorted(os.listdir(gdir)):
        p = os.path.join(gdir, f)
        if f.lower().endswith(".drl"):
            b.drills.append(G.read_excellon(p))
            continue
        if f.lower().endswith(".gbrjob"):
            continue
        with open(p, "r", encoding="latin-1") as fh:
            head = fh.read(4000)
        m = re.search(r"TF\.FileFunction,([^*]*)\*", head)
        role_hint = m.group(1) if m else ""
        role = None
        if role_hint.startswith("Copper"):
            role = role_hint.split(",")[1]
        if want is not None and role not in want and not (role is None and "all" in want):
            b.files[f] = role_hint
            continue
        gf = G.read_gerber(p)
        b.layers[classify(gf)] = gf
        b.files[f] = role_hint
    b.pth = [h for d in b.drills for h in d.hits if h.plated]
    b.npth = [h for d in b.drills for h in d.hits if not h.plated]
    return b


def build_nets(b: Board):
    """Connected copper over the four layers, joined through plated hits. Node ids: (layer, object index) and
    ('H', hit index)."""
    ids = {}
    b.node_of = ids
    b.cu_objs = []                       # (layer, index, obj)
    for L in CU_ORDER:
        for i, o in enumerate(b.layers[L].objs):
            if not o.dark:
                raise RuntimeError(f"{L}: clear-polarity object in a copper layer (not handled)")
            ids[(L, i)] = len(b.cu_objs)
            b.cu_objs.append((L, i, o))
    n_obj = len(b.cu_objs)
    uf = G.UnionFind(n_obj + len(b.pth))
    b.trees = {}
    b.layer_index = {}
    b.links = []                         # (node a, node b) for every touching pair, for fault tracing
    for L in CU_ORDER:
        objs = b.layers[L].objs
        geoms = np.array([o.geom for o in objs], dtype=object)
        tree = STRtree(geoms)
        b.trees[L] = tree
        b.layer_index[L] = geoms
        a, c = tree.query(geoms, predicate="intersects")
        for i, j in zip(a.tolist(), c.tolist()):
            if i < j:
                uf.union(ids[(L, i)], ids[(L, j)])
                b.links.append((ids[(L, i)], ids[(L, j)]))
    b.hit_layers = []
    for k, h in enumerate(b.pth):
        hg = h.geom
        hn = n_obj + k
        touched = {}
        for L in CU_ORDER:
            idx = b.trees[L].query(hg, predicate="intersects")
            touched[L] = idx.tolist()
            for i in idx.tolist():
                uf.union(hn, ids[(L, i)])
        b.hit_layers.append(touched)
    b.uf = uf
    b.n_obj = n_obj
    return b


def net_of(b, L, i):
    return b.uf.find(b.node_of[(L, i)])


# ------------------------------------------------------------------------------------------------------------
# BOM / placement
# ------------------------------------------------------------------------------------------------------------
def load_cpl(path):
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            rows.append(dict(ref=r["Designator"].strip(), x=float(r["Mid X"].replace("mm", "")),
                             y=float(r["Mid Y"].replace("mm", "")), side=r["Layer"].strip(),
                             rot=float(r["Rotation"]), raw=r))
    return rows


def load_bom(path):
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            rows.append(dict(comment=r["Comment"], refs=[x.strip() for x in r["Designator"].split(",") if x.strip()],
                             footprint=r["Footprint"], lcsc=r["LCSC Part #"].strip(), raw=r))
    return rows


# ------------------------------------------------------------------------------------------------------------
# pad naming: fit each part's library footprint onto the copper flashes
# ------------------------------------------------------------------------------------------------------------
PAD_FUNCS = ("SMDPad", "ComponentPad", "HeatsinkPad", "BGAPad", "ConnectorPad", "CastellatedPad", "TestPad",
             "WasherPad", "FiducialPad")


def pad_flashes(b, layer="L1"):
    out = []
    for i, o in enumerate(b.layers[layer].objs):
        if o.kind == "flash" and o.func.split(",")[0] in PAD_FUNCS:
            x0, y0, x1, y1 = o.geom.bounds
            out.append(dict(i=i, x=o.x, y=o.y, w=x1 - x0, h=y1 - y0, func=o.func, ap=o.ap,
                            cx=(x0 + x1) / 2, cy=(y0 + y1) / 2))
    return out


def _key(x, y):
    return (int(round(x * 1000)), int(round(y * 1000)))


class PadIndex:
    def __init__(self, flashes):
        self.flashes = flashes
        self.by = defaultdict(list)
        for k, f in enumerate(flashes):
            self.by[_key(f["x"], f["y"])].append(k)

    def at(self, x, y, tol_um=2):
        kx, ky = _key(x, y)
        res = []
        for dx in range(-tol_um, tol_um + 1):
            for dy in range(-tol_um, tol_um + 1):
                res.extend(self.by.get((kx + dx, ky + dy), ()))
        return res


def _size_ok(pad, rot, f, tol=0.011):
    if pad["shape"] == "custom":
        return True
    tot = (pad["rot"] + rot) % 180.0          # the pad's own angle in the library file plus the footprint's
    w, h = pad["w"], pad["h"]
    ok_a = abs(f["w"] - w) < tol and abs(f["h"] - h) < tol
    ok_b = abs(f["w"] - h) < tol and abs(f["h"] - w) < tol
    if abs(tot) < 1e-6:
        return ok_a
    if abs(tot - 90) < 1e-6:
        return ok_b
    return True


def fit_part(fp, pidx: PadIndex, cx, cy, rots=(0, 90, 180, 270), search=None, mirror=False, strict=True):
    """All poses of footprint fp near (cx, cy) whose copper pads land on pad flashes.

    strict: every copper pad of the library footprint must land on a flash of the same size.
    not strict: position only, and pads may be missing; the poses with the most pads found are returned, each with
    the list of size differences and of library pads that have no flash (so a footprint that was edited on the
    board is still found, and the edit is reported).
    Each pose: rot, ox, oy (footprint anchor), d (distance of the given point to the anchor and to three kinds of
    pad center), assign {pad index -> flash index}."""
    cu_pads = [(k, p) for k, p in enumerate(fp["pads"]) if (p["b_cu"] if mirror else p["f_cu"])]
    if not cu_pads:
        return []
    ext = max(math.hypot(p["x"], p["y"]) for _, p in cu_pads)
    if search is None:
        search = 2 * ext + 1.5
    fl = pidx.flashes
    near = [k for k, f in enumerate(fl) if abs(f["x"] - cx) <= search and abs(f["y"] - cy) <= search]
    poses = []
    seen = set()
    anchors = cu_pads[:1] if strict else (cu_pads[:4] + cu_pads[-2:])
    need = len(cu_pads) if strict else max(1, int(math.ceil(0.6 * len(cu_pads))))
    for rot in rots:
        q = {k: rot_pt(-p["x"] if mirror else p["x"], p["y"], rot) for k, p in cu_pads}
        for k0, p0 in anchors:
            cands = [(fl[k]["x"] - q[k0][0], fl[k]["y"] - q[k0][1]) for k in near
                     if (not strict) or _size_ok(p0, rot, fl[k])]
            for ox, oy in cands:
                sig = (rot, _key(ox, oy))
                if sig in seen:
                    continue
                seen.add(sig)
                assign = {}
                missing = []
                size_diffs = []
                for k, p in cu_pads:
                    hits = pidx.at(ox + q[k][0], oy + q[k][1])
                    good = [m for m in hits if _size_ok(p, rot, fl[m])]
                    if good:
                        assign[k] = good[0]
                    elif hits and not strict:
                        assign[k] = hits[0]
                        f = fl[hits[0]]
                        size_diffs.append(dict(pad=p["num"], library=[p["w"], p["h"]],
                                               copper=[round(f["w"], 3), round(f["h"], 3)]))
                    else:
                        missing.append(p["num"])
                        if strict:
                            break
                if len(assign) < need:
                    continue
                vals = list(assign.values())
                xs = [fl[m]["cx"] for m in vals]
                ys = [fl[m]["cy"] for m in vals]
                x0 = min(fl[m]["cx"] - fl[m]["w"] / 2 for m in vals)
                x1 = max(fl[m]["cx"] + fl[m]["w"] / 2 for m in vals)
                y0 = min(fl[m]["cy"] - fl[m]["h"] / 2 for m in vals)
                y1 = max(fl[m]["cy"] + fl[m]["h"] / 2 for m in vals)
                cen_pad = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)      # center of the pad centers' box
                cen_box = ((x0 + x1) / 2, (y0 + y1) / 2)                          # center of the pads' copper box
                cen_avg = (sum(xs) / len(xs), sum(ys) / len(ys))                  # mean of pad centers
                d = dict(anchor=math.hypot(ox - cx, oy - cy),
                         pad_center_box=math.hypot(cen_pad[0] - cx, cen_pad[1] - cy),
                         copper_box=math.hypot(cen_box[0] - cx, cen_box[1] - cy),
                         pad_mean=math.hypot(cen_avg[0] - cx, cen_avg[1] - cy))
                poses.append(dict(rot=rot, ox=ox, oy=oy, d=d, dmin=min(d.values()), assign=assign,
                                  missing=missing, size_diffs=size_diffs, n=len(assign),
                                  centers=dict(pad_center_box=cen_pad, copper_box=cen_box, pad_mean=cen_avg)))
    if poses and not strict:
        top = max(p["n"] for p in poses)
        poses = [p for p in poses if p["n"] == top]
    return poses


def pin_map(fp, pose):
    """pad number -> sorted tuple of flash indices, for one pose."""
    m = defaultdict(list)
    for k, fi in pose["assign"].items():
        m[fp["pads"][k]["num"]].append(fi)
    return {n: tuple(sorted(v)) for n, v in m.items()}
