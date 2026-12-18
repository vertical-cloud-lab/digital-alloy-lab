#!/usr/bin/env python3
"""Swappable heated build modules for FT-1: tensile bars in both orientations under the $35,000 cap (issue 544).

Sterling's follow-ups of Dec 17 08:31-08:35 UTC, from PR 557's T3 plan (../budget-35k/t3.md):

  A. one machine, swappable heated modules: a tall, narrow module for vertical bars and the T3 module for flat bars;
  B. the stroke vertical bars need, and the tall Ø40 against T3 and against a tall T3;
  C. the argon cylinders in CB 154 (the atomizer has two; FT-1 adds a third);
  D. the existing bench, and whether the 60 Hz head-to-bed minimum is needed.

Everything here is arithmetic on numbers already in the repo (fast_track.py, cad/ft_model.py, control/ftctl,
analysis/out/fea/fixturing.md) plus the few new prices in ../budget-35k/adds.csv (A40-A52). The budget totals come
from ../budget-35k/budget.py (the plan as re-marked here) and, for the fast-track branch as merged before this plan
(PR 557's T3 plan with issue 551's scan controller), from the copies in base/.

  python3 modules.py          print the numbers and write out/modules.json and the README's tables
"""
import csv
import json
import math
import sys
from collections import OrderedDict
from pathlib import Path

HERE = Path(__file__).resolve().parent
FT = HERE.parent
sys.path.insert(0, str(FT))
sys.path.insert(0, str(FT / "budget-35k"))
import budget  # noqa: E402
import fast_track as F  # noqa: E402

README = HERE / "README.md"
OUT = HERE / "out"
CAP = budget.CAP

# --- the specimen ------------------------------------------------------------------------------------------------
# ASTM E8/E8M sub-size flat specimen (Fig. 1): gauge length G, width W, thickness T (at most), fillet radius R,
# overall length L (at least), reduced section A (at least), grip length B (at least), grip width C (about), mm.
E8_SUB = OrderedDict(G=25.0, W=6.0, T_max=6.0, R_min=6.0, L_min=100.0, A_min=32.0, B_min=30.0, C=10.0)
BLANK = OrderedDict(length=104.0, width=13.0, thick=8.0, base=3.0)   # T3's blank (ft_model.T3): 104 x 13 x 8 on 3
LAYER_MM = 0.030
N_BARS = 3

# --- process and powder (fast_track.py, process/scan_program.py, control/ftctl/config.py) ------------------------
HATCH_W, HATCH_V, HATCH_H = 255.0, 1250.0, 0.10        # W, mm/s, mm
CONTOUR_W, CONTOUR_V = 150.0, 800.0
ABSORB = 0.6                                            # AlSi10Mg at 1070 nm in a keyhole-free melt (estimate)
JUMP_S = 0.15                                           # per bar per layer: jumps, skywriting, delays (estimate)
BED_RHO = F.RHO_ALSI10MG * F.PACKING                    # g/cm3 of powder in the bed
HOPPER_RHO = 164.0 / 122.0                              # g/cm3 as loaded (MK-28: 164 g in ~122 cm3)
LOT_G = 500.0                                           # the atomizer's 0.5 kg lots
STD = F.t3_std_factor()                                 # box litres -> standard litres at Provo
LOW_LPM = F.T3_DWELL_LPM                                # ftctl's low flow between scans (issue 426)
LAYER_SETTLE_S = 0.5                                    # ftctl Gas.layer_settle_s: main flow back before the scan
STAGE_A = 26.0                                          # mm/s, the used X-LSM150A's top speed (no encoder)
STAGE_B = (40.0, 104.0)                                 # mm/s, the X-LSM150B: ftctl spread_speed, return_speed
RECOAT_FIXED_S = 0.95                                   # plate step and settle 0.10, dose 0.11-0.15, photo,
                                                        # release and dwell checks (estimate)

# --- geometry (cad/ft_model.py levels('FT-1') of Dec 17; powder plane z = 0) ----------------------------------------
# The tall Ø40's parks: its MK-41 hopper is 40 mm in x (the Ø40 hopper's 30 cm3 can't feed a 323 g build, and the
# hopper can't be taller than about 115 mm under the cover-slide holder), so each park moves 10 mm out.
Z = OrderedDict(box_floor_in=-62.7, box_under=-64.61, gland_s_under=-76.61, bench_top=-272.6)
PLATE_STACK = 30.0                                      # substrate 6 + heater plate 24
ROD = OrderedDict(od=12.7, wall=0.889, E=193e3, alpha=17.3e-6)   # 1/2 in. thin-wall 304, mm and MPa
ROD_LOAD_N = 61.8                                       # T3's worst piston load with two O-rings at 15 % (details.md)
BLOCK_H, BLOCK_GAP = 40.0, 3.0                          # rod-end block height and its gap under the gland at the top
AL = OrderedDict(E=72e3, alpha=23.6e-6, k=120.0)       # 6061 / as-built AlSi10Mg (k: 110-150 W/m K as built)
H_POWDER = 20.0                                         # W/m2 K, a bar's side to the powder around it (estimate)

