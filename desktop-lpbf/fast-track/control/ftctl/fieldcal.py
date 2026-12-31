"""Field correction without correXion (issue 549; xy2-100/calibration.md): the burned grid, the fit, and the table.

The plan's S2 step burns a grid through the window and cover slide onto the MK-18b target (80 x 80 mm, black
anodized) and measures it. On the RTC4 path, SCANLAB's correXion turns those measurements into a .ctb file. On the
XY2-100 controller's path this module does it:

1. grid_points / grid_layer: the grid (crosses at a pitch, inside the state's field and the target) and an
   orientation mark, as a scan-program Layer that Xy2Scan (or Rtc4Scan) burns like any other;
2. fit: commanded against measured positions, both in the field frame of the burn (to_field: config.Scan's offsets,
   swap and flips). Out come the scale (-> Scan.K_bits_per_mm), where the lens axis really is (-> Scan.x/y_offset_mm),
   and a smooth polynomial for the rest (rotation, pincushion, the window's lateral shift);
3. table: the 65 x 65 correction table (hw/xy2.CorrectionTable) that cancels the polynomial with the new K and
   offsets in place, the inverse found by fixed-point iteration, flat outside the measured region so an
   extrapolated polynomial can't throw the beam;
4. residuals: the check burn's error, RMS, 95th percentile and max, in um.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Tuple

import numpy as np

from . import backref
from .scanprog import Layer


ARM_MM = 0.6                # half a cross's stroke


def _keepout(axis, r_min_mm):
    """The lens axis (machine mm) and the back-reflection keep-out about it: the configured ones unless given.
    r_min_mm 0 switches the keep-out off (points for a guide-beam trace, or a study)."""
    if axis is None or r_min_mm is None:
        from .config import Config
        cfg = Config()
        axis = backref.axis_xy(cfg.scan) if axis is None else axis
        r_min_mm = cfg.backref.r_min_mm if r_min_mm is None else r_min_mm
    return (float(axis[0]), float(axis[1])), float(r_min_mm)


def cross_axis_distance(points, axis, arm_mm: float = ARM_MM) -> np.ndarray:
    """Least distance (mm) from the lens axis to each node's cross: two strokes of +-arm_mm, along X and along Y."""
    P = np.asarray(points, float).reshape(-1, 2)
    dx, dy = np.abs(P[:, 0] - axis[0]), np.abs(P[:, 1] - axis[1])
    return np.minimum(np.hypot(np.maximum(dx - arm_mm, 0.0), dy), np.hypot(dx, np.maximum(dy - arm_mm, 0.0)))


def grid_points(pitch_mm: float = 5.0, field_d_mm: float = 60.0, center=(0.0, 0.0),
                half_width_mm: float = 38.0, *, shift_mm: float = 0.0, axis=None, r_min_mm=None,
                arm_mm: float = ARM_MM) -> np.ndarray:
    """Grid nodes (machine mm) inside the state's field circle (about `center`) and inside the target: MK-18b is 80 x
    80 mm, so +-38 mm leaves 2 mm to its edge.

    No node is kept whose cross would come within the back-reflection keep-out of the lens axis (`axis`, `r_min_mm`:
    by default config.Scan's offsets and config.BackReflection.r_min_mm). The rule holds for a calibration burn as
    for a build: FT-1's lens axis is 30 mm from the plate's center, inside the target, and the grid used to put a
    cross on it (the Dec 26 audits, optics F14 and controls C-26). shift_mm moves every node in +X and +Y after the
    field circle is applied and before the keep-out is (the check grid, half a pitch off)."""
    n = int(math.floor(half_width_mm / pitch_mm + 1e-9))
    g = np.arange(-n, n + 1) * pitch_mm
    X, Y = np.meshgrid(g, g)
    P = np.c_[X.ravel(), Y.ravel()] + np.asarray(center, float)
    keep = np.hypot(P[:, 0] - center[0], P[:, 1] - center[1]) <= field_d_mm / 2 + 1e-9
    P = P[keep] + float(shift_mm)
    axis, r_min_mm = _keepout(axis, r_min_mm)
    if r_min_mm > 0:
        P = P[cross_axis_distance(P, axis, arm_mm) >= r_min_mm - backref.TOL_MM]
    return P


