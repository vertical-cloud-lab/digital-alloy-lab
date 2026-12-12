"""Powder: what is in hand for every configuration, what each one changes, and the 316L re-runs (PR 294, 2026-12-11).

Reads PR 355's hopper and spread DEM results, PR 266's spread DEM, the doser line's budget and the fast track's own
numbers; adds the hand calculations a configuration needs (the Ø25 sleeve's 30 mm outlet, 316L by density); and reads
the re-runs powder_rerun_dem.py made (analysis/out/configurations/powder/dem/*.json), when they exist.

    python powder_table.py          # writes powder/results.json and powder/powder_by_config.csv

Every record carries a status: "from repo" (a number another PR's script or write-up gives), "simulated" (a DEM or
MuJoCo run made for this comparison), "hand calculation" (arithmetic on repo numbers, shown in the note),
"estimate" (a design assumption) or "not modeled".
"""
from __future__ import annotations

import csv
import glob
import json
import math
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[1]
LPBF = FT.parent                                                    # desktop-lpbf
DEP = LPBF / "analysis" / "powder" / "deposit"
DEP_OUT = LPBF / "analysis" / "out" / "powder" / "deposit"
OUT = FT / "analysis" / "out" / "configurations" / "powder"
RERUN = OUT / "dem"

sys.path.insert(0, str(DEP))
os.environ.setdefault("DEPOSIT_WORK", "/tmp/cfg-powder/work/table")
import budget  # noqa: E402  (PR 355's budget.py: BEDS, per_stroke, from_run; it writes nothing when imported)
import dem  # noqa: E402

RHO_AL, RHO_SS = 2680.0, 7900.0          # kg/m3: dem.py; 316L as the coordinator's brief gives it
K_RHO = RHO_SS / RHO_AL                  # 2.948
BULK_AL = budget.RHO_BULK                # 1.40 g/cm3 (Kraner et al. 2020, budget.py)
BULK_SS = BULK_AL * K_RHO                # the same packing (0.52) at 316L's density: 4.13 g/cm3
D50 = dem.D50_V                          # 37 um
G = 9.81

S_DEPOSIT = "desktop-lpbf/powder-deposit.md"
S_BUDGET = "desktop-lpbf/analysis/out/powder/deposit/budget.json (budget.py)"
S_HOPPER = "desktop-lpbf/analysis/out/powder/deposit/hopper_%s.json (hopper_dem.py)"
S_SPREAD = "desktop-lpbf/analysis/out/powder/deposit/spread_%s.json (spread_dem.py)"
S_P266 = "desktop-lpbf/analysis/out/powder/%s.json (dem_spread.py, PR 266 / issue 260); desktop-lpbf/powder-spreading.md"
S_FT = "desktop-lpbf/fast-track/README.md"
S_CAD = "desktop-lpbf/fast-track/cad/README.md (FT-1T3 section)"
S_TB = "desktop-lpbf/tensile-bars.md %s (branch claude/issue-338-20261209-0337)"
S_PROC = "desktop-lpbf/fast-track/process/README.md"
S_CFG = "desktop-lpbf/fast-track/control/ftctl/config.py"
S_DOSER = "desktop-lpbf/doser-line.md; desktop-lpbf/analysis/doser-line/out/budget.md"
S_MOD = "desktop-lpbf/modules.md §3; desktop-lpbf/README.md §3.3"
S_ME = "fast-track/analysis/configurations/powder_table.py"
S_RERUN = "fast-track/analysis/configurations/powder_rerun_dem.py -> analysis/out/configurations/powder/dem/%s"

CONFIGS = ["FT-0", "FT-1-d40", "FT-1T3", "FT-1V", "FT-1-d25", "PR266"]
RECORDS: list[dict] = []


def rec(config, metric, value, unit, status, source, note=""):
    if isinstance(value, float):
        value = float(f"{value:.4g}")
    RECORDS.append(dict(config=config, metric=metric, value=value, unit=unit, status=status, source=source, note=note))


def jload(p):
    with open(p) as f:
        return json.load(f)


def bond(gamma_mj, rho, d=D50):
    """JKR pull-off 1.5 pi Gamma R* (R* = d/4) over the weight of one sphere: 9 Gamma / (4 rho g d^2)."""
    return 9 * gamma_mj * 1e-3 / (4 * rho * G * d ** 2)


# ----------------------------------------------------------------------------------------------- repo results
BUD = {r["name"]: r for r in jload(DEP_OUT / "budget.json")}
HOP = {os.path.basename(f)[7:-5]: jload(f) for f in glob.glob(str(DEP_OUT / "hopper_*.json"))}
HOP = {k: v for k, v in HOP.items() if isinstance(v, dict) and "discharge_rate_late_mg_mm_s" in v}
SPR = {os.path.basename(f)[7:-5]: jload(f) for f in glob.glob(str(DEP_OUT / "spread_*.json"))}
P266 = {os.path.basename(f)[:-5]: jload(f) for f in glob.glob(str(LPBF / "analysis" / "out" / "powder" / "g*.json"))}
MOTOR = jload(DEP_OUT / "motor3d.json")

T3_DRAWN, T3_PULSE, T3_PULSE3 = (BUD["T3 as drawn, 12 V, l = 6"], BUD["T3, 12 V, braked at 0.15 s, l = 6"],
                                 BUD["T3, 12 V, braked at 0.3 s, l = 6"])
D40_DRAWN, D40_PULSE = BUD["Ø40 as drawn, 12 V, l = 6"], BUD["Ø40, 12 V, braked at 0.15 s, l = 6"]
H_T3 = HOP["t3_12V_l6_t_end0.8_z_top0.007"]
H_T3_L4 = HOP["t3_12V_l4_t_end0.4_z_top0.007"]
H_T3_OFF = HOP["t3_off_l6_t_end0.4_z_top0.007"]
H_T3_OFF_G05 = HOP["t3_off_l6_t_end0.4_z_top0.007_gamma_w0.5"]
H_T3_G3 = HOP["t3_12V_l6_t_end0.4_z_top0.007_gamma_w3"]
H_T3_P15 = HOP["t3_12V_l6_t_end0.5_z_top0.007_t_off0.15"]
H_D40 = HOP["d40_12V_l6_t_end0.4_z_top0.007"]
H_D40_P15 = HOP["d40_12V_l6_t_end0.4_z_top0.007_t_off0.15"]

# the Ø25 sleeve: the Ø40's hopper with its outlet cut to 30 mm by an insert (ft_model.py D25["insert_w"]), on the
# Ø40's parks (ftctl PARKS) and over the Ø40's overflow slot. In memory only: budget.py is not edited.
budget.BEDS["d25"] = dict(slit=30.0, stroke=budget.BEDS["d40"]["stroke"], plate=math.pi / 4 * 24.8 ** 2, cup=None,
                          slot=budget.BEDS["d40"]["slot"], hopper=budget.BEDS["d40"]["hopper"], v=40.0)


