"""The fast-track beam path as a 3D ray tracer (issue 451, second pass): fiber end, collimator, 45 deg input mirror,
turret, head entrance, galvo 1 (X) and galvo 2 (Y) mirrors, the LINOS f-theta lens, the T3 window stack, the plate,
and back.

Frame: the machine frame of fast-track/cad/ft_model.py (mm): x, y on the bed, z up, the powder plane (the plate's top)
at z = 0. The lens axis sits at AXIS = (0, -30) (P['axis_off']), the T3 plate (112 x 51) at (0, 8.5).

What is real and what is modeled:
  - Positions and sizes come from the CAD and the makers' drawings (sources in SRC). The ones nobody publishes are
    labeled "estimate": the mirrors' outlines, the lens's entrance aperture, the collimator's focal length and aperture.
  - The LINOS F-Theta-Ronar's prescription is not published, so the lens is an ideal f-theta lens: a black box between
    its front (H) and rear (H') principal planes that sends a collimated ray of direction theta (angle from the axis,
    as a 2-vector) through the image point F * theta, and keeps the ray's height between H and H'. Where H sits sets the
    telecentricity: a chief ray that crosses the axis d before H leaves at u = k * theta with k = 1 - d / F. With the
    two galvos 29.88 mm apart along the beam, galvo 2 (Y, nearer the lens) has k2 and galvo 1 (X) k1 = k2 - 29.88 / F,
    as pareto/process/out/telecentricity.md finds (k 0.58-0.81 along galvo 2, 0.48-0.70 along galvo 1). k2 is the
    unknown that S2 measures; this model brackets it with 0.58-0.86 (optics_t3.py R3.1).
  - Glass plates (window, cover slide) refract with Snell's law at their real heights, so the focus shift (1.86 mm) and
    the lateral shift come out of the trace. Their faces' reflectances are the coatings' (section A).
  - The galvo mirrors are planes at the drawn positions (SCANLAB's hurrySCAN 25 drawings via lo_parts.py HS25: both at
    the input axis's height, 34.6 mm above the lens's flange A, 29.88 mm apart), turned about their real axes.

Every number has a source or the label "estimate" in SRC.
"""
from __future__ import annotations

import dataclasses
import math
from dataclasses import dataclass, field

import numpy as np

# ---------------------------------------------------------------------------------------------------------------
# A. Inputs (machine frame, mm; T3 box state, FT-1)
# ---------------------------------------------------------------------------------------------------------------
LAM = 1.070e-3                 # mm, IPG YLR (SPI/TRUMPF/PRC units: 1,080 nm)
M2 = 1.1                       # IPG YLR-SM M2 max (fast-track/process/optics.py)
F = 254.4                      # LINOS 4401-288-000-20 EFL (datasheet 2021.12-V4)
D_BEAM = 5.0                   # 1/e2 collimated beam (IPG affixed collimator)
WC = D_BEAM / 2
W0 = 4 * M2 * LAM * F / (math.pi * D_BEAM) / 2       # 38.1 um focus radius
ZR = math.pi * W0 ** 2 / (M2 * LAM)                  # 3.88 mm
TH0 = WC / F                                          # 9.83 mrad: the beam's far-field half-angle (M2 1.1)
N_FS = 1.4496                  # Corning 7980 at 1,070 nm (Malitson)
AXIS = (0.0, -30.0)            # ft_model P['axis_off']
# window stack of the box (optics_t3.stack_t3(), out/ft1t3-optics.json "stack"); centers from P['win_t3']
SLIDE_Z = (130.0, 131.0)       # Ø101.6 x 1.0 cover slide, its holder bore Ø92 about (0, -3)
WIN_Z = (152.025, 157.025)     # Edmund #29-606 Ø100 x 5, NIR II, 90 mm clear, about (0, -6.5)
SLIDE_C, WIN_C, TUBE_C = (0.0, -3.0), (0.0, -6.5), (0.0, -10.0)
SHIFT = (SLIDE_Z[1] - SLIDE_Z[0] + WIN_Z[1] - WIN_Z[0]) * (1 - 1 / N_FS)   # 1.861 mm focus shift
LENS_BOT = 296.2 + SHIFT       # 298.06: LINOS WD + the glass's shift (ft1t3-optics.json lens_wd_box)
FLANGE_A = 344.8 + SHIFT       # 346.66: LINOS flange focal length + shift
Z_FIRST = FLANGE_A + 16.0      # 362.66: first surface (optics.py: 360.8 in air)
Z_MIR = FLANGE_A + 34.6        # 381.26: both mirrors' height (ft_model 'pivot' note: Y mirror 34.6 above flange A)
MIR_SEP = 29.88                # mm between the mirrors along the beam (HS25 'disp')
ENTR_X = 57.15                 # entrance face to the objective axis (HS25 drawing)
# the input stack (lo_parts.py STACK, fitted to photos): turret bore, lens cell, fold mirror at a = 110.4 from the
# entrance face, the port 49.8 above the input axis, the collimator above the port
FOLD_A = 110.4
PORT_B = 49.8
COLL_ABOVE_PORT = 20.0         # the collimator lens's distance above the port face (estimate)
FC = D_BEAM / 0.140            # 35.7 mm collimator focal length, from IPG's 130-150 mrad fiber divergence (estimate)
W_FIB = M2 * LAM * FC / (math.pi * WC) / M2          # fundamental-mode radius at the fiber end (M2 = 1): 4.9 um
TH_FIB = WC / FC               # 0.070 rad

