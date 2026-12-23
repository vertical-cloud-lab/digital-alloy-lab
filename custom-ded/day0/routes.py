"""CB 154 routes to a circuit for CuDED-1's 1 kW laser: NEC sizing, the voltage at the laser, cost and lead time
(issue 512).

    python custom-ded/day0/routes.py   # standard library only, < 1 s; writes out/routes.md, .csv and .json, and the
                                       # routes table in facilities-request.md (between its routes-table markers)

The loads and the CB 154 facts come from `../design/power_budget.py` (imported, not copied), so a Facilities answer
entered in its FACILITY table flows through to the sizing here. The routes:

- (b')   a new 208 V 40 A two-pole circuit from panel 1PA (or another 208Y/120 V panel) to a lockable disconnect;
- (b'50) the same at 50 A, which the BOM's Raycus RFL-C1000 needs with every load at its maximum;
- (b'60) the same at 60 A, which a 1.5 kW Raycus-class laser needs (decision 3);
- (c'1)  the atomizer's 400Y/231 V receptacle shared: the DED gets the same IEC 60309 plug, so only one machine can be
         plugged in (one receptacle, two plugs);
- (c'2)  a double-throw safety switch after the transformer's fused disconnect, feeding either the atomizer's receptacle
         or a second one for the DED;
- (c'3)  a small 480Y/277 V-rated panelboard on the secondary with the atomizer's and the DED's breakers
         key-interlocked;
- (c'')  both machines at once on the installed 45 kVA transformer: a panel on its secondary, its fuses and the
         primary breaker raised to 60 A;
- (b'')  the 30 A 120/208 V three-phase twist-lock already in the sink backsplash, if its circuit is free, extended in
         EMT into the containment enclosure (run length from byu-vcl PR 441's positions).

`circuits.py` uses the same cost model for FT-1's circuits, and checks it against the figure Facilities gave on
2026-12-17 for FT-1's laser circuit (`new_208_circuit_usd` in `power_budget.py`'s FACILITY table).

NEC references are to NFPA 70, 2023 edition numbering (which edition Utah and BYU enforce is for Facilities to say).
Table values used: 310.16 (copper, 60 and 75 C columns), 250.122 (equipment grounding conductors), 240.6(A) (standard
ratings), Chapter 9 Table 8 (DC resistance of stranded uncoated copper), 450.3(B) (transformers, 1,000 V and less).

Costs and lead times are estimates built from public electrical-contractor, wage and distributor data; every input has
its URL and read date in SOURCES. They are not quotes. Facilities' own estimate replaces them (question E1).
"""
from __future__ import annotations

import csv
import importlib.util
import json
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
REQUEST = HERE / "facilities-request.md"
_spec = importlib.util.spec_from_file_location("power_budget", HERE.parent / "design" / "power_budget.py")
PB = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(PB)
READ = "2026-12-17"

# ----------------------------------------------------------------------------------------------------------------
# 1. NEC tables (copper THHN/THWN-2)
# ----------------------------------------------------------------------------------------------------------------
AMPACITY_75C = {"14": 20, "12": 25, "10": 35, "8": 50, "6": 65, "4": 85, "3": 100, "2": 115, "1": 130}
AMPACITY_60C = {"14": 15, "12": 20, "10": 30, "8": 40, "6": 55, "4": 70, "3": 85, "2": 95, "1": 110}
SMALL_CONDUCTOR_MAX_OCPD = {"14": 15, "12": 20, "10": 30}            # NEC 240.4(D)
OHM_PER_KFT = {"14": 3.14, "12": 1.98, "10": 1.24, "8": 0.778, "6": 0.491, "4": 0.308, "3": 0.245, "2": 0.194,
               "1": 0.154}                                            # NEC Chapter 9 Table 8, stranded, uncoated
EGC = [(15, "14"), (20, "12"), (60, "10"), (100, "8"), (200, "6")]   # NEC Table 250.122: OCPD up to, copper EGC
STANDARD_OCPD = [15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100, 110, 125, 150]   # NEC 240.6(A)
SIZES = ["14", "12", "10", "8", "6", "4", "3", "2", "1"]
VD_LIMIT = 3.0   # % for a branch circuit (NEC 210.19 Informational Note, a recommendation, not a rule)


def egc_for(ocpd: int) -> str:
    return next(size for limit, size in EGC if ocpd <= limit)


def next_ocpd(amps: float) -> int:
    return next(r for r in STANDARD_OCPD if r >= amps - 1e-9)


def conductor_for(ocpd: int, load_a: float, volts: float, run_m: float, phases: int) -> dict:
    """Smallest copper conductor whose ampacity is at least the OCPD's rating and 125 % of the (continuous) load
    (NEC 210.19(A), 215.2(A); conservative: no next-size-up under 240.4(B)), within 240.4(D), and with a voltage drop
    under VD_LIMIT at the load current. The 75 C column assumes every termination is rated 75 C (most breakers, safety
    switches and pin-and-sleeve devices are marked 60/75 C); at 100 A and less, a 60 C termination would need the 60 C
    column (NEC 110.14(C)(1)(a)), which `size_60c` gives. Single-phase: VD = 2 L R I; three-phase: VD = sqrt(3) L R I."""
    l_kft = run_m / 0.3048 / 1000
    table = AMPACITY_75C
    size_60c = next(sz for sz in SIZES if AMPACITY_60C[sz] >= max(ocpd, 1.25 * load_a))
    for size in SIZES:
        if table[size] < max(ocpd, 1.25 * load_a):
            continue
        if size in SMALL_CONDUCTOR_MAX_OCPD and ocpd > SMALL_CONDUCTOR_MAX_OCPD[size]:
            continue
        k = 2 if phases == 1 else math.sqrt(3)
        vd = k * l_kft * OHM_PER_KFT[size] * load_a
        if 100 * vd / volts <= VD_LIMIT:
            return dict(size=size, ampacity=table[size], vd_v=vd, vd_pct=100 * vd / volts,
                        size_60c=max(size_60c, size, key=SIZES.index))
    raise ValueError("no conductor fits")


# ----------------------------------------------------------------------------------------------------------------
# 2. The DED's load on each route (strict: every load at its maximum, as Facilities would size it)
# ----------------------------------------------------------------------------------------------------------------
LASER_1KW = next(la for la in PB.LASERS if la["key"] == "L1000w")     # JPT 1 kW: the highest 1 kW draw with a sheet
LASER_15KW = next(la for la in PB.LASERS if la["key"] == "L1500w")    # Raycus 1.5 kW: the highest draw listed
RUN_M = dict(low=15.0, expected=25.0, high=40.0)   # estimate: panel 1PA to the DED in the containment enclosure (A5)
RUN_C_M = dict(low=5.0, expected=8.0, high=12.0)   # estimate: transformer disconnect to a second receptacle (c'2, c'3)
RUN_PRIMARY_M = dict(low=20, expected=30, high=45)  # estimate: panel 1LH to the transformer, whose place is not known (c'')
# (b''): the twist-lock is in the sink backsplash, outside the containment enclosure, at x = 7.85 m, y = 1.95 m, 1.1 m
# up; the enclosure's page-right face is at x = 5.2 m and its roof at 3.2 m (byu-vcl PR 441 inventory.csv, rows
# twistlock, disc-1lh, rG, jb-roof-*). Up the wall to 3.4 m, over the roof to the DED and down to 1.2 m: about 7 m if the
# DED stands just inside the page-right face, 9 m in the middle of the enclosure, 13 m at its page-left end (estimate,
# question A5). Each gets 10 % for bends and slack, as the other runs do.
RUN_TL_M = dict(low=7.0, expected=9.0, high=13.0)
SCEN = {s["key"]: s for s in PB.SCEN}
V1PA = PB.fact("panel_1pa_volts")


def load(scen_key: str, laser) -> float:
    return PB.check(SCEN[scen_key], laser, "strict")["worst_a"]