def d25_from(h):
    """The Ø40 hopper's DEM rate per mm of slot, over the Ø25 sleeve's 30 mm outlet."""
    return budget.from_run(dict(h, hopper="d25"))


D25_DRAWN, D25_PULSE = d25_from(H_D40), d25_from(H_D40_P15)

BED = {"FT-1T3": "t3", "FT-1-d40": "d40", "FT-1V": "d40", "FT-1-d25": "d25"}
DRAWN = {"FT-1T3": T3_DRAWN, "FT-1-d40": D40_DRAWN, "FT-1V": D40_DRAWN, "FT-1-d25": D25_DRAWN}
PULSE = {"FT-1T3": T3_PULSE, "FT-1-d40": D40_PULSE, "FT-1V": D40_PULSE, "FT-1-d25": D25_PULSE}
SMALLEST = {"FT-1T3": (164.0, "three sub-size E8 bars, 11 mm build: 152 g dosed at 1.8x plus leveling and heel", "§10.2"),
            "FT-1-d40": (36.0, "10 mm build of density cubes at 1.8x, plus 0.5 mm of leveling doses and the heel", "§10.6"),
            "FT-1V": (36.0, "the Ø40 bed's load: FT-1V keeps the Ø40 (10 mm build of density cubes)", "§10.6"),
            "FT-1-d25": (15.0, "10 mm build of density cubes on the Ø24.8 plate, outlet cut to 30 mm", "§10.6")}
BUILD_MM = {"FT-1T3": 11.0, "FT-1-d40": 10.0, "FT-1V": 10.0, "FT-1-d25": 10.0}
STAGE = {"FT-1T3": "Zaber X-LSM150B-E03 (152.4 mm; 140.5 mm used)", "FT-1-d40": "Zaber X-LSM150B-E03 in the box "
         "(66.6 mm between the Ø40's parks; the X-LSM100B before 2026-12-09)", "FT-1V": "Zaber X-LSM100B-E03 (101.6 mm; "
         "66.6 mm used) in the vacuum cube", "FT-1-d25": "the Ø40's stage and parks"}


