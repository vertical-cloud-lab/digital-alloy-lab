#!/usr/bin/env python3
"""Pre-order assembly checks for a KiCad board to be assembled by JLCPCB (scan controller, issue 551).

Written after two JLCPCB holds that our own checks had passed: on 2026-12-21 JLC's DFM found PS1/PS2's real bodies
on C18, C19 and C33 (our footprint drew the body centered on the pins), and on 2026-12-24 JLC paused assembly because
294 of 343 vias sat in SMD pads (KiCad's DRC allows a same-net via in a pad).  export.py runs these checks and refuses
to write order files while any check fails (unless an override pins that check's count).

Usage
-----
    python3 -I assembly_checks.py BOARD.kicad_pcb [--bom BOM.csv] [--cpl CPL.csv] [--out DIR]
        [--figure-refs PS1,PS2] [--note TEXT] [--online]
    python3 -I assembly_checks.py BOARD.kicad_pcb --update-bodies [--bom BOM.csv] [--cache DIR] [--online]

Writes DIR/assembly_checks.json and DIR/SUMMARY.md (default DIR: out/assembly_checks next to this script), plus
DIR/jlc_body_collision.png when bodies collide or --figure-refs names parts to draw; prints one line per check and
exits 1 if any check has status "fail".  BOM/CPL default to out/jlc/<board>-bom.csv and -cpl.csv next to the board.
The KiCad DRC runs on a copy of the board, its project, schematics and .kicad_dru in a temporary folder (the DRU next
to the board, else the one next to this script).

JLC's library data comes from jlc_bodies.json only (offline).  --update-bodies rebuilds it from EasyEDA records in
--cache (one <LCSC>.json per part, as written by jlc_footprint_check.py --fetch [--direct]); --online fetches missing
records directly from EasyEDA first, 15 s apart, stopping at the first HTTP 403.  The raw EasyEDA JSON is third-party
data: keep it in /tmp and commit only jlc_bodies.json.

Module use (export.py)
----------------------
    run_all(board_path, bom_csv=None, cpl_csv=None, *, out_dir=None, offline=True) -> list[dict]

Each result is {"check", "status" ("pass"|"fail"|"warn"), "count", "summary", "threshold", "details"}.  "count" is
stable (the number of offending items, not capped) so an override can pin it.  Status rule: "fail" when JLC would
hold the order or the joint would certainly be bad (no paste, foreign copper in a pad opening, a body on another
part); "warn" when it only raises the risk of a bad joint or needs a person's look.
"""
from __future__ import annotations

import argparse
import csv
import datetime
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUT = os.path.join(HERE, "out", "assembly_checks")
BODIES_JSON = os.path.join(HERE, "jlc_bodies.json")
DEFAULT_DRU = os.path.join(HERE, "scan-controller.kicad_dru")
VIA_RULE = "no via in SMD pad"
DRC_CAP = 199                # KiCad reports at most 199 violations of one type (DRC_ENGINE error limit)
HOLE_TOUCH = 0.10            # mm: the DRU rule's physical_hole_clearance min when no .kicad_dru gives one
#                              (JLC's minimum solder-mask web, published); via_rule_min() reads the board's own


def via_rule_min(board_path):
    """The "no via in SMD pad" rule's minimum hole clearance (mm) from the .kicad_dru next to the board (or the
    default one), so this check and the DRC use the same number."""
    for f in (os.path.splitext(os.path.abspath(board_path))[0] + ".kicad_dru", DEFAULT_DRU):
        if os.path.exists(f):
            t = open(f).read()
            i = t.find('(rule "%s"' % VIA_RULE)
            m = re.search(r"physical_hole_clearance\s*\(min\s*([0-9.]+)\s*mm\)", t[i:]) if i >= 0 else None
            if m:
                return float(m.group(1))
    return HOLE_TOUCH
MAX_DETAILS = 50

# Thresholds and their sources (read 2026-12-25; "published" = JLCPCB's own pages, "estimate" = our judgment)
JLC = {
    "pcb": "https://jlcpcb.com/capabilities/pcb-capabilities",
    "pcba": "https://jlcpcb.com/capabilities/pcb-assembly-capabilities",
    "terms": "https://jlcpcb.com/help/article/Terms-and-Conditions-of-JLCPCB-Assembly-Service",
    "rails": "https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order",
    "faq2": "https://jlcpcb.com/help/article/pcb-assembly-faqs-part-2",
    "aftersales": "https://jlcpcb.com/help/article/common-pcba-after-sales-issues-and-faq",
    "spacing": "https://jlcpcb.com/help/article/minimum-spacing-for-smd-components",
    "stencil": "https://jlcpcb.com/help/article/instructions-for-stencil-order",
    "mask_blog": "https://jlcpcb.com/blog/basic-design-of-solder-mask",
    "wave_blog": "https://jlcpcb.com/blog/mixed-technology-pcb-assembly-combining-smt-and-tht",
    "selective_blog": "https://jlcpcb.com/blog/selective-soldering",
    "silk_blog": "https://jlcpcb.com/blog/character-design-specifications",
    "pofv": "https://jlcpcb.com/news/free-via-in-pad-6-20-layer-pcbs-pofv",
}
TH = {
    "overlap_mm2": 0.01,     # estimate: noise floor for polygon overlaps (jlc_footprint_check.py uses the same)
    "cy_intrusion_mm": 0.10, # IPC-7351 least-density courtyard excess: a JLC body entering a neighbor's courtyard by
                             # less than this cannot reach the neighbor's body
    "stencil_mm": 0.12,      # estimate: JLC does not publish the PCBA stencil; 0.12 mm is one of its standard ones
    "area_ratio_min": 0.66,  # IPC-7525 (JLC's stencil blog quotes the same 0.66)
    "mask_dam_mm": 0.10,     # published: minimum mask bridge, green or other light colors, 1 oz outer copper
    "mask_expansion_mm": 0.0,  # published: "Pad size:soldermask opening can be 1:1"; our Gerbers have 0 expansion
    "tht_smd_mm": 2.5,       # published (JLC blog): wave soldering needs 2.5 mm between SMT and THT
    "edge_mm": 2.5,          # published (assembly terms): component body to board edge >= 2.5 mm
    "silk_clear_mm": 0.15,   # published (JLC blog): silkscreen within 0.15 mm of pads or exposed copper is removed
    "board_min_mm": (70, 70), "board_max_mm": (460, 500),   # published: Standard PCBA board size
}


def _now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def result(check, status, count, summary, threshold, details, **extra):
    r = {"check": check, "status": status, "count": int(count), "summary": summary, "threshold": threshold,
         "details": list(details)[:MAX_DETAILS]}
    if len(details) > MAX_DETAILS:
        r["details_truncated"] = len(details)
    r.update(extra)
    return r


def _r(v, n=3):
    return None if v is None else round(float(v), n)


def _natkey(s):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", s or "")]


# ----------------------------------------------------------------------------- board model
class Board:
    """Everything the checks need, read once with pcbnew and turned into shapely geometry (mm, KiCad frame y down)."""

    def __init__(self, path):
        import pcbnew
        from shapely.geometry import Point
        self.path = os.path.abspath(path)
        self.pcbnew = pcbnew
        b = pcbnew.LoadBoard(self.path)
        self.board = b
        err = pcbnew.FromMM(0.005)
        mm = pcbnew.ToMM

        def poly(item, layer):
            ps = pcbnew.SHAPE_POLY_SET()
            item.TransformShapeToPolygon(ps, layer, 0, err, pcbnew.ERROR_INSIDE)
            return polyset(ps)

        self.fps, self.pads = {}, []
        for fp in b.GetFootprints():
            ref = fp.GetReference()
            attrs = fp.GetAttributes()
            try:
                cy = polyset(fp.GetCourtyard(pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd))
            except Exception:  # noqa: BLE001
                cy = None
            f = {"ref": ref, "fpid": fp.GetFPIDAsString(), "x": mm(fp.GetPosition().x), "y": mm(fp.GetPosition().y),
                 "orient": fp.GetOrientationDegrees(), "flipped": fp.IsFlipped(), "courtyard": cy,
                 "dnp": bool(attrs & 256), "excl_pos": bool(attrs & 4), "excl_bom": bool(attrs & 8),
                 "tht": bool(attrs & 1), "smd": bool(attrs & 2), "pads": [], "value": fp.GetValue(),
                 "lib": str(fp.GetFPID().GetLibNickname()),
                 "lcsc": fp.GetFieldByName("LCSC").GetText().strip() if fp.HasFieldByName("LCSC") else ""}
            for p in fp.Pads():
                onF, onB = p.IsOnLayer(pcbnew.F_Cu), p.IsOnLayer(pcbnew.B_Cu)
                attr = p.GetAttribute()
                d = {"ref": ref, "num": p.GetNumber(), "net": p.GetNetname(),
                     "type": {pcbnew.PAD_ATTRIB_PTH: "pth", pcbnew.PAD_ATTRIB_SMD: "smd",
                              pcbnew.PAD_ATTRIB_CONN: "conn", pcbnew.PAD_ATTRIB_NPTH: "npth"}.get(attr, str(attr)),
                     "x": mm(p.GetPosition().x), "y": mm(p.GetPosition().y), "onF": onF, "onB": onB,
                     "paste": p.IsOnLayer(pcbnew.F_Paste), "mask": p.IsOnLayer(pcbnew.F_Mask),
                     "cu": None, "paste_poly": None, "hole": None}
                if onF or onB:
                    d["cu"] = poly(p, pcbnew.F_Cu if onF else pcbnew.B_Cu)
                if d["paste"]:
                    pp = poly(p, pcbnew.F_Paste)
                    try:
                        m = p.GetSolderPasteMargin(pcbnew.F_Paste)
                        mx = mm(m.x)
                    except Exception:  # noqa: BLE001
                        mx = 0.0
                    if pp is not None and abs(mx) > 1e-6:
                        pp = pp.buffer(mx, join_style=2)
                    d["paste_poly"] = pp
                if p.HasHole():
                    ds = p.GetDrillSize()
                    dx, dy = mm(ds.x), mm(ds.y)
                    if dx > 0:
                        d["hole"] = (Point(d["x"], d["y"]).buffer(min(dx, dy) / 2, 24) if abs(dx - dy) < 1e-6 else
                                     _slot(p, pcbnew))
                f["pads"].append(d)
                self.pads.append(d)
            self.fps[ref] = f
        self.vias, self.tracks = [], []
        for t in b.GetTracks():
            if isinstance(t, pcbnew.PCB_VIA):
                x, y = mm(t.GetPosition().x), mm(t.GetPosition().y)
                try:
                    w = mm(t.GetWidth(pcbnew.F_Cu))
                except TypeError:
                    w = mm(t.GetWidth())
                self.vias.append({"x": x, "y": y, "drill": mm(t.GetDrillValue()), "width": w, "net": t.GetNetname(),
                                  "locked": bool(t.IsLocked()), "uuid": t.m_Uuid.AsString()})
            else:
                lay = t.GetLayer()
                if lay in (pcbnew.F_Cu, pcbnew.B_Cu):
                    self.tracks.append({"layer": "F" if lay == pcbnew.F_Cu else "B", "net": t.GetNetname(),
                                        "geom": poly(t, lay)})
        self.zones = []
        for z in b.Zones():
            if z.GetIsRuleArea():
                continue
            for lay, s in ((pcbnew.F_Cu, "F"), (pcbnew.B_Cu, "B")):
                if z.IsOnLayer(lay):
                    try:
                        g = polyset(z.GetFilledPolysList(lay))
                    except Exception:  # noqa: BLE001
                        g = None
                    if g is not None:
                        self.zones.append({"layer": s, "net": z.GetNetname(), "geom": g})
        self.outline = None
        ps = pcbnew.SHAPE_POLY_SET()
        if b.GetBoardPolygonOutlines(ps):
            self.outline = polyset(ps)
        self._silk = None

    def silk(self):
        """F.SilkS geometry per item: list of (owner ref or '', description, geometry)."""
        if self._silk is not None:
            return self._silk
        pcbnew = self.pcbnew
        err = pcbnew.FromMM(0.01)
        out = []

        def add(owner, item, what):
            if item.GetLayer() != pcbnew.F_SilkS:
                return
            if hasattr(item, "IsVisible") and not item.IsVisible():
                return
            ps = pcbnew.SHAPE_POLY_SET()
            try:
                item.TransformShapeToPolygon(ps, pcbnew.F_SilkS, 0, err, pcbnew.ERROR_INSIDE)
            except Exception:  # noqa: BLE001
                return
            g = polyset(ps)
            if g is not None:
                out.append((owner, what, g))

        for d in self.board.GetDrawings():
            add("", d, d.GetClass())
        for fp in self.board.GetFootprints():
            ref = fp.GetReference()
            for it in fp.GraphicalItems():
                add(ref, it, it.GetClass())
            for fld in (fp.Reference(), fp.Value()):
                add(ref, fld, "field " + fld.GetName() if hasattr(fld, "GetName") else "field")
        self._silk = out
        return out


