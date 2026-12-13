"""The design space for an assemble-only desktop LPBF: variables, levels, constraints.

Every DIY level is a change to the lean FT-1 (fast-track/lean/, variant 1): lines it removes, lines it adds (each with
vendor, lead time, price range, status and source), and the metrics the function score and the safety gate read.
Commercial machines are levels of `family`. Sibling runs' options.csv rows become more levels (siblings.py).

    python space.py      # prints the variables, the level counts and the size of the feasible space

See design_space.md for the definitions and the change log.
"""
from __future__ import annotations

import dataclasses
import itertools
import json
import math
import pathlib

import ftlib
from ftlib import CONFIG, LC, MO, PARTS, XOM, rel

HERE = pathlib.Path(__file__).resolve().parent
PARTS_SRC = "desktop-lpbf/fast-track/parts.csv"
CFG_SRC = "desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv"
LEAN_SRC = "desktop-lpbf/fast-track/lean/README.md"
XOM_SRC = "desktop-lpbf/fast-track/fab/out/xometry-quotes.csv"
LASER_SRC = "desktop-lpbf/fast-track/sourcing/2026-12-11-120v-lasers.md"
CB154_SRC = "desktop-lpbf/fast-track/day0/cb154-facility.md"


@dataclasses.dataclass
class Level:
    var: str
    id: str
    label: str
    remove: tuple = ()                 # lean line ids this level drops
    add: tuple = ()                    # line dicts this level adds (lean_cost.line format + status)
    meta: dict = dataclasses.field(default_factory=dict)
    status: str = "estimate"           # quote / datasheet / simulation / estimate (of the level's own numbers)
    source: str = ""
    note: str = ""
    origin: str = "seed"               # seed, or the sibling area that proposed it


def vendor(key, lead_wd, transit_wd, basis, region="US"):
    """Register a vendor in mock_orders' table: lead = order to ship, transit = ship to BYU, both in working days."""
    MO.V[key] = (region, tuple(lead_wd), tuple(transit_wd), basis)
    return key


def line(i, qty, stage, item, vend, lo, hi, why, source, gate=None, status="datasheet", taxable=True,
         ship_in_price=False, freight=(0.0, 0.0)):
    d = LC.line(i, qty, stage, item, vend, lo, hi, why, source, gate=gate, taxable=taxable, ship_in_price=ship_in_price)
    d["status"] = status
    d["freight"] = tuple(freight)          # freight inside the price, stated apart and not taxed
    return d


def part_line(i, qty=None, stage=None, gate=None, vend=None, status=None, why="", lo=None, hi=None):
    """A line straight from fast-track/parts.csv."""
    r = PARTS[i]
    q = qty if qty is not None else 1
    st = stage or MO.stage_of(i, r)
    v = vend or LC.VENDOR.get(i) or MO.VENDOR.get(i) or "McMaster"
    a = q * float(r["unit_low"]) if lo is None else lo
    b = q * float(r["unit_high"]) if hi is None else hi
    stt = status or ("estimate" if "estimate" in r["basis"].lower() and "fetched" not in r["basis"].lower() else "quote"
                     if "quote" in r["basis"].lower() else "datasheet")
    return line(i, q, st, r["item"], v, a, b, why or r["item"][:80], f"{PARTS_SRC} {i}: {r['basis'][:100]}",
                gate=gate, status=stt)


def cfg(cid, col, default=None):
    v = CONFIG.get(cid, {}).get(col, "")
    try:
        return float(v)
    except (TypeError, ValueError):
        return default if default is not None else v


# --------------------------------------------------------------------------------------------------------------
# Lasers (fast-track parts.csv L1*, configurations.csv rows, the 120 V note). Lead times are working days.
# --------------------------------------------------------------------------------------------------------------
# id: (vendor key, lead, transit, cooling, circuit, returns, extra hours for a new control backend, why)
LASERS = {
    "L1": ("OCO Industrial (laser, LTL)", None, None, "water", "208", "30-day guarantee", 0,
           "used YLR-400-SM-EOS from OCO's store (the lean FT-1's laser): $2,099.99 + LTL; label 200-240 V 10 A"),
    "L1b": ("eBay: L1b refurbished 200 W", (1, 2), (2, 5), "water", "208", "30-day returns", 0,
            "YLR-200-SM-EOS refurbished by IPG; its plate reads 230 VAC 10 A, so a two-pole circuit (parts.csv L1b)"),
    "L1d": ("L1d seller, Houston (PO: over the card limit)", (1, 3), (2, 6), "water", "208", "14-day returns", 0,
            "second YLR-400-SM-EOS, $3,995 OBO + LTL; no fiber in the photos"),
    "L1g": ("eBay: L1g Vallejo", (1, 3), (2, 6), "water", "208", "no returns", 0,
            "YLR-500-WC, $1,300 OBO + freight; no label, fiber end not shown (lean cut path's last step)"),
    "L1v1": ("IPG Photonics (new, by quote)", (55, 75), (2, 5), "air", "120V20", "new, warranty", 0,
             "new YLR-300-AC on 120 V: price by quote (estimate $15,000-20,000 from IPG's ~$23k 500 W quote of "
             "2026-11-18), 10-12 weeks ARO as IPG quoted the 500 W"),
    "L1v2": ("L1v2 seller, import (PO: over the card limit)", (2, 5), (3, 15), "air", "120V20", "as-is, no returns", 0,
             "used YLR-300-AC, as-is, power-on tested only, $2,999.90 + $1,265.80 shipping from abroad; 7-28 days "
             "(12 expected) to arrive, the process run's LO-LAS-02 (origin/claude/pareto-process-20261212 at 6c58f0b5)"),
    "L1v3": ("eBay: L1v3 (unverified)", (1, 3), (3, 10), "air", "120V20", "unknown", 0,
             "used YLR-200-AC, listing not opened ($2,500-6,000 in two search results)"),
    "L1v9": ("Laser Resale (MA), L1v9", (1, 3), (3, 6), "water", "120V20", "no warranty", 24,
             "Raycus RFL-C330 new old stock, 48 V module: a 48 V supply, collimator, coating check and a new ftctl "
             "backend"),
    "L1h": ("L1h seller (PO: over the card limit)", (1, 3), (2, 6), "water", "208", "no returns", 0,
            "YLR-400 (LamonSurplus), $4,500 OBO; collimator unknown"),
    "L1p3": ("Laser Resale (Pittsburgh), L1p3 (PO)", (1, 3), (2, 6), "water", "208", "no warranty", 24,
             "PRC 500 W at $5,000; larger spot (103 um): not IPG's interface"),
    "L1c": ("Laser Resale (SF), L1c (PO)", (1, 3), (2, 5), "air", "208", "video of it running", 0,
            "YLR-500 air-cooled, $14,000"),
}
LASER_PRICE_OVERRIDE = {"L1v1": (12000.0, 23000.0)}       # estimate: process run LO-LAS-01 ($12,000/16,000/23,000)
# Used-laser risk (estimate): the chance the unit isn't usable on arrival, and what that costs. With returns or a
# guarantee only time is lost; without, the unit's price too. Time: execution-plan.md §4.3, "fails, no backup bought:
# +2-3 weeks" (2.5 used). Added to the expected value (p x loss) and in full to the high end.
RISK_CLASS = {"L1": "guarantee", "L1b": "guarantee", "L1d": "guarantee", "L1g": "as_is", "L1h": "as_is",
              "L1v2": "as_is", "L1p3": "as_is", "L1v9": "as_is", "L1v3": "unverified", "L1c": "demonstrated",
              "L1v1": "new"}
RISK = {"new": dict(p=0.02, lose_price=False, text="new, with IPG's warranty"),
        "guarantee": dict(p=0.15, lose_price=False, text="used, with returns or a guarantee: time lost, price refunded"),
        "demonstrated": dict(p=0.10, lose_price=True, text="used, shown running on video, no returns stated"),
        "as_is": dict(p=0.25, lose_price=True, text="used, as-is or no returns: time and the price lost"),
        "unverified": dict(p=0.35, lose_price=True, text="listing not opened, price unverified")}