def from_repo():
    # ---------------------------------------------------------------- recoater type
    rec("FT-0", "recoater_type", "hand-pushed 48 x 12 x 30 mm ground spreader bar on shims; no hopper, no stage", "text",
        "from repo", S_FT + " short answer; fast-track/parts.csv M4", "single tracks and single-layer pads only")
    rec("FT-1-d40", "recoater_type", "vibrated V hopper MK-08 (a 1.5 mm slit with its lips 1.0 mm above the powder plane "
        "since issue 413, dosed parked; until then a 3.0 mm slot with its lips 2.0 mm up; 46 mm blade) with a 3 mm "
        "silicone cord 12 mm behind the slit", "text", "from repo",
        S_FT + " §3.3; " + S_DEPOSIT + " §4", STAGE["FT-1-d40"])
    rec("FT-1T3", "recoater_type", "vibrated V hopper MK-28 (30 x 57 x 95 mm, 1.5 mm slit 55.4 mm long, lips 1.0 mm above "
        "the powder plane) with a 3 mm silicone cord 17 mm behind the slit, 57 mm", "text", "from repo",
        S_CAD + "; " + S_DEPOSIT + " §4", STAGE["FT-1T3"])
    rec("FT-1V", "recoater_type", "the Ø40's hopper MK-08 and cord, as FT-1-d40", "text", "from repo",
        S_FT + " §FT-1T3 and §3.3", STAGE["FT-1V"])
    rec("FT-1-d25", "recoater_type", "the Ø40's hopper MK-08 with a 30 mm insert in its outlet, and its cord", "text",
        "from repo", S_FT + " §FT-1T3; fast-track/cad/ft_model.py D25", "a Ø25 sleeve in the Ø40 well, Ø24.8 plate")
    rec("PR266", "recoater_type", "S / M / L wedge reservoirs with shutters over a fluted metering roller and a chute "
        "ending 37 mm above the floor; HSS wide-nose blade (cord and carbon-fiber brush as swap-ins) on a servo ball screw",
        "text", "from repo", S_MOD + "; " + S_DEPOSIT + " §9", "the roller's flutes are not drawn")

    # ---------------------------------------------------------------- hopper volume, capacity, smallest load
    for cfg, vol, src, note in (
            ("FT-1T3", 125.0, S_CAD, "30 x 57 x 95 mm hollow V"),
            ("FT-1-d40", 30.0, S_FT + " §3.3", "20 x 46 mm hopper"),
            ("FT-1V", 30.0, S_FT + " §3.3", "the Ø40's hopper"),
            ("FT-1-d25", 30.0, S_FT + " §FT-1T3", "the Ø40's hopper; the insert's own volume is not in the repo")):
        rec(cfg, "hopper_volume", vol, "cm3", "from repo", src, note)
        rec(cfg, "hopper_capacity_alsi10mg", vol * BULK_AL, "g", "from repo" if cfg != "FT-1-d25" else "hand calculation",
            S_DEPOSIT + " §6 (budget.py)", f"{vol:g} cm3 at the apparent density 1.40 g/cm3 (Kraner et al. 2020)")
        rec(cfg, "hopper_capacity_316l", vol * BULK_SS, "g", "hand calculation", S_ME,
            f"the same volume at the same packing (0.52): {BULK_SS:.2f} g/cm3 x {vol:g} cm3")
    rec("FT-0", "hopper_volume", None, "cm3", "not modeled", S_FT, "no hopper: the operator puts a heap in front of the bar")
    rec("PR266", "hopper_volume", "38 / 97 / 233", "cm3 (S / M / L reservoirs)", "from repo", S_MOD,
        "80 % fills of 41 / 104 / 250 g of AlSi10Mg (" + S_TB % "§10.6" + ")")
    for cfg, (g, note, sec) in SMALLEST.items():
        rec(cfg, "smallest_load_alsi10mg", g, "g", "from repo", S_TB % sec, note)
        cap = budget.BEDS[BED[cfg]]["hopper"] * BULK_AL
        rec(cfg, "smallest_load_share_of_hopper", g / cap, "fraction", "hand calculation", S_ME,
            f"{g:g} g of the hopper's {cap:.0f} g")
        rec(cfg, "smallest_load_316l", g * K_RHO, "g", "hand calculation", S_ME,
            f"the same powder volume in 316L: x {K_RHO:.3f} (7,900 / 2,680 kg/m3)")
    rec("FT-0", "smallest_load_alsi10mg", None, "g", "not modeled", S_FT,
        "no build: one 40 um layer on the Ø39.8 plate is 0.067 g at 0.5 packing; the heap is the operator's scoop")
    rec("PR266", "smallest_load_alsi10mg", "26 / 70 / 138", "g (S25 / M50 / L75, 10 mm build)", "from repo",
        S_TB % "§10.6", "three-bar module B3: 187 g")

    # ---------------------------------------------------------------- layer mass, dose per stroke, dose factor
    for cfg in BED:
        dr, pu, b = DRAWN[cfg], PULSE[cfg], budget.BEDS[BED[cfg]]
        st = "from repo" if cfg != "FT-1-d25" else "hand calculation"
        src = S_BUDGET if cfg != "FT-1-d25" else S_ME + " with budget.py and " + S_HOPPER % "d40_12V_l6_t_end0.4_z_top0.007"
        d25 = "" if cfg != "FT-1-d25" else " The Ø40 hopper's DEM rate per mm of slot over the 30 mm outlet."
        rec(cfg, "layer_mass_40um", dr["layer_g"], "g", st, src, "40 um over the plate at 0.5 packing, AlSi10Mg")
        rec(cfg, "slit_length", b["slit"], "mm", "from repo" if cfg != "FT-1-d25" else "from repo",
            "desktop-lpbf/analysis/powder/deposit/budget.py BEDS" if cfg != "FT-1-d25" else "fast-track/cad/ft_model.py D25",
            "inside the end walls" if cfg != "FT-1-d25" else "the outlet cut to 30 mm by the insert")
        rec(cfg, "stroke", b["stroke"], "mm", "from repo", "desktop-lpbf/analysis/powder/deposit/budget.py BEDS; " + S_CFG,
            "park to park, spread at 40 mm/s")
        rec(cfg, "dose_per_stroke_as_drawn", dr["out_g"], "g", st, src,
            "vibrator on for the whole stroke at 12 V (before the pulse): the bed drags a sheet as thick as the lip gap "
            "out of the slit; the DEM's late rate held for the whole stroke." + d25)
        rec(cfg, "dose_factor_as_drawn", dr["dose_factor"], "x layer", st, src, "dose per stroke over the 40 um layer's mass")
        rec(cfg, "discharge_rate_as_drawn", (H_T3 if BED[cfg] == "t3" else H_D40)["discharge_rate_late_mg_mm_s"],
            "mg per mm of slit per s", "from repo",
            S_HOPPER % ("t3_12V_l6_t_end0.8_z_top0.007" if BED[cfg] == "t3" else "d40_12V_l6_t_end0.4_z_top0.007"),
            "at 40 mm/s, base lot (work of adhesion 1 mJ/m2), coarse grain l = 6")
        leak = BED[cfg] != "t3"
        rec(cfg, "dose_per_stroke_pulsed", pu["out_g"], "g", st, src,
            "vibrator braked 0.15 s after switching on (ftctl's dose_s since PR 363). "
            + ("The 3.0 mm slot does not arch: it keeps leaking at 78 mg/mm/s, so the pulse does not set the dose."
               if leak else "The 1.5 mm slit arches after the brake and nothing more comes out.") + d25)
        rec(cfg, "dose_factor_pulsed", pu["dose_factor"], "x layer", st, src, "")
        h = H_D40_P15 if leak else H_T3_P15
        rec(cfg, "leak_after_stop", h["discharge_rate_late_mg_mm_s"], "mg per mm of slit per s", "from repo",
            S_HOPPER % ("d40_12V_l6_t_end0.4_z_top0.007_t_off0.15" if leak else "t3_12V_l6_t_end0.5_z_top0.007_t_off0.15"),
            "late rate (last 0.1 s) after the brake at 0.15 s, base lot. "
            + ("Needs a shutter under the slot or a slot near 1.5 mm." if leak else
               "A free-flowing lot (0.5 mJ/m2) does not arch: motor off, it leaks at %.0f mg/mm/s after ~0.2 s."
               % H_T3_OFF_G05["discharge_rate_late_mg_mm_s"]))
    rec("FT-0", "dose_per_stroke_as_drawn", None, "g", "not modeled", S_FT, "dosed by hand")
    rec("PR266", "dose_factor_as_drawn", 1.8, "x layer", "estimate", "desktop-lpbf/budgets.py; " + S_MOD,
        "the design's dose factor, metered by the fluted roller in turns per powder; the roller's flutes are not drawn, "
        "so its dose and evenness are not modeled (" + S_DEPOSIT + " §9)")
    rec("PR266", "layer_mass_30um", "0.020 / 0.081 / 0.181", "g (S25 / M50 / L75)", "from repo", S_DOSER,
        "30 um at 0.5 packing; at 40 um 0.027 / 0.107 / 0.242 g")

    # ---------------------------------------------------------------- is the deposit an even line?
    for cfg in ("FT-1T3",):
        rec(cfg, "deposit_even_line", "yes: an even sheet, no gaps", "text", "from repo", S_DEPOSIT + " §4",
            "as drawn at 12 V the bed drags out a sheet 0.91 mm high, 0.98 mg/mm2; it starts 8 mm before the plate")
        for mm_, cv in ((1, 15), (2, 8), (4, 4)):
            rec(cfg, f"sheet_mass_cv_per_{mm_}mm", cv, "%", "from repo", S_DEPOSIT + " §4",
                "CV of the sheet's mass per mm of travel; most of it is the counting noise of ~90 coarse grains a bin")
        rec(cfg, "sheet_top", H_T3["sheet_top_mm"], "mm", "from repo", S_HOPPER % "t3_12V_l6_t_end0.8_z_top0.007", "lips 1.0 mm up")
        rec(cfg, "dose_change_quarter_full", 5, "%", "from repo", S_DEPOSIT + " §4", "41.5 against 39.4 mg/mm/s, a quarter against half full")
        rec(cfg, "dose_range_across_lots", "23 to 40", "mg per mm per s (3 to 0.5 mJ/m2)", "from repo", S_DEPOSIT + " §4",
            "the lot or the day's humidity moves the dose by up to ~2x")
    for cfg in ("FT-1-d40", "FT-1V", "FT-1-d25"):
        rec(cfg, "deposit_even_line", "a sheet twice as thick (1.9 mm), and the slot does not shut", "text", "from repo",
            S_DEPOSIT + " §4", "the lip gap (2.0 mm) sets the sheet; the sheet's CV was not reported for the Ø40 run")
        rec(cfg, "sheet_top", H_D40["sheet_top_mm"], "mm", "from repo", S_HOPPER % "d40_12V_l6_t_end0.4_z_top0.007", "lips 2.0 mm up")
    rec("FT-0", "deposit_even_line", None, "text", "not modeled", S_FT, "a hand-laid heap")
    rec("PR266", "deposit_even_line", None, "text", "not modeled", S_DEPOSIT + " §9",
        "the fluted roller is not drawn; its line falls 37 mm as a 9 mm curtain. Nearest run: FT-1's slit raised 8 mm "
        "pours 146 mg/mm/s once shaken")

    # ---------------------------------------------------------------- layer quality (spread DEM at real particle size)
    cord, cord12, hss, cordE5 = SPR["cord_g40"], SPR["cord_g40_12V"], SPR["hss_g40"], SPR["cord_g40_E5"]
    for cfg in ("FT-1T3", "FT-1-d40", "FT-1V", "FT-1-d25"):
        for key, r, lab in (("still_cord", cord, "the cord still (the pulse: motor off before the cord reaches the plate)"),
                            ("cord_shaken_12V", cord12, "the cord shaken at 12 V (vibrator on all stroke, T3's motion mid slit)")):
            if key == "cord_shaken_12V" and cfg != "FT-1T3":
                continue
            src = S_SPREAD % r["case"]
            note = f"{lab}; 40 um gap, 40 mm/s, base lot (1 mJ/m2), 0.4 mm strip, E 1 MPa"
            rec(cfg, f"layer_packing_{key}", r["packing_in_gap"], "fraction", "from repo", src, note)
            rec(cfg, f"layer_coverage_{key}", 100 * r["coverage"], "%", "from repo", src, note)
            rec(cfg, f"layer_holes_gt_d50_{key}", 100 * r["empty_D50"], "%", "from repo", src, note)
            rec(cfg, f"layer_sa_{key}", r["Sa_um"], "um", "from repo", src, note)
            rec(cfg, f"layer_solid_laid_{key}", r["solid_equiv_um"], "um", "from repo", src, note)
        rec(cfg, "spread_speed", 40.0, "mm/s", "from repo", S_CFG, "spread_speed; the DEM's blade speed too")
    src = S_SPREAD % "hss_g40"
    note = "PR 266's HSS wide-nose blade in PR 355's strip: 40 um gap, 40 mm/s, base lot (1 mJ/m2)"
    rec("PR266", "layer_packing_hss_blade", hss["packing_in_gap"], "fraction", "from repo", src, note)
    rec("PR266", "layer_coverage_hss_blade", 100 * hss["coverage"], "%", "from repo", src, note)
    rec("PR266", "layer_holes_gt_d50_hss_blade", 100 * hss["empty_D50"], "%", "from repo", src, note)
    rec("PR266", "layer_sa_hss_blade", hss["Sa_um"], "um", "from repo", src, note)
    for case, lab in (("g100_v50_low", "100 um gap, 50 mm/s, 0.2 mJ/m2"), ("g100_v50_high", "100 um gap, 50 mm/s, 1.0 mJ/m2"),
                      ("g60_v50_low", "60 um gap, 50 mm/s, 0.2 mJ/m2"), ("g60_v50_high", "60 um gap, 50 mm/s, 1.0 mJ/m2")):
        r = P266[case]
        rec("PR266", f"layer_packing_{case}", r["packing_fraction"], "fraction", "from repo", S_P266 % case,
            f"HSS blade, LIGGGHTS, {lab}; coverage {100 * r['coverage']:.0f} %, holes wider than D50 "
            f"{100 * r['empty_patch_fraction_D50']:.0f} %, Sa {r['Sa_um']:.0f} um")
    rec("PR266", "spread_speed", 50.0, "mm/s", "from repo", "desktop-lpbf/powder-spreading.md (recommended settings)",
        "25 mm/s for a new powder; the axis does 20-100 mm/s")
    for m in ("layer_packing_still_cord", "layer_coverage_still_cord"):
        rec("FT-0", m, None, "", "not modeled", S_FT,
            "a rigid ground bar pushed by hand: neither its speed nor its gap is steady. Nearest runs: the HSS blade "
            "(packing %.2f, %.0f %% covered) and the still cord (%.2f, %.0f %%) at 40 um and a steady 40 mm/s"
            % (hss["packing_in_gap"], 100 * hss["coverage"], cord["packing_in_gap"], 100 * cord["coverage"]))

    # ---------------------------------------------------------------- strokes per fill, overflow, recoat time
    for cfg in BED:
        dr, pu, b = DRAWN[cfg], PULSE[cfg], budget.BEDS[BED[cfg]]
        st = "from repo" if cfg != "FT-1-d25" else "hand calculation"
        src = S_BUDGET if cfg != "FT-1-d25" else S_ME + " with budget.py"
        cap = b["hopper"] * BULK_AL
        load = SMALLEST[cfg][0]
        rec(cfg, "strokes_per_full_hopper_as_drawn", dr["layers_per_hopper"], "strokes", st, src, f"{cap:.0f} g over the dose per stroke")
        rec(cfg, "strokes_per_full_hopper_pulsed", pu["layers_per_hopper"], "strokes", st, src,
            "" if BED[cfg] == "t3" else "leaking: the pulse does not hold the Ø40's slot shut")
        rec(cfg, "strokes_per_smallest_load_as_drawn", load / dr["out_g"], "strokes", "hand calculation", S_ME,
            f"{load:g} g / {dr['out_g']:.2f} g")
        rec(cfg, "strokes_per_smallest_load_pulsed", load / pu["out_g"], "strokes", "hand calculation", S_ME,
            f"{load:g} g / {pu['out_g']:.2f} g")
        for um in (30, 40):
            rec(cfg, f"layers_needed_{um}um", BUILD_MM[cfg] / (um * 1e-3), "layers", "hand calculation", S_ME,
                f"{BUILD_MM[cfg]:g} mm build at {um} um" + (" (ftctl's layer_mm and the process plan)" if um == 30 else
                                                             " (powder-deposit.md's layer)"))
        rec(cfg, "overflow_per_layer_as_drawn", dr["overflow_cm3"], "cm3", st, src, f"{dr['overflow_g']:.2f} g at 1.40 g/cm3")
        rec(cfg, "overflow_per_layer_pulsed", pu["overflow_cm3"], "cm3", st, src, f"{pu['overflow_g']:.2f} g")
        rec(cfg, "overflow_capacity", dr["cup_and_slot_cm3"], "cm3", "from repo",
            "desktop-lpbf/analysis/powder/deposit/budget.py BEDS", "cup and slot (T3) or slot (Ø40)")
        rec(cfg, "layers_to_fill_overflow_as_drawn", dr["layers_to_fill_cup"], "layers", st, src, "")
        rec(cfg, "layers_to_fill_overflow_pulsed", pu["layers_to_fill_cup"], "layers", st, src, "")
    rec("FT-1T3", "recoat_time_per_layer", 5.6, "s", "from repo", S_PROC + " (FT-1T3 build)",
        "X-LSM150B, 140.5 mm stroke: spread at 40 mm/s, return at 104 mm/s, plate step and overhead")
    for cfg in ("FT-1-d40", "FT-1V", "FT-1-d25"):
        rec(cfg, "recoat_time_per_layer", 3.07, "s", "from repo", S_PROC + " (recoat inputs)",
            "66.6 mm between the Ø40's parks: spread 1.70 s at 40 mm/s, return 0.74 s, at 1,000 mm/s2 (3.51 s at 250 mm/s2)")
    rec("FT-0", "recoat_time_per_layer", None, "s", "not modeled", S_FT, "by hand, door open between layers")
    rec("PR266", "recoat_time_per_layer", 2.0, "s (spread stroke only)", "from repo", "desktop-lpbf/powder-spreading.md",
        "a 100 mm stroke at 50 mm/s; the return and the roller's dose are not timed in the repo")
    rec("PR266", "overflow_per_layer_as_drawn", None, "cm3", "estimate", "desktop-lpbf/budgets.py",
        "at the 1.8 design dose the overflow is at most 0.8 of a layer's powder (0.016 / 0.065 / 0.145 g at 30 um)")

    # ---------------------------------------------------------------- the doser line (FT-1T3's planned upgrade)
    rec("FT-1T3", "option_doser_line_dose_per_layer", 0.681, "g", "from repo", S_DOSER,
        "13.1 mg/mm over 52 mm at a dose of 1.3 x the steady need, weighed before and after each line (~1 %)")
    rec("FT-1T3", "option_doser_line_time_per_line", 2.6, "s", "from repo", S_DOSER, "line tube at 120 rpm, 20 mm/s")
    rec("FT-1T3", "option_doser_line_cv_rig_tube_5mm", 31, "%", "from repo", "desktop-lpbf/doser-line.md short answer",
        "the rig's tube; the smaller line tube is even to the DEM's counting noise at 1-10 mm once it runs")

    # ---------------------------------------------------------------- fidelity checks the original runs made
    rec("FT-1T3", "check_coarse_grain_l6_vs_l4", H_T3["discharge_rate_late_mg_mm_s"] / H_T3_L4["discharge_rate_late_mg_mm_s"],
        "ratio of late rates", "from repo", S_DEPOSIT + " §7",
        "%.1f against %.1f mg/mm/s; sheet 0.98 against 1.06 mg/mm2: within 8 %%"
        % (H_T3["discharge_rate_late_mg_mm_s"], H_T3_L4["discharge_rate_late_mg_mm_s"]))
    rec("FT-1T3", "check_spread_modulus_5_vs_1MPa", cordE5["packing_in_gap"] / cord["packing_in_gap"], "ratio of packing",
        "from repo", S_DEPOSIT + " §7", "coverage %.0f against %.0f %%; the 5 MPa run's time step is 2.2x smaller"
        % (100 * cordE5["coverage"], 100 * cord["coverage"]))