def sizing() -> list[dict]:
    rows = []
    i1 = load("b40", LASER_1KW)
    ocpd = next_ocpd(1.25 * i1)
    for name, run in RUN_M.items():
        c = conductor_for(ocpd, i1, V1PA, run, 1)
        rows.append(dict(route="b'", case=f"1 kW, run {run:.0f} m ({name})", load_a=i1, ocpd_a=ocpd,
                         conductor=f"#{c['size']} Cu", egc=f"#{egc_for(ocpd)} Cu", vd_pct=c["vd_pct"],
                         note=f"1 kW JPT-class laser and every other load at its maximum: {i1:.1f} A at {V1PA} V; "
                              f"the breaker must be at least 125 % of it, {1.25 * i1:.1f} A"))
    lr = next(la for la in PB.LASERS if la["key"] == "L1000r")
    ir = load("b50", lr)
    c50 = conductor_for(50, ir, V1PA, RUN_M["expected"], 1)
    rows.append(dict(route="b'50", case="1 kW Raycus RFL-C1000, run 25 m", load_a=ir, ocpd_a=50,
                     conductor=f"#{c50['size']} Cu", egc=f"#{egc_for(50)} Cu", vd_pct=c50["vd_pct"],
                     note=f"the BOM's laser and every other load at its maximum: {ir:.1f} A x 1.25 = {1.25 * ir:.1f} A, "
                          f"so {next_ocpd(1.25 * ir)} A is the smallest standard breaker (NEC 240.6(A)) and 50 A matches "
                          f"the 14-50R; it does not fit b' ({ir:.1f} A against 32 A)"))
    i15 = load("b60", LASER_15KW)
    o15 = next_ocpd(1.25 * i15)
    c15 = conductor_for(o15, i15, V1PA, RUN_M["expected"], 1)
    rows.append(dict(route="b'60", case="1.5 kW Raycus, run 25 m", load_a=i15, ocpd_a=o15, conductor=f"#{c15['size']} Cu",
                     egc=f"#{egc_for(o15)} Cu", vd_pct=c15["vd_pct"],
                     note=f"{i15:.1f} A x 1.25 = {1.25 * i15:.1f} A: a 1.5 kW laser needs a {o15} A two-pole circuit "
                          "(it does not fit b')"))
    lim, lim30 = PB.LIM["c40i"][0], PB.LIM["c40i30"][0]
    ia = load("c40i", LASER_1KW)
    ocpd_c = PB.fact("xfmr_secondary_ocpd_amps")
    c = conductor_for(ocpd_c, ia, 231, RUN_C_M["expected"], 1)   # the laser's phase, line to neutral
    rows.append(dict(route="c'2", case="1 kW on the 400Y/231 V secondary, a 60 A receptacle", load_a=ia, ocpd_a=ocpd_c,
                     conductor=f"#{c['size']} Cu (3 phases, neutral, ground)", egc=f"#{egc_for(ocpd_c)} Cu",
                     vd_pct=c["vd_pct"],
                     note=f"worst phase {ia:.1f} A (the laser's) against {lim:.1f} A continuous on the existing "
                          f"{ocpd_c} A fuses; conductors sized for the fuses, {RUN_C_M['expected']:.0f} m (estimate)"))
    ia15 = load("c40i", LASER_15KW)
    rows.append(dict(route="c'2", case="1.5 kW on the 400Y/231 V secondary", load_a=ia15, ocpd_a=ocpd_c,
                     conductor=f"#{c['size']} Cu (as above)", egc=f"#{egc_for(ocpd_c)} Cu", vd_pct=c["vd_pct"] * ia15 / ia,
                     note=f"worst phase {ia15:.1f} A against {lim:.1f} A: "
                          + ("a 1.5 kW laser fits too" if ia15 <= lim else "a 1.5 kW laser doesn't fit")))
    dev = PB.fact("iec60309_listed_amps")
    rows.append(dict(route="c'1, c'3", case=f"1 kW behind a {dev} A device", load_a=ia, ocpd_a=dev,
                     conductor="existing (c'1); #10 Cu (c'3)", egc=f"#{egc_for(dev)} Cu", vd_pct=float("nan"),
                     note=f"worst phase {ia:.1f} A against {lim30:.1f} A: 80 % of the shared receptacle's {dev} A "
                          f"listing (c'1, assumed, question B3) or of the DED's {dev} A breaker (c'3)"))
    rows.append(dict(route="c'1, c'3", case=f"1.5 kW behind a {dev} A device", load_a=ia15, ocpd_a=dev,
                     conductor="(as above)", egc=f"#{egc_for(dev)} Cu", vd_pct=float("nan"),
                     note=f"worst phase {ia15:.1f} A against {lim30:.1f} A: "
                          + ("a 1.5 kW laser fits too" if ia15 <= lim30 else "a 1.5 kW laser doesn't fit")))
    kva = PB.fact("xfmr_kva")
    fla_p = kva * 1000 / (math.sqrt(3) * 480)
    fla_s = PB.xfmr_fla(kva)
    p_new, s_new = 60, 60
    # The 60 A secondary fuses cap what the transformer carries: the atomizer's 32 A plus the DED's worst phase, which
    # the route keeps under 80 % of 60 A. Conductors are sized from the 60 A devices and that load (NEC 240.4,
    # 215.2(A)), not from the transformer's full-load current, which the fuses never let it reach.
    ia_cpp = load("c60p60", LASER_1KW)
    atom = PB.fact("atomizer_amps")
    load_s = atom + ia_cpp
    load_p = load_s * 400 / 480
    cp = conductor_for(p_new, load_p, 480, RUN_PRIMARY_M["expected"], 3)
    rows.append(dict(route="c''", case=f"{kva} kVA primary at {p_new} A, 480 V", load_a=load_p, ocpd_a=p_new,
                     conductor=f"#{cp['size']} Cu", egc=f"#{egc_for(p_new)} Cu", vd_pct=cp["vd_pct"],
                     note=f"the load behind the 60 A secondary fuses, {load_s:.1f} A at 400 V (atomizer {atom} A plus the "
                          f"DED's worst phase {ia_cpp:.1f} A), is {load_p:.1f} A at 480 V, under the transformer's "
                          f"{fla_p:.1f} A full-load current; NEC 450.3(B) allows the primary breaker up to 250 % of that "
                          f"({2.5 * fla_p:.0f} A) with secondary protection, so {p_new} A suits it and the 60 A VHU362. "
                          f"Breaker now {PB.fact('xfmr_primary_breaker_amps')} A; conductors sized for the {p_new} A "
                          f"breaker; run {RUN_PRIMARY_M['expected']:.0f} m (estimate)"))
    cs = conductor_for(s_new, load_s, 400, 5.0, 3)
    rows.append(dict(route="c''", case=f"{kva} kVA secondary fused at {s_new} A, 400Y/231 V", load_a=load_s,
                     ocpd_a=s_new, conductor=f"#{cs['size']} Cu", egc=f"#{egc_for(s_new)} Cu", vd_pct=cs["vd_pct"],
                     note=f"the atomizer's {atom} A plus the DED's worst phase {ia_cpp:.1f} A; {s_new} A fuses (FRS-R-60) "
                          f"fit the 60 A VH362 and stay under 125 % of the {fla_s:.1f} A full-load current "
                          f"({1.25 * fla_s:.0f} A); conductors sized for the {s_new} A fuses; 5 m (estimate)"))
    return rows


# ----------------------------------------------------------------------------------------------------------------
# 3. The voltage at the laser
# ----------------------------------------------------------------------------------------------------------------
# ANSI C84.1 Range A for a 208Y/120 V system, as PacifiCorp's standard 1C.2.1 reproduces it (Tables 1 and 2): service
# voltage 197-218 V; utilization voltage (at the equipment, after the building's wiring) as low as 187 V, which is 90 %
# of nominal. The 480 V system is judged on the same basis, 90-105 % (432-504 V) at the transformer, so the 231 V
# secondary's floor is 207.9 V before the drop across the transformer, and its ceiling 242.6 V with no load. The drop
# is bounded by the nameplate's 4.30 % impedance times the fraction of full-load current drawn (an upper bound: the
# full impedance, at any power factor). The nameplate's taps (433-504 V) can trim the secondary.
C84 = "https://www.pacificpower.net/content/dam/pcorp/documents/en/pp-rmp/power-quality-standards/1C_2_1_PF.pdf"
UTIL_208_RANGE_A = (187.0, 218.0)
UTIL_480_RANGE_A = (432.0, 504.0)
XFMR_Z = 0.043


def sec_231(phase_a: float) -> tuple[float, float]:
    """The 231 V secondary's range at the equipment with phase_a amps on the busiest phase."""
    fla = PB.xfmr_fla(PB.fact("xfmr_kva"))
    return (231 * UTIL_480_RANGE_A[0] / 480 * (1 - XFMR_Z * phase_a / fla), 231 * UTIL_480_RANGE_A[1] / 480)


BOOST = 1.10      # a 120x240 V primary, 12/24 V secondary buck-boost wired to boost 208 V by 24/240 (BOM line C08)
LASER_INPUT = [
    # maker, input range (V), source
    ("IPG YLR (1 kW)", (200.0, 240.0), "IPG YLR-series data sheet: 200-240 VAC (power_budget.py IPG_YLR)"),
    ("JPT YDFLC (1 kW)", (198.0, 242.0), "JPT: 220 VAC; +/-10 % assumed (power_budget.py)"),
    ("Raycus RFL-C1000 (1 kW, the BOM's L01)", (198.0, 242.0),
     "the RFL-C1000's user guide, Table 5: 220 VAC +/-10 % (power_budget.py RAYCUS_C1000)"),
    ("Raycus RFL-C, other guides (1 kW)", (207.0, 253.0), "an RFL-C user guide, section 2.6: 230 VAC +/-10 % "
     "(power_budget.py); which applies depends on the unit bought"),
]
SUPPLIES = [
    # label, range at the laser (V), factor from the circuit to the laser, what the threshold is stated against
    ("208 V circuit (C84.1 Range A at the equipment)", UTIL_208_RANGE_A, 1.0, "the 208 V circuit"),
    ("208 V circuit with a 10 % boost (buck-boost, BOM C08)", (UTIL_208_RANGE_A[0] * BOOST, UTIL_208_RANGE_A[1] * BOOST),
     BOOST, "the 208 V circuit"),
    ("231 V from the transformer, the DED alone (c'1-c'3): 432-504 V on the 480 V side, the drop at the DED's load",
     None, 1.0, "the 231 V secondary"),
    ("231 V from the transformer, both running (c''): the drop at the atomizer's 32 A plus the DED's", None, 1.0,
     "the 231 V secondary"),
]


