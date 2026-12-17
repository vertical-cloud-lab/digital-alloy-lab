"""2D plane-stress thermo-elastic-plastic FE of a DED wall on a plate, with element activation (issue 469).

Longitudinal section (x along the wall, z up). Bilinear quads, 2x2 Gauss points, generalized plane stress
with an element thickness: 2 mm for the wall, the full plate width (150 mm) for the plate, so the section
carries the plate's bending about the transverse axis, which is the bow a wall on a plate produces.
J2 plasticity with linear isotropic hardening, plane-stress return mapping (Simo & Hughes 1998,
"Computational Inelasticity", Sec. 3.4, projected algorithm) with its algorithmic tangent, temperature-
dependent E, yield and thermal strain (props.py). Elements are born stress-free at the end of the pass that
deposits them; any Gauss point above the solidus is reset to zero stress and zero hardening ("melt reset").

Temperatures come from thermal.py snapshots: wall cells directly, plate cells averaged across the plate width.
"""
from __future__ import annotations

import time

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

from props import MATS

G2 = np.array([-1.0, 1.0]) / np.sqrt(3.0)
Q = np.array([[1 / np.sqrt(2), -1 / np.sqrt(2), 0.0], [1 / np.sqrt(2), 1 / np.sqrt(2), 0.0], [0.0, 0.0, 1.0]])
PM = np.array([[2.0, -1.0, 0.0], [-1.0, 2.0, 0.0], [0.0, 0.0, 6.0]]) / 3.0


def _strain(B, ue):
    """B (E,4,3,8), ue (E,8) -> strains (E,4,3)."""
    return np.matmul(B, ue[:, None, :, None])[..., 0]


def _fint(B, sig, w):
    """sum_g B^T sigma w -> (E,8)."""
    return np.matmul(np.swapaxes(B, 2, 3), (sig * w[..., None])[..., None])[..., 0].sum(axis=1)


def _kel(B, C, w):
    """sum_g B^T C B w -> (E,8,8)."""
    CB = np.matmul(C, B)
    return np.matmul(np.swapaxes(B, 2, 3), CB * w[..., None, None]).sum(axis=1)


