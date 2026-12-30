#!/usr/bin/env python3
"""MK-22b's sawn sleeve under its collar: an FE model of its own (Dec 30 re-check).

Written from the drawing's numbers, not from sleeve_fea.py: another solver (scikit-fem, quadratic 27-node hexes),
another mesh, and contact with the barrel solved in the model rather than added afterward.

    python3 -m pip install scikit-fem scipy
    python3 fe_model.py            # writes fe_model.json beside this file

The model: a quarter of the piece (x >= 0, y >= 0), symmetric on x = 0, and on y = 0 below the saw cut's end
(z <= 10). Above z = 10 the saw cut (kerf k) leaves the finger's face at y = k/2 free. The flange is modeled as a
round plate (radius 38) on the plate below (u_z = 0 on z = 0): the collar's loads are self-equilibrated, so the
support only removes rigid motion; the flange's stiffness enters through the root.

The collar half is a rigid body that can move toward the axis (v) and rock about x on the screws' line (phi). Its
quarter takes one M6 screw's tension F_b. It touches the sleeve's outside (z 21 to 36) where it closes a radial
clearance dc. The barrel is a rigid cylinder on the axis; the bore touches it where it closes c/2. Both contacts
are frictionless, solved by penalty with an active set. Linear elastic 6061-T6.
"""
import json
import math
import pathlib
import sys

import numpy as np
from scipy.sparse import coo_matrix, csr_matrix
from scipy.sparse.linalg import spsolve
from skfem import Basis, ElementHex2, ElementVector, MeshHex, asm, condense
from skfem.models.elasticity import lame_parameters, linear_elasticity

HERE = pathlib.Path(__file__).resolve().parent
E, NU, SY = 68.9e3, 0.33, 276.0
SLEEVE_R = (35.0 - 0.04) / 2
Z_ROOT, Z_TOP, BAND = 10.0, 36.0, (21.0, 36.0)
Z_SCREW = sum(BAND) / 2
LIP_Z, BEAM_R, FLANGE_T, FLANGE_R = 3.0, 9.0, 8.0, 38.0
EDGE_BREAK = 0.4


def build(barrel, kerf, nth=14, nwall=3):
    bore_r = (barrel + 0.04) / 2                       # mid band of +0.03 (+0.02/0)
    r_nodes = np.concatenate([np.linspace(BEAM_R, bore_r, 3)[:-1], np.linspace(bore_r, SLEEVE_R, nwall + 1)[:-1],
                              np.linspace(SLEEVE_R, FLANGE_R, 5)])
    s1 = 0.06
    s_nodes = np.concatenate([[0.0], np.linspace(s1, 1.0, nth + 1)])
    z_nodes = np.unique(np.concatenate([np.linspace(0, LIP_Z, 3), np.linspace(LIP_Z, FLANGE_T, 3),
                                        np.linspace(FLANGE_T, Z_ROOT, 3), np.linspace(Z_ROOT, BAND[0], 6),
                                        np.linspace(BAND[0], Z_TOP - EDGE_BREAK, 8), [Z_TOP]]))
    m = MeshHex.init_tensor(r_nodes, s_nodes, z_nodes)
    r, s, z = m.p
    th1 = np.arcsin(np.clip((kerf / 2) / r, 0, 1))
    th = np.where(s < s1 - 1e-12, s / s1 * th1, th1 + (s - s1) / (1 - s1) * (math.pi / 2 - th1))
    p = np.vstack([r * np.cos(th), r * np.sin(th), z])
    # keep the elements that are material
    rc, sc, zc = (m.p[:, m.t].mean(axis=1))
    keep = np.zeros(m.t.shape[1], bool)
    keep |= (rc < bore_r) & (zc < LIP_Z)                                   # the lip
    keep |= (rc > bore_r) & (rc < SLEEVE_R) & ~((sc < s1) & (zc > Z_ROOT))  # sleeve, less the kerf above z 10
    keep |= (rc > SLEEVE_R) & (zc < FLANGE_T)                              # flange
    mesh = MeshHex(p, m.t).remove_elements(np.nonzero(~keep)[0])
    return mesh, bore_r


