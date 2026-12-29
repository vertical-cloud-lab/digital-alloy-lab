#!/usr/bin/python3
"""Dump every footprint and pad of a KiCad board with pcbnew, and diff each footprint against the stock library.

Usage:
    /usr/bin/python3 -I board_pads.py <board.kicad_pcb> <stock footprint dir> <custom .pretty dir> <out.json> [pad_table.csv]

Output JSON: {ref: {fpid, x, y, rot, flipped, dnp, pads: [{num, x, y, lx, ly, w, h, rot, drill_x, drill_y, shape,
attr, net, layers}], stock: {found, path, pad_diffs: [...], extra_graphics...}}}

Board frame: mm, +x right, +y DOWN (KiCad's). lx, ly are the pad's position in the footprint's own frame (also y down),
as KiCad stores it. If a pad-table CSV from another reader is given, every pad is compared with it too.
"""
import csv
import json
import math
import os
import sys

import pcbnew

MM = 1e-6
SHAPES = {pcbnew.PAD_SHAPE_CIRCLE: "circle", pcbnew.PAD_SHAPE_RECT: "rect", pcbnew.PAD_SHAPE_OVAL: "oval",
          pcbnew.PAD_SHAPE_ROUNDRECT: "roundrect", pcbnew.PAD_SHAPE_TRAPEZOID: "trapezoid",
          pcbnew.PAD_SHAPE_CUSTOM: "custom"}
ATTRS = {pcbnew.PAD_ATTRIB_SMD: "smd", pcbnew.PAD_ATTRIB_PTH: "thru_hole", pcbnew.PAD_ATTRIB_NPTH: "np_thru_hole",
         pcbnew.PAD_ATTRIB_CONN: "connect"}


def pad_rec(board, pad):
    lay = pcbnew.F_Cu if pad.IsOnLayer(pcbnew.F_Cu) else (pcbnew.B_Cu if pad.IsOnLayer(pcbnew.B_Cu) else pcbnew.F_Cu)
    sz = pad.GetSize(lay)
    p = pad.GetPosition()
    lp = pad.GetFPRelativePosition()
    d = pad.GetDrillSize()
    names = []
    for l in pad.GetLayerSet().Seq():
        names.append(pcbnew.LayerName(l) if board is None else board.GetLayerName(l))
    rr = None
    if pad.GetShape(lay) == pcbnew.PAD_SHAPE_ROUNDRECT:
        rr = round(pad.GetRoundRectRadiusRatio(lay), 4)
    return dict(num=pad.GetNumber(), x=round(p.x * MM, 4), y=round(p.y * MM, 4), lx=round(lp.x * MM, 4),
                ly=round(lp.y * MM, 4), w=round(sz.x * MM, 4), h=round(sz.y * MM, 4),
                rot=round(pad.GetOrientationDegrees(), 3), drill_x=round(d.x * MM, 4), drill_y=round(d.y * MM, 4),
                shape=SHAPES.get(pad.GetShape(lay), str(pad.GetShape(lay))), rratio=rr,
                attr=ATTRS.get(pad.GetAttribute(), str(pad.GetAttribute())), net=pad.GetNetname(),
                layers=sorted(names), pinfunction=pad.GetPinFunction())


def key(p):
    # what identifies a pad inside a footprint: number, local position (rounded to 1 um), copper/paste role
    return (p["num"], round(p["lx"], 3), round(p["ly"], 3), tuple(p["layers"]))


def stock_diff(board_pads, stock_pads):
    diffs = []
    b = {}
    for p in board_pads:
        b.setdefault(key(p), []).append(p)
    s = {}
    for p in stock_pads:
        s.setdefault(key(p), []).append(p)
    for k in sorted(set(b) | set(s), key=str):
        if k not in s:
            diffs.append(dict(kind="pad only on board", pad=k[0], at=[k[1], k[2]], layers=list(k[3])))
        elif k not in b:
            diffs.append(dict(kind="pad only in stock", pad=k[0], at=[k[1], k[2]], layers=list(k[3])))
        else:
            pb, ps = b[k][0], s[k][0]
            for f in ("w", "h", "drill_x", "drill_y", "shape", "attr", "rratio"):
                if pb[f] != ps[f]:
                    diffs.append(dict(kind="pad differs", pad=k[0], at=[k[1], k[2]], field=f, board=pb[f], stock=ps[f]))
            # pad rotation relative to the footprint
            if len(b[k]) != len(s[k]):
                diffs.append(dict(kind="pad count differs", pad=k[0], at=[k[1], k[2]], board=len(b[k]), stock=len(s[k])))
    return diffs