class WallMesh:
    """Nodes and elements matching the thermal grid lines (x faces, plate z faces, one element per layer)."""

    def __init__(self, xf, zf_plate, n_layers, layer_h, wall_L, wall_t, plate_W, shear_bbar=True):
        self.xf = np.asarray(xf)
        self.zp = np.asarray(zf_plate)  # plate z faces, bottom (-t) to top (0)
        nxf, nzpf = len(self.xf), len(self.zp)
        hw = wall_L / 2
        iw = np.nonzero(np.abs(self.xf) <= hw + 1e-12)[0]
        self.iw0, self.nwf = iw[0], len(iw)  # first wall x face, number of wall x faces
        Np = nxf * nzpf
        Nw = self.nwf * n_layers
        self.Nn = Np + Nw
        X = np.zeros(self.Nn); Z = np.zeros(self.Nn)
        pid = np.arange(Np).reshape(nxf, nzpf)
        X[:Np] = np.repeat(self.xf, nzpf); Z[:Np] = np.tile(self.zp, nxf)
        wid = Np + np.arange(Nw).reshape(self.nwf, n_layers)
        for a in range(self.nwf):
            X[wid[a]] = self.xf[self.iw0 + a]
            Z[wid[a]] = layer_h * np.arange(1, n_layers + 1)
        self.X, self.Z = X, Z
        els, thick, kind, ij = [], [], [], []
        for i in range(nxf - 1):
            for k in range(nzpf - 1):
                els.append([pid[i, k], pid[i + 1, k], pid[i + 1, k + 1], pid[i, k + 1]])
                thick.append(plate_W); kind.append(-1); ij.append((i, k))
        for a in range(self.nwf - 1):
            for L in range(n_layers):
                b0 = pid[self.iw0 + a, -1] if L == 0 else wid[a, L - 1]
                b1 = pid[self.iw0 + a + 1, -1] if L == 0 else wid[a + 1, L - 1]
                els.append([b0, b1, wid[a + 1, L], wid[a, L]])
                thick.append(wall_t); kind.append(L); ij.append((a, L))
        self.el = np.array(els)
        self.thick = np.array(thick)
        self.layer = np.array(kind)  # -1 plate, else layer index
        self.ij = np.array(ij)
        self.Ne = len(self.el)
        self.pid, self.wid = pid, wid
        self.n_layers = n_layers
        self.shear_bbar = shear_bbar
        self._shape()

    def _shape(self):
        xe, ze = self.X[self.el], self.Z[self.el]
        B = np.zeros((self.Ne, 4, 3, 8))
        w = np.zeros((self.Ne, 4))
        g = 0
        for xi in G2:
            for eta in G2:
                dN_dxi = 0.25 * np.array([-(1 - eta), (1 - eta), (1 + eta), -(1 + eta)])
                dN_deta = 0.25 * np.array([-(1 - xi), -(1 + xi), (1 + xi), (1 - xi)])
                J11 = xe @ dN_dxi; J12 = ze @ dN_dxi; J21 = xe @ dN_deta; J22 = ze @ dN_deta
                det = J11 * J22 - J12 * J21
                dNx = (J22[:, None] * dN_dxi - J12[:, None] * dN_deta) / det[:, None]
                dNz = (-J21[:, None] * dN_dxi + J11[:, None] * dN_deta) / det[:, None]
                B[:, g, 0, 0::2] = dNx
                B[:, g, 1, 1::2] = dNz
                B[:, g, 2, 0::2] = dNz
                B[:, g, 2, 1::2] = dNx
                w[:, g] = det * self.thick
                g += 1
        if self.shear_bbar:
            # selective reduced integration of the shear strain (shear row taken at the element center):
            # removes the parasitic shear that makes fully integrated bilinear quads too stiff in bending
            dN_dxi = 0.25 * np.array([-1.0, 1.0, 1.0, -1.0])
            dN_deta = 0.25 * np.array([-1.0, -1.0, 1.0, 1.0])
            J11 = xe @ dN_dxi; J12 = ze @ dN_dxi; J21 = xe @ dN_deta; J22 = ze @ dN_deta
            det = J11 * J22 - J12 * J21
            dNx = (J22[:, None] * dN_dxi - J12[:, None] * dN_deta) / det[:, None]
            dNz = (-J21[:, None] * dN_dxi + J11[:, None] * dN_deta) / det[:, None]
            for g in range(4):
                B[:, g, 2, 0::2] = dNz
                B[:, g, 2, 1::2] = dNx
        self.B, self.w = B, w
        self.dofs = np.stack([2 * self.el, 2 * self.el + 1], axis=2).reshape(self.Ne, 8)


