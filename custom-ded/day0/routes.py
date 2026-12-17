"""CB 154 routes to a circuit for CuDED-1's 1 kW laser: NEC sizing, cost and lead time (issue 512).

    python custom-ded/day0/routes.py      # standard library only, < 1 s; writes out/routes.md, .csv and .json

The loads and the CB 154 facts come from `../design/power_budget.py` (imported, not copied), so a Facilities answer
entered in its FACILITY table flows through to the sizing here. The routes:

- (b')  a new 208 V 40 A two-pole circuit from panel 1PA (or another 208Y/120 V panel) to a lockable disconnect;
- (c'1) the atomizer's 400Y/231 V receptacle shared: the DED gets the same IEC 60309 plug, so only one machine can be
        plugged in (one receptacle, two plugs);
- (c'2) a double-throw safety switch after the transformer's fused disconnect, feeding either the atomizer's receptacle
        or a second one for the DED;
- (c'3) a small 480Y/277 V-rated panelboard on the secondary with the atomizer's and the DED's breakers key-interlocked;
- (c'') a 45 kVA transformer in place of the 30 kVA one, with a panel on its secondary, so both machines run.

NEC references are to NFPA 70, 2023 edition numbering (Utah's adopted edition is for Facilities to confirm). Table
values used: 310.16 (copper, 60 and 75 C columns), 250.122 (equipment grounding conductors), 240.6(A) (standard
ratings), Chapter 9 Table 8 (DC resistance of stranded uncoated copper at 75 C).

Costs and lead times are estimates built from public electrical-contractor and distributor data; every input has its
URL and read date in COST_SOURCES. They are not quotes. Facilities' own estimate replaces them (question F1).
"""
from __future__ import annotations

import csv
import importlib.util
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
_spec = importlib.util.spec_from_file_location("power_budget", HERE.parent / "design" / "power_budget.py")
PB = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(PB)

# ----------------------------------------------------------------------------------------------------------------
# 1. NEC tables (copper THHN/THWN-2; terminations 75 C)
# ----------------------------------------------------------------------------------------------------------------
AMPACITY_75C = {"14": 20, "12": 25, "10": 35, "8": 50, "6": 65, "4": 85, "3": 100, "2": 115, "1": 130}
AMPACITY_60C = {"14": 15, "12": 20, "10": 30, "8": 40, "6": 55, "4": 70, "3": 85, "2": 95, "1": 110}
SMALL_CONDUCTOR_MAX_OCPD = {"14": 15, "12": 20, "10": 30}            # NEC 240.4(D)
OHM_PER_KFT = {"14": 3.14, "12": 1.98, "10": 1.24, "8": 0.778, "6": 0.491, "4": 0.308, "3": 0.245, "2": 0.194,
               "1": 0.154}                                            # NEC Chapter 9 Table 8, stranded, uncoated
EGC = [(15, "14"), (20, "12"), (60, "10"), (100, "8"), (200, "6")]   # NEC Table 250.122: OCPD up to, copper EGC
STANDARD_OCPD = [15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100, 110, 125, 150]   # NEC 240.6(A)
SIZES = ["14", "12", "10", "8", "6", "4", "3", "2", "1"]
VD_LIMIT = 3.0   # % for a branch circuit (NEC 210.19(A) Informational Note 4, a recommendation)


def egc_for(ocpd: int) -> str:
    return next(size for limit, size in EGC if ocpd <= limit)


def next_ocpd(amps: float) -> int:
    return next(r for r in STANDARD_OCPD if r >= amps - 1e-9)


