"""Fast-track cooling: CB 154's building chilled water through a secondary loop, or a chiller (issue #411, 2026-12-12).

Sterling (issue 411): "We have building chilled water for the atomizer and might be able to divert some of that instead
of buying a chiller." This script backs the numbers in README.md:

1. Heat loads: what needs water in each configuration (FT-0, FT-1, FT-1T3 and FT-1V with L1, as parts.csv lists them;
   the 120 V air-cooled option L1v1; the 400-500 W water-cooled lasers), with each maker's heat load, flow, inlet
   temperature, pressure limit and water quality.
2. The secondary loop's sizing: the brazed-plate heat exchanger (chevron-plate correlations, e-NTU), the primary flow it
   draws from the building and the control valve's Kv, the secondary pump against the loop's pressure drops, the dew
   point margin, insulation on the cold lines, and how long the loop rides through a loss of building water.
3. The comparison with a chiller for each configuration: cost, lead time, circuits, heat into the room, noise.

    python desktop-lpbf/fast-track/cooling/cooling.py        # writes out/*.md, out/*.csv, out/sizing.json
    python desktop-lpbf/fast-track/cooling/cooling.py plots  # also img/*.png (needs matplotlib)

Every input is a named constant with its source, or the word "estimate". Nothing here is measured. Prices are as read
on the date given and rounded to the nearest $500 in prose (README.md).
"""
from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
IMG = HERE / "img"
ROUND_TO = 500

# --------------------------------------------------------------------------------------------------------------------
# 0. Water properties (IAPWS-IF97 values at 1 bar, interpolated; good to ~1 % over 0-40 C)
# --------------------------------------------------------------------------------------------------------------------
_T = [0, 5, 10, 15, 20, 25, 30, 35, 40]
_RHO = [999.8, 1000.0, 999.7, 999.1, 998.2, 997.0, 995.6, 994.0, 992.2]          # kg/m3
_MU = [1.792e-3, 1.519e-3, 1.307e-3, 1.138e-3, 1.002e-3, 0.890e-3, 0.797e-3, 0.719e-3, 0.653e-3]   # Pa s
_K = [0.561, 0.571, 0.580, 0.589, 0.598, 0.607, 0.615, 0.623, 0.631]               # W/m K
_CP = [4219, 4205, 4195, 4189, 4184, 4181, 4180, 4179, 4179]                        # J/kg K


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


# --------------------------------------------------------------------------------------------------------------------
# 1. What needs water, by maker (every figure with its source)
# --------------------------------------------------------------------------------------------------------------------
SRC = dict(
    ipg500wc="https://sbgysfw.sysc.tsinghua.edu.cn/tsinghua.war/tsinghua.api/file/d88d332569db465e91cdf90bfba95fd5",
    ipg_guide="http://docshare04.docshare.tips/files/25907/259076862.pdf",
    ipg_sm_brochure="https://www.laser-concierge.com/productsearch/welding/IPG/img/YLR_SM/IPG_YLR_SM.pdf",
    ipg_ds="https://cdn.ipgphotonics.com/6f98cba1-ae50-4feb-8635-b10901309bcd/IPG_YLR-Series_DS_EN_LTR.pdf",
    ipg1000k="https://chelyabinsk.rustan.ru/sites/default/files/instructions/ylr-1000-k-specification-g22-29704-rev01.pdf",
    hurryscan="https://photonics.laser2000.co.uk/wp-content/uploads/2021/08/06_hurrySCAN_scan-head-series.pdf",
    eksma="https://eksmaoptics.com/optical-systems/beam-dumps/water-cooled-beam-dump-990-0820/",
    standa="https://standa.lt/products/catalog/lasers_laser_accessories?item=372",
    raycus="https://lenlasers.ru/upload/iblock/044/100W_750W-CW-fiber-laser-User-Guide.pdf",
    maxph="https://www.findlight.net/uploads/products/datasheet/MaxMFSC-500W-1000W-Single-Mode-Continous-Fiber-lasers.pdf",
    gw500w="https://www.gwlaser.tech/en/productCenter/productDetails?id=204",
    spi_r4="https://www.spilasers.com/wp-content/uploads/2015/03/redPOWER_R4_HS.pdf",
    coherent_col="https://www.coherent.com/content/dam/coherent/site/en/resources/datasheet/components-and-accessories/collimating-units-1030-1090nm-ds.pdf",
    teyu_cwfl500="https://www.teyuchiller.com/dual-channel-closed-loop-chiller-system-cwfl-500-for-fiber-laser_fl3",
    gophotonics_300ac="https://www.gophotonics.com/products/lasers/ipg-photonics/29-218-ylr-300-ac",
)

# Each device: heat to water (typical and upper bound, W), flow (L/min), inlet window (min, typ, max, C), pressure
# window (bar gauge at the inlet), the maker's water-quality rule, and where each figure comes from.
DEVICES = {
    "ylr500wc": dict(
        name="IPG YLR-500-WC (500 W, water-cooled)", parts="L1g", heat=1200, heat_hi=1700 - 500,
        flow=3.5, t_in=(21, 22, 25), p=(1.5, 3.5), dp_est=1.2,
        quality="tap or DI water; inlet always above the dew point",
        source=("IPG specification G22-15681 rev. 05 (2014-12-19) for the YLR-500-WC-Y14, p. 2: 'Method: Tap or "
                "DI-water'; 'Water Temperature *always above dew point' 21 / 22 / 25 C; 'Water Pressure' 1.5-3.5 bar; "
                "'Water Flow' 3.5 l/min; 'Chiller Cooling Capacity' 1.2 kW; 'Maximum Power Consumption' 1500 typ, "
                "1700 max W"), url=SRC["ipg500wc"]),
    "ylr400wc": dict(
        name="IPG YLR-400-WC (400 W, water-cooled; three on eBay, L1h; a new one, L1i)", parts="L1h, L1i",
        heat=1200, heat_hi=1600 - 400, flow=3.5, t_in=(21, 22, 25), p=(1.5, 3.5), dp_est=1.2,
        quality="as the YLR-500-WC (no sheet of its own found)",
        source=("no sheet found; the YLR-500-WC sheet is the nearest (same chassis family). The 2020 unit's label: "
                "200-240 VAC, 1,600 VA (parts.csv L1h). The YLR-1000-K sheet gives the same water quality, "
                "temperature and pressure at 8 L/min"), url=SRC["ipg1000k"]),
    "ylr400smeos": dict(
        name="IPG YLR-400-SM-EOS (400 W, L1 and L1d; 6U, water in/out on the back)", parts="L1, L1d",
        heat=1000, heat_hi=1600, flow=3.5, t_in=(21, 22, 25), p=(1.5, 3.5), dp_est=1.2,
        quality="not published for this model: plan for the YLR-500-WC's (tap or DI)",
        source=("no sheet found. The Houston unit's label (parts.csv L1d): water in and out at 3.5 bar, 200-240 VAC "
                "10 A. IPG's YLR-SM brochure: 'Cooling Water Temperature Range 20-30 C'. Heat: the power budget's "
                "1.4 kW typical input at 400 W out (control/power-budget.csv) less the beam, 1.0 kW; upper bound "
                "2.0 kW input at 10 A, 200 V less 0.4 kW"), url=SRC["ipg_sm_brochure"]),
    "spi400": dict(
        name="SPI redPOWER R4 / HS 400 W (water-cooled; L1j, L1f)", parts="L1f, L1j",
        heat=1300, heat_hi=1600, flow=4.0, t_in=(15, 22, 35), p=(1.0, 4.0), dp_est=1.0,
        quality="SPI's R4 manual was not read; a summary of SPI's PRISM manual says DI water is not permitted "
                "(unverified): use distilled water with an inhibitor",
        source=("SPI's R4/HS sheet and manual were not readable from the runner (404 or a block page). Heat, flow, "
                "temperature and pressure here are estimates from the IPG figures and the unverified PRISM summary "
                "(15-35 C, 0.5-2 L/min per kW, 100 um filter)"), url=SRC["spi_r4"]),
    "raycus500": dict(
        name="Raycus RFL-C500 (PRC; 500 W, water-cooled; for scale only, decisions.md item 3)", parts="L1p3, L1p8",
        heat=2000, heat_hi=2000, flow=8.0, t_in=(24.5, 25, 29.5), p=(1.0, 7.0), dp_est=1.0,
        quality="purified water with about 10 % alcohol, filtered; its QBH head: 0.5 L/min, < 2 bar, deionized water",
        source=("Raycus RFL-C series user guide (100-750 W), PDF p. 18: 'Cooling Capability W ... >2000' for the 500 W "
                "column; 'Minimum Flow L/min 8'; 'Maximum Pressure Bar 7'; summer 29 +- 0.5 C, winter 25 +- 0.5 C; "
                "'Purified water should be used ... add alcohol about 10%'"), url=SRC["raycus"]),
    "ylr300ac": dict(
        name="IPG YLR-300-AC (300 W, air-cooled; the 120 V option L1v1)", parts="L1v1, L1v2",
        heat=0, heat_hi=0, flow=0.0, t_in=None, p=None, dp_est=0.0, heat_to_air=700, heat_to_air_hi=1000,
        quality="none (air-cooled)",
        source=("IPG data sheet 2/26: air-cooled 200 and 300 W YLRs take 100-240 VAC. Input 1,000 W (GoPhotonics): "
                "about 700 W of heat to the room at 300 W out, up to 1,000 W at idle-to-full"), url=SRC["ipg_ds"]),
    "hurryscan25": dict(
        name="SCANLAB hurrySCAN 25 (L3): entrance aperture, electronics and galvos", parts="L3",
        heat=60, heat_hi=190, flow=5.0, t_in=(15, 22, 35), p=(0.0, 4.0), dp_est=0.1,
        quality="not published (SCANLAB)",
        source=("SCANLAB hurrySCAN datasheet (2021, Laser 2000 copy), p. 2: the hurrySCAN 20, 25 and 30 'provide "
                "water-cooling connections for the entrance aperture, electronics and galvanometer scanners, along "
                "with air-cooling of the deflection mirrors'; p. 4: 'Typical water requirements 5 l/min at dp < 0.1 "
                "bar, p < 4 bar'; 'Operating temperature 25 C +- 10 C'; supply +-(15 + 1.5) V, max 6 A. Heat: the "
                "galvos' and electronics' share of up to 6 A x 33 V = 190 W (upper bound), about 60 W while marking "
                "(estimate), plus what the aperture clips (a few W when aligned). Inlet window: the operating range "
                "(estimate; no water temperature is published)"), url=SRC["hurryscan"]),
    "dump": dict(
        name="Beam dump for the power check (L9: EKSMA 990-0820 = Standa 10BDWC01-2)", parts="L9",
        heat=400, heat_hi=500, flow=2.0, t_in=(5, 22, 35), p=(0.0, 4.0), dp_est=0.3,
        quality="not published",
        source=("EKSMA: 'the dump is best suited for beams of up to 1 kW' (Standa: the same words). Flow and pressure "
                "are not published: L9's plan runs 1.43 L/min for a 4.0 K rise at 400 W (parts.csv L9); 2 L/min here. "
                "Used only for power checks (S2 and later checks), so its load is occasional"), url=SRC["eksma"]),
    "deck": dict(
        name="Water-cooled deck (option only; README section 3.5)", parts="-",
        heat=150, heat_hi=200, flow=1.5, t_in=(15, 22, 35), p=(0.0, 4.0), dp_est=0.2,
        quality="any (our part)",
        source=("README section 3.5: the box air rises 32-46 K in still air and 9-14 K with a fan, so the base design "
                "uses a fan; 'a water-cooled deck' is the fallback. Heat: FT-1T3's 108.5 W heater load at 200 C plus "
                "46-91 W of absorbed laser heat (estimate of what a deck would take)"), url=""),
}

