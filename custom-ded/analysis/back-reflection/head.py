"""The CuDED-1 coaxial powder head as a 3D ray tracer (issue 514).

Head frame: z up along the optical axis, toward the fiber; the nominal beam spot on the work at the origin. The work
surface (surfaces.py) is tilted in this frame; the head never moves. Lengths in mm, angles in radians, power in W.

What is traced, top to bottom (the default prescription is `Head()`; every value is an estimate unless its comment
gives a source):
  - the 50 um core delivery fiber in a QBH plug, with a fused-silica end cap in front of the fiber face;
  - the collimator, f 100 mm (CuDED-1's pick, design/architecture.md section 3), and the focus lens, f 200 mm; either
    plano-convex fused silica lenses with their real surfaces (`lens="planoconvex"`, curved side toward the
    collimated beam, the low-aberration way round) or ideal thin lenses (`lens="ideal"`);
  - the protective window (fused silica, plane parallel) in its drawer;
  - the nozzle: the conical beam bore, the tip face and the outer cone, all copper, with reflectance `R_noz`.
The returned light is followed back through all of it and binned where it is absorbed (see BINS). Below the window
the trace is non-sequential (rays can bounce between the nozzle and the work any number of times); above it,
sequential, with every mount and tube wall an absorbing bin.

Into the fiber: a highly multimode fiber (V about 32 for 50 um and NA 0.22 at 1,080 nm), so geometric optics: a ray
at the fiber face inside the core with sin(theta) < NA_core is guided by the core; one inside the cladding radius
(or inside the core but outside the core's NA) with sin(theta) < NA_clad is a cladding ray.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace

import numpy as np

import materials as M

EPS = 1e-9

# Bins for returned and lost light, in the order they are reported.
BINS = [
    "core", "cladding", "fiber_unguided", "ferrule", "qbh_face", "collimator_housing", "collimator_mount",
    "upper_tube", "focus_mount", "lower_tube", "window_mount", "window_abs", "drawer", "bore", "tip_face",
    "outer_cone", "work_abs", "chamber", "unresolved",
]
BIN_LABEL = {
    "core": "fiber core",
    "cladding": "fiber cladding",
    "fiber_unguided": "fiber end, outside both NAs",
    "ferrule": "inside the end cap, outside the fiber (lands on the fiber's holder)",
    "qbh_face": "QBH plug face around the end cap",
    "ar_return": "reflected back down by the AR coatings on the way up",
    "collimator_housing": "collimator housing (QBH side)",
    "collimator_mount": "collimator mount",
    "upper_tube": "tube between collimator and focus lens",
    "focus_mount": "focus lens mount",
    "lower_tube": "tube between focus lens and window",
    "window_mount": "window drawer frame",
    "window_abs": "absorbed in the window",
    "drawer": "window drawer cavity and nozzle top",
    "bore": "nozzle bore",
    "tip_face": "nozzle tip face",
    "outer_cone": "nozzle outer cone",
    "work_abs": "absorbed by the work (re-hits)",
    "chamber": "escaped into the chamber",
    "unresolved": "unresolved after the bounce limit",
}


@dataclass
class Head:
    # --- source: Raycus RFL-C1000 class, 50 um QBH fiber (design/architecture.md section 2)
    P: float = 1000.0
    core_um: float = 50.0
    clad_um: float = 400.0      # estimate until the laser's fiber sheet is read
    na_core: float = 0.22       # usual for multimode delivery fiber (estimate)
    na_clad: float = 0.46       # low-index polymer coating (estimate); with a high-index coating cladding light is stripped at once
    bpp: float = 2.0            # mm mrad, beam half-angle x radius (estimate until read)
    # --- QBH end cap
    ec_len: float = 5.0         # end cap length, fused silica (estimate)
    ec_d: float = 4.0           # end cap diameter (estimate)
    holder_d: float = 8.0       # QBH bore around the end cap; light inside it lands on the ferrule (estimate)
    # --- lenses
    lens: str = "planoconvex"   # or "ideal"
    f_col: float = 100.0        # design/architecture.md section 3
    ca_col: float = 28.0        # clear aperture of a D30 lens (estimate)
    ct_col: float = 5.0
    f_foc: float = 200.0
    ca_foc: float = 28.0
    ct_foc: float = 4.0
    gap_cf: float = 60.0        # collimator to focus lens, vertex to vertex (estimate)
    housing_d: float = 30.0     # inner diameter of the collimator housing and tubes (estimate)
    ar_R: float = 0.002         # reflectance of each AR-coated glass face at 1,080 nm (estimate, typical V-coat 0.1-0.25 %)
    # --- window
    win_t: float = 5.0
    win_ca: float = 26.0
    win_abs: float = 0.003      # fraction absorbed per pass: clean about 1e-4, fumed 0.3 %, dirty 1-3 % (estimates)
    drawer_h: float = 10.0      # window bottom above the nozzle top
    drawer_d: float = 30.0
    # --- nozzle (CuDED-1: 12-16 mm stand-off, tip D40 tapering to D16 over 60 mm: design/parts-for-cad.md P3)
    standoff: float = 12.0
    tip_bore: float = 5.0       # beam bore diameter at the tip (estimate)
    bore_top: float = 18.0      # bore diameter at the nozzle top (estimate)
    noz_len: float = 60.0
    tip_od: float = 16.0
    top_od: float = 40.0
    R_noz: float = 0.90         # copper nozzle at 1,080 nm: clean 0.97, fumed or spattered lower (estimate)
    # --- where the beam focuses: + above the work (beam diverging at the work), - below it
    defocus: float = 19.0
    focus_trim: float = 0.0     # lens-stack shift that puts the best (rms-minimum) focus at `defocus` (set by trim_focus)
    # --- upper cover glass between the QBH and the collimator (0 thickness = none); Raytools BC104: D30 x 1.5
    ucg_t: float = 0.0
    ucg_ca: float = 27.0
    ucg_gap: float = 15.0       # its top face below the end cap's front face (estimate)

    # derived positions, filled by layout()
    z: dict = field(default_factory=dict, repr=False)

    # ------------------------------------------------------------------ geometry
    @property
    def theta_fiber(self):
        """Beam half-angle out of the fiber (1/e2, in air)."""
        return self.bpp * 1e-3 / (self.core_um * 1e-3 / 2.0)     # mm mrad / mm -> mrad -> rad

    @property
    def theta_work(self):
        return self.theta_fiber * self.f_col / self.f_foc

    def spot_d(self):
        """1/e2 spot diameter at the work (paraxial): image of the core, blurred by the defocus."""
        d0 = self.core_um * 1e-3 * self.f_foc / self.f_col
        return math.hypot(d0, 2.0 * self.theta_work * abs(self.defocus))

    def layout(self):
        z = {}
        z["tip"] = self.standoff
        z["ntop"] = self.standoff + self.noz_len
        z["win_b"] = z["ntop"] + self.drawer_h
        z["win_t"] = z["win_b"] + self.win_t
        n = M.N_FS
        ucg_shift = self.ucg_t * (1.0 - 1.0 / n)       # the upper cover glass pushes the fiber's image away
        if self.lens == "biconvex":
            # equal radii; thick-lens focal length and back focal distance (fused silica at 1,080 nm)
            Rf = _biconvex_R(self.f_foc, self.ct_foc, n)
            Rc = _biconvex_R(self.f_col, self.ct_col, n)
            bfd_f = self.f_foc * (1.0 - (n - 1.0) * self.ct_foc / (n * Rf))
            bfd_c = self.f_col * (1.0 - (n - 1.0) * self.ct_col / (n * Rc))
            shift = self.win_t * (1.0 - 1.0 / n)
            z["foc_b"] = self.defocus + bfd_f + shift + self.focus_trim
            z["foc_t"] = z["foc_b"] + self.ct_foc
            z["foc_c"] = z["foc_t"] - Rf               # top face's center (upper cap)
            z["foc_c2"] = z["foc_b"] + Rf              # bottom face's center (lower cap)
            z["col_b"] = z["foc_t"] + self.gap_cf
            z["col_t"] = z["col_b"] + self.ct_col
            z["col_c"] = z["col_b"] + Rc               # bottom face's center (lower cap)
            z["col_c2"] = z["col_t"] - Rc              # top face's center (upper cap)
            z["ec_f"] = z["col_t"] + bfd_c + ucg_shift - self.ec_len / n
            z["fib"] = z["ec_f"] + self.ec_len
            self.Rf, self.Rc = Rf, Rc
        elif self.lens == "planoconvex":
            Rf = (n - 1.0) * self.f_foc
            Rc = (n - 1.0) * self.f_col
            # focus lens, curved side up: back focal distance below the flat face (paraxial)
            bfd = self.f_foc - self.ct_foc / n
            shift = self.win_t * (1.0 - 1.0 / n)      # the window pushes the focus away from the lens (down)
            z["foc_b"] = self.defocus + bfd + shift + self.focus_trim
            z["foc_t"] = z["foc_b"] + self.ct_foc
            z["foc_c"] = z["foc_t"] - Rf               # sphere center (upper cap)
            z["col_b"] = z["foc_t"] + self.gap_cf
            z["col_c"] = z["col_b"] + Rc               # sphere center (lower cap)
            z["col_t"] = z["col_b"] + self.ct_col
            bfd_c = self.f_col - self.ct_col / n       # from the flat (top) face to the fiber, in air
            z["ec_f"] = z["col_t"] + bfd_c + ucg_shift - self.ec_len / n
            z["fib"] = z["ec_f"] + self.ec_len
            self.Rf, self.Rc = Rf, Rc
        else:
            shift = self.win_t * (1.0 - 1.0 / n)
            z["foc"] = self.defocus + self.f_foc + shift + self.focus_trim
            z["foc_b"] = z["foc"] - 0.5 * self.ct_foc
            z["foc_t"] = z["foc"] + 0.5 * self.ct_foc
            z["col"] = z["foc_t"] + self.gap_cf + 0.5 * self.ct_col
            z["col_b"] = z["col"] - 0.5 * self.ct_col
            z["col_t"] = z["col"] + 0.5 * self.ct_col
            z["ec_f"] = z["col"] + self.f_col + ucg_shift - self.ec_len / n
            z["fib"] = z["ec_f"] + self.ec_len
        if self.ucg_t > 0:
            z["ucg_t"] = z["ec_f"] - self.ucg_gap
            z["ucg_b"] = z["ucg_t"] - self.ucg_t
            if z["ucg_b"] < z["col_t"] + 2.0:
                raise ValueError("upper cover glass runs into the collimator")
        if z["win_t"] > z["foc_b"] - 2.0:
            raise ValueError(f"window ({z['win_t']:.1f}) runs into the focus lens ({z['foc_b']:.1f})")
        self.z = z
        return self

    def copy(self, **kw):
        h = replace(self, **kw)
        return h.layout()


def _biconvex_R(f, t, n):
    """Radius of an equi-biconvex lens of focal length f and center thickness t (thick-lens formula)."""
    return (n - 1.0) * f * (1.0 + math.sqrt(1.0 - t / (n * f)))


def sourced(**kw):
    """The head with the values research found (sources/head-optics.md, 2026-12-17): biconvex D30 lenses (radii
    derived from f and the thickness: estimate), collimator 4.5 mm and focus lens 4.8 mm thick, an upper cover glass
    D30 x 1.5, a D38 x 2 lower window (clear aperture 34) in a 38 mm drawer (estimate), a 7.5 mm nozzle bore, 15 mm
    stand-off, a 50/360 um fiber, the QBH receiver's 22.5 mm output bore, and an end cap 7 mm across and 10 mm long
    (estimate). Everything else as Head()."""
    base = dict(lens="biconvex", ct_col=4.5, ct_foc=4.8, ucg_t=1.5, ucg_ca=27.0, ucg_gap=15.0, win_t=2.0,
                win_ca=34.0, drawer_d=38.0, tip_bore=7.5, standoff=15.0, clad_um=360.0, holder_d=22.5, ec_d=7.0,
                ec_len=10.0)
    base.update(kw)
    return Head(**base).layout()


def cl100(**kw):
    """The head the coaxial-head CAD child draws (PR 531, custom-ded/cad/coaxial_head.py on its branch, read
    2026-12-17): the Edinburgh (Nanjing) OE CL100 / FL200, a 2 inch head. From its drawing and listing: f 100 / 200,
    50.8 mm clear aperture, the collimator about 225 mm above the focus lens (scaled), a 7.5 mm bore, a 16 mm tip,
    powder focus 14 mm below the tip. Its nozzle as drawn: a cone from the D16 tip to D60 at 39.5 mm and a D80 flange
    up to 48.5 mm (here one outer cone, D16 to D80 over 48.5 mm), a light bore opening from 7.5 at the tip to 30 at
    the flange top (the CAD child's estimate), the holder's 34 mm bore above it, and the window block's lower face
    133.4 mm above the tip (so an 85 mm drawer). Estimates: lens clear aperture 46 (90 % of 50.8), center
    thickness 9.3 and 5.6 (2 mm edge plus the sags), the CAD child's D37 x 7 window, the sourced head's cover glass
    widened to 46."""
    base = dict(lens="biconvex", ca_col=46.0, ca_foc=46.0, ct_col=9.3, ct_foc=5.6, housing_d=52.0, gap_cf=225.0,
                ucg_t=1.5, ucg_ca=46.0, ucg_gap=15.0, win_t=7.0, win_ca=33.0, drawer_d=34.0, drawer_h=85.0,
                tip_bore=7.5, bore_top=30.0, noz_len=48.5, tip_od=16.0, top_od=80.0, standoff=14.0, clad_um=360.0,
                holder_d=22.5, ec_d=7.0, ec_len=10.0)
    base.update(kw)
    return Head(**base).layout()


def estimated(**kw):
    """The first pass's head (every value an estimate; plano-convex lenses), kept as a sensitivity case."""
    base = dict(lens="planoconvex")
    base.update(kw)
    return Head(**base).layout()


REAL_LENS = {"A": "planoconvex", "B": "biconvex", "C": "biconvex"}


def head_arg(argv=None):
    """The `--head` choice on a script's command line: B (the default; the sourced head) or A (the estimated one)."""
    import sys
    argv = sys.argv if argv is None else argv
    for i, a in enumerate(argv):
        if a == "--head" and i + 1 < len(argv):
            return argv[i + 1].upper()
        if a.startswith("--head="):
            return a.split("=", 1)[1].upper()
    return "B"


def make(which, **kw):
    """Head `which` ('A', 'B' or 'C'), laid out; `lens` may override its real lenses (e.g. lens='ideal')."""
    return {"A": estimated, "B": sourced, "C": cl100}[which](**kw)


def out_name(stem, which, quick=False, ext=".json"):
    """Output file name: Head B (the baseline) unsuffixed, Head A as `<stem>_headA`."""
    return stem + ("_quick" if quick else "") + ("" if which == "B" else "_head" + which) + ext


# ---------------------------------------------------------------------------- ray primitives
def norm(v):
    return v / np.linalg.norm(v, axis=1)[:, None]


def reflect(d, n):
    return d - 2.0 * np.sum(d * n, axis=1)[:, None] * n


def refract(d, n, n1, n2):
    """Vector Snell. n is any unit normal of the interface; returns (direction, total-internal-reflection mask)."""
    c = -np.sum(d * n, axis=1)
    n = np.where((c < 0)[:, None], -n, n)
    c = np.abs(c)
    eta = n1 / n2
    k = 1.0 - eta * eta * (1.0 - c * c)
    tir = k < 0
    t = eta * d + (eta * c - np.sqrt(np.maximum(k, 0.0)))[:, None] * n
    return norm(t), tir


def t_plane(p, d, z0):
    with np.errstate(divide="ignore", invalid="ignore"):
        t = (z0 - p[:, 2]) / d[:, 2]
    return np.where(np.isfinite(t), t, np.inf)


def t_sphere(p, d, cz, R, cap):
    """Ray to an on-axis sphere (center z cz, radius R); cap 'upper' keeps hits with z > cz, 'lower' z < cz."""
    oc = p.copy()
    oc[:, 2] -= cz
    b = np.sum(oc * d, axis=1)
    c = np.sum(oc * oc, axis=1) - R * R
    disc = b * b - c
    sq = np.sqrt(np.maximum(disc, 0.0))
    out = np.full(len(p), np.inf)
    for t in (-b - sq, -b + sq):
        zz = p[:, 2] + t * d[:, 2]
        ok = (disc >= 0) & (t > 1e-7) & ((zz > cz) if cap == "upper" else (zz < cz))
        out = np.where(ok & (t < out), t, out)
    return out


def t_cone(p, d, z0, r0, z1, r1, eps=1e-7):
    """Ray to a truncated cone (radius r0 at z0 to r1 at z1, z0 < z1); smallest t > eps inside [z0, z1]."""
    k = (r1 - r0) / (z1 - z0)
    a = r0 - k * z0
    rz = a + k * p[:, 2]
    A = d[:, 0] ** 2 + d[:, 1] ** 2 - k * k * d[:, 2] ** 2
    B = 2.0 * (p[:, 0] * d[:, 0] + p[:, 1] * d[:, 1] - k * d[:, 2] * rz)
    C = p[:, 0] ** 2 + p[:, 1] ** 2 - rz ** 2
    out = np.full(len(p), np.inf)
    with np.errstate(divide="ignore", invalid="ignore"):
        disc = B * B - 4 * A * C
        sq = np.sqrt(np.maximum(disc, 0.0))
        lin = np.abs(A) < 1e-12
        roots = [np.where(lin, -C / B, (-B - sq) / (2 * A)), np.where(lin, np.inf, (-B + sq) / (2 * A))]
    for t in roots:
        zz = p[:, 2] + t * d[:, 2]
        ok = np.isfinite(t) & (t > eps) & (zz >= z0 - 1e-9) & (zz <= z1 + 1e-9) & (a + k * zz >= 0) & ((disc >= 0) | lin)
        out = np.where(ok & (t < out), t, out)
    return out


def cone_normal(q, z0, r0, z1, r1):
    k = (r1 - r0) / (z1 - z0)
    a = r0 - k * z0
    n = np.stack([q[:, 0], q[:, 1], -k * (a + k * q[:, 2])], axis=1)
    return norm(n)


class Rays:
    """A bundle: positions, directions and weights (W)."""

    def __init__(self, p, d, w):
        self.p, self.d, self.w = p, d, w

    def take(self, m):
        return Rays(self.p[m], self.d[m], self.w[m])

    def __len__(self):
        return len(self.w)

    @staticmethod
    def cat(lst):
        lst = [r for r in lst if r is not None and len(r)]
        if not lst:
            return Rays(np.zeros((0, 3)), np.zeros((0, 3)), np.zeros(0))
        return Rays(np.concatenate([r.p for r in lst]), np.concatenate([r.d for r in lst]),
                    np.concatenate([r.w for r in lst]))


class Tally(dict):
    def add(self, key, w):
        self[key] = self.get(key, 0.0) + float(np.sum(w))


# ---------------------------------------------------------------------------- the sequential train above the window
def surfaces_top_down(h: Head):
    """Glass faces from the fiber down to the window, each with: kind, z or sphere, aperture radius, index above and
    below, the bin for a ray outside its aperture, and the radius and bin of the tube (or glass edge) ABOVE it
    (wall_r, wall_bin)."""
    z, n = h.z, M.N_FS
    S = [dict(name="ec_front", kind="plane", z=z["ec_f"], ap=h.ec_d / 2, n_up=n, n_dn=1.0,
              miss="qbh_face", miss_r2=h.holder_d / 2, miss2="collimator_housing", wall_r=h.ec_d / 2,
              wall_bin="ferrule")]
    if h.ucg_t > 0:
        S += [dict(name="ucg_top", kind="plane", z=z["ucg_t"], ap=h.ucg_ca / 2, n_up=1.0, n_dn=n,
                   miss="collimator_housing", wall_r=h.holder_d / 2, wall_bin="collimator_housing"),
              dict(name="ucg_bot", kind="plane", z=z["ucg_b"], ap=h.ucg_ca / 2, n_up=n, n_dn=1.0,
                   miss="collimator_housing", wall_r=h.ucg_ca / 2, wall_bin="collimator_housing")]
    if h.lens == "biconvex":
        S += [dict(name="col_top", kind="sphere", z=z["col_t"], c=z["col_c2"], R=h.Rc, cap="upper", ap=h.ca_col / 2,
                   n_up=1.0, n_dn=n, miss="collimator_mount", wall_r=h.housing_d / 2, wall_bin="collimator_housing"),
              dict(name="col_bot", kind="sphere", z=z["col_b"], c=z["col_c"], R=h.Rc, cap="lower", ap=h.ca_col / 2,
                   n_up=n, n_dn=1.0, miss="collimator_mount", wall_r=h.ca_col / 2, wall_bin="collimator_mount"),
              dict(name="foc_top", kind="sphere", z=z["foc_t"], c=z["foc_c"], R=h.Rf, cap="upper", ap=h.ca_foc / 2,
                   n_up=1.0, n_dn=n, miss="focus_mount", wall_r=h.housing_d / 2, wall_bin="upper_tube"),
              dict(name="foc_bot", kind="sphere", z=z["foc_b"], c=z["foc_c2"], R=h.Rf, cap="lower", ap=h.ca_foc / 2,
                   n_up=n, n_dn=1.0, miss="focus_mount", wall_r=h.ca_foc / 2, wall_bin="focus_mount")]
    elif h.lens == "planoconvex":
        S += [dict(name="col_top", kind="plane", z=z["col_t"], ap=h.ca_col / 2, n_up=1.0, n_dn=n,
                   miss="collimator_mount", wall_r=h.housing_d / 2, wall_bin="collimator_housing"),
              dict(name="col_bot", kind="sphere", z=z["col_b"], c=z["col_c"], R=h.Rc, cap="lower", ap=h.ca_col / 2,
                   n_up=n, n_dn=1.0, miss="collimator_mount", wall_r=h.ca_col / 2, wall_bin="collimator_mount"),
              dict(name="foc_top", kind="sphere", z=z["foc_t"], c=z["foc_c"], R=h.Rf, cap="upper", ap=h.ca_foc / 2,
                   n_up=1.0, n_dn=n, miss="focus_mount", wall_r=h.housing_d / 2, wall_bin="upper_tube"),
              dict(name="foc_bot", kind="plane", z=z["foc_b"], ap=h.ca_foc / 2, n_up=n, n_dn=1.0,
                   miss="focus_mount", wall_r=h.ca_foc / 2, wall_bin="focus_mount")]
    else:
        S += [dict(name="col", kind="ideal", z=z["col"], f=h.f_col, ap=h.ca_col / 2, n_up=1.0, n_dn=1.0,
                   miss="collimator_mount", wall_r=h.housing_d / 2, wall_bin="collimator_housing"),
              dict(name="foc", kind="ideal", z=z["foc"], f=h.f_foc, ap=h.ca_foc / 2, n_up=1.0, n_dn=1.0,
                   miss="focus_mount", wall_r=h.housing_d / 2, wall_bin="upper_tube")]
    S += [dict(name="win_top", kind="plane", z=z["win_t"], ap=h.win_ca / 2, n_up=1.0, n_dn=n,
               miss="window_mount", wall_r=h.housing_d / 2, wall_bin="lower_tube"),
          dict(name="win_bot", kind="plane", z=z["win_b"], ap=h.win_ca / 2, n_up=n, n_dn=1.0,
               miss="window_mount", wall_r=h.win_ca / 2, wall_bin="window_mount")]
    return S


def trim_focus(h: Head, n=40_000, seed=7):
    """Shift the lens stack so the forward beam's rms-minimum waist sits at z = defocus (with real lenses the best
    focus is above the paraxial one). Returns the head, re-laid out."""
    h.focus_trim = 0.0
    h.layout()
    for _ in range(3):
        rng = np.random.default_rng(seed)
        down, _ = forward(h, n, rng, Tally())
        zs = np.linspace(h.defocus - 8, h.defocus + 8, 321)
        rms = []
        for zz in zs:
            t = (zz - down.p[:, 2]) / down.d[:, 2]
            q = down.p + t[:, None] * down.d
            rms.append(np.average(q[:, 0] ** 2 + q[:, 1] ** 2, weights=down.w))
        zbest = zs[int(np.argmin(rms))]
        h.focus_trim += h.defocus - zbest
        h.layout()
        if abs(h.defocus - zbest) < 0.06:
            break
    return h


def _t_surface(s, p, d):
    if s["kind"] == "sphere":
        return t_sphere(p, d, s["c"], s["R"], s["cap"])
    return t_plane(p, d, s["z"])


def _normal(s, q):
    if s["kind"] == "sphere":
        n = q.copy()
        n[:, 2] -= s["c"]
        return norm(n)
    return np.tile([0.0, 0.0, 1.0], (len(q), 1))


def _ideal_lens(d, q, f):
    """Ideal thin lens: slopes along the travel direction change by -r/f."""
    sgn = np.sign(d[:, 2])
    s = d[:, :2] / np.abs(d[:, 2])[:, None]
    s2 = s - q[:, :2] / f
    out = np.concatenate([s2, sgn[:, None]], axis=1)
    return norm(out)


def _wall_hit(p_from, q_to, r):
    """Did the straight segment leave a coaxial cylinder of radius r? (r^2 along a line is convex, so the ends
    decide: a segment starting outside the tube, where the face below is wider than the tube above it, hits too.)"""
    return (np.hypot(q_to[:, 0], q_to[:, 1]) > r) | (np.hypot(p_from[:, 0], p_from[:, 1]) > r + 1e-9)


def cross(rays: Rays, s, going_down: bool, tally: Tally, ghosts: list | None, h: Head, prev_wall_r: float,
          prev_wall_bin: str):
    """Carry a bundle across one glass face. The segment before it runs inside a tube of radius prev_wall_r."""
    if len(rays) == 0:
        return rays
    t = _t_surface(s, rays.p, rays.d)
    bad = ~np.isfinite(t)
    tally.add("unresolved", rays.w[bad])
    rays = rays.take(~bad)
    t = t[~bad]
    q = rays.p + t[:, None] * rays.d
    wall = _wall_hit(rays.p, q, prev_wall_r)
    tally.add(prev_wall_bin, rays.w[wall])
    keep = ~wall
    rays, q = rays.take(keep), q[keep]
    rq = np.hypot(q[:, 0], q[:, 1])
    out = rq > s["ap"]
    if "miss2" in s:
        far = out & (rq > s["miss_r2"])
        tally.add(s["miss2"], rays.w[far])
        tally.add(s["miss"], rays.w[out & ~far])
    else:
        tally.add(s["miss"], rays.w[out])
    rays, q = rays.take(~out), q[~out]
    if len(rays) == 0:
        return rays
    if s["kind"] == "ideal":
        d2 = _ideal_lens(rays.d, q, s["f"])
        w2 = rays.w * (1.0 - h.ar_R) ** 2
        tally.add("fwd_ar" if going_down else "ar_return", rays.w - w2)
        return Rays(q, d2, w2)
    n_from, n_to = (s["n_up"], s["n_dn"]) if going_down else (s["n_dn"], s["n_up"])
    nrm = _normal(s, q)
    if ghosts is not None:
        ghosts.append((s["name"], Rays(q.copy(), reflect(rays.d, nrm), rays.w * h.ar_R)))
    d2, tir = refract(rays.d, nrm, n_from, n_to)
    w2 = rays.w * (1.0 - h.ar_R)
    tally.add("fwd_ar" if going_down else "ar_return", rays.w * h.ar_R)
    tally.add("unresolved", w2[tir])
    return Rays(q[~tir], d2[~tir], w2[~tir])


def fiber_rays(h: Head, n: int, rng) -> Rays:
    """Forward rays at the fiber face, inside the end cap: top-hat over the core, Gaussian in angle (1/e2 half-angle
    theta_fiber in air), cut at the core NA."""
    r = (h.core_um * 1e-3 / 2) * np.sqrt(rng.random(n))
    ph = rng.random(n) * 2 * np.pi
    p = np.stack([r * np.cos(ph), r * np.sin(ph), np.full(n, h.z["fib"])], axis=1)
    th = h.theta_fiber
    ax, ay = rng.normal(0, th / 2, n), rng.normal(0, th / 2, n)
    d_air = norm(np.stack([np.tan(ax), np.tan(ay), -np.ones(n)], axis=1))
    sin_air = np.hypot(d_air[:, 0], d_air[:, 1])
    ok = sin_air < h.na_core
    while not ok.all():                       # resample the few beyond the fiber NA
        m = ~ok
        k = int(m.sum())
        ax, ay = rng.normal(0, th / 2, k), rng.normal(0, th / 2, k)
        d_air[m] = norm(np.stack([np.tan(ax), np.tan(ay), -np.ones(k)], axis=1))
        sin_air = np.hypot(d_air[:, 0], d_air[:, 1])
        ok = sin_air < h.na_core
    d_glass, _ = refract(d_air, np.tile([0, 0, 1.0], (n, 1)), 1.0, M.N_FS)
    return Rays(p, d_glass, np.full(n, h.P / n))


def forward(h: Head, n: int, rng, tally: Tally, want_ghosts=False):
    """Fiber -> window bottom -> through the nozzle bore to the tip plane. Returns the rays leaving the tip, and the
    ghost bundles (the forward beam reflected by each glass face) if asked."""
    rays = fiber_rays(h, n, rng)
    ghosts = [] if want_ghosts else None
    S = surfaces_top_down(h)
    for s in S:
        # going down, the segment before face s is the tube above it: s["wall_r"], s["wall_bin"]
        rays = cross(rays, s, True, tally, ghosts, h, s["wall_r"], s["wall_bin"])
        if s["name"] == "win_top":
            tally.add("window_abs_fwd", rays.w * h.win_abs)
            rays.w = rays.w * (1.0 - h.win_abs)
    # drawer cavity to the nozzle top, then the bore cone to the tip
    z = h.z
    t = t_plane(rays.p, rays.d, z["ntop"])
    q = rays.p + t[:, None] * rays.d
    wall = np.hypot(q[:, 0], q[:, 1]) > h.drawer_d / 2
    tally.add("fwd_drawer", rays.w[wall])
    rays, q = rays.take(~wall), q[~wall]
    top = np.hypot(q[:, 0], q[:, 1]) > h.bore_top / 2
    tally.add("fwd_drawer", rays.w[top])
    rays, q = rays.take(~top), q[~top]
    rays = Rays(q, rays.d, rays.w)
    tc = t_cone(rays.p, rays.d, z["tip"], h.tip_bore / 2, z["ntop"], h.bore_top / 2)
    tt = t_plane(rays.p, rays.d, z["tip"])
    clip = tc < tt
    tally.add("fwd_bore", rays.w[clip])
    rays = rays.take(~clip)
    tt = tt[~clip]
    rays = Rays(rays.p + tt[:, None] * rays.d, rays.d, rays.w)
    return rays, ghosts


def up_train(rays: Rays, h: Head, tally: Tally, start_after: str | None = None, record=None):
    """Carry upward rays from below the window bottom (or from just above the face named start_after) to the fiber
    face, and bin them there."""
    S = surfaces_top_down(h)[::-1]
    if start_after is not None:
        names = [s["name"] for s in S]
        S = S[names.index(start_after) + 1:]
    for s in S:
        # the tube below a face (going up) is the wall of the next face down: use that face's wall_r
        rays = cross(rays, s, False, tally, None, h, _wall_below(h, s), _wall_bin_below(h, s))
        if s["name"] == "win_bot":
            tally.add("window_abs", rays.w * h.win_abs)
            rays.w = rays.w * (1.0 - h.win_abs)
        if s["name"] in ("foc_top", "foc"):
            # monitor, not a bin: the return leaving the focus lens upward, which a tap in the collimated space sees
            tally.add("mon_tap", rays.w)
            if record is not None and len(rays):
                record.append(("tap", Rays(rays.p.copy(), rays.d.copy(), rays.w.copy())))
    # end cap front face to the fiber face, inside the glass
    if len(rays) == 0:
        return
    t = t_plane(rays.p, rays.d, h.z["fib"])
    q = rays.p + t[:, None] * rays.d
    r = np.hypot(q[:, 0], q[:, 1])
    side = r > h.ec_d / 2
    tally.add("ferrule", rays.w[side])
    q, d, w, r = q[~side], rays.d[~side], rays.w[~side], r[~side]
    na = M.N_FS * np.hypot(d[:, 0], d[:, 1])           # sin(theta) in air units
    rc, rcl = h.core_um * 1e-3 / 2, h.clad_um * 1e-3 / 2
    core = (r < rc) & (na < h.na_core)
    clad = (~core) & (r < rcl) & (na < h.na_clad)
    ung = (r < rcl) & ~core & ~clad
    hold = r >= rcl
    tally.add("core", w[core])
    tally.add("cladding", w[clad])
    tally.add("fiber_unguided", w[ung])
    tally.add("ferrule", w[hold])
    if record is not None:
        record.append(("fiber", Rays(q, d, w)))


def _wall_below(h: Head, s):
    """Radius of the tube just below face s (the segment a ray crosses going up into s)."""
    order = [x["name"] for x in surfaces_top_down(h)]
    S = surfaces_top_down(h)
    i = order.index(s["name"])
    if i + 1 < len(S):
        return S[i + 1]["wall_r"]
    return h.drawer_d / 2


def _wall_bin_below(h: Head, s):
    order = [x["name"] for x in surfaces_top_down(h)]
    S = surfaces_top_down(h)
    i = order.index(s["name"])
    if i + 1 < len(S):
        return S[i + 1]["wall_bin"]
    return "drawer"


# ---------------------------------------------------------------------------- below the window: nozzle and work
def lower_return(rays: Rays, h: Head, work, tally: Tally, max_events=60, wmin=1e-7, start_on_work=True, esc_rec=None):
    """Non-sequential trace below the window. `rays` leave the work surface (already reflected) or, with
    start_on_work=False, arrive from the tip plane going down. Returns the rays leaving up through the window's
    clear aperture (at the window bottom face)."""
    z = h.z
    r_tip, r_bt, r_face, r_top = h.tip_bore / 2, h.bore_top / 2, h.tip_od / 2, h.top_od / 2
    out = []
    cur = rays
    first = True
    for ev in range(max_events):
        if len(cur) == 0:
            break
        p, d, w = cur.p, cur.d, cur.w
        n = len(w)
        T = np.full((n, 8), np.inf)
        # 0 work surface (skip the surface a ray has just left on the first step)
        if not (first and start_on_work):
            T[:, 0] = work.intersect(p, d)
        else:
            T[:, 0] = work.intersect(p, d, skip_self=True)
        # 1 tip face (annulus at z_tip, facing down): rays from below going up
        t = t_plane(p, d, z["tip"])
        q = p + t[:, None] * d
        rq = np.hypot(q[:, 0], q[:, 1])
        ok = (t > 1e-7) & (d[:, 2] > 0) & (p[:, 2] < z["tip"] + 1e-9) & (rq >= r_tip) & (rq <= r_face)
        T[:, 1] = np.where(ok, t, np.inf)
        # 2 bore cone (inner)
        T[:, 2] = t_cone(p, d, z["tip"], r_tip, z["ntop"], r_bt)
        # 3 outer cone
        T[:, 3] = t_cone(p, d, z["tip"], r_face, z["ntop"], r_top)
        # 4 nozzle top face inside the drawer (annulus at z_ntop, r_bt..drawer), seen from above
        t = t_plane(p, d, z["ntop"])
        q = p + t[:, None] * d
        rq = np.hypot(q[:, 0], q[:, 1])
        ok = (t > 1e-7) & (d[:, 2] < 0) & (p[:, 2] > z["ntop"] - 1e-9) & (rq >= r_bt) & (rq <= h.drawer_d / 2)
        T[:, 4] = np.where(ok, t, np.inf)
        # 5 drawer wall (cylinder from ntop to win_b)
        T[:, 5] = t_cone(p, d, z["ntop"], h.drawer_d / 2, z["win_b"], h.drawer_d / 2)
        # 6 window bottom plane, inside the drawer
        t = t_plane(p, d, z["win_b"])
        q = p + t[:, None] * d
        rq = np.hypot(q[:, 0], q[:, 1])
        ok = (t > 1e-7) & (d[:, 2] > 0) & (p[:, 2] < z["win_b"] + 1e-9) & (rq <= h.drawer_d / 2)
        T[:, 6] = np.where(ok, t, np.inf)
        # 7 the tip plane seen from above, outside the bore? (only the bore opening; nothing to hit)
        first = False
        k = np.argmin(T, axis=1)
        tmin = T[np.arange(n), k]
        esc = ~np.isfinite(tmin)
        tally.add("chamber", w[esc])
        if esc_rec is not None and esc.any():
            esc_rec.append(Rays(p[esc].copy(), d[esc].copy(), w[esc].copy()))
        nxt = []
        q = p + np.where(np.isfinite(tmin), tmin, 0.0)[:, None] * d
        # work surface
        m = (k == 0) & ~esc
        if m.any():
            r2 = work.reflect(q[m], d[m], w[m], tally)
            nxt.append(r2)
        # tip face: copper, normal -z
        for idx, binname, nfun in ((1, "tip_face", None), (2, "bore", "bore"), (3, "outer_cone", "outer")):
            m = (k == idx) & ~esc
            if not m.any():
                continue
            qm, dm, wm = q[m], d[m], w[m]
            if nfun is None:
                nrm = np.tile([0.0, 0.0, -1.0], (len(wm), 1))
            elif nfun == "bore":
                nrm = cone_normal(qm, z["tip"], r_tip, z["ntop"], r_bt)
            else:
                nrm = cone_normal(qm, z["tip"], r_face, z["ntop"], r_top)
            tally.add(binname, wm * (1 - h.R_noz))
            nxt.append(Rays(qm, reflect(dm, nrm), wm * h.R_noz))
        m = ((k == 4) | (k == 5)) & ~esc
        tally.add("drawer", w[m])
        m = (k == 6) & ~esc
        if m.any():
            rq = np.hypot(q[m, 0], q[m, 1])
            inside = rq <= h.win_ca / 2
            tally.add("window_mount", w[m][~inside])
            out.append(Rays(q[m][inside], d[m][inside], w[m][inside]))
        cur = Rays.cat(nxt)
        small = cur.w < wmin * h.P / 1e5
        if small.any():
            tally.add("unresolved", cur.w[small])
            cur = cur.take(~small)
    if len(cur):
        tally.add("unresolved", cur.w)
    return Rays.cat(out)


def run(h: Head, work, n=400_000, seed=1, ghosts=False, record=False):
    """Full trace: forward to the work, reflect, return. Returns the tally (W per bin) and extras."""
    rng = np.random.default_rng(seed)
    tally = Tally()
    work.rng = rng
    down, gh = forward(h, n, rng, tally, want_ghosts=ghosts)
    tally.add("at_tip", down.w)
    # free flight to the work and the first reflection
    t = work.intersect(down.p, down.d)
    miss = ~np.isfinite(t)
    tally.add("chamber", down.w[miss])
    esc_fwd = down.take(miss) if record else None
    down = down.take(~miss)
    q = down.p + t[~miss][:, None] * down.d
    tally.add("on_work", down.w)
    up = work.reflect(q, down.d, down.w, tally)
    tally.add("reflected", up.w)
    esc = [] if record else None
    leaving = lower_return(up, h, work, tally, esc_rec=esc)
    tally.add("through_window", leaving.w)
    rec = [] if record else None
    up_train(leaving, h, tally, record=rec)
    extra = {"ghosts": gh, "record": rec, "leaving": leaving if record else None,
             "escape": Rays.cat(esc + [esc_fwd]) if record else None}
    return tally, extra