def _slot(p, pcbnew):
    from shapely.geometry import LineString
    ps = pcbnew.SHAPE_POLY_SET()
    try:
        p.TransformHoleToPolygon(ps, 0, pcbnew.FromMM(0.005), pcbnew.ERROR_INSIDE)
        g = polyset(ps)
        if g is not None:
            return g
    except Exception:  # noqa: BLE001
        pass
    ds = p.GetDrillSize()
    w = pcbnew.ToMM(min(ds.x, ds.y))
    x, y = pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y)
    return LineString([(x, y), (x + 1e-3, y)]).buffer(w / 2)


def polyset(ps):
    import pcbnew
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    if ps is None:
        return None
    polys = []
    for i in range(ps.OutlineCount()):
        ol = ps.Outline(i)
        outer = [(pcbnew.ToMM(ol.CPoint(k).x), pcbnew.ToMM(ol.CPoint(k).y)) for k in range(ol.PointCount())]
        holes = []
        for j in range(ps.HoleCount(i)):
            h = ps.Hole(i, j)
            holes.append([(pcbnew.ToMM(h.CPoint(k).x), pcbnew.ToMM(h.CPoint(k).y)) for k in range(h.PointCount())])
        if len(outer) >= 3:
            p = Polygon(outer, [h for h in holes if len(h) >= 3])
            if not p.is_valid:
                p = p.buffer(0)
            if not p.is_empty:
                polys.append(p)
    if not polys:
        return None
    u = unary_union(polys)
    return None if u.is_empty else u


# ----------------------------------------------------------------------------- BOM / CPL
def read_bom(path):
    by_ref, rows = {}, []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            rows.append(row)
            lc = (row.get("LCSC Part #") or row.get("LCSC") or "").strip()
            for ref in (row.get("Designator") or "").split(","):
                ref = ref.strip()
                if ref:
                    by_ref.setdefault(ref, []).append({"comment": (row.get("Comment") or "").strip(),
                                                       "footprint": (row.get("Footprint") or "").strip(), "lcsc": lc})
    return by_ref, rows


def read_cpl(path):
    out, dup = {}, []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            ref = (row.get("Designator") or "").strip()
            if not ref:
                continue
            if ref in out:
                dup.append(ref)
            out[ref] = {"x": float(str(row.get("Mid X", "0")).replace("mm", "").strip()),
                        "y": float(str(row.get("Mid Y", "0")).replace("mm", "").strip()),
                        "layer": (row.get("Layer") or "").strip(),
                        "rot": float(str(row.get("Rotation", "0")).strip() or 0)}
    return out, dup


def fitted_refs(B, bom, cpl):
    """Parts JLC will place: CPL rows (else footprints not DNP and not excluded from position files)."""
    if cpl is not None:
        return sorted((r for r in cpl if r in B.fps), key=_natkey)
    return sorted((r for r, f in B.fps.items() if not f["dnp"] and not f["excl_pos"]), key=_natkey)


# ----------------------------------------------------------------------------- 1. KiCad DRC
def _strip_rule(dru_text, name):
    """DRU text without the (rule "name" ...) block (balanced parentheses)."""
    i = dru_text.find('(rule "%s"' % name)
    if i < 0:
        return dru_text, False
    depth, j = 0, i
    while j < len(dru_text):
        if dru_text[j] == "(":
            depth += 1
        elif dru_text[j] == ")":
            depth -= 1
            if depth == 0:
                break
        j += 1
    return dru_text[:i] + dru_text[j + 1:], True


def _drc_dir(board_path, dru_text, tmp):
    """Copy the board, its project, schematics (for parity) and library tables into tmp; write the DRU."""
    src = os.path.dirname(os.path.abspath(board_path))
    stem = os.path.splitext(os.path.basename(board_path))[0]
    os.makedirs(tmp, exist_ok=True)
    shutil.copy2(board_path, os.path.join(tmp, stem + ".kicad_pcb"))
    for fn in os.listdir(src):
        if fn.endswith(".kicad_sch") or fn in ("fp-lib-table", "sym-lib-table") or fn == stem + ".kicad_pro":
            shutil.copy2(os.path.join(src, fn), os.path.join(tmp, fn))
    if os.path.isdir(os.path.join(src, "lib")) and not os.path.exists(os.path.join(tmp, "lib")):
        os.symlink(os.path.join(src, "lib"), os.path.join(tmp, "lib"))
    if dru_text is not None:
        with open(os.path.join(tmp, stem + ".kicad_dru"), "w") as f:
            f.write(dru_text)
    return os.path.join(tmp, stem + ".kicad_pcb")


def _start_drc(pcb, out_json):
    cmd = ["kicad-cli", "pcb", "drc", "--severity-error", "--exit-code-violations", "--schematic-parity",
           "--format", "json", "-o", out_json, pcb]
    return subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                            cwd=os.path.dirname(pcb))


def check_kicad_drc(board_path, tmp_root):
    """kicad-cli DRC (errors only, schematic parity on), with the board's .kicad_dru (or the default one).

    Fails on every error, unconnected item and parity issue except hits of the "no via in SMD pad" rule, which
    via_in_smd_pad owns.  KiCad stops reporting a violation type at 199, so the rule's hits would hide other
    hole-clearance errors: the other violations come from a second run with that rule removed."""
    src_dru = os.path.splitext(board_path)[0] + ".kicad_dru"
    dru_note = None
    if os.path.exists(src_dru):
        dru_text = open(src_dru).read()
    elif os.path.exists(DEFAULT_DRU):
        dru_text = open(DEFAULT_DRU).read()
        dru_note = "no .kicad_dru next to the board: used %s" % os.path.relpath(DEFAULT_DRU, HERE)
    else:
        dru_text, dru_note = None, "no .kicad_dru found: KiCad's built-in rules only"
    stripped, had_rule = _strip_rule(dru_text or "", VIA_RULE)
    runs = {"full": _drc_dir(board_path, dru_text, os.path.join(tmp_root, "drc_full"))}
    if had_rule:
        runs["other"] = _drc_dir(board_path, stripped, os.path.join(tmp_root, "drc_other"))
    procs = {k: (_start_drc(p, p + ".drc.json"), p + ".drc.json") for k, p in runs.items()}
    rep, logs, codes = {}, {}, {}
    for k, (p, js) in procs.items():
        out, _ = p.communicate(timeout=600)
        logs[k], codes[k] = out, p.returncode
        try:
            rep[k] = json.load(open(js))
        except (OSError, ValueError):
            rep[k] = None
    full = rep.get("full")
    if full is None or codes["full"] not in (0, 5):
        return result("kicad_drc", "fail", 1, "kicad-cli DRC did not run (exit %s)." % codes.get("full"),
                      "kicad-cli pcb drc must run", [{"kind": "log", "text": (logs.get("full") or "")[-1500:]}])
    via_hits = [v for v in full.get("violations", []) if "rule '%s'" % VIA_RULE in v.get("description", "")]
    other_src = rep.get("other") if had_rule else full
    if other_src is None:
        other_src = full
    others = [v for v in other_src.get("violations", []) if "rule '%s'" % VIA_RULE not in v.get("description", "")]
    unconnected = other_src.get("unconnected_items", [])
    parity = other_src.get("schematic_parity", [])
    parity_ran = all("Failed to fetch schematic netlist" not in (logs.get(k) or "") for k in logs)
    by_type = {}
    for v in others:
        by_type[v.get("type", "?")] = by_type.get(v.get("type", "?"), 0) + 1
    capped = [t for t, n in by_type.items() if n >= DRC_CAP]
    count = len(others) + len(unconnected) + len(parity) + (0 if parity_ran else 1)
    details = [{"kind": "counts", "errors_by_type": by_type, "unconnected": len(unconnected),
                "schematic_parity": len(parity), "parity_checked": parity_ran, "via_rule_hits": len(via_hits),
                "via_rule_capped": len(via_hits) >= DRC_CAP, "types_at_report_cap": capped,
                "kicad_version": full.get("kicad_version"), "dru": dru_note or "board's own .kicad_dru"}]
    for v in others[:20]:
        details.append({"kind": "violation", "type": v.get("type"), "description": v.get("description"),
                        "items": [i.get("description") for i in v.get("items", [])][:2],
                        "pos": [(_r(i["pos"]["x"]), _r(i["pos"]["y"])) for i in v.get("items", [])][:1]})
    for u in unconnected[:10]:
        details.append({"kind": "unconnected", "items": [i.get("description") for i in u.get("items", [])][:2]})
    for p in parity[:10]:
        details.append({"kind": "parity", "description": p.get("description"),
                        "items": [i.get("description") for i in p.get("items", [])][:2]})
    if not parity_ran:
        details.append({"kind": "parity", "description": "schematic parity did not run (no schematic next to the "
                        "board?)"})
    status = "fail" if count else "pass"
    summ = ("%d DRC errors outside the via rule, %d unconnected, %d parity issues%s; the \"%s\" rule's %d hits%s "
            "are left to via_in_smd_pad." % (len(others), len(unconnected), len(parity),
                                             "" if parity_ran else ", parity NOT checked", VIA_RULE, len(via_hits),
                                             " (KiCad's per-type report cap)" if len(via_hits) >= DRC_CAP else ""))
    return result("kicad_drc", status, count, summ,
                  "0 errors, 0 unconnected, 0 parity issues: kicad-cli pcb drc --severity-error --schematic-parity "
                  "with the board's .kicad_dru (our rule set)", details, via_rule_hits=len(via_hits),
                  _via_hits=[{"pos": (_r(v["items"][0]["pos"]["x"]), _r(v["items"][0]["pos"]["y"])),
                              "uuid": v["items"][0].get("uuid"), "pad": v["items"][1].get("description")
                              if len(v.get("items", [])) > 1 else None} for v in via_hits])


