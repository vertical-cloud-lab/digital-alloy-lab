"""Powder for a build on FT-1's Ø40 bed (issue 492, from chapter 7 of the every-step video): what the hopper (MK-08)
holds, what a build doses, what the bed keeps, what goes to the overflow, and whether one fill lasts.

    python desktop-lpbf/fast-track/process/powder_budget.py     # -> out/powder_budget.json, out/powder_budget.md

Chapter 7 put the Ø40 hopper at ~30 cm3 (~42 g) against 45-50 g for the 15 mm first-coupon build, and ~25 g of excess
against a 12 cm3 overflow slot. This script redoes each number from the files it rests on:

- the hopper's and the overflow's geometry: cad/ft_model.py's P (read by AST, so CadQuery isn't needed) and
  fab/parts.py's sheet (MK-08a/b: 0.79 mm 304, the walls from the lip's bend at z 6 up to the rim);
- the dose: control/ftctl/commission.py's target (2 layers' worth a stroke) and issue 413's DEM of the parked dose
  (analysis/out/configurations/powder/dem/, read through analysis/configurations/powder_slit_dem.dose_budget);
- what the bed keeps: the first build's parts (out/scan_program.json: three 10 x 10 and two 5 x 5 mm cubes) melt to
  full density, so over them a layer takes twice the powder it takes over loose powder at 0.5 packing;
- the calibration a new lot runs first (commission.dose_calibration, dose_spread_test).

Tags: source (read from a file or a datasheet), model (arithmetic on those, or the DEM), estimate (this script's own
choices: the freeboard a moving, shaken open hopper needs, the heel left in its V, the dose's bias margin).
"""
from __future__ import annotations

import ast
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent                  # .../fast-track/process
FT = HERE.parent
OUT = HERE / "out"
CFG = FT / "analysis" / "configurations"
DEM = FT / "analysis" / "out" / "configurations" / "powder" / "dem"
BASE_RUN = DEM / ("hopper_AlSi10Mg__d40_12V_slit0.0015_z_lip0.001_l6_t_end0.65_z_top0.007_t_off0.11_t_stage0.35"
                  ".json")
LOT_RUNS = {"base": BASE_RUN,
            "fine (diameters x 0.8)": DEM / ("hopper_AlSi10Mg_fine__d40_12V_slit0.0015_z_lip0.001_l7.5_t_end0.65_"
                                             "z_top0.007_t_off0.11_t_stage0.35.json"),
            "coarse (diameters x 1.25)": DEM / ("hopper_AlSi10Mg_coarse__d40_12V_slit0.0015_z_lip0.001_l4.8_t_end0.65_"
                                                "z_top0.007_t_off0.11_t_stage0.35.json")}

# --- inputs that live in other files (read below) or in sources ---------------------------------------------------
RHO_SOLID = 2.68          # g/cm3, AlSi10Mg (commission.layer_mass_g's 2680 kg/m3)                         source
BULK = 1.40               # g/cm3, apparent density, gas-atomized AlSi10Mg (Kraner et al. 2020;
TAPPED = 1.50             # powder-deposit.md section 2's table): the hopper's fill and the overflow's powder source
PACKING_BED = 0.50        # the loose bed's packing (the configurations table's and commission.py's basis) model
PACKING_RANGE = (0.45, 0.55)                                                                             # estimate
LAYER_UM = 30.0           # process/README.md, the first build                                              source
STROKE_S = 1.70 + 0.74    # the Ø40's 66.6 mm spread at 40 mm/s and its return (powder_table.py STROKE_S)   source
OUTLET_MM = 44.42         # the slit's length inside MK-08's end walls (ft_checks.py HOPPER, budget.py)    source
DEM_PULSE_S = 0.11        # control/ftctl/config.py DOSE_S["d40"]                                           source
# issue 388's parked doses past the 0.11 s run (config.py's comment): 1.4 mg/mm at 0.06 s, 2.0 at 0.11 s, 3.0 at 0.3 s
PARKED_388 = ((0.06, 1.4), (0.11, 2.0), (0.30, 3.0))                                                     # source