RISK_WEEKS = 2.5
LASER_FREIGHT = {"L1": (300.0, 600.0), "L1v2": (1265.80, 1765.80), "L1d": (500.0, 500.0), "L1g": (500.0, 500.0),
                 "L1h": (500.0, 500.0), "L1c": (500.0, 500.0), "L1p3": (300.0, 600.0), "L1v9": (300.0, 600.0),
                 "L1v1": (300.0, 800.0)}
CHILLER_LINES = ("L10p1",)              # in the lean FT-1 for its water-cooled L1
COOL_SRC = "desktop-lpbf/fast-track/cooling/README.md (#411, PR 417)"
# An air-cooled laser (YLR-300-AC) still needs water for the scan head (60-190 W) and the dump during power checks:
# a TEYU CW-5000DI on an ordinary outlet, about $500, ships in days (#411). The 12:00 run had no cooling for these.
RECIRC = line("L10a", 1, "S2", "TEYU CW-5000DI recirculator for the scan head and the dump (air-cooled laser)",
              vendor("TEYU CW-5000DI seller", (0, 2), (2, 5), "ships in days (cooling/README.md, #411): estimate"),
              450.0, 600.0, "#411: an air-cooled laser's scan head and dump", f"{COOL_SRC}; parts.csv L10 note",
              gate="S2 FULL POWER INTO THE DUMP", status="estimate")


def laser_levels():
    out = []
    for lid, (vk, lead, trans, cool, circ, returns, backend_h, why) in LASERS.items():
        r = PARTS[lid]
        if lead is not None and vk not in MO.V:
            vendor(vk, lead, trans, f"{why} (lead: estimate from configurations.csv 'laser_time_to_working_unit')")
        lo, hi = LASER_PRICE_OVERRIDE.get(lid, (float(r["unit_low"]), float(r["unit_high"])))
        st = "estimate" if lid in LASER_PRICE_OVERRIDE else "quote"
        ln = line(lid, 1, "S1", r["item"], vk, lo, hi, why, f"{PARTS_SRC} {lid}: {r['basis'][:90]}; {LASER_SRC}",
                  gate="used optics chain arrives", status=st, ship_in_price=True, freight=LASER_FREIGHT.get(lid, (0, 0)))
        add = [ln]
        remove = ["L1"]
        if cool == "air":
            remove += list(CHILLER_LINES)
            add.append(RECIRC)           # #411: the scan head and the dump still need water
        power = cfg(lid, "laser_power_W", 0.0)
        rk = RISK[RISK_CLASS[lid]]
        meta = dict(power_W=power, cooling=cool, circuit=circ, returns=returns, backend_h=backend_h,
                    risk_p=rk["p"], risk_lose_price=rk["lose_price"], risk_text=rk["text"], price_mid=(lo + hi) / 2,
                    build_rate=cfg(lid, "alsi10mg_build_rate_cm3_h", 0.0),
                    load=cfg(lid, "alsi10mg_laser_load_fraction", 1.0),
                    spot_um=cfg(lid, "spot_um", 76.2),
                    interlock_documented=lid.startswith("L1") and not lid.startswith("L1p") and lid != "L1v9",
                    time_text=CONFIG.get(lid, {}).get("laser_time_to_working_unit", ""))
        if 150 <= power <= 250:                  # process run LO-LAS-03: 9.05 cm3/h at 200 W after the optics' 0.87
            meta["build_rate"] = min(meta["build_rate"], 9.05)
        out.append(Level("laser", lid, f"{lid}: {why.split(':')[0].split(',')[0]}", tuple(remove), tuple(add), meta,
                         st, f"{PARTS_SRC} {lid}; {CFG_SRC} row {lid}", why))
    return out


# Facilities: the laser's circuit in CB 154 (day0/cb154-facility.md; fast_track.py COMMON); working days and USD
CIRCUITS = {
    "120V20": dict(wd=(0, 10), usd=(0.0, 2000.0), text="120 V 20 A of its own: 1PA-12 (planned for the MX120) if it "
                   "is free, else a new circuit; estimate"),
    "208": dict(wd=(3, 15), usd=(500.0, 4000.0), text="two-pole 208/240 V 15 A with a lockable disconnect: re-use "
                "1PA-3,5 if unused, else a new circuit (fast_track.py COMMON: 3-15 working days); cost estimate"),
    "120V30": dict(wd=(5, 20), usd=(1500.0, 4500.0), text="a new 120 V 30 A circuit (500 W on 120 V); estimate"),
    "120V35": dict(wd=(5, 20), usd=(1500.0, 5000.0), text="a new hardwired 120 V 35 A circuit (Mastrex's ask); estimate"),
}
CHILLER_CIRCUIT = dict(wd=(0, 10), usd=(0.0, 1500.0), text="a 120 V 15-20 A circuit for the chiller (circuit C); "
                       "estimate")


# --------------------------------------------------------------------------------------------------------------
# Beds, gas, recoater, piston (configurations.csv; lean README; fab/out/xometry-quotes.csv for the T3 pieces)
# --------------------------------------------------------------------------------------------------------------
T3_PIECES = ["MK-06c", "MK-24", "MK-25", "MK-26", "MK-27a", "MK-27b", "MK-27c", "MK-27d", "MK-28a", "MK-28b",
             "MK-28c", "MK-28d", "MK-28e", "MK-30"]
D25_PIECES = ["MK-06d", "MK-29a", "MK-29b", "MK-29c", "MK-29d"]
CUBE_PIECES = ["MK-01c", "MK-02f", "MK-02g", "MK-02h", "MK-02i", "MK-02j", "MK-06b", "MK-08f", "MK-10b", "MK-10d",
               "MK-12b", "MK-13", "MK-14"]


def xometry_set(pieces):
    """Xometry's lowest tier for a set of pieces (a Dec 14 order): price, latest arrival (working day), shop hours."""
    usd, arr, h = 0.0, 0, [0.0, 0.0, 0.0]
    for p in pieces:
        r = XOM[p]
        usd += float(r["xometry_ft1_least_usd"])
        arr = max(arr, ftlib.wd_of_date(__import__("datetime").date.fromisoformat(r["xometry_ft1_least_arrives"])))
        for k, c in enumerate(("in_house_h_low", "in_house_h_expected", "in_house_h_high")):
            h[k] += float(r[c] or 0)
    return usd, arr, h


T3_X = xometry_set(T3_PIECES)
D25_X = xometry_set(D25_PIECES)
CUBE_X = xometry_set(CUBE_PIECES)


def vendor_of_route(route):
    """'Xometry CNC, economy' -> 'Xometry'; 'OSH Cut flat, standard' -> 'OSH Cut'; 'SendCutSend, 28a-...' -> 'SendCutSend'."""
    v = route.split(",")[0].strip()
    for tail in (" CNC", " flat"):
        v = v[:-len(tail)] if v.endswith(tail) else v
    return v


def _t3_vendor_usd():
    """Each T3 route's spend per vendor (USD, the quotes): the order model needs Xometry's share, which shares a
    vendor with the made-part order (reviewer finding, 2026-12-12)."""
    import csv
    out = {"xometry": {"Xometry": T3_X[0]}, "mix_cheap": {}, "mix_fast": {}}
    p = HERE.parent / "outsourced-parts" / "out" / "best.csv"
    if p.exists():
        best = {x["pid"]: x for x in csv.DictReader(open(p))}
        for route, k in (("mix_cheap", "cheapest"), ("mix_fast", "fastest")):
            for pid in T3_PIECES:
                if pid in best:
                    v = vendor_of_route(best[pid][f"{k}_route"])
                    out[route][v] = out[route].get(v, 0.0) + float(best[pid][f"{k}_usd"])
    return out