def solve(barrel=27.0, kerf=1.3, clr=0.05, dc=0.03, fb=833.0, nth=14, nwall=3, kp=2e5, verbose=False):
    """clr: bore minus barrel, diametral. dc: the collar's radial clearance on the sleeve. fb: one screw's tension."""
    mesh, bore_r = build(barrel, kerf, nth, nwall)
    basis = Basis(mesh, ElementVector(ElementHex2()), intorder=5)
    lam, mu = lame_parameters(E, NU)
    K = asm(linear_elasticity(lam, mu), basis)
    n = K.shape[0]
    X = basis.doflocs                                                      # (3, ndofs): each dof's location
    rr = np.hypot(X[0], X[1])
    th = np.arctan2(X[1], X[0])
    comp = np.zeros(n, int)
    nd = basis.nodal_dofs
    # component of each dof: skfem orders vector dofs component-interleaved; find from the element's dof map
    comp[basis.nodal_dofs[0]] = 0; comp[basis.nodal_dofs[1]] = 1; comp[basis.nodal_dofs[2]] = 2
    for attr in ("edge_dofs", "facet_dofs", "interior_dofs"):
        d = getattr(basis, attr, None)
        if d is not None and d.size:
            for c in range(3):
                comp[d[c::3].ravel()] = c
    # group the dofs by location: one (ux, uy, uz) triple per point
    key = np.round(X.T, 6)
    _, pt, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    npts = pt.size
    trip = -np.ones((npts, 3), int)
    trip[inv, comp] = np.arange(n)
    P = X[:, pt]
    pr, pth, pz = np.hypot(P[0], P[1]), np.arctan2(P[1], P[0]), P[2]
    # boundary conditions
    fixed = []
    fixed += list(trip[np.isclose(P[0], 0.0, atol=1e-7), 0])                 # x = 0: u_x = 0
    fixed += list(trip[np.isclose(P[1], 0.0, atol=1e-7) & (pz <= Z_ROOT + 1e-9), 1])   # y = 0 below the cut: u_y = 0
    fixed += list(trip[np.isclose(pz, 0.0, atol=1e-7), 2])                   # on the plate: u_z = 0
    fixed = np.unique(np.array(fixed))
    # contact points
    outer = np.nonzero(np.isclose(pr, SLEEVE_R, atol=1e-6) & (pz >= BAND[0] - 1e-9) & (pz <= Z_TOP + 1e-9))[0]
    inner = np.nonzero(np.isclose(pr, bore_r, atol=1e-6) & (pz >= LIP_Z + 1e-9) & (pz <= Z_TOP - EDGE_BREAK + 1e-9))[0]
    # global system with the collar's two dofs appended: v (toward the axis, along -y), phi (rock about x at Z_SCREW)
    N = n + 2
    iv, ip = n, n + 1
    Kb = K.tocoo()
    base = coo_matrix((Kb.data, (Kb.row, Kb.col)), shape=(N, N)).tocsr()
    f0 = np.zeros(N)
    f0[iv] = fb
    act_o = np.ones(outer.size, bool)
    act_i = np.zeros(inner.size, bool)
    for it in range(60):
        rows, cols, vals = [], [], []
        f = f0.copy()

        def add(g_idx, g_val, gap):
            # penalty energy 1/2 kp (g.u - gap)^2
            for a in range(len(g_idx)):
                for b in range(len(g_idx)):
                    rows.append(g_idx[a]); cols.append(g_idx[b]); vals.append(kp * g_val[a] * g_val[b])
            for a in range(len(g_idx)):
                f[g_idx[a]] += kp * gap * g_val[a]

        # collar: penetration = (v + phi (z - zs)) sin th + ux cos th + uy sin th - dc
        for j in outer[act_o]:
            c, s_ = math.cos(pth[j]), math.sin(pth[j])
            add([trip[j, 0], trip[j, 1], iv, ip], [c, s_, s_, s_ * (pz[j] - Z_SCREW)], dc)
        # barrel: penetration = -(ux cos th + uy sin th) - clr/2
        for j in inner[act_i]:
            c, s_ = math.cos(pth[j]), math.sin(pth[j])
            add([trip[j, 0], trip[j, 1]], [-c, -s_], clr / 2)
        A = base + csr_matrix((vals, (rows, cols)), shape=(N, N))
        free = np.setdiff1d(np.arange(N), fixed)
        u = np.zeros(N)
        u[free] = spsolve(A[free][:, free].tocsc(), f[free])
        v, phi = u[iv], u[ip]
        pen_o = (v + phi * (pz[outer] - Z_SCREW)) * np.sin(pth[outer]) + u[trip[outer, 0]] * np.cos(pth[outer]) \
            + u[trip[outer, 1]] * np.sin(pth[outer]) - dc
        pen_i = -(u[trip[inner, 0]] * np.cos(pth[inner]) + u[trip[inner, 1]] * np.sin(pth[inner])) - clr / 2
        new_o, new_i = pen_o > 0, pen_i > 0
        if verbose:
            print(it, act_o.sum(), act_i.sum(), new_o.sum(), new_i.sum(), "v %.5f phi %.2e" % (v, phi))
        if (new_o == act_o).all() and (new_i == act_i).all():
            break
        act_o, act_i = new_o, new_i
    else:
        print("active set did not settle", file=sys.stderr)
    # results
    F_o = kp * pen_o * act_o
    F_i = kp * pen_i * act_i
    barrel_N = 2 * float((F_i * np.sin(pth[inner])).sum())                 # per finger (both x halves)
    squeeze_N = 2 * float((F_o * np.sin(pth[outer])).sum())
    zc_barrel = float((F_i * pz[inner]).sum() / F_i.sum()) if F_i.sum() > 0 else None
    z_band = pz[outer][act_o]
    # stresses at quadrature points
    uh = u[:n]
    ip_ = basis.interpolate(uh)
    gr = ip_.grad                                                          # (3, 3, nel, nqp)
    eps = 0.5 * (gr + np.transpose(gr, (1, 0, 2, 3)))
    tr = eps[0, 0] + eps[1, 1] + eps[2, 2]
    sig = 2 * mu * eps
    for a in range(3):
        sig[a, a] += lam * tr
    sxx, syy, szz = sig[0, 0], sig[1, 1], sig[2, 2]
    sxy, syz, sxz = sig[0, 1], sig[1, 2], sig[0, 2]
    vm = np.sqrt(0.5 * ((sxx - syy) ** 2 + (syy - szz) ** 2 + (szz - sxx) ** 2) + 3 * (sxy**2 + syz**2 + sxz**2))
    qx = basis.mapping.F(basis.quadrature[0])                              # (3, nel, nqp)
    qr = np.hypot(qx[0], qx[1])
    qz = qx[2]
    qy = qx[1]
    in_sleeve = (qr > bore_r - 1e-6) & (qr < SLEEVE_R + 1e-6)
    # the finger's body: above the cut's end by 1.5 mm (clear of its corner), below the band
    body = in_sleeve & (qz > Z_ROOT + 1.5) & (qz < BAND[0])
    corner = in_sleeve & (qz > Z_ROOT - 2.0) & (qz < Z_ROOT + 1.5)
    out = dict(barrel=barrel, kerf=kerf, clr=clr, dc=dc, fb=fb, iterations=it + 1,
               squeeze_per_finger_N=round(squeeze_N, 1), barrel_per_finger_N=round(barrel_N, 1),
               barrel_contact_z_mm=None if zc_barrel is None else round(zc_barrel, 2),
               barrel_contact_points=int(act_i.sum()), collar_contact_z_mm=[round(float(z_band.min()), 2),
                                                                             round(float(z_band.max()), 2)],
               collar_v_mm=round(float(v), 5), collar_rock_mrad=round(float(phi) * 1000, 4),
               body_vm_max_MPa=round(float(vm[body].max()), 1), body_szz_min_MPa=round(float(szz[body].min()), 1),
               body_szz_max_MPa=round(float(szz[body].max()), 1),
               cut_end_vm_max_MPa=round(float(vm[corner].max()), 1), all_vm_max_MPa=round(float(vm.max()), 1),
               ndofs=int(n))
    if act_i.any():
        zz, tt = pz[inner][act_i], np.degrees(pth[inner][act_i])
        out.update(barrel_patch_z_mm=[round(float(zz.min()), 2), round(float(zz.max()), 2)],
                   barrel_patch_theta_deg=[round(float(tt.min()), 1), round(float(tt.max()), 1)])
    # the finger's closure: the crown's inward motion at the top and at the band's bottom
    crown = np.isclose(pth, math.pi / 2, atol=1e-6) & np.isclose(pr, bore_r, atol=1e-6)
    for zz, name in ((Z_TOP - EDGE_BREAK, "close_top_um"), (BAND[0], "close_band_bottom_um")):
        j = np.nonzero(crown & np.isclose(pz, zz, atol=1e-6))[0]
        if j.size:
            out[name] = round(-float(u[trip[j[0], 1]]) * 1000, 2)
    return out