# --- this script's own estimates -----------------------------------------------------------------------------------
FREEBOARD_MM = 5.0        # fill to this far under the rim: the open hopper accelerates at 1,000 mm/s2 and the
                          # parked pulse shakes its slit at 13-29 g (motor_mujoco.py, 12 V), so a brim-full fill
                          # throws powder onto the deck                                                      estimate
SLOT_TOP_MM = 5.0         # keep the overflow's powder this far under the powder plane, or the cord drags it back
DOSE_BIAS = 0.10          # the mean dose a calibrated pulse may run high, a margin (dose_spread_test checks the
                          # spread, CV < 15 %, not the mean against the target)                              estimate
HEIGHTS_MM = (35.0, 50.0, 55.0, 60.0, 65.0)   # MK-08's rim above the powder plane: as drawn until issue 492, and
                                              # the candidates this script compares (60 chosen: ft_model hopper_rim)
PACKING_SWEEP = (0.30, 0.40, 0.45, 0.50, 0.55)  # the bed's steady packing, for the overflow's margin      estimate


def literal_kwargs(path: pathlib.Path, name: str) -> dict:
    """The literal keyword values of `name = dict(...)` at module level in a Python file (others are skipped)."""
    tree = ast.parse(path.read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == name for t in node.targets) \
                and isinstance(node.value, ast.Call):
            out = {}
            for kw in node.value.keywords:
                try:
                    out[kw.arg] = ast.literal_eval(kw.value)
                except ValueError:
                    pass
            return out
    raise KeyError(f"{name} = dict(...) not found in {path}")


def literal_assign(path: pathlib.Path, name: str):
    """The literal value of `name = <literal>` at module level."""
    for node in ast.parse(path.read_text()).body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == name for t in node.targets):
            return ast.literal_eval(node.value)
    raise KeyError(f"{name} not found in {path}")


def func_defaults(path: pathlib.Path, func: str) -> dict:
    """A function's literal keyword defaults (commission.py's dose_calibration, dose_spread_test, layer_mass_g)."""
    for node in ast.parse(path.read_text()).body:
        if isinstance(node, ast.FunctionDef) and node.name == func:
            a = node.args
            names = [x.arg for x in a.args][-len(a.defaults):] if a.defaults else []
            out = {}
            for n, d in zip(names, a.defaults):
                try:
                    out[n] = ast.literal_eval(d)
                except ValueError:
                    pass
            return out
    raise KeyError(f"{func} not found in {path}")


P = literal_kwargs(FT / "cad" / "ft_model.py", "P")
SHEET_T = literal_assign(FT / "fab" / "parts.py", "SHEET_T")
CAL = func_defaults(FT / "control" / "ftctl" / "commission.py", "dose_calibration")
SPREAD = func_defaults(FT / "control" / "ftctl" / "commission.py", "dose_spread_test")
LAYER = func_defaults(FT / "control" / "ftctl" / "commission.py", "layer_mass_g")


def layer_g(plate_d_mm=None, layer_um=LAYER_UM, packing=PACKING_BED):
    """One layer's powder over the plate at the loose bed's packing: commission.layer_mass_g (0.050 g on the Ø40)."""
    d = plate_d_mm or LAYER["plate_d_mm"]
    return packing * RHO_SOLID * math.pi / 4 * d ** 2 * layer_um * 1e-3 * 1e-3


# ------------------------------------------------------------------------------------------------- the hopper
def hopper_volume_cm3(z_mm: float, rim_mm: float) -> float:
    """MK-08's inside volume up to height z above the powder plane (clipped at the rim). Inside it is
    (hl - 2t) x (hw - 2t): 18.42 x 44.42, the slit's length as PSD and ft_checks count it (ft_model draws the hopper
    46 long outside; fab/parts.py folds wall A to 46 inside, 3 % more). The V below the walls' bend line (z = vz, 6) is
    a trapezoid from the slit (1.5 between the lips' inner corners, at z = 1.0) to the inside width at the bend."""
    hl, hw, _ = P["hopper"]
    vz, slit, zl = P["hopper_v"], P["hopper_slit"], P["hopper_lip_z"]
    wx, wy = hl - 2 * SHEET_T, hw - 2 * SHEET_T
    z = min(z_mm, rim_mm)
    if z <= zl:
        return 0.0
    zv = min(z, vz)
    w_at = slit + (wx - slit) * (zv - zl) / (vz - zl)
    v = (slit + w_at) / 2 * (zv - zl) * wy
    if z > vz:
        v += wx * wy * (z - vz)
    return v / 1e3