# Configurations and what each needs water for. 'occasional' loads run only during power checks.
CONFIGS = [
    # #493: FT-1, FT-1T3 and FT-1V carry FT-0's L1, as parts.csv lists them (L1 in FT0, FT1 and FT1V; L1v1 at 0).
    # The air-cooled YLR-300-AC was the 120 V plan of 2026-12-11; it stays here as an option, not counted.
    dict(key="FT-0", laser="ylr400smeos", loads=["hurryscan25"], occasional=["dump"],
         note="as parts.csv lists FT-0: L1, the water-cooled YLR-400-SM-EOS; S2's and FT-0's power check "
              "puts the full beam into the dump"),
    dict(key="FT-1", laser="ylr400smeos", loads=["hurryscan25"], occasional=["dump"],
         note="as parts.csv lists FT-1: the same L1, kept from FT-0"),
    dict(key="FT-1T3", laser="ylr400smeos", loads=["hurryscan25"], occasional=["dump"],
         note="FT-1's default bed; its heaters and argon add no water load (section 3.5); a water-cooled deck "
              "would add 0.15-0.2 kW"),
    dict(key="FT-1V", laser="ylr400smeos", loads=["hurryscan25"], occasional=["dump"],
         note="the same optics in the vacuum cube; its rotary-vane or scroll pump is air-cooled"),
    dict(key="120 V option (L1v1)", laser="ylr300ac", loads=["hurryscan25"], occasional=["dump"],
         note="the 120 V plan (sourcing/2026-12-11-120v-lasers.md): YLR-300-AC, air-cooled, in place of L1 in any "
              "configuration; parts.csv doesn't count it"),
    dict(key="400-500 W water-cooled", laser="ylr500wc", loads=["hurryscan25"], occasional=["dump"],
         note="L1, L1d, L1g, L1h, L1i (IPG) and L1f, L1j (SPI), in any of FT-0, FT-1, FT-1T3 or FT-1V"),
]


def config_loads(cfg, laser_key=None):
    """Heat (W), flow (L/min), the tightest inlet window and pressure limit, for one configuration."""
    lk = laser_key or cfg["laser"]
    keys = ([lk] if DEVICES[lk]["flow"] > 0 else []) + cfg["loads"]
    occ = cfg["occasional"]
    q = sum(DEVICES[k]["heat"] for k in keys)
    q_hi = sum(DEVICES[k]["heat_hi"] for k in keys)
    f = sum(DEVICES[k]["flow"] for k in keys)
    q_peak = q_hi + sum(DEVICES[k]["heat_hi"] for k in occ)
    f_peak = f + sum(DEVICES[k]["flow"] for k in occ)
    wins = [DEVICES[k]["t_in"] for k in keys + occ if DEVICES[k]["t_in"]]
    t_lo = max(w[0] for w in wins)
    t_hi = min(w[2] for w in wins)
    p_max = min(DEVICES[k]["p"][1] for k in keys + occ if DEVICES[k]["p"])
    p_min = max(DEVICES[k]["p"][0] for k in keys + occ if DEVICES[k]["p"])
    air = DEVICES[lk].get("heat_to_air", 0)
    return dict(keys=keys, occ=occ, q=q, q_hi=q_hi, q_peak=q_peak, flow=f, flow_peak=f_peak,
                t_lo=t_lo, t_hi=t_hi, p_min=p_min, p_max=p_max, laser_air=air)


# --------------------------------------------------------------------------------------------------------------------
# 2. The building's chilled water and the room (assumptions until Facilities answers day0/chilled-water-questions.md)
# --------------------------------------------------------------------------------------------------------------------
BCHW_T_SUPPLY = (5.5, 7.0, 10.0)   # C: low, nominal, high. Campus loops run 42-47 F (5.6-8.3 C): Texas A&M 43-47 F,
                                   # NC State 42 F year-round, Arizona 44 F with a 16 F rise (their design standards,
                                   # found 2026-12-12). BYU's figure isn't public (pf.byu.edu returned 403): Facilities
                                   # question 2. 10 C covers a winter reset (estimate)
BCHW_DP_TAP = (0.3, 0.7, 1.5)      # bar, supply minus return at the atomizer's tap (estimate; question 3)
BCHW_P_STATIC = (4.0, 5.0)         # bar: what the atomizer needs at its heat exchanger (day0/cb154-facility.md)
ATOMIZER_Q_W = 10_000              # W: the induction module (cb154-facility.md; its generator display reads 10.0 kW max)
ATOMIZER_LPM = 15.0                # L/min of building water (cb154-facility.md)

ROOM_T = (20.0, 22.0, 24.0, 26.0)  # C (estimate)
ROOM_RH = (20, 30, 40, 50, 60, 70) # %: the atomizer's maker asks for at most 70 % RH (cb154-facility.md)
ENCLOSURE_CFM = (337, 391)         # the enclosure's dehumidifier (cb154-facility.md)
AIR_RHO_PROVO = 1.0                # kg/m3 at ~1,400 m and 22 C (estimate: 101.3 kPa x exp(-1400/8400) = 86 kPa)


def dew_point(t, rh):
    """Magnus formula (Alduchov and Eskridge 1996 coefficients), C."""
    a, b = 17.625, 243.04
    g = math.log(rh / 100.0) + a * t / (b + t)
    return b * g / (a - g)