def voltage_rows() -> list[dict]:
    rows = []
    ded_alone = load("c40i", LASER_1KW)
    both = PB.fact("atomizer_amps") + load("c60p60", LASER_1KW)
    ranges = [s[1] for s in SUPPLIES[:2]] + [sec_231(ded_alone), sec_231(both)]
    for maker, (lo, hi), src in LASER_INPUT:
        for (label, _, factor, base), (vmin, vmax) in zip(SUPPLIES, ranges):
            if vmin >= lo and vmax <= hi:
                verdict = "inside over the whole range"
            elif vmin < lo and vmax > hi:
                verdict = "outside at both ends"
            elif vmin < lo:
                verdict = f"below the laser's floor if {base} falls under {lo / factor:.0f} V"
            else:
                verdict = f"above the laser's ceiling if {base} rises over {hi / factor:.0f} V"
            rows.append(dict(laser=maker, supply=label, v_min=round(vmin, 1), v_max=round(vmax, 1),
                             laser_range=f"{lo:.0f}-{hi:.0f} V", verdict=verdict, source=src))
    return rows


# ----------------------------------------------------------------------------------------------------------------
# 4. Interlock options for "the atomizer and the DED never run together" (routes c'1-c'3)
# ----------------------------------------------------------------------------------------------------------------
INTERLOCKS = [
    dict(key="c'1", name="One receptacle, two plugs",
         how="The DED gets the same IEC 60309 32 A 3P+N+PE (380-415 V, red, 6 h) plug as the atomizer and uses the "
             "existing receptacle. Only one machine can be plugged in.",
         lockout="Unplug, and lock the plug (cord-and-plug equipment under the user's exclusive control, "
                 "OSHA 1910.147(a)(2)(iii)(A))",
         facility="Confirm the receptacle may serve either machine and that its rating suits the 40 A fuses; label it",
         limits="The DED must stand within a cord's reach of the receptacle; a person swaps 32 A plugs, switched off "
                "first"),
    dict(key="c'2", name="A double-throw safety switch",
         how="A 60 A, 600 V, three-pole, double-throw (manual transfer) switch after the existing fused disconnect, "
             "feeding either the atomizer's receptacle or a new one for the DED. It can't connect both.",
         lockout="Padlock the switch in OFF, or in the other machine's position",
         facility="Mount the switch, re-terminate the atomizer's feed, run conduit and a receptacle for the DED",
         limits="Both stay plugged in; the switch needs NEC 110.26 working space near the transformer"),
    dict(key="c'3", name="A panel with key-interlocked breakers",
         how="A small 480Y/277 V-rated panelboard on the secondary (a 120/240 V loadcenter can't take 400 V), with a "
             "three-pole breaker for the atomizer and one for the DED; a trapped-key interlock lets only one close",
         lockout="Lock either breaker open; the key stays trapped in the closed one",
         facility="A panel, breakers, two key interlocks, feeders to both machines, labels",
         limits="The most work and the longest lead time; room for later loads on the secondary"),
    dict(key="c'4", name="Interlocked contactors (not recommended)",
         how="Two contactors with a mechanical interlock, chosen by a selector switch, in a listed control panel",
         lockout="Needs its own disconnect for lockout",
         facility="A UL 508A control panel, designed and built",
         limits="More parts and a control circuit to fail; no simpler than c'2"),
]


