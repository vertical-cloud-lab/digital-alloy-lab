#!/usr/bin/env python3
"""Structural FE check: Wiegmann SSN4161208 stainless box bolted through its welded feet to two
80/20 30-3030 rails of the desktop LPBF.

What it models
--------------
* The tub of the Hubbell Wiegmann SSN4161208 (16 x 12 x 8 in., 304 stainless, 1.88 mm sheet), lying on
  its back, rebuilt as a one-element-thick hexahedral shell (incompatible-mode C3D8I bricks, the same
  element CalculiX expands its S4 shells into): back (the "floor" here), four welded walls, the 32 mm
  inward flange at the top of the walls, the 20 mm raised collar around the opening and its 4 mm top
  return. Dimensions are read off the maker's STEP (solid 5) and snapped to a structured grid
  (collar moved by 1.0 to 1.3 mm, bend radii and the screw holes left out).
* The four welded feet as 3.18 mm pads, X in +-[95.25, 146.05], Y in +-[171.45, 203.2], tied to the back
  over their whole area (shared nodes). The tabs past the end walls carry nothing and are left out.
* The rails as rigid supports with compression-only contact over the two bearing strips each side of
  the 8.13 mm slot (X in [118.35, 129.29] and [137.42, 146.05], mirrored), and, as a sensitivity case,
  as Euler-Bernoulli beams (6063-T6 aluminum, E = 69 GPa, I = 2.79 cm4) on pinned end posts at
  Y = +-275 mm (torsionally rigid).
* The M6 screws (X = +-133.35, Y = +-184.15) as a force on a 6.6/14 mm washer annulus on the inside
  face of the back, reacted by the T-nut in the rail. Tightening is torque controlled: every screw ends
  at the same force F (3, 4, 5 kN; 3.6, 4.8, 6.0 N m at a nut factor K = 0.20). For the leaning cases
  the screws then act as springs (1.5e5 N/mm, screw plus T-nut) from that preload. In-plane, each
  screw holds its pad with a 2e4 N/mm spring (shank and friction).
* The lid (closed cases only) as a 1.88 mm pan, 268.6 x 370.5 mm with a 22.2 mm skirt, tied to the tub
  flange along the hinge (Y = +-165.1 on the X = -133 side) and at the four screw clamps; gasket
  ignored. With the lid open it is not modeled: its weight goes on the hinge line.
* Loads: gravity on the whole box (10.9 kg, the spec-sheet mass, by scaling the steel density), 10 kg
  of contents as 24.5 N on each of the four collar-stud footprints (X = +-92.07, Y = +-142.87).

How it solves
-------------
The stiffness matrix is assembled here (numpy/scipy) and condensed with a sparse LU onto the contact,
washer and screw degrees of freedom; contact is solved exactly on that small system with a
primal-dual active-set method (no penalty), then the full field is recovered for stresses. A linear
case on the same mesh is also run through CalculiX (ccx, C3D8I) as a check of the element and
assembly; the comparison goes in fea.json. Scratch files go to /tmp/box-feet-fea/.

Run (from the repository root):
    python3 -P -E desktop-lpbf/fast-track/shop/box-feet/feet_fea.py [STEP path]
The STEP path (default /tmp/wieg-step/SSN4161208.STEP) is only used to confirm the tub's extents;
the model is built from the numbers above. Options: --no-refine skips the mesh check (a 1.5x coarser
mesh), --fine adds a 1.43x finer mesh to it (about 20 min more), --no-ccx skips the CalculiX check,
--md-only rewrites fea.md from fea.json. Writes out/fea.json, out/fea.md and out/fea-pad-gap.png next to this script.
"""
import json
import math
import os
import subprocess
import sys
import time

import numpy as np
import scipy.linalg as sla
import scipy.sparse as sp
import scipy.sparse.linalg as spla

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SCR = "/tmp/box-feet-fea"
T0 = time.time()


def log(*a):
    print("[%6.1f s]" % (time.time() - T0), *a, flush=True)


# ----------------------------------------------------------------------------------------------
# Geometry, mm, box coordinates (X across the 12 in. width, Y along the 16 in. length, Z up from
# the outer face of the back; the open rim is at Z = 223.55)
# ----------------------------------------------------------------------------------------------
T = 1.88
XO, YO = 152.4, 203.2
XI, YI = XO - T, YO - T
ZF = T
ZFL0, ZFL1 = 201.32, 203.2            # inward flange at the top of the walls
COLX0, COLX1 = 116.47, 118.35         # raised collar (STEP: 117.47-119.35), snapped
COLY0, COLY1 = 169.57, 171.45         # (STEP: 168.27-170.15), snapped
RETX, RETY = 123.5, 175.0             # collar's outward top return (STEP: 123.83, 174.63)
ZC0, ZC1 = 221.67, 223.55
PAD_X = (95.25, 146.05)
PAD_Y = (171.45, 203.2)
ZP = -3.18
SCREW = (133.35, 184.15)
SLOT_H = 8.13 / 2
BEAR_X = ((118.35, SCREW[0] - SLOT_H), (SCREW[0] + SLOT_H, 146.05))
STUD = (92.07, 142.87)
STUD_R = 15.87 / 2
WASH_RI = 3.3
SEAT_H = 25.4                          # collar seat above the inside floor
# lid pan (solid 9)
LID_X = (-133.39, 135.18)
LID_Y = 185.23
LID_Z = (207.23, 229.45)
HINGE_Y = 165.1
CLAMPS = [(0.0, 185.23, "y"), (0.0, -185.23, "y"), (135.18, 117.475, "x"), (135.18, -117.475, "x")]

# materials and loads
E_SS, NU_SS = 193000.0, 0.29
YIELD, LIMIT = 205.0, 140.0
E_AL, I_RAIL = 69000.0, 2.79e4
RAIL_SUP = 275.0
BOX_KG, CONTENT_KG, G = 10.9, 10.0, 9.81
K_BOLT = 1.5e5                         # screw + T-nut, N/mm (leaning cases only)
K_SHEAR = 2.0e4                        # in-plane hold at each screw, N/mm
K_TIE = 1.0e6                          # lid ties, N/mm per node pair and direction
NUT_K = 0.20
PRELOADS = [3000.0, 4000.0, 5000.0]
DELTAS = [0.1, 0.25, 0.5, 1.0]
CLOSE_TOL = 0.010                      # "flat": no point of the bearing area more than 10 um off
R_SEAT = WASH_RO = 7.0                 # "closed": every bearing point under the washer (r <= 7 mm) ...
SEAT_TOL = 0.001                       # ... within 1 um of the rail

# pads in order around the box: 0 (+X,+Y), 1 (+X,-Y), 2 (-X,-Y), 3 (-X,+Y); 0-2 and 1-3 are diagonals
SGN = [(1, 1), (1, -1), (-1, -1), (-1, 1)]


# ----------------------------------------------------------------------------------------------
# Structured hex mesh
# ----------------------------------------------------------------------------------------------
def grid(breaks, hfun):
    b = np.unique(np.round(np.asarray(breaks, float), 4))
    out = [b[0]]
    for a, c in zip(b[:-1], b[1:]):
        h = hfun(0.5 * (a + c))
        n = max(1, int(math.ceil((c - a) / h - 1e-9)))
        out.extend(list(a + (c - a) * np.arange(1, n + 1) / n))
    return np.array(out)


def sym(v):
    v = np.asarray(v, float)
    return np.concatenate([-v[v > 0], v])


def hex_from_mask(xs, ys, zs, mask_fn):
    nx, ny, nz = len(xs), len(ys), len(zs)
    xc, yc, zc = 0.5 * (xs[1:] + xs[:-1]), 0.5 * (ys[1:] + ys[:-1]), 0.5 * (zs[1:] + zs[:-1])
    XC, YC, ZC = np.meshgrid(xc, yc, zc, indexing="ij")
    tag = mask_fn(XC, YC, ZC)            # -1 = empty
    I, J, K = np.nonzero(tag >= 0)
    tags = tag[I, J, K]

    def nid(i, j, k):
        return i + nx * (j + ny * k)
    conn = np.stack([nid(I, J, K), nid(I + 1, J, K), nid(I + 1, J + 1, K), nid(I, J + 1, K),
                     nid(I, J, K + 1), nid(I + 1, J, K + 1), nid(I + 1, J + 1, K + 1), nid(I, J + 1, K + 1)], 1)
    used, inv = np.unique(conn, return_inverse=True)
    conn = inv.reshape(conn.shape)
    k_, r = np.divmod(used, nx * ny)
    j_, i_ = np.divmod(r, nx)
    nodes = np.stack([xs[i_], ys[j_], zs[k_]], 1)
    return nodes, conn, tags