# ----------------------------------------------------------------------------------------------- 316L by hand
def scaling_316l():
    bo_al, bo_ss = bond(1.0, RHO_AL), bond(1.0, RHO_SS)
    for cfg in CONFIGS:
        rec(cfg, "bond_number_alsi10mg", bo_al, "pull-off / weight, D50 37 um, 1 mJ/m2", "hand calculation", S_ME,
            "9 Gamma / (4 rho g d^2) for JKR pull-off 1.5 pi Gamma R*")
        rec(cfg, "bond_number_316l", bo_ss, "pull-off / weight, D50 37 um, 1 mJ/m2", "hand calculation", S_ME,
            f"x {1 / K_RHO:.3f}: at the same work of adhesion 316L is as cohesive for its weight as AlSi10Mg at "
            f"{1 / K_RHO:.2f} mJ/m2, below the free-flowing lot (0.5) that leaked with the motor off")
    for cfg in BED:
        dr, pu = DRAWN[cfg], PULSE[cfg]
        rec(cfg, "dose_per_stroke_as_drawn_316l_scaled", dr["out_g"] * K_RHO, "g", "hand calculation", S_ME,
            f"the sheet is as thick as the lip gap whatever the powder, so its mass goes as the density: x {K_RHO:.3f}; "
            "the layer's mass does too, so the dose factor stays %.0fx" % dr["dose_factor"])
        rec(cfg, "layer_mass_40um_316l", dr["layer_g"] * K_RHO, "g", "hand calculation", S_ME, "0.5 packing at 7,900 kg/m3")
    rec("FT-1T3", "free_discharge_rate_slot_316l_scaled", HOP["t3_12V_l6_t_end0.3_z_lip0.008_z_top0.014"]
        ["discharge_rate_late_mg_mm_s"] * K_RHO, "mg per mm of slit per s", "hand calculation", S_ME,
        "Beverloo for a slot, rho_b sqrt(g) (b - 1.5 d)^1.5 per unit length: mass rate goes as the bulk density, "
        "the volume rate does not change (146 mg/mm/s for AlSi10Mg with the slit raised 8 mm)")