# ----------------------------------------------------------------------------------------------------------------
# 5. Cost and lead time (estimates from public contractor, wage and distributor data; not quotes)
# ----------------------------------------------------------------------------------------------------------------
# SOURCES: key -> (URL, what it gives). All read 2026-12-17 (READ). Distributor web prices run above what a
# contractor pays (Crescent shows "save with job pricing"; se.com prices are list, "subject to a trade discount").
SOURCES: dict[str, tuple[str, str]] = {
    "nedes23": ("https://nedesestimating.com/storage/2023/12/electricla_stimate_bild_bear.pdf",
                "a commercial estimating service's sample (Dec 2023): 3/4 in. EMT 0.062 h/LF, #8 THHN 0.010 h/LF, "
                "#10 0.008 h/LF, a 2-pole breaker 0.400 h, a 2-pole 30 A disconnect 0.850 h, at $98.06/h; material "
                "#8 $0.61/LF, #10 $0.58/LF, EMT $1.86/LF, a 2-pole 60 A breaker $185.14; markups 15 % OH&P, 3 % "
                "insurance, 5 % contingency"),
    "nedes23b": ("https://nedesestimating.com/storage/2023/12/technical_college.pdf",
                 "the same service (Oct 2023): 3/4 in. EMT 0.056 h/LF, #8 0.009 h/LF, a 2-pole breaker in a panel "
                 "0.288 h, at $95.00/h"),
    "neca": ("https://championfiberglass.com/neca-labor-rates/",
             "NECA Manual of Labor Units 2025-2026 as a vendor reproduces it: 3/4 in. EMT 5.0 h per 100 ft"),
    "ecm": ("https://www.ecmweb.com/",
            "EC&M 'Essential Estimating Tips' (Dec 2023): labor factors of 5 % for occupied premises and 7 % lost time"),
    "gsa": ("https://api.gsa.gov/acquisition/calc/v3/api/ceilingrates/?keyword=Electrician",
            "GSA CALC ceiling rates for 578 electrician labor categories: median $100.10/h, middle half $78.41-128.14/h"),
    "weber": ("https://apps.weber.edu/wsuimages/facilities/FY2027%20Labor%20Rates.pdf",
              "Weber State University facilities, FY2027: trades and design services $50.75/h"),
    "uvu": ("https://www.uvu.edu/facilities/maintenance/docs/uvu-labor_rates.pdf",
            "Utah Valley University facilities labor rates 2023-24: electrical $56/h (from a search snippet; the PDF "
            "now returns 404)"),
    "cub": ("https://www.colorado.edu/fm/media/2587",
            "CU Boulder Facilities Management FY2027 charge rates: electrical $110.38/h, engineer professional "
            "$135.68/h"),
    "ucsd": ("https://facilityservices.ucsd.edu/operations/rates.html", "UC San Diego Facilities: electrician $144.25/h"),
    "bls": ("https://www.bls.gov/regions/mountain-plains/news-release/2026/occupationalemploymentandwages_provo_20260813.htm",
            "BLS OEWS May 2025: electricians in Provo-Orem earn a mean $30.35/h (a wage, not a billed rate)"),
    "provo": ("https://www.utah.gov/pmn/files/1357219.pdf",
              "Provo City consolidated fee schedule in a 2025-12-02 council packet (pp. 42-44): commercial electrical "
              "$175, electrical inspection $75, plan review 65 % of the building permit fee"),
    "qob240": ("https://www.se.com/us/en/product/QOB240/", "Square D QOB240 2-pole 40 A bolt-on: $91.54 list"),
    "br240": ("https://elliottelectric.com/P/Item/ETN/BR240", "Eaton BR240 2-pole 40 A: $30.34"),
    "br250": ("https://elliottelectric.com/P/Item/ETN/BR250", "Eaton BR250 2-pole 50 A 120/240 V 10 kA: $33.85 each"),
    "qob250": ("https://www.se.com/us/en/product/QOB250/", "Square D QOB250 2-pole 50 A 120/240 V 10 kA: $91.54 list"),
    "qob240h": ("https://www.crescentelectric.com/product/193763/qob240h-miniature-circuit-breaker-40-amp-2-pole-120240v",
                "Square D QOB240H: $274.65"),
    "thhn8": ("https://www.elliottelectric.com/P/Item/COP/THHN8RDPCS/", "#8 THHN copper: $0.73/ft"),
    "thhn10": ("https://www.elliottelectric.com/P/Item/COP/THHN10STGN500/", "#10 THHN copper: $0.39/ft"),
    "emt34": ("https://www.elliottelectric.com/P/Item/CON/EMT34/", "3/4 in. EMT: $10.90 per 10 ft"),
    "du222rb": ("https://www.se.com/us/en/product/DU222RB/", "Square D DU222RB 60 A 240 V 2-pole non-fused: $353.00 list"),
    "dg222ugb": ("https://www.crescentelectric.com/product/8362/eaton-general-duty-non-fusible-safety-switch-single-throw-60-a-nema-1-indoor-painted-steel-two-pole-two-wire-240-v",
                 "Eaton DG222UGB 60 A 2-pole non-fused, NEMA 1: $483.76"),
    "hbl9367": ("https://www.crescentelectric.com/product/8149/straight-blade-devices-receptacles-rtp-industrial-grade-2-pole-3-wire-grounding-50a-250v-6-50r-black-single-pack",
                "Hubbell HBL9367 NEMA 6-50R: $64.58"),
    "nf418": ("https://www.se.com/us/en/product/NF418L1C/",
              "Square D NF418L1C panel interior, 125 A main lugs, 18 spaces, 480Y/277 V (600Y/347 V max): $1,838.00 "
              "list ($2,006.49 at Crescent); box MH32 $113.00 list ($140.60 Crescent); front NC32S $527.00 list"),
    "edb3": ("https://www.se.com/us/en/product/EDB34020/",
             "Square D EDB34020 3-pole 480Y/277 V breaker: $669.00 list ($808.74 at Crescent); the 40 A size taken at "
             "the same price (estimate)"),
    "kirk": ("https://www.crescentelectric.com/product/885619/eaton-molded-case-circuit-breaker-accessory-key-interlock-kit-kirk-key-interlock-kit-lg-frame-frame-j-k-series-g",
             "Eaton KYKLG Kirk-key mounting kit $575.06; KYK6 $840.60; MBRLCKK $1,000.89 (Crescent, out of stock); the "
             "lock itself is bought separately from the lock's maker"),
    "hdl": ("https://www.se.com/us/en/product/HDL36070/",
            "Square D HDL36070, 70 A 3-pole 600 V breaker: $1,328.00 list (HDA36070 $1,361.00)"),
    "homewyse": ("https://www.homewyse.com/services/cost_to_install_appliance_circuit.html",
                 "an appliance circuit (one breaker, up to 40 ft of cable, two boxes): $741-910 national average, May "
                 "2026 (residential)"),
    "lead_dist": ("https://eepower.com/tech-insights/transformer-supply-chain-woes-persist-as-energy-demand-grows/",
                  "distribution transformers averaged 30 weeks in Q2 2025; small dry-type units ship from stock "
                  "(elscotransformers.com, Jan 2026: stock in 24-48 h, custom 10-12 weeks)"),
    "stock": ("https://www.crescentelectric.com/",
              "in stock on the day read: NF418L1C, EDB34020, DU222RB (Crescent); BAB2040, GHB2040 (Elliott). Out of "
              "stock: the Kirk-key kits (Crescent)"),
    "byuvcl": ("https://github.com/vertical-cloud-lab/byu-vcl/blob/32cb492/docs/lab-tour/electrical/README.md",
               "CB 154 as built (videos of 2026-12-16): the 45 kVA transformer, its two 60 A disconnects, the 40 A "
               "fuses and the twist-lock"),
    "dtu362": ("https://www.se.com/us/en/product/DTU362/",
               "Square D DTU362, 60 A 600 V 3-pole double-throw non-fused, Type 1: $1,254.00 list, 'normally stocked' "
               "($1,455.54 at Crescent, out of stock)"),
    "dt362ugk": ("https://elliottelectric.com/P/Item/CHD/DT362UGK",
                 "Eaton DT362UGK, the same in heavy duty: $2,540.46 (Elliott, built to order); $2,074.11 on sale at RSP "
                 "Supply, Salt Lake City, 'usually ships same day or next day' (rspsupply.com)"),
    "sn0310": ("https://www.se.com/us/en/product/SN0310/",
               "Square D SN0310 solid neutral to 100 A: $114.00 list (Eaton's DT100NK is $314.72 at Crescent); check it "
               "fits the DTU362"),
    "me532r6w": ("https://lockingpowercords.com/product/532r6w-outtlet",
                 "Mennekes ME532R6W, IEC 60309 32 A 3P+N+PE 220-380/240-415 V receptacle, red, UL listed: $137.50"),
    "cd532r6w": ("https://www.mrosupply.com/electrical/2848840_cd532r6w_cooper-wiring/",
                 "Cooper CD532R6W, the same type: $169.77; Hubbell's HBL530R6W is $338-485 in search summaries (Zoro, RS "
                 "with a 16-week lead time), and its BB301W back box about $99-217"),
    "hbl530p6w": ("https://www.mrosupply.com/electrical/5018352_hbl530p6w_hubbell-wiring/",
                  "Hubbell HBL530P6W, the matching 30/32 A 3P+N+PE plug: $394.67 (the DED side, not Facilities')"),
    "frsr60": ("https://www.elliottelectric.com/P/Item/BUS/FRSR60/",
               "Bussmann FRS-R-60, 60 A 600 V RK5 time-delay fuse: $70.93 each, 2,896 in stock (FRS-R-40 the same price); "
               "$38-47 elsewhere in search summaries"),
    "edb34040": ("https://www.crescentelectric.com/product/169671/mini-circuit-breaker-e-frame-40a-3-pole-480y277-vac-25-ka-max-bolt-on",
                 "Square D EDB34040, 40 A 3-pole 480Y/277 V: $808.74 at Crescent, in stock ($669.00 list, as are the 30 "
                 "and 60 A sizes)"),
    "ghb3060": ("https://www.elliottelectric.com/P/Item/ETN/GHB3060/",
                "Eaton GHB3060, 60 A 3-pole 277/480 V bolt-on: $549.50, 1,442 in stock"),
    "hdl36060": ("https://www.se.com/us/en/product/HDL36060/",
                 "Square D HDL36060, 60 A 3-pole 600 V: $1,088.00 list, stocked"),
    "fdb3060": ("https://www.elliottelectric.com/P/Item/ETN/FDB3060/",
                "Eaton FDB3060, 60 A 3-pole 600 V: $1,310.79, built to order"),
    "nf418l1": ("https://www.se.com/us/en/product/NF418L1/",
                "Square D NF418L1, the aluminum-bus interior: $1,446.00 list; Schneider's NF catalog may pair it with an "
                "MH26 box rather than the MH32 (search summary)"),
    "fpcat": ("https://federalpacific.com/wp-content/uploads/2026/04/FP-600V-Transformer-Catalog.pdf",
              "Federal Pacific's 600 V catalog lists the T48LH40-45 (45 kVA, 480 delta to 400Y/231 V, 455 lb, wall bracket "
              "WMB-4) as a stock unit; no public price"),
    "lead_panel": ("https://www.techenergyamerica.com/blog/commercial-panelboard-upgrade-arizona",
                   "an Arizona dealer's blog (May 2026): Square D NQ/NF panelboards same week from stock, 3-4 weeks from "
                   "the factory; Eaton PRL-1 5-7 weeks from the factory"),
    "dk": ("[`digikey-2026-12-17.csv`](../digikey-2026-12-17.csv) (Digi-Key Product Information API v4, "
           "scripts/vendor_api.py, 09:05-09:10 UTC)",
           "Bussmann FRS-R-60 $96.49 (one), $73.81 (ten), 8 in stock, FRS-R-40 $109.98; Eaton BR120 $18.00, BR215, "
           "BR220, BR230 and BR240 $40.25; Square D QOB120 $39.80, QOB220, QOB240 and QOB260 $91.54; Square D DU221RB "
           "(30 A 2-pole non-fused) $177.00, DU222RB (60 A) $353.00, DU322RB (60 A 3-pole) $443.00; Eaton L2130RW "
           "(NEMA L21-30R) $70.29, AHIGL2130R $30.80, AHCL2130P (L21-30P plug) $27.35; Eaton 1877A (5-20R) $3.92, "
           "1876A (6-20R) $4.81. Hubbell's wiring devices and IEC 60309 receptacles aren't on Digi-Key"),
    "thhn12": ("https://www.elliottelectric.com/P/Item/COP/THHN12STBK500/", "#12 THHN copper: $0.26/ft"),
    "emt12": ("https://www.elliottelectric.com/P/Item/CON/EMT12/", "1/2 in. EMT: $0.63/ft ($6.26 per 10 ft)"),
    "dk18": ("[`digikey-2026-12-18.csv`](../digikey-2026-12-18.csv) (Digi-Key Product Information API v4, keyword "
             "search, 2026-12-18 01:44 UTC)",
             "NEMA L6-20R locking receptacles: ELEGRP L0620RL $15.99, Eaton AHCL620R $28.74, Molex 1301470048 $72.71; "
             "Eaton AHCL620P (L6-20P plug) $21.84; the 50 A 125/250 V 3-pole 4-wire locking receptacle CS6369: AC "
             "Connectors $73.94, Eaton $83.87 each in tens"),
    "walk": (PB.WALK, "Facilities' walkthrough of CB 154, 2026-12-17, as recorded in issue 455: 208 V confirmed at the "
                      "sink's twist-lock; no 220/240 V without a transformer; a new 208 V circuit of about 30 A for "
                      "FT-1's laser through an existing conduit, about $1,000 and about a day of work; the receptacle "
                      "picked from the laser's cut sheet"),
    "suggest": (PB.SUGGEST.split(", ")[1], "Sterling's follow-up in issue 512, 2026-12-17: Facilities picks the "
                                           "receptacle; NEMA L6-20R was suggested"),
    "estimate": ("", "estimate"),
}