MODULES = OrderedDict([
    ("d40", OrderedDict(name="Ø40 (shallow)", area_mm2=math.pi / 4 * 40.0 ** 2, bars="coupons, tracks",
                        build_mm=15.0, stroke_mm=20.0, park=(-31.1, 35.5), lpm=27.0, hopper_cm3=30.0,
                        cartridges=6, zones=2, ft_id="d40")),
    ("v40", OrderedDict(name="tall Ø40 (vertical bars)", area_mm2=math.pi / 4 * 40.0 ** 2,
                        bars="3 vertical blanks 8 x 13 x 104 mm", build_mm=BLANK["length"] + BLANK["base"],
                        stroke_mm=120.0, park=(-41.1, 45.5), lpm=27.0, hopper_cm3=275.0, cartridges=4, zones=2,
                        ft_id="v40")),
    ("t3", OrderedDict(name="T3 (flat bars)", area_mm2=112.2 * 51.2 - (4 - math.pi) * 5.0 ** 2,
                       bars="3 flat blanks 104 x 13 x 8 mm", build_mm=BLANK["thick"] + BLANK["base"],
                       stroke_mm=20.0, park=(-64.0, 76.5), lpm=F.T3_LPM, hopper_cm3=125.0, cartridges=8, zones=2,
                       ft_id="t3")),
    ("t3tall", OrderedDict(name="tall T3 (one module for both)", area_mm2=112.2 * 51.2 - (4 - math.pi) * 5.0 ** 2,
                           bars="3 flat or 3 vertical blanks", build_mm=BLANK["length"] + BLANK["base"],
                           stroke_mm=120.0, park=(-64.0, 76.5), lpm=F.T3_LPM, hopper_cm3=125.0, cartridges=8,
                           zones=2, ft_id="t3")),
])


def scan_s(orientation, n=N_BARS):
    """Laser time per layer for n blanks: hatch plus contour plus jumps."""
    if orientation == "vertical":
        area = BLANK["width"] * BLANK["thick"]
        perim = 2 * (BLANK["width"] + BLANK["thick"])
    else:
        area = BLANK["length"] * BLANK["width"]
        perim = 2 * (BLANK["length"] + BLANK["width"])
    hatch = area / (HATCH_H * HATCH_V)
    cont = perim / CONTOUR_V
    return n * (hatch + cont + JUMP_S), n * (HATCH_W * hatch + CONTOUR_W * cont)


def recoat_s(park, stage="A"):
    span = park[1] - park[0]
    if stage == "A":
        return 2 * span / STAGE_A + RECOAT_FIXED_S
    return span / STAGE_B[0] + span / STAGE_B[1] + RECOAT_FIXED_S


def build(key, orientation, n=N_BARS, stage="A"):
    m = MODULES[key]
    layers = round(m["build_mm"] / LAYER_MM)
    s, joules = scan_s(orientation, n)
    if orientation == "flat":
        layers = round((BLANK["thick"] + BLANK["base"]) / LAYER_MM)
    r = recoat_s(m["park"], stage)
    layer = s + r
    hours = layers * layer / 3600
    hi = (s + LAYER_SETTLE_S) / layer                    # share of the layer on the main flow
    flow_full = m["lpm"]
    flow_low = m["lpm"] * hi + LOW_LPM * (1 - hi)
    purge_L = (F.purge()[-1]["argon_L_low"], F.purge()[-1]["argon_L_high"]) if key in ("d40", "v40") else \
        F.purge_allowance_t3()[1:]
    cool_L = F.COOL_H * 60 * F.COOL_LPM
    out = OrderedDict(module=key, orientation=orientation, bars=n, stage=stage, layers=layers,
                      scan_s=round(s, 2), recoat_s=round(r, 2), layer_s=round(layer, 2), hours=round(hours, 2),
                      main_flow_share=round(hi, 3), joules_per_layer=round(joules, 1))
    for tag, f in (("full", flow_full), ("low", flow_low)):
        lo = (f * hours * 60 + purge_L[0] + cool_L) * STD / 1000
        hi_ = (f * hours * 60 + purge_L[1] + cool_L) * STD / 1000
        out[f"std_m3_{tag}"] = (round(lo, 2), round(hi_, 2))
        out[f"cylinders_{tag}"] = (round(lo / F.CYLINDER_M3, 2), round(hi_ / F.CYLINDER_M3, 2))
    return out


def powder(key, build_mm=None):
    m = MODULES[key]
    h = build_mm if build_mm is not None else m["build_mm"]
    bed_g = m["area_mm2"] * h / 1000 * BED_RHO
    dosed = bed_g * F.DOSE_FACTOR
    return OrderedDict(module=key, build_mm=h, bed_g=round(bed_g), dosed_g=round(dosed),
                       lots=round(dosed / LOT_G, 2), hopper_cm3_needed=round(dosed / HOPPER_RHO),
                       hopper_cm3=m["hopper_cm3"], hopper_g=round(m["hopper_cm3"] * HOPPER_RHO),
                       refills=max(0, math.ceil(dosed / (m["hopper_cm3"] * HOPPER_RHO)) - 1))