if __name__ == "__main__":
    if "--quick" in sys.argv:
        print(json.dumps(solve(nth=10, nwall=2, verbose=True), indent=1))
        sys.exit()
    runs = []
    MESH = dict(nth=10, nwall=2)
    for nth, nwall in ((10, 2), (14, 3)):                     # mesh check
        r = solve(barrel=27.0, kerf=1.3, clr=0.05, dc=0.03, fb=833.0, nth=nth, nwall=nwall)
        r["case"] = "mesh %d x %d" % (nth, nwall)
        print(r["case"], r["barrel_per_finger_N"], r["body_vm_max_MPa"], r["ndofs"], flush=True)
        runs.append(r)
    for dc in (0.01, 0.06):                                   # the collar's own clearance on the sleeve
        r = solve(barrel=27.0, kerf=1.3, clr=0.05, dc=dc, fb=833.0, **MESH)
        r["case"] = "collar clearance %.2f" % dc
        print(r["case"], r["barrel_per_finger_N"], flush=True)
        runs.append(r)
    for barrel in (25.6, 27.0, 29.5):
        for clr in (0.03, 0.05):
            for fb in (500.0, 833.0, 1250.0, 2500.0):
                r = solve(barrel=barrel, kerf=1.3, clr=clr, dc=0.03, fb=fb, **MESH)
                r["case"] = "sweep"
                print(barrel, clr, fb, "->", r["barrel_per_finger_N"], r["body_vm_max_MPa"], r["cut_end_vm_max_MPa"],
                      flush=True)
                runs.append(r)
        r = solve(barrel=barrel, kerf=1.3, clr=5.0, dc=0.03, fb=833.0, **MESH)   # no barrel in the bore
        r["case"] = "no barrel"
        print(barrel, "no barrel ->", r["body_vm_max_MPa"], r["cut_end_vm_max_MPa"], r.get("close_top_um"), flush=True)
        runs.append(r)
    (HERE / "fe_model.json").write_text(json.dumps(runs, indent=1) + "\n")
