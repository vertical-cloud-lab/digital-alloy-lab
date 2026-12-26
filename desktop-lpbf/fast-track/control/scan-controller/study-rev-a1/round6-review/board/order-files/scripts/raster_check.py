#!/usr/bin/env python3
"""Second way to get the copper nets, independent of gerberlib.py's geometry: gerbv renders each copper Gerber and
the plated drill file at 20 um per pixel, scipy labels the connected pixels (4-connected), and a drill-hit blob
joins the copper it covers on every layer. The pad names are the same as in netlist_check.py (they are an input to
both); the connectivity is gerbv's rendering of the order files.

    python3 raster_check.py --gerbers DIR --netlist schematic.net --cpl cpl.csv --bom bom.csv --lib ... --lib ... \
        [--board-file X.kicad_pcb] [--scratch DIR] [--out raster.json]
"""
from __future__ import annotations

import os
import site
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if not site.ENABLE_USER_SITE:
    site.addsitedir(site.getusersitepackages())

import json
import subprocess
import tempfile

import numpy as np
from PIL import Image
from scipy import ndimage

import gerberlib as G
import netlist_check as N
import orderlib as O

Image.MAX_IMAGE_PIXELS = None
DPI = 1270
PX = 25.4 / DPI
ORIGIN_IN = (-0.04, -3.98)       # lower-left corner of the render window, inches
WINDOW_IN = (6.62, 4.02)