def _orientation_mark(points: np.ndarray, axis):
    """The L's two strokes: long leg along +Y, short leg along +X, as before, so a scan of the plate shows which way
    the axes run. It sits in the grid cell beside the node farthest from the lens axis, on the side toward the
    grid's middle (it was beside the lowest-left node, which on FT-1 is the lens axis itself)."""
    d = np.hypot(points[:, 0] - axis[0], points[:, 1] - axis[1])
    far = np.flatnonzero(d >= d.max() - 1e-9)
    x0, y0 = points[far[np.lexsort((points[far, 0], points[far, 1]))[0]]]
    mx, my = points.mean(0)
    ox = x0 + 1.5 if x0 <= mx + 1e-9 else x0 - 3.0           # the L's corner; it spans 1.5 mm in X and 3 mm in Y
    oy = y0 + 1.5 if y0 <= my + 1e-9 else y0 - 4.5
    return [(ox, oy + 3.0, ox, oy), (ox, oy, ox + 1.5, oy)]


def grid_layer(points: np.ndarray, P_W: float = 40.0, v_mm_s: float = 500.0, arm_mm: float = ARM_MM,
               mark_origin: bool = True, *, axis=None, r_min_mm=None) -> Layer:
    """Crosses (two strokes each) at the grid points; with mark_origin, an L beside the node farthest from the lens
    axis (_orientation_mark). Refuses to build a layer with a stroke inside the back-reflection keep-out: make the
    points with grid_points(), which leaves those nodes out."""
    points = np.asarray(points, float).reshape(-1, 2)
    axis, r_min_mm = _keepout(axis, r_min_mm)
    segs = []
    for x, y in points:
        segs.append((x - arm_mm, y, x + arm_mm, y))
        segs.append((x, y - arm_mm, x, y + arm_mm))
    if mark_origin:
        segs += _orientation_mark(points, axis)
    S = np.array(segs, float)
    if r_min_mm > 0:
        near = backref.axis_distance(S, axis) < r_min_mm - backref.TOL_MM
        if near.any():
            raise ValueError(f"{int(near.sum())} of the grid's {len(S)} strokes come within {r_min_mm:g} mm of the "
                             f"lens axis at ({axis[0]:g}, {axis[1]:g}) (back-reflection keep-out): build the points "
                             "with grid_points(axis=..., r_min_mm=...)")
    n = len(S)
    return Layer(index=0, z_mm=0.0, segs=S, power_W=np.full(n, float(P_W)), speed_mm_s=np.full(n, float(v_mm_s)),
                 kind=np.ones(n, np.uint8), part=np.zeros(n, np.uint8))


def to_field(scan, P_mm: np.ndarray) -> np.ndarray:
    """Machine mm -> the scan card's field mm by config.Scan (the lens-axis offsets, then the swap and flips)."""
    P = np.asarray(P_mm, float)
    x, y = P[:, 0] - scan.x_offset_mm, P[:, 1] - scan.y_offset_mm
    if scan.swap_xy:
        x, y = y, x
    if scan.flip_x:
        x = -x
    if scan.flip_y:
        y = -y
    return np.c_[x, y]


def to_machine(scan, F_mm: np.ndarray) -> np.ndarray:
    F = np.asarray(F_mm, float)
    x, y = F[:, 0].copy(), F[:, 1].copy()
    if scan.flip_y:
        y = -y
    if scan.flip_x:
        x = -x
    if scan.swap_xy:
        x, y = y, x
    return np.c_[x + scan.x_offset_mm, y + scan.y_offset_mm]


def _basis(x: np.ndarray, y: np.ndarray, deg: int) -> np.ndarray:
    return np.stack([x ** i * y ** j for i in range(deg + 1) for j in range(deg + 1 - i)], axis=-1)


@dataclass
class FieldFit:
    scale: float                       # measured / commanded about the lens axis: K becomes K / scale
    axis_mm: Tuple[float, float]       # where a zero command lands, in the burn's field frame: the real lens axis
    deg: int
    center_mm: np.ndarray              # the grid's centroid (field mm): the polynomial's origin
    radius_mm: float                   # the grid's reach from it: the polynomial is trusted inside
    cx: np.ndarray
    cy: np.ndarray
    resid_um: np.ndarray               # fit residuals at the points (um)

    def rest(self, x, y):
        """The fit's polynomial part (field mm) at commanded field positions (mm); flat outside the grid's reach."""
        x = np.asarray(x, float) - self.center_mm[0]
        y = np.asarray(y, float) - self.center_mm[1]
        r = np.hypot(x, y)
        k = np.where(r > self.radius_mm, self.radius_mm / np.maximum(r, 1e-12), 1.0)
        A = _basis(x * k / self.radius_mm, y * k / self.radius_mm, self.deg)
        return A @ self.cx, A @ self.cy

    def landing(self, x, y):
        """Where a command to field (x, y) mm lands, by the fit (the burn's field frame, mm)."""
        rx, ry = self.rest(x, y)
        return (self.scale * np.asarray(x, float) + self.axis_mm[0] + rx,
                self.scale * np.asarray(y, float) + self.axis_mm[1] + ry)


