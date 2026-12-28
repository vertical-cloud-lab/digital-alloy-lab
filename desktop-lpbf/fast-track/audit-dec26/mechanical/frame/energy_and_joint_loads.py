"""Where the strain energy of the first modes sits (which joints to stiffen first), and the load on each joint class at
1 g sideways. Usage: python energy_and_joint_loads.py -> results_energy.json"""
import collections, json, re
import numpy as np
import frame_beam_model as F

SEC = F.sections()
out = {}
for label, kw in (("spring", dict(case="spring")), ("spring_g4b", dict(case="spring", g4b=True))):
    m, N = F.build(**kw)
    f, U, st = F.solve(m, N, SEC, 3)
    K = st[0]
    out[label] = {}
    for k in range(3):
        u = U[:, k]
        tot = 0.5 * u @ K @ u
        e = collections.Counter()
        for (name, i) in m.joints:
            n1, n2, kt, kr, R = m.spr[i]
            d = u[6 * n1:6 * n1 + 6] - u[6 * n2:6 * n2 + 6]
            cls = re.sub(r"\s*\d+\b", "", name)
            e[cls + " [translation]"] += 0.5 * float((kt * (R @ d[:3]) ** 2).sum()) / tot
            e[cls + " [rotation]"] += 0.5 * float((kr * (R @ d[3:]) ** 2).sum()) / tot
        members = 1.0 - sum(e.values())
        top = [(n, round(v, 3)) for n, v in e.most_common(9)]
        out[label][f"mode{k + 1}"] = dict(f=round(float(f[k]), 1), members=round(members, 3), joints=top)
        print(f"{label} mode {k + 1} {f[k]:.1f} Hz: members {members:.2f}; " + "; ".join(f"{n} {v:.2f}" for n, v in top[:7]))
    if label == "spring":
        for tag, d in (("1 g in x", (1, 0, 0)), ("1 g in y", (0, 1, 0)), ("gravity", (0, 0, -1))):
            u = F.static(m, N, st, ("g", d))
            rows = collections.defaultdict(lambda: [0.0, 0.0, ""])
            for name, ff, mm in m.spring_forces(u):
                cls = re.sub(r"\s*\d+\b", "", name)
                a, b = float(np.linalg.norm(ff)), float(np.linalg.norm(mm) / 1e3)
                if a > rows[cls][0]:
                    rows[cls][0] = a
                if b > rows[cls][1]:
                    rows[cls][1] = b
            out[label][tag] = {k_: [round(v[0], 1), round(v[1], 2)] for k_, v in rows.items()}
            print(f"\n{tag}: worst force (N) / moment (N m) per joint class")
            for k_, v in sorted(rows.items(), key=lambda kv: -kv[1][0]):
                print(f"   {k_:55s} {v[0]:7.1f} N  {v[1]:6.2f} N m")
json.dump(out, open("results_energy.json", "w"), indent=1)
