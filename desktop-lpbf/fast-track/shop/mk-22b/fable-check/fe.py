"""MK-22b: a contact model of one quarter of the sawn sleeve (Fable, Dec 30). Written without reading
recheck/fe_model.py or sleeve_fea.py. Quarter: theta from the kerf face to the crown (x = 0 plane)."""
import sys, json, math
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from skfem import MeshHex, MeshHex2, Basis, ElementVector, ElementHex2, asm
from skfem.models.elasticity import linear_elasticity, lame_parameters

E, NU = 68900.0, 0.33
RO = 34.96/2
Z_LIP, Z_FL, Z_SLOT, Z_TOP = 3.0, 8.0, 10.0, 36.0
Z_COL0, Z_SCREW = 21.0, 28.5
R_FL = 35.0
KERF = 1.3

def build(d, c, nth=14):
    ri = d/2 + c
    thk = math.asin(KERF/2/((ri+RO)/2))
    r = np.r_[np.linspace(ri, RO, 3), RO + (R_FL-RO)*np.array([0.2, 0.5, 1.0])]
    th = np.linspace(thk, math.pi/2, nth+1)
    z = np.r_[0.0, 3.0, np.linspace(3, 8, 4)[1:], 9.0, 10.0, np.linspace(10, 21, 9)[1:], np.linspace(21, 36, 11)[1:]]
    m = MeshHex.init_tensor(r, th, z)
    mid = m.p[:, m.t].mean(axis=1)
    m = m.remove_elements(np.nonzero((mid[0] > RO) & (mid[2] > Z_FL))[0])
    m2 = MeshHex2.from_mesh(m)
    p = m2.doflocs
    q = np.vstack([p[0]*np.cos(p[1]), p[0]*np.sin(p[1]), p[2]])
    m2 = MeshHex2(q, m2.t)
    basis = Basis(m2, ElementVector(ElementHex2()))
    K = asm(linear_elasticity(*lame_parameters(E, NU)), basis).tocsr()
    trip = np.hstack([basis.nodal_dofs, basis.edge_dofs, basis.facet_dofs, basis.interior_dofs])
    X = basis.doflocs[:, trip[0]]
    assert np.allclose(X, basis.doflocs[:, trip[2]])
    rr, tt, zz = np.hypot(X[0], X[1]), np.arctan2(X[1], X[0]), X[2]
    return dict(basis=basis, K=K, trip=trip, r=rr, th=tt, z=zz, ri=ri, thk=thk, c=c, d=d)