def fit(commanded: np.ndarray, measured: np.ndarray, deg: int = 4) -> FieldFit:
    """Least squares, in the burn's field frame (mm): measured = scale * commanded + axis + poly(commanded).

    The scale is isotropic and about the lens axis, so it is the error in K; `axis` is where the undeflected beam
    really lands. The polynomial takes the rest. Its constant and linear terms are removed against the scale and
    axis by fitting those first and the polynomial on what is left."""
    C = np.asarray(commanded, float)
    M = np.asarray(measured, float)
    if len(C) < (deg + 1) * (deg + 2) // 2 + 3:
        raise ValueError(f"{len(C)} points are too few for a degree-{deg} fit")
    A1 = np.zeros((2 * len(C), 3))
    A1[0::2, 0], A1[1::2, 0] = C[:, 0], C[:, 1]
    A1[0::2, 1], A1[1::2, 2] = 1.0, 1.0
    (s, tx, ty), *_ = np.linalg.lstsq(A1, M.ravel(), rcond=None)
    R = M - (s * C + np.array([tx, ty]))
    c0 = C.mean(0)
    rad = float(np.max(np.hypot(*(C - c0).T)))
    A = _basis((C[:, 0] - c0[0]) / rad, (C[:, 1] - c0[1]) / rad, deg)
    cx, *_ = np.linalg.lstsq(A, R[:, 0], rcond=None)
    cy, *_ = np.linalg.lstsq(A, R[:, 1], rcond=None)
    res = R - np.c_[A @ cx, A @ cy]
    return FieldFit(scale=float(s), axis_mm=(float(tx), float(ty)), deg=deg, center_mm=c0, radius_mm=rad, cx=cx,
                    cy=cy, resid_um=np.hypot(res[:, 0], res[:, 1]) * 1e3)


def config_update(scan, ff: FieldFit) -> dict:
    """The new config.Scan values the fit sets: K (20-bit) and the lens-axis offsets (machine mm)."""
    axis_machine = to_machine(scan, np.array([ff.axis_mm]))[0]
    return dict(K_bits_per_mm=scan.K() / ff.scale, x_offset_mm=float(axis_machine[0]),
                y_offset_mm=float(axis_machine[1]))


def table(ff: FieldFit, K16_burn: float, n: int = 65, step_bits: int = 1024, iters: int = 6):
    """The correction table for use with config_update's K and offsets.

    With them in place, a node at bits b means field position b / K_new about the real axis; in the burn's field
    frame that point is b / K_new + axis. The command f (burn frame) that lands there solves
    scale * f + axis + rest(f) = b / K_new + axis, so f = b / K16_burn - rest(f) / scale (K_new = K_burn / scale),
    by fixed-point iteration from f = b / K16_burn. The table holds the change of command, K16_burn * f - b."""
    from .hw.xy2 import CorrectionTable
    g = -32768.0 + step_bits * np.arange(n)
    BX, BY = np.meshgrid(g, g)                                     # [j, i]: rows along Y
    f0x, f0y = BX / K16_burn, BY / K16_burn
    fx, fy = f0x.copy(), f0y.copy()
    for _ in range(iters):
        rx, ry = ff.rest(fx, fy)
        fx, fy = f0x - rx / ff.scale, f0y - ry / ff.scale
    return CorrectionTable((fx - f0x) * K16_burn, (fy - f0y) * K16_burn, step_bits)


def residuals(target: np.ndarray, measured: np.ndarray) -> dict:
    """The check burn's error at each point (um), measured against where the points were meant to land."""
    e = np.hypot(*(np.asarray(measured, float) - np.asarray(target, float)).T) * 1e3
    return dict(rms_um=float(np.sqrt(np.mean(e ** 2))), p95_um=float(np.percentile(e, 95)), max_um=float(e.max()),
                n=int(len(e)))