def hopper_row(rim_mm: float) -> dict:
    """What a hopper with its rim at rim_mm holds: to the brim, filled to FREEBOARD_MM under the rim, the heel left
    in the V (the lips sit 24 deg off horizontal, flatter than the lot's ~42 deg heap, so the powder on them moves only
    while the pulse shakes it: everything below the bend line is counted as left, an estimate), and the usable rest."""
    brim = hopper_volume_cm3(rim_mm, rim_mm)
    fill = hopper_volume_cm3(rim_mm - FREEBOARD_MM, rim_mm)
    heel = hopper_volume_cm3(P["hopper_v"], rim_mm)
    return dict(rim_mm=rim_mm, brim_cm3=brim, brim_g=brim * BULK, fill_cm3=fill, fill_g=fill * BULK,
                fill_tapped_g=fill * TAPPED, heel_cm3=heel, heel_g=heel * BULK, usable_g=(fill - heel) * BULK,
                usable_brim_g=(brim - heel) * BULK, outer_cm3=_outer_cm3(rim_mm))


def _outer_cm3(rim_mm):
    """The hopper's outside envelope (walls included), the "~30 cm3" ft_model's label gives the 35 mm one."""
    hl, hw, _ = P["hopper"]
    vz, zl = P["hopper_v"], P["hopper_lip_z"]
    xl = P["hopper_slit"] / 2 + 0.8                                        # ft_model: the lips' outside corners
    return (hl * hw * (rim_mm - vz) + (hl + 2 * xl) / 2 * (vz - zl) * hw) / 1e3


# ------------------------------------------------------------------------------------------------- the overflow
def overflow_cm3() -> dict:
    """The Ø40's overflow: the slot through the well block (ft_model: x ovf_x, y +-ovf_y, the block's full height)
    and, under it, the cup MK-16 in the deck pocket (ft_model: inside x ovf_x, y +-23.5, from 1 mm over the box floor
    up to the block's underside: deck_t + so_l - 1 tall). Chapter 7, powder-deposit.md section 4 and budget.py counted
    the slot alone (12.3 cm3); the T3's figure (~20 cm3) counts its cup too."""
    x0, x1 = P["ovf_x"]
    slot = (x1 - x0) * 2 * P["ovf_y"] * P["well"][2] / 1e3
    cup_h = P["deck_t"] + P["so_l"] - 1.0
    cup = (x1 - x0) * 47.0 * cup_h / 1e3
    keep_clear = (x1 - x0) * 2 * P["ovf_y"] * SLOT_TOP_MM / 1e3
    return dict(slot_cm3=slot, cup_cm3=cup, cup_h_mm=cup_h, total_cm3=slot + cup, usable_cm3=slot + cup - keep_clear,
                usable_g=(slot + cup - keep_clear) * BULK, slot_only_g=slot * BULK)


# ------------------------------------------------------------------------------------------------- the build
def parts_area_mm2() -> float:
    sp = json.loads((HERE / "out" / "scan_program.json").read_text())
    return sum(p["sx"] * p["sy"] for p in sp["parts"].values())


def bed_keep_g(area_parts_mm2: float, packing=PACKING_BED) -> float:
    """What one layer leaves in the bed, steady state: loose powder at `packing` over the unmelted plate, and the
    layer's full-density metal over the parts (their top sinks t/packing below the powder plane each layer, so the
    blade fills t/packing there)."""
    a_plate = math.pi / 4 * LAYER["plate_d_mm"] ** 2
    t_cm = LAYER_UM * 1e-4
    return (packing * (a_plate - area_parts_mm2) + area_parts_mm2) * 1e-2 * t_cm * RHO_SOLID


