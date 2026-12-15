"""Full-field elastic homogenization of textured bcc-Fe polycrystals with the Moulinec-Suquet (1998)
basic FFT scheme, written here because the DAMASK 3.1.0 conda-forge solver would not run on the
runner (see RESULTS.md). Periodic 32^3 voxel cell, 100 Voronoi grains, experimental single-crystal
constants of Fe (Rayne & Chandrasekhar 1961). For each texture we apply the six unit macro-strains,
assemble the effective stiffness C_eff, invert it, and read Young's modulus along z (disk normal, ND)
and along x (in-plane, RD). Voigt and Reuss bounds of the same sampled grains are given for comparison.
Run: OMP_NUM_THREADS=2 /tmp/sci/bin/python fft_homogenization.py
"""
import json
import pathlib
import time

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Rot

HERE = pathlib.Path(__file__).resolve().parent
N, NG = 32, 100
C11, C12, C44 = 231.4, 134.7, 116.4


def cubic_C():
    C = np.zeros((3, 3, 3, 3))
    for i in range(3):
        for j in range(3):
            for k in range(3):
                for l in range(3):
                    if i == j == k == l:
                        C[i, j, k, l] = C11
                    elif i == j and k == l:
                        C[i, j, k, l] = C12
                    elif (i == k and j == l) or (i == l and j == k):
                        C[i, j, k, l] = C44
    return C


def rotate(C, R):
    return np.einsum("ip,jq,kr,ls,pqrs->ijkl", R, R, R, R, C)


def orientations(kind, n, rng, sigma_deg=10.0):
    """Rotation matrices mapping crystal -> sample frame."""
    if kind == "random":
        return Rot.random(n, random_state=rng).as_matrix()
    d = {"<111>||ND fibre (10 deg)": np.array([1, 1, 1]) / np.sqrt(3), "<100>||ND fibre (10 deg)": np.array([0, 0, 1.0])}[kind]
    align, _ = Rot.align_vectors([[0, 0, 1.0]], [d])            # crystal fibre axis -> sample z
    spin = Rot.from_euler("z", rng.uniform(0, 2 * np.pi, n)[:, None])     # free rotation about the fibre
    ax = rng.normal(size=(n, 3)); ax /= np.linalg.norm(ax, axis=1, keepdims=True)
    tilt = Rot.from_rotvec(ax * np.radians(rng.normal(0, sigma_deg, n))[:, None])
    return (tilt * spin * align).as_matrix()


def voronoi(n, ng, rng):
    seeds = rng.uniform(0, 1, (ng, 3))
    imgs = np.concatenate([seeds + np.array(s) for s in np.array(np.meshgrid([-1, 0, 1], [-1, 0, 1], [-1, 0, 1])).T.reshape(-1, 3)])
    tree = cKDTree(imgs)
    g = (np.arange(n) + 0.5) / n
    X = np.stack(np.meshgrid(g, g, g, indexing="ij"), -1).reshape(-1, 3)
    _, idx = tree.query(X)
    return (idx % ng).reshape(n, n, n)


def green(n, lam0, mu0):
    f = np.fft.fftfreq(n) * n
    xi = np.stack(np.meshgrid(f, f, f, indexing="ij"), -1)
    q2 = (xi**2).sum(-1)
    q2[0, 0, 0] = 1.0
    d = np.eye(3)
    t1 = (np.einsum("ki,...h,...j->...khij", d, xi, xi) + np.einsum("hi,...k,...j->...khij", d, xi, xi)
          + np.einsum("kj,...h,...i->...khij", d, xi, xi) + np.einsum("hj,...k,...i->...khij", d, xi, xi)) / (4 * mu0 * q2[..., None, None, None, None])
    t2 = (lam0 + mu0) / (mu0 * (lam0 + 2 * mu0)) * np.einsum("...i,...j,...k,...h->...khij", xi, xi, xi, xi) / (q2**2)[..., None, None, None, None]
    G = t1 - t2
    G[0, 0, 0] = 0.0
    return G


def solve(Cvox, G, E, tol=1e-6, maxit=300):
    """Basic scheme: eps_hat <- eps_hat - Gamma0 : sigma_hat, mean strain held at E.
    numpy's FFT is unnormalised, so the zero-frequency term is N^3 times the mean.
    Stops when the strain field changes by less than tol (relative, RMS) between iterations."""
    nvox = Cvox.shape[0] * Cvox.shape[1] * Cvox.shape[2]
    eps = np.broadcast_to(E, Cvox.shape[:3] + (3, 3)).copy()
    for it in range(maxit):
        sig = np.einsum("...ijkl,...kl->...ij", Cvox, eps)
        sh = np.fft.fftn(sig, axes=(0, 1, 2))
        eh = np.fft.fftn(eps, axes=(0, 1, 2)) - np.einsum("...khij,...ij->...kh", G, sh)
        eh[0, 0, 0] = E * nvox
        new = np.fft.ifftn(eh, axes=(0, 1, 2)).real
        err = np.sqrt(((new - eps) ** 2).mean()) / np.linalg.norm(E)
        eps = new
        if err < tol:
            break
    sig = np.einsum("...ijkl,...kl->...ij", Cvox, eps)
    return sig.reshape(-1, 3, 3).mean(0), it, err