# PRICES: key -> (low $, high $, unit, source keys, note)
PRICES: dict[str, tuple[float, float, str, str, str]] = {
    "brk_2p40": (30.34, 274.65, "each", "br240 qob240 qob240h dk", "2-pole 40 A breaker to match panel 1PA, whose make "
                 "is not known: Eaton BR240 ($30.34 Elliott, $40.25 Digi-Key) to Square D QOB240H"),
    "brk_2p50": (33.85, 300.0, "each", "br250 qob250 estimate", "2-pole 50 A breaker to match panel 1PA, whose make "
                 "is not known: Eaton BR250 ($33.85 Elliott) to Square D QOB250 ($91.54 list), up to a high-interrupting "
                 "version (the $300 top is an estimate, as for 60 A). Digi-Key's API was over its daily quota on "
                 "2026-12-17, so these come from the sellers' pages"),
    "brk_2p60": (60.0, 300.0, "each", "nedes23 dk estimate", "2-pole 60 A breaker (Square D QOB260 $91.54 at Digi-Key; "
                 "NEDES's material $185; the range is an estimate, up to a high-interrupting version)"),
    "thhn8": (0.61, 0.85, "ft", "nedes23 thhn8", "#8 THHN copper (NEDES $0.61; Elliott $0.73; high +15 %)"),
    "thhn6": (1.00, 1.45, "ft", "estimate", "#6 THHN copper (estimate: about 1.6x #8)"),
    "thhn10": (0.39, 0.58, "ft", "thhn10 nedes23", "#10 THHN copper (Elliott $0.39; NEDES $0.58)"),
    "emt34": (1.09, 1.86, "ft", "emt34 nedes23", "3/4 in. EMT (Elliott $1.09/ft; NEDES $1.86/LF with fittings)"),
    "fittings": (60.0, 200.0, "lot", "estimate", "boxes, connectors, straps, a pull box"),
    "disc_2p60": (353.0, 483.76, "each", "du222rb dg222ugb dk", "60 A 2-pole non-fused safety switch, lockable "
                  "(Square D DU222RB $353.00 at se.com and Digi-Key)"),
    "rcpt_50": (64.58, 150.0, "each", "hbl9367 dk18 estimate", "NEMA 14-50R or 6-50R and its box (box estimate); "
                "the locking 50 A 125/250 V CS6369 is $73.94-83.87 (Digi-Key, 2026-12-18), inside the same range"),
    "rcpt_ps60": (300.0, 700.0, "each", "estimate", "60 A pin-and-sleeve receptacle (UL 60 A, 4 pins: two hots, neutral, "
                  "ground) and its box: a 50 A receptacle can't go on a 60 A circuit (NEC 210.21(B)(1)); estimate"),
    "iec_rcpt60": (400.0, 1000.0, "each", "estimate", "IEC 60309 63 A (UL 60 A) 3P+N+PE 380-415 V receptacle, red, for "
                   "the DED behind the VH362's 40 A fuses: a 32 A (UL 30 A) one would be under its circuit's rating "
                   "(NEC 210.21(B)(1)); estimate"),
    "rcpt_l2130": (55.0, 150.0, "each", "dk estimate", "NEMA L21-30R receptacle and box at the DED (Eaton AHIGL2130R "
                   "$30.80 each in 50s to L2130RW $70.29 each in 10s at Digi-Key, which sells neither singly; the box "
                   "$25-80, estimate)"),
    "iec_rcpt": (137.50, 485.0, "each", "me532r6w cd532r6w", "IEC 60309 32 A 3P+N+PE 380-415 V receptacle, red: "
                 "Mennekes ME532R6W $137.50 to Hubbell HBL530R6W about $485 (search summary)"),
    "iec_box": (60.0, 220.0, "each", "cd532r6w estimate", "a back box for it (Hubbell BB301W about $99-217 in search "
                "summaries)"),
    "dt_switch": (1254.0, 2540.46, "each", "dtu362 dt362ugk", "60 A 600 V 3-pole double-throw non-fused switch: Square D "
                  "DTU362 $1,254 list to Eaton DT362UGK $2,540"),
    "dt_neutral": (114.0, 314.72, "each", "sn0310", "a solid neutral kit for it (Square D SN0310 to Eaton DT100NK)"),
    "nf_panel": (2086.0, 2747.0, "each", "nf418 nf418l1", "480Y/277 V-rated panel: NF418L1 (aluminum) or NF418L1C "
                 "(copper) interior, MH32 box, NC32S front"),
    "brk_3p480": (669.0, 808.74, "each", "edb3 edb34040", "3-pole 480Y/277 V bolt-on breaker for the NF panel "
                  "(Square D EDB), 30-60 A"),
    "kirk_kit": (575.06, 1000.89, "each", "kirk", "Kirk-key mounting kit for a breaker"),
    "kirk_lock": (300.0, 700.0, "each", "estimate", "Kirk lock and key (estimate; a search snippet showed $300)"),
    "fuse_60": (38.0, 96.49, "each", "frsr60 dk", "Bussmann FRS-R-60 (60 A, RK5) fuse: $38-47 in search summaries, "
                "$70.93 at Elliott, $96.49 for one at Digi-Key ($73.81 each for ten)"),
    "brk_1lh60": (549.50, 1310.79, "each", "ghb3060 hdl36060 fdb3060", "60 A 3-pole 480 V breaker for panel 1LH, whose "
                  "make and frame are not known: Eaton GHB3060 $549.50 to FDB3060 $1,311 (Square D HDL36060 $1,088 "
                  "list)"),
    "disc_100": (900.0, 2500.0, "each", "estimate", "100 A 600 V 3-pole safety switch (fused on the secondary)"),
    "labels": (50.0, 200.0, "lot", "estimate", "labels and an updated panel directory"),
    # the LPBF's circuits, priced the same way in circuits.py (Facilities' work, outside FT-1's hardware cap)
    "brk_1p20": (18.0, 39.80, "each", "dk", "1-pole 20 A breaker to match panel 1PA: Eaton BR120 $18.00 to Square D "
                 "QOB120 $39.80 (Digi-Key)"),
    "brk_2p20": (40.25, 91.54, "each", "dk", "2-pole 15 or 20 A breaker: Eaton BR215 or BR220 $40.25 to Square D QOB220 "
                 "$91.54 (Digi-Key)"),
    "disc_2p30": (177.0, 260.0, "each", "dk estimate", "30 A 2-pole non-fused safety switch, lockable, as the laser's "
                  "disconnect within reach (Square D DU221RB $177.00 at Digi-Key; high +45 %, estimate)"),
    "rcpt_520": (15.0, 45.0, "each", "dk estimate", "NEMA 5-20R single receptacle, box and cover (Eaton 1877A $3.92 "
                 "each in 100s at Digi-Key; an industrial-grade device and the box, estimate)"),
    "rcpt_620": (15.0, 45.0, "each", "dk estimate", "NEMA 6-20R single receptacle, box and cover (Eaton 1876A $4.81 "
                 "each in 100s at Digi-Key; an industrial-grade device and the box, estimate)"),
    "rcpt_l620": (26.0, 100.0, "each", "dk18 suggest estimate", "NEMA L6-20R locking receptacle, box and cover, the "
                  "one suggested for FT-1's laser (ELEGRP L0620RL $15.99, Eaton AHCL620R $28.74 to Molex 1301470048 "
                  "$72.71 at Digi-Key, 2026-12-18; the box and cover $10-30, estimate)"),
    "thhn12": (0.26, 0.40, "ft", "thhn12 estimate", "#12 THHN copper (Elliott $0.26; high +50 %, estimate)"),
    "emt12": (0.63, 1.20, "ft", "emt12 estimate", "1/2 in. EMT (Elliott $0.63/ft; high with fittings, estimate)"),
}

# LABOR: key -> (low h, high h, per, source keys)
LABOR: dict[str, tuple[float, float, str, str]] = {
    "mobilize": (2.0, 4.0, "job", "estimate"),
    "emt34": (0.050, 0.065, "ft", "neca nedes23 ecm"),          # NECA 5.0 h/100 ft to NEDES 0.062 h/LF + 5 % occupied
    "wire8": (0.009, 0.010, "ft per conductor", "nedes23b nedes23"),
    "wire6": (0.011, 0.013, "ft per conductor", "estimate"),
    "wire10": (0.008, 0.008, "ft per conductor", "nedes23"),
    "brk2p": (0.288, 0.400, "each", "nedes23b nedes23"),
    "disc": (0.85, 1.5, "each", "nedes23 estimate"),            # NEDES's 2-pole 30 A; 60 A and 3-pole take longer
    "rcpt": (0.5, 1.0, "each", "estimate"),
    "dt_switch": (2.0, 4.0, "each", "estimate"),
    "panel": (6.0, 12.0, "each", "estimate"),
    "brk3p": (0.5, 1.0, "each", "estimate"),
    "kirk": (1.0, 2.0, "each", "estimate"),
    "fuses": (0.5, 1.0, "set", "estimate"),
    "brk_1lh": (2.0, 4.0, "each", "estimate"),                  # a 480 V panel: lockout and an outage window
    "test": (1.0, 3.0, "job", "estimate"),
    "emt12": (0.040, 0.055, "ft", "neca nedes23 estimate"),     # 1/2 in.: about 80-85 % of the 3/4 in. hours (estimate)
    "wire12": (0.006, 0.008, "ft per conductor", "nedes23 estimate"),   # #10 is 0.008 h/LF
    "brk1p": (0.2, 0.3, "each", "nedes23 estimate"),            # NEDES's 2-pole is 0.288-0.400 h
}
RATE = (55.0, 100.0, 150.0)     # $/h billed: Utah public universities' shops (Weber State $50.75, UVU $56); the GSA
                                # median $100.10 and NEDES's $95-98; UC San Diego's $144.25 and contractors
RATE_SRC = "weber uvu gsa nedes23 ucsd"
ENG_RATE = 135.68               # $/h, CU Boulder's engineer professional, FY2027 (BYU's rate is question E3)
MARKUP = 0.15        # NEDES's overhead and profit on trade cost
CONTINGENCY = 0.15   # estimate: unknowns in an occupied, renovated room (NEDES carried 5 % on new work)


def ft(m: float) -> float:
    return m / 0.3048


def _worst(scen_key: str, laser_key: str, mode: str = "strict") -> str:
    """'25.3 of 24 A': the worst line's current against the scenario's limit, for the routes' limits text."""
    r = PB.check(SCEN[scen_key], next(la for la in PB.LASERS if la["key"] == laser_key), mode)
    return f"{r['worst_a']:.1f} of {r['limit_a']:g} A"