def dem_doses() -> dict:
    """Issue 413's DEM of the parked dose, read through powder_slit_dem.dose_budget at the control's 0.11 s pulse
    (needs numpy). The coarse lot hadn't choked when its run ended, so its stroke's rate is carried over the rest of
    the stroke and the return: an upper estimate, and the lot the bench's zero-pulse strokes would send to the
    shutter."""
    sys.path.insert(0, str(CFG))
    try:
        import powder_slit_dem as PSD                                        # noqa: PLC0415
    except ImportError:
        return {}
    out = {}
    for lot, path in LOT_RUNS.items():
        if not path.exists():
            continue
        r = json.loads(path.read_text())
        d = PSD.dose_budget(r, DEM_PULSE_S, OUTLET_MM, LAYER["plate_d_mm"], 42.0, STROKE_S, layer_um=LAYER_UM)
        out[lot] = dict(dose_g=d["dose_g"], leak_g=d["leak_g"], per_stroke_g=d["per_stroke_g"], layers=d["layers"],
                        leak_layers=d["leak_layers"], runon_g=d["runon_g"], choked=d["runon_g"] < 1e-3,
                        run=path.name, wall_min=r.get("wall_min"))
    return out


def calibration_g(dem_base: dict | None) -> dict:
    """Powder a new lot's calibration takes from the hopper before its first build: dose_calibration's pulses x
    repeats (the base lot's dose at each pulse: issue 388's parked doses, read linearly, plus the base DEM's choke and
    leak; 0 s lets out nothing for a lot that arches) and dose_spread_test's cycles at the target dose."""
    extra = 0.0
    if dem_base:
        extra = dem_base["per_stroke_g"] - PARKED_388[1][1] * OUTLET_MM * 1e-3   # choke + leak over issue 388's 2.0
    pts = PARKED_388
    doses = {}
    for p in CAL["pulses"]:
        if p <= 0:
            doses[p] = 0.0
            continue
        if p <= pts[0][0]:
            mg = pts[0][1] * p / pts[0][0]
        else:
            mg = next(m0 + (m1 - m0) * (p - p0) / (p1 - p0) for (p0, m0), (p1, m1) in zip(pts, pts[1:]) if p <= p1)
        doses[p] = mg * OUTLET_MM * 1e-3 + max(extra, 0.0)
    target = CAL["target_layers"] * layer_g()
    cal = sum(doses.values()) * CAL["repeats"]
    test = SPREAD["cycles"] * target
    return dict(doses_g=doses, calibration_g=cal, spread_test_g=test, total_g=cal + test,
                strokes=len(CAL["pulses"]) * CAL["repeats"] + SPREAD["cycles"])


def build_case(name, layers, area_parts, dose_g, hop, ovf, cal_g=0.0):
    keep = bed_keep_g(area_parts)
    excess = max(dose_g - keep, 0.0)
    need = layers * dose_g
    return dict(name=name, layers=layers, height_mm=layers * LAYER_UM / 1e3, dose_g=dose_g, keep_g=keep,
                excess_g=excess, dosed_g=need, in_bed_g=layers * keep, to_overflow_g=layers * excess,
                to_overflow_cm3=layers * excess / BULK, overflow_used=layers * excess / ovf["usable_g"],
                overflow_lasts_layers=(ovf["usable_g"] / excess if excess > 0 else math.inf),
                hopper_needs_g=need + hop["heel_g"] + cal_g, hopper_lasts_layers=(hop["usable_g"] - cal_g) / dose_g,
                one_fill=hop["usable_g"] - cal_g >= need)


