"""A small open 2D quasi-static field solver for PCB cross-sections (issue 551).

Finite volumes (box integration) on a non-uniform rectilinear grid. Laplace's equation div(eps grad V) = 0 is solved
with every conductor held at a fixed potential, once with the real dielectrics and once in air; the charge on each
conductor gives the Maxwell capacitance matrix C (F/m) and C0 (air). From them:

    L = mu0 eps0 C0^-1          (H/m)
    single line:  Z0 = 1 / (c sqrt(C C0)),  eps_eff = C / C0
    symmetric pair: odd/even modes from C11 -+ C12, Zdiff = 2 Zodd, Zcm = Zeven / 2

Geometry is a list of axis-aligned rectangles: dielectric slabs (x0, x1, y0, y1, eps_r) painted in order, conductors
(name, x0, x1, y0, y1) and grounds (held at 0 V). Units: mm in, SI out. A rectangle of zero thickness (y0 == y1) is
a zero-thickness strip (one row of nodes), used for the exact stripline check.

Validated in validate.py against: the exact zero-thickness stripline (conformal mapping), Hammerstad-Jensen
microstrip with thickness correction, and atlc (an independent finite-difference program) where it is installed.
"""
from __future__ import annotations

import math

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

EPS0 = 8.8541878128e-12
MU0 = 4e-7 * math.pi
C_LIGHT = 1.0 / math.sqrt(EPS0 * MU0)


def graded_axis(lo, hi, keys, fine, coarse, growth=1.25):
    """Node coordinates from lo to hi (mm): every key coordinate is a node; spacing is `fine` within one fine-step of
    a key and grows geometrically (x growth) up to `coarse` away from it."""
    keys = sorted(set([lo, hi] + [k for k in keys if lo <= k <= hi]))
    pts = [keys[0]]
    for a, b in zip(keys[:-1], keys[1:]):
        L = b - a
        if L <= 1e-12:
            continue
        # grow from both ends toward the middle
        left, right = [], []
        x, h = 0.0, fine
        while True:
            if x + h >= L / 2:
                break
            x += h
            left.append(x)
            h = min(h * growth, coarse)
        xr, h = 0.0, fine
        while True:
            if xr + h >= L / 2:
                break
            xr += h
            right.append(L - xr)
            h = min(h * growth, coarse)
        inner = sorted(left + right)
        # merge points closer than fine/2 near the middle
        merged = []
        for p in inner:
            if merged and abs(p - merged[-1]) < fine * 0.5:
                continue
            merged.append(p)
        pts += [a + p for p in merged if 1e-12 < p < L - 1e-12] + [b]
    return np.array(sorted(set(np.round(pts, 9))))


