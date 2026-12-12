"""options.csv for the gas area (issue 389): one row per gas layout evaluated (a nozzle and its collector, on a plate,
at a flow), in the shared format of the Pareto runs. Costs from quotes and live reads (parts below, each with its
source); CFD metrics from the three-mesh studies in out/studies/ (the fine mesh's value, with the GCI or the
three meshes' band), or, where a study is missing, from the sweep's 2D model (said so in the row).

  python options.py          # writes options.csv and out/options_table.md
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import families as F  # noqa: E402

TAX = 0.0745              # Provo sales tax, as desktop-lpbf/fast-track/lean/README.md
COLS = ["option_id", "area", "description", "vendor", "part_numbers", "qty", "cost_low_usd", "cost_exp_usd",
        "cost_high_usd", "lead_days_low", "lead_days_exp", "lead_days_high", "byu_hours", "safety_pass", "safety_notes",
        "function_metrics", "status", "source_url", "read_utc", "notes"]
SIB = "origin/claude/pareto-outsourced-parts-20261212 @ af4ababa, desktop-lpbf/pareto/outsourced-parts/options.csv"
PRINTED = "desktop-lpbf/fast-track/printed/quotes/summary.csv (Craftcloud and JLC3DP, read 2026-12-11)"

VENDOR_CSV = HERE / "vendor" / "vendor_reads.csv"


def vendor_reads():
    if not VENDOR_CSV.exists():
        return {}
    out = {}
    with VENDOR_CSV.open() as f:
        for r in csv.DictReader(f):
            out[(r["item_key"], r["part_number"])] = r
    return out


VR = None


def vread(item, pn):
    """A row of vendor/vendor_reads.csv (the live reads of 2026-12-12)."""
    global VR
    if VR is None:
        VR = vendor_reads()
    return VR[(item, pn)]


def vpart(item, pn, qty, lead, high_factor=1.10, ship=0.0, note="", vendor=None, price=None, desc=None):
    """A bought part priced from its live read: expected = the read price, low = the same, high = +10 % (a price rise
    or a distributor's) unless given."""
    r = vread(item, pn)
    pr = float(price if price is not None else r["price_usd"])
    return part(vendor or r["vendor"], f"{pn} {desc or r['description']}", qty, pr, pr, round(pr * high_factor, 2), lead,
                "quote" if r["status"] == "read" else "estimate", r["source_url"] + " (vendor/vendor_reads.csv)",
                r["read_utc"], note, ship=ship)


def part(vendor, pn, qty, low, exp, high, lead, status, src, read, note="", taxed=False, ship=0.0):
    """A bought or made line. lead = (low, exp, high) calendar days to BYU. taxed: the price already has tax."""
    return dict(vendor=vendor, pn=pn, qty=qty, low=low, exp=exp, high=high, lead=lead, status=status, src=src, read=read,
                note=note, taxed=taxed, ship=ship)


# ------------------------------------------------------------------------------------------------------- the hardware
def P_ref_screens():
    return [part("McMaster-Carr", "304 wire cloth 100 x 100 mesh, 0.0045 in. wire, 12 x 12 in. (MK-27e, cut by hand)", 1,
                 25.0, 35.0, 50.0, (2, 3, 5), "estimate", "desktop-lpbf/fast-track/flat/README.md (MK-27e bought)", "",
                 "price class of McMaster 304 100-mesh cloth; replaced by the live read when present", ship=10.0),
            part("McMaster-Carr", "Ø4 x 12 mm 18-8 dowel pin, m6 (MK-27f)", 1, 8.0, 10.0, 14.0, (2, 3, 5), "estimate",
                 "desktop-lpbf/fast-track/flat/README.md (MK-27f bought)", "", "a pack of pins")]


def P_peek():
    return [part("JLCCNC", "MK-27b PEEK base plate (nozzle), as drawn", 1, 13.57, 13.57, 20.36, (14, 15, 21), "quote", SIB,
                 "2026-12-11T04:35:56Z", "MP-MK-27b-jlccnc-standard"),
            part("JLCCNC", "MK-27d PEEK base plate (collector), as drawn (estimate: as MK-27b)", 1, 13.57, 13.57, 20.36,
                 (14, 15, 21), "estimate", SIB, "2026-12-11T04:35:56Z", "MK-27d was not quoted; taken as MK-27b")]



REPO_FIX2 = {"from_repo": "analysis/out/cfd/ft1t3.json fix2 (the full CAD, snappyHexMesh, 3 meshes) and "
                          "analysis/out/configurations/README.md section 3",
             "sheet_mean_3mm_repo": "2.85-2.88 m/s", "plate_share_ge_2p5_m_s_3mm_repo": "80-90 %",
             "build_area_share_ge_2p5_m_s_3mm_repo": "82-91 %", "shear_peak_build_area_repo": "0.103-0.142 Pa",
             "shear_peak_plate_repo": "0.145-0.155 Pa", "plate_share_over_0p118_Pa_repo": "0.4-0.7 %",
             "fume_caught_repo": "84-93 %", "spatter_back_on_build_AlSi10Mg_repo": "5.7-5.9 %",
             "feed_static_at_fitting_over_ports_repo": "1.97-2.19 kPa"}

HW = []

# 1. the reference, machined at Xometry (standard tier)
HW.append(dict(
    key="REF-XOMETRY", plate="T3", study="REF_T3",
    desc="Current slot nozzle and collector as drawn (MK-27a/c, fix 2: three 100-mesh 304 screens across the slot "
         "channel and a Ø4 deflector pin), CNC 6061 at Xometry's standard tier, PEEK base plates from JLCCNC; 120 x 4 "
         "slot at z 2-6 mm, 7 mm before the plate, 86 L/min",
    parts=[part("Xometry", "MK-27a nozzle body (CNC 6061, standard tier)", 1, 370.61, 370.61, 403.96, (14, 14, 16), "quote",
                SIB + " (MP-MK-27a-xometry-standard)", "2026-12-11T17:38:38Z"),
           part("Xometry", "MK-27c collector body (CNC 6061, standard tier)", 1, 421.14, 421.14, 459.04, (9, 9, 15), "quote",
                SIB + " (MP-MK-27c-xometry-standard)", "2026-12-11T17:38:38Z")] + P_peek() + P_ref_screens(),
    lpm=86, metrics_extra=REPO_FIX2, supply=("repo", 3420.0),
    byu_hours=2.5, byu_note="cut and stack the three screens and two spacers (0.83 h, flat/README.md), press the pin "
    "(0.1 h), fit, seal and check (about 1.5 h, estimate)",
    family="REF"))
# 2. the reference, DMLS AlSi10Mg (Craftcloud fastest)
HW.append(dict(
    key="REF-DMLS", plate="T3", study="REF_T3",
    desc="Current slot nozzle and collector (MK-27a/c with fix 2) printed in DMLS AlSi10Mg (Craftcloud's fastest offer), "
         "faced, reamed and tapped at BYU; screens and pin as drawn; 86 L/min",
    parts=[part("Craftcloud (AIRMASTEC)", "MK-27a nozzle body, DMLS AlSi10Mg", 1, 83.61, 83.61, 91.97, (9, 11, 15), "quote",
                PRINTED + "; " + SIB + " (MP-MK-27a-print-craftcloud-alsi10mg-dmls-fastest)", "2026-12-11", taxed=False),
           part("Craftcloud (GLINK TECHNOLOGY)", "MK-27c collector body, DMLS AlSi10Mg", 1, 81.75, 81.75, 89.93, (9, 11, 15),
                "quote", PRINTED, "2026-12-11")] + P_peek() + P_ref_screens(),
    lpm=86, metrics_extra=REPO_FIX2, supply=("repo", 3420.0),
    byu_hours=4.5, byu_note="face the two bases, ream the holes and tap (about 1 h a part, printed/README.md), screens "
    "and pin (0.9 h), fit and check (1.5 h, estimate)",
    family="REF"))
HW.append(dict(
    key="REF-JLCCNC", plate="T3", study="REF_T3",
    desc="Current slot nozzle and collector (MK-27a/c with fix 2), CNC 6061 at JLCCNC (quoted without the drawing's "
         "tolerance callouts); screens and pin as drawn; 86 L/min",
    parts=[part("JLCCNC", "MK-27a nozzle body (CNC 6061)", 1, 41.83, 41.83, 62.74, (14, 15, 21), "quote",
                SIB + " (MP-MK-27a-jlccnc-standard)", "2026-12-11T04:12:14Z"),
           part("JLCCNC", "MK-27c collector body (CNC 6061)", 1, 43.61, 43.61, 65.41, (14, 15, 21), "quote",
                SIB + " (MP-MK-27c-jlccnc-standard)", "2026-12-11T04:12:14Z")] + P_peek() + P_ref_screens(),
    lpm=86, metrics_extra=REPO_FIX2, supply=("repo", 3420.0),
    byu_hours=3.0, byu_note="screens and pin (0.9 h), check the distributor holes and slot against the drawing (the quote "
    "has no tolerance callouts), fit and check (estimate)",
    family="REF"))


# 4. an even slot from a DMLS nozzle with a printed straightener (no hand-cut screens, no pin), DMLS collector
HW.append(dict(
    key="EVEN-DMLS", plate="T3", study="U120_T3",
    desc="DMLS AlSi10Mg slot nozzle redrawn with a printed flow straightener in place of the screens and the pin "
         "(a tapered plenum, a lattice or honeycomb strip of about 300 Pa, then a 2:1 contraction to the 120 x 4 "
         "exit), and the MK-27c collector printed; CFD of an even 120 x 4 slot at z 2-6 mm, 7 mm before the plate, "
         "86 L/min, 5 % turbulence",
    parts=[part("Craftcloud (estimate: MK-27a's fastest DMLS offer)", "redrawn T3 nozzle, DMLS AlSi10Mg", 1, 59.41, 83.61,
                120.0, (9, 11, 25), "estimate", PRINTED + " (MK-27a, same envelope)", "2026-12-11",
                "a new part needs its own quote; MK-27a's offers are the basis, +40 % at the high end for the lattice"),
           part("Craftcloud (GLINK TECHNOLOGY)", "MK-27c collector body, DMLS AlSi10Mg", 1, 59.41, 81.75, 89.93, (9, 11, 25),
                "quote", PRINTED, "2026-12-11")] + P_peek(),
    lpm=86, byu_hours=3.5, byu_note="face the bases, ream, tap (about 1 h a part), fit and check (1.5 h, estimate)",
    supply=("feed", 1500.0),
    notes="Design work (not BYU shop time) and one bench check of the printed straightener's pressure drop and the exit's "
          "evenness, as ft1t3.md asks of the screen pack.",
    family="SLOT"))


# ------------------------------------------------------------------------------------------- shared bought pieces
def P_col_dmls():
    """The T3 collector (MK-27c, its 125 x 6 opening at z 2-8, 7 mm behind the plate) printed in DMLS, on its PEEK base."""
    return [part("Craftcloud (GLINK TECHNOLOGY)", "MK-27c collector body, DMLS AlSi10Mg", 1, 59.41, 81.75, 89.93, (9, 11, 25),
                 "quote", PRINTED, "2026-12-11"),
            part("JLCCNC", "MK-27d PEEK base plate (collector), as drawn (estimate: as MK-27b)", 1, 13.57, 13.57, 20.36,
                 (14, 15, 21), "estimate", SIB, "2026-12-11T04:35:56Z", "MK-27d was not quoted; taken as MK-27b")]


def P_stack(name, scale, note):
    """A laser-cut 5052 layer stack like FT-1's flat MK-11a/b (OSH Cut, standard), scaled from their cart prices by
    plan area (estimate until the new layers are quoted)."""
    return part("OSH Cut (estimate: FT-1's MK-11a/b cart scaled by area)", name, 1, round(50.0 * scale, 2),
                round(53.22 * scale, 2), round(80.0 * scale, 2), (4, 5, 9), "estimate",
                SIB + " (MP-MK-11a-oshcut-flat-standard, MP-MK-11b-oshcut-flat-standard)", "2026-12-11T04:23:47Z", note)


FIT_NPT = part("McMaster-Carr (estimate)", "1/4 NPT to 3/8 in. tube compression fittings, brass or 316", 2, 8.0, 14.0,
               25.0, (2, 3, 5), "estimate", "price class of McMaster compression fittings (not read live)", "",
               "two fittings", ship=8.0)

# 5. a stock 6 in. Coanda air knife (EXAIR Super Air Knife, 303 stainless, stainless shim) blowing over the bed
HW.append(dict(
    key="KNIFE-EXAIR", plate="T3", study="KNIFE_T3",
    desc="Stock 6 in. compressed-air knife (EXAIR 110006SS, 303 stainless, 0.002 in. stainless shim) fed with argon at "
         "low pressure, its exit at the bed 85 mm before the plate, blowing across it; the T3 collector (MK-27c) printed "
         "in DMLS draws the same argon flow",
    parts=[vpart("1_air_knife", "110006SS", 1, (4, 6, 10), ship=15.0,
                 note="EXAIR: stock lengths ship the same day if ordered by 2:00 ET (EXAIR blog, via search); ground "
                      "shipping to Provo assumed 3-6 days; $15 shipping is an estimate")] + [FIT_NPT] + P_col_dmls(),
    lpm=25, byu_hours=2.5, byu_note="a bent-sheet bracket for the knife (1 h), the feed and its fittings (0.5 h), fit and "
    "check (1 h); estimate",
    supply=("knife", 25, 152.4),
    safety_notes="303 stainless with a stainless shim (EXAIR rates it to 800 F); the knife's exit runs at about 50 m/s, so "
                 "the bed between it and the plate sees high shear (see the case's upstream shear); argon only",
    family="KNIFE"))
# 6. Loc-Line flat-fan nozzles on a Loc-Line manifold (acetal)
HW.append(dict(
    key="FLAT-LOCLINE", plate="T3", study="FLAT_T3",
    desc="Row of eight Loc-Line 1/4 in. flat-fan nozzles (acetal) on a Loc-Line modular manifold at 15 mm pitch, their "
         "exits 2 mm over the bed, 15 mm before the plate, 40 L/min; the T3 collector (MK-27c) printed in DMLS",
    parts=[vpart("2_flat_nozzle", "41483", 2, (5, 7, 12)), vpart("2_flat_nozzle", "21199", 1, (5, 7, 12)),
           vpart("2_flat_nozzle", "41416", 4, (5, 7, 12)), vpart("2_flat_nozzle", "41401", 4, (5, 7, 12)),
           vpart("2_flat_nozzle", "41406", 1, (5, 7, 12), ship=10.0)] + P_col_dmls(),
    lpm=40, byu_hours=1.5, byu_note="snap the manifold together, set the nozzles' angle, fit and check (estimate)",
    supply=("orifice", 40, 8, 6.0 * 1.5),
    safety_pass="no",
    safety_notes="acetal is rated to 170 F (Loc-Line), and the nozzles would sit next to the 200 C plate and block and "
                 "in the laser's spatter: a plastic that softens and gives off formaldehyde when it overheats; a "
                 "stainless flat-fan nozzle (Spraying Systems WindJet AA727-SS, Lechler 600.130.1Y) would pass but "
                 "their prices are not public",
    family="FLAT"))
# 7. a drilled 316 tube
HW.append(dict(
    key="HOLES-TUBE", plate="T3", study="HOLES_T3",
    desc="Drilled-tube manifold: 3/8 in. x 0.035 in. 316 tube, capped, with a row of forty Ø1.5 mm holes at 3 mm pitch "
         "over 120 mm drilled at BYU, aimed across the bed 1.5 mm up, 15 mm before the plate, fed from both ends, "
         "33 L/min; the T3 collector (MK-27c) printed in DMLS",
    parts=[vpart("5_tube", "33105 (ZUSA-HTM-101)", 1, (5, 8, 14), ship=0.0,
                 note="drop-shipped; no ship time shown, 5-14 days assumed"), FIT_NPT] + P_col_dmls(),
    lpm=None, byu_hours=3.5, byu_note="cut and cap the tube (0.5 h), drill the 40 holes on the mill with an indexer "
    "(2 h), deburr and blow out, fit and check (1 h); estimate",
    supply=("holes",),
    family="JETS"))
# 8. a laser-cut hole row on a laser-cut plenum
HW.append(dict(
    key="HOLES-LASER", plate="T3", study="HOLES_T3",
    desc="Laser-cut nozzle: a 0.030 in. 304 face with a row of forty Ø1.5 mm holes at 3 mm pitch over 120 mm on a "
         "laser-cut 5052 layer-stack plenum (as FT-1's flat MK-11a, scaled to 120 mm), the holes 1.5 mm over the bed, "
         "15 mm before the plate, 33 L/min; collector as a flat stack like MK-11b scaled to 125 mm",
    parts=[P_stack("T3 nozzle stack with a laser-cut hole-row face (new drawing)", 2.4,
                   "a new part needs its own quote; SendCutSend cuts holes down to 0.38 mm in 0.030 in. 304"),
           P_stack("T3 collector stack (MK-11b scaled to 125 mm, new drawing)", 2.2, "a new part needs its own quote")],
    lpm=None, byu_hours=2.5, byu_note="deburr and stack the layers with high-temperature epoxy or screws (1.5 h), fit and "
    "check (1 h); estimate",
    supply=("holes",),
    family="JETS"))
# 9. an even slot from laser-cut layers with a perforated face and a 100-mesh layer behind it
HW.append(dict(
    key="PERF-LASER", plate="T3", study="U120_T3",
    desc="Laser-cut slot nozzle: a 5052 layer stack (as FT-1's flat MK-11a, scaled to the 120 x 4 slot) whose plenum ends "
         "in a laser-cut 304 perforated layer (about 30 % open) with one layer of 100-mesh 304 cloth behind it, so the "
         "exit is even; collector as a flat stack like MK-11b; CFD of an even 120 x 4 slot, 86 L/min",
    parts=[P_stack("T3 nozzle stack with a perforated layer (new drawing)", 2.4, "a new part needs its own quote"),
           P_stack("T3 collector stack (MK-11b scaled to 125 mm, new drawing)", 2.2, "a new part needs its own quote"),
           vpart("3_wire_cloth", "100X100S0045", 1, (4, 6, 10), high_factor=3.5, ship=10.0,
                 note="TWP's 'from' price is the smallest size; a 12 x 12 in. piece up to 3.5 times that")],
    lpm=86, byu_hours=2.5, byu_note="cut the cloth, stack and bond the layers (1.5 h), fit and check (1 h); estimate",
    supply=("perf", 86, 0.30),
    family="SLOT"))
# 10. an even slot from a porous sintered face
HW.append(dict(
    key="SINTER-FACE", plate="T3", study="U120_T3",
    desc="Porous-distributor slot nozzle: a 120 x 15 mm strip of 316L sintered plate (RCT THOMAPOR, 32 um, 3 mm) cut by "
         "wire EDM, across a laser-cut 5052 layer-stack plenum, then a 15:4 contraction to the 120 x 4 exit; the porous "
         "drop makes the exit even; collector as a flat stack like MK-11b; CFD of an even 120 x 4 slot, 86 L/min",
    parts=[vpart("4_porous_sheet", "52971", 1, (10, 16, 30), price=251.0 * 1.10, high_factor=1.15, ship=45.0,
                 desc="RCT sinter plate 125 x 125 x 3 mm, 32 um (EUR 251 net at 1.10 USD/EUR; shipping from Germany "
                      "and the rate are estimates)"),
           part("a wire-EDM shop (estimate)", "cut a 120 x 15 strip from the porous plate", 1, 80.0, 150.0, 300.0,
                (5, 7, 14), "estimate", "estimate: a small wire-EDM job", ""),
           P_stack("T3 nozzle stack holding the porous strip (new drawing)", 2.4, "a new part needs its own quote"),
           P_stack("T3 collector stack (MK-11b scaled to 125 mm, new drawing)", 2.2, "a new part needs its own quote")],
    lpm=86, byu_hours=2.5, byu_note="bond the porous strip into the stack with high-temperature epoxy, stack (1.5 h), fit "
    "and check (1 h); estimate",
    supply=("sinter", 86, 15.0, 120.0),
    notes="RCT gives no permeability: the drop is Mott's data-sheet law for its grade-40 sheet (taken as like a 32 um "
          "plate) scaled to 3 mm (estimate).",
    family="SLOT"))

# ---------------------------------------------------------------------------------------------- the round plates
HW.append(dict(
    key="MK11-OSHCUT", plate="D40", study="U45_D40",
    desc="FT-1's Ø40 slot nozzle and collector as its flat redesign (MK-11a/b, four laser-cut 5052 layers each, OSH Cut "
         "standard): a 45 x 4.06 slot at z 2.03-6.10, 7 mm before the Ø40 plate, 27 L/min; CFD of an even exit",
    parts=[part("OSH Cut", "MK-11a slot nozzle 45 x 4, flat (4 layers)", 1, 53.22, 53.22, 55.88, (4, 4, 8), "quote",
                SIB + " (MP-MK-11a-oshcut-flat-standard)", "2026-12-11T04:23:47Z"),
           part("OSH Cut", "MK-11b exhaust collector, flat (4 layers)", 1, 49.52, 49.52, 52.00, (4, 4, 8), "quote",
                SIB + " (MP-MK-11b-oshcut-flat-standard)", "2026-12-11T04:23:47Z")],
    lpm=27, byu_hours=2.0, byu_note="deburr, stack and screw the layers, bond the feed tube (flat/README.md), fit and "
    "check; estimate",
    supply=("feed", 1500.0),
    notes="flat/README.md says no CFD covered the flat Ø40 parts; this case is that check (with an even exit).",
    family="SLOT"))
HW.append(dict(
    key="MK11-XOMETRY", plate="D40", study="U45_D40",
    desc="FT-1's Ø40 slot nozzle and collector machined as drawn (MK-11a/b, CNC 6061 at Xometry's standard tier): a 45 x "
         "4 slot at z 2-6, 7 mm before the Ø40 plate, 27 L/min; CFD of an even exit",
    parts=[part("Xometry", "MK-11a slot nozzle 45 x 4 (CNC 6061, standard tier)", 1, 248.33, 248.33, 273.91, (9, 9, 14),
                "quote", SIB + " (MP-MK-11a-xometry-standard)", "2026-12-11T17:38:19Z"),
           part("Xometry", "MK-11b exhaust collector (CNC 6061, standard tier)", 1, 254.06, 254.06, 279.81, (9, 9, 14),
                "quote", SIB + " (MP-MK-11b-xometry-standard)", "2026-12-11T17:38:19Z")],
    lpm=27, byu_hours=1.0, byu_note="fit and check; estimate", supply=("feed", 1500.0), family="SLOT"))
HW.append(dict(
    key="MK11-OSHCUT", plate="D25", study="U45_D25",
    desc="The Ø25 sleeve in the Ø40 well, with the Ø40's flat nozzle and collector (MK-11a/b, OSH Cut): the same 45 x 4.06 "
         "slot, now 14.6 mm before the Ø24.8 plate, 27 L/min; the Ø40 case's flow taken over the smaller plate",
    parts=[part("OSH Cut", "MK-11a slot nozzle 45 x 4, flat (4 layers)", 1, 53.22, 53.22, 55.88, (4, 4, 8), "quote",
                SIB + " (MP-MK-11a-oshcut-flat-standard)", "2026-12-11T04:23:47Z"),
           part("OSH Cut", "MK-11b exhaust collector, flat (4 layers)", 1, 49.52, 49.52, 52.00, (4, 4, 8), "quote",
                SIB + " (MP-MK-11b-oshcut-flat-standard)", "2026-12-11T04:23:47Z")],
    lpm=27, byu_hours=2.0, byu_note="as the Ø40 (the sleeve is a bed part)", supply=("feed", 1500.0), family="SLOT"))


# the Ø40 flat parts at a higher flow, and the sweep's recipe on the Ø40 (the even 45 x 4 exit at 27 L/min runs at
# 2.46 m/s, so in this model none of the sheet reaches 2.5 m/s)
MK11_PARTS = [part("OSH Cut", "MK-11a slot nozzle 45 x 4, flat (4 layers)", 1, 53.22, 53.22, 55.88, (4, 4, 8), "quote",
                   SIB + " (MP-MK-11a-oshcut-flat-standard)", "2026-12-11T04:23:47Z"),
              part("OSH Cut", "MK-11b exhaust collector, flat (4 layers)", 1, 49.52, 49.52, 52.00, (4, 4, 8), "quote",
                   SIB + " (MP-MK-11b-oshcut-flat-standard)", "2026-12-11T04:23:47Z")]
for plate, study, extra in (("D40", "U45_D40_32", ""), ("D25", "U45_D25_32", "The Ø25 sleeve in the Ø40 well: ")):
    HW.append(dict(
        key="MK11-OSHCUT-32", plate=plate, study=study,
        desc=extra + "FT-1's Ø40 flat nozzle and collector (MK-11a/b, OSH Cut standard) run at 32.4 L/min (the repo's "
             "higher-flow case; 2.96 m/s at the exit): the 45 x 4.06 slot at z 2.03-6.10, 7 mm before the Ø40 plate"
             + (" (14.6 mm before the Ø24.8 plate)" if plate == "D25" else "") + "; CFD of an even exit",
        parts=MK11_PARTS, lpm=32.4, byu_hours=2.0, byu_note="as GAS-D40-MK11-OSHCUT", supply=("feed", 2000.0),
        notes="the same parts as GAS-D40-MK11-OSHCUT; only the regulator setting changes", family="SLOT"))
for plate, study, extra in (("D40", "OPT_D40", ""), ("D25", "OPT_D25", "The Ø25 sleeve in the Ø40 well: ")):
    HW.append(dict(
        key="OPT-OSHCUT", plate=plate, study=study,
        desc=extra + "The sweep's recipe on the Ø40: a laser-cut 5052 stack (MK-11a redrawn) with a 55 x 5 mm slot whose "
             "floor is the deck, its exit 15 mm before the Ø40 plate"
             + (" (22.6 mm before the Ø24.8 plate)" if plate == "D25" else "") + ", 43 L/min (2.6 m/s at the exit), a "
             "laser-cut 304 perforated layer with 100-mesh cloth behind it so the exit is even; collector 60 x 10 at "
             "z 0.6-10.6, 11 mm behind the plate (MK-11b redrawn)",
        parts=[P_stack("Ø40 nozzle stack, 55 x 5 slot on the deck with a perforated layer (new drawing)", 1.3,
                       "MK-11a's cart price scaled by plan area; a new part needs its own quote"),
               P_stack("Ø40 collector stack, 60 x 10 window (new drawing)", 1.2,
                       "MK-11b's cart price scaled by plan area; a new part needs its own quote"),
               vpart("3_wire_cloth", "100X100S0045", 1, (4, 6, 10), high_factor=3.5, ship=10.0,
                     note="TWP's 'from' price is the smallest size")],
        lpm=43, byu_hours=2.5, byu_note="cut the cloth, stack and bond the layers (1.5 h), fit and check (1 h); estimate",
        supply=("perf", 43 * 120 / 55 * 4 / 5, 0.30),
        notes="Keep the dose and loose powder off the deck's first 10 mm past the exit (see GAS-T3-OPT-DMLS); the stack's "
              "bottom layer is left out so the deck is the slot's floor.",
        family="SLOT"))
# the even slot widened to 128 mm (4 mm more each side of the plate) at the same exit speed
HW.append(dict(
    key="PERF128-LASER", plate="T3", study="U128_T3",
    desc="As GAS-T3-PERF-LASER, with the slot widened to 128 mm so its ends clear the plate by 8 mm: a laser-cut 5052 "
         "stack with a 304 perforated layer and 100-mesh cloth, an even 128 x 4 slot at z 2-6 mm, 7 mm before the plate, "
         "91.7 L/min",
    parts=[P_stack("T3 nozzle stack, 128 x 4 slot with a perforated layer (new drawing)", 2.5, "a new part needs its own quote"),
           P_stack("T3 collector stack, 133 mm (new drawing)", 2.3, "a new part needs its own quote"),
           vpart("3_wire_cloth", "100X100S0045", 1, (4, 6, 10), high_factor=3.5, ship=10.0,
                 note="TWP's 'from' price is the smallest size; a 12 x 12 in. piece up to 3.5 times that")],
    lpm=91.7, byu_hours=2.5, byu_note="as GAS-T3-PERF-LASER",
    supply=("perf", 86, 0.30),
    family="SLOT"))


# ------------------------------------------------------------------- the sweep's best geometry, built three ways
DECK_NOTE = ("The deck between the exit and the plate sees 0.12-0.26 Pa over its first 5-10 mm in the model (from 2 mm past "
             "the exit; gas_upstream_bed_shear_max_Pa): keep the dose and loose powder off it. ")
CH05_NOTE = ("In the chamber run's CH-05 box (about 500 x 400 x 200 mm inside) the sheet speed and shear are within 1 % of "
             "FT-1's box on the matching meshes (study OPT_T3_CH05), and all the fume is still caught. ")
CH07_NOTE = ("In the chamber run's CH-07 cube (FT-1V's 12 in. cube, 289.6 mm inside) FT-1's flat parts at 27 L/min read "
             "within 0.5 % of FT-1's box in sheet speed and shear on the medium mesh (study U45_D40_CH07). ")
OPT_DESC = ("a 128 x 5 mm slot with the deck as its floor (the exit's lower edge at the powder plane), no angle, its exit "
            "15 mm before the plate, 100 L/min (2.6 m/s at the exit); collector 133 x 10 at z 0.6-10.6, 11 mm behind the "
            "plate")
HW.append(dict(
    key="OPT-DMLS", plate="T3", study="OPT_T3",
    desc="DMLS AlSi10Mg slot nozzle redrawn to the sweep's best: " + OPT_DESC + "; a printed flow straightener (lattice "
         "or honeycomb strip) in place of the screens and pin; the collector printed to match",
    parts=[part("Craftcloud (estimate: MK-27a's fastest DMLS offer)", "redrawn T3 nozzle (128 x 5 flush slot), DMLS AlSi10Mg",
                1, 59.41, 83.61, 120.0, (9, 11, 25), "estimate", PRINTED + " (MK-27a, a similar envelope)", "2026-12-11",
                "a new part needs its own quote; MK-27a's offers are the basis, +40 % at the high end"),
           part("Craftcloud (estimate: MK-27c's DMLS offer)", "redrawn T3 collector (133 x 10 window), DMLS AlSi10Mg", 1,
                59.41, 81.75, 115.0, (9, 11, 25), "estimate", PRINTED + " (MK-27c, a similar envelope)", "2026-12-11")]
    + P_peek(),
    lpm=100, byu_hours=3.5, byu_note="face the bases, ream, tap (about 1 h a part), fit and check (1.5 h); estimate",
    supply=("feed", 2000.0),
    notes=DECK_NOTE + CH05_NOTE + "The block top or the base plate must let the slot's floor sit flush with the powder plane (FT-1's "
          "slot floor is 2 mm up, on the PEEK base): a redesign of MK-27a/b, not a drop-in.",
    family="SLOT"))
HW.append(dict(
    key="OPT-PERF-LASER", plate="T3", study="OPT_T3",
    desc="Laser-cut 5052 layer-stack nozzle built to the sweep's best: " + OPT_DESC + "; a laser-cut 304 perforated layer "
         "(about 30 % open) with 100-mesh cloth behind it makes the exit even; collector as a flat stack",
    parts=[P_stack("T3 nozzle stack, 128 x 5 flush slot with a perforated layer (new drawing)", 2.6,
                   "a new part needs its own quote"),
           P_stack("T3 collector stack, 133 x 10 window (new drawing)", 2.4, "a new part needs its own quote"),
           vpart("3_wire_cloth", "100X100S0045", 1, (4, 6, 10), high_factor=3.5, ship=10.0,
                 note="TWP's 'from' price is the smallest size; a 12 x 12 in. piece up to 3.5 times that")],
    lpm=100, byu_hours=2.5, byu_note="cut the cloth, stack and bond the layers (1.5 h), fit and check (1 h); estimate",
    supply=("perf", 100 * 120 / 128 * 4 / 5, 0.30),
    notes=DECK_NOTE + CH05_NOTE + "The stack's bottom layer is left out so the deck is the slot's floor.",
    family="SLOT"))
HW.append(dict(
    key="OPT-DMLS", plate="BAR1", study="OPT_BAR1",
    desc="The sweep's best nozzle and collector (DMLS, as GAS-T3-OPT-DMLS) over a single-bar plate (112 x 21, one 104 x 13 "
         "blank), the collector 30 mm closer than on the T3; 100 L/min",
    parts=[part("Craftcloud (estimate: MK-27a's fastest DMLS offer)", "redrawn nozzle (128 x 5 flush slot), DMLS AlSi10Mg",
                1, 59.41, 83.61, 120.0, (9, 11, 25), "estimate", PRINTED + " (MK-27a, a similar envelope)", "2026-12-11"),
           part("Craftcloud (estimate: MK-27c's DMLS offer)", "redrawn collector (133 x 10 window), DMLS AlSi10Mg", 1,
                59.41, 81.75, 115.0, (9, 11, 25), "estimate", PRINTED + " (MK-27c, a similar envelope)", "2026-12-11")]
    + P_peek(),
    lpm=100, byu_hours=3.5, byu_note="as GAS-T3-OPT-DMLS", supply=("feed", 2000.0), notes=DECK_NOTE, family="SLOT"))


# the recipes 10 % over their design flow, the margin the 2D tolerance check asks for (tolerance.py): the same parts,
# more argon; listed once their three-mesh studies exist
def _over(base_key: str, plate: str, study: str, lpm: float, supply):
    import copy
    b = next(h for h in HW if h["key"] == base_key and h["plate"] == plate)
    h = copy.deepcopy(b)
    h.update(key=f"{base_key}-{lpm:.0f}", study=study, lpm=lpm, supply=supply, only_if_study=True,
             desc=b["desc"].replace(f"{b['lpm']:g} L/min", f"{lpm:g} L/min").replace("(2.6 m/s at the exit)", "(2.9 m/s at "
                                                                                         "the exit)")
                  + f"; run at {lpm:g} L/min, 10 % over the "
                  f"design flow of GAS-{plate}-{base_key}",
             notes=f"The same parts as GAS-{plate}-{base_key}; only the flow changes, for margin on the 2.5 m/s sheet "
                   "(tolerance.py: 10 % less argon, or the slot's floor 0.5 mm proud, slows the sheet 5-10 %). "
                   + b.get("notes", ""))
    return h


HW += [_over("OPT-DMLS", "T3", "OPT_T3_110", 110.0, ("feed", 2000.0 * 1.21)),
       _over("OPT-PERF-LASER", "T3", "OPT_T3_110", 110.0, ("perf", 110 * 120 / 128 * 4 / 5, 0.30)),
       _over("OPT-OSHCUT", "D40", "OPT_D40_47", 47.3, ("perf", 47.3 * 120 / 55 * 4 / 5, 0.30))]


def build_rows(studies: dict, extra_rows=()):
    rows = []
    for hw in HW:
        if hw.get("only_if_study") and hw["study"] not in studies:
            continue
        rows.append(row_from(hw, studies))
    rows += list(extra_rows)
    return rows


def money(parts, which):
    tot = 0.0
    for p in parts:
        v = p[which] * p["qty"]
        if not p["taxed"]:
            v *= 1 + TAX
        tot += v + (p["ship"] if which != "low" else 0.0)
    return round(tot, 2)


def supply_pa(hw: dict, st: dict | None):
    """The element's own drop and the feed's (Pa), by the hardware's model (families.py), and a note."""
    sp = hw.get("supply")
    if not sp:
        return None, ""
    kind = sp[0]
    if kind == "knife":
        dp, u, M = F.knife_dp(sp[1], sp[2])
        return dp + 300.0, f"knife gap {dp / 1000:.1f} kPa (isentropic, 0.002 in. x {sp[2]:.0f} mm, Cd 0.8; {u:.0f} m/s, " \
                           f"Mach {M:.2f}) + 0.3 kPa feed (estimate)"
    if kind == "orifice":
        u = sp[1] / 60000.0 / (sp[2] * sp[3] * 1e-6)
        dp = F.orifice_dp(u)
        return dp + 500.0, f"nozzle orifices {dp:.0f} Pa ({u:.1f} m/s, Cd 0.62; 6 x 1.5 mm assumed) + 0.5 kPa manifold (estimate)"
    if kind == "holes":
        if not st:
            return None, ""
        n = st["spec"]["noz"]
        a = math.pi / 4 * (n["d_hole"] * 1e-3) ** 2
        u = n["lpm"] / 60000.0 / (n["n"] * a)
        dp = F.orifice_dp(u)
        return dp + 300.0, f"holes {dp:.0f} Pa ({n['n']} x Ø{n['d_hole']} mm at {u:.1f} m/s, Cd 0.62) + 0.3 kPa feed (estimate)"
    if kind == "perf":
        u = sp[1] / 60000.0 / (120e-3 * 4e-3)
        k = F.perforated_plate_K(sp[2])
        dpp = k * 0.5 * F.RHO * u ** 2
        dps = F.screen_dp(u, n=1)
        return dpp + dps + 1500.0, f"perforated layer {dpp:.0f} Pa (Idelchik, {sp[2]:.0%} open) + 100-mesh cloth {dps:.0f} Pa " \
                                   f"(Armour & Cannon) at {u:.2f} m/s + 1.5 kPa feed and plenum (estimate)"
    if kind == "sinter":
        u = sp[1] / 60000.0 / (sp[2] * sp[3] * 1e-6)
        dp = F.sintered_dp(u, 40) * (3.0 / (0.078 * 25.4))
        return dp + 800.0, f"porous strip {dp / 1000:.1f} kPa at {u:.2f} m/s (Mott grade-40 law scaled to 3 mm; estimate) + 0.8 kPa " \
                           f"feed and contraction (estimate)"
    if kind == "feed":
        return sp[1], f"feed, plenum and exit {sp[1] / 1000:.1f} kPa (estimate)"
    if kind == "repo":
        return sp[1], (f"the repo's fix-2 run of this nozzle (fast-track/analysis/out/cfd/ft1t3.md): {sp[1] / 1000:.2f} kPa "
                       f"total (1.97 kPa static) at the feed fitting on its fine mesh, 3.61-3.64 kPa total on the coarser two")
    return None, ""


def fmt_metrics(hw: dict, st: dict | None, extra: dict | None = None) -> dict:
    """function_metrics: numbers keyed by name with the unit in the name (the optimizer run's configurations.csv
    names where there is one), from the finest mesh of the case's three-mesh study."""
    out = {"plate": hw["plate"]}
    if st:
        L = st["levels"]
        have = [l for l in ("xcoarse", "coarse", "medium", "fine") if l in L]
        lev = have[-1]
        m = L[lev]["metrics"]
        lpm = st["spec"]["noz"].get("knife", {}).get("lpm_real") or st["spec"]["noz"]["lpm"]
        out["argon_L_min"] = round(lpm, 1)
        keys = {"sheet_mean_3mm_m_s": ("gas_sheet_speed_mean_m_s", 1, 3), "sheet_min_3mm_m_s": ("gas_sheet_speed_min_m_s", 1, 3),
                "share_plate_ge_2p5_3mm": ("gas_share_at_2p5_m_s_pct", 100, 1),
                "share_build_ge_2p5_3mm": ("gas_share_build_at_2p5_m_s_pct", 100, 1),
                "tau_max_plate_Pa": ("gas_bed_shear_max_Pa", 1, 4), "tau_p99_plate_Pa": ("gas_bed_shear_p99_Pa", 1, 4),
                "tau_mean_plate_Pa": ("gas_bed_shear_mean_Pa", 1, 4), "tau_max_build_Pa": ("gas_build_shear_max_Pa", 1, 4),
                "frac_plate_tau_gt_0p118": ("gas_plate_share_over_0p118_Pa_pct", 100, 2),
                "tau_max_upstream_2mm_Pa": ("gas_upstream_bed_shear_max_Pa", 1, 4),   # from 2 mm past the exit (gpost.py)
                "fume_caught": ("gas_fume_caught_pct", 100, 1),
                "spatter_back_on_build_AlSi10Mg": ("spatter_back_on_build_AlSi10Mg_pct", 100, 2),
                "spatter_back_on_build_316L": ("spatter_back_on_build_316L_pct", 100, 2),
                "p_exit_total_Pa": ("exit_total_pressure_over_box_Pa", 1, 1)}
        for k, (nm, sc, nd) in keys.items():
            if k in m:
                out[nm] = round(m[k] * sc, nd)
        cells = ", ".join(f"{l} {L[l]['cells']:,}" for l in have)
        out["cfd_mesh"] = (f"{lev}, the finest of {len(have)} ({cells} cells)"
                           + ("; the GCI and the _3_meshes lists use the finest three" if len(have) > 3 else ""))
        g = st.get("gci", {})
        for k, (nm, sc, nd) in keys.items():
            if k in g and k in ("tau_max_plate_Pa", "share_plate_ge_2p5_3mm", "sheet_mean_3mm_m_s", "fume_caught",
                                "tau_max_build_Pa", "spatter_back_on_build_AlSi10Mg"):
                gg = g[k]
                vals = [round(L[l]["metrics"][k] * sc, nd) for l in have[-3:]]
                out[nm + "_3_meshes"] = vals
                if gg.get("gci_fine") is not None:
                    out[nm + "_gci_pct"] = round(100 * gg["gci_fine"], 1)
                    if gg.get("gci_fine_roy") is not None:
                        out[nm + "_gci_roy_pct"] = round(100 * gg["gci_fine_roy"], 1)
                else:
                    out[nm + "_convergence"] = gg.get("kind")
        out["cfd_study"] = f"out/studies/{st['name']}.json"
        dp, note = supply_pa(hw, st)
        if dp is not None:
            if hw["supply"][0] == "repo":       # already measured from the feed to the box
                out["supply_pressure_kPa"] = round(dp / 1000.0, 2)
                out["supply_pressure_basis"] = note
            else:
                out["supply_pressure_kPa"] = round((dp + m.get("p_exit_total_Pa", 0.0)) / 1000.0, 2)
                out["supply_pressure_basis"] = note + "; + the exit's total pressure from the CFD"
    if extra:
        out.update(extra)
    if "argon_L_min" not in out and hw.get("lpm"):
        out["argon_L_min"] = hw["lpm"]
    return out


def row_from(hw: dict, studies: dict) -> dict:
    parts = hw["parts"]
    st = studies.get(hw["study"])
    lead = [max(p["lead"][i] for p in parts) for i in range(3)]
    lead = [v + (1 if hw.get("byu_hours", 0) > 0 else 0) for v in lead]
    status = "simulation" if (st or hw.get("metrics_extra")) else "estimate"
    cost_status = "with estimates" if any(p["status"] == "estimate" for p in parts) else "quotes and live list prices"
    fm = fmt_metrics(hw, st, hw.get("metrics_extra"))
    cfd = (f"study {hw['study']} on {len(st['levels'])} meshes, the GCI on the finest three (cases.py)" if st
           else f"study {hw['study']} not yet run")
    chamber = CH07_NOTE if hw["plate"] in ("D40", "D25") else ""
    reads = sorted({p["read"] for p in parts if p["read"]})
    return dict(
        option_id=f"GAS-{hw['plate']}-{hw['key']}", area="gas", description=hw["desc"],
        vendor="; ".join(dict.fromkeys(p["vendor"] for p in parts)),
        part_numbers="; ".join(f"{p['pn']} x{p['qty']}" for p in parts), qty=1,
        cost_low_usd=money(parts, "low"), cost_exp_usd=money(parts, "exp"), cost_high_usd=money(parts, "high"),
        lead_days_low=lead[0], lead_days_exp=lead[1], lead_days_high=lead[2], byu_hours=hw.get("byu_hours", 0),
        safety_pass=hw.get("safety_pass", "yes"), safety_notes=hw.get("safety_notes", "argon only; no change to the box's "
                                                                   "O2 monitoring or interlocks; metal parts near the 200 C plate"),
        function_metrics=json.dumps(fm), status=status,
        source_url=" | ".join(dict.fromkeys(p["src"] for p in parts)), read_utc="; ".join(reads),
        notes=f"costs: {cost_status}; Provo tax 7.45 % added where not shown; BYU hours: {hw.get('byu_note', '')}. "
              f"CFD: {cfd}. " + chamber + hw.get("notes", ""))


def load_studies():
    out = {}
    for p in (HERE / "out" / "studies").glob("*.json"):
        out[p.stem] = json.loads(p.read_text())
    return out


def main():
    studies = load_studies()
    rows = build_rows(studies)
    with (HERE / "options.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "rows")


if __name__ == "__main__":
    main()