def main():
    OUT.mkdir(exist_ok=True)
    lg = layer_g()
    target = CAL["target_layers"] * lg
    dems = dem_doses()
    base = dems.get("base")
    cal = calibration_g(base)
    area = parts_area_mm2()
    a_plate = math.pi / 4 * LAYER["plate_d_mm"] ** 2
    ovf = overflow_cm3()
    hops = {f"{h:g}": hopper_row(h) for h in HEIGHTS_MM}
    rim_now, rim_new = P["hopper"][2], P.get("hopper_rim", 60.0)      # 35 (the arm's end, the rim until #492), 60
    keep = bed_keep_g(area)
    keep_range = [bed_keep_g(area, p) for p in PACKING_RANGE]

    cases = []
    for rim in (rim_now, rim_new):
        hop = hops[f"{rim:g}"]
        for layers, nm in ((167, "5 mm"), (333, "10 mm"), (500, "15 mm")):
            cases.append(dict(rim_mm=rim, **build_case(f"first coupons, {nm}", layers, area, target, hop, ovf)))
            cases.append(dict(rim_mm=rim, **build_case(f"first coupons, {nm}, new lot (calibrated on this fill)",
                                                       layers, area, target, hop, ovf, cal["total_g"])))
        cases.append(dict(rim_mm=rim, **build_case("15 mm, the dose 10 % high", 500, area, target * (1 + DOSE_BIAS),
                                                   hop, ovf)))
        cases.append(dict(rim_mm=rim, **build_case("15 mm, no parts (a bare plate)", 500, 0.0, target, hop, ovf)))
        cases.append(dict(rim_mm=rim, **build_case("15 mm, no parts, the dose 10 % high", 500, 0.0,
                                                   target * (1 + DOSE_BIAS), hop, ovf)))
    # the overflow against the bed's packing (the 15 mm first-coupon build at the target dose): 0.5 is the
    # configurations table's and commission.py's basis; PR 474's DEM lays a first layer at 0.15-0.21, so the bed's
    # steady packing could sit below 0.45 until a multilayer run or the bench says otherwise
    pack_cases = []
    for pk in PACKING_SWEEP:
        kp = bed_keep_g(area, pk)
        ex = max(target - kp, 0.0)
        pack_cases.append(dict(packing=pk, keep_g=kp, excess_g=ex, to_overflow_g=500 * ex,
                               to_overflow_cm3=500 * ex / BULK, overflow_used=500 * ex / ovf["usable_g"],
                               overflow_used_after_cal=(500 * ex + cal["total_g"]) / ovf["usable_g"],
                               overflow_fills_at_layer=(ovf["usable_g"] / ex if ex > 0 else math.inf)))
    metal_g = area * 15.0 * 1e-3 * RHO_SOLID                    # the five coupons, 15 mm tall, full density
    # chapter 7's arithmetic, for the record: 30 cm3 x 1.40; 500 x (0.100 - 0.050) to a 12 cm3 slot
    ch7 = dict(hopper_g=30.0 * BULK, need_g=(45.0, 50.0), excess_g=500 * (target - lg),
               excess_cm3=500 * (target - lg) / BULK, overflow_cm3=12.0)
    res = dict(inputs=dict(rho_solid=RHO_SOLID, bulk=BULK, tapped=TAPPED, packing_bed=PACKING_BED,
                           layer_um=LAYER_UM, plate_d_mm=LAYER["plate_d_mm"], sheet_t_mm=SHEET_T,
                           hopper=P["hopper"], hopper_v=P["hopper_v"], hopper_slit=P["hopper_slit"],
                           hopper_lip_z=P["hopper_lip_z"], ovf_x=P["ovf_x"], ovf_y=P["ovf_y"], well_h=P["well"][2],
                           freeboard_mm=FREEBOARD_MM, slot_top_mm=SLOT_TOP_MM, dose_bias=DOSE_BIAS,
                           target_layers=CAL["target_layers"], pulses=CAL["pulses"], repeats=CAL["repeats"],
                           cycles=SPREAD["cycles"], cv_limit=SPREAD["cv_limit"]),
               layer_g=lg, target_g=target, parts_mm2=area, plate_mm2=a_plate, parts_fraction=area / a_plate,
               keep_g=keep, keep_g_range=keep_range, dem=dems, calibration=cal, overflow=ovf, hoppers=hops,
               cases=cases, chapter7=ch7, rim_now_mm=rim_now, rim_new_mm=rim_new, packing_cases=pack_cases,
               coupons_metal_g=metal_g)
    (OUT / "powder_budget.json").write_text(json.dumps(res, indent=1, default=float))
    (OUT / "powder_budget.md").write_text(report(res))
    print(report(res))


def r1(x, n=1):
    return "inf" if x == math.inf else f"{x:.{n}f}"


