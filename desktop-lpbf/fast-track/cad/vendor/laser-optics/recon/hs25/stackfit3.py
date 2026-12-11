"""The stack fit with photo 09 as a third view (after view09.py had used it as a held-out check). Photo 09's camera is
not held: its f and pose are fitted with the 11 stack parameters, tied to its 7 housing corners (view09.HOUSING, with
their weights) and to a prior on f (2700 +- 250 px), while cameras 06 and 08 stay held as in stackfit2.py. Photo 09
adds the 6 corners of view09.STACK that the 11 parameters place (S1-S6: 5 corners of the block's +y face and the
plate's far +y corner); its 4 side holes are left out, since their places are not parameters. It also takes the 4
tapped holes round the port in photo 08 (bp.py's picks), with the port's a as a 12th parameter: they sit on a Ø70
circle on the a and c axes (+-0.5, bp.py; MK-22b's flange fits them, recon/mk22_holes.py) round the port, and the port is
on the input axis (c = 0), since the beam turns there. Photo 08 sees the plate's face obliquely, so the holes' c pins
the face's height b1 + tp.

The three groups of picks (06 and 08's 14 corners, 09's housing corners, 09's stack corners) differ in how well they
are picked, so each group's sigma is estimated from its own residuals (variance components: each group's weighted sum
of squares over its redundancy, iterated), the 06 and 08 group held to at least 1.5 px as in stackfit2.py. The
parameters' 1 sigma comes from the weighted Jacobian; with --cameras, cameras 06 and 08's share is added as in
camsens.py (each refitted with f held at f +- 1 sigma, the fit repeated, the largest shift taken).
Writes CAL/stackfit3.json, CAL/stack_p3.npy and CAL/stack_cov3.npy: the fit lo_parts.py adopts (common.fitted()).
--separate gives photo 09's stack corners a sigma of their own (4 degrees of freedom: too few, it weights them 12x)."""
import json
import sys

import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import stackfit2 as SF  # noqa: E402
import view09 as V9  # noqa: E402
from camfit import project  # noqa: E402
from common import CAL  # noqa: E402

S_KEYS = {"S1 block (a1, b1)": "B_top_b1_c1", "S2 block (a1, b0 + ch)": "B_chtop_c1",
          "S3 block (a1 - ch, b0)": "B_chbot_c1", "S4 block (a0, b0)": "B_bot_b0_c1",
          "S5 block (a0, b1)": "B_bot_b1_c1", "S6 plate (a1, c 41.7, b 49.5)": "P_top_out_cp1"}
XH = np.array([v[0] for v in V9.HOUSING.values()], float)
UH = np.array([v[1] for v in V9.HOUSING.values()], float)
WH = np.array([v[2] for v in V9.HOUSING.values()], float)
US = np.array([V9.STACK[k][1] for k in S_KEYS], float)
F_PRIOR = (2700.0, 250.0)
POOL = "--separate" not in sys.argv   # --separate: photo 09's stack corners get a sigma of their own (4 dof: too few)
N = len(SF.NAMES)
TAP4 = ((436.0, 80.0, 35.0, 0.0), (386.0, 140.0, 0.0, -35.0), (489.0, 185.0, 0.0, 35.0), (436.0, 244.0, -35.0, 0.0))
NAMES = SF.NAMES + ["am"]                                # (u, v in photo 08; a and c from the port's center)


def cam9(q):
    return np.r_[q[0], 500.0, 500.0, q[1:]]


def groups(x):
    """Unweighted residuals by group: 06/08 corners and 08's tapped holes (px), 09 housing (px times the corner's
    weight), 09 stack (px)."""
    p, am, q = x[:N], x[N], x[N + 1:]
    B = p[3] + p[7]                                                      # the plate's outer face, b1 + tp
    XT = np.array([SF.head(am + da, B, dc) for _, _, da, dc in TAP4])
    rT = (project(SF.CAMS["08"], XT)[0] - np.array([t[:2] for t in TAP4])).ravel()
    rA = np.r_[SF.residuals(p), rT]
    rH = ((project(cam9(q), XH)[0] - UH) * WH[:, None]).ravel()
    XS = np.array([SF.head(*SF.kp(p, k)) for k in S_KEYS.values()])
    rS = (project(cam9(q), XS)[0] - US).ravel()
    return rA, rH, rS