def simulate(pitch_mm: float = 5.0, field_d_mm: float = 60.0, center=(0.0, 0.0), sigma_um: float = 15.0,
             deg: int = 4, seed: int = 0, scan=None, distortion_mm: float = 0.4, k_err: float = -0.003,
             axis_err_mm=(0.35, -0.25), rot_mrad: float = 2.6, r_min_mm=None) -> dict:
    """The whole loop on a made-up head, to size the grid: burn with the configured K and offsets, measure with
    sigma_um of noise, fit, update the config, load the table, then check on points half a pitch off the grid.

    The made-up head: K off by k_err, the lens axis off by axis_err_mm, a rotation, and a smooth third-order
    distortion of distortion_mm at the grid's edge (two-mirror pincushion and a radial term; the window's sideways
    shift is of this kind, process/README.md §1.2). Returns the RMS / p95 / max error before and after, in um.

    On a grid off the lens axis (FT-1's plate center is 30 mm from it), part of the distortion fits as scale and
    axis shift: the K and offsets the fit returns are the best linear part over the grid, not the paraxial values,
    and the table takes the rest. Together they put the spot where it belongs; that is what the check measures."""
    import copy
    from .config import Config
    rng = np.random.default_rng(seed)
    scan = copy.deepcopy(scan or Config().scan)
    K16 = scan.K() / 16.0
    K16_true = K16 * (1 + k_err)
    true_axis = np.array([scan.x_offset_mm + axis_err_mm[0], scan.y_offset_mm + axis_err_mm[1]])
    axis, r_min_mm = _keepout(backref.axis_xy(scan), r_min_mm)        # both grids leave the keep-out alone
    grid = grid_points(pitch_mm, field_d_mm, center, axis=axis, r_min_mm=r_min_mm)
    c_field = to_field(scan, grid)
    R0 = float(np.max(np.hypot(*c_field.T)))                          # the grid's farthest point from the lens axis
    th = rot_mrad * 1e-3

    def truth(B):
        """Galvo bits -> where the spot lands (machine mm)."""
        f = np.asarray(B, float) / K16_true
        x, y = f[:, 0], f[:, 1]
        r2 = (x ** 2 + y ** 2) / R0 ** 2
        dx = -th * y + distortion_mm * (0.6 * x * y ** 2 / R0 ** 3 + 0.4 * x * r2 / R0)   # about the lens axis:
        dy = th * x + distortion_mm * (0.4 * y * x ** 2 / R0 ** 3 + 0.6 * y * r2 / R0)    # ~distortion_mm at R0
        sc0 = copy.deepcopy(scan)
        sc0.x_offset_mm, sc0.y_offset_mm = true_axis
        return to_machine(sc0, np.c_[x + dx, y + dy])

    def command(sc, P, tab=None):
        B = np.rint(to_field(sc, P) * (sc.K() / 16.0))
        if tab is not None:
            bx, by = tab.apply(B[:, 0], B[:, 1])
            B = np.c_[bx, by]
        return B

    noise = lambda P: P + rng.normal(0, sigma_um * 1e-3, P.shape)       # noqa: E731
    m_before = truth(command(scan, grid))
    ff = fit(c_field, to_field(scan, noise(m_before)), deg)
    up = config_update(scan, ff)
    new = copy.deepcopy(scan)
    new.K_bits_per_mm, new.x_offset_mm, new.y_offset_mm = up["K_bits_per_mm"], up["x_offset_mm"], up["y_offset_mm"]
    tab = table(ff, K16)
    check = grid_points(pitch_mm, field_d_mm - pitch_mm, center, shift_mm=pitch_mm / 2, axis=axis, r_min_mm=r_min_mm)
    return dict(n_points=len(grid), n_check=len(check), before=residuals(grid, m_before),
                fit_rms_um=float(np.sqrt(np.mean(ff.resid_um ** 2))),
                after_true=residuals(check, truth(command(new, check, tab))),
                after_measured=residuals(check, noise(truth(command(new, check, tab)))),
                K_err_after=float(new.K() / 16.0 / K16_true - 1), axis_err_after_um=float(np.hypot(
                    *(np.array([new.x_offset_mm, new.y_offset_mm]) - true_axis)) * 1e3))