# --- the tall module under the box ---------------------------------------------------------------------------------
def stackup(stroke=120.0, lift=5.0, collar=False):
    """z of each piece of the tall Ø40 module and the drive, top and bottom of the stroke (powder plane z = 0)."""
    plate_low = -(stroke - lift) - PLATE_STACK             # the plate stack's underside at the bottom of the stroke
    gland_top = plate_low - 2.0                            # 2 mm under it
    gland_bot = gland_top - 12.0
    blk = 20.0 if collar else BLOCK_H                      # a split collar in place of the 40 mm block
    blk_top_hi = gland_bot - BLOCK_GAP
    blk_bot_lo = blk_top_hi - stroke - blk
    rod_below_plate = (lift - PLATE_STACK) - blk_top_hi + 0.55 * blk   # rod runs 55 % into the block
    return OrderedDict(stroke=stroke, plate_top=(lift, lift - stroke), plate_stack_under_low=plate_low,
                       tube_bottom=gland_top, gland_bottom=gland_bot, block_top_at_top=blk_top_hi,
                       block_bottom_at_bottom=blk_bot_lo, block_height=blk,
                       below_bench_top=round(Z["bench_top"] - blk_bot_lo, 1),
                       rod_below_plate=round(rod_below_plate, 1),
                       tube_below_box=round(Z["box_under"] - gland_bot, 1))


def rod_checks(length):
    od, t = ROD["od"], ROD["wall"]
    di = od - 2 * t
    I = math.pi / 64 * (od ** 4 - di ** 4)
    A = math.pi / 4 * (od ** 2 - di ** 2)
    out = OrderedDict(length_mm=length, I_mm4=round(I, 1), A_mm2=round(A, 2))
    for tag, K in (("pinned", 1.0), ("fixed_free", 2.0)):
        P = math.pi ** 2 * ROD["E"] * I / (K * length) ** 2
        out[f"Pcr_{tag}_N"] = round(P)
        out[f"margin_{tag}"] = round(P / ROD_LOAD_N)
    out["axial_um_at_load"] = round(ROD_LOAD_N * length / (ROD["E"] * A) * 1000, 2)
    out["thermal_um_per_100K_over_50mm"] = round(ROD["alpha"] * 50 * 100 * 1000)
    return out


def clearance_um(d_plate, d_bore, t_plate, t_bore, t0=20.0):
    """Radial gap, µm, of a 6061 plate in a 6061 bore at the two temperatures."""
    a = AL["alpha"]
    return round((d_bore * (1 + a * (t_bore - t0)) - d_plate * (1 + a * (t_plate - t0))) / 2 * 1000, 1)


def heat_fin(layer_s):
    """A vertical blank as a fin fed at its tip: rise of the tip and the gauge over the plate."""
    s, joules = scan_s("vertical", 1)
    q = ABSORB * joules / layer_s                          # W into one bar, averaged over the layer
    w, t = BLANK["width"] / 1000, BLANK["thick"] / 1000
    Ac, p = w * t, 2 * (w + t)
    m = math.sqrt(H_POWDER * p / (AL["k"] * Ac))
    kAm = AL["k"] * Ac * m
    L = BLANK["length"] / 1000
    tip = q * math.tanh(m * L) / kAm
    gauge_when_built = q * math.tanh(m * L / 2) / kAm      # the gauge's middle was the tip at half height
    gauge_at_end = q * math.sinh(m * L / 2) / (kAm * math.cosh(m * L))
    # layer time that keeps the gauge's rise at 30 K
    target = 30.0
    keep30 = layer_s * gauge_when_built / target
    return OrderedDict(watts_per_bar=round(q, 1), mL=round(m * L, 2), tip_K=round(tip), gauge_K_when_built=round(
        gauge_when_built), gauge_K_at_end=round(gauge_at_end), layer_s_for_30K=round(keep30, 1),
        build_h_for_30K=round(keep30 * round(MODULES["v40"]["build_mm"] / LAYER_MM) / 3600, 1))


def collision():
    """The recoater blade dragging across a 104 mm column: deflection and first bending mode."""
    b, h, L = BLANK["width"], BLANK["thick"], BLANK["length"]
    I = b * h ** 3 / 12
    k = 3 * AL["E"] * I / L ** 3
    drag = 0.4                                             # N, the silicone-cord blade (estimate)
    rho = F.RHO_ALSI10MG * 1e-9 * 1e3                      # kg/mm3 -> with E in MPa gives Hz below
    A = b * h
    f1 = (1.875 ** 2 / (2 * math.pi)) * math.sqrt(AL["E"] * 1e6 * I * 1e-12 / (F.RHO_ALSI10MG * 1000 * A * 1e-6 *
                                                                                 (L / 1000) ** 4))
    return OrderedDict(k_N_per_mm=round(k), drag_N=drag, deflection_um=round(drag / k * 1000, 1),
                       first_mode_Hz=round(f1))


def layout():
    """Three 8 x 13 columns in a row, 3 mm apart, on the Ø39.6 plate."""
    gap = 3.0
    lx = N_BARS * BLANK["thick"] + (N_BARS - 1) * gap
    ly = BLANK["width"]
    r = math.hypot(lx / 2, ly / 2)
    return OrderedDict(row_mm=(lx, ly), corner_radius=round(r, 2), edge_margin_on_39_6=round(39.6 / 2 - r, 2))


