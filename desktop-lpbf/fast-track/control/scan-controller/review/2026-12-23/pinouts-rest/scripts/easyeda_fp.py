# Print EasyEDA footprint pads (number, center mm relative to footprint origin, size mm, rotation) and silk polarity hints.
import json, sys
for code in sys.argv[1:]:
    d = json.load(open(f'/tmp/review/easyeda/{code}.json'))
    r = d['result']
    pk = r['packageDetail']['dataStr']
    head = pk['head']
    ox, oy = float(head['x']), float(head['y'])
    print(code, r.get('title'), '| fp:', r['packageDetail'].get('title'), '| origin', ox, oy)
    for sh in pk['shape']:
        f = sh.split('~')
        if f[0] == 'PAD':
            # PAD~shape~x~y~w~h~layer~net~number~holeR~points~rotation~id~holeLength~holePoints~plated~...
            shape, x, y, w, h, layer, net, num = f[1], float(f[2]), float(f[3]), float(f[4]), float(f[5]), f[6], f[7], f[8]
            rot = f[11] if len(f) > 11 else ''
            hole = f[9]
            print(f'   PAD {num:>3} {shape:8} x={(x-ox)*0.254:+7.3f} y={(y-oy)*0.254:+7.3f} (mm, y down)  w={w*0.254:.3f} h={h*0.254:.3f} rot={rot} layer={layer} holeR={hole}')
    # symbol pins
    sym = r['dataStr']['shape']
    for sh in sym:
        if sh.startswith('P~'):
            seg = sh.split('^^')
            f0 = seg[0].split('~')
            name = seg[3].split('~')[4] if len(seg) > 3 else ''
            print('   SYM pin', f0[3], 'name', name)
