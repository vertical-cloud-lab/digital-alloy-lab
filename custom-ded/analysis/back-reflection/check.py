#!/usr/bin/env python3
"""Checks of the CuDED-1 back-reflection tracer against closed forms and against itself (issue 514).

    python check.py          # about 1 min; exit status 1 if any check fails

1. The absorptances in materials.py are the melt-pool model's (custom-ded/sim/meltpool/materials.py, IR row).
2. Energy closes: every watt that leaves the fiber ends in exactly one bin, for every surface type.
3. Cat's eye at focus: a perfect flat mirror at the focus of ideal lenses sends everything that reaches it back into
   the core, less the coatings and the window (closed form below).
4. A dome centered on the focus is a cat's eye too, at the pool's own reflectance.
5. A flat mirror out of focus: the 3D tracer against an independent paraxial (ABCD) trace of the same rays through
   ideal lenses, the window and the end cap, with the same apertures and an absorbing nozzle.
6. Symmetry: a flat plate tilted +3 and -3 degrees, and tilted 3 degrees about two azimuths, give the same bins.
7. Height fields (beads): hits lie on the surface, and a ray reflected off a convex bead does not hit the point it left.
"""
from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import head as H  # noqa: E402
import materials as M  # noqa: E402
import surfaces as S  # noqa: E402
from powder import PowderLayer  # noqa: E402

TRANSIT = {"at_tip", "on_work", "reflected", "through_window"}
FAILS = []


def ok(name, cond, detail):
    print(f"[{'PASS' if cond else 'FAIL'}] {name}: {detail}")
    if not cond:
        FAILS.append(name)


class Perfect:
    """A lossless mirror material."""
    name = "perfect mirror"
    R0 = 1.0

    def R(self, cos_i):
        return np.ones_like(np.asarray(cos_i, float))


def closes(tal, P):
    return sum(v for k, v in tal.items() if k not in TRANSIT and not k.startswith("mon_")) - P


def t_up(h):
    """Transmission of the train from the window bottom to the fiber face, per ray (all at small angles)."""
    faces = 7 + (2 if h.ucg_t > 0 else 0)        # window 2, focus lens 2, collimator 2, end cap 1, cover glass 2
    return (1 - h.ar_R) ** faces * (1 - h.win_abs)


# ---------------------------------------------------------------------------- 1. materials
def check_materials():
    path = HERE.parent.parent / "sim" / "meltpool" / "materials.py"
    spec = importlib.util.spec_from_file_location("meltpool_materials", path)
    mm = importlib.util.module_from_spec(spec)
    sys.modules["meltpool_materials"] = mm
    spec.loader.exec_module(mm)
    bad = []
    for al in ["Cu", "CuNi90", "CuNi70", "NAB"]:
        (st, pool) = mm.ALLOYS[al].A["IR1070"]
        mine = M.ABSORPTANCE[al]
        if tuple(st) != tuple(mine["start"]) or tuple(pool) != tuple(mine["pool"]):
            bad.append(al)
    ok("absorptances match the melt-pool model", not bad, f"alloys checked Cu, CuNi90, CuNi70, NAB; mismatches {bad}")
    cu = M.states("Cu")["polished"]
    ok("polished Cu from Johnson and Christy", abs(cu.R0 - 0.973) < 0.002, f"R0 {cu.R0:.4f} (expected 0.973)")