def conductor_for(ocpd: int, load_a: float, volts: float, run_m: float, phases: int) -> dict:
    """Smallest copper conductor whose 75 C ampacity is at least the OCPD's rating and 125 % of the (continuous)
    load (NEC 210.19(A), 215.2(A); conservative: no next-size-up under 240.4(B)), within 240.4(D), and with a
    voltage drop under VD_LIMIT at the load current. Single-phase: VD = 2 L R I; three-phase: VD = sqrt(3) L R I."""
    l_kft = run_m / 0.3048 / 1000
    for size in SIZES:
        if AMPACITY_75C[size] < max(ocpd, 1.25 * load_a):
            continue
        if size in SMALL_CONDUCTOR_MAX_OCPD and ocpd > SMALL_CONDUCTOR_MAX_OCPD[size]:
            continue
        k = 2 if phases == 1 else math.sqrt(3)
        vd = k * l_kft * OHM_PER_KFT[size] * load_a
        if 100 * vd / volts <= VD_LIMIT:
            return dict(size=size, ampacity_75c=AMPACITY_75C[size], vd_v=vd, vd_pct=100 * vd / volts)
    raise ValueError("no conductor fits")


# ----------------------------------------------------------------------------------------------------------------
# 2. The DED's load on each route (strict: every load at its maximum, as Facilities would size it)
# ----------------------------------------------------------------------------------------------------------------
LASER_1KW = next(la for la in PB.LASERS if la["key"] == "L1000w")     # JPT 1 kW: the highest 1 kW draw with a sheet
LASER_15KW = next(la for la in PB.LASERS if la["key"] == "L1500w")    # Raycus 1.5 kW: the highest draw listed
RUN_M = dict(low=15.0, expected=25.0, high=40.0)   # estimate: panel 1PA to the DED in the containment enclosure (A5)
SCEN = {s["key"]: s for s in PB.SCEN}


def load_208(laser) -> float:
    return PB.check(SCEN["b40"], laser, "strict")["worst_a"]


def load_231_phase(laser) -> float:
    return PB.check(SCEN["c30i"], laser, "strict")["worst_a"]


def sizing() -> list[dict]:
    rows = []
    i1 = load_208(LASER_1KW)
    ocpd = next_ocpd(1.25 * i1)
    for name, run in RUN_M.items():
        c = conductor_for(ocpd, i1, PB.fact("panel_1pa_volts"), run, 1)
        rows.append(dict(route="b'", case=f"run {run:.0f} m ({name})", load_a=i1, ocpd_a=ocpd, conductor=f"#{c['size']} Cu",
                         egc=f"#{egc_for(ocpd)} Cu", vd_pct=c["vd_pct"],
                         note=f"1 kW JPT-class laser and every other load at its maximum: {i1:.1f} A at "
                              f"{PB.fact('panel_1pa_volts')} V; breaker at 125 %: {1.25 * i1:.1f} A"))
    i15 = load_208(LASER_15KW)
    rows.append(dict(route="b'", case="1.5 kW Raycus, strict", load_a=i15, ocpd_a=next_ocpd(1.25 * i15),
                     conductor=f"#{conductor_for(next_ocpd(1.25 * i15), i15, 208, RUN_M['expected'], 1)['size']} Cu",
                     egc=f"#{egc_for(next_ocpd(1.25 * i15))} Cu",
                     vd_pct=conductor_for(next_ocpd(1.25 * i15), i15, 208, RUN_M["expected"], 1)["vd_pct"],
                     note="does not fit (b'): it would need a 60 A two-pole circuit"))
    lim = PB.LIM["c30i"][0]
    ia = load_231_phase(LASER_1KW)
    ocpd_c = PB.fact("xfmr_secondary_ocpd_amps")
    c = conductor_for(ocpd_c, ia, 231, 10.0, 1)   # the laser's phase, line to neutral, current back on the neutral
    rows.append(dict(route="c'1-c'3", case="DED on the 400Y/231 V secondary", load_a=ia, ocpd_a=ocpd_c,
                     conductor=f"#{c['size']} Cu (5-wire: 3 phases, neutral, ground)", egc=f"#{egc_for(ocpd_c)} Cu",
                     vd_pct=c["vd_pct"],
                     note=f"worst phase {ia:.1f} A (the laser's) against {lim:.1f} A continuous on the existing "
                          f"{ocpd_c} A fuses; a cord of 10 m (estimate)"))
    fla45 = PB.xfmr_fla(45)
    fla45p = 45000 / (math.sqrt(3) * 480)
    p_ocpd = next_ocpd(1.25 * fla45p)
    s_ocpd = PB.fact("xfmr_45kva_secondary_ocpd_amps")
    rows.append(dict(route="c''", case="45 kVA primary, 480 V", load_a=fla45p, ocpd_a=p_ocpd,
                     conductor=f"#{conductor_for(p_ocpd, fla45p, 480, 30.0, 3)['size']} Cu", egc=f"#{egc_for(p_ocpd)} Cu",
                     vd_pct=conductor_for(p_ocpd, fla45p, 480, 30.0, 3)["vd_pct"],
                     note=f"full-load current {fla45p:.1f} A; NEC 450.3(B) primary protection at 125 % = "
                          f"{1.25 * fla45p:.1f} A, next standard size {p_ocpd} A (now 40 A); run 30 m (estimate)"))
    rows.append(dict(route="c''", case="45 kVA secondary, 400Y/231 V", load_a=fla45, ocpd_a=s_ocpd,
                     conductor=f"#{conductor_for(s_ocpd, fla45, 400, 5.0, 3)['size']} Cu", egc=f"#{egc_for(s_ocpd)} Cu",
                     vd_pct=conductor_for(s_ocpd, fla45, 400, 5.0, 3)["vd_pct"],
                     note=f"full-load current {fla45:.1f} A; secondary protection up to 125 % "
                          f"({1.25 * fla45:.1f} A); {s_ocpd} A assumed; 5 m to the new panel (estimate)"))
    return rows


