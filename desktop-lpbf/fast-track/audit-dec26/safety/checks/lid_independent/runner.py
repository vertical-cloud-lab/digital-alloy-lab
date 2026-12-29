"""run_case(p): one case, model A (LSODA) and optionally model B (explicit, started from the
model-A state at the moment the first cell is fully liquid, before which A and B are identical)."""
import time
import numpy as np
from lidmodel import *

TE = [1, 3, 10, 30, 60, 100, 150, 200, 250, 300]

def run_case(p):
    p = dict(p)
    matname = p.get("mat", "304")
    mat = ss304(**p.get("matkw", {})) if matname == "304" else mild_steel(**p.get("matkw", {}))
    A = p["A"]
    eps_f = p.get("eps_f", p.get("eps", A))
    eps_b = p.get("eps_b", p.get("eps", A))
    h_f = p.get("h_f", p.get("h", 10.0))
    h_b = p.get("h_b", p.get("h", 10.0))
    w = p["d_mm"] * 1e-3 / 2
    mod = Model(mat, p["L_mm"] * 1e-3, w, p["P"] * A, eps_f=eps_f, eps_b=eps_b, h_f=h_f, h_b=h_b,
                nz=p.get("nz", 12), n_per_w=p.get("n_per_w", 16), growth=p.get("growth", 1.08),
                R=p.get("R", 0.2), profile=p.get("profile", "gauss"))
    t_end = p.get("t_end", 300.0)
    f_rm = p.get("f_remove", 1.0)
    H_rm = mat.H_sol + f_rm * (mat.H_liq - mat.H_sol)
    t0 = time.time()
    te = [t for t in TE if t <= t_end]
    r = mod.run_A(t_end=t_end, t_eval=te, H_event=H_rm, rtol=p.get("rtol", 1e-6))
    out = {k: v for k, v in p.items()}
    out.update({"ok": bool(r["ok"]), "t_front_sol": r["t_front_sol"], "t_front_liq": r["t_front_liq"],
                "t_back_sol": r["t_back_sol"], "t_through_A": r["t_back_liq"], "t_cell0": r["t_cell0_liq"],
                "t_eval": [float(x) for x in r["t_eval"]], "Tf": [float(x) for x in r["Tf_eval"]],
                "Tb": [float(x) for x in r["Tb_eval"]], "wall_A": time.time() - t0})
    y = r["y_end"]
    out["t_last"] = r["t_last"]
    out["Tf_last"] = float(mod.T_front(y)); out["Tb_last"] = float(mod.T_back(y))
    out["P_loss_last"] = mod.loss_power(y)
    # melt pool depth at the axis at the end of A (fraction of thickness with T >= liquidus / solidus)
    Tax = mat.T_of_H(y.reshape(mod.nr, mod.nz)[0])
    out["frac_liq_axis_last"] = float(np.mean(Tax >= mat.T_liq)); out["frac_sol_axis_last"] = float(np.mean(Tax >= mat.T_sol))
    Tfr = mat.T_of_H(y.reshape(mod.nr, mod.nz)[:, 0])
    ii = np.nonzero(Tfr >= mat.T_liq)[0]
    out["pool_radius_front_mm"] = float(mod.re[ii[-1] + 1] * 1e3) if len(ii) else 0.0
    if p.get("do_B", False):
        t1 = time.time()
        if r["y_cell0_liq"] is None:
            out.update({"t_through_B": None, "B_note": "never melts: same as A", "B_depth_frac": 0.0})
        else:
            rb = mod.run_explicit(t_end, y_start=r["y_cell0_liq"], t_start=r["t_cell0_liq"], remove_melt=True, f_remove=f_rm)
            out["t_through_B"] = rb["t_through_B"]
            out["B_depth_frac"] = rb["crater_depth_cells"] / mod.nz
            out["B_Tback_end"] = rb["T_back_center_end"]
            out["B_Tfrontcell_end"] = rb["T_frontcell_end"]
            out["B_t_end"] = rb["t_end"]
            out["B_nstep"] = rb["nstep"]
            out["B_note"] = "through" if rb["t_through_B"] is not None else "stalls"
        out["wall_B"] = time.time() - t1
    return out