def dead_leg(strokes=3, box_pct=1.5, bottom_mm=2.0):
    """Gas under the tall module's plate at the top of the stroke (the plate up, the tube below it full of air after
    a swap), and ftctl's flush (control/ftctl/modules.py): with the plate bare and the box below box_pct, the plate is
    stroked to bottom_mm off the gland and back, strokes times. Each down-stroke pushes the gas under it out through the
    rope wiper into the box; each up-stroke draws the box's gas back under it. Then what that gas adds to the box as the
    plate goes down through a build (the plate's descent pushes the tube's gas up through the wiper and the powder)."""
    s = stackup()
    ann = math.pi / 4 * (40.0 ** 2 - ROD["od"] ** 2)                    # mm2 under the plate, the rod taken out
    h = (5.0 - PLATE_STACK) - s["tube_bottom"]
    vol = h * ann / 1e6                                                # L
    o2_L = vol * 0.209
    mixed_ppm = o2_L / F.GAS_L * 1e6
    f = bottom_mm * ann / 1e6 / vol                                    # what a stroke leaves of the old gas
    pct = box_pct + (20.9 - box_pct) * f ** strokes
    v40 = build("v40", "vertical")
    minutes = v40["hours"] * 60
    out = OrderedDict(height_mm=round(h), volume_L=round(vol, 3), o2_L=round(o2_L, 4),
                      ppm_if_mixed_into_box=round(mixed_ppm), strokes=strokes, left_per_stroke=round(f, 4),
                      box_pct_at_flush=box_pct, tube_pct_after=round(pct, 3))
    for tag, o2pct in (("no_flush", 20.9), ("flushed", pct)):
        rate = vol * o2pct / 100 * 1000 / minutes                       # mL O2 per minute, out as the plate descends
        out[f"bleed_ppm_at_2Lpm_{tag}"] = round(rate / (LOW_LPM * 1000) * 1e6, 1)
        out[f"bleed_ppm_at_27Lpm_{tag}"] = round(rate / (27.0 * 1000) * 1e6, 2)
    return out


# --- the bench and the 60 Hz rule (analysis/out/fea/fixturing.md, issue 409) ---------------------------------------
FEA = OrderedDict(anchored_first_Hz=33.7, anchored_share=0.53, rigid_base_Hz=46.5, modal_mass_kg=10.0)
SPOT_UM = (80.0, 110.0)
SETTLE_S = 0.3                                          # ftctl Config.scan_settle_s: spread's end to the scan
THIRD_OCT = 2 ** (1 / 6) - 2 ** (-1 / 6)                # a 1/3-octave band's width over its center frequency, 0.2316


def sdof(F_N, f_force, f_n, m=FEA["modal_mass_kg"], zeta=0.02, share=FEA["anchored_share"]):
    """Steady relative head-to-bed amplitude, µm, of a mode driven by a force at f_force."""
    k = m * (2 * math.pi * f_n) ** 2
    r = f_force / f_n
    amp = F_N / k / math.sqrt((1 - r * r) ** 2 + (2 * zeta * r) ** 2)
    return amp * share * 1e6


def bench_table():
    rows = []
    zeta = 0.02
    for fn in (25.0, FEA["anchored_first_Hz"], 40.0, 60.0):
        k = FEA["modal_mass_kg"] * (2 * math.pi * fn) ** 2
        # 1. the recoater stopping: 2 kg at 1 m/s2 (ftctl recoater_accel 1000 mm/s2), a step: peak 2 x static
        stop_peak = 2 * 2.0 / k * FEA["anchored_share"] * 1e6
        tau = 1 / (zeta * 2 * math.pi * fn)
        after = stop_peak * math.exp(-SETTLE_S / tau)         # what is left when ftctl's scan_settle_s ends
        # 2. a fan's unbalance, 0.04 N at 33.3 Hz (Noctua 2000 rpm, G6.3 on a 30 g rotor)
        fan = sdof(0.04, 33.3, fn, zeta=zeta)
        # 3. the floor: 100 µm/s (a busy lab floor, VC-A is 50) at the mode, as a base acceleration
        a = 2 * math.pi * fn * 100e-6
        floor = a / (2 * math.pi * fn) ** 2 / (2 * zeta) * FEA["anchored_share"] * 1e6
        # the same 100 µm/s as a 1/3-octave band (how floors are measured and the VC curves are written), flat over
        # the band: Miles' equation for the relative motion, sigma = (v / w) sqrt(pi Q / (2 b)) with b the band's
        # relative width, i.e. the tone times sqrt(pi zeta / b). (The first pass of Dec 17 09:29 used
        # sqrt(pi zeta / 2): about 3x too small.)
        floor_broadband = floor * math.sqrt(math.pi * zeta / THIRD_OCT)
        # the floor's 1/3-octave level at the mode that keeps the band's 3-sigma spot motion within 10 % of the
        # smallest spot (8 µm): everything here scales with the floor's level
        floor_max = 100.0 * (0.1 * SPOT_UM[0]) / (3 * floor_broadband)
        # 4. the chiller's compressor, 57.5 Hz through the floor at 50 µm/s
        a2 = 2 * math.pi * 57.5 * 50e-6
        r = 57.5 / fn
        chill = (a2 / (2 * math.pi * fn) ** 2) / math.sqrt((1 - r * r) ** 2 + (2 * zeta * r) ** 2) * \
            FEA["anchored_share"] * 1e6
        # 5. the galvo's reaction: 1e-6 kg m2 mirrors at 2e5 rad/s2 on a 50 mm arm -> ~4 mN at ~1 kHz
        galvo = sdof(0.004, 1000.0, fn, zeta=zeta)
        rows.append(OrderedDict(f_n=fn, stop_peak_um=round(stop_peak, 2), stop_after_settle_um=round(after, 3),
                                fan_um=round(fan, 2), floor_tone_um=round(floor, 2),
                                floor_band_um=round(floor_broadband, 2),
                                floor_band_3sigma_um=round(3 * floor_broadband, 1),
                                floor_max_um_s=round(floor_max), chiller_um=round(chill, 3),
                                galvo_um=round(galvo, 5)))
    return rows