# ----------------------------------------------------------------------------- 2. vias in SMD pads
def check_via_in_smd_pad(B, fitted, drc=None, hole_min=HOLE_TOUCH):
    """Every via whose hole is inside or within hole_min of SMD pad copper (the DRU rule), U1's locked vias excepted."""
    from shapely import STRtree
    from shapely.geometry import Point
    from shapely.ops import unary_union
    smd = [p for p in B.pads if p["type"] in ("smd", "conn") and p["cu"] is not None]
    tree = STRtree([p["cu"] for p in smd])
    paste = unary_union([p["paste_poly"] for p in B.pads if p["paste_poly"] is not None])
    hits, excepted, annulus_only = [], [], []
    for v in B.vias:
        hole = Point(v["x"], v["y"]).buffer(v["drill"] / 2, 24)
        ring = Point(v["x"], v["y"]).buffer(v["width"] / 2, 24)
        cand = tree.query(ring.buffer(hole_min))
        inpads = []
        for j in cand:
            p = smd[j]
            if hole.distance(p["cu"]) < hole_min:
                inpads.append(p)
            elif ring.intersects(p["cu"]):
                annulus_only.append((v, p))
        if not inpads:
            continue
        keep = [p for p in inpads if not (v["locked"] and p["ref"] == "U1")]
        if not keep:
            excepted.append((v, inpads))
            continue
        frac = max(hole.intersection(p["cu"]).area / hole.area for p in keep)
        hits.append({"x": _r(v["x"]), "y": _r(v["y"]), "drill": v["drill"], "net": v["net"], "uuid": v["uuid"],
                     "pads": ["%s:%s" % (p["ref"], p["num"]) for p in keep],
                     "fitted": any(p["ref"] in fitted for p in keep),
                     "hole_inside_pad": _r(frac, 2),
                     "under_paste": bool(paste is not None and hole.intersects(paste)),
                     "center_in_pad": any(p["cu"].contains(Point(v["x"], v["y"])) for p in keep)})
    by_part, by_pad = {}, {}
    for h in hits:
        for pd in h["pads"]:
            ref = pd.split(":")[0]
            by_part[ref] = by_part.get(ref, 0) + 1
            by_pad[pd] = by_pad.get(pd, 0) + 1
    n = len(hits)
    n_paste = sum(h["under_paste"] for h in hits)
    n_fit = sum(h["fitted"] for h in hits)
    details = [{"kind": "counts", "vias": len(B.vias), "vias_in_smd_pads": n, "under_paste": n_paste,
                "in_pads_of_fitted_parts": n_fit,
                "hole_fully_inside_pad": sum(h["hole_inside_pad"] >= 0.999 for h in hits),
                "center_inside_pad": sum(h["center_in_pad"] for h in hits),
                "pads_with_via": len(by_pad), "parts": len(by_part),
                "excepted_U1_locked": len(excepted),
                "annulus_touches_pad_hole_clear": len({(v["x"], v["y"]) for v, _ in annulus_only}),
                "by_part": dict(sorted(by_part.items(), key=lambda t: _natkey(t[0])))}]
    status = "fail" if n else "pass"
    xnote = ""
    if drc is not None and drc.get("_via_hits") is not None:
        dh = drc["_via_hits"]
        mine = {(round(h["x"], 2), round(h["y"], 2)) for h in hits}
        missing = [d for d in dh if (round(d["pos"][0], 2), round(d["pos"][1], 2)) not in mine]
        need = min(DRC_CAP, n)
        ok = not missing and len(dh) >= need
        details.append({"kind": "drc_crosscheck", "drc_via_rule_hits": len(dh), "script_hits": n,
                        "drc_hits_not_in_script_list": len(missing), "expected_drc_hits_at_least": need, "ok": ok,
                        "missing_examples": missing[:5]})
        xnote = (" DRC's %d via-rule hits all appear in this list." % len(dh) if ok else
                 " Cross-check FAILED: DRC reported %d via-rule hits, %d not in this list (expected >= %d)." % (
                     len(dh), len(missing), need))
        if not ok:
            status = "fail"
    else:
        xnote = " (no DRC run to cross-check)"
    for h in sorted(hits, key=lambda h: (_natkey(h["pads"][0]), h["x"])):
        details.append(dict(kind="via", **h))
    summ = ("%d of %d vias have their hole in an SMD pad or within %.2f mm of one (%d under paste, %d in pads of fitted parts) "
            "on %d pads of %d parts; %d locked U1 thermal vias excepted.%s" % (
                n, len(B.vias), hole_min, n_paste, n_fit, len(by_pad), len(by_part), len(excepted), xnote))
    return result("via_in_smd_pad", status, n, summ,
                  "0 vias whose hole is within %.2f mm of SMD pad copper, U1's locked thermal vias excepted (our DRU "
                  "rule). JLCPCB paused this order on 2026-12-24 for vias in pads; its FAQ says it otherwise proceeds "
                  "by default (%s), and resin-filled, capped vias (POFV) are standard only from 6 layers (%s, %s)"
                  % (hole_min, JLC["faq2"], JLC["pcb"], JLC["pofv"]), details)


# ----------------------------------------------------------------------------- JLC library data (jlc_bodies.json)
EASYEDA_URL = "https://easyeda.com/api/products/{}/components?version=6.4.19.5"


def _J():
    sys.path.insert(0, HERE)
    import jlc_footprint_check as J  # noqa: E402
    return J


def _rings(g, nd=3, tol=0.003):
    """shapely (Multi)Polygon -> list of exterior rings [[x, y], ...] (holes dropped; bodies and pads have none)."""
    if g is None or g.is_empty:
        return []
    g = g.simplify(tol, preserve_topology=True)
    geoms = list(g.geoms) if hasattr(g, "geoms") else [g]
    out = []
    for p in geoms:
        if p.geom_type == "Polygon" and p.area > 0:
            out.append([[round(x, nd), round(y, nd)] for x, y in list(p.exterior.coords)[:-1]])
    return out


def _from_rings(rings):
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    ps = []
    for r in rings or []:
        if len(r) >= 3:
            p = Polygon(r)
            ps.append(p if p.is_valid else p.buffer(0))
    if not ps:
        return None
    u = unary_union(ps)
    return None if u.is_empty else u


def build_bodies(lcscs, cache, path=BODIES_JSON, online=False, interval=15.0):
    """Derive jlc_bodies.json (compact, committed) from raw EasyEDA records in cache (kept in /tmp)."""
    J = _J()
    errors = {}
    if online:
        missing = [lc for lc in lcscs if not os.path.exists(os.path.join(cache, lc + ".json"))]
        if missing:
            os.makedirs(cache, exist_ok=True)
            errors = J.fetch_missing(missing, cache, proxy=None, interval=interval)
    data = {}
    if os.path.exists(path):
        data = json.load(open(path)).get("parts", {})
    for lc in sorted(set(lcscs), key=_natkey):
        src = os.path.join(cache, lc + ".json")
        if not os.path.exists(src):
            errors.setdefault(lc, "not in cache")
            continue
        try:
            j = J.parse_easyeda(src)
        except Exception as e:  # noqa: BLE001
            errors[lc] = "unreadable: %s" % e
            continue
        if j["body99"] is not None:
            body, bsrc = j["body99"], "layer99"
        elif j["o3d_poly"] is not None:
            body, bsrc = j["o3d_poly"], "3d-outline"
        elif j["o3d_box"] is not None:
            body, bsrc = j["o3d_box"], "3d-box"
        else:
            body, bsrc = None, None
        o3 = j["o3d_poly"] if j["o3d_poly"] is not None else j["o3d_box"]
        data[lc] = {
            "title": j["title"], "package": j["package"], "pkg_uuid": j["pkg_uuid"],
            "lcsc_in_record": j["lcsc_in_record"],
            "pads": [{"num": p["num"], "x": round(p["x"], 3), "y": round(p["y"], 3), "layer": p["layer"],
                      "shape": p["shape"], "poly": (_rings(p["geom"], tol=0.01) or [None])[0]} for p in j["pads"]],
            "bottom_pads": j["bottom_pads"],
            "pin_names": j["pin_names"],
            "body": {"source": bsrc, "polys": _rings(body)},
            "outline3d": _rings(o3) if (o3 is not None and bsrc == "layer99") else [],
            "note": j["o3d_note"],
            "source_url": EASYEDA_URL.format(lc),
            "retrieved_utc": datetime.datetime.fromtimestamp(os.path.getmtime(src), datetime.timezone.utc)
            .strftime("%Y-%m-%dT%H:%MZ"),
        }
    out = {"meta": {
        "what": "JLCPCB's library footprint for each LCSC part: pad centers and copper, and the component body outline "
                "(layer 99 body, else the 3D model's outline, else its box), as JLC's DFM uses them",
        "frame": "mm, JLC footprint local frame: origin = the footprint's origin (EasyEDA dataStr.head), x right, "
                 "y down, rotation 0 as drawn in JLC's library",
        "source": "JLCEDA/EasyEDA official library, " + EASYEDA_URL.format("<LCSC>"),
        "derived_by": "assembly_checks.py --update-bodies (bodies simplified to 0.003 mm, pads to 0.01 mm; "
                      "rounded to 1 um)",
        "updated_utc": _now()}, "parts": data}
    items = sorted(data.items(), key=lambda t: _natkey(t[0]))
    with open(path, "w") as f:       # one part per line, so diffs stay readable
        f.write('{"meta": %s,\n "parts": {\n' % json.dumps(out["meta"], indent=None))
        for i, (lc, d) in enumerate(items):
            f.write("  %s: %s%s\n" % (json.dumps(lc), json.dumps(d, separators=(",", ":")),
                                     "," if i < len(items) - 1 else ""))
        f.write(" }\n}\n")
    return data, errors