T3_VENDOR_USD = _t3_vendor_usd()


def gas_meta(cid):
    return dict(sheet_mean=cfg(cid, "gas_sheet_speed_mean_m_s"), sheet_share=cfg(cid, "gas_share_at_2p5_m_s_pct"),
                shear_Pa=cfg(cid, "gas_bed_shear_max_Pa"), fume_pct=cfg(cid, "gas_fume_caught_pct"),
                flow_L_min=cfg(cid, "argon_flow_L_min"))


BED_COMMON_T3 = ["G1b", "G2b", "G3b", "G10c", "H4b", "F1e"]


def bed_levels():
    t3_add = []
    for i in BED_COMMON_T3:
        ln = part_line(i, stage="FT-1T3")
        if i == "G3b":                  # parts.csv G3b replaces G3: mock_orders buys the difference
            ln["lo"] -= float(PARTS["G3"]["unit_low"])
            ln["hi"] -= float(PARTS["G3"]["unit_high"])
            ln["exp"] = (ln["lo"] + ln["hi"]) / 2
        t3_add.append(ln)
    h1 = PARTS["H1"]
    t3_add.append(line("H1t3", 8, "FT-1T3", "Cartridge heaters for the T3 bed (8)", "LulzBot", 8 * float(h1["unit_low"]),
                       8 * float(h1["unit_high"]), "the T3 bed's eight cartridges (lean: they come later)",
                       f"{PARTS_SRC} H1 x 8", gate="FT-1T3 bed in, 86 L/min commissioning", status="quote"))
    # (gated on the bed going in, not on the pieces: the pieces are an outside vendor's arrival from day 0, and a gate
    # on them made the plan add that arrival to the heaters' delivery; reviewer finding of 2026-12-12)
    t3_meta = dict(coupon="e8_subsize", coupon_text="three sub-size ASTM E8 flat bars a build (11 mm tall blanks)",
                   plate="112 x 51 mm", gas=gas_meta("FT-1T3"), dose_layers_per_stroke=cfg("FT-1T3", "dose_factor_pulsed"),
                   layer_text=cfg("FT-1T3", "deposit_even_line"), heater_W=cfg("FT-1T3", "thermal_heater_held_200C_W"),
                   build_h=CONFIG["FT-1T3"]["build_time_h"], argon_m3_build=(14.9, 15.3), plate_area_cm2=11.2 * 5.1,
                   build_mm=11.0)
    d40_meta = dict(coupon="mini_bars", coupon_text="smaller bars on the Ø40 plate (two or three ≤ 36 mm flat bars, "
                    "non-standard) or five density cubes", plate="Ø40", gas=gas_meta("FT-1-d40"),
                    dose_layers_per_stroke=cfg("FT-1-d40", "dose_factor_as_drawn"),
                    layer_text=cfg("FT-1-d40", "deposit_even_line"), heater_W=cfg("FT-1-d40", "thermal_heater_held_200C_W"),
                    build_h=CONFIG["FT-1-d40"]["build_time_h"], argon_m3_build=(2.83, 3.88), plate_area_cm2=math.pi * 2.0**2,
                    build_mm=12.5)
    d25_meta = dict(d40_meta, coupon="cubes", coupon_text="density cubes on the Ø25 sleeve (15 g loads)", plate="Ø25",
                    plate_area_cm2=math.pi * 1.25**2)
    out = [
        Level("bed", "d40", "Ø40 bed (the lean FT-1)", (), (), d40_meta, "simulation",
              f"{CFG_SRC} row FT-1-d40", "first coupons on the Ø40 plate; the hopper as drawn floods (DEM, PR 355)"),
        Level("bed", "d25", "Ø25 sleeve in the Ø40 well", (), (), dict(d25_meta, extra_pieces=D25_PIECES), "simulation",
              f"{CFG_SRC} row FT-1-d40; {XOM_SRC} MK-06d, MK-29a-d", "cubes only; the Ø40 hardware plus the Ø25 set"),
        Level("bed", "t3", "T3 three-bar bed first (Ø40 kept as a hand swap)", (), tuple(t3_add),
              dict(t3_meta, extra_pieces=T3_PIECES, t3_first=True), "simulation", f"{CFG_SRC} row FT-1T3; {XOM_SRC}",
              "the 112 x 51 mm plate goes in at FT-1; first print is the first bars"),
        Level("bed", "d40_then_t3", "Ø40 coupons, then the T3 bed (FT-1T3 as planned)", (), tuple(t3_add),
              dict(t3_meta, extra_pieces=T3_PIECES, t3_first=False), "simulation", f"{CFG_SRC} row FT-1T3",
              "the fast track's own order: first coupons on the Ø40, then the bars"),
    ]
    return out


def t3_route_levels():
    usd, arr, h = T3_X
    return [
        Level("t3_route", "xometry", "T3 pieces at Xometry's lowest tier", (), (),
              dict(usd=(usd, usd), arr_wd=(arr, arr + 1), shop_h=(0, 0, 0), hand_h=2.3 + 1.0), "quote",
              f"{XOM_SRC} ({', '.join(T3_PIECES)}): xometry_ft1_least_usd, arrivals for a Dec 14 order",
              "Macor standoffs MK-24s cut by hand (2.3 h); the bore's wire EDM (F1e) is a separate line"),
        Level("t3_route", "byu_shop", "T3 pieces in BYU's shop", (), (part_line("F1t", stage="FT-1T3"),),
              dict(usd=(0.0, 0.0), arr_wd=None, shop_h=tuple(h), hand_h=1.0), "estimate",
              f"{XOM_SRC} in_house_h_low/expected/high for the T3 pieces (FreeCAD CAM + PR 266 allowances)",
              "fast_track.py's T3 shop task after FT-1's pieces"),
        Level("t3_route", "mix_cheap", "T3 pieces, cheapest mix of vendors (outsourced-parts run)", (), (),
              dict(usd=(1631.0, 1773.0), arr_wd=(17, 18), shop_h=(0, 0, 0), hand_h=2.3 + 1.0), "quote",
              "desktop-lpbf/pareto/outsourced-parts/options.csv (claude/pareto-outsourced-parts-20261212 c80cb04a): "
              "the 14 T3 pieces at the cheapest safe route each: $1,631-1,773, in hand by working day 17-18",
              "flat pieces MK-26, MK-28a-e, MK-30 at SendCutSend or OSH Cut; machined ones at Xometry economy",
              origin="outsourced-parts"),
        Level("t3_route", "mix_fast", "T3 pieces, fastest mix of vendors (outsourced-parts run)", (), (),
              dict(usd=(3925.0, 4271.0), arr_wd=(10, 12), shop_h=(0, 0, 0), hand_h=2.3 + 1.0), "quote",
              "desktop-lpbf/pareto/outsourced-parts/options.csv (claude/pareto-outsourced-parts-20261212 c80cb04a): "
              "the 14 T3 pieces at the fastest safe route each: $3,925-4,271, in hand by working day 10-12 (the "
              "longest, MK-06c, 21 days); Xometry's share, $3,239, is over a card's $3,201 of goods, so a PO",
              "Xometry expedite where it is selectable", origin="outsourced-parts"),
        Level("t3_route", "na", "no T3 bed", (), (), {}, "na", ""),
    ]


# --------------------------------------------------------------------------------------------------------------
# The T3 bed's gas setting: the drawn nozzle at 86 L/min, or the best setting this run's SAASBO found (bo_t3gas.py)
# --------------------------------------------------------------------------------------------------------------
BO_RUNS = HERE / "bo_t3gas" / "runs.csv"
BO_MED_F, BO_FINE_F = 0.109 / 0.122, 0.142 / 0.122   # the drawn case's medium/coarse and fine/coarse peak shear (86 L/min)
BO_FUME_ADD = 95.821 - 86.125    # the drawn case's fume caught, fine minus coarse (86 L/min): the drawn level is scored on
                                 # the fine mesh's 93 %, so a coarse BO case gets the same offset (capped at 100 %)


