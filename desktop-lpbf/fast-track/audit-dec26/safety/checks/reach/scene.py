"""What the direct beam lands on, and where a mirror reflection off the bare deck goes. Pivot model (chief rays from the
pivot 394.3 above the focus; marginal rays to 2w). Boxes typed from ft_model.py / fab/parts.py (see reach_check.md).

    python scene.py > scene_out.txt
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reach as R

AX = R.AXIS
DECK, FLOOR, ROOF_IN = R.DECK, R.FLOOR, R.ROOF_IN
W = R.WALL


def scene(hx):
    o = []
    A = lambda name, mat, x0, x1, y0, y1, z0, z1: o.append((name, mat, (x0, x1, y0, y1, z0, z1)))
    A("bed: substrate / powder (112 x 51)", "bed", -56.1, 56.1, -17.1, 34.1, -6, 0)
    for nm, b in (("left", (-68, -56.1, -37, 54)), ("right", (56.1, 68, -37, 54)), ("front", (-56.1, 56.1, -37, -17.1)),
                  ("back", (-56.1, 56.1, 34.1, 54))):
        A("well block MK-24 top/side, " + nm, "6061", *b, -40, 0)
    A("slot nozzle MK-27 body", "6061", -67.5, 67.5, -52, -24, 2, 14)
    A("slot nozzle PEEK base (edge)", "PEEK", -67.5, 67.5, -52, -24, 0, 2)
    A("nozzle feed boss", "6061", -7, 7, -60, -52, 2, 14)
    A("deflector pin end MK-27f, flush in the nozzle top", "416 stainless", -2, 2, -46.5, -42.5, 13.9, 14.02)
    A("exhaust collector MK-27 body", "6061", -67.5, 67.5, 41, 61, 2, 15)
    A("collector PEEK base (edge)", "PEEK", -67.5, 67.5, 41, 61, 0, 2)
    for s in (-1, 1):
        xa, xb = sorted((s * 67.5, s * 73.5))
        A("collector port boss", "6061", xa, xb, 46.25, 61, 2, 15)
        xa, xb = sorted((s * 73.5, s * 110.0))
        A("exhaust stub + SS-810-6-6 reducing union (%s)" % ("right" if s > 0 else "left"), "stainless", xa, xb, 43.25, 65.25, -2.5, 19.5)
    A("exhaust tube 1/2 in., right, to the right wall", "304", 110, W[1], 47.9, 60.6, 2.15, 14.85)
    A("exhaust tube 1/2 in., left, to x -170", "304", -170, -110, 47.9, 60.6, 2.15, 14.85)
    A("exhaust tube 1/2 in., left, to the back wall", "304", -176.35, -163.65, 47.9, W[3], 2.15, 14.85)
    A("argon feed tube 3/8 in., in front of the boss", "304", -4.76, 4.76, -87.8, -60, 3.24, 12.76)
    A("argon feed tube 3/8 in., to the left wall", "304", W[0], 4.76, -92.56, -83.04, 3.24, 12.76)
    A("hopper MK-28 (box part)", "304", hx - 15, hx + 15, -20, 37, 30, 95)
    for z0, z1, hw in ((2, 9, 4.875), (9, 16, 8.25), (16, 23, 11.6), (23, 30, 15.0)):
        A("hopper MK-28 (V)", "304", hx - hw, hx + hw, -20, 37, z0, z1)
    A("cord clamp MK-28c", "6061 (fab; drawn dark steel in ft_model)", hx - 19, hx - 15, -20, 37, 3, 42)
    A("silicone cord blade", "silicone", hx - 18.5, hx - 15.5, -20, 37, 0, 3)
    A("hopper arm MK-28d", "6061", hx - 8, hx + 8, 37, 92, 87, 95)
    A("carriage bracket upright MK-28e", "6061", hx - 20, hx + 20, 84, 92, -25.7, 95)
    A("carriage bracket foot MK-28e", "6061", hx - 20, hx + 20, 84, 124, -31.7, -25.7)
    A("vibration motor", "steel can (est.)", hx - 5, hx + 5, 41, 63, 95, 105)
    A("stage shield MK-12 top", "304", -97.15, 119.65, 81, 82, -23.7, -22.79)
    A("stage shield MK-12 top", "304", -97.15, 119.65, 96, 131, -23.7, -22.79)
    A("stage shield MK-12 top", "304", -97.15, -91.95, 82, 96, -23.7, -22.79)
    A("stage shield MK-12 top", "304", 104.45, 119.65, 82, 96, -23.7, -22.79)
    A("stage shield MK-12 skirt", "304", -97.15, 119.65, 80, 80.91, DECK, -22.79)
    A("stage shield MK-12 foot (on the deck)", "304", -97.15, 119.65, 70, 80, DECK, DECK + 0.91)
    A("Zaber X-LSM150B stage (through the shield's slot)", "anodized Al", -97, 120, 83.5, 128.5, DECK, -31.7)
    A("well-block heater/TC leads", "cable", 73, 79, -46, 47, -23, -17)
    A("well-block heater/TC leads", "cable", -98, 79, -46, -40, -23, -17)
    A("well-block heater/TC leads", "cable", -98, -92, -46, 150, -23, -7)
    for y in (-27.05, 44.05):
        A("well-block heater/TC leads", "cable", -95, -70, y - 2, y + 2, -22, -18)
        A("well-block heater/TC leads", "cable", 70, 76, y - 2, y + 2, -22, -18)
    A("well-block thermocouple sheath", "stainless", -74, -68, 7.7, 9.3, -8.8, -7.2)
    for sx in (-170.875, 114.875):
        A("deck clamp cup on a panel stud", "6061", sx - 15, sx + 15, -62.075, -32.075, DECK, -47.0)
        A("panel-stud nut", "steel", sx - 8.25, sx + 8.25, -55.3, -38.8, -47.0, -38.6)
    A("deck MK-01 top", "6061", *R.DECK_XY, FLOOR, DECK)
    A("box floor", "304", W[0], W[1], W[2], W[3], FLOOR - 1.9, FLOOR)
    A("box wall, left", "304", W[0] - 1.9, W[0], W[2], W[3], FLOOR, 138.6)
    A("box wall, right", "304", W[1], W[1] + 1.9, W[2], W[3], FLOOR, 138.6)
    A("box wall, front", "304", W[0], W[1], W[2] - 1.9, W[2], FLOOR, 138.6)
    A("box wall, back", "304", W[0], W[1], W[3], W[3] + 1.9, FLOOR, 138.6)
    # upward only: the body's flange and trough collar, the door gasket, the lid
    c = R.COLLAR_IN
    A("body flange underside, front", "304", W[0], W[1], W[2], c[2], 136.7, 138.6)
    A("body flange underside, back", "304", W[0], W[1], c[3], W[3], 136.7, 138.6)
    A("body flange underside, left", "304", W[0], c[0], W[2], W[3], 136.7, 138.6)
    A("body flange underside, right", "304", c[1], W[1], W[2], W[3], 136.7, 138.6)
    gx, gy, gw = 347.68 / 2, 244.6 / 2, 7.75
    A("door gasket, front run", "rubber", R.XC - gx - gw, R.XC + gx + gw, R.YC - gy - gw, R.YC - gy + gw, 157.2, ROOF_IN)
    A("door gasket, back run", "rubber", R.XC - gx - gw, R.XC + gx + gw, R.YC + gy - gw, R.YC + gy + gw, 157.2, ROOF_IN)
    A("door gasket, left run", "rubber", R.XC - gx - gw, R.XC - gx + gw, R.YC - gy - gw, R.YC + gy + gw, 157.2, ROOF_IN)
    A("door gasket, right run", "rubber", R.XC + gx - gw, R.XC + gx + gw, R.YC - gy - gw, R.YC + gy + gw, 157.2, ROOF_IN)
    A("lid underside (door inner face)", "304", -400, 400, -400, 400, ROOF_IN, ROOF_IN + 1.9)
    return o


def cast(o, d, boxes):
    """Nearest box hit for rays o + t d (t > 1e-6). Returns (index, t)."""
    n = len(o)
    best_t = np.full(n, np.inf)
    best_i = np.full(n, -1)
    dd = np.where(np.abs(d) < 1e-12, 1e-12, d)
    for i, (_, _, b) in enumerate(boxes):
        lo = np.array([b[0], b[2], b[4]])
        hi = np.array([b[1], b[3], b[5]])
        t1 = (lo - o) / dd
        t2 = (hi - o) / dd
        tmin = np.minimum(t1, t2).max(axis=1)
        tmax = np.maximum(t1, t2).min(axis=1)
        hit = (tmax >= np.maximum(tmin, 1e-6))
        t = np.where(tmin > 1e-6, tmin, tmax)          # started inside: leave by the far face (not used for solids)
        t = np.where(tmin > 1e-6, tmin, np.inf)
        upd = hit & (t < best_t)
        best_t[upd] = t[upd]
        best_i[upd] = i
    return best_i, best_t


def rays(cfg, step=0.5, dmax=0.0, lim=None, nd=12):
    """Rays of the pivot model that pass every aperture: position at z 120 (below all glass) and slope."""
    ap, glass = R.CFG[cfg]["ap"], R.CFG[cfg]["glass"]
    g = np.arange(-150, 150 + step / 2, step)
    FX, FY = np.meshgrid(AX[0] + g, AX[1] + g)
    Fp = np.stack([FX.ravel(), FY.ravel()], axis=1)
    if lim is not None:
        m = (np.abs(Fp[:, 0] - AX[0]) <= R.F * lim[0]) & (np.abs(Fp[:, 1] - AX[1]) <= R.F * lim[1])
        Fp = Fp[m]
    deltas = [(0.0, 0.0)]
    if dmax > 0:
        for rr in (0.5, 1.0):
            deltas += [(rr * dmax * math.cos(2 * math.pi * k / nd), rr * dmax * math.sin(2 * math.pi * k / nd)) for k in range(nd)]
    P0, S, FF = [], [], []
    for dl in deltas:
        s = (AX - Fp) / R.PIV_AIR + np.array(dl)
        s2 = (s ** 2).sum(axis=1)
        gf = R.gfac(s2)
        ok = np.ones(len(Fp), bool)
        for n_, c, r, z0, z1 in ap:
            for z in {z0, z1}:
                red = sum(R.glass_above(z, glass)) * gf
                h = R.PIV_AIR - ((R.Z_PIV - z) - red)
                p = Fp + s * h[:, None]
                ok &= ((p - np.array(c)) ** 2).sum(axis=1) <= r * r
        h120 = R.PIV_AIR - (R.Z_PIV - 120.0 - sum(b - a for a, b in glass) * gf)
        p120 = Fp + s * h120[:, None]
        P0.append(p120[ok]); S.append(s[ok]); FF.append(Fp[ok])
    return np.vstack(P0), np.vstack(S), np.vstack(FF)


def run(cfg, hx, dmax=0.0, lim=None, step=0.5, label=""):
    boxes = scene(hx)
    n_down = next(i for i, b in enumerate(boxes) if b[0].startswith("body flange"))
    p120, s, Fp = rays(cfg, step, dmax, lim)
    o = np.column_stack([p120, np.full(len(p120), 120.0)])
    d = np.column_stack([-s, -np.ones(len(s))])           # descending: dp/dz = s
    idx, t = cast(o, d, boxes[:n_down])
    hitp = o + d * t[:, None]
    print(f"\n### {cfg} | hopper at x {hx:g} | {label} | {len(o)} rays")
    names = {}
    for i in np.unique(idx):
        m = idx == i
        nm = boxes[i][0] + " [" + boxes[i][1] + "]"
        q = hitp[m]
        e = names.setdefault(nm, [0, [np.inf] * 3, [-np.inf] * 3, 0.0])
        e[0] += int(m.sum())
        e[1] = list(np.minimum(e[1], q.min(axis=0)))
        e[2] = list(np.maximum(e[2], q.max(axis=0)))
        e[3] = max(e[3], float(np.hypot(q[:, 0] - AX[0], q[:, 1] - AX[1]).max()))
    for nm, e in sorted(names.items(), key=lambda kv: -kv[1][0]):
        print(f"  {nm:70s} {100 * e[0] / len(o):6.2f} %  x {e[1][0]:7.1f}..{e[2][0]:7.1f}  y {e[1][1]:7.1f}..{e[2][1]:7.1f}  "
              f"z {e[1][2]:6.1f}..{e[2][2]:6.1f}  r_axis max {e[3]:6.1f}")
    # overflow slot
    ib = [i for i, b in enumerate(boxes) if b[0].endswith("right") and b[0].startswith("well block")][0]
    m = (idx == ib) & (hitp[:, 0] > 58) & (hitp[:, 0] < 63) & (hitp[:, 1] > -20) & (hitp[:, 1] < 37) & (hitp[:, 2] > -0.01)
    print(f"  (of the block's right end: {100 * m.sum() / len(o):.2f} % enter the 5 mm overflow slot: slot wall or MK-30 cup, 6061)")
    # mirror reflection off the bare deck
    idk = [i for i, b in enumerate(boxes) if b[0].startswith("deck MK-01")][0]
    m = (idx == idk) & (np.abs(hitp[:, 2] - DECK) < 1e-6)
    if m.sum() == 0:
        print("  no ray lands on the bare deck top")
        return
    D, sd = hitp[m], s[m]
    print(f"  bare deck top hit: {100 * m.sum() / len(o):.2f} % of rays; x {D[:, 0].min():.1f}..{D[:, 0].max():.1f}, y {D[:, 1].min():.1f}..{D[:, 1].max():.1f}")
    o2 = D.copy()
    d2 = np.column_stack([-sd, np.ones(len(sd))])           # reflected, rising: dp/dz = -s
    i2, t2 = cast(o2, d2, boxes)
    hp2 = o2 + d2 * t2[:, None]
    # round parts under the lid, checked analytically
    has_holder = any(a[0].startswith("cover-slide") for a in R.CFG[cfg]["ap"])
    has_clamp = any(a[0].startswith("inner clamp") for a in R.CFG[cfg]["ap"])
    lab = np.array([boxes[i][0] + " [" + boxes[i][1] + "]" for i in i2], dtype=object)
    zc = np.full(len(D), np.inf)
    if has_holder:
        zh = R.CS_Z - 4.5
        ph = D[:, :2] - sd * (zh - DECK)
        rh = np.hypot(ph[:, 0] - R.CS_C[0], ph[:, 1] - R.CS_C[1])
        before = hp2[:, 2] > zh
        m1 = before & (rh <= 46.0)
        m2 = before & (rh > 46.0) & (rh <= 60.0)
        lab[m1] = "back up through the holder's opening (onto the cover slide / window) [glass]"
        lab[m2] = "cover-slide holder underside [6061]"
        hp2[m1 | m2] = np.column_stack([ph, np.full(len(ph), zh)])[m1 | m2]
    if has_clamp:
        zk = ROOF_IN - 6.0
        pk = D[:, :2] - sd * (zk - DECK)
        rk = np.hypot(pk[:, 0] - R.WIN_C[0], pk[:, 1] - R.WIN_C[1])
        before = hp2[:, 2] > zk
        if has_holder:
            before &= ~np.isin(lab, ["back up through the holder's opening (onto the cover slide / window) [glass]", "cover-slide holder underside [6061]"])
        m1 = before & (rk <= 45.0)
        m2 = before & (rk > 45.0) & (rk <= 60.0)
        lab[m1] = "back up through the clamp ring's opening (window / beam tube) [glass]"
        lab[m2] = "inner clamp ring underside [6061]"
        hp2[m1 | m2] = np.column_stack([pk, np.full(len(pk), zk)])[m1 | m2]
    dwin = np.hypot(hp2[:, 0] - R.WIN_C[0], hp2[:, 1] - R.WIN_C[1])
    print("  mirror reflection off the bare deck lands on:")
    for nm in sorted(set(lab), key=lambda k: -(lab == k).sum()):
        k = lab == nm
        L = (0.0 - DECK) + (hp2[k, 2] - DECK)                      # axial path past the focus
        print(f"    {nm:78s} {100 * k.sum() / len(lab):6.2f} %  x {hp2[k, 0].min():7.1f}..{hp2[k, 0].max():7.1f}  y {hp2[k, 1].min():7.1f}..{hp2[k, 1].max():7.1f}"
              f"  z {hp2[k, 2].min():6.1f}..{hp2[k, 2].max():6.1f}  from window center {dwin[k].min():6.1f}..{dwin[k].max():6.1f}"
              f"  1/e2 dia {R.D_BEAM * L.min() / R.F:4.2f}..{R.D_BEAM * L.max() / R.F:4.2f} mm")


if __name__ == "__main__":
    DW2 = 2 * (R.D_BEAM / 2) / R.F
    for cfg in list(R.CFG)[:3]:
        for hx in (76.5, -64.0):
            run(cfg, hx, label="chief ray, unlimited deflection")
        run(cfg, 76.5, lim=(0.35, 0.35), label="chief ray, head +-0.35 rad")
        run(cfg, 76.5, dmax=DW2, step=1.0, label="to 2w, unlimited deflection")
    # the deck with nothing on it (S1/S2-like): where would a mirror reflection go, at most
    print("\n### bare-deck bound with nothing on the deck (no block, nozzle, stage): reflection at the lid-underside height")
    for cfg in list(R.CFG)[:3]:
        for lab, kw in (("chief, unlimited", {}), ("chief, +-0.35 rad", dict(lim=(0.35, 0.35))), ("2w, unlimited", dict(dmax=DW2, step=1.0))):
            p120, s, Fp = rays(cfg, kw.get("step", 0.5), kw.get("dmax", 0.0), kw.get("lim"))
            D = p120 + s * (DECK - 120.0)
            inside = (D[:, 0] > R.DECK_XY[0]) & (D[:, 0] < R.DECK_XY[1]) & (D[:, 1] > R.DECK_XY[2]) & (D[:, 1] < R.DECK_XY[3])
            Lid = D - s * (ROOF_IN - DECK)
            dw = np.hypot(Lid[:, 0] - R.WIN_C[0], Lid[:, 1] - R.WIN_C[1])
            k = int(np.argmax(dw))
            rdeck = np.hypot(D[:, 0] - AX[0], D[:, 1] - AX[1])
            print(f"  {cfg} | {lab}: all on the deck outline: {bool(inside.all())}; deck landing r_axis max {rdeck.max():.1f}; "
                  f"lid-height landing x {Lid[:, 0].min():.1f}..{Lid[:, 0].max():.1f}, y {Lid[:, 1].min():.1f}..{Lid[:, 1].max():.1f}; "
                  f"farthest from the window center {dw.max():.1f} at ({Lid[k, 0]:.1f}, {Lid[k, 1]:.1f}); "
                  f"1/e2 dia there {R.D_BEAM * ((0 - DECK) + (ROOF_IN - DECK)) / R.F:.2f} mm")