def load_bodies(path=BODIES_JSON):
    """jlc_bodies.json -> {lcsc: jfp dict in jlc_footprint_check's parse_easyeda format}."""
    if not os.path.exists(path):
        return {}
    J = _J()
    raw = json.load(open(path)).get("parts", {})
    lib = {}
    for lc, d in raw.items():
        pads = [{"num": p["num"], "x": p["x"], "y": p["y"], "layer": p.get("layer"), "shape": p.get("shape"),
                 "geom": _from_rings([p["poly"]]) if p.get("poly") else None} for p in d["pads"]]
        body = _from_rings(d["body"]["polys"])
        lib[lc] = {"title": d["title"], "package": d["package"], "pkg_uuid": d["pkg_uuid"], "shared_polarity": None,
                   "lcsc_in_record": d.get("lcsc_in_record"), "pads": pads, "bottom_pads": d.get("bottom_pads", 0),
                   "pin_names": d.get("pin_names") or {}, "body": body, "body_source": d["body"]["source"],
                   "outline3d": _from_rings(d.get("outline3d")), "note": d.get("note"),
                   "source_url": d.get("source_url"), "retrieved_utc": d.get("retrieved_utc")}
    # polarity lent between parts that share one JLC footprint (same logic as jlc_footprint_check.main)
    pol = {}
    for lc, j in sorted(lib.items()):
        nums = {p["num"] for p in j["pads"] if p["num"]}
        if len(nums) != 2 or not j["pkg_uuid"]:
            continue
        cls = {n: J.polarity_class(j["pin_names"].get(n)) for n in nums}
        if not all(cls.values()):
            names = {n: J.norm_name(j["pin_names"].get(n)) for n in nums}
            a = [n for n in nums if cls[n] == "pos"]
            if len(a) == 1 and [names[n] for n in nums if n not in a] == ["C"]:
                cls = {n: ("pos" if n in a else "neg") for n in nums}
        if all(cls.values()) and sorted(cls.values()) == ["neg", "pos"]:
            prev = pol.get(j["pkg_uuid"])
            if prev is None:
                pol[j["pkg_uuid"]] = (lc, cls)
            elif prev and prev[1] != cls:
                pol[j["pkg_uuid"]] = False
    for lc, j in lib.items():
        s = pol.get(j["pkg_uuid"])
        if s and s[0] != lc:
            j["shared_polarity"] = s
    return lib


class Fits:
    """Where JLC's footprint must sit so its pads (pin 1 on our pad 1) land on ours: jlc_footprint_check's fit."""

    def __init__(self, B, bom, cpl, lib):
        J = _J()
        self.J = J
        self.kfps, _ = J.kicad_data(B.board)
        self.sch = J.schematic_pins(os.path.dirname(B.path))
        self.lib = lib
        self.parts = {}
        for ref in (cpl or {}):
            k = self.kfps.get(ref)
            lc = (bom.get(ref) or [{}])[0].get("lcsc", "") if bom else ""
            e = {"ref": ref, "lcsc": lc or None, "fit": None, "why": None}
            self.parts[ref] = e
            if k is None:
                e["why"] = "not on the board"
                continue
            if k["flipped"]:
                e["why"] = "bottom-side part (not handled)"
                continue
            if not lc or lc not in lib:
                e["why"] = "no LCSC number" if not lc else "no JLC library data for %s in jlc_bodies.json" % lc
                continue
            try:
                a = J.analyse_part(ref, k, lib[lc], cpl[ref]["rot"], self.sch)
            except Exception as ex:  # noqa: BLE001
                e["why"] = "fit failed: %r" % ex
                continue
            if a.get("best_jlc_rotation") is None:
                e["why"] = "; ".join(a.get("flags", [])) or "no fit"
                continue
            a["confidence"] = J.confidence({**a, "flags": a["flags"]})
            e["fit"] = a


def _place(geom, x0, y0, rdeg):
    """Local (JLC frame, y down) geometry rotated by JLC rotation rdeg (ccw from the top) and moved to (x0, y0)."""
    from shapely import affinity
    c, s = math.cos(math.radians(rdeg)), math.sin(math.radians(rdeg))
    return affinity.affine_transform(geom, [c, s, -s, c, x0, y0])


def _place_pt(x, y, x0, y0, rdeg):
    c, s = math.cos(math.radians(rdeg)), math.sin(math.radians(rdeg))
    return (x * c + y * s + x0, -x * s + y * c + y0)


# ----------------------------------------------------------------------------- 3. JLC bodies vs our courtyards
def jlc_bodies_on_board(fits):
    """ref -> JLC body placed where JLC puts the part (its pads on ours, pin 1 on pad 1)."""
    J, out, missing = fits.J, {}, []
    for ref, e in sorted(fits.parts.items(), key=lambda t: _natkey(t[0])):
        if e["fit"] is None:
            missing.append({"part": ref, "lcsc": e["lcsc"], "why": e["why"]})
            continue
        j = fits.lib[e["lcsc"]]
        if j["body"] is None:
            missing.append({"part": ref, "lcsc": e["lcsc"], "why": "JLC footprint has no body outline"})
            continue
        k = fits.kfps[ref]
        out[ref] = J.place(j["body"], (k["x"], k["y"]), e["fit"]["best_jlc_rotation"], tuple(e["fit"]["offset_mm"]))
    return out, missing


def check_jlc_body_collision(B, fits):
    from shapely import STRtree
    from shapely.geometry import Point
    tol = TH["cy_intrusion_mm"]
    bodies, missing = jlc_bodies_on_board(fits)
    refs = sorted(bodies, key=_natkey)
    top = [r for r, f in B.fps.items() if not f["flipped"]]
    cys = [(r, B.fps[r]["courtyard"]) for r in top if B.fps[r]["courtyard"] is not None]
    cy_tree = STRtree([g for _, g in cys])
    pads = [p for p in B.pads if p["onF"] and p["cu"] is not None and p["ref"] in B.fps
            and not B.fps[p["ref"]]["flipped"]]
    pad_tree = STRtree([p["cu"] for p in pads])
    pairs, warn_items = {}, []

    def add(a, b, item):
        key = tuple(sorted((a, b), key=_natkey))
        pairs.setdefault(key, []).append(item)

    for i, a in enumerate(refs):
        ga = bodies[a]
        for b in refs[i + 1:]:
            gb = bodies[b]
            if not ga.envelope.intersects(gb.envelope):
                continue
            ar = ga.intersection(gb).area
            if ar > TH["overlap_mm2"]:
                add(a, b, {"kind": "body_vs_body", "a": a, "b": b, "overlap_mm2": _r(ar)})
        for j in cy_tree.query(ga):
            c, cg = cys[j]
            if c == a:
                continue
            inner = cg.buffer(-tol)
            if inner.is_empty:
                inner = cg.representative_point().buffer(1e-3)
            deep = ga.intersection(inner).area
            if deep > 1e-4:
                inter = ga.intersection(cg)
                depth = 0.0
                for poly in (inter.geoms if hasattr(inter, "geoms") else [inter]):
                    if poly.geom_type == "Polygon":
                        depth = max([depth] + [cg.exterior.distance(Point(xy)) for xy in poly.exterior.coords])
                add(a, c, {"kind": "body_in_courtyard", "body": a, "courtyard": c, "overlap_mm2": _r(inter.area),
                           "depth_mm": _r(depth), "other_has_jlc_body": c in bodies})
        for j in pad_tree.query(ga):
            p = pads[j]
            if p["ref"] == a:
                continue
            ar = ga.intersection(p["cu"]).area
            if ar > TH["overlap_mm2"]:
                add(a, p["ref"], {"kind": "body_over_pad", "body": a, "part": p["ref"], "pad": p["num"],
                                  "overlap_mm2": _r(ar), "pad_mm2": _r(p["cu"].area)})
        own = B.fps[a]["courtyard"]
        if own is not None:
            past = ga.difference(own.buffer(tol, join_style=2))
            if past.area > TH["overlap_mm2"]:
                warn_items.append({"kind": "body_past_own_courtyard", "part": a, "lcsc": fits.parts[a]["lcsc"],
                                   "outside_by_more_than_tol_mm2": _r(past.area),
                                   "of_which_off_board_mm2": _r(past.difference(B.outline).area)
                                   if B.outline is not None else None,
                                   "body_mm2": _r(ga.area), "courtyard_mm2": _r(own.area)})
    coll = [{"kind": "collision", "parts": list(k), "how": v} for k, v in
            sorted(pairs.items(), key=lambda t: (_natkey(t[0][0]), _natkey(t[0][1])))]
    flagged = {r for k in pairs for r in k}
    warn_items = [w for w in warn_items if w["part"] not in flagged]
    n = len(coll)
    status = "fail" if n else ("warn" if (missing or warn_items) else "pass")
    details = [{"kind": "counts", "parts_with_jlc_body": len(bodies), "parts_without": len(missing),
                "colliding_pairs": n, "bodies_past_own_courtyard": len(warn_items)}] + coll + warn_items + \
        [dict(kind="unchecked", **m) for m in missing]
    summ = ("%d part pairs collide (JLC body on another part's JLC body, courtyard or pads)%s; %d of %d placed parts "
            "checked with JLC's body%s%s." % (
                n, (": " + ", ".join("%s x %s" % tuple(c["parts"]) for c in coll[:8]) + ("..." if n > 8 else ""))
                if n else "", len(bodies), len(bodies) + len(missing),
                "; %d without JLC data (courtyard only)" % len(missing) if missing else "",
                "; %d JLC bodies reach past their own courtyard by > %.2f mm without touching another part (%s)" % (
                    len(warn_items), tol, ", ".join("%s %.1f mm^2, %.1f of it off the board" % (
                        w["part"], w["outside_by_more_than_tol_mm2"], w["of_which_off_board_mm2"] or 0)
                        for w in warn_items[:5])) if warn_items else ""))
    return result("jlc_body_collision", status, n, summ,
                  "JLC's library body (jlc_bodies.json, placed so its pads land on ours) must not overlap another "
                  "JLC body (> %.2f mm^2, JLC's own DFM test) or another part's pads, nor enter another part's "
                  "courtyard deeper than %.2f mm (IPC-7351 least-density courtyard excess, so it cannot reach that "
                  "part's body)" % (TH["overlap_mm2"], tol), details, _bodies=bodies)


