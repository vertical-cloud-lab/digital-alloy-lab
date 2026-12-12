"""Headline columns of the structure area (struct/results.json: CalculiX 2.21, struct_cfg.py and struct_report.py).

Imported by columns_areas.py. Machine rows FT-0, FT-1-d40, FT-1T3 and FT-1V carry FT-1's g3 gantry and the machined MK-09,
so they show FT-1-machined's numbers (FT-1V takes no g4b number: g4b's back diagonal runs through its cube). PR266 is a
different frame and stays empty. Laser rows show the machined mount on g3 (or g4b) with that laser's head-load class:
light 0.64 kg and 2 N of fiber pull, medium 1 kg and 5 N, heavy 2 kg and 10 N (struct_report.LOAD_CLASS; the masses
other than light and every pull are estimates).
"""
from __future__ import annotations

import re

import columns as C

M, MP, LZ = "machine", "made parts", "laser"
A = "struct"


def _pick(config, metric):
    for r in C._RECS or []:
        if r.get("area") == A and r.get("config") == config and r.get("metric") == metric and r.get("value") not in (None, ""):
            return r
    return None


def _got(r):
    return None if r is None else (r["value"], r.get("status", ""), r.get("source", ""))


def by_kind(machine=None, made=None, laser=None):
    """Getter: a metric name per kind of row (None: no value for that kind)."""
    def g(row):
        metric = {"machine": machine, "made parts": made, "laser": laser}[row["kind"]]
        return _got(_pick(row["config_id"], metric)) if metric else None
    return g


def mesh_check(row):
    """The finest mesh check on g3 as drawn, bolted (middle): the change of mode 1 from h 12 mm to the finest size run."""
    best = None
    for r in C._RECS or []:
        if r.get("area") == A and r.get("config") == ("FT-1-flat" if row["config_id"] == "FT-1-flat" else "FT-1-machined"):
            m = re.fullmatch(r"mesh_check(_jmin)?_f1_change_pct_h12_to_h(\d+(?:\.\d+)?)", str(r.get("metric")))
            if m:
                rank = (1 if m.group(1) else 0, -float(m.group(2)))   # the series without spurious touches first, then the finest
                if best is None or rank > best[0]:
                    best = (rank, r)
    if best is None or row["config_id"] == "PR266":
        return None
    return _got(best[1])


C.col("struct_f1_bolted_Hz", "Hz", f"{M}|{MP}|{LZ}",
      "first natural frequency of the gantry with the scan head (60 Hz minimum): g3 frame as drawn, bolted joints as springs of middle "
      "stiffness (3 kN m/rad, 20 kN/mm), feet fixed, 12 mm C3D10. Machines with FT-1's gantry and FT-1-machined: machined MK-09 with "
      "PR 364's gusset fix; FT-1-flat: the flat-cut MK-09 with the same fix; lasers: the machined mount with the laser's head-load mass "
      "at the collimator", by_kind("gantry_f1", "gantry_f1", "gantry_f1_with_head_load"))
C.col("struct_f1_soft_joints_Hz", "Hz", f"{M}|{MP}", "as struct_f1_bolted_Hz with every bolted joint at the soft end (1 kN m/rad, 10 kN/mm): "
      "the low end of the range", by_kind("gantry_f1_joints_soft", "gantry_f1_joints_soft"))
C.col("struct_f1_rigid_joints_Hz", "Hz", f"{M}|{MP}", "as struct_f1_bolted_Hz with every joint rigid (rigid springs between the "
      "joint patches): the upper end of the range. The fully bonded mesh fails on the current model; the repo's bonded value "
      "before PR 364 was 61.9 Hz", by_kind("gantry_f1_joints_rigid", "gantry_f1_joints_rigid"))
C.col("struct_f1_g4b_Hz", "Hz", f"{M}|{MP}|{LZ}", "first natural frequency on g4b (g3 plus a low front and a back portal diagonal), bolted, "
      "brace ends stiffened (100 kN m/rad, 100 kN/mm), feet on 12-15 mm plates (struct.md's 61.6 Hz case); lasers with their head-load mass. "
      "FT-1V: none (the back diagonal runs through its cube)", by_kind("gantry_f1_g4b", "gantry_f1_g4b", "gantry_f1_g4b_with_head_load"))