SRC = {
    "lens": "LINOS F-Theta-Ronar 4401-288-000-20 datasheet 2021.12-V4: EFL 254.4, WD 296.2, FFL (flange) 344.8; "
            "prescription not published: ideal f-theta lens with telecentricity k (estimate, 0.58-0.86)",
    "mirrors": "SCANLAB hurrySCAN 25 drawings (lo_parts.py HS25): input axis 30 mm above the housing bottom, 29.88 mm "
               "from the objective axis, entrance face 57.15 mm from it; mirror outlines are estimates (25 mm aperture)",
    "stack": "cad/ft_model.py P['win_t3'] and optics_t3.stack_t3(): slide 130.0-131.0 (holder Ø92 at (0,-3)), window "
             "152.0-157.0 (Ø100, 90 clear, at (0,-6.5)), flange and tube Ø88 at (0,-10), lens exit Ø70 at 298.06",
    "input": "lo_parts.py STACK: turret bore Ø33, fold mirror Ø38 at 110.4 mm from the entrance face, port 49.8 above the "
             "input axis (fitted to the seller's photos)",
    "collimator": "f_c 35.7 mm from IPG's 130-150 mrad divergence; clear aperture Ø10 (estimate, as the first study)",
    "coatings": "window NIR II <= 1.0 % a face (Edmund); slide uncoated as bought (Esco P140040, 3.37 % a face) or "
                "V-coated 0.25 % a face (ft1t3-optics.md §4.4)",
}


@dataclass
class Config:
    """One machine configuration. Defaults: FT-1, T3 plate, as drawn."""
    k2: float = 0.72                       # telecentricity along galvo 2 (Y), the unknown (0.58-0.86)
    axis: tuple = AXIS                     # lens axis on the bed
    offset_galvo: str = "y"                # "y": the offset lies along galvo 2 (as drawn); "x": the head turned 90 deg
    plate_tilt: tuple = (0.0, 0.0)         # plate normal's lean (rad, as a 2-vector: tx, ty), the way the normal leans
    plate_z: float = 0.0                   # plate top above the focus plane (mm)
    head_tilt: tuple = (0.0, 0.0)          # head tilt (rad): applied as the plate's tilt relative to the optics, sign
                                           # such that +ty pushes the chief ray outward (+y) for points at +y
    slide_R: float = ((N_FS - 1) / (N_FS + 1)) ** 2      # uncoated, as bought: 3.37 % a face
    win_R: float = 0.010                   # NIR II
    slide_tilt: float = 0.0                # rad, about x
    win_tilt: float = 0.0                  # rad, about x
    win_wedge: float = 0.0                 # rad, upper face turned about x by this
    slide_wedge: float = 0.0               # rad, the slide's upper face turned about x by this
    r_mirror_x: float = 13.0               # X mirror: half-size across the beam (estimate; 25 mm aperture + margin)
    r_mirror_y: tuple = (13.0, 21.0)       # Y mirror: half-size across its axis, along its axis (estimate)
    r_lens_in: float = 25.0                # LINOS entrance clear radius (estimate)
    r_lens_exit: float = 35.0              # LINOS exit Ø70 (CAD estimate, optics_t3)
    r_entrance: float = 17.5               # head entrance Ø35 H7 (drawing); 9.0 for the Ø18 CAD estimate
    r_turret: float = 16.5                 # turret bore Ø33 (lo_parts); 8.0 for the old Ø16 estimate
    r_fold: float = 19.0                   # fold mirror Ø38
    r_port: float = 20.0                   # port bore Ø40
    r_coll: float = 5.0                    # collimator clear radius (estimate)
    fc: float = FC

    @property
    def k1(self):
        return self.k2 - MIR_SEP / F

    @property
    def d2(self):                          # Y mirror to the front principal plane H
        return F * (1 - self.k2)

    @property
    def z_H(self):                         # height of H in collimated space (unfolded below the Y mirror)
        return Z_MIR - self.d2

    @property
    def z_Hp(self):                        # rear principal plane: F above the ideal lens's air focus
        return SHIFT + F

    def with_(self, **kw):
        return dataclasses.replace(self, **kw)