# ---------------------------------------------------------------------------- 2. energy
def check_energy():
    cu, nab = M.states("Cu"), M.states("NAB")
    hp = H.trim_focus(H.Head(lens="planoconvex", defocus=19.0))
    hi = H.Head(lens="ideal", defocus=-19.0).layout()
    cases = [
        ("flat polished Cu, level", hp, S.Plane(cu["polished"])),
        ("flat blasted Cu, tilt 6", hp, S.Plane(cu["oxidized"], sigma=0.4, tilt_deg=6)),
        ("dome Rc 19 on Cu, tilt 3", hi, S.Cap(19.0, 2.5, cu["liquid_hi"], cu["polished"], tilt_deg=3)),
        ("dish Rc -19, offset 0.5", hp, S.Cap(-19.0, 2.5, cu["liquid_hi"], cu["polished"], y0=0.5)),
        ("bead on a plate, NAB", hp, S.Bead(mat_pool=nab["liquid_hi"], mat_solid=nab["hot"], mat_sub=nab["oxidized"],
                                            mode="plate", tilt_deg=3, azim_deg=90)),
        ("bead on a wall, NAB, tilt 10", hp, S.Bead(mat_pool=nab["liquid_hi"], mat_solid=nab["hot"], mode="wall",
                                                     tilt_deg=10, azim_deg=45)),
        ("bead beside the last, Cu", hi, S.Bead(mat_pool=cu["liquid_hi"], mat_solid=cu["hot"], mode="pad",
                                                tilt_deg=0)),
        ("powder on a plate", hp, PowderLayer(cu["oxidized"], cu["polished"], coverage=0.6, cell=1.0)),
    ]
    worst = 0.0
    for name, h, w in cases:
        tal, _ = H.run(h, w, n=40_000, seed=17)
        e = closes(tal, h.P)
        worst = max(worst, abs(e))
        if abs(e) > 1e-3:
            print(f"    {name}: off by {e:.2e} W")
    ok("energy closes", worst < 1e-3, f"{len(cases)} cases, worst imbalance {worst:.1e} W of 1,000")


# ---------------------------------------------------------------------------- 3, 4. cat's eyes
def check_cats_eyes():
    h = H.Head(lens="ideal", defocus=0.0).layout()
    tal, _ = H.run(h, S.Plane(Perfect()), n=100_000, seed=3)
    expect = tal["on_work"] * t_up(h)
    fib = tal["core"] + tal.get("cladding", 0)
    # The closed form gives what reaches the fiber end. The window and end cap are plane plates in a beam of up to
    # 0.2 NA, and their spherical aberration blurs the return a few um, so 1-2 % lands just outside the core.
    ok("cat's eye at focus (perfect mirror)", abs(fib / expect - 1) < 0.005 and tal["core"] > 0.97 * expect,
       f"core + cladding {fib:.1f} W against {expect:.1f} W (on the work {tal['on_work']:.1f} W x T_up "
       f"{t_up(h):.4f}); core alone {tal['core']:.1f} W")
    cu = M.states("Cu")
    R, w = 19.0, 4.0
    cap = S.Cap(R, w, cu["liquid_hi"], cu["polished"])
    h2 = H.Head(lens="ideal", defocus=cap.cz).layout()       # focus exactly at the dome's center (cz < 0)
    tal, _ = H.run(h2, cap, n=100_000, seed=4)
    R0 = float(cu["liquid_hi"].R(1.0))
    expect = tal["on_work"] * R0 * t_up(h2)
    fib = tal["core"] + tal.get("cladding", 0)
    ok("dome centered on the focus", abs(fib / expect - 1) < 0.005 and tal["core"] > 0.97 * expect,
       f"core + cladding {fib:.1f} W against {expect:.1f} W (R0 {R0:.3f}; dome radius 19 mm, focus {cap.cz:.3f} mm); "
       f"core alone {tal['core']:.1f} W")
    # the same dome 0.1 mm off center: the cat's eye is sharp
    h3 = H.Head(lens="ideal", defocus=cap.cz + 0.1).layout()
    tal3, _ = H.run(h3, cap, n=100_000, seed=5)
    ok("0.1 mm off center costs core coupling", tal3["core"] < 0.97 * tal["core"],
       f"core {tal3['core']:.1f} W against {tal['core']:.1f} W centered")


# ---------------------------------------------------------------------------- 5. paraxial cross-check
def _refract_plane(d, n1, n2):
    """Exact refraction of unit directions d at a plane z = const (normal along z)."""
    st = d[:, :2] * (n1 / n2)
    s2 = np.sum(st * st, axis=1)
    dz = np.sign(d[:, 2]) * np.sqrt(np.maximum(1 - s2, 0))
    return np.concatenate([st, dz[:, None]], axis=1)


def _prop(p, d, z):
    t = (z - p[:, 2]) / d[:, 2]
    return p + t[:, None] * d


def _ideal(d, p, f):
    sgn = np.sign(d[:, 2])
    s = d[:, :2] / np.abs(d[:, 2])[:, None] - p[:, :2] / f
    out = np.concatenate([s, sgn[:, None]], axis=1)
    return out / np.linalg.norm(out, axis=1)[:, None]