# ----------------------------------------------------------------------------- 4. CPL landing (where JLC places)
def check_cpl_landing(B, fits, cpl, tol=0.5):
    """Place JLC's footprint exactly as JLC does from each CPL row (Mid X, Mid Y in the Gerbers' frame, y = -KiCad y;
    rotation counterclockwise from JLC's library orientation) and compare it with where it must sit so its pads land
    on ours with pin 1 on pad 1 (jlc_footprint_check.py's fit).  The miss is measured against that fitted placement,
    so a land pattern that differs from ours (C1's pads are 0.5 mm further apart than ours) is not a miss."""
    fails, warns, ok = [], [], 0
    n_turned = n_pos = 0
    for ref in sorted(cpl, key=_natkey):
        e = fits.parts.get(ref) or {"fit": None, "why": "?", "lcsc": None}
        c = cpl[ref]
        if ref not in B.fps:
            fails.append({"kind": "not_on_board", "part": ref})
            continue
        if e["fit"] is None:
            warns.append({"kind": "unverified", "part": ref, "lcsc": e["lcsc"], "why": e["why"]})
            continue
        j = fits.lib[e["lcsc"]]
        a = e["fit"]
        x0, y0, rc = c["x"], -c["y"], c["rot"]
        kp = [(p["num"], p["x"], p["y"]) for p in fits.kfps[ref]["pads"] if p["onF"]]
        if not kp or not j["pads"]:
            warns.append({"kind": "unverified", "part": ref, "lcsc": e["lcsc"], "why": "no top-side pads to compare"})
            continue
        K = (fits.kfps[ref]["x"], fits.kfps[ref]["y"])
        R, off = a["best_jlc_rotation"], a["offset_mm"]
        ox, oy = K[0] + off[0], K[1] + off[1]          # JLC origin where it must be (KiCad frame)
        sym = bool(a.get("tied_rotations"))           # symmetric part: any pad on any equivalent pad is fine
        want = [_place_pt(p["x"], p["y"], ox, oy, R) for p in j["pads"]]
        err = turn = miss = 0.0
        worst = None
        for p, w in zip(j["pads"], want):
            ax, ay = _place_pt(p["x"], p["y"], x0, y0, rc)       # where JLC puts this pad
            tx, ty = _place_pt(p["x"], p["y"], ox, oy, rc)       # the CPL rotation alone, at the right origin
            d = min(math.hypot(ax - q[0], ay - q[1]) for q in want) if sym else math.hypot(ax - w[0], ay - w[1])
            if d > err:
                err, worst = d, p["num"]
            turn = max(turn, min(math.hypot(tx - q[0], ty - q[1]) for q in want) if sym else
                       math.hypot(tx - w[0], ty - w[1]))
            miss = max(miss, min(math.hypot(k[1] - ax, k[2] - ay) for k in kp))
        turned = turn > tol
        pos_err = math.hypot(x0 - ox, y0 - oy)
        n_turned += turned
        n_pos += pos_err > tol
        row = {"part": ref, "lcsc": e["lcsc"], "cpl_rotation": rc % 360, "jlc_rotation_needed": R,
               "cpl_mid": [c["x"], c["y"]], "mid_needed": [_r(ox), _r(-oy)], "position_error_mm": _r(pos_err),
               "rotation_wrong": turned, "max_pad_error_mm": _r(err), "worst_jlc_pad": worst,
               "max_distance_to_our_pads_mm": _r(miss), "pin_mapping": a.get("pin_mapping"),
               "confidence": a.get("confidence"), "symmetric": sym}
        if err > tol:
            kind = ("position_and_rotation" if (turned and pos_err > tol) else "rotation" if turned else "position")
            (warns if (a.get("confidence") == "low" and kind == "rotation") else fails).append(dict(kind=kind, **row))
        else:
            ok += 1
            if a.get("confidence") == "low" and not sym:
                warns.append(dict(kind="pin1_unverifiable", **row))
    n = len(fails)
    status = "fail" if n else ("warn" if warns else "pass")
    kinds = {}
    for f in fails:
        kinds[f["kind"]] = kinds.get(f["kind"], 0) + 1
    summ = ("%d of %d CPL rows would put JLC's part off our pads or turned (%s); taken separately, %d rows have the "
            "wrong position and %d the wrong rotation (pin 1 off pad 1, or pads off pads for symmetric parts); "
            "%d land; "
            "%d need a person's look%s." % (
                n, len(cpl), ", ".join("%s %d" % kv for kv in kinds.items()) or "none", n_pos, n_turned, ok,
                len(warns), (" (" + ", ".join("%s %s" % (w["part"], w["kind"]) for w in warns[:6]) + ")")
                if warns else ""))
    details = [{"kind": "counts", "rows": len(cpl), "land": ok, "fail": n, "warn": len(warns), "by_kind": kinds,
                "position_wrong": n_pos, "rotation_wrong": n_turned}]
    return result("cpl_landing", status, n, summ,
                  "JLC's pads, placed from the CPL row as JLC does, within %.1f mm of where they land on ours with "
                  "pin 1 on pad 1 (estimate: half a 0402 pad length); parts whose polarity JLC's pin names cannot "
                  "confirm are warnings" % tol, details + fails + warns)


# ----------------------------------------------------------------------------- 5. BOM and LCSC numbers
NOT_PLACED = re.compile(r"^(TP|MH|H|FID|LOGO|G|REF\*\*)\d*")


def check_bom_lcsc(B, bom, bom_rows, cpl, cpl_dups):
    fails = []
    fitted = [r for r, f in B.fps.items() if not f["dnp"] and not f["excl_bom"] and not NOT_PLACED.match(r)
              and f["pads"]]
    for r in sorted(fitted, key=_natkey):
        ent = bom.get(r, [])
        if not ent:
            fails.append({"kind": "fitted_not_in_bom", "part": r, "footprint": B.fps[r]["fpid"]})
        elif len(ent) > 1:
            fails.append({"kind": "in_bom_more_than_once", "part": r, "rows": len(ent)})
        elif not re.fullmatch(r"C\d+", ent[0]["lcsc"] or ""):
            fails.append({"kind": "no_lcsc_number", "part": r, "lcsc": ent[0]["lcsc"]})
        elif ent[0]["lcsc"] != B.fps[r].get("lcsc", ""):
            # round 4, adversarial pass 2, finding A2: a BOM line edited by hand to another part of the same package (an AND
            # gate for U50's NOR, 100 k for R8) passed every other check; JLCPCB places whatever the BOM names
            fails.append({"kind": "bom_lcsc_differs_from_board", "part": r, "bom": ent[0]["lcsc"],
                          "board": B.fps[r].get("lcsc", "") or "(no LCSC field)"})
    for r in sorted(bom, key=_natkey):
        if r not in B.fps:
            fails.append({"kind": "bom_part_not_on_board", "part": r})
        elif B.fps[r]["dnp"]:
            fails.append({"kind": "dnp_part_in_bom", "part": r})
    if cpl is not None:
        for r in sorted(set(bom) - set(cpl), key=_natkey):
            fails.append({"kind": "in_bom_not_in_cpl", "part": r})
        for r in sorted(set(cpl) - set(bom), key=_natkey):
            fails.append({"kind": "in_cpl_not_in_bom", "part": r})
        for r in cpl_dups:
            fails.append({"kind": "cpl_duplicate_row", "part": r})
    n = len(fails)
    summ = ("%d BOM/CPL problems in %d fitted parts, %d BOM rows, %d CPL rows%s." % (
        n, len(fitted), len(bom_rows), len(cpl or {}),
        (": " + ", ".join("%s %s" % (f["kind"], f["part"]) for f in fails[:6])) if n else ""))
    return result("bom_lcsc", "fail" if n else "pass", n, summ,
                  "every fitted part (not DNP, not excluded from the BOM, not TP/MH/FID) exactly once in the BOM with "
                  "an LCSC number C<digits> equal to the footprint's LCSC field on the board; BOM designators = CPL "
                  "designators (JLC places from these two files)",
                  [{"kind": "counts", "fitted": len(fitted), "bom_designators": len(bom), "cpl_rows": len(cpl or {})}]
                  + fails)


# ----------------------------------------------------------------------------- 6. solder paste
def check_paste(B, fitted):
    from shapely.ops import unary_union
    fit = set(fitted)
    top_pads = [p for p in B.pads if p["onF"] and p["cu"] is not None]
    paste_items = [p for p in B.pads if p["paste_poly"] is not None]
    paste = unary_union([p["paste_poly"] for p in paste_items]) if paste_items else None
    cu = unary_union([p["cu"] for p in top_pads])
    fails, warns = [], []
    # (a) SMD pads of fitted parts with no paste at all (an open joint for certain)
    for p in top_pads:
        if p["type"] not in ("smd", "conn") or p["ref"] not in fit:
            continue
        cov = p["cu"].intersection(paste).area / p["cu"].area if (paste is not None and p["cu"].area) else 0.0
        if cov < 0.01:
            fails.append({"kind": "smd_pad_without_paste", "part": p["ref"], "pad": p["num"], "net": p["net"]})
    # (b) paste printed where there is no pad copper (solder balls, bridges)
    for p in paste_items:
        out = p["paste_poly"].difference(cu).area
        if out > 0.02:
            nopad = out > 0.9 * p["paste_poly"].area
            (fails if nopad else warns).append(
                {"kind": "paste_without_pad" if nopad else "paste_overprint", "part": p["ref"], "pad": p["num"],
                 "outside_mm2": _r(out), "aperture_mm2": _r(p["paste_poly"].area)})
    # (c) stencil area ratio (IPC-7525): aperture area / (perimeter x stencil thickness)
    T = TH["stencil_mm"]
    ars = []
    for p in paste_items:
        if p["ref"] not in fit:
            continue
        geoms = list(p["paste_poly"].geoms) if hasattr(p["paste_poly"], "geoms") else [p["paste_poly"]]
        for g in geoms:
            ar = g.area / (g.length * T) if g.length else 0
            ars.append(ar)
            if ar < TH["area_ratio_min"]:
                warns.append({"kind": "area_ratio_low", "part": p["ref"], "pad": p["num"], "area_ratio": _r(ar, 2),
                              "aperture_mm2": _r(g.area)})
    n = len(fails)
    status = "fail" if n else ("warn" if warns else "pass")
    kinds = {}
    for w in fails + warns:
        kinds[w["kind"]] = kinds.get(w["kind"], 0) + 1
    over = sorted({w["part"] for w in warns if w["kind"] == "paste_overprint"}, key=_natkey)
    summ = ("%d fitted SMD pads without paste or paste apertures without a pad; %d warnings (%s); smallest stencil "
            "area ratio %.2f at %.2f mm (%d apertures of placed parts)." % (
                n, len(warns), ", ".join("%s %d" % kv for kv in kinds.items() if kv[0] in ("paste_overprint",
                                                                                     "area_ratio_low"))
                + (" on %s" % ", ".join(over) if over else "") if warns else "none",
                min(ars) if ars else 0, T, len(ars)))
    return result("paste", status, n, summ,
                  "every SMD pad of a placed part gets paste and every paste aperture has a pad (fail); overprint "
                  "past the pad > 0.02 mm^2 and area ratio < %.2f (IPC-7525) at a %.2f mm stencil (warn; estimate: JLC "
                  "does not publish its PCBA stencil, its standard ones are 0.10-0.20 mm, %s)" % (
                      TH["area_ratio_min"], T, JLC["stencil"]),
                  [{"kind": "counts", "apertures": len(ars), "min_area_ratio": _r(min(ars), 2) if ars else None}]
                  + fails + warns)