def main():
    board_path, stock_dir, custom_dir, out_path = sys.argv[1:5]
    csv_path = sys.argv[5] if len(sys.argv) > 5 else None
    board = pcbnew.LoadBoard(board_path)
    out = {}
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        pos = fp.GetPosition()
        fpid = fp.GetFPIDAsString()
        rec = dict(fpid=fpid, value=fp.GetValue(), x=round(pos.x * MM, 4), y=round(pos.y * MM, 4),
                   rot=round(fp.GetOrientationDegrees(), 3), flipped=bool(fp.IsFlipped()), dnp=bool(fp.IsDNP()),
                   exclude_from_pos=bool(fp.IsExcludedFromPosFiles()), exclude_from_bom=bool(fp.IsExcludedFromBOM()),
                   pads=[pad_rec(board, p) for p in fp.Pads()])
        # courtyard and fab bounding boxes in the board frame (for overhang and clearance checks)
        for name, lay in (("courtyard", pcbnew.F_CrtYd), ("fab", pcbnew.F_Fab), ("silk", pcbnew.F_SilkS)):
            xs, ys = [], []
            for g in fp.GraphicalItems():
                if g.GetLayer() != lay or g.GetClass() != "PCB_SHAPE":
                    continue
                bb = g.GetBoundingBox()
                xs += [bb.GetLeft() * MM, bb.GetRight() * MM]
                ys += [bb.GetTop() * MM, bb.GetBottom() * MM]
            rec[name + "_bbox"] = [round(min(xs), 3), round(min(ys), 3), round(max(xs), 3), round(max(ys), 3)] if xs else None
        # 3D model reference(s)
        try:
            rec["models"] = [dict(file=m.m_Filename, offset=[m.m_Offset.x, m.m_Offset.y, m.m_Offset.z],
                                  rot=[m.m_Rotation.x, m.m_Rotation.y, m.m_Rotation.z]) for m in fp.Models()]
        except Exception:      # noqa: BLE001
            rec["models"] = []
        # stock footprint of the same name
        lib, _, name = fpid.partition(":")
        cand = [os.path.join(stock_dir, lib + ".pretty"), custom_dir]
        st = None
        for d in cand:
            if os.path.exists(os.path.join(d, name + ".kicad_mod")):
                try:
                    st = pcbnew.FootprintLoad(d, name)
                except Exception as e:      # noqa: BLE001
                    rec["stock"] = dict(found=False, error=str(e))
                if st is not None:
                    sp = [pad_rec(None, p) for p in st.Pads()]
                    rec["stock"] = dict(found=True, path=os.path.join(d, name + ".kicad_mod"), n_pads=len(sp),
                                        descr=st.GetLibDescription(), pad_diffs=stock_diff(rec["pads"], sp))
                    break
        if st is None and "stock" not in rec:
            rec["stock"] = dict(found=False)
        out[ref] = rec

    # cross-check with the other reader's pad table
    if csv_path:
        mism = []
        n = 0
        seen = {}
        for r in csv.DictReader(open(csv_path, newline="")):
            n += 1
            ref = r["ref"]
            if ref not in out:
                mism.append(f"{ref}: in CSV, not on board (pcbnew)")
                continue
            x, y = float(r["x"]), float(r["y"])
            best = None
            for i, p in enumerate(out[ref]["pads"]):
                if p["num"] != r["pad"]:
                    continue
                d = math.hypot(p["x"] - x, p["y"] - y)
                if best is None or d < best[0]:
                    best = (d, i, p)
            if best is None:
                mism.append(f"{ref} pad '{r['pad']}': no pad with that number in pcbnew's read")
                continue
            d, i, p = best
            seen.setdefault(ref, set()).add(i)
            if d > 0.002:
                mism.append(f"{ref} pad {r['pad']}: position differs by {d:.4f} mm")
            if (r["net"] or "") != (p["net"] or ""):
                mism.append(f"{ref} pad {r['pad']}: net '{r['net']}' (CSV) vs '{p['net']}' (pcbnew)")
            try:
                w, h = float(r["w"]), float(r["h"])
                if abs(w - p["w"]) > 0.002 or abs(h - p["h"]) > 0.002:
                    mism.append(f"{ref} pad {r['pad']}: size {w}x{h} (CSV) vs {p['w']}x{p['h']} (pcbnew)")
            except ValueError:
                pass
            dx = float(r["drill_x"]) if r["drill_x"] else 0.0
            if abs(dx - p["drill_x"]) > 0.002:
                mism.append(f"{ref} pad {r['pad']}: drill {dx} (CSV) vs {p['drill_x']} (pcbnew)")
        n_pcb = sum(len(v["pads"]) for v in out.values())
        for ref, v in out.items():
            if len(seen.get(ref, ())) != len(v["pads"]):
                mism.append(f"{ref}: {len(v['pads'])} pads in pcbnew, {len(seen.get(ref, ()))} matched from the CSV")
        out["_csv_crosscheck"] = dict(csv_rows=n, pcbnew_pads=n_pcb, mismatches=mism)
        print(f"pad table cross-check: {n} CSV rows, {n_pcb} pads from pcbnew, {len(mism)} mismatches")
        for m in mism[:40]:
            print("  ", m)
    json.dump(out, open(out_path, "w"), indent=1)
    nd = [(r, v["stock"].get("pad_diffs")) for r, v in out.items() if not r.startswith("_") and v["stock"].get("found")]
    nf = [r for r, v in out.items() if not r.startswith("_") and not v["stock"].get("found")]
    print(f"{len(out)} footprints; stock footprint found for {len(nd)}, not found for {nf}")
    changed = {}
    for r, d in nd:
        if d:
            changed.setdefault(out[r]["fpid"], []).append(r)
    for k, v in changed.items():
        print("  pads differ from stock:", k, v, out[v[0]]["stock"]["pad_diffs"][:6])


if __name__ == "__main__":
    main()