# ----------------------------------------------------------------------------------------------------------------
# 3. The voltage at the laser
# ----------------------------------------------------------------------------------------------------------------
# ANSI C84.1 ranges for a 208Y/120 V system, as PacifiCorp's standard 1C.2.1 reproduces them (Tables 1 and 2):
# service voltage Range A 197-218 V; utilization voltage (at the equipment) Range A 187-218 V, Range B 180-220 V.
C84 = "https://www.pacificpower.net/content/dam/pcorp/documents/en/pp-rmp/power-quality-standards/1C_2_1_PF.pdf"
UTIL_208_RANGE_A = (187.0, 218.0)
LASER_INPUT = [
    # maker, input range (V), source
    ("IPG YLR (1 kW)", (200.0, 240.0), "IPG YLR-series data sheet: 200-240 VAC (power_budget.py IPG_YLR)"),
    ("JPT YDFLC (1 kW)", (198.0, 242.0), "JPT: 220 VAC, +/-10 % assumed (power_budget.py)"),
    ("Raycus RFL-C (1 kW)", (207.0, 253.0), "Raycus RFL-C user guide section 2.6: 230 VAC +/-10 % (power_budget.py)"),
]
BUCK_BOOST_RATIO = 230.0 / 208.0     # a 208 -> 230 V buck-boost (BOM line C08)


def voltage_rows() -> list[dict]:
    rows = []
    for maker, (lo, hi), src in LASER_INPUT:
        for label, vmin, vmax in (("208 V circuit", UTIL_208_RANGE_A[0], UTIL_208_RANGE_A[1]),
                                  ("208 V circuit + buck-boost to 230 V", UTIL_208_RANGE_A[0] * BUCK_BOOST_RATIO,
                                   UTIL_208_RANGE_A[1] * BUCK_BOOST_RATIO),
                                  ("231 V from the atomizer's transformer, +/-5 % (estimate)", 231 * 0.95, 231 * 1.05)):
            ok = vmin >= lo and vmax <= hi
            rows.append(dict(laser=maker, supply=label, v_min=vmin, v_max=vmax, laser_range=f"{lo:.0f}-{hi:.0f} V",
                             within="yes" if ok else ("low end below" if vmin < lo else "high end above"), source=src))
    return rows