def paraxial_flat(h, R0, n=400_000, seed=9):
    """Independent trace of a level flat mirror at z = 0: planes, ideal lenses and apertures only. Returns (core,
    cladding) W."""
    rng = np.random.default_rng(seed)
    r = H.fiber_rays(h, n, rng)
    p, d, w = r.p, r.d, r.w.copy()
    z, nfs = h.z, M.N_FS
    alive = np.ones(n, bool)
    T = 1 - h.ar_R

    def ap(p, rad):
        return np.hypot(p[:, 0], p[:, 1]) <= rad

    # down: end cap, cover glass
    p = _prop(p, d, z["ec_f"]); alive &= ap(p, h.ec_d / 2); d = _refract_plane(d, nfs, 1.0); w *= T
    if h.ucg_t > 0:
        p = _prop(p, d, z["ucg_t"]); alive &= ap(p, h.ucg_ca / 2) & ap(p, h.holder_d / 2)
        d = _refract_plane(d, 1.0, nfs); w *= T
        p = _prop(p, d, z["ucg_b"]); alive &= ap(p, h.ucg_ca / 2); d = _refract_plane(d, nfs, 1.0); w *= T
    for key, f, ca in (("col", h.f_col, h.ca_col), ("foc", h.f_foc, h.ca_foc)):
        p = _prop(p, d, z[key]); alive &= ap(p, ca / 2) & ap(p, h.housing_d / 2); d = _ideal(d, p, f); w *= T * T
    p = _prop(p, d, z["win_t"]); alive &= ap(p, h.win_ca / 2); d = _refract_plane(d, 1.0, nfs); w *= T * (1 - h.win_abs)
    p = _prop(p, d, z["win_b"]); alive &= ap(p, h.win_ca / 2); d = _refract_plane(d, nfs, 1.0); w *= T
    for zz, rr in ((z["ntop"], h.bore_top / 2), (z["tip"], h.tip_bore / 2)):
        p = _prop(p, d, zz); alive &= ap(p, rr)
    on_work = w[alive].sum()
    p = _prop(p, d, 0.0); d = d * np.array([1, 1, -1.0]); w = w * R0
    for zz, rr in ((z["tip"], h.tip_bore / 2), (z["ntop"], h.bore_top / 2)):
        p = _prop(p, d, zz); alive &= ap(p, rr)
    p = _prop(p, d, z["win_b"]); alive &= ap(p, h.win_ca / 2); d = _refract_plane(d, 1.0, nfs); w *= T * (1 - h.win_abs)
    p = _prop(p, d, z["win_t"]); alive &= ap(p, h.win_ca / 2); d = _refract_plane(d, nfs, 1.0); w *= T
    for key, f, ca in (("foc", h.f_foc, h.ca_foc), ("col", h.f_col, h.ca_col)):
        p = _prop(p, d, z[key]); alive &= ap(p, ca / 2) & ap(p, h.housing_d / 2); d = _ideal(d, p, f); w *= T * T
    if h.ucg_t > 0:
        p = _prop(p, d, z["ucg_b"]); alive &= ap(p, h.ucg_ca / 2); d = _refract_plane(d, 1.0, nfs); w *= T
        p = _prop(p, d, z["ucg_t"]); alive &= ap(p, h.ucg_ca / 2); d = _refract_plane(d, nfs, 1.0); w *= T
        alive &= ap(_prop(p, d, z["ec_f"]), h.holder_d / 2)
    p = _prop(p, d, z["ec_f"]); alive &= ap(p, h.ec_d / 2); d = _refract_plane(d, 1.0, nfs); w *= T
    p = _prop(p, d, z["fib"])
    rr = np.hypot(p[:, 0], p[:, 1]); na = nfs * np.hypot(d[:, 0], d[:, 1])
    core = alive & (rr < h.core_um * 5e-4) & (na < h.na_core)
    clad = alive & ~core & (rr < h.clad_um * 5e-4) & (na < h.na_clad)
    return w[core].sum(), w[clad].sum(), on_work


