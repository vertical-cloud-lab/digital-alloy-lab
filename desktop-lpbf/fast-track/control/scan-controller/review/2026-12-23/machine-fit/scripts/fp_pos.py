import sys, re
import sexpdata
p = sys.argv[1]
want = set(sys.argv[2].split(','))
data = sexpdata.loads(open(p, encoding='utf-8').read())
def sym(x): return x.value() if isinstance(x, sexpdata.Symbol) else x
for item in data:
    if isinstance(item, list) and item and sym(item[0]) == 'footprint':
        ref = None; at = None; pads = []
        for sub in item:
            if isinstance(sub, list) and sub:
                h = sym(sub[0])
                if h == 'at': at = sub[1:]
                if h == 'property' and len(sub) > 2 and sub[1] == 'Reference': ref = sub[2]
                if h == 'fp_text' and len(sub) > 2 and sym(sub[1]) == 'reference': ref = sub[2]
                if h == 'pad':
                    num = sub[1]; pat = None; net = None; size=None
                    for s2 in sub:
                        if isinstance(s2, list) and s2:
                            if sym(s2[0]) == 'at': pat = s2[1:]
                            if sym(s2[0]) == 'net': net = s2[2] if len(s2) > 2 else s2[1]
                            if sym(s2[0]) == 'size': size = s2[1:]
                    pads.append((num, pat, net, size))
        if ref in want:
            print(ref, 'at', at)
            for num, pat, net, size in pads:
                print('   pad', num, pat, net, size)