def bo_best():
    """The BO case that passes (scaled shear <= 0.118 Pa, fume >= 80 %) and scores best on the function score's own gas
    terms (shear 0.15, sheet 0.05, fume 0.05, as a weighted geometric mean); ties go to less argon. None if none
    passes or the BO hasn't run."""
    if not BO_RUNS.exists():
        return None
    import pandas as pd
    df = pd.read_csv(BO_RUNS)
    df = df[(df.shear_fine_est_Pa <= 0.118) & (df.fume_caught_pct >= 80.0)]
    if not len(df):
        return None

    def clip01(x):
        return max(0.0, min(1.0, x))

    def score(r):
        lo, hi = r.shear_coarse_Pa * BO_MED_F / 0.118, r.shear_coarse_Pa * BO_FINE_F / 0.118
        s_sh = (clip01((1.2 - lo) / 0.4) + clip01((1.2 - hi) / 0.4)) / 2
        s_sh = max(s_sh, 1e-6)
        s_sp = max(clip01(r.coverage_pct / 80.0), 1e-6)
        s_fu = max(clip01((min(100.0, r.fume_caught_pct + BO_FUME_ADD) - 80.0) / 20.0), 1e-6)
        return 0.15 * math.log(s_sh) + 0.05 * math.log(s_sp) + 0.05 * math.log(s_fu)

    df = df.assign(_s=[score(r) for r in df.itertuples()]).sort_values(["_s", "lpm"], ascending=[False, True])
    return df.iloc[0].to_dict()


BO_MC = HERE / "bo_t3gas" / "meshcheck.jsonl"
BO_FINE_OVER_MED = 0.142 / 0.109         # the drawn case's fine/medium peak shear (86 L/min)
BO_FUME_ADD_MED = 95.821 - 89.571        # the drawn case's fume caught, fine minus medium (86 L/min)


def bo_meshchecks(case):
    """The settled finer-mesh re-runs of a BO case (bo_t3gas.py meshcheck), by mesh level."""
    if not BO_MC.exists():
        return {}
    import json
    recs = [json.loads(x) for x in BO_MC.read_text().splitlines() if x.strip()]
    return {r["res"]: r for r in recs if r.get("coarse_case") == case and r.get("settled")}


def bo_medium(case):
    """The medium-mesh re-run of a BO case, or None."""
    return bo_meshchecks(case).get("medium")


GAS_SRC = "desktop-lpbf/pareto/gas-cfd/options.csv (issue 389, PR 397; OpenFOAM, GCI on the finest three meshes)"


def _gas_line(i, item, lo, hi, gate, why, src):
    return line(i, 1, "FT-1", item, "OSH Cut (fixturing plates)", lo, hi, why, src, gate=gate, status="quote")


def t3_gas_levels():
    rec = _gas_line("GZT3", "T3 slot nozzle to the gas run's recipe: laser-cut 5052 layer stack, 128 x 5 mm slot with "
                    "the deck as its floor, exit 15 mm before the plate; 304 perforated layer and 100-mesh cloth "
                    "(GAS-T3-OPT-PERF-LASER)", 279.37, 477.41, "FT-0 -> FT-1 upgrade",
                    "the gas run's best T3 nozzle (its MK-27a, still counted in the T3 pieces, is the overlap)", GAS_SRC)
    out = [Level("t3_gas", "na", "no T3 bed", (), (), {}, "na", ""),
           Level("t3_gas", "drawn", "the drawn MK-27 nozzle (fix 2: three screens and a pin) at 86 L/min", (), (),
                 dict(lpm=86.0, gas=dict(sheet_mean=2.65, sheet_share=75.1, shear_Pa=0.132, shear_hi_Pa=0.140,
                                         fume_pct=99.0, flow_L_min=86.0)),
                 "simulation", f"{GAS_SRC} GAS-T3-REF-*",
                 "the gas run: 0.115 Pa over the bars, 0.128-0.140 at the side margins; 75 % of the bed at 2.5 m/s"),
           Level("t3_gas", "recipe110", "the gas run's T3 recipe at 110 L/min: 128 x 5 mm slot, deck as floor, laser-cut "
                 "stack (OSH Cut)", (), (rec,),
                 dict(lpm=110.0, redraw_h=(2.0, 4.0), gas=dict(sheet_mean=2.821, sheet_share=100.0, shear_Pa=0.0936,
                                                              shear_hi_Pa=0.0936, fume_pct=100.0, flow_L_min=110.0)),
                 "simulation", f"{GAS_SRC} GAS-T3-OPT-PERF-LASER-110",
                 "run 10 % over the 100 L/min design point, as the gas run advises; 0.094 Pa peak, all of the bed at "
                 "2.5 m/s, all the fume caught", origin="gas")]
    b = bo_best()
    if b is not None:
        g = dict(sheet_mean=b["sheet_mean_m_s"], sheet_share=b["coverage_pct"],
                 shear_Pa=b["shear_coarse_Pa"] * BO_MED_F, shear_hi_Pa=b["shear_coarse_Pa"] * BO_FINE_F,
                 fume_pct=min(100.0, b["fume_caught_pct"] + BO_FUME_ADD), fume_coarse_pct=b["fume_caught_pct"],
                 flow_L_min=b["lpm"], mesh="coarse", sheet_share_coarse=b["coverage_pct"])
        mcs = bo_meshchecks(b["case"])
        mc = mcs.get("medium")
        if mc is not None:      # score on the finest mesh this run has for the case
            g.update(sheet_mean=mc["sheet_mean"], sheet_share=mc["coverage"], shear_Pa=mc["shear_coarse"],
                     shear_hi_Pa=mc["shear_coarse"] * BO_FINE_OVER_MED,
                     fume_pct=min(100.0, mc["fume"] + BO_FUME_ADD_MED), fume_medium_pct=mc["fume"],
                     mesh="medium", medium_case=mc["case"], sheet_share_medium=mc["coverage"])
        fm = mcs.get("fine")
        if fm is not None:      # the fine mesh: its own values; shear as the range over the two finest meshes
            two = [fm["shear_coarse"]] + ([mc["shear_coarse"]] if mc is not None else [])
            g.update(sheet_mean=fm["sheet_mean"], sheet_share=fm["coverage"], shear_Pa=min(two), shear_hi_Pa=max(two),
                     fume_pct=fm["fume"], fume_fine_pct=fm["fume"], mesh="fine", fine_case=fm["case"])
        out.append(Level("t3_gas", "bo", (f"best of the T3 gas BO's cases ({b['case']}): {b['lpm']:g} L/min, slot {b['slot_h']:g} mm, collector "
                                          f"opening {b['col_h']:g} mm, {int(b['screens'])} screens"), (), (),
                         dict(lpm=float(b["lpm"]), gas=g, case=b["case"], slot_h=b["slot_h"], col_h=b["col_h"],
                              screens=int(b["screens"]),
                              redraw_h=((1.0, 3.0) if (b["slot_h"], b["col_h"], int(b["screens"])) != (4.0, 6.0, 3) else (0.0, 0.0))),
                         "simulation", (f"desktop-lpbf/pareto/front/bo_t3gas/runs.csv case {b['case']} (OpenFOAM, coarse "
                                        "mesh) and its medium- and fine-mesh re-runs in bo_t3gas/meshcheck.jsonl; shear as the "
                                        "range over the two finest meshes" if fm is not None else
                                        f"desktop-lpbf/pareto/front/bo_t3gas/runs.csv case {b['case']} (OpenFOAM, coarse "
                                        "mesh) and its medium-mesh re-run in bo_t3gas/meshcheck.jsonl; shear scaled to the fine "
                                        "mesh by the drawn case's fine/medium ratio" if mc is not None else
                                        f"desktop-lpbf/pareto/front/bo_t3gas/runs.csv case {b['case']} (OpenFOAM, "
                                        "coarse mesh; shear scaled by the drawn case's medium and fine ratios)"),
                         ("the drawn nozzle at another flow: a setting, no new parts" if (b["slot_h"], b["col_h"], int(b["screens"])) == (4.0, 6.0, 3) else "the MK-27 nozzle and collector drawings change before they are ordered: 1-3 h"), origin="bo"))
    return out