# ----------------------------------------------------------------------------- 7. solder mask
def check_solder_mask(B):
    """Mask webs between openings of different nets, and other-net copper exposed in an opening (+ JLC expansion)."""
    from shapely import STRtree
    dam, exp = TH["mask_dam_mm"], TH["mask_expansion_mm"]
    fails, warns = [], []
    for side, onkey in (("F", "onF"), ("B", "onB")):
        opens = [p for p in B.pads if p[onkey] and p["mask"] and p["cu"] is not None] if side == "F" else \
            [p for p in B.pads if p["onB"] and p["cu"] is not None and p["type"] in ("pth", "npth")]
        if not opens:
            continue
        geo = [p["cu"].buffer(exp, join_style=2) for p in opens]
        tree = STRtree(geo)
        seen = set()
        for i, g in enumerate(geo):
            for j in tree.query(g, predicate="dwithin", distance=dam):
                if j <= i:
                    continue
                a, b = opens[i], opens[j]
                if a["ref"] == b["ref"] and a["num"] == b["num"]:
                    continue
                if a["net"] and a["net"] == b["net"]:
                    continue
                d = g.distance(geo[j])
                key = (a["ref"], b["ref"])
                if key in seen and d > 0:
                    continue
                seen.add(key)
                warns.append({"kind": "mask_web_below_min", "side": side, "a": "%s:%s" % (a["ref"], a["num"]),
                              "b": "%s:%s" % (b["ref"], b["num"]), "web_mm": _r(d)})
        copper = [t for t in B.tracks if t["layer"] == side and t["geom"] is not None] + \
                 [z for z in B.zones if z["layer"] == side]
        ctree = STRtree([c["geom"] for c in copper])
        for i, g in enumerate(geo):
            p = opens[i]
            for j in ctree.query(g):
                c = copper[j]
                if c["net"] == p["net"] or not c["net"]:
                    continue
                ar = g.intersection(c["geom"]).area
                if ar > 1e-4:
                    fails.append({"kind": "other_net_copper_in_opening", "side": side,
                                  "pad": "%s:%s" % (p["ref"], p["num"]),
                                  "pad_net": p["net"], "copper_net": c["net"], "area_mm2": _r(ar, 4)})
    n = len(fails)
    status = "fail" if n else ("warn" if warns else "pass")
    parts = sorted({w["a"].split(":")[0] for w in warns} | {w["b"].split(":")[0] for w in warns}, key=_natkey)
    summ = ("%d pad openings expose copper of another net; %d parts or part pairs have a mask web under %.2f mm "
            "between different-net pads (%s; JLC may remove such webs, so solder can bridge)." % (
                n, len(warns), dam, ", ".join(parts[:10]) or "none"))
    return result("solder_mask", status, n, summ,
                  "no other-net copper inside a pad opening (fail); mask web >= %.2f mm between openings of different "
                  "nets (published, green mask on 1 oz copper, %s; JLC turns thinner webs into one gang opening, %s: "
                  "warn). Openings as in our Gerbers (%.2f mm expansion; JLC accepts 1:1)" % (
                      dam, JLC["pcb"], JLC["mask_blog"], exp), fails + warns)


# ----------------------------------------------------------------------------- 8. THT pads near SMD pads
def check_tht_smd_spacing(B, fitted):
    from shapely import STRtree
    lim = TH["tht_smd_mm"]
    fit = set(fitted)
    tht = [p for p in B.pads if p["type"] == "pth" and p["ref"] in fit and p["cu"] is not None]
    smd = [p for p in B.pads if p["type"] in ("smd", "conn") and p["ref"] in fit and p["cu"] is not None]
    tree = STRtree([p["cu"] for p in smd])
    near, pad_pairs = {}, 0
    for a in tht:
        for j in tree.query(a["cu"], predicate="dwithin", distance=lim):
            b = smd[j]
            if b["ref"] == a["ref"]:
                continue
            d = a["cu"].distance(b["cu"])
            pad_pairs += 1
            key = (a["ref"], b["ref"])
            if key not in near or d < near[key]["distance_mm"]:
                near[key] = {"kind": "tht_near_smd", "tht": "%s:%s" % (a["ref"], a["num"]),
                             "smd": "%s:%s" % (b["ref"], b["num"]), "distance_mm": _r(d)}
    items = sorted(near.values(), key=lambda t: t["distance_mm"])
    n = len(items)
    summ = ("%d THT/SMD part pairs (%d pad pairs) closer than %.1f mm (closest %s mm, %s to %s)." % (
        n, pad_pairs, lim, items[0]["distance_mm"], items[0]["tht"], items[0]["smd"]) if n else
        "No SMD pad within %.1f mm of a THT pad of another placed part." % lim)
    items = [{"kind": "counts", "part_pairs": n, "pad_pairs": pad_pairs}] + items
    return result("tht_smd_spacing", "warn" if n else "pass", n, summ,
                  "THT pad to another placed part's SMD pad >= %.1f mm (published, JLC blog on wave soldering, %s; "
                  "selective soldering asks 3-5 mm, %s; hand soldering: no number published); a soldering risk, "
                  "not a hold, so warn" % (lim, JLC["wave_blog"], JLC["selective_blog"]), items)


# ----------------------------------------------------------------------------- 9. board edge, fiducials, silkscreen
def check_edge(B, fitted, bodies=None):
    lim = TH["edge_mm"]
    if B.outline is None:
        return result("board_edge", "fail", 1, "No closed board outline.", "closed Edge.Cuts outline", [])
    fails, warns = [], []
    edge = B.outline.boundary
    for r in fitted:
        f = B.fps[r]
        pads = [p["cu"] for p in f["pads"] if p["cu"] is not None]
        body = (bodies or {}).get(r) or f["courtyard"]
        out_pads = sum(g.difference(B.outline).area for g in pads)
        if out_pads > 1e-3:
            fails.append({"kind": "pad_off_board", "part": r, "outside_mm2": _r(out_pads)})
            continue
        dpad = min((edge.distance(g) for g in pads), default=99)
        out_body = body.difference(B.outline).area if body is not None else 0.0
        dbody = edge.distance(body) if body is not None else dpad
        if out_body > 0.01 or min(dbody, dpad) < lim:
            warns.append({"kind": "near_or_over_edge", "part": r, "pad_to_edge_mm": _r(dpad),
                          "body_outside_mm2": _r(out_body), "body_to_edge_mm": _r(dbody) if out_body <= 0.01 else 0,
                          "body": "JLC" if (bodies or {}).get(r) is not None else "courtyard"})
    warns.sort(key=lambda w: min(w["pad_to_edge_mm"], w["body_to_edge_mm"]))
    x0, y0, x1, y1 = B.outline.bounds
    w, h = sorted((x1 - x0, y1 - y0))
    lo, hi = sorted(TH["board_min_mm"]), sorted(TH["board_max_mm"])
    if w < lo[0] or h < lo[1] or w > hi[0] or h > hi[1]:
        fails.append({"kind": "board_size", "size_mm": [_r(x1 - x0, 2), _r(y1 - y0, 2)]})
    n = len(fails)
    over = [x["part"] for x in warns if x["body_outside_mm2"] > 0.01]
    size_bad = any(f["kind"] == "board_size" for f in fails)
    closest = ("%s %.2f mm" % (warns[0]["part"], min(warns[0]["pad_to_edge_mm"], warns[0]["body_to_edge_mm"]))
               if warns else "none")
    summ = ("%d parts have pads off the board%s; %d parts have a body or pad closer than %.1f mm to the edge (closest "
            "%s)%s. Board %.1f x %.1f mm." % (
                n, " or the board size is outside Standard PCBA's range" if size_bad else "", len(warns), lim,
                closest, ("; bodies past the edge: " + ", ".join(over)) if over else "", x1 - x0, y1 - y0))
    return result("board_edge", "fail" if n else ("warn" if warns else "pass"), n, summ,
                  "no pad of a placed part off the board and board size %s-%s mm (fail, published %s); component body "
                  ">= %.1f mm from the edge (published, %s), which JLC meets by adding 5 mm process rails on two sides "
                  "by default (%s), so warn only" % (
                      "x".join(map(str, TH["board_min_mm"])), "x".join(map(str, TH["board_max_mm"])), JLC["pcba"],
                      lim, JLC["terms"], JLC["aftersales"]), fails + warns)


def check_fiducials(B):
    fids = [r for r, f in B.fps.items() if "fiducial" in f["fpid"].lower() or re.match(r"FID\d", r)]
    th = ("fiducials are required for Standard PCBA; when the board has none JLC adds them on its process rails by "
          "default (published, %s and %s), so a missing set is a warning" % (JLC["rails"], JLC["terms"]))
    if fids:
        return result("fiducials", "pass", 0, "%d fiducials: %s." % (len(fids), ", ".join(sorted(fids))), th, [])
    return result("fiducials", "warn", 1, "No fiducial marks on the board: JLC adds them on the 5 mm process rails it "
                  "adds by default (the rails stay on the delivered boards).", th, [{"kind": "no_fiducials"}])


