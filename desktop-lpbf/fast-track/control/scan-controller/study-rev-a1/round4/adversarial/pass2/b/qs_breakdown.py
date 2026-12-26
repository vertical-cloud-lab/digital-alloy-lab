import sys, json, itertools, numpy as np
sys.path.insert(0, '/tmp/pass2/b/scripts')
import quasistatic_powerup as q
W = q.waves()
grid = list(itertools.product((0.71, 0.9, 1.2, 1.5, 1.68), ((2.2, 2.2), (2.15, 2.25), (2.0, 2.4), (2.4, 2.0)),
                              ((3.7, 3.45), (4.2, 3.9), (4.65, 4.35)), (1.0, 1.7, 2.0)))
res = {}
for wn, (t, v12, v5x) in W.items():
    n = b = 0; mx = 0; pk = 0
    for vth, (vp, vn), (von, voff), drop in grid:
        v5 = v5x if v5x is not None else np.clip(v12 - drop, 0, 5)
        on_t, p = q.run(t, v12, v5, vth, vp, vn, von, voff, (0, 2.7), (0, 2.7))
        n += 1; b += on_t > 0; mx = max(mx, on_t); pk = max(pk, p)
    res[wn] = (b, n, round(mx * 1e6, 1), round(pk, 2))
    print(wn, res[wn], flush=True)
json.dump(res, open('/tmp/pass2/b/qs_breakdown_below_2V7.json', 'w'), indent=1)