def _route_defs(case: str = "expected") -> list[dict]:
    """The routes with quantities at the low, expected or high run lengths (each with 10 % for bends and slack)."""
    run = RUN_M["expected"]
    rb = ft(RUN_M[case]) * 1.1
    rc = ft(RUN_C_M[case]) * 1.1
    rp = ft(RUN_PRIMARY_M[case]) * 1.1
    rt = ft(RUN_TL_M[case]) * 1.1

    def wire(scen_key, laser_key, ocpd):
        """#8 or #6: the conductor routes.py's sizing picks at this case's run (voltage drop under 3 %)."""
        la = next(x for x in PB.LASERS if x["key"] == laser_key)
        size = conductor_for(ocpd, PB.check(SCEN[scen_key], la, "strict")["worst_a"], V1PA, RUN_M[case], 1)["size"]
        if size not in ("8", "6"):
            raise ValueError(f"{scen_key}: #{size} has no price")
        return size

    w40, w50 = wire("b40", LASER_1KW["key"], 40), wire("b50", "L1000r", 50)
    return [
        dict(key="b''", scen="b3ph", name="The existing 120/208 V three-phase 30 A twist-lock, if its circuit is free",
             facility="Confirm the circuit is free and dedicated, label it, and extend it in EMT from the sink into the "
                      f"enclosure (about {RUN_TL_M['expected']:.0f} m) to an L21-30R at the DED; blank the sink's "
                      "receptacle so the circuit serves the DED only",
             material=[("rcpt_l2130", 1), ("emt34", lambda: rt), ("thhn10", lambda: 5 * rt),
                       ("fittings", 1), ("labels", 1)],
             labor=[("mobilize", 0.5), ("emt34", lambda: rt), ("wire10", lambda: 5 * rt), ("rcpt", 1),
                    ("test", 0.5)],
             design_h=(0, 2), permit=(0, 250), lead_wk=(0.5, 3),
             ded="an L21-30P plug and cord; the laser across two phases, the heater across another pair; a 208 to "
                 "230 V buck-boost (BOM C08) unless the circuit holds its voltage (A6), as for (b')",
             limits=f"if the circuit is free; JPT or IPG class 1 kW only: not the Raycus RFL-C1000 "
                    f"({_worst('b3ph', 'L1000r')} on its worst line); a GFCI breaker, if the sink requires one "
                    "(A7), may trip on the laser's leakage"),
        dict(key="b'", scen="b40", name=f"A new {V1PA} V 40 A two-pole circuit (with a neutral) from panel 1PA",
             facility="A 2-pole 40 A breaker in 1PA, #8 copper (two hots and a neutral) and a #10 ground in 3/4 in. EMT, "
                      f"about {run:.0f} m, to a lockable 60 A disconnect and a 50 A receptacle at the DED (NEMA "
                      "14-50R, or the locking CS6369, picked from the laser's cut sheet), or hardwired",
             material=[("brk_2p40", 1), (f"thhn{w40}", lambda: 3 * rb), ("thhn10", lambda: rb),
                       ("emt34", lambda: rb), ("fittings", 1), ("disc_2p60", 1), ("rcpt_50", 1),
                       ("labels", 1)],
             labor=[("mobilize", 1), ("emt34", lambda: rb), (f"wire{w40}", lambda: 3 * rb),
                    ("wire10", lambda: rb), ("brk2p", 1), ("disc", 1), ("rcpt", 1), ("test", 1)],
             design_h=(0, 8), permit=(0, 250), lead_wk=(2, 8),
             ded="a 14-50P cord; a 208 to 230 V buck-boost (BOM C08) unless the panel holds its voltage (A6)",
             limits=f"JPT or IPG class 1 kW with every load at its maximum; the Raycus RFL-C1000 draws "
                    f"{_worst('b40', 'L1000r')}, so it needs 50 A (b'50), or the heater capped while the laser is on "
                    f"({_worst('b40', 'L1000r', 'managed')}) if Facilities accepts that (A10)"),
        dict(key="b'50", scen="b50", name=f"A new {V1PA} V 50 A two-pole circuit (for the BOM's Raycus)",
             facility="As (b') with a 50 A breaker: #8 copper (75 C terminations; #6 on a long run, for voltage "
                      "drop), the same disconnect and 50 A receptacle",
             material=[("brk_2p50", 1), (f"thhn{w50}", lambda: 3 * rb), ("thhn10", lambda: rb),
                       ("emt34", lambda: rb), ("fittings", 1), ("disc_2p60", 1), ("rcpt_50", 1),
                       ("labels", 1)],
             labor=[("mobilize", 1), ("emt34", lambda: rb), (f"wire{w50}", lambda: 3 * rb),
                    ("wire10", lambda: rb), ("brk2p", 1), ("disc", 1), ("rcpt", 1), ("test", 1)],
             design_h=(0, 8), permit=(0, 250), lead_wk=(2, 8),
             ded="a 14-50P cord; the buck-boost as for (b')",
             limits=f"the BOM's Raycus RFL-C1000 with every load at its maximum ({_worst('b50', 'L1000r')}); not a "
                    f"1.5 kW laser ({_worst('b50', 'L1500w')})"),
        dict(key="b'60", scen="b60", name=f"A new {V1PA} V 60 A two-pole circuit (for a 1.5 kW laser)",
             facility="As (b') with a 60 A breaker, #6 copper and a 60 A pin-and-sleeve receptacle (a 50 A one "
                      "can't go on a 60 A circuit), or the DED hardwired to the disconnect",
             material=[("brk_2p60", 1), ("thhn6", lambda: 3 * rb), ("thhn10", lambda: rb),
                       ("emt34", lambda: rb), ("fittings", 1), ("disc_2p60", 1), ("rcpt_ps60", 1),
                       ("labels", 1)],
             labor=[("mobilize", 1), ("emt34", lambda: rb), ("wire6", lambda: 3 * rb),
                    ("wire10", lambda: rb), ("brk2p", 1), ("disc", 1), ("rcpt", 1), ("test", 1)],
             design_h=(0, 8), permit=(0, 250), lead_wk=(2, 8),
             ded="a hardwired feed or a 60 A pin-and-sleeve plug; the buck-boost as for (b')",
             limits="1.5 kW lasers; needs more of panel 1PA's capacity"),
        dict(key="c'1", scen="c40i30", name="One receptacle, two plugs: the DED shares the atomizer's IEC 60309 receptacle",
             facility="Confirm the receptacle's rating (B3: a 30 A listing on 40 A fuses doesn't meet NEC 210.21(B)(1) "
                      "for either machine) and that it may serve either machine; label it; nothing installed",
             material=[("labels", 1)],
             labor=[("mobilize", 0.5), ("test", 0.5)],
             design_h=(0, 2), permit=(0, 0), lead_wk=(0.5, 2),
             ded="an IEC 60309 32 A 3P+N+PE (380-415 V) plug and a five-wire cord; a 231 to 120 V control transformer "
                 "for the feeders",
             limits="never both at once; the DED within a cord's reach of the receptacle; a person swaps the plugs; "
                    "held to 24 A per phase if the receptacle is listed at 30 A (B3)"),
        dict(key="c'2", scen="c40i", name="A double-throw safety switch after the VH362, and a second receptacle",
             facility="A 60 A 600 V three-pole double-throw switch fed from the VH362, the atomizer's feed re-terminated, "
                      f"and a 63 A (UL 60 A) IEC 60309 receptacle for the DED about {RUN_C_M['expected']:.0f} m away "
                      "(it sits behind the 40 A fuses)",
             material=[("dt_switch", 1), ("dt_neutral", 1), ("iec_rcpt60", 1), ("iec_box", 1), ("thhn8", lambda: 4 * rc), ("thhn10", lambda: rc),
                       ("emt34", lambda: rc), ("fittings", 1), ("labels", 1)],
             labor=[("mobilize", 1), ("dt_switch", 1), ("emt34", lambda: rc), ("wire8", lambda: 4 * rc),
                    ("wire10", lambda: rc), ("rcpt", 1), ("test", 1)],
             design_h=(4, 15), permit=(0, 250), lead_wk=(3, 10),
             ded="a 63 A IEC 60309 plug and cord",
             limits="never both at once; both stay plugged in"),
        dict(key="c'3", scen="c40i30", name="A panel on the secondary with key-interlocked breakers",
             facility="A 480Y/277 V-rated panel fed from the VH362, a 3-pole breaker for each machine (30 A for the "
                      "DED), a Kirk-key interlock on each, and a 32 A (UL 30 A) receptacle for the DED",
             material=[("nf_panel", 1), ("brk_3p480", 2), ("kirk_kit", 2), ("kirk_lock", 2), ("iec_rcpt", 1), ("iec_box", 1),
                       ("thhn8", lambda: 4 * rc + 4 * 3.0), ("thhn10", lambda: rc), ("emt34", lambda: rc + 3.0),
                       ("fittings", 1), ("labels", 1)],
             labor=[("mobilize", 1), ("panel", 1), ("brk3p", 2), ("kirk", 2), ("emt34", lambda: rc + 3.0),
                    ("wire8", lambda: 4 * rc + 4 * 3.0), ("wire10", lambda: rc), ("rcpt", 1), ("test", 1)],
             design_h=(8, 30), permit=(0, 500), lead_wk=(4, 12),
             ded="the same plug and cord as (c'1), or hardwired",
             limits="never both at once; room for later loads on the secondary"),
        dict(key="c''", scen="c60p60", name="Both at once on the 45 kVA: a panel on the secondary, 60 A fuses, a 60 A "
                                           "primary breaker",
             facility="Breaker 1LH-2,4,6 raised from 40 to 60 A and the VH362's fuses from 40 to 60 A (with #6 "
                      "conductors where the present ones are smaller); a 480Y/277 V-rated panel after the VH362 with a "
                      "40 A 3-pole breaker for the atomizer and a 30 A 3-pole breaker for the DED",
             material=[("brk_1lh60", 1), ("fuse_60", 3), ("nf_panel", 1), ("brk_3p480", 2), ("iec_rcpt", 1), ("iec_box", 1),
                       ("thhn6", lambda: 3 * rp + 4 * 3.0), ("thhn10", lambda: rp + rc), ("thhn8", lambda: 4 * rc),
                       ("emt34", lambda: rc + 3.0), ("fittings", 1.5), ("labels", 1)],
             labor=[("mobilize", 1.5), ("brk_1lh", 1), ("wire6", lambda: 3 * rp + 4 * 3.0), ("wire10", lambda: rp + rc),
                    ("fuses", 1), ("panel", 1), ("brk3p", 2), ("emt34", lambda: rc + 3.0), ("wire8", lambda: 4 * rc),
                    ("rcpt", 1), ("test", 1.5)],
             design_h=(12, 37), permit=(0, 500), lead_wk=(4, 12),
             ded="the same plug and cord as (c'1), or hardwired",
             limits=f"both at once: a JPT-class laser to {PB.largest_laser(SCEN['c60p60'], 'strict'):,} W, the Raycus "
                    "RFL-C1000 at 1 kW; prices re-pulling "
                    "the primary conductors in #6 in every case (they may already be big enough: question B1)"),
    ]