# --------------------------------------------------------------------------------------------------------------------
# 3. The brazed-plate heat exchanger: Duda Energy B3-12A (HX1220, 20 plates; HX1210 and HX1230 for comparison)
# --------------------------------------------------------------------------------------------------------------------
BPHE = dict(
    name="Duda Energy B3-12A",
    area_per_plate=0.012,     # m2: HX1220 is 0.24 m2 over 20 plates, HX1230 0.36 m2 over 30 (Duda's pages, 2026-12-12)
    width=0.063,              # m, flow width inside the gasket line: 73 mm plate less two 5 mm edges (estimate)
    gap=0.0020,               # m, channel gap (estimate: 2.0 mm is typical of small BPHEs)
    phi=1.17,                 # area enlargement of the corrugation (estimate)
    beta=60,                  # chevron angle, deg (estimate)
    t_plate=0.0004,           # m, stainless plate (estimate); #493: Duda's plates are 304, copper brazed, not 316
    k_plate=16.0,             # W/m K, austenitic stainless, 304 and 316 alike (estimate)
    port_d=0.016,             # m, port inner diameter for 3/4 in. connections (estimate)
    r_foul=(0.00005, 0.00002),# m2K/W: building side (treated, closed), secondary (distilled) (estimate, TEMA-class)
)
# Kumar (1984) chevron-plate correlations (as tabulated in Kakac and Liu, "Heat Exchangers", 2nd ed., Table 10.7):
# Nu = Ch Re^n Pr^(1/3) (mu/mu_w)^0.17 and Fanning f = Kp / Re^m, by chevron angle.
KUMAR_60 = dict(nu=[(20, 0.562, 0.326), (400, 0.306, 0.529), (1e9, 0.108, 0.703)],
                f=[(40, 24.0, 1.0), (400, 3.24, 0.457), (1e9, 0.760, 0.215)])


def _pick(table, re):
    for lim, c, n in table:
        if re <= lim:
            return c, n
    return table[-1][1:]


def bphe_side(m_dot, t_mean, n_ch, hx=BPHE):
    """Heat-transfer coefficient (W/m2K) and pressure drop (Pa) for one side carrying m_dot over n_ch channels."""
    w = water(t_mean)
    dh = 2 * hx["gap"] / hx["phi"]
    a_ch = hx["gap"] * hx["width"]
    v = m_dot / n_ch / w["rho"] / a_ch
    re = w["rho"] * v * dh / w["mu"]
    ch, n = _pick(KUMAR_60["nu"], re)
    nu = ch * re ** n * w["pr"] ** (1 / 3)
    h = nu * w["k"] / dh
    kp, m = _pick(KUMAR_60["f"], re)
    f = kp / re ** m
    l_eff = hx["area_per_plate"] / (hx["width"] * hx["phi"])
    dp_ch = 4 * f * (l_eff / dh) * w["rho"] * v ** 2 / 2
    v_port = m_dot / w["rho"] / (math.pi * hx["port_d"] ** 2 / 4)
    dp_port = 1.4 * w["rho"] * v_port ** 2 / 2       # Shah and Focke's 1.4 velocity heads for both ports
    return dict(h=h, re=re, v=v, dp=dp_ch + dp_port)


def bphe_ua(m_p, t_p, m_s, t_s, n_plates, hx=BPHE):
    n_ch_total = n_plates - 1
    n_p, n_s = n_ch_total // 2, n_ch_total - n_ch_total // 2
    p = bphe_side(m_p, t_p, n_p, hx)
    s = bphe_side(m_s, t_s, n_s, hx)
    u = 1.0 / (1 / p["h"] + hx["t_plate"] / hx["k_plate"] + 1 / s["h"] + sum(hx["r_foul"]))
    area = (n_plates - 2) * hx["area_per_plate"]
    return dict(u=u, area=area, ua=u * area, side_p=p, side_s=s)


def eps_counterflow(ntu, cr):
    if cr < 1e-9:
        return 1 - math.exp(-ntu)
    if abs(1 - cr) < 1e-6:
        return ntu / (1 + ntu)
    e = math.exp(-ntu * (1 - cr))
    return (1 - e) / (1 - cr * e)


def bphe_duty(m_p, tp_in, m_s, ts_in, n_plates, ua_factor=1.0):
    """Heat moved (W) with the building water m_p (kg/s) at tp_in and the loop's return m_s at ts_in."""
    cp_p = water(tp_in)["cp"]
    cp_s = water(ts_in)["cp"]
    c_p, c_s = m_p * cp_p, m_s * cp_s
    r = bphe_ua(m_p, tp_in + 4, m_s, ts_in - 1.5, n_plates)
    ua = r["ua"] * ua_factor
    cmin, cmax = min(c_p, c_s), max(c_p, c_s)
    eps = eps_counterflow(ua / cmin, cmin / cmax)
    return eps * cmin * (ts_in - tp_in), r


def primary_flow_needed(q, t_set, m_s, tp_in, n_plates, ua_factor=1.0, lpm_max=30.0):
    """Building-water flow (L/min) that holds the loop's supply at t_set with load q, or None if it can't."""
    ts_in = t_set + q / (m_s * water(t_set)["cp"])
    lo, hi = 1e-4, lpm_max
    if bphe_duty(lpm_to_kgs(hi, tp_in), tp_in, m_s, ts_in, n_plates, ua_factor)[0] < q:
        return None
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if bphe_duty(lpm_to_kgs(mid, tp_in), tp_in, m_s, ts_in, n_plates, ua_factor)[0] < q:
            lo = mid
        else:
            hi = mid
    m_p = lpm_to_kgs(hi, tp_in)
    q_, r = bphe_duty(m_p, tp_in, m_s, ts_in, n_plates, ua_factor)
    tp_out = tp_in + q / (m_p * water(tp_in)["cp"])
    return dict(lpm=hi, tp_out=tp_out, ts_in=ts_in, u=r["u"], ua=r["ua"] * ua_factor, dp_p=r["side_p"]["dp"],
                dp_s=r["side_s"]["dp"], re_p=r["side_p"]["re"], re_s=r["side_s"]["re"])


def max_supply_temp(q, t_set, m_s, n_plates, lpm_max, ua_factor=1.0):
    """The warmest building supply (C) at which lpm_max of it still holds t_set at load q."""
    lo, hi = 0.0, t_set - 0.05
    if primary_flow_needed(q, t_set, m_s, lo, n_plates, ua_factor, lpm_max) is None:
        return None
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if primary_flow_needed(q, t_set, m_s, mid, n_plates, ua_factor, lpm_max) is None:
            hi = mid
        else:
            lo = mid
    return lo


# --------------------------------------------------------------------------------------------------------------------
# 4. Hydraulics: hoses, the control valve, the pump
# --------------------------------------------------------------------------------------------------------------------
def pipe_dp(lpm, d_in_m, length_m, t=20.0, k_fittings=0.0, rough=1.5e-6):
    """Darcy-Weisbach with Haaland's friction factor; k_fittings in velocity heads."""
    w = water(t)
    a = math.pi * d_in_m ** 2 / 4
    v = lpm / 60e3 / a
    if v <= 0:
        return 0.0, 0.0
    re = w["rho"] * v * d_in_m / w["mu"]
    if re < 2300:
        f = 64 / re
    else:
        f = (-1.8 * math.log10((rough / d_in_m / 3.7) ** 1.11 + 6.9 / re)) ** -2
    return (f * length_m / d_in_m + k_fittings) * w["rho"] * v ** 2 / 2, v


def kv_needed(lpm, dp_bar):
    return (lpm * 60 / 1000) / math.sqrt(max(dp_bar, 1e-6))


AVTA = dict(name="Danfoss AVTA 15, 0-30 C (003N2151)", kv=1.9, range_c=(0, 30), p_max_bar=16, dp_max_bar=10,
            source="Danfoss store page for 003N2151 (read 2026-12-12 by the parts research): Kv 1.9 m3/h, 0-30 C, "
                   "G 1/2, 16 bar, 10 bar max differential, opens on rising temperature, 2 m capillary")
AVTA10 = dict(name="Danfoss AVTA 10, 0-30 C", kv=1.4, source="Danfoss AVTA data sheet: AVTA 10 Kv 1.4 (estimate "
                                                              "until the sheet is read)")

# Lines. Building-side: tap at the atomizer's chilled-water valves to the skid beside the bench (route from the CAD,
# cad/ft_cooling.py; parametric). Secondary: skid to the laser and head, short.
PRIMARY_LINE = dict(d=0.0159, k=12.0)    # 3/4 in. PEX (15.9 mm ID, estimate) and 12 velocity heads of fittings
SECONDARY_HOSE = dict(d=0.0127, k=6.0)   # 1/2 in. ID hose
BRANCH_HOSE = dict(d=0.0095, k=4.0)      # 3/8 in. ID hose to each load
SECONDARY_RUN_M = 2.5                    # m each way, skid to the laser and the head (estimate; the CAD's layout)

FILTER_DP_BAR = 0.10      # 10 in. housing with a clean 5 um cartridge at ~10 L/min (estimate; manufacturers quote
                          # ~1 psi clean at 1-2 gpm for whole-house housings)
# Building-side parts in series with the control valve, as Kv (m3/h at 1 bar). All estimates from the class of part:
KV_BUILDING = dict(strainer=7.0,     # 3/4 in. Y-strainer, clean 20 mesh (parts-loop.csv W12)
                   solenoid=3.5,     # 1/2 in. semi-direct solenoid valve (W13)
                   globe=2.5,        # 1/2 in. globe valve left open as the flow cap (W14)
                   rotameter=3.0,    # rotameter with its valve open (W15)
                   check=6.0,        # 3/4 in. spring check valve (W16)
                   balls=20.0)       # four 3/4 in. full-port ball valves together