# ---------------------------------------------------------------------------------------------------------------
# B. Vector helpers
# ---------------------------------------------------------------------------------------------------------------
def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def rot(axis, ang):
    """Rotation matrix about a unit axis (Rodrigues)."""
    a = unit(axis)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + math.sin(ang) * K + (1 - math.cos(ang)) * K @ K


def reflect(d, n):
    return d - 2 * np.sum(d * n, axis=-1, keepdims=True) * n


def refract(d, n, n1, n2):
    """Snell refraction of unit directions d at a surface of unit normal n (any orientation); returns (d', ok)."""
    cos_i = -np.sum(d * n, axis=-1, keepdims=True)
    n = np.where(cos_i < 0, -n, n)
    cos_i = np.abs(cos_i)
    eta = n1 / n2
    k = 1 - eta ** 2 * (1 - cos_i ** 2)
    ok = (k >= 0)[..., 0]
    t = eta * d + (eta * cos_i - np.sqrt(np.clip(k, 0, None))) * n
    return unit(t), ok


def hit_plane(p, d, p0, n):
    """Distance along d from p to the plane through p0 with normal n (inf if parallel or behind)."""
    den = np.sum(d * n, axis=-1)
    with np.errstate(divide="ignore", invalid="ignore"):
        t = np.sum((p0 - p) * n, axis=-1) / den
    return np.where((np.abs(den) > 1e-12) & (t > 1e-9), t, np.inf)


def fresnel_unpol(cos_i, n1, n2):
    """Unpolarized Fresnel reflectance of a dielectric interface (for the uncoated slide against angle)."""
    cos_i = np.clip(np.abs(cos_i), 0, 1)
    sin_t = n1 / n2 * np.sqrt(1 - cos_i ** 2)
    cos_t = np.sqrt(np.clip(1 - sin_t ** 2, 0, 1))
    rs = (n1 * cos_i - n2 * cos_t) / (n1 * cos_i + n2 * cos_t)
    rp = (n1 * cos_t - n2 * cos_i) / (n1 * cos_t + n2 * cos_i)
    return 0.5 * (rs ** 2 + rp ** 2)


# ---------------------------------------------------------------------------------------------------------------
# C. The scanner and the ideal lens
# ---------------------------------------------------------------------------------------------------------------
# Galvo 2 (Y mirror) over the lens axis: the beam arrives along +y from galvo 1 and leaves down (-z); it turns about x.
# Galvo 1 (X mirror) 29.88 mm along -y: the beam arrives along +x from the entrance and leaves along +y; it turns about z.
NY0, AY_ROT = unit([0.0, -1.0, -1.0]), np.array([1.0, 0.0, 0.0])
NX0, AX_ROT = unit([-1.0, 1.0, 0.0]), np.array([0.0, 0.0, 1.0])


def mirror_centres(cfg: Config):
    ax, ay = cfg.axis
    return np.array([ax, ay, Z_MIR]), np.array([ax, ay - MIR_SEP, Z_MIR])     # Y (galvo 2), X (galvo 1)


def mirror_normals(phi1, phi2):
    """Mirror normals for mechanical angles phi1 (galvo 1, X) and phi2 (galvo 2, Y), arrays of the same shape."""
    phi1, phi2 = np.broadcast_arrays(np.asarray(phi1, float), np.asarray(phi2, float))
    # rotate NY0 about x by phi2 and NX0 about z by phi1 (Rodrigues for axis-aligned rotations)
    c2, s2 = np.cos(phi2), np.sin(phi2)
    nY = np.stack([np.full_like(phi2, NY0[0]), c2 * NY0[1] - s2 * NY0[2], s2 * NY0[1] + c2 * NY0[2]], -1)
    c1, s1 = np.cos(phi1), np.sin(phi1)
    nX = np.stack([c1 * NX0[0] - s1 * NX0[1], s1 * NX0[0] + c1 * NX0[1], np.full_like(phi1, NX0[2])], -1)
    return nX, nY