def report(res) -> str:
    lg, tg, ovf, cal = res["layer_g"], res["target_g"], res["overflow"], res["calibration"]
    now, new = res["hoppers"][f"{res['rim_now_mm']:g}"], res["hoppers"][f"{res['rim_new_mm']:g}"]
    md = ["# Powder for a build on FT-1's Ø40 bed (issue 492)", "",
          "Made by [`powder_budget.py`](../powder_budget.py). Tags: *source* (a file or datasheet), *model* "
          "(arithmetic on those, or the DEM), *estimate* (this script's own choice).", ""]
    b15 = next(c for c in res["cases"] if c["rim_mm"] == res["rim_new_mm"] and c["name"] == "first coupons, 15 mm")
    b15n = next(c for c in res["cases"] if c["rim_mm"] == res["rim_new_mm"]
                and c["name"].startswith("first coupons, 15 mm, new lot"))
    old15 = next(c for c in res["cases"] if c["rim_mm"] == res["rim_now_mm"] and c["name"] == "first coupons, 15 mm")
    p30 = next(c for c in res["packing_cases"] if abs(c["packing"] - 0.30) < 1e-9)
    md += ["## The answer", "",
           f"- **MK-08's walls run up to {res['rim_new_mm']:g} mm** above the powder plane (were "
           f"{res['rim_now_mm']:g}); the arm, its bracket, the motor and the slit don't move. Filled to "
           f"{FREEBOARD_MM:g} mm under the rim it holds **{new['fill_g']:.0f} g**, and a 15 mm first-coupon build "
           f"(500 layers) runs on one fill: {b15['dosed_g']:.0f} g dosed plus the ~{new['heel_g']:.0f} g that stays "
           f"in the V. One fill lasts {b15['hopper_lasts_layers']:.0f} strokes ({b15n['hopper_lasts_layers']:.0f} "
           "when a new lot's calibration comes out of the same fill). Model.",
           f"- As drawn ({res['rim_now_mm']:g} mm) it filled to {now['fill_g']:.0f} g and lasted "
           f"{old15['hopper_lasts_layers']:.0f} strokes: not a 15 mm build, nor a 10 mm one. Model.",
           f"- **The overflow lasts a 15 mm build without a stop:** {b15['to_overflow_g']:.0f} g "
           f"({b15['to_overflow_cm3']:.1f} cm³) of its {ovf['usable_g']:.0f} g ({100 * b15['overflow_used']:.0f} %), "
           f"at the bed's 0.5 packing. Empty the cup before each build: a new lot's calibration leaves "
           f"{cal['total_g']:.1f} g in it. If the bed packed as loosely as 0.30 the build would send "
           f"{p30['to_overflow_g']:.0f} g and fill it at layer {p30['overflow_fills_at_layer']:.0f} of 500. Model.",
           f"- **Powder per build: {b15['dosed_g']:.0f} g dosed** for 15 mm, {b15['dosed_g'] / 1.5:.0f} g for 10 mm: "
           f"{CAL['target_layers']:g} layers' worth a stroke, the dose ftctl calibrates each lot to "
           "(`commission.dose_calibration`). The 45 g figure was `fast_track.py`'s 1.8× dose factor, which no control "
           f"code uses. Of the {b15['dosed_g']:.0f} g, the coupons keep {res['coupons_metal_g']:.0f} g as metal, the "
           f"bed keeps {b15['in_bed_g'] - res['coupons_metal_g']:.0f} g loose and the overflow takes "
           f"{b15['to_overflow_g']:.0f} g. Model.",
           f"- The taller hopper's modes and the CAD checks: [`hopper_modes.md`](hopper_modes.md), "
           "[`hopper_rim_checks.md`](hopper_rim_checks.md).", "",
           "## Inputs", "",
           "| Input | Value | Tag | From |", "|---|---|---|---|",
          f"| One 30 µm layer on the Ø{res['inputs']['plate_d_mm']:g} plate at 0.5 packing | {lg:.4f} g | model | "
          "`commission.layer_mass_g` |",
          f"| Dose a stroke: {res['inputs']['target_layers']:g} layers' worth | {tg:.3f} g | source | "
          "`commission.dose_calibration` (target_layers) |"]
    if res["dem"].get("base"):
        b = res["dem"]["base"]
        md.append(f"| The DEM's base lot at the 0.11 s pulse | {b['per_stroke_g']:.3f} g ({b['layers']:.2f} layers' "
                  f"worth; {b['leak_g']:.4f} g of it during the stroke) | model | issue 413's run, "
                  "`powder_slit_dem.dose_budget` |")
    md += [f"| The first build's parts | {res['parts_mm2']:.0f} mm² of {res['plate_mm2']:.0f} mm² "
           f"({100 * res['parts_fraction']:.0f} %) | source | `out/scan_program.json` (A, B, C 10 × 10; d, e 5 × 5) |",
           f"| Apparent / tapped density | {BULK:.2f} / {TAPPED:.2f} g/cm³ | source | Kraner et al. 2020, "
           "powder-deposit.md §2 |",
           f"| MK-08 sheet | {SHEET_T} mm 304 | source | `fab/parts.py` SHEET_T |",
           f"| Freeboard in the hopper | {FREEBOARD_MM:g} mm | estimate | open hopper, 1,000 mm/s², 13-29 g at the slit |",
           f"| Heel left in the V | everything under the bend line (z {P['hopper_v']:g}) | estimate | the lips are "
           "24° off horizontal, flatter than the lot's ~42° heap |",
           f"| Overflow kept clear under the powder plane | {SLOT_TOP_MM:g} mm | estimate | |", "",
           "## What the bed keeps and what goes to the overflow", "",
           f"Over loose powder a layer keeps {lg:.4f} g; over the parts, which melt to full density, it keeps twice "
           f"that per mm². With {100 * res['parts_fraction']:.0f} % of the plate melted a layer keeps "
           f"**{res['keep_g']:.4f} g** (model; {res['keep_g_range'][0]:.4f}-{res['keep_g_range'][1]:.4f} g at "
           f"0.45-0.55 packing), and a {tg:.3f} g dose sends **{tg - res['keep_g']:.4f} g** a stroke to the overflow, "
           f"not the {tg - lg:.3f} g that counting a bare layer gives.", "",
           "## The hopper (MK-08) by rim height", "",
           "| Rim above the powder plane (mm) | Outside envelope (cm³) | Inside to the brim (cm³ / g) | Filled to "
           f"{FREEBOARD_MM:g} mm under the rim (cm³ / g) | Heel (g) | Usable (g) | 0.100 g strokes |",
           "|---|---|---|---|---|---|---|"]
    for k, h in res["hoppers"].items():
        md.append(f"| {k} | {h['outer_cm3']:.1f} | {h['brim_cm3']:.1f} / {h['brim_g']:.1f} | {h['fill_cm3']:.1f} / "
                  f"{h['fill_g']:.1f} | {h['heel_g']:.1f} | {h['usable_g']:.1f} | {h['usable_g'] / tg:.0f} |")
    md += ["", f"All model, at {BULK:.2f} g/cm³ (tapped, {TAPPED:.2f} g/cm³: × {TAPPED / BULK:.2f}). The 35 mm row is "
           "MK-08 as drawn until issue 492: its \"~30 cm³\" is the outside envelope.", "",
           "## The overflow", "",
           f"| Part | Volume (cm³) | Tag |", "|---|---|---|",
           f"| Slot through the well block, {P['ovf_x'][1] - P['ovf_x'][0]:g} × {2 * P['ovf_y']:g} × "
           f"{P['well'][2]:g} mm | {ovf['slot_cm3']:.1f} | model (CAD) |",
           f"| Cup MK-16 under it, 7 × 47 × {ovf['cup_h_mm']:.1f} mm inside | {ovf['cup_cm3']:.1f} | model (CAD) |",
           f"| Both, less the top {SLOT_TOP_MM:g} mm of the slot | {ovf['usable_cm3']:.1f} ({ovf['usable_g']:.1f} g) | "
           "model |", "",
           "## The overflow against the bed's packing", "",
           "The 15 mm first-coupon build at the 0.100 g dose. 0.5 is the basis of `commission.layer_mass_g` and the "
           "configurations table (the lot's apparent density, 1.40 g/cm³, is 0.52 of solid). PR 474's DEM lays a single "
           "first layer at 0.15-0.21 (feed-piston/README.md §3.3); the bed packs closer as layers pile up, but no "
           "multilayer run has said how close (its 20-layer ORC job isn't started).", "",
           "| Bed packing | A layer keeps (g) | To the overflow (g / cm³) | Overflow used | With a calibration's "
           "powder left in the cup | Fills at layer |", "|---|---|---|---|---|---|"]
    for c in res["packing_cases"]:
        md.append(f"| {c['packing']:.2f} | {c['keep_g']:.4f} | {c['to_overflow_g']:.1f} / {c['to_overflow_cm3']:.1f} | "
                  f"{100 * c['overflow_used']:.0f} % | {100 * c['overflow_used_after_cal']:.0f} % | "
                  f"{'-' if c['overflow_fills_at_layer'] > 500 else f'{c['overflow_fills_at_layer']:.0f}'} |")
    md += ["", "All model, the packing an estimate.", "",
           "## A new lot's calibration", "",
           f"`dose_calibration` ({len(res['inputs']['pulses'])} pulses × {res['inputs']['repeats']}) takes about "
           f"{cal['calibration_g']:.1f} g and `dose_spread_test` ({res['inputs']['cycles']} cycles) about "
           f"{cal['spread_test_g']:.1f} g: **{cal['total_g']:.1f} g** in {cal['strokes']} strokes (model: issue 388's "
           "parked doses by pulse, the base lot). It all lands in the overflow cup, which is weighed and emptied "
           "before the build.", "",
           "## Builds", "",
           f"The 35 mm hopper fills to {now['fill_g']:.1f} g and the {res['rim_new_mm']:g} mm one to "
           f"{new['fill_g']:.1f} g ({FREEBOARD_MM:g} mm under the rim); the overflow takes {ovf['usable_g']:.1f} g.", "",
           "| Hopper rim (mm) | Build | Layers | Dosed (g) | Stays in the bed (g) | To the overflow (g / cm³) | "
           "Overflow used | Fill needed, with the heel (g) | One fill lasts (layers) | One fill? |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for c in res["cases"]:
        md.append(f"| {c['rim_mm']:g} | {c['name']} | {c['layers']} | {c['dosed_g']:.1f} | {c['in_bed_g']:.1f} | "
                  f"{c['to_overflow_g']:.1f} / {c['to_overflow_cm3']:.1f} | {100 * c['overflow_used']:.0f} % | "
                  f"{c['hopper_needs_g']:.1f} | {c['hopper_lasts_layers']:.0f} | {'yes' if c['one_fill'] else 'no'} |")
    ch = res["chapter7"]
    md += ["", "## Chapter 7's numbers, checked", "",
           "| Chapter 7 | This model | Why they differ |", "|---|---|---|",
           f"| Hopper ~30 cm³, ~42 g | {now['brim_cm3']:.1f} cm³ inside to the brim ({now['brim_g']:.1f} g); "
           f"{now['usable_g']:.1f} g usable | 30 cm³ is the outside envelope ({now['outer_cm3']:.1f} cm³); the walls, "
           "a fill short of the brim and the heel in the V take the rest |",
           f"| The build needs 45-50 g | {500 * tg:.1f} g dosed in 500 strokes | 45 g is `fast_track.py`'s 1.8× "
           "sizing; the control doses 2.0× |",
           f"| ~25 g of excess, ~18 cm³ | {500 * (tg - res['keep_g']):.1f} g, "
           f"{500 * (tg - res['keep_g']) / BULK:.1f} cm³ | the parts melt to full density and keep 28 % of the plate "
           "at twice a bare layer's powder |",
           f"| a 12 cm³ overflow slot | {ovf['total_cm3']:.1f} cm³ (slot {ovf['slot_cm3']:.1f} + cup "
           f"{ovf['cup_cm3']:.1f}) | the cup MK-16 under the slot holds powder too |"]
    return "\n".join(md) + "\n"


if __name__ == "__main__":
    main()
