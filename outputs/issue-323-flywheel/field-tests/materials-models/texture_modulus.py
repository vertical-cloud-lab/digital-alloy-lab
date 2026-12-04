#!/usr/bin/env python
"""Issue #323, task 2: crystallographic texture -> effective Young's modulus of a flywheel disk.

Orientation sets are built with orix (Rotation.random, Rotation.from_align_vectors,
Rotation.from_axes_angles). The single-crystal stiffness (experimental, crystal frame) is rotated
into the sample frame for every grain, then averaged:
  Voigt  C_V = <C>,  Reuss  S_R = <S>,  Hill  C_H = (C_V + S_R^-1)/2   (tensor Hill average).
Directional modulus along unit vector n: 1/E(n) = a^T S a with a = (n1^2, n2^2, n3^2, n2n3, n1n3, n1n2).
Sample frame: z = ND = disk axis (axial), x = RD and y = TD lie in the disk plane.

Writes texture_modulus_results.json and fig_texture_modulus.png next to this script.
"""
import json
from pathlib import Path

import numpy as np
from orix.quaternion import Rotation
from orix.vector import Vector3d

HERE = Path(__file__).resolve().parent
N = 20000
RNG_SEED = 323
SPREAD_DEG = 10.0  # Gaussian spread (1 sigma, about random axes) added to the ideal fibres

C_FE = dict(sym="cubic", C11=231.4, C12=134.7, C44=116.4)              # Rayne & Chandrasekhar 1961
C_TI = dict(sym="hex", C11=162.4, C12=92.0, C13=69.0, C33=180.7, C44=46.7)  # Fisher & Renken 1964
RHO = {"Fe": 7874.0, "Ti": 4506.0}

# Voigt index pairs
VOIGT = [(0, 0), (1, 1), (2, 2), (1, 2), (0, 2), (0, 1)]


def voigt6(d):
    C = np.zeros((6, 6))
    if d["sym"] == "cubic":
        C[[0, 1, 2], [0, 1, 2]] = d["C11"]
        C[0, 1] = C[0, 2] = C[1, 2] = d["C12"]
        C[[3, 4, 5], [3, 4, 5]] = d["C44"]
    else:
        C[0, 0] = C[1, 1] = d["C11"]
        C[2, 2] = d["C33"]
        C[0, 1] = d["C12"]
        C[0, 2] = C[1, 2] = d["C13"]
        C[3, 3] = C[4, 4] = d["C44"]
        C[5, 5] = 0.5 * (d["C11"] - d["C12"])
    return C + np.triu(C, 1).T


def to_tensor(C6):
    T = np.zeros((3, 3, 3, 3))
    for m, (i, j) in enumerate(VOIGT):
        for n, (k, l) in enumerate(VOIGT):
            for a, b in ((i, j), (j, i)):
                for c, d in ((k, l), (l, k)):
                    T[a, b, c, d] = C6[m, n]
    return T


def to_voigt(T):
    """(..., 3,3,3,3) stiffness tensor -> (..., 6, 6) Voigt matrix."""
    out = np.empty(T.shape[:-4] + (6, 6))
    for m, (i, j) in enumerate(VOIGT):
        for n, (k, l) in enumerate(VOIGT):
            out[..., m, n] = T[..., i, j, k, l]
    return out


def rotate(C6, R):
    """R: (n,3,3) active rotations crystal -> sample. Returns (n,6,6) sample-frame stiffness."""
    T = to_tensor(C6)
    T = np.einsum("nip,pqrs->niqrs", R, T)
    T = np.einsum("njq,niqrs->nijrs", R, T)
    T = np.einsum("nkr,nijrs->nijks", R, T)
    T = np.einsum("nls,nijks->nijkl", R, T)
    return to_voigt(T)


def a_vec(n):
    n = np.asarray(n, float) / np.linalg.norm(n)
    return np.array([n[0] ** 2, n[1] ** 2, n[2] ** 2, n[1] * n[2], n[0] * n[2], n[0] * n[1]])


def E_dir(S6, n):
    a = a_vec(n)
    return 1.0 / (a @ S6 @ a)


def averages(C6, R):
    Cs = rotate(C6, R)
    Ss = np.linalg.inv(Cs)
    CV = Cs.mean(0)
    SR = Ss.mean(0)
    CH = 0.5 * (CV + np.linalg.inv(SR))
    return {"V": np.linalg.inv(CV), "R": SR, "H": np.linalg.inv(CH)}


