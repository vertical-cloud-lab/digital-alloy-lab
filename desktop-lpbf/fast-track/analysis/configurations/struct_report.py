"""Configuration comparison, structure: results.json, CSVs, README tables and plots from struct_cfg.py's case files.

  /tmp/venv/bin/python desktop-lpbf/fast-track/analysis/configurations/struct_report.py [results|plots|all]

Reads /tmp/cfg-struct/cases/*.json (env CFG_STRUCT_SCRATCH) if that folder exists, else the copy kept in
analysis/out/configurations/struct/cases.json, and writes analysis/out/configurations/struct/{results.json, cases.json,
summary.csv, sweep-added-mass.csv, sweep-fiber-pull.csv, convergence.csv, tnut-range.csv, README.md} and
analysis/out/configurations/plots/struct-*.png (cfgstyle.py: 1920 x 1080 px).

How a load on the head becomes a spot shift. The head, its lens and the collimator are one rigid body in the FE. A static
job gives that body's 6 x 6 compliance C at its center of mass (cm) and its motion under gravity. A force F at a point p
is the load Q = [F, (p - cm) x F]; the body moves by [u, theta] = C Q; and a point q fixed to the body moves by
u + theta x (q - cm). The spot shift is the horizontal part of that at the focus on the bed (q = the lens axis, 297 mm
under the lens), because the collimator rides on the head: the whole beam path tilts and shifts with it.
"""
from __future__ import annotations

import csv
import json
import math
import os
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[1]
OUT = FT / "analysis" / "out" / "configurations" / "struct"
SCRATCH = pathlib.Path(os.environ.get("CFG_STRUCT_SCRATCH", "/tmp/cfg-struct"))
CASES_DIR = SCRATCH / "cases"
REPO_JSON = FT / "analysis" / "out" / "fea" / "struct-joints.json"
SRC = "analysis/configurations/struct_cfg.py"
G = 9.81
F_MIN = 60.0
MASS_KG = [0.0, 0.5, 1.0, 2.0]
PULL_N = [0.0, 5.0, 10.0, 20.0]
V_KG = 3.23                      # vendor-true payload on MK-09 (10.37 kg) less the FEA's head and lens (7.14 kg)

CONFIGS = {  # id: (mount option of struct_cfg.py, what it is)
    "FT-1-machined": ("asdrawn", "machined MK-09 as the model draws it now, with PR 364's gusset fix (the two gussets over the "
                                 "input stack are trapezoids that stop above it, the third is a full triangle)"),
    "FT-1-machined-fullgussets": ("fullgussets", "machined MK-09 with three full triangular gussets (MK-09 before PR 364's fix)"),
    "FT-1-flat": ("flat", "flat-cut MK-09 at the stock thicknesses of flat/README.md, with PR 364's gusset fix carried over (the "
                          "integration run chose the fix, so the flat gussets take the same trapezoid outline)"),
    "FT-1-flat-fullgussets": ("flat+fullgussets", "flat-cut MK-09 at stock thicknesses with three full triangular gussets, as flat/README.md draws it "
                                                  "(before PR 364's fix)"),
}
# machine rows that carry FT-1's g3 gantry and the machined MK-09 (cad/README.md: g3 is the default in S1, S2, FT-0, FT-1
# and FT-1V). FT-1V's cube is crossed by g4b's back diagonal, so it takes no g4b number. PR 266's machine is a different frame.
GANTRY_MACHINES = {"FT-0": "FT-0 carries FT-1's g3 gantry and machined MK-09 (README: FT-0 is FT-1's first half)",
                   "FT-1-d40": "FT-1 with the Ø40 bed: g3 gantry, machined MK-09",
                   "FT-1T3": "FT-1T3: the same g3 gantry and machined MK-09; the bed does not change the frame",
                   "FT-1V": "FT-1V: the g3 gantry and machined MK-09 over the cube (g4b's back diagonal runs through the cube, so no g4b number)"}
# head-load classes of lasers.csv: mass added at the collimator's center (on top of the FEA's 7.14 kg) and the fiber's pull
# at the boot (both estimates; the masses are what the modal sweep was run at or between)
LOAD_CLASS = {
    "light": (0.64, 2.0, "an affixed collimator in MK-22b: 0.64 kg (cad/vendor/laser-optics/FIDELITY.md); fiber pull 2 N (estimate: "
                         "a bare fiber held on its riser, keepouts.md)"),
    "medium": (1.0, 5.0, "a separate collimator module (HLC-8 or unknown) with its adapter: 1.0 kg (estimate); fiber pull 5 N (estimate)"),
    "heavy": (2.0, 10.0, "a QBH collimator with its armored cable's end: 2.0 kg (estimate); fiber pull 10 N (estimate: the stiffer, heavier "
                         "armored cable)"),
}
JMIN_LABEL = "g3 as drawn, bolted (middle), touches under 10 nodes left out"
CONV_FLAT = "flat-stacked mount, g3 bolted (middle), touches under 10 nodes left out"
CONV_SERIES = [  # (label, frame, mount, stiffness, mass, small touches left out, what)
    ("g3 as drawn, bolted joints (middle)", "g3", "asdrawn", "mid", None, False, "frame g3 as drawn, machined MK-09 with PR 364's gusset fix"),
    (JMIN_LABEL, "g3", "asdrawn", "mid", None, True, "frame g3 as drawn, machined MK-09 with PR 364's gusset fix"),
    (CONV_FLAT, "g3", "flat", "mid", None, True, "frame g3, flat-stacked MK-09 with the gusset fix"),
    ("g4b bolted (stiff brace ends, thick foot plates), touches under 10 nodes left out", "g4b", "asdrawn", "br_thick", None, True,
     "frame g4b, machined MK-09"),
    ("g3 bolted (middle), full head 10.37 kg, touches under 10 nodes left out", "g3", "asdrawn", "mid", "v", True,
     "frame g3, machined MK-09, the full 10.37 kg head; lens drop and spot shift are its weight through the same size's compliance"),
    ("g4b bolted (stiff brace ends, thick foot plates), full head 10.37 kg, touches under 10 nodes left out", "g4b", "asdrawn", "br_thick", "v", True,
     "frame g4b, machined MK-09, the full 10.37 kg head; lens drop and spot shift are its weight through the same size's compliance"),
    ("g3 bolted (middle), three full gussets (before the fix), touches under 10 nodes left out", "g3", "fullgussets", "mid", None, True,
     "frame g3, machined MK-09 with three full gussets"),
    ("g3 as drawn, bonded", "g3", "asdrawn", "bonded", None, False, "frame g3 as drawn, bonded"),
    # round 3 (16 -> 12 mm, and 9 mm for the 61.5 Hz case): every other case the table reports
    ("g4b, brace ends stiffened, feet fixed, full head 10.37 kg, touches under 10 nodes left out", "g4b", "asdrawn", "br", "v", True,
     "frame g4b, machined MK-09, the full 10.37 kg head; mode 1 only (no static run of this stiffness)"),
    ("g4b, every joint at the stiff end, feet fixed, full head 10.37 kg, touches under 10 nodes left out", "g4b", "asdrawn", "stiffend", "v", True,
     "frame g4b, machined MK-09, the full 10.37 kg head; mode 1 only (no static run of this stiffness)"),
    ("g3 as drawn, soft joints, touches under 10 nodes left out", "g3", "asdrawn", "soft", None, True, "frame g3, machined MK-09, soft end of the joint range"),
    ("g3 as drawn, stiff-end joints, touches under 10 nodes left out", "g3", "asdrawn", "stiffend", None, True, "frame g3, machined MK-09, stiff end of the joint range"),
    ("g3 as drawn, rigid joints, touches under 10 nodes left out", "g3", "asdrawn", "rigid", None, True, "frame g3, machined MK-09, joints rigid"),
] + [(f"{fr} {sn}, collimator {m_[1:]} kg added, touches under 10 nodes left out", fr, "asdrawn", s_, m_, True,
      f"frame {fr}, machined MK-09, {m_[1:]} kg at the collimator; mode 1 only (modal run)")
     for fr, s_, sn in (("g3", "mid", "bolted (middle)"), ("g4b", "br_thick", "bolted (stiff brace ends, thick foot plates)")) for m_ in ("c0.5", "c1", "c2")] + [
    (f"g3 bolted (middle), flat MK-09 split, slot joints {tt}, every touch tied", "g3", "flat+split", "mid", None, False,
     f"frame g3, flat-stacked MK-09 split at its T-nut-slot joints ({TT}); two gusset-to-plate touches have 5 to 9 nodes a side and are "
     "real joints, so every touch is tied at both sizes (leaving them out at 16 mm gives the same mode 1 to 0.001 Hz)", t_)
    for t_, tt, TT in (("rigid", "rigid", "rigid"), ("1e6", "loose", "1 kN m/rad, 10 kN/mm"))]
LASERS_CSV = FT / "analysis" / "out" / "configurations" / "lasers.csv"


def lasers():
    try:
        with open(LASERS_CSV, newline="") as f:
            return [dict(laser_id=r["laser_id"], head_load=r.get("head_load", ""), name=r.get("name", "")) for r in csv.DictReader(f)]
    except Exception:  # noqa: BLE001
        return []


def interp(xs, ys, x):
    """Linear interpolation over the points that exist (None skipped); None if x is outside them."""
    pts = [(a, b) for a, b in zip(xs, ys) if b is not None]
    for (a0, b0), (a1, b1) in zip(pts[:-1], pts[1:]):
        if a0 <= x <= a1:
            return b0 + (b1 - b0) * (x - a0) / (a1 - a0) if a1 > a0 else b0
    for a, b in pts:
        if abs(a - x) < 1e-9:
            return b
    return None
VIEWS = [  # (metric suffix, frame, stiffness case, text)
    ("", "g3", "mid", "g3 frame as drawn, bolted joints as springs (single brackets, middle: 3 kN m/rad and 20 kN/mm per joint), feet fixed"),
    ("_bonded", "g3", "bonded", "g3 frame as drawn, every joint bonded (one fused mesh)"),
    ("_g4b", "g4b", "br_thick", "g4b frame (g3 + lower front and back portal diagonals), bolted joints, brace ends stiffened "
                                 "(100 kN m/rad, 100 kN/mm), feet on thick plates (100 kN m/rad, 100 kN/mm)"),
]
STIFF_TEXT = {
    "mid": "single brackets, middle (3 kN m/rad, 20 kN/mm), feet fixed",
    "soft": "single brackets, soft end (1 kN m/rad, 10 kN/mm), feet fixed",
    "stiffend": "single brackets, stiff end (10 kN m/rad, 50 kN/mm), feet fixed",
    "rigid": "rigid springs (the joint model's stiff end), feet fixed",
    "mid_thick": "middle, feet on thick plates (100 kN m/rad, 100 kN/mm)",
    "mid_plate": "middle, feet on bolted plates (30 kN m/rad, 50 kN/mm)",
    "br": "middle, brace ends stiffened (100 kN m/rad, 100 kN/mm), feet fixed",
    "br_thick": "middle, brace ends stiffened, feet on thick plates",
    "br_plate": "middle, brace ends stiffened, feet on bolted plates",
    "bonded": "every joint bonded",
}
TNUT_TEXT = {"1e3": "1 N m/rad, 10 N/mm (a probe, 1,000 times softer)", "rigid": "rigid", "1e8": "100 kN m/rad, 100 kN/mm", "1e7": "10 kN m/rad, 50 kN/mm", "3e6": "3 kN m/rad, 20 kN/mm",
             "1e6": "1 kN m/rad, 10 kN/mm"}


def key(frame, mount, h, s, tnut=None, mass=None, model="cur"):
    k = f"{model}_{frame}_{mount.replace('+', '-')}_h{h:g}_{s}"
    if tnut is not None:
        k += f"_tnut{tnut}"
    if mass:
        k += f"_m{mass}"
    return k


def load_cases():
    cases = {}
    if CASES_DIR.is_dir() and any(CASES_DIR.glob("*.json")):
        for p in sorted(CASES_DIR.glob("*.json")):
            try:
                c = json.loads(p.read_text())
                cases[c["key"]] = c
            except Exception:  # noqa: BLE001
                pass
    elif (OUT / "cases.json").exists():
        cases = json.loads((OUT / "cases.json").read_text())["cases"]
    return cases


def ok(cases, k):
    c = cases.get(k)
    return c if c and c.get("status") == "ok" else None


def freqs(cases, k):
    c = ok(cases, k)
    return c["modal"]["freqs_hz"] if c and "modal" in c else None


