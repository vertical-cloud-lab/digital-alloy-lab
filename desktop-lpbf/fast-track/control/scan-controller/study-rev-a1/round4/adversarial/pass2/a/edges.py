exec(open('/tmp/pass2/a/scripts/bodies3d.py').read().split('# body-body')[0].replace('pcbf, bomf, cplf, bodf = sys.argv[1:5]', "pcbf, bomf, cplf, bodf = '/tmp/pass2/a/r4/scan-controller.kicad_pcb','/tmp/pass2/a/r4/order/jlc/scan-controller-bom.csv','/tmp/pass2/a/r4/order/jlc/scan-controller-cpl.csv','/tmp/pass2/a/r4/jlc_bodies.json'"))
from shapely.geometry import LineString
E = {'top y=0': LineString([(0, 0), (166, 0)]), 'bottom y=100': LineString([(0, 100), (166, 100)]), 'left x=0': LineString([(0, 0), (0, 100)]), 'right x=166': LineString([(166, 0), (166, 100)])}
for name, L in E.items():
    near = []
    for r, g in geo.items():
        # distance from body to edge line; negative = past the edge
        bx = g.bounds
        if name.startswith('top'): d = bx[1]
        elif name.startswith('bottom'): d = 100 - bx[3]
        elif name.startswith('left'): d = bx[0]
        else: d = 166 - bx[2]
        if d < 2.5: near.append((r, round(d, 2)))
    for fp in b.GetFootprints():
        if fp.GetReference() in geo: continue
    print(name, 'placed parts within 2.5 mm (negative = past edge):', sorted(near, key=lambda x: x[1]))