def lens_in(cfg: Config, p, d):
    """Collimated-space ray (point p, direction d going down toward the lens) -> image-space ray (point on H', direction).

    theta (2-vector) = the ray's angle from the lens axis: |theta| = arccos(-d_z), along (d_x, d_y). The ray's height at
    H is kept at H'; the exit ray heads for the image point F * theta (f-theta), on the ideal lens's air focal plane
    (z = SHIFT, above the bed by the glass's focus shift)."""
    ax = np.array([cfg.axis[0], cfg.axis[1]])
    t = (cfg.z_H - p[..., 2]) / d[..., 2]
    yH = p[..., :2] + t[..., None] * d[..., :2] - ax
    sin_t = np.hypot(d[..., 0], d[..., 1])
    th = np.arcsin(np.clip(sin_t, 0, 1))
    with np.errstate(invalid="ignore", divide="ignore"):
        dirxy = np.where(sin_t[..., None] > 1e-15, d[..., :2] / sin_t[..., None], 0.0)
    img = F * th[..., None] * dirxy                    # image point, relative to the axis
    q = np.concatenate([yH + ax, np.full(yH.shape[:-1] + (1,), cfg.z_Hp)], -1)
    tgt = np.concatenate([img + ax, np.full(img.shape[:-1] + (1,), SHIFT)], -1)
    return q, unit(tgt - q)


def lens_out(cfg: Config, p, d):
    """Inverse of lens_in for a ray going up in image space (point p, direction d, d_z > 0): returns the collimated-space
    ray at H, going up (point, direction). The image point is where the ray's line crosses the air focal plane z = SHIFT;
    its height at H' is kept at H."""
    ax = np.array([cfg.axis[0], cfg.axis[1]])
    t_img = (SHIFT - p[..., 2]) / d[..., 2]
    img = p[..., :2] + t_img[..., None] * d[..., :2] - ax
    t_h = (cfg.z_Hp - p[..., 2]) / d[..., 2]
    yH = p[..., :2] + t_h[..., None] * d[..., :2] - ax
    r = np.hypot(img[..., 0], img[..., 1])
    th = r / F
    with np.errstate(invalid="ignore", divide="ignore"):
        dirxy = np.where(r[..., None] > 1e-15, img / r[..., None], 0.0)
    # the collimated ray going down had direction (sin th * dir, -cos th); going up it is reversed
    dd = np.concatenate([-np.sin(th)[..., None] * dirxy, np.cos(th)[..., None]], -1)
    q = np.concatenate([yH + ax, np.full(yH.shape[:-1] + (1,), cfg.z_H)], -1)
    return q, dd


# ---------------------------------------------------------------------------------------------------------------
# D. Forward: collimated input -> galvos -> lens -> window stack -> plate
# ---------------------------------------------------------------------------------------------------------------
def input_ray(cfg: Config, n=None, offs=None):
    """The input beam on the input axis just inside the entrance face, going +x. offs: (n, 2) offsets (y, z) in mm."""
    cY, cX = mirror_centres(cfg)
    p0 = np.array([cX[0] - ENTR_X, cX[1], cX[2]])
    if offs is None:
        return p0[None, :], np.array([[1.0, 0.0, 0.0]])
    p = np.repeat(p0[None, :], len(offs), 0)
    p[:, 1] += offs[:, 0]
    p[:, 2] += offs[:, 1]
    return p, np.repeat(np.array([[1.0, 0.0, 0.0]]), len(offs), 0)


def to_lens(cfg: Config, p, d, phi1, phi2):
    """Input rays -> X mirror -> Y mirror -> down to the H plane. Returns (p, d, ok) in collimated space below Y."""
    cY, cX = mirror_centres(cfg)
    nX, nY = mirror_normals(phi1, phi2)
    t = hit_plane(p, d, cX, nX)
    p = p + t[..., None] * d
    d = reflect(d, nX)
    t = hit_plane(p, d, cY, nY)
    p = p + t[..., None] * d
    d = reflect(d, nY)
    return p, d