def return_map(e_mech, E, nu, K0, H, alpha_n):
    """Plane-stress J2 return mapping, vectorized. e_mech: (n,3) engineering strain. Returns sigma, d_ep,
    alpha, tangent (n,3,3), plastic mask."""
    n = len(E)
    f = E / (1 - nu ** 2)
    C = np.zeros((n, 3, 3))
    C[:, 0, 0] = C[:, 1, 1] = f
    C[:, 0, 1] = C[:, 1, 0] = f * nu
    C[:, 2, 2] = f * (1 - nu) / 2
    s_tr = np.einsum("nij,nj->ni", C, e_mech)
    a1 = (s_tr[:, 0] + s_tr[:, 1]) / np.sqrt(2)
    a2 = (s_tr[:, 1] - s_tr[:, 0]) / np.sqrt(2)
    a3 = s_tr[:, 2]
    fb2 = a1 ** 2 / 3 + a2 ** 2 + 2 * a3 ** 2
    K = K0 + H * alpha_n
    plastic = np.sqrt(fb2) > np.sqrt(2.0 / 3.0) * K * (1 + 1e-10)
    sig = s_tr.copy()
    dep = np.zeros((n, 3))
    alpha = alpha_n.copy()
    Ct = C
    if plastic.any():
        p = plastic
        A1, A2, A3 = a1[p], a2[p], a3[p]
        Ep, nup = E[p], nu[p] if np.ndim(nu) else nu
        c1 = Ep / (3 * (1 - nup)); c2 = Ep / (1 + nup)
        K0p, Hp, an = K0[p], H[p], alpha_n[p]
        dg = np.zeros(p.sum())
        for _ in range(40):
            d1 = 1 + c1 * dg; d2 = 1 + c2 * dg
            fb2p = A1 ** 2 / 3 / d1 ** 2 + (A2 ** 2 + 2 * A3 ** 2) / d2 ** 2
            fb = np.sqrt(fb2p)
            Kp = K0p + Hp * (an + np.sqrt(2 / 3) * dg * fb)
            phi = 0.5 * fb2p - Kp ** 2 / 3
            dfb2 = -2 * c1 * A1 ** 2 / 3 / d1 ** 3 - 2 * c2 * (A2 ** 2 + 2 * A3 ** 2) / d2 ** 3
            dfb = dfb2 / (2 * fb)
            dphi = 0.5 * dfb2 - (2 / 3) * Kp * Hp * np.sqrt(2 / 3) * (fb + dg * dfb)
            step = -phi / dphi
            dg = np.maximum(dg + step, 0.0)
            if np.max(np.abs(step) * c2) < 1e-12:
                break
        d1 = 1 + c1 * dg; d2 = 1 + c2 * dg
        s1, s2, s3 = A1 / d1, A2 / d2, A3 / d2
        sp_ = np.stack([(s1 - s2) / np.sqrt(2), (s1 + s2) / np.sqrt(2), s3], axis=1)
        sig[p] = sp_
        Ps = sp_ @ PM.T
        dep[p] = dg[:, None] * Ps
        fb = np.sqrt(np.einsum("ni,ni->n", sp_, Ps))
        alpha[p] = an + np.sqrt(2 / 3) * dg * fb
        # algorithmic tangent
        xi = np.stack([Ep / (1 - nup) / d1, Ep / (1 + nup) / d2, Ep / (2 * (1 + nup)) / d2], axis=1)
        Xi = np.einsum("ik,nk,jk->nij", Q, xi, Q)
        nvec = np.einsum("nij,nj->ni", Xi, Ps)
        beta = (2 / 3) * Hp * fb ** 2 / (1.0 - (2 / 3) * Hp * dg)
        den = np.einsum("ni,ni->n", Ps, nvec) + beta
        Ct = C.copy()
        Ct[p] = Xi - np.einsum("ni,nj->nij", nvec, nvec) / den[:, None, None]
    return sig, dep, alpha, Ct, plastic


