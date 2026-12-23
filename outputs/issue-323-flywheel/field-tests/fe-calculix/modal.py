"""Spinning-disk modal analysis helpers (CalculiX C3D20R full-360 model + Kirchhoff theory).

- run_modal(): gmsh revolved annulus, inner edge clamped (all nodes at r = a, through the
  thickness), optional *STATIC NLGEOM CENTRIF prestress step, then *FREQUENCY in a
  PERTURBATION step. Modes are classified from the .frd mode shapes: nodal diameters n from a
  Fourier fit around the rim, nodal circles s from sign changes along a radius, and
  out-of-plane fraction from mid-plane displacements.
- Kirchhoff annular-plate (inner clamped, outer free) Bessel characteristic equation, and
  first-order (Rayleigh) Southwell coefficients from the plane-stress membrane field.
"""
import shutil

import numpy as np
from scipy.optimize import brentq
from scipy.special import iv, ivp, jv, jvp, kv, kvp, yv, yvp

import fecommon as fc

NHARM = 12


def write_modal_deck(path, nodes, conn, a, E, nu, rho, omega, nmodes, extra_steps="", heading=""):
    clamp = np.where(np.abs(np.hypot(nodes[:, 0], nodes[:, 1]) - a) < 1e-5 * a)[0]
    with open(path, "w") as f:
        f.write("*HEADING\n%s\n" % heading)
        fc.write_nodes_elems(f, nodes, conn, "C3D20R")
        fc.write_nset(f, "Nclamp", clamp)
        f.write("*BOUNDARY\nNclamp, 1, 3\n")
        fc.write_material(f, E, nu, rho, "DISK")
        f.write("*SOLID SECTION, ELSET=Eall, MATERIAL=DISK\n")
        if omega > 0:
            f.write("*STEP, NLGEOM\n*STATIC\n1., 1.\n*DLOAD\nEall, CENTRIF, %.8g, 0., 0., 0., 0., 0., 1.\n"
                    "*NODE FILE\nU\n*EL FILE\nS\n*END STEP\n" % omega**2)
            f.write("*STEP, PERTURBATION\n")
        else:
            f.write("*STEP\n")
        f.write("*FREQUENCY%s\n%d\n*NODE FILE\nU\n*END STEP\n"
                % (", STORAGE=YES" if extra_steps else "", nmodes))
        f.write(extra_steps)
    return len(clamp)


def classify(fnodes, blocks, a, b, t):
    """Classify every DISP block that belongs to a *FREQUENCY step (value = frequency)."""
    ids = np.array(sorted(fnodes))
    X = np.array([fnodes[i] for i in ids])
    r = np.hypot(X[:, 0], X[:, 1])
    th = np.arctan2(X[:, 1], X[:, 0])
    z = X[:, 2]
    tol = 1e-5 * b  # gmsh revolve places nodes within ~1e-6 b of the nominal radius
    zmid = np.abs(z) < tol
    rim = zmid & (np.abs(r - b) < tol)
    out = []
    for blk in blocks:
        if blk["name"] not in ("DISP",):
            continue
        U = np.array([blk["data"].get(i, np.zeros(3))[:3] for i in ids])
        ur = U[:, 0] * np.cos(th) + U[:, 1] * np.sin(th)
        ut = -U[:, 0] * np.sin(th) + U[:, 1] * np.cos(th)
        uz = U[:, 2]
        tot = np.sum(ur[zmid]**2 + ut[zmid]**2 + uz[zmid]**2) + 1e-300
        fz = np.sum(uz[zmid]**2) / tot
        thr = th[rim]
        powk = np.zeros(NHARM + 1)
        for comp in (ur, ut, uz):
            v = comp[rim]
            for k in range(NHARM + 1):
                c, s = np.cos(k * thr), np.sin(k * thr)
                powk[k] += (np.dot(v, c)**2 + np.dot(v, s)**2) / (1.0 if k else 2.0)
        n = int(np.argmax(powk))
        purity = powk[n] / powk.sum()
        # nodal circles along the radius through the rim antinode (flexural modes)
        comp = uz if fz > 0.5 else ur
        i_rim = np.where(rim)[0]
        th0 = th[i_rim[np.argmax(np.abs(comp[i_rim]))]]
        ray = zmid & (np.abs(np.angle(np.exp(1j * (th - th0)))) < 1e-4)
        rr = r[ray]
        vv = comp[ray][np.argsort(rr)]
        vmax = np.max(np.abs(vv)) + 1e-300
        sig = vv[np.abs(vv) > 0.02 * vmax]
        s = int(np.sum(np.diff(np.sign(sig)) != 0))
        out.append({"mode": blk["mode"], "f_hz": blk["value"], "n": n, "s": s, "fz": fz,
                    "purity": purity, "kind": "flexural" if fz > 0.5 else "in-plane"})
    return out