def build_tub(hc=6.0, hf=2.5, hz=8.0):
    xb = sym([0, STUD[0], PAD_X[0], COLX0, COLX1, RETX, SCREW[0] - WASH_RO, BEAR_X[0][1], SCREW[0],
              BEAR_X[1][0], SCREW[0] + WASH_RO, PAD_X[1], XI, XO])
    yb = sym([0, STUD[1], COLY0, COLY1, RETY, SCREW[1] - WASH_RO, SCREW[1] - WASH_RI, SCREW[1],
              SCREW[1] + WASH_RI, SCREW[1] + WASH_RO, YI, YO])
    zb = [ZP, 0, ZF, 20.0, ZFL0, ZFL1, ZC0, ZC1]
    xs = grid(xb, lambda x: hf if abs(x) > 90 else hc)
    ys = grid(yb, lambda y: hf if abs(y) > 165 else (0.66 * hc if abs(y) > 135 else hc))
    zs = grid(zb, lambda z: 0.5 * hf if z < 0 else (3.0 * hz / 8 if z < 20 else (hz if z < ZFL0 else 4.7)))

    def mask(X, Y, Z):
        ax, ay = np.abs(X), np.abs(Y)
        tag = -np.ones(X.shape, int)
        inner_col = (ax < COLX0) & (ay < COLY0)
        floor = (Z > 0) & (Z < ZF)
        wall = (Z > 0) & (Z < ZFL1) & ((ax > XI) | (ay > YI))
        flange = (Z > ZFL0) & (Z < ZFL1) & ~inner_col
        collar = (Z > ZFL0) & (Z < ZC1) & (ax < COLX1) & (ay < COLY1) & ~inner_col
        ret = (Z > ZC0) & (Z < ZC1) & (ax < RETX) & (ay < RETY) & ~inner_col
        tag[floor | wall | flange | collar | ret] = 0
        pad = (Z < 0) & (ax > PAD_X[0]) & (ax < PAD_X[1]) & (ay > PAD_Y[0]) & (ay < PAD_Y[1])
        tag[pad] = 1
        return tag
    return hex_from_mask(xs, ys, zs, mask)


def build_lid(h=7.0):
    xb = [LID_X[0], LID_X[0] + T, -HINGE_Y * 0, LID_X[1] - T, LID_X[1]]
    yb = [-LID_Y, -LID_Y + T, -117.475, 0.0, 117.475, LID_Y - T, LID_Y]
    zb = [LID_Z[0], LID_Z[1] - T, LID_Z[1]]
    xs = grid(xb, lambda x: h)
    ys = grid(yb, lambda y: h)
    zs = grid(zb, lambda z: 5.0)

    def mask(X, Y, Z):
        tag = -np.ones(X.shape, int)
        top = Z > LID_Z[1] - T
        skirt = (X < LID_X[0] + T) | (X > LID_X[1] - T) | (np.abs(Y) > LID_Y - T)
        tag[top | skirt] = 2
        return tag
    return hex_from_mask(xs, ys, zs, mask)