def route_cost(r: dict) -> dict:
    """Material, labor, design and permit for one route, as (low, expected, high) in dollars."""
    lines = []
    for key, qty in r["material"]:
        lo, hi, unit, src, note = PRICES[key]
        q = qty() if callable(qty) else qty
        lines.append(dict(item=key, note=note, qty=round(q, 1), unit=unit, low=q * lo, high=q * hi, src=src))
    mat = (sum(x["low"] for x in lines), 0.0, sum(x["high"] for x in lines))
    mat = (mat[0], (mat[0] + mat[2]) / 2, mat[2])
    hrs_lo = hrs_hi = 0.0
    labor_lines = []
    for key, qty in r["labor"]:
        lo, hi, per, src = LABOR[key]
        q = qty() if callable(qty) else qty
        hrs_lo += q * lo
        hrs_hi += q * hi
        labor_lines.append(dict(item=key, qty=round(q, 1), per=per, h_low=q * lo, h_high=q * hi, src=src))
    hrs = (hrs_lo, (hrs_lo + hrs_hi) / 2, hrs_hi)
    lab = tuple(h * rt for h, rt in zip(hrs, RATE))
    dh = r["design_h"]
    eng = (dh[0] * ENG_RATE, (dh[0] + dh[1]) / 2 * ENG_RATE, dh[1] * ENG_RATE)
    pm = r["permit"]
    permit = (pm[0], (pm[0] + pm[1]) / 2, pm[1])
    total = tuple((m * (1 + MARKUP) + l + e + p) * (1 + CONTINGENCY) for m, l, e, p in zip(mat, lab, eng, permit))
    return dict(material=mat, hours=hrs, labor=lab, design=eng, permit=permit, total=total, lines=lines,
                labor_lines=labor_lines)


def r500(x: float) -> int:
    return int(round(x / 500.0) * 500)


def money(x: float) -> str:
    """Prose rule: over $1,000 round to the nearest $500; under that, to $50."""
    return f"${r500(x):,}" if x >= 1000 else f"${int(round(x / 50.0) * 50):,}"


def money_range(lo: float, hi: float) -> str:
    a, b = money(lo), money(hi)
    return a if a == b else f"{a}-{b[1:]}"


# ----------------------------------------------------------------------------------------------------------------
# 6. Outputs
# ----------------------------------------------------------------------------------------------------------------
def capacity(scen_key: str) -> dict:
    s = SCEN[scen_key]
    lr = next(la for la in PB.LASERS if la["key"] == "L1000r")
    return dict(strict=PB.largest_laser(s, "strict"), managed=PB.largest_laser(s, "managed"),
                strict_raycus=PB.largest_laser(s, "strict", PB.WALL_PER_W_RAYCUS),
                fits_1kw=PB.check(s, LASER_1KW, "strict")["fits"],
                fits_raycus=PB.check(s, lr, "strict")["fits"], fits_raycus_managed=PB.check(s, lr, "managed")["fits"],
                fits_15kw=PB.check(s, LASER_15KW, "strict")["fits"])


def replace_block(path: Path, tag: str, body: str) -> None:
    text = path.read_text()
    a, b = f"<!-- {tag}:start -->", f"<!-- {tag}:end -->"
    if a not in text or b not in text:
        raise SystemExit(f"{path.name}: markers for {tag} not found")
    pre, rest = text.split(a, 1)
    _, post = rest.split(b, 1)
    path.write_text(pre + a + "\n" + body.rstrip("\n") + "\n" + b + post)


def _yn(ok: bool, managed_ok: bool | None = None) -> str:
    if ok:
        return "yes"
    if managed_ok:
        return "only with the heater capped (A10)"
    return "no"


def fits_table(routes: list[dict]) -> list[str]:
    """The short table for facilities-questions.md: what each route carries."""
    L = ["| Route | What Facilities would do | JPT-class 1 kW | BOM's Raycus 1 kW | Raycus 1.5 kW (the highest draw) | Largest laser, strict "
         "(JPT-class / Raycus-class) |", "|---|---|---|---|---|---|"]
    a = capacity("a208")
    a_ipg = PB.largest_laser(SCEN["a208"], "managed", PB.WALL_PER_W_IPG)
    L.append(f"| (a) 1PA-3,5 as it is, if 20 A at 208 V | nothing; FT-1's laser gets a new circuit instead (the walkthrough) | no | no | no | "
             f"{a['strict'] or 'none'} / {a['strict_raycus'] or 'none'} ({a['managed']:,} W JPT-class or {a_ipg:,} W "
             "IPG-class with the heater capped, A10) |")
    for r in routes:
        c = r["cap"]
        L.append(f"| ({r['key']}) {r['name']} | {r['facility']} | {_yn(c['fits_1kw'])} | "
                 f"{_yn(c['fits_raycus'], c['fits_raycus_managed'])} | {_yn(c['fits_15kw'])} | "
                 f"{c['strict']:,} W / {c['strict_raycus']:,} W |")
    c = capacity("c40")
    L.append(f"| (c) the 45 kVA as found, both running | nothing | no | no | no | none (the 40 A fuses leave "
             f"{PB.LIM['c40'][0]:.1f} A) |")
    return L


def request_table(routes: list[dict]) -> list[str]:
    """The table for facilities-request.md: capacity, cost and lead time, rounded for prose."""
    L = ["| Route | Carries (strict) | Both machines at once? | Facilities' cost, estimate (expected) | Lead time, "
         "estimate |", "|---|---|---|---|---|"]
    for r in routes:
        c, t = r["cap"], r["cost"]["total"]
        both = "no: interlocked" if r["scen"] in ("c40i", "c40i30") else "yes"
        carries = (f"to {c['strict']:,} W JPT-class, {c['strict_raycus']:,} W Raycus-class")
        L.append(f"| ({r['key']}) {r['name']} | {carries} | {both} | {money_range(t[0], t[2])} ({money(t[1])}) | "
                 f"{r['lead_wk'][0]:g}-{r['lead_wk'][1]:g} weeks |")
    return L