C.col("struct_f1_full_head_Hz", "Hz", f"{M}|{MP}", "first natural frequency on the frame as drawn (g3), bolted (middle), with everything "
      "MK-09 carries: 10.37 kg (cad/vendor/laser-optics/FIDELITY.md: hurrySCAN, lens, input stack, collimator, lens collar, photodiode "
      "branch) in place of the 7.14 kg of scan head and lens used elsewhere", by_kind("gantry_f1_full_head", "gantry_f1_full_head"))
C.col("struct_f1_full_head_g4b_Hz", "Hz", f"{M}|{MP}", "as struct_f1_full_head_Hz on g4b (two more diagonals, stiff brace ends, thick foot "
      "plates). FT-1V: none", by_kind("gantry_f1_g4b_full_head", "gantry_f1_g4b_full_head"))
C.col("struct_lens_sag_gravity_um", "um", f"{M}|{MP}|{LZ}", "vertical drop of the lens center under gravity (frame weight and the 7.14 kg "
      "head and lens; lasers: plus their head-load mass), g3 bolted (middle): a fixed offset that focusing removes",
      by_kind("lens_sag_gravity", "lens_sag_gravity", "lens_sag_gravity_with_head_load"))
C.col("struct_spot_shift_gravity_um", "um", f"{M}|{MP}", "horizontal shift of the focus at the bed under gravity (lens shift plus tilt "
      "times 297 mm), g3 bolted (middle): a fixed offset that the scan calibration removes", by_kind("spot_shift_gravity", "spot_shift_gravity"))
C.col("struct_spot_shift_per_N_fiber_pull_um_N", "um/N", f"{M}|{MP}|{LZ}", "spot shift at the bed per newton of pull on the fiber at the "
      "collimator boot, worst direction (across the beam axis), g3 bolted (middle); static compliance of the head body",
      by_kind("spot_shift_per_N_fiber_worst", "spot_shift_per_N_fiber_worst", "spot_shift_per_N_fiber"))
C.col("struct_spot_shift_fiber_pull_um", "um", LZ, "spot shift at the bed from the fiber pull assumed for the laser's head-load class "
      "(light 2 N, medium 5 N, heavy 10 N; estimates) in the worst direction, g3 bolted (middle). Unlike gravity, this changes when the fiber moves",
      by_kind(laser="spot_shift_fiber_pull_load_class"))
C.col("struct_head_added_mass_kg", "kg", LZ, "mass the laser's head-load class adds at the collimator on top of the FEA's 7.14 kg head and "
      "lens (light 0.64 kg, FIDELITY.md; medium 1 kg and heavy 2 kg, estimates)", by_kind(laser="head_added_mass"))
C.col("struct_f1_flat_minus_machined_Hz", "Hz", MP, "first natural frequency of the flat-cut MK-09 less the machined one, g3 bolted "
      "(middle), both with the gusset fix", by_kind(made="gantry_f1_flat_minus_machined"))
C.col("struct_f1_gusset_fix_effect_Hz", "Hz", MP, "first natural frequency with PR 364's gusset fix (two trapezoid gussets over the input "
      "stack) less with three full triangular gussets, g3 bolted (middle), for this made-parts variant",
      by_kind(made="gantry_f1_gusset_fix_minus_full_gussets"))
C.col("struct_mesh_check_f1_change_pct", "%", f"{M}|{MP}|{LZ}", "mesh check: change of the first natural frequency of g3 as drawn, "
      "bolted (middle), from the 12 mm elements used for every number above to the finest size run (h 9 or 7 mm), with touches of "
      "fewer than 10 nodes a side left out when that run exists (the 9 mm mesh finds a spurious 3-node touch of a knee brace on the "
      "far-side plate); the same check applies to every row", mesh_check)
