"""The frame on a crude model of the bench (audit; independent of the repo's FE): the 72 x 36 x 1-3/4 in. maple top
as a beam grillage (orthotropic: E 12.6 GPa along the grain = x, 1.2 GPa across, G 1.0 GPa; USDA Wood Handbook values
as quoted in ef_fixture.BENCH, the cross-grain E a mean of E_R and E_T), four 2 in. square 14 ga legs pinned at the
floor, 2 x 1 in. aprons and 1.5 x 1 in. lower rails rigidly joined to the legs (the stiff end of a bolted frame; the
aprons at the top's mid-plane, so no composite action: the soft end there), equipment as lumped masses.
Usage: python bench_coupled.py -> results_bench.json"""
import json
import numpy as np
import frame_beam_model as F

T_TOP, ZB = 44.45, F.ZB
RHO_W = 705e-12
XS = [-866, -802.6, -680, -560, -440, -350, -288, -278, -150, -28, 100, 222, 232, 320, 440, 560, 680, 800, 899.4, 962.8]
YS = [-360, -296.6, -225, -150.85, -88.35, -20, 45, 112, 178.35, 260, 340, 420, 491, 554.4]
EQUIP = [(50.0, [(-680, 112), (-560, 112), (-680, 260), (-560, 260)]),      # laser
         (47.6, [(320, -88.35), (440, -150.85), (320, 340), (440, 340)]),   # cabinet on its stand
         (10.0, [(560, 112)]), (12.0, [(-28, 340), (100, 340)])]            # PC; gas panel and analyzer


def add_bench(m, SEC, floor="pinned"):
    zt = ZB - T_TOP / 2
    g = {(i, j): m.node((x, y, zt)) for i, x in enumerate(XS) for j, y in enumerate(YS)}
    wx = np.gradient(np.array(XS, float))
    wy = np.gradient(np.array(YS, float))
    for j, y in enumerate(YS):                       # beams along x (the grain)
        w = float(wy[j])
        SEC[f"gx{j}"] = dict(A=w * T_TOP, Iy=w * T_TOP ** 3 / 12, Iz=T_TOP * w ** 3 / 12, J=w * T_TOP ** 3 / 6, m=0.5 * RHO_W * w * T_TOP,
                             E=12600.0, G=1000.0)
        for i in range(len(XS) - 1):
            m.el.append((g[(i, j)], g[(i + 1, j)], f"gx{j}", (0, 0, 1)))
    for i, x in enumerate(XS):                       # beams along y (across the grain)
        w = float(wx[i])
        SEC[f"gy{i}"] = dict(A=w * T_TOP, Iy=w * T_TOP ** 3 / 12, Iz=T_TOP * w ** 3 / 12, J=w * T_TOP ** 3 / 6, m=0.5 * RHO_W * w * T_TOP,
                             E=1200.0, G=1000.0)
        for j in range(len(YS) - 1):
            m.el.append((g[(i, j)], g[(i, j + 1)], f"gy{i}", (0, 0, 1)))
    st = dict(E=200e3, G=77.5e3)
    SEC["leg"] = dict(A=372.6, Iy=148681.0, Iz=148681.0, J=222750.0, m=372.6 * 7.85e-9, **st)
    SEC["apron"] = dict(A=275.8, Iy=90693.0, Iz=29964.0, J=69490.0, m=275.8 * 7.85e-9, **st)      # Iy: vertical bending
    SEC["low"] = dict(A=227.4, Iy=44526.0, Iz=23272.0, J=46190.0, m=227.4 * 7.85e-9, **st)
    il, jl = (1, len(XS) - 2), (1, len(YS) - 2)
    for j in jl:                                     # aprons along x and y, on the top's own nodes
        for i in range(il[0], il[1]):
            m.el.append((g[(i, j)], g[(i + 1, j)], "apron", (0, 0, 1)))
    for i in il:
        for j in range(jl[0], jl[1]):
            m.el.append((g[(i, j)], g[(i, j + 1)], "apron", (0, 0, 1)))
    z_floor = ZB - 914.4 + 31.75                     # the legs' lower ends on their foot plates and levelers
    z_low = ZB - 914.4 + 152.4
    feet = {}
    for i in il:
        for j in jl:
            n_low = m.node((XS[i], YS[j], z_low))
            n_bot = m.node((XS[i], YS[j], z_floor))
            mid = m.node((XS[i], YS[j], (zt + z_low) / 2))
            m.el += [(n_bot, n_low, "leg", None), (n_low, mid, "leg", None), (mid, g[(i, j)], "leg", None)]
            feet[(i, j)] = (n_bot, n_low)
            for d in range(3 if floor == "pinned" else 6):
                m.fix.add((n_bot, d))
    for j in jl:                                     # lower rails
        a, b = feet[(il[0], j)][1], feet[(il[1], j)][1]
        mid = m.node((m.X[a] + m.X[b]) / 2)
        m.el += [(a, mid, "low", (0, 0, 1)), (mid, b, "low", (0, 0, 1))]
    for i in il:
        a, b = feet[(i, jl[0])][1], feet[(i, jl[1])][1]
        mid = m.node((m.X[a] + m.X[b]) / 2)
        m.el += [(a, mid, "low", (0, 0, 1)), (mid, b, "low", (0, 0, 1))]
    for kg, pts in EQUIP:
        for (x, y) in pts:
            m.lump(g[(XS.index(x), YS.index(y))], kg * 1e-3 / len(pts))
    return g