def write_md(routes, size_rows, volt_rows) -> str:
    L = ["# CB 154: routes to a circuit for CuDED-1's 1 kW laser (generated by `routes.py`; do not edit by hand)", "",
         f"For [issue 512](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/512), {READ}. Loads and CB 154 "
         "facts from [`../../design/power_budget.py`](../../design/power_budget.py) (imported). **Costs and lead "
         "times are estimates from public contractor, wage and distributor data, not quotes**; every input's source is "
         "in section 6. Prices over $1,000 are rounded to the nearest $500 in the tables below.", ""]
    L += ["## 1. The routes, what they carry, cost and lead time", ""]
    L += ["| Route | What Facilities would do | Carries, strict (JPT-class / Raycus-class) | Both at once? | "
          "Facilities' cost, low-high (expected) | Lead time | What the DED needs | Limits |",
          "|---|---|---|---|---|---|---|---|"]
    for r in routes:
        c, t = r["cap"], r["cost"]["total"]
        both = "no: interlocked" if r["scen"] in ("c40i", "c40i30") else "yes"
        L.append(f"| ({r['key']}) {r['name']} | {r['facility']} | {c['strict']:,} W / {c['strict_raycus']:,} W | "
                 f"{both} | {money_range(t[0], t[2])} ({money(t[1])}) | {r['lead_wk'][0]:g}-{r['lead_wk'][1]:g} "
                 f"weeks | {r['ded']} | {r['limits']} |")
    L += ["", "Cost = (material x (1 + markup) + labor + design + permit) x (1 + contingency), with "
          f"markup {MARKUP:.0%} (NEDES's overhead and profit), contingency {CONTINGENCY:.0%} (estimate), labor at "
          f"${RATE[0]:.0f} / {RATE[1]:.0f} / {RATE[2]:.0f} per hour (low / expected / high: Utah public universities' "
          f"facilities shops, the GSA median, UC San Diego) and design at ${ENG_RATE:.2f} per hour (CU Boulder's "
          "engineer rate). The low total takes every low input (prices, hours, rates and the shortest runs), the high every high input. Lead times are estimates: "
          "Facilities' queue is not known, and the parts were in stock at distributors on the day read except the "
          "Kirk-key kits.", ""]
    L += ["## 2. Cost breakdown (expected)", "", "| Route | Material | Labor, hours | Labor | Design | Permit | "
          "Total, low / expected / high |", "|---|---|---|---|---|---|---|"]
    for r in routes:
        c = r["cost"]
        L.append(f"| ({r['key']}) | ${c['material'][1]:,.0f} | {c['hours'][1]:.1f} | ${c['labor'][1]:,.0f} | "
                 f"${c['design'][1]:,.0f} | ${c['permit'][1]:,.0f} | ${c['total'][0]:,.0f} / ${c['total'][1]:,.0f} / "
                 f"${c['total'][2]:,.0f} |")
    L += ["", "Line items, at the expected run lengths (the low total takes the low prices at the low runs, the high total the high prices at the high runs):", "",
          "| Route | Item | Quantity | Low | High | Source |", "|---|---|---|---|---|---|"]
    for r in routes:
        for x in r["cost"]["lines"]:
            L.append(f"| ({r['key']}) | {x['note']} | {x['qty']:g} {x['unit']} | ${x['low']:,.0f} | ${x['high']:,.0f} | "
                     f"`{x['src']}` |")
        L.append(f"| ({r['key']}) | design, at ${ENG_RATE:.2f}/h | {r['design_h'][0]}-{r['design_h'][1]} h | "
                 f"${r['cost']['design'][0]:,.0f} | ${r['cost']['design'][2]:,.0f} | `cub estimate` |")
        L.append(f"| ({r['key']}) | permit and inspection | 1 | ${r['permit'][0]:,.0f} | ${r['permit'][1]:,.0f} | "
                 f"`provo estimate` |")
    L += ["", "Labor hours, at the expected run lengths:", "", "| Route | Task | Quantity | Low, h | High, h | Source |",
          "|---|---|---|---|---|---|"]
    for r in routes:
        for x in r["cost"]["labor_lines"]:
            L.append(f"| ({r['key']}) | {x['item']} | {x['qty']:g} {x['per']} | {x['h_low']:.1f} | {x['h_high']:.1f} | "
                     f"`{x['src']}` |")
    L += ["", "## 3. NEC sizing", "", "| Route | Case | Load, A | Breaker or fuse, A | Conductor | Ground | Voltage drop | "
          "Note |", "|---|---|---|---|---|---|---|---|"]
    for r in size_rows:
        L.append(f"| {r['route']} | {r['case']} | {r['load_a']:.1f} | {r['ocpd_a']} | {r['conductor']} | {r['egc']} | "
                 f"{r['vd_pct']:.1f} % | {r['note']} |")
    L += ["", "Copper THHN at 75 C (every termination rated 75 C; with a 60 C termination at 100 A or less, one size "
          "up for 60 A), ampacity at least the breaker and 125 % of the continuous load, voltage drop under 3 % at the "
          "load current. NFPA 70 (2023) Tables 310.16, 250.122 and Chapter 9 Table 8.", ""]
    L += ["## 4. The voltage at the laser", "", f"ANSI C84.1 Range A, as PacifiCorp's standard 1C.2.1 reproduces it "
          f"({C84}): a 208Y/120 V system may deliver 187-218 V at the equipment, 90-105 % of nominal. The 480 V side "
          "is judged the same way, 432-504 V at the transformer, so the 231 V secondary runs from 207.9 V less the drop "
          "across the transformer (at most its 4.30 % impedance times the fraction of full load drawn) to 242.6 V with "
          "no load, unless its taps (433-504 V, on the nameplate) are reset.", "",
          "| Laser | Supply | At the laser, V | Laser's range | Verdict |", "|---|---|---|---|---|"]
    for r in volt_rows:
        L.append(f"| {r['laser']} | {r['supply']} | {r['v_min']:.0f}-{r['v_max']:.0f} | {r['laser_range']} | "
                 f"{r['verdict']} |")
    L += ["", "So: on a 208 V route, ask for a reading at the panel under load (question A6) before buying the "
          "buck-boost (BOM C08). On the transformer, the 231 V secondary is inside IPG's, JPT's and the RFL-C1000's "
          "ranges at its nominal voltage; it passes IPG's 240 V or the RFL-C1000's and JPT's 242 V only if the "
          "building's 480 V sits at the top of its range with no load, which one of the nameplate's +2.5 % primary "
          "taps settles (question B2). At its floor, with both machines running on a weak day, it can dip under the "
          "207 V that the older RFL-C guides ask for, so that guide's units want a reading too.", ""]
    L += ["## 5. Never both at once: the interlock options (routes c'1-c'3)", "",
          "| Option | How | Lockout | What Facilities installs | Limits |", "|---|---|---|---|---|"]
    for i in INTERLOCKS:
        L.append(f"| ({i['key']}) {i['name']} | {i['how']} | {i['lockout']} | {i['facility']} | {i['limits']} |")
    L += ["", "With any of them the DED can't build while the atomizer melts. The campaign twin "
          "(`custom-ded/compare/`) runs the atomizer at most 3 days a week, one 6 h run a day, so the DED would keep "
          "the other days and the rest of a run day; the twin doesn't model that limit yet.", ""]
    L += ["## 6. Sources (all read " + READ + ")", "", "| Key | Source | What it gives |", "|---|---|---|"]
    for k, (url, what) in SOURCES.items():
        if k == "estimate":
            continue
        L.append(f"| `{k}` | {url} | {what} |")
    L += ["", "Inputs whose source key is `estimate` are the author's estimates. Not found in public data: hours for a "
          "480Y/277 V panelboard, a 3-pole switch or breaker, and a Kirk lock's price; BYU Physical Facilities' rates. "
          "PF's work-order pages ([pf.byu.edu/wo](https://pf.byu.edu/wo) and its FAQ, read 2026-12-17 through the "
          "lab's BYU network link because they refuse the runner) publish no shop rates: they say estimates are free, "
          "work over $800 typically gets one, and work over $5,000 needs a dean's or director's and a vice "
          "president's approval as a priority project.", ""]
    return "\n".join(L) + "\n"


def main() -> None:
    OUT.mkdir(exist_ok=True)
    size_rows = sizing()
    volt_rows = voltage_rows()
    routes = []
    by_case = {c: _route_defs(c) for c in ("low", "expected", "high")}
    for i, r in enumerate(by_case["expected"]):
        cost = route_cost(r)
        lo, hi = route_cost(by_case["low"][i]), route_cost(by_case["high"][i])
        for k in ("material", "hours", "labor", "design", "permit", "total"):
            cost[k] = (lo[k][0], cost[k][1], hi[k][2])
        routes.append(dict(r, cost=cost, cap=capacity(r["scen"])))
    (OUT / "routes.md").write_text(write_md(routes, size_rows, volt_rows))
    with (OUT / "routes.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["route", "name", "scenario", "largest_laser_strict_w", "largest_raycus_class_strict_w",
                    "fits_jpt_1kw", "fits_raycus_1kw_strict", "fits_raycus_1kw_managed", "fits_1p5kw",
                    "cost_low_usd", "cost_expected_usd", "cost_high_usd", "labor_h_expected", "lead_wk_low",
                    "lead_wk_high", "price_type"])
        for r in routes:
            c, t = r["cap"], r["cost"]["total"]
            w.writerow([r["key"], r["name"], r["scen"], c["strict"], c["strict_raycus"], c["fits_1kw"],
                        c["fits_raycus"], c["fits_raycus_managed"], c["fits_15kw"], round(t[0]), round(t[1]),
                        round(t[2]), round(r["cost"]["hours"][1], 1), r["lead_wk"][0], r["lead_wk"][1], "estimate"])
    js = dict(read=READ, rate=RATE, eng_rate=ENG_RATE, markup=MARKUP, contingency=CONTINGENCY,
              routes=[{k: v for k, v in r.items() if k not in ("material", "labor")} for r in routes],
              sizing=size_rows, voltage=volt_rows, interlocks=INTERLOCKS, sources=SOURCES, prices=PRICES, labor=LABOR)
    (OUT / "routes.json").write_text(json.dumps(js, indent=1, default=str))
    replace_block(HERE / "facilities-questions.md", "fits-table", "\n".join(fits_table(routes)))
    replace_block(REQUEST, "routes-table", "\n".join(request_table(routes)))
    for r in routes:
        t = r["cost"]["total"]
        print(f"{r['key']:5s} {money(t[0]):>8s} {money(t[1]):>8s} {money(t[2]):>8s}  {r['cost']['hours'][1]:.1f} h  "
              f"{r['lead_wk']} wk  strict {r['cap']['strict']} / raycus {r['cap']['strict_raycus']}")


if __name__ == "__main__":
    main()