def d40_gas_levels():
    """The Ø40 (and Ø25) bed's nozzle (gas run, issue 389). Its mesh-checked CFD has the drawn MK-11 at 27 L/min
    with no part of the bed at 2.5 m/s (mean 2.26 m/s), so the drawn nozzle runs at the repo's 32.4 L/min case."""
    rec = _gas_line("GZD40", "Ø40 slot nozzle to the gas run's recipe: laser-cut 5052 stack (MK-11a redrawn), 55 x 5 mm "
                    "slot with the deck as its floor, exit 15 mm before the plate, perforated layer and cloth "
                    "(GAS-D40-OPT-OSHCUT)", 145.06 - 13.56, 262.51 - 13.56, "FT-0 -> FT-1 upgrade",
                    "the gas run's Ø40 recipe, less the drawn MK-11a it replaces at the made-part route's price "
                    "(JLC3DP $13.56, lean/out/made-parts.csv; the credit was OSH Cut's $110.39 before a reviewer's "
                    "finding of 2026-12-12)", GAS_SRC)
    return [
        Level("d40_gas", "na", "not the Ø40 bed", (), (), {}, "na", ""),
        Level("d40_gas", "drawn32", "the drawn MK-11 flat nozzle at 32.4 L/min", (), (),
              dict(lpm=32.4, gas=dict(sheet_mean=2.713, sheet_share=93.0, shear_Pa=0.1187, shear_hi_Pa=0.124,
                                      fume_pct=98.1, flow_L_min=32.4)),
              "simulation", f"{GAS_SRC} GAS-D40-MK11-OSHCUT-32",
              "93 % of the bed at 2.5 m/s, but the rim reaches 0.119-0.124 Pa, at the 0.118 Pa lift line", origin="gas"),
        Level("d40_gas", "recipe47", "the gas run's Ø40 recipe at 47 L/min: 55 x 5 mm slot, deck as floor (OSH Cut)",
              (), (rec,),
              dict(lpm=47.3, redraw_h=(1.0, 2.0), gas=dict(sheet_mean=2.89, sheet_share=100.0, shear_Pa=0.0951,
                                                            shear_hi_Pa=0.0951, fume_pct=100.0, flow_L_min=47.3)),
              "simulation", f"{GAS_SRC} GAS-D40-OPT-OSHCUT-47",
              "run 10 % over the 43 L/min design point, as the gas run advises", origin="gas"),
    ]


def piston_levels():
    m2 = part_line("M2", stage="FT-1", gate="stages arrive", why="Zaber X-VSR20A piston stage, 100 N (on the Zaber order)")
    return [
        Level("piston", "thorlabs", "Thorlabs KMTS50E/M bundle, one O-ring", (), (),
              dict(rating_N=44.0, load_pct=(36, 47), changes_h=(8.0, 24.0)), "quote",
              f"{LEAN_SRC} 'Piston stage: Thorlabs'; desktop-lpbf/fast-track/analysis/out/fea/struct.md",
              "36-47 % of 44 N with one O-ring at 10 % squeeze (two O-rings break out at 116 %)"),
        Level("piston", "zaber_vsr20a", "Zaber X-VSR20A (100 N)", ("TH1", "TH2", "JB1"), (m2,),
              dict(rating_N=100.0, load_pct=(8, 42), changes_h=(0.0, 0.0)), "quote",
              f"{PARTS_SRC} M2; {LEAN_SRC} 'The X-VSR20A is a line'",
              "both Zaber stages then go on one order over the card limit: a purchase order"),
    ]


def powder_levels():
    m3s = part_line("M3s", stage="FT-1", why="Ø40 hopper outlet shutter (powder-deposit.md remedy 6)")
    return [
        Level("powder", "slot3_as_drawn", "Ø40 hopper before #413 (3.0 mm slot)", (), (),
              dict(layers_per_stroke=90.3, s_layer=0.10, redraw_h=(0, 0)), "simulation",
              f"{CFG_SRC} FT-1-d40 dose_factor_pulsed (PR 355 DEM)", "keeps flowing after the vibrator stops: 90 layers "
              "a stroke, so it cannot run a build as drawn"),
        Level("powder", "slit15", "Ø40 hopper as re-cut in #413 (1.5 mm slit, 1.0 mm lips), pulsed", (), (),
              dict(layers_per_stroke=2.0, s_layer=0.90, redraw_h=(0, 0)), "simulation",
              "desktop-lpbf/fast-track/README.md §3.3 (#413, PR 418: AlSi10Mg 2.0 layers a stroke in the DEM); "
              "desktop-lpbf/pareto/bed-recoater (issue 388: 2.2 layers at 30 um)",
              "now the drawing (MK-08a/b re-cut); 316L runs free through the slit and needs the shutter (M3s)"),
        Level("powder", "shutter", "Ø40 hopper with an outlet shutter (M3s)", (), (m3s,),
              dict(layers_per_stroke=None, s_layer=0.75, redraw_h=(4.0, 8.0)), "estimate",
              f"{PARTS_SRC} M3s; desktop-lpbf/powder-deposit.md remedy 6", "planned remedy, not simulated"),
        Level("powder", "t3_hopper", "T3 hopper as drawn (1.5 mm slit, pulsed)", (), (),
              dict(layers_per_stroke=1.96, s_layer=0.90, redraw_h=(0, 0)), "simulation",
              f"{CFG_SRC} FT-1T3 dose_factor_pulsed (PR 355 DEM)", "2.0 layers a stroke, an even sheet with no gaps"),
    ]