def check_silk_on_pads(B):
    from shapely import STRtree
    from shapely.ops import unary_union
    clr = TH["silk_clear_mm"]
    opens = [p["cu"].buffer(clr) for p in B.pads if p["onF"] and p["mask"] and p["cu"] is not None]
    holes = [p["hole"].buffer(clr) for p in B.pads if p["hole"] is not None]
    tree = STRtree(opens + holes)
    items = []
    for owner, what, g in B.silk():
        hit = [k for k in tree.query(g) if g.intersects((opens + holes)[k])]
        if not hit:
            continue
        ar = g.intersection(unary_union([(opens + holes)[k] for k in hit])).area
        if ar > 0.005:
            c = g.centroid
            items.append({"kind": "silk_on_pad_or_hole", "owner": owner or "board", "item": what,
                          "clipped_mm2": _r(ar), "at": [_r(c.x, 2), _r(c.y, 2)]})
    items.sort(key=lambda t: -t["clipped_mm2"])
    n = len(items)
    owners = sorted({i["owner"] for i in items}, key=_natkey)
    return result("silk_on_pads", "warn" if n else "pass", n,
                  "%d silkscreen items (on %d parts or the board) come within %.2f mm of a pad opening or hole; JLC "
                  "removes that silkscreen, so check that refdes and pin-1 marks stay readable." % (
                      n, len(owners), clr),
                  "no silkscreen within %.2f mm of exposed copper or holes (published, %s: JLC removes it; warn "
                  "only)" % (clr, JLC["silk_blog"]), items)


# ----------------------------------------------------------------------------- run all
ORDER = ("kicad_drc", "via_in_smd_pad", "bom_lcsc", "cpl_landing", "jlc_body_collision", "paste", "solder_mask",
         "tht_smd_spacing", "board_edge", "fiducials", "silk_on_pads")


def _default_jlc(board_path, kind):
    d = os.path.dirname(os.path.abspath(board_path))
    stem = os.path.splitext(os.path.basename(board_path))[0]
    p = os.path.join(d, "out", "jlc", "%s-%s.csv" % (stem, kind))
    return p if os.path.exists(p) else None


def run_all(board_path, bom_csv=None, cpl_csv=None, *, out_dir=None, offline=True, figure_refs=None, note=None):
    """Run every check on board_path; BOM/CPL default to out/jlc/<board>-bom.csv / -cpl.csv next to the board.

    offline=True uses only jlc_bodies.json; offline=False first fetches LCSC parts missing from it (directly from
    EasyEDA, 15 s apart, stopping at the first HTTP 403) into /tmp/dl/easyeda and adds them.  With out_dir, writes
    assembly_checks.json, SUMMARY.md and (when bodies collide, or figure_refs is given) jlc_body_collision.png."""
    t0 = time.time()
    board_path = os.path.abspath(board_path)
    bom_csv = bom_csv or _default_jlc(board_path, "bom")
    cpl_csv = cpl_csv or _default_jlc(board_path, "cpl")
    timings = {}
    res = []
    with tempfile.TemporaryDirectory(prefix="assembly_checks_") as tmp:
        t = time.time()
        try:
            drc = check_kicad_drc(board_path, tmp)
        except Exception as ex:  # noqa: BLE001
            drc = result("kicad_drc", "fail", 1, "kicad-cli DRC could not run: %r" % ex, "kicad-cli pcb drc must run",
                         [])
        timings["kicad_drc"] = time.time() - t
    t = time.time()
    B = Board(board_path)
    timings["load_board"] = time.time() - t
    bom, bom_rows = read_bom(bom_csv) if bom_csv else ({}, [])
    cpl, cpl_dups = read_cpl(cpl_csv) if cpl_csv else (None, [])
    fitted = fitted_refs(B, bom, cpl)
    t = time.time()
    via = check_via_in_smd_pad(B, set(fitted), drc, via_rule_min(board_path))
    timings["via_in_smd_pad"] = time.time() - t
    res += [drc, via]
    if bom_csv:
        res.append(check_bom_lcsc(B, bom, bom_rows, cpl, cpl_dups))
    else:
        res.append(result("bom_lcsc", "fail", 1, "No BOM given or found.", "a JLC BOM", []))
    if not offline and bom:
        lcscs = sorted({e[0]["lcsc"] for e in bom.values() if e and e[0]["lcsc"]})
        have = json.load(open(BODIES_JSON)).get("parts", {}) if os.path.exists(BODIES_JSON) else {}
        if any(lc not in have for lc in lcscs):
            build_bodies(lcscs, "/tmp/dl/easyeda", online=True)
    lib = load_bodies()
    bodies = None
    if cpl is not None:
        t = time.time()
        fits = Fits(B, bom, cpl, lib)
        timings["fits"] = time.time() - t
        t = time.time()
        res.append(check_cpl_landing(B, fits, cpl))
        coll = check_jlc_body_collision(B, fits)
        bodies = coll.get("_bodies")
        res.append(coll)
        timings["cpl_landing+jlc_body_collision"] = time.time() - t
    else:
        fits = None
        for c in ("cpl_landing", "jlc_body_collision"):
            res.append(result(c, "fail", 1, "No CPL given or found.", "a JLC CPL", []))
    for name, fn in (("paste", lambda: check_paste(B, fitted)), ("solder_mask", lambda: check_solder_mask(B)),
                     ("tht_smd_spacing", lambda: check_tht_smd_spacing(B, fitted)),
                     ("board_edge", lambda: check_edge(B, fitted, bodies)), ("fiducials", lambda: check_fiducials(B)),
                     ("silk_on_pads", lambda: check_silk_on_pads(B))):
        t = time.time()
        try:
            res.append(fn())
        except Exception as ex:  # noqa: BLE001
            res.append(result(name, "fail", 1, "check crashed: %r" % ex, "the check must run", []))
        timings[name] = time.time() - t
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        fig = None
        coll = next((r for r in res if r["check"] == "jlc_body_collision"), None)
        refs = list(figure_refs or [])
        if not refs and coll and coll["status"] == "fail":
            refs = sorted({p for d in coll["details"] if d.get("kind") == "collision" for p in d["parts"]}, key=_natkey)
        if refs and fits is not None:
            fig = os.path.join(out_dir, "jlc_body_collision.png")
            try:
                plot_bodies(B, fits, bodies or {}, coll, refs, fig)
            except Exception as ex:  # noqa: BLE001
                print("figure failed: %r" % ex, file=sys.stderr)
                fig = None
        write_outputs(res, out_dir, board_path, bom_csv, cpl_csv, timings, time.time() - t0, fig, lib, note)
    for r in res:
        for k in [k for k in r if k.startswith("_")]:
            r.pop(k)
    return res


def _rel(p):
    if not p:
        return None
    try:
        rp = os.path.relpath(p, os.path.join(HERE, "..", "..", "..", "..", ".."))
        return p if rp.startswith("..") else rp
    except ValueError:
        return p


def write_outputs(res, out_dir, board, bom, cpl, timings, total, fig, lib, note=None):
    clean = [{k: v for k, v in r.items() if not k.startswith("_")} for r in res]
    meta = {"generated_utc": _now(), "board": _rel(board), "bom": _rel(bom), "cpl": _rel(cpl),
            "jlc_bodies": "%s (%d LCSC parts)" % (_rel(BODIES_JSON), len(lib)),
            "runtime_s": round(total, 1), "timings_s": {k: round(v, 2) for k, v in timings.items()},
            "thresholds": TH, "note": note}
    with open(os.path.join(out_dir, "assembly_checks.json"), "w") as f:
        json.dump({"meta": meta, "results": clean}, f, indent=1, default=str)
        f.write("\n")
    L = ["# Assembly checks: %s" % os.path.basename(board), "",
         "Generated %s by `assembly_checks.py` in %.0f s. Board `%s`, BOM `%s`, CPL `%s`. JLC library data: %s." % (
             meta["generated_utc"], total, meta["board"], meta["bom"], meta["cpl"], meta["jlc_bodies"]), ""]
    if note:
        L += [note, ""]
    L += ["| Check | Status | Count | Result |", "|---|---|---|---|"]
    for r in clean:
        L.append("| `%s` | %s | %d | %s |" % (r["check"], r["status"].upper() if r["status"] != "pass" else "pass",
                                             r["count"], r["summary"].replace("|", "/")))
    L += ["", "Thresholds (rule and source):", ""]
    for r in clean:
        L.append("- `%s`: %s" % (r["check"], r["threshold"]))
    if fig:
        L += ["", "![JLC bodies over our courtyards](%s)" % os.path.basename(fig)]
    L += ["", "Details (first %d items per check) are in `assembly_checks.json`." % MAX_DETAILS, ""]
    L += NOTES
    with open(os.path.join(out_dir, "SUMMARY.md"), "w") as f:
        f.write("\n".join(L) + "\n")