def build_on_bench(machine=True, floor="pinned", **kw):
    SEC = F.sections()
    if machine:
        m, N = F.build(ground=dict(kz=1.0, kxy=1.0, kr=1.0), **kw)     # placeholder ground springs, removed below
        keep = [(i, s) for i, s in enumerate(m.spr) if m.joints[i][0] != "ground"]
        gn = [m.spr[i][0] for i, (nm, _) in enumerate(m.joints) if nm == "ground"]
        orphans = [m.spr[i][1] for i, (nm, _) in enumerate(m.joints) if nm == "ground"]
        m.spr = [s for _, s in keep]
        m.joints = [(m.joints[i][0], k) for k, (i, _) in enumerate(keep)]
        m.fix = {(n, d) for n in orphans for d in range(6)}      # the placeholder springs' far nodes: unused, held
    else:
        m, N, gn = F.Model(), {}, []
    g = add_bench(m, SEC, floor)
    for n in gn:                                     # every foot and hold-down bolt rides on the top's nearest node
        x, y = m.X[n][0], m.X[n][1]
        i = int(np.argmin([abs(x - v) for v in XS]))
        j = int(np.argmin([abs(y - v) for v in YS]))
        assert abs(XS[i] - x) < 1e-6 and abs(YS[j] - y) < 1e-6, (x, y)
        m.rigid(n, g[(i, j)])
    if not machine:                                  # the machine as a dead weight (49 kg) over its footprint
        for (x, y) in ((-288, -150.85), (232, -150.85), (-278, -88.35), (222, -88.35), (-278, 178.35), (222, 178.35)):
            m.lump(g[(XS.index(x), YS.index(y))], 49e-3 / 6)
    return m, N, SEC, g


if __name__ == "__main__":
    out = {}
    for tag, kw in (("bench alone, machine as dead weight, legs pinned at the floor", dict(machine=False)),
                    ("bench alone, legs fixed at the floor", dict(machine=False, floor="fixed")),
                    ("as drawn (g3), spring joints, on the bench", dict(case="spring")),
                    ("as drawn (g3), spring joints, bench legs fixed at the floor", dict(case="spring", floor="fixed")),
                    ("as drawn (g3), rigid joints, on the bench", dict(case="rigid")),
                    ("g4b diagonals (the repo's FEA variant), spring joints, on the bench", dict(case="spring", g4b=True)),
                    ("g4b, spring, 7.14 kg head, on the bench", dict(case="spring", g4b=True, mk09_extra=False)),
                    ("as drawn, spring, front posts tied to the front support rail, on the bench", dict(case="spring", tie_front=True))):
        m, N, SEC, g = build_on_bench(**kw)
        f, U, st = F.solve(m, N, SEC, 10)
        row = dict(f=[round(float(x), 1) for x in f])
        if N:
            d = F.describe(m, N, f, U)
            row["share"] = [round(r["share"], 2) for r in d]
            print(f"{tag}\n    " + "  ".join(f"{x:5.1f}({r['share']:.2f})" for x, r in zip(f, d)))
        else:
            print(f"{tag}\n    " + "  ".join(f"{x:5.1f}" for x in f))
        out[tag] = row
    json.dump(out, open("results_bench.json", "w"), indent=1)
