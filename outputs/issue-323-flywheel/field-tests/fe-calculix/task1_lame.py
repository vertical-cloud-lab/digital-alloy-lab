"""Task 1: rotating 4340 disk, CalculiX axisymmetric FE (CAX8 / CAX6) vs plane-stress Lame.

Baseline rotor from ../materials.json: R = 0.80 m, t = 0.15 m, omega = 539 rad/s.
Solid disk and annular disk (bore a = 0.10 m). Writes results/task1_*.{csv,json},
fig1_stress_fe_vs_lame.png and the finest ccx decks (decks/task1_*.inp).
Run: /tmp/sci/bin/python task1_lame.py
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fecommon as fc  # noqa: E402

OUT = fc.HERE
RES = OUT / "results"
DECKS = OUT / "decks"
RES.mkdir(exist_ok=True)
DECKS.mkdir(exist_ok=True)
mat = json.load(open(OUT.parent / "materials.json"))["materials"]["AISI 4340 Q&T"]
E, NU, RHO = mat["E"] * 1e9, mat["nu"], mat["rho"]
R, T, A_BORE = 0.80, 0.15, 0.10
OMEGA = 539.0  # rad/s


# --------------------------------------------------------------------------- theory
def lame_solid(r, w=OMEGA, nu=NU, rho=RHO, b=R):
    q = rho * w**2
    return (3 + nu) / 8 * q * (b**2 - r**2), (3 + nu) / 8 * q * b**2 - (1 + 3 * nu) / 8 * q * r**2


def lame_annular(r, w=OMEGA, nu=NU, rho=RHO, a=A_BORE, b=R):
    q = rho * w**2
    k = (3 + nu) / 8 * q
    sr = k * (a**2 + b**2 - a**2 * b**2 / r**2 - r**2)
    st = k * (a**2 + b**2 + a**2 * b**2 / r**2 - (1 + 3 * nu) / (3 + nu) * r**2)
    return sr, st


def thick_disk_polynomial():
    """3-D polynomial solution of the spinning solid disk of half-thickness c (sympy).

    u_r = r(A + B r^2 + C z^2), u_z = z(D + F r^2 + G z^2); exact equilibrium, traction-free
    faces, rim condition sigma_r = 0 in the thickness-average (Saint-Venant) sense.
    Returns the z-dependent correction to sigma_r and sigma_theta as a function of (z, c).
    """
    import sympy as sp
    r, z, c, nu, Em, rho, w = sp.symbols("r z c nu E rho omega", positive=True)
    b = sp.symbols("b", positive=True)
    A, B, C, D, F, G = sp.symbols("A B C D F G")
    ur = r * (A + B * r**2 + C * z**2)
    uz = z * (D + F * r**2 + G * z**2)
    er, et, ez = sp.diff(ur, r), ur / r, sp.diff(uz, z)
    grz = sp.diff(ur, z) + sp.diff(uz, r)
    lam = Em * nu / ((1 + nu) * (1 - 2 * nu))
    mu = Em / (2 * (1 + nu))
    tr = er + et + ez
    sr, st, sz, trz = lam * tr + 2 * mu * er, lam * tr + 2 * mu * et, lam * tr + 2 * mu * ez, mu * grz
    eq_r = sp.expand(sp.diff(sr, r) + sp.diff(trz, z) + (sr - st) / r + rho * w**2 * r)
    eq_z = sp.expand(sp.diff(trz, r) + sp.diff(sz, z) + trz / r)
    eqs = []
    for ex in (eq_r, eq_z, sp.expand(sz), sp.expand(trz)):
        poly = sp.Poly(sp.expand(sp.numer(sp.together(ex))), r, z)
        eqs += list(poly.coeffs())
    eqs.append(sp.integrate(sr.subs(r, b), (z, -c, c)))
    sol = sp.solve(eqs, [A, B, C, D, F, G], dict=True)[0]
    srs = sp.simplify(sr.subs(sol))
    sts = sp.simplify(st.subs(sol))
    q = rho * w**2
    corr_r = sp.simplify(srs - (3 + nu) / 8 * q * (b**2 - r**2))
    corr_t = sp.simplify(sts - ((3 + nu) / 8 * q * b**2 - (1 + 3 * nu) / 8 * q * r**2))
    return str(sp.factor(corr_r)), str(sp.factor(corr_t)), sp.lambdify((z, c, nu, rho, w), corr_r)


# --------------------------------------------------------------------------- FE
def build_and_run(tag, r_in, nz, structured=True, h=None):
    nr = int(round(nz * (R - r_in) / T))
    nodes, conn = fc.mesh_axisym_rect(r_in, R, T, nr, nz, structured=structured, h=h)
    etype = "CAX8" if structured else "CAX6"
    job = "t1_%s" % tag
    d = fc.RUNROOT / "task1" / job
    d.mkdir(parents=True, exist_ok=True)
    tol = 1e-9
    axis = np.where(nodes[:, 0] < tol)[0]
    mid = np.where(np.abs(nodes[:, 1]) < tol)[0]
    with open(d / (job + ".inp"), "w") as f:
        f.write("*HEADING\nissue 323 field test: spinning 4340 disk, R=%.2f t=%.2f bore=%.2f, %s nz=%d\n"
                % (R, T, r_in, etype, nz))
        fc.write_nodes_elems(f, nodes, conn, etype)
        if len(axis):
            fc.write_nset(f, "Naxis", axis)
        if len(mid):
            fc.write_nset(f, "Nmid", mid)
        else:  # unstructured: pin the node closest to (R, 0) axially
            fc.write_nset(f, "Nmid", [int(np.argmin(np.hypot(nodes[:, 0] - R, nodes[:, 1])))])
        f.write("*BOUNDARY\n")
        if len(axis):
            f.write("Naxis, 1, 1\n")
        f.write("Nmid, 2, 2\n")
        fc.write_material(f, E, NU, RHO, "STEEL4340")
        f.write("*SOLID SECTION, ELSET=Eall, MATERIAL=STEEL4340\n")
        f.write("*STEP\n*STATIC\n*DLOAD\nEall, CENTRIF, %.6f, 0., 0., 0., 0., 1., 0.\n" % OMEGA**2)
        f.write("*NODE FILE\nU\n*EL FILE\nS\n*END STEP\n")
    ok, dt, log = fc.run_ccx(d, job)
    if not ok:
        raise RuntimeError("ccx failed for %s:\n%s" % (job, log[-2000:]))
    fnodes, blocks = fc.read_frd(d / (job + ".frd"))
    S = [b for b in blocks if b["name"] == "STRESS"][-1]["data"]
    ids = np.array(sorted(S))
    xyz = np.array([fnodes[i] for i in ids])
    s = np.array([S[i] for i in ids])  # sxx syy szz sxy syz szx -> (r, z, theta, rz, ., .)
    return {"job": job, "dir": d, "nodes": xyz, "S": s, "n_nodes": len(nodes), "n_elem": len(conn),
            "dof": 2 * len(nodes), "runtime_s": dt, "etype": etype, "nz": nz, "nr": nr}


def vonmises(s):
    sx, sy, sz, txy, tyz, tzx = s.T
    return np.sqrt(0.5 * ((sx - sy)**2 + (sy - sz)**2 + (sz - sx)**2) + 3 * (txy**2 + tyz**2 + tzx**2))


def midplane(res):
    m = np.abs(res["nodes"][:, 1]) < 1e-9
    r = res["nodes"][m, 0]
    o = np.argsort(r)
    return r[o], res["S"][m][o]


def at(res, r0, z0):
    i = np.argmin(np.hypot(res["nodes"][:, 0] - r0, res["nodes"][:, 1] - z0))
    return res["S"][i], res["nodes"][i]


def main():
    summary = {"inputs": {"E_Pa": E, "nu": NU, "rho": RHO, "R_m": R, "t_m": T, "bore_m": A_BORE,
                          "omega_rad_s": OMEGA, "rpm": OMEGA * 60 / (2 * np.pi)}}
    corr_r_txt, corr_t_txt, corr_fun = thick_disk_polynomial()
    summary["thick_disk_3d_correction"] = {"delta_sigma_r": corr_r_txt, "delta_sigma_theta": corr_t_txt,
                                           "note": "sympy: exact 3-D polynomial solution minus plane-stress Lame; "
                                                   "rim BC satisfied only on average over the thickness"}
    c = T / 2
    d_mid = corr_fun(0.0, c, NU, RHO, OMEGA)
    d_face = corr_fun(c, c, NU, RHO, OMEGA)
    sr0, st0 = lame_solid(0.0)
    sra, sta = lame_annular(A_BORE)
    summary["lame"] = {"solid_centre_MPa": sr0 / 1e6, "solid_rim_hoop_MPa": lame_solid(R)[1] / 1e6,
                       "annular_bore_hoop_MPa": sta / 1e6,
                       "annular_max_radial_MPa": lame_annular(np.sqrt(A_BORE * R))[0] / 1e6,
                       "annular_rim_hoop_MPa": lame_annular(R)[1] / 1e6,
                       "bore_over_solid_centre": sta / st0,
                       "3d_correction_midplane_MPa": d_mid / 1e6, "3d_correction_face_MPa": d_face / 1e6}
    print(json.dumps(summary["lame"], indent=1))

    # ---- mesh convergence, structured CAX8
    conv = []
    finest = {}
    for case, r_in in (("solid", 0.0), ("annular", A_BORE)):
        for nz in (2, 4, 8, 16, 32):
            res = build_and_run("%s_cax8_nz%d" % (case, nz), r_in, nz)
            rm, sm = midplane(res)
            if case == "solid":
                ref_r, ref_t = lame_solid(rm)
                key_fe = sm[0, 2]                     # hoop at centre, mid-plane
                key_th = st0
            else:
                ref_r, ref_t = lame_annular(rm)
                key_fe = sm[0, 2]                     # hoop at bore, mid-plane
                key_th = sta
            vm = vonmises(res["S"])
            imax = np.argmax(vm)
            row = {"case": case, "etype": "CAX8", "nz": nz, "nr": res["nr"], "elements": res["n_elem"],
                   "dof": res["dof"], "runtime_s": round(res["runtime_s"], 2),
                   "key_hoop_FE_MPa": key_fe / 1e6, "key_hoop_Lame_MPa": key_th / 1e6,
                   "key_err_pct": 100 * (key_fe - key_th) / key_th,
                   "max_abs_dev_midplane_sr_pct_of_key": 100 * np.max(np.abs(sm[:, 0] - ref_r)) / key_th,
                   "max_abs_dev_midplane_st_pct_of_key": 100 * np.max(np.abs(sm[:, 2] - ref_t)) / key_th,
                   "vm_max_MPa": vm[imax] / 1e6, "vm_max_at_r_z": res["nodes"][imax].tolist()}
            conv.append(row)
            print(row)
            finest[case] = res
    # ---- unstructured CAX6 (field test of free triangles), similar size to nz=16
    for case, r_in in (("solid", 0.0), ("annular", A_BORE)):
        res = build_and_run("%s_cax6_h" % case, r_in, 16, structured=False, h=T / 16)
        rm, sm = midplane(res) if np.any(np.abs(res["nodes"][:, 1]) < 1e-9) else (None, None)
        s_key, p_key = at(res, r_in, 0.0)
        key_th = st0 if case == "solid" else sta
        vm = vonmises(res["S"])
        conv.append({"case": case, "etype": "CAX6 (free tri)", "nz": None, "nr": None,
                     "elements": res["n_elem"], "dof": res["dof"], "runtime_s": round(res["runtime_s"], 2),
                     "key_hoop_FE_MPa": s_key[2] / 1e6, "key_hoop_Lame_MPa": key_th / 1e6,
                     "key_err_pct": 100 * (s_key[2] - key_th) / key_th,
                     "max_abs_dev_midplane_sr_pct_of_key": None, "max_abs_dev_midplane_st_pct_of_key": None,
                     "vm_max_MPa": vm.max() / 1e6, "vm_max_at_r_z": res["nodes"][np.argmax(vm)].tolist(),
                     "key_node_r_z": p_key.tolist()})
        print(conv[-1])
    import pandas as pd
    pd.DataFrame(conv).to_csv(RES / "task1_convergence.csv", index=False)

    # ---- finest-mesh profiles, through-thickness check, energy and shape factor
    prof = {}
    for case in ("solid", "annular"):
        res = finest[case]
        fc.save_deck(res["dir"] / (res["job"] + ".inp"), DECKS / ("task1_%s_cax8_nz32.inp" % case))
        rm, sm = midplane(res)
        if case == "solid":
            lr, lt = lame_solid(rm)
        else:
            lr, lt = lame_annular(rm)
        prof[case] = (rm, sm, lr, lt)
        pd.DataFrame({"r_m": rm, "sr_FE_MPa": sm[:, 0] / 1e6, "st_FE_MPa": sm[:, 2] / 1e6,
                      "sz_FE_MPa": sm[:, 1] / 1e6, "sr_Lame_MPa": lr / 1e6, "st_Lame_MPa": lt / 1e6}
                     ).to_csv(RES / ("task1_midplane_%s.csv" % case), index=False, float_format="%.5g")
    # through-thickness at the solid-disk centre and at the bore
    tt = {}
    for case, r0 in (("solid", 0.0), ("annular", A_BORE), ("solid_r=0.4", 0.4), ("solid_rim", R)):
        res = finest["solid" if case.startswith("solid") else "annular"]
        m = np.abs(res["nodes"][:, 0] - r0) < 1e-9
        zz = res["nodes"][m, 1]
        o = np.argsort(zz)
        tt[case] = {"z_m": zz[o].tolist(), "sr_MPa": (res["S"][m][o, 0] / 1e6).tolist(),
                    "st_MPa": (res["S"][m][o, 2] / 1e6).tolist(), "sz_MPa": (res["S"][m][o, 1] / 1e6).tolist()}
    summary["through_thickness"] = tt
    # 3-D correction check at centre of solid disk
    sc = tt["solid"]
    zc = np.array(sc["z_m"])
    pred = (st0 + corr_fun(zc, c, NU, RHO, OMEGA)) / 1e6
    summary["thick_disk_check_centre"] = {"z_m": zc.tolist(), "st_FE_MPa": sc["st_MPa"],
                                          "st_3Dpoly_MPa": pred.tolist(),
                                          "max_abs_diff_MPa": float(np.max(np.abs(np.array(sc["st_MPa"]) - pred)))}
    # energy and shape factor
    m_solid = np.pi * R**2 * T * RHO
    m_ann = np.pi * (R**2 - A_BORE**2) * T * RHO
    I_solid = 0.5 * np.pi * RHO * T * R**4
    I_ann = 0.5 * np.pi * RHO * T * (R**4 - A_BORE**4)
    en = {}
    for case, m_, I_, smax_th in (("solid", m_solid, I_solid, st0), ("annular", m_ann, I_ann, sta)):
        Ek = 0.5 * I_ * OMEGA**2
        vm_fe = max(r["vm_max_MPa"] for r in conv if r["case"] == case and r["nz"] == 32) * 1e6
        e = Ek / m_
        w_allow = OMEGA * np.sqrt(600e6 / smax_th)  # speed at which this shape reaches 0.6 sigma_y
        en[case] = {"mass_kg": m_, "I_kgm2": I_, "E_at_539_J": Ek, "E_at_539_kWh": Ek / 3.6e6,
                    "e_J_per_kg": e, "sigma_max_Lame_MPa": smax_th / 1e6, "sigma_max_FE_vm_MPa": vm_fe / 1e6,
                    "K_Lame": e * RHO / smax_th, "K_FE": e * RHO / vm_fe,
                    "omega_at_600MPa_rad_s": w_allow, "E_at_600MPa_kWh": 0.5 * I_ * w_allow**2 / 3.6e6,
                    "Wh_per_kg_at_600MPa": 0.5 * I_ * w_allow**2 / 3600 / m_}
    en["K_closed_form"] = {"solid_2/(3+nu)": 2 / (3 + NU), "solid_nu0.3": 2 / 3.3,
                           "pierced_small_bore_1/(3+nu)": 1 / (3 + NU), "pierced_nu0.3": 1 / 3.3,
                           "annular_a/b=0.125": (A_BORE**2 + R**2) / ((3 + NU) * (R**2 + (1 - NU) / (3 + NU) * A_BORE**2)),
                           "thin_ring": 0.5}
    summary["energy_shape_factor"] = en
    summary["convergence"] = conv
    json.dump(summary, open(RES / "task1_summary.json", "w"), indent=1, default=float)
    print(json.dumps(en, indent=1, default=float))
    print(json.dumps(summary["thick_disk_check_centre"], indent=1, default=float))

    # ---- figure (i)
    import matplotlib.pyplot as plt
    fc.apply_style()
    fig, axs = plt.subplots(1, 2, figsize=(9.2, 3.8), sharey=True)
    for ax, case, title in ((axs[0], "solid", "Solid disk"), (axs[1], "annular", "Annular disk, bore 0.10 m")):
        rm, sm, lr, lt = prof[case]
        rr = np.linspace(rm.min(), R, 300)
        tr, tt_ = lame_solid(rr) if case == "solid" else lame_annular(rr)
        ax.plot(rr, tt_ / 1e6, color=fc.COLORS[0], label="hoop, Lamé (plane stress)")
        ax.plot(rr, tr / 1e6, color=fc.COLORS[1], label="radial, Lamé (plane stress)")
        step = max(1, len(rm) // 28)
        ax.plot(rm[::step], sm[::step, 2] / 1e6, "o", color=fc.COLORS[0], mfc="white", mew=1.2,
                label="hoop, CalculiX CAX8 mid-plane")
        ax.plot(rm[::step], sm[::step, 0] / 1e6, "s", color=fc.COLORS[1], mfc="white", mew=1.2,
                label="radial, CalculiX CAX8 mid-plane")
        ax.set_title(title, loc="left")
        ax.set_xlabel("radius r (m)")
        ax.set_xlim(0, R)
        ax.axhline(600, color=fc.TEXT2, lw=0.8, ls=":")
        ax.text(0.79, 612 if case == "solid" else 612, "0.6 σy = 600 MPa", ha="right", va="bottom",
                color=fc.TEXT2, fontsize=8)
    axs[0].set_ylabel("stress (MPa)")
    axs[0].set_ylim(0, 1300)
    rm, sm, lr, lt = prof["annular"]
    axs[1].annotate("bore hoop %.0f MPa\n(%.2f× solid centre)" % (sm[0, 2] / 1e6, sm[0, 2] / st0),
                    xy=(rm[0], sm[0, 2] / 1e6), xytext=(0.22, 1150), fontsize=8, color=fc.TEXT,
                    arrowprops=dict(arrowstyle="-", color=fc.TEXT2, lw=0.8))
    axs[0].legend(loc="upper right", bbox_to_anchor=(1.0, 0.93))
    fig.suptitle("4340 disk, R = 0.80 m, t = 0.15 m, 539 rad/s (5147 rpm): CalculiX vs Lamé",
                 x=0.01, ha="left", fontsize=10, color=fc.TEXT)
    fig.tight_layout()
    fig.savefig(OUT / "fig1_stress_fe_vs_lame.png")
    print("saved fig1")


if __name__ == "__main__":
    main()
