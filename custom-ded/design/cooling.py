"""CuDED-1 cooling: heat loads, the brazed-plate heat exchanger on CB 154's building chilled water, flows, approach.

Run:  python custom-ded/design/cooling.py      (standard library only, about 2 s)
Writes out/cooling-sizing.md and out/cooling-sizing.json next to this file.

The heat-exchanger model (water properties, Kumar's chevron-plate correlations, e-NTU) is copied from the desktop
LPBF's `desktop-lpbf/fast-track/cooling/cooling.py` (branch claude/desktop-lpbf-fast-track, issue 411, PR 417), with
the same plate geometry estimates for the Duda Energy B3-12A. Only the loads, set points and plate counts differ.
Every input has a source or says "estimate".
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"

# ---- water properties (IAPWS-IF97 at 1 bar, interpolated; copied from the LPBF cooling.py) ----
_T = [0, 5, 10, 15, 20, 25, 30, 35, 40]
_RHO = [999.8, 1000.0, 999.7, 999.1, 998.2, 997.0, 995.6, 994.0, 992.2]
_MU = [1.792e-3, 1.519e-3, 1.307e-3, 1.138e-3, 1.002e-3, 0.890e-3, 0.797e-3, 0.719e-3, 0.653e-3]
_K = [0.561, 0.571, 0.580, 0.589, 0.598, 0.607, 0.615, 0.623, 0.631]
_CP = [4219, 4205, 4195, 4189, 4184, 4181, 4180, 4179, 4179]


def _interp(t, ys):
    t = min(max(t, _T[0]), _T[-1])
    for i in range(len(_T) - 1):
        if _T[i] <= t <= _T[i + 1]:
            f = (t - _T[i]) / (_T[i + 1] - _T[i])
            return ys[i] + f * (ys[i + 1] - ys[i])
    return ys[-1]


def water(t):
    rho, mu, k, cp = (_interp(t, y) for y in (_RHO, _MU, _K, _CP))
    return dict(rho=rho, mu=mu, k=k, cp=cp, pr=cp * mu / k)


def lpm_to_kgs(lpm, t=20.0):
    return lpm / 60e3 * water(t)["rho"]


def dew_point(t, rh):
    a, b = 17.625, 243.04
    g = math.log(rh / 100.0) + a * t / (b + t)
    return b * g / (a - g)


# ---- 1. heat loads to water (W), 1 kW water-cooled laser ----
P_LASER = 1000
LOADS = [
    # key, label, typical W, design W, flow L/min, basis
    dict(key="laser", label="Laser cabinet (1 kW, water-cooled)", typ=2000, design=3000, lpm=10.0,
         basis="typical: JPT YDFLC-1000 maximum draw 3,000 W less 1,000 W of light (en.jptoe.com CW rack page); "
               "design: Raycus asks for cooling capability equal to the maximum draw (RFL-C guide table 5: >3,000 W "
               "for 3,750 W at 750 W), flow 8 L/min minimum at 750 W (table 5); 10 L/min at 1 kW is an estimate"),
    dict(key="qbh", label="QBH connector (own branch, under 2 bar, DI water)", typ=100, design=400, lpm=0.8,
         basis="design: Raycus 'cooling capability higher than 400 W, minimum flow 0.5 L/min, under 2 bar, "
               "de-ionized water' (RFL-C guide p. 18); typical is an estimate"),
    dict(key="head", label="Head optics: collimator, focus lens, protective window holder", typ=50, design=150,
         lpm=2.0, basis="estimate: 0.1-0.5 % absorbed per lens, 1-3 % in a clean window and up to 10 % in a "
                        "spattered one (100 W at 1 kW)"),
    dict(key="nozzle", label="Powder nozzle (sees the melt pool)", typ=150, design=400, lpm=1.5,
         basis="estimate: a CuNi/NAB pool reflects 50-70 % of the light at 1,070 nm; the nozzle cone intercepts "
               "about half of a diffuse return at a 12 mm stand-off, and a copper nozzle absorbs 10-30 % of what it "
               "intercepts; plus 50-100 W of thermal radiation from the pool and the hot wall"),
    dict(key="base", label="Water-cooled plate under the heater insulation (protects the XY stage)", typ=150,
         design=300, lpm=1.0, basis="estimate: heater conduction loss (48 W at 400 C, power_budget.py) plus the "
                                    "part's absorbed laser power that conducts down when the heater is off"),
]
DUMP = dict(key="dump", label="Beam dump / power meter during power checks", design=1000, lpm=3.0,
            basis="a 1 kW dump absorbs the full beam during a power check; while it does, the nozzle and head loads "
                  "fall to near zero (estimate)")

# ---- 2. set points and building water ----
LOOP_SET = dict(raycus_winter=25.0, ipg_typ=22.0)     # Raycus guide p. 18: 25 +/- 0.5 C (ambient < 30 C), 29 in summer;
                                                       # IPG YLR: 21-25 C, always above the dew point (LPBF cooling README)
BCHW_T_SUPPLY = (5.5, 7.0, 10.0)                       # C, campus-typical (LPBF cooling.py: Texas A&M, NC State, Arizona
                                                       # standards); BYU's figure is not public (Facilities question 2)
BCHW_LPM_CAP = 8.0                                     # L/min: the LPBF loop caps its draw at 8 L/min with a globe valve;
                                                       # here the same cap is checked first
ATOMIZER = dict(q_w=10_000, lpm=15.0)                  # cb154-facility.md on the LPBF branch

# ---- 3. brazed-plate heat exchanger (Duda Energy B3-12A geometry estimates, copied from the LPBF) ----
BPHE = dict(name="Duda Energy B3-12A", area_per_plate=0.012, width=0.063, gap=0.0020, phi=1.17, beta=60,
            t_plate=0.0004, k_plate=16.0, port_d=0.016, r_foul=(0.00005, 0.00002))
KUMAR_60 = dict(nu=[(20, 0.562, 0.326), (400, 0.306, 0.529), (1e9, 0.108, 0.703)],
                f=[(40, 24.0, 1.0), (400, 3.24, 0.457), (1e9, 0.760, 0.215)])


def _pick(table, re):
    for lim, c, n in table:
        if re <= lim:
            return c, n
    return table[-1][1:]


def bphe_side(m_dot, t_mean, n_ch, hx=BPHE):
    w = water(t_mean)
    dh = 2 * hx["gap"] / hx["phi"]
    a_ch = hx["gap"] * hx["width"]
    v = m_dot / n_ch / w["rho"] / a_ch
    re = w["rho"] * v * dh / w["mu"]
    ch, n = _pick(KUMAR_60["nu"], re)
    h = ch * re ** n * w["pr"] ** (1 / 3) * w["k"] / dh
    kp, m = _pick(KUMAR_60["f"], re)
    f = kp / re ** m
    l_eff = hx["area_per_plate"] / (hx["width"] * hx["phi"])
    dp_ch = 4 * f * (l_eff / dh) * w["rho"] * v ** 2 / 2
    v_port = m_dot / w["rho"] / (math.pi * hx["port_d"] ** 2 / 4)
    return dict(h=h, re=re, dp=dp_ch + 1.4 * w["rho"] * v_port ** 2 / 2)


def bphe_ua(m_p, t_p, m_s, t_s, n_plates, hx=BPHE):
    n_ch = n_plates - 1
    p = bphe_side(m_p, t_p, n_ch // 2, hx)
    s = bphe_side(m_s, t_s, n_ch - n_ch // 2, hx)
    u = 1.0 / (1 / p["h"] + hx["t_plate"] / hx["k_plate"] + 1 / s["h"] + sum(hx["r_foul"]))
    return dict(u=u, ua=u * (n_plates - 2) * hx["area_per_plate"], p=p, s=s)


def eps_cf(ntu, cr):
    if cr < 1e-9:
        return 1 - math.exp(-ntu)
    if abs(1 - cr) < 1e-6:
        return ntu / (1 + ntu)
    e = math.exp(-ntu * (1 - cr))
    return (1 - e) / (1 - cr * e)


def duty(m_p, tp_in, m_s, ts_in, n_plates, ua_factor=1.0):
    c_p, c_s = m_p * water(tp_in)["cp"], m_s * water(ts_in)["cp"]
    r = bphe_ua(m_p, tp_in + 4, m_s, ts_in - 1.5, n_plates)
    cmin, cmax = min(c_p, c_s), max(c_p, c_s)
    return eps_cf(r["ua"] * ua_factor / cmin, cmin / cmax) * cmin * (ts_in - tp_in), r


def building_flow(q, t_set, loop_lpm, tp_in, n_plates, ua_factor=1.0, lpm_max=40.0):
    """Building-water L/min that holds the loop's supply at t_set under load q (None if even lpm_max can't)."""
    m_s = lpm_to_kgs(loop_lpm, t_set)
    ts_in = t_set + q / (m_s * water(t_set)["cp"])
    if duty(lpm_to_kgs(lpm_max, tp_in), tp_in, m_s, ts_in, n_plates, ua_factor)[0] < q:
        return None
    lo, hi = 1e-3, lpm_max
    for _ in range(70):
        mid = 0.5 * (lo + hi)
        if duty(lpm_to_kgs(mid, tp_in), tp_in, m_s, ts_in, n_plates, ua_factor)[0] < q:
            lo = mid
        else:
            hi = mid
    m_p = lpm_to_kgs(hi, tp_in)
    _, r = duty(m_p, tp_in, m_s, ts_in, n_plates, ua_factor)
    tp_out = tp_in + q / (m_p * water(tp_in)["cp"])
    d1, d2 = ts_in - tp_out, t_set - tp_in
    lmtd = (d1 - d2) / math.log(d1 / d2) if abs(d1 - d2) > 1e-6 and d1 > 0 and d2 > 0 else d1
    return dict(lpm=hi, tp_out=tp_out, ts_in=ts_in, approach_k=t_set - tp_in, lmtd=lmtd, u=r["u"],
                dp_bldg_bar=r["p"]["dp"] / 1e5, dp_loop_bar=r["s"]["dp"] / 1e5)


def run():
    OUT.mkdir(exist_ok=True)
    typ = sum(l["typ"] for l in LOADS)
    design = sum(l["design"] for l in LOADS)
    check = LOADS[0]["design"] + LOADS[1]["design"] + DUMP["design"] + 50 + LOADS[4]["design"]
    loop_lpm = sum(l["lpm"] for l in LOADS)
    cases = [("typical deposition", typ), ("design (every load at its design value)", design),
             ("power check into the dump", check)]
    res = dict(loads=LOADS, dump=DUMP, typ_w=typ, design_w=design, check_w=check, loop_lpm=loop_lpm, sizing=[])
    L = ["# CuDED-1 cooling sizing (generated by `cooling.py`; do not edit by hand)\n"]
    L.append("## 1. Heat to water, 1 kW water-cooled laser\n")
    L.append("| Load | Typical, W | Design, W | Flow, L/min | Basis |")
    L.append("|---|---|---|---|---|")
    for l in LOADS:
        L.append(f"| {l['label']} | {l['typ']:,} | {l['design']:,} | {l['lpm']:.1f} | {l['basis']} |")
    L.append(f"| {DUMP['label']} | 0 | {DUMP['design']:,} (checks only) | {DUMP['lpm']:.1f} | {DUMP['basis']} |")
    L.append(f"| **Total** | **{typ:,}** | **{design:,}** (power check: {check:,}) | **{loop_lpm:.1f}** (+{DUMP['lpm']:.0f} "
             f"for the dump) | |\n")
    L.append("## 2. Heat exchanger and building water\n")
    L.append("Loop supply held at 25 C (Raycus's winter set point; IPG's 21-25 C window also holds) unless stated; "
             f"loop flow {loop_lpm:.1f} L/min. Building supply 5.5 / 7 / 10 C (campus-typical, assumed). "
             "**Approach** = loop supply minus building supply. 'UA x 0.5' halves the correlation's heat transfer "
             "as a check, as the LPBF sizing did.\n")
    L.append("| Case | Duty, W | Plates | Building supply, C | UA factor | Building flow, L/min | Building return, C | "
             "Loop return, C | Approach, K | LMTD, K | dp building / loop, bar |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for name, q in cases:
        for n in (30, 40, 60):
            for tp in BCHW_T_SUPPLY:
                for uaf in (1.0, 0.5):
                    if uaf == 0.5 and tp != 7.0:
                        continue
                    r = building_flow(q, LOOP_SET["raycus_winter"], loop_lpm, tp, n, uaf)
                    res["sizing"].append(dict(case=name, q=q, plates=n, t_bldg=tp, ua_factor=uaf, r=r))
                    if r is None:
                        L.append(f"| {name} | {q:,} | {n} | {tp} | {uaf} | over 40 | | | | | |")
                        continue
                    L.append(f"| {name} | {q:,} | {n} | {tp} | {uaf} | {r['lpm']:.1f} | {r['tp_out']:.1f} | "
                             f"{r['ts_in']:.1f} | {r['approach_k']:.1f} | {r['lmtd']:.1f} | "
                             f"{r['dp_bldg_bar']:.3f} / {r['dp_loop_bar']:.3f} |")
    # warmest building supply that still holds 25 C with 8 L/min at the design duty, 40 and 60 plates
    L.append("")
    for n in (40, 60):
        lo, hi = 0.0, 24.9
        for _ in range(50):
            mid = 0.5 * (lo + hi)
            if building_flow(design, LOOP_SET["raycus_winter"], loop_lpm, mid, n, 1.0, BCHW_LPM_CAP) is None:
                hi = mid
            else:
                lo = mid
        res[f"max_supply_{n}"] = lo
        L.append(f"- Warmest building supply that still holds 25 C at the design duty with the draw capped at "
                 f"{BCHW_LPM_CAP:.0f} L/min, {n} plates: **{lo:.1f} C**.")
    q_ipg = design - LOADS[0]["design"] + 2000
    r22 = building_flow(q_ipg, LOOP_SET["ipg_typ"], loop_lpm, 7.0, 60, 1.0)
    res["ipg_22"] = r22
    L.append(f"- IPG-class laser held at 22 C instead ({q_ipg:,} W design, laser 2,000 W): 60 plates need "
             f"{r22['lpm']:.1f} L/min of 7 C water (return {r22['tp_out']:.1f} C).")
    share = building_flow(typ, 25.0, loop_lpm, 7.0, 60)["lpm"]
    L.append(f"- Typical deposition takes {share:.1f} L/min of 7 C water with 60 plates: {100 * share / ATOMIZER['lpm']:.0f} % "
             f"of the atomizer's 15 L/min, and adds {100 * typ / ATOMIZER['q_w']:.0f} % of its 10 kW to the plant.")
    vol_l = 18.9 * 0.8 + 3.0
    rate = design / (vol_l * 4180) * 60
    L.append(f"- Ride-through: the {vol_l:.0f} L loop (5 gal tank at 80 % plus about 3 L in hoses, laser and head; "
             f"estimate) warms {rate:.1f} K/min at the design duty, so a high-temperature trip 1.5 K above the set "
             f"point stops the laser {1.5 / rate * 60:.0f} s after the building water stops.")
    L.append("\n## 3. Dew point (Magnus formula)\n")
    L.append("| Room | 50 % RH | 60 % RH | 70 % RH |")
    L.append("|---|---|---|---|")
    for t in (22, 24, 26):
        L.append(f"| {t} C | {dew_point(t, 50):.1f} C | {dew_point(t, 60):.1f} C | {dew_point(t, 70):.1f} C |")
    L.append("\nA loop at 25 C is at least 4.9 K above the dew point in a 26 C, 70 % RH room; at IPG's 22 C it is "
             "1.9 K above, so the arming check (refuse to arm within 2 K of the dew point) matters more there.")
    (OUT / "cooling-sizing.md").write_text("\n".join(L) + "\n")
    (OUT / "cooling-sizing.json").write_text(json.dumps(res, indent=1, default=str))
    print("\n".join(L))


if __name__ == "__main__":
    run()