def check_paraxial():
    cu = M.states("Cu")["polished"]
    for dz in (19.0, -19.0, 6.0):
        h = H.Head(lens="ideal", defocus=dz, R_noz=0.0).layout()
        tal, _ = H.run(h, S.Plane(cu), n=400_000, seed=21)
        core_p, clad_p, _ = paraxial_flat(h, cu.R0, seed=21)      # the same seed: the same launched rays
        rel_core = tal["core"] / core_p - 1 if core_p > 0 else 0
        rel_clad = tal["cladding"] / clad_p - 1 if clad_p > 0 else 0
        ok(f"flat mirror {dz:+.0f} mm out of focus vs. paraxial trace (same rays)",
           abs(rel_core) < 1e-6 and abs(rel_clad) < 1e-6,
           f"core {tal['core']:.2f} vs {core_p:.2f} W, cladding {tal['cladding']:.1f} vs {clad_p:.1f} W")


# ---------------------------------------------------------------------------- 5b. the sourced head (Head B)
def check_sourced():
    """The sourced head: biconvex lenses, a cover glass, a 7.5 mm bore and 15 mm stand-off."""
    n = H.M.N_FS
    worst = 0.0
    for f, t in ((100.0, 4.5), (200.0, 4.8)):
        R = H._biconvex_R(f, t, n)
        f_back = 1.0 / ((n - 1.0) * (2.0 / R - (n - 1.0) * t / (n * R * R)))
        worst = max(worst, abs(f_back / f - 1))
    ok("biconvex radii give the focal lengths", worst < 1e-12, f"thick-lens formula round trip, worst {worst:.0e}")
    # With a low-NA fiber the real biconvex train is nearly aberration-free: a mirror at focus must send the closed
    # form back to the fiber end, almost all of it into the core. (At the real NA the singlets' spherical aberration
    # spreads the return over the cladding; that is physics, and the scans keep it.)
    h = H.trim_focus(H.sourced(defocus=0.0, bpp=0.5))
    tal, _ = H.run(h, S.Plane(Perfect()), n=100_000, seed=3)
    expect = tal["on_work"] * t_up(h)
    fib = tal["core"] + tal.get("cladding", 0)
    ok("sourced head: cat's eye at low NA (real biconvex lenses, cover glass)",
       abs(fib / expect - 1) < 0.005 and tal["core"] > 0.9 * expect,
       f"core + cladding {fib:.1f} W against {expect:.1f} W; core alone {tal['core']:.1f} W")
    cu, nab = M.states("Cu"), M.states("NAB")
    hb = H.trim_focus(H.sourced(defocus=19.0))
    cases = [S.Plane(cu["polished"]), S.Plane(cu["oxidized"], sigma=0.4, tilt_deg=10),
             S.Cap(19.0, 2.5, cu["liquid_hi"], cu["polished"], tilt_deg=6),
             S.Bead(mat_pool=nab["liquid_hi"], mat_solid=nab["hot"], mat_sub=nab["oxidized"], mode="plate",
                    tilt_deg=10, azim_deg=90)]
    worst = 0.0
    for w in cases:
        tal, _ = H.run(hb, w, n=40_000, seed=17)
        worst = max(worst, abs(closes(tal, hb.P)))
    ok("sourced head: energy closes", worst < 1e-3, f"{len(cases)} cases, worst imbalance {worst:.1e} W")
    for dz in (19.0, -19.0):
        h = H.sourced(lens="ideal", defocus=dz, R_noz=0.0)
        tal, _ = H.run(h, S.Plane(cu["polished"]), n=400_000, seed=21)
        core_p, clad_p, _ = paraxial_flat(h, cu["polished"].R0, seed=21)
        rel_core = tal["core"] / core_p - 1 if core_p > 0 else 0
        rel_clad = tal["cladding"] / clad_p - 1 if clad_p > 0 else 0
        ok(f"sourced head (ideal lenses), flat mirror {dz:+.0f} mm out of focus vs. paraxial trace (same rays)",
           abs(rel_core) < 1e-6 and abs(rel_clad) < 1e-6,
           f"core {tal['core']:.2f} vs {core_p:.2f} W, cladding {tal['cladding']:.1f} vs {clad_p:.1f} W")


# ---------------------------------------------------------------------------- 5c. the layout: collimation, focus
def _down_through(rays, h, first, last):
    """Carry downward rays across the faces from `first` to `last` (names in surfaces_top_down), no ghosts."""
    names = [s["name"] for s in H.surfaces_top_down(h)]
    i0, i1 = names.index(first), names.index(last)
    tal = H.Tally()
    for s in H.surfaces_top_down(h)[i0:i1 + 1]:
        rays = H.cross(rays, s, True, tal, None, h, s["wall_r"], s["wall_bin"])
    return rays