# --- costs ---------------------------------------------------------------------------------------------------------
ADDS_CSV = FT / "budget-35k" / "adds.csv"
NEW_ADDS = {   # adds.csv lines this plan adds, and the piece each belongs to
    "A40": "interface", "A41": "interface", "A42": "interface", "A43": "interface", "A44": "interface",
    "A45": "v40", "A46": "v40", "A47": "v40", "A48": "v40", "A49": "v40", "A50": "v40", "A51": "v40", "A52": "v40",
}
DRIVE_DELTA = {"A07": 65.90, "A08": 22.79}   # PR 557's prices of the 200 mm screw kit and 150 mm rails


def adds_by_piece():
    rows = list(csv.DictReader(open(ADDS_CSV, newline="")))
    by = OrderedDict((k, []) for k in ("interface", "v40"))
    for a in rows:
        piece = NEW_ADDS.get(a["add_id"])
        if piece:
            by[piece].append(OrderedDict(id=a["add_id"], item=a["item"], usd=float(a["ext_usd"]),
                                         basis=a["price_basis"], later=a["group"] == "later"))
        elif a["add_id"] in DRIVE_DELTA:
            d = float(a["ext_usd"]) - DRIVE_DELTA[a["add_id"]]
            if abs(d) > 0.005:
                by["interface"].append(OrderedDict(id=a["add_id"], item="longer: " + a["item"].split(":")[-1].strip(),
                                                   usd=round(d, 2), basis="difference from PR 557's line: "
                                                   + a["price_basis"]))
    return by


def plan_rows():
    prow, t = budget.compute()[:2]
    return prow, t


def baseline():
    """The fast-track branch's plan as merged before this one: PR 557's T3 plan with issue 551's scan controller."""
    saved = (budget.DECISIONS, budget.ADDS)
    budget.DECISIONS, budget.ADDS = HERE / "base" / "decisions.csv", HERE / "base" / "adds.csv"
    try:
        return budget.compute()[:2]
    finally:
        budget.DECISIONS, budget.ADDS = saved


O40_ROWS = ("B0156", "B0157", "B0158", "B0282", "B0283", "B0153", "B0213", "B0214", "B0216", "B0217", "B0218",
            "B0171", "B0188", "B0290", "B0189", "B0293", "B0281", "B0277")   # t3.py's list: the Ø40 module's rows


def t3_now(prow):
    """The T3 module's lines bought now in the re-marked plan (t3.py's variant (b) lines, at today's rows)."""
    t3v = json.load(open(FT / "budget-35k" / "out" / "t3-variants.json"))
    lines = [x for x in t3v["variants"]["b"]["lines"] if x["group"] == "T3 bed"]
    out = []
    for x in lines:
        item = x["item"]
        if item.startswith("F1e"):
            out.append(OrderedDict(item="A22: Xometry's MK-24-S block with its bore (quote Q23-3973-3309), in place "
                                   "of F1e's outside EDM and the block's bar", now=round(256.99, 2)))
            continue
        if item.startswith("G2b"):
            out.append(OrderedDict(item=item + " — later here", now=0.0, later=x["now"]))
            continue
        if item.startswith("B0247"):
            out.append(OrderedDict(item="B0247: the second cylinder — later here", now=0.0, later=x["now"]))
            continue
        out.append(OrderedDict(item=item, now=x["now"]))
    return out


