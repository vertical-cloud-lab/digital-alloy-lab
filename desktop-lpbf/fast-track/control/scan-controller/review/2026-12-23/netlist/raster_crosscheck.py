"""Independent cross-check of the vector parse: gerbv-rendered PNGs (20 um/px) labeled with scipy.

Usage: python -I raster_crosscheck.py <png_dir> <work_dir> <out_dir>
Compares island count and copper area per layer with the shapely union from parse_gerbers.py,
and checks that every vector island's representative point is copper in the raster and that no
raster component spans two vector islands.
"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

Image.MAX_IMAGE_PIXELS = None
LAYERS = ['F_Cu', 'In1_Cu', 'In2_Cu', 'B_Cu']


def main():
    png = Path(sys.argv[1]); work = Path(sys.argv[2]); out = Path(sys.argv[3])
    C = pickle.load(open(work / 'conn.pkl', 'rb'))
    res = {}
    for ln in LAYERS:
        im = np.array(Image.open(png / f'{ln}.png').convert('L'))
        cu = im > 127
        H, W = cu.shape
        polys = C['islands'][ln]
        minx = min(p.bounds[0] for p in polys); maxy = max(p.bounds[3] for p in polys)
        maxx = max(p.bounds[2] for p in polys); miny = min(p.bounds[1] for p in polys)
        # gerbv crops to the image bounding box; find the copper extent in pixels to register
        ys, xs = np.nonzero(cu)
        px = 0.02  # mm per pixel at 1270 dpi
        sx = (maxx - minx) / (xs.max() - xs.min() + 1)
        sy = (maxy - miny) / (ys.max() - ys.min() + 1)
        lab, n = ndimage.label(cu, structure=np.ones((3, 3)))
        area = cu.sum() * sx * sy
        vec_area = sum(p.area for p in polys)
        # map vector islands to raster labels
        hits = {}
        missing = 0
        for i, p in enumerate(polys):
            rp = p.representative_point()
            c = int(round((rp.x - minx) / sx + xs.min() - 0.5)); r = int(round((maxy - rp.y) / sy + ys.min() - 0.5))
            if 0 <= r < H and 0 <= c < W and lab[r, c]:
                hits.setdefault(int(lab[r, c]), []).append(i)
            else:
                missing += 1
        merged = {k: v for k, v in hits.items() if len(v) > 1}
        res[ln] = dict(raster_components=int(n), vector_islands=len(polys), raster_area_mm2=round(float(area), 1),
                       vector_area_mm2=round(vec_area, 1), pixel_mm=(round(sx, 5), round(sy, 5)),
                       vector_islands_not_found_in_raster=missing, raster_components_holding_2plus_vector_islands=len(merged),
                       raster_components_without_vector_island=int(n - len(hits)))
        print(ln, res[ln])
    json.dump(res, open(out / 'raster_crosscheck.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