def render(path, out):
    env = dict(os.environ, LC_ALL="C")
    subprocess.run(["gerbv", "-x", "png", "-D", str(DPI), "-B", "0", "-O", f"{ORIGIN_IN[0]}x{ORIGIN_IN[1]}",
                    "-W", f"{WINDOW_IN[0]}x{WINDOW_IN[1]}", "-b", "#000000", "-f", "#FFFFFFFF", "-o", out, path],
                   check=True, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return np.asarray(Image.open(out).convert("L")) > 127


class Raster:
    def __init__(self, gdir, scratch, erode=0, dilate=0):
        files = {}
        for f in sorted(os.listdir(gdir)):
            p = os.path.join(gdir, f)
            if f.lower().endswith(".drl"):
                head = open(p, encoding="latin-1").read(600)
                files["NPTH" if "NonPlated" in head else "PTH"] = p
            elif not f.lower().endswith(".gbrjob"):
                head = open(p, encoding="latin-1").read(600)
                for L in O.CU_ORDER:
                    if f"TF.FileFunction,Copper,{L}," in head:
                        files[L] = p
        self.img = {}
        procs = []
        for k in O.CU_ORDER + ["PTH"]:
            self.img[k] = render(files[k], os.path.join(scratch, k + ".png"))
        # optional: shrink the copper (connections narrower than about 2 x erode pixels break) or grow it
        # (gaps narrower than about 2 x dilate pixels close); the drill image is left as it is
        for k in O.CU_ORDER:
            if erode:
                self.img[k] = ndimage.binary_erosion(self.img[k], iterations=erode)
            if dilate:
                self.img[k] = ndimage.binary_dilation(self.img[k], iterations=dilate)
        h, w = self.img["L1"].shape
        self.h, self.w = h, w
        self.x0 = ORIGIN_IN[0] * 25.4
        self.y_top = ORIGIN_IN[1] * 25.4 + h * PX
        # calibrate the pixel frame on the drill hits (read with gerberlib's Excellon reader)
        hits = G.read_excellon(files["PTH"]).hits
        self.hole_lab, nh = ndimage.label(self.img["PTH"])
        cen = ndimage.center_of_mass(self.img["PTH"], self.hole_lab, range(1, nh + 1))
        cen = np.array([(self.x0 + (c + 0.5) * PX, self.y_top - (r + 0.5) * PX) for r, c in cen])
        hx = np.array([(h_.x, h_.y) for h_ in hits])
        d = cen[:, None, :] - hx[None, :, :]
        j = np.argmin((d ** 2).sum(axis=2), axis=1)
        off = cen - hx[j]
        self.cal = dict(drill_blobs=int(nh), drill_hits=len(hits), dx_um=float(off[:, 0].mean() * 1000),
                        dy_um=float(off[:, 1].mean() * 1000), worst_um=float(np.abs(off).max() * 1000))
        self.x0 -= off[:, 0].mean()
        self.y_top -= off[:, 1].mean()
        self.lab = {}
        base = 0
        self.base = {}
        for L in O.CU_ORDER:
            lab, n = ndimage.label(self.img[L])
            self.lab[L] = lab
            self.base[L] = base
            base += n + 1
        self.hbase = base
        uf = G.UnionFind(base + nh + 1)
        for L in O.CU_ORDER:
            m = (self.hole_lab > 0) & (self.lab[L] > 0)
            pairs = np.unique(np.stack([self.hole_lab[m], self.lab[L][m]], axis=1), axis=0)
            for hl, cl in pairs.tolist():
                uf.union(self.hbase + hl, self.base[L] + cl)
        self.uf = uf
        roots = set()
        for L in O.CU_ORDER:
            for k in range(1, int(self.lab[L].max()) + 1):
                roots.add(uf.find(self.base[L] + k))
        self.n_groups = len(roots)
        self.blobs = {L: int(self.lab[L].max()) for L in O.CU_ORDER}

    def pix(self, x, y):
        return int((self.y_top - y) / PX), int((x - self.x0) / PX)

    def net_at(self, x, y, L="L1"):
        r, c = self.pix(x, y)
        v = int(self.lab[L][r, c])
        if v == 0:                         # try the neighbors (a pad narrower than two pixels would land here)
            win = self.lab[L][r - 1:r + 2, c - 1:c + 2]
            nz = win[win > 0]
            if nz.size == 0:
                return None
            v = int(nz[0])
        return self.uf.find(self.base[L] + v)


def run(args, scratch, forced=None, extra_swap=None, cpl_rows=None, ctx=None, erode=0, dilate=0):
    """ctx: the context of a netlist_check.run() on the same files (for the pad names); made here if not given."""
    if ctx is None:
        _, ctx = N.run(args, forced=forced, cpl_rows=cpl_rows)
    rs = Raster(args.gerbers, scratch, erode, dilate)
    fl = ctx["fl"]
    b = ctx["b"]
    cache = {}

    def cnet(fi):
        if fi not in cache:
            o = b.layers["L1"].objs[fl[fi]["i"]]
            p = o.geom.representative_point()
            v = rs.net_at(p.x, p.y)
            cache[fi] = ("nocopper", fi) if v is None else v
        return cache[fi]

    res, pin_flash, pin_cnet, cnet_sch = N.compare(b, ctx["comps"], ctx["nets"], fl, ctx["chosen"], None,
                                                   extra_swap, cnet)
    # do both methods put the pads into the same groups?
    pairs = set()
    for fi in range(len(fl)):
        pairs.add((O.net_of(b, "L1", fl[fi]["i"]), cnet(fi)))
    a = {}
    c = {}
    for p, r in pairs:
        a.setdefault(p, set()).add(r)
        c.setdefault(r, set()).add(p)
    agree = all(len(v) == 1 for v in a.values()) and all(len(v) == 1 for v in c.values())
    out = dict(pixel_um=PX * 1000, erode_px=erode, dilate_px=dilate, image=[rs.w, rs.h], calibration=rs.cal, blobs_per_layer=rs.blobs,
               copper_groups=rs.n_groups, opens=res["opens"], shorts=res["shorts"],
               missing_pins=res["missing_pins"], split_pins=res["split_pins"],
               pads_without_copper_pixel=sum(1 for v in cache.values() if isinstance(v, tuple)),
               same_pad_groups_as_polygon_method=agree,
               groups_polygon_method=len(a), groups_raster_method=len(c))
    return out


def main():
    ap = N.parser()
    ap.add_argument("--scratch", default=None)
    ap.add_argument("--erode", type=int, default=0, help="shrink the copper by this many pixels first (neck test)")
    ap.add_argument("--dilate", type=int, default=0, help="grow the copper by this many pixels first (gap test)")
    args = ap.parse_args()
    scratch = args.scratch or tempfile.mkdtemp(prefix="r6raster")
    os.makedirs(scratch, exist_ok=True)
    out = run(args, scratch, erode=args.erode, dilate=args.dilate)
    print(json.dumps({k: v for k, v in out.items() if k not in ("opens", "shorts", "missing_pins")}, indent=1))
    for k in ("opens", "shorts", "missing_pins", "split_pins"):
        for e in out[k][:30]:
            print(k, json.dumps(e))
    if args.out:
        with open(args.out, "w") as fh:
            json.dump(out, fh, indent=1)
    return 0 if not (out["opens"] or out["shorts"] or out["missing_pins"]) else 1


if __name__ == "__main__":
    sys.exit(main())