def plates(cfg: Config):
    """The four glass faces from the bottom up: (name, z, center, normal, n_below, n_above, R)."""
    def nrm(tilt):
        return unit([0.0, -math.sin(tilt), math.cos(tilt)])
    out = []
    for nm, (z0, z1), c, tilt, wedge, R in (("slide", SLIDE_Z, SLIDE_C, cfg.slide_tilt, cfg.slide_wedge, cfg.slide_R),
                                          ("window", WIN_Z, WIN_C, cfg.win_tilt, cfg.win_wedge, cfg.win_R)):
        out.append((f"{nm}, lower face", z0, c, nrm(tilt), 1.0, N_FS, R))
        out.append((f"{nm}, upper face", z1, c, nrm(tilt + wedge), N_FS, 1.0, R))
    return out


def through_plates(cfg: Config, p, d, up=False):
    """Refract rays through the glass faces in order (down, or up). Returns (p, d, T) with T the faces' transmission."""
    faces = plates(cfg)
    order = faces if up else faces[::-1]
    T = np.ones(p.shape[:-1])
    for nm, z, c, n, nb, na, R in order:
        p0 = np.array([c[0], c[1], z])
        t = hit_plane(p, d, p0, n)
        p = p + np.where(np.isfinite(t), t, 0.0)[..., None] * d
        n1, n2 = (nb, na) if up else (na, nb)
        d, _ = refract(d, np.broadcast_to(n, d.shape), n1, n2)
        T = T * (1 - R)
    return p, d, T


def to_plate(cfg: Config, p, d):
    """Image-space rays from H' down through the stack to the plate plane (z = plate_z, level; tilt handled at the
    surface). Returns (p_on_plate, d, T)."""
    p, d, T = through_plates(cfg, p, d, up=False)
    t = (cfg.plate_z - p[..., 2]) / d[..., 2]
    return p + t[..., None] * d, d, T


def chief_to_plate(cfg: Config, phi1, phi2):
    p, d = input_ray(cfg)
    p = np.broadcast_to(p, np.broadcast(phi1, phi2).shape + (3,)).copy()
    d = np.broadcast_to(d, p.shape).copy()
    p, d = to_lens(cfg, p, d, phi1, phi2)
    q, e = lens_in(cfg, p, d)
    return to_plate(cfg, q, e)


def solve_galvos(cfg: Config, xy, iters=12):
    """Mechanical galvo angles (phi1, phi2) that put the chief ray on the bed points xy (n, 2) at z = plate_z.
    Newton with a numerical Jacobian; starts from the paraxial guess (optical angle = r / F, mechanical = half)."""
    xy = np.atleast_2d(np.asarray(xy, float))
    ax = np.array(cfg.axis)
    rel = xy - ax
    phi1 = -rel[:, 0] / F / 2.0
    phi2 = rel[:, 1] / F / 2.0
    for _ in range(iters):
        p0, _, _ = chief_to_plate(cfg, phi1, phi2)
        r0 = p0[:, :2] - xy
        h = 1e-7
        p1, _, _ = chief_to_plate(cfg, phi1 + h, phi2)
        p2, _, _ = chief_to_plate(cfg, phi1, phi2 + h)
        J = np.stack([(p1[:, :2] - p0[:, :2]) / h, (p2[:, :2] - p0[:, :2]) / h], -1)   # (n, 2, 2)
        step = np.linalg.solve(J, r0[..., None])[..., 0]
        phi1, phi2 = phi1 - step[:, 0], phi2 - step[:, 1]
        if np.max(np.abs(r0)) < 1e-9:
            break
    return phi1, phi2


def chief_angles(cfg: Config, xy):
    """Chief ray at each bed point: incidence vector u (2-vector, rad: the chief ray's lean from the vertical, pointing
    the way it travels outward), galvo angles, and the ray direction."""
    phi1, phi2 = solve_galvos(cfg, xy)
    p, d, T = chief_to_plate(cfg, phi1, phi2)
    u = np.stack([np.arcsin(d[:, 0]), np.arcsin(d[:, 1])], -1)      # small-angle components, +: travelling outward
    return dict(phi1=phi1, phi2=phi2, p=p, d=d, u=u, T=T)