def frame_levels():
    g4b = line("FR4", 1, "S1", "Gantry braces (CAD g4b): a low diagonal in the front portal, one over the box at the back, "
               "a second bracket at each brace end and a thick plate under each foot", "80/20 Inc.", 150.0, 400.0,
               "brings the bolted frame's first mode from 48.7 to 62.0 Hz (head and lens) and 43.1 to 55.4 Hz (full head)",
               f"{CFG_SRC} struct_f1_g4b_Hz, struct_f1_full_head_g4b_Hz; price estimate", gate="S1 optics bench assembled",
               status="estimate")
    welded = line("FRW", 1, "S1", "Welded g4b gantry (chamber run CH-03): the cost over CH-02's bolted g4b frame",
                  vendor("welder (chamber run CH-03, estimate)", (7, 21), (0, 1), "chamber run: 10/18/30 days"),
                  451.0, 2385.0, "a welded frame clears 60 Hz with the full head (74.7 Hz, upper bound)",
                  "desktop-lpbf/pareto/chamber/options.csv CH-03 minus CH-02 (estimate)", gate="S1 optics bench assembled",
                  status="estimate")
    pv = vendor("SendCutSend plates + weld (chamber run CH-16)", (2, 14), (0, 2),
                "SendCutSend instant quote: plates as soon as Dec 16, the flange Dec 15; the gussets' weld and the "
                "face skim an estimate (chamber run: 6 / 11 / 25 days)")
    portal = line("FRP", 1, "S1", "Plate portal (CH-16): 3/8 in. 6061 walls and front frame, 1/2 in. head plate, 43 "
                  "angles in tapped holes, the head's 1/2 in. flange with six welded gussets; the Wiegmann 16x12x8 for "
                  "the Saginaw. Cost over the lean frame", pv, 150.0 + 1509.0, 400.0 + 2150.0,
                  "89 Hz with the full head (g4b: 55.4 Hz)", "desktop-lpbf/pareto/chamber/options.csv CH-16 - CH-02, "
                  "plus g4b's braces it replaces", gate="S1 optics bench assembled", status="quote")
    portal_s = line("FRS", 1, "S1", "Plate portal with 1/4 in. steel walls (CH-18). Cost over the lean frame", pv,
                    150.0 + 722.0, 400.0 + 1330.0, "89.7 Hz with the full head; 55.4 if both legs are joints",
                    "desktop-lpbf/pareto/chamber/options.csv CH-18 - CH-02, plus g4b's braces it replaces",
                    gate="S1 optics bench assembled", status="quote")
    return [
        Level("frame", "g3", "gantry as drawn (g3)", (), (),
              dict(f1_Hz=cfg("FT-1-d40", "struct_f1_full_head_Hz"), f1_head_lens_Hz=cfg("FT-1-d40", "struct_f1_bolted_Hz"),
                   hours=(0, 0)), "simulation", f"{CFG_SRC} struct_f1_full_head_Hz (CalculiX, bolted joints)"),
        Level("frame", "g4b", "gantry braced (g4b)", (), (g4b,),
              dict(f1_Hz=cfg("FT-1-d40", "struct_f1_full_head_g4b_Hz"),
                   f1_head_lens_Hz=cfg("FT-1-d40", "struct_f1_g4b_Hz"), hours=(3.0, 6.0)), "simulation",
              f"{CFG_SRC} struct_f1_full_head_g4b_Hz (CalculiX, bolted joints)"),
        Level("frame", "portal", "aluminum plate portal with the head's welded flange, Wiegmann box (chamber run "
              "CH-16)", (), (portal,), dict(f1_Hz=89.2, f1_head_lens_Hz=89.2, f1_both_legs_Hz=58.4, hours=(10.0, 13.0)),
              "simulation", "desktop-lpbf/pareto/chamber/README.md 'For the optimizer' (CH-16 - CH-02; CalculiX, middle "
              "joints, one spring set an angle)", "72 / 89 / 112 Hz at soft / middle / stiff joints; 58.4 Hz if both "
              "legs of every angle are joints; needs a tap test", origin="chamber"),
        Level("frame", "portal_steel", "steel plate portal with the head's welded flange, Wiegmann box (chamber run "
              "CH-18)", (), (portal_s,),
              dict(f1_Hz=89.7, f1_head_lens_Hz=89.7, f1_both_legs_Hz=55.4, hours=(10.5, 13.5)), "simulation",
              "desktop-lpbf/pareto/chamber/README.md 'For the optimizer' (CH-18 - CH-02)",
              "55.4 Hz, no better than g4b, if both legs of every angle are joints", origin="chamber"),
        Level("frame", "welded", "welded g4b gantry (chamber run CH-03)", (), (welded,),
              dict(f1_Hz=74.7, f1_head_lens_Hz=74.7, hours=(4.0, 8.0)), "estimate",
              "desktop-lpbf/pareto/chamber/options.csv CH-03 (claude/pareto-chamber-20261212 fdffba3d): 74.7 Hz "
              "(CalculiX, an upper bound), $4,556/6,629/9,922 against CH-02's $4,105/5,479/7,537, 10/18/30 days",
              "the chamber run: bolted 80/20 joints test at or below the soft end, so g4b's 55.4 Hz may be high",
              origin="chamber"),
    ]


def route_levels(B):
    """Made parts for the FT-1 pieces (lean variant 1 or 2, each at OSH Cut Standard or Priority Rush)."""
    return [
        Level("route", "outside", "all made parts outside (lean variant 1)", (), (), dict(key="v1", rush=False),
              "quote", f"{LEAN_SRC} variant 1; desktop-lpbf/fast-track/lean/out/made-parts.csv",
              "OSH Cut Standard, SendCutSend, Xometry lowest tier, JLC3DP metal print, the lab's H2D"),
        Level("route", "outside_rush", "all outside, OSH Cut Priority Rush", (), (), dict(key="v1", rush=True),
              "quote", "desktop-lpbf/fast-track/lean/oshcut/lean_carts.csv (Priority Rush ships Dec 15)",
              "flat parts ship a working day after the order (+$463)"),
        Level("route", "byu_shop", "flat parts outside, the rest in BYU's shop (lean variant 2)", (), (),
              dict(key="v2", rush=False), "estimate", f"{LEAN_SRC} variant 2; flat/out/hours_flat.json",
              "28.7-71.5 shop hours with two people"),
        Level("route", "byu_shop_rush", "variant 2 with OSH Cut Priority Rush", (), (), dict(key="v2", rush=True),
              "estimate", "desktop-lpbf/fast-track/lean/oshcut/lean_carts.csv", "configuration B's rush cutting"),
    ]


def chamber_levels():
    cube_add = [part_line(i, stage="FT-1", gate=g) for i, g in (
        ("E2", "cube frame and plates arrive (PO)"), ("E3", "pump, KF parts, Pirani, feedthroughs"),
        ("E5", "pump, KF parts, Pirani, feedthroughs"), ("L8", "FT-1 -> FT-1V transfer"),
        ("M1c", "FT-1 -> FT-1V transfer"))]
    return [
        Level("chamber", "box", "stock 304 NEMA 4X box, argon flow purge (FT-1)", (), (),
              dict(o2_ppm=(100, 1000), milestone=None), "simulation",
              "desktop-lpbf/fast-track/README.md; analysis/out/cfd (purge CFD: 1000 ppm in ~3.1 min, 100 ppm in ~5 min)"),
        Level("chamber", "cube", "12 in. vacuum cube with pump-purge (FT-1V), after the box", (), tuple(cube_add),
              dict(o2_ppm=(10, 100), milestone="FT-1V FIRST COUPONS (< 100 ppm)", extra_pieces=CUBE_PIECES,
                   pump_circuit=True), "datasheet", f"{PARTS_SRC} E2, E3, E5, L8, M1c; {CFG_SRC} row FT-1V",
              "the cube keeps the X-LSM100B and the Ø40 bed; ordered on day 0"),
    ]


