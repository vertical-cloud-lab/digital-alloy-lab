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
TNUT_TEXT = {"rigid": "rigid", "1e8": "100 kN m/rad, 100 kN/mm", "1e7": "10 kN m/rad, 50 kN/mm", "3e6": "3 kN m/rad, 20 kN/mm",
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
    for label, s in (("g3 as drawn, bolted joints (middle)", "mid"), ("g3 as drawn, bonded", "bonded")):
        rows = []
        for h in (20, 16, 12, 10, 9, 8, 7, 6):
            c = ok(cases, key("g3", "asdrawn", h, s))
            if c:
                st = statics(c) if "static" in c else {}
                rows.append(dict(h=h, nodes=c["nodes"], f1=c["modal"]["freqs_hz"][0], f2=c["modal"]["freqs_hz"][1], f3=c["modal"]["freqs_hz"][2],
                                 lens_sag_um=st.get("lens_sag_um"), spot_gravity_um=st.get("spot_gravity_um"), lens_tilt_urad=st.get("lens_tilt_urad"),
                                 pull_across_max=st.get("pull_across_max"), ccx_s=(c["modal"]["ccx_s"], c.get("static", {}).get("ccx_s"))))
        series[label] = rows
        for a, b in zip(rows[:-1], rows[1:]):
            for metric, unit in (("f1", "Hz"), ("f2", "Hz"), ("f3", "Hz"), ("lens_sag_um", "um"), ("spot_gravity_um", "um"), ("lens_tilt_urad", "urad")):
                if a.get(metric) and b.get(metric):
                    conv.append(dict(case=label, metric=f"{metric}" + ("" if metric.endswith("um") or metric.endswith("urad") else f"_{unit}"),
                                     coarse_h_mm=a["h"], fine_h_mm=b["h"], coarse=round(a[metric], 3), fine=round(b[metric], 3),
                                     change_pct=round((b[metric] - a[metric]) / a[metric] * 100, 2), coarse_nodes=a["nodes"], fine_nodes=b["nodes"]))
    extra["convergence_series"] = series
    # ---------------- T-nut-slot joints ----------------
    tn = {}
    for label, frame, mount, s in (("g3 bolted (middle), flat MK-09 split", "g3", "flat+split", "mid"),
                                   ("g4b bolted, thick plates, flat MK-09 split", "g4b", "flat+split", "br_thick"),
                                   ("g3 bolted (middle), machined-thickness MK-09 split", "g3", "split", "mid")):
        rows = []
        for t in ("rigid", "1e8", "1e7", "3e6", "1e6"):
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
    for label, sname in (("g3 as drawn, bolted joints (middle)", "mid"), ("g3 as drawn, bonded", "bonded")):
        rows = series.get(label, [])
        hs = [r_["h"] for r_ in rows]
        if 12 in hs and len(rows) >= 2:
            fine = rows[-1]
            base = rows[hs.index(12)]
            if fine["h"] < 12:
                for m_, unit in (("f1", "Hz"), ("lens_sag_um", "um"), ("spot_gravity_um", "um"), ("pull_across_max", "um/N")):
                    if base.get(m_) and fine.get(m_):
                        rec(R, "FT-1-machined", f"mesh_check{'' if sname == 'mid' else '_bonded'}_{m_}_change_pct_h12_to_h{fine['h']:g}",
                            (fine[m_] - base[m_]) / base[m_] * 100, "%",
                            f"{label}: {m_} at h 12 mm ({base['nodes']} nodes) {base[m_]:.3f}, at h {fine['h']:g} mm ({fine['nodes']} nodes) {fine[m_]:.3f}; "
                            f"sizes run: {', '.join(f'{x:g}' for x in hs)} mm", digits=3)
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
    res = dict(records=R, sweeps=sweeps, convergence=conv, tnut_range=extra.get("tnut", {}), convergence_series=extra.get("convergence_series", {}), meta=meta(cases))
    tmp = OUT / "results.json.tmp"
    tmp.write_text(json.dumps(res, indent=1, default=float))
    tmp.rename(OUT / "results.json")
    slim = {}
    for k, c in cases.items():
        c2 = {kk: vv for kk, vv in c.items() if kk not in ("joints", "stiffness")}
        if c2.get("minfo"):
            c2["minfo"] = dict(mount=c2["minfo"].get("mount"), built=c2["minfo"].get("built"))
        slim[k] = c2
    tmp = OUT / "cases.json.tmp"
    tmp.write_text(json.dumps(dict(note="raw results of every case run by struct_cfg.py (frequencies, the head body's mode vectors, its 6 x 6 static compliance, "
                                        "its motion under gravity); results.json is derived from this by struct_report.py", cases=slim), default=float, separators=(",", ":")))
    tmp.rename(OUT / "cases.json")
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
        cols = ["case", "metric", "coarse_h_mm", "fine_h_mm", "coarse", "fine", "change_pct", "coarse_nodes", "fine_nodes"]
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
    return "–" if x is None else f"{x:.{n}f}"


def write_readme(cases, res):
    notes = (HERE / "struct_notes.md")
    head = notes.read_text() if notes.exists() else "# Structure (CalculiX): gantry and head mount, by configuration\n"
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
            L.append(f"| `{cid}` | {vt[suf]} | " + (" / ".join(f"{x:.1f}" for x in f[:3]) if f else "–") + " | " +
                     (f"{st['lens_sag_um']:.1f} | {st['lens_tilt_urad']:.0f} | {st['spot_gravity_um']:.1f} | {st['pull_along']:.3f} / {st['pull_across_max']:.3f} |" if st and 'pull' in st
                      else "– | – | – | – |"))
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
        L += ["", "### Mesh convergence (g3 as drawn)", "", "| Case | Element size, mm | Nodes | Modes 1 / 2 / 3, Hz | Lens sag, µm | Spot shift under gravity, µm | ccx time modal / static, s |", "|---|---:|---:|---|---:|---:|---|"]
        for label, rows in ser.items():
            for r_ in rows:
                L.append(f"| {label} | {r_['h']:g} | {r_['nodes']} | {r_['f1']:.2f} / {r_['f2']:.2f} / {r_['f3']:.2f} | {fnum(r_.get('lens_sag_um'), 2)} | {fnum(r_.get('spot_gravity_um'), 2)} | {r_['ccx_s'][0]} / {r_['ccx_s'][1] if r_['ccx_s'][1] is not None else '–'} |")
        L += ["", "| Case | Metric | From, mm | To, mm | Change, % |", "|---|---|---:|---:|---:|"]
        for c_ in res.get("convergence", []):
            if c_["metric"] in ("f1_Hz", "lens_sag_um", "spot_gravity_um"):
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
    tmp = OUT / "README.md.tmp"
    tmp.write_text("\n".join(L))
    tmp.rename(OUT / "README.md")


# --------------------------------------------------------------------------------------------
# plots
# --------------------------------------------------------------------------------------------
def plots():
    sys.path.insert(0, str(HERE))
    import cfgstyle as st
    cases = load_cases()
    res = json.loads((OUT / "results.json").read_text())
    h0 = 12
    made = []
    # 1. machined against flat, with and without the gusset fix
    views = [("_bonded", "g3 as drawn,\nbonded joints"), ("", "g3 as drawn,\nbolted joints"), ("_g4b", "g4b: two more diagonals,\nstiff brace ends, thick feet")]
    cfgs = [("FT-1-machined-fullgussets", "machined, three full gussets (before the fix)", st.C["sky"]), ("FT-1-machined", "machined, gusset fix (as drawn now)", st.C["blue"]),
            ("FT-1-flat-fullgussets", "flat-cut, three full gussets", st.C["yellow"]), ("FT-1-flat", "flat-cut, gusset fix", st.C["orange"])]
    val = {(r["config"], r["metric"]): r["value"] for r in res["records"]}
    have = [(cid, lab, col) for cid, lab, col in cfgs if any((cid, f"gantry_f1{s}") in val for s, _ in views)]
    if have and ("FT-1-machined", "gantry_f1") in val:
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
        ax.axhline(F_MIN, color=st.C["black"], ls="--", lw=3)
        ax.text(len(views) - 0.52, F_MIN + 0.8, "60 Hz minimum", fontsize=st.TICK, ha="right", va="bottom")
        ax.set_xticks(range(len(views)))
        ax.set_xticklabels([t for _, t in views], fontsize=st.TICK)
        ax.set_ylabel("first natural frequency, Hz")
        ax.set_ylim(0, 84)
        ax.grid(axis="x", visible=False)
        ax.legend(loc="upper left", ncol=2, fontsize=st.LEGEND - 1)
        d = [abs(val[(a, f"gantry_f1{s}")] - val[(b, f"gantry_f1{s}")]) for s, _ in views for a, b in (("FT-1-machined", "FT-1-flat"), ("FT-1-machined-fullgussets", "FT-1-flat-fullgussets"))
             if (a, f"gantry_f1{s}") in val and (b, f"gantry_f1{s}") in val]
        ax.set_title(f"Flat-cut head mount: mode 1 within {max(d):.1f} Hz of the machined one" if d else "Mode 1 of the gantry, machined head mount")
        made.append(st.save(fig, "struct-f1-machined-vs-flat.png", sub="CalculiX 2.21, C3D10, 12 mm; head and lens 7.14 kg; struct_cfg.py"))
    # 2. f1 against the added mass at the collimator
    det = (res.get("sweeps") or {}).get("detail", {})
    if det and any(any(x is not None for x in d.get("fea_payload_7.14kg", {}).get("f1_Hz", [])[1:]) for d in det.values()):
        fig, ax = st.fig()
        styles = [("g4b_bolted_thick_plates", "g4b frame, stiff brace ends, thick feet", st.C["blue"]), ("g3_bolted", "g3 frame as drawn, bolted joints", st.C["orange"])]
        ymin, ymax = 1e9, 0
        for label, lab, col in styles:
            d = det.get(label)
            if not d:
                continue
            for pay, ls, mk, pl in (("fea_payload_7.14kg", "-", "o", "head and lens alone (7.14 kg)"), ("vendor_payload_10.37kg", "--", "s", "vendor-true head (10.37 kg)")):
                ys = d.get(pay, {}).get("f1_Hz", [])
                pts = [(m, y) for m, y in zip(MASS_KG, ys) if y is not None]
                if len(pts) > 1:
                    ax.plot([p[0] for p in pts], [p[1] for p in pts], ls=ls, marker=mk, color=col, lw=st.LW, ms=st.MS, label=f"{lab}, {pl}")
                    ymin, ymax = min(ymin, *[p[1] for p in pts]), max(ymax, *[p[1] for p in pts])
        ax.axhline(F_MIN, color=st.C["black"], ls="--", lw=3)
        ax.text(2.0, F_MIN + 0.3, "60 Hz minimum", fontsize=st.TICK, ha="right", va="bottom")
        lo = min(ymin, F_MIN) - 3
        hi = max(ymax, F_MIN) + 7
        ax.axvspan(0.2, 0.4, color=st.C["green"], alpha=0.18, lw=0)
        ax.axvspan(0.8, 2.0, color=st.C["purple"], alpha=0.15, lw=0)
        ax.text(0.3, lo + 0.6, "IPG fixed\ncollimator", fontsize=st.NOTE, ha="center", va="bottom")
        ax.text(1.4, lo + 0.6, "QBH or HLC-8 collimator module\nwith armored cable", fontsize=st.NOTE, ha="center", va="bottom")
        ax.set_xlabel("mass added at the collimator, kg")
        ax.set_ylabel("first natural frequency, Hz")
        ax.set_xlim(-0.05, 2.05)
        ax.set_ylim(lo, hi)
        ax.legend(loc="upper right", fontsize=st.LEGEND - 2, ncol=1)
        g4 = det.get("g4b_bolted_thick_plates", {}).get("fea_payload_7.14kg", {}).get("f1_Hz", [None] * 4)
        g3 = det.get("g3_bolted", {}).get("fea_payload_7.14kg", {}).get("f1_Hz", [None] * 4)
        ref = g4 if g4[0] and g4[-1] else g3
        if ref[0] and ref[-1]:
            ax.set_title(f"A 2 kg collimator module costs mode 1 {ref[0] - ref[-1]:.1f} Hz ({ref[0]:.1f} to {ref[-1]:.1f} Hz)")
        made.append(st.save(fig, "struct-f1-vs-head-load.png", sub="CalculiX 2.21, C3D10, 12 mm; point mass on the head body at the collimator's center; struct_cfg.py"))
    # 3. spot shift against fiber pull
    if det and any("fiber_pull_N" in d for d in det.values()):
        fig, ax = st.fig()
        d = det.get("g3_bolted") if "fiber_pull_N" in det.get("g3_bolted", {}) else next(v for v in det.values() if "fiber_pull_N" in v)
        cols = dict(along=st.C["blue"], x=st.C["red"], y=st.C["green"], z=st.C["purple"])
        top = 0
        for kk, vv in d.items():
            if kk.startswith("spot_shift_um_pull_"):
                nm = kk.replace("spot_shift_um_pull_", "")
                lab = "pull along the beam axis (up the fiber)" if nm.startswith("along") else f"pull across the beam axis, along {nm[-1]}"
                ax.plot(PULL_N, vv, marker="o", color=cols["along" if nm.startswith("along") else nm[-1]], lw=st.LW, ms=st.MS, label=lab)
                top = max(top, vv[-1])
        d4 = det.get("g4b_bolted_thick_plates", {})
        for kk, vv in d4.items():
            if kk.startswith("spot_shift_um_pull_") and d4 is not d:
                nm = kk.replace("spot_shift_um_pull_", "")
                ax.plot(PULL_N, vv, ls=":", color=cols["along" if nm.startswith("along") else nm[-1]], lw=st.LW - 1)
        if d4 and d4 is not d:
            ax.plot([], [], ls=":", color=st.C["gray"], lw=st.LW - 1, label="the same on the g4b frame")
        ax.set_xlabel("fiber pull at the collimator, N")
        ax.set_ylabel("spot shift at the bed, µm")
        ax.set_xlim(0, 20.5)
        ax.set_ylim(0, top * 1.25 if top else 1)
        ax.legend(loc="upper left")
        ax.set_title(f"A 20 N pull on the fiber moves the spot by {top:.1f} µm at most")
        made.append(st.save(fig, "struct-spot-shift-vs-fiber-pull.png", sub="CalculiX 2.21, static, C3D10, 12 mm; g3 frame as drawn with bolted joints; struct_cfg.py"))
    # 4. convergence
    ser = res.get("convergence_series", {})
    if any(len(v) >= 2 for v in ser.values()):
        fig, ax = st.fig()
        for (label, rows), col in zip(ser.items(), (st.C["blue"], st.C["orange"])):
            if len(rows) < 2:
                continue
            ax.plot([r["h"] for r in rows], [r["f1"] for r in rows], marker="o", color=col, lw=st.LW, ms=st.MS, label=label)
            for r in rows:
                ax.text(r["h"], r["f1"] + 0.5, f"{r['f1']:.1f}", ha="center", va="bottom", fontsize=st.NOTE + 2)
        ax.invert_xaxis()
        ax.set_xlabel("largest element size, mm (finer to the right)")
        ax.set_ylabel("first natural frequency, Hz")
        rows = ser.get("g3 as drawn, bolted joints (middle)", [])
        allv = [r["f1"] for v in ser.values() for r in v]
        ax.set_ylim(min(allv) - 6, max(allv) + 6)
        ax.legend(loc="center right")
        if len(rows) >= 2:
            ax.set_title(f"Mesh check: mode 1 moves {abs(rows[-1]['f1'] - rows[-2]['f1']) / rows[-2]['f1'] * 100:.1f} % from {rows[-2]['h']:g} to {rows[-1]['h']:g} mm elements")
        made.append(st.save(fig, "struct-convergence.png", sub="CalculiX 2.21, C3D10; g3 frame as drawn, machined MK-09; struct_cfg.py"))
    # 5. T-nut-slot joints
    tn = res.get("tnut_range", {})
    rows = tn.get("g3 bolted (middle), flat MK-09 split") or []
    if len(rows) >= 3:
        fig, ax = st.fig()
        order = ["1e6", "3e6", "1e7", "1e8", "rigid"]
        lab = {"1e6": "1 kN·m/rad\n10 kN/mm", "3e6": "3 kN·m/rad\n20 kN/mm", "1e7": "10 kN·m/rad\n50 kN/mm", "1e8": "100 kN·m/rad\n100 kN/mm", "rigid": "rigid"}
        for (label, rws), col in zip(tn.items(), (st.C["orange"], st.C["blue"], st.C["gray"])):
            by = {r["tnut"]: r for r in rws}
            xs = [i for i, t in enumerate(order) if t in by]
            if len(xs) < 2:
                continue
            ax.plot(xs, [by[order[i]]["f1"] for i in xs], marker="o", color=col, lw=st.LW, ms=st.MS, label=label.replace(", flat MK-09 split", "").replace("MK-09 split", "MK-09"))
            for i in xs:
                ax.text(i, by[order[i]]["f1"] + 0.6, f"{by[order[i]]['f1']:.1f}", ha="center", va="bottom", fontsize=st.NOTE + 2)
        ax.axhline(F_MIN, color=st.C["black"], ls="--", lw=3)
        ax.text(len(order) - 1, F_MIN + 0.4, "60 Hz minimum", fontsize=st.TICK, ha="right", va="bottom")
        ax.set_xticks(range(len(order)))
        ax.set_xticklabels([lab[t] for t in order])
        ax.set_xlabel("stiffness of each T-nut-slot joint in the flat head mount")
        ax.set_ylabel("first natural frequency, Hz")
        by = {r["tnut"]: r for r in rows}
        lo_ = min(r["f1"] for v in tn.values() for r in v)
        hi_ = max(r["f1"] for v in tn.values() for r in v)
        ax.set_ylim(min(lo_, F_MIN) - 6, max(hi_, F_MIN) + 8)
        ax.legend(loc="upper left")
        if "rigid" in by and "1e6" in by:
            ax.set_title(f"T-nut-slot joints in the flat mount cost mode 1 at most {by['rigid']['f1'] - by['1e6']['f1']:.1f} Hz")
        made.append(st.save(fig, "struct-tnut-joint-range.png", sub="CalculiX 2.21, C3D10, 12 mm; flange plate, top flange and gussets meshed apart, one spring set per interface; struct_cfg.py"))
    for p in made:
        print("wrote", p)
    return made


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    if cmd in ("results", "all"):
        write_results()
    if cmd in ("plots", "all"):
        plots()