def run_modal(tag, a, b, t, nr, nz, nc, E, nu, rho, omega, nmodes=24, keep_deck=None,
              extra_steps="", subdir="modal", reuse=False):
    nodes, conn = fc.mesh_revolved_annulus(a, b, t, nr, nz, nc)
    d = fc.RUNROOT / subdir / tag
    job = tag
    if reuse and (d / (job + ".frd")).exists() and (d / (job + ".log")).exists():
        ok, dt, log = True, float("nan"), (d / (job + ".log")).read_text()  # re-classify an existing run
    else:
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True)
        write_modal_deck(d / (job + ".inp"), nodes, conn, a, E, nu, rho, omega, nmodes, extra_steps,
                         heading="issue 323 spinning disk a=%g b=%g t=%g Omega=%g rad/s C3D20R nr=%d nz=%d nc=%d"
                                 % (a, b, t, omega, nr, nz, nc))
        ok, dt, log = fc.run_ccx(d, job)
    if keep_deck is not None:
        fc.save_deck(d / (job + ".inp"), keep_deck)
    if not ok:
        return {"ok": False, "log": log[-3000:], "dir": str(d), "runtime_s": dt}
    fnodes, blocks = fc.read_frd(d / (job + ".frd"))
    # frequency-step DISP blocks are the ones carrying a mode number
    fblocks = [bk for bk in blocks if bk["name"] == "DISP" and bk["mode"] is not None]
    modes = classify(fnodes, fblocks, a, b, t)
    return {"ok": True, "modes": modes, "dof": 3 * len(nodes), "n_elem": len(conn), "runtime_s": dt,
            "dir": str(d), "log": log[-1500:]}


def family(modes, n, s=0, kind="flexural"):
    """Mean frequency of the (n, s) flexural family (pairs for n >= 1) and the pair split."""
    fs = sorted(m["f_hz"] for m in modes if m["n"] == n and m["s"] == s and m["kind"] == kind)
    if not fs:
        return np.nan, np.nan, 0
    if n == 0:
        return fs[0], 0.0, 1
    pair = fs[:2]
    return float(np.mean(pair)), float(pair[-1] - pair[0]), len(fs)


# --------------------------------------------------------------------------- Kirchhoff theory
_F = (jv, yv, iv, kv)
_FP = (jvp, yvp, ivp, kvp)


def _basis(n, beta, x, funcs=(0, 1, 2, 3)):
    """Rows: derivative order 0..3 w.r.t. rho of F_j(beta*rho) at rho = x."""
    out = np.zeros((4, len(funcs)))
    for jj, j in enumerate(funcs):
        out[0, jj] = _F[j](n, beta * x)
        for m in (1, 2, 3):
            out[m, jj] = _FP[j](n, beta * x, m) * beta**m
    return out


def _free_rows(B, n, nu, x=1.0):
    W, W1, W2, W3 = B
    m_r = W2 + nu * (W1 / x - n**2 * W / x**2)
    v_r = W3 + W2 / x - (1 + (2 - nu) * n**2) * W1 / x**2 + (3 - nu) * n**2 * W / x**3
    return m_r, v_r