class Section:
    def __init__(self, x_lo, x_hi, y_lo, y_hi):
        self.box = (x_lo, x_hi, y_lo, y_hi)
        self.diel = []        # (x0, x1, y0, y1, eps_r), painted in order over eps_r = 1
        self.cond = []        # (name, x0, x1, y0, y1)
        self.gnd = []         # (x0, x1, y0, y1) held at 0 V
        self.top_bc = "dirichlet"     # the box's top edge: a far ground (dirichlet) or open (neumann)
        self.side_bc = "neumann"

    def add_diel(self, x0, x1, y0, y1, er):
        self.diel.append((x0, x1, y0, y1, er))

    def add_cond(self, name, x0, x1, y0, y1):
        self.cond.append((name, x0, x1, y0, y1))

    def add_gnd(self, x0, x1, y0, y1):
        self.gnd.append((x0, x1, y0, y1))

    def grid(self, fine=0.005, coarse=0.08, growth=1.2):
        x_lo, x_hi, y_lo, y_hi = self.box
        xs, ys = [], []
        for (x0, x1, y0, y1, _) in self.diel:
            xs += [x0, x1]
            ys += [y0, y1]
        for (_, x0, x1, y0, y1) in self.cond:
            xs += [x0, x1]
            ys += [y0, y1]
        for (x0, x1, y0, y1) in self.gnd:
            xs += [x0, x1]
            ys += [y0, y1]
        self.x = graded_axis(x_lo, x_hi, xs, fine, coarse, growth)
        self.y = graded_axis(y_lo, y_hi, ys, fine, coarse, growth)
        return self.x, self.y

    # ---------------------------------------------------------------------------------------------
    def _cell_eps(self, air=False):
        x, y = self.x, self.y
        xc = 0.5 * (x[:-1] + x[1:])
        yc = 0.5 * (y[:-1] + y[1:])
        E = np.ones((len(xc), len(yc)))
        if not air:
            for (x0, x1, y0, y1, er) in self.diel:
                mx = (xc > x0) & (xc < x1)
                my = (yc > y0) & (yc < y1)
                E[np.ix_(mx, my)] = er
        return E

    def _fixed(self):
        """Per-node conductor index: -1 free, 0 ground, k>=1 conductor k (1-based)."""
        x, y = self.x, self.y
        F = -np.ones((len(x), len(y)), dtype=int)
        tol = 1e-9
        for (x0, x1, y0, y1) in self.gnd:
            mx = (x >= x0 - tol) & (x <= x1 + tol)
            my = (y >= y0 - tol) & (y <= y1 + tol)
            F[np.ix_(mx, my)] = 0
        for k, (_, x0, x1, y0, y1) in enumerate(self.cond, start=1):
            mx = (x >= x0 - tol) & (x <= x1 + tol)
            my = (y >= y0 - tol) & (y <= y1 + tol)
            F[np.ix_(mx, my)] = k
        x_lo, x_hi, y_lo, y_hi = self.box
        if self.top_bc == "dirichlet":
            F[:, -1] = np.where(F[:, -1] < 0, 0, F[:, -1])
        if self.side_bc == "dirichlet":
            F[0, :] = np.where(F[0, :] < 0, 0, F[0, :])
            F[-1, :] = np.where(F[-1, :] < 0, 0, F[-1, :])
        return F

    def _couplings(self, E):
        """Edge couplings (per unit eps0) between neighboring nodes: gx[i, j] couples (i, j)-(i+1, j), gy (i, j)-(i, j+1)."""
        x, y = self.x, self.y
        dx = np.diff(x)
        dy = np.diff(y)
        nx, ny = len(x), len(y)
        # gx: edge between (i,j) and (i+1,j); adjacent cells (i, j-1) and (i, j) with heights dy[j-1], dy[j]
        gx = np.zeros((nx - 1, ny))
        for j in range(ny):
            acc = np.zeros(nx - 1)
            if j > 0:
                acc += E[:, j - 1] * dy[j - 1] / 2
            if j < ny - 1:
                acc += E[:, j] * dy[j] / 2
            gx[:, j] = acc / dx
        gy = np.zeros((nx, ny - 1))
        for i in range(nx):
            acc = np.zeros(ny - 1)
            if i > 0:
                acc += E[i - 1, :] * dx[i - 1] / 2
            if i < nx - 1:
                acc += E[i, :] * dx[i] / 2
            gy[i, :] = acc / dy
        return gx, gy

    @staticmethod
    def _laplacian(gx, gy, nx, ny):
        idx = np.arange(nx * ny).reshape(nx, ny)
        ia = np.concatenate([idx[:-1, :].ravel(), idx[:, :-1].ravel()])
        ib = np.concatenate([idx[1:, :].ravel(), idx[:, 1:].ravel()])
        g = np.concatenate([gx.ravel(), gy.ravel()])
        return sp.csr_matrix((np.concatenate([g, g, -g, -g]),
                              (np.concatenate([ia, ib, ia, ib]), np.concatenate([ia, ib, ib, ia]))), shape=(nx * ny,) * 2)

    def capacitance(self, air=False):
        """Maxwell capacitance matrix (F/m) between the conductors, everything else grounded."""
        E = self._cell_eps(air)
        F = self._fixed()
        gx, gy = self._couplings(E)
        nx, ny = F.shape
        A = self._laplacian(gx, gy, nx, ny)
        f = F.ravel()
        free = np.where(f < 0)[0]
        fixed = np.where(f >= 0)[0]
        Aff = A[free][:, free].tocsc()
        Afx = A[free][:, fixed]
        solve = spla.factorized(Aff)
        n = len(self.cond)
        C = np.zeros((n, n))
        for k in range(1, n + 1):
            vfix = (f[fixed] == k).astype(float)
            vfree = solve(-(Afx @ vfix))
            V = np.zeros(nx * ny)
            V[free] = vfree
            V[fixed] = vfix
            R = A @ V                       # net flux out of each node (per eps0)
            for l in range(1, n + 1):
                C[l - 1, k - 1] = R[f == l].sum() * EPS0
        return C

    def solve_field(self, k=1, air=False):
        """Potential map with conductor k at 1 V (for plots)."""
        E = self._cell_eps(air)
        F = self._fixed()
        gx, gy = self._couplings(E)
        nx, ny = F.shape
        idx = np.arange(nx * ny).reshape(nx, ny)
        ia = np.concatenate([idx[:-1, :].ravel(), idx[:, :-1].ravel()])
        ib = np.concatenate([idx[1:, :].ravel(), idx[:, 1:].ravel()])
        g = np.concatenate([gx.ravel(), gy.ravel()])
        A = sp.csr_matrix((np.concatenate([g, g, -g, -g]),
                           (np.concatenate([ia, ib, ia, ib]), np.concatenate([ia, ib, ib, ia]))), shape=(nx * ny,) * 2)
        f = F.ravel()
        free = np.where(f < 0)[0]
        fixed = np.where(f >= 0)[0]
        vfix = (f[fixed] == k).astype(float)
        vfree = spla.spsolve(A[free][:, free].tocsc(), -(A[free][:, fixed] @ vfix))
        V = np.zeros(nx * ny)
        V[free] = vfree
        V[fixed] = vfix
        return V.reshape(nx, ny)


