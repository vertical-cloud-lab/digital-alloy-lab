#!/usr/bin/env python3
"""Round 5 board review, item 5: do the printed names stand at the right copper?

For every test point: the board-level silkscreen text whose box is nearest to the pad, how far it is, and whether
it is that pad's net name (a leading + dropped).  For J1, J3, J4 and J9: each printed pin numeral or pin name
with the connector pad nearest to the text's box, and that pad's net.  For every part reference printed on the
top silkscreen: how far its box is from its own part's courtyard, and whether another part's courtyard is nearer.
Reads the board file with pcbnew.

usage: label_checks.py <board.kicad_pcb> <out.json>
"""
import json, math, sys
import pcbnew
from shapely.geometry import Point, box

def main(board_path, out_path):
    b = pcbnew.LoadBoard(board_path)
    mm = lambda v: v / 1e6
    texts = []
    for d in b.GetDrawings():
        if d.GetClass() == 'PCB_TEXT' and b.GetLayerName(d.GetLayer()) == 'F.Silkscreen':
            bb = d.GetBoundingBox()
            texts.append(dict(text=d.GetText().replace('\n', ' '), box=[mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())],
                              h=mm(d.GetTextHeight())))
    out = dict(test_points=[], connectors=[])
    tps = [fp for fp in b.GetFootprints() if fp.GetReference().startswith('TP')]
    for fp in sorted(tps, key=lambda f: int(f.GetReference()[2:])):
        pad = list(fp.Pads())[0]
        c = pad.GetPosition()
        disc = Point(mm(c.x), mm(c.y)).buffer(mm(pad.GetSize().x) / 2)
        ranked = sorted(((box(*t['box']).distance(disc), t['text']) for t in texts))
        net = pad.GetNetname()
        own = [r for r in ranked if r[1].lstrip('+') == net.lstrip('+')]
        out['test_points'].append(dict(ref=fp.GetReference(), net=net, nearest_text=ranked[0][1], nearest_mm=round(ranked[0][0], 2),
                                       own_name_mm=round(own[0][0], 2) if own else None,
                                       own_is_nearest=bool(own) and own[0][0] <= ranked[0][0] + 1e-6))
    for ref in ('J1', 'J3', 'J4', 'J9'):
        fp = b.FindFootprintByReference(ref)
        pads = [(p.GetNumber(), p.GetNetname(), Point(mm(p.GetPosition().x), mm(p.GetPosition().y))) for p in fp.Pads()]
        bb = fp.GetBoundingBox(False, False)
        region = box(mm(bb.GetLeft()) - 9, mm(bb.GetTop()) - 12, mm(bb.GetRight()) + 9, mm(bb.GetBottom()) + 3)
        for t in texts:
            tb = box(*t['box'])
            if not tb.intersects(region):
                continue
            near = sorted(pads, key=lambda q: tb.distance(q[2]))[0]
            out['connectors'].append(dict(conn=ref, text=t['text'], h=t['h'], nearest_pad=near[0], net=near[1], mm=round(tb.distance(near[2]), 2),
                                          at=[round(tb.centroid.x, 2), round(tb.centroid.y, 2)]))
    # part references: own courtyard against the nearest other courtyard
    def crt(fp):
        bxs = []
        for g in fp.GraphicalItems():
            if b.GetLayerName(g.GetLayer()) in ('F.Courtyard', 'B.Courtyard'):
                bb = g.GetBoundingBox()
                bxs.append((mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())))
        if not bxs:
            for pd in fp.Pads():
                bb = pd.GetBoundingBox()
                bxs.append((mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())))
        return box(min(x[0] for x in bxs), min(x[1] for x in bxs), max(x[2] for x in bxs), max(x[3] for x in bxs))
    cy = {fp.GetReference(): crt(fp) for fp in b.GetFootprints()}
    out['references'] = []
    hidden = 0
    for fp in b.GetFootprints():
        r = fp.Reference()
        if not r.IsVisible() or b.GetLayerName(r.GetLayer()) != 'F.Silkscreen':
            hidden += 1
            continue
        bb = r.GetBoundingBox()
        tb = box(mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))
        own = tb.distance(cy[fp.GetReference()])
        other = min(((tb.distance(c), k) for k, c in cy.items() if k != fp.GetReference()))
        out['references'].append(dict(ref=fp.GetReference(), h=mm(r.GetTextHeight()), own_mm=round(own, 2), nearest_other=other[1],
                                      other_mm=round(other[0], 2), at=[round(tb.centroid.x, 2), round(tb.centroid.y, 2)]))
    out['references_not_printed'] = hidden
    json.dump(out, open(out_path, 'w'), indent=1)
    refs = out['references']
    far = [r for r in refs if r['own_mm'] > 1.0]
    nearer = [r for r in refs if r['other_mm'] + 0.05 < r['own_mm']]
    print(len(refs), 'part references printed on the top side;', hidden, 'not printed;', len(far), 'more than 1.0 mm from their own courtyard;',
          len(nearer), 'with another part\'s courtyard nearer than their own')
    for r in sorted(nearer, key=lambda r: r['other_mm'] - r['own_mm']):
        print(f"  {r['ref']:5s} text at {r['at']}: own courtyard {r['own_mm']} mm, {r['nearest_other']} {r['other_mm']} mm")
    print()
    bad = [t for t in out['test_points'] if not t['own_is_nearest']]
    print(len(out['test_points']), 'test points;', len(out['test_points']) - len(bad), 'have their own net name as the nearest text')
    for t in out['test_points']:
        print(f"  {t['ref']:5s} {t['net']:11s} nearest text {t['nearest_text']!r} at {t['nearest_mm']} mm; own name at {t['own_name_mm']} mm" + ('' if t['own_is_nearest'] else '   <-- look'))
    print()
    for c in sorted(out['connectors'], key=lambda c: (c['conn'], c['at'][1], c['at'][0])):
        print(f"  {c['conn']} text {c['text']!r:12s} (h {c['h']:.1f}) at {c['at']}: nearest pad {c['conn']}.{c['nearest_pad']} = {c['net']} ({c['mm']} mm)")

if __name__ == '__main__':
    main(*sys.argv[1:3])