CONTROL_VALVE = dict(name="Belimo B209 (1/2 in., Cv 0.8)", kv=0.8 * 0.865)
# #493: the in-stock fallback for the solenoid (W13) is the pilot-operated ASCO 8210G002. It needs 5 psi across itself
# to open and stay open (ASCO's 8210 catalog page, 'Min.' column; its metric table rounds it to 0.3 bar), and at the
# design flow it would drop almost nothing on its own, so the tap has to give that 5 psi on top of the rest.
ASCO_MOPD_BAR = 5 * 0.0689476

# Pumps
PUMPS = {
    "procon190": dict(
        name="Procon 115B190F31XX rotary-vane pump (190 gph) on a 1/4 hp 115 V motor (Procon 803)",
        lpm_50psi=193 * 3.785 / 60, lpm_100psi=190 * 3.785 / 60, bhp_50psi=0.18, bhp_100psi=0.33,
        motor_hp=0.25, motor_w_in=(250, 400), amps_115=(3.5, 5.0),
        source="Procon catalog pp. 14 and 16 (1725 rpm, 70 F water): 193 gph and 0.18 bhp at 50 psi, 190 gph and "
               "0.33 bhp at 100 psi. Motor: Procon 803, 1/4 hp, 5.0 A at 115 V (Fresh Water Systems, 2026-12-12); "
               "input power at part load is an estimate"),
    "d5": dict(
        name="Xylem Laing D5 (24 V DC, 23 W)", curve=[(0, 3.9), (5, 3.6), (8, 3.1), (12, 2.4), (16, 1.5), (25, 0.0)],
        motor_w_in=(23, 23), amps_24=(1.0, 1.0),
        source="Laing D5 Vario/D5 Strong: max 3.9 m head, 1,500 L/h free flow, 23 W at 24 V (curve points here are "
               "a reading of the published curve: estimate)"),
}


def procon_lpm(p_bar):
    """Flow (L/min) of the 190 gph Procon at p_bar, from the catalog's two points (slip is linear in pressure)."""
    P = PUMPS["procon190"]
    p50, p100 = 50 / 14.504, 100 / 14.504
    slope = (P["lpm_100psi"] - P["lpm_50psi"]) / (p100 - p50)
    return P["lpm_50psi"] + slope * (p_bar - p50)


def procon_bhp(p_bar):
    P = PUMPS["procon190"]
    p50, p100 = 50 / 14.504, 100 / 14.504
    slope = (P["bhp_100psi"] - P["bhp_50psi"]) / (p100 - p50)
    return max(0.05, P["bhp_50psi"] + slope * (p_bar - p50))


def d5_head_bar(lpm):
    pts = PUMPS["d5"]["curve"]
    for (q0, h0), (q1, h1) in zip(pts, pts[1:]):
        if q0 <= lpm <= q1:
            return (h0 + (h1 - h0) * (lpm - q0) / (q1 - q0)) * 0.0981
    return 0.0


# --------------------------------------------------------------------------------------------------------------------
# 5. Insulation on the building-side lines
# --------------------------------------------------------------------------------------------------------------------
def surface_temp(t_fluid, t_air, d_pipe_out, t_ins, k_ins=0.036, h_out=7.0):
    """Outer surface temperature of an insulated pipe (C). Elastomeric foam k = 0.036 W/m K (Armaflex AP sheet,
    estimate); h_out = 7 W/m2K, still room air with radiation (estimate). The pipe wall and inside film are ignored."""
    r1 = d_pipe_out / 2
    r2 = r1 + t_ins
    if t_ins <= 0:
        return t_fluid
    r_ins = math.log(r2 / r1) / (2 * math.pi * k_ins)
    r_out = 1 / (h_out * 2 * math.pi * r2)
    q = (t_air - t_fluid) / (r_ins + r_out)
    return t_air - q * r_out