def statics(c):
    """Lens and spot numbers of one case with a static job."""
    st, pts = c["static"], c["pts"]
    C = np.array(st["compliance"])
    cm = np.array(pts["cm"])

    def at(u, th, p):
        return np.asarray(u) + np.cross(th, np.asarray(p) - cm)

    def resp(F, p):
        F = np.asarray(F, float)
        r = C @ np.concatenate([F, np.cross(np.asarray(p) - cm, F)])
        return r[:3], r[3:]
    ug, tg = np.array(st["gravity"]["u_cm"]), np.array(st["gravity"]["theta"])
    lens, bed = at(ug, tg, pts["c_lens"]), at(ug, tg, pts["bed"])
    o = dict(lens_sag_um=-lens[2] * 1e3, lens_shift_um=math.hypot(lens[0], lens[1]) * 1e3, lens_shift_xy_um=[lens[0] * 1e3, lens[1] * 1e3],
             lens_tilt_urad=math.hypot(tg[0], tg[1]) * 1e6, tilt_xy_urad=[tg[0] * 1e6, tg[1] * 1e6], yaw_urad=tg[2] * 1e6,
             spot_gravity_um=math.hypot(bed[0], bed[1]) * 1e3, spot_gravity_xy_um=[bed[0] * 1e3, bed[1] * 1e3], defocus_gravity_um=bed[2] * 1e3,
             k_head_N_per_um=[1e-3 / C[i, i] for i in range(3)], asym=st.get("asym"))
    if "fiber_exit" in pts:
        ax = pts.get("collimator_axis", "z")
        per = {}
        for d, e in zip("xyz", np.eye(3)):
            u, th = resp(e, pts["fiber_exit"])
            b = at(u, th, pts["bed"])
            per[d] = dict(spot_um_per_N=math.hypot(b[0], b[1]) * 1e3, xy=[b[0] * 1e3, b[1] * 1e3], defocus_um_per_N=b[2] * 1e3,
                          tilt_urad_per_N=math.hypot(th[0], th[1]) * 1e6)
        o["pull"] = per
        o["pull_along"] = per[ax]["spot_um_per_N"]
        o["pull_across"] = {d: per[d]["spot_um_per_N"] for d in "xyz" if d != ax}
        o["pull_across_max"] = max(o["pull_across"].values())
        o["pull_axis"] = ax
        u, th = resp([0, 0, -G], pts["collimator"])
        b = at(u, th, pts["bed"])
        o["spot_um_per_kg"] = math.hypot(b[0], b[1]) * 1e3
        o["spot_xy_um_per_kg"] = [b[0] * 1e3, b[1] * 1e3]
        o["sag_um_per_kg"] = -at(u, th, pts["c_lens"])[2] * 1e3
        o["tilt_urad_per_kg"] = math.hypot(th[0], th[1]) * 1e6
        dm_off = np.array([-55.9, -5.2, -8.0]) * 10.37 / V_KG
        u, th = resp([0, 0, -G * V_KG], cm + dm_off)
        bv = at(u, th, pts["bed"])
        o["spot_vendor_um"] = math.hypot(bv[0], bv[1]) * 1e3
        o["spot_vendor_xy_um"] = [bv[0] * 1e3, bv[1] * 1e3]
        o["spot_gravity_vendor_um"] = math.hypot(bed[0] + bv[0], bed[1] + bv[1]) * 1e3      # gravity with the vendor-true payload
        o["tilt_vendor_urad"] = math.hypot(tg[0] + th[0], tg[1] + th[1]) * 1e6
        o["sag_vendor_um"] = -(lens[2] + at(u, th, pts["c_lens"])[2]) * 1e3
    return o


def mode_text(md):
    if not md:
        return ""
    u, th = np.array(md.get("fit_u_cm", md["u_cm"])), np.array(md.get("fit_theta", md["theta"]))
    ax = "xyz"[int(np.argmax(np.abs(u)))]
    rot = "xyz"[int(np.argmax(np.abs(th)))]
    names = dict(x="x (along the cross-beams)", y="y (fore-aft)", z="z (vertical)")
    t = f"head moves mostly in {names[ax]}, turning about {rot}"
    if md.get("max_in"):
        t += f"; largest motion in {md['max_in'].split(',')[0][:60]}"
    return t


def rec(R, config, metric, value, unit, note, status="simulated", source=SRC, digits=2):
    if value is None:
        return
    R.append(dict(config=config, metric=metric, value=round(float(value), digits), unit=unit, status=status, source=source, note=note))