def main():
    res = OrderedDict()
    res["e8_sub_size"] = E8_SUB
    res["blank"] = BLANK
    res["layout_v40"] = layout()
    res["powder"] = [powder(k) for k in MODULES]
    res["builds"] = [build("d40", "vertical", 1), build("v40", "vertical"), build("v40", "vertical", stage="B"),
                     build("t3", "flat"), build("t3", "flat", 1), build("t3tall", "vertical")]
    res["stackup_v40"] = stackup()
    res["stackup_v40_collar"] = stackup(collar=True)
    st = res["stackup_v40"]
    res["rod_v40"] = rod_checks(st["rod_below_plate"])   # the rod moves with the plate: its free length is fixed
    res["clearance_um"] = OrderedDict(
        d39_8_hot_plate_hot_bore=clearance_um(39.8, 40.0, 200, 200),
        d39_8_hot_plate_cool_bore=clearance_um(39.8, 40.0, 200, 50),
        d39_8_plate_250_bore_50=clearance_um(39.8, 40.0, 250, 50),
        d39_6_hot_plate_cool_bore=clearance_um(39.6, 40.0, 200, 50),
        d39_6_plate_250_bore_50=clearance_um(39.6, 40.0, 250, 50),
        d39_6_both_hot=clearance_um(39.6, 40.0, 200, 200),
        d39_6_both_cold=clearance_um(39.6, 40.0, 20, 20))
    v40 = res["builds"][1]
    res["heat_v40"] = heat_fin(v40["layer_s"])
    res["collision"] = collision()
    res["dead_leg_v40"] = dead_leg()
    res["bench"] = bench_table()

    prow, t = plan_rows()
    p557 = baseline()[1]
    by = adds_by_piece()
    o40 = [r for r in prow if r["bom_id"] in O40_ROWS]
    t3 = t3_now(prow)
    pieces = OrderedDict()
    pieces["interface"] = OrderedDict(now=round(sum(x["usd"] for x in by["interface"] if not x.get("later")), 2),
                                      later=round(sum(x["usd"] for x in by["interface"] if x.get("later")), 2),
                                      lines=by["interface"])
    pieces["d40"] = OrderedDict(now=round(sum(r["cost_now"] for r in o40), 2),
                                lines=[OrderedDict(id=r["bom_id"], item=r["description"][:80], usd=r["cost_now"])
                                       for r in o40])
    pieces["v40"] = OrderedDict(now=round(sum(x["usd"] for x in by["v40"] if not x.get("later")), 2),
                                lines=by["v40"])
    pieces["t3"] = OrderedDict(now=round(sum(x["now"] for x in t3), 2),
                               later=round(sum(x.get("later", 0.0) for x in t3), 2), lines=t3)
    res["pieces"] = pieces

    # offsets taken in this plan (budget-35k/decisions.csv, rows keyed below), read back from the plan rows
    keys = OrderedDict([("B0004", "the bench: the one in CB 154 (bought bench $769 if it fails the checks)"),
                        ("B0247", "argon: FT-1's own cylinder only; the second waits for the T3 header"),
                        ("G2b", "the T3 two-cylinder header: later, after the industrial hygienist's OK"),
                        ("B0520", "S22: one two-cylinder wall bracket, not two"),
                        ("B0151", "MK-15a: bracket plate drawn for the KMTS50E; the BYU drive has its own frame"),
                        ("B0152", "MK-15b: riser, the same"),
                        ("B0154", "MK-15d: the AE hold-down waits with MON5")])
    p557_rows = {r["bom_id"]: r for r in baseline()[0]}
    offs = []
    for k, what in keys.items():
        if k == "G2b":
            now_a = sum(r["cost_now"] for r in p557_rows.values() if r["order_list_id"] == "G2b")
            now_b = sum(r["cost_now"] for r in prow if r["order_list_id"] == "G2b")
        else:
            now_a = p557_rows[k]["cost_now"]
            now_b = next(r["cost_now"] for r in prow if r["bom_id"] == k)
        offs.append(OrderedDict(key=k, what=what, before=round(now_a, 2), now=round(now_b, 2),
                                saved=round(now_a - now_b, 2)))
    res["offsets"] = offs
    res["totals"] = OrderedDict(
        base=OrderedDict(now_total=p557["now_total"], headroom=p557["headroom"], later=p557["later_hardware"],
                          if_owned_fail=p557["later_if_owned_items_fail_checks"]),
        plan=OrderedDict(now_hardware=t["now_hardware"], shipping=t["now_shipping_known"], tax=t["now_sales_tax"],
                         now_total=t["now_total"], headroom=t["headroom"], later=t["later_hardware"],
                         if_owned_fail=t["later_if_owned_items_fail_checks"], passes=t["passes"]))

    # variants, each from the plan as re-marked (V1) by whole pieces
    v1 = t["now_total"]
    bench = next(o for o in offs if o["key"] == "B0004")["saved"]
    t3_inner = pieces["t3"]["now"]
    o40_gas_back = 371.29   # A02-A04, the Ø40 module's own 27 L/min line, come back without T3 (t3.py)
    tall_t3 = OrderedDict(edm=(900.0, 2500.0), hopper=150.0, feed=0.0)
    variants = OrderedDict()
    variants["V1"] = OrderedDict(name="shallow Ø40 + tall Ø40 + T3, the interface (recommended)", now=v1)
    variants["V1b"] = OrderedDict(name="V1 with the bought bench (the CB 154 bench fails its checks)", now=v1 + bench)
    variants["V2"] = OrderedDict(name="shallow Ø40 + tall Ø40 now, T3 later",
                                 now=v1 - t3_inner + o40_gas_back)
    variants["V3"] = OrderedDict(name="shallow Ø40 + T3 now, tall Ø40 later (fast-track with the offsets)",
                                 now=v1 - pieces["v40"]["now"] - pieces["interface"]["now"])
    variants["V0"] = OrderedDict(name="shallow Ø40 alone, with the offsets (the fallback)",
                                 now=v1 - pieces["v40"]["now"] - pieces["interface"]["now"] - t3_inner + o40_gas_back)
    variants["V4"] = OrderedDict(name="one tall T3 module for both, in place of the tall Ø40 and T3",
                                 now=(v1 - pieces["v40"]["now"] - 256.99 + tall_t3["edm"][0] + tall_t3["hopper"],
                                      v1 - pieces["v40"]["now"] - 256.99 + tall_t3["edm"][1] + tall_t3["hopper"]),
                                 note="plus the header and a second cylinder for every vertical build "
                                      "(1.8-1.9 cylinders): +$680 now")
    # the Nilfisk check (S20): if the lab's vacuum fails it, the NFPA 484 vacuum is bought now (ME Orders, no tax)
    s20 = [r for r in prow if r["decision"] == "S20"]
    nilfisk = round(sum(r["cost_if_check_fails"] for r in s20) * (1 + sum(budget.TAX for r in s20 if
                                                                              budget.taxable(r)) / max(len(s20), 1)), 2)
    res["nilfisk_usd"] = nilfisk
    for v in variants.values():
        n = v["now"]
        if isinstance(n, tuple):
            v["now"] = (round(n[0], 2), round(n[1], 2))
            v["headroom"] = (round(CAP - n[1], 2), round(CAP - n[0], 2))
            v["headroom_if_nilfisk_fails"] = (round(CAP - n[1] - nilfisk, 2), round(CAP - n[0] - nilfisk, 2))
        else:
            v["now"] = round(n, 2)
            v["headroom"] = round(CAP - n, 2)
            v["headroom_if_nilfisk_fails"] = round(CAP - n - nilfisk, 2)
    res["variants"] = variants

    OUT.mkdir(exist_ok=True)
    (OUT / "modules.json").write_text(json.dumps(res, indent=2, default=list) + "\n")
    write_readme(res)
    report(res)
    return res