def solve(M, W, dR=0.035, barrel=True, rock=True, kp=2e6, verbose=False):
    """W: force on one whole collar half (N). The quarter model carries W/2."""
    K, trip, rr, tt, zz, ri, c = M["K"], M["trip"], M["r"], M["th"], M["z"], M["ri"], M["c"]
    n = K.shape[0]
    tol = 1e-6
    fixed = []
    fixed += list(trip[:, zz < tol].ravel())                         # on the input plate
    fixed += list(trip[:, rr > R_FL - tol].ravel())                  # the screw circle
    fixed += list(trip[0, np.abs(tt - math.pi/2) < 1e-9])            # x = 0 symmetry
    fixed += list(trip[1, (np.abs(tt - M["thk"]) < 1e-9) & (zz < Z_SLOT + tol)])   # uncut below the saw cut's end
    fixed = np.unique(fixed)
    outer = np.nonzero((np.abs(rr - RO) < tol) & (zz > Z_COL0 - tol))[0]
    inner = np.nonzero((np.abs(rr - ri) < tol) & (zz > Z_LIP - tol))[0]
    iU, iP = n, n + 1
    nt = n + 2
    def rows(nodes, collar):
        # gap = g0 + a.x ; inward displacement v = -(cos, sin).u
        cs, sn = np.cos(tt[nodes]), np.sin(tt[nodes])
        I = np.repeat(np.arange(len(nodes)), 2)
        J = np.c_[trip[0, nodes], trip[1, nodes]].ravel()
        if collar:
            V = np.c_[-cs, -sn].ravel()
            A = sp.coo_matrix((V, (I, J)), shape=(len(nodes), nt)).tolil()
            A[:, iU] = (-sn)[:, None]
            A[:, iP] = (-sn*(zz[nodes] - Z_SCREW))[:, None]
            g0 = np.full(len(nodes), dR)
        else:
            V = np.c_[cs, sn].ravel()
            A = sp.coo_matrix((V, (I, J)), shape=(len(nodes), nt))
            g0 = np.full(len(nodes), c)
        return A.tocsr(), g0
    Ac, gc = rows(outer, True)
    Ab, gb = rows(inner, False)
    Kx = sp.bmat([[K, None], [None, sp.csr_matrix((2, 2))]]).tocsr()
    f = np.zeros(nt); f[iU] = W/2
    fx = list(fixed) + ([] if rock else [iP])
    free = np.setdiff1d(np.arange(nt), fx)
    actc = np.zeros(len(outer), bool); actc[np.argmax(np.sin(tt[outer]) - 1e-3*np.abs(zz[outer]-Z_SCREW))] = True
    actc |= (np.sin(tt[outer]) > 0.999)
    actb = np.zeros(len(inner), bool)
    x = np.zeros(nt)
    for it in range(60):
        A = sp.vstack([Ac[actc], Ab[actb]]).tocsr() if actb.any() else Ac[actc]
        g0 = np.r_[gc[actc], gb[actb]] if actb.any() else gc[actc]
        Kt = (Kx + kp*(A.T @ A)).tocsr()
        rhs = f - kp*(A.T @ g0)
        if rock and A.shape[0] and np.ptp(zz[outer][actc]) < 1e-9:
            Kt = Kt + sp.coo_matrix(([1e-3], ([iP], [iP])), shape=(nt, nt)).tocsr()
        x = np.zeros(nt)
        x[free] = spsolve(Kt[free][:, free].tocsc(), rhs[free])
        gapc = gc + Ac @ x
        gapb = gb + Ab @ x
        nc, nb = gapc < 0, (gapb < 0) if barrel else np.zeros(len(inner), bool)
        ch = (nc != actc).sum() + (nb != actb).sum()
        if verbose: print(it, actc.sum(), actb.sum(), ch)
        if ch == 0: break
        if not nc.any(): nc = actc      # keep the collar on
        actc, actb = nc, nb
    Fc = -kp*gapc*actc; Fb = -kp*gapb*actb
    out = dict(W=W, iters=it, U=x[iU], rock_mrad=1e3*x[iP],
               collar_y=2*float((Fc*np.sin(tt[outer])).sum()),
               N=2*float((Fb*np.sin(tt[inner])).sum()),
               v_top_crown=float(max(c - gapb[(zz[inner] > Z_TOP - tol)].min(), 0) if True else 0),
               v_max=float((c - gapb).max()))
    if actb.any():
        zc = zz[inner][actb]; th = tt[inner][actb]
        out.update(z_lo=float(zc.min()), z_hi=float(zc.max()), half_angle_deg=float(90 - np.degrees(th.min())),
                   z_centroid=float((Fb*zz[inner]).sum()/Fb.sum()))
    if actc.any():
        out.update(collar_half_angle_deg=float(90 - np.degrees(tt[outer][actc].min())),
                   collar_z_centroid=float((Fc*zz[outer]).sum()/Fc.sum()))
    # stress at the quadrature points
    b = M["basis"]
    ui = b.interpolate(x[:n])
    G = ui.grad
    eps = 0.5*(G + np.swapaxes(G, 0, 1))
    lam, mu = lame_parameters(E, NU)
    tr = eps[0, 0] + eps[1, 1] + eps[2, 2]
    s = 2*mu*eps
    for i in range(3): s[i, i] = s[i, i] + lam*tr
    vm = np.sqrt(0.5*((s[0,0]-s[1,1])**2 + (s[1,1]-s[2,2])**2 + (s[2,2]-s[0,0])**2) + 3*(s[0,1]**2 + s[1,2]**2 + s[0,2]**2))
    gx = b.global_coordinates().value
    gr = np.hypot(gx[0], gx[1]); gz = gx[2]; gth = np.degrees(np.arctan2(gx[1], gx[0]))
    fing = (gr < RO + 1e-6)
    body = fing & (gz > 11.0) & (gz < 20.0)
    root = fing & (gz > 8.0) & (gz <= 11.0)
    slot = root & (gth < 12)
    band = fing & (gz >= 20.0)
    out.update(vm_body=float(vm[body].max()), vm_root=float(vm[root & ~slot].max()), vm_slot_end=float(vm[slot].max()),
               vm_band=float(vm[band].max()), szz_crown_root=float(s[2,2][root & (gth > 80)].max()),
               szz_cut_edge_root=float(s[2,2][root & (gth < 12)].min()))
    return out

if __name__ == "__main__":
    res = {}
    for d in (25.6, 27.0, 29.5):
        for c in (0.025, 0.015):
            M = build(d, c)
            key = f"{d}_{c}"
            res[key] = {}
            e = solve(M, 1000.0, barrel=False)
            res[key]["empty_1kN"] = e
            print(f"d={d} c={c} dof={M['K'].shape[0]} EMPTY 1 kN: tip closes {e['v_max']*1e3:.1f} um -> {1/e['v_max']:.1f} kN/mm; "
                  f"body {e['vm_body']:.0f} root {e['vm_root']:.0f} slot end {e['vm_slot_end']:.0f} band {e['vm_band']:.0f} MPa; "
                  f"collar half-angle {e['collar_half_angle_deg']:.0f} deg, rock {e['rock_mrad']:.2f} mrad", flush=True)
            for T in (0.75, 1.00, 1.25, 1.50):
                for Kf in (0.15, 0.20, 0.25):
                    W = 2*T*1000/(Kf*6)
                    o = solve(M, W)
                    res[key][f"T{T}_K{Kf}"] = o
                    if Kf == 0.20 or (Kf, T) in ((0.25, 1.0), (0.15, 1.25)):
                        print(f"   T={T:.2f} K={Kf} W={W:.0f}: N={o['N']:.0f} N  patch z {o.get('z_lo', 0):.1f}-{o.get('z_hi', 0):.1f} "
                              f"half-angle {o.get('half_angle_deg', 0):.0f} deg; body {o['vm_body']:.0f} root {o['vm_root']:.0f} "
                              f"slot {o['vm_slot_end']:.0f} band {o['vm_band']:.0f} MPa; it {o['iters']}", flush=True)
    json.dump(res, open(__file__.replace("fe.py", "fe.json"), "w"), indent=1)