# ----------------------------------------------------------------------------------------------
# C3D8I element (Wilson-Taylor incompatible modes), vectorized
# ----------------------------------------------------------------------------------------------
NAT = np.array([[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1],
                [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], float)


def dN_nat(xi):
    s = NAT
    d = np.empty((8, 3))
    d[:, 0] = s[:, 0] * (1 + s[:, 1] * xi[1]) * (1 + s[:, 2] * xi[2]) / 8
    d[:, 1] = s[:, 1] * (1 + s[:, 0] * xi[0]) * (1 + s[:, 2] * xi[2]) / 8
    d[:, 2] = s[:, 2] * (1 + s[:, 0] * xi[0]) * (1 + s[:, 1] * xi[1]) / 8
    return d


def bmat(dNx):
    E, n, _ = dNx.shape
    B = np.zeros((E, 6, 3 * n))
    B[:, 0, 0::3] = dNx[:, :, 0]
    B[:, 1, 1::3] = dNx[:, :, 1]
    B[:, 2, 2::3] = dNx[:, :, 2]
    B[:, 3, 0::3] = dNx[:, :, 1]
    B[:, 3, 1::3] = dNx[:, :, 0]
    B[:, 4, 1::3] = dNx[:, :, 2]
    B[:, 4, 2::3] = dNx[:, :, 1]
    B[:, 5, 0::3] = dNx[:, :, 2]
    B[:, 5, 2::3] = dNx[:, :, 0]
    return B


def dmat(E, nu):
    lam = E * nu / ((1 + nu) * (1 - 2 * nu))
    mu = E / (2 * (1 + nu))
    D = np.zeros((6, 6))
    D[:3, :3] = lam
    D[np.arange(3), np.arange(3)] += 2 * mu
    D[3, 3] = D[4, 4] = D[5, 5] = mu
    return D


def _point_B(Xe, xi, J0inv, detJ0):
    dn = dN_nat(xi)
    J = np.einsum("ni,enj->eij", dn, Xe)
    detJ = np.linalg.det(J)
    Jinv = np.linalg.inv(J)
    dNx = np.einsum("eij,nj->eni", Jinv, dn)
    dP = np.diag([-2 * xi[0], -2 * xi[1], -2 * xi[2]])            # mode k, natural derivative j
    dPx = np.einsum("eij,kj->eki", J0inv, dP) * (detJ0 / detJ)[:, None, None]
    return bmat(dNx), bmat(dPx), detJ


def element_matrices(Xe, D):
    """Return condensed stiffness (E,24,24) and corner stress operator (E,8,6,24), float32."""
    E = Xe.shape[0]
    J0 = np.einsum("ni,enj->eij", dN_nat(np.zeros(3)), Xe)
    J0inv, detJ0 = np.linalg.inv(J0), np.linalg.det(J0)
    Kuu = np.zeros((E, 24, 24))
    Kua = np.zeros((E, 24, 9))
    Kaa = np.zeros((E, 9, 9))
    g = 1 / math.sqrt(3)
    for xi in NAT * g:
        Bu, Ba, detJ = _point_B(Xe, xi, J0inv, detJ0)
        if (detJ <= 0).any():
            raise RuntimeError("negative Jacobian")
        DBu = np.einsum("kl,elj->ekj", D, Bu)
        DBa = np.einsum("kl,elj->ekj", D, Ba)
        Kuu += np.einsum("eki,ekj->eij", Bu, DBu) * detJ[:, None, None]
        Kua += np.einsum("eki,ekj->eij", Bu, DBa) * detJ[:, None, None]
        Kaa += np.einsum("eki,ekj->eij", Ba, DBa) * detJ[:, None, None]
    A = np.linalg.solve(Kaa, np.transpose(Kua, (0, 2, 1)))        # Kaa^-1 Kau (E,9,24)
    Ke = Kuu - np.einsum("eij,ejk->eik", Kua, A)
    Ke = 0.5 * (Ke + np.transpose(Ke, (0, 2, 1)))
    S = np.zeros((E, 8, 6, 24), np.float32)
    for c, xi in enumerate(NAT):
        Bu, Ba, _ = _point_B(Xe, xi, J0inv, detJ0)
        S[:, c] = np.einsum("kl,elj->ekj", D, Bu - np.einsum("eki,eij->ekj", Ba, A))
    vol = np.abs(detJ0) * 8.0
    return Ke, S, vol


def von_mises(s):
    sx, sy, sz, txy, tyz, tzx = [s[..., i] for i in range(6)]
    return np.sqrt(0.5 * ((sx - sy) ** 2 + (sy - sz) ** 2 + (sz - sx) ** 2) + 3 * (txy ** 2 + tyz ** 2 + tzx ** 2))


# ----------------------------------------------------------------------------------------------
# Model
# ----------------------------------------------------------------------------------------------
class Model:
    def __init__(self, lid, hc=6.0, hf=2.5, hz=8.0, name=""):
        self.name = name
        self.lid = lid
        n_t, c_t, tg_t = build_tub(hc, hf, hz)
        nodes, conn, tags = n_t, c_t, tg_t
        self.n_tub = len(n_t)
        if lid:
            n_l, c_l, tg_l = build_lid()
            conn = np.vstack([c_t, c_l + len(n_t)])
            nodes = np.vstack([n_t, n_l])
            tags = np.concatenate([tg_t, tg_l])
        self.nodes, self.conn, self.tags = nodes, conn, tags
        self.nn = len(nodes)
        self.ndof = 3 * self.nn
        log(f"{name}: {len(conn)} elements, {self.nn} nodes, {self.ndof} dof")
        D = dmat(E_SS, NU_SS)
        Ke, self.S, self.vol = element_matrices(nodes[conn], D)
        dofs = (3 * conn[:, :, None] + np.arange(3)).reshape(-1, 24)
        self.edofs = dofs
        rows = np.repeat(dofs, 24, axis=1).ravel()
        cols = np.tile(dofs, (1, 24)).ravel()
        K = sp.coo_matrix((Ke.ravel(), (rows, cols)), shape=(self.ndof, self.ndof)).tocsr()
        del Ke, rows, cols
        self.find_sets()
        if lid:
            K = K + self.lid_ties()
        self.K = K
        self.mass_and_loads()

    # ---- node sets --------------------------------------------------------------------------
    def find_sets(self):
        x, y, z = self.nodes[:, 0], self.nodes[:, 1], self.nodes[:, 2]
        tub = np.arange(self.nn) < self.n_tub
        tol = 1e-3
        self.contact = []      # per pad: node ids on the pad underside in the bearing strips
        self.washer = []       # per pad: (node ids, weights) on the inside face of the back
        self.center = []       # per pad: node ids on the screw axis (pad bottom, interface, inside face)
        self.seat = []         # per stud: (node ids, weights)
        self.near = []         # per pad: mask of its contact nodes within R_SEAT of the screw axis
        top_area = self.face_area_top()
        for p, (sx, sy) in enumerate(SGN):
            ax, ay = sx * x, sy * y
            inb = ((ax >= BEAR_X[0][0] - tol) & (ax <= BEAR_X[0][1] + tol)) | \
                  ((ax >= BEAR_X[1][0] - tol) & (ax <= BEAR_X[1][1] + tol))
            sel = tub & (np.abs(z - ZP) < tol) & inb & (ay >= PAD_Y[0] - tol) & (ay <= PAD_Y[1] + tol)
            self.contact.append(np.nonzero(sel)[0])
            r = np.hypot(ax - SCREW[0], ay - SCREW[1])
            self.near.append(r[self.contact[-1]] <= R_SEAT + tol)
            w_sel = tub & (np.abs(z - ZF) < tol) & (r >= WASH_RI - 0.05) & (r <= WASH_RO + 0.05)
            ids = np.nonzero(w_sel)[0]
            w = top_area[ids]
            self.washer.append((ids, w / w.sum()))
            c_sel = tub & (r < tol) & ((np.abs(z - ZP) < tol) | (np.abs(z) < tol) | (np.abs(z - ZF) < tol))
            self.center.append(np.nonzero(c_sel)[0])
            rs = np.hypot(ax - STUD[0], ay - STUD[1])
            s_sel = tub & (np.abs(z - ZF) < tol) & (rs <= STUD_R + 0.05)
            ids = np.nonzero(s_sel)[0]
            w = top_area[ids]
            self.seat.append((ids, w / w.sum()))
        fl = tub & (np.abs(z - ZF) < tol) & (np.abs(x) < XI - 0.01) & (np.abs(y) < YI - 0.01)
        self.floor_top = np.nonzero(fl)[0]
        for p in range(4):
            assert len(self.contact[p]) > 20 and len(self.washer[p][0]) >= 8 and len(self.center[p]) == 3, \
                (p, len(self.contact[p]), len(self.washer[p][0]), len(self.center[p]))

    def face_area_top(self):
        """Tributary area of each node on upward faces of floor elements (face nodes 4-7)."""
        area = np.zeros(self.nn)
        floor = np.nonzero((self.tags == 0))[0]
        c = self.conn[floor]
        zb = self.nodes[c[:, 0], 2]
        zt = self.nodes[c[:, 4], 2]
        f = floor[(np.abs(zb) < 1e-6) & (np.abs(zt - ZF) < 1e-6)]
        c = self.conn[f]
        p = self.nodes[c[:, 4:8]]
        a = np.abs((p[:, 2, 0] - p[:, 0, 0]) * (p[:, 2, 1] - p[:, 0, 1]))
        for k in range(4, 8):
            np.add.at(area, c[:, k], a / 4)
        return area

    def nearest_tub(self, pts, zlevel):
        ids = np.nonzero((np.arange(self.nn) < self.n_tub) & (np.abs(self.nodes[:, 2] - zlevel) < 1e-3))[0]
        P = self.nodes[ids, :2]
        out = []
        for q in pts:
            out.append(ids[np.argmin(((P - q[:2]) ** 2).sum(1))])
        return np.array(out)

    def lid_ties(self):
        x, y, z = self.nodes[:, 0], self.nodes[:, 1], self.nodes[:, 2]
        lid = np.arange(self.nn) >= self.n_tub
        bot = lid & (np.abs(z - LID_Z[0]) < 1e-3)
        pairs = []
        hinge = np.nonzero(bot & (np.abs(x - LID_X[0]) < 1e-3) & (np.abs(y) <= HINGE_Y + 1e-3))[0]
        pairs.append(("hinge", hinge))
        for cx, cy, side in CLAMPS:
            if side == "y":
                sel = bot & (np.abs(y - cy) < 1e-3) & (np.abs(x - cx) <= 10.5)
            else:
                sel = bot & (np.abs(x - cx) < 1e-3) & (np.abs(y - cy) <= 10.5)
            pairs.append(("clamp", np.nonzero(sel)[0]))
        rows, cols, vals = [], [], []
        self.tie_info = []
        for kind, a in pairs:
            b = self.nearest_tub(self.nodes[a], ZFL1)
            self.tie_info.append((kind, len(a)))
            for na, nb in zip(a, b):
                for d in range(3):
                    ia, ib = 3 * na + d, 3 * nb + d
                    rows += [ia, ib, ia, ib]
                    cols += [ia, ib, ib, ia]
                    vals += [K_TIE, K_TIE, -K_TIE, -K_TIE]
        self.hinge_nodes = hinge
        return sp.coo_matrix((vals, (rows, cols)), shape=(self.ndof, self.ndof)).tocsr()

    def mass_and_loads(self):
        tub_v = self.vol[self.tags <= 1].sum()
        lid_v = self.vol[self.tags == 2].sum()
        if not self.lid:
            nl = build_lid()
            Xe = nl[0][nl[1]]
            J0 = np.einsum("ni,enj->eij", dN_nat(np.zeros(3)), Xe)
            lid_v = (np.abs(np.linalg.det(J0)) * 8).sum()
        self.rho_scale = BOX_KG / ((tub_v + lid_v) * 7.93e-6)
        rho = BOX_KG / (tub_v + lid_v)                  # kg/mm3, effective
        self.lid_mass = rho * lid_v
        fg = np.zeros(self.ndof)
        w_el = rho * self.vol * G                        # N per element
        np.add.at(fg, 3 * self.conn.ravel() + 2, -np.repeat(w_el / 8, 8))
        if not self.lid:                                 # open lid: its weight on the hinge line
            ids = self.nearest_tub(np.array([[-146.0, yy] for yy in np.linspace(-HINGE_Y, HINGE_Y, 34)]), ZFL1)
            np.add.at(fg, 3 * ids + 2, -self.lid_mass * G / len(ids))
        self.f_grav = fg
        fc = np.zeros(self.ndof)
        for ids, w in self.seat:
            np.add.at(fc, 3 * ids + 2, -CONTENT_KG * G / 4 * w)
        self.f_cont = fc
        self.mass_model = float(rho * (tub_v + lid_v))

    # ---- condensation -----------------------------------------------------------------------
    def condense(self):
        t = time.time()
        I = []
        self.c_slices = []
        for p in range(4):
            s = len(I)
            I += list(3 * self.contact[p] + 2)
            self.c_slices.append((s, len(I)))
        self.w_slices = []
        for p in range(4):
            s = len(I)
            I += list(3 * self.washer[p][0] + 2)
            self.w_slices.append((s, len(I)))
        self.s_slices = []
        for p in range(4):
            s = len(I)
            for n in self.center[p]:
                I += [3 * n, 3 * n + 1]
            self.s_slices.append((s, len(I)))
        I = np.array(I)
        assert len(np.unique(I)) == len(I)
        mask = np.ones(self.ndof, bool)
        mask[I] = False
        O = np.nonzero(mask)[0]
        self.I, self.O = I, O
        key = "%s_%d_%d_%d" % (self.name.replace(" ", "_").replace(",", ""), self.ndof, len(I), int(self.lid))
        cache = os.path.join(SCR, "schur_" + key + ".npz")
        K = self.K.tocsr()
        KOO = K[O][:, O].tocsc()
        self.KIO = K[I][:, O].tocsr()
        KII = K[I][:, I].toarray()
        self.lu = spla.splu(KOO, permc_spec="MMD_AT_PLUS_A", diag_pivot_thresh=0.0,
                            options=dict(SymmetricMode=True))
        log(f"{self.name}: LU of {len(O)} dof in {time.time() - t:.1f} s")
        if os.path.exists(cache) and np.array_equal(np.load(cache)["I"], I):
            S = np.load(cache)["S"]
        else:
            KOI = self.KIO.T.tocsc()
            S = KII.copy()
            nb = 150
            for s in range(0, len(I), nb):
                Y = self.lu.solve(KOI[:, s:s + nb].toarray())
                S[:, s:s + nb] -= self.KIO @ Y
            np.savez(cache, S=S, I=I)
        self.Ks = 0.5 * (S + S.T)
        # in-plane screw springs
        for p in range(4):
            a, b = self.s_slices[p]
            idx = np.arange(a, b)
            self.Ks[idx, idx] += K_SHEAR / 3
        self.nI = len(I)
        log(f"{self.name}: condensed to {len(I)} dof in {time.time() - t:.1f} s")

    def cond_load(self, f):
        return f[self.I] - self.KIO @ self.lu.solve(f[self.O])

    def recover(self, f, uI):
        u = np.zeros(self.ndof)
        u[self.I] = uI
        u[self.O] = self.lu.solve(f[self.O] - self.KIO.T @ uI)
        return u

    def washer_vec(self, p):
        v = np.zeros(self.nI)
        a, b = self.w_slices[p]
        v[a:b] = self.washer[p][1]
        return v


# ----------------------------------------------------------------------------------------------
# Rails as beams (sensitivity)
# ----------------------------------------------------------------------------------------------
class Rails:
    """Two simply supported Euler-Bernoulli beams along Y (pins at +-RAIL_SUP), torsionally rigid.
    Nodes at every Y used by contact nodes or screws; DOFs (w, theta) per node, pins removed."""

    def __init__(self, m):
        self.rails = []
        nd = 0
        for side in (1, -1):
            pads = [p for p in range(4) if SGN[p][0] == side]
            ys = [-RAIL_SUP, RAIL_SUP]
            for p in pads:
                ys += list(m.nodes[m.contact[p], 1])
                ys.append(SGN[p][1] * SCREW[1])
            ys = np.unique(np.round(ys, 4))
            self.rails.append(dict(side=side, ys=ys, off=nd))
            nd += 2 * len(ys)
        self.nd = nd
        K = np.zeros((nd, nd))
        EI = E_AL * I_RAIL
        for r in self.rails:
            ys, off = r["ys"], r["off"]
            for i in range(len(ys) - 1):
                L = ys[i + 1] - ys[i]
                k = EI / L ** 3 * np.array([[12, 6 * L, -12, 6 * L], [6 * L, 4 * L * L, -6 * L, 2 * L * L],
                                            [-12, -6 * L, 12, -6 * L], [6 * L, 2 * L * L, -6 * L, 4 * L * L]])
                d = off + np.array([2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 3])
                K[np.ix_(d, d)] += k
        self.K = K
        self.fixed = []
        for r in self.rails:
            for yy in (-RAIL_SUP, RAIL_SUP):
                i = int(np.argmin(np.abs(r["ys"] - yy)))
                self.fixed.append(r["off"] + 2 * i)
        for d in self.fixed:
            self.K[d, :] = 0
            self.K[:, d] = 0
            self.K[d, d] = 1.0

    def wdof(self, x, y):
        r = self.rails[0] if x > 0 else self.rails[1]
        i = int(np.argmin(np.abs(r["ys"] - y)))
        assert abs(r["ys"][i] - y) < 1e-3
        return r["off"] + 2 * i


# ----------------------------------------------------------------------------------------------
# Contact solve
# ----------------------------------------------------------------------------------------------
def pdas(Kc, f, B, g0, A0=None, maxit=80):
    n, m = Kc.shape[0], len(g0)
    A = np.ones(m, bool) if A0 is None else A0.copy()
    scale = max(1.0, np.abs(f).max())
    hist = []
    for it in range(maxit):
        idx = np.nonzero(A)[0]
        BA = B[idx]
        M = np.zeros((n + len(idx), n + len(idx)))
        M[:n, :n] = Kc
        M[:n, n:] = -BA.T
        M[n:, :n] = BA
        rhs = np.concatenate([f, -g0[idx]])
        sol = np.linalg.solve(M, rhs)
        x = sol[:n]
        lam = np.zeros(m)
        lam[idx] = sol[n:]
        g = B @ x + g0
        Anew = np.where(A, lam > 1e-9 * scale, g < -1e-9)
        key = Anew.tobytes()
        if (Anew == A).all():
            return x, lam, g, A, it + 1
        if key in hist:            # cycling guard: keep the union
            Anew = Anew | A
        hist.append(key)
        A = Anew
    raise RuntimeError("contact did not converge")


def solve_case(m, F, delta=0.0, raised=0, rails=None, extra=None, bolt_spring=None, A0=None):
    """F: list of 4 screw forces (N). delta: initial gap under pad `raised`.
    rails: None (rigid) or Rails. extra: full-size load vector added to gravity + contents.
    bolt_spring: None for torque control, or dict(F1=[...], ubar1=[...]) for screws as springs."""
    f_full = m.f_grav + m.f_cont + (extra if extra is not None else 0)
    fI = m.cond_load(f_full)
    Kc = m.Ks.copy()
    if bolt_spring is None:
        for p in range(4):
            fI -= F[p] * m.washer_vec(p)
    else:
        for p in range(4):
            w = m.washer_vec(p)
            Kc += K_BOLT * np.outer(w, w)
            fI -= (bolt_spring["F1"][p] - K_BOLT * bolt_spring["ubar1"][p]) * w
    nr = 0 if rails is None else rails.nd
    n = m.nI + nr
    if nr:
        Kfull = np.zeros((n, n))
        Kfull[:m.nI, :m.nI] = Kc
        Kfull[m.nI:, m.nI:] = rails.K
        f = np.zeros(n)
        f[:m.nI] = fI
        for p in range(4):        # T-nut pulls the rail up by the screw force
            f[m.nI + rails.wdof(SGN[p][0] * SCREW[0], SGN[p][1] * SCREW[1])] += F[p]
        Kc = Kfull
        fI = f
    rows = []
    g0 = []
    for p in range(4):
        a, b = m.c_slices[p]
        for k, j in enumerate(range(a, b)):
            row = np.zeros(n)
            row[j] = 1.0
            if nr:
                nid = m.contact[p][k]
                row[m.nI + rails.wdof(m.nodes[nid, 0], m.nodes[nid, 1])] = -1.0
            rows.append(row)
            g0.append(delta if p == raised else 0.0)
    B = np.array(rows)
    g0 = np.array(g0)
    x, lam, g, A, its = pdas(Kc, fI, B, g0, A0)
    uI = x[:m.nI]
    u = m.recover(f_full + bolt_full(m, F, bolt_spring, uI), uI)
    res = dict(u=u, uI=uI, lam=lam, gap=g, active=A, its=its, x=x)
    res["F"] = list(F) if bolt_spring is None else [
        bolt_spring["F1"][p] + K_BOLT * (m.washer_vec(p) @ uI - bolt_spring["ubar1"][p]) for p in range(4)]
    return res


def bolt_full(m, F, bolt_spring, uI):
    f = np.zeros(m.ndof)
    for p in range(4):
        ids, w = m.washer[p]
        if bolt_spring is None:
            Fp = F[p]
        else:
            Fp = bolt_spring["F1"][p] + K_BOLT * (m.washer_vec(p) @ uI - bolt_spring["ubar1"][p])
        np.add.at(f, 3 * ids + 2, -Fp * w)
    return f


# ----------------------------------------------------------------------------------------------
# Post-processing
# ----------------------------------------------------------------------------------------------
def plane_fit(xy, z):
    A = np.c_[np.ones(len(z)), xy]
    c, *_ = np.linalg.lstsq(A, z, rcond=None)
    return z - A @ c, c


def post(m, res, raised=0):
    u, lam, g = res["u"], res["lam"], res["gap"]
    out = {}
    pads = []
    for p in range(4):
        a, b = m.c_slices[p]
        pads.append(dict(contact_N=float(lam[a:b].sum()), n_contact=int(res["active"][a:b].sum()),
                         n_nodes=int(b - a), max_gap_mm=float(max(0.0, g[a:b].max())),
                         min_gap_mm=float(g[a:b].min())))
    out["pads"] = pads
    out["screw_N"] = [float(v) for v in res["F"]]
    shear = []
    for p in range(4):
        a, b = m.s_slices[p]
        uu = res["uI"][a:b].reshape(-1, 2)
        shear.append(float(np.hypot(*(K_SHEAR / 3 * uu.sum(0)))))
    out["screw_shear_N"] = shear
    seat_z, seat_xy, seat_tilt = [], [], []
    for p, (ids, w) in enumerate(m.seat):
        seat_z.append(float(w @ u[3 * ids + 2]))
        seat_xy.append([SGN[p][0] * STUD[0], SGN[p][1] * STUD[1]])
        _, c = plane_fit(m.nodes[ids, :2], u[3 * ids + 2])
        seat_tilt.append(float(math.hypot(c[1], c[2])))
    seat_z = np.array(seat_z)
    r, _ = plane_fit(np.array(seat_xy), seat_z)
    out["seat_dz_um"] = [float(1e3 * v) for v in seat_z]
    out["seat_plane_residual_um"] = float(1e3 * np.abs(r).max())
    out["seat_fourth_point_um"] = float(1e3 * 4 * np.abs(r).max())
    out["seat_max_dz_um"] = float(1e3 * np.abs(seat_z).max())
    out["seat_spread_um"] = float(1e3 * (seat_z.max() - seat_z.min()))
    out["seat_tilt_mrad_max"] = float(1e3 * max(seat_tilt))
    out["seat_top_lateral_um_max"] = float(1e3 * max(seat_tilt) * SEAT_H)
    fz = u[3 * m.floor_top + 2]
    rf, _ = plane_fit(m.nodes[m.floor_top, :2], fz)
    out["floor_flatness_pv_um"] = float(1e3 * (rf.max() - rf.min()))
    # washer seating
    wash = []
    for p in range(4):
        ids, w = m.washer[p]
        zz = u[3 * ids + 2]
        rr, c = plane_fit(m.nodes[ids, :2], zz)
        slope = math.hypot(c[1], c[2])
        wash.append(dict(slope_mrad=float(1e3 * slope), wedge_over_14mm_um=float(1e3 * slope * 14.0),
                         out_of_flat_um=float(1e3 * (rr.max() - rr.min()))))
    out["washer"] = wash
    # stresses
    ue = u[m.edofs].astype(np.float32)
    s = np.einsum("ecij,ej->eci", m.S, ue)
    vm = von_mises(s).max(1)
    for name, sel in (("tub", m.tags == 0), ("feet", m.tags == 1), ("lid", m.tags == 2)):
        if sel.any():
            e = np.nonzero(sel)[0][np.argmax(vm[sel])]
            out[f"max_vm_{name}_MPa"] = float(vm[e])
            out[f"max_vm_{name}_at"] = [round(float(v), 1) for v in m.nodes[m.conn[e]].mean(0)]
    # same, away from the clamped zone under each screw head (r > 10 mm) and the lid ties
    far = np.ones(len(vm), bool)
    cen = m.nodes[m.conn].mean(1)
    for p in range(4):
        far &= np.hypot(cen[:, 0] - SGN[p][0] * SCREW[0], cen[:, 1] - SGN[p][1] * SCREW[1]) > 10
    away = np.ones(len(vm), bool)
    for p in range(4):
        ax, ay = SGN[p][0] * cen[:, 0], SGN[p][1] * cen[:, 1]
        away &= ~((ax > PAD_X[0] - 10) & (ax < XO + 1) & (ay > PAD_Y[0] - 10) & (ay < YO + 1))
    sel = (m.tags == 0) & away
    e = np.nonzero(sel)[0][np.argmax(vm[sel])]
    out["max_vm_tub_away_from_feet_MPa"] = float(vm[e])
    out["max_vm_tub_away_from_feet_at"] = [round(float(v), 1) for v in cen[e]]
    out["pad_A_corner_dz_um"] = float(1e3 * u[3 * m.washer[raised][0] + 2].mean())
    out["contact_iterations"] = int(res["its"])
    res["vm"] = vm
    return out


def ccx_check(m):
    """Linear check of the element and assembly against CalculiX: pads 1-3 held down on their bearing
    strips, pad 0 free, 1 kN on pad 0's washer, gravity off."""
    os.makedirs(SCR, exist_ok=True)
    fix_z = np.concatenate([m.contact[p] for p in (1, 2, 3)])
    c1, c2 = m.center[1][0], m.center[2][0]
    load = np.zeros(m.ndof)
    ids, w = m.washer[0]
    np.add.at(load, 3 * ids + 2, -1000.0 * w)
    # own solve
    fixed = np.concatenate([3 * fix_z + 2, [3 * c1, 3 * c1 + 1, 3 * c2]])
    free = np.setdiff1d(np.arange(m.ndof), fixed)
    K = m.K.tocsr()
    lu = spla.splu(K[free][:, free].tocsc(), permc_spec="MMD_AT_PLUS_A", diag_pivot_thresh=0.0,
                   options=dict(SymmetricMode=True))
    u = np.zeros(m.ndof)
    u[free] = lu.solve(load[free])
    probe = np.concatenate([ids, m.seat[0][0], m.seat[2][0], m.contact[0]])
    own = u[3 * probe + 2]
    # ccx
    inp = os.path.join(SCR, "ccx_check.inp")
    with open(inp, "w") as fh:
        fh.write("*NODE, NSET=NALL\n")
        for i, p in enumerate(m.nodes):
            fh.write(f"{i + 1},{p[0]:.6f},{p[1]:.6f},{p[2]:.6f}\n")
        fh.write("*ELEMENT, TYPE=C3D8I, ELSET=EALL\n")
        for e, c in enumerate(m.conn):
            fh.write(f"{e + 1}," + ",".join(str(v + 1) for v in c) + "\n")
        fh.write("*NSET, NSET=FIXZ\n")
        for i in fix_z:
            fh.write(f"{i + 1}\n")
        fh.write("*NSET, NSET=PROBE\n")
        for i in np.unique(probe):
            fh.write(f"{i + 1}\n")
        fh.write(f"*MATERIAL, NAME=SS304\n*ELASTIC\n{E_SS},{NU_SS}\n*SOLID SECTION, ELSET=EALL, MATERIAL=SS304\n")
        fh.write(f"*BOUNDARY\nFIXZ,3,3\n{c1 + 1},1,2\n{c2 + 1},1,1\n")
        fh.write("*STEP\n*STATIC\n*CLOAD\n")
        for n_, ww in zip(ids, w):
            fh.write(f"{n_ + 1},3,{-1000.0 * ww:.9e}\n")
        fh.write("*NODE PRINT, NSET=PROBE\nU\n*END STEP\n")
    t = time.time()
    r = subprocess.run(["ccx", "-i", "ccx_check"], cwd=SCR, capture_output=True, text=True, timeout=1500,
                       env=dict(os.environ, OMP_NUM_THREADS="4"))
    dat = os.path.join(SCR, "ccx_check.dat")
    uz = {}
    if os.path.exists(dat):
        for line in open(dat):
            parts = line.split()
            if len(parts) == 4:
                try:
                    uz[int(parts[0]) - 1] = float(parts[3])
                except ValueError:
                    pass
    if not uz:
        return dict(ok=False, note="ccx produced no displacements", stderr=r.stdout[-500:] + r.stderr[-500:])
    ccx = np.array([uz[i] for i in probe])
    sel = np.abs(own) > 0.05 * np.abs(own).max()
    rel = np.abs(own[sel] - ccx[sel]) / np.abs(ccx[sel])
    return dict(ok=True, ccx_seconds=round(time.time() - t, 1),
                washer_uz_own_mm=float(own[:len(ids)].mean()), washer_uz_ccx_mm=float(ccx[:len(ids)].mean()),
                max_rel_diff=float(rel.max()), mean_rel_diff=float(rel.mean()), n_probe=int(sel.sum()))


# ----------------------------------------------------------------------------------------------
# Cases
# ----------------------------------------------------------------------------------------------
def touched(m, res, p):
    a, b = m.c_slices[p]
    return bool(res["active"][a:b].any())


def closed(m, res, p):
    a, b = m.c_slices[p]
    return bool(res["gap"][a:b][m.near[p]].max() <= SEAT_TOL)


def flat(m, res, p):
    a, b = m.c_slices[p]
    return bool(res["gap"][a:b].max() <= CLOSE_TOL)


def find_force(m, delta, crit, raised=0, rails=None, f_hi=4000.0, rtol=0.02):
    """Smallest equal screw force F (all four screws) that meets crit (touched/closed) at pad `raised`."""
    lo, hi = 0.0, f_hi
    A0 = None
    while True:
        r = solve_case(m, [hi] * 4, delta, raised, rails, A0=A0)
        if crit(m, r, raised):
            break
        lo, hi = hi, hi * 2
        if hi > 2.6e5:
            return float("inf")
    while hi - lo > rtol * hi:
        mid = 0.5 * (lo + hi)
        r = solve_case(m, [mid] * 4, delta, raised, rails, A0=A0)
        A0 = r["active"]
        if crit(m, r, raised):
            hi = mid
        else:
            lo = mid
    return float(hi)


def lid_edge_load(m, total, direction, zlevel, half_len=50.0):
    x, y, z = m.nodes[:, 0], m.nodes[:, 1], m.nodes[:, 2]
    lid = np.arange(m.nn) >= m.n_tub
    zs = np.unique(np.round(z[lid & (np.abs(x - LID_X[1]) < 1e-3)], 4))
    zl = zs[np.argmin(np.abs(zs - zlevel))]
    ids = np.nonzero(lid & (np.abs(x - LID_X[1]) < 1e-3) & (np.abs(z - zl) < 1e-3) & (np.abs(y) <= half_len))[0]
    f = np.zeros(m.ndof)
    f[3 * ids + direction] += total / len(ids)
    return f, float(zl), len(ids)


def hinge_push_load(m, push=200.0, height=264.0):
    """Open lid pushed backward (-X) at its top edge: the hinge passes the push and its moment to the
    flange as a horizontal line load and a vertical couple across the 24 mm hinge leaf."""
    pin_z = 208.3
    M = push * (height + pin_z - ZFL1)
    f = np.zeros(m.ndof)
    yy = np.linspace(-HINGE_Y, HINGE_Y, 34)
    outer = m.nearest_tub(np.array([[-146.0, v] for v in yy]), ZFL1)
    inner = m.nearest_tub(np.array([[-122.0, v] for v in yy]), ZFL1)
    arm = float(np.mean(m.nodes[inner, 0] - m.nodes[outer, 0]))
    np.add.at(f, 3 * outer, -push / len(outer))
    np.add.at(f, 3 * outer + 2, -M / arm / len(outer))
    np.add.at(f, 3 * inner + 2, +M / arm / len(inner))
    return f, M


def slim(o):
    keep = dict(o)
    return keep


def run_case2(m, rails=None, deltas=DELTAS, preloads=PRELOADS, raised=0, label=""):
    rows = []
    for d in deltas:
        row = dict(delta_mm=d, raised_pad=raised)
        row["F_touch_N"] = find_force(m, d, touched, raised, rails)
        row["F_close_N"] = find_force(m, d, closed, raised, rails, f_hi=max(1000.0, row["F_touch_N"]))
        row["k_touch_N_per_mm"] = row["F_touch_N"] / d
        row["k_close_N_per_mm"] = row["F_close_N"] / d
        row["at_preload"] = {}
        for F in preloads:
            r = solve_case(m, [F] * 4, d, raised, rails)
            o = post(m, r, raised)
            o["gap_closed"] = closed(m, r, raised)
            o["pad_touched"] = touched(m, r, raised)
            o["pad_flat_within_10um"] = flat(m, r, raised)
            a_, b_ = m.c_slices[raised]
            o["pad_gap_under_washer_um"] = float(1e3 * max(0.0, r["gap"][a_:b_][m.near[raised]].max()))
            row["at_preload"][str(int(F))] = o
        log(f"case 2 {label} delta {d}: F_touch {row['F_touch_N']:.0f} N, F_close {row['F_close_N']:.0f} N")
        rows.append(row)
    return rows


def case3(m, loads, preloads=(3000.0, 5000.0)):
    out = {}
    for F in preloads:
        r1 = solve_case(m, [F] * 4)
        o1 = post(m, r1)
        ub1 = [m.washer_vec(p) @ r1["uI"] for p in range(4)]
        for name, f in loads.items():
            r2 = solve_case(m, [F] * 4, extra=f, bolt_spring=dict(F1=[F] * 4, ubar1=ub1))
            o2 = post(m, r2)
            o2["contact_nodes_lost"] = [o1["pads"][p]["n_contact"] - o2["pads"][p]["n_contact"] for p in range(4)]
            o2["any_pad_separated"] = any(o2["pads"][p]["n_contact"] == 0 for p in range(4))
            o2["screw_change_N"] = [o2["screw_N"][p] - F for p in range(4)]
            out.setdefault(name, {})[str(int(F))] = o2
    return out


FINE = dict(hc=4.2, hf=1.75, hz=5.6)


def mesh_check_row(m):
    if not hasattr(m, "Ks"):
        m.condense()
    row = run_case2(m, deltas=[0.5], preloads=[4000.0], label=m.name)[0]
    o = row["at_preload"]["4000"]
    return dict(elements=int(len(m.conn)), dof=int(m.ndof), F_touch_N=row["F_touch_N"],
                F_close_N=row["F_close_N"], seat_plane_residual_um=o["seat_plane_residual_um"],
                seat_max_dz_um=o["seat_max_dz_um"], pad_A_max_gap_mm=o["pads"][0]["max_gap_mm"],
                max_vm_tub_MPa=o["max_vm_tub_MPa"], max_vm_feet_MPa=o["max_vm_feet_MPa"],
                max_vm_tub_away_from_feet_MPa=o["max_vm_tub_away_from_feet_MPa"],
                washer0_slope_mrad=o["washer"][0]["slope_mrad"])


def check_step(path):
    info = dict(path=path)
    try:
        import cadquery as cq
        sols = cq.importers.importStep(path).solids().vals()
        bb = sols[5].BoundingBox()
        info.update(tub_bbox=[round(v, 2) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)],
                    tub_volume_mm3=round(sols[5].Volume()), n_solids=len(sols))
        feet = [s for s in sols if abs(s.BoundingBox().zmin + 3.18) < 0.01 and abs(s.BoundingBox().zmax) < 0.01]
        info["n_feet"] = len(feet)
    except Exception as exc:          # noqa: BLE001 - the model does not depend on it
        info["error"] = repr(exc)
    return info