def line_params(C, C0):
    """Per-unit-length L, C and the modal impedances for 1 or 2 conductors (symmetric pair assumed for 2)."""
    C = np.asarray(C)
    C0 = np.asarray(C0)
    L = MU0 * EPS0 * np.linalg.inv(C0)
    out = {"C_pF_per_m": (C * 1e12).tolist(), "C0_pF_per_m": (C0 * 1e12).tolist(), "L_nH_per_m": (L * 1e9).tolist()}
    if C.shape == (1, 1):
        z = 1.0 / (C_LIGHT * math.sqrt(C[0, 0] * C0[0, 0]))
        out.update(Z0=z, eps_eff=C[0, 0] / C0[0, 0], tpd_ps_per_mm=math.sqrt(L[0, 0] * C[0, 0]) * 1e12 / 1e3)
    elif C.shape == (2, 2):
        co, coo = C[0, 0] - C[0, 1], C0[0, 0] - C0[0, 1]
        ce, cee = C[0, 0] + C[0, 1], C0[0, 0] + C0[0, 1]
        zo = 1.0 / (C_LIGHT * math.sqrt(co * coo))
        ze = 1.0 / (C_LIGHT * math.sqrt(ce * cee))
        z1 = 1.0 / (C_LIGHT * math.sqrt(C[0, 0] * C0[0, 0]))
        out.update(Zodd=zo, Zeven=ze, Zdiff=2 * zo, Zcm=ze / 2, Z0_single_in_pair=z1,
                   eps_eff_odd=co / coo, eps_eff_even=ce / cee,
                   kC=-C[0, 1] / C[0, 0], kL=L[0, 1] / L[0, 0])
    return out