class WallMech:
    def __init__(self, mesh: WallMesh, mat_key: str, support="free", clamp_x=65e-3, sy_scale=1.0,
                 born_at_solidus=True, remelt_below=False):
        self.m = MATS[mat_key]
        self.born_at_solidus = born_at_solidus
        self.remelt_below = remelt_below
        self.mesh = mesh
        self.support = support
        self.sy_scale = sy_scale
        Ne = mesh.Ne
        self.u = np.zeros(2 * mesh.Nn)
        self.ep = np.zeros((Ne, 4, 3))
        self.alpha = np.zeros((Ne, 4))
        self.eref = np.zeros((Ne, 4, 3))
        self.thref = np.zeros(Ne)
        self.sig = np.zeros((Ne, 4, 3))
        self.active = mesh.layer < 0
        self.T = np.full(Ne, 20.0)
        X, Z = mesh.X, mesh.Z
        xmin, xmax, zmin = X.min(), X.max(), Z.min()
        bl = np.nonzero((np.abs(X - xmin) < 1e-9) & (np.abs(Z - zmin) < 1e-9))[0][0]
        br = np.nonzero((np.abs(X - xmax) < 1e-9) & (np.abs(Z - zmin) < 1e-9))[0][0]
        self.free_fix = np.array([2 * bl, 2 * bl + 1, 2 * br + 1])
        if support == "clamped":
            sel = (np.abs(X) >= clamp_x - 1e-9) & ((np.abs(Z - zmin) < 1e-9) | (np.abs(Z) < 1e-9)) & (Z <= 1e-9)
            nodes = np.nonzero(sel)[0]
            self.fix = np.unique(np.concatenate([2 * nodes, 2 * nodes + 1]))
        else:
            self.fix = self.free_fix
        self.eig = None  # optional imposed isotropic eigenstrain per element (validation)
        self.log = []

    # ------------------------------------------------------------------
    def _material(self, T):
        m = self.m
        E = m.E(T)
        K0 = m.sy(T) * self.sy_scale
        H = np.full_like(E, m.H_frac * m.E0)
        return E, K0, H

    def _eth(self, T):
        return self.m.eps_th(T)

    def _gp_state(self, u, T):
        me = self.mesh
        act = self.active
        B, dofs = me.B[act], me.dofs[act]
        eps = _strain(B, u[dofs])
        if self.eig is not None:
            dth = self.eig[act]
        else:
            dth = self._eth(T[act]) - self.thref[act]
        e_mech = eps - self.eref[act] - self.ep[act]
        e_mech[:, :, 0] -= dth[:, None]
        e_mech[:, :, 1] -= dth[:, None]
        E, K0, H = self._material(T[act])
        n = e_mech.shape[0] * 4
        sig, dep, alpha, Ct, pl = return_map(e_mech.reshape(n, 3), np.repeat(E, 4), self.m.nu,
                                             np.repeat(K0, 4), np.repeat(H, 4), self.alpha[act].reshape(n))
        return sig.reshape(-1, 4, 3), dep.reshape(-1, 4, 3), alpha.reshape(-1, 4), Ct.reshape(-1, 4, 3, 3), pl

    def _active_dofs(self):
        me = self.mesh
        nodes = np.unique(me.el[self.active])
        d = np.concatenate([2 * nodes, 2 * nodes + 1])
        d = np.setdiff1d(d, self.fix)
        return d

    def solve_increment(self, T_new, tol=1e-4, maxit=40):
        me = self.mesh
        act = self.active
        # melt reset: zero stress and hardening where the solid is above the solidus
        Ts = self.m.Tsol_C()
        hot = act & (T_new >= Ts - 1.0)
        if hot.any():
            eps = _strain(me.B[hot], self.u[me.dofs[hot]])
            dth = self._eth(T_new[hot]) - self.thref[hot]
            e = eps - self.eref[hot]
            e[:, :, 0] -= dth[:, None]; e[:, :, 1] -= dth[:, None]
            self.ep[hot] = e
            self.alpha[hot] = 0.0
        free = self._active_dofs()
        u = self.u.copy()
        B, dofs, w = me.B[act], me.dofs[act], me.w[act]
        rows = np.repeat(dofs, 8, axis=1).ravel()
        cols = np.tile(dofs, (1, 8)).ravel()
        fmap = -np.ones(2 * me.Nn, int)
        fmap[free] = np.arange(len(free))
        def state(uu):
            sig, dep, alpha, Ct, pl = self._gp_state(uu, T_new)
            fe = _fint(B, sig, w)
            fint = np.zeros(2 * me.Nn)
            np.add.at(fint, dofs.ravel(), fe.ravel())
            return (sig, dep, alpha, Ct, pl), -fint[free], max(np.abs(fe).max(), 1e-3)

        st, R, ref = state(u)
        it = 0
        for it in range(maxit):
            if np.abs(R).max() < tol * ref:
                break
            Ct = st[3]
            Ke = _kel(B, Ct, w)
            r, c = fmap[rows], fmap[cols]
            ok = (r >= 0) & (c >= 0)
            Kg = sp.csc_matrix((Ke.ravel()[ok], (r[ok], c[ok])), shape=(len(free), len(free)))
            du = spla.spsolve(Kg, R)
            # backtracking line search on the residual norm (Newton overshoots near perfect plasticity)
            a_ls, n0 = 1.0, np.linalg.norm(R)
            for ls in range(8):
                ut = u.copy()
                ut[free] += a_ls * du
                st_t, R_t, ref_t = state(ut)
                if np.linalg.norm(R_t) < n0 or ls == 7:
                    break
                a_ls *= 0.5
            u, st, R, ref = ut, st_t, R_t, ref_t
        sig, dep, alpha, Ct, pl = st
        self.u = u
        self.sig[act], self.alpha[act] = sig, alpha
        self.ep[act] = self.ep[act] + dep
        self.T = T_new.copy()
        self.log.append(dict(iters=it + 1, plastic_frac=float(pl.mean()), resid=float(np.abs(R).max() / ref)))
        return it + 1

    def activate(self, els, T_act):
        """Birth of elements at the end of the increment just solved: stress-free at their current strain."""
        me = self.mesh
        if len(els) == 0:
            return
        # initialize displacements of new (unattached) nodes from the node below
        new_nodes = np.unique(me.el[els][:, 2:])
        for nn in new_nodes:
            a, L = np.argwhere(me.wid == nn)[0]
            below = me.pid[me.iw0 + a, -1] if L == 0 else me.wid[a, L - 1]
            self.u[2 * nn: 2 * nn + 2] = self.u[2 * below: 2 * below + 2]
        if self.remelt_below:
            L = me.layer[els[0]]
            below = np.nonzero((me.layer == L - 1) & self.active)[0] if L > 0 else np.array([], int)
            if len(below):
                self.eref[below] = _strain(me.B[below], self.u[me.dofs[below]])
                self.thref[below] = self._eth(np.full(len(below), self.m.Tsol_C()))
                self.ep[below] = 0.0
                self.alpha[below] = 0.0
                self.sig[below] = 0.0
        self.active[els] = True
        self.eref[els] = _strain(me.B[els], self.u[me.dofs[els]])
        # the per-pass thermal model smears the pool over a 0.5 s step, so the snapshot temperature of a new
        # bead is below its freezing point; by default the bead is born stress-free at the solidus and its
        # contraction from there is applied (mostly plastic) in its first increment
        Tb = np.full(len(els), self.m.Tsol_C()) if self.born_at_solidus else T_act[els]
        self.thref[els] = self._eth(Tb)
        self.ep[els] = 0.0
        self.alpha[els] = 0.0
        self.sig[els] = 0.0
        self.T[els] = T_act[els]

    def release_clamps(self):
        """Elastic springback when the clamps are removed: apply the clamp reactions reversed on free supports."""
        me = self.mesh
        act = self.active
        fe = _fint(me.B[act], self.sig[act], me.w[act])
        fint = np.zeros(2 * me.Nn)
        np.add.at(fint, me.dofs[act].ravel(), fe.ravel())
        Rc = np.zeros_like(fint)
        Rc[self.fix] = fint[self.fix]  # reactions = internal forces at the clamped DOFs
        self.fix = self.free_fix
        free = self._active_dofs()
        E, _, _ = self._material(self.T[act])
        nu = self.m.nu
        f = E / (1 - nu ** 2)
        C = np.zeros((act.sum(), 3, 3))
        C[:, 0, 0] = C[:, 1, 1] = f; C[:, 0, 1] = C[:, 1, 0] = f * nu; C[:, 2, 2] = f * (1 - nu) / 2
        B, dofs, w = me.B[act], me.dofs[act], me.w[act]
        Ke = _kel(B, np.repeat(C[:, None], 4, axis=1), w)
        fmap = -np.ones(2 * me.Nn, int); fmap[free] = np.arange(len(free))
        r = fmap[np.repeat(dofs, 8, axis=1).ravel()]; c = fmap[np.tile(dofs, (1, 8)).ravel()]
        ok = (r >= 0) & (c >= 0)
        Kg = sp.csc_matrix((Ke.ravel()[ok], (r[ok], c[ok])), shape=(len(free), len(free)))
        du = np.zeros_like(self.u)
        du[free] = spla.spsolve(Kg, -Rc[free])
        self.u += du
        deps = _strain(B, du[dofs])
        self.sig[act] += np.einsum("ekl,egl->egk", C, deps)

    # ------------------------------------------------------------------
    def bow(self):
        me = self.mesh
        zmin = me.Z.min()
        bot = np.nonzero(np.abs(me.Z - zmin) < 1e-9)[0]
        x = me.X[bot]; uz = self.u[2 * bot + 1]
        o = np.argsort(x)
        x, uz = x[o], uz[o]
        # remove the rigid-body line through the two end supports
        line = uz[0] + (uz[-1] - uz[0]) * (x - x[0]) / (x[-1] - x[0])
        d = uz - line
        return x, d, float(d.max() - d.min())

    def wall_sxx_profile(self):
        me = self.mesh
        wall = (me.layer >= 0) & self.active
        a_mid = (me.nwf - 1) // 2
        sel = wall & (me.ij[:, 0] == a_mid)
        L = me.layer[sel]
        s = self.sig[sel][:, :, 0].mean(axis=1)
        o = np.argsort(L)
        return L[o], s[o]