def char_matrix(beta, n, nu, alpha, kind="CF_annulus"):
    if kind == "CF_annulus":      # clamped at rho = alpha, free at rho = 1
        Ba = _basis(n, beta, alpha)
        B1 = _basis(n, beta, 1.0)
        m_r, v_r = _free_rows(B1, n, nu)
        M = np.vstack([Ba[0], Ba[1], m_r, v_r])
    elif kind == "clamped_solid":
        B1 = _basis(n, beta, 1.0, funcs=(0, 2))
        M = np.vstack([B1[0], B1[1]])
    elif kind == "free_solid":
        B1 = _basis(n, beta, 1.0, funcs=(0, 2))
        M = np.vstack(_free_rows(B1, n, nu))
    else:
        raise ValueError(kind)
    # column scaling keeps the determinant well conditioned
    M = M / (np.max(np.abs(M), axis=0) + 1e-300)
    return M


def lambda2_roots(n, nu, alpha=0.2, kind="CF_annulus", beta_max=9.0, nroots=3):
    bs = np.linspace(0.3, beta_max, 3000)
    dets = np.array([np.linalg.det(char_matrix(x, n, nu, alpha, kind)) for x in bs])
    roots = []
    for i in range(len(bs) - 1):
        if np.sign(dets[i]) != np.sign(dets[i + 1]):
            x0 = brentq(lambda x: np.linalg.det(char_matrix(x, n, nu, alpha, kind)), bs[i], bs[i + 1])
            # reject sign flips that are poles/discontinuities: check |det| small vs neighbours
            if abs(np.linalg.det(char_matrix(x0, n, nu, alpha, kind))) < 1e-6:
                roots.append(x0**2)
        if len(roots) >= nroots:
            break
    return roots


def mode_shape(n, nu, alpha, lam2, npts=2001):
    beta = np.sqrt(lam2)
    M = char_matrix(beta, n, nu, alpha)
    # undo column scaling for the null vector
    Ba = _basis(n, beta, alpha)
    B1 = _basis(n, beta, 1.0)
    m_r, v_r = _free_rows(B1, n, nu)
    Mraw = np.vstack([Ba[0], Ba[1], m_r, v_r])
    scale = np.max(np.abs(Mraw), axis=0)
    _, _, vt = np.linalg.svd(M)
    c = vt[-1] / scale
    x = np.linspace(alpha, 1.0, npts)
    W = np.zeros_like(x)
    W1 = np.zeros_like(x)
    for j in range(4):
        W += c[j] * _F[j](n, beta * x)
        W1 += c[j] * _FP[j](n, beta * x, 1) * beta
    return x, W, W1


def membrane_hub_fixed(x, nu, alpha):
    """sigma/(rho Omega^2 b^2) of a spinning annulus with u_r = 0 at rho = alpha, free at rho = 1."""
    # sigma_r = A + B/x^2 - (3+nu)/8 x^2 ; sigma_t = A - B/x^2 - (1+3nu)/8 x^2  (normalised)
    M = np.array([[(1 - nu), -(1 + nu) / alpha**2], [1.0, 1.0]])
    rhs = np.array([(1 - nu**2) * alpha**2 / 8, (3 + nu) / 8])
    A, B = np.linalg.solve(M, rhs)
    sr = A + B / x**2 - (3 + nu) / 8 * x**2
    st = A - B / x**2 - (1 + 3 * nu) / 8 * x**2
    return sr, st


def southwell_rayleigh(n, nu, alpha, lam2):
    x, W, W1 = mode_shape(n, nu, alpha, lam2)
    sr, st = membrane_hub_fixed(x, nu, alpha)
    num = np.trapezoid((sr * W1**2 + st * n**2 * W**2 / x**2) * x, x)
    den = np.trapezoid(W**2 * x, x)
    return num / den
