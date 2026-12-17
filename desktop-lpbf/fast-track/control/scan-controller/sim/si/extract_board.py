"""Read the routed scan controller board with KiCad's pcbnew API (issue 551) and write what the SI and thermal models
need: every track, arc and via per net and layer, every pad's copper polygon, every filled zone, and the copper
fraction of each layer on a 0.5 mm grid.

    python3 extract_board.py [board.kicad_pcb]

Writes $SCX_SI_SCRATCH/board_geom.json (default /tmp/scx_si; large, not committed) and out/copper_raster.npz
(per-layer copper fraction, uint8 = fraction x 255, 0.5 mm cells; read by ../thermal/board_thermal.py) and
out/board_summary.json (counts, copper fractions per domain and layer). Runs in the system python (pcbnew).
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import time

import numpy as np
import pcbnew
from PIL import Image, ImageChops, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
SC = HERE.parents[1]
sys.path.insert(0, str(SC / "kicad"))
import design as D  # noqa: E402

BOARD = SC / "kicad" / "scan-controller.kicad_pcb"
SCRATCH = pathlib.Path(os.environ.get("SCX_SI_SCRATCH", "/tmp/scx_si"))
OUT = HERE / "out"
LAYERS = {"F.Cu": pcbnew.F_Cu, "In1.Cu": pcbnew.In1_Cu, "In2.Cu": pcbnew.In2_Cu, "B.Cu": pcbnew.B_Cu}
CELL = 0.5                 # mm, the thermal grid
SUB = 8                    # samples per cell side for the raster (0.0625 mm)
MAXERR = pcbnew.FromMM(0.005)


def mm(v):
    return pcbnew.ToMM(v)


def chain(ch):
    return [[round(mm(ch.CPoint(i).x), 4), round(mm(ch.CPoint(i).y), 4)] for i in range(ch.PointCount())]


def polys(ps):
    out = []
    for i in range(ps.OutlineCount()):
        out.append(dict(outline=chain(ps.Outline(i)), holes=[chain(ps.Hole(i, j)) for j in range(ps.HoleCount(i))]))
    return out


def item_poly(item, layer):
    ps = pcbnew.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(ps, layer, 0, MAXERR, pcbnew.ERROR_INSIDE)
    return polys(ps)


def extract(path):
    b = pcbnew.LoadBoard(str(path))
    g = dict(board=str(path.name), w=D.BOARD_W, h=D.BOARD_H, tracks=[], arcs=[], vias=[], pads=[], zones=[])
    for t in b.GetTracks():
        cls = t.GetClass()
        if cls == "PCB_VIA":
            try:
                w = mm(t.GetWidth(pcbnew.F_Cu))
            except TypeError:
                w = mm(t.GetWidth())
            g["vias"].append(dict(net=t.GetNetname(), x=mm(t.GetPosition().x), y=mm(t.GetPosition().y), d=w,
                                  drill=mm(t.GetDrillValue()), top=pcbnew.LayerName(t.TopLayer()),
                                  bottom=pcbnew.LayerName(t.BottomLayer())))
            continue
        lay = pcbnew.LayerName(t.GetLayer())
        rec = dict(net=t.GetNetname(), layer=lay, x1=mm(t.GetStart().x), y1=mm(t.GetStart().y), x2=mm(t.GetEnd().x),
                   y2=mm(t.GetEnd().y), w=mm(t.GetWidth()))
        if cls == "PCB_ARC":
            rec.update(xm=mm(t.GetMid().x), ym=mm(t.GetMid().y), poly=item_poly(t, t.GetLayer()))
            g["arcs"].append(rec)
        else:
            g["tracks"].append(rec)
    for fp in b.GetFootprints():
        for p in fp.Pads():
            lays = [n for n, l in LAYERS.items() if p.IsOnLayer(l)]
            rec = dict(ref=fp.GetReference(), num=p.GetNumber(), net=p.GetNetname(), x=mm(p.GetPosition().x),
                       y=mm(p.GetPosition().y), layers=lays, attr=int(p.GetAttribute()),
                       drill=mm(p.GetDrillSizeX()) if p.GetDrillSizeX() else 0.0, poly={})
            for n in lays:
                rec["poly"][n] = item_poly(p, LAYERS[n])
            g["pads"].append(rec)
    for z in b.Zones():
        if z.GetIsRuleArea():
            continue
        for l in z.GetLayerSet().CuStack():
            if z.HasFilledPolysForLayer(l):
                g["zones"].append(dict(name=z.GetZoneName(), net=z.GetNetname(), layer=pcbnew.LayerName(l),
                                       polys=polys(z.GetFilledPolysList(l))))
    return g


def track_polys(t):
    """A straight track as a polygon (a rectangle with round ends, 16-gon caps)."""
    x1, y1, x2, y2, w = t["x1"], t["y1"], t["x2"], t["y2"], t["w"]
    dx, dy = x2 - x1, y2 - y1
    L = (dx * dx + dy * dy) ** 0.5
    a0 = np.arctan2(dy, dx) if L > 0 else 0.0
    th1 = a0 + np.linspace(np.pi / 2, 3 * np.pi / 2, 9)
    th2 = a0 + np.linspace(-np.pi / 2, np.pi / 2, 9)
    pts = [(x1 + w / 2 * np.cos(a), y1 + w / 2 * np.sin(a)) for a in th1] + \
          [(x2 + w / 2 * np.cos(a), y2 + w / 2 * np.sin(a)) for a in th2]
    return [dict(outline=[list(p) for p in pts], holes=[])]


def raster(g):
    nx, ny = int(round(D.BOARD_W / CELL)), int(round(D.BOARD_H / CELL))
    W, H = nx * SUB, ny * SUB
    s = SUB / CELL                                       # px per mm

    def px(pts):
        return [(x * s, y * s) for x, y in pts]
    res = {}
    for name in LAYERS:
        img = Image.new("1", (W, H), 0)
        for z in g["zones"]:
            if z["layer"] != name:
                continue
            for p in z["polys"]:
                tmp = Image.new("1", (W, H), 0)
                d = ImageDraw.Draw(tmp)
                if len(p["outline"]) >= 3:
                    d.polygon(px(p["outline"]), fill=1)
                for h in p["holes"]:
                    if len(h) >= 3:
                        d.polygon(px(h), fill=0)
                img = ImageChops.logical_or(img, tmp)
        d = ImageDraw.Draw(img)
        items = [track_polys(t) for t in g["tracks"] if t["layer"] == name]
        items += [a["poly"] for a in g["arcs"] if a["layer"] == name]
        items += [p["poly"][name] for p in g["pads"] if name in p["poly"]]
        for it in items:
            for p in it:
                if len(p["outline"]) >= 3:
                    d.polygon(px(p["outline"]), fill=1)
        for v in g["vias"]:
            r = v["d"] / 2 * s
            d.ellipse([v["x"] * s - r, v["y"] * s - r, v["x"] * s + r, v["y"] * s + r], fill=1)
        a = np.asarray(img, dtype=np.float32)
        res[name] = a.reshape(ny, SUB, nx, SUB).mean(axis=(1, 3))
    return res


def summary(g, cu):
    nx, ny = cu["F.Cu"].shape[1], cu["F.Cu"].shape[0]
    X, Y = np.meshgrid((np.arange(nx) + 0.5) * CELL, (np.arange(ny) + 0.5) * CELL)
    dom = {}
    for k, (_, rects) in D.DOMAINS.items():
        m = np.zeros_like(X, bool)
        for (x0, y0, x1, y1) in rects:
            m |= (X >= x0) & (X <= x1) & (Y >= y0) & (Y <= y1)
        dom[k] = {n: round(float(cu[n][m].mean()), 3) for n in LAYERS}
    return dict(board=g["board"], n_tracks=len(g["tracks"]), n_arcs=len(g["arcs"]), n_vias=len(g["vias"]),
                n_pads=len(g["pads"]), n_zone_layers=len(g["zones"]),
                track_length_mm=round(sum(((t["x2"] - t["x1"]) ** 2 + (t["y2"] - t["y1"]) ** 2) ** 0.5
                                          for t in g["tracks"]), 1),
                copper_fraction_by_domain=dom,
                copper_fraction_board={n: round(float(cu[n].mean()), 3) for n in LAYERS},
                label="measured from the routed board (pcbnew), rasterized at %.4f mm" % (CELL / SUB))


def main():
    path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else BOARD
    t0 = time.time()
    g = extract(path)
    SCRATCH.mkdir(parents=True, exist_ok=True)
    (SCRATCH / "board_geom.json").write_text(json.dumps(g))
    print(f"extracted {len(g['tracks'])} tracks, {len(g['arcs'])} arcs, {len(g['vias'])} vias, {len(g['pads'])} pads,"
          f" {len(g['zones'])} zone layers in {time.time() - t0:.1f} s")
    cu = raster(g)
    OUT.mkdir(exist_ok=True)
    np.savez_compressed(OUT / "copper_raster.npz", grid=CELL,
                        **{n: np.round(a * 255).astype(np.uint8) for n, a in cu.items()})
    sm = summary(g, cu)
    (OUT / "board_summary.json").write_text(json.dumps(sm, indent=1))
    print(json.dumps(sm, indent=1))
    print(f"done in {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