def check_layout():
    """The layout's own arithmetic, which the energy and paraxial checks can't see: a point on the fiber axis must
    leave the collimator collimated (end cap and cover glass included), and a collimated ray near the axis must
    cross it at z = defocus (window included) before any focus trim."""
    worst_slope, worst_dz, n_cases = 0.0, 0.0, 0
    for which in ("A", "B", "C"):
        for lens in ("ideal", H.REAL_LENS[which]):
            for dz in (19.0, -19.0):
                h = H.make(which, lens=lens, defocus=dz)          # focus_trim 0: the paraxial layout
                last_col, first_foc = ("col", "foc") if lens == "ideal" else ("col_bot", "foc_top")
                # a 1 mrad fan from the fiber's center, inside the end cap
                ph = np.linspace(0, 2 * np.pi, 8, endpoint=False)
                a = 1e-3
                d_air = np.stack([np.sin(a) * np.cos(ph), np.sin(a) * np.sin(ph), -np.full(8, np.cos(a))], axis=1)
                d_gl, _ = H.refract(d_air, np.tile([0, 0, 1.0], (8, 1)), 1.0, M.N_FS)
                fan = H.Rays(np.tile([0.0, 0.0, h.z["fib"]], (8, 1)), d_gl, np.ones(8))
                out = _down_through(fan, h, "ec_front", last_col)
                slope = np.hypot(out.d[:, 0], out.d[:, 1]) / np.abs(out.d[:, 2])
                worst_slope = max(worst_slope, float(slope.max()) / a) if len(out) == 8 else 1.0
                # a collimated ray 0.01 mm off the axis, from just below the collimator to below the window
                z0 = (h.z["col"] if lens == "ideal" else h.z["col_b"]) - 0.5
                ray = H.Rays(np.array([[0.01, 0.0, z0]]), np.array([[0.0, 0.0, -1.0]]), np.ones(1))
                out = _down_through(ray, h, first_foc, "win_bot")
                z_cross = out.p[0, 2] - out.p[0, 0] * out.d[0, 2] / out.d[0, 0]
                worst_dz = max(worst_dz, abs(z_cross - dz))
                n_cases += 1
    ok("collimator: a point on the fiber axis leaves collimated", worst_slope < 1e-3,
       f"{n_cases} cases (heads A, B, C; ideal and real lenses; +-19 mm): worst residual slope "
       f"{worst_slope:.1e} of the 1 mrad input")
    ok("focus: a paraxial collimated ray crosses the axis at the set defocus", worst_dz < 0.01,
       f"{n_cases} cases: worst miss {worst_dz:.4f} mm (before the real lenses' focus trim)")


# ---------------------------------------------------------------------------- 6. symmetry
def check_symmetry():
    cu = M.states("Cu")["polished"]
    h = H.trim_focus(H.Head(lens="planoconvex", defocus=19.0))
    keys = ["core", "cladding", "ferrule", "lower_tube", "focus_mount", "bore", "tip_face", "chamber"]
    res = {}
    for tag, tilt, az in (("+3", 3, 0), ("-3", -3, 0), ("+3 az 90", 3, 90), ("+3 az 37", 3, 37)):
        tal, _ = H.run(h, S.Plane(cu, tilt_deg=tilt, azim_deg=az), n=200_000, seed=31)
        res[tag] = tal
    worst = 0.0
    for tag in ("-3", "+3 az 90", "+3 az 37"):
        for k in keys:
            a, b = res["+3"].get(k, 0), res[tag].get(k, 0)
            worst = max(worst, abs(a - b) / max(1.0, 0.03 * max(a, b)))
    ok("flat plate: tilt sign and azimuth don't matter", worst < 1.0,
       f"worst bin difference {worst:.2f} of the allowance (1 W or 3 %)")