# --- README tables -------------------------------------------------------------------------------------------------
def u(x):
    return budget.usd(x)


def md_pieces(res):
    p = res["pieces"]
    lines = ["| piece | bought now | what it is | made at BYU (labor, outside the cap) |", "|---|---:|---|---|"]
    lines.append(f"| shared interface | {u(p['interface']['now'])} now + {u(p['interface']['later'])} later | one BYU "
                 "screw drive with 120 mm of stroke (250 mm screw, 200 mm rails) hung beside the well, a Ø57 port "
                 "through the deck and box floor, a port plate per module type, a quick rod clamp, the module plug (two "
                 "heater zones, two thermocouples, an ID resistor), a 141 x 117 mm opening in the bench top for the "
                 "drive; the dead-leg purge valve and the 162 mm risers (only if no bench can be cut) wait | drive "
                 "frame, carriage arm, rod clamp, port plates T and S, the bench opening |")
    lines.append(f"| Ø40 shallow (in PR 557) | {u(p['d40']['now'])} | Xometry's MK-03 well, MK-04 heater plate, "
                 "MK-05 discs, its nozzle, collector, cup, hopper set, the Ø25 inserts | none new |")
    lines.append(f"| tall Ø40 (new) | {u(p['v40']['now'])} | a 6061 well with a Ø52 tube bored Ø40.00 through "
                 "(150 mm under the powder plane), its own Ø39.6 plate stack, rod, gland cap, 4 cartridges, a "
                 "thermocouple, the MK-41 hopper (about 275 cm3) | well and tube, plate, discs, gland cap |")
    lines.append(f"| T3 (in PR 557) | {u(p['t3']['now'])} now + {u(p['t3']['later'])} later | Xometry's MK-24-S "
                 "block, the T3 stock and hardware (F1t), 8 cartridges, the 86 L/min regulator and flowmeter, the "
                 "hopper set; the header and second cylinder wait | platen, substrates, nozzle and collector "
                 "(37-83 h) |")
    return "\n".join(lines)


def md_lines(res):
    lines = ["| line | piece | item | $ | basis |", "|---|---|---|---:|---|"]
    for piece in ("interface", "v40"):
        for x in res["pieces"][piece]["lines"]:
            amt = f"later: {x['usd']:,.2f}" if x.get("later") else f"{x['usd']:,.2f}"
            lines.append(f"| {x['id']} | {piece} | {x['item'][:110]} | {amt} | {x['basis'][:110]} |")
    return "\n".join(lines)


def md_offsets(res):
    lines = ["| row | change | fast-track, now | here, now | saved |", "|---|---|---:|---:|---:|"]
    for o in res["offsets"]:
        lines.append(f"| {o['key']} | {o['what']} | {u(o['before'])} | {u(o['now'])} | {u(o['saved'])} |")
    tot = sum(o["saved"] for o in res["offsets"])
    lines.append(f"| | **total** | | | **{u(tot)}** |")
    return "\n".join(lines)


