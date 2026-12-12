#!/usr/bin/env python
"""Configuration data for the decision video (PR 294): the CSVs its charts and narration read.

Run:  /tmp/venv/bin/python desktop-lpbf/fast-track/video/decision/data/build_data.py [name ...]
      (no names = every table; names: machines lasers made_parts process schedule power risks cards readme)

Every table is derived from the repo's own files, so new numbers drop in on a re-run:
  parts.csv, fast_track.py (costs(), schedule(); imported, never run), out/summary.md (text, for the compare table),
  orders/mock_orders.py (lines(); imported) and orders/out/*.csv, fab/out/hours.json, flat/out/*.json,
  flat/schedule_flat.py (network(); imported), quotes/quotes.csv, fab/out/xometry/totals.json,
  fab/out/xometry-quotes.csv, process/meltpool.py and sourcing/power_120v_check.py (imported),
  control/power-budget.csv, cad/out/electrical.json, ../bom.csv (PR 266).
Nothing outside this folder is written. The values that no file holds in machine-readable form (the laser
candidates' facts from the three sourcing reports, the machines' descriptions, the quote totals that only
quotes/README.md gives, the risks) are in ONE block below, "HAND-ENTERED", each with its source file and section.

Every row carries `source` (repo path and section or row id) and `status`:
  simulated  from a simulation run's results file
  quoted     a price a vendor's quoting page or API returned for our files (not an order)
  listed     a price or fact read on a public listing or data sheet
  computed   arithmetic by a repo script on the inputs above
  estimate   an allowance or a judgement in the repo, not read or computed from a source
Dollar columns keep the exact value; `<name>_r500` is the same rounded to the nearest $500 (halves up, as
fast_track.r500). A positive value that rounds to 0 reads "under $250" there.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import math
import pathlib
import re
import sys

import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[2]                 # desktop-lpbf/fast-track
LPBF = FT.parent                     # desktop-lpbf
REPO = LPBF.parent
for _p in (FT, FT / "orders", FT / "cad", FT / "fab", FT / "flat", FT / "process", FT / "sourcing"):
    sys.path.insert(0, str(_p))

P_FT = "desktop-lpbf/fast-track/"    # prefix of every fast-track source path
ORDER_DAY = dt.date(2026, 12, 14)    # the Monday every schedule here starts from (orders/, flat/)
THREE_WEEK_MARK = dt.date(2027, 1, 4)
RATE = 65.0                          # USD per BYU shop hour (fab/out/hours.json rate_usd_h, parts.csv F2a-F2d)

WARN: list[str] = []                 # things a builder could not read; printed at the end and written to the README


# ======================================================================================================================
# helpers
# ======================================================================================================================
def r500(x):
    """nearest $500, halves up (the rule of fast_track.r500)"""
    return int(math.floor(float(x) / 500.0 + 0.5) * 500)


def r500s(x):
    """the value the video shows: nearest $500; a positive value that rounds to 0 reads 'under $250'; '' if unknown"""
    if x is None or x == "" or (isinstance(x, float) and math.isnan(x)):
        return ""
    x = float(x)
    if x > 0 and r500(x) == 0:
        return "under $250"
    return r500(x)


def money_cols(row, name, value):
    row[name] = "" if value is None else (round(float(value), 2) if value != "" else "")
    row[name + "_r500"] = r500s(value)


def src(path, where=""):
    return (P_FT + path if not path.startswith(("desktop-lpbf/", "PR ")) else path) + (": " + where if where else "")


def jload(rel):
    return json.loads((FT / rel).read_text())


def write(name, rows, cols=None):
    df = pd.DataFrame(rows)
    if cols:
        for c in cols:
            if c not in df.columns:
                df[c] = ""
        rest = [c for c in df.columns if c not in cols]
        df = df[cols + rest]
    missing = [c for c in ("source", "status") if c not in df.columns]
    assert not missing, f"{name}: no {missing} column"
    assert df["source"].astype(str).str.len().min() > 0, f"{name}: a row has no source"
    bad = set(df["status"]) - {"simulated", "quoted", "listed", "computed", "estimate"}
    assert not bad, f"{name}: status {bad}"
    df.to_csv(HERE / name, index=False, quoting=csv.QUOTE_MINIMAL)
    print(f"wrote {name}: {len(df)} rows x {len(df.columns)} columns")
    return df


# working days, with the holidays the flat schedule and the mock orders both assume
def holidays():
    try:
        return {dt.date.fromisoformat(d) for d in jload("flat/out/schedule_flat.json")["holidays"]}
    except Exception as e:                      # the file is missing: the same five days, hand-entered
        WARN.append(f"flat/out/schedule_flat.json holidays not read ({e}); using the five days in build_data.py")
        return {dt.date(2026, 12, 24), dt.date(2026, 12, 25), dt.date(2026, 12, 31), dt.date(2027, 1, 1),
                dt.date(2027, 1, 18)}


HOLIDAYS = holidays()


def workday_dates(n, start=ORDER_DAY):
    """date of working day k (k = 0 is the order day), for k = 0..n (flat/schedule_flat.py's rule)"""
    out, d = [start], start
    while len(out) <= n:
        d += dt.timedelta(days=1)
        if d.weekday() < 5 and d not in HOLIDAYS:
            out.append(d)
    return out


DATES = workday_dates(140)


def end_date(x):
    """the working day a task that ends at x working days from the order day's start ends on (schedule_flat.end_date)"""
    return DATES[min(max(0, math.ceil(x - 1e-6) - 1), len(DATES) - 1)]


def start_date(x):
    """the working day a task that starts at x working days from the order day's start begins on"""
    return DATES[min(int(math.floor(x + 1e-6)), len(DATES) - 1)]


def wd_index(d):
    """index k of the working day d (or of the next working day, if d is a day off)"""
    if isinstance(d, str):
        d = dt.date.fromisoformat(d)
    for k, x in enumerate(DATES):
        if x >= d:
            return k
    return len(DATES) - 1


def weeks_from_order(d):
    if isinstance(d, str):
        d = dt.date.fromisoformat(d)
    return round((d - ORDER_DAY).days / 7.0, 1)


def business_days(d0, d1):
    """Mon-Fri days after d0 up to and including d1 (a vendor's business days: no BYU holidays removed)"""
    n, d = 0, d0
    while d < d1:
        d += dt.timedelta(days=1)
        if d.weekday() < 5:
            n += 1
    return n


def dstr(d):
    return d.isoformat() if isinstance(d, dt.date) else (d or "")


# ======================================================================================================================
# HAND-ENTERED  (everything in this block was typed from a repo document; each entry names the file and section)
# ======================================================================================================================
# ---- H1. Machines: what each is (README.md Short answer, §FT-1T3 table, §3.3-3.4; process/README.md; PR 266's files)
MACHINES = {
    "FT-0": dict(
        name="FT-0: single-track bench",
        what_it_is="The used laser chain over a heated Ø40 plate in the purge box; layers spread by hand, no stages",
        bed="Ø40 plate in a heated well", parts_per_build="single tracks and hand-spread pads (no built parts)",
        build_height_mm="single layers", atmosphere="argon flow purge in a gasketed NEMA 4X box",
        o2_expected_ppm="100-1000 (flow purge; FT-0's O2 log is what settles it)",
        cannot_do="No recoater or piston, so no multi-layer builds, coupons or bars",
        upgrade_path="FT-0 -> FT-1: add the two stages, the hopper and the block heaters (1-2 working days, estimate)",
        desc_source=src("README.md", "Short answer; §2 The alternatives; §3.4")),
    "FT-1-d40": dict(
        name="FT-1 on the Ø40 bed",
        what_it_is="FT-0 plus a piston stage and a moving-hopper recoater; FT-1's first coupons come off this bed",
        bed="Ø40 plate (Ø30 build area); a Ø25 sleeve takes 15 g loads",
        parts_per_build="three 10 x 10 mm cubes and two 5 x 5 mm cubes (the first build)",
        build_height_mm="10 (333 layers) to 15 (500 layers)",
        atmosphere="argon flow purge, 27 L/min cross-flow while lasing",
        o2_expected_ppm="100-1000 (flow purge)",
        cannot_do="No tensile bars on this bed; under 100 ppm O2 is not expected from a flow purge",
        upgrade_path="hand swap to the three-bar bed (FT-1T3) after the first coupons; FT-1V if the purge stalls",
        desc_source=src("README.md", "Short answer; §FT-1T3 table ('Was' column); process/README.md first build")),
    "FT-1T3": dict(
        name="FT-1T3: FT-1 with the three-bar bed",
        what_it_is="FT-1 with the 112 x 51 mm plate (FT-1's default bed since 2026-12-09), X-LSM150B recoater, "
                   "Ø100 window, 600 W heater supply and an 86 L/min gas line",
        bed="112 x 51 mm plate in a wire-EDM bore",
        parts_per_build="three sub-size ASTM E8 flat bars (104 x 13 mm blanks)",
        build_height_mm="11 (367 layers)",
        atmosphere="argon flow purge, 86 L/min while lasing; about 15 std m3 a build (1.6 size-300 cylinders)",
        o2_expected_ppm="100-1000 (flow purge; the mixing model gives 100 ppm after 4-10 min at 86 L/min)",
        cannot_do="Under 100 ppm O2 not expected from a purge; the far blank's gas speed sits at the 2.5 m/s mark; "
                  "needs an outside wire-EDM bore and two argon cylinders a build",
        upgrade_path="keeps the Ø40 and Ø25 beds as hand swaps; a doser line (M5) is the planned upgrade",
        desc_source=src("README.md", "§FT-1T3 (2026-12-09) table and checks")),
    "FT-1V": dict(
        name="FT-1V: the Ø40 bed in a vacuum cube",
        what_it_is="FT-1's Ø40 bed, stages and optics in a stock 12 in. vacuum cube with a pump-purge kit",
        bed="Ø40 plate (keeps the X-LSM100B and the Ø50.8 window)",
        parts_per_build="three 10 x 10 mm cubes and two 5 x 5 mm cubes",
        build_height_mm="10 (333 layers) to 15 (500 layers)",
        atmosphere="pump-purge, then argon",
        o2_expected_ppm="under 100 (pump-purge)",
        cannot_do="No three-bar bed: the cube is 289.6 mm inside and the X-LSM150B is 290 mm long; the cube needs "
                  "a purchase order",
        upgrade_path="the fallback if FT-1's purge stalls above about 500 ppm",
        desc_source=src("README.md", "Short answer; §FT-1T3 first paragraph; §5 Risks")),
    "PR266": dict(
        name="PR 266's full machine (reference)",
        what_it_is="The sealed low-profile machine: heated Ø25 / Ø50 / Ø75 build modules, hot swap, tray services "
                   "and robot handling",
        bed="Ø25 / Ø50 / Ø75 build modules in one floor port",
        parts_per_build="by module (not fixed in PR 266's files)",
        build_height_mm="40 (the Ø25 module's stroke); up to 71 on Ø50",
        atmosphere="vacuum-argon pump-purge cycles, closed-loop make-up",
        o2_expected_ppm="1-10 as the fast-track README puts it; PR 266's README: hold <= 100, aim for about 10",
        cannot_do="Can't give first coupons in weeks: a new laser alone takes 12-15 weeks to arrive, and with used "
                  "majors the machine is assembled at about 10-11.5 weeks",
        upgrade_path="the fast track's laser chain, safety parts and process data carry over (README §4)",
        desc_source=src("README.md", "Short answer; §1") + "; desktop-lpbf/README.md §3.4, BOM; "
                    "desktop-lpbf/modules.md reservoir table; desktop-lpbf/robot-build/lead-times.md Short answer"),
}
# PR 266's schedule and hours (desktop-lpbf/robot-build/lead-times.md, Short answer and §5): weeks until the machine
# is assembled (commissioning to first coupons is not estimated there), and machining hours for 57 parts
PR266_FACTS = dict(assembled_weeks_new=(13.0, 16.0), assembled_weeks_used=(10.0, 11.5), all_byu_weeks=(19.0, 20.0),
                   laser_new_weeks=(12.0, 15.0), shop_h_4axis=287.3, shop_h_3axis=302.3,
                   at_spec_new=115594.0, at_spec_used=(70334.0, 75560.0), bom_used=(68202.0, 117459.0),
                   readme_total=(70478.0, 154119.0))          # desktop-lpbf/README.md BOM "Total" line (2026-11-22)

# PR 266's own branch is newer than this checkout's copy of its files (this PR is stacked on an older commit of it).
# Read on 2026-12-11 with `git show origin/claude/issue-260-20261113-2332:desktop-lpbf/README.md` (status block: BOM,
# shop hours; §6 'Total'; §4 O2), cost-scenarios.md (Short answer) and execution-plan.md (§4.2). The simulation run
# records the same figures in analysis/out/configurations/machines/results.json (config PR266), which build_machines()
# checks them against.
PR266_BRANCH = dict(bom=(123499.0, 196221.0), bom_lines=71, bom_date="2026-12-09", used=(90000.0, 152000.0),
                    shop_h=359.1, machined_parts=74, first_prints_weeks=(8.0, 14.0),
                    o2="under 100, ideally about 10 (PR 266's README §4); the fast-track README quotes 1-10",
                    bed="five build modules on zero-point clamps: Ø25, Ø50 and Ø75 (40 mm stroke), Ø50 with a 110 mm "
                        "stroke, and a 112 x 51 mm three-bar module",
                    height="110 on the long-stroke Ø50 module; 40 on the other round modules",
                    parts="three E8 bars on the 112 x 51 mm module; by module otherwise",
                    source="PR 266's branch (origin/claude/issue-260-20261113-2332, not in this checkout): "
                           "desktop-lpbf/README.md status block, §4 and §6 'Total'; cost-scenarios.md Short answer; "
                           "execution-plan.md §4.2",
                    sims=P_FT + "analysis/out/configurations/machines/results.json: config PR266")

# ---- H2. Totals as the documents print them (for machine_totals_by_source.csv; nothing here feeds machines.csv)
DOC_TOTALS = [
    # (machine, low, high, without-monitoring low, high, source)
    ("FT-0", 24500, 41000, 19500, 34500, src("README.md", "Short answer and §3.8 table")),
    ("FT-1T3", 37500, 61500, 32000, 53500, src("README.md", "Short answer and §3.8 table (FT-1 with the T3 bed)")),
    ("FT-1V", 44000, 66000, 38500, 58000, src("README.md", "Short answer and §3.8 table")),
    ("FT-0", 23500, 40500, None, None, "PR 294's description (older)"),
    ("FT-1T3", 36500, 61000, 31500, 53000, "PR 294's description (older)"),
    ("FT-1V", 43000, 65500, None, None, "PR 294's description (older)"),
]

# ---- H3. Lasers. Sources: A = sourcing/2026-12-11-laser-and-used-parts.md (PR 375), §3 ranked table and score table;
#      B = sourcing/2026-12-11-prc-candidates.md (PR 374), §ranked tables; C = sourcing/2026-12-11-120v-lasers.md
#      (PR 376), §2-§4 and §8. `listing_usd` is the asking price as read on 2026-12-11; prices with freight come from
#      parts.csv (same id). amps_208 and input_W are the report's figures. M2 None = the maker states none.
A_, B_, C_ = ("sourcing/2026-12-11-laser-and-used-parts.md", "sourcing/2026-12-11-prc-candidates.md",
              "sourcing/2026-12-11-120v-lasers.md")
V208 = "new 208/240 V circuit"
V120 = "new 120 V circuit"
LASERS = [
    # ---------------- used 400-500 W (PR 375, ranks 1-8) ----------------
    dict(id="L1", group="used 400-500 W", representative=True, short_name="IPG YLR-400-SM-EOS, used (El Paso)",
         maker="IPG Photonics", model="YLR-400-SM-EOS", new_used="used (made Feb 2015)",
         origin="country of manufacture not recorded; ships from El Paso TX",
         power_W=400, wavelength_nm=1070, M2=1.1, M2_basis="IPG's YLR-SM series figure", core_um="",
         beam_mm=5.0, beam_basis="IPG's own collimator on the fiber (in the photos)",
         cooling="water (probable: water in/out in the photos; no label confirms it)", chiller_needed="probably",
         mains="1/N/PE 200-240 VAC, 10 A, 50/60 Hz (rating label)", mains_V="200-240", mains_phase=1,
         mains_A=10.0, mains_A_basis="label", input_W=1400, input_W_basis="estimate (control/power-budget.csv)",
         amps_120_key=None, cb154_circuit=V208,
         cb154_note="circuit A: two-pole 15 A, or 1PA-3,5 if Facilities confirms it is free; plus circuit C for a chiller",
         listing_usd=2099.99, price_note="or best offer; the dealer's own store shows '1 in stock, ready to ship'; "
                                         "its eBay listing ended Dec 6",
         report_total_usd=4100, lead_text="LTL freight about a week (3-8 working days in fast_track.py); the bench "
                                          "test then needs the LSO's approval, the circuit and a chiller",
         lead_wd=(3, 8), returns="30-day guarantee from delivery, with an RMA",
         ft1_change="none: FT-1 is designed around it (affixed collimator, hw/ipg.py); a chiller (L10) if water-cooled",
         run="PR 375", rank=1, score=11, score_max=14,
         risk="One unit, and its pages disagree (eBay ended, the store shows stock): confirm by phone. Nothing states "
              "that it lases; hours and cooling aren't stated",
         screenshot="sourcing/img/2026-12-11-laser-1-oco-m6860.png", source=src(A_, "§3 rank 1") + "; parts.csv L1",
         status="listed"),
    dict(id="L1c", group="used 400-500 W", representative=True, short_name="IPG YLR-500-AC, used (broker listing)",
         maker="IPG Photonics", model="YLR-500-AC-Y11", new_used="used (made 2018)",
         origin="not stated; San Francisco area", power_W=500, wavelength_nm=1070, M2=1.1,
         M2_basis="IPG's YLR-SM series figure", core_um="", beam_mm=5.0,
         beam_basis="assumed: an HLC-8 collimator chosen for a 5 mm beam (none comes with it)",
         cooling="air", chiller_needed="no",
         mains="100-240 V, 1.6 kW per GoPhotonics (PR 375); IPG's own sheets give 200-240 V from 400 W up (PR 376)",
         mains_V="100-240 or 200-240 (sources differ)", mains_phase=1, mains_A=8.0,
         mains_A_basis="about 8 A at 208/240 V (PR 375 §6)", input_W=1600, input_W_basis="GoPhotonics",
         amps_120_key=None, cb154_circuit=V208,
         cb154_note="circuit A (about 8 A); a dedicated 120 V 20 A circuit (about 13-14 A) only if the label reads "
                    "100-240 V; no chiller circuit",
         listing_usd=14000.0, price_note="asking; the listing gives the new price as $29,310",
         report_total_usd=14500, lead_text="not stated; freight, plus finding an HLC-8 collimator", lead_wd=None,
         returns="none stated; a video is offered",
         ft1_change="a collimator for the HLC-8 plug; run at 400 W or less; no chiller",
         run="PR 375", rank=2, score=10, score_max=14,
         risk="About seven times L1's price, so it needs a purchase order; the mains rating differs between two "
              "sources; no recourse stated",
         screenshot="sourcing/img/2026-12-11-laser-2-laserresale-7622.png",
         source=src(A_, "§3 rank 2") + "; " + src(C_, "§3 note on IPG's 400 W and up") + "; parts.csv L1c",
         status="listed"),
    dict(id="L1d", group="used 400-500 W", representative=False, short_name="IPG YLR-400-SM-EOS, used (Houston)",
         maker="IPG Photonics", model="YLR-400-SM-EOS", new_used="used (label: Apr 2016)", origin="Germany (label)",
         power_W=400, wavelength_nm=1070, M2=1.1, M2_basis="IPG's YLR-SM series figure", core_um="", beam_mm=5.0,
         beam_basis="assumed as L1; no fiber shows in the photos", cooling="water (label: water in/out, 3.5 bar)",
         chiller_needed="yes", mains="1/N/PE 200-240 VAC, 10 A (label)", mains_V="200-240", mains_phase=1,
         mains_A=10.0, mains_A_basis="label", input_W=1400, input_W_basis="as L1 (estimate)", amps_120_key=None,
         cb154_circuit=V208, cb154_note="circuit A, plus circuit C for the chiller",
         listing_usd=3995.0, price_note="or best offer", report_total_usd=6000,
         lead_text="freight about a week if the fiber is intact; unknown if IPG has to refit a fiber", lead_wd=(3, 8),
         returns="14-day returns", ft1_change="none if its fiber and collimator are there",
         run="PR 375", rank=3, score=9, score_max=14,
         risk="No delivery fiber in the photos: if it was cut, only IPG can fit a new one. Over $3,500 with freight",
         screenshot="sourcing/img/2026-12-11-laser-3-ebay-387576560381.png",
         source=src(A_, "§3 rank 3") + "; parts.csv L1d", status="listed"),
    dict(id="L1j", group="used 400-500 W", representative=False, short_name="SPI redPOWER R4 400 W, used (in Germany)",
         maker="SPI Lasers", model="redPOWER R4, SP-400C-0005", new_used="used (made 2009; 34 h emission)",
         origin="not stated; the unit is in Germany", power_W=400, wavelength_nm=1070, M2=1.1,
         M2_basis="the listing: M2 < 1.1, TEM00", core_um="", beam_mm=5.0, beam_basis="its 5 mm collimator (listing)",
         cooling="water", chiller_needed="yes", mains="current not stated", mains_V="not stated", mains_phase="",
         mains_A="", mains_A_basis="", input_W="", input_W_basis="", amps_120_key=None, cb154_circuit=V208,
         cb154_note="circuit A if single-phase and 10 A or less (to confirm), plus circuit C for the chiller",
         listing_usd=32725.0, price_note="asking", report_total_usd=34500,
         lead_text="not stated; import from Germany", lead_wd=None, returns="none stated",
         ft1_change="an SPI driver beside hw/ipg.py and its control wiring; a chiller",
         run="PR 375", rank=4, score=8, score_max=14,
         risk="Price (purchase order), import and duty; mains current not stated",
         screenshot="", source=src(A_, "§3 rank 4") + "; parts.csv L1j", status="listed"),
    dict(id="L1e", group="used 400-500 W", representative=False, short_name="IPG YLR-500-AC, used (Seoul)",
         maker="IPG Photonics", model="YLR-500-AC", new_used="used ('power on tested, not functional tested')",
         origin="United States (item specifics); ships from Seoul", power_W=500, wavelength_nm=1070, M2=1.1,
         M2_basis="IPG's YLR-SM series figure", core_um="", beam_mm=5.0,
         beam_basis="assumed; the delivery end was not checked", cooling="air", chiller_needed="no",
         mains="100-240 V (PR 375's score table; see L1c for the conflict)", mains_V="100-240 or 200-240 (sources differ)",
         mains_phase=1, mains_A=8.0, mains_A_basis="as L1c", input_W=1600, input_W_basis="as L1c",
         amps_120_key=None, cb154_circuit=V208, cb154_note="as L1c",
         listing_usd=4999.90, price_note="plus about $1,950 shipping and import duties", report_total_usd=7000,
         lead_text="not stated; ships from South Korea", lead_wd=None, returns="as is, no returns",
         ft1_change="a collimator if none comes with it; run at 400 W or less",
         run="PR 375", rank=5, score=7, score_max=14,
         risk="No returns and no evidence that it lases; import duties; over $3,500",
         screenshot="", source=src(A_, "§3 rank 5") + "; parts.csv L1e", status="listed"),
    dict(id="L1g", group="used 400-500 W", representative=False, short_name="IPG YLR-500-WC, used (California)",
         maker="IPG Photonics", model="YLR-500-WC", new_used="used", origin="not shown (no label in the photos)",
         power_W=500, wavelength_nm=1070, M2=1.1, M2_basis="IPG's YLR-SM series figure", core_um="", beam_mm=5.0,
         beam_basis="assumed; the fiber's end isn't shown", cooling="water", chiller_needed="yes",
         mains="not read (the same series at 400 W: 200-240 V, 1,600 VA)", mains_V="200-240 (by the series)",
         mains_phase=1, mains_A=7.7, mains_A_basis="about 7.7 A at 208 V (PR 375 §6)", input_W=1600,
         input_W_basis="PR 375 §6", amps_120_key=None, cb154_circuit=V208,
         cb154_note="circuit A, plus circuit C for the chiller",
         listing_usd=1300.0, price_note="or best offer", report_total_usd=3500,
         lead_text="not stated; freight within the US", lead_wd=(3, 8), returns="no returns",
         ft1_change="a collimator if the fiber's end needs one; a chiller; run at 400 W or less",
         run="PR 375", rank=6, score=6, score_max=14,
         risk="No returns, no label shown, nothing states that it lases", screenshot="",
         source=src(A_, "§3 rank 6") + "; parts.csv L1g", status="listed"),
    dict(id="L1f", group="used 400-500 W", representative=False, short_name="SPI SP-400C-W, used (Minneapolis)",
         maker="SPI Lasers", model="SP-400C-W-S6-A-A (redPOWER HS)",
         new_used="used (made 2010, refurbished by SPI in 2012, under 10 h)", origin="not stated",
         power_W=400, wavelength_nm=1070, M2=1.1, M2_basis="assumed single-mode as listed", core_um="", beam_mm=5.0,
         beam_basis="assumed; the delivery end isn't stated", cooling="water", chiller_needed="yes",
         mains="not read", mains_V="not read", mains_phase="", mains_A="", mains_A_basis="", input_W="",
         input_W_basis="", amps_120_key=None, cb154_circuit=V208,
         cb154_note="circuit A if single-phase and 10 A or less (to confirm), plus circuit C",
         listing_usd=19950.0, price_note="asking; the listing gives the new price as $37,000", report_total_usd=22000,
         lead_text="not stated", lead_wd=None, returns="none stated",
         ft1_change="an SPI driver beside hw/ipg.py; a collimator; a chiller",
         run="PR 375", rank=7, score=6, score_max=14, risk="Price (purchase order); delivery end and mains not stated",
         screenshot="", source=src(A_, "§3 rank 7") + "; parts.csv L1f", status="listed"),
    dict(id="L1h", group="used 400-500 W", representative=False, short_name="IPG YLR-400-WC, used (Tennessee, 3 units)",
         maker="IPG Photonics", model="YLR-400-WC", new_used="used (2017-2020)", origin="Germany (the 2020 unit's label)",
         power_W=400, wavelength_nm=1070, M2=1.1, M2_basis="IPG's YLR-SM series figure", core_um="", beam_mm=5.0,
         beam_basis="assumed; the fiber's end is capped", cooling="water", chiller_needed="yes",
         mains="200-240 VAC single-phase, 1,600 VA (label)", mains_V="200-240", mains_phase=1, mains_A=7.7,
         mains_A_basis="1,600 VA at 208 V", input_W=1600, input_W_basis="label (VA)", amps_120_key=None,
         cb154_circuit=V208, cb154_note="circuit A, plus circuit C for the chiller",
         listing_usd=4500.0, price_note="or best offer, each", report_total_usd=6500,
         lead_text="not stated; freight within the US", lead_wd=(3, 8), returns="no returns",
         ft1_change="a collimator if the capped end needs one; a chiller",
         run="PR 375", rank=8, score=5, score_max=14,
         risk="No returns; a new seller (78 ratings); over $3,500", screenshot="",
         source=src(A_, "§3 rank 8") + "; parts.csv L1h", status="listed"),
    dict(id="L1i", group="used 400-500 W", representative=False,
         short_name="IPG YLR-400-WC with collimator, new (dealer stock)",
         maker="IPG Photonics", model="YLR-400-WC-Y14 + P30-001214", new_used="new (built 2021)", origin="not stated",
         power_W=400, wavelength_nm=1070, M2=1.1, M2_basis="IPG's YLR-SM series figure", core_um="", beam_mm=5.0,
         beam_basis="IPG collimator included (listing)", cooling="water", chiller_needed="yes",
         mains="200-240 V by the series", mains_V="200-240 (by the series)", mains_phase=1, mains_A=7.7,
         mains_A_basis="as L1h", input_W=1600, input_W_basis="as L1h", amps_120_key=None, cb154_circuit=V208,
         cb154_note="circuit A, plus circuit C for the chiller",
         listing_usd=20900.0, price_note="the dealer's page returned 404 on 2026-12-11: availability unclear",
         report_total_usd="", lead_text="not stated", lead_wd=None, returns="not read",
         ft1_change="none beyond a chiller", run="PR 375", rank="", score="", score_max="",
         risk="Not ranked: the page was gone when read; purchase order", screenshot="",
         source=src(A_, "§3 'not ranked'") + "; parts.csv L1i", status="listed"),
    dict(id="L1new", group="new IPG (reference)", representative=False,
         short_name="IPG YLR-500 single-mode, new (PR 266's BOM line)",
         maker="IPG Photonics", model="YLR-500-U3-SM-AC", new_used="new", origin="not stated",
         power_W=500, wavelength_nm=1070, M2=1.1, M2_basis="bom.csv spec: M2 <= 1.1", core_um="", beam_mm=5.0,
         beam_basis="assumed: an IPG collimator for 5 mm", cooling="air (the model's -AC)", chiller_needed="no",
         mains="not read here", mains_V="not read", mains_phase="", mains_A="", mains_A_basis="", input_W="",
         input_W_basis="", amps_120_key=None, cb154_circuit=V208, cb154_note="as PR 266's electrical design",
         listing_usd=23000.0, price_note="PR 266's bom.csv high end: a budgetary quote of 2026-11-18, rounded to $1k",
         report_total_usd="", lead_text="10-12 weeks after the order, 12-15 weeks with BYU's purchase order and freight",
         lead_wd=(60, 75), returns="new, with the maker's warranty (terms not read)",
         ft1_change="none (same family)", run="", rank="", score="", score_max="",
         risk="The slowest route: it alone puts first coupons in mid-April to mid-May 2027",
         screenshot="", source="desktop-lpbf/bom.csv: row L1; desktop-lpbf/robot-build/lead-times.md: Short answer; "
                               + src("execution-plan.md", "§4.3"), status="quoted"),
    # ---------------- the 200 W backup ----------------
    dict(id="L1b", group="200 W backup", representative=True, short_name="IPG YLR-200-SM-EOS, refurbished (Houston)",
         maker="IPG Photonics", model="YLR-200-SM-EOS",
         new_used="refurbished (the listing's condition field; parts.csv says seller refurbished)",
         origin="not recorded; ships from Houston TX", power_W=200, wavelength_nm=1070, M2=1.1,
         M2_basis="IPG's YLR-SM series figure", core_um="", beam_mm=5.0, beam_basis="affixed collimator, as L1",
         cooling="water (the listing's photos show water fittings under a WATER label; parts.csv: it needs the chiller, L10)",
         chiller_needed="yes",
         mains="230 V, 10 A on this unit's type plate (listing photos read 2026-12-10: parts.csv L1b, "
               "cad/vendor/laser-optics/FIDELITY.md); IPG's older YLR-SM sheet gives the model 110-230 V, 800 W typical",
         mains_V="230 (type plate); 110-230 for the model", mains_phase=1, mains_A=4.0,
         mains_A_basis="800 W at 208 V, pf 0.95",
         input_W=800, input_W_basis="IPG's older sheet (typical)", amps_120_key="L1b", cb154_circuit=V120,
         cb154_note="its type plate reads 230 V, so circuit A (208/240 V, two-pole) as L1, plus circuit C for its "
                    "chiller; a 120 V 20 A circuit of its own (7.0 A) only if IPG confirms this unit takes 110-120 V",
         listing_usd=2450.0, price_note="listed", report_total_usd="",
         lead_text="shipping within the US (3-8 working days, as L1)", lead_wd=(3, 8), returns="30-day returns",
         ft1_change="none (same series as L1); the hatch narrows to 0.08 mm: 77 % of the area rate",
         run="PR 376 (120 V run)", rank=2, score="", score_max="",
         risk="Its type plate reads 230 V: it runs on 120 V only if IPG confirms it; water-cooled, so it needs a chiller",
         screenshot="", source=src(C_, "§3 rank 2, §8") + "; " + src(A_, "§3 L1b") + "; parts.csv L1b",
         status="listed"),
    # ---------------- PRC-made (PR 374) ----------------
    dict(id="L1p1", group="PRC-made new", representative=True, short_name="Maxphotonics Elite MFSC 500, new",
         maker="Maxphotonics (Shenzhen)", model="Elite MFSC 500", new_used="new", origin="PRC",
         power_W=500, wavelength_nm=1080, M2=1.1, M2_basis="maker: M2 <= 1.1 at a 10 um core", core_um=10,
         beam_mm=5.0, beam_basis="assumed: a QBH collimator chosen for a 5 mm beam (f about 40-45 mm)",
         cooling="water", chiller_needed="yes", mains="single-phase 220 V, 1.5 kW (range not stated)",
         mains_V="220 (range not stated)", mains_phase=1, mains_A=7.0, mains_A_basis="about 7 A (PR 374)",
         input_W=1500, input_W_basis="maker", amps_120_key=None, cb154_circuit=V208,
         cb154_note="circuit A (confirm 208 V is inside its range), plus circuit C for the chiller",
         listing_usd="", price_note="by quote (not published)", report_total_usd="",
         lead_text="no maker publishes a lead time; US duty not checked", lead_wd=None,
         returns="2-year warranty; the maker has a US office",
         ft1_change="a QBH collimator; a coating check at 1080 nm; a new driver beside hw/ipg.py; a chiller",
         run="PR 374", rank=1, score=9, score_max=12,
         risk="No price or lead time until quoted (it ranks second overall only at $4,000 or less); new driver and "
              "collimator; import duty unknown",
         screenshot="sourcing/2026-12-11-prc/max-elite-500-specs.png", source=src(B_, "ranked table, rank 1") +
         "; parts.csv L1p1", status="listed"),
    dict(id="L1p2", group="PRC-made new", representative=True, short_name="BWT Ventus BFL-ACW500-1, new (air-cooled)",
         maker="BWT (Beijing)", model="Ventus BFL-ACW500-1", new_used="new", origin="PRC",
         power_W=500, wavelength_nm=1080, M2=None, M2_basis="not stated by the maker (14 um core)", core_um=14,
         beam_mm=5.0, beam_basis="assumed: a QBH collimator chosen for a 5 mm beam",
         cooling="air", chiller_needed="no", mains="220 +/- 20 V, 1.8 kW", mains_V="200-240", mains_phase=1,
         mains_A=8.7, mains_A_basis="about 8.7 A at 208 V (PR 374)", input_W=1800, input_W_basis="maker",
         amps_120_key=None, cb154_circuit=V208, cb154_note="circuit A; no chiller circuit",
         listing_usd="", price_note="by quote (not published)", report_total_usd="",
         lead_text="no maker publishes a lead time; US duty not checked", lead_wd=None, returns="not stated",
         ft1_change="a QBH collimator; a coating check at 1080 nm; a new driver (RS-232 and analog; 5 kHz modulation)",
         run="PR 374", rank=4, score=10, score_max=12,
         risk="M2 isn't stated, so the spot is unknown until the maker answers; no price or lead time; 5 kHz modulation",
         screenshot="sourcing/2026-12-11-prc/bwt-ventus-bfl-acw500-1.png", source=src(B_, "ranked table, rank 4") +
         "; parts.csv L1p2", status="listed"),
    dict(id="L1p8", group="PRC-made new", representative=False, short_name="Raycus RFL-C500AM, new",
         maker="Raycus (Wuhan)", model="RFL-C500AM", new_used="new", origin="PRC",
         power_W=500, wavelength_nm=1080, M2=1.1,
         M2_basis="M2 < 1.1; core 14 um per a German distributor's sheet, 25 um per a PRC reseller", core_um="14 or 25",
         beam_mm=5.0, beam_basis="assumed: a QBH collimator chosen for a 5 mm beam", cooling="water",
         chiller_needed="yes", mains="230 V +/- 10 %, so 208 V is at the bottom edge", mains_V="207-253",
         mains_phase=1, mains_A="", mains_A_basis="not stated", input_W="", input_W_basis="", amps_120_key=None,
         cb154_circuit=V208, cb154_note="circuit A at 240 V rather than 208 V, plus circuit C for the chiller",
         listing_usd="", price_note="by quote (a distributor in Germany)", report_total_usd="",
         lead_text="no maker publishes a lead time", lead_wd=None, returns="not stated",
         ft1_change="a QBH collimator; coating check; a new driver (Ethernet, RS-232, analog; 20 kHz); a chiller",
         run="PR 374", rank=2, score=8, score_max=12,
         risk="Two sources give different cores; 208 V is at the edge of its range; no price", screenshot=
         "sourcing/2026-12-11-prc/raycus-rfl-c500am-datasheet.png", source=src(B_, "ranked table, rank 2") +
         "; parts.csv L1p8", status="listed"),
    dict(id="L1p7", group="PRC-made new", representative=False, short_name="Huaray YFCW500, new",
         maker="Wuhan Huaray Precision Laser", model="YFCW500", new_used="new", origin="PRC",
         power_W=500, wavelength_nm=1080, M2=1.1, M2_basis="maker: M2 < 1.1 at a 14 um core", core_um=14,
         beam_mm=5.0, beam_basis="assumed: a collimator chosen for a 5 mm beam (connector not stated)",
         cooling="water", chiller_needed="yes", mains="not stated", mains_V="not stated", mains_phase="",
         mains_A="", mains_A_basis="", input_W="", input_W_basis="", amps_120_key=None, cb154_circuit=V208,
         cb154_note="assumed 220 V class: circuit A, plus circuit C (to confirm)",
         listing_usd="", price_note="by quote", report_total_usd="", lead_text="no maker publishes a lead time",
         lead_wd=None, returns="not stated",
         ft1_change="a collimator; coating check; a new driver; a chiller", run="PR 374", rank=3, score=8,
         score_max=12, risk="Mains and connector not stated; no price", screenshot="",
         source=src(B_, "ranked table, rank 3") + "; parts.csv L1p7", status="listed"),
    dict(id="L1p3", group="PRC-made (used)", representative=False, short_name="Raycus RFL-C500, used (broker listing)",
         maker="Raycus (Wuhan)", model="RFL-C500/B/15/W", new_used="used (2018)", origin="PRC; unit in Pittsburgh PA",
         power_W=500, wavelength_nm=1080, M2=1.3, M2_basis="resellers give the model M2 < 1.3 (25 um core)",
         core_um=25, beam_mm=5.0, beam_basis="assumed: a QBH collimator chosen for a 5 mm beam", cooling="water",
         chiller_needed="yes", mains="220-240 V listed; ask about 208 V", mains_V="220-240", mains_phase=1,
         mains_A="", mains_A_basis="not stated", input_W="", input_W_basis="", amps_120_key=None, cb154_circuit=V208,
         cb154_note="circuit A at 240 V, plus circuit C", listing_usd=5000.0, price_note="asking",
         report_total_usd=7000, lead_text="not stated; freight within the US", lead_wd=(3, 8), returns="no warranty",
         ft1_change="a QBH collimator; coating check; a new driver; a chiller; a 91 um spot",
         run="PR 374", rank=5, score=6, score_max=14, risk="M2 1.3 (a wider spot); no warranty; over $3,500",
         screenshot="sourcing/2026-12-11-prc/laserresale-7529-raycus-rfl-c500.png",
         source=src(B_, "ranked table, rank 5") + "; parts.csv L1p3", status="listed"),
    dict(id="L1p4", group="PRC-made new", representative=False, short_name="GW Laser YLLS-500-F, new (air-cooled)",
         maker="GW Laser (Shanghai)", model="YLLS-500-F", new_used="new", origin="PRC",
         power_W=500, wavelength_nm=1080, M2=1.3, M2_basis="maker: M2 <= 1.3 at a 20 um core", core_um=20,
         beam_mm=5.0, beam_basis="assumed: a QBH collimator chosen for a 5 mm beam", cooling="air",
         chiller_needed="no", mains="AC 220 V, 50/60 Hz (range not stated)", mains_V="220 (range not stated)",
         mains_phase=1, mains_A="", mains_A_basis="not stated", input_W="", input_W_basis="", amps_120_key=None,
         cb154_circuit=V208, cb154_note="circuit A (confirm 208 V); no chiller circuit",
         listing_usd="", price_note="by quote", report_total_usd="", lead_text="no maker publishes a lead time",
         lead_wd=None, returns="not stated", ft1_change="a QBH collimator; coating check; a new driver; a 91 um spot",
         run="PR 374", rank=6, score=9, score_max=12, risk="M2 1.3; no price", screenshot="",
         source=src(B_, "ranked table, rank 6") + "; parts.csv L1p4", status="listed"),
    dict(id="L1p5", group="PRC-made new", representative=False, short_name="GW Laser YLLS-500-W, new",
         maker="GW Laser (Shanghai)", model="YLLS-500-W", new_used="new", origin="PRC",
         power_W=500, wavelength_nm=1080, M2=1.4, M2_basis="maker: M2 <= 1.4 at a 14 um core", core_um=14,
         beam_mm=5.0, beam_basis="assumed: a QBH collimator chosen for a 5 mm beam", cooling="water",
         chiller_needed="yes", mains="220 VAC, 50 Hz (60 Hz not stated), under 1.4 kW", mains_V="220",
         mains_phase=1, mains_A="", mains_A_basis="not stated", input_W=1400, input_W_basis="maker (maximum)",
         amps_120_key=None, cb154_circuit=V208, cb154_note="circuit A (confirm 60 Hz and 208 V), plus circuit C",
         listing_usd="", price_note="by quote", report_total_usd="", lead_text="no maker publishes a lead time",
         lead_wd=None, returns="not stated", ft1_change="a QBH collimator; coating check; a new driver; a chiller; "
                                                        "a 98 um spot",
         run="PR 374", rank=7, score=8, score_max=12, risk="M2 1.4; 60 Hz not stated; no price", screenshot="",
         source=src(B_, "ranked table, rank 7") + "; parts.csv L1p5", status="listed"),
    dict(id="L1p6", group="PRC-made new", representative=False, short_name="JPT YDFLC-500-L2-W, new (marketplace)",
         maker="JPT (Shenzhen)", model="YDFLC-500-L2-W", new_used="new", origin="PRC",
         power_W=500, wavelength_nm=1080, M2=None, M2_basis="none stated by the maker", core_um="", beam_mm=5.0,
         beam_basis="assumed: a QBH collimator chosen for a 5 mm beam", cooling="water", chiller_needed="yes",
         mains="not stated", mains_V="not stated", mains_phase="", mains_A="", mains_A_basis="", input_W="",
         input_W_basis="", amps_120_key=None, cb154_circuit=V208, cb154_note="assumed 220 V class (to confirm)",
         listing_usd=3300.0, listing_high_usd=4850.0, price_note="a marketplace price range; freight and duty not included",
         report_total_usd=6850, lead_text="'Delivery by Mar 12' on the marketplace page", lead_wd=None,
         returns="terms not read", ft1_change="a QBH collimator; coating check; a new driver; a chiller",
         run="PR 374", rank=8, score=6, score_max=14, risk="No M2 stated; delivery in March; duty unknown",
         screenshot="", source=src(B_, "ranked table, rank 8") + "; parts.csv L1p6", status="listed"),
    # ---------------- 120 V (PR 376) ----------------
    dict(id="L1v1", group="120 V", representative=True, short_name="IPG YLR-300-AC, new",
         maker="IPG Photonics", model="YLR-300-AC", new_used="new", origin="US maker",
         power_W=300, wavelength_nm=1070, M2=1.1, M2_basis="IPG: M2 < 1.1", core_um="", beam_mm=5.0,
         beam_basis="5 mm affixed collimator", cooling="air", chiller_needed="no",
         mains="100-240 V single-phase, 1,000 W input", mains_V="100-240", mains_phase=1, mains_A=5.1,
         mains_A_basis="1,000 W at 208 V, pf 0.95", input_W=1000, input_W_basis="GoPhotonics; IPG sheet",
         amps_120_key="L1v1", cb154_circuit=V120,
         cb154_note="a 120 V 20 A circuit of its own (NEMA 5-20): an existing receptacle only if Facilities frees "
                    "one (1PA-12 if the MX120 isn't coming), else a new single-pole circuit; no chiller circuit",
         listing_usd="", price_note="by quote (not published)", report_total_usd="",
         lead_text="by quote; probably 10-12 weeks, as IPG's other quote", lead_wd=(50, 60),
         returns="new, the maker's warranty (terms not read)",
         ft1_change="none: the same 5 mm collimator and interface family; the process is unchanged (255 W set)",
         run="PR 376 (120 V run)", rank=1, score="", score_max="",
         risk="Price unknown and probably 10-12 weeks: it trades the electrical work for the laser's lead time",
         screenshot="sourcing/img/2026-12-11-120v/ipg-ylr-ds-2026-supply.png",
         source=src(C_, "§3 rank 1, §8") + "; parts.csv L1v1", status="listed"),
    dict(id="L1v2", group="120 V", representative=True, short_name="IPG YLR-300-AC, used (from abroad)",
         maker="IPG Photonics", model="YLR-300-AC", new_used="used (as-is, power-on tested only)",
         origin="not stated; probably ships from abroad", power_W=300, wavelength_nm=1070, M2=1.1,
         M2_basis="IPG: M2 < 1.1", core_um="", beam_mm=5.0, beam_basis="5 mm affixed collimator, if it is there",
         cooling="air", chiller_needed="no", mains="100-240 V single-phase, 1,000 W input", mains_V="100-240",
         mains_phase=1, mains_A=5.1, mains_A_basis="1,000 W at 208 V, pf 0.95", input_W=1000,
         input_W_basis="as L1v1", amps_120_key="L1v2", cb154_circuit=V120, cb154_note="as L1v1",
         listing_usd=2999.90, price_note="plus $1,265.80 shipping; the listing itself wasn't opened",
         report_total_usd="", lead_text="not stated; international shipping", lead_wd=None,
         returns="as-is, no technical support", ft1_change="none if the collimator is there",
         run="PR 376 (120 V run)", rank=3, score="", score_max="",
         risk="As-is from abroad with no returns; over $3,500 with shipping; listing not opened",
         screenshot="", source=src(C_, "§3 rank 3") + "; parts.csv L1v2", status="listed"),
    dict(id="L1v4", group="120 V", representative=False, short_name="SPI redPOWER QUBE AC 300, new",
         maker="SPI Lasers UK (TRUMPF group)", model="redPOWER QUBE AC 300 W (TruFiber 300 P compact)",
         new_used="new", origin="UK maker", power_W=300, wavelength_nm=1080, M2=1.1,
         M2_basis="maker: M2 1.1 +/- 0.1 with the 20 um fiber", core_um=20, beam_mm=5.0,
         beam_basis="assumed: a collimator chosen for a 5 mm beam", cooling="air", chiller_needed="no",
         mains="100-240 V, 5-12 A", mains_V="100-240", mains_phase=1, mains_A=5.8,
         mains_A_basis="12 A at 100 V scaled to 208 V", input_W=1200, input_W_basis="12 A x 100 V",
         amps_120_key="L1v4", cb154_circuit=V120, cb154_note="as L1v1",
         listing_usd="", price_note="by quote", report_total_usd="", lead_text="by quote", lead_wd=None,
         returns="new, the maker's warranty (terms not read)",
         ft1_change="a collimator for a 5 mm beam; a coating check at 1080 nm; an SPI backend for ftctl",
         run="PR 376 (120 V run)", rank=4, score="", score_max="", risk="Price and lead time unknown; new backend",
         screenshot="sourcing/img/2026-12-11-120v/spi-redpower-qube-ac-supply.png",
         source=src(C_, "§3 rank 4") + "; parts.csv L1v4", status="listed"),
    dict(id="L1v6", group="120 V", representative=False, short_name="IPG YLM-400-AC module + 48 V supply",
         maker="IPG Photonics", model="YLM-400-AC (or YLM-300-AC) + a 48 V supply (L1v10)", new_used="new",
         origin="US maker (a 2012 OEM series; may be discontinued)", power_W=400, wavelength_nm=1070, M2=1.05,
         M2_basis="IPG: M2 < 1.05, BPP 0.37", core_um="", beam_mm=5.0,
         beam_basis="assumed: the fiber end isn't stated", cooling="air", chiller_needed="no",
         mains="48 V DC, 1,200 W (900 W for the 300 W module), from a 48 V supply on 120 V", mains_V="48 V DC",
         mains_phase=1, mains_A=6.6, mains_A_basis="1,200 W / 0.92 at 208 V, pf 0.95", input_W=1304,
         input_W_basis="1,200 W DC / 0.92", amps_120_key="L1v6-400", cb154_circuit=V120, cb154_note="as L1v1",
         listing_usd="", price_note="by quote; may be discontinued", report_total_usd="", lead_text="by quote",
         lead_wd=None, returns="not read",
         ft1_change="a 48 V supply to fit; the fiber end and a collimator to settle; Ethernet, RS-232 or analog control",
         run="PR 376 (120 V run)", rank=5, score="", score_max="",
         risk="The only 400 W found that runs on 120 V, but IPG may no longer sell it",
         screenshot="sourcing/img/2026-12-11-120v/ipg-ylm-sm-2012-48vdc.png",
         source=src(C_, "§3 rank 5") + "; parts.csv L1v6, L1v10", status="listed"),
    dict(id="L1v3", group="120 V", representative=False, short_name="IPG YLR-200-AC, used",
         maker="IPG Photonics", model="YLR-200-AC-Y11", new_used="used", origin="not stated",
         power_W=200, wavelength_nm=1070, M2=1.1, M2_basis="IPG's YLR-SM series figure", core_um="", beam_mm=5.0,
         beam_basis="assumed as L1b", cooling="air", chiller_needed="no", mains="100-240 V, 700 W (GoPhotonics)",
         mains_V="100-240", mains_phase=1, mains_A=3.5, mains_A_basis="700 W at 208 V, pf 0.95", input_W=700,
         input_W_basis="GoPhotonics", amps_120_key="L1v3", cb154_circuit=V120, cb154_note="as L1v1",
         listing_usd=2499.99, listing_high_usd=5999.0,
         price_note="two search results, $2,499.99 and $5,999.00; the listing wasn't opened", report_total_usd="",
         lead_text="not stated", lead_wd=None, returns="not read",
         ft1_change="as L1b, air-cooled; 77 % of the area rate", run="PR 376 (120 V run)", rank=6, score="",
         score_max="", risk="Unverified search-result prices", screenshot="",
         source=src(C_, "§3 rank 6") + "; parts.csv L1v3", status="listed"),
    dict(id="L1v8", group="120 V", representative=False, short_name="JPT CW-300 single-mode + 48 V supply",
         maker="JPT (Shenzhen)", model="CW-300W single-mode (CW-SM-K series)", new_used="new", origin="PRC",
         power_W=300, wavelength_nm=1080, M2=1.2, M2_basis="BPP <= 0.4 at a 14 um core (M2 about 1.2)", core_um=14,
         beam_mm=5.0, beam_basis="assumed: a collimator chosen for a 5 mm beam", cooling="air", chiller_needed="no",
         mains="48 V DC, 1,200 W max, from a 48 V supply on 120 V", mains_V="48 V DC", mains_phase=1, mains_A=6.6,
         mains_A_basis="1,200 W / 0.92 at 208 V, pf 0.95", input_W=1304, input_W_basis="1,200 W DC / 0.92",
         amps_120_key="L1v8-300", cb154_circuit=V120, cb154_note="as L1v1",
         listing_usd="", price_note="not found", report_total_usd="", lead_text="not found", lead_wd=None,
         returns="not read", ft1_change="a collimator; a coating check; a new backend (20 kHz modulation)",
         run="PR 376 (120 V run)", rank=7, score="", score_max="", risk="No price; new backend; import",
         screenshot="", source=src(C_, "§3 rank 7") + "; parts.csv L1v8", status="listed"),
    dict(id="L1v9", group="120 V", representative=False, short_name="Raycus RFL-C330-LM, new old stock",
         maker="Raycus (Wuhan)", model="RFL-C330-LM", new_used="new old stock (2021, sealed)",
         origin="PRC (label); unit in eastern Massachusetts", power_W=350, wavelength_nm=1080, M2=None,
         M2_basis="single- or multimode not stated", core_um="", beam_mm=5.0,
         beam_basis="assumed: a collimator chosen for a 5 mm beam", cooling="water", chiller_needed="yes",
         mains="48 V DC, 30 A max, from a 48 V supply on 120 V", mains_V="48 V DC", mains_phase=1, mains_A=7.9,
         mains_A_basis="1,440 W / 0.92 at 208 V, pf 0.95", input_W=1565, input_W_basis="48 V x 30 A / 0.92",
         amps_120_key="L1v9", cb154_circuit=V120, cb154_note="as L1v1, plus circuit C for the chiller",
         listing_usd=3100.0, price_note="15 available", report_total_usd="", lead_text="not stated",
         lead_wd=(3, 8), returns="only 'Manual' and 'Demonstratable' are ticked",
         ft1_change="a collimator; a coating check; a new backend; a chiller; a 48 V supply",
         run="PR 376 (120 V run)", rank=8, score="", score_max="",
         risk="Beam quality not stated; water-cooled; new backend",
         screenshot="sourcing/img/2026-12-11-120v/laserresale-7955-raycus-rfl-c330-48vdc.png",
         source=src(C_, "§3 rank 8") + "; parts.csv L1v9", status="listed"),
    dict(id="L1v5", group="120 V", representative=False, short_name="SPI redPOWER QUBE AC 500, new",
         maker="SPI Lasers UK (TRUMPF group)", model="redPOWER QUBE AC 500 W (TruFiber 500 P compact)",
         new_used="new", origin="UK maker", power_W=500, wavelength_nm=1080, M2=1.1,
         M2_basis="as the 300 W model (to confirm)", core_um=20, beam_mm=5.0,
         beam_basis="assumed: a collimator chosen for a 5 mm beam", cooling="air", chiller_needed="no",
         mains="100-240 V, 8-20 A", mains_V="100-240", mains_phase=1, mains_A=9.6,
         mains_A_basis="20 A at 100 V scaled to 208 V", input_W=2000, input_W_basis="20 A x 100 V",
         amps_120_key="L1v5", cb154_circuit=V120,
         cb154_note="a NEW 120 V 30 A circuit (NEMA 5-30): about as much work as the two-pole 208 V circuit",
         listing_usd="", price_note="by quote", report_total_usd="", lead_text="by quote", lead_wd=None,
         returns="new, the maker's warranty (terms not read)",
         ft1_change="a collimator; a coating check at 1080 nm; an SPI backend",
         run="PR 376 (120 V run)", rank=9, score="", score_max="",
         risk="Needs a 30 A circuit, so 120 V saves little; price unknown", screenshot="",
         source=src(C_, "§3 rank 9, §4") + "; parts.csv L1v5", status="listed"),
    dict(id="L1v8-500", group="120 V", representative=False, short_name="JPT CW-500 single-mode + 48 V supply",
         maker="JPT (Shenzhen)", model="CW-500W single-mode", new_used="new", origin="PRC",
         power_W=500, wavelength_nm=1080, M2=None, M2_basis="not recorded for the 500 W model", core_um="",
         beam_mm=5.0, beam_basis="assumed: a collimator chosen for a 5 mm beam", cooling="air", chiller_needed="no",
         mains="48 V DC, 2,000 W max, from a 48 V supply on 120 V", mains_V="48 V DC", mains_phase=1,
         mains_A=11.0, mains_A_basis="2,000 W / 0.92 at 208 V, pf 0.95", input_W=2174,
         input_W_basis="2,000 W DC / 0.92", amps_120_key="L1v8-500", cb154_circuit=V120,
         cb154_note="a NEW 120 V 30 A circuit (NEMA 5-30)", listing_usd="", price_note="not found",
         report_total_usd="", lead_text="not found", lead_wd=None, returns="not read",
         ft1_change="as L1v8", run="PR 376 (120 V run)", rank=10, score="", score_max="",
         risk="Needs a 30 A circuit; no price", screenshot="", source=src(C_, "§3 rank 10, §4") + "; parts.csv L1v8",
         status="listed"),
    dict(id="MX120", group="120 V", representative=False,
         short_name="The Mastrex MX120's laser, as found (reference, not for sale alone)",
         maker="said to be IPG ('IPG lasers' in the catalog); the model isn't public", model="not public",
         new_used="inside a new machine", origin="the machine line is made in the PRC (a trade-press correction)",
         power_W=300, wavelength_nm="", M2=None, M2_basis="not published; the catalog gives a 35-60 um beam",
         core_um="", beam_mm="", beam_basis="the catalog's 35-60 um beam at its own optics, not FT-1's lens",
         cooling="not published", chiller_needed="not published",
         mains="the whole machine: 120 V; the maker asks for a 35 A dedicated circuit", mains_V="120",
         mains_phase=1, mains_A="", mains_A_basis="", input_W="", input_W_basis="", amps_120_key=None,
         cb154_circuit="existing 120 V outlet",
         cb154_note="CB 154's planned printer circuit 1PA-12 is a NEMA 5-20, which can't supply 35 A; no 35 A "
                    "receptacle exists, so 35 A would be hardwired",
         listing_usd=49000.0, price_note="the whole MX120 machine (MX100 $39,000; MX150 with 500 W, 208-480 V, $89,000)",
         report_total_usd="", lead_text="not read", lead_wd=None, returns="not read",
         ft1_change="not a part FT-1 can buy; it shows that 300 W on 120 V is a commercial choice",
         run="PR 376 (120 V run)", rank="", score="", score_max="",
         risk="Only the maker can name the laser's model, cooling and label", screenshot="",
         source=src(C_, "§2 The Mastrex MX120's laser") + "; " + src("day0/cb154-facility.md", "1PA-12"),
         status="listed"),
]
# the chiller allowance the sourcing report adds to a water-cooled unit (A §3: "$1,500 chiller", from a used
# ThermoFlex 1400 at $1,596 + $495 freight) and its freight allowance ("$500 LTL freight")
CHILLER_ALLOW_USD = 1500.0
CB154 = dict(
    planned_120V="1PA-12 (NEMA 5-20), planned for the lab's Mastrex MX120 printer",
    other_120V="1PA-14, -10, -16, -4, -18 (NEMA 5-20): particle sizer, tensile tester, glovebox, explosion-proof "
               "vacuum, dehumidifier",
    two_pole="1PA-3,5 (a two-pole circuit for the atomizer's heat exchanger) may be unused; no 208/240 V circuit is "
             "planned for a laser",
    source=src("day0/cb154-facility.md", "circuits table and the three options"))

# ---- H4. Made-parts routes: the totals only quotes/README.md gives (Summary tables), read 2026-12-11
QUOTES_MD = dict(
    scs_flat_ft1=1290.31,        # SendCutSend, FT-1's flat layers, 41 of 42 at their quantities
    scs_flat_t3=182.90,          # SendCutSend, the T3 bed's flat layers, 11 of 13
    osh_std_3=54.00,             # OSH Cut Standard, MK-16-2, MK-29d and MK-30-2 (SendCutSend won't cut them)
    jlc_economic_15=607.0,       # JLCCNC Economic build, 15 machined 6061 pieces ("about $607")
    jlc_ups=95.0,                # JLCCNC shipping, UPS Express Saver, duties paid ("about $95")
    cheapest_total=2230.0,       # "Cheapest complete set: about $2,230 before tax"
    scs_small=50.19,             # SendCutSend, the 0.030 in. hopper walls and M2 clamp plates (10 layers)
    scs_cnc_9=3111.10,           # SendCutSend CNC, the 9 machined 6061 pieces to first coupons, shapes without fits
    scs_cnc_t3_6=2028.75,        # SendCutSend CNC, the T3 bed's 6 machined 6061 pieces
    fastest_total=7990.0,        # "Fastest complete set: about $7,990, or $2,846 plus shop time"
    source=src("quotes/README.md", "Summary: 'Cheapest complete set' and 'Fastest complete set' tables"))
NOT_QUOTED = "the Macor standoffs (MK-03s, MK-24s), the 304 tube pieces (MK-06a/c/d, MK-10a) and the PEEK pieces (MK-27b/d)"

# ---- H5. 316L in the process table. process/meltpool.py has no 316L entry and no 316L tracks were fitted, so these
#      inputs are NOT the repo's calibrated model: they are handbook values put through the same functions, and every
#      316L row is an estimate. (King's keyhole threshold, 30 +/- 4, was itself measured on 316L: process/README.md.)
SS316L = dict(name="316L", rho=7950.0, cp=600.0, k=25.0, T_sol=1400.0, T_liq=1450.0, T_boil=2860.0, Lf=2.7e5,
              A=0.35, T0=25.0,
              note="handbook-class effective values (density 7950 kg/m3, c 600 J/kg K, k 25 W/m K, liquidus 1450 C) "
                   "and an absorptivity of 0.35; unheated plate")
A_ALSI10MG, T0_ALSI10MG = 0.20, 200.0   # process/meltpool.py's fit and sourcing/power_120v_check.py's constants
LIT_316L = ("Kamath et al. 2014 (OSTI 1116929): near-full density in 316L 'has been limited to laser powers <225 W', "
            "extended there to 400 W (quoted in sourcing/2026-12-11-120v-lasers.md §5.1)")

# ---- H6. Risks that change the decision
RISKS = [
    dict(id="R1", risk="The used laser isn't there, or fails its test",
         affects="first light and every later milestone; cost if a second unit is bought",
         configurations="every machine with a used laser (L1, L1b, L1c-L1h)",
         how_likely="L1's eBay listing ended Dec 6 while the dealer's store still shows 1 in stock: 'a person has to "
                    "phone the seller'; no other returnable 300-500 W single-mode unit is listed in the US with stock shown",
         how_bad="'The laser is the part that can sink 3-6 weeks': +1 week with the backup already bought, +2-3 weeks "
                 "without it, about 3-4 months if no used laser works (a new IPG is 12-15 weeks)",
         mitigation="Phone on day 0; buy the 200 W backup (L1b, $2,450) at the same time; test inside the 30-day guarantee",
         source=src("execution-plan.md", "The short version 1, 5; §4.3; §4.6 item 1") + "; " + src("README.md", "§5 row 1"),
         status="listed"),
    dict(id="R2", risk="The laser's return window closes before it may be fired",
         affects="the 30-day guarantee on L1 (14 days on L1d; none on most others)",
         configurations="every used laser",
         how_likely="the test needs the LSO's approval, the 208/240 V circuit and (if water-cooled) a chiller first",
         how_bad="a laser delivered in week 2 has to be fired by about week 6",
         mitigation="Send the LSO and circuit requests on day 0",
         source=src("execution-plan.md", "§1.2 L1; §4.6 item 2"), status="estimate"),
    dict(id="R3", risk="LSO registration, EHS review and the fire-code steps have no published timeline",
         affects="first light (LSO), first powder (EHS, the AM permit, a UL 2011 listing or a field evaluation)",
         configurations="all",
         how_likely="'none of them publishes a timeline'; the schedules assume 5-15 working days for the LSO and EHS",
         how_bad="'The field evaluation is the largest unknown in the plan'; holiday closures can slip approval-gated "
                 "steps by up to 2 weeks; README: FT-0's bench work waits, mechanics go on",
         mitigation="Ask on day 0 with the Class 1 layout; ask the fire code official which route applies; run "
                    "bare-plate tracks meanwhile",
         source=src("execution-plan.md", "The short version 6; §4.3; §5.3") + "; " + src("README.md", "§5 row 6"),
         status="estimate"),
    dict(id="R4", risk="No 208/240 V circuit where the machine goes",
         affects="first light with any 200-240 V laser (L1 and every 400-500 W unit)",
         configurations="every 200-240 V laser; not the 120 V lasers",
         how_likely="CB 154's drawings plan no 208/240 V circuit for a laser; a two-pole circuit (1PA-3,5) may be unused",
         how_bad="3-15 working days in the schedules (estimate: a Physical Facilities work order, no public timeline)",
         mitigation="Ask Facilities about 1PA-3,5 on day 0; or plan FT-1 on 120 V with a 300 W laser",
         source=src("day0/cb154-facility.md") + "; " + src("fast_track.py", "COMMON '208/240 V circuit for the laser'") +
         "; " + src(C_, "§8"), status="estimate"),
    dict(id="R5", risk="A 120 V laser trades the electrical work for the laser's own lead time",
         affects="first light", configurations="the 120 V lasers (L1v1 and the rest)",
         how_likely="the new YLR-300-AC is by quote and 'probably 10-12 weeks'; the one used unit found is as-is from abroad",
         how_bad="10-12 weeks if bought new; the 200 W backup (L1b) is no 120 V path unless IPG confirms it: its type "
                 "plate reads 230 V (listing photos; parts.csv L1b)",
         mitigation="Ask IPG for a quote, and whether L1b's 230 V unit takes 110-120 V, both on day 0",
         source=src(C_, "§8 Recommendation"), status="listed"),
    dict(id="R6", risk="PRC-made lasers: no price, duty or lead time until quoted",
         affects="cost and first light; also a new driver, a QBH collimator and a coating check at 1080 nm",
         configurations="the PRC-made lasers (L1p1-L1p8)",
         how_likely="'no PRC laser passes every gate today': the single-mode ones are sold by quote only",
         how_bad="no maker publishes a lead time; US duty not checked; the one marketplace listing says 'Delivery by Mar 12'",
         mitigation="Request quotes with lead time and warranty; keep the used IPG as the plan",
         source=src(B_, "Short answer and ranked tables"), status="listed"),
    dict(id="R7", risk="Card limits and purchase orders",
         affects="when the stages, the cube and any laser over $3,500 can be ordered",
         configurations="FT-1 (two Zaber stages on one order), FT-1V (the cube), any laser at $3,500 or more",
         how_likely="BYU's cards: at most $3,500 a purchase, no split purchases, $10,000 a month a card",
         how_bad="a purchase order waits 10-14 working days before it goes out; whether eBay can go on a BYU card is open",
         mitigation="Request the POs on day 0; buy the piston stage from Thorlabs to keep the stage orders on cards; "
                    "spread card orders over several cards",
         source=src("README.md", "§3.8 Purchase orders, BYU's purchasing-card rules") + "; " +
         src("orders/out/schedule.md", "Assumptions: Channels"), status="listed"),
    dict(id="R8", risk="The three-bar bed's gas sheet is marginal over the far blank",
         affects="fume removal over the third bar; whether three bars a build are equal",
         configurations="FT-1T3",
         how_likely="the far blank's mean is 2.51-2.61 m/s on three meshes, 'right at the 2.5 m/s mark'; the share "
                    "over 2.5 m/s swings from 46 % to 74 %",
         how_bad="not quantified; about 102 L/min or a fourth or fifth screen would lift it (neither was run)",
         mitigation="Check the sheet with an anemometer at 86 L/min before the first T3 build; seat the screen pack fully",
         source=src("README.md", "§FT-1T3 checks: Gas") + "; " + src("analysis/out/cfd/ft1t3.md"), status="simulated"),
    dict(id="R9", risk="The scan-head gantry clears its 60 Hz minimum by 1.6 Hz",
         affects="scan accuracy (frame ringing)", configurations="all (the same gantry)",
         how_likely="61.6 Hz against 60 Hz with real bolted joints and the braces on thick foot plates; 44-54 Hz "
                    "without the braces",
         how_bad="not quantified; the flat redesign keeps metal where joint stiffness sets the mode",
         mitigation="Build the braced frame; tap-test it before first light; a stiffer frame is the fallback",
         source=src("analysis/out/fea/struct.md", "4c addendum (line 288: 'by 1.6 Hz')") + "; " +
         src("README.md", "§5 row 5; Short answer"), status="simulated"),
    dict(id="R10", risk="Holiday closures",
         affects="orders, the shop and approvals in weeks 1 and 2 of a Dec 14 start",
         configurations="all",
         how_likely="BYU holidays assumed Dec 24-25, Dec 31, Jan 1 and Jan 18 (third-party calendar, not confirmed); "
                    "Zaber closed Dec 25, Dec 28, Jan 1 with longer lead times until Jan 4",
         how_bad="three calendar weeks from Dec 14 hold 11 BYU working days; first coupons need 14 at the early end",
         mitigation="Order the used parts and the stages before Dec 18; book the shop on day 0",
         source=src("flat/README.md", "Schedule") + "; " + src("execution-plan.md", "The short version 7; §4.6 item 4"),
         status="estimate"),
    dict(id="R11", risk="The shop can't give the hours",
         affects="FT-0's first tracks and FT-1's first coupons when the parts are machined in house",
         configurations="made-parts route a (and b with one person)",
         how_likely="the schedules need two people full time for about the first 11 working days",
         how_bad="one person instead of two moves first coupons from Jan 12 to Jan 27 (machined, expected hours)",
         mitigation="The flat redesign or outsourcing; book the shop on day 0",
         source=src("flat/out/schedule_flat.json", "first_coupons_dates_by_run") + "; " + src("README.md", "§5 row 4"),
         status="computed"),
    dict(id="R12", risk="The flow purge stalls above about 500 ppm O2",
         affects="whether FT-1's purge-only atmosphere is good enough for aluminum",
         configurations="FT-0, FT-1, FT-1T3",
         how_likely="expected 100-1000 ppm by flow purge; FT-0's O2 log is what answers it",
         how_bad="the fallback is FT-1V's vacuum cube: a purchase order and about a week more to first coupons",
         mitigation="Log O2 on the first purge; a better gasket; FT-1V", source=src("README.md", "§5 row 7; Short answer"),
         status="estimate"),
]
# ---- H7. BYU purchasing-card rules (README.md §3.8, read from BYU's public page in round 3; fast_track.py holds the
#      same limits as PO_LIMIT and CARD_MONTH)
CARD_RULES_SOURCE = src("README.md", "§3.8 'BYU's purchasing-card rules'") + "; " + src("fast_track.py", "PO_LIMIT, CARD_MONTH")
PO_WAIT_WD = (10, 14)        # orders/mock_orders.py PO_DAYS: capstone.byu.edu's "ten days to two weeks"
# ======================================================================================================================
# end of HAND-ENTERED
# ======================================================================================================================


# ======================================================================================================================
# loaders
# ======================================================================================================================
def load_parts():
    return list(csv.DictReader(open(FT / "parts.csv")))


def is_labor(r):
    return r["part_number"] in ("(labour)", "(labor)")


def category(r):
    if is_labor(r):
        return "shop"
    if r["group"] == "Monitoring":
        return "monitoring"
    if r["group"] == "Stock and fabrication":
        return "stock"
    return "bought"


def split_option(rows, opt):
    """low/high by category for one fast_track option, the same arithmetic as fast_track.costs()"""
    out = {k: [0.0, 0.0] for k in ("bought", "stock", "shop", "monitoring")}
    for r in rows:
        q = float(r[opt] or 0)
        if not q:
            continue
        c = category(r)
        out[c][0] += q * float(r["unit_low"])
        out[c][1] += q * float(r["unit_high"])
    return out


def fast_track_module():
    import fast_track as F          # importing is safe: only main() writes files
    return F


def summary_md_totals():
    """the totals and milestones the committed out/summary.md prints (it may be older than parts.csv)"""
    out, txt = {}, (FT / "out" / "summary.md").read_text()
    for m in re.finditer(r"\*\*(FT0|FT1|FT1V)\*\*: \$([\d,]+)-([\d,]+) \(without the monitoring group: \$([\d,]+)-([\d,]+)\)", txt):
        out[m.group(1)] = tuple(float(x.replace(",", "")) for x in m.groups()[1:])
    ms = {}
    for m in re.finditer(r"- (FT-\S+ [^:]+): (FIRST [A-Z]+) at ([\d.]+)-([\d.]+) working days = ([\d.]+)-([\d.]+) weeks", txt):
        ms[(m.group(1), m.group(2))] = (float(m.group(5)), float(m.group(6)))
    return out, ms


def stages_csv():
    return {r["stage"]: r for r in csv.DictReader(open(FT / "orders" / "out" / "stages.csv"))}


def money_range(s):
    """'$32,500-46,500' -> (32500.0, 46500.0); '$6,000' -> (6000.0, 6000.0); other text -> None"""
    m = re.fullmatch(r"\$?([\d,]+)(?:-\$?([\d,]+))?", (s or "").strip())
    if not m:
        return None
    a = float(m.group(1).replace(",", ""))
    return a, float(m.group(2).replace(",", "")) if m.group(2) else a


# ======================================================================================================================
# 1. machines.csv and machine_totals_by_source.csv
# ======================================================================================================================
def build_machines():
    F = fast_track_module()
    rows = load_parts()
    by_id = {r["id"]: r for r in rows}
    _, res = F.costs()
    sched = F.schedule()
    H = jload("fab/out/hours.json")
    HF = jload("flat/out/hours_flat.json")
    ST = stages_csv()
    sm_tot, sm_ms = summary_md_totals()

    def alt(prefix):
        return next(k for k in sched if k.startswith(prefix))

    def ms(prefix, name):
        v = sched[alt(prefix)].get(name)
        return (round(v[2], 1), round(v[3], 1)) if v else (None, None)

    # the build path's purchases through each stage (orders/mock_orders.py lines(), exact, on today's parts.csv)
    path = {}
    try:
        import mock_orders as MO
        L = MO.lines()
        order = list(MO.STAGES)
        for i, st in enumerate(order):
            keep = [x for x in L if x["stage"] in order[: i + 1] and not x["later"]]
            cat = {k: [0.0, 0.0] for k in ("bought", "stock", "monitoring")}
            for x in keep:
                c = category(by_id[x["id"]])
                cat[c][0] += x["lo"]
                cat[c][1] += x["hi"]
            path[st] = cat
    except Exception as e:
        WARN.append(f"orders/mock_orders.py lines() not usable ({e}): FT-1-d40's cost left empty")

    def shop_rows(ids):
        lo = sum(float(by_id[i]["unit_low"]) for i in ids if i in by_id)
        hi = sum(float(by_id[i]["unit_high"]) for i in ids if i in by_id)
        return [lo, hi]

    def hours(state, extra=None):
        c = H["cumulative"][state]
        lo, ex, hi = c["low"], c["h"], c["high"]
        if extra:
            b = H["by_state"][extra]
            lo, ex, hi = lo + b["low"], ex + b["h"], hi + b["high"]
        return round(lo, 1), round(ex, 1), round(hi, 1)

    out = []

    def base(mid):
        d = MACHINES[mid]
        return dict(id=mid, name=d["name"], what_it_is=d["what_it_is"], bed=d["bed"],
                    parts_per_build=d["parts_per_build"], build_height_mm=d["build_height_mm"],
                    atmosphere=d["atmosphere"], o2_expected_ppm=d["o2_expected_ppm"])

    def finish(row, mid, cat, cost_basis, hrs, tracks_wk, coupons_wk, bars_wk, stage, po, card, note, source, status):
        tot = [sum(cat[k][i] for k in cat) for i in (0, 1)]
        money_cols(row, "cost_total_low", tot[0])
        money_cols(row, "cost_total_high", tot[1])
        for k, nm in (("bought", "cost_bought_parts"), ("stock", "cost_made_parts_stock"), ("shop", "cost_shop_time"),
                      ("monitoring", "cost_monitoring")):
            v = cat.get(k)
            money_cols(row, nm + "_low", v[0] if v else None)
            money_cols(row, nm + "_high", v[1] if v else None)
        mon = cat.get("monitoring") or [0.0, 0.0]
        money_cols(row, "cost_without_monitoring_low", tot[0] - mon[0])
        money_cols(row, "cost_without_monitoring_high", tot[1] - mon[1])
        row["cost_basis"] = cost_basis + ("" if mid == "PR266" else
                                          ". Shop time in the total is parts.csv's F2 rows (low to expected hours at "
                                          "$65/h, written for an earlier hours.json); today's hours are in "
                                          "shop_hours_* and shop_hours_x_65_*")
        row["shop_hours_low"], row["shop_hours_expected"], row["shop_hours_high"] = hrs
        for nm, h in zip(("low", "expected", "high"), hrs):
            money_cols(row, "shop_hours_x_65_" + nm, None if h in ("", None) else h * RATE)
        for nm, v in (("first_tracks", tracks_wk), ("first_coupons", coupons_wk), ("first_bars", bars_wk)):
            row[nm + "_wd_low"], row[nm + "_wd_high"] = (v if v else ("", ""))
            row[nm + "_weeks_low"] = "" if not v or v[0] is None else round(v[0] / 5.0, 1)
            row[nm + "_weeks_high"] = "" if not v or v[1] is None else round(v[1] / 5.0, 1)
        # the mock order schedule's dates (orders/out/stages.csv), order day 2026-12-14
        s0 = ST.get("FT-0", {})
        row["orders_first_tracks_date"] = s0.get("milestone_date", "") if mid != "PR266" else ""
        row["orders_first_tracks_date_late"] = s0.get("milestone_late", "") if mid != "PR266" else ""
        s = ST.get(stage, {}) if stage else {}
        row["orders_milestone"] = s.get("milestone", "")
        row["orders_milestone_date"] = s.get("milestone_date", "")
        row["orders_milestone_date_late"] = s.get("milestone_late", "")
        row["orders_milestone_weeks"] = weeks_from_order(s["milestone_date"]) if s.get("milestone_date") else ""
        row["orders_milestone_weeks_late"] = weeks_from_order(s["milestone_late"]) if s.get("milestone_late") else ""
        row["po_vendors"] = po
        money_cols(row, "card_orders_high", card)
        row["cards_needed_at_10k_a_month"] = "" if card in (None, "") else math.ceil(card / 10000.0)
        row["cannot_do"] = MACHINES[mid]["cannot_do"]
        row["upgrade_path"] = MACHINES[mid]["upgrade_path"]
        row["note"] = note
        row["source"] = source + "; " + MACHINES[mid]["desc_source"]
        row["status"] = status
        out.append(row)

    def po_text(opt):
        return "; ".join(f"{v} (${t:,.0f})" for v, t in res[opt]["po_vendors"].items()) or "none"

    DIFF = ("Differs from README §3.8 because parts.csv has gained lines since that table was written (PR 364: the "
            "chiller L10, the control cabinet C6, the gas stand and others; PR 375: re-read prices); the committed "
            "out/summary.md (2026-12-10) is in between. See machine_totals_by_source.csv.")
    # FT-0, as an alternative on its own
    cat = split_option(rows, "FT0")
    finish(base("FT-0"), "FT-0", cat, "fast_track.costs() option FT0 on today's parts.csv: FT-0 built on its own",
           hours("FT-0"), ms("FT-0", "FIRST TRACKS"), None, None, "FT-0", po_text("FT0"), res["FT0"]["card_total"],
           DIFF + " Mock order schedule: bought through FT-0 " + ST["FT-0"]["bought_through_stage"] +
           " plus shop time " + ST["FT-0"]["shop_time_through_stage"] + " (purchases follow the S1-S2-FT-0 path).",
           src("parts.csv", "column FT0") + "; " + src("fast_track.py", "costs(), schedule()") + "; " +
           src("fab/out/hours.json", "cumulative FT-0") + "; " + src("orders/out/stages.csv", "FT-0"), "computed")
    # FT-1 on the Ø40 bed: the build path's spend when the first coupons come off the Ø40 bed
    if path:
        cat = {k: list(v) for k, v in path["FT-1"].items()}
        cat["shop"] = shop_rows(["F2b"])
        finish(base("FT-1-d40"), "FT-1-d40", cat,
               "the build path through FT-1's first coupons: orders/mock_orders.py lines() for stages S1, S2, FT-0 "
               "and FT-1 on today's parts.csv (the T3 bed's lines left out; FT-0's replaced lines still counted), "
               "plus parts.csv F2b's shop time",
               hours("FT-1"), ms("FT-1 purge-box LPBF (stages on PCards)", "FIRST TRACKS"),
               ms("FT-1 purge-box LPBF (stages on PCards)", "FIRST COUPONS"), None, "FT-1",
               po_text("FT1") + " (the two stages on one order); McMaster's FT-0 lines at the high prices are a PO "
               "in the mock order schedule",
               None,
               "No file prices FT-1 on the Ø40 bed as a machine of its own: fast_track.py's FT1 column is FT-1 with "
               "the T3 bed. This row is the mock order path's spend at FT-1's first coupons (stages.csv prints it as " +
               ST["FT-1"]["bought_through_stage"] + " bought plus " + ST["FT-1"]["shop_time_through_stage"] +
               " shop time, on the parts.csv of 2026-12-10). Weeks are fast_track.schedule()'s for FT-1; the "
               "first coupons come off this bed.",
               src("orders/mock_orders.py", "lines(), stages S1-FT-1") + "; " + src("parts.csv", "F2b") + "; " +
               src("fab/out/hours.json", "cumulative FT-1") + "; " + src("orders/out/stages.csv", "FT-1"), "computed")
    # FT-1T3: fast_track's FT1 option (FT-1 with the three-bar bed)
    cat = split_option(rows, "FT1")
    finish(base("FT-1T3"), "FT-1T3", cat,
           "fast_track.costs() option FT1 on today's parts.csv: FT-1 with the three-bar bed (its default since 2026-12-09)",
           hours("FT-1T3"), ms("FT-1 purge-box LPBF (stages on PCards)", "FIRST TRACKS"),
           ms("FT-1 purge-box LPBF (stages on PCards)", "FIRST COUPONS"),
           ms("FT-1 purge-box LPBF (stages on PCards)", "FIRST BARS"), "FT-1T3", po_text("FT1"),
           res["FT1"]["card_total"],
           DIFF + " Mock order schedule: bought through FT-1T3 " + ST["FT-1T3"]["bought_through_stage"] +
           " plus shop time " + ST["FT-1T3"]["shop_time_through_stage"] + ". The first coupons come off the Ø40 bed; "
           "the milestone dated here is the first bars.",
           src("parts.csv", "column FT1") + "; " + src("fast_track.py", "costs(), schedule()") + "; " +
           src("fab/out/hours.json", "cumulative FT-1T3") + "; " + src("orders/out/stages.csv", "FT-1T3"), "computed")
    # FT-1V
    cat = split_option(rows, "FT1V")
    finish(base("FT-1V"), "FT-1V", cat, "fast_track.costs() option FT1V on today's parts.csv: FT-1V built on its own "
           "(the Ø40 bed in the cube, no T3 lines)", hours("FT-1V"),
           ms("FT-1V", "FIRST TRACKS"), ms("FT-1V", "FIRST COUPONS"), None, "FT-1V", po_text("FT1V"),
           res["FT1V"]["card_total"],
           DIFF + " Mock order schedule: everything bought from S1 to FT-1V " + ST["FT-1V"]["bought_through_stage"] +
           " plus shop time " + ST["FT-1V"]["shop_time_through_stage"] + ": that path also buys FT-0's and the T3 "
           "bed's lines and orders the cube only after FT-0's O2 log, so it costs more and ends later than FT-1V "
           "built on its own.",
           src("parts.csv", "column FT1V") + "; " + src("fast_track.py", "costs(), schedule()") + "; " +
           src("fab/out/hours.json", "cumulative FT-1V") + "; " + src("orders/out/stages.csv", "FT-1V"), "computed")
    # PR 266's machine, from its BOM
    bom = pd.read_csv(LPBF / "bom.csv")
    bom_lo, bom_hi = float((bom.qty * bom.unit_low_usd).sum()), float((bom.qty * bom.unit_high_usd).sum())
    fab = bom[bom.subsystem == "Fabrication"]
    flo, fhi = float((fab.qty * fab.unit_low_usd).sum()), float((fab.qty * fab.unit_high_usd).sum())
    row = base("PR266")
    cat = {"bought": [bom_lo - flo, bom_hi - fhi], "stock": None, "shop": [flo, fhi], "monitoring": None}
    cat2 = {k: v for k, v in cat.items() if v}
    finish(row, "PR266", cat2, "desktop-lpbf/bom.csv summed (qty x unit low / high), all new; line X1 is the machining "
           "and fabrication of the custom parts at an assumed $40-100/h, not $65/h; stock and monitoring are inside "
           "the bought lines",
           (PR266_FACTS["shop_h_4axis"], "", PR266_FACTS["shop_h_3axis"]), None, None, None, None,
           "the laser, scan head, scan card, pump and others if bought new (not listed per vendor here)", None,
           f"desktop-lpbf/README.md still prints the BOM total as ${PR266_FACTS['readme_total'][0]:,.0f}-"
           f"{PR266_FACTS['readme_total'][1]:,.0f} (2026-11-22), and the fast-track README quotes that ($70.5k-154.1k); "
           f"bom.csv now sums to ${bom_lo:,.0f}-{bom_hi:,.0f}. With used majors: ${PR266_FACTS['bom_used'][0]:,.0f}-"
           f"{PR266_FACTS['bom_used'][1]:,.0f}; at spec ${PR266_FACTS['at_spec_new']:,.0f} new, "
           f"${PR266_FACTS['at_spec_used'][0]:,.0f}-{PR266_FACTS['at_spec_used'][1]:,.0f} used. Shop hours: 287.3 h "
           "with a 4th axis, 302.3 h on a 3-axis, 57 parts (no low/expected/high split). No first-coupon estimate "
           "exists: the weeks below are to an assembled machine.",
           "desktop-lpbf/bom.csv; desktop-lpbf/robot-build/lead-times.md: Short answer, §3, §5", "computed")
    row = out[-1]
    pr = PR266_BRANCH
    recs = {}
    f_sim = FT / "analysis" / "out" / "configurations" / "machines" / "results.json"
    if f_sim.exists():
        recs = {r["metric"]: r for r in json.load(open(f_sim)).get("records", []) if r.get("config") == "PR266"}
        for k, exact in (("cost_low", pr["bom"][0]), ("cost_high", pr["bom"][1]), ("shop_hours_expected", pr["shop_h"])):
            if k in recs:
                theirs = float(recs[k]["value"])
                if abs(theirs - (exact if k.startswith("shop") else r500(exact))) > 0.5:
                    WARN.append(f"machines: PR 266 {k} is {theirs} in the simulation run's results.json and {exact} "
                                "in PR266_BRANCH")
    money_cols(row, "cost_total_low", pr["bom"][0])
    money_cols(row, "cost_total_high", pr["bom"][1])
    for k in ("cost_bought_parts", "cost_made_parts_stock", "cost_shop_time", "cost_monitoring"):
        for e in ("_low", "_high"):
            row[k + e] = row[k + e + "_r500"] = ""
    for e in ("low", "high"):
        v = recs.get("cost_no_monitoring_" + e)
        money_cols(row, "cost_without_monitoring_" + e, float(v["value"]) if v else None)
    row["shop_hours_low"], row["shop_hours_expected"], row["shop_hours_high"] = "", pr["shop_h"], ""
    money_cols(row, "shop_hours_x_65_low", None)
    money_cols(row, "shop_hours_x_65_expected", pr["shop_h"] * RATE)
    money_cols(row, "shop_hours_x_65_high", None)
    row["first_coupons_weeks_low"], row["first_coupons_weeks_high"] = pr["first_prints_weeks"]
    row["bed"], row["build_height_mm"], row["parts_per_build"] = pr["bed"], pr["height"], pr["parts"]
    row["o2_expected_ppm"] = pr["o2"]
    row["cannot_do"] = ("Can't give first coupons in 3 to 6 weeks: its own plan puts first prints 8-9 weeks after the "
                        "design freeze with a used or borrowed laser and 13-14 with a new one (15-16 at BYU with "
                        "purchase-order time)")
    row["cost_basis"] = (f"PR 266's branch: the BOM's {pr['bom_lines']} lines, all new ({pr['bom_date']}), "
                         f"${pr['bom'][0]:,.0f}-{pr['bom'][1]:,.0f}; ${pr['used'][0]:,.0f}-{pr['used'][1]:,.0f} with "
                         "used parts. Not split into bought parts and shop time here. The figure without monitoring "
                         "is the simulation run's own subtraction (lines T2 and T4). This checkout's copy of PR 266 "
                         f"is older: its bom.csv sums to ${bom_lo:,.0f}-{bom_hi:,.0f} (fabrication line X1 "
                         f"${flo:,.0f}-{fhi:,.0f}) and its README prints ${PR266_FACTS['readme_total'][0]:,.0f}-"
                         f"{PR266_FACTS['readme_total'][1]:,.0f}, which the fast-track README quotes as $70.5k-154.1k")
    row["note"] = (f"Shop hours: {pr['shop_h']} h for {pr['machined_parts']} machined parts with a 4th axis (PR 266's "
                   "branch); this checkout's lead-times.md has 287.3 h (302.3 h on a 3-axis) for 57 parts. "
                   "first_coupons_weeks_* are PR 266's first prints counted from its design freeze, not from an "
                   "order day; assembled_weeks_* are this checkout's older lead-times.md figures (the machine "
                   "assembled, with used majors and all new).")
    row["source"] = (pr["source"] + "; " + (pr["sims"] if recs else "") +
                     "; older copies in this checkout: desktop-lpbf/bom.csv, desktop-lpbf/README.md, "
                     "desktop-lpbf/robot-build/lead-times.md Short answer, §3, §5")
    for k, v in (("assembled_weeks_low_used_majors", PR266_FACTS["assembled_weeks_used"][0]),
                 ("assembled_weeks_high_used_majors", PR266_FACTS["assembled_weeks_used"][1]),
                 ("assembled_weeks_low_new", PR266_FACTS["assembled_weeks_new"][0]),
                 ("assembled_weeks_high_new", PR266_FACTS["assembled_weeks_new"][1])):
        row[k] = v
    for r in out:
        for k in ("assembled_weeks_low_used_majors", "assembled_weeks_high_used_majors", "assembled_weeks_low_new",
                  "assembled_weeks_high_new"):
            r.setdefault(k, "")
    cols = ["id", "name", "what_it_is", "bed", "parts_per_build", "build_height_mm", "atmosphere", "o2_expected_ppm",
            "cost_total_low", "cost_total_low_r500", "cost_total_high", "cost_total_high_r500"]
    df = write("machines.csv", out, cols)

    # ---- totals by source: every figure a document or a script gives for the same machine
    comp = []

    def add(machine, what, lo, hi, source, status, note=""):
        r = dict(machine=machine, what=what)
        money_cols(r, "low", lo)
        money_cols(r, "high", hi)
        r.update(note=note, source=source, status=status)
        comp.append(r)

    for opt, mid in (("FT0", "FT-0"), ("FT1", "FT-1T3"), ("FT1V", "FT-1V")):
        add(mid, "total, recomputed today", res[opt]["low"], res[opt]["high"],
            src("fast_track.py", "costs() on parts.csv as merged"), "computed", "used in machines.csv")
        mon = res[opt]["groups"].get("Monitoring", (0, 0))
        add(mid, "total without monitoring, recomputed today", res[opt]["low"] - mon[0], res[opt]["high"] - mon[1],
            src("fast_track.py", "costs() on parts.csv as merged"), "computed")
        if opt in sm_tot:
            t = sm_tot[opt]
            add(mid, "total, as committed", t[0], t[1], src("out/summary.md", "Parts and cost"), "computed",
                "written 2026-12-10, before today's parts.csv merges")
            add(mid, "total without monitoring, as committed", t[2], t[3], src("out/summary.md", "Parts and cost"),
                "computed")
    for mid, lo, hi, wlo, whi, source in DOC_TOTALS:
        add(mid, "total, as the document prints it", lo, hi, source, "computed", "rounded in the document")
        if wlo:
            add(mid, "total without monitoring, as the document prints it", wlo, whi, source, "computed")
    for st, r in ST.items():
        b, s = money_range(r["bought_through_stage"]), money_range(r["shop_time_through_stage"])
        mid = {"FT-1": "FT-1-d40"}.get(st, st)
        if b:
            add(mid, "bought through this stage on the build path (purchases only)", b[0], b[1],
                src("orders/out/stages.csv", st), "computed",
                "the S1-S2-FT-0-FT-1-FT-1T3-FT-1V path, quantities the most any state uses; printed rounded")
        if b and s:
            add(mid, "bought through this stage plus shop time through it", b[0] + s[0], b[1] + s[1],
                src("orders/out/stages.csv", st), "computed", "sum of two printed, rounded figures")
        if st in path:
            p = path[st]
            add(mid, "bought through this stage on the build path, recomputed today",
                sum(v[0] for v in p.values()), sum(v[1] for v in p.values()),
                src("orders/mock_orders.py", "lines() on parts.csv as merged"), "computed")
    add("PR266", f"BOM total on PR 266's branch, all new ({PR266_BRANCH['bom_lines']} lines, {PR266_BRANCH['bom_date']})",
        *PR266_BRANCH["bom"], PR266_BRANCH["source"], "computed", "used in machines.csv")
    add("PR266", "BOM range with used parts on PR 266's branch", *PR266_BRANCH["used"], PR266_BRANCH["source"], "computed")
    add("PR266", "BOM total, all new, this checkout's older bom.csv summed", bom_lo, bom_hi, "desktop-lpbf/bom.csv",
        "computed", "this checkout's copy of PR 266 is older than its branch")
    add("PR266", "BOM total as the README prints it", *PR266_FACTS["readme_total"], "desktop-lpbf/README.md: BOM 'Total' line "
        "(2026-11-22)", "computed", "the fast-track README quotes this as $70.5k-154.1k")
    add("PR266", "BOM range with used majors", *PR266_FACTS["bom_used"], "desktop-lpbf/robot-build/lead-times.md: §3", "computed")
    add("PR266", "at spec, all new", PR266_FACTS["at_spec_new"], PR266_FACTS["at_spec_new"],
        "desktop-lpbf/robot-build/lead-times.md: §3", "computed")
    add("PR266", "at spec, used majors", *PR266_FACTS["at_spec_used"], "desktop-lpbf/robot-build/lead-times.md: §3", "computed")
    write("machine_totals_by_source.csv", comp, ["machine", "what", "low", "low_r500", "high", "high_r500"])
    # milestones by source
    msr = []
    for (altname, name), (wl, wh) in sm_ms.items():
        msr.append(dict(alternative=altname, milestone=name, weeks_low=wl, weeks_high=wh,
                        note="as committed 2026-12-10", source=src("out/summary.md", "Schedule"), status="computed"))
    for altname, t in sched.items():
        for name, v in t.items():
            if name.startswith("FIRST"):
                msr.append(dict(alternative=altname, milestone=name, weeks_low=round(v[2] / 5, 1),
                                weeks_high=round(v[3] / 5, 1), note="recomputed today on fab/out/hours.json as merged; "
                                "used in machines.csv", source=src("fast_track.py", "schedule()"), status="computed"))
    for st, r in ST.items():
        msr.append(dict(alternative="mock order schedule (order day 2026-12-14)", milestone=r["milestone"],
                        weeks_low=weeks_from_order(r["milestone_date"]), weeks_high=weeks_from_order(r["milestone_late"]),
                        date_early=r["milestone_date"], date_late=r["milestone_late"], note="calendar weeks, holidays in",
                        source=src("orders/out/stages.csv", st), status="computed"))
    write("milestones_by_source.csv", msr, ["alternative", "milestone", "weeks_low", "weeks_high", "date_early", "date_late"])
    return df


# ======================================================================================================================
# 2. lasers.csv
# ======================================================================================================================
def spot_um(M2, wavelength_nm, beam_mm):
    """1/e2 spot diameter at the f = 254 mm lens: process/meltpool.py spot_w0() (4 M2 lambda f / (pi D)), scaled to the
    laser's own wavelength"""
    import meltpool as mp
    return 2e6 * mp.spot_w0(float(beam_mm), float(M2)) * (float(wavelength_nm) * 1e-9 / mp.LAM)


def amps_at_120():
    """current at 120 V for the 120 V candidates, by sourcing/power_120v_check.py's own table and function"""
    import power_120v_check as PC
    out = {}
    for pid, name, kind, value, basis in PC.CANDIDATES:
        key = pid
        if pid == "L1v6":
            key = "L1v6-400" if "400" in name else "L1v6-300"
        if pid == "L1v8":
            key = "L1v8-" + re.search(r"CW-(\d+)", name).group(1)
        out[key] = (round(PC.amps_120(kind, value), 1), basis)
    return out, PC


def build_lasers():
    parts = {r["id"]: r for r in load_parts()}
    a120, PC = amps_at_120()
    ch = parts.get("L10", {})
    ch_lo, ch_hi = float(ch.get("unit_low") or 0), float(ch.get("unit_high") or 0)
    out = []
    for L in LASERS:
        r = {k: L[k] for k in ("id", "group", "representative", "short_name", "maker", "model", "new_used", "origin",
                               "power_W", "wavelength_nm")}
        r["M2"] = "" if L["M2"] is None else L["M2"]
        r["M2_basis"] = L["M2_basis"]
        r["core_um"] = L["core_um"]
        r["beam_at_head_mm"] = L["beam_mm"]
        r["beam_basis"] = L["beam_basis"]
        if L["M2"] is not None and L["beam_mm"] not in ("", None) and L["wavelength_nm"] not in ("", None):
            r["spot_um_f254"] = round(spot_um(L["M2"], L["wavelength_nm"], L["beam_mm"]), 1)
            r["spot_basis"] = ("computed with process/meltpool.py spot_w0() (the function behind process/'s 76 um), "
                               "at this laser's M2 and wavelength and the beam diameter in beam_at_head_mm")
        else:
            r["spot_um_f254"] = ""
            r["spot_basis"] = "not computed: " + L["M2_basis"]
            if L["wavelength_nm"] == 1080 and L["beam_mm"]:
                r["spot_basis"] += (". At 1080 nm with a 5 mm beam the same formula gives %.0f um for M2 1.1, %.0f for "
                                    "1.3, %.0f for 1.4 and %.0f for 1.8" % tuple(spot_um(m, 1080, 5.0) for m in (1.1, 1.3, 1.4, 1.8)))
        r["cooling"] = L["cooling"]
        r["chiller_needed"] = L["chiller_needed"]
        r["mains"] = L["mains"]
        r["mains_V"] = L["mains_V"]
        r["mains_phase"] = L["mains_phase"]
        r["mains_A_at_208_240V"] = L["mains_A"]
        r["mains_A_basis"] = L["mains_A_basis"]
        r["input_W"] = L["input_W"]
        r["input_W_basis"] = L["input_W_basis"]
        a = a120.get(L["amps_120_key"]) if L["amps_120_key"] else None
        r["amps_at_120V"] = a[0] if a else ""
        r["amps_at_120V_basis"] = (a[1] + "; sourcing/power_120v_check.py amps_120(), pf 0.95") if a else ""
        r["fits_own_120V_20A"] = "" if not a else ("yes" if a[0] <= 16.0 else "no")
        r["cb154_circuit"] = L["cb154_circuit"]
        r["cb154_circuit_note"] = L["cb154_note"]
        r["chiller_circuit"] = ("circuit C: 120 V 15-20 A (6.7 A max)" if L["chiller_needed"] in ("yes", "probably")
                                else ("none" if L["chiller_needed"] == "no" else ""))
        # prices: the listing, then parts.csv's unit_low/high (listing + the freight in the row's basis), then a chiller
        p = parts.get(L["id"].split("-")[0] if L["id"].startswith("L1v8-") else L["id"])
        listing = L["listing_usd"]
        money_cols(r, "price_listed_usd", listing if listing != "" else None)
        if L.get("listing_high_usd"):
            money_cols(r, "price_listed_high_usd", L["listing_high_usd"])
        else:
            r["price_listed_high_usd"], r["price_listed_high_usd_r500"] = "", ""
        r["price_note"] = L["price_note"]
        plo = phi = None
        if p and float(p["unit_high"] or 0) > 0 and L["id"] not in ("L1v8-500",):
            plo, phi = float(p["unit_low"]), float(p["unit_high"])
            r["price_with_freight_basis"] = "parts.csv " + p["id"] + ": " + p["basis"]
        elif listing != "":
            plo, phi = float(listing), float(L.get("listing_high_usd") or listing)
            r["price_with_freight_basis"] = "the listing price only (no parts.csv price for this row)"
        else:
            r["price_with_freight_basis"] = "by quote: no price"
        money_cols(r, "price_with_freight_low", plo)
        money_cols(r, "price_with_freight_high", phi)
        need = L["chiller_needed"] in ("yes", "probably")
        if L["id"] == "MX120":
            clo = chi = None
        else:
            clo, chi = (ch_lo, ch_hi) if need else (0.0, 0.0)
        money_cols(r, "chiller_low", clo)
        money_cols(r, "chiller_high", chi)
        money_cols(r, "price_with_freight_and_chiller_low", None if plo is None or clo is None else plo + clo)
        money_cols(r, "price_with_freight_and_chiller_high", None if phi is None or chi is None else phi + chi)
        money_cols(r, "report_total_with_freight_and_chiller", L["report_total_usd"] if L["report_total_usd"] != "" else None)
        if L["id"] == "MX120":                      # the price is the whole machine's: keep it out of the laser totals
            for k in ("price_with_freight_low", "price_with_freight_high"):
                r[k], r[k + "_r500"] = "", ""
            r["price_with_freight_basis"] = "not a laser price: the listed figure is the whole machine"
            phi = None
        if L["id"] == "MX120":
            r["payment"] = "not a purchase: it is the laser inside the Mastrex MX120"
        elif phi is None:
            r["payment"] = "by quote: no price in the source, so card or purchase order can't be told yet"
        elif plo >= 3500.0:
            r["payment"] = "purchase order: $3,500 or more with freight (waits 10-14 working days)"
        elif phi >= 3500.0:
            r["payment"] = ("card if it comes to under $3,500 with freight, else a purchase order: the price range "
                            "straddles the limit")
        else:
            r["payment"] = "card: under $3,500 with freight (whether eBay can go on a BYU card is open)"
        r["lead_time"] = L["lead_text"]
        r["lead_time_weeks_low"] = "" if not L["lead_wd"] else round(L["lead_wd"][0] / 5.0, 1)
        r["lead_time_weeks_high"] = "" if not L["lead_wd"] else round(L["lead_wd"][1] / 5.0, 1)
        r["returns_warranty"] = L["returns"]
        r["ft1_must_change"] = L["ft1_change"]
        r["sourcing_run"] = L["run"]
        r["rank_in_run"] = L["rank"]
        r["score"] = L["score"]
        r["score_max"] = L["score_max"]
        r["main_risk"] = L["risk"]
        shot = L["screenshot"]
        if shot and not (FT / shot).exists():
            WARN.append(f"lasers: screenshot {shot} not found")
            shot = ""
        r["listing_screenshot"] = (P_FT + shot) if shot else ""
        r["source"] = L["source"]
        r["status"] = L["status"]
        out.append(r)
    cols = ["id", "group", "representative", "short_name", "maker", "model", "new_used", "origin", "power_W"]
    return write("lasers.csv", out, cols)


# ======================================================================================================================
# 3. made_parts.csv
# ======================================================================================================================
def avail_day(d):
    """working days from the order day's start until a part that arrives on date d can be used: the end of d if d is
    a working day, else the start of the next working day"""
    if isinstance(d, str):
        d = dt.date.fromisoformat(d)
    k = wd_index(d)
    return float(k + 1) if DATES[k] == d else float(k)


def network_coupons(done_day, vendor_day):
    """FT-1's first coupons (working days early and late, dates early and late) when each state's made pieces are done
    on done_day[state], by flat/schedule_flat.py's network(): the repo's own task network, nothing else changed"""
    import schedule_flat as SF
    t, kind, f = SF.network(done_day, vendor_day)
    g = "FT-1 FIRST COUPONS"
    return round(f[g][2], 2), round(f[g][3], 2), end_date(f[g][2]), end_date(f[g][3])


def build_made_parts():
    H = jload("fab/out/hours.json")
    HF = jload("flat/out/hours_flat.json")
    PFJ = jload("flat/out/plan_flat.json")
    SFJ = jload("flat/out/schedule_flat.json")
    X = jload("fab/out/xometry/totals.json")
    parts = {r["id"]: r for r in load_parts()}
    q = pd.read_csv(FT / "quotes" / "quotes.csv")

    def run(side, case, people):
        return next(r for r in PFJ[side]["runs"] if r["case"] == case and r["people"] == people)

    def coupons(side, case, people):
        d = next(r for r in SFJ["first_coupons_dates_by_run"] if r["case"] == case and r["people"] == people)
        return d[side]

    def osh(part, option):
        s = q[(q.part == part) & (q.site == "OSH Cut") & (q.option == option)]
        return float(s.price_usd.iloc[0]), s.lead_time.iloc[0]

    ft1_set, t3_set = "FT-1 flat set (S1..FT-1)", "FT-1T3 flat set"
    rush1, rush1_lead = osh(ft1_set, "Priority Rush")
    rush3, _ = osh(t3_set, "Priority Rush")
    std1, _ = osh(ft1_set, "Standard")
    std3, _ = osh(t3_set, "Standard")
    exp1, _ = osh(ft1_set, "Expedited")
    vendor_day = PFJ["vendor_day"]                       # working days until the flat parts are in hand
    flat_in_json = end_date(vendor_day)                  # schedule_flat.json's date: the end of working day 3
    flat_in_text = DATES[vendor_day]                     # the READMEs' date: ships Wed Dec 16, one day in transit
    hm, hf = HF["cumulative"]["FT-1"]["machined"], HF["cumulative"]["FT-1"]["flat"]
    hm3, hf3 = HF["cumulative"]["FT-1T3"]["machined"], HF["cumulative"]["FT-1T3"]["flat"]
    hc = H["cumulative"]["FT-1"]
    stock = parts["F1"]
    n_made = HF["cumulative"]["FT-1T3"]["n"]
    disp = HF["dispositions"]
    out = []

    def row(route, name, **kw):
        r = dict(route=route, name=name)
        for k in ("price_parts", "price_shipping", "price_total", "shop_time_cost_expected"):
            money_cols(r, k, kw.pop(k, None))
        r.update(kw)
        out.append(r)

    def done_date(x):
        return dstr(end_date(x))

    # (a) everything machined in the BYU shop
    ma1, ma2 = run("machined", "exp", 1), run("machined", "exp", 2)
    row("a", "Everything machined in the BYU shop",
        pieces_covered=f"all {hc['n']} made pieces to FT-1's first coupons (fab/out/hours.json today); "
                       f"{H['cumulative']['FT-1T3']['n']} with the T3 bed",
        pieces_not_covered="MK-24's wire-EDM bore goes outside (not quoted); sheet parts come from SendCutSend on day 5",
        price_parts=float(stock["unit_low"]), price_parts_high=float(stock["unit_high"]),
        price_parts_high_r500=r500s(float(stock["unit_high"])),
        price_shipping=None, price_total=float(stock["unit_low"]),
        price_note="stock only (parts.csv F1, $350-600); the shop's time is the cost: see shop hours",
        shop_time_cost_expected=hc["h"] * RATE,
        in_hand_date=done_date(ma2["done_day"]["FT-1"]), in_hand_date_one_person=done_date(ma1["done_day"]["FT-1"]),
        in_hand_business_days=math.ceil(ma2["done_day"]["FT-1"]),
        in_hand_note=f"FT-1's pieces done on working day {ma2['done_day']['FT-1']} with two people, "
                     f"{ma1['done_day']['FT-1']} with one (expected hours; BYU working days from Dec 14)",
        shop_hours_low=round(hc["low"], 1), shop_hours_expected=round(hc["h"], 1), shop_hours_high=round(hc["high"], 1),
        shop_hours_note=f"fab/out/hours.json as merged ({hc['n']} pieces). The flat study's baseline, on its "
                        f"{HF['cumulative']['FT-1']['n']} pieces, is {hm[0]} / {hm[1]} / {hm[2]} h, and the dates in "
                        "this row come from that study's plan",
        first_coupons_one_person=coupons("machined", "exp", 1)[0], first_coupons_two_people=coupons("machined", "exp", 2)[0],
        first_coupons_one_person_late=coupons("machined", "exp", 1)[1],
        first_coupons_two_people_late=coupons("machined", "exp", 2)[1],
        first_coupons_basis="computed by flat/plan_flat.py and flat/schedule_flat.py (expected hours; early end of "
                            "the approvals and deliveries, then the late end)",
        payment="card: stock from McMaster, under $3,500; shop time is internal",
        not_covered_or_uncertain="Needs two people full time for the first 11 working days; whether the shop is open "
                                 "over the winter break isn't confirmed; the CAM hours are allowances nobody reviewed",
        source=src("fab/out/hours.json", "cumulative FT-1") + "; " + src("flat/out/plan_flat.json", "machined runs") +
        "; " + src("flat/out/schedule_flat.json", "first_coupons_dates_by_run") + "; " + src("parts.csv", "F1"),
        status="computed")
    # (b) flat redesign, the shop does the fits
    fl1, fl2 = run("flat", "exp", 1), run("flat", "exp", 2)
    scs_small = QUOTES_MD["scs_small"]
    row("b", "Flat redesign: laser-cut sets at OSH Cut Priority Rush, the shop does the fits",
        pieces_covered=f"{disp['flat']} of the {n_made} made pieces become flat and {disp['already sheet']} already are sheet; "
                       f"{disp['machined, simplified']} keep some shop work on a cut blank or bought angle",
        pieces_not_covered=f"{disp['stays machined']} pieces stay machined in the shop (13 of them simplified); "
                           f"{disp['bought']} are bought; MK-24's wire EDM goes outside",
        price_parts=rush1 + rush3 + scs_small, price_shipping=None, price_total=rush1 + rush3 + scs_small,
        price_note=f"OSH Cut one cart each: FT-1's flat set ${rush1:,.2f} and the T3 bed's ${rush3:,.2f} at Priority "
                   f"Rush (Expedited ${exp1:,.2f}, Standard ${std1:,.2f} for FT-1's); SendCutSend ${scs_small:,.2f} for "
                   "the hopper walls and clamp plates; before tax; OSH Cut's shipping needs a sign-in to read",
        shop_time_cost_expected=hf[1] * RATE,
        in_hand_date=dstr(flat_in_text), in_hand_date_one_person=dstr(flat_in_text),
        in_hand_business_days=business_days(ORDER_DAY, flat_in_text),
        in_hand_note=f"'{rush1_lead}' as read on Dec 10; for a Dec 14 order it ships Wed Dec 16 and is in hand "
                     f"{flat_in_text:%a %b %d} (flat/README.md, quotes/README.md); flat/out/schedule_flat.json dates "
                     f"the same task {flat_in_json:%a %b %d}. The shop's own pieces: FT-1's done on working day "
                     f"{fl2['done_day']['FT-1']} with two people, {fl1['done_day']['FT-1']} with one",
        shop_hours_low=hf[0], shop_hours_expected=hf[1], shop_hours_high=hf[2],
        shop_hours_note=f"to FT-1's first coupons, against {hm[0]} / {hm[1]} / {hm[2]} machined; with the T3 bed "
                        f"{hf3[0]} / {hf3[1]} / {hf3[2]} against {hm3[0]} / {hm3[1]} / {hm3[2]}",
        first_coupons_one_person=coupons("flat", "exp", 1)[0], first_coupons_two_people=coupons("flat", "exp", 2)[0],
        first_coupons_one_person_late=coupons("flat", "exp", 1)[1],
        first_coupons_two_people_late=coupons("flat", "exp", 2)[1],
        first_coupons_basis="computed by flat/plan_flat.py and flat/schedule_flat.py (expected hours)",
        payment=f"card: FT-1's set (${rush1:,.2f}) and the T3 set (${rush3:,.2f}) are each under $3,500",
        not_covered_or_uncertain="With two people the made parts are off the critical path: approvals set the date "
                                 "(LSO 5 working days at the early end). OSH Cut's holiday schedule wasn't read; its "
                                 "API prices were valid until 2026-12-11 17:30 UTC",
        source=src("quotes/quotes.csv", "OSH Cut set rows") + "; " + QUOTES_MD["source"] + "; " +
        src("flat/out/hours_flat.json", "cumulative") + "; " + src("flat/out/plan_flat.json", "flat runs") + "; " +
        src("flat/out/schedule_flat.json", "first_coupons_dates_by_run"), status="quoted")
    # (c) rush outsourcing: OSH Cut Priority Rush plus SendCutSend CNC
    cnc9, cnc6 = QUOTES_MD["scs_cnc_9"], QUOTES_MD["scs_cnc_t3_6"]
    tot_c = rush1 + rush3 + scs_small + cnc9 + cnc6
    row("c", "Rush outsourcing: OSH Cut Priority Rush plus SendCutSend CNC",
        pieces_covered="the flat sets as route b, plus the 9 machined 6061 pieces to first coupons and the T3 bed's 6 "
                       "as shapes without their fits",
        pieces_not_covered="the fits on those 15 pieces, " + NOT_QUOTED + ", and the four print parts stay with the lab",
        price_parts=tot_c, price_shipping=None, price_total=tot_c,
        price_note=f"route b's ${rush1 + rush3 + scs_small:,.2f} plus SendCutSend CNC ${cnc9:,.2f} (9 pieces) and "
                   f"${cnc6:,.2f} (the T3 bed's 6); quotes/README.md rounds the set to about ${QUOTES_MD['fastest_total']:,.0f}",
        shop_time_cost_expected=None,
        in_hand_date="2026-12-21", in_hand_date_one_person="2026-12-21",
        in_hand_business_days=business_days(ORDER_DAY, dt.date(2026, 12, 21)),
        in_hand_note="flat sets Thu Dec 17; the CNC shapes about Dec 17-21 from a Dec 14 order (the later date is used)",
        shop_hours_low="", shop_hours_expected="", shop_hours_high="",
        shop_hours_note="not computed in the repo: the shop only finishes the fits and makes the pieces no site "
                        "quotes, so fewer hours than route b's",
        first_coupons_one_person="", first_coupons_two_people=coupons("flat", "exp", 2)[0],
        first_coupons_one_person_late="", first_coupons_two_people_late=coupons("flat", "exp", 2)[1],
        first_coupons_basis="route b's two-person dates: quotes/README.md says the shapes land inside the shop's "
                            "slack; with one person the date lies between route b's one- and two-person dates (not modeled)",
        payment=f"SendCutSend CNC comes to ${cnc9 + cnc6:,.2f} if ordered together: over the $3,500 card limit, so a "
                f"purchase order, or the first-coupon pieces (${cnc9:,.2f}) and the T3 pieces (${cnc6:,.2f}) ordered "
                "when each is needed",
        not_covered_or_uncertain="The shapes land 'inside the shop's slack', so first coupons stay where route b puts "
                                 "them with two people; the one-person date isn't modeled. The prices are for shapes "
                                 "with no tolerances, threads or finish given",
        source=QUOTES_MD["source"] + "; " + src("quotes/README.md", "'The fastest feasible 3-week build'") + "; " +
        src("quotes/quotes.csv", "OSH Cut set rows"), status="quoted")
    # (d) cheapest outsourced: SendCutSend flat plus JLCCNC Economic
    d_day = avail_day(dt.date(2027, 1, 5))
    try:
        d_fc = network_coupons({s: max(fl2["done_day"][s], d_day) if s != "FT-1V" else fl2["done_day"][s]
                                for s in fl2["done_day"]}, vendor_day)
    except Exception as e:
        WARN.append(f"made_parts d: network not usable ({e})")
        d_fc = ("", "", "", "")
    tot_d = QUOTES_MD["scs_flat_ft1"] + QUOTES_MD["scs_flat_t3"] + QUOTES_MD["osh_std_3"] + QUOTES_MD["jlc_economic_15"]
    row("d", "Cheapest outsourced: SendCutSend flat plus JLCCNC Economic",
        pieces_covered="FT-1's flat layers (41 of 42) and the T3 bed's (11 of 13) at SendCutSend, the 3 it won't cut "
                       "at OSH Cut Standard, and 15 machined 6061 pieces at JLCCNC",
        pieces_not_covered=NOT_QUOTED + " stay with BYU's shop; no price includes the drawings' fits",
        price_parts=tot_d, price_shipping=QUOTES_MD["jlc_ups"], price_total=tot_d + QUOTES_MD["jlc_ups"],
        price_note=f"SendCutSend ${QUOTES_MD['scs_flat_ft1']:,.2f} + ${QUOTES_MD['scs_flat_t3']:,.2f}, OSH Cut "
                   f"${QUOTES_MD['osh_std_3']:,.2f}, JLCCNC about ${QUOTES_MD['jlc_economic_15']:,.0f} and about "
                   f"${QUOTES_MD['jlc_ups']:,.0f} UPS (duties paid); quotes/README.md: about "
                   f"${QUOTES_MD['cheapest_total']:,.0f} before tax; SendCutSend's shipping was free at set size",
        shop_time_cost_expected=None,
        in_hand_date="2027-01-05", in_hand_date_one_person="2027-01-05",
        in_hand_business_days=business_days(ORDER_DAY, dt.date(2027, 1, 5)),
        in_hand_note="flat layers within days; JLCCNC's Economic build (11 days) plus 2-4 business days of UPS lands "
                     "about Dec 31 to Jan 5 from a Dec 14 order (the later date is used)",
        shop_hours_low="", shop_hours_expected="", shop_hours_high="",
        shop_hours_note="not computed in the repo: the fits and the pieces no site quotes",
        first_coupons_one_person="", first_coupons_two_people=dstr(d_fc[2]),
        first_coupons_one_person_late="", first_coupons_two_people_late=dstr(d_fc[3]),
        first_coupons_basis=f"computed here with flat/schedule_flat.py's network: every state's machined pieces in "
                            f"hand on Jan 5 (working day {d_day:g}), nothing else changed; quotes/README.md says "
                            "'first coupons move about two weeks'",
        payment="card: every order is under $3,500 (JLCCNC ships from the PRC)",
        not_covered_or_uncertain="'This set is too slow for 3 weeks': the machined pieces would set the critical "
                                 "path. JLCCNC's review by a person, 2-4 h after the quote, decides whether it holds "
                                 "the fits; the Dec 31 to Jan 5 window is the README's, not a confirmed date",
        source=QUOTES_MD["source"] + "; " + src("quotes/quotes.csv", "JLCCNC batch rows"), status="quoted")
    # (e) Xometry
    xq = pd.read_csv(FT / "fab" / "out" / "xometry-quotes.csv")
    priced = xq[xq.xometry_quote.notna() & (xq.xometry_quote.astype(str) != "")]
    per_quote = []
    for qid, g in priced.groupby("xometry_quote"):
        per_quote.append((qid, len(g), float(g.xometry_ft1_least_usd.sum()), float(g.xometry_ft1_fastest_usd.sum()),
                          str(g.xometry_ft1_least_arrives.dropna().max()), str(g.xometry_ft1_fastest_arrives.dropna().max())))
    over = [f"{qid} (${fast:,.0f} at fastest, ${least:,.0f} at least expensive)" for qid, n, least, fast, a, b in per_quote
            if fast >= 3500.0 or least >= 3500.0]
    arr_fast = max(b for *_, b in per_quote) if per_quote else ""
    arr_least = max(a for *_, a, _b in per_quote) if per_quote else ""
    first4 = [s for s in ("S1", "S2", "FT-0", "FT-1") if s in X["by_state"]]
    to_coupons = {k: sum(X["by_state"][s][k] for s in first4) for k in
                  ("pieces", "in_house_usd", "xometry_least_usd", "xometry_standard_usd", "xometry_fastest_usd")}
    fast_fc = priced[priced.state.isin(first4)]
    fc_fast_arr = str(fast_fc.xometry_ft1_fastest_arrives.dropna().max()) if len(fast_fc) else ""
    fc_least_arr = str(fast_fc.xometry_ft1_least_arrives.dropna().max()) if len(fast_fc) else ""
    e_fc = {}
    for opt in ("fastest", "least"):
        try:
            dd = dict(fl2["done_day"])
            for st in first4:
                g = priced[priced.state == st]["xometry_ft1_%s_arrives" % opt].dropna()
                if len(g):
                    dd[st] = max(dd[st], avail_day(str(g.max())))
            e_fc[opt] = network_coupons(dd, vendor_day) + (dd,)
        except Exception as e:
            WARN.append(f"made_parts e ({opt}): network not usable ({e})")
    row("e", "Xometry (CNC quotes of 2026-12-11)",
        pieces_covered=f"{X['least']['pieces']} machined pieces priced across S1 to FT-1V and the T3 bed "
                       f"({to_coupons['pieces']} of them to FT-1's first coupons)",
        pieces_not_covered=f"{X['not_priced']['pieces']} pieces not priced (in house ${X['not_priced']['in_house_usd']:,.0f} "
                           f"at $65/h): {', '.join(X['not_priced'].get('pids', []))} "
                           "(fab/out/xometry/tables.md gives the reason for each)",
        price_parts=X["fastest"]["all_xometry_usd"], price_shipping=None, price_total=X["fastest"]["all_xometry_usd"],
        price_parts_least=X["least"]["all_xometry_usd"], price_parts_least_r500=r500s(X["least"]["all_xometry_usd"]),
        price_parts_standard=X["standard"]["all_xometry_usd"],
        price_parts_standard_r500=r500s(X["standard"]["all_xometry_usd"]),
        price_parts_to_first_coupons_fastest=round(to_coupons["xometry_fastest_usd"], 2),
        price_parts_to_first_coupons_fastest_r500=r500s(to_coupons["xometry_fastest_usd"]),
        price_parts_to_first_coupons_least=round(to_coupons["xometry_least_usd"], 2),
        price_parts_to_first_coupons_least_r500=r500s(to_coupons["xometry_least_usd"]),
        price_note=f"all {X['least']['pieces']} priced pieces at Xometry: fastest ${X['fastest']['all_xometry_usd']:,.2f} "
                   f"(the price columns), standard ${X['standard']['all_xometry_usd']:,.2f}, least expensive "
                   f"${X['least']['all_xometry_usd']:,.2f}; in house the same pieces are ${X['least']['all_in_house_usd']:,.0f} "
                   f"at $65/h. Cheapest mix: ${X['least']['cheapest_mix_usd']:,.2f} ({X['least']['bought']} bought, "
                   f"{X['least']['made']} made). The mix that arrives by each piece's need date: "
                   f"${X['in_time']['cheapest_mix_usd']:,.2f} ({X['in_time']['bought']} bought, {X['in_time']['made']} made)",
        shop_time_cost_expected=X["not_priced"]["in_house_usd"],
        in_hand_date=fc_fast_arr, in_hand_date_one_person=fc_fast_arr,
        in_hand_business_days=business_days(ORDER_DAY, dt.date.fromisoformat(fc_fast_arr)) if fc_fast_arr else "",
        in_hand_note=f"arrival dates as the quote pages gave them on Dec 11: the pieces to first coupons by "
                     f"{fc_fast_arr} at the fastest option, {fc_least_arr} at the least expensive; every priced piece by "
                     f"{arr_fast} / {arr_least}. Not re-dated for a Dec 14 order",
        shop_hours_low="", shop_hours_expected=round(X["not_priced"]["in_house_usd"] / RATE, 1), shop_hours_high="",
        shop_hours_note=f"the {X['not_priced']['pieces']} pieces Xometry didn't price, at their in-house hours "
                        "(expected); the flat parts among them could go to OSH Cut instead",
        first_coupons_one_person="", first_coupons_two_people=dstr(e_fc["fastest"][2]) if "fastest" in e_fc else "",
        first_coupons_one_person_late="",
        first_coupons_two_people_late=dstr(e_fc["fastest"][3]) if "fastest" in e_fc else "",
        first_coupons_two_people_least_expensive=dstr(e_fc["least"][2]) if "least" in e_fc else "",
        first_coupons_basis=("computed here with flat/schedule_flat.py's network: each state's made pieces done when "
                             "both route b's shop plan (two people) and Xometry's arrival for that state's priced "
                             "pieces are in (fastest option; working days " +
                             ", ".join(f"{k} {v:g}" for k, v in e_fc["fastest"][4].items() if k in first4) +
                             "); the Xometry study itself gives no first-coupon date") if "fastest" in e_fc else "not computed",
        payment=("quotes at $3,500 or more need a purchase order: " + "; ".join(over)) if over else
                "each quote is under $3,500 at every lead option, but together they pass one card's limit: separate "
                "orders by stage, or a purchase order",
        not_covered_or_uncertain="Xometry's fastest arrives after the Dec 18-21 need dates of S1's, S2's and "
                                 "FT-0's pieces, so those are 'make' in its in-time mix. Arrival dates are as quoted "
                                 "on Dec 11, not re-dated for a Dec 14 order",
        source=src("fab/out/xometry/totals.json") + "; " + src("fab/out/xometry-quotes.csv") + "; " +
        src("fab/out/xometry/tables.md", "totals, states"), status="quoted")
    for r in out:
        for k in ("price_parts_high", "price_parts_high_r500", "first_coupons_two_people_least_expensive"):
            r.setdefault(k, "")
    cols = ["route", "name", "pieces_covered", "pieces_not_covered", "price_parts", "price_parts_r500",
            "price_shipping", "price_shipping_r500", "price_total", "price_total_r500", "price_note",
            "in_hand_date", "in_hand_date_one_person", "in_hand_business_days", "in_hand_note",
            "shop_hours_low", "shop_hours_expected", "shop_hours_high", "shop_hours_note",
            "shop_time_cost_expected", "shop_time_cost_expected_r500",
            "first_coupons_one_person", "first_coupons_two_people", "first_coupons_one_person_late",
            "first_coupons_two_people_late", "first_coupons_basis", "payment", "not_covered_or_uncertain"]
    df = write("made_parts.csv", out, cols)
    # per-quote detail for the Xometry route
    rows = [dict(quote=qid, pieces=n, least_usd=round(least, 2), least_usd_r500=r500s(least), fastest_usd=round(fast, 2),
                 fastest_usd_r500=r500s(fast), arrives_least=a, arrives_fastest=b,
                 over_card_limit="yes" if max(least, fast) >= 3500.0 else "no",
                 source=src("fab/out/xometry-quotes.csv", "rows with xometry_quote = " + qid), status="quoted")
            for qid, n, least, fast, a, b in per_quote]
    if rows:
        write("made_parts_xometry_quotes.csv", rows)
    return df


# ======================================================================================================================
# 4. process.csv and process_window.csv
# ======================================================================================================================
# The simulation run's table. When analysis/out/configurations/configurations.csv is in the working tree its values
# replace the ones computed here. It holds one row per laser with alsi10mg_* and ss316l_* columns; metrics.csv next to
# it gives each column's status, and process/process_by_laser.csv a few more fields. (Checked against the simulation
# branch's push of 2026-12-11 17:44 UTC, read from a copy outside the working tree.)
SIM_DIR = FT / "analysis" / "out" / "configurations"
SIM_REL = P_FT + "analysis/out/configurations/"
SIM_PREFIX = {"AlSi10Mg": "alsi10mg_", "316L": "ss316l_"}
SIM_COLS = {            # this table's column: (configurations.csv's column after the alloy prefix, factor)
    "set_power_W": ("best_power_W", 1.0), "set_speed_m_s": ("best_speed_m_s", 1.0),
    "set_hatch_mm": ("best_hatch_um", 1e-3), "pool_width_um": ("pool_width_um", 1.0),
    "pool_depth_um": ("pool_depth_um", 1.0), "build_rate_cm3_h": ("build_rate_cm3_h", 1.0),
    "window_power_min_W": ("window_power_min_W", 1.0), "window_power_max_W": ("window_power_max_W", 1.0),
    "lof_bound_power_W": ("lack_of_fusion_bound_W", 1.0), "keyhole_bound_power_W": ("keyhole_bound_W", 1.0),
    "limited_by": ("limited_by", None), "build_h_d40_10mm_no_dwell": ("d40_first_build_no_dwell_h", 1.0),
    "build_h_t3_bars_no_dwell": ("t3_bars_no_dwell_h", 1.0),
}
SIM_BY_LASER = {        # this table's column: process/process_by_laser.csv's column
    "tang_sum": "tang_at_best", "king_enthalpy": "king_at_best", "energy_density_J_mm3": "energy_density_J_mm3",
    "window_speed_min_m_s": "window_v_min_m_s", "window_speed_max_m_s": "window_v_max_m_s",
    "absorptivity": "absorptivity", "plate_C": "plate_C", "layer_um": "layer_um", "spot_um": "spot_um",
    "rule_king_max": "rule_king_max", "rule_tang_max": "rule_tang_max", "pool_length_over_width": "pool_L_over_W",
}
# the laser row read for each power level, in order of preference (all have the 76 um spot: 1070 nm, M2 1.1, 5 mm beam)
SIM_PREFERRED = {200: ["L1b", "L1v3"], 300: ["L1v1", "L1v2"], 400: ["L1", "L1d", "L1h"], 500: ["L1c", "L1e", "L1g"]}
SIM_STATUS = {"simulated": "simulated", "estimate": "estimate", "computed": "computed", "from repo": "computed",
              "quoted": "quoted", "listed": "listed"}


def load_sims(sim_dir=None):
    """({(alloy, power): dict(laser, fields, status)}, message) from the simulation run's files, if they are there"""
    d = pathlib.Path(sim_dir) if sim_dir else SIM_DIR
    wide = d / "configurations.csv"
    if not wide.exists():
        return {}, "not in the working tree (" + SIM_REL + "configurations.csv): the values computed here stand"
    w = pd.read_csv(wide, dtype=str).fillna("")
    if not {"kind", "config_id", "laser_power_W"} <= set(w.columns):
        return {}, "read, but it has no kind, config_id and laser_power_W columns: the values computed here stand"
    lasers = w[w["kind"] == "laser"]
    col_status = {}
    if (d / "metrics.csv").exists():
        m = pd.read_csv(d / "metrics.csv", dtype=str).fillna("")
        if {"column", "status"} <= set(m.columns):
            col_status = dict(zip(m["column"], m["status"]))
    by_laser = None
    if (d / "process" / "process_by_laser.csv").exists():
        by_laser = pd.read_csv(d / "process" / "process_by_laser.csv", dtype=str).fillna("")
        if not {"laser_id", "alloy"} <= set(by_laser.columns):
            by_laser = None
    found = {}
    for alloy, pre in SIM_PREFIX.items():
        have = [c for c in (pre + v[0] for v in SIM_COLS.values()) if c in w.columns]
        if not have:
            continue
        for power, prefs in SIM_PREFERRED.items():
            rows = []
            for _, r in lasers.iterrows():
                try:
                    if abs(float(r["laser_power_W"]) - power) < 0.5 and any(r[c] != "" for c in have):
                        rows.append(r)
                except ValueError:
                    pass
            if not rows:
                continue
            rows.sort(key=lambda r: prefs.index(r["config_id"]) if r["config_id"] in prefs else 99)
            r = rows[0]
            fields, statuses = {}, set()
            for ours, (theirs, k) in SIM_COLS.items():
                c = pre + theirs
                if c in w.columns and r[c] != "":
                    try:
                        fields[ours] = r[c] if k is None else round(float(r[c]) * k, 4)
                    except ValueError:
                        continue
                    statuses.add(col_status.get(c, ""))
            if by_laser is not None:
                b = by_laser[(by_laser["laser_id"] == r["config_id"]) & (by_laser["alloy"] == alloy)]
                if len(b):
                    b = b.iloc[0]
                    for ours, theirs in SIM_BY_LASER.items():
                        if theirs in by_laser.columns and b[theirs] != "":
                            try:
                                fields[ours] = float(b[theirs])
                            except ValueError:
                                pass
                    if "status" in by_laser.columns:
                        statuses.add(b["status"])
            statuses.discard("")
            st = [SIM_STATUS.get(s, "computed") for s in statuses] or ["simulated"]
            status = "estimate" if "estimate" in st else ("simulated" if "simulated" in st else st[0])
            found[(alloy, power)] = dict(laser=r["config_id"], fields=fields, status=status,
                                         in_preferred=r["config_id"] in prefs)
    if not found:
        return {}, "read, but it holds no alsi10mg_* or ss316l_* columns yet: the values computed here stand"
    return found, ("read: its values replace the computed ones for " +
                   ", ".join(f"{a} {p} W (row {v['laser']}, {v['status']})" for (a, p), v in sorted(found.items())))


def best_set_for(mat, A, T0, P_cap):
    """sourcing/power_120v_check.py best_set(), with the material, absorptivity and plate temperature as arguments
    (the same search and the same margins; build_process() checks that it returns the same sets for AlSi10Mg)"""
    import meltpool as mp
    import power_120v_check as PC
    best = None
    for P in [float(x) for x in range(100, int(P_cap) + 1, 5)]:
        v = 0.30
        while v <= PC.V_CAP + 1e-9:
            king = float(mp.king_enthalpy(mat, P, v, A, PC.W0))
            if king <= PC.KING_MAX:
                t = mp.track(mat, P, v, A, T0, PC.W0)
                d = t["D_um"]
                if d > PC.T_UM / math.sqrt(PC.TANG_MAX):
                    h = math.floor(t["W_um"] * math.sqrt(PC.TANG_MAX - (PC.T_UM / d) ** 2) / 10 + 1e-9) / 100.0
                    h = min(h, 0.12)
                    if h >= 0.05:
                        rate = v * h
                        if best is None or rate > best["rate"] + 1e-12:
                            best = dict(P=P, v=round(v, 2), h=h, W=t["W_um"], D=d, king=king, rate=rate,
                                        tang=mp.tang_value(t["W_um"], d, h * 1e3, PC.T_UM),
                                        Ev=P / (v * 1e3 * h * (PC.T_UM / 1e3)))
            v += 0.05
    return best


def build_process(sim_dir=None):
    import meltpool as mp
    import power_120v_check as PC
    w0 = PC.W0
    spot = 2e6 * w0
    rate255 = 1.25 * 0.10
    H_MIN_UM = 50.0                       # the narrowest hatch the 120 V check's search allows (0.05 mm)
    powers = (200, 300, 400, 500)
    m_src = (src("process/meltpool.py", "track(), king_enthalpy(), tang_value(): Eagar-Tsai, absorptivity fitted to 15 "
                 "published AlSi10Mg tracks") + "; " + src("sourcing/power_120v_check.py", "best_set(), BUILDS"))

    def tang(mat, A, T0, P, v, hatch_um):
        t = mp.track(mat, P, v, A, T0, w0)
        if not (t["D_um"] > 0 and t["W_um"] > 0):
            return float("inf")
        return mp.tang_value(t["W_um"], t["D_um"], hatch_um, PC.T_UM)

    def p_tang(mat, A, T0, v, hatch_um, lim):
        """the lowest power (to 0.1 W) at which Tang's sum is <= lim at this speed and hatch"""
        lo, hi = 10.0, 3000.0
        if tang(mat, A, T0, hi, v, hatch_um) > lim:
            return None
        while hi - lo > 0.05:
            mid = 0.5 * (lo + hi)
            if tang(mat, A, T0, mid, v, hatch_um) <= lim:
                hi = mid
            else:
                lo = mid
        return hi

    def p_king(mat, A, v, lim):
        return lim / float(mp.king_enthalpy(mat, 1.0, v, A, w0))       # King's number is linear in power

    def window(mat, A, T0, cap, king_max, tang_max):
        """the usable window with the margins, as the simulation run defines its window_* columns"""
        p_lo = p_tang(mat, A, T0, PC.V_CAP, H_MIN_UM, tang_max)
        p_hi = min(float(cap), p_king(mat, A, PC.V_CAP, king_max))
        usable = []
        for i in range(20):                                             # 0.30 to 1.25 m/s, as the check's search
            v = round(0.30 + 0.05 * i, 2)
            if tang(mat, A, T0, min(float(cap), p_king(mat, A, v, king_max)), v, H_MIN_UM) <= tang_max:
                usable.append(v)
        lof = p_tang(mat, A, T0, PC.V_CAP, H_MIN_UM, 1.0)
        return dict(window_power_min_W="" if p_lo is None else round(p_lo, 1), window_power_max_W=round(p_hi, 1),
                    window_speed_min_m_s=min(usable) if usable else "", window_speed_max_m_s=max(usable) if usable else "",
                    lof_bound_power_W="" if lof is None else round(lof, 1),
                    keyhole_bound_power_W=round(p_king(mat, A, PC.V_CAP, mp.KING_TH), 1))

    def build_hours(rate):
        res = {}
        for key, name in (("build_h_d40_10mm_no_dwell", "Ø40 first build (10 mm, 333 layers)"),
                          ("build_h_t3_bars_no_dwell", "T3 bars (11 mm, 367 layers)")):
            B = PC.BUILDS[name]
            on255 = B["E_J"] / 255.0
            lst = on255 * rate255 / rate + (B["list_s"] - on255)
            res[key] = round((lst + B["recoat_s"]) * B["layers"] / 3600.0, 2)
        return res

    out = []
    # AlSi10Mg: the repo's own search, for each laser power
    for cap in powers:
        b = PC.best_set(float(cap))
        g = best_set_for(mp.ALSI10MG, PC.A, PC.T0, cap)
        assert all(abs(b[k] - g[k]) < 1e-9 for k in b), "best_set_for() no longer matches power_120v_check.best_set()"
        t = mp.track(mp.ALSI10MG, b["P"], b["v"], PC.A, PC.T0, w0)
        row = dict(alloy="AlSi10Mg", laser_power_W=cap, model="Eagar-Tsai, calibrated on AlSi10Mg (process/meltpool.py)",
                   absorptivity=PC.A, plate_C=PC.T0, layer_um=PC.T_UM, spot_um=round(spot, 1),
                   rule_king_max=PC.KING_MAX, rule_tang_max=PC.TANG_MAX,
                   set_power_W=b["P"], set_speed_m_s=b["v"], set_hatch_mm=b["h"],
                   pool_width_um=round(b["W"], 1), pool_depth_um=round(b["D"], 1),
                   pool_length_over_width=round(t["L_um"] / t["W_um"], 2), tang_sum=round(b["tang"], 3),
                   king_enthalpy=round(b["king"], 2), energy_density_J_mm3=round(b["Ev"], 1),
                   build_rate_cm3_h=round(b["v"] * 1e3 * b["h"] * (PC.T_UM / 1e3) * 3.6, 2),
                   scanner_speed_cap_m_s=PC.V_CAP,
                   limited_by=("laser power: the set uses all of it" if b["P"] >= cap - 1e-9 else
                               "keyhole margin and scan-head speed: the set uses 255 W, so more laser power adds nothing"),
                   **window(mp.ALSI10MG, PC.A, PC.T0, cap, PC.KING_MAX, PC.TANG_MAX), **build_hours(b["rate"]),
                   note=("Starting set: the fastest area rate (speed x hatch) that keeps Tang's lack-of-fusion sum "
                         "<= 0.45 and King's normalized enthalpy <= 22.5 (0.75 of the keyhole threshold, 30), "
                         "searched in 5 W, 0.05 m/s and 0.01 mm steps up to 1.25 m/s. window_power_*: the powers at "
                         "1.25 m/s that keep both margins with a hatch of 0.05 mm or more, up to the laser's power; "
                         "window_speed_*: the speeds (0.30-1.25 m/s) at which some power does. lof_bound: Tang's "
                         "sum = 1 with a 0.05 mm hatch at 1.25 m/s; keyhole_bound: King = 30 at 1.25 m/s. "
                         "build_rate is laser-on volume (speed x hatch x layer). Build hours have no dwell; with "
                         "the +10 K hold the T3 bars take 5.5-11.0 h at any of these powers."),
                   source=m_src, status="computed")
        out.append(row)
    # 316L: process/meltpool.py has no 316L entry. Handbook inputs through the same functions, as estimates.
    ss = mp.Material(SS316L["name"], SS316L["rho"], SS316L["cp"], SS316L["k"], SS316L["T_sol"], SS316L["T_liq"],
                     SS316L["T_boil"], SS316L["Lf"], SS316L["note"])
    A, T0 = SS316L["A"], SS316L["T0"]
    for cap in powers:
        b = best_set_for(ss, A, T0, cap)
        wnd = window(ss, A, T0, cap, PC.KING_MAX, PC.TANG_MAX)
        row = dict(alloy="316L", laser_power_W=cap,
                   model="not calibrated: process/meltpool.py has no 316L entry (handbook inputs through its functions)",
                   absorptivity=A, plate_C=T0, layer_um=PC.T_UM, spot_um=round(spot, 1),
                   rule_king_max=PC.KING_MAX, rule_tang_max=PC.TANG_MAX, scanner_speed_cap_m_s=PC.V_CAP, **wnd,
                   source=src("process/meltpool.py", "king_enthalpy(), track(), with the 316L inputs in build_data.py's "
                              "HAND-ENTERED block H5") + "; " + src(C_, "§5.1 (316L)"), status="estimate")
        if b:
            t = mp.track(ss, b["P"], b["v"], A, T0, w0)
            row.update(set_power_W=b["P"], set_speed_m_s=b["v"], set_hatch_mm=b["h"], pool_width_um=round(b["W"], 1),
                       pool_depth_um=round(b["D"], 1), pool_length_over_width=round(t["L_um"] / t["W_um"], 2),
                       tang_sum=round(b["tang"], 3), king_enthalpy=round(b["king"], 2),
                       energy_density_J_mm3=round(b["Ev"], 1),
                       build_rate_cm3_h=round(b["v"] * 1e3 * b["h"] * (PC.T_UM / 1e3) * 3.6, 2),
                       limited_by="not calibrated: see note", **build_hours(b["rate"]))
            row["note"] = "NOT CALIBRATED: " + SS316L["note"] + ". " + LIT_316L + "."
        else:
            row["limited_by"] = "no set from the repo's model: see note"
            row["note"] = ("No 316L set can be given from the repo's model. With " + SS316L["note"] + ", no power, "
                           "speed (0.30-1.25 m/s) and hatch (0.05-0.12 mm) keeps both of the AlSi10Mg margins "
                           "(Tang <= 0.45, King <= 22.5): at 1.25 m/s the lack-of-fusion margin asks for "
                           f"{wnd['window_power_min_W']} W or more and the keyhole margin for "
                           f"{p_king(ss, A, PC.V_CAP, PC.KING_MAX):.0f} W or less. The conduction-only model doesn't "
                           "describe the transition regime 316L is run in. King's number (measured on 316L) puts "
                           f"the keyhole threshold at about {wnd['keyhole_bound_power_W']:.0f} W at 1.25 m/s with the "
                           "76 um spot, so power above that isn't usable at this spot and speed. " + LIT_316L + ".")
        out.append(row)
    # the simulation run's values, if its file is in the working tree
    sims, msg = load_sims(sim_dir)
    for row in out:
        got = sims.get((row["alloy"], row["laser_power_W"]))
        row["simulated_fields"] = row["values_from"] = row["computed_here"] = ""
        if not got:
            row["values_from"] = "computed here"
            continue
        if row.get("set_power_W", "") != "":
            row["computed_here"] = (f"set {row['set_power_W']:.0f} W, {row['set_speed_m_s']} m/s, "
                                    f"{row['set_hatch_mm']} mm; pool {row['pool_width_um']:.0f} x "
                                    f"{row['pool_depth_um']:.0f} um; {row['build_rate_cm3_h']} cm3/h; window "
                                    f"{row['window_power_min_W']}-{row['window_power_max_W']} W at 1.25 m/s; bounds "
                                    f"{row['lof_bound_power_W']} and {row['keyhole_bound_power_W']} W")
        else:
            row["computed_here"] = ("no set; keyhole bound " f"{row['keyhole_bound_power_W']} W at 1.25 m/s "
                                    f"(absorptivity {row['absorptivity']}, plate {row['plate_C']:.0f} C)")
        for k, v in got["fields"].items():
            row[k] = v
        row["simulated_fields"] = ", ".join(sorted(got["fields"]))
        row["values_from"] = f"the simulation run's row for {got['laser']}"
        row["status"] = got["status"]
        row["model"] = ("the simulation run (analysis/configurations/process_window.py)" +
                        ("" if row["alloy"] == "AlSi10Mg" else ": its own 316L inputs and rule, an estimate"))
        row["source"] = (SIM_REL + f"configurations.csv: row {got['laser']}, {SIM_PREFIX[row['alloy']]}* columns; " +
                         SIM_REL + "process/process_by_laser.csv; fields not listed in simulated_fields: " + row["source"])
        extra = ""
        try:
            if float(row.get("pool_length_over_width") or 0) > math.pi:
                extra = (f" The pool's length over width at this point is {float(row['pool_length_over_width']):.1f}, over "
                         "the Plateau-Rayleigh limit (pi) that process/meltpool.py's maps use for balling.")
        except (TypeError, ValueError):
            pass
        row["note"] = ("The fields in simulated_fields are the simulation run's, with its rule (rule_king_max, "
                       "rule_tang_max) and its own optimum, which is not on the 5 W and 0.01 mm grid; computed_here "
                       "keeps this script's values." + extra + (" 316L stays an estimate: no 316L tracks were fitted. "
                       + LIT_316L + "." if row["alloy"] == "316L" else " Build hours have no dwell."))
    for row in out:                                 # derived from whichever set the row now holds
        try:
            row["area_rate_vs_255W_set"] = round(float(row["set_speed_m_s"]) * float(row["set_hatch_mm"]) / rate255, 2)
            row["laser_load_fraction"] = round(float(row["set_power_W"]) / row["laser_power_W"], 3)
        except (KeyError, TypeError, ValueError):
            row["area_rate_vs_255W_set"] = row["laser_load_fraction"] = ""
        lo, hi = row.get("window_power_min_W", ""), row.get("window_power_max_W", "")
        row["window_open_at_1_25_m_s"] = "" if "" in (lo, hi) else ("yes" if float(lo) <= float(hi) else "no")
    cols = ["alloy", "laser_power_W", "status", "values_from", "model", "absorptivity", "plate_C", "layer_um", "spot_um",
            "rule_king_max", "rule_tang_max", "set_power_W", "set_speed_m_s", "set_hatch_mm", "pool_width_um",
            "pool_depth_um", "pool_length_over_width", "tang_sum", "king_enthalpy", "energy_density_J_mm3",
            "build_rate_cm3_h", "area_rate_vs_255W_set", "laser_load_fraction", "window_power_min_W",
            "window_power_max_W", "window_open_at_1_25_m_s", "window_speed_min_m_s", "window_speed_max_m_s",
            "lof_bound_power_W", "keyhole_bound_power_W", "scanner_speed_cap_m_s", "limited_by",
            "build_h_d40_10mm_no_dwell", "build_h_t3_bars_no_dwell", "simulated_fields", "computed_here", "note"]
    df = write("process.csv", out, cols)
    print("  simulation file:", msg)
    build_process.sim_msg = msg
    # the window's edges against speed, for a power-speed chart (AlSi10Mg only: the calibrated alloy)
    curves = []
    for hatch in (0.05, 0.10):
        for i in range(59):                                             # 0.10 to 3.00 m/s: the range of process/'s maps
            v = round(0.10 + 0.05 * i, 2)
            lof, lofm = (p_tang(mp.ALSI10MG, PC.A, PC.T0, v, hatch * 1e3, lim) for lim in (1.0, PC.TANG_MAX))
            curves.append(dict(
                alloy="AlSi10Mg", hatch_mm=hatch, speed_m_s=v, plate_C=PC.T0, layer_um=PC.T_UM, spot_um=round(spot, 1),
                power_lack_of_fusion_W="" if lof is None else round(lof, 1),
                power_lack_of_fusion_margin_W="" if lofm is None else round(lofm, 1),
                power_keyhole_margin_W=round(p_king(mp.ALSI10MG, PC.A, v, PC.KING_MAX), 1),
                power_keyhole_W=round(p_king(mp.ALSI10MG, PC.A, v, mp.KING_TH), 1),
                within_scan_head_speed=v <= PC.V_CAP + 1e-9,
                note="below power_lack_of_fusion_W: Tang's sum > 1 at this hatch (30 um layers); above power_keyhole_W: "
                     "King's number > 30; the margins are Tang 0.45 and King 22.5",
                source=m_src, status="computed"))
    write("process_window.csv", curves, ["alloy", "hatch_mm", "speed_m_s", "power_lack_of_fusion_W",
                                         "power_lack_of_fusion_margin_W", "power_keyhole_margin_W", "power_keyhole_W",
                                         "within_scan_head_speed"])
    return df


# ======================================================================================================================
# 5. schedule.csv
# ======================================================================================================================
_MOCK: dict = {}


def mock_plan():
    """orders/mock_orders.py's plan(), in memory: it reads parts.csv and writes nothing (only its main() writes)"""
    if not _MOCK:
        import mock_orders as MO
        L, boxes, tasks, f = MO.plan()
        _MOCK.update(MO=MO, L=L, boxes=boxes, tasks=tasks, f=f)
    return _MOCK


def task_status(basis):
    b = basis.lower()
    if b.startswith(("fixed", "plan_flat", "milestone", "arrivals", "fab/out/hours.json", "parts.csv")):
        return "computed"
    if "estimate" in b or "not read" in b:
        return "estimate"
    if re.search(r"read 20\d\d|in stock|lead time|available", b):
        return "listed"
    return "estimate"


RULE_FLAT = "flat/schedule_flat.py: a task that ends after N working days ends on the Nth working day (Dec 14 is the 1st)"
RULE_ORDERS = "orders/mock_orders.py: N working days after Dec 14 (one working day later than the other rule)"


def build_schedule():
    import schedule_flat as SF
    PL = SF.PL
    PFJ = jload("flat/out/plan_flat.json")
    SFJ = jload("flat/out/schedule_flat.json")
    goal = "FT-1 FIRST COUPONS"
    order = {"orders": 0, "approvals": 1, "S1": 2, "S2": 3, "FT-0": 4, "FT-1": 5, "FT-1T3": 6, "FT-1V": 7}
    out = []
    mark_wd = float(wd_index(THREE_WEEK_MARK))            # working days that have passed when Mon 2027-01-04 starts

    def add(case, people, level, task, group, sl, fl, sh, fh, crit, crit_late, ms, source, status, note="",
            dates=None, to_goal=True, rule=RULE_FLAT):
        if dates is None:
            dates = (start_date(sl), end_date(fl) if fl > sl else start_date(sl), start_date(sh),
                     end_date(fh) if fh > sh else start_date(sh))
        out.append(dict(case=case, people=people, level=level, task=task, group=group,
                        start_wd_early=round(sl, 2), end_wd_early=round(fl, 2), start_wd_late=round(sh, 2),
                        end_wd_late=round(fh, 2), start_date_early=dstr(dates[0]), end_date_early=dstr(dates[1]),
                        start_date_late=dstr(dates[2]), end_date_late=dstr(dates[3]),
                        critical=bool(crit), critical_late=bool(crit_late), milestone=bool(ms),
                        to_first_coupons=bool(to_goal), first_stage="", date_rule=rule, note=note,
                        source=source, status=status))
        for k in ("cost_low", "cost_low_r500", "cost_high", "cost_high_r500"):
            out[-1][k] = ""
        return out[-1]

    def mark(case, people, source):
        add(case, people, "mark", "3-week mark (Mon 2027-01-04)", "mark", mark_wd, mark_wd, mark_wd, mark_wd, False,
            False, True, source, "computed",
            f"three calendar weeks after the Mon Dec 14 order; {int(mark_wd)} BYU working days have passed by then "
            "(Dec 24, 25 and 31 and Jan 1 are holidays). flat/out/schedule_flat.json dates the same mark Fri Jan 1",
            dates=(THREE_WEEK_MARK,) * 4, rule="a date")

    def network_case(case, side, hours, people, vday):
        run = next(r for r in PFJ[side]["runs"] if r["case"] == hours and r["people"] == people)
        t, kind, f = SF.network(run["done_day"], vday)
        anc = SF.ancestors(t, goal) | {goal}
        keep = set(anc)
        if side == "flat":
            keep |= {SF.FLAT_TASK}
        else:
            keep -= {SF.FLAT_TASK}
        later = [m for m in PL.FP.MILESTONES if m in f and m not in anc]
        crit, crit_late = set(SF.critical(t, f, goal, 0)), set(SF.critical(t, f, goal, 1))
        base = (src("flat/schedule_flat.py", "network()") + " on " + src("flat/out/plan_flat.json",
                f"{side} run, {hours} hours, {people} people") + "; durations: " +
                src("cad/ft_progression.py", "ORDERS, PATH (scenario A)"))
        for k in sorted(keep | set(later), key=lambda k: (order.get(kind[k], 9), f[k][2], k)):
            add(case, people, "task", k, kind[k], f[k][0], f[k][2], f[k][1], f[k][3], k in crit, k in crit_late,
                k in PL.FP.MILESTONES, base, task_status(t[k][2]), t[k][2], to_goal=k in anc or k == SF.FLAT_TASK)
        mark(case, people, src("flat/out/schedule_flat.json", "order_day, holidays"))
        return f[goal]

    got = {}
    for people in (1, 2):
        got[("machined", people)] = network_case("machined", "machined", "exp", people, PFJ["machined"]["vendor_day"])
        got[("flat", people)] = network_case("flat", "flat", "exp", people, PFJ["vendor_day"])
    # check the flat, two-people case against the committed schedule_flat.json, and every case against its dates
    chk = {r["task"]: r for r in SFJ["tasks"]}
    for r in out:
        if r["case"] == "flat" and r["people"] == 2 and r["task"] in chk:
            c = chk[r["task"]]
            if abs(c["finish"] - r["end_wd_early"]) > 0.06 or abs(c["finish_late"] - r["end_wd_late"]) > 0.06:
                WARN.append(f"schedule: flat task '{r['task']}' ends {r['end_wd_early']}/{r['end_wd_late']} here, "
                            f"{c['finish']}/{c['finish_late']} in schedule_flat.json")
    for run in SFJ.get("first_coupons_dates_by_run", []):
        for side in ("machined", "flat"):
            k = (side, run["people"])
            if run["case"] == "exp" and k in got:
                mine = [dstr(end_date(got[k][2])), dstr(end_date(got[k][3]))]
                if mine != run[side]:
                    WARN.append(f"schedule: first coupons {side}, {run['people']} people: {mine} here, {run[side]} in "
                                "schedule_flat.json")

    # the mock order schedule: its own network (scenario C, every line's vendor, purchase orders, holidays)
    M = mock_plan()
    MO, L, tasks, f = M["MO"], M["L"], M["tasks"], M["f"]
    t3 = {k: (v[0], v[1], v[2]) for k, v in tasks.items()}
    anc = SF.ancestors(t3, goal) | {goal}
    c0, c1 = set(SF.critical(t3, f, goal, 0)), set(SF.critical(t3, f, goal, 1))
    ms_names = set(MO.MILESTONE.values())
    later = [m for m in ms_names if m in f and m not in anc]

    def mo_date(x):
        return dt.date.fromisoformat(str(MO.wd_date(x)))

    o_src = (src("orders/mock_orders.py", "plan(), run in memory") + "; " +
             src("cad/ft_progression.py", "scenario " + MO.SCENARIO.split(":")[0]))
    for k in sorted(anc | set(later), key=lambda k: (order.get(tasks[k][3], 9), f[k][2], k)):
        add("orders", "", "task", k, tasks[k][3], f[k][0], f[k][2], f[k][1], f[k][3], k in c0, k in c1, k in ms_names,
            o_src, task_status(tasks[k][2]), tasks[k][2], to_goal=k in anc, rule=RULE_ORDERS,
            dates=(mo_date(f[k][0]), mo_date(f[k][2]), mo_date(f[k][1]), mo_date(f[k][3])))
    got[("orders", "")] = f[goal]
    # its stages, as orders/out/stages.csv prints them
    ST = stages_csv()
    for st in MO.STAGES:
        if st not in ST:
            continue
        r = ST[st]
        d = [dt.date.fromisoformat(r[k]) for k in ("start", "finish", "start_late", "finish_late")]
        kinds = {k for k in anc if tasks[k][3] == st}
        add("orders", "", "stage", f"{st}: assembly and commissioning", st, float(wd_index(d[0])), float(wd_index(d[1])),
            float(wd_index(d[2])), float(wd_index(d[3])), bool(kinds & c0), bool(kinds & c1), False,
            src("orders/out/stages.csv", "row " + st), "computed",
            f"starts when: {r['start_waits_on']}; last gating arrival: {r['latest_gating_arrival']}; milestone "
            f"{r['milestone']} {r['milestone_date']} (late {r['milestone_late']}); bought through this stage "
            f"{r['bought_through_stage']}", dates=tuple(d), to_goal=st in ("S1", "S2", "FT-0", "FT-1"), rule=RULE_ORDERS)
        if MO.MILESTONE[st] in f:                      # the committed stages.csv against today's network
            mine = (str(MO.wd_date(f[MO.MILESTONE[st]][2])), str(MO.wd_date(f[MO.MILESTONE[st]][3])))
            if mine != (r["milestone_date"], r["milestone_late"]):
                WARN.append(f"schedule: {MO.MILESTONE[st]} is {mine} from mock_orders.plan() today, "
                            f"{(r['milestone_date'], r['milestone_late'])} in orders/out/stages.csv")
    # its order boxes, with the exact amounts of their lines
    byid = {x["id"]: x for x in L}
    crit_ids = {0: set(), 1: set()}
    for j, cs in ((0, c0), (1, c1)):
        key = "arr_lo" if j == 0 else "arr_hi"
        for k in cs:
            if tasks[k][2].startswith("arrivals: "):
                ids = [i for i in tasks[k][2][len("arrivals: "):].split(", ") if i in byid]
                if ids:
                    mx = max(byid[i][key] for i in ids)
                    crit_ids[j] |= {i for i in ids if byid[i][key] == mx}
    for b in csv.DictReader(open(FT / "orders" / "out" / "boxes.csv")):
        ids = b["ids"].split()
        d = [dt.date.fromisoformat(b[k]) for k in ("order_date", "arrival_date", "order_date", "arrival_late")]
        note = ""
        if b["channel"] == "PO":
            note = (f"purchase order: requested {b['order_date']}, goes out {b['out_date']} after the "
                    f"{PO_WAIT_WD[0]}-{PO_WAIT_WD[1]} working-day wait")
        row = add("orders", "", "box", f"{b['vendor']} ({b['channel']}): {b['ids']}", "orders", float(wd_index(d[0])),
                  float(wd_index(d[1])), float(wd_index(d[2])), float(wd_index(d[3])), bool(set(ids) & crit_ids[0]),
                  bool(set(ids) & crit_ids[1]), False, src("orders/out/boxes.csv", "box " + b["n"]) + "; amounts: " +
                  src("orders/mock_orders.py", "lines()"), "computed", note, dates=tuple(d),
                  to_goal=b["first_stage"] in ("S1", "S2", "FT-0", "FT-1"), rule=RULE_ORDERS)
        row["first_stage"] = b["first_stage"]
        if all(i in byid for i in ids):
            money_cols(row, "cost_low", sum(byid[i]["lo"] for i in ids))
            money_cols(row, "cost_high", sum(byid[i]["hi"] for i in ids))
    mark("orders", "", src("orders/mock_orders.py", "DAY0, HOLIDAYS"))
    cols = ["case", "people", "level", "task", "group", "start_wd_early", "end_wd_early", "start_wd_late", "end_wd_late",
            "start_date_early", "end_date_early", "start_date_late", "end_date_late", "critical", "critical_late",
            "milestone", "to_first_coupons", "first_stage", "cost_low", "cost_low_r500", "cost_high", "cost_high_r500",
            "date_rule", "note"]
    df = write("schedule.csv", out, cols)
    build_schedule.goal = {}
    for k, v in got.items():
        d = (mo_date(v[2]), mo_date(v[3])) if k[0] == "orders" else (end_date(v[2]), end_date(v[3]))
        build_schedule.goal[k] = (round(v[2], 2), round(v[3], 2), dstr(d[0]), dstr(d[1]))
        print("  first coupons,", k, build_schedule.goal[k])
    build_schedule.critical = {"orders early": [k for k in SF.critical(t3, f, goal, 0)],
                               "orders late": [k for k in SF.critical(t3, f, goal, 1)]}
    return df


# ======================================================================================================================
# 6. power.csv
# ======================================================================================================================
def build_power():
    import power_120v_check as PC
    exact = {}
    for pid, name, kind, value, _basis in PC.CANDIDATES:           # the same keys as amps_at_120()
        key = pid
        if pid == "L1v6":
            key = "L1v6-400" if "400" in name else "L1v6-300"
        if pid == "L1v8":
            key = "L1v8-" + re.search(r"CW-(\d+)", name).group(1)
        exact[key] = PC.amps_120(kind, value)
    pb = list(csv.DictReader(open(FT / "control" / "power-budget.csv")))
    tot = {r["circuit"].split(":")[0]: r for r in pb if r["circuit"].endswith("TOTAL")}
    E = jload("cad/out/electrical.json")["states"]
    estate = {"FT-0": "FT-0", "FT-1-d40": "FT-1 (bed d40)", "FT-1T3": "FT-1", "FT-1V": "FT-1V"}
    B_typ, B_max, B_A = float(tot["B"]["typical_W"]), float(tot["B"]["max_W"]), float(tot["B"]["max_A_at_supply"])
    C_typ, C_max, C_A = float(tot["C"]["typical_W"]), float(tot["C"]["max_W"]), float(tot["C"]["max_A_at_supply"])
    if abs(B_A - PC.B_RATED_A) > 1e-9:
        WARN.append(f"power: circuit B is {B_A} A in control/power-budget.csv and {PC.B_RATED_A} A in power_120v_check.py")
    out = []
    for L in [x for x in LASERS if x["representative"] or x["id"] == "L1v5"]:
        amp = exact.get(L["amps_120_key"]) if L["amps_120_key"] else None
        chiller = L["chiller_needed"] in ("yes", "probably")
        for mid, key in estate.items():
            e = E[key]["power"]
            row = dict(machine=mid, laser_id=L["id"], laser_group=L["group"], laser=L["short_name"],
                       laser_power_W=L["power_W"], laser_mains=L["mains"], laser_input_W=L["input_W"],
                       laser_A_at_208_240V=L["mains_A"], laser_A_at_120V="" if amp is None else round(amp, 1),
                       other_120V_loads_typical_W=B_typ, other_120V_loads_max_W=B_max, other_120V_loads_rated_A=B_A,
                       other_120V_loads_basis="circuit B, one budget for FT-1 with the three-bar bed's heaters: the "
                                              "sum of rated inputs (the figure the 120 V check uses)",
                       state_mains_A=float(e["mains_A"]), state_mains_A_heaters_held=float(e["held_mains_A"]),
                       state_mains_basis=f"cad/out/electrical.md, state {key}: at 115 VAC, the laser not counted",
                       cabinet_heat_W=e["cabinet_W"], cabinet_rise_K=e["cabinet_dT_K"],
                       chiller_needed=L["chiller_needed"], chiller_typical_W=C_typ if chiller else 0,
                       chiller_max_W=C_max if chiller else 0, chiller_max_A=C_A if chiller else 0,
                       chiller_circuit="circuit C: 120 V, 15-20 A" if chiller else "none")
            if amp is not None:
                own20 = amp <= 0.8 * 20
                row["laser_circuit"] = "a 120 V 20 A circuit of its own" if own20 else "a new 120 V 30 A circuit"
                row["fits_own_20A"] = "yes" if own20 else "no"
                row["fits_own_30A"] = "yes" if amp <= 0.8 * 30 else "no"
                for c in PC.CIRCUITS_A:
                    row[f"fits_{c}A_shared_with_other_loads"] = "yes" if amp + B_A <= 0.8 * c + 1e-9 else "no"
                row["circuits_120V"] = 2 + (1 if chiller else 0)
                row["circuits_208_240V"] = 0
                row["circuits_needed"] = (f"the laser's own 120 V {'20' if own20 else '30'} A circuit; circuit B "
                                          "(120 V 20 A)" + ("; circuit C (chiller, 120 V)" if chiller else ""))
                row["new_work_in_cb154"] = (("a new single-pole 120 V 20 A circuit (NEMA 5-20), unless one of the six "
                                             "existing ones is free (1PA-12 if the MX120 isn't coming)") if own20 else
                                            "a new 120 V 30 A circuit (NEMA 5-30)") + (
                                            "; a receptacle for the chiller" if chiller else "")
                row["check_conclusion"] = (
                    f"{amp:.1f} A at 120 V: fits a 20 A circuit of its own (16 A continuous), not one shared with the "
                    f"other loads ({B_A} A rated); {amp:.1f} + {B_A} = {amp + B_A:.1f} A fits a 30 A circuit's 24 A"
                    if own20 else
                    f"{amp:.1f} A at 120 V: over a 20 A circuit's 16 A continuous limit, so a new 30 A circuit, about "
                    "as much work as the 208/240 V circuit")
                if L["id"] == "L1b":
                    row["check_conclusion"] += ("; but this unit's type plate reads 230 V (listing photos), so it "
                                                "uses circuit A unless IPG confirms it takes 110-120 V")
            else:
                row["laser_circuit"] = "circuit A: 208/240 V single-phase, two-pole 15 A, with a lockable disconnect"
                for k in ("fits_own_20A", "fits_own_30A", "fits_20A_shared_with_other_loads",
                          "fits_30A_shared_with_other_loads", "fits_35A_shared_with_other_loads"):
                    row[k] = "not a 120 V laser"
                row["circuits_120V"] = 1 + (1 if chiller else 0)
                row["circuits_208_240V"] = 1
                row["circuits_needed"] = ("circuit A (208/240 V); circuit B (120 V 20 A)" +
                                          ("; circuit C (chiller, 120 V)" if chiller else ""))
                row["new_work_in_cb154"] = ("a two-pole 208/240 V 15 A circuit: none is planned for a laser; 1PA-3,5 "
                                            "may be unused (ask Facilities)" +
                                            ("; a receptacle for the chiller" if chiller else ""))
                row["check_conclusion"] = ("not a 120 V laser: IPG's sheets give 200-240 V from 400 W up" if "IPG" in
                                           L["maker"] and L["power_W"] >= 400 else "a 200-240 V laser (the maker's figure)")
                if L["id"] == "L1c":
                    alt = float(L["input_W"]) / (PC.V_LINE * PC.PF)
                    row["check_conclusion"] += (f"; a distributor's page read in PR 375 gives 100-240 V, which would "
                                                f"mean {alt:.1f} A at 120 V on a circuit of its own")
            row["note"] = (f"The other loads' typical draw is {B_typ:.0f} W; their rated sum, {B_A} A, is what the "
                           f"120 V check adds to a laser. cad/out/electrical.md gives {e['mains_A']} A for this state "
                           f"with every heater on ({e['held_mains_A']} A with the heaters held).")
            row["source"] = (src("control/power-budget.csv", "circuits A, B, C") + "; " +
                             src("control/README.md", "§3") + "; " +
                             src("cad/out/electrical.json", "state " + key) + "; " +
                             src("sourcing/power_120v_check.py", "amps_120(), budget()") + "; " +
                             src("day0/cb154-facility.md") + "; " + L["source"])
            row["status"] = "computed"
            out.append(row)
    cols = ["machine", "laser_id", "laser_group", "laser", "laser_power_W", "laser_mains", "laser_input_W",
            "laser_A_at_208_240V", "laser_A_at_120V", "laser_circuit", "other_120V_loads_typical_W",
            "other_120V_loads_max_W", "other_120V_loads_rated_A", "other_120V_loads_basis", "state_mains_A",
            "state_mains_A_heaters_held", "state_mains_basis", "fits_own_20A", "fits_own_30A",
            "fits_20A_shared_with_other_loads", "fits_30A_shared_with_other_loads", "fits_35A_shared_with_other_loads",
            "chiller_needed", "chiller_typical_W", "chiller_max_W", "chiller_max_A", "chiller_circuit",
            "circuits_120V", "circuits_208_240V", "circuits_needed", "new_work_in_cb154", "check_conclusion"]
    return write("power.csv", out, cols)


# ======================================================================================================================
# 7. risks.csv and 8. cards.csv
# ======================================================================================================================
def build_risks():
    cols = ["id", "risk", "affects", "configurations", "how_likely", "how_bad", "mitigation"]
    return write("risks.csv", RISKS, cols)


def build_cards():
    F = fast_track_module()
    _, res = F.costs()
    out = []
    lim, month = F.PO_LIMIT, F.CARD_MONTH

    def add(kind, item, amount=None, amount_high=None, rule="", needs="", note="", source="", status="computed"):
        r = dict(kind=kind, item=item)
        money_cols(r, "amount", amount)
        money_cols(r, "amount_high", amount_high)
        r.update(needs=needs, rule=rule, note=note, source=source, status=status)
        out.append(r)

    add("rule", "Card limit a purchase", lim, None, "at most $3,500 a purchase; no split purchases",
        "at or over it: a Workday requisition (purchase order)", "", CARD_RULES_SOURCE, "listed")
    add("rule", "Card limit a month", month[0], month[1], "$10,000 a month on a card ($20,000 on a department "
        "custodian's card)", "more: several cards, or two months", "", CARD_RULES_SOURCE, "listed")
    add("rule", "Purchase order wait", None, None,
        f"{PO_WAIT_WD[0]}-{PO_WAIT_WD[1]} working days before the order goes out", "",
        "BYU Capstone's page: 'ten days to two weeks PLUS shipping time'",
        src("orders/mock_orders.py", "PO_DAYS") + "; desktop-lpbf/robot-build/lead-times.md: Short answer", "listed")
    add("rule", "eBay on a BYU card", None, None, "not stated on BYU's public pages", "ask Purchasing on day 0",
        "otherwise a Workday requisition, turnaround not published", src("execution-plan.md", "§4.5; §1.4"), "estimate")
    names = {"FT0": "FT-0", "FT1": "FT-1T3", "FT1V": "FT-1V"}
    for opt, mid in names.items():
        for v, t in res[opt]["po_vendors"].items():
            add("vendor over the limit", f"{mid}: {v}", t, None, "one vendor's lines at the high prices, $3,500 or more",
                "purchase order", "the two stages on one order; buying the piston stage from Thorlabs "
                "(MTS50/M-Z8 + KDC101, $2,179.18) keeps both stage orders on cards" if "Zaber" in v else "",
                src("fast_track.py", f"costs()['{opt}']['po_vendors']"))
        c = res[opt]["card_total"]
        add("card total", f"{mid}: everything else, on cards (high prices)", c, None,
            f"{c / month[0]:.1f} x one card's $10,000 month; {c / month[1]:.1f} x a $20,000 custodian card",
            f"{math.ceil(c / month[0])} cards in one month, or fewer over two months", "",
            src("fast_track.py", f"costs()['{opt}']['card_total']"))
    M = mock_plan()
    byid = {x["id"]: x for x in M["L"]}
    for b in csv.DictReader(open(FT / "orders" / "out" / "boxes.csv")):
        ids = b["ids"].split()
        if b["channel"] == "PO" and all(i in byid for i in ids):
            lo, hi = sum(byid[i]["lo"] for i in ids), sum(byid[i]["hi"] for i in ids)
            note = ""
            if b["vendor"] == "McMaster":
                note = ("README.md §3.8 says McMaster's lines, about $3.7k-4.0k at the high end, 'fall naturally into "
                        "orders days apart'; the mock order schedule puts this one order on a PO because it alone "
                        f"reaches ${hi:,.0f} at the high prices (${lo:,.0f} at the low)")
            add("mock order on a PO", f"{b['vendor']}: {b['ids']} (first needed for {b['first_stage']})", lo, hi,
                "an order of $3,500 or more at the high prices", f"purchase order: requested {b['order_date']}, out "
                f"{b['out_date']}, in {b['arrival_date']} (late {b['arrival_late']})", note,
                src("orders/out/boxes.csv", "box " + b["n"]) + "; amounts: " + src("orders/mock_orders.py", "lines()"))
    # lasers and made-parts orders against the limit
    try:
        ls = pd.read_csv(HERE / "lasers.csv", dtype=str).fillna("")
        for _, r in ls.iterrows():
            kind = None
            if r["payment"].startswith("purchase order") and r["id"] != "L1new":
                kind, rule, needs = "laser over the limit", "$3,500 or more with freight", "purchase order"
            elif r["payment"].startswith("card if"):
                kind, rule, needs = "laser near the limit", "the range straddles $3,500", "card or purchase order"
            elif r["payment"].startswith("card:"):
                kind, rule, needs = "laser on a card", "under $3,500 with freight", "card"
            elif r["payment"].startswith("by quote") and r["representative"] == "True":
                add("laser by quote", f"{r['id']}: {r['short_name']}", None, None, "no price in the source",
                    "a quote first", r["price_note"], "lasers.csv (this folder): " + r["source"], r["status"])
            if kind:
                add(kind, f"{r['id']}: {r['short_name']}", float(r["price_with_freight_low"]),
                    float(r["price_with_freight_high"]), rule, needs, r["price_note"],
                    "lasers.csv (this folder): " + r["source"], r["status"])
        mp_ = pd.read_csv(HERE / "made_parts.csv", dtype=str).fillna("")
        for _, r in mp_.iterrows():
            add("made-parts route", f"route {r['route']}: {r['name']}",
                float(r["price_total"]) if r["price_total"] else None, None, "", r["payment"], "",
                "made_parts.csv (this folder): " + r["source"], r["status"])
    except FileNotFoundError:
        WARN.append("cards: lasers.csv or made_parts.csv not built yet; run those first")
    cols = ["kind", "item", "amount", "amount_r500", "amount_high", "amount_high_r500", "needs", "rule", "note"]
    return write("cards.csv", out, cols)


# ======================================================================================================================
BUILDERS = {"machines": build_machines, "lasers": build_lasers, "made_parts": build_made_parts,
            "process": build_process, "schedule": build_schedule, "power": build_power, "risks": build_risks,
            "cards": build_cards}


def main(argv):
    names = argv or list(BUILDERS)
    for n in names:
        BUILDERS[n]()
    for w in WARN:
        print("WARNING:", w)


if __name__ == "__main__":
    main(sys.argv[1:])
