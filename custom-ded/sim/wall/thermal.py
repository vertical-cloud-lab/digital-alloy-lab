"""Transient layer-by-layer thermal model of a thin DED wall on a plate (issue 469).

3D finite-volume half model (symmetry plane y = 0 through the wall's mid-thickness) on a graded structured
grid. The wall is built bead by bead: each 0.5 mm layer is split into segments that are switched on
(element activation) in travel order, and each receives the absorbed laser power while the head crosses it
(a "segmented moving line source"). Bidirectional travel, a dwell at each end, convection + radiation on
every exposed face, contact conductance from the plate bottom to the heater (held at the preheat
temperature). Latent heat through an enthalpy formulation (implicit Euler, Newton on H(T)).

Outputs the temperature history the mechanical model needs (wall cells, and plate cells averaged across
the plate width) and the interlayer temperature (mean temperature of the top layer just before the next
layer starts).
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

from props import MATS

SIGMA = 5.670374e-8


def graded(a, b, h0, growth, hmax):
    """Faces from a to b (a < b) with first width h0 at a, growing geometrically, capped at hmax."""
    faces = [a]
    h = h0
    while faces[-1] < b - 1e-12:
        faces.append(min(faces[-1] + h, b))
        h = min(h * growth, hmax)
    if len(faces) > 2 and faces[-1] - faces[-2] < 0.3 * (faces[-2] - faces[-3]):
        faces.pop(-2)
    return np.array(faces)


@dataclass
class WallCase:
    mat: str = "NAB"
    T_pre_C: float = 25.0  # plate preheat (and heater) temperature
    q_abs: float = 300.0  # absorbed power, W (full wall, both halves)
    v: float = 10e-3  # travel speed, m/s
    dwell: float = 5.0  # dwell at each end of a pass, s
    n_layers: int = 80
    layer_h: float = 0.5e-3
    wall_L: float = 60e-3
    wall_t: float = 2e-3
    plate_L: float = 150e-3
    plate_W: float = 150e-3
    plate_t: float = 10e-3
    dx_wall: float = 1.0e-3  # x cell size in the wall
    seg_len: float = 10e-3  # source segment length
    sub_per_seg: int = 2  # implicit steps per segment
    h_conv: float = 15.0  # W/m2K, convection on exposed faces (estimate)
    h_contact: float = 300.0  # W/m2K, plate bottom to heater stack (estimate)
    T_amb_C: float = 25.0
    T_init_C: float = 25.0  # temperature of freshly deposited powder (estimate)
    cool_s: float = 600.0  # simulated cooldown after the last layer
    newton: int = 2
    snap_mid: bool = False  # also snapshot mid-pass and mid-dwell (increment-convergence check)
    label: str = ""
    extra: dict = field(default_factory=dict)


class WallThermal:
    def __init__(self, c: WallCase):
        self.c = c
        self.m = MATS[c.mat]
        hw = c.wall_L / 2
        xw = np.linspace(-hw, hw, int(round(c.wall_L / c.dx_wall)) + 1)
        xr = graded(hw, c.plate_L / 2, c.dx_wall, 1.3, 6e-3)
        self.xf = np.concatenate([-xr[::-1], xw[1:-1], xr])
        yw = c.wall_t / 2
        self.yf = np.concatenate([[0.0], graded(yw, c.plate_W / 2, 1.0e-3, 1.3, 8e-3)])
        zp = -graded(0.0, c.plate_t, 0.5e-3, 1.35, 2.5e-3)[::-1]
        zw = np.linspace(0.0, c.n_layers * c.layer_h, c.n_layers + 1)
        self.zf = np.concatenate([zp, zw[1:]])
        self.nzp = len(zp) - 1
        self.nx, self.ny, self.nz = len(self.xf) - 1, len(self.yf) - 1, len(self.zf) - 1
        self.dx, self.dy, self.dz = np.diff(self.xf), np.diff(self.yf), np.diff(self.zf)
        self.xc = 0.5 * (self.xf[1:] + self.xf[:-1])
        self.zc = 0.5 * (self.zf[1:] + self.zf[:-1])
        nx, ny, nz = self.nx, self.ny, self.nz
        X, Y, Z = np.meshgrid(np.arange(nx), np.arange(ny), np.arange(nz), indexing="ij")
        inwall_x = np.abs(self.xc) < hw - 1e-12
        mat = (Z < self.nzp) | ((Z >= self.nzp) & inwall_x[X] & (Y == 0))
        self.material = mat
        self.ids = -np.ones((nx, ny, nz), int)
        self.ids[mat] = np.arange(mat.sum())
        self.N = int(mat.sum())
        ii, jj, kk = np.nonzero(mat)
        order = np.argsort(self.ids[ii, jj, kk])
        self.ci, self.cj, self.ck = ii[order], jj[order], kk[order]
        self.vol = self.dx[self.ci] * self.dy[self.cj] * self.dz[self.ck]
        self.layer = np.where(self.ck >= self.nzp, self.ck - self.nzp, -1)
        # faces between material cells (internal) and material-boundary faces
        fa, fb, farea, fda, fdb = [], [], [], [], []
        ba, barea, bda, btype = [], [], [], []
        for d, (di, dj, dk) in enumerate([(1, 0, 0), (0, 1, 0), (0, 0, 1)]):
            for sgn in (+1, -1):
                ni, nj, nk = self.ci + sgn * di, self.cj + sgn * dj, self.ck + sgn * dk
                inside = (ni >= 0) & (ni < nx) & (nj >= 0) & (nj < ny) & (nk >= 0) & (nk < nz)
                nid = np.full(self.N, -1)
                nid[inside] = self.ids[ni[inside], nj[inside], nk[inside]]
                area = [self.dy[self.cj] * self.dz[self.ck], self.dx[self.ci] * self.dz[self.ck],
                        self.dx[self.ci] * self.dy[self.cj]][d]
                half = [self.dx[self.ci], self.dy[self.cj], self.dz[self.ck]][d] / 2
                own = np.arange(self.N)
                internal = nid >= 0
                if sgn == +1:
                    sel = internal
                    fa.append(own[sel]); fb.append(nid[sel]); farea.append(area[sel]); fda.append(half[sel])
                    nhalf = [self.dx, self.dy, self.dz][d][[ni, nj, nk][d][sel]] / 2
                    fdb.append(nhalf)
                bsel = ~internal
                if bsel.any():
                    t = np.zeros(self.N, int)  # 0 ambient, 1 symmetry, 2 bottom contact
                    if d == 1 and sgn == -1:
                        t[:] = np.where(nj < 0, 1, 0)
                    if d == 2 and sgn == -1:
                        t[:] = np.where(nk < 0, 2, 0)
                    ba.append(own[bsel]); barea.append(area[bsel]); bda.append(half[bsel]); btype.append(t[bsel])
        self.fa, self.fb = np.concatenate(fa), np.concatenate(fb)
        self.farea, self.fda, self.fdb = np.concatenate(farea), np.concatenate(fda), np.concatenate(fdb)
        self.ba, self.barea, self.bda, self.btype = (np.concatenate(ba), np.concatenate(barea),
                                                      np.concatenate(bda), np.concatenate(btype))
        self.active = self.layer < 0
        Tp = c.T_pre_C + 273.15
        self.T = np.full(self.N, Tp)
        self.Hs = self.m.H(self.T)
        self.t = 0.0
        self.E_in = 0.0
        self.E_loss = 0.0
        self.E_born = 0.0
        self.E0 = float(np.sum(self.m.rho * self.vol[self.active] * self.Hs[self.active]))
        # wall cell lookup: (x index within wall, layer) -> cell id
        self.wall_ix = np.nonzero(np.abs(self.xc) < hw - 1e-12)[0]
        self.wall_cell = np.full((len(self.wall_ix), c.n_layers), -1)
        for a, i in enumerate(self.wall_ix):
            for L_ in range(c.n_layers):
                self.wall_cell[a, L_] = self.ids[i, 0, self.nzp + L_]
        # plate width-average weights
        self.plate_cell = self.ids[:, :, : self.nzp]  # (nx, ny, nzp)
        self.wy = self.dy / self.dy.sum()
        self.snaps = []
        self.interlayer = []

    # ------------------------------------------------------------------
    def _assemble(self, Tk, Told_H, dt, Q):
        m, c = self.m, self.c
        act = self.active
        idx = -np.ones(self.N, int)
        na = int(act.sum())
        idx[act] = np.arange(na)
        k = m.k(Tk)
        # internal faces
        both = act[self.fa] & act[self.fb]
        a, b = self.fa[both], self.fb[both]
        G = self.farea[both] / (self.fda[both] / k[a] + self.fdb[both] / k[b])
        # exposed faces: material-boundary faces of active cells and internal faces to inactive cells
        one = act[self.fa] & ~act[self.fb]
        two = ~act[self.fa] & act[self.fb]
        ea = np.concatenate([self.ba, self.fa[one], self.fb[two]])
        earea = np.concatenate([self.barea, self.farea[one], self.farea[two]])
        eda = np.concatenate([self.bda, self.fda[one], self.fdb[two]])
        etype = np.concatenate([self.btype, np.zeros(one.sum() + two.sum(), int)])
        keep = act[ea] & (etype != 1)
        ea, earea, eda, etype = ea[keep], earea[keep], eda[keep], etype[keep]
        Ta = c.T_amb_C + 273.15
        Te = Tk[ea]
        hrad = m.eps_rad * SIGMA * (Te ** 2 + Ta ** 2) * (Te + Ta)
        hsurf = np.where(etype == 2, c.h_contact, c.h_conv + hrad)
        Tref = np.where(etype == 2, c.T_pre_C + 273.15, Ta)
        Gb = earea / (1.0 / hsurf + eda / k[ea])
        ca = m.c_app(Tk)
        cap = m.rho * self.vol * ca / dt
        diag = np.zeros(na)
        np.add.at(diag, idx[a], G)
        np.add.at(diag, idx[b], G)
        np.add.at(diag, idx[ea], Gb)
        diag += cap[act]
        rhs = (m.rho * self.vol / dt * (Told_H - m.H(Tk)) + cap * Tk)[act] + Q[act]
        np.add.at(rhs, idx[ea], Gb * Tref)
        rows = np.concatenate([np.arange(na), idx[a], idx[b]])
        cols = np.concatenate([np.arange(na), idx[b], idx[a]])
        vals = np.concatenate([diag, -G, -G])
        A = sp.csr_matrix((vals, (rows, cols)), shape=(na, na))
        return A, rhs, idx, (ea, Gb, Tref)

    def step(self, dt, Q):
        act = self.active
        Told_H = self.Hs.copy()
        Tk = self.T.copy()
        for it in range(self.c.newton):
            A, rhs, idx, (ea, Gb, Tref) = self._assemble(Tk, Told_H, dt, Q)
            dinv = 1.0 / A.diagonal()
            M = spla.LinearOperator(A.shape, matvec=lambda x: dinv * x)
            x, info = spla.cg(A, rhs, x0=Tk[act], rtol=1e-10, maxiter=2000, M=M)
            if info != 0:
                x = spla.spsolve(A.tocsc(), rhs)
            Tk = Tk.copy()
            Tk[act] = x
        # energy bookkeeping with the final linearization
        Hn = self.m.H(Tk)
        # consistent enthalpy: from the linearized balance (keeps the energy check honest)
        self.E_in += float(Q[act].sum()) * dt
        self.E_loss += float(np.sum(Gb * (Tk[ea] - Tref))) * dt
        self.T = Tk
        self.Hs = np.where(act, Hn, self.Hs)
        self.t += dt

    def stored_energy(self):
        act = self.active
        return float(np.sum(self.m.rho * self.vol[act] * self.Hs[act]))

    def activate(self, cells):
        Ti = self.c.T_init_C + 273.15
        self.active[cells] = True
        self.T[cells] = Ti
        self.Hs[cells] = self.m.H(np.full(len(cells), Ti))
        self.E_born += float(np.sum(self.m.rho * self.vol[cells] * self.Hs[cells]))

    # ------------------------------------------------------------------
    def snapshot(self, tag, layer):
        wall = np.full(self.wall_cell.shape, np.nan)
        on = self.active[self.wall_cell]
        wall[on] = self.T[self.wall_cell[on]] - 273.15
        pc = self.plate_cell
        plate = np.einsum("ijk,j->ik", self.T[pc] - 273.15, self.wy)
        self.snaps.append(dict(t=self.t, tag=tag, layer=layer, wall=wall.astype(np.float32),
                               plate=plate.astype(np.float32)))

    def run(self, verbose=False):
        c = self.c
        t0 = time.time()
        nseg = int(round(c.wall_L / c.seg_len))
        seg_t = c.seg_len / c.v
        xw = self.xc[self.wall_ix]
        hw = c.wall_L / 2
        edges = np.linspace(-hw, hw, nseg + 1)
        # dwell sub-steps: geometric, first 0.5 s
        if c.dwell > 0:
            dts, s, h = [], 0.0, min(0.5, c.dwell)
            while s < c.dwell - 1e-9:
                h = min(h, c.dwell - s)
                dts.append(h); s += h; h *= 1.5
        else:
            dts = []
        Q = np.zeros(self.N)
        for L_ in range(c.n_layers):
            fwd = (L_ % 2 == 0)
            segs = range(nseg) if fwd else range(nseg - 1, -1, -1)
            for si, s in enumerate(segs):
                sel = (xw >= edges[s] - 1e-12) & (xw < edges[s + 1] - 1e-12)
                cells = self.wall_cell[sel, L_]
                self.activate(cells)
                Q[:] = 0.0
                Q[cells] = (c.q_abs / 2) * self.vol[cells] / self.vol[cells].sum()
                for _ in range(c.sub_per_seg):
                    self.step(seg_t / c.sub_per_seg, Q)
                if c.snap_mid and si == nseg // 2 - 1:
                    self.snapshot("mid_pass", L_)
            Q[:] = 0.0
            self.snapshot("end_pass", L_)
            top = self.wall_cell[:, L_]
            for j, h in enumerate(dts):
                self.step(h, Q)
                if c.snap_mid and j == len(dts) // 2 - 1:
                    self.snapshot("mid_dwell", L_)
            Ttop = self.T[top] - 273.15
            nxt_start = top[-1] if fwd else top[0]
            self.interlayer.append(dict(layer=L_ + 1, t=self.t, T_mean=float(Ttop.mean()),
                                        T_min=float(Ttop.min()), T_max=float(Ttop.max()),
                                        T_next_start=float(self.T[nxt_start] - 273.15),
                                        T_plate_top=float(np.mean(self.T[self.plate_cell[:, :, -1]]) - 273.15),
                                        T_wall_foot=float(np.mean(self.T[self.wall_cell[:, 0]]) - 273.15)))
            self.snapshot("end_dwell", L_)
            if verbose and (L_ % 10 == 9 or L_ == 0):
                print(f"  layer {L_ + 1:3d} t={self.t:7.1f}s interlayer {Ttop.mean():7.1f} C "
                      f"plate top {self.interlayer[-1]['T_plate_top']:6.1f} C ({time.time() - t0:5.1f} s)", flush=True)
        # cooldown
        s, h = 0.0, 1.0
        while s < c.cool_s - 1e-9:
            h = min(h, c.cool_s - s)
            self.step(h, Q)
            s += h; h *= 1.4
        self.snapshot("cooled", c.n_layers - 1)
        E_err = (self.stored_energy() - self.E0 - self.E_born) - (self.E_in - self.E_loss)
        self.energy = dict(E_in=self.E_in, E_loss=self.E_loss, dE_stored=self.stored_energy() - self.E0 - self.E_born,
                           rel_err=E_err / max(self.E_in, 1e-9))
        self.runtime = time.time() - t0
        return self