def plot_gap(m, res, path, title):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    u = res["u"].reshape(-1, 3)
    faces = np.array([[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
    tub = np.nonzero(m.tags <= 1)[0]
    F = m.conn[tub][:, faces].reshape(-1, 4)
    key = np.sort(F, 1)
    _, idx, cnt = np.unique(key, axis=0, return_index=True, return_counts=True)
    bnd = F[idx[cnt == 1]]
    P = m.nodes[bnd]
    cz = P[:, :, 2].mean(1)
    cx, cy = P[:, :, 0].mean(1), P[:, :, 1].mean(1)
    # keep the outside: outer wall faces, flange/collar tops, and the inside face of the back
    nrm = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    keep = (np.abs(nrm[:, 2]) > 0) & (np.abs(cz - ZF) < 1e-3)
    keep |= (np.abs(np.abs(cx) - XO) < 1e-3) | (np.abs(np.abs(cy) - YO) < 1e-3)
    keep |= (np.abs(cz - ZFL1) < 1e-3) | (np.abs(cz - ZC1) < 1e-3)
    bnd = bnd[keep]
    uz = u[bnd, 2].mean(1) * 1e3
    mag = 60.0
    Pd = m.nodes[bnd] + mag * u[bnd]
    fig = plt.figure(figsize=(12, 5.6))
    ax = fig.add_subplot(1, 2, 1, projection="3d")
    vmax = np.abs(uz).max()
    cmap = plt.get_cmap("RdBu_r")
    norm = matplotlib.colors.Normalize(-vmax, vmax)
    pc = Poly3DCollection(Pd, facecolors=cmap(norm(uz)), edgecolors="none", linewidths=0)
    ax.add_collection3d(pc)
    ax.set_xlim(-160, 160)
    ax.set_ylim(-215, 215)
    ax.set_zlim(-60, 260)
    ax.set_box_aspect((320, 430, 320))
    ax.view_init(elev=32, azim=-58)
    ax.set_xlabel("X (mm)")
    ax.set_ylabel("Y (mm)")
    ax.set_zlabel("Z (mm)")
    ax.set_title(f"Deformed shape, displacements x{mag:.0f}")
    ax2 = fig.add_subplot(1, 2, 2)
    fl = m.floor_top
    tri = ax2.tricontourf(m.nodes[fl, 0], m.nodes[fl, 1], u[fl, 2] * 1e3, levels=21, cmap=cmap,
                          norm=norm)
    for p in range(4):
        sx, sy = SGN[p]
        x0, x1 = sorted([sx * PAD_X[0], sx * PAD_X[1]])
        y0, y1 = sorted([sy * PAD_Y[0], sy * PAD_Y[1]])
        ax2.plot([x0, x1, x1, x0, x0], [y0, y0, y1, y1, y0], color="0.15", lw=0.8)
        ax2.plot(sx * SCREW[0], sy * SCREW[1], marker="+", color="0.1", ms=8)
        ax2.plot(sx * STUD[0], sy * STUD[1], marker="o", mfc="none", color="0.1", ms=7)
    ax2.set_aspect("equal")
    ax2.set_xlabel("X (mm)")
    ax2.set_ylabel("Y (mm)")
    ax2.set_title("Back (inside face): vertical displacement")
    cb = fig.colorbar(tri, ax=ax2, shrink=0.85)
    cb.set_label("vertical displacement (um)")
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main():
    if "--md-only" in sys.argv:
        write_md(json.load(open(os.path.join(OUT, "fea.json"))))
        return
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    step = args[0] if args else "/tmp/wieg-step/SSN4161208.STEP"
    os.makedirs(SCR, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    R = dict(meta=dict(
        script="desktop-lpbf/fast-track/shop/box-feet/feet_fea.py",
        units="N, mm, MPa; displacements in um where named _um",
        material=dict(E_MPa=E_SS, nu=NU_SS, yield_MPa=YIELD, working_limit_MPa=LIMIT),
        box_mass_kg=BOX_KG, contents_kg=CONTENT_KG, preloads_N=PRELOADS,
        torque_Nm={str(int(F)): round(NUT_K * 6e-3 * F, 2) for F in PRELOADS}, nut_factor=NUT_K,
        k_bolt_N_per_mm=K_BOLT, k_shear_N_per_mm=K_SHEAR, k_tie_N_per_mm=K_TIE,
        close_tolerance_mm=CLOSE_TOL,
        pads="0 (+X,+Y), 1 (+X,-Y), 2 (-X,-Y), 3 (-X,+Y); raised pad is 0 unless stated; "
             "0-2 and 1-3 are diagonals; seats in the same order",
        rails=dict(E_MPa=E_AL, I_mm4=I_RAIL, supports_y_mm=RAIL_SUP)))
    R["step"] = check_step(step)
    log("step", R["step"])
    mo = Model(lid=False, name="lid open")
    mo.condense()
    mc = Model(lid=True, name="lid closed")
    mc.condense()
    R["mesh"] = {m.name: dict(elements=int(len(m.conn)), nodes=int(m.nn), dof=int(m.ndof),
                              interface_dof=int(m.nI), contact_nodes_per_pad=[len(c) for c in m.contact],
                              density_scale=m.rho_scale, lid_mass_kg=m.lid_mass,
                              ties=getattr(m, "tie_info", None)) for m in (mo, mc)}
    rails_o, rails_c = Rails(mo), Rails(mc)
    C = R.setdefault("cases", {})

    # case 1: gravity
    c1 = {}
    for m in (mo, mc):
        c1[m.name] = dict(unbolted=post(m, solve_case(m, [0.0] * 4)),
                          bolted_4kN=post(m, solve_case(m, [4000.0] * 4)))
    c1["lid open"]["unbolted_beam_rails"] = post(mo, solve_case(mo, [0.0] * 4, rails=rails_o))
    C["1_gravity"] = c1
    log("case 1 done")

    # case 2: one pad out of plane
    c2 = {}
    c2["lid open, rigid rails"] = run_case2(mo, label="open")
    c2["lid closed, rigid rails"] = run_case2(mc, label="closed")
    c2["lid closed, rigid rails, hinge-side pad raised"] = run_case2(mc, deltas=[0.5], raised=3,
                                                                     label="closed pad3")
    c2["lid open, beam rails"] = run_case2(mo, rails=rails_o, deltas=[0.25, 0.5, 1.0], preloads=[4000.0],
                                           label="open beam")
    c2["lid closed, beam rails"] = run_case2(mc, rails=rails_c, deltas=[0.25, 0.5, 1.0], preloads=[4000.0],
                                             label="closed beam")
    C["2_pad_out_of_plane"] = c2
    res_plot = solve_case(mo, [4000.0] * 4, 0.5, 0)
    try:
        plot_gap(mo, res_plot, os.path.join(OUT, "fea-pad-gap.png"),
                 "Case 2, lid open, pad 0 (+X,+Y) 0.5 mm high, four screws at 4 kN, rigid rails")
    except Exception as exc:     # noqa: BLE001
        log("plot failed", exc)

    # case 3: leaning
    fa, za, na = lid_edge_load(mc, -500.0, 2, LID_Z[1])
    fb, zb, nb = lid_edge_load(mc, -300.0, 0, ZC1)
    c3 = case3(mc, {"3a_500N_down_lid_front_edge": fa, "3b_300N_horizontal_rim": fb})
    fcl, Mc = hinge_push_load(mo)
    c3.update(case3(mo, {"3c_200N_push_open_lid": fcl}))
    c3["load_notes"] = dict(a=f"500 N down over {na} lid nodes on the top front edge (X = {LID_X[1]}, |Y| <= 50)",
                            b=f"300 N in -X over {nb} lid nodes on the front skirt at Z = {zb:.1f}, |Y| <= 50",
                            c=f"200 N in -X plus {Mc / 1e3:.1f} N m about Y on the hinge line (lid open)")
    C["3_leaning"] = c3
    log("case 3 done")

    # mesh check: case 2, lid open, 0.5 mm, 4 kN on a 1.5x coarser, the working and a 1.43x finer mesh
    mesh_chk = {}
    if "--no-refine" not in sys.argv:
        mesh_chk["lid open, coarse (h x 1.5)"] = mesh_check_row(
            Model(lid=False, hc=9.0, hf=3.75, hz=12.0, name="lid open, coarse"))
        mesh_chk["lid open, working mesh"] = mesh_check_row(mo)
        if "--fine" in sys.argv:  # about 20 min more (430k dof)
            mesh_chk["lid open, fine (h / 1.43)"] = mesh_check_row(Model(lid=False, **FINE, name="lid open, fine"))
    R["mesh_check"] = mesh_chk
    if "--no-ccx" not in sys.argv:
        cj = os.path.join(SCR, "ccx_check.json")
        R["ccx_check"] = json.load(open(cj)) if os.path.exists(cj) else ccx_check(mo)
    R["meta"]["wall_time_s"] = round(time.time() - T0, 1)
    with open(os.path.join(OUT, "fea.json"), "w") as fh:
        json.dump(R, fh, indent=1)
    write_md(R)
    log("done")


def _f(v, nd=0):
    if v is None:
        return "-"
    if isinstance(v, float) and math.isinf(v):
        return "> 260,000"
    return f"{v:,.{nd}f}"


def write_md(R):
    C = R["cases"]
    L = []
    a = L.append
    a("# Box feet on the rails: finite-element check")
    a("")
    a("Wiegmann SSN4161208 (16 x 12 x 8 in., 304 stainless, 1.88 mm sheet) bolted through its four welded "
      "feet to the two 30-3030 rails with M6 A2-70 button heads. Made by `feet_fea.py`; every number is in "
      "`fea.json`. Pads are numbered 0 (+X,+Y), 1 (+X,-Y), 2 (-X,-Y), 3 (-X,+Y); X = +152 is the front "
      "(clamp side), the hinge is on the X = -148 side. Pad 0 is the raised one unless stated.")
    a("")
    a("## What was modeled")
    a("")
    a("- Tub: back, walls, the 32 mm inward flange at the top of the walls, the 20 mm raised collar and its "
      "4 mm return, as one layer of C3D8I bricks through the 1.88 mm sheet; corners welded; bend radii and "
      "the 6.6 mm holes left out. Feet: 3.18 mm pads 50.8 x 31.75 mm under the back, tied to it over their "
      "whole area (a full weld; stitch or spot welds would be softer). Tabs past the end walls left out.")
    a("- Rails: rigid, compression-only contact (no penalty) over the two strips each side of the 8.13 mm "
      "slot. Sensitivity: rails as aluminum beams (E = 69 GPa, I = 2.79 cm4) pinned on posts at Y = +-275 mm, "
      "torsionally rigid.")
    a("- Screws: torque-controlled, so all four end at the same force F, put on a 6.6/14 mm washer annulus "
      "on the inside face of the back and reacted by the T-nut. 3, 4, 5 kN taken as 3.6, 4.8, 6.0 N m at "
      "a nut factor of 0.20 (dry stainless; lubricated threads give more force per N m). For the leaning "
      "cases the screws are springs of 1.5e5 N/mm (screw plus T-nut) from that preload.")
    a("- Lid closed: a 1.88 mm pan, 268.6 x 370.5 mm with a 22.2 mm skirt, tied rigidly to the flange along "
      "the hinge (330 mm) and over 20 mm at each of the four clamps; gasket ignored. Lid open: lid not modeled, "
      "its weight on the hinge line.")
    a(f"- Gravity on 10.9 kg of box (steel density scaled by {R['mesh']['lid open']['density_scale']:.2f} to "
      "match the spec-sheet mass) and 10 kg of contents, 24.5 N on each collar-stud footprint.")
    a("- Material 304: E = 193 GPa, nu = 0.29, yield 205 MPa annealed, working limit 140 MPa. Linear "
      "elastic, small displacements.")
    a("")
    cc = R.get("ccx_check", {})
    if cc.get("ok"):
        a(f"**Solver check.** The stiffness is assembled in the script and condensed onto the contact and "
          f"screw degrees of freedom; contact is solved exactly on that system. The same mesh run through "
          f"CalculiX 2.21 (C3D8I, three pads held, 1 kN on the fourth screw) gives the same displacements "
          f"to {cc['max_rel_diff']:.0e} (washer {1e3 * cc['washer_uz_ccx_mm']:.1f} um in both).")
    mc = R.get("mesh_check", {})
    if mc:
        a("")
        a("**Mesh check** (case 2, lid open, 0.5 mm, 4 kN; a 1.5x coarser mesh against the one used):")
        a("")
        a("| mesh | elements | F to touch (N) | F to close (N) | seat residual (um) | pad 0 gap (um) | "
          "max VM tub away from feet (MPa) | max VM tub (MPa) | max VM feet (MPa) |")
        a("|---|---|---|---|---|---|---|---|---|")
        for k, v in mc.items():
            if "elements" not in v:
                continue
            a(f"| {k} | {v['elements']:,} | {_f(v['F_touch_N'])} | {_f(v['F_close_N'])} | "
              f"{_f(v['seat_plane_residual_um'])} | {_f(1e3 * v['pad_A_max_gap_mm'])} | "
              f"{_f(v['max_vm_tub_away_from_feet_MPa'])} | {_f(v['max_vm_tub_MPa'])} | {_f(v['max_vm_feet_MPa'])} |")
        a("")
        a("The force to touch, the gaps, the seat heights and the stress away from the feet agree within 1 to "
          "15%. The force to close under the washer does not (it hinges on 1 um at the washer's edge): read it "
          "as a rough figure. The peak stresses do not converge either: they sit at the corner of a pad's "
          "bearing edge on the rigid rail, a contact-edge singularity that grows as the mesh is refined. Read "
          "them as local yield and bedding of the pad edge and the aluminum rail top, not as a stress the box "
          "carries.")
    a("")
    a("## Case 1: gravity")
    a("")
    a("| lid | screws | pad reactions 0/1/2/3 (N) | seat drop 0/1/2/3 (um) | floor out-of-flat (um) | "
      "max VM tub (MPa) |")
    a("|---|---|---|---|---|---|")
    for lid in ("lid open", "lid closed"):
        for key, lab in (("unbolted", "none"), ("bolted_4kN", "4 kN each"), ("unbolted_beam_rails", "none, beam rails")):
            o = C["1_gravity"][lid].get(key)
            if not o:
                continue
            pr = "/".join(_f(p["contact_N"] - (4000 if key == "bolted_4kN" else 0)) for p in o["pads"])
            sd = "/".join(_f(-v, 1) for v in o["seat_dz_um"])
            a(f"| {lid.split()[1]} | {lab} | {pr} | {sd} | {_f(o['floor_flatness_pv_um'], 1)} | "
              f"{_f(o['max_vm_tub_MPa'], 1)} |")
    a("")
    a("With screws, the pad reaction shown is the contact force minus the screw force (the share of the "
      "weight). Seat drop is the vertical movement of each collar-stud footprint relative to the rails.")
    a("")
    a("## Case 2: one pad high before tightening")
    a("")
    a("The pad is delta above the plane of the other three; all four screws are then tightened to the same "
      "force. \"Touch\" is the force at which the pad first reaches the rail; \"close\" the force at which every "
      f"bearing point under the washer (within {R_SEAT:.0f} mm of the screw axis) is within "
      f"{1e3 * SEAT_TOL:.0f} um of the rail, so the stack under the screw "
      "(head, back, pad, slot lips, T-nut) is clamped. The pad can still be tilted beyond that: \"gap left\" "
      "is the largest gap anywhere on its bearing area. Stiffness = force / delta. The "
      "seat residual is the largest distance of a collar seat from the best-fit plane through the four (the "
      "fourth seat is then 4x that from the plane of the other three); the seat drop is the largest seat "
      "movement.")
    a("")
    for key in ("lid open, rigid rails", "lid closed, rigid rails"):
        rows = C["2_pad_out_of_plane"][key]
        a(f"### {key.capitalize()}")
        a("")
        a("| delta (mm) | F touch (N) | F close (N) | k touch (N/mm) | k close (N/mm) |")
        a("|---|---|---|---|---|")
        for r in rows:
            a(f"| {r['delta_mm']} | {_f(r['F_touch_N'])} | {_f(r['F_close_N'])} | {_f(r['k_touch_N_per_mm'])} | "
              f"{_f(r['k_close_N_per_mm'])} |")
        a("")
        a("| delta (mm) | F (kN) | pad 0 closed | pad 0 gap left (um) | bearing in contact | seat residual (um) | "
          "seat drop (um) | floor out-of-flat (um) | max VM tub away from feet (MPa) | max VM tub / feet, "
          "edge peaks (MPa) |")
        a("|---|---|---|---|---|---|---|---|---|---|")
        for r in rows:
            for F, o in r["at_preload"].items():
                p0 = o["pads"][r["raised_pad"]]
                a(f"| {r['delta_mm']} | {int(F) / 1000:g} | {'yes' if o['gap_closed'] else 'no'} | "
                  f"{_f(1e3 * p0['max_gap_mm'])} | {100 * p0['n_contact'] / p0['n_nodes']:.0f}% | "
                  f"{_f(o['seat_plane_residual_um'])} | {_f(o['seat_max_dz_um'])} | {_f(o['floor_flatness_pv_um'])} | "
                  f"{_f(o['max_vm_tub_away_from_feet_MPa'])} | {_f(o['max_vm_tub_MPa'])} / {_f(o['max_vm_feet_MPa'])} |")
        a("")
    a("Away from the feet, the largest stress with the lid open is in the flange beside the collar near the "
      "corners of the opening, where the twist concentrates (the model's opening corners are sharp). With the "
      "lid closed it is at the clamps, where the lid is tied to the flange at three nodes per clamp; that "
      "overstates the local stress but shows that the clamps carry the twist.")
    a("")
    k3 = "lid closed, rigid rails, hinge-side pad raised"
    if k3 in C["2_pad_out_of_plane"]:
        r = C["2_pad_out_of_plane"][k3][0]
        o = r["at_preload"]["4000"]
        a(f"Lid closed with the hinge-side pad 3 raised 0.5 mm instead: touch at {_f(r['F_touch_N'])} N, close at "
          f"{_f(r['F_close_N'])} N; at 4 kN the seat residual is {_f(o['seat_plane_residual_um'])} um.")
        a("")
    a("### Rails as beams on their end posts (sensitivity)")
    a("")
    a("| lid | delta (mm) | F touch (N) | F close (N) | at 4 kN: closed | gap left (um) | seat residual (um) | "
      "seat drop (um) |")
    a("|---|---|---|---|---|---|---|---|")
    for key in ("lid open, beam rails", "lid closed, beam rails"):
        for r in C["2_pad_out_of_plane"][key]:
            o = r["at_preload"]["4000"]
            p0 = o["pads"][0]
            a(f"| {key.split(',')[0].split()[1]} | {r['delta_mm']} | {_f(r['F_touch_N'])} | {_f(r['F_close_N'])} | "
              f"{'yes' if o['gap_closed'] else 'no'} | {_f(1e3 * p0['max_gap_mm'])} | "
              f"{_f(o['seat_plane_residual_um'])} | {_f(o['seat_max_dz_um'])} |")
    a("")
    a("## Case 3: someone leaning on it (preload first, then the load; screws as springs)")
    a("")
    a("| case | preload (kN) | screw tension 0/1/2/3 (N) | largest change (N) | largest shear (N) | "
      "bearing nodes lost 0/1/2/3 (negative: gained) | a pad separated | max VM tub away from feet (MPa) | max VM lid (MPa) |")
    a("|---|---|---|---|---|---|---|---|---|")
    for name, d in C["3_leaning"].items():
        if name == "load_notes":
            continue
        for F, o in d.items():
            a(f"| {name} | {int(F) / 1000:g} | {'/'.join(_f(v) for v in o['screw_N'])} | "
              f"{_f(max(o['screw_change_N'], key=abs), 1)} | {_f(max(o['screw_shear_N']))} | "
              f"{'/'.join(str(v) for v in o['contact_nodes_lost'])} | {'yes' if o['any_pad_separated'] else 'no'} | "
              f"{_f(o['max_vm_tub_away_from_feet_MPa'])} | {_f(o.get('max_vm_lid_MPa'))} |")
    a("")
    ln = C["3_leaning"]["load_notes"]
    a(f"Loads: (a) {ln['a']}; (b) {ln['b']}; (c) {ln['c']}, the hinge taken to be at its open stop.")
    a("")
    a("With the gasket ignored, (a) and (b) go through the lid's ties, so the stresses shown for them are at the "
      "clamp ties (three nodes each) and overstate the real ones. In (c) the hinge leaf passes the "
      "53.8 N m to the 1.88 mm flange as a couple across 24 mm; the flange beside the collar reaches about "
      "200 MPa (a hand check, 6 x 163 N mm/mm / 1.88^2, gives 280 MPa), and more at the ends of the hinge. "
      "That is above the 140 MPa working limit, so the open lid should not be used as a lever without a stop "
      "or stay that takes the push into the walls.")
    a("")
    a("## Case 4: seating of the sealing washer")
    a("")
    a("Slope of the inside face of the back under the worst of the four washers (best-fit plane over the "
      "6.6/14 mm annulus) and the wedge it makes across a 14 mm washer, with the gap left between the raised "
      "pad and the rail under its washer. Compare with about 200 um of "
      "squeeze on a bonded seal's rubber lip. Rigid rails.")
    a("")
    a("| lid | delta (mm) | 3 kN: slope mrad / wedge um / gap um | 4 kN | 5 kN |")
    a("|---|---|---|---|---|")
    for key in ("lid open, rigid rails", "lid closed, rigid rails"):
        for r in C["2_pad_out_of_plane"][key]:
            cells = []
            for F in [str(int(v)) for v in PRELOADS]:
                o = r["at_preload"][F]
                w = max(o["washer"], key=lambda x: x["slope_mrad"])
                cells.append(f"{w['slope_mrad']:.2f} / {w['wedge_over_14mm_um']:.0f} / "
                             f"{o.get('pad_gap_under_washer_um', float('nan')):.0f}")
            a(f"| {key.split(',')[0].split()[1]} | {r['delta_mm']} | " + " | ".join(cells) + " |")
    a("")
    a("Out-of-flat under a washer after taking out the slope stays under "
      + _f(max(x["out_of_flat_um"] for key in ("lid open, rigid rails", "lid closed, rigid rails")
               for r in C["2_pad_out_of_plane"][key] for o in r["at_preload"].values() for x in o["washer"]), 0)
      + " um in every run.")
    a("")
    a("## Limits of the model")
    a("")
    a("- Linear elastic with exact unilateral contact; no friction at the pads (the in-plane hold is lumped "
      "at the screws), no yielding, no weld detail. The welded pad is treated as fully bonded to the back.")
    a("- The rails are rigid in the main cases. As beams on their end posts they are about as compliant at "
      "the feet as the box is in twist, so a real rail takes up part of a high pad by bending (see the "
      "sensitivity table), and its own twist, ignored here, would take up more.")
    a("- The T-nut and the rail's slot lips are not modeled. While a pad is still off the rail, the whole "
      "screw force bends the slot lips through the T-nut; check the T-nut's rated load before using "
      "3 to 5 kN.")
    a("- Screw holes are not modeled; local stresses at the holes and under the heads are not reported.")
    a("")
    with open(os.path.join(OUT, "fea.md"), "w") as fh:
        fh.write("\n".join(L))


if __name__ == "__main__":
    main()