# --------------------------------------------------------------------------------------------------
# The JLC04161H-7628 stack (JLC's impedance-calculator page, read 2026-12-17): L1 35 um, prepreg 7628 0.2104 mm
# (er 4.4), L2 15.2 um, core 1.065 mm (er 4.6), L3 15.2 um, prepreg 0.2104 mm, L4 35 um; solder mask er 3.8,
# 1.2 mil over the laminate and 0.6 mil over the traces.
# --------------------------------------------------------------------------------------------------
STACK = dict(t_out=0.035, t_in=0.0152, pp=0.2104, er_pp=4.4, core=1.065, er_core=4.6,
             sm_sub=1.2 * 0.0254, sm_trace=0.6 * 0.0254, er_sm=3.8)


def microstrip_section(traces, width_box=None, soldermask=True, stack=STACK, top_air=2.5, plane_gap=None):
    """L1 microstrips over the L2 plane. traces: list of (name, x_center, width). Returns a Section whose y = 0 is
    the top of L2 (the plane's surface). plane_gap: optional (x0, x1) where L2 has no copper (a barrier gap)."""
    s = stack
    h, t = s["pp"], s["t_out"]
    xs = [xc for _, xc, _ in traces]
    ws = [w for _, _, w in traces]
    span = (max(xs) + max(ws)) - (min(xs) - max(ws)) if traces else 1.0
    half = width_box or max(2.5, span / 2 + 2.0)
    xmid = 0.5 * (max(xs) + min(xs)) if traces else 0.0
    S = Section(xmid - half, xmid + half, -s["t_in"], h + t + top_air)
    S.add_diel(xmid - half, xmid + half, -s["t_in"], h, s["er_pp"])
    if soldermask:
        S.add_diel(xmid - half, xmid + half, h, h + s["sm_sub"], s["er_sm"])
        for _, xc, w in traces:
            # the mask follows the trace: 0.6 mil on its top, 1.2 mil on the laminate beside it
            S.add_diel(xc - w / 2 - s["sm_trace"], xc + w / 2 + s["sm_trace"], h, h + t + s["sm_trace"], s["er_sm"])
    if plane_gap is None:
        S.add_gnd(xmid - half, xmid + half, -s["t_in"], 0.0)
    else:
        g0, g1 = plane_gap
        if g0 > xmid - half:
            S.add_gnd(xmid - half, g0, -s["t_in"], 0.0)
        if g1 < xmid + half:
            S.add_gnd(g1, xmid + half, -s["t_in"], 0.0)
    for name, xc, w in traces:
        S.add_cond(name, xc - w / 2, xc + w / 2, h, h + t)
    return S


# Closed forms --------------------------------------------------------------------------------------
def hammerstad_jensen(w, h, t, er):
    """Microstrip Z0 and eps_eff, Hammerstad-Jensen (1980) with the thickness correction (quasi-static)."""
    u = w / h
    if t > 0:
        du1 = (t / h) / math.pi * math.log(1 + 4 * math.e / ((t / h) * (1 / math.tanh(math.sqrt(6.517 * u))) ** 2))
        dur = 0.5 * (1 + 1 / math.cosh(math.sqrt(er - 1))) * du1
        u1, ur = u + du1, u + dur
    else:
        u1 = ur = u

    def z01(uu):
        f = 6 + (2 * math.pi - 6) * math.exp(-((30.666 / uu) ** 0.7528))
        return 60 * math.log(f / uu + math.sqrt(1 + (2 / uu) ** 2))

    def eeff(uu):
        a = 1 + (1 / 49) * math.log((uu ** 4 + (uu / 52) ** 2) / (uu ** 4 + 0.432)) + (1 / 18.7) * math.log(1 + (uu / 18.1) ** 3)
        b = 0.564 * ((er - 0.9) / (er + 3)) ** 0.053
        return (er + 1) / 2 + (er - 1) / 2 * (1 + 10 / uu) ** (-a * b)

    e_r = eeff(ur)
    z = z01(ur) / math.sqrt(e_r)
    e = e_r * (z01(u1) / z01(ur)) ** 2
    return z, e