# ---------------------------------------------------------------------------------------------------------------
# E. Return: rays leaving the plate (going up) -> stack apertures -> plates -> lens -> mirrors -> input -> fiber
# ---------------------------------------------------------------------------------------------------------------
BINS = ("stack: holder, rings, bores", "beam tube and lens collar", "lens nose or barrel (outside the Ø70 exit)",
        "inside the lens (outside its entrance aperture)", "head interior: missed the Y mirror",
        "head interior: missed the X mirror", "head entrance face", "turret and input block",
        "fold-mirror mount", "port and collimator housing", "fiber end: core + cladding")


def stack_apertures(cfg: Config):
    """(z0, z1, center, radius, bin): openings of the box's T3 stack (optics_t3.apertures, final stack)."""
    lb = LENS_BOT
    return [
        (125.5, 130.0, SLIDE_C, 46.0, 0), (131.0, 142.12, SLIDE_C, 46.0, 0), (142.12, 148.12, WIN_C, 45.0, 0),
        (148.12, 150.025, WIN_C, 47.0, 0), (150.025, 152.025, WIN_C, 45.0, 0), (152.025, 157.025, WIN_C, 45.0, 0),
        (157.525, 163.525, TUBE_C, 44.0, 1), (163.525, 166.525, TUBE_C, 44.0, 1), (166.525, lb - 13.0, TUBE_C, 44.0, 1),
        (lb - 13.0, lb - 4.0, TUBE_C, 40.0, 1),
    ]


def _cyl_block(p, d, z0, z1, c, r):
    """Mask of rays (going up) that leave a vertical cylinder of radius r about c between z0 and z1 (checked at both
    ends and at the middle: the openings are short or the rays steep)."""
    bad = np.zeros(p.shape[:-1], bool)
    for z in (z0, 0.5 * (z0 + z1), z1):
        t = (z - p[..., 2]) / d[..., 2]
        q = p[..., :2] + t[..., None] * d[..., :2]
        bad |= np.hypot(q[..., 0] - c[0], q[..., 1] - c[1]) > r
    return bad