# ---------------------------------------------------------------------------- 7. height fields
def check_heightfield():
    nab = M.states("NAB")
    rng = np.random.default_rng(5)
    worst_gap, self_hits, n_ref = 0.0, 0, 0
    for mode in ("plate", "wall", "pad"):
        b = S.Bead(mat_pool=nab["liquid_hi"], mat_solid=nab["hot"], mat_sub=nab["oxidized"], mode=mode, tilt_deg=7,
                   azim_deg=25)
        n = 20_000
        p = np.stack([rng.uniform(-2.5, 2.5, n), rng.uniform(-2.5, 2.5, n), np.full(n, 30.0)], axis=1)
        d = np.stack([rng.normal(0, 0.15, n), rng.normal(0, 0.15, n), -np.ones(n)], axis=1)
        d /= np.linalg.norm(d, axis=1)[:, None]
        t = b.intersect(p, d)
        hit = np.isfinite(t)
        q = p[hit] + t[hit, None] * d[hit]
        qs = b.to_s(q)
        gap = np.abs(qs[:, 2] - b.S(qs[:, 0], qs[:, 1]))
        worst_gap = max(worst_gap, float(gap.max()))
        tal = H.Tally()
        up = b.reflect(q, d[hit], np.ones(int(hit.sum())), tal)
        t2 = b.intersect(up.p, up.d)
        self_hits += int(np.sum(t2 < 1e-3))
        n_ref += len(up)
    ok("bead hits lie on the surface", worst_gap < 1e-5, f"worst |z - S| {worst_gap:.1e} mm over 3 bead modes")
    ok("no self-hits after reflection", self_hits <= 2e-4 * n_ref,
       f"{self_hits} of {n_ref} reflected rays re-hit within 1 um")


def check_facets():
    """The rough-surface facet sampler (Work._facets). At normal incidence its facets' RMS total slope is the sigma
    asked for. At grazing incidence each facet is drawn in proportion to the area it shows the ray, so the mean slope
    along the plane of incidence has a closed form: with p ~ N(0, s^2) per axis (s = sigma / sqrt 2) and weight
    max(cos i + p sin i, 0), E[p] = (a s phi(c) + b s^2 (c phi(c) + Q(c))) / (a Q(c) + b s phi(c)), a = cos i,
    b = sin i, c = -a / (b s), Q the upper normal tail. The sampler before the 2026-12-18 fix missed it by 130
    standard errors at 75 deg and sigma 0.5 (0.239 against 0.309), and fell back to the mean normal for 0.3-0.9 %
    of draws."""
    print("\nfacet sampler")
    w = S.Work()
    w.rng = np.random.default_rng(1)
    n = 200_000
    n0 = np.tile([0.0, 0.0, 1.0], (n, 1))
    sig = 0.05
    m = w._facets(np.tile([0.0, 0.0, -1.0], (n, 1)), n0, np.full(n, sig))
    rms = math.sqrt(np.mean((m[:, 0] ** 2 + m[:, 1] ** 2) / m[:, 2] ** 2))
    ok("facets: RMS slope at normal incidence", abs(rms / sig - 1) < 0.02, f"{rms:.4f} for sigma {sig}")
    for th_deg, sig in ((75, 0.2), (75, 0.5)):
        th = math.radians(th_deg)
        a, b, s = math.cos(th), math.sin(th), sig / math.sqrt(2.0)
        c = -a / (b * s)
        phi, Q = math.exp(-c * c / 2) / math.sqrt(2 * math.pi), 0.5 * math.erfc(c / math.sqrt(2))
        exact = (a * s * phi + b * s * s * (c * phi + Q)) / (a * Q + b * s * phi)
        m = w._facets(np.tile([b, 0.0, -a], (n, 1)), n0, np.full(n, sig))
        p = -m[:, 0] / m[:, 2]
        se = p.std() / math.sqrt(n)
        fell = np.mean(np.all(m == n0, axis=1))
        ok(f"facets: area-weighted mean slope, {th_deg} deg, sigma {sig}", abs(p.mean() - exact) < 4 * se,
           f"{p.mean():.4f} vs {exact:.4f} exact (standard error {se:.4f})")
        ok(f"facets: no draw falls back to the mean normal, {th_deg} deg, sigma {sig}", fell < 1e-4, f"{fell:.1e}")


if __name__ == "__main__":
    check_materials()
    check_energy()
    check_cats_eyes()
    check_paraxial()
    check_sourced()
    check_layout()
    check_symmetry()
    check_heightfield()
    check_facets()
    print("\nall checks pass" if not FAILS else f"\nFAILED: {FAILS}")
    sys.exit(1 if FAILS else 0)