def md_variants(res):
    nf = res["nilfisk_usd"]
    lines = ["| variant | now: hardware + known shipping + tax | under $35,000? | if the Nilfisk fails its check "
             f"(+{u(nf)} for the vacuum) |", "|---|---:|---|---|"]

    def fit(h):
        return f"yes, {u(h)} left" if h >= 0 else f"**no, {u(-h)} over**"
    pr = res["totals"]["base"]
    lines.append(f"| fast-track as merged (PR 557's shallow Ø40 + T3, issue 551's scan controller) | "
                 f"{u(pr['now_total'])} | {fit(pr['headroom'])} | {fit(pr['headroom'] - nf)} |")
    for k, v in res["variants"].items():
        n, h, hn = v["now"], v["headroom"], v["headroom_if_nilfisk_fails"]
        if isinstance(n, (list, tuple)):
            amt = f"{u(n[0])}-{u(n[1])}"
            ok = "**no**" if h[1] < 0 else ("only at the low end" if h[0] < 0 else "yes")
            okn = "**no**" if hn[1] < 0 else ("only at the low end" if hn[0] < 0 else "yes")
        else:
            amt, ok, okn = u(n), fit(h), fit(hn)
        name = f"**{k}: {v['name']}**" if k == "V1" else f"{k}: {v['name']}"
        note = f" ({v['note']})" if v.get("note") else ""
        lines.append(f"| {name}{note} | {amt} | {ok} | {okn} |")
    return "\n".join(lines)


def md_builds(res):
    lines = ["| module | bars | layers | scan + recoat per layer (s) | build (h) | argon, main flow throughout "
             "(std m3; cylinders) | argon, low flow between scans (std m3; cylinders) |", "|---|---|---:|---:|---:|---|---|"]
    for b in res["builds"]:
        m = MODULES[b["module"]]
        st = "" if b["stage"] == "A" else ", X-LSM150B"
        lines.append(f"| {m['name']}{st} | {b['bars']} {b['orientation']} | {b['layers']:,} | "
                     f"{b['scan_s']:.1f} + {b['recoat_s']:.1f} | {b['hours']:.1f} | "
                     f"{b['std_m3_full'][0]:.1f}-{b['std_m3_full'][1]:.1f}; {b['cylinders_full'][0]:.1f}-"
                     f"{b['cylinders_full'][1]:.1f} | {b['std_m3_low'][0]:.1f}-{b['std_m3_low'][1]:.1f}; "
                     f"{b['cylinders_low'][0]:.1f}-{b['cylinders_low'][1]:.1f} |")
    return "\n".join(lines)


def md_powder(res):
    lines = ["| module | build height (mm) | powder in the bed (g) | dosed, x1.8 (g) | 0.5 kg lots | hopper (cm3, g) "
             "| refills |", "|---|---:|---:|---:|---:|---|---:|"]
    for p in res["powder"]:
        m = MODULES[p["module"]]
        lines.append(f"| {m['name']} | {p['build_mm']:.0f} | {p['bed_g']:,} | {p['dosed_g']:,} | {p['lots']:.2f} | "
                     f"{p['hopper_cm3']:.0f}, {p['hopper_g']} | {p['refills']} |")
    return "\n".join(lines)


def md_bench(res):
    lines = ["| first head-to-bed mode (Hz) | recoater stop, peak (µm) | its rest 0.3 s later (µm) | fan unbalance "
             "(µm) | floor, 100 µm/s tone at the mode (µm) | floor, 100 µm/s as a 1/3-octave band: rms, 3σ (µm) "
             "| floor level that keeps 3σ under 8 µm (µm/s) | chiller 57.5 Hz (µm) |",
             "|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in res["bench"]:
        lines.append(f"| {r['f_n']:g} | {r['stop_peak_um']:.2f} | {r['stop_after_settle_um']:.3f} | {r['fan_um']:.2f} | "
                     f"{r['floor_tone_um']:.1f} | {r['floor_band_um']:.1f}, {r['floor_band_3sigma_um']:.1f} | "
                     f"{r['floor_max_um_s']:,} | {r['chiller_um']:.3f} |")
    return "\n".join(lines)


def replace_block(text, name, body):
    a, b = f"<!-- BEGIN {name} -->", f"<!-- END {name} -->"
    if a not in text:
        return text
    i, j = text.index(a) + len(a), text.index(b)
    return text[:i] + "\n" + body + "\n" + text[j:]


def write_readme(res):
    if not README.exists():
        return
    txt = README.read_text()
    for name, fn in (("pieces", md_pieces), ("lines", md_lines), ("offsets", md_offsets), ("variants", md_variants),
                     ("builds", md_builds), ("powder", md_powder), ("bench", md_bench)):
        txt = replace_block(txt, name, fn(res))
    README.write_text(txt)


def report(res):
    t = res["totals"]
    print("fast-track as merged:", t["base"])
    print("plan:  ", t["plan"])
    for k, v in res["pieces"].items():
        print(f"piece {k}: now {v['now']:.2f}" + (f", later {v['later']:.2f}" if "later" in v else ""))
    for o in res["offsets"]:
        print(f"offset {o['key']}: {o['before']:.2f} -> {o['now']:.2f} (saved {o['saved']:.2f})")
    for k, v in res["variants"].items():
        print(k, v["now"], v["headroom"], v["name"])
    for b in res["builds"]:
        print(b)
    for p in res["powder"]:
        print(p)
    for k in ("stackup_v40", "stackup_v40_collar", "rod_v40", "clearance_um", "heat_v40", "collision",
              "dead_leg_v40", "layout_v40"):
        print(k, dict(res[k]))
    for r in res["bench"]:
        print(dict(r))


if __name__ == "__main__":
    main()