def fibre(crystal_dir, sample_dir, n, rng, spread_deg=0.0):
    """Ideal fibre crystal_dir || sample_dir with uniform rotation about sample_dir, optional spread."""
    r0 = Rotation.from_align_vectors(Vector3d(sample_dir), Vector3d(crystal_dir))
    phi = rng.uniform(0, 2 * np.pi, n)
    rphi = Rotation.from_axes_angles(Vector3d(np.tile(sample_dir, (n, 1))), phi)
    R = rphi * r0
    if spread_deg > 0:
        ax = rng.normal(size=(n, 3))
        ang = np.deg2rad(spread_deg) * rng.normal(size=n)
        R = Rotation.from_axes_angles(Vector3d(ax), ang) * R
    return R.to_matrix()


def textures(sym, rng):
    t = {"random": Rotation.random(N).to_matrix()}
    if sym == "cubic":
        specs = {"<111>||ND fibre (gamma)": ([1, 1, 1], [0, 0, 1]),
                 "<100>||ND fibre (AM build dir.)": ([1, 0, 0], [0, 0, 1]),
                 "<110>||RD alpha-fibre": ([1, 1, 0], [1, 0, 0])}
    else:
        specs = {"c-axis||ND (basal fibre)": ([0, 0, 1], [0, 0, 1]),
                 "c-axis||RD (transverse)": ([0, 0, 1], [1, 0, 0])}
    for k, (cd, sd) in specs.items():
        t[k + ", ideal"] = fibre(cd, sd, N, rng)
        t[k + ", %d deg spread" % SPREAD_DEG] = fibre(cd, sd, N, rng, SPREAD_DEG)
    return t


def single_crystal(C6, sym):
    S = np.linalg.inv(C6)
    if sym == "cubic":
        dirs = {"E<100>": [1, 0, 0], "E<110>": [1, 1, 0], "E<111>": [1, 1, 1]}
    else:
        dirs = {"E[0001] (c-axis)": [0, 0, 1], "E basal (any in-plane dir.)": [1, 0, 0]}
    return {k: float(E_dir(S, v)) for k, v in dirs.items()}


def main():
    rng = np.random.default_rng(RNG_SEED)
    res = {}
    for mat, d in (("Fe", C_FE), ("Ti", C_TI)):
        C6 = voigt6(d)
        out = {"single_crystal": single_crystal(C6, d["sym"]), "textures": {}}
        if d["sym"] == "cubic":
            out["Zener_A"] = 2 * d["C44"] / (d["C11"] - d["C12"])
        for name, R in textures(d["sym"], rng).items():
            avg = averages(C6, R)
            row = {}
            for b in ("V", "R", "H"):
                row[b] = {"E_RD": E_dir(avg[b], [1, 0, 0]), "E_TD": E_dir(avg[b], [0, 1, 0]),
                          "E_45": E_dir(avg[b], [1, 1, 0]), "E_ND_axial": E_dir(avg[b], [0, 0, 1])}
            out["textures"][name] = row
        ref = out["textures"]["random"]["H"]["E_RD"]
        for name, row in out["textures"].items():
            h = row["H"]
            row["freq_change_pct_vs_random"] = {k: 100 * (np.sqrt(v / ref) - 1) for k, v in h.items()}
        out["E_random_Hill"] = ref
        out["specific_E_random_MJ_per_kg"] = ref * 1e9 / RHO[mat] / 1e6
        res[mat] = out
    (HERE / "texture_modulus_results.json").write_text(json.dumps(res, indent=1))
    for mat, out in res.items():
        print("==", mat, {k: round(v, 1) for k, v in out["single_crystal"].items()},
              "A=%.2f" % out.get("Zener_A", float("nan")))
        for name, row in out["textures"].items():
            print("  %-42s" % name, "Hill RD %.1f TD %.1f 45 %.1f ND %.1f | V-R RD %.1f-%.1f ND %.1f-%.1f" % (
                row["H"]["E_RD"], row["H"]["E_TD"], row["H"]["E_45"], row["H"]["E_ND_axial"],
                row["V"]["E_RD"], row["R"]["E_RD"], row["V"]["E_ND_axial"], row["R"]["E_ND_axial"]))
    plot(res)