def run_mech(th, mat_key, support="free", every=None, sy_scale=1.0, verbose=False, born_at_solidus=True,
             remelt_below=False):
    """Drive WallMech through the thermal snapshots of a finished WallThermal run."""
    c = th.c
    zp = th.zf[: th.nzp + 1]
    mesh = WallMesh(th.xf, zp, c.n_layers, c.layer_h, c.wall_L, c.wall_t, c.plate_W)
    mm = WallMech(mesh, mat_key, support=support, sy_scale=sy_scale, born_at_solidus=born_at_solidus,
                  remelt_below=remelt_below)
    t0 = time.time()
    wall_rows = mesh.layer >= 0
    for snap in th.snaps:
        if snap["tag"] == "cooled":
            continue
        if every is not None and snap["tag"] not in every:
            continue
        T = np.empty(mesh.Ne)
        pi, pk = mesh.ij[~wall_rows, 0], mesh.ij[~wall_rows, 1]
        T[~wall_rows] = snap["plate"][pi, pk]
        wa, wl = mesh.ij[wall_rows, 0], mesh.ij[wall_rows, 1]
        Tw = snap["wall"][wa, wl]
        T[wall_rows] = np.where(np.isnan(Tw), 20.0, Tw)
        mm.solve_increment(T)
        if snap["tag"] == "end_pass":
            new = np.nonzero(wall_rows & (mesh.layer == snap["layer"]) & ~mm.active)[0]
            mm.activate(new, T)
        if verbose and snap["tag"] == "end_dwell" and snap["layer"] % 10 == 9:
            x, d, b = mm.bow()
            print(f"  layer {snap['layer'] + 1}: bow {b * 1e3:.3f} mm, iters {mm.log[-1]['iters']}, "
                  f"plastic {mm.log[-1]['plastic_frac']:.2f} ({time.time() - t0:.0f} s)", flush=True)
    # cool to room temperature in a few increments, from the last snapshot
    last = mm.T.copy()
    for f in (0.5, 0.8, 1.0):
        mm.solve_increment(last + f * (20.0 - last))
    x, d, b_clamped = mm.bow()
    res = dict(bow_before_release=b_clamped)
    if support == "clamped":
        mm.release_clamps()
    x, d, b = mm.bow()
    L, s = mm.wall_sxx_profile()
    res.update(bow=b, x=x, defl=d, layer=L, sxx=s, runtime=time.time() - t0,
               max_iters=max(r["iters"] for r in mm.log))
    return mm, res