# ----------------------------------------------------------------------------------------------- issue 413
S_413 = "fast-track/analysis/configurations/powder_slit_dem.py (issue 413) -> analysis/out/configurations/powder/dem/%s"
PARKED = {   # cfg: (bed, pulse s (control config.py DOSE_S), outlet mm (budget.py's slit), plate mm, full load g)
    "FT-1-d40": ("d40", 0.11, 44.42, 39.8, 42.0), "FT-1V": ("d40", 0.11, 44.42, 39.8, 42.0),
    "FT-1-d25": ("d25", 0.06, 30.0, 24.8, 15.0)}
STROKE_S = 1.70 + 0.74       # the Ø40's 66.6 mm spread at 40 mm/s and return at 104 mm/s, at 1,000 mm/s2 (process/)


def parked(h, name):
    """issue 413: the Ø40 hopper re-cut to a 1.5 mm slit with its lips 1.0 mm up (MK-08), dosed parked: a pulse at the
    left park, the brake, 0.24 s for the slit to choke, then the stroke with the vibrator off. One DEM run per lot,
    read through powder_slit_dem.dose_budget at each bed's pulse, outlet and plate."""
    import powder_slit_dem as PSD  # noqa: PLC0415
    lab = h["material_label"]
    k = h["rho_kg_m3"] / RHO_AL
    ph = h["phases"]
    src = S_413 % name
    if ph.get("t_pulse_s") is None:             # case d40_off: the vibrator off throughout, the stroke alone
        for cfg, (bed, pulse, outlet, plate, load_al) in PARKED.items():
            a = PSD.stroke_alone(h, outlet, plate, STROKE_S, layer_um=30.0)
            rec(cfg, f"nopulse_{lab}_per_stroke", a["per_stroke_g"], "g", "simulated", src,
                f"a stroke with no pulse, vibrator off throughout (the bench calibration's zero-pulse strokes): "
                f"{a['parked_g']:.3f} g run out with the hopper parked and still ({ph['t_stage_s']:g} s; "
                f"{a['parked_still_rate_mg_mm_s']:.2f} mg/mm/s just before the stage starts), which the stroke drags "
                f"off, plus {a['stroke_g']:.3f} g from the stroke (the DEM's {ph['t_end_s'] - ph['t_stage_s']:.2f} s "
                f"of it, then its last rate, {a['stroke_rate_mg_mm_s']:.2f} mg/mm/s, over the rest of the stroke and "
                f"the return); over the {outlet:g} mm outlet")
            rec(cfg, f"nopulse_{lab}_layers_30um", a["layers"], "x layer", "simulated", src,
                f"over one 30 um layer ({a['layer_g']:.3f} g); over 0.5 means the lot runs free: the pulse can't set "
                "its dose and the shutter is needed")
            rec(cfg, f"nopulse_{lab}_layers_to_fill_overflow", a["layers_to_fill_overflow"], "layers", "simulated",
                src, "the Ø40's 12.3 cm3 overflow slot (budget.py) over all but one layer's worth a stroke, at "
                f"{1.40 * k:.2f} g/cm3")
        return
    lot = (f"rho {h['rho_kg_m3']:.0f} kg/m3, D50 {h['d50_um']:.0f} um (PSD x {h['psd_scale']:g}), Bond number "
           f"{bond(h['gamma_w'], h['rho_kg_m3'], h['d50_um'] * 1e-6):.0f}, l = {h['l']:g}, dt {h['dt_s']:.3g} s, "
           f"{h['wall_min']:.0f} min on one core")
    for cfg, (bed, pulse, outlet, plate, load_al) in PARKED.items():
        full = load_al * k
        d = PSD.dose_budget(h, pulse, outlet, plate, full, STROKE_S, layer_um=30.0)
        d40 = PSD.layer_g(h["rho_kg_m3"], plate, 40.0)
        how = (f"{pulse:g} s pulse parked, braked, the stroke {ph['t_stage_s'] - ph['t_pulse_s']:.2f} s after the brake "
               f"with the vibrator off; over the {outlet:g} mm outlet" + ("" if pulse == ph["t_pulse_s"] else
               f"; read off the {ph['t_pulse_s']:g} s run's curve at {pulse:g} s (estimate)") + f". {lot}")
        rec(cfg, f"parked_{lab}_dose_per_stroke", d["dose_g"], "g", "simulated", src,
            "out of the V from the pulse to the stage's start: " + how)
        rec(cfg, f"parked_{lab}_leak_per_stroke", d["leak_g"], "g", "simulated", src,
            f"through the stroke and the return with the vibrator off ({STROKE_S:.2f} s): the DEM's "
            f"{ph['t_end_s'] - ph['t_stage_s']:.2f} s of the stroke, then its last 0.1 s's rate "
            f"({d['stroke_rate_mg_mm_s']:.2f} mg/mm/s, clipped at 0) for the rest")
        rec(cfg, f"parked_{lab}_dose_factor_30um", d["layers"], "x layer", "simulated", src,
            f"dose and leak over one 30 um layer ({d['layer_g']:.3f} g at 0.5 packing)")
        rec(cfg, f"parked_{lab}_dose_factor_40um", d["per_stroke_g"] / d40, "x layer", "simulated", src,
            f"over one 40 um layer ({d40:.3f} g)")
        rec(cfg, f"parked_{lab}_strokes_per_full_hopper", d["strokes_per_fill"], "strokes", "simulated", src,
            f"{full:.0f} g ({load_al:g} g of AlSi10Mg by volume) over dose + leak")
        rec(cfg, f"parked_{lab}_refills_per_build", "%d-%d" % tuple(d["refills"]), "refills", "simulated", src,
            "250-333 layers at 30 um, after the first fill")
        rec(cfg, f"parked_{lab}_fill_dribble", d["fill_dribble_g"], "g", "simulated", src,
            "what ran out while the fill settled, before the first pulse (once a fill, not a stroke)")
        rec(cfg, f"parked_{lab}_layers_to_fill_overflow", d["layers_to_fill_overflow"], "layers", "simulated", src,
            "the Ø40's 12.3 cm3 overflow slot (budget.py; the Ø25 sleeve's too) over all but one layer's worth a "
            f"stroke, at {1.40 * k:.2f} g/cm3")
        if lab == "AlSi10Mg":
            rec(cfg, "dose_per_stroke_parked", d["per_stroke_g"], "g", "simulated", src,
                "base lot, dose + leak: " + how)
            rec(cfg, "dose_factor_parked", d["per_stroke_g"] / d40, "x layer", "simulated", src,
                f"over one 40 um layer, as the other dose factors ({d['layers']:.1f} x a 30 um layer)")
            rec(cfg, "strokes_per_full_hopper_parked", d["strokes_per_fill"], "strokes", "simulated", src,
                f"{full:.0f} g over dose + leak")
            rec(cfg, "layers_to_fill_overflow_parked", d["layers_to_fill_overflow"], "layers", "simulated", src,
                "base lot, 30 um layers: the 12.3 cm3 overflow slot over all but one layer's worth a stroke")
        if lab == "316L":
            rec(cfg, "dose_per_stroke_316l_parked", d["per_stroke_g"], "g", "simulated", src,
                f"at the AlSi10Mg lot's pulse ({pulse:g} s): {d['layers']:.1f} x a 30 um 316L layer; "
                "the bench calibration sets a shorter pulse for it")