def site_levels():
    wall = line("CYLW", 1, "FT-0", "Cylinder wall bracket and chain (one cylinder)", "McMaster", 40.0, 90.0,
                "in place of the Justrite stand (G10b)", "lean README cut path (G10b); price estimate", status="estimate")
    glovebox = line("GBX", 1, "FT-0", "Cleatech 2200-2-A acrylic glovebox with gas-in port and relief valve",
                    vendor("Cleatech (glovebox)", (10, 20), (3, 5), "built to order: not read (estimate); freight"),
                    1330.0, 1450.0, "in place of the glove bag", "desktop-lpbf/fast-track/lean/prices.csv glovebox",
                    gate="FT-0 hand-spread layers and pads", status="quote")
    # 2026-12-13 (PR 294): Ophir's page lists the dump (7Z17206) at $2,744. The "$3,162, In Stock" of the 2026-11-27
    # search snapshot was its protective housing and shutter (7Z08344), so the dump's stock isn't known: its "Show"
    # link gives nothing to an anonymous reader. The level stays a what-if: the dump if it is in stock.
    dump_alt = line("L9o", 1, "S2", "Ophir/MKS BD5000W-BB-50 5 kW water-cooled beam dump, if in stock ($2,744 read "
                    "2026-12-13; stock not shown) with a flowmeter and thermocouples",
                    vendor("Ophir/MKS (dump)", (0, 2), (2, 4), "what-if: in stock (not read; the page hides it)"),
                    2894.0, 3044.0, "in place of the out-of-stock EKSMA dump (L9)",
                    "ophiropt.com BD5000W-BB-50 (7Z17206) $2,744, read 2026-12-13; flowmeter and thermocouples "
                    "$150-300 as parts.csv L9", gate="S2 FULL POWER INTO THE DUMP", status="quote")
    lv = [
        Level("site", "buy", "Class D extinguisher and room O2 monitor bought (S3, S4)", (), (), dict(cond=()), "quote",
              f"{PARTS_SRC} S3, S4"),
        Level("site", "cb154", "CB 154's own Class D and room O2 monitor cover the bench", ("S3", "S4"), (),
              dict(cond=("S3: EHS must confirm CB 154's Class D extinguisher reaches the bench",
                         "S4: EHS must confirm the room O2 monitor covers the bench and its alarm relay can hold K4")),
              "estimate", f"{LEAN_SRC} cut path step 1"),
        Level("handling", "glove_bag", "glove bag (AtmosBag)", (), (), dict(cond=()), "quote", "lean/prices.csv glove_bag"),
        Level("handling", "glovebox", "Cleatech acrylic glovebox", ("GB1",), (glovebox,), dict(cond=()), "quote",
              "lean/prices.csv glovebox"),
        Level("handling", "cb154_glovebox", "CB 154's LC Technology glovebox", ("GB1",), (),
              dict(cond=("CB 154's glovebox must be free for Al powder and EHS must agree",)), "estimate", CB154_SRC),
        Level("cylinder", "stand", "Justrite cylinder stand (G10b)", (), (), dict(cond=()), "quote", f"{PARTS_SRC} G10b"),
        Level("cylinder", "wall", "wall bracket and chain", ("G10b",), (wall,), dict(cond=()), "estimate",
              "lean README cut path"),
        Level("pump", "yes", "sample pump for the trace analyzer (G8)", (), (), dict(cond=()), "quote", f"{PARTS_SRC} G8"),
        Level("pump", "no", "no sample pump: the box's +5-10 mbar pushes the sample", ("G8",), (),
              dict(cond=("G8: the trace analyzer's sample flow at +5 mbar must be shown at commissioning",)), "estimate",
              "lean README cut path"),
        Level("dump", "eksma", "EKSMA 1 kW dump (out of stock; lean L9)", (), (), dict(), "quote", f"{PARTS_SRC} L9"),
        Level("dump", "ophir", "Ophir/MKS 5 kW dump, if in stock", ("L9",), (dump_alt,), dict(), "quote",
              "ophiropt.com BD5000W-BB-50, read 2026-12-13"),
        Level("window", "d100", "Ø100 window stack (as drawn)", (), (), dict(redraw_h=(0, 0)), "quote", f"{PARTS_SRC} L8b"),
        Level("window", "d508", "Ø50.8 window, stack redrawn", ("L8b",), (part_line("L8", stage="S2",
              gate="window, cover slides, beam dump (Edmund, Thorlabs)"),), dict(redraw_h=(4.0, 8.0)), "quote",
              f"{PARTS_SRC} L8; lean README cut path"),
        Level("controls", "rtc4_refurb_pc", "RTC4 PCIe in a refurbished tower", (), (), dict(cond=()), "quote",
              "lean/prices.csv refurb_pc"),
        Level("controls", "rtc4_lab_pc", "RTC4 PCIe in a lab PC with a free slot", ("C1",), (),
              dict(assume="a lab PC with a free full-height PCIe slot exists"), "estimate", "lean README cut path"),
        Level("crew", "1", "one person on each assembly day", (), (), dict(n=1), "estimate", LEAN_SRC),
        Level("crew", "2", "two people on each assembly day", (), (), dict(n=2), "estimate",
              "lean README: CREW = 2 adds about $6,400"),
        Level("monitoring", "deferred", "monitoring deferred (glands and spaces kept)", (), (), dict(), "quote", LEAN_SRC),
    ]
    mon_ids = ["MON1", "MON2", "MON4", "MON5", "MON6", "MON8", "MON8b", "C7"]
    mon_add = tuple(part_line(i) for i in mon_ids)
    lv.append(Level("monitoring", "full", "full monitoring set (camera, lights, photodiode, AE, digitizer)", (), mon_add,
                    dict(extra_usd=(800.0, 1500.0), hours=(16.0, 40.0)), "quote",
                    f"{PARTS_SRC} {', '.join(mon_ids)}; made pieces MK-19, MK-19b, MK-21a, MK-22a, MK-15d estimate"))
    return lv


# --------------------------------------------------------------------------------------------------------------
# Commercial machines (family levels). Seeds from the 120 V note; the commercial sibling adds more.
# --------------------------------------------------------------------------------------------------------------
COMMERCIAL = {
    "mx100": dict(label="Mastrex MX100 (Ø100 x 80 mm, 300 W, 120 V)", usd=(39000.0, 39000.0), freight=(1500.0, 3000.0),
                  lead_wd=(20, 60), install_wd=(5, 10), circuit="120V35", coupon="mini_bars",
                  coupon_text="smaller bars: a 100 mm sub-size E8 bar does not fit Ø100 x 80 mm",
                  status="datasheet", source=f"{LASER_SRC} §2 (Mastrex catalog, April 2026)",
                  cond=("enclosure class and interlocks not stated; no NRTL listing found",
                        "O2 monitoring not stated", "lead time not published"),
                  process=dict(power_W=300.0, build_rate=13.65, load=0.86)),
    "mx120": dict(label="Mastrex MX120 (Ø120 x 100 mm, 300 W, 120 V)", usd=(49000.0, 49000.0), freight=(1500.0, 3000.0),
                  lead_wd=(20, 60), install_wd=(5, 10), circuit="120V35", coupon="e8_subsize",
                  coupon_text="sub-size E8 bars fit a Ø120 plate", status="datasheet",
                  source=f"{LASER_SRC} §2 (Mastrex catalog, April 2026)",
                  cond=("enclosure class and interlocks not stated; no NRTL listing found",
                        "O2 monitoring not stated", "lead time not published"),
                  process=dict(power_W=300.0, build_rate=13.65, load=0.86)),
}


def family_levels():
    out = [Level("family", "diy", "assemble-only FT-1 family", (), (), {}, "quote", LEAN_SRC)]
    try:                                    # the commercial run's machines, when its options.csv is there
        import siblings
        sib, _ = siblings.commercial_levels(Level)
    except Exception:                       # noqa: BLE001  (fall back to this branch's two Mastrex rows)
        sib = []
    if sib:
        return out + sib
    for k, m in COMMERCIAL.items():
        out.append(Level("family", k, m["label"], (), (), m, m["status"], m["source"]))
    return out



# --------------------------------------------------------------------------------------------------------------
# From the sibling runs (gatelink.py): circuit plans (controls run) and the field evaluation (safety run's gate 1.2)
# --------------------------------------------------------------------------------------------------------------
CONTROLS_SRC = "desktop-lpbf/pareto/controls/options.csv (claude/pareto-controls-20261212)"
SAFETY_SRC = "desktop-lpbf/pareto/safety/gate.py, options.csv (claude/pareto-safety-20261212)"


def circuit_levels():
    import gatelink as GLK
    out = []
    for k, p in GLK.CIRCUIT_PLANS.items():
        out.append(Level("circuits", k, f"plan {k}: {p['label']}", (), (), dict(p), "estimate",
                         f"{CONTROLS_SRC} {p['opt']['120']} / {p['opt']['208']}; {p['weeks_src']}",
                         note=f"needs: {p['needs']}", origin="controls"))
    return out


def field_eval_levels():
    return [
        Level("field_eval", "prebooked", "field evaluation booked during procurement for the week after assembly",
              (), (), dict(key="FIELD_EVAL_PREBOOKED"), "estimate", f"{SAFETY_SRC} NEED_WEEKS FIELD_EVAL_PREBOOKED "
              "0.5/1.5/6 weeks; SAF-FIELD-EVAL $2,500/$6,000/$20,000 (safety options.csv)", origin="safety"),
        Level("field_eval", "after", "field evaluation requested after assembly", (), (), dict(key="FIELD_EVAL"),
              "estimate", f"{SAFETY_SRC} NEED_WEEKS FIELD_EVAL 2/4/12 weeks; SAF-FIELD-EVAL $2,500/$6,000/$20,000 "
              "(safety options.csv)",
              origin="safety"),
    ]

