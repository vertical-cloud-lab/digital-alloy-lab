import time, numpy as np
from lidmodel import *
m = ss304()
print("304: h(T_sol)=%.0f kJ/kg  h(T_liq)=%.0f kJ/kg  alpha_max=%.2e" % (np.interp(1673, m.T_tab, m.h_tab)/1e3, np.interp(1727, m.T_tab, m.h_tab)/1e3, m.alpha_max))
ms = mild_steel()
print("mild: h(1473K)=%.0f  h(T_sol)=%.0f  h(T_liq)=%.0f kJ/kg alpha_max=%.2e" % (np.interp(1473.15, ms.T_tab, ms.h_tab)/1e3, np.interp(ms.T_sol, ms.T_tab, ms.h_tab)/1e3, np.interp(ms.T_liq, ms.T_tab, ms.h_tab)/1e3, ms.alpha_max))
w = 2.645e-3
for (P, A, L) in [(360, 0.60, 1.52e-3), (225, 0.35, 1.52e-3), (360, 0.35, 1.98e-3)]:
    mod = Model(m, L, w, P*A, eps_f=A, eps_b=A, h_f=10, h_b=10)
    t0 = time.time()
    r = mod.run_A(t_end=300.0, t_eval=[1, 10, 30, 60, 100, 200, 250, 300])
    print("P=%g A=%g L=%.2f mm nr=%d nz=%d  wall %.1fs nfev=%d ok=%s" % (P, A, L*1e3, mod.nr, mod.nz, time.time()-t0, r["nfev"], r["ok"]))
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if k.startswith("t_")})
    if "t_eval" in r:
        print(np.c_[r["t_eval"], r["Tf_eval"], r["Tb_eval"]].round(1))