def trace_return(cfg: Config, p, d, phi1, phi2):
    """Rays leaving the plate going up (p, d: (n, 3)) at galvo angles phi1, phi2 (scalars, or one per ray). Returns a
    dict: the bin (index into BINS) where each ray ends, the transmission of the glass faces, flags for the rays that
    land on each mirror, the fiber-end position (mm) and angle (rad, 2-vector) of the rays that reach it, and each
    ray's offset from the axis (mm, 2-vector) in the collimator's plane (coll_h: every ray, as if nothing stopped it)
    and on the port face (port_h: NaN for the rays stopped before it)."""
    n = p.shape[0]
    alive = np.ones(n, bool)
    where = np.full(n, -1, int)
    on_Y = np.zeros(n, bool)
    on_X = np.zeros(n, bool)
    # stack apertures below and above the glass (the glass is thin against them: check the openings on straight rays,
    # then refract)
    for z0, z1, c, r, b in stack_apertures(cfg):
        bad = alive & _cyl_block(p, d, max(z0, p[..., 2].min()), z1, c, r)
        where[bad] = b
        alive &= ~bad
    p2, d2, T = through_plates(cfg, p, d, up=True)
    # lens exit (Ø70 about the axis) at its bottom
    t = (LENS_BOT - p2[:, 2]) / d2[:, 2]
    q = p2[:, :2] + t[:, None] * d2[:, :2]
    bad = alive & (np.hypot(q[:, 0] - cfg.axis[0], q[:, 1] - cfg.axis[1]) > cfg.r_lens_exit)
    where[bad] = 2
    alive &= ~bad
    # ideal lens: to collimated space at H, going up
    pc, dc = lens_out(cfg, p2, d2)
    t = (Z_FIRST - pc[:, 2]) / dc[:, 2]
    q = pc[:, :2] + t[:, None] * dc[:, :2]
    bad = alive & (np.hypot(q[:, 0] - cfg.axis[0], q[:, 1] - cfg.axis[1]) > cfg.r_lens_in)
    where[bad] = 3
    alive &= ~bad
    # Y mirror: its plane at the current angle; inside its outline (half-sizes across its axis and along it)
    cY, cX = mirror_centres(cfg)
    nX, nY = mirror_normals(np.broadcast_to(phi1, (n,)), np.broadcast_to(phi2, (n,)))
    t = hit_plane(pc, dc, cY, nY)
    hp = pc + np.where(np.isfinite(t), t, 0.0)[:, None] * dc
    e_ax = AY_ROT
    e_in = unit(np.cross(nY, e_ax))
    a_in = np.abs(np.sum((hp - cY) * e_in, -1)) / math.sqrt(2)      # projected across the beam (45 deg)
    a_ax = np.abs(np.sum((hp - cY) * e_ax, -1))
    inside = np.isfinite(t) & ((a_in / cfg.r_mirror_y[0]) ** 2 + (a_ax / cfg.r_mirror_y[1]) ** 2 <= 1.0)
    bad = alive & ~inside
    where[bad] = 4
    on_Y = alive & inside
    alive &= inside
    d3 = reflect(dc, nY)
    # X mirror
    t = hit_plane(hp, d3, cX, nX)
    hx = hp + np.where(np.isfinite(t), t, 0.0)[:, None] * d3
    e_ax = AX_ROT
    e_in = unit(np.cross(nX, e_ax))
    a_in = np.abs(np.sum((hx - cX) * e_in, -1)) / math.sqrt(2)
    a_ax = np.abs(np.sum((hx - cX) * e_ax, -1))
    inside = np.isfinite(t) & (np.hypot(a_in, a_ax) <= cfg.r_mirror_x)
    bad = alive & ~inside
    where[bad] = 5
    on_X = alive & inside
    alive &= inside
    d4 = reflect(d3, nX)                              # now going -x toward the entrance
    # entrance face (x = cX - 57.15), bore r_entrance about the input axis (y = cX_y, z = Z_MIR)
    xe = cX[0] - ENTR_X
    t = (xe - hx[:, 0]) / d4[:, 0]
    q = hx + t[:, None] * d4
    bad = alive & (np.hypot(q[:, 1] - cX[1], q[:, 2] - cX[2]) > cfg.r_entrance)
    where[bad] = 6
    alive &= ~bad
    # turret bore through to the fold mirror (checked at the turret's far end, a = 71.5, and at the fold)
    for a_, r_ in ((41.4, cfg.r_turret), (71.5, cfg.r_turret)):
        t = (xe - a_ - hx[:, 0]) / d4[:, 0]
        q = hx + t[:, None] * d4
        bad = alive & (np.hypot(q[:, 1] - cX[1], q[:, 2] - cX[2]) > r_)
        where[bad] = 7
        alive &= ~bad
    # fold mirror at a = 110.4: 45 deg, sends -x travel up (+z); its outline Ø38 (projected Ø38 x 26.9)
    xf = xe - FOLD_A
    nF = unit([1.0, 0.0, 1.0])
    pF = np.array([xf, cX[1], Z_MIR])
    t = hit_plane(q, d4, pF, nF)
    hf = q + np.where(np.isfinite(t), t, 0.0)[:, None] * d4
    rel = hf - pF
    a_y = rel[:, 1]
    a_xz = np.hypot(rel[:, 0], rel[:, 2])
    bad = alive & (np.hypot(a_y, a_xz) > cfg.r_fold)
    where[bad] = 8
    alive &= ~bad
    d5 = reflect(d4, nF[None, :])                     # going +z to the port and the collimator
    # port bore and the collimator lens's clear aperture
    zc = Z_MIR + PORT_B + COLL_ABOVE_PORT
    port_h = np.full((len(hf), 2), np.nan)
    for zz, rr in ((Z_MIR + PORT_B, cfg.r_port), (zc, cfg.r_coll)):
        t = (zz - hf[:, 2]) / d5[:, 2]
        q = hf + t[:, None] * d5
        if zz == Z_MIR + PORT_B:      # where each ray still going crosses the port face (run_ring.py's return ring)
            port_h[alive] = np.stack([q[:, 0] - xf, q[:, 1] - cX[1]], -1)[alive]
        bad = alive & (np.hypot(q[:, 0] - xf, q[:, 1] - cX[1]) > rr)
        where[bad] = 9
        alive &= ~bad
    where[alive] = 10
    # fiber end: an ideal collimator lens (f_c) at zc; position = f_c * (ray angle), angle = height / f_c
    t = (zc - hf[:, 2]) / d5[:, 2]
    q = hf + t[:, None] * d5
    h = np.stack([q[:, 0] - xf, q[:, 1] - cX[1]], -1)
    ang = np.stack([d5[:, 0], d5[:, 1]], -1) / d5[:, 2:3]
    fib_x = cfg.fc * ang
    fib_th = -h / cfg.fc
    return dict(bin=where, T=T, on_Y=on_Y, on_X=on_X, fib_x=fib_x, fib_th=fib_th, coll_h=h, port_h=port_h)