# ----------------------------------------------------------------------------------------------- the re-runs
def rerun_budget(h):
    """PR 355's budget for a 316L run: budget.py with the density and the bulk density changed in memory."""
    rho0, bulk0 = dem.RHO, budget.RHO_BULK
    try:
        dem.RHO, budget.RHO_BULK = h["rho_kg_m3"], BULK_AL * h["rho_kg_m3"] / RHO_AL
        return budget.from_run(h)
    finally:
        dem.RHO, budget.RHO_BULK = rho0, bulk0


def reruns():
    meta = {}
    files = sorted(glob.glob(str(RERUN / "*.json")))
    for f in files:
        h = jload(f)
        name = os.path.basename(f)
        src = S_RERUN % name
        if name.startswith("hopper_") and h.get("hopper") == "d40" and h.get("phases"):    # issue 413: parked dosing
            parked(h, name)
            meta[name] = dict(n0=h.get("n0"), n_final=h.get("n_final"), dt_s=h.get("dt_s"), wall_min=h.get("wall_min"),
                              seeds=h.get("seeds"), rc=h.get("lammps_returncode"), lot=h.get("material_label"))
            continue
        if name.startswith("hopper_"):
            k = h["rho_kg_m3"] / RHO_AL
            lab = h["material_label"]
            motor = "motor off" if h["volts"] is None else "%g V" % h["volts"]
            if h.get("t_off") is not None:
                motor += ", braked at %g s" % h["t_off"]
            key = f"{lab}_{'off' if h['volts'] is None else '%gV' % h['volts']}" + \
                  (f"_braked{h['t_off']:g}" if h.get("t_off") is not None else "") + \
                  (f"_G{h['gamma_w']:g}" if abs(h["gamma_w"] - 1.0) > 1e-9 else "") + f"_l{h['l']:g}"
            note = (f"T3 hopper slice, rho {h['rho_kg_m3']:.0f} kg/m3, work of adhesion {h['gamma_w']:g} mJ/m2, {motor}, "
                    f"l = {h['l']:g}, {h['t_end']:.2f} s, travel {h['travel_mm']:.1f} mm, dt {h['dt_s']:.3g} s"
                    f" (x{h['dt_scale']:g}), {h['wall_min']:.1f} min on one core")
            b = rerun_budget(h)
            rec("FT-1T3", f"rerun_{key}_late_rate", h["discharge_rate_late_mg_mm_s"], "mg per mm of slit per s", "simulated", src, note)
            rec("FT-1T3", f"rerun_{key}_late_rate_alsi_equivalent", h["discharge_rate_late_mg_mm_s"] / k,
                "mg per mm per s, divided by the density ratio", "simulated", src,
                "the same volume of AlSi10Mg; compare with PR 355's rate for the same motor schedule")
            rec("FT-1T3", f"rerun_{key}_out_of_slit", h["discharged_mg_per_mm"], "mg per mm of slit", "simulated", src, note)
            rec("FT-1T3", f"rerun_{key}_sheet_top", h.get("sheet_top_mm"), "mm", "simulated", src, note)
            rec("FT-1T3", f"rerun_{key}_dose_per_stroke", b["out_g"], "g", "simulated", src,
                f"budget.py's rule ({b['basis']}) with 316L's density; layer {b['layer_g']:.2f} g")
            rec("FT-1T3", f"rerun_{key}_dose_factor", b["dose_factor"], "x layer", "simulated", src, b["basis"])
            rec("FT-1T3", f"rerun_{key}_strokes_per_full_hopper", b["layers_per_hopper"], "strokes", "simulated", src,
                "125 cm3 at the same packing")
            meta[name] = dict(n0=h.get("n0"), n_final=h.get("n_final"), dt_s=h.get("dt_s"), dt_scale=h.get("dt_scale"),
                              wall_min=h.get("wall_min"), seeds=h.get("seeds"), rc=h.get("lammps_returncode"))
        elif name.startswith("spread_"):
            lab = h["material_label"]
            key = f"{lab}_{h['case'].replace('__', '_').replace('=', '')}"
            note = (f"{h['tool']} at a {h['gap_um']:.0f} um gap, {h.get('blade_speed_mm_s', 40):g} mm/s, rho {h['rho_kg_m3']:.0f} kg/m3, "
                    f"work of adhesion {h['gamma_w']:g} mJ/m2, E {h['E'] / 1e6:g} MPa, {h['n_powder']} particles at real size, "
                    f"dt {h['dt_s']:.3g} s (x{h['dt_scale']:g}), {h['wall_min']:.1f} min on one core")
            for cfg in ("FT-1T3", "FT-1-d40", "FT-1V", "FT-1-d25"):
                rec(cfg, f"rerun_{key}_layer_packing", h["packing_in_gap"], "fraction", "simulated", src, note)
                rec(cfg, f"rerun_{key}_layer_coverage", 100 * h["coverage"], "%", "simulated", src, note)
                rec(cfg, f"rerun_{key}_layer_holes_gt_d50", 100 * h["empty_D50"], "%", "simulated", src, note)
                rec(cfg, f"rerun_{key}_layer_sa", h["Sa_um"], "um", "simulated", src, note)
                rec(cfg, f"rerun_{key}_layer_solid_laid", h["solid_equiv_um"], "um", "simulated", src, note)
                rec(cfg, f"rerun_{key}_layer_cv_per_0.1mm", h["profile_cv"], "fraction", "simulated", src, note)
            meta[name] = dict(n_powder=h.get("n_powder"), dt_s=h.get("dt_s"), dt_scale=h.get("dt_scale"),
                              wall_min=h.get("wall_min"), seeds=h.get("seeds"), rc=h.get("lammps_returncode"))
        elif name.startswith("motor_"):
            for r in h.get("records", []):
                rec(**r)
            meta[name] = h.get("meta", {})
    return meta