def plot(res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import sys
    sys.path.insert(0, str(HERE))
    from style import apply_style, COLORS, TEXT, TEXT2
    apply_style()
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.4), gridspec_kw={"width_ratios": [1.45, 1]})
    for ax, mat in zip(axes, ("Fe", "Ti")):
        out = res[mat]
        names = [n for n in out["textures"] if "spread" in n or n == "random"]
        labels = [n.replace(", %d deg spread" % SPREAD_DEG, "").replace(" (gamma)", "\n(gamma)")
                  .replace(" (AM build dir.)", "\n(AM build dir.)").replace(" (basal fibre)", "\n(basal fibre)")
                  .replace(" (transverse)", "\n(transverse)") for n in names]
        y = np.arange(len(names))[::-1]
        h = 0.36
        inpl = [out["textures"][n]["H"]["E_RD"] for n in names]
        axial = [out["textures"][n]["H"]["E_ND_axial"] for n in names]
        lo_i = [min(out["textures"][n][b]["E_RD"] for b in "VR") for n in names]
        hi_i = [max(out["textures"][n][b]["E_RD"] for b in "VR") for n in names]
        lo_a = [min(out["textures"][n][b]["E_ND_axial"] for b in "VR") for n in names]
        hi_a = [max(out["textures"][n][b]["E_ND_axial"] for b in "VR") for n in names]
        ax.barh(y + h / 2, inpl, height=h, color=COLORS[0], label="in-plane (RD; radial/tangential)")
        ax.barh(y - h / 2, axial, height=h, color=COLORS[1], label="axial (ND)")
        ax.errorbar(inpl, y + h / 2, xerr=[np.subtract(inpl, lo_i), np.subtract(hi_i, inpl)], fmt="none",
                    ecolor=TEXT2, elinewidth=1, capsize=2)
        ax.errorbar(axial, y - h / 2, xerr=[np.subtract(axial, lo_a), np.subtract(hi_a, axial)], fmt="none",
                    ecolor=TEXT2, elinewidth=1, capsize=2)
        for yy, v, hi in zip(y + h / 2, inpl, hi_i):
            ax.text(hi + 3, yy, "%.0f" % v, va="center", fontsize=8.5, color=TEXT)
        for yy, v, hi in zip(y - h / 2, axial, hi_a):
            ax.text(hi + 3, yy, "%.0f" % v, va="center", fontsize=8.5, color=TEXT)
        if mat == "Fe":
            k = [n for n in names if "alpha" in n][0]
            hrow = out["textures"][k]["H"]
            yy = y[names.index(k)] + h / 2
            ax.text(out["single_crystal"]["E<111>"] + 6, yy,
                    "TD %.0f, 45\u00b0 %.0f" % (hrow["E_TD"], hrow["E_45"]),
                    va="center", fontsize=8, color=TEXT2)
        sc = out["single_crystal"]
        tr = matplotlib.transforms.blended_transform_factory(ax.transData, ax.transAxes)
        for k, v in sc.items():
            ax.axvline(v, color=TEXT2, lw=1, ls=(0, (2, 2)))
            short = k.split(" (")[0]
            ax.text(v, 1.01, short, transform=tr, va="bottom", ha="center", fontsize=8, color=TEXT2)
        ax.set_yticks(y)
        ax.set_yticklabels(labels, fontsize=8.5)
        ax.set_xlabel("Young's modulus (GPa), Hill; whiskers = Voigt-Reuss")
        title = ("bcc Fe (Zener A = %.2f)" % out["Zener_A"]) if mat == "Fe" else "hcp alpha-Ti"
        ax.set_title(title, loc="left", fontsize=11, color=TEXT, pad=16)
        ax.set_xlim(0, max(max(sc.values()), max(hi_i), max(hi_a)) * (1.3 if mat == "Fe" else 1.1))
        ax.set_ylim(-0.7, len(names) - 0.3)
    hs, ls = axes[0].get_legend_handles_labels()
    fig.legend(hs, ls, loc="upper left", bbox_to_anchor=(0.01, 0.95), ncol=2, fontsize=9, frameon=False)
    fig.suptitle("Texture moves the flywheel-disk modulus (%d deg fibre spread; dashed = single-crystal limits)"
                 % SPREAD_DEG, x=0.01, ha="left", fontsize=11.5, color=TEXT)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(HERE / "fig_texture_modulus.png", dpi=120, facecolor="white")


if __name__ == "__main__":
    main()
