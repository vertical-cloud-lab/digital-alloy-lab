#!/usr/bin/env python3
"""Round 5 board review, item 5: draw the board as the order Gerbers describe it (not from the KiCad file).

Top: solder mask green, copper under mask lighter, mask openings gold (ENIG), silkscreen white, holes black.
usage: draw_board.py <zipdir> <out_prefix> [px_per_mm]
Writes <out_prefix>_top.png and <out_prefix>_bottom.png (bottom is mirrored, as seen from below).
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gerber

def polys(g):
    if g is None or g.is_empty:
        return []
    return list(g.geoms) if hasattr(g, 'geoms') else [g]

def paint(draw, geom, color, tf):
    for p in polys(geom):
        if p.geom_type != 'Polygon':
            continue
        draw.polygon([tf(x, y) for x, y in p.exterior.coords], fill=color)
        for h in p.interiors:
            draw.polygon([tf(x, y) for x, y in h.coords], fill=None)

def layer_mask(geom, size, tf):
    """Rasterize with holes handled: returns a boolean array."""
    im = Image.new('1', size, 0)
    d = ImageDraw.Draw(im)
    # largest first: a pour's clearance holes must not erase the pads that sit inside them
    for p in sorted(polys(geom), key=lambda q: -q.area):
        if p.geom_type != 'Polygon':
            continue
        d.polygon([tf(x, y) for x, y in p.exterior.coords], fill=1)
        for h in p.interiors:
            d.polygon([tf(x, y) for x, y in h.coords], fill=0)
    return np.array(im, dtype=bool)

def main(zipdir, prefix, ppm=30):
    ppm = float(ppm)
    Z = lambda n: os.path.join(zipdir, 'scan-controller-' + n)
    x0, x1, y0, y1 = -2.0, 168.0, -102.0, 2.0
    W, H = int((x1 - x0) * ppm), int((y1 - y0) * ppm)
    hits, _ = gerber.read_excellon(Z('PTH.drl'))
    from shapely.geometry import Point, box
    from shapely.ops import unary_union
    holes = unary_union([Point(x, y).buffer(d / 2) for x, y, d, _, _ in hits])
    edge = gerber.Gerber(Z('Edge_Cuts.gm1'))
    # board area: polygonize the outline
    from shapely.ops import polygonize, linemerge
    from shapely.geometry import LineString
    segs = []
    for dk, kind, geom, code, pos in edge.objs:
        segs.append(geom)
    outline = unary_union(segs)
    board = box(0, -100, 166, 0)
    inner = [p for p in polys(box(-1, -101, 167, 1).difference(outline)) if p.centroid.within(box(1, -99, 165, -1))]
    if inner:
        board = max(inner, key=lambda p: p.area).buffer(0.05)
    for side, cu, mask, silk, mirror in (('top', 'F_Cu.gtl', 'F_Mask.gts', 'F_Silkscreen.gto', False), ('bottom', 'B_Cu.gbl', 'B_Mask.gbs', 'B_Silkscreen.gbo', True)):
        if mirror:
            tf = lambda x, y: ((x1 - x) * ppm, (y1 - y) * ppm)
        else:
            tf = lambda x, y: ((x - x0) * ppm, (y1 - y) * ppm)
        size = (W, H)
        mb = layer_mask(board, size, tf)
        mc = layer_mask(gerber.Gerber(Z(cu)).copper(), size, tf)
        mm = layer_mask(gerber.Gerber(Z(mask)).copper(), size, tf)
        ms = layer_mask(gerber.Gerber(Z(silk)).copper(), size, tf)
        mh = layer_mask(holes, size, tf)
        img = np.zeros((H, W, 3), dtype=np.uint8)
        img[:] = (255, 255, 255)
        img[mb] = (18, 82, 45)                       # mask over bare laminate
        img[mb & mc] = (30, 118, 64)                 # mask over copper
        img[mb & mm & ~mc] = (120, 105, 70)          # opening over laminate
        img[mb & mm & mc] = (214, 178, 80)           # exposed copper, ENIG
        img[mb & ms & ~mm] = (245, 245, 245)         # silkscreen (not printed on openings)
        img[mh] = (0, 0, 0)
        Image.fromarray(img).save(f'{prefix}_{side}.png')
        print(side, size)

if __name__ == '__main__':
    main(*sys.argv[1:4])
