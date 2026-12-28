"""On the bench model (bench_coupled.py): what a lean on the bench, floor motion and a machine on the bench top do to
the spot against the bed. Damping 2 % on every mode (assumed). Usage: python bench_response.py -> results_bench_response.json"""
import json
import numpy as np
import scipy.linalg as sla
import frame_beam_model as F
import bench_coupled as B

ZETA, NM = 0.02, 60
out = {}
m, N, SEC, g = B.build_on_bench(case="spring")
K, M, T = m.assemble(SEC)
Kr, Mr = T.T @ K @ T, T.T @ M @ T
n = K.shape[0]
hn, bn = N["head"], N["box"]


def rel_of(u):
    return F.body_at(u, m, hn, F.FOCUS) - F.body_at(u, m, bn, F.FOCUS)


# statics: 200 N down on the top (a person leaning), 50 N sideways on the top's front edge, 50 N on the head
Kf = sla.cho_factor(Kr)
print("static, spot against bed (um) [x, y, z]:")
for tag, (x, y), d, val in (("200 N down on the front edge, in front of the machine", (-28, -360), 2, -200.0),
                            ("200 N down on the front edge, left of the machine", (-440, -360), 2, -200.0),
                            ("200 N down on the front edge at the laser", (-680, -360), 2, -200.0),
                            ("200 N down on the top between the feet", (-28, -225), 2, -200.0),
                            ("100 N push along x on the top's front edge", (-28, -360), 0, 100.0),
                            ("100 N push along y on the top's front edge", (-28, -360), 1, 100.0)):
    Ff = np.zeros(n)
    Ff[6 * g[(B.XS.index(x), B.YS.index(y))] + d] = val
    u = T @ sla.cho_solve(Kf, T.T @ Ff)
    r = rel_of(u) * 1e3
    top = u[6 * g[(B.XS.index(x), B.YS.index(y))] + d] * 1e3
    out[tag] = dict(spot_bed_um=np.round(r, 2).tolist(), top_moves_um=round(float(top), 1))
    print(f"   {tag:58s} {np.round(r, 1)}   (the top moves {top:.0f} um there)")
for tag, d in (("50 N on the head along x", 0), ("50 N on the head along y", 1)):
    Ff = np.zeros(n)
    Ff[6 * hn + d] = 50.0
    u = T @ sla.cho_solve(Kf, T.T @ Ff)
    out[tag] = dict(spot_bed_um=np.round(rel_of(u) * 1e3, 1).tolist(), head_um=np.round(u[6 * hn:6 * hn + 3] * 1e3, 1).tolist())
    print(f"   {tag:58s} {np.round(rel_of(u) * 1e3, 1)}   head {np.round(u[6 * hn:6 * hn + 3] * 1e3, 1)}")
# gravity: the head's tilt
a = np.zeros(n); a[2::6] = -9810.0
u = T @ sla.cho_solve(Kf, T.T @ (M @ a))
# reference: the machine's own weight only matters relative to an unloaded top; report the head's rotation and the box's
hr, br = u[6 * hn + 3:6 * hn + 6] * 1e6, u[6 * bn + 3:6 * bn + 6] * 1e6
out["gravity"] = dict(head_urad=np.round(hr, 1).tolist(), box_urad=np.round(br, 1).tolist(), head_minus_box_urad=np.round(hr - br, 1).tolist(),
                      top_sag_under_feet_um=round(float(u[6 * g[(B.XS.index(-288), B.YS.index(-150.85))] + 2] * 1e3), 1))
print("   gravity: head rotation (urad)", np.round(hr, 1), " box", np.round(br, 1), " head - box", np.round(hr - br, 1),
      " top sag under the left foot (um)", out["gravity"]["top_sag_under_feet_um"])
# dynamics
w2, V = sla.eigh(Kr, Mr, subset_by_index=[0, NM - 1])
wn = np.sqrt(w2)
U = T @ V
rel = np.array([rel_of(U[:, k]) for k in range(NM)])
freqs = [5, 7.8, 8.8, 12, 16.7, 18.5, 21.3, 26.0, 29, 33.3, 40, 46.5, 58]


def frf(Ffull):
    gq = U.T @ Ffull
    res = []
    for f in freqs:
        w = 2 * np.pi * f
        q = gq / (wn ** 2 - w ** 2 + 2j * ZETA * wn * w)
        r = (rel * q[:, None]).sum(axis=0)
        res.append(float(np.linalg.norm(np.abs(r[:2])) * 1e3))
    return res


print("\nmodes (Hz):", np.round(wn[:10] / 2 / np.pi, 1))
print("f (Hz):                                    " + " ".join(f"{f:7.1f}" for f in freqs))
out["freqs"] = freqs
for ax, name in enumerate("xyz"):
    r = np.zeros(n); r[ax::6] = 1.0
    h = frf(-(M @ r))
    out[f"floor_acc_{name}_um_per_mm_s2"] = [round(v, 4) for v in h]
    print(f"floor acceleration {name}, um per mm/s2:       " + " ".join(f"{v:7.4f}" for v in h))
for tag, (x, y) in (("1 N on the top at the right end (x 800, y 112)", (800, 112)), ("1 N on the top beside the machine (x 440, y 45)", (440, 45))):
    for ax, name in enumerate("xyz"):
        Ff = np.zeros(n); Ff[6 * g[(B.XS.index(x), B.YS.index(y))] + ax] = 1.0
        h = frf(Ff)
        out[f"{tag} {name} um_per_N"] = [round(v, 4) for v in h]
        print(f"{tag[:38]:38s} {name}, um: " + " ".join(f"{v:7.4f}" for v in h))
for ax, name in enumerate("xyz"):
    Ff = np.zeros(n); Ff[6 * bn + ax] = 1.0
    h = frf(Ff)
    out[f"1 N on the box {name} um_per_N"] = [round(v, 4) for v in h]
    print(f"1 N on the box                         {name}, um: " + " ".join(f"{v:7.4f}" for v in h))
json.dump(out, open("results_bench_response.json", "w"), indent=1)
