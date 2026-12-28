"""Mode shapes in numbers, for the words in the report: head, box and post-top motion of the first six modes.
Usage: python mode_shapes.py [rigid|spring|pinned] -> prints; writes results_shapes.json"""
import json, sys
import numpy as np
import frame_beam_model as F

SEC = F.sections()
res = {}
for case in (sys.argv[1:] or ["rigid", "spring", "pinned"]):
    m, N = F.build(case=case)
    f, U, st = F.solve(m, N, SEC, 6)
    res[case] = []
    print(f"\n== {case}")
    for k in range(6):
        u = U[:, k]
        pts = {"head": u[6 * N["head"]:6 * N["head"] + 3], "box": u[6 * N["box"]:6 * N["box"] + 3],
               "FL top": u[6 * N["FP0"]["b"]:6 * N["FP0"]["b"] + 3], "FR top": u[6 * N["FP1"]["b"]:6 * N["FP1"]["b"] + 3],
               "BL top": u[6 * N["BP0"]["b"]:6 * N["BP0"]["b"] + 3], "BR top": u[6 * N["BP1"]["b"]:6 * N["BP1"]["b"] + 3],
               "BL base": u[6 * N["BP0"]["a"]:6 * N["BP0"]["a"] + 3], "front beam mid": u[6 * N["CBF"]["fl"]:6 * N["CBF"]["fl"] + 3],
               "back beam mid": u[6 * N["CBB"]["fl"]:6 * N["CBB"]["fl"] + 3]}
        sc = max(np.abs(v).max() for v in pts.values())
        hr = u[6 * N["head"] + 3:6 * N["head"] + 6] / sc * 1e3
        spot = F.body_at(u, m, N["head"], F.FOCUS) / sc
        bed = F.body_at(u, m, N["box"], F.FOCUS) / sc
        row = dict(f=round(float(f[k]), 1), head_rot_mrad_per_mm=np.round(hr, 2).tolist(), spot=np.round(spot, 2).tolist(),
                   bed=np.round(bed, 2).tolist(), **{n: np.round(v / sc, 2).tolist() for n, v in pts.items()})
        res[case].append(row)
        print(f" {f[k]:6.1f} Hz | " + " | ".join(f"{n} {np.round(v / sc, 2)}" for n, v in pts.items()))
        print(f"           head rot (mrad/mm) {np.round(hr, 2)}  spot {np.round(spot, 2)}  bed {np.round(bed, 2)}")
json.dump(res, open("results_shapes.json", "w"), indent=1)
