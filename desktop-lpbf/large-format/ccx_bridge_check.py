"""CalculiX check of the bridge beam used in gantry_modal.py (issue 441).

A welded steel box beam, 250 x 350 mm with 10 mm walls, 2 m and 3 m long, clamped at both ends, meshed
as S4 shells on the walls' mid-surfaces. Its first natural frequencies are compared with the beam elements
of gantry_modal.py (same section, same ends) and with Euler-Bernoulli theory. Run:
    python desktop-lpbf/large-format/ccx_bridge_check.py
Needs ccx (CalculiX 2.21 was used). Scratch goes to /tmp/lf_ccx/; results to out/motion/ccx_bridge_check.md.
"""

import json
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gantry_modal as gm  # noqa: E402

OUT = HERE / "out" / "motion"
RUN = Path("/tmp/lf_ccx")


def tube_mesh(L, b, h, t, el=0.025, diaphragm_every=None):
    bm, hm = b - t, h - t  # mid-surface
    nb, nh = max(2, round(bm / el)), max(2, round(hm / el))
    loop = []
    for i in range(nb):
        loop.append((-bm / 2 + bm * i / nb, -hm / 2))
    for i in range(nh):
        loop.append((bm / 2, -hm / 2 + hm * i / nh))
    for i in range(nb):
        loop.append((bm / 2 - bm * i / nb, hm / 2))
    for i in range(nh):
        loop.append((-bm / 2, hm / 2 - hm * i / nh))
    nl = max(4, round(L / el))
    nodes, elems = [], []
    for k in range(nl + 1):
        y = L * k / nl
        for (x, z) in loop:
            nodes.append((x, y, z))
    m = len(loop)
    for k in range(nl):
        for i in range(m):
            a = k * m + i
            b2 = k * m + (i + 1) % m
            elems.append((a + 1, b2 + 1, b2 + m + 1, a + m + 1))
    ends = [i + 1 for i in range(m)] + [nl * m + i + 1 for i in range(m)]
    if diaphragm_every:
        step = max(1, round(diaphragm_every / (L / nl)))
        for k in range(step, nl, step):
            y = L * k / nl

            def loop_id(i, j):
                if j == 0:
                    idx = i
                elif i == nb:
                    idx = nb + j
                elif j == nh:
                    idx = nb + nh + (nb - i)
                else:  # i == 0
                    idx = 2 * nb + nh + (nh - j)
                return k * m + (idx % m) + 1

            grid = {}
            for i in range(nb + 1):
                for j in range(nh + 1):
                    if i in (0, nb) or j in (0, nh):
                        grid[i, j] = loop_id(i, j)
                    else:
                        nodes.append((-bm / 2 + bm * i / nb, y, -hm / 2 + hm * j / nh))
                        grid[i, j] = len(nodes)
            for i in range(nb):
                for j in range(nh):
                    elems.append((grid[i, j], grid[i + 1, j], grid[i + 1, j + 1], grid[i, j + 1]))
    return nodes, elems, ends


def write_inp(path, nodes, elems, ends, t):
    with open(path, "w") as f:
        f.write("*NODE\n")
        for i, (x, y, z) in enumerate(nodes, 1):
            f.write(f"{i},{x:.6f},{y:.6f},{z:.6f}\n")
        f.write("*ELEMENT, TYPE=S4, ELSET=EALL\n")
        for i, e in enumerate(elems, 1):
            f.write(f"{i},{e[0]},{e[1]},{e[2]},{e[3]}\n")
        f.write("*NSET, NSET=NENDS\n")
        for i in range(0, len(ends), 16):
            f.write(",".join(str(n) for n in ends[i:i + 16]) + "\n")
        f.write("*MATERIAL, NAME=STEEL\n*ELASTIC\n200e9, 0.29\n*DENSITY\n7850\n")
        f.write(f"*SHELL SECTION, ELSET=EALL, MATERIAL=STEEL\n{t}\n")
        f.write("*BOUNDARY\nNENDS, 1, 6, 0\n")
        f.write("*STEP\n*FREQUENCY\n8\n*NODE FILE, OUTPUT=2D\nU\n*END STEP\n")


def read_freqs(dat):
    txt = Path(dat).read_text()
    out = []
    block = txt.split("E I G E N V A L U E   O U T P U T")[-1]
    for line in block.splitlines():
        p = line.split()
        if len(p) >= 4 and p[0].isdigit():
            try:
                out.append(float(p[3]))
            except ValueError:
                pass
    return out