def build(cases):
    R, sweeps, conv, extra = [], {}, [], {}
    h0 = 12
    # ---------------- per configuration ----------------
    for cid, (mount, text) in CONFIGS.items():
        for suf, frame, s, vtext in VIEWS:
            k = key(frame, mount, h0, s)
            c = ok(cases, k)
            if not c:
                continue
            note = f"{vtext}; {h0} mm C3D10, {c['nodes']} nodes; case {k}"
            if "modal" in c:
                f = c["modal"]["freqs_hz"]
                for i in range(3):
                    rec(R, cid, f"gantry_f{i + 1}{suf}", f[i], "Hz", note + (("; " + mode_text(c["modal"]["modes"][i])) if c["modal"].get("modes") else ""))
            if "static" in c:
                s_ = statics(c)
                gnote = note + "; gravity on the frame and the 7.14 kg head and lens; a static offset that calibration removes"
                rec(R, cid, f"lens_sag_gravity{suf}", s_["lens_sag_um"], "um", gnote + "; vertical drop of the lens center")
                rec(R, cid, f"lens_shift_gravity{suf}", s_["lens_shift_um"], "um", gnote + f"; horizontal shift of the lens center, x {s_['lens_shift_xy_um'][0]:.2f}, y {s_['lens_shift_xy_um'][1]:.2f}")
                rec(R, cid, f"lens_tilt_gravity{suf}", s_["lens_tilt_urad"], "urad", gnote + f"; about x {s_['tilt_xy_urad'][0]:.1f}, about y {s_['tilt_xy_urad'][1]:.1f}, yaw {s_['yaw_urad']:.1f}")
                rec(R, cid, f"spot_shift_gravity{suf}", s_["spot_gravity_um"], "um", gnote + f"; lens shift + tilt x 297 mm, at the bed: x {s_['spot_gravity_xy_um'][0]:.2f}, y {s_['spot_gravity_xy_um'][1]:.2f}")
                if "pull" in s_:
                    pn = note + f"; force at the fiber's exit from the collimator boot; the collimator's axis is {s_['pull_axis']}"
                    rec(R, cid, f"spot_shift_per_N_fiber_along{suf}", s_["pull_along"], "um/N", pn + " (pull along the beam axis)", digits=4)
                    rec(R, cid, f"spot_shift_per_N_fiber_worst{suf}", s_["pull_across_max"], "um/N", pn + " (the worse of the two directions across the beam axis)", digits=4)
                    for d, v in s_["pull_across"].items():
                        rec(R, cid, f"spot_shift_per_N_fiber_across_{d}{suf}", v, "um/N", pn + f" (pull across the beam axis, along {d})", digits=4)
                    rec(R, cid, f"spot_shift_per_kg_at_collimator{suf}", s_["spot_um_per_kg"], "um/kg", note + "; weight of a mass at the collimator's center", digits=3)
                    rec(R, cid, f"spot_shift_gravity_vendor_payload{suf}", s_["spot_gravity_vendor_um"], "um", note + "; gravity with the vendor-true payload "
                        "(10.37 kg on MK-09, FIDELITY.md) in place of 7.14 kg: the extra 3.23 kg's weight through the compliance matrix")
    # baseline range and feet (machined as drawn; the flat mount where run)
    for cid_, mnt in (("FT-1-machined", "asdrawn"), ("FT-1-flat", "flat")):
        for s in ("rigid", "stiffend", "soft", "mid_thick", "mid_plate"):
            f = freqs(cases, key("g3", mnt, h0, s))
            if f:
                for i in range(3):
                    rec(R, cid_, f"gantry_f{i + 1}_joints_{s}", f[i], "Hz", f"g3 frame, {CONFIGS[cid_][1]}, {STIFF_TEXT[s]}; {h0} mm C3D10")
    for s in ("br", "br_plate"):
        f = freqs(cases, key("g4b", "asdrawn", h0, s))
        if f:
            for i in range(3):
                rec(R, "FT-1-machined", f"gantry_f{i + 1}_g4b_joints_{s}", f[i], "Hz", f"g4b frame, {STIFF_TEXT[s]}; {h0} mm C3D10")
    # flat far-side plate in 1/2 in.
    for suf, frame, s, vtext in VIEWS:
        f = freqs(cases, key(frame, "flat+far12", h0, s))
        if f:
            rec(R, "FT-1-flat", f"gantry_f1{suf}_far_plate_half_inch", f[0], "Hz", f"{vtext}; the far-side plate MK-09f in 1/2 in. instead of 3/8 in.")
    f = freqs(cases, key("g3", "nogussets", h0, "mid"))
    if f:
        rec(R, "FT-1-machined", "gantry_f1_no_gussets", f[0], "Hz", "bound: MK-09 with no gussets at all; g3 frame, bolted joints (middle), feet fixed")
    # ---------------- the older model: from the repo, and re-run here ----------------
    try:
        RJ = json.loads(REPO_JSON.read_text())["runs"]
        for metric, rk, t in (("gantry_f1_bonded", "bonded_h12_inertia", "g3, bonded"), ("gantry_f1", "joints_h12_kr3e6_kt2e4", "g3, bolted (middle), feet fixed"),
                              ("gantry_f1_g4b", "variant_front_lower_back_g4b_h12_kr3e6_braces1e8_base1e8", "g4b, brace ends stiffened, thick foot plates")):
            if rk in RJ:
                rec(R, "FT-1-machined-round3", metric, RJ[rk]["freqs_hz"][0], "Hz", f"{t}; round 3 (2026-11-28) on the model before PR 364 (commit {RJ[rk].get('commit')}); 12 mm mesh",
                    status="from repo", source=f"analysis/out/fea/struct-joints.json:{rk}")
    except Exception:  # noqa: BLE001
        RJ = {}
    for metric, k, t in (("gantry_f1_bonded", key("g3", "asdrawn", h0, "bonded", model="old"), "g3, bonded"),
                         ("gantry_f1", key("g3", "asdrawn", h0, "mid", model="old"), "g3, bolted (middle), feet fixed"),
                         ("gantry_f1_g4b", key("g4b", "asdrawn", h0, "br_thick", model="old"), "g4b, brace ends stiffened, thick foot plates")):
        f = freqs(cases, k)
        if f:
            rec(R, "FT-1-machined-round3", metric + "_rerun", f[0], "Hz", f"{t}; this wrapper on cad/ft_model.py of commit 959dc7f6 (before PR 364), a check that it reproduces the repo's number")
    # ---------------- sweeps: added mass and fiber pull ----------------
    detail = {}
    for label, frame, s in (("g3_bolted", "g3", "mid"), ("g4b_bolted_thick_plates", "g4b", "br_thick")):
        base = ok(cases, key(frame, "asdrawn", h0, s))
        if not base:
            continue
        st = statics(base) if "static" in base else None
        d = dict(config="FT-1-machined", frame=frame, joints=STIFF_TEXT[s], added_mass_kg=MASS_KG)
        for pay, pre in (("fea_payload_7.14kg", ""), ("vendor_payload_10.37kg", "v")):
            fs = []
            for mkg in MASS_KG:
                ms = (pre + ("+" if pre and mkg else "") + (f"c{mkg:g}" if mkg else "")) or None
                f = freqs(cases, key(frame, "asdrawn", h0, s, mass=ms))
                fs.append(f[:3] if f else None)
            d[pay] = dict(f1_Hz=[x[0] if x else None for x in fs], f2_Hz=[x[1] if x else None for x in fs], f3_Hz=[x[2] if x else None for x in fs])
            if st:
                extra_um = st["spot_vendor_um"] if pre else 0.0
                bx = np.array(st["spot_vendor_xy_um"]) if pre else np.zeros(2)
                d[pay]["spot_shift_um_from_added_weight"] = [round(float(np.hypot(*(bx + np.array(st["spot_xy_um_per_kg"]) * mkg))), 3) for mkg in MASS_KG]
                d[pay]["note"] = ("spot shift = the weight of the added mass" + (" and of the 3.23 kg vendor-true extra" if pre else "") +
                                  " through the static compliance, relative to the 7.14 kg FEA payload under gravity")
                _ = extra_um
        if st:
            d["fiber_pull_N"] = PULL_N
            d["pull_axis"] = st["pull_axis"]
            d["spot_shift_um_pull_along_beam_axis"] = [round(st["pull_along"] * p, 3) for p in PULL_N]
            for dd, v in st["pull_across"].items():
                d[f"spot_shift_um_pull_across_{dd}"] = [round(v * p, 3) for p in PULL_N]
            d["spot_shift_um_per_N"] = dict(along=round(st["pull_along"], 4), **{f"across_{k_}": round(v, 4) for k_, v in st["pull_across"].items()})
        detail[label] = d
        for pay, pre in (("fea_payload_7.14kg", ""), ("vendor_payload_10.37kg", "_vendor_payload")):
            for mkg, f1 in zip(MASS_KG, d[pay]["f1_Hz"]):
                if f1 is not None and (mkg or pre):
                    rec(R, "FT-1-machined", f"gantry_f1{'_g4b' if frame == 'g4b' else ''}{pre}_plus_{mkg:g}kg_at_collimator", f1, "Hz",
                        f"{frame} frame, {STIFF_TEXT[s]}; {'10.37 kg vendor-true payload (FIDELITY.md)' if pre else '7.14 kg head and lens'} plus {mkg:g} kg at the collimator's center")
    if detail:
        prim = detail.get("g3_bolted") or next(iter(detail.values()))
        sweeps = dict(primary="g3 frame as drawn (the model's default), bolted joints (middle), FT-1-machined; added mass on the FEA's 7.14 kg payload; "
                              "fiber pull across the beam axis (the larger of the two directions)",
                      added_mass_kg=MASS_KG, f1_Hz=prim["fea_payload_7.14kg"]["f1_Hz"], fiber_pull_N=PULL_N,
                      spot_shift_um=max(([prim.get(f"spot_shift_um_pull_across_{dd}") for dd in "xyz" if prim.get(f"spot_shift_um_pull_across_{dd}")] or [None]),
                                        key=lambda v: v[-1] if v else -1), detail=detail)
    # ---------------- convergence ----------------
    series = {}

    def small_touch(c_):
        return any(min(j_.get("nodes", [99, 99])) < 10 for j_ in c_.get("joints", []))

    def pick_case(frame, mount, h, s, mass, jmin, tnut=None):
        if not jmin:
            return ok(cases, key(frame, mount, h, s, tnut=tnut, mass=mass))
        c_ = ok(cases, key(frame, mount, h, s, tnut=tnut, mass=mass) + "_jmin10")
        c0 = ok(cases, key(frame, mount, h, s, tnut=tnut, mass=mass))
        if not c_ and c0 and not small_touch(c0):
            c_ = c0
        if c_ and mass and not c_.get("joints"):
            c_ = None
        return c_

    JM = "touch joints with fewer than 10 nodes a side left out at every size; "
    for label, frame, mount, s, mass, jmin, what, *opt in CONV_SERIES:
        tnut = opt[0] if opt else None
        rows = []
        for h in (20, 16, 12, 10, 9, 8, 7, 6):
            c = pick_case(frame, mount, h, s, mass, jmin, tnut)
            if not c:
                continue
            st = {}
            if "static" in c:
                st = statics(c)
            elif mass == "v":       # the full head: its weight through the compliance of the same mesh size's case without the mass
                b_ = pick_case(frame, mount, h, s, None, jmin)
                if b_ and "static" in b_:
                    s0 = statics(b_)
                    st = dict(lens_sag_um=s0.get("sag_vendor_um"), spot_gravity_um=s0.get("spot_gravity_vendor_um"), lens_tilt_urad=s0.get("tilt_vendor_urad"))
            rows.append(dict(h=h, key=c["key"], nodes=c["nodes"], f1=c["modal"]["freqs_hz"][0], f2=c["modal"]["freqs_hz"][1], f3=c["modal"]["freqs_hz"][2],
                             lens_sag_um=st.get("lens_sag_um"), spot_gravity_um=st.get("spot_gravity_um"), lens_tilt_urad=st.get("lens_tilt_urad"),
                             pull_across_max=st.get("pull_across_max"), ccx_s=(c["modal"]["ccx_s"], c.get("static", {}).get("ccx_s"))))
        if label == JMIN_LABEL and not any(r_["h"] < 12 for r_ in rows):
            continue
        if len(rows) < 2:
            continue
        series[label] = rows
        for a, b in zip(rows[:-1], rows[1:]):
            for metric, unit in (("f1", "Hz"), ("f2", "Hz"), ("f3", "Hz"), ("lens_sag_um", "um"), ("spot_gravity_um", "um"), ("lens_tilt_urad", "urad"),
                                 ("pull_across_max", "um_N")):
                if a.get(metric) and b.get(metric):
                    conv.append(dict(case=label, metric={"pull_across_max": "spot_shift_per_N_fiber_um_N"}.get(metric, f"{metric}" + ("" if metric.endswith("um") or metric.endswith("urad") else f"_{unit}")),
                                     coarse_h_mm=a["h"], fine_h_mm=b["h"], coarse=round(a[metric], 3), fine=round(b[metric], 3),
                                     change_pct=round((b[metric] - a[metric]) / a[metric] * 100, 2), coarse_nodes=a["nodes"], fine_nodes=b["nodes"],
                                     note=("CalculiX 2.21, C3D10; " + (JM if jmin else "every touch the joint finder sees is tied (the 9 mm mesh adds a 3-node touch of knee brace 5 on the far-side plate); ")
                                           + what + "; every reported case uses h 12 mm; "
                                           + {"f1": "mode 1", "f2": "mode 2", "f3": "mode 3", "lens_sag_um": "lens drop under gravity",
                                              "spot_gravity_um": "spot shift at the bed under gravity", "lens_tilt_urad": "lens tilt under gravity",
                                              "pull_across_max": "spot shift at the bed per newton of fiber pull, the worse direction across the beam axis"}[metric])))
    # flat minus machined at each mesh size (like for like: both with small touches left out)
    fm = {r_["h"]: r_ for r_ in series.get(CONV_FLAT, [])}
    mm = {r_["h"]: r_ for r_ in series.get(JMIN_LABEL, []) or series.get("g3 as drawn, bolted joints (middle)", [])}
    diff = [(h, fm[h]["f1"] - mm[h]["f1"], fm[h]["nodes"], mm[h]["nodes"]) for h in sorted(fm, reverse=True) if h in mm]
    extra["flat_minus_machined_by_mesh"] = [dict(h=h, f1_diff_Hz=round(d, 3), flat_nodes=n1, machined_nodes=n2) for h, d, n1, n2 in diff]
    for (h1, d1, n1, _), (h2, d2, n2, _) in zip(diff[:-1], diff[1:]):
        conv.append(dict(case="flat-stacked minus machined mount, g3 bolted (middle)", metric="f1_flat_minus_machined_Hz", coarse_h_mm=h1, fine_h_mm=h2,
                         coarse=round(d1, 3), fine=round(d2, 3), change_pct=round((d2 - d1) / abs(d1) * 100, 1) if abs(d1) > 1e-6 else None,
                         coarse_nodes=n1, fine_nodes=n2,
                         note="difference of mode 1, flat-stacked less machined MK-09, both on g3 bolted (middle) with small touches left out; "
                              "coarse and fine are the differences in Hz at each size; nodes are the flat model's"))
    extra["convergence_series"] = series
    # ---------------- T-nut-slot joints ----------------
    tn = {}
    for label, frame, mount, s in (("g3 bolted (middle), flat MK-09 split", "g3", "flat+split", "mid"),
                                   ("g4b bolted, thick plates, flat MK-09 split", "g4b", "flat+split", "br_thick"),
                                   ("g3 bolted (middle), machined-thickness MK-09 split", "g3", "split", "mid")):
        rows = []
        for t in ("rigid", "1e8", "1e7", "3e6", "1e6", "1e3"):
            c = ok(cases, key(frame, mount, h0, s, tnut=t))
            if c:
                st = statics(c) if "static" in c else {}
                rows.append(dict(tnut=t, text=TNUT_TEXT[t], f1=c["modal"]["freqs_hz"][0], f2=c["modal"]["freqs_hz"][1], f3=c["modal"]["freqs_hz"][2],
                                 lens_sag_um=st.get("lens_sag_um"), lens_tilt_urad=st.get("lens_tilt_urad"), spot_gravity_um=st.get("spot_gravity_um"),
                                 pull_across_max=st.get("pull_across_max"), n_tnut_joints=c["joint_classes"].get("tnut")))
        if rows:
            tn[label] = rows
    extra["tnut"] = tn
    for label, cid, sufx in (("g3 bolted (middle), flat MK-09 split", "FT-1-flat", ""), ("g4b bolted, thick plates, flat MK-09 split", "FT-1-flat", "_g4b")):
        for r_ in tn.get(label, []):
            rec(R, cid, f"gantry_f1{sufx}_tnut_joints_{r_['tnut']}", r_["f1"], "Hz",
                f"{label}: flange plate, top flange and each gusset meshed apart and joined by one spring set per interface ({r_['text']} per T-nut-slot joint); "
                "compare with the 'rigid' row of the same split model, not with the bonded mount")
            if r_.get("spot_gravity_um") is not None:
                rec(R, cid, f"spot_shift_gravity{sufx}_tnut_joints_{r_['tnut']}", r_["spot_gravity_um"], "um", f"{label}, T-nut-slot joints {r_['text']}")
                rec(R, cid, f"lens_tilt_gravity{sufx}_tnut_joints_{r_['tnut']}", r_["lens_tilt_urad"], "urad", f"{label}, T-nut-slot joints {r_['text']}")
    # ---------------- the gusset fix, and flat against machined ----------------
    val = {(r["config"], r["metric"]): r for r in R}
    for cid, fix, full in (("FT-1-machined", "FT-1-machined", "FT-1-machined-fullgussets"), ("FT-1-flat", "FT-1-flat", "FT-1-flat-fullgussets")):
        for suf, frame, s, vtext in VIEWS:
            a, b = val.get((fix, f"gantry_f1{suf}")), val.get((full, f"gantry_f1{suf}"))
            if a and b:
                rec(R, cid, f"gantry_f1{suf}_gusset_fix_minus_full_gussets", a["value"] - b["value"], "Hz",
                    f"{vtext}; mode 1 with PR 364's trapezoid gussets ({a['value']:.2f} Hz) less with three full triangles ({b['value']:.2f} Hz)")
    for suf, frame, s, vtext in VIEWS:
        a, b = val.get(("FT-1-flat", f"gantry_f1{suf}")), val.get(("FT-1-machined", f"gantry_f1{suf}"))
        if a and b:
            rec(R, "FT-1-flat", f"gantry_f1{suf}_flat_minus_machined", a["value"] - b["value"], "Hz",
                f"{vtext}; flat-cut MK-09 ({a['value']:.2f} Hz) less machined MK-09 ({b['value']:.2f} Hz), both with the gusset fix")
        for m_ in ("lens_sag_gravity", "spot_shift_gravity", "spot_shift_per_N_fiber_across_x"):
            a, b = val.get(("FT-1-flat", f"{m_}{suf}")), val.get(("FT-1-machined", f"{m_}{suf}"))
            if a and b:
                rec(R, "FT-1-flat", f"{m_}{suf}_flat_minus_machined", a["value"] - b["value"], a["unit"], f"{vtext}; flat less machined", digits=4)
    # ---------------- mesh check, as records ----------------
    for label, sname, cfg_ in (("g3 as drawn, bolted joints (middle)", "mid", "FT-1-machined"), (JMIN_LABEL, "jmin", "FT-1-machined"),
                               ("g3 as drawn, bonded", "bonded", "FT-1-machined"), (CONV_FLAT, "jmin", "FT-1-flat")):
        rows = series.get(label, [])
        hs = [r_["h"] for r_ in rows]
        if 12 in hs and len(rows) >= 2:
            fine = rows[-1]
            base = rows[hs.index(12)]
            if fine["h"] < 12:
                for m_, unit in (("f1", "Hz"), ("lens_sag_um", "um"), ("spot_gravity_um", "um"), ("pull_across_max", "um/N")):
                    if base.get(m_) and fine.get(m_):
                        rec(R, cfg_, f"mesh_check{'' if sname == 'mid' else '_' + sname}_{m_}_change_pct_h12_to_h{fine['h']:g}",
                            (fine[m_] - base[m_]) / base[m_] * 100, "%",
                            f"{label}: {m_} at h 12 mm ({base['nodes']} nodes) {base[m_]:.3f}, at h {fine['h']:g} mm ({fine['nodes']} nodes) {fine[m_]:.3f}; "
                            f"sizes run: {', '.join(f'{x:g}' for x in hs)} mm", digits=3)
    # ---------------- the full head: everything MK-09 carries (10.37 kg) ----------------
    FH = ("10.37 kg on MK-09 in place of 7.14 kg (cad/vendor/laser-optics/FIDELITY.md, 'What the head plate carries': hurrySCAN 5.8, "
          "LINOS lens 1.34, input stack 1.82, collimator in MK-22b 0.64, lens collar and switch 0.53, MON4 photodiode branch 0.24 kg), "
          "the extra 3.23 kg as one point mass placed so the center of gravity moves as FIDELITY.md gives")
    for cid_, mnt in (("FT-1-machined", "asdrawn"), ("FT-1-flat", "flat")):
        for sfx, frame, s in (("", "g3", "mid"), ("_g4b", "g4b", "br_thick"), ("_joints_stiffend", "g3", "stiffend"), ("_joints_rigid", "g3", "rigid"),
                              ("_g4b_joints_stiffend", "g4b", "stiffend"), ("_g4b_joints_br", "g4b", "br"), ("_g4b_joints_rigid", "g4b", "rigid")):
            f = freqs(cases, key(frame, mnt, h0, s, mass="v"))
            if f:
                rec(R, cid_, f"gantry_f1{sfx}_full_head", f[0], "Hz", f"{frame} frame, {STIFF_TEXT.get(s, s)}; {FH}; {h0} mm C3D10")
    # ---------------- machine rows that share the gantry ----------------
    base_recs = [r for r in R if r["config"] == "FT-1-machined" and not r["metric"].startswith("mesh_check")]
    for mid, why in GANTRY_MACHINES.items():
        for r in base_recs:
            if mid == "FT-1V" and "g4b" in r["metric"]:
                continue
            R.append(dict(r, config=mid, note=f"{why}; same result as FT-1-machined. {r['note']}"))
    # ---------------- laser rows: each laser's head-load class ----------------
    for la in lasers():
        cls = (la["head_load"].split(":")[0].strip().lower() or "medium")
        if cls not in LOAD_CLASS:
            continue
        mkg, pull, ctext = LOAD_CLASS[cls]
        lid = la["laser_id"]
        R.append(dict(config=lid, metric="head_load_class", value=cls, unit="", status="from repo", source="analysis/out/configurations/lasers.csv",
                      note=la["head_load"], load_class=cls))
        rec(R, lid, "head_added_mass", mkg, "kg", ctext, status="estimate" if cls != "light" else "from repo")
        rec(R, lid, "fiber_pull_assumed", pull, "N", ctext, status="estimate")
        for label, sfx in (("g3_bolted", ""), ("g4b_bolted_thick_plates", "_g4b")):
            d = detail.get(label)
            if not d:
                continue
            f1 = interp(MASS_KG, d["fea_payload_7.14kg"]["f1_Hz"], mkg)
            exact = mkg in MASS_KG
            rec(R, lid, f"gantry_f1{sfx}_with_head_load", f1, "Hz",
                f"{d['frame']} frame as drawn, {d['joints']}; machined MK-09; 7.14 kg head and lens plus {mkg:g} kg at the collimator ({cls} load class)"
                + ("" if exact else "; read linearly between the modal runs at the neighboring added masses"))
            for r_ in R[-1:]:
                if r_["config"] == lid:
                    r_["load_class"] = cls
            base = ok(cases, key(d["frame"], "asdrawn", h0, "mid" if d["frame"] == "g3" else "br_thick"))
            if base and "static" in base:
                st_ = statics(base)
                if "pull" in st_:
                    rec(R, lid, f"spot_shift_per_N_fiber{sfx}", st_["pull_across_max"], "um/N",
                        f"{d['frame']}, {d['joints']}; machined MK-09; worst direction (across the beam axis) of a pull at the fiber's exit", digits=4)
                    rec(R, lid, f"spot_shift_fiber_pull_load_class{sfx}", st_["pull_across_max"] * pull, "um",
                        f"{pull:g} N (assumed for the {cls} class) x {st_['pull_across_max']:.3f} um/N, worst direction; the compliance is simulated, the force is an estimate",
                        status="estimate", digits=3)
                    rec(R, lid, f"spot_shift_weight_load_class{sfx}", st_["spot_um_per_kg"] * mkg, "um",
                        f"weight of {mkg:g} kg at the collimator through the static compliance: a fixed offset that calibration removes", digits=3)
                    rec(R, lid, f"lens_sag_gravity_with_head_load{sfx}", st_["lens_sag_um"] + st_["sag_um_per_kg"] * mkg, "um",
                        f"lens drop under gravity with the frame, the 7.14 kg head and lens and {mkg:g} kg at the collimator", digits=3)
            for r_ in R:
                if r_["config"] == lid:
                    r_["load_class"] = cls
    return R, sweeps, conv, extra