def mandel(C):
    """4th-order tensor -> 6x6 Mandel matrix."""
    pairs = [(0, 0), (1, 1), (2, 2), (1, 2), (0, 2), (0, 1)]
    M = np.zeros((6, 6))
    for a, (i, j) in enumerate(pairs):
        for b, (k, l) in enumerate(pairs):
            M[a, b] = C[i, j, k, l] * (np.sqrt(2) if a > 2 else 1) * (np.sqrt(2) if b > 2 else 1)
    return M


def E_dirs(M):
    S = np.linalg.inv(M)
    return 1 / S[2, 2], 1 / S[0, 0]


def main():
    C0 = cubic_C()
    out = []
    for kind in ["random", "<111>||ND fibre (10 deg)", "<100>||ND fibre (10 deg)"]:
        for seed in [0, 1]:
            rng = np.random.default_rng(seed)
            grains = voronoi(N, NG, rng)
            Rm = orientations(kind, NG, rng)
            Cg = np.array([rotate(C0, R) for R in Rm])
            Cvox = Cg[grains]
            # volume-weighted Voigt and Reuss of the same grains
            vf = np.bincount(grains.ravel(), minlength=NG) / grains.size
            MV = np.einsum("g,gab->ab", vf, np.array([mandel(c) for c in Cg]))
            MR = np.linalg.inv(np.einsum("g,gab->ab", vf, np.array([np.linalg.inv(mandel(c)) for c in Cg])))
            lam0, mu0 = C12, (C11 - C12 + 2 * C44) / 4      # mid-range isotropic reference
            G = green(N, lam0, mu0)
            t0 = time.time()
            Ceff = np.zeros((3, 3, 3, 3))
            its = []
            for (k, l) in [(0, 0), (1, 1), (2, 2), (1, 2), (0, 2), (0, 1)]:
                E = np.zeros((3, 3)); E[k, l] = E[l, k] = 1.0
                S, it, err = solve(Cvox, G, E)
                its.append(it)
                Ceff[:, :, k, l] = S
                Ceff[:, :, l, k] = S
            M = mandel(Ceff)
            M = 0.5 * (M + M.T)
            Ez, Ex = E_dirs(M)
            EzV, ExV = E_dirs(MV)
            EzR, ExR = E_dirs(MR)
            rec = {"texture": kind, "seed": seed, "E_axial_fft": Ez, "E_inplane_fft": Ex,
                   "E_axial_V": EzV, "E_axial_R": EzR, "E_axial_H": (EzV + EzR) / 2,
                   "E_inplane_V": ExV, "E_inplane_R": ExR, "E_inplane_H": (ExV + ExR) / 2,
                   "iterations": its, "runtime_s": time.time() - t0}
            print(json.dumps({k: (round(v, 2) if isinstance(v, float) else v) for k, v in rec.items()}), flush=True)
            out.append(rec)
    summ = []
    for kind in ["random", "<111>||ND fibre (10 deg)", "<100>||ND fibre (10 deg)"]:
        rs = [r for r in out if r["texture"] == kind]
        row = {"texture": kind}
        for key in ["E_axial_fft", "E_axial_V", "E_axial_R", "E_axial_H", "E_inplane_fft", "E_inplane_V", "E_inplane_R", "E_inplane_H"]:
            row[key] = float(np.mean([r[key] for r in rs]))
        row["fft_minus_hill_axial_pct"] = 100 * (row["E_axial_fft"] / row["E_axial_H"] - 1)
        row["fft_minus_hill_inplane_pct"] = 100 * (row["E_inplane_fft"] / row["E_inplane_H"] - 1)
        summ.append(row)
        print(row)
    (HERE / "fft_homogenization_results.json").write_text(json.dumps({"setup": {"cells": N, "grains": NG, "C_GPa": [C11, C12, C44],
                                                                               "scheme": "Moulinec-Suquet basic, isotropic reference lam0=C12, mu0=(C11-C12+2C44)/4"},
                                                                     "runs": out, "summary": summ}, indent=2) + "\n")


if __name__ == "__main__":
    main()
