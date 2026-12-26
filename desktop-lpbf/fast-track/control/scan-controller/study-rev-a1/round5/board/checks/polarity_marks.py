#!/usr/bin/env python3
"""Round 5 board review, items 4 and 5: can a person (or the assembler's inspector) see which way each
polarized part goes?  Draws the top side from the order Gerbers (silkscreen clipped at the mask openings,
as it is printed) and cuts one tile per part that has a right and a wrong way round.  Pad 1 (from the board
file) is ringed in red so the eye can compare the printed mark with it.  The pictures are for looking at;
the script judges nothing.

usage: polarity_marks.py <zipdir> <board.json> <out_dir> [px_per_mm] [tp]
Writes <out_dir>/polarity_<n>.png (20 tiles each) and <out_dir>/polarity_index.json.
With "tp" as the fifth argument it cuts a wider tile around every test point instead (the pad ringed), to see
whether the printed signal name and the TPnn reference read as belonging to that pad: testpoints_<n>.png.
"""
import json, os, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gerber
from draw_board import layer_mask, polys
from shapely.geometry import Point, box
from shapely.ops import unary_union

POLAR = re.compile(r'^(D|U|A|PS|C1$|J|JP|SW|Q|F1$)')
TILE = 400

def main(zipdir, board_json, out_dir, ppm=60, mode='polar'):
    ppm = float(ppm)
    os.makedirs(out_dir, exist_ok=True)
    Z = lambda n: os.path.join(zipdir, 'scan-controller-' + n)
    x0, x1, y0, y1 = -2.0, 168.0, -102.0, 2.0
    W, H = int((x1 - x0) * ppm), int((y1 - y0) * ppm)
    tf = lambda x, y: ((x - x0) * ppm, (y1 - y) * ppm)
    size = (W, H)
    hits, _ = gerber.read_excellon(Z('PTH.drl'))
    holes = unary_union([Point(x, y).buffer(d / 2) for x, y, d, _, _ in hits])
    mb = layer_mask(box(0, -100, 166, 0), size, tf)
    mc = layer_mask(gerber.Gerber(Z('F_Cu.gtl')).copper(), size, tf)
    mm = layer_mask(gerber.Gerber(Z('F_Mask.gts')).copper(), size, tf)
    ms = layer_mask(gerber.Gerber(Z('F_Silkscreen.gto')).copper(), size, tf)
    mh = layer_mask(holes, size, tf)
    img = np.zeros((H, W, 3), dtype=np.uint8)
    img[:] = (255, 255, 255)
    img[mb] = (18, 82, 45)
    img[mb & mc] = (30, 118, 64)
    img[mb & mm & ~mc] = (120, 105, 70)
    img[mb & mm & mc] = (214, 178, 80)
    img[mb & ms & ~mm] = (245, 245, 245)
    img[mh] = (0, 0, 0)
    full = Image.fromarray(img)
    b = json.load(open(board_json))
    pick = (lambda r: r.startswith('TP')) if mode == 'tp' else (lambda r: bool(POLAR.match(r)))
    refs = sorted((r for r, p in b['parts'].items() if pick(r) and not p['attrs']['dnp'] and p['layer'] == 'F.Cu'),
                  key=lambda r: (re.match(r'[A-Z]+', r).group(), int(re.search(r'\d+', r).group())))
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 17)
    except OSError:
        font = ImageFont.load_default()
    tiles, index = [], []
    for r in refs:
        p = b['parts'][r]
        cx0, cy0, cx1, cy1 = p['courtyard']
        m = 3.6 if mode == 'tp' else 1.6
        bx0, bx1, by0, by1 = cx0 - m, cx1 + m, cy0 - m, cy1 + m       # KiCad coordinates, y down
        px = [int(v) for v in (*tf(bx0, -by0), *tf(bx1, -by1))]
        crop = full.crop((px[0], px[1], px[2], px[3]))
        s = min((TILE - 4) / crop.width, (TILE - 34) / crop.height)
        crop = crop.resize((max(1, int(crop.width * s)), max(1, int(crop.height * s))), Image.LANCZOS)
        tile = Image.new('RGB', (TILE, TILE), (255, 255, 255))
        ox, oy = (TILE - crop.width) // 2, 30 + (TILE - 30 - crop.height) // 2
        tile.paste(crop, (ox, oy))
        d = ImageDraw.Draw(tile)
        pad1 = next((q for q in p['pads'] if q['num'] == '1'), None)
        cap = f"{r} {p['value'][:16]}"
        if pad1:
            ux, uy = tf(pad1['x'], -pad1['y'])
            tx, ty = ox + (ux - px[0]) * s, oy + (uy - px[1]) * s
            rr = max(7, 0.5 * max(pad1['sx'], pad1['sy']) * ppm * s * 0.75)
            d.ellipse((tx - rr, ty - rr, tx + rr, ty + rr), outline=(255, 0, 0), width=3)
            cap += f" | 1={pad1['net'] or '-'}"
        d.text((4, 5), cap[:44], fill=(0, 0, 0), font=font)
        tiles.append(tile)
        index.append(dict(ref=r, value=p['value'], fpid=p['fpid'], pad1_net=pad1['net'] if pad1 else None, rot=p['rot']))
    n = 0
    for i in range(0, len(tiles), 20):
        sheet = Image.new('RGB', (5 * TILE, 4 * TILE), (200, 200, 200))
        for k, t in enumerate(tiles[i:i + 20]):
            sheet.paste(t, ((k % 5) * TILE, (k // 5) * TILE))
        sheet.save(os.path.join(out_dir, f"{'testpoints' if mode == 'tp' else 'polarity'}_{n}.png"))
        n += 1
    json.dump(index, open(os.path.join(out_dir, ('testpoints' if mode == 'tp' else 'polarity') + '_index.json'), 'w'), indent=1)
    print(len(tiles), 'tiles on', n, 'sheets')

if __name__ == '__main__':
    main(*sys.argv[1:6])