def classify(frd, nodes, nmodes):
    """Beam-like or panel-like: the share of each mode's motion that is a rigid translation of the
    cross-sections (mean x and z displacement per section) against its total motion."""
    txt = Path(frd).read_text().splitlines()
    modes, cur = [], None
    for line in txt:
        if line.startswith(" -4  DISP"):
            cur = {}
        elif cur is not None and line.startswith(" -1"):
            nid = int(line[3:13])
            vals = [float(line[13 + 12 * k:25 + 12 * k]) for k in range(3)]
            cur[nid] = vals
        elif cur is not None and line.startswith(" -3"):
            modes.append(cur)
            cur = None
    xyz = np.array(nodes)
    ys = np.round(xyz[:, 1], 6)
    out = []
    for md in modes[:nmodes]:
        U = np.array([md.get(i + 1, [0, 0, 0]) for i in range(len(nodes))])
        tot = np.sum(U**2)
        rigid = 0.0
        for y in np.unique(ys):
            sel = ys == y
            mean = U[sel].mean(axis=0)
            rigid += sel.sum() * np.sum(mean**2)
        frac = rigid / tot if tot > 0 else 0
        ux, uz = np.abs(U[:, 0]).max(), np.abs(U[:, 2]).max()
        out.append("bending" if frac > 0.5 else "wall panel")
    return out


def beam_model(L, b, h, t):
    f = gm.Frame()
    sec = gm.box(b, h, t)
    a = f.node([0, 0, 0])
    c = f.node([0, L, 0])
    f.beam(a, c, "steel", sec, n_sub=40)
    fixed = list(range(0, 6)) + list(range(6, 12))
    freqs, phi, K, M, free = gm.solve(f, fixed, nmodes=6)
    return list(freqs)


def theory(L, b, h, t):
    A, Iy, Iz, J, Asz, Asy = gm.box(b, h, t)
    E, rho, G = 200e9, 7850, 77.5e9
    k = 22.373 / (2 * math.pi * L**2)
    eb = {"vertical": k * math.sqrt(E * Iy / (rho * A)), "horizontal": k * math.sqrt(E * Iz / (rho * A))}
    # shear-beam frequency of a clamped-clamped beam, c_s / 2L, combined as 1/f^2 = 1/f_EB^2 + 1/f_S^2
    fs = {"vertical": math.sqrt(G * Asz / (rho * A)) / (2 * L), "horizontal": math.sqrt(G * Asy / (rho * A)) / (2 * L)}
    return {kk: (eb[kk], 1 / math.sqrt(1 / eb[kk] ** 2 + 1 / fs[kk] ** 2)) for kk in eb}


def main():
    RUN.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for L, dia in ((2.0, None), (2.0, 0.25), (3.0, None), (3.0, 0.25)):
        b, h, t = 0.25, 0.35, 0.010
        nodes, elems, ends = tube_mesh(L, b, h, t, diaphragm_every=dia)
        job = RUN / f"bridge_{int(L*1000)}_{'d' if dia else 'n'}"
        write_inp(f"{job}.inp", nodes, elems, ends, t)
        subprocess.run(["ccx", "-i", str(job)], cwd=RUN, capture_output=True, text=True, check=True)
        fc = read_freqs(f"{job}.dat")
        kinds = classify(f"{job}.frd", nodes, 8)
        fb = beam_model(L, b, h, t)
        th = theory(L, b, h, t)
        rows.append({"L_m": L, "diaphragms_m": dia, "ccx_kinds": kinds[:8], "ccx_shell_hz": [round(x, 1) for x in fc[:8]], "beam_fe_hz": [round(float(x), 1) for x in fb[:4]],
                     "theory_horizontal_hz": round(th["horizontal"][0], 1), "theory_vertical_hz": round(th["vertical"][0], 1),
                     "timoshenko_horizontal_hz": round(th["horizontal"][1], 1), "timoshenko_vertical_hz": round(th["vertical"][1], 1),
                     "shell_elements": len(elems)})
        print(rows[-1])
    lines = ["| span (m) | diaphragms | CalculiX S4 shell: first 8 modes (Hz, kind) | Timoshenko beam elements (Hz) | Euler-Bernoulli / shear-corrected estimate, clamped: horizontal; vertical (Hz) |",
             "|---|---|---|---|---|"]
    for r in rows:
        sh = ", ".join(f"{x} ({k})" for x, k in zip(r["ccx_shell_hz"], r["ccx_kinds"]))
        lines.append(f"| {r['L_m']} | {'every ' + str(int(r['diaphragms_m']*1000)) + ' mm' if r['diaphragms_m'] else 'none'} | {sh} | {', '.join(str(x) for x in r['beam_fe_hz'][:3])} | "
                     f"{r['theory_horizontal_hz']} / {r['timoshenko_horizontal_hz']}; {r['theory_vertical_hz']} / {r['timoshenko_vertical_hz']} |")
    (OUT / "ccx_bridge_check.md").write_text("\n".join(lines) + "\n")
    json.dump(rows, open(OUT / "ccx_bridge_check.json", "w"), indent=1)


if __name__ == "__main__":
    main()