def meta(cases):
    oks = [c for c in cases.values() if c.get("status") == "ok"]
    any_ = next((c for c in oks if c["key"] == key("g3", "asdrawn", 12, "mid")), oks[0] if oks else None)
    m = dict(ccx="2.21", element="C3D10", solver="SPOOLES (direct), ARPACK for the modes", cores=1,
             hmax_mm=sorted({c["h"] for c in oks}), n_cases_ok=len(oks), failed=[dict(key=c["key"], error=c.get("error", "")[:300]) for c in cases.values() if c.get("status") != "ok"],
             utc=time.strftime("%Y-%m-%d %H:%M", time.gmtime()),
             model="desktop-lpbf/fast-track/cad/ft_model.py of the working tree (PR 364's integration merged), state FT-1; keys starting 'old_' used the model of commit 959dc7f6",
             head="SCANLAB hurrySCAN 5.8 kg + LINOS f = 254 mm lens 1.34 kg = 7.14 kg, one rigid body with its rotary inertia, on both support plates (as ft_joints.py)",
             f_min_hz=F_MIN, working_distance_mm=297.0,
             configs={k: v[1] for k, v in CONFIGS.items()} | {"FT-1-machined-round3": "the model of struct.md round 3 (2026-11-28, before PR 364), numbers copied from analysis/out/fea/struct-joints.json and re-run here as a check"},
             views={("gantry_f1" + s): t for s, _, _, t in VIEWS},
             tnut_joint_cases=TNUT_TEXT)
    if any_:
        m["model_commit"] = any_.get("commit")
        m["gantry_default"] = any_.get("gantry")
        m["points_mm"] = any_.get("pts")
    return m