def forward_rays(cfg: Config, phi1, phi2, n, rng, m2=M2):
    """Rays sampled from the collimated beam's Wigner distribution (Gaussian beam, 1/e2 radius WC, far-field half-angle
    m2 * lam / (pi WC)) entering the head, traced to the plate. Returns plate points, directions and the glass
    transmission."""
    sx = WC / 2
    st = m2 * LAM / (math.pi * WC) / 2
    offs = rng.normal(0, sx, (n, 2))
    angs = rng.normal(0, st, (n, 2))
    p, d = input_ray(cfg, n, offs)
    d = unit(np.stack([np.ones(n), angs[:, 0], angs[:, 1]], -1))
    p, d = to_lens(cfg, p, d, phi1, phi2)
    q, e = lens_in(cfg, p, d)
    return to_plate(cfg, q, e)


# ---------------------------------------------------------------------------------------------------------------
# F. Plate reflection and scoring at the fiber end
# ---------------------------------------------------------------------------------------------------------------
# The fiber's mode, in the conservative convention of the first study (return_model.overlap: an effective wavelength
# M2 * lam, so the beam itself is the mode and its far-field half-angle is TH0 = 9.8 mrad): waist and divergence at the
# fiber end behind the collimator.
W_FIB_EFF = M2 * LAM * FC / (math.pi * WC)          # 5.35 um
TH_FIB_EFF = WC / FC                                 # 0.070 rad


def plate_normal(cfg: Config, n=1):
    tx = cfg.plate_tilt[0] + cfg.head_tilt[0]
    ty = cfg.plate_tilt[1] + cfg.head_tilt[1]
    return np.repeat(unit([tx, ty, 1.0])[None, :], n, 0)


def core_score(res, w, fc=FC):
    """Power coupled into the fiber's fundamental mode, from rays at the fiber end (Wigner estimator: each ray scores
    4 exp(-2 |x|^2 / w_f^2 - 2 |theta|^2 / theta_f^2); exact for Gaussian beams through first-order optics)."""
    ok = res["bin"] == len(BINS) - 1
    wf = M2 * LAM * fc / (math.pi * WC)
    thf = WC / fc
    x, th = res["fib_x"][ok], res["fib_th"][ok]
    s = 4.0 * np.exp(-2 * np.sum(x ** 2, -1) / wf ** 2 - 2 * np.sum(th ** 2, -1) / thf ** 2)
    return float(np.sum(w[ok] * s))


def specular_case(cfg: Config, xy, P_back=342.0, n=200000, seed=0):
    """A flat specular plate at the bed point xy (its local height cfg.plate_z, its normal from cfg.plate_tilt and
    cfg.head_tilt): forward rays to the plate, mirror reflection, return trace. P_back: watts that come back to the lens
    (the first study's 400 W x R 0.90 x T 0.95 = 342 W), spread over the rays. Returns watts in each bin, on each mirror,
    and into the core and the cladding."""
    rng = np.random.default_rng(seed)
    phi1, phi2 = solve_galvos(cfg.with_(plate_z=0.0), [xy])
    p, d, _ = forward_rays(cfg, phi1[0], phi2[0], n, rng)
    nn = plate_normal(cfg, n)
    # intersect the (tilted) local surface through the chief ray's point at height plate_z
    p0 = np.array([xy[0], xy[1], cfg.plate_z])
    t = hit_plane(p, d, p0, nn[0])
    t = np.where(np.isfinite(t), t, (cfg.plate_z - p[:, 2]) / d[:, 2])
    p = p + t[:, None] * d
    dr = reflect(d, nn)
    res = trace_return(cfg, p, dr, phi1[0], phi2[0])
    w = np.full(n, P_back / n)
    out = {b: float(w[res["bin"] == i].sum()) for i, b in enumerate(BINS)}
    out["on the Y mirror"] = float(w[res["on_Y"]].sum())
    out["on the X mirror"] = float(w[res["on_X"]].sum())
    core = core_score(res, w)
    out["core"] = core
    out["cladding"] = max(out[BINS[-1]] - core, 0.0)
    out["mean |delta| at the collimator (mm)"] = float(np.mean(np.hypot(*res["coll_h"].T))) if True else 0.0
    return out