NOTES = [
    "## Notes",
    "",
    "- **Status rule.** FAIL when JLCPCB would hold the order or the joint is certainly bad (no paste, paste with no "
    "pad, other-net copper in a pad opening, a body on another part, a CPL row that misses our pads or turns pin 1). "
    "WARN when it only raises the risk of a bad joint or JLC fixes it itself (rails, fiducials, gang mask openings, "
    "clipped silkscreen).",
    "- **kicad_drc / via_in_smd_pad split.** kicad_drc fails on every DRC error, unconnected item and parity issue "
    "except hits of the DRU rule \"no via in SMD pad\"; KiCad reports at most 199 violations of one type, so the other "
    "violations come from a second DRC run with that rule removed. via_in_smd_pad counts the hits itself (same "
    "semantics: via hole within the rule's minimum, 0.10 mm, of SMD pad copper, U1's four locked thermal vias excepted) and checks that "
    "every DRC hit is in its list and that DRC found at least min(199, its count).",
    "- **Via count reconciliation.** The 2026-12-23 review (`review/2026-12-23/netlist/via_in_pad.json`) found 294 "
    "vias in SMD pads from the Gerbers; that count includes U1's four locked thermal vias, so 294 - 4 = 290, which "
    "this script finds on the unchanged board. JLCDFM's \"203 results on the top copper layer\" did not match any "
    "simple "
    "definition tried (hole touching a pad 294, via center in a pad 291, hole inside a pad 280, whole annulus inside a "
    "pad 270, pads of placed parts 269-282, without A1's 32: 241-262); JLCDFM does not publish its rule.",
    "- **jlc_body_collision.** JLC's body comes from its EasyEDA library footprint for the BOM's LCSC number "
    "(`jlc_bodies.json`, derived from the records; the raw JSON is not committed), placed by "
    "`jlc_footprint_check.py`'s fit (rotation and offset that land JLC's pads on ours, pin 1 on pad 1). Fails: JLC "
    "body over another JLC body (> 0.01 mm^2, JLC's own DFM test), over another part's pads, or more than 0.10 mm into "
    "another part's courtyard. 0.10 mm is IPC-7351's least-density courtyard excess: a body that enters a neighbor's "
    "courtyard by less than that cannot reach the neighbor's body, while any deeper intrusion can (our KLC courtyards "
    "are body + 0.25 mm). A JLC body that reaches past its own courtyard into free board is a warning.",
    "- **tht_smd_spacing** finds 19 part pairs closer than 2.5 mm, the closest 1.425 mm (J4 to R41): the same 19 "
    "results and 1.43 mm closest that Sterling's JLCDFM run reported, so JLCDFM's THT check appears to use 2.5 mm.",
    "- **cpl_landing.** JLC's pads are placed from each CPL row exactly as JLC does (Mid X, Mid Y in the Gerbers' "
    "frame, y = -KiCad y; rotation counterclockwise from JLC's library orientation) and compared with the fit. "
    "Tolerance 0.5 mm (estimate: half a 0402 pad length). Parts whose polarity the fit cannot verify are warnings.",
    "- **Thresholds read from JLCPCB's pages on 2026-12-25** (published unless marked): mask web 0.10 mm (green, 1 oz) "
    "and 1:1 openings accepted (" + JLC["pcb"] + "); thin webs become one gang opening (" + JLC["mask_blog"] + "); "
    "body to edge >= 2.5 mm and fiducials required (" + JLC["terms"] + "); 5 mm rails and fiducials added by default ("
    + JLC["aftersales"] + ", " + JLC["rails"] + "); SMT-THT 2.5 mm for wave soldering (" + JLC["wave_blog"] + ", a "
    "blog, not a production rule; selective soldering 3-5 mm, " + JLC["selective_blog"] + "; no hand-soldering number "
    "found); silkscreen within 0.15 mm of pads removed (" + JLC["silk_blog"] + "); board 70x70 to 460x500 mm ("
    + JLC["pcba"] + "). Stencil thickness for PCBA is not published: 0.12 mm is an estimate (JLC's standard stencils "
    "are 0.10-0.20 mm, " + JLC["stencil"] + "); the smallest area ratio here stays above 0.66 even at 0.15 mm.",
    "",
    "### Candidates left out, and why",
    "",
    "- **Polarity / pin-1 marks on the silkscreen.** JLC recommends them but does not require them, and when "
    "silkscreen and CPL disagree the silkscreen wins (" + JLC["faq2"] + "). Judging whether a silkscreen mark sits "
    "at pin 1 needs per-footprint rules (dots, bars, chamfers) and would be guesswork; cpl_landing checks pin 1 "
    "from JLC's own pin "
    "names instead, and silk_on_pads flags marks JLC would clip.",
    "- **Tall parts next to fine-pitch parts.** JLC publishes no rule for it and gives no maximum height; component "
    "heights are not in the board (3D models only), and the board's only fine-pitch parts are 0.5 and 0.65 mm "
    "VSSOP-8s.",
    "- **Component-to-component spacing table** (" + JLC["spacing"] + ": chip-chip 0.15-0.35 mm, chip-SOIC 0.4 mm, "
    "QFN 1.0 mm). Our courtyards are body + 0.25 mm and KiCad's DRC forbids courtyard overlaps, so bodies are at "
    "least ~0.5 mm apart; there are no QFN, QFP or BGA parts; jlc_body_collision covers JLC's real bodies.",
    "- **Vias near pads (ink-plugged vias need 0.35 mm to pads, " + JLC["pcb"] + ").** Our vias are tented, not "
    "plugged; via_in_smd_pad covers the case that matters.",
]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("board")
    ap.add_argument("--bom")
    ap.add_argument("--cpl")
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--online", action="store_true", help="fetch LCSC parts missing from jlc_bodies.json")
    ap.add_argument("--figure-refs", default=None, help="comma list of parts to draw in jlc_body_collision.png")
    ap.add_argument("--update-bodies", action="store_true", help="rebuild jlc_bodies.json from --cache and exit")
    ap.add_argument("--cache", default="/tmp/dl/easyeda")
    ap.add_argument("--note", default=None, help="a paragraph to put at the top of SUMMARY.md")
    a = ap.parse_args(argv)
    if a.update_bodies:
        bom = a.bom or _default_jlc(a.board, "bom")
        by_ref, _ = read_bom(bom)
        lcscs = sorted({e[0]["lcsc"] for e in by_ref.values() if e and e[0]["lcsc"]})
        data, err = build_bodies(lcscs, a.cache, online=a.online)
        print("jlc_bodies.json: %d parts; missing: %s" % (len(data), json.dumps(err)))
        return 0
    res = run_all(a.board, a.bom, a.cpl, out_dir=a.out, offline=not a.online,
                  figure_refs=[s.strip() for s in a.figure_refs.split(",")] if a.figure_refs else None, note=a.note)
    for r in res:
        print("%-19s %-4s %5d  %s" % (r["check"], r["status"].upper(), r["count"], r["summary"]))
    return 1 if any(r["status"] == "fail" for r in res) else 0


# ----------------------------------------------------------------------------- figure
def plot_bodies(B, fits, bodies, coll, refs, path, title=None):
    """Top view, one panel per part in refs (with the parts it collides with): our pads and courtyards, JLC's bodies
    where JLC places them, collisions in red."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    from shapely.geometry import box as sbox
    TEXT, TEXT2, PAD, CY, BODY, CRIT = "#191919", "#666666", "#d4d4d4", "#8c8c8c", "#257de0", "#dc3c3d"
    pairs = [d["parts"] for d in (coll or {}).get("details", []) if d.get("kind") == "collision"]
    colliding = {p for pr in pairs for p in pr}

    def polys(g):
        return [p for p in (g.geoms if hasattr(g, "geoms") else [g]) if p.geom_type == "Polygon"]

    panels = []
    for r in refs:
        group = {r} | {p for pr in pairs if r in pr for p in pr}
        geoms = [g for q in group for g in (bodies.get(q), B.fps.get(q, {}).get("courtyard")) if g is not None]
        if not geoms:
            continue
        x0 = min(g.bounds[0] for g in geoms) - 2.0
        y0 = min(g.bounds[1] for g in geoms) - 2.0
        x1 = max(g.bounds[2] for g in geoms) + 2.0
        y1 = max(g.bounds[3] for g in geoms) + 2.0
        panels.append((r, group, (x0, y0, x1, y1)))
    if not panels:
        return
    widths = [b[2] - b[0] for _, _, b in panels]
    hmax = max(b[3] - b[1] for _, _, b in panels)
    W = min(11.0, 1.2 + 0.42 * sum(widths))
    scale = (W - 1.0 - 0.4 * len(panels)) / sum(widths)          # inches per mm
    fig, axs = plt.subplots(1, len(panels), figsize=(W, scale * hmax + 1.5), dpi=170,
                            gridspec_kw={"width_ratios": widths}, squeeze=False)
    for ax, (ref, group, (x0, y0, x1, y1)) in zip(axs[0], panels):
        view = sbox(x0, y0, x1, y1)
        for p in B.pads:
            if p["onF"] and p["cu"] is not None and p["cu"].intersects(view):
                for q in polys(p["cu"]):
                    ax.fill(*q.exterior.xy, color=PAD, lw=0, zorder=1)
        for r, f in B.fps.items():
            g = f["courtyard"]
            if g is not None and g.intersects(view):
                for q in polys(g):
                    ax.plot(*q.exterior.xy, color=CY, lw=0.8, ls=(0, (3, 2)), zorder=2)
        for r, g in bodies.items():
            if not g.intersects(view):
                continue
            hot = r in colliding
            for q in polys(g):
                if hot:
                    ax.fill(*q.exterior.xy, color=CRIT, alpha=0.10, lw=0, zorder=3)
                ax.plot(*q.exterior.xy, color=CRIT if hot else BODY, lw=1.4 if hot else 1.0, zorder=4)
        for a, b in pairs:
            for ga, gb in ((bodies.get(a), bodies.get(b) or B.fps[b]["courtyard"]),
                           (bodies.get(b), bodies.get(a) or B.fps[a]["courtyard"])):
                if ga is None or gb is None:
                    continue
                for q in polys(ga.intersection(gb)):
                    ax.fill(*q.exterior.xy, color=CRIT, alpha=0.55, lw=0, zorder=5)
        for r, f in B.fps.items():
            g = bodies.get(r) or f["courtyard"]
            if g is None or not view.contains(g.centroid):
                continue
            c = g.centroid
            ax.text(c.x, c.y, r, fontsize=7.5 if r in group else 5.5, ha="center", va="center", zorder=6,
                    color=TEXT if r in group else TEXT2, fontweight="bold" if r in colliding else "normal")
        ax.set_xlim(x0, x1)
        ax.set_ylim(y1, y0)
        ax.set_aspect("equal")
        ax.set_xlabel("KiCad x (mm)", color=TEXT2, fontsize=7.5)
        ax.tick_params(colors=TEXT2, labelsize=7)
        for sp in ax.spines.values():
            sp.set_visible(False)
        n = sum(1 for pr in pairs if ref in pr)
        ax.set_title("%s: %s" % (ref, ("collides with " + ", ".join(sorted({p for pr in pairs if ref in pr for p in pr}
                                                                           - {ref}, key=_natkey))) if n else
                                 "no collision"), color=TEXT, fontsize=8.5, loc="left")
    axs[0][0].set_ylabel("KiCad y (mm)", color=TEXT2, fontsize=7.5)
    fig.suptitle(title or ("%s: JLC library bodies placed where JLC puts the parts, over our courtyards"
                           % os.path.relpath(B.path, os.path.dirname(os.path.dirname(B.path)))),
                 color=TEXT, fontsize=9, x=0.01, ha="left")
    handles = [Patch(color=PAD, label="Our pads"),
               Line2D([], [], color=CY, lw=0.9, ls=(0, (3, 2)), label="Our courtyards"),
               Line2D([], [], color=BODY, lw=1.0, label="JLC body"),
               Line2D([], [], color=CRIT, lw=1.4, label="JLC body in a collision"),
               Patch(color=CRIT, alpha=0.55, label="Overlap")]
    fig.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.01, 0.0), ncol=5, frameon=False, fontsize=7,
               labelcolor=TEXT)
    fig.tight_layout(rect=(0, 0.06, 1, 0.94))
    fig.savefig(path)
    plt.close(fig)


if __name__ == "__main__":
    sys.exit(main())