def write_results(quiet=False):
    cases = load_cases()
    OUT.mkdir(parents=True, exist_ok=True)
    R, sweeps, conv, extra = build(cases)
    res = dict(records=R, sweeps=sweeps, convergence=conv, tnut_range=extra.get("tnut", {}), convergence_series=extra.get("convergence_series", {}),
               flat_minus_machined_by_mesh=extra.get("flat_minus_machined_by_mesh", []), meta=meta(cases))
    tmp = OUT / "results.json.tmp"
    tmp.write_text(json.dumps(res, indent=1, default=float))
    os.replace(tmp, OUT / "results.json")
    slim = {}
    for k, c in cases.items():
        c2 = {kk: vv for kk, vv in c.items() if kk not in ("joints", "stiffness")}
        if c2.get("minfo"):
            c2["minfo"] = dict(mount=c2["minfo"].get("mount"), built=c2["minfo"].get("built"))
        slim[k] = c2
    tmp = OUT / "cases.json.tmp"
    tmp.write_text(json.dumps(dict(note="raw results of every case run by struct_cfg.py (frequencies, the head body's mode vectors, its 6 x 6 static compliance, "
                                        "its motion under gravity); results.json is derived from this by struct_report.py", cases=slim), default=float, separators=(",", ":")))
    os.replace(tmp, OUT / "cases.json")
    with open(OUT / "summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["config", "metric", "value", "unit", "status", "source", "note", "load_class"])
        w.writeheader()
        w.writerows(R)
    det = sweeps.get("detail", {}) if sweeps else {}
    with open(OUT / "sweep-added-mass.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["frame_and_joints", "payload", "added_mass_at_collimator_kg", "f1_Hz", "f2_Hz", "f3_Hz", "spot_shift_um_from_added_weight"])
        for label, d in det.items():
            for pay in ("fea_payload_7.14kg", "vendor_payload_10.37kg"):
                p = d.get(pay, {})
                for i, mkg in enumerate(MASS_KG):
                    w.writerow([label, pay, mkg, p.get("f1_Hz", [None] * 4)[i], p.get("f2_Hz", [None] * 4)[i], p.get("f3_Hz", [None] * 4)[i],
                                (p.get("spot_shift_um_from_added_weight") or [None] * 4)[i]])
    with open(OUT / "sweep-fiber-pull.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["frame_and_joints", "fiber_pull_N", "direction", "spot_shift_um"])
        for label, d in det.items():
            for kk, vv in d.items():
                if kk.startswith("spot_shift_um_pull_"):
                    for p, v in zip(PULL_N, vv):
                        w.writerow([label, p, kk.replace("spot_shift_um_pull_", ""), v])
    with open(OUT / "convergence.csv", "w", newline="") as f:
        cols = ["case", "metric", "coarse_h_mm", "fine_h_mm", "coarse", "fine", "change_pct", "coarse_nodes", "fine_nodes", "note"]
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(conv)
    with open(OUT / "tnut-range.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["model", "tnut_joint_stiffness", "f1_Hz", "f2_Hz", "f3_Hz", "lens_sag_um", "lens_tilt_urad", "spot_shift_gravity_um", "spot_um_per_N_pull_across_max"])
        for label, rows in extra.get("tnut", {}).items():
            for r_ in rows:
                w.writerow([label, r_["text"], r_["f1"], r_["f2"], r_["f3"]] + [None if r_.get(x) is None else round(r_[x], 3) for x in ("lens_sag_um", "lens_tilt_urad", "spot_gravity_um", "pull_across_max")])
    try:
        write_readme(cases, res)
    except Exception as e:  # noqa: BLE001
        if not quiet:
            raise
        print(f"  readme failed: {e}")
    if not quiet:
        print(f"wrote {OUT / 'results.json'}: {len(R)} records, {len(conv)} convergence rows, {len(cases)} cases")
    return res


# --------------------------------------------------------------------------------------------
# README
# --------------------------------------------------------------------------------------------
def fnum(x, n=1):
    return "n/a" if x is None else f"{x:.{n}f}"


def _v(res, cfg, metric):
    for r in res["records"]:
        if r["config"] == cfg and r["metric"] == metric:
            return r["value"]
    return None


def tnut_text(cases):
    """(short bullet, paragraph) on the split flat mount, from the cases that exist."""
    f = lambda k_: freqs(cases, k_)  # noqa: E731
    g = {t: ok(cases, key("g3", "flat+split", 12, "mid", tnut=t)) for t in ("rigid", "1e6", "1e3")}
    g4 = {t: ok(cases, key("g4b", "flat+split", 12, "br_thick", tnut=t)) for t in ("rigid", "1e6")}
    fused, short = ok(cases, key("g3", "flat", 12, "mid")), ok(cases, key("g3", "flat+short", 12, "mid"))
    if not (g["rigid"] and g["1e6"] and fused):
        return None
    sag = lambda c_: statics(c_)["lens_sag_um"] if c_ and "static" in c_ else None  # noqa: E731
    f1 = lambda c_: c_["modal"]["freqs_hz"][0]  # noqa: E731
    df, ds = f1(g["rigid"]) - f1(g["1e6"]), sag(g["1e6"]) - sag(g["rigid"])
    t4 = (f" ({f1(g4['rigid']) - f1(g4['1e6']):.3f} Hz and {sag(g4['1e6']) - sag(g4['rigid']):.2f} µm with two more diagonals)" if g4["rigid"] and g4["1e6"] else "")
    bullet = (f"on a like-for-like model (the same split mesh, only the slot springs changed from rigid to loose, 1 kN m/rad and 10 kN/mm), "
              f"they cost {df:.3f} Hz and {ds:.2f} µm of lens drop{t4}. They are not in the load path that sets the first mode.")
    par = [f"The split flat mount (its pieces meshed apart and joined by springs at each slot) gives {f1(g['rigid']):.1f} Hz on g3, against "
           f"{f1(fused):.1f} Hz for the same flat mount as one fused piece, and the slot springs hardly matter"
           + (f": even springs 1,000 times softer than the loose case give {f1(g['1e3']):.2f} Hz and {sag(g['1e3']):.2f} µm of lens drop "
              f"(a new {g['1e3']['modal']['freqs_hz'][1]:.0f} Hz mode of the loosely held pieces appears, so the springs are connected and do carry load)" if g["1e3"] else "")
           + ". The difference from the fused model is in how the joint model ties the mount to the beams, not in the slots. ft_joints "
           "joins each pair of touching parts with one spring set (one bracket's stiffness) at the center of their contact patch. Fused, the "
           "mount meets each cross-beam once, through one patch that spans the brackets and the top flange. Split, the flange plate with "
           "its brackets gets its own set at the brackets, and the top flange another; the plate's own set alone already gives "
           f"{f1(g['1e3']) if g['1e3'] else f1(g['1e6']):.1f} Hz with the top flange almost loose, so the gain comes from where and how the "
           "plate is tied to the beams in the model."
           + (f" The split model's shorter flange plate is not the cause: the fused mount with the same short plate gives {f1(short):.2f} Hz." if short else "")
           + " Which tie is closer to the bolted part is not known without a tap test; the fused model is used for both the machined and the "
           "flat mount, so the machined-against-flat comparison is like for like, and the absolute first frequency carries about 1 Hz of this "
           "joint-model uncertainty."]
    return bullet, " ".join(par)


def notes_text(cases, res):
    """The prose part of README.md; numbers are read from the results so that the text and the tables agree."""
    oks = [c for c in cases.values() if c.get("status") == "ok"]
    meta_ = res["meta"]
    v = lambda c, m: _v(res, c, m)  # noqa: E731
    L = ["# Structure: gantry and head mount, by configuration (CalculiX 2.21)", "",
         "Part of the configuration comparison of PR 294 (2026-12-11). Scripts: "
         "[`struct_cfg.py`](../../../configurations/struct_cfg.py) runs the cases, "
         "[`struct_report.py`](../../../configurations/struct_report.py) writes this folder and `plots/struct-*.png`, and "
         "[`columns_struct.py`](../../../configurations/columns_struct.py) picks the columns of `configurations.csv`.", ""]
    T = list(L)
    L = ["## How the numbers are made", "",
         f"- **Model:** `cad/ft_model.py` of the working tree (commit {meta_.get('model_commit')}), state FT-1, gantry "
         f"`{meta_.get('gantry_default')}` (g3), with PR 364's gusset fix on MK-09 as drawn (the two gussets over the input stack are "
         "trapezoids that stop above it). The wrapper reuses `analysis/fea/ft_joints.py` and `ft_struct.py` unchanged: every frame "
         "member, the brace pivots and the two halves of the head mount are meshed on their own with gmsh (10-node tetrahedra, C3D10, "
         "largest element h, smallest 1.5 mm), and each bolted joint is a rigid patch on each side joined by three translational and "
         "three rotational springs. The \"bonded\" cases fuse every member into one mesh.",
         "- **Braces:** since #350 the model draws the side diagonals and back knee braces cut square between 80/20 14014 pivots, "
         "40 to 60 mm short of the posts. `fix_braces` runs each such brace on along its center line into the member (54 to 68 mm), "
         "as ft_joints did before; its end joints take the brace stiffness.",
         "- **Head:** the hurrySCAN (5.8 kg) and the LINOS f = 254 mm lens (1.34 kg), 7.14 kg, as one rigid body with its rotary "
         "inertia on both support plates (as ft_joints). The collimator, fiber and cables are not in it; the laser rows add them "
         "as a point mass at the collimator's center.",
         "- **Jobs on each mesh:** a modal job (6 modes) and a static job with unit forces and moments on the head body (its 6 x 6 "
         "compliance at the center of mass) and one gravity step (frame weight plus the head). Any load on the head is then a "
         "product with that matrix: a fiber's pull at the collimator boot's end (z 572 mm, the collimator's axis is vertical) and "
         "the weight of a mass at the collimator's center (z 488 mm). The spot shift is the horizontal motion of the focus 297 mm "
         "under the lens, because the collimator rides on the head and the whole beam path moves with it.",
         "- **Mount options:** `asdrawn` (machined MK-09 with the fix), `fullgussets` (three full triangles, MK-09 before PR 364), "
         "`nogussets` (a bound), `flat` (flat/README.md's stock thicknesses: flange plate and top flange 1/2 in., gussets 3/8 in., "
         "far-side plate 3/8 in., brackets from bought 1-1/2 x 1 x 3/16 in. angle, the plate's outer face 0.7 mm further -x), and "
         "`split` (the flat mount's pieces meshed apart and joined at the T-nut slots by springs of their own class).",
         "- **Frames:** g3 as drawn, and g4b (g3 plus a low front diagonal and a back portal diagonal, struct.md's recommendation).",
         f"- **Solver:** CalculiX 2.21, SPOOLES, one core. {len(oks)} cases finished; meshes of "
         f"{', '.join(f'{h:g}' for h in meta_.get('hmax_mm', []))} mm. Every reported number uses h = 12 mm: "
         + "; ".join(f"{fr_} {mt_}: {min(nn_):,} to {max(nn_):,} nodes" for (fr_, mt_), nn_ in sorted(
             {(c_["frame"], "bonded" if c_["bonded"] else "bolted"): [] for c_ in oks if c_["h"] == 12}.items()) if not nn_.extend(
             c_["nodes"] for c_ in oks if c_["h"] == 12 and c_["frame"] == fr_ and (("bonded" if c_["bonded"] else "bolted") == mt_)))
         + " (the mount option changes the count a little).", "",
         ] + ((["### The split flat mount", "", tnut_text(cases)[1], ""]) if tnut_text(cases) else []) + [
         "## Configurations", "",
         "| Id | What it is |", "|---|---|"]
    for k_, (_, t) in CONFIGS.items():
        L.append(f"| `{k_}` | {t} |")
    L += ["| `FT-0`, `FT-1-d40`, `FT-1T3`, `FT-1V` | carry FT-1's g3 gantry and the machined MK-09 (cad/README.md: g3 is the default in "
          "FT-0, FT-1 and FT-1V), so they repeat `FT-1-machined`'s records. FT-1V has no g4b record: g4b's back diagonal runs through its cube |",
          "| `PR266` | a different frame; no record here |",
          "| laser ids (`L1` ... `L1v9`) | the machined mount with the laser's head-load class from `lasers.csv` (below) |", "",
          "## Joint stiffness classes", "",
          "Per joint, as in struct.md round 3 (2026-11-28) and `ft_joints.SWEEP`; the single-bracket range was estimated there from "
          "Huth's bolt-flexibility formula for one 80/20 corner bracket with two M6 screws.", "",
          "| Case | Rotation, kN m/rad | Translation, kN/mm | Feet | Used for |", "|---|---:|---:|---|---|",
          "| soft | 1 | 10 | fixed | low end of the single-bracket range |",
          "| mid | 3 | 20 | fixed | the headline (struct.md treats it as realistic for g3 as drawn) |",
          "| stiff end | 10 | 50 | fixed | high end of the range |",
          "| rigid | rigid springs | rigid springs | fixed | the joint model's stiff end |",
          "| bonded | one fused mesh | | fixed | upper bound |",
          "| g4b br_thick | 3 (brace ends 100) | 20 (brace ends 100) | on 12-15 mm plates, 100 kN m/rad and 100 kN/mm | struct.md's 61.6 Hz case |",
          "| T-nut slot (split mount) | 1 / 3 / 10 / 100 / rigid | 10 / 20 / 50 / 100 / rigid | as the frame case | the flat mount's own joints |", "",
          "## Head-load classes of the lasers", "",
          "| Class | Mass at the collimator, kg | Fiber pull, N | Basis |", "|---|---:|---:|---|"]
    for c_, (m_, p_, t) in LOAD_CLASS.items():
        L.append(f"| {c_} | {m_:g} | {p_:g} | {t} |")
    L += ["", "The mode-1 frequency of a laser row is read between the modal runs at 0, 0.5, 1 and 2 kg; its spot shift from the "
          "fiber is the simulated compliance (worst direction) times the assumed pull, so it is an estimate.", ""]
    # headline and verdicts
    f_mid, f_bond, f_soft, f_rig = v("FT-1-machined", "gantry_f1"), v("FT-1-machined", "gantry_f1_bonded"), v("FT-1-machined", "gantry_f1_joints_soft"), v("FT-1-machined", "gantry_f1_joints_rigid")
    f_g4b, f_flat, f_flat_g4b = v("FT-1-machined", "gantry_f1_g4b"), v("FT-1-flat", "gantry_f1"), v("FT-1-flat", "gantry_f1_g4b")
    TN = tnut_text(cases)
    sg, sp = v("FT-1-machined", "lens_sag_gravity"), v("FT-1-machined", "spot_shift_gravity")
    pw = v("FT-1-machined", "spot_shift_per_N_fiber_worst")
    dr = max([abs(a - b) for a, b in ((f_mid, 48.76), (f_soft, 43.92), (f_rig, 64.61), (f_bond, 61.91), (f_g4b, 61.61)) if a] or [0])
    W = ["## What it shows", ""]
    lz = lasers()
    by_cls = {c_: [la["laser_id"] for la in lz if la["head_load"].split(":")[0].strip().lower() == c_] for c_ in LOAD_CLASS}
    if f_mid:
        x = f"- **Machined against flat-stacked head mount:** on the frame as drawn with bolted joints, the first natural frequency is {f_mid:.1f} Hz with the machined mount"
        if f_flat:
            x += f" and {f_flat:.1f} Hz with the flat-stacked one ({f_flat - f_mid:+.1f} Hz)"
        if f_g4b:
            x += f"; on the frame with two more diagonals and stiff feet, {f_g4b:.1f} Hz machined" + (f" and {f_flat_g4b:.1f} Hz flat" if f_flat_g4b else "")
        W.append((x + ". " + ("The flat redesign costs no stiffness that matters." if f_flat and abs(f_flat - f_mid) < 1.5 and (not f_flat_g4b or abs(f_flat_g4b - f_g4b) < 1.5)
                              else "")).strip())
    gm, gfl = v("FT-1-machined", "gantry_f1_gusset_fix_minus_full_gussets"), v("FT-1-flat", "gantry_f1_gusset_fix_minus_full_gussets")
    if gm is not None or gfl is not None:
        W.append("- **PR 364's gusset fix** (two gussets cut back to clear the input stack) changes the first natural frequency by "
                 + " and ".join(t for t in ((f"{gm:+.2f} Hz on the machined mount" if gm is not None else ""), (f"{gfl:+.2f} Hz on the flat one" if gfl is not None else "")) if t)
                 + " against three full triangular gussets" + (": it costs nothing measurable." if max(abs(x_) for x_ in (gm, gfl) if x_ is not None) < 1 else ".")
                 + (f" With no gussets at all the machined mount gives {v('FT-1-machined', 'gantry_f1_no_gussets'):.1f} Hz, so for the first mode the "
                    "gussets add mass, not stiffness (stresses in the mount were not checked here)." if v("FT-1-machined", "gantry_f1_no_gussets") else ""))
    if f_mid and f_soft:
        W.append(f"- **Bolted joints decide whether the frame passes the 60 Hz floor:** on the frame as drawn the first natural frequency runs from {f_soft:.1f} Hz "
                 f"(soft joints) through {f_mid:.1f} Hz (middle)" + (f" to {f_rig:.1f} Hz (rigid joints)" if f_rig else "")
                 + (f"; {f_bond:.1f} Hz as one welded piece" if f_bond else "") + ". With bolted joints it stays under 60 Hz. "
                 + (f"Two more diagonals with stiff brace ends and thick foot plates give {f_g4b:.1f} Hz, " + ("over the floor. " if f_g4b >= 60 else "still under it. ") if f_g4b else "")
                 + f"These match the repo's earlier results (struct-joints.json, before PR 364) within {dr:.2f} Hz.")
    if sg:
        W.append(f"- **Gravity:** the lens drops {sg:.1f} µm and the spot at the bed moves {sp:.1f} µm sideways (frame as drawn, bolted, machined). "
                 "Both are fixed offsets that focusing and the scan calibration remove.")
    if pw:
        x = (f"- **Spot shift per laser:** each newton of pull on the fiber moves the spot {pw:.2f} µm in the worst direction. With the pulls assumed per head-load class, "
             + ", ".join(f"{c_} {pw * p_:.1f} µm ({p_:g} N)" for c_, (_, p_, _) in LOAD_CLASS.items()) + ".")
        f_cls = {c_: v(by_cls[c_][0], "gantry_f1_with_head_load") if by_cls.get(c_) else None for c_ in LOAD_CLASS}
        if all(f_cls.values()):
            x += " The added collimator mass lowers the first natural frequency to " + ", ".join(f"{f_cls[c_]:.1f} Hz ({c_}, {LOAD_CLASS[c_][0]:g} kg)" for c_ in LOAD_CLASS) + " on the frame as drawn"
            f4c = {c_: v(by_cls[c_][0], "gantry_f1_g4b_with_head_load") if by_cls.get(c_) else None for c_ in LOAD_CLASS}
            if all(f4c.values()):
                x += " and " + ", ".join(f"{f4c[c_]:.1f} Hz" for c_ in LOAD_CLASS) + " with two more diagonals and stiff feet" + \
                     (f" (only the light class stays over 60 Hz)" if f4c["light"] >= 60 > f4c["medium"] else "")
            x += "."
        W.append(x)
    fv3, fv4 = freqs(cases, key("g3", "asdrawn", 12, "mid", mass="v")), freqs(cases, key("g4b", "asdrawn", 12, "br_thick", mass="v"))
    if fv3 or fv4:
        W.append("- **All of the head's parts:** the numbers above carry the scan head and lens (7.14 kg), as the repo's earlier FEA did. "
                 "With everything MK-09 really carries (10.37 kg, from cad/vendor/laser-optics/FIDELITY.md, section 'What the head plate carries': "
                 "hurrySCAN 5.8 kg, LINOS lens 1.34 kg, the head's input stack 1.82 kg, the collimator in MK-22b 0.64 kg, the lens collar "
                 "and its switch 0.53 kg, the MON4 photodiode branch 0.24 kg; center of gravity 55.9 mm toward the plate, 5.2 mm forward, "
                 "8.0 mm lower) the first natural frequency drops to "
                 + " and ".join(t for t in ((f"{fv3[0]:.1f} Hz on the frame as drawn" if fv3 else ""),
                                            (f"{fv4[0]:.1f} Hz with two more diagonals and stiff feet" if fv4 else "")) if t)
                 + (", so neither reaches the 60 Hz minimum with the full head." if all(f_[0] < 60 for f_ in (fv3, fv4) if f_) else ".")
                 + ((" With stiffer joints and the full head: " + "; ".join(f"{t_} {v('FT-1-machined', m_):.2f} Hz" for t_, m_ in (
                     ("g4b, every joint at the stiff end (10 kN m/rad, 50 kN/mm), feet fixed:", "gantry_f1_g4b_joints_stiffend_full_head"),
                     ("g4b, brace ends stiffened, feet fixed:", "gantry_f1_g4b_joints_br_full_head"),
                     ("g4b, rigid joints:", "gantry_f1_g4b_joints_rigid_full_head"),
                     ("g3, stiff-end joints:", "gantry_f1_joints_stiffend_full_head"), ("g3, rigid joints:", "gantry_f1_joints_rigid_full_head"))
                     if v("FT-1-machined", m_)) + "."
                    + (f" So with the full head, the only bolted frame here over 60 Hz is g4b with its brace ends stiffened to 100 kN m/rad and its feet "
                       f"held as if fixed to a rigid bench ({v('FT-1-machined', 'gantry_f1_g4b_joints_br_full_head'):.1f} Hz); on thick foot plates it is "
                       f"{fv4[0]:.1f} Hz, and with every joint at the single-bracket stiff end it sits at the line." if v("FT-1-machined", "gantry_f1_g4b_joints_br_full_head") and fv4 else ""))
                    if v("FT-1-machined", "gantry_f1_g4b_joints_stiffend_full_head") or v("FT-1-machined", "gantry_f1_g4b_joints_rigid_full_head") else ""))
    if by_cls.get("heavy"):
        W.append(f"- **Which lasers' loads matter:** the heavy class ({', '.join(by_cls['heavy'])}: a QBH collimator and armored cable) gives the largest shift "
                 f"and the lowest frequency; the light class ({', '.join(by_cls['light'])}: an affixed collimator) the smallest. The fiber must be held "
                 "off the head (a riser or strain relief on the frame), since its pull, not gravity, moves the spot during a build.")
    if TN:
        W.append("- **Slot-and-nut joints of the flat mount:** " + TN[0])
    W.append("")
    # mesh check
    ser = res.get("convergence_series", {})
    L += ["", "## Convergence checks", ""]
    def _chg(r12, fine, m_):
        return (fine[m_] - r12[m_]) / r12[m_] * 100 if fine.get(m_) and r12.get(m_) else None

    verdicts = {}
    for label, what in [(l_, ("as found by ft_joints at each mesh size" if l_ == "g3 as drawn, bolted joints (middle)" else "")) for l_ in ser
                        if "bonded" not in l_]:
        rows = ser.get(label, [])
        if len(rows) < 2:
            continue
        r12 = next((r_ for r_ in rows if r_["h"] == 12), None)
        fine = rows[-1]
        L.append(f"- **{label}{', ' + what if what else ''}:** h = {', '.join(f'{r_['h']:g}' for r_ in rows)} mm, "
                 f"{', '.join(f'{r_['nodes']:,}' for r_ in rows)} nodes; mode 1 {', '.join(f'{r_['f1']:.2f}' for r_ in rows)} Hz.")
        if r12 and fine["h"] >= 12 and rows[0]["h"] > 12:
            c0_ = rows[0]
            L.append(f"  From {c0_['h']:g} to 12 mm: mode 1 {(r12['f1'] - c0_['f1']) / c0_['f1'] * 100:+.2f} %"
                     + (f", lens sag under gravity {(r12['lens_sag_um'] - c0_['lens_sag_um']) / c0_['lens_sag_um'] * 100:+.1f} %" if r12.get('lens_sag_um') and c0_.get('lens_sag_um') else "")
                     + (f", spot shift under gravity {(r12['spot_gravity_um'] - c0_['spot_gravity_um']) / c0_['spot_gravity_um'] * 100:+.1f} %" if r12.get('spot_gravity_um') and c0_.get('spot_gravity_um') else "")
                     + ". Checked against the coarser mesh only.")
        if r12 and fine["h"] < 12:
            d1, ds, dg, dp = (_chg(r12, fine, m_) for m_ in ("f1", "spot_gravity_um", "lens_sag_um", "pull_across_max"))
            verdict = "settled" if abs(d1) < 2 and all(x is None or abs(x) < 5 for x in (ds, dg, dp)) else "not settled"
            verdicts[label] = verdict
            L.append(f"  From 12 to {fine['h']:g} mm: mode 1 {d1:+.2f} %"
                     + (f", lens sag under gravity {dg:+.1f} %" if dg is not None else "") + (f", spot shift under gravity {ds:+.1f} %" if ds is not None else "")
                     + (f", spot shift per newton of fiber pull {dp:+.1f} %" if dp is not None else "") + f". Verdict: **{verdict}**.")
    c9 = ok(cases, key("g3", "asdrawn", 9, "mid"))
    if c9 and any(min(j_["nodes"]) < 10 for j_ in c9.get("joints", [])):
        t_ = [j_ for j_ in c9["joints"] if min(j_["nodes"]) < 10]
        L.append("")
        L.append("The 9 mm mesh finds a joint the coarser meshes do not: " + "; ".join(f"{j_['name']} ({j_['nodes'][0]} and {j_['nodes'][1]} nodes)" for j_ in t_)
                 + ". On the finer surface mesh, a few nodes of that front knee brace fall within ft_joints' contact tolerance of the far-side "
                 "plate, and ft_joints then ties them with a full bracket spring set. That extra tie stiffens the frame, so this series "
                 "mixes mesh refinement with a change of model. A second series (`CFG_JMIN=10`) leaves touches of fewer than 10 nodes a "
                 "side out, so it shows the mesh effect alone. Whether the brace and the plate actually touch or nearly touch is worth a look in the CAD.")
    if not verdicts:
        L.append("No mesh finer than 12 mm has finished yet.")
    L.append("")
    multi = {r_["key"] for rs in ser.values() if len(rs) >= 2 for r_ in rs} | {r_["key"].replace("_jmin10", "") for rs in ser.values() if len(rs) >= 2 for r_ in rs}
    fmm = res.get("flat_minus_machined_by_mesh") or []
    if len(fmm) >= 2:
        L += ["", "Flat-stacked less machined mount, mode 1 on g3 bolted (middle), at each mesh size (small touches left out in both):", "",
              "| Element size, mm | Flat less machined, Hz |", "|---:|---:|"] + [f"| {r_['h']:g} | {r_['f1_diff_Hz']:+.3f} |" for r_ in fmm] + [""]
    single = sorted(k_ for k_, c_ in cases.items() if c_.get("status") == "ok" and k_ not in multi and c_.get("h") == 12)
    L += ["", f"Cases run on one mesh only (h 12 mm), so with no convergence row of their own ({len(single)}): "
          + (", ".join(f"`{k_}`" for k_ in single) if single else "none") + "."]
    L += ["", "Cases without a check of their own use the same 12 mm mesh as a checked case of the same frame. "
          "gmsh does not give the same mesh twice: two meshes of the same 12 mm model had 97,742 and 97,834 nodes, and mode 1 agreed to 0.01 Hz.", "",
          "## Limits", "",
          "- Joint stiffness is the largest uncertainty: mode 1 spans the soft-to-rigid range above, far more than the mesh or the mount. "
          "Only a tap test on the built frame (struct.md 4c) fixes it.",
          "- The head is a rigid body; the scan head's own housing and mirror mounts do not deform. Spot shift is a rigid-body result of the head's motion.",
          "- The collimator masses for the medium and heavy classes and every fiber pull are estimates; the cable's own stiffness and "
          "damping are not modeled.",
          "- The feet are fixed unless a case says otherwise; the bench under them is rigid.",
          "- The flat mount is modeled as one bonded piece unless it is the `split` model, which brackets the T-nut-slot joints between "
          "1 kN m/rad and rigid.",
          "- Gravity offsets are static and removed by focusing and calibration; only the fiber pull and the modes act during a build.",
          "- No damping, no forced response: the 60 Hz minimum is the repo's criterion, not a computed spot vibration."]
    if not any(c_.get("bonded") and c_.get("status") == "ok" for c_ in cases.values()):
        L.append("- **The fully bonded model did not mesh** on the current CAD: gmsh's HXT and Delaunay meshers both stop on overlapping "
                 "surface facets where the pivoted braces are run on into the posts, and the frontal fallback in ft_struct.py returns no "
                 "elements. The stiff end of the range is therefore the rigid-spring case; the repo's bonded result on the model before "
                 "PR 364 was 61.9 Hz (struct-joints.json), 2.7 Hz under its rigid-spring case.")
    L.append("")
    return "\n".join(T + W), "\n".join(L)


def write_readme(cases, res):
    head, tail = notes_text(cases, res)
    L = [head.rstrip(), "", "## Tables (written by `struct_report.py` from the finished cases)", ""]
    h0 = 12
    L += ["### Modes 1 / 2 / 3 and the head under gravity, 12 mm mesh", "",
          "| Configuration | Frame and joints | Modes 1 / 2 / 3, Hz | Lens sag, µm | Lens tilt, µrad | Spot shift under gravity, µm | Spot shift per N of fiber pull: along / across, µm/N |",
          "|---|---|---|---:|---:|---:|---|"]
    vt = {"": "g3, bolted (middle), feet fixed", "_bonded": "g3, bonded", "_g4b": "g4b, bolted, stiff brace ends, thick foot plates"}
    for cid, (mount, _) in CONFIGS.items():
        for suf, frame, s, _t in VIEWS:
            c = ok(cases, key(frame, mount, h0, s))
            if not c:
                continue
            f = c.get("modal", {}).get("freqs_hz")
            st = statics(c) if "static" in c else None
            L.append(f"| `{cid}` | {vt[suf]} | " + (" / ".join(f"{x:.1f}" for x in f[:3]) if f else "n/a") + " | " +
                     (f"{st['lens_sag_um']:.1f} | {st['lens_tilt_urad']:.0f} | {st['spot_gravity_um']:.1f} | {st['pull_along']:.3f} / {st['pull_across_max']:.3f} |" if st and 'pull' in st
                      else "n/a | n/a | n/a | n/a |"))
    L += ["", "### g3 as drawn (`FT-1-machined`): the joint-stiffness range, 12 mm mesh", "", "| Joints | Modes 1 / 2 / 3, Hz |", "|---|---|"]
    for s in ("bonded", "rigid", "stiffend", "mid", "soft", "mid_thick", "mid_plate"):
        f = freqs(cases, key("g3", "asdrawn", h0, s))
        if f:
            L.append(f"| {STIFF_TEXT[s]} | " + " / ".join(f"{x:.1f}" for x in f[:3]) + " |")
    for s in ("br", "br_thick", "br_plate"):
        f = freqs(cases, key("g4b", "asdrawn", h0, s))
        if f:
            L.append(f"| g4b: {STIFF_TEXT[s]} | " + " / ".join(f"{x:.1f}" for x in f[:3]) + " |")
    det = (res.get("sweeps") or {}).get("detail", {})
    if det:
        L += ["", "### Added mass at the collimator (mode 1, Hz) and the spot shift from its weight (µm)", "",
              "| Frame and joints | Payload | +0 kg | +0.5 kg | +1 kg | +2 kg |", "|---|---|---:|---:|---:|---:|"]
        for label, d in det.items():
            for pay, pt in (("fea_payload_7.14kg", "7.14 kg (the FEA's head and lens)"), ("vendor_payload_10.37kg", "10.37 kg (vendor-true, FIDELITY.md)")):
                p = d.get(pay, {})
                if any(x is not None for x in p.get("f1_Hz", [])):
                    sp = p.get("spot_shift_um_from_added_weight") or [None] * 4
                    L.append(f"| {label.replace('_', ' ')} | {pt} | " + " | ".join(f"{fnum(a, 2)} Hz ({fnum(b, 2)} µm)" for a, b in zip(p["f1_Hz"], sp)) + " |")
        L += ["", "### Fiber pull at the collimator boot's end: spot shift, µm", "", "| Frame and joints | Direction | 5 N | 10 N | 20 N |", "|---|---|---:|---:|---:|"]
        for label, d in det.items():
            for kk, vv in d.items():
                if kk.startswith("spot_shift_um_pull_"):
                    L.append(f"| {label.replace('_', ' ')} | {kk.replace('spot_shift_um_pull_', '').replace('_', ' ')} | " + " | ".join(f"{v:.2f}" for v in vv[1:]) + " |")
    tn = res.get("tnut_range", {})
    if tn:
        L += ["", "### T-nut-slot joints inside the flat mount (split model)", "",
              "| Model | Per T-nut-slot joint | Modes 1 / 2 / 3, Hz | Lens sag, µm | Lens tilt, µrad | Spot shift under gravity, µm |", "|---|---|---|---:|---:|---:|"]
        for label, rows in tn.items():
            for r_ in rows:
                L.append(f"| {label} | {r_['text']} | {r_['f1']:.1f} / {r_['f2']:.1f} / {r_['f3']:.1f} | {fnum(r_.get('lens_sag_um'))} | {fnum(r_.get('lens_tilt_urad'), 0)} | {fnum(r_.get('spot_gravity_um'))} |")
    ser = res.get("convergence_series", {})
    if any(len(v) > 1 for v in ser.values()):
        L += ["", "### Mesh convergence", "", "| Case | Element size, mm | Nodes | Modes 1 / 2 / 3, Hz | Lens sag, µm | Spot shift under gravity, µm | ccx time modal / static, s |", "|---|---:|---:|---|---:|---:|---|"]
        for label, rows in ser.items():
            for r_ in rows:
                L.append(f"| {label} | {r_['h']:g} | {r_['nodes']} | {r_['f1']:.2f} / {r_['f2']:.2f} / {r_['f3']:.2f} | {fnum(r_.get('lens_sag_um'), 2)} | {fnum(r_.get('spot_gravity_um'), 2)} | {r_['ccx_s'][0]} / {r_['ccx_s'][1] if r_['ccx_s'][1] is not None else 'n/a'} |")
        L += ["", "| Case | Metric | From, mm | To, mm | Change, % |", "|---|---|---:|---:|---:|"]
        for c_ in res.get("convergence", []):
            if c_["metric"] in ("f1_Hz", "lens_sag_um", "spot_gravity_um", "spot_shift_per_N_fiber_um_N"):
                L.append(f"| {c_['case']} | {c_['metric']} | {c_['coarse_h_mm']:g} | {c_['fine_h_mm']:g} | {c_['change_pct']:+.2f} |")
    rr = [r for r in res["records"] if r["config"] == "FT-1-machined-round3"]
    if rr:
        L += ["", "### The model before PR 364: the repo's numbers and this wrapper's re-run (12 mm mesh)", "", "| Metric | Hz | Status |", "|---|---:|---|"]
        for r in rr:
            L.append(f"| {r['metric']} | {r['value']:.2f} | {r['status']} |")
    failed = res["meta"].get("failed") or []
    if failed:
        L += ["", "### Cases that failed", ""] + [f"- `{x['key']}`: {x['error'][:200]}" for x in failed]
    L += ["", f"Written {res['meta']['utc']} UTC; {res['meta']['n_cases_ok']} cases; model commit {res['meta'].get('model_commit')}.", ""]
    L += ["", tail.rstrip(), ""]
    tmp = OUT / "README.md.tmp"
    tmp.write_text("\n".join(L))
    os.replace(tmp, OUT / "README.md")


# --------------------------------------------------------------------------------------------
# plots
# --------------------------------------------------------------------------------------------
FRAME_AS_DRAWN = "frame as drawn"
FRAME_BRACED = "frame with two more diagonals\nand stiff feet"


def _minline(ax, st, x_left):
    ax.axhline(F_MIN, color=st.C["black"], ls="--", lw=3)
    ax.text(x_left, F_MIN + 0.6, "60 Hz minimum", fontsize=st.TICK, ha="left", va="bottom")


def plots():
    """Plots for the decision video: one message each, plain words (no frame codes), 1920 x 1080 (cfgstyle)."""
    sys.path.insert(0, str(HERE))
    import cfgstyle as st
    cases = load_cases()
    res = json.loads((OUT / "results.json").read_text())
    h0 = 12
    made = []
    val = {(r["config"], r["metric"]): r["value"] for r in res["records"]}
    SUB = "CalculiX 2.21, 10-node tetrahedra, 12 mm; scan head and lens 7.14 kg; struct_cfg.py"
    # 1. joint stiffness range on the machined mount
    bars = [("bolted joints,\nsoft", ("FT-1-machined", "gantry_f1_joints_soft")), ("bolted joints,\nmiddle", ("FT-1-machined", "gantry_f1")),
            ("bolted joints,\nstiff", ("FT-1-machined", "gantry_f1_joints_stiffend")), ("joints\nrigid", ("FT-1-machined", "gantry_f1_joints_rigid")),
            ("one welded\npiece", ("FT-1-machined", "gantry_f1_bonded")), ("two more diagonals,\nstiff feet", ("FT-1-machined", "gantry_f1_g4b"))]
    bars = [(l_, val[k_]) for l_, k_ in bars if k_ in val]
    if len(bars) >= 3:
        fig, ax = st.fig()
        cols = [st.C["orange"] if l_.startswith("two") else (st.C["gray"] if "rigid" in l_ or "welded" in l_ else st.C["blue"]) for l_, _ in bars]
        ax.bar(range(len(bars)), [v_ for _, v_ in bars], 0.65, color=cols, edgecolor="black", linewidth=1.2)
        for i, (_, v_) in enumerate(bars):
            ax.text(i, v_ + 0.8, f"{v_:.1f}", ha="center", va="bottom", fontsize=st.LABEL)
        ax.set_xticks(range(len(bars)))
        ax.set_xticklabels([l_ for l_, _ in bars], fontsize=st.TICK)
        ax.set_xlim(-0.6, len(bars) - 0.4)
        _minline(ax, st, -0.55)
        ax.set_ylabel("First natural frequency (Hz)")
        ax.set_ylim(0, 84)
        ax.grid(axis="x", visible=False)
        bolted = [v_ for l_, v_ in bars if l_.startswith("bolted")]
        ax.set_title(f"How tight the bolted joints are sets the frequency: {min(bolted):.0f} to {max(bolted):.0f} Hz" if len(bolted) >= 2
                     else "First natural frequency of the gantry")
        made.append(st.save(fig, "struct-f1-joint-range.png", sub=SUB + "; machined head mount with the gusset fix"))
    # 2. machined against flat, with and without the gusset fix
    views = [("", f"{FRAME_AS_DRAWN},\nbolted joints"), ("_bonded", f"{FRAME_AS_DRAWN},\none welded piece"), ("_g4b", FRAME_BRACED)]
    cfgs = [("FT-1-machined", "machined, gusset fix (as drawn)", st.C["blue"]), ("FT-1-flat", "flat-cut, gusset fix", st.C["orange"]),
            ("FT-1-machined-fullgussets", "machined, three full gussets", st.C["sky"]), ("FT-1-flat-fullgussets", "flat-cut, three full gussets", st.C["yellow"])]
    views = [(s_, t_) for s_, t_ in views if any((c_, f"gantry_f1{s_}") in val for c_, _, _ in cfgs)]
    have = [(cid, lab, col) for cid, lab, col in cfgs if any((cid, f"gantry_f1{s}") in val for s, _ in views)]
    if views and ("FT-1-machined", "gantry_f1") in val:
        fig, ax = st.fig()
        w = 0.8 / len(have)
        for i, (cid, lab, col) in enumerate(have):
            xs, ys = [], []
            for j, (s, _) in enumerate(views):
                v = val.get((cid, f"gantry_f1{s}"))
                if v is not None:
                    xs.append(j - 0.4 + w * (i + 0.5))
                    ys.append(v)
            ax.bar(xs, ys, w * 0.92, color=col, label=lab, edgecolor="black", linewidth=1.2)
            for x, y in zip(xs, ys):
                ax.text(x, y + 0.8, f"{y:.1f}", ha="center", va="bottom", fontsize=st.NOTE + 2)
        ax.set_xlim(-0.55, len(views) - 0.45)
        _minline(ax, st, -0.5)
        ax.set_xticks(range(len(views)))
        ax.set_xticklabels([t for _, t in views], fontsize=st.TICK)
        ax.set_ylabel("First natural frequency (Hz)")
        ax.set_ylim(0, 92)
        ax.grid(axis="x", visible=False)
        ax.legend(loc="upper left", ncol=2, fontsize=st.LEGEND - 1)
        fm, ff, f4 = val.get(("FT-1-machined", "gantry_f1")), val.get(("FT-1-flat", "gantry_f1")), val.get(("FT-1-machined", "gantry_f1_g4b"))
        l1 = (f"Flat-cut head mount as stiff as machined: {ff:.1f} against {fm:.1f} Hz" if ff and abs(ff - fm) < 1.5 else
              (f"Flat-cut head mount {ff:.1f} Hz, machined {fm:.1f} Hz." if ff else f"Machined head mount: {fm:.1f} Hz on the frame as drawn."))
        l2 = (f"The frame decides: two more diagonals and stiff feet reach {f4:.0f} Hz" if f4 else "The frame as drawn stays under the 60 Hz minimum")
        fig.suptitle(l1 + "\n" + l2, fontsize=st.TITLE, fontweight="bold", x=0.5, y=0.975)
        made.append(st.save(fig, "struct-f1-machined-vs-flat.png", sub=SUB, rect=(0.0, 0.03, 1.0, 1.0)))

    # 3. f1 against the added mass at the collimator
    det = (res.get("sweeps") or {}).get("detail", {})
    if det and any(sum(x is not None for x in d.get("fea_payload_7.14kg", {}).get("f1_Hz", [])) >= 2 for d in det.values()):
        fig, ax = st.fig()
        styles = [("g4b_bolted_thick_plates", FRAME_BRACED.replace("\n", " "), st.C["blue"]), ("g3_bolted", f"{FRAME_AS_DRAWN}, bolted joints", st.C["orange"])]
        ymin, ymax = 1e9, 0
        for label, lab, col in styles:
            d = det.get(label)
            if not d:
                continue
            for pay, ls, mk, pl in (("fea_payload_7.14kg", "-", "o", "scan head and lens"), ("vendor_payload_10.37kg", "--", "s", "all of the head's parts")):
                ys = d.get(pay, {}).get("f1_Hz", [])
                pts = [(m, y) for m, y in zip(MASS_KG, ys) if y is not None]
                if len(pts) > 1:
                    ax.plot([p[0] for p in pts], [p[1] for p in pts], ls=ls, marker=mk, color=col, lw=st.LW, ms=st.MS, label=f"{lab}; {pl}")
                    ymin, ymax = min(ymin, *[p[1] for p in pts]), max(ymax, *[p[1] for p in pts])
        lo = min(ymin, F_MIN) - 4
        hi = max(ymax, F_MIN) + 9
        for c_, (m_, _, _) in LOAD_CLASS.items():
            ax.axvline(m_, color=st.C["gray"], ls=":", lw=3)
            ax.text(m_ + (-0.02 if m_ >= 2 else 0.02), 51.6, f"{c_}\nlaser", fontsize=st.NOTE, ha="right" if m_ >= 2 else "left", va="top", color=st.C["gray"])
        ax.axhline(F_MIN, color=st.C["black"], ls="--", lw=3)
        ax.text(2.02, F_MIN + 0.3, "60 Hz minimum", fontsize=st.TICK, ha="right", va="bottom")
        ax.set_xlabel("Mass added at the collimator (kg)")
        ax.set_ylabel("First natural frequency (Hz)")
        ax.set_xlim(-0.05, 2.08)
        ax.set_ylim(lo, hi)
        ax.legend(loc="upper right", fontsize=st.LEGEND - 2, ncol=1)
        g4 = det.get("g4b_bolted_thick_plates", {}).get("fea_payload_7.14kg", {}).get("f1_Hz", [None] * 4)
        g3 = det.get("g3_bolted", {}).get("fea_payload_7.14kg", {}).get("f1_Hz", [None] * 4)
        ref = g4 if g4[0] and g4[-1] else g3
        if ref[0] and ref[-1]:
            ax.set_title(f"A heavy collimator and cable cost {ref[0] - ref[-1]:.0f} Hz ({ref[0]:.0f} to {ref[-1]:.0f} Hz)")
        else:
            ax.set_title("First natural frequency with mass at the collimator")
        made.append(st.save(fig, "struct-f1-vs-head-load.png", sub=SUB + "; mass as a point on the head at the collimator's center"))
    # 4. spot shift against fiber pull
    if det and any("fiber_pull_N" in d for d in det.values()):
        fig, ax = st.fig()
        d = det.get("g3_bolted") if "fiber_pull_N" in det.get("g3_bolted", {}) else next(v for v in det.values() if "fiber_pull_N" in v)
        cols = dict(along=st.C["blue"], x=st.C["red"], y=st.C["green"], z=st.C["purple"])
        top = 0
        for kk, vv in d.items():
            if kk.startswith("spot_shift_um_pull_"):
                nm = kk.replace("spot_shift_um_pull_", "")
                lab = "pull up along the fiber" if nm.startswith("along") else f"pull sideways ({'along the cross-beams' if nm[-1] == 'x' else 'front to back'})"
                ax.plot(PULL_N, vv, marker="o", color=cols["along" if nm.startswith("along") else nm[-1]], lw=st.LW, ms=st.MS, label=lab)
                top = max(top, vv[-1])
        for c_, (_, p_, _) in LOAD_CLASS.items():
            ax.axvline(p_, color=st.C["gray"], ls=":", lw=3)
            ax.text(p_ + 0.15, top * 1.2, f"{c_}\nlaser", fontsize=st.NOTE, ha="left", va="top", color=st.C["gray"])
        ax.set_xlabel("Pull on the fiber at the collimator (N)")
        ax.set_ylabel("Spot shift at the bed (µm)")
        ax.set_xlim(0, 20.5)
        ax.set_ylim(0, top * 1.25 if top else 1)
        ax.legend(loc="lower right")
        pw = d.get("spot_shift_um_per_N", {})
        worst = max([v for k_, v in pw.items() if k_.startswith("across")] or [0])
        ax.set_title(f"Fiber pull moves the spot {worst * LOAD_CLASS['light'][1]:.0f} to {worst * LOAD_CLASS['heavy'][1]:.0f} µm, light to heavy laser"
                     if worst else "Spot shift from pull on the fiber")
        made.append(st.save(fig, "struct-spot-shift-vs-fiber-pull.png", sub="CalculiX 2.21, static, 12 mm; frame as drawn, bolted joints, machined head mount; "
                                                                           "pulls per laser class are estimates; struct_cfg.py"))
    # 5. convergence: every checked case, as the change from its 12 mm value
    ser = res.get("convergence_series", {})
    short_names = {JMIN_LABEL: "frame as drawn, machined mount", CONV_FLAT: "frame as drawn, flat-stacked mount",
                   "g4b bolted (stiff brace ends, thick foot plates), touches under 10 nodes left out": "two more diagonals, stiff feet",
                   "g3 bolted (middle), full head 10.37 kg, touches under 10 nodes left out": "frame as drawn, full head",
                   "g4b bolted (stiff brace ends, thick foot plates), full head 10.37 kg, touches under 10 nodes left out": "two more diagonals, full head",
                   "g3 bolted (middle), three full gussets (before the fix), touches under 10 nodes left out": "frame as drawn, full gussets"}
    cser = [(l_, r_) for l_, r_ in ser.items() if l_ in short_names and len(r_) >= 2 and any(x["h"] == 12 for x in r_)]
    if cser:
        fig, (a1, a2) = st.fig(1, 2)
        allh, worst = [], {"f1": 0.0, "spot_gravity_um": 0.0}
        for (label, rows), col, mk in zip(cser, st.CYCLE, ("o", "s", "D", "^", "v", "P")):
            r12 = next(x for x in rows if x["h"] == 12)
            for ax_, m_ in ((a1, "f1"), (a2, "spot_gravity_um")):
                pts = [(x["h"], (x[m_] - r12[m_]) / r12[m_] * 100) for x in rows if x.get(m_) and r12.get(m_)]
                if len(pts) >= 2:
                    ax_.plot([p_[0] for p_ in pts], [p_[1] for p_ in pts], marker=mk, color=col, lw=st.LW - 1, ms=st.MS - 2,
                             label=f"{short_names[label]} ({r12['nodes'] / 1000:.0f}k nodes at 12 mm)" if ax_ is a1 else None)
                    worst[m_] = max(worst[m_], max(abs(p_[1]) for p_ in pts))
            allh += [x["h"] for x in rows]
        for ax_, yl in ((a1, "Mode 1, change from 12 mm mesh (%)"), (a2, "Spot shift under gravity, change (%)")):
            ax_.axhline(0, color=st.C["black"], lw=1.5)
            ax_.set_xlim(max(allh) + 1, min(allh) - 1)
            ax_.set_xlabel("Element size (mm), finer to the right")
            ax_.set_ylabel(yl)
        a1.set_ylim(-4, 3)
        a2.set_ylim(-8, 8)
        a1.legend(loc="lower left", fontsize=st.NOTE - 2)
        fig.suptitle(f"Mesh check, six main cases: mode 1 within {math.ceil(worst['f1'] * 10) / 10:.1f} %, "
                     f"spot shift within {math.ceil(worst['spot_gravity_um']):.0f} %",
                     fontsize=st.TITLE, fontweight="bold", x=0.5, y=0.975)
        made.append(st.save(fig, "struct-convergence.png", rect=(0.0, 0.03, 1.0, 1.0),
                            sub="CalculiX 2.21, 10-node tetrahedra; touches under 10 nodes a side left out at every size; reported values use 12 mm; struct_cfg.py"))
    # 7. the gusset fix
    gv = [(lab_, val.get((c_, "gantry_f1")), val.get((c_, "lens_sag_gravity")), col) for lab_, c_, col in
          (("machined,\nfull gussets", "FT-1-machined-fullgussets", st.C["sky"]), ("machined,\ngusset fix", "FT-1-machined", st.C["blue"]),
           ("flat-cut,\nfull gussets", "FT-1-flat-fullgussets", st.C["yellow"]), ("flat-cut,\ngusset fix", "FT-1-flat", st.C["orange"]))]
    gv = [g_ for g_ in gv if g_[1] is not None]
    nog = val.get(("FT-1-machined", "gantry_f1_no_gussets"))
    if len(gv) >= 3:
        fig, (a1, a2) = st.fig(1, 2)
        xs = range(len(gv))
        a1.bar(xs, [g_[1] for g_ in gv], 0.65, color=[g_[3] for g_ in gv], edgecolor="black", linewidth=1.2)
        for i, g_ in enumerate(gv):
            a1.text(i, g_[1] + 0.6, f"{g_[1]:.1f}", ha="center", va="bottom", fontsize=st.LABEL - 2)
        if nog:
            a1.axhline(nog, color=st.C["red"], ls=":", lw=3)
            a1.text(-0.4, nog + 5.5, f"dotted: no gussets at all, {nog:.1f} Hz", color=st.C["red"], fontsize=st.NOTE, ha="left", va="bottom")
        a1.set_xticks(list(xs)); a1.set_xticklabels([g_[0] for g_ in gv], fontsize=st.NOTE)
        a1.set_ylabel("First natural frequency (Hz)"); a1.set_ylim(0, 66); a1.grid(axis="x", visible=False)
        sv = [g_ for g_ in gv if g_[2] is not None]
        a2.bar(range(len(sv)), [g_[2] for g_ in sv], 0.65, color=[g_[3] for g_ in sv], edgecolor="black", linewidth=1.2)
        for i, g_ in enumerate(sv):
            a2.text(i, g_[2] + 0.15, f"{g_[2]:.1f}", ha="center", va="bottom", fontsize=st.LABEL - 2)
        a2.set_xticks(range(len(sv))); a2.set_xticklabels([g_[0] for g_ in sv], fontsize=st.NOTE)
        a2.set_ylabel("Lens drop under gravity (µm)"); a2.set_ylim(0, max(g_[2] for g_ in sv) * 1.25 if sv else 1); a2.grid(axis="x", visible=False)
        gm = val.get(("FT-1-machined", "gantry_f1_gusset_fix_minus_full_gussets"))
        t_ = (f"The gusset fix: {abs(gm):.1f} Hz and under 1 µm of lens drop, no real change" if gm is not None and
              all(abs(val[(a_, "lens_sag_gravity")] - val[(b_, "lens_sag_gravity")]) < 1 for a_, b_ in
                  (("FT-1-machined", "FT-1-machined-fullgussets"), ("FT-1-flat", "FT-1-flat-fullgussets"))
                  if (a_, "lens_sag_gravity") in val and (b_, "lens_sag_gravity") in val)
              else (f"The gusset fix changes the frequency by {gm:+.1f} Hz" if gm is not None else "Gussets on the head mount"))
        fig.suptitle(t_, fontsize=st.TITLE, fontweight="bold", x=0.5, y=0.975)
        made.append(st.save(fig, "struct-gusset-fix.png", sub=SUB + "; frame as drawn, bolted joints (middle)", rect=(0.0, 0.03, 1.0, 1.0)))
    # 6. T-nut-slot joints (like for like: the same split model, only the slot springs change)
    tn = res.get("tnut_range", {})
    rows = tn.get("g3 bolted (middle), flat MK-09 split") or []
    if len(rows) >= 3:
        fig, (a1, a2) = st.fig(1, 2)
        order = ["1e3", "1e6", "3e6", "1e7", "1e8", "rigid"]
        lab = {"1e3": "almost\nloose", "1e6": "loose", "3e6": "medium", "1e7": "firm", "1e8": "very\nfirm", "rigid": "rigid"}
        names = {"g3 bolted (middle), flat MK-09 split": FRAME_AS_DRAWN,
                 "g4b bolted, thick plates, flat MK-09 split": "two more diagonals, stiff feet"}
        cols = {"g3 bolted (middle), flat MK-09 split": st.C["orange"], "g4b bolted, thick plates, flat MK-09 split": st.C["blue"]}
        for label, rws in tn.items():
            if label not in names:
                continue
            by = {r["tnut"]: r for r in rws}
            xs = [i for i, t in enumerate(order) if t in by]
            if len(xs) < 2:
                continue
            a1.plot(xs, [by[order[i]]["f1"] for i in xs], marker="o", color=cols[label], lw=st.LW, ms=st.MS, label=names[label])
            for i in xs:
                a1.text(i, by[order[i]]["f1"] + 0.5, f"{by[order[i]]['f1']:.1f}", ha="center", va="bottom", fontsize=st.NOTE - 2, color=cols[label])
            ys = [(i, by[order[i]].get("lens_sag_um")) for i in xs if by[order[i]].get("lens_sag_um") is not None]
            a2.plot([y_[0] for y_ in ys], [y_[1] for y_ in ys], marker="o", color=cols[label], lw=st.LW, ms=st.MS)
        a1.axhline(F_MIN, color=st.C["black"], ls="--", lw=3)
        a1.text(-0.3, F_MIN + 0.4, "60 Hz minimum", fontsize=st.NOTE, ha="left", va="bottom")
        for ax_ in (a1, a2):
            ax_.set_xticks(range(len(order)))
            ax_.set_xticklabels([lab[t] for t in order], fontsize=st.NOTE)
            ax_.set_xlabel("Tightness of each slot-and-nut joint")
            ax_.set_xlim(-0.5, len(order) - 0.5)
        a1.set_ylabel("First natural frequency (Hz)")
        a1.set_ylim(40, 70)
        a1.legend(loc="lower right", fontsize=st.LEGEND - 2)
        a2.set_ylabel("Lens drop under gravity (µm)")
        a2.set_ylim(0, 12)
        by = {r["tnut"]: r for r in rows}
        if "rigid" in by and "1e6" in by:
            df = by["rigid"]["f1"] - by["1e6"]["f1"]
            ds = (by["1e6"].get("lens_sag_um") or 0) - (by["rigid"].get("lens_sag_um") or 0)
            fig.suptitle(f"Slot joints, loose to rigid: under {max(abs(df), 0.01):.2f} Hz and {max(ds, 0.01):.1f} µm of lens drop",
                         fontsize=st.TITLE, fontweight="bold", x=0.5, y=0.975)
        made.append(st.save(fig, "struct-tnut-joint-range.png", rect=(0.0, 0.03, 1.0, 1.0),
                            sub="CalculiX 2.21, 12 mm; flat mount's pieces meshed apart, one spring set per slot joint; compared within the same model; struct_cfg.py"))
    for p in made:
        print("wrote", p)
    return made


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    if cmd in ("results", "all"):
        write_results()
    if cmd in ("plots", "all"):
        plots()