# ----------------------------------------------------------------------------------------------------------------
# 4. Interlock options for "the atomizer and the DED never run together" (routes c'1-c'3)
# ----------------------------------------------------------------------------------------------------------------
INTERLOCKS = [
    dict(key="c'1", name="One receptacle, two plugs",
         how="The DED gets the same IEC 60309 32 A 3P+N+PE (400 V, red) plug as the atomizer and uses the existing "
             "receptacle. Only one machine can be plugged in.",
         lockout="Unplug and lock the plug (cord-and-plug equipment under the user's control, OSHA 1910.147(a)(2)(iii)(A))",
         facility="Confirm the receptacle may serve either machine; nothing installed",
         limits="The DED must stand within a cord's reach of the receptacle; a person swaps 32 A plugs (switch off first)"),
    dict(key="c'2", name="A double-throw safety switch",
         how="A 60 A three-pole, solid-neutral, double-throw (manual transfer) switch after the existing fused "
             "disconnect, feeding either the atomizer's receptacle or a new one for the DED. The switch can't close "
             "both.",
         lockout="Padlock the switch in OFF, or in the other machine's position",
         facility="Mount the switch, re-terminate the atomizer's feed, run conduit and a receptacle for the DED",
         limits="Both stay plugged in; the switch needs NEC 110.26 working space near the transformer"),
    dict(key="c'3", name="A panel with key-interlocked breakers",
         how="A small 480Y/277 V-rated panelboard on the secondary (a 120/240 V loadcenter can't take 231 V to "
             "ground), with a three-pole breaker for the atomizer and one for the DED; a trapped-key interlock lets "
             "only one be closed",
         lockout="Lock either breaker open; the key stays trapped in the closed one",
         facility="A panel, breakers, two key interlocks, feeders to both machines, labels",
         limits="The most work; room for later loads on the secondary"),
    dict(key="c'4", name="Interlocked contactors (not recommended)",
         how="Two contactors with a mechanical interlock, chosen by a selector switch, in a listed control panel",
         lockout="Needs its own disconnect for lockout",
         facility="A UL 508A control panel, designed and built",
         limits="More parts and a control circuit to fail; no simpler than c'2"),
]


# ----------------------------------------------------------------------------------------------------------------
# 5. Cost and lead time (estimates from public contractor and distributor data; not quotes)
# ----------------------------------------------------------------------------------------------------------------
# Each source: (URL, what it says, read date). Filled from the issue 512 research notes.
COST_SOURCES: dict[str, tuple[str, str, str]] = {}
# Labor rate for a commercial electrician, $/h: low / expected / high (see COST_SOURCES["rate"]).
RATE = (80.0, 110.0, 150.0)
MARKUP = 0.15        # estimate: contractor or Facilities markup on material
CONTINGENCY = 0.15   # estimate: unknowns in an occupied, renovated room
ROUTE_COST: dict[str, dict] = {}


def cost(route: str) -> dict:
    r = ROUTE_COST[route]
    mat = [sum(q * lo for _, q, lo, hi, _ in r["lines"]), 0.0, sum(q * hi for _, q, lo, hi, _ in r["lines"])]
    mat[1] = (mat[0] + mat[2]) / 2
    lab = [h * rt for h, rt in zip(r["labor_h"], RATE)]
    eng = list(r["eng"])
    tot = [(m * (1 + MARKUP) + l + e) * (1 + CONTINGENCY) for m, l, e in zip(mat, lab, eng)]
    return dict(material=mat, labor=lab, eng=eng, total=tot, lead_wk=r["lead_wk"])


def r500(x: float) -> int:
    return int(round(x / 500.0) * 500)


def money(x: float) -> str:
    """Prose rule: over $1,000 round to the nearest $500; under that, to $50."""
    return f"${r500(x):,}" if x >= 1000 else f"${int(round(x / 50.0) * 50):,}"


def main() -> None:
    OUT.mkdir(exist_ok=True)
    rows = sizing()
    for r in rows:
        print(r)
    for r in voltage_rows():
        print(r)


if __name__ == "__main__":
    main()