def stripline_exact(w, b, er):
    """Centered zero-thickness stripline between planes b apart (Cohn): Z0 = 30 pi / sqrt(er) K(k) / K(k'),
    k = sech(pi w / 2b)."""
    from scipy.special import ellipk
    k = 1 / math.cosh(math.pi * w / (2 * b))
    kp = math.sqrt(1 - k * k)
    return 30 * math.pi / math.sqrt(er) * ellipk(k * k) / ellipk(kp * kp)


# --------------------------------------------------------------------------------------------------
# The whole 4-layer stack, for traces on any layer (y = 0 at the bottom face of L4's copper is NOT used; y = 0 is the
# top surface of L4 copper, so L4 copper is [-t_out, 0]).
# --------------------------------------------------------------------------------------------------
def stack_y(stack=STACK):
    """Copper extents (y0, y1) per layer, mm: L4 (B.Cu) on the bottom, L1 (F.Cu) on top."""
    s = stack
    y = {}
    a = s["pp"]
    b = a + s["t_in"]
    c = b + s["core"]
    d = c + s["t_in"]
    e = d + s["pp"]
    y["B.Cu"] = (-s["t_out"], 0.0)
    y["In2.Cu"] = (a, b)                 # the dielectric heights are JLC's: copper-to-copper 0.2104 / 1.065 / 0.2104
    y["In1.Cu"] = (c, d)
    y["F.Cu"] = (e, e + s["t_out"])
    return y


def stack_section(traces, planes, half=None, soldermask=True, stack=STACK, air=2.0):
    """traces: [(name, layer, x_center, width)]; planes: {layer: [(x0, x1), ...]} copper held at 0 V (use
    (-1e9, 1e9) for a full plane). Dielectrics: prepreg / core / prepreg, solder mask on both faces, air outside;
    the box's top and bottom edges are far grounds (air mm away)."""
    s = stack
    Y = stack_y(s)
    xs = [xc for _, _, xc, _ in traces]
    ws = [w for _, _, _, w in traces]
    xmid = 0.5 * (max(xs) + min(xs))
    half = half or max(3.0, 0.5 * (max(xs) - min(xs)) + max(ws) + 2.5)
    x0, x1 = xmid - half, xmid + half
    yb, yt = Y["B.Cu"][0], Y["F.Cu"][1]
    S = Section(x0, x1, yb - s["sm_sub"] - air, yt + s["sm_sub"] + air)
    S.side_bc = "neumann"
    S.add_diel(x0, x1, 0.0, Y["In2.Cu"][1], s["er_pp"])               # prepreg, and the resin between L3's traces
    S.add_diel(x0, x1, Y["In2.Cu"][1], Y["In1.Cu"][0], s["er_core"])
    S.add_diel(x0, x1, Y["In1.Cu"][0], Y["F.Cu"][0], s["er_pp"])
    if soldermask:
        S.add_diel(x0, x1, Y["F.Cu"][0], Y["F.Cu"][0] + s["sm_sub"], s["er_sm"])
        S.add_diel(x0, x1, Y["B.Cu"][1] - s["sm_sub"], Y["B.Cu"][1], s["er_sm"])
        for _, lay, xc, w in traces:
            if lay == "F.Cu":
                S.add_diel(xc - w / 2 - s["sm_trace"], xc + w / 2 + s["sm_trace"], Y["F.Cu"][0],
                           Y["F.Cu"][1] + s["sm_trace"], s["er_sm"])
            if lay == "B.Cu":
                S.add_diel(xc - w / 2 - s["sm_trace"], xc + w / 2 + s["sm_trace"], Y["B.Cu"][0] - s["sm_trace"],
                           Y["B.Cu"][1], s["er_sm"])
    for lay, spans in planes.items():
        y0, y1 = Y[lay]
        for (a, b) in spans:
            a, b = max(a, x0), min(b, x1)
            if b > a:
                S.add_gnd(a, b, y0, y1)
    for name, lay, xc, w in traces:
        y0, y1 = Y[lay]
        S.add_cond(name, xc - w / 2, xc + w / 2, y0, y1)
    return S