# ----------------------------------------------------------------------------------------------- what changes
def coverage():
    c = [
        ("FT-0", "no hopper and no stage: a bar pushed by hand", "not modeled",
         "No dose or deposit to simulate. The spread DEM's steady 40 mm/s blade and cord are the nearest runs; a hand "
         "is not steady. FT-0 lays single layers and pads, so the layer camera on the first pads is the check."),
        ("FT-1-d40", "the Ø40's hopper: a 1.5 mm slit with its lips 1.0 mm up since issue 413 (it was a 3.0 mm slot "
         "with its lips 2.0 mm up), 44.4 mm long, 66.6 mm stroke, dosed parked", "simulated",
         "Issue 413's DEM runs the re-cut slit through the parked sequence (a 0.11 s pulse, the brake, the stroke with "
         "the vibrator off) for the base AlSi10Mg lot, a finer and a coarser lot and 316L. PR 355's d40 runs (as "
         "drawn and braked at 0.15 s) are of the old 3.0 mm slot. Not run: the backup shutter (parts.csv M3s), "
         "drier powder, the return stroke at 104 mm/s (its leak is the stroke's last rate held)."),
        ("FT-1T3", "the longer hopper (55.4 mm slit against 44.4), the rectangular 112 x 51 mm plate, the 140.5 mm stroke "
         "on the X-LSM150B", "from repo",
         "The hopper DEM is of this hopper (MK-28) at this stage's 40 mm/s, as a 1 mm slice mid slit, so slit length "
         "and plate shape enter only through budget.py (rate x slit length x stroke time; plate area for the layer). "
         "Not covered: the slit's ends (they shake up to 2x the middle), and the last 110 mm of the stroke (runs "
         "cover 9-29 mm of 140.5)."),
        ("FT-1V", "the Ø40 bed and hopper on the X-LSM100B in a vacuum cube; powder dried by pump-purge cycles", "hand calculation",
         "Hopper and stroke: FT-1-d40's runs apply unchanged (same hopper, same 66.6 mm at 40 mm/s). Dry powder: not "
         "run as such. It moves the lot toward the DEM's free-flowing end (0.5 mJ/m2), where even the T3's 1.5 mm slit "
         "leaks after ~0.2 s with the motor off. Issue 413's 316L run (Bond number 21, the least cohesive lot run) is "
         "the nearest case for the re-cut Ø40; the bench calibration on the dried lot decides the shutter (M3s). A "
         "drier lot spreads better: PR 266's blade DEM gives packing 0.24 at 0.2 mJ/m2 "
         "against 0.11 at 1.0 (100 um gap, 50 mm/s). The spread's 'dry' case (cord_g40_dry, 0.4 mJ/m2) is defined in "
         "spread_dem.py and was not run; the 316L spread re-run has nearly its Bond number (see the README)."),
        ("FT-1-d25", "the Ø40's hopper with its outlet cut to 30 mm, a Ø24.8 plate, 15 g loads", "hand calculation",
         "Per mm of slit the Ø40's runs apply (same slit section and lips); per stroke they scale with the 30 mm "
         "outlet, and issue 413's parked runs are read at the Ø25's shorter 0.06 s pulse off the 0.11 s run's curve. "
         "The insert's ends and any bridging they add are not modeled."),
        ("PR266", "reservoirs over a fluted roller and a 37 mm drop; HSS blade on a ball screw, no vibrator", "not modeled",
         "Dose: not modeled, the roller's flutes are not drawn. Layer: covered twice, by PR 266's own blade DEM "
         "(60-150 um gaps, 50 and 150 mm/s, 0.2 and 1.0 mJ/m2) and by the HSS blade in PR 355's strip (40 um, 40 mm/s)."),
    ]
    for cfg, change, status, text in c:
        rec(cfg, "what_changes_for_powder", change, "text", "from repo", S_FT + "; " + S_DEPOSIT, "")
        rec(cfg, "existing_dem_covers_it", text, "text", status, S_DEPOSIT + " §4-§7, §9, §11", "")


