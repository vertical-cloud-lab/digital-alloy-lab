import sys, csv, json, math, pcbnew
from shapely.geometry import Polygon, box
exec(open('/tmp/pass2/a/scripts/bodies3d.py').read().split('# body-body')[0].replace('pcbf, bomf, cplf, bodf = sys.argv[1:5]', "pcbf, bomf, cplf, bodf = '/tmp/pass2/a/r4/scan-controller.kicad_pcb','/tmp/pass2/a/r4/order/jlc/scan-controller-bom.csv','/tmp/pass2/a/r4/order/jlc/scan-controller-cpl.csv','/tmp/pass2/a/r4/jlc_bodies.json'"))
fp = b.FindFootprintByReference('C79')
cy = fp.GetCourtyard(pcbnew.F_CrtYd); bb = cy.BBox()
C = box(mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))
print('C79 courtyard', C.bounds, 'nearest JLC bodies (3D outline):', sorted((round(C.distance(g), 3), r) for r, g in geo.items())[:4])
for r in ['J3', 'J4']:
    f2 = b.FindFootprintByReference(r)
    print(r, 'pos', mm(f2.GetPosition().x), mm(f2.GetPosition().y), 'pad1', [(p.GetNumber(), round(mm(p.GetPosition().x),2), round(mm(p.GetPosition().y),2), p.GetNetname()) for p in f2.Pads()][:5])