# --------------------------------------------------------------------------------------------------------------
# Cooling of a water-cooled laser (#411): the building's chilled water through a loop of its own, or a chiller
# --------------------------------------------------------------------------------------------------------------
# Both wait on Facilities: the loop on its tie-in (approval time unknown, cooling/README.md), the chiller on a
# dedicated 20 A circuit (question 12 of day0/chilled-water-questions.md). Timed as the gate's new-circuit track,
# 2 / 4 / 8 weeks (estimate). The loop is the plan; the chiller is the fallback if Facilities says no. Ignored for
# an air-cooled laser (laser_levels adds its recirculator).
FAC_COOL_WD = (10.0, 20.0, 40.0)


def cooling_levels():
    loop = line("L10w", 1, "S2", "Building chilled-water loop: brazed-plate heat exchanger, pump, reservoir, control "
                "valve, flow and leak interlocks, drip tray, insulated PEX to a tee upstream of the atomizer's valves",
                vendor("Chilled-water loop parts", (0, 3), (2, 5), "parts mostly in stock (cooling/parts-loop.csv); "
                       "one solenoid made to order, an in-stock ASCO works"),
                3500.0, 3500.0, "#411: a water-cooled laser on building water, if Facilities confirms capacity",
                f"{PARTS_SRC} L10w; {COOL_SRC} §4 ($3,500 of parts; Facilities' tie-in, $500-2,000, is listed apart "
                "as CB 154 facility work)", gate="S2 FULL POWER INTO THE DUMP",
                status="estimate")
    chiller = line("L10c", 1, "S2", "TEYU CW-6000DN chiller for a dedicated 20 A circuit (the circuit is listed apart)",
                   vendor("TEYU CW-6000DN seller", (0, 2), (2, 5), "stocked in the US, ships in days (#411)"),
                   1700.0, 2333.0, "#411's fallback if Facilities says no to the loop",
                   f"{COOL_SRC} §4 ($1,700-2,333 for the chiller; the new circuit, $500-2,000, is listed apart as CB 154 "
                   "facility work)", gate="S2 FULL POWER INTO THE DUMP", status="estimate")
    return [
        Level("cooling", "loop", "building chilled water through a loop of its own (water-cooled lasers)",
              CHILLER_LINES, (loop,), dict(fac_wd=FAC_COOL_WD, new_circuit=False, fac_usd=(500.0, 2000.0),
                                           fac_row="CB 154 cooling work: Facilities' chilled-water tie-in",
                                           fac_text="Facilities: chilled-water tie-in (time unknown: timed as a new "
                                                    "circuit, 2/4/8 weeks)"),
              "estimate", COOL_SRC, "the plan if Facilities answers questions 1-7 favorably"),
        Level("cooling", "chiller", "TEYU CW-6000DN chiller on its own circuit (the fallback)", CHILLER_LINES,
              (chiller,), dict(fac_wd=FAC_COOL_WD, new_circuit=True, fac_usd=(500.0, 2000.0),
                               fac_row="CB 154 cooling work: a dedicated 20 A circuit for the chiller",
                               fac_text="Facilities: a dedicated 20 A circuit for the chiller (2/4/8 weeks)"),
              "estimate", COOL_SRC, "if Facilities says no to the loop"),
    ]


# --------------------------------------------------------------------------------------------------------------
# The space
# --------------------------------------------------------------------------------------------------------------
ORDER = ["family", "laser", "cooling", "chamber", "bed", "t3_route", "t3_gas", "d40_gas", "piston", "powder", "frame",
         "route", "dump", "window", "circuits", "field_eval", "site", "handling", "cylinder", "pump", "controls",
         "monitoring", "crew"]


def build_levels():
    B = ftlib.baseline()
    lv = (family_levels() + laser_levels() + cooling_levels() + chamber_levels() + bed_levels() + t3_route_levels()
          + t3_gas_levels() + d40_gas_levels()
          + piston_levels()
          + powder_levels() + frame_levels() + route_levels(B) + site_levels() + circuit_levels()
          + field_eval_levels())
    out = {}
    for x in lv:
        out.setdefault(x.var, {})[x.id] = x
    return out


LEVELS = build_levels()


def add_level(level: Level):
    """A sibling's option as a new level (siblings.py)."""
    LEVELS.setdefault(level.var, {})[level.id] = level
    if level.var not in ORDER:
        ORDER.append(level.var)


def feasible(d) -> tuple[bool, str]:
    """The constraints between variables. Returns (ok, why not)."""
    if d["family"] != "diy":
        return True, ""
    bed, ch = d["bed"], d["chamber"]
    t3 = bed in ("t3", "d40_then_t3")
    if t3 and d["t3_route"] == "na":
        return False, "a T3 bed needs a route for its pieces"
    if not t3 and d["t3_route"] != "na":
        return False, "no T3 pieces without the T3 bed"
    if t3 and d.get("t3_gas", "drawn") == "na":
        return False, "a T3 bed needs a gas setting"
    if not t3 and d.get("t3_gas", "na") != "na":
        return False, "no T3 gas setting without the T3 bed"
    if t3 and d.get("d40_gas", "na") != "na":
        return False, "the T3 bed's coupons use the T3 nozzle (the Ø40's first coupons are not scored)"
    if not t3 and d.get("d40_gas", "drawn32") == "na":
        return False, "the Ø40 or Ø25 bed needs its nozzle setting"
    if t3 and d["powder"] not in ("t3_hopper",) and bed == "t3":
        return False, "the T3 bed uses the T3 hopper"
    if bed == "d40_then_t3" and d["powder"] == "t3_hopper":
        return False, "the Ø40 bed comes first: its own hopper"
    if not t3 and d["powder"] == "t3_hopper":
        return False, "the T3 hopper needs the T3 bed"
    # Thorlabs' 44 N stage with the T3 bed: the bed-recoater run checks the worst load at 33.5 N (margin 1.31 against
    # its 1.25 gate; claude/pareto-bed-recoater-20261212 d1eaba17 BR-Z-MTS50), so the pairing is allowed since 07:55.
    if t3 and d["window"] == "d508":
        return False, "the T3 bed needs the Ø100 window"
    if ch == "cube" and bed != "d40":
        return False, "the cube takes the Ø40 bed only (the X-LSM150B is 290 mm; the cube is 289.6 mm inside)"
    return True, ""


def designs(fix=None, vary=None):
    """Every feasible DIY design (fix: var -> level held; vary: the variables enumerated, the rest at their first
    level), then the commercial machines."""
    fix = fix or {}
    names = [v for v in ORDER if v != "family"]
    choices = []
    for v in names:
        if v in fix:
            choices.append([fix[v]])
        elif vary is None or v in vary:
            choices.append(list(LEVELS[v]))
        else:
            choices.append([next(iter(LEVELS[v]))])
    for combo in itertools.product(*choices):
        d = dict(zip(names, combo))
        d["family"] = "diy"
        ok, _ = feasible(d)
        if ok:
            yield d
    for k in LEVELS["family"]:
        if k != "diy":
            d = {v: "na" for v in names}
            d["family"] = k
            for v in ("site", "handling", "cylinder", "pump", "crew", "field_eval"):
                d[v] = fix.get(v, next(iter(LEVELS[v])))
            yield d


def describe():
    print("variables and levels:")
    for v in ORDER:
        print(f"  {v}: {', '.join(LEVELS[v])}")
    n = sum(1 for _ in designs())
    print("feasible designs:", n)


if __name__ == "__main__":
    describe()
    print(json.dumps({"T3 Xometry (usd, latest arrival wd, shop h)": T3_X, "Ø25 set": D25_X, "cube pieces": CUBE_X},
                     default=str))