def make_res(sig):
    def res(x):
        rA, rH, rS = groups(x)
        return np.r_[rA / sig[0], rH / sig[1], rS / sig[2], (x[N + 1] - F_PRIOR[0]) / F_PRIOR[1]]
    return res


def solve(x0, sig):
    return least_squares(make_res(sig), x0, x_scale="jac")


def fit(x0, sig=(2.0, 7.0, 2.0), iters=30):
    sig = np.array(sig, float)
    for _ in range(iters):
        sol = solve(x0, sig)
        J = sol.jac
        Hd = np.einsum("ij,ji->i", J, np.linalg.pinv(J.T @ J) @ J.T)     # the hat matrix's diagonal
        nA, nH = len(groups(sol.x)[0]), 2 * len(XH)
        red = [1 - Hd[:nA], 1 - Hd[nA:nA + nH], 1 - Hd[nA + nH:-1]]
        f = sol.fun[:-1]
        wss = [np.sum(f[:nA] ** 2), np.sum(f[nA:nA + nH] ** 2), np.sum(f[nA + nH:] ** 2)]
        new = sig * np.sqrt(np.array(wss) / np.maximum([r.sum() for r in red], 0.5))
        if POOL:   # the stack's corners are one kind of pick in all three photos: one sigma for them
            new[0] = new[2] = sig[0] * np.sqrt((wss[0] + wss[2] * (sig[2] / sig[0]) ** 2) / (red[0].sum() + red[2].sum()))
        new[0] = max(new[0], 1.5)
        new[2] = new[0] if POOL else new[2]
        x0 = sol.x
        if np.allclose(new, sig, rtol=1e-3):
            sig = new
            break
        sig = new
    sol = solve(x0, sig)
    cov = np.linalg.pinv(sol.jac.T @ sol.jac)
    return sol.x, cov, sig, [float(r.sum()) for r in red]