# ----------------------------------------------------------------------------------------------- per-config CSV
def by_config():
    def get(cfg, metric):
        for r in RECORDS:
            if r["config"] == cfg and r["metric"] == metric:
                return r["value"]
        return None

    def first_rerun(cfg, suffix, must=()):
        for r in RECORDS:
            if r["config"] == cfg and r["metric"].startswith("rerun_") and r["metric"].endswith(suffix) \
                    and all(m in r["metric"] for m in must) and "dt0.5" not in r["metric"]:
                return r["value"]
        return None

    cols = [("config", None), ("recoater", "recoater_type"), ("hopper_volume_cm3", "hopper_volume"),
            ("hopper_capacity_alsi10mg_g", "hopper_capacity_alsi10mg"), ("smallest_load_alsi10mg_g", "smallest_load_alsi10mg"),
            ("smallest_load_share_of_hopper", "smallest_load_share_of_hopper"),
            ("layer_mass_40um_g", "layer_mass_40um"), ("slit_length_mm", "slit_length"), ("stroke_mm", "stroke"),
            ("dose_as_drawn_g_per_stroke", "dose_per_stroke_as_drawn"), ("dose_factor_as_drawn", "dose_factor_as_drawn"),
            ("dose_pulsed_g_per_stroke", "dose_per_stroke_pulsed"), ("dose_factor_pulsed", "dose_factor_pulsed"),
            ("leak_after_stop_mg_per_mm_s", "leak_after_stop"), ("deposit_even_line", "deposit_even_line"),
            ("sheet_mass_cv_per_4mm_pct", "sheet_mass_cv_per_4mm"), ("sheet_top_mm", "sheet_top"),
            ("layer_packing_fraction", "layer_packing_still_cord"), ("layer_coverage_pct", "layer_coverage_still_cord"),
            ("layer_holes_gt_d50_pct", "layer_holes_gt_d50_still_cord"), ("layer_sa_um", "layer_sa_still_cord"),
            ("spread_speed_mm_s", "spread_speed"),
            ("strokes_per_full_hopper_as_drawn", "strokes_per_full_hopper_as_drawn"),
            ("strokes_per_full_hopper_pulsed", "strokes_per_full_hopper_pulsed"),
            ("strokes_per_smallest_load_pulsed", "strokes_per_smallest_load_pulsed"),
            ("dose_parked_g_per_stroke", "dose_per_stroke_parked"), ("dose_factor_parked", "dose_factor_parked"),
            ("strokes_per_full_hopper_parked", "strokes_per_full_hopper_parked"),
            ("layers_to_fill_overflow_parked", "layers_to_fill_overflow_parked"),
            ("dose_parked_316l_g_per_stroke", "dose_per_stroke_316l_parked"),
            ("layers_needed_30um", "layers_needed_30um"), ("layers_needed_40um", "layers_needed_40um"),
            ("overflow_as_drawn_cm3_per_layer", "overflow_per_layer_as_drawn"),
            ("overflow_pulsed_cm3_per_layer", "overflow_per_layer_pulsed"),
            ("layers_to_fill_overflow_as_drawn", "layers_to_fill_overflow_as_drawn"),
            ("layers_to_fill_overflow_pulsed", "layers_to_fill_overflow_pulsed"),
            ("recoat_time_s_per_layer", "recoat_time_per_layer"),
            ("smallest_load_316l_g", "smallest_load_316l"),
            ("dose_as_drawn_316l_scaled_g_per_stroke", "dose_per_stroke_as_drawn_316l_scaled"),
            ("bond_number_alsi10mg", "bond_number_alsi10mg"), ("bond_number_316l", "bond_number_316l")]
    rows = []
    for cfg in CONFIGS:
        row = {"config": cfg}
        for col, metric in cols[1:]:
            v = get(cfg, metric)
            if cfg == "PR266" and v is None:
                v = {"layer_packing_fraction": get(cfg, "layer_packing_hss_blade"),
                     "layer_coverage_pct": get(cfg, "layer_coverage_hss_blade"),
                     "layer_holes_gt_d50_pct": get(cfg, "layer_holes_gt_d50_hss_blade"),
                     "layer_sa_um": get(cfg, "layer_sa_hss_blade"),
                     "smallest_load_alsi10mg_g": get(cfg, "smallest_load_alsi10mg")}.get(col)
            row[col] = "" if v is None else v
        row["dose_as_drawn_316l_simulated_g_per_stroke"] = first_rerun(cfg, "_dose_per_stroke", ("316L_12V_l",)) or ""
        row["leak_motor_off_316l_simulated_mg_per_mm_s"] = first_rerun(cfg, "_late_rate", ("316L_off_l",)) or ""
        row["layer_packing_316l_simulated"] = first_rerun(cfg, "_layer_packing", ("316L_cord_g40",)) or ""
        row["layer_coverage_316l_simulated_pct"] = first_rerun(cfg, "_layer_coverage", ("316L_cord_g40",)) or ""
        rows.append(row)
    with open(OUT / "powder_by_config.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return rows


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    from_repo()
    scaling_316l()
    coverage()
    rr = reruns()
    meta = dict(
        written_utc=__import__("datetime").datetime.now(__import__("datetime").timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        configs=CONFIGS,
        powder=dict(alsi10mg_kg_m3=RHO_AL, s316l_kg_m3=RHO_SS, d50_um=D50 * 1e6, psd="volume log-normal, D50 37 um, "
                    "sigma_ln 0.32, cut at 20 and 75 um (dem.py)", base_work_of_adhesion_mJ_m2=1.0,
                    bulk_alsi10mg_g_cm3=BULK_AL, bulk_316l_g_cm3=round(BULK_SS, 3)),
        seed="PR 355's fixed seeds, unchanged: hopper diameters 21, packing 4, refill 1000 + chunk, refill diameters 91; "
             "spread diameters 17, packing 8, floor bumps 1",
        particles="hopper slice: ~1,900 coarse grains at the start (l = 6), topped up as it drains; spread strip: "
                  "~12,900 at real size",
        solver="LAMMPS 20251210 (Ubuntu archive), GRANULAR: JKR + Mindlin + SDS rolling + Marshall twisting; one core",
        reruns=rr,
        limits="Nothing here has been checked on hardware. Coarse grains and softened contacts: read the absolute "
               "numbers as estimates and the mechanisms and trends as the result (powder-deposit.md).",
    )
    with open(OUT / "results.json", "w") as f:
        json.dump(dict(records=RECORDS, meta=meta), f, indent=1, ensure_ascii=False)
    rows = by_config()
    print(len(RECORDS), "records;", len(rows), "configurations;", len(rr), "re-runs read")
    return RECORDS


if __name__ == "__main__":
    main()