# --------------------------------------------------------------------------------------------------------------------
# 6. The run
# --------------------------------------------------------------------------------------------------------------------
LOOP_SET_C = 22.0              # the secondary supply's set point: IPG's typical (21-25 C)
LOOP_LO_TRIP_C = 20.5          # low-temperature trip: below IPG's 21 C minimum, and 4 K over a 70 % RH dew point
LOOP_HI_TRIP_C = 25.5          # high-temperature trip: just over IPG's 25 C maximum
RESERVOIR_L = 18.9             # 5 gal tank (parts-loop.csv W18), filled to ~80 %
LOOP_WATER_L = RESERVOIR_L * 0.8 + 1.5   # plus hoses, heat exchanger, laser and head (estimate)
DESIGN_Q_W = 2500              # the secondary loop's design duty for the water-cooled lasers (margin over the 2.2 kW peak)
N_PLATES = 40                  # Duda B3-12A plates (parts-loop.csv W1), chosen in section 3 of out/sizing.md


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    res = dict(devices=DEVICES, configs=[])

    # ---- 1. heat loads
    rows = []
    for c in CONFIGS:
        L = config_loads(c)
        res["configs"].append(dict(key=c["key"], **L))
        rows.append(dict(config=c["key"], laser=DEVICES[c["laser"]]["name"],
                         water_loads=" + ".join(DEVICES[k]["name"].split(" (")[0] for k in L["keys"]),
                         occasional=" + ".join(DEVICES[k]["name"].split(" (")[0] for k in L["occ"]),
                         heat_W=L["q"], heat_hi_W=L["q_hi"], peak_W=L["q_peak"], flow_lpm=L["flow"],
                         flow_peak_lpm=L["flow_peak"], inlet_window_C=f"{L['t_lo']:g}-{L['t_hi']:g}",
                         p_max_bar=L["p_max"], laser_heat_to_air_W=L["laser_air"], note=c["note"]))
    with open(OUT / "heat-loads.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    # ---- 2. dew point
    dp_rows = [dict(t_room=t, **{f"rh{rh}": round(dew_point(t, rh), 1) for rh in ROOM_RH}) for t in ROOM_T]
    worst_dp = dew_point(26.0, 70)
    res["dew_point"] = dict(table=dp_rows, worst=worst_dp, at_22_70=dew_point(22, 70), at_22_50=dew_point(22, 50))

    # ---- 3. heat exchanger and primary flow, for the design duties
    sizing = []
    cases = [("water-cooled laser, design", DESIGN_Q_W, 11.0), ("water-cooled laser, steady build", 1400, 8.5),
             ("air-cooled laser: head + dump", 600, 7.0), ("air-cooled laser: head only", 190, 5.0)]
    for label, q, lpm_s in cases:
        m_s = lpm_to_kgs(lpm_s, LOOP_SET_C)
        for n in (20, 30, 40, 50):
            for tp in BCHW_T_SUPPLY:
                r = primary_flow_needed(q, LOOP_SET_C, m_s, tp, n)
                r2 = primary_flow_needed(q, LOOP_SET_C, m_s, tp, n, ua_factor=0.5)
                sizing.append(dict(case=label, q_W=q, sec_lpm=lpm_s, plates=n, t_supply_C=tp,
                                   prim_lpm=None if r is None else round(r["lpm"], 2),
                                   prim_lpm_half_UA=None if r2 is None else round(r2["lpm"], 2),
                                   t_return_C=None if r is None else round(r["tp_out"], 1),
                                   loop_return_C=None if r is None else round(r["ts_in"], 1),
                                   U=None if r is None else round(r["u"]), UA=None if r is None else round(r["ua"]),
                                   re_p=None if r is None else round(r["re_p"]),
                                   re_s=None if r is None else round(r["re_s"]),
                                   dp_sec_bar=None if r is None else round(r["dp_s"] / 1e5, 3),
                                   dp_prim_bar=None if r is None else round(r["dp_p"] / 1e5, 3)))
    res["bphe"] = sizing
    with open(OUT / "bphe.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sizing[0]))
        w.writeheader()
        w.writerows(sizing)

    # warmest supply each case tolerates, at the flow the valve can pass with the lowest tap differential
    tmax = []
    for label, q, lpm_s in cases:
        m_s = lpm_to_kgs(lpm_s, LOOP_SET_C)
        for lim in (4.0, 8.0):  # building flow allowed
            t1 = max_supply_temp(q, LOOP_SET_C, m_s, N_PLATES, lim)
            t2 = max_supply_temp(q, LOOP_SET_C, m_s, N_PLATES, lim, ua_factor=0.5)
            tmax.append(dict(case=label, q_W=q, prim_lpm_max=lim, t_supply_max_C=None if t1 is None else round(t1, 1),
                             t_supply_max_half_UA_C=None if t2 is None else round(t2, 1)))
    res["t_supply_max"] = tmax

    # ---- 4. building side: valve, lines, atomizer
    route = route_length()
    prim = []
    asco = []
    design = primary_flow_needed(DESIGN_Q_W, LOOP_SET_C, lpm_to_kgs(11.0), BCHW_T_SUPPLY[1], N_PLATES)
    design_half = primary_flow_needed(DESIGN_Q_W, LOOP_SET_C, lpm_to_kgs(11.0), BCHW_T_SUPPLY[1], N_PLATES, 0.5)
    for label, d in (("correlation U", design), ("half U", design_half)):
        q_p = d["lpm"]
        q_m3h = q_p * 60 / 1000
        dp_line, v_line = pipe_dp(q_p, PRIMARY_LINE["d"], 2 * route["primary_m"], 10.0, PRIMARY_LINE["k"])
        dp_parts = sum((q_m3h / kv) ** 2 for kv in KV_BUILDING.values())
        dp_fixed = dp_line / 1e5 + d["dp_p"] / 1e5 + dp_parts
        dp_valve_open = (q_m3h / CONTROL_VALVE["kv"]) ** 2
        asco.append(dict(case=label, min_tap_bar=round(dp_fixed - (q_m3h / KV_BUILDING["solenoid"]) ** 2
                                                       + ASCO_MOPD_BAR + dp_valve_open, 3)))
        for dp_tap in BCHW_DP_TAP:
            dp_valve = dp_tap - dp_fixed
            kv = kv_needed(q_p, dp_valve) if dp_valve > 0 else float("inf")
            prim.append(dict(case=label, dp_tap_bar=dp_tap, prim_lpm=round(q_p, 2), line_m=round(2 * route["primary_m"], 1),
                             dp_line_bar=round(dp_line / 1e5, 3), v_line_ms=round(v_line, 2),
                             dp_bphe_bar=round(d["dp_p"] / 1e5, 3), dp_parts_bar=round(dp_parts, 3),
                             dp_valve_bar=round(dp_valve, 3), kv_needed=round(kv, 3),
                             valve_kv_pct=round(100 * kv / CONTROL_VALVE["kv"], 0) if kv < 99 else None,
                             min_tap_bar=round(dp_fixed + dp_valve_open, 3)))
    res["primary"] = prim
    res["asco_fallback"] = dict(mopd_bar=round(ASCO_MOPD_BAR, 3), cases=asco)
    res["route"] = route
    res["design"] = dict(n_plates=N_PLATES, prim_lpm=round(design["lpm"], 2), prim_lpm_half_ua=round(design_half["lpm"], 2),
                         t_return=round(design["tp_out"], 1), loop_return=round(design["ts_in"], 1))
    # the atomizer's share of the branch: our draw against its 15 L/min, and the branch loss it adds
    our = design["lpm"]
    res["atomizer"] = dict(atomizer_lpm=ATOMIZER_LPM, atomizer_dT_K=round(ATOMIZER_Q_W / (lpm_to_kgs(ATOMIZER_LPM, 8)
                                                                                         * water(8)["cp"]), 1),
                           our_lpm=round(our, 2), share_pct=round(100 * our / ATOMIZER_LPM, 0),
                           branch_loss_rise_pct=round(100 * (((ATOMIZER_LPM + our) / ATOMIZER_LPM) ** 2 - 1), 0),
                           our_kw_vs_atomizer_pct=round(100 * DESIGN_Q_W / ATOMIZER_Q_W, 0))

    # ---- 5. secondary hydraulics and pump
    sec = secondary_hydraulics()
    res["secondary"] = sec

    # ---- 6. ride-through and insulation
    m_loop = LOOP_WATER_L * water(LOOP_SET_C)["rho"] / 1000
    ride = []
    for label, q in (("design 2.5 kW", 2500), ("steady build 1.4 kW", 1400), ("air-cooled laser 0.2 kW", 190)):
        dTdt = q / (m_loop * water(LOOP_SET_C)["cp"])           # K/s
        ride.append(dict(case=label, loop_kg=round(m_loop, 1), K_per_min=round(dTdt * 60, 2),
                         minutes_to_hi_trip=round((LOOP_HI_TRIP_C - LOOP_SET_C) / (dTdt * 60), 1)))
    res["ride_through"] = ride
    ins = []
    for t_ins_mm in (0, 6, 10, 13, 19, 25):
        ts = surface_temp(BCHW_T_SUPPLY[0], 24.0, 0.0222, t_ins_mm / 1000)     # 3/4 in. PEX, 22.2 mm OD
        ins.append(dict(insulation_mm=t_ins_mm, surface_C=round(ts, 1),
                        dew_24C_60=round(dew_point(24, 60), 1), dew_24C_70=round(dew_point(24, 70), 1),
                        dry_at_60=ts > dew_point(24, 60), dry_at_70=ts > dew_point(24, 70)))
    res["insulation"] = ins

    # ---- 7. heat into the room and the enclosure air
    res["room_heat"] = room_heat()

    # ---- 8. against buying a chiller
    compare(res)

    json.dump(res, open(OUT / "sizing.json", "w"), indent=1, default=str)
    write_md(res)
    return res



# --------------------------------------------------------------------------------------------------------------------
# 8. Buying a chiller instead: the candidates (prices as listed, read 2026-12-12; see parts-loop.csv for the loop's)
# --------------------------------------------------------------------------------------------------------------------
SIG = "https://www.sign-in-global.com/products/"
TEYU_500 = "https://www.teyuchiller.com/dual-channel-closed-loop-chiller-system-cwfl-500-for-fiber-laser_fl3"
CHILLERS = [
    dict(key="cw3000", name="TEYU CW-3000DG (radiator and fan, no compressor)", cap_W=None, w_per_K=50,
         p_bar=1.0, lpm=6, volts="110 V", amps=(0.4, 0.9), circuit="any 120 V outlet", new_circuit=False,
         usd=(169, 175), basis="listed: Sign-In Global $168.90; Home Depot $174.99", url=SIG + "1925/s",
         lead="Sign-In Global: US or China warehouse, no quantity shown", noise="fan only; not published",
         note="Cools only toward room temperature: 50 W/K, so water runs 1-4 K above the room at 60-190 W"),
    dict(key="cw5000", name="TEYU CW-5000DI (compressor, 110 V)", cap_W=750, cop=2.5,
         p_bar=2.5, lpm=10, volts="110 V", amps=(0.4, 5.6), circuit="any 120 V outlet with 6 A spare (inrush 10-15 A)",
         new_circuit=False, usd=(550, 550), basis="listed: Sign-In Global $550.00", url=SIG + "17563/s",
         lead="'3-5 days stock up time'", noise="not published",
         note="0.75 kW (TEYU's page says 0.89 kW); 8 L tank"),
    dict(key="cw5200", name="TEYU CW-5200DHTY (compressor, 110 V)", cap_W=1430, cop=2.5,
         p_bar=1.2, lpm=8, volts="110 V", amps=(0.5, 8.9), circuit="a 120 V outlet with 9 A spare; best its own 15 A circuit",
         new_circuit=False, usd=(699, 699), basis="listed: Sign-In Global $699", url=SIG + "21643/s",
         lead="US warehouse, ships in 24 h", noise="not published",
         note="Its pump's 1.2 bar is under IPG's 1.5 bar minimum for a water-cooled YLR"),
    dict(key="cw6000", name="TEYU CW-6000DN (compressor, 110 V)", cap_W=3140, cop=2.5,
         p_bar=2.5, lpm=13, volts="110 V", amps=(7.5, 17.4), circuit="a dedicated 120 V 20 A circuit (or larger, by its nameplate)",
         new_circuit=True, usd=(1700, 2333), basis="eBay listings, snippets only; no 110 V price at Sign-In Global",
         url="https://www.teyuchiller.com/industrial-chiller-system-cw-6000-3kw-cooling-capacity_in1",
         lead="not read (the 220 V unit is stocked in the US)", noise="not published",
         note="3.14 kW. The DN's pump wasn't read; the family goes to 4 bar, so set a bypass under 3.5 bar"),
    dict(key="cwfl500bn", name="TEYU CWFL-500BN (two loops, 220-240 V 60 Hz)", cap_W=1800, cop=2.5,
         p_bar=3.0, lpm=10, volts="220-240 V", amps=(3.9, 12.0), circuit="a 240 V circuit; panel 1PA is most likely 208 V, under its range",
         new_circuit=True, usd=(1311, 1380), basis="listed: Sign-In Global $1,380 ($1,311 each for 2+)", url=SIG + "26126/s",
         lead="add-to-cart shown, no quantity", noise="not published",
         note="Made for 500 W fiber lasers: laser loop plus a 2 L/min optics loop. 1,800 W is the page title's figure"),
    dict(key="cwfl500dn", name="TEYU CWFL-500DN (two loops, 110 V)", cap_W=1800, cop=2.5,
         p_bar=3.0, lpm=10, volts="110 V", amps=(8.8, 25.1), circuit="a dedicated 120 V 30 A circuit (25.1 A)",
         new_circuit=True, usd=(1269, 1380), basis="parts.csv L10p1; current price not read", url=TEYU_500,
         lead="not read", noise="not published", note="Its 25.1 A is over a 20 A circuit"),
    dict(key="tf1400", name="Thermo ThermoFlex 1400, used (P1 pump)", cap_W=1400, cop=2.5,
         p_bar=4.1, lpm=8, volts="115 V", amps=(14.6, 14.6), circuit="a dedicated 120 V 20 A circuit (14.6 A)",
         new_circuit=True, usd=(1535, 2000),
         basis="used: $1,750 Surplus Record; $1,535 untested; $2,000 Surplus Solutions; new by quote",
         url="https://surplusrecord.com/listing/thermo-neslab-thermoflex-1400-recirculating-chiller-1138189/",
         lead="used one-offs", noise="under 58 dB(A) published, probably for the low-noise -LN model",
         note="1.4 kW at 20 C. The P1 makes 60 psig (4.1 bar): set its relief under IPG's 3.5 bar"),
]
TIE_IN_USD = (500, 2000)       # Facilities' plumbing tie-in at the atomizer's branch (estimate; question 7)
NEW_CIRCUIT_USD = (500, 2000)  # a new dedicated circuit from panel 1PA (estimate; a revision to R4939)


def round500(x):
    return int(500 * round(x / 500.0))


def usd_range(lo, hi):
    """A price range rounded to the nearest $500, as text."""
    a, b = round500(lo), round500(hi)
    if b == 0:
        return "under 500"
    if a == b:
        return f"{a:,}"
    return f"{max(a, 500) if a == 0 else a:,}-{b:,}"


def loop_parts_total():
    """Sum of parts-loop.csv for the rows the design buys (qty > 0)."""
    tot, n = 0.0, 0
    with open(HERE / "parts-loop.csv", newline="") as f:
        for r in csv.DictReader(f):
            q = float(r["qty"] or 0)
            if q > 0:
                tot += q * float(r["unit_usd"])
                n += 1
    return tot, n


def chiller_fit(ch, L):
    """Does a chiller cover one configuration? Returns (ok, why)."""
    why = []
    if ch["cap_W"] is None:      # radiator: the water sits q / (W/K) above the room
        t_w = 24.0 + L["q_hi"] / ch["w_per_K"]
        t_w_peak = 24.0 + L["q_peak"] / ch["w_per_K"]
        if t_w > L["t_hi"]:
            why.append(f"water at {t_w:.0f} C in a 24 C room, over the {L['t_hi']:g} C limit")
        if L["t_lo"] > 24.0 - 1:
            why.append("can't cool below the room")
        if t_w_peak > L["t_hi"]:
            why.append(f"{t_w_peak:.0f} C with the dump running (short power checks only)")
    else:
        if ch["cap_W"] < L["q_hi"]:
            why.append(f"{ch['cap_W']:,} W < {L['q_hi']:,} W")
        elif ch["cap_W"] < L["q_peak"]:
            why.append(f"under the {L['q_peak']:,} W peak with the dump (short checks only)")
    if ch["p_bar"] < L["p_min"]:
        why.append(f"pump {ch['p_bar']:g} bar < {L['p_min']:g} bar minimum")
    if ch["lpm"] < L["flow"]:
        why.append(f"{ch['lpm']:g} L/min < {L['flow']:g} L/min")
    fatal = [w for w in why if "short" not in w]
    return (not fatal), "; ".join(why) if why else "covers it"


def compare(res):
    parts, n_parts = loop_parts_total()
    rows = []
    for c in CONFIGS:
        L = config_loads(c)
        rh = next(r for r in res["room_heat"] if r["config"] == c["key"])
        case = "water-cooled laser, design" if DEVICES[c["laser"]]["flow"] > 0 else "air-cooled laser: head + dump"
        tmx = next(r for r in res["t_supply_max"] if r["case"] == case and r["prim_lpm_max"] == 4.0)
        rows.append(dict(config=c["key"], option="building loop (this design)", fits=True,
                         why=f"holds {LOOP_SET_C:g} C up to a {tmx['t_supply_max_C']:g} C building supply at 4 L/min",
                         usd_lo=parts + TIE_IN_USD[0], usd_hi=parts + TIE_IN_USD[1],
                         usd_round=usd_range(parts + TIE_IN_USD[0], parts + TIE_IN_USD[1]),
                         circuit="none new: the pump (5 A) on any 120 V outlet; valve, solenoid and controller on the 24 V supply",
                         room_W=rh["building_loop_W"], noise="pump and 1/4 hp motor; no compressor or fan (not published)",
                         lead="parts in stock except the Burkert solenoid (made to order); Facilities' approval and tie-in unknown"))
        for ch in CHILLERS:
            ok, why = chiller_fit(ch, L)
            circ = NEW_CIRCUIT_USD if ch["new_circuit"] else (0, 0)
            if ch["cap_W"] is None:
                room = L["laser_air"] + L["q_hi"] + RADIATOR_FAN_W
            else:
                room = round(L["laser_air"] + L["q_hi"] * (1 + 1 / ch["cop"]))
            rows.append(dict(config=c["key"], option=ch["name"], fits=ok, why=why,
                             usd_lo=ch["usd"][0] + circ[0], usd_hi=ch["usd"][1] + circ[1],
                             usd_round=usd_range(ch["usd"][0] + circ[0], ch["usd"][1] + circ[1]),
                             circuit=ch["circuit"], room_W=room, noise=ch["noise"], lead=ch["lead"]))
    with open(OUT / "compare.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    res["compare"] = rows
    res["loop_parts"] = dict(usd=round(parts, 2), rows=n_parts, usd_round=round500(parts))
    return rows


def route_length():
    """The building-side route's length (m) from the CAD's layout (cad/ft_cooling.py writes it; fall back to the
    default layout's numbers if the CAD hasn't been run)."""
    f = HERE.parent / "cad" / "out" / "cooling-route.json"
    if f.exists():
        d = json.load(open(f))
        return dict(primary_m=d["primary_one_way_m"], source="cad/out/cooling-route.json", **d)
    return dict(primary_m=9.0, source="default (cad/ft_cooling.py not run)")


def secondary_hydraulics():
    """Pressure the pump has to make for the water-cooled laser (Procon) and for the air-cooled laser's loads (D5)."""
    out = {}
    # water-cooled laser: the bypass valve holds the manifold; needle valves trim each branch; the relief is a backstop
    lpm_tot = 4.5 + DEVICES["hurryscan25"]["flow"] + DEVICES["dump"]["flow"]        # the laser branch run at 4.5 L/min
    dp_hose, v = pipe_dp(lpm_tot, SECONDARY_HOSE["d"], 2 * 1.0, 22, SECONDARY_HOSE["k"])         # skid-internal 1/2 in.
    hx = primary_flow_needed(DESIGN_Q_W, LOOP_SET_C, lpm_to_kgs(lpm_tot), BCHW_T_SUPPLY[1], N_PLATES)
    dp_laser_line, _ = pipe_dp(4.5, BRANCH_HOSE["d"], 2 * SECONDARY_RUN_M, 22, BRANCH_HOSE["k"])
    dp_head_line, _ = pipe_dp(5.0, BRANCH_HOSE["d"], 2 * SECONDARY_RUN_M, 22, BRANCH_HOSE["k"])
    laser_need = 1.5 + 0.5          # bar at the laser's inlet: IPG's 1.5 bar minimum plus margin
    manifold = laser_need + dp_laser_line / 1e5 / 2       # half the branch hose loss is upstream of the laser
    pump_p = manifold + FILTER_DP_BAR + hx["dp_s"] / 1e5 + dp_hose / 1e5
    procon = PUMPS["procon190"]
    q_pump = procon_lpm(pump_p)
    bhp = procon_bhp(pump_p)
    out["water_cooled"] = dict(
        flow_lpm=lpm_tot, laser_branch_lpm=4.5, head_branch_lpm=5.0, dump_branch_lpm=2.0,
        laser_inlet_bar=laser_need, manifold_bar=round(manifold, 2), filter_bar=FILTER_DP_BAR,
        bphe_sec_bar=round(hx["dp_s"] / 1e5, 3), skid_hose_bar=round(dp_hose / 1e5, 3),
        laser_hose_bar=round(dp_laser_line / 1e5, 3), head_hose_bar=round(dp_head_line / 1e5, 3),
        pump_bar=round(pump_p, 2), relief_set_bar=3.1, relief_why="under IPG's 3.5 bar and SCANLAB's 4 bar",
        pump=procon["name"], pump_lpm_at_p=round(q_pump, 1),
        bypass_lpm=round(q_pump - lpm_tot, 1), bypass_lpm_no_dump=round(q_pump - lpm_tot + 2.0, 1),
        hydraulic_W=round(q_pump / 60e3 * pump_p * 1e5, 0), bhp=round(bhp, 2),
        motor_hp=procon["motor_hp"], motor_W_in=procon["motor_w_in"], motor_A_115=procon["amps_115"])
    # air-cooled laser: head (5 L/min) + dump (2 L/min) with a D5
    lpm_a = DEVICES["hurryscan25"]["flow"] + DEVICES["dump"]["flow"]
    dp_hose_a, _ = pipe_dp(lpm_a, SECONDARY_HOSE["d"], 2 * 1.0, 22, SECONDARY_HOSE["k"])
    dp_head_a, _ = pipe_dp(5.0, BRANCH_HOSE["d"], 2 * SECONDARY_RUN_M, 22, BRANCH_HOSE["k"])
    dp_dump_a, _ = pipe_dp(2.0, 0.00635, 2 * SECONDARY_RUN_M, 22, 6.0)     # 1/4 in. hose to the dump's banjos
    hx_a = primary_flow_needed(600, LOOP_SET_C, lpm_to_kgs(lpm_a), BCHW_T_SUPPLY[1], N_PLATES)
    head_branch = DEVICES["hurryscan25"]["dp_est"] + dp_head_a / 1e5
    dump_branch = DEVICES["dump"]["dp_est"] + dp_dump_a / 1e5
    need = max(head_branch, dump_branch) + FILTER_DP_BAR + hx_a["dp_s"] / 1e5 + dp_hose_a / 1e5
    out["air_cooled"] = dict(
        flow_lpm=lpm_a, head_branch_bar=round(head_branch, 3), dump_branch_bar=round(dump_branch, 3),
        filter_bar=FILTER_DP_BAR, bphe_sec_bar=round(hx_a["dp_s"] / 1e5, 3), skid_hose_bar=round(dp_hose_a / 1e5, 3),
        pump_needs_bar=round(need, 3), d5_gives_bar=round(d5_head_bar(lpm_a), 3),
        d5_ok=d5_head_bar(lpm_a) > need, d5_head_only_bar=round(d5_head_bar(5.0), 3),
        head_only_needs_bar=round(head_branch + FILTER_DP_BAR + 0.02, 3))
    return out


# Heat into the room (W) for each option, with the laser's own share for an air-cooled laser
CHILLER_COP = 2.5      # small air-cooled R-410a or R-134a chiller at a 20-25 C set point (estimate; the CW-5200's
                       # 1.43 kW at 0.57 kW input on its maker's page is COP ~2.5)
PROCON_W = 325         # pump motor input (estimate, midpoint of 250-400 W)
D5_W = 23
RADIATOR_FAN_W = 60    # radiator-type recirculator's pump and fan (estimate)


def room_heat():
    rows = []
    for c in CONFIGS:
        L = config_loads(c)
        q, q_peak, air = L["q_hi"], L["q_peak"], L["laser_air"]
        water_cooled = DEVICES[c["laser"]]["flow"] > 0
        pump = PROCON_W          # the D5 can't drive the head and the dump together (section 5)
        r = dict(config=c["key"], laser_to_air_W=air, water_load_W=q, water_peak_W=q_peak,
                 building_loop_W=air + pump, chiller_W=round(air + q * (1 + 1 / CHILLER_COP)),
                 chiller_peak_W=round(air + q_peak * (1 + 1 / CHILLER_COP)))
        if not water_cooled:
            r["radiator_W"] = air + q + RADIATOR_FAN_W
        # the enclosure air's rise if all of it went into the dehumidifier's stream (worst case: none to the room)
        m_air = ENCLOSURE_CFM[0] * 0.000471947 * AIR_RHO_PROVO
        r["enclosure_rise_building_K"] = round(r["building_loop_W"] / (m_air * 1006), 1)
        r["enclosure_rise_chiller_K"] = round(r["chiller_W"] / (m_air * 1006), 1)
        rows.append(r)
    return rows


def fmt(x, nd=1):
    if x is None:
        return "–"
    if isinstance(x, float):
        return f"{x:.{nd}f}"
    return str(x)


def write_md(res):
    L = ["# Fast-track cooling: sizing (cooling.py)", "",
         "Written by `cooling.py`; every input is in the script with its source or marked as an estimate. "
         "Building-water figures are assumptions until Facilities answers "
         "[`../../day0/chilled-water-questions.md`](../../day0/chilled-water-questions.md).", ""]
    L += ["## 1. Heat loads by configuration", "",
          "| Configuration | Laser | Needs water | Occasional (power checks) | Heat to water, W (typ / high) | Peak with the dump, W | Flow, L/min (peak) | Tightest inlet window, °C | Lowest pressure limit, bar | Laser heat to the room, W |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for c in CONFIGS:
        X = config_loads(c)
        L.append(f"| {c['key']} | {DEVICES[c['laser']]['name']} | "
                 f"{', '.join(DEVICES[k]['name'].split(' (')[0] for k in X['keys'])} | "
                 f"{', '.join(DEVICES[k]['name'].split(' (')[0] for k in X['occ'])} | {X['q']:,} / {X['q_hi']:,} | "
                 f"{X['q_peak']:,} | {X['flow']:g} ({X['flow_peak']:g}) | {X['t_lo']:g}–{X['t_hi']:g} | "
                 f"{X['p_max']:g} | {X['laser_air']:,} |")
    L += ["", "Per device (the sources are in `cooling.py`'s `DEVICES` and in README.md §1):", "",
          "| Device | Heat to water, W (typ / high) | Flow, L/min | Inlet, °C (min / typ / max) | Pressure, bar | Water |",
          "|---|---|---|---|---|---|"]
    for k, d in DEVICES.items():
        tin = "–" if not d["t_in"] else " / ".join(f"{v:g}" for v in d["t_in"])
        p = "–" if not d["p"] else f"{d['p'][0]:g}–{d['p'][1]:g}"
        L.append(f"| {d['name']} | {d['heat']:,} / {d['heat_hi']:,} | {d['flow']:g} | {tin} | {p} | {d['quality']} |")

    dp = res["dew_point"]
    L += ["", "## 2. Dew point (Magnus formula)", "",
          "| Room, °C | " + " | ".join(f"{rh} % RH" for rh in ROOM_RH) + " |",
          "|---|" + "---|" * len(ROOM_RH)]
    for r in dp["table"]:
        L.append(f"| {r['t_room']:g} | " + " | ".join(f"{r[f'rh{rh}']:.1f}" for rh in ROOM_RH) + " |")
    L += ["", f"The loop's set point is {LOOP_SET_C:g} °C with a low trip at {LOOP_LO_TRIP_C:g} °C. At the atomizer "
          f"maker's 70 % RH limit the dew point is {dp['at_22_70']:.1f} °C at 22 °C and {dp['worst']:.1f} °C at 26 °C, "
          f"so the loop's water stays {LOOP_LO_TRIP_C - dp['worst']:.1f} K or more above it even at its trip. "
          "The building side (5.5–10 °C) is below the dew point above about 30–45 % RH, so it is insulated (§6).", ""]

    L += ["## 3. Brazed-plate heat exchanger and the building water it draws", "",
          f"{BPHE['name']}, Kumar's chevron correlations (β = {BPHE['beta']}°), counterflow ε-NTU. The loop's "
          f"supply is held at {LOOP_SET_C:g} °C. 'Half U' is the same with the heat-transfer coefficient halved, as a "
          f"check on the correlations. The design uses {N_PLATES} plates; 20 are shown for comparison "
          "(all of 20, 30, 40 and 50 are in `out/bphe.csv`).", "",
          "| Case | Load, W | Loop flow, L/min | Plates | Building supply, °C | Building flow, L/min | … with half U | Building return, °C | Loop return, °C | U, W/m²K | ΔP loop side, bar |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in res["bphe"]:
        if r["plates"] not in (20, N_PLATES):
            continue
        if r["plates"] == 20 and r["t_supply_C"] != BCHW_T_SUPPLY[1]:
            continue
        L.append(f"| {r['case']} | {r['q_W']:,} | {r['sec_lpm']:g} | {r['plates']} | {r['t_supply_C']:g} | "
                 f"{fmt(r['prim_lpm'], 2)} | {fmt(r['prim_lpm_half_UA'], 2)} | {fmt(r['t_return_C'])} | "
                 f"{fmt(r['loop_return_C'])} | {fmt(r['U'], 0)} | {fmt(r['dp_sec_bar'], 3)} |")
    L += ["", "A dash means that plate count can't hold the set point within 30 L/min of building water.", "",
          f"The warmest building supply that still holds {LOOP_SET_C:g} °C ({N_PLATES} plates):", "",
          "| Case | Load, W | Building flow allowed, L/min | Warmest supply, °C | … with half U |", "|---|---|---|---|---|"]
    for r in res["t_supply_max"]:
        L.append(f"| {r['case']} | {r['q_W']:,} | {r['prim_lpm_max']:g} | {fmt(r['t_supply_max_C'])} | "
                 f"{fmt(r['t_supply_max_half_UA_C'])} |")

    a = res["atomizer"]
    d = res["design"]
    L += ["", "## 4. The building side: control valve, lines and the atomizer", "",
          f"Route from the atomizer's chilled-water valves to the skid: {res['route']['primary_m']:.1f} m each way "
          f"({res['route']['source']}). Design duty {DESIGN_Q_W:,} W at a {BCHW_T_SUPPLY[1]:g} °C supply: "
          f"{d['prim_lpm']:g} L/min of building water ({d['prim_lpm_half_ua']:g} L/min with half U), returning at "
          f"{d['t_return']:g} °C. Parts in series with the control valve are taken as Kv values "
          f"({', '.join(f'{k} {v:g}' for k, v in KV_BUILDING.items())}; estimates for their class). The control valve "
          f"is the {CONTROL_VALVE['name']}, Kv {CONTROL_VALVE['kv']:.2f}.", "",
          "| Case | Supply − return at the tap, bar | Building flow, L/min | Line (both ways), m | Line ΔP, bar | Heat exchanger ΔP, bar | Other parts ΔP, bar | Left for the valve, bar | Kv needed | Valve opening (share of its Kv) | Lowest tap ΔP that works, bar |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in res["primary"]:
        L.append(f"| {r['case']} | {r['dp_tap_bar']:g} | {r['prim_lpm']:g} | {r['line_m']:g} | {r['dp_line_bar']:.3f} | "
                 f"{r['dp_bphe_bar']:.3f} | {r['dp_parts_bar']:.3f} | {r['dp_valve_bar']:.3f} | "
                 f"{fmt(r['kv_needed'], 2) if r['kv_needed'] < 99 else '–'} | "
                 f"{fmt(r['valve_kv_pct'], 0) + ' %' if r['valve_kv_pct'] is not None else 'too little'} | "
                 f"{r['min_tap_bar']:.3f} |")
    af = {r["case"]: r["min_tap_bar"] for r in res["asco_fallback"]["cases"]}
    L += ["", f"With the in-stock ASCO 8210G002 in place of the Burkert solenoid, which needs "
          f"{res['asco_fallback']['mopd_bar']:.2f} bar (5 psi) across itself (ASCO's catalog), the lowest tap ΔP that "
          f"works is {af['correlation U']:.2f} bar ({af['half U']:.2f} bar with half U)."]
    L += ["", f"The atomizer takes {a['atomizer_lpm']:g} L/min for 10 kW (a {a['atomizer_dT_K']:g} K rise). At the "
          f"design duty the fast track adds {a['our_lpm']:g} L/min, {a['share_pct']:g} % of the atomizer's flow and "
          f"{a['our_kw_vs_atomizer_pct']:g} % of its heat. If both come off the same branch, the branch's own friction "
          f"loss rises by about {a['branch_loss_rise_pct']:g} % while both run (flow squared). A globe valve on our "
          "supply, set once against the rotameter, caps our draw so the atomizer always gets its share.", ""]

    s = res["secondary"]
    w, ac = s["water_cooled"], s["air_cooled"]
    L += ["## 5. The loop side: pump and pressures", "",
          "**Water-cooled laser (Procon with a bypass valve; a relief valve as the backstop):**", "",
          "| Item | Value |", "|---|---|",
          f"| Branch flows | laser {w['laser_branch_lpm']:g}, head {w['head_branch_lpm']:g}, dump {w['dump_branch_lpm']:g} L/min (total {w['flow_lpm']:g}) |",
          f"| Laser inlet held at | {w['laser_inlet_bar']:g} bar (IPG: 1.5–3.5) |",
          f"| Manifold | {w['manifold_bar']:g} bar |",
          f"| Filter, heat exchanger, skid hose | {w['filter_bar']:g} + {w['bphe_sec_bar']:g} + {w['skid_hose_bar']:g} bar |",
          f"| Pump outlet | {w['pump_bar']:g} bar; relief set at {w['relief_set_bar']:g} bar ({w['relief_why']}) |",
          f"| Pump | {w['pump']} |",
          f"| Pump flow at that pressure | {w['pump_lpm_at_p']:g} L/min; {w['bypass_lpm']:g} L/min goes back through the bypass ({w['bypass_lpm_no_dump']:g} with the dump valved off) |",
          f"| Hydraulic power; shaft power | {w['hydraulic_W']:g} W; {w['bhp']:g} bhp from the catalog |",
          f"| Motor | {w['motor_hp']:g} hp, {w['motor_W_in'][0]}–{w['motor_W_in'][1]} W in (estimate), {w['motor_A_115'][0]:g}–{w['motor_A_115'][1]:g} A at 115 V |",
          "", "**Air-cooled laser (head and dump only): could a 24 V D5 do it?**", "",
          "| Item | Value |", "|---|---|",
          f"| Flow | {ac['flow_lpm']:g} L/min (head 5, dump 2) |",
          f"| Head branch; dump branch | {ac['head_branch_bar']:g}; {ac['dump_branch_bar']:g} bar |",
          f"| Filter, heat exchanger, skid hose | {ac['filter_bar']:g} + {ac['bphe_sec_bar']:g} + {ac['skid_hose_bar']:g} bar |",
          f"| The pump must give | {ac['pump_needs_bar']:g} bar; a D5 gives {ac['d5_gives_bar']:g} bar at {ac['flow_lpm']:g} L/min ({'enough' if ac['d5_ok'] else 'not enough'}) |",
          f"| Head only (no dump) | needs {ac['head_only_needs_bar']:g} bar; the D5 gives {ac['d5_head_only_bar']:g} at 5 L/min |",
          "", "So the loop uses the Procon in every configuration.", ""]

    L += ["## 6. Riding through a loss of building water; insulation", "",
          f"Loop water {LOOP_WATER_L:g} L. With no building water the loop warms from {LOOP_SET_C:g} °C to the "
          f"{LOOP_HI_TRIP_C:g} °C trip in:", "",
          "| Load | K/min | Minutes to the trip |", "|---|---|---|"]
    for r in res["ride_through"]:
        L.append(f"| {r['case']} | {r['K_per_min']:g} | {r['minutes_to_hi_trip']:g} |")
    L += ["", f"Outer surface of a 3/4 in. PEX line at {BCHW_T_SUPPLY[0]:g} °C in a 24 °C room (elastomeric foam, "
          "k 0.036 W/m K, h 7 W/m²K):", "",
          "| Insulation wall, mm | Surface, °C | Dry at 60 % RH (dew point " +
          f"{dew_point(24, 60):.1f} °C) | Dry at 70 % RH ({dew_point(24, 70):.1f} °C) |", "|---|---|---|---|"]
    for r in res["insulation"]:
        L.append(f"| {r['insulation_mm']} | {r['surface_C']:.1f} | {'yes' if r['dry_at_60'] else 'no'} | "
                 f"{'yes' if r['dry_at_70'] else 'no'} |")

    L += ["", "## 7. Heat into the room", "",
          f"Chiller: load × (1 + 1/COP), COP {CHILLER_COP:g} (estimate). Building loop: the pump's input. "
          f"'Enclosure rise' is the air temperature rise if all of it went into the dehumidifier's "
          f"{ENCLOSURE_CFM[0]} CFM stream (a worst case; the room's HVAC takes it in practice).", "",
          "| Configuration | Laser to the air, W | Water load, W | Building loop, W | Chiller, W (peak) | Radiator cooler, W | Enclosure rise: building / chiller, K |",
          "|---|---|---|---|---|---|---|"]
    for r in res["room_heat"]:
        L.append(f"| {r['config']} | {r['laser_to_air_W']:,} | {r['water_load_W']:,} | {r['building_loop_W']:,} | "
                 f"{r['chiller_W']:,} ({r['chiller_peak_W']:,}) | {fmt(r.get('radiator_W'), 0)} | "
                 f"{r['enclosure_rise_building_K']:g} / {r['enclosure_rise_chiller_K']:g} |")
    lp = res["loop_parts"]
    L += ["", "## 8. Against buying a chiller", "",
          f"The loop's parts come to ${lp['usd']:,.0f} ({lp['rows']} lines of `parts-loop.csv`, about "
          f"${lp['usd_round']:,}), plus Facilities' tie-in at ${TIE_IN_USD[0]:,}-{TIE_IN_USD[1]:,} (estimate). A "
          f"chiller that needs its own circuit carries ${NEW_CIRCUIT_USD[0]:,}-{NEW_CIRCUIT_USD[1]:,} for it "
          "(estimate). Costs are rounded to the nearest $500. 'Room, W' is the heat into the room: the laser's own "
          f"share if it's air-cooled, plus the water load times (1 + 1/COP) for a chiller (COP {CHILLER_COP:g}), or "
          "the pump's input for the building loop.", ""]
    for c in CONFIGS:
        L += [f"**{c['key']}**", "", "| Option | Covers it? | Cost, $ | Circuit | Room, W | Lead time |",
              "|---|---|---|---|---|---|"]
        for r in res["compare"]:
            if r["config"] != c["key"]:
                continue
            L.append(f"| {r['option']} | {'yes' if r['fits'] else 'no'}: {r['why']} | {r['usd_round']} | "
                     f"{r['circuit']} | {r['room_W']:,} | {r['lead']} |")
        L.append("")
    (OUT / "sizing.md").write_text("\n".join(L))


if __name__ == "__main__":
    r = run()
    print((OUT / "sizing.md").read_text())
    if len(sys.argv) > 1 and sys.argv[1] == "plots":
        import plots  # noqa: F401  (cooling/plots.py)
        plots.main(r)