if __name__ == "__main__":
    import camsens  # noqa: PLC0415
    p2 = np.load(CAL / "stack_p2.npy")
    c9 = np.load(CAL / "cam09.npy")
    x, cov, sig, red = fit(np.r_[p2, 110.3, c9[0], c9[3:]])
    M = N + 1                                              # the 11 block and plate parameters and the port's a
    p, sd_fit = x[:M], np.sqrt(np.diag(cov))[:M]
    f9, sd_f9, d9 = x[M], float(np.sqrt(cov[M, M])), float(np.linalg.norm(x[M + 4:M + 7]))
    rA, rH, rS = groups(x)
    eT = np.linalg.norm(rA[-2 * len(TAP4):].reshape(-1, 2), axis=1)
    eS = np.linalg.norm(rS.reshape(-1, 2), axis=1)
    eH = np.linalg.norm((project(cam9(x[M:]), XH)[0] - UH), axis=1)
    G = np.array([g + [0] for g in camsens.DERIVED.values()], float)
    sd_cam, dsd_cam = np.zeros(M), np.zeros(len(G))
    if "--cameras" in sys.argv:
        import calibrate as CB  # noqa: PLC0415
        cams = {v: np.load(CAL / f"cam{v}.npy") for v in ("06", "08")}
        for view, pts in CB.VIEWS.items():
            X = np.array([v[0] for v in pts.values()], float)
            u = np.array([v[1] for v in pts.values()], float)
            w = np.array([v[2] for v in pts.values()], float)
            c = cams[view]
            sf, _ = CB.f_sigma(c, X, u, w)
            rows = []
            for sgn in (-1.0, 1.0):
                f_new = c[0] + sgn * sf

                def r6(qq):
                    return ((project(np.r_[f_new, c[1], c[2], qq], X)[0] - u) * w[:, None]).ravel()
                qq = least_squares(r6, c[3:]).x
                SF.CAMS.update(cams)
                SF.CAMS[view] = np.r_[f_new, c[1], c[2], qq]
                rows.append(solve(x, sig).x[:M] - p)
            SF.CAMS.update(cams)
            sd_cam = np.sqrt(sd_cam ** 2 + np.max(np.abs(rows), axis=0) ** 2)
            dsd_cam = np.sqrt(dsd_cam ** 2 + np.max(np.abs(np.array(rows) @ G.T), axis=0) ** 2)
    sd_all = np.sqrt(sd_fit ** 2 + sd_cam ** 2)
    p2sd = json.load(open(SF.__file__.replace("stackfit2.py", "results.json")))["stack_fit"]["parameters"]
    p2sd["am"] = dict(value=110.33, sd_total=1.0)          # the 2-view model's port (bp.py at b 49.53)
    print(f"group sigmas: stack picks (06, 08, 09) {sig[0]:.2f} px, 09 housing {sig[1]:.2f} px per unit weight; "
          f"redundancy {red[0]:.1f} + {red[2]:.1f} / {red[1]:.1f}")
    print(f"camera 09: f {f9:.0f} +- {sd_f9:.0f} px, distance {d9:.0f} mm; housing corners rms "
          f"{np.sqrt(np.mean(eH ** 2)):.2f} px, stack corners rms {np.sqrt(np.mean(eS ** 2)):.2f} px")
    print("param   3 views (sd fit, cameras, total)      2 views (sd total)   shift / sd(2 views)")
    for n, v, a, b, c in zip(NAMES, p, sd_fit, sd_cam, sd_all):
        q = p2sd[n]
        print(f"{n:5s} {v:8.2f} ({a:.2f}, {b:.2f}, {c:.2f})    {q['value']:8.2f} ({q['sd_total']:.2f})   "
              f"{(v - q['value']) / q['sd_total']:+.2f}")
    dv = G @ p
    dsd_fit = np.sqrt(np.einsum("ij,jk,ik->i", G, cov[:M, :M], G))
    dsd_all = np.sqrt(dsd_fit ** 2 + dsd_cam ** 2)
    for n, v, a, b, c in zip(camsens.DERIVED, dv, dsd_fit, dsd_cam, dsd_all):
        print(f"{n:30s} {v:8.2f} ({a:.2f}, {b:.2f}, {c:.2f})")
    per = {}
    for v in ("06", "08"):
        ev = [e for vv, k, e in SF.per_point(p[:N]) if vv == v]
        per[v] = float(np.sqrt(np.mean(np.square(ev))))
        print(f"view {v}: rms {per[v]:.2f} px over {len(ev)} corners")
    per["08 tapped holes"] = float(np.sqrt(np.mean(eT ** 2)))
    per["09"] = float(np.sqrt(np.mean(eS ** 2)))
    print("view 08 tapped holes: " + ", ".join(f"{e:.2f}" for e in eT) + f" px (rms {per['08 tapped holes']:.2f})")
    print("view 09 stack corners: " + ", ".join(f"{k.split()[0]} {e:.2f}" for k, e in zip(S_KEYS, eS)))
    CAL.mkdir(parents=True, exist_ok=True)
    np.save(CAL / "stack_p3.npy", p)
    np.save(CAL / "stack_cov3.npy", cov[:M, :M])
    json.dump(dict(names=NAMES, p=p.tolist(), sd_fit=sd_fit.tolist(), sd_cam=sd_cam.tolist(),
                   sd_total=sd_all.tolist(), group_sigma_px=sig.tolist(), redundancy=red, rms_px=per,
                   per_point_px={"09": {k: float(e) for k, e in zip(S_KEYS, eS)}, "08 tapped holes": eT.tolist(),
                                 "06 and 08": [list(t) for t in SF.per_point(p[:N])]},
                   camera09=dict(f_px=float(f9), f_sd_px=sd_f9, distance_mm=d9,
                                 housing_rms_px=float(np.sqrt(np.mean(eH ** 2))), housing_per_corner_px=eH.tolist()),
                   derived={n: dict(value=float(v), sd_fit=float(a), sd_cam=float(b), sd_total=float(c))
                            for n, v, a, b, c in zip(camsens.DERIVED, dv, dsd_fit, dsd_cam, dsd_all)}),
              open(CAL / "stackfit3.json", "w"), indent=1)
