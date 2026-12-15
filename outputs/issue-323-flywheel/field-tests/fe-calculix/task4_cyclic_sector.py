"""Bonus: 3-D 15-degree sector of the 4340 disks with CalculiX *CYCLIC SYMMETRY MODEL.

(a) Annular disk (bore 0.10 m, R 0.80 m, t 0.15 m) at 539 rad/s, static CENTRIF: compare bore
    hoop stress with the axisymmetric CAX8 run and Lame.
(b) Thick disk clamped at r = 0.10 m: *FREQUENCY with *SELECT CYCLIC SYMMETRY MODES, NMIN=0,
    NMAX=4, at rest and prestressed at 539 rad/s; compare with the full-360 C3D20R model (task 3).
Run: /tmp/sci/bin/python task4_cyclic_sector.py
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fecommon as fc  # noqa: E402

OUT = fc.HERE
RES = OUT / "results"
DECKS = OUT / "decks"
mat = json.load(open(OUT.parent / "materials.json"))["materials"]["AISI 4340 Q&T"]
E, NU, RHO = mat["E"] * 1e9, mat["nu"], mat["rho"]
A, B, T, OMEGA, NSEC = 0.10, 0.80, 0.15, 539.0, 24
PHI = 360.0 / NSEC


def sector_mesh(nr, nz, nc):
    nodes, conn = fc.mesh_revolved_annulus(A, B, T, nr, nz, nc, sector_deg=PHI)
    c, s = np.cos(np.radians(-PHI / 2)), np.sin(np.radians(-PHI / 2))
    x, y = nodes[:, 0].copy(), nodes[:, 1].copy()
    nodes[:, 0], nodes[:, 1] = c * x - s * y, s * x + c * y
    th = np.degrees(np.arctan2(nodes[:, 1], nodes[:, 0]))
    return nodes, conn, th


def write_deck(path, nodes, conn, th, mode, omega):
    left = np.where(np.abs(th + PHI / 2) < 1e-6)[0]
    right = np.where(np.abs(th - PHI / 2) < 1e-6)[0]
    r = np.hypot(nodes[:, 0], nodes[:, 1])
    with open(path, "w") as f:
        f.write("*HEADING\nissue 323 cyclic-symmetry sector (%g deg, N=%d), %s\n" % (PHI, NSEC, mode))
        fc.write_nodes_elems(f, nodes, conn, "C3D20R")
        fc.write_nset(f, "Nleft", left)
        fc.write_nset(f, "Nright", right)
        dep = np.zeros(len(nodes), bool)
        dep[left] = True  # dependent side of the cyclic MPCs: no SPCs allowed there
        if mode == "static":
            fc.write_nset(f, "Nmid", np.where((np.abs(nodes[:, 2]) < 1e-9) & ~dep)[0])
            fc.write_nset(f, "Nth0", np.where((np.abs(th) < 1e-6) & ~dep)[0])
        else:
            fc.write_nset(f, "Nclamp", np.where((np.abs(r - A) < 1e-7) & ~dep)[0])
        f.write("*SURFACE, NAME=Sleft, TYPE=NODE\nNleft\n*SURFACE, NAME=Sright, TYPE=NODE\nNright\n")
        f.write("*TIE, NAME=T1, CYCLIC SYMMETRY\nSleft, Sright\n")
        f.write("*CYCLIC SYMMETRY MODEL, N=%d, NGRAPH=1, TIE=T1\n0., 0., 0., 0., 0., 1.\n" % NSEC)
        f.write("*BOUNDARY\n")
        if mode == "static":
            f.write("Nmid, 3, 3\nNth0, 2, 2\n")
        else:
            f.write("Nclamp, 1, 3\n")
        fc.write_material(f, E, NU, RHO, "STEEL4340")
        f.write("*SOLID SECTION, ELSET=Eall, MATERIAL=STEEL4340\n")
        if mode == "static":
            f.write("*STEP\n*STATIC\n*DLOAD\nEall, CENTRIF, %.8g, 0., 0., 0., 0., 0., 1.\n"
                    "*NODE FILE\nU\n*EL FILE\nS\n*END STEP\n" % omega**2)
        else:
            if omega > 0:
                f.write("*STEP, NLGEOM\n*STATIC\n1., 1.\n*DLOAD\nEall, CENTRIF, %.8g, 0., 0., 0., 0., 0., 1.\n"
                        "*END STEP\n*STEP, PERTURBATION\n" % omega**2)
            else:
                f.write("*STEP\n")
            f.write("*FREQUENCY\n4\n*SELECT CYCLIC SYMMETRY MODES, NMIN=0, NMAX=4\n*END STEP\n")


def run(tag, mode, omega, nr, nz, nc):
    nodes, conn, th = sector_mesh(nr, nz, nc)
    d = fc.RUNROOT / "task4" / tag
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    write_deck(d / (tag + ".inp"), nodes, conn, th, mode, omega)
    ok, dt, log = fc.run_ccx(d, tag)
    return d, ok, dt, log, len(nodes)


def main():
    out = {}
    # (a) static sector vs axisymmetric
    d, ok, dt, log, nn = run("t4_sector_static", "static", OMEGA, 56, 12, 2)
    fc.save_deck(d / "t4_sector_static.inp", DECKS / "task4_sector_static_cyclic.inp")
    res = {"ok": ok, "runtime_s": dt, "dof": 3 * nn}
    if ok:
        fnodes, blocks = fc.read_frd(d / "t4_sector_static.frd")
        S = [b for b in blocks if b["name"] == "STRESS"][-1]["data"]
        ids = np.array(sorted(S))
        X = np.array([fnodes[i] for i in ids])
        s = np.array([S[i] for i in ids])
        r = np.hypot(X[:, 0], X[:, 1])
        th = np.arctan2(X[:, 1], X[:, 0])
        # hoop stress = s_tt in cylindrical coordinates
        sxx, syy, sxy = s[:, 0], s[:, 1], s[:, 3]
        stt = sxx * np.sin(th)**2 + syy * np.cos(th)**2 - 2 * sxy * np.sin(th) * np.cos(th)
        srr = sxx * np.cos(th)**2 + syy * np.sin(th)**2 + 2 * sxy * np.sin(th) * np.cos(th)
        bore = (np.abs(r - A) < 1e-7) & (np.abs(X[:, 2]) < 1e-9)
        rim = (np.abs(r - B) < 1e-7) & (np.abs(X[:, 2]) < 1e-9)
        k = (3 + NU) / 8 * RHO * OMEGA**2
        lame_bore = 2 * k * (B**2 + (1 - NU) / (3 + NU) * A**2)
        res.update({"bore_hoop_midplane_MPa": float(np.mean(stt[bore]) / 1e6),
                    "bore_hoop_spread_over_theta_MPa": float(np.ptp(stt[bore]) / 1e6),
                    "rim_hoop_midplane_MPa": float(np.mean(stt[rim]) / 1e6),
                    "bore_radial_midplane_MPa": float(np.mean(srr[bore]) / 1e6),
                    "lame_bore_hoop_MPa": lame_bore / 1e6,
                    "err_vs_lame_pct": float(100 * (np.mean(stt[bore]) - lame_bore) / lame_bore)})
    else:
        res["log_tail"] = log[-2500:]
    out["static_sector"] = res
    print(res)
    # (b) cyclic modal, thick disk clamped at the shaft radius
    for lab, w, mesh in (("rest", 0.0, (12, 3, 4)), ("w539", OMEGA, (12, 3, 4)), ("rest_fine", 0.0, (20, 5, 6))):
        tag = "t4_sector_freq_%s" % lab
        d, ok, dt, log, nn = run(tag, "freq", w, *mesh)
        if lab == "w539":
            fc.save_deck(d / (tag + ".inp"), DECKS / "task4_sector_cyclic_modes_w539.inp")
        r = {"ok": ok, "runtime_s": dt, "dof": 3 * nn, "mesh_nr_nz_nc_per_sector": mesh}
        if ok:
            txt = (d / (tag + ".dat")).read_text()
            per_nd = {}
            for blk in txt.split("E I G E N V A L U E   O U T P U T")[1:]:
                for line in blk.split("P A R T I C I P")[0].splitlines():
                    p = line.split()
                    if len(p) == 6 and p[0].isdigit() and p[1].isdigit():
                        per_nd.setdefault(int(p[0]), []).append(float(p[4]))
            # the sector solver returns each frequency twice (cosine and sine parts): keep unique values
            per_nd = {k: sorted(set(round(v, 3) for v in vals)) for k, vals in per_nd.items()}
            r["freq_Hz_by_nodal_diameter"] = per_nd
            r["dat_head"] = txt[:1500]
        else:
            r["log_tail"] = log[-2500:]
        out["cyclic_modes_" + lab] = r
        print(lab, {k: v for k, v in r.items() if k != "dat_head"})
    json.dump(out, open(RES / "task4_cyclic_sector.json", "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
