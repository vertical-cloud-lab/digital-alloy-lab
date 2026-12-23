"""Purge of FT-1's box with a recoater in it: the box, the BYU module's covered pocket and crevices, and the Zaber.

A multi-compartment, linear, 0-D model of O2 during the start-up purge from air, and a quasi-steady model of the water
that the recoater's polymers and cables add. Standard library + numpy only. Run:

    python desktop-lpbf/fast-track/motion-alternatives/byu-recoater/purge_model.py

Writes out/purge_model.md next to this file. Every input is labeled:
  published  a maker's sheet, a paper or FT-1's own config (with its source),
  model      FT-1's CFD or CAD, or arithmetic on published numbers,
  estimate   a judgment, to check on the bench (the purge itself measures most of them).

O2. Each compartment is well mixed. The box takes the purge flow Q through the diffuser and vents Q (plus any sweep)
at its own O2 fraction. FT-1's CFD found the low diffuser fills the box from the floor up: 1000 ppm (box average) in
3.1 min, against 6.4 min well mixed. config.py turns that into Gas.purge_mixing_factor = 0.48. Here the box's
dynamics use V_eff = 0.48 x V, which gives 3.0 min to 1000 ppm (CFD 3.1) and 4.4 min to 100 ppm (against the CFD's
own tail of about 4.9). A dead volume j trades gas with its parent at q_j = V_j / tau_j, a linear exchange (diffusion
through gaps, or a slow buoyant exchange). A pocket swept with argon from the purge line gets q_s of fresh argon and
spills q_s into the box. The system is dx/dt = A x + b, solved exactly with an eigen-decomposition.

H2O. A polymer part that has sat in room air holds water at its 50 % RH content and, in dry argon, gives it up by
diffusion from a slab: dM/dt = M0 / l * sqrt(D / (pi t)) for t << l^2 / D (Crank), M0 its water, l the half
thickness, D the water diffusivity (estimates). A cable that runs out through a gland has room air in its core, so
water permeates its jacket steadily: P * A * dp / t. The box's water is then x = rate / (molar argon flow).
"""
from __future__ import annotations

import math
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"

# ---------------- the box (FT-1T3) ----------------
V_BOX_L = 23.6            # model: gas volume with the T3 bed and the Zaber in place (config.py Gas.for_bed('t3'), CAD)
Q_PURGE = 20.0            # published (FT-1 config): Gas.purge_flow_Lpm
F_MIX = 0.48              # model (CFD R3.3): Gas.purge_mixing_factor
X_AIR = 209_460.0         # ppm, Gas.air_o2_ppm
X_AR = 2.0                # ppm O2 in argon 5.0, Gas.argon_o2_ppm (supplier maximum)
LEVELS = (1000.0, 100.0)  # ppm: a layer may start (Gas.o2_start_ppm); the purge target fast_track.py counts a build to
V_ZABER_SOLID_L = 0.27    # estimate: the X-LSM150A body, 290 x 45 x 21 mm, leaves the box when the BYU module goes in
V_BYU_SOLID_L = 0.60      # estimate: rail plate 229 cm3, end plates 122, covers 50, rails, blocks, screw, nut, supports

# ---------------- dead volumes (all estimates unless marked) ----------------
# The BYU module's covered pocket: rail plate in front, a 304 top cover with a lipped slot, end plates, a 304 back cover,
# the deck below: about 330 x 65 x 62 mm gross less the parts in it.
V_POCKET_L = 1.0
POCKET_CASES = {          # name: (exchange with the box, L/min; argon swept in from the purge line, L/min)
    "tight lips and fitted covers": (0.01, 0.0),    # a round middle: diffusion alone through ~5-10 mm2 of gaps ~5 mm
                                                    # long gives 0.001-0.002, a stack flow through them 0.1-0.2 (the md)
    "loose covers": (0.10, 0.0),                    # ~50-100 mm2 of gaps, slow buoyant exchange
    "vented: 5 mm gap under the back cover": (1.0, 0.0),   # buoyant exchange, argon in low, air out of the slot
    "swept: 1.5 L/min of the purge argon into the pocket": (0.01, 1.5),
}
# The vented pocket, buoyant (estimates): argon is 38 % denser than air, so the purge's argon flows in through the
# 5 mm x 330 mm gap under the back cover. If the pocket stays mixed, the gap alone exchanges Q = Cd/3 A sqrt(g' H) each
# way (a single opening, Linden 1999). If the argon layers under the pocket's air instead, the air can only leave
# through the top cover's lipped slot, and the stack over the pocket's height sets Q = Cd A_lips sqrt(2 g' h). Either
# way g' falls with the air left in the pocket against the box, so the exchange slows as the pocket clears.
VENT_W_M, VENT_H_M, VENT_CD = 0.33, 0.005, 0.6
POCKET_H_M = 0.062
LIPS_MM2 = (10.0, 50.0, 100.0)   # the lipped slot's open gaps: tight to loose (the tight and loose cases above)
RHO_AIR, RHO_AR = 1.204, 1.661   # kg/m3 at 20 C, 1 atm (published)
T3_MARK = (1.3, 1.0)             # T3 passes run B at <= 1.3 A and <= A + 1 min to 1000 ppm (tests/README.md)
# crevices inside the BYU module (exchange with the pocket, or with the box if there are no covers)
CREVICES_BYU = {
    "40 blind tapped holes with screws, 0.03 cm3 each": (1.2e-3, 40.0),      # (L, tau min): diffusion along the threads
    "voids in the blocks, nut and bearings (not grease-filled)": (4e-3, 5.0),
}
# The Zaber X-LSM150A under its MK-12 shield (o2_budget.py's X-LSM100B estimate: 10-40 cm3, tau 5-60 min, scaled up
# for the longer body). The shield is open at its back and ends: about 0.1 L around the body, exchanged in ~0.2 min.
ZABER_CASES = {
    "Zaber, good case: 15 cm3 in its body, tau 5 min": ((15e-3, 5.0),),
    "Zaber, bad case: 50 cm3 in its body, tau 60 min": ((50e-3, 60.0),),
}
ZABER_SHIELD = (0.10, 0.2)    # L, tau min (estimate)

# ---------------- water ----------------
H2O_POWDER_ML_MIN = 0.14  # published (FT-1 config): Gas.h2o_src_mL_min, vapor from the powder and the box in a build
H2O_ARGON_PPM = 3.0       # Gas.argon_h2o_ppm (argon 5.0 supplier maximum)
ML_PER_MOL = 24_450.0     # mL of gas per mol at 25 C, 1 atm
FLOWS = {"purge 20 L/min": 20.0, "T3 lasing 86 L/min": 86.0, "idle 5 L/min": 5.0, "loop bleed 2 L/min": 2.0}
DP_H2O_PA = 0.4 * 2640.0  # room air at 22 C, 40 % RH (estimate for a Provo lab in winter; Gas.air_h2o_ppm uses 50 %)

# Parts that hold water: (set, part, material, mass g, water at 50 % RH (fraction), half thickness mm, D m2/s).
# 50 % RH contents: POM 0.3 % (Delrin 100P), PA66 2.6 % (Zytel 101L), PBT 0.25 % (Ultradur B4520): published, see
# argon-review.md; FKM 0.05 % and NBR 0.5 % (estimates, under Parker's vacuum weight losses of 0.07-0.09 % and
# 1-3.5 %); FR-4 0.15 % (Isola 370HR 24 h immersion, used as an upper bound at 50 % RH); epoxy potting 0.3 % (estimate).
# Diffusivities are estimates for 35-40 C (order of magnitude only).
PARTS = [
    ("BYU as bought", "MGN12H end caps (4)", "POM (estimate)", 4.0, 0.003, 1.5, 1e-12),
    ("BYU as bought", "MGN12H ball retainers (4)", "POM (estimate)", 1.2, 0.003, 0.3, 1e-12),
    ("BYU as bought", "MGN12H end seals (4)", "NBR on steel", 1.2, 0.005, 1.0, 1e-11),
    ("BYU as bought", "ball nut wipers and return parts", "PA66 or POM (estimate)", 5.0, 0.026, 1.0, 5e-13),
    ("BYU as bought", "BK/BF bearing seals and cages", "NBR, PA66 (estimate)", 1.5, 0.015, 0.5, 5e-12),
    ("BYU as bought", "two M8 sensors' faces and potting", "PBT, epoxy (estimate)", 3.0, 0.003, 1.0, 1e-12),
    ("BYU substituted", "FKM wipers, lip strips, shaft seals, face O-ring", "FKM", 3.0, 0.0005, 1.0, 1e-12),
    ("Zaber X-LSM150A", "controller PCB (built in)", "FR-4 (estimate)", 12.0, 0.0015, 0.8, 1e-12),
    ("Zaber X-LSM150A", "stepper: bobbins, slot liners, leads", "PA66/PBT, enamel (estimate)", 4.0, 0.015, 0.5, 5e-13),
    ("Zaber X-LSM150A", "M8 and power connectors", "PBT/PA (estimate)", 4.0, 0.015, 1.0, 5e-13),
    ("Zaber X-LSM150A", "lead-screw nut and internal plastics", "POM/PTFE-filled (estimate)", 3.0, 0.003, 1.0, 1e-12),
]
# Cables that leave through the box's existing M20 gland (in the box with either stage, so not counted here):
# (set, cable, jacket, length inside m, OD mm, wall mm, P_H2O Barrer).
# P from water-vapor transmission: FEP about 0.4 g mil/(100 in2 day) is about 50 Barrer; plasticized PVC ~500-2,500;
# polyether PUR/TPU ~5,000-30,000 (estimates; 1 g mil/(100 in2 day) at 38 C, 90 % RH is about 127 Barrer).
CABLES = [
    ("BYU as bought", "two M8 sensor cordsets (bom.csv B05)", "PVC", 1.0, 4.3, 0.6, 2_500.0),   # PVC's upper end
    ("BYU substituted", "two M8 cordsets with PTFE or FEP jackets", "FEP/PTFE", 1.0, 4.3, 0.6, 50.0),
    ("Zaber X-LSM150A", "M8 data cordset and 2-wire power lead", "PUR", 1.0, 5.0, 0.7, 10_000.0),
]
BARRER_SI = 3.348e-16     # mol m / (m2 s Pa)


def build(comps, q_purge=Q_PURGE, f_mix=F_MIX, v_box=V_BOX_L):
    """comps: list of (name, V_L, parent_index, q_exchange_Lpm, q_sweep_Lpm). Index 0 is the box."""
    names = ["box"] + [c[0] for c in comps]
    vol = np.array([f_mix * v_box] + [c[1] for c in comps])
    n = len(names)
    A = np.zeros((n, n))
    b = np.zeros(n)
    q_box_in = q_purge - sum(c[4] for c in comps)        # a sweep is taken from the purge line, before the diffuser
    A[0, 0] -= q_purge                                   # the box vents the whole purge flow
    b[0] += q_box_in * X_AR
    for i, (_, _, parent, q, qs) in enumerate(comps, start=1):
        A[i, i] -= q
        A[i, parent] += q
        A[parent, parent] -= q
        A[parent, i] += q
        if qs:                                           # fresh argon in, the same out to the box
            A[i, i] -= qs
            b[i] += qs * X_AR
            A[0, i] += qs
    return names, vol, A / vol[:, None], b / vol


def solve(names, vol, A, b, t):
    """x(t) for every compartment, from air, on the time grid t (min)."""
    x_ss = -np.linalg.solve(A, b)
    w, V = np.linalg.eig(A)
    c = np.linalg.solve(V, np.full(len(names), X_AIR) - x_ss)
    x = (V @ (c[:, None] * np.exp(np.outer(w, t)))).real + x_ss[:, None]
    return x


def t_to(t, x, level):
    above = np.nonzero(x > level)[0]
    if len(above) == 0:
        return 0.0
    k = above[-1]
    return float(t[k + 1]) if k + 1 < len(t) else float("inf")


def o2_runs():
    t = np.linspace(0.0, 600.0, 60_001)                 # 0.01 min steps to 10 h
    v_byu = V_BOX_L + V_ZABER_SOLID_L - V_BYU_SOLID_L    # all the gas with the BYU module in, the pocket's included
    runs = []
    # baseline: the box with the Zaber's dead volumes left out (the CFD's box)
    runs.append(("box alone (the CFD's box; no stage voids)", [], V_BOX_L))
    for nm, body in ZABER_CASES.items():
        comps = [("shield gap", ZABER_SHIELD[0], 0, ZABER_SHIELD[0] / ZABER_SHIELD[1], 0.0)]
        comps += [("body", v, 0, v / tau, 0.0) for v, tau in body]
        runs.append((nm, comps, V_BOX_L))
    # BYU, no covers: crevices straight to the box
    comps = [(k, v, 0, v / tau, 0.0) for k, (v, tau) in CREVICES_BYU.items()]
    runs.append(("BYU, no covers (crevices only)", comps, v_byu))
    for nm, (q, qs) in POCKET_CASES.items():
        comps = [("pocket", V_POCKET_L, 0, q, qs)]
        comps += [(k, v, 1, v / tau, 0.0) for k, (v, tau) in CREVICES_BYU.items()]
        runs.append((f"BYU, covered, {nm}", comps, v_byu - V_POCKET_L))
    rows = []
    for nm, comps, vb in runs:
        names, vol, A, b = build(comps, v_box=vb)
        x = solve(names, vol, A, b, t)
        xb = x[0]
        t1, t2 = (t_to(t, xb, lv) for lv in LEVELS)
        # what the dead volumes add, quasi-steady: their O2 outflow over the purge flow
        add = {}
        for tm in (10.0, 30.0, 60.0):
            k = int(round(tm / (t[1] - t[0])))
            src = 0.0
            for i, (_, _, parent, q, qs) in enumerate(comps, start=1):
                if parent == 0:                            # exchange, plus a sweep's spill above fresh argon
                    src += q * (x[i, k] - x[0, k]) + qs * (x[i, k] - X_AR)
            add[tm] = src                                  # ppm*L/min of O2 into the box
        rows.append((nm, t1, t2, add, vb))
    return rows


def pocket_scan(qs=(0.005, 0.01, 0.02, 0.033, 0.05, 0.1, 0.2, 0.5, 1.0, 1.5, 2.0, 4.0)):
    """The covered pocket's exchange is the biggest unknown: times to 1000 / 100 ppm across it (no sweep)."""
    t = np.linspace(0.0, 600.0, 60_001)
    vb = V_BOX_L + V_ZABER_SOLID_L - V_BYU_SOLID_L - V_POCKET_L
    out = []
    for q in qs:
        comps = [("pocket", V_POCKET_L, 0, q, 0.0)] + [(k, v, 1, v / tau, 0.0) for k, (v, tau) in CREVICES_BYU.items()]
        names, vol, A, b = build(comps, v_box=vb)
        x = solve(names, vol, A, b, t)
        out.append((q, V_POCKET_L / q, t_to(t, x[0], LEVELS[0]), t_to(t, x[0], LEVELS[1])))
    return out


def fm(v):
    """Two significant figures, without exponents."""
    return f"{v:.0f}" if v >= 10 else f"{v:.2g}"


def g_prime():
    return 9.81 * (RHO_AR - RHO_AIR) / (0.5 * (RHO_AR + RHO_AIR))


def vent_q_gap():
    """L/min each way through the vent gap alone at full air-argon contrast (single-opening exchange, estimate)."""
    return VENT_CD / 3.0 * VENT_W_M * VENT_H_M * math.sqrt(g_prime() * VENT_H_M) * 60_000.0


def vent_q_stack(a_mm2):
    """L/min up through the top cover's lips at full contrast, argon in at the bottom gap (stack flow, estimate)."""
    return VENT_CD * a_mm2 * 1e-6 * math.sqrt(2.0 * g_prime() * POCKET_H_M) * 60_000.0


def vent_run(q_full, t_end=240.0, dt=0.002):
    """The vented pocket with q = q_full sqrt(air contrast): box, pocket and the crevices, explicit Euler on the same
    compartments as build(). Returns (t to 1000, t to 100, O2 the pocket adds to the box at 10 / 30 / 60 min in
    ppm*L/min)."""
    vb = V_BOX_L + V_ZABER_SOLID_L - V_BYU_SOLID_L - V_POCKET_L
    crev = list(CREVICES_BYU.values())
    v = np.array([F_MIX * vb, V_POCKET_L] + [c[0] for c in crev])
    x = np.full(len(v), X_AIR)
    t1 = t2 = None
    add = {}
    for k in range(1, int(round(t_end / dt)) + 1):
        q = q_full * math.sqrt(abs(x[1] - x[0]) / X_AIR)
        d = np.zeros_like(x)
        d[0] = Q_PURGE * (X_AR - x[0]) + q * (x[1] - x[0])
        d[1] = q * (x[0] - x[1])
        for i, (vc, tau) in enumerate(crev, start=2):
            f = vc / tau * (x[i] - x[1])
            d[i] -= f
            d[1] += f
        x = x + dt * d / v
        tm = k * dt
        if t1 is None and x[0] <= LEVELS[0]:
            t1 = tm
        if t2 is None and x[0] <= LEVELS[1]:
            t2 = tm
        for mark in (10.0, 30.0, 60.0):
            if mark not in add and tm >= mark - 1e-9:
                add[mark] = float(q * (x[1] - x[0]))
    return t1, t2, add


def vent_threshold(mark, lo=0.5, hi=10.0):
    """The smallest constant exchange (L/min, above lo) at which the vented pocket reaches 1000 ppm by mark (min)."""
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        lo, hi = (lo, mid) if pocket_scan((mid,))[0][2] <= mark else (mid, hi)
    return hi


def h2o_tables():
    out = {}
    for tset in sorted({p[0] for p in PARTS} | {c[0] for c in CABLES}):
        parts = [p for p in PARTS if p[0] == tset]
        cables = [c for c in CABLES if c[0] == tset]
        held = sum(m * w * 1e3 for _, _, _, m, w, _, _ in parts)                  # mg at 50 % RH
        rate = {}
        for th in (1.0, 4.0, 24.0):
            ts = th * 3600.0
            r = 0.0                                                              # mg/s
            for _, _, _, m, w, l_mm, D in parts:
                l = l_mm * 1e-3
                M0 = m * w * 1e3
                frac_rate = (1.0 / l) * math.sqrt(D / (math.pi * ts))
                if ts > 0.2 * l * l / D:                                         # late: first mode of the slab
                    frac_rate = 2 * D / (l * l) * math.exp(-math.pi ** 2 * D * ts / (4 * l * l))
                r += M0 * frac_rate
            perm = 0.0                                                           # mol/s
            for _, _, _, Lm, od, wall, P in cables:
                A = math.pi * (od - wall) * 1e-3 * Lm
                perm += P * BARRER_SI * A * DP_H2O_PA / (wall * 1e-3)
            rate[th] = (r / 18.015e3 + perm)                                     # mol/s of water
        out[tset] = (held, rate, perm)
    return out


def main():
    OUT.mkdir(exist_ok=True)
    rows = o2_runs()
    base = rows[0]
    L = ["# Purge with a recoater in the box (purge_model.py)", "",
         "0-D, linear, from air, at FT-1's 20 L/min start-up purge through the low diffuser (Gas.purge_flow_Lpm, "
         "Gas.purge_mixing_factor 0.48). Box average O₂. Dead volumes and exchange rates are estimates; the analyzer "
         "on the first real purge measures the sum.", "",
         "## O₂: time to 1000 and 100 ppm", "",
         "| case | box gas (L) | to 1000 ppm (min) | to 100 ppm (min) | the stage's voids still add, at 10 / 30 / 60 min (ppm at 20 L/min) |",
         "|---|---:|---:|---:|---|"]
    for nm, t1, t2, add, vb in rows:
        a = " / ".join(f"{add[k] / Q_PURGE:.3g}" for k in (10.0, 30.0, 60.0))
        L.append(f"| {nm} | {vb:.1f} | {t1:.1f} | {t2:.1f} | {a} |")
    L += ["", f"The box alone reaches 1000 ppm in {base[1]:.1f} min (CFD 3.1) and 100 ppm in {base[2]:.1f} min "
          "(CFD ≈ 4.9, its own exponential tail). The differences between rows are what the stage costs.", "",
          "What the stage's voids add, divided by a lower flow, is the floor they hold after the purge: ×4 at the "
          "5 L/min idle, ×10 at a 2 L/min bleed, ×0.23 at the T3's 86 L/min.", "",
          "The pocket's exchange is the largest unknown. Across it (covered, no sweep):", "",
          "| exchange with the box (L/min) | τ (min) | to 1000 ppm (min) | to 100 ppm (min) |", "|---:|---:|---:|---:|"]
    L += [f"| {q:g} | {tau:.0f} | {t1:.1f} | {t2:.1f} |" for q, tau, t1, t2 in pocket_scan()]
    L += ["", "The worst is a pocket that empties in 20-50 min: about 35-40 min to 100 ppm. A tighter one stays just "
          "under 100 ppm at 20 L/min but holds tens of ppm for hours; a looser one empties sooner.", ""]
    A1 = base[1]
    mark = min(T3_MARK[0] * A1, A1 + T3_MARK[1])
    qt = vent_threshold(mark)
    slow = pocket_scan((0.1,))[0]          # a very slow exchange: the pocket hardly joins the box
    vr = [("the gap alone, the pocket's gas mixed", vent_q_gap())]
    vr += [(f"through the top cover's lips, {a:g} mm² of gaps (the argon layered under the air; indicative)",
            vent_q_stack(a)) for a in LIPS_MM2]
    L += ["### The vent, buoyant (model, estimates)", "",
          f"T3 passes run B if it reaches 1000 ppm within 1.3 times run A's time: {mark:.2f} min, with the box alone "
          f"here as A. The vented case above meets that only because it assumes 1 L/min. Searched over 0.5-10 L/min, a "
          f"constant exchange needs at least {qt:.2f} L/min. A very slow one also meets it, because the pocket hardly "
          f"joins the box (at {slow[0]:g} L/min, 1000 ppm in {slow[2]:.1f} min), but then holds air: 100 ppm takes "
          f"{slow[3]:.0f} min (the scan above). What drives "
          "a vent is buoyancy: argon is 38 % denser than air, so it flows in through the gap at the bottom, and the "
          "exchange slows with the air left in the pocket (q falls with the square root of the contrast):", "",
          "| how the pocket exchanges | at full contrast (L/min) | to 1000 ppm (min) | to 100 ppm (min) | the pocket "
          "adds at 30 min: 20 / 5 L/min (ppm) |", "|---|---:|---:|---:|---|"]
    vent_t = []
    for nm, qf in vr:
        t1, t2, add = vent_run(qf)
        vent_t.append(t1)
        L.append(f"| {nm} | {qf:.2f} | {t1:.1f} | {t2:.1f} | {fm(add[30.0] / Q_PURGE)} / {fm(add[30.0] / 5.0)} |")
    L += ["", f"**So the vent isn't a remedy to count on.** If the pocket's gas stays mixed, the 5 × 330 mm gap alone "
          f"exchanges about {vr[0][1]:.1f} L/min and passes. But once the argon inside rises past a gap at the "
          "pocket's bottom, the lighter air above can only leave through the top cover's lipped slot, and the lips' "
          "gaps, which aren't known within a factor of ten, set the time: "
          f"{min(vent_t[1:]):.1f}-{max(vent_t[1:]):.1f} min across 10-100 mm², against the {mark:.2f} min mark. The "
          "swept case (1.5 L/min of the purge argon into the pocket) is forced flow and doesn't depend on any of this.",
          "", "The lips' rows are indicative: they take the flow from a layered pocket but then treat the pocket's gas "
          "as mixed to get its O₂. A separate check with the air displaced instead (the second review's, not in this "
          "script) gave 2.9-5.7 min across the same gaps, which still straddles the mark, so the conclusion stands.",
          ""]
    L += [
          "Inputs (estimates unless marked):", "",
          f"- Pocket: {V_POCKET_L} L of gas (about 330 × 65 × 62 mm less the parts in it); box gas with the BYU module "
          f"= 23.6 + {V_ZABER_SOLID_L} (the Zaber out) − {V_BYU_SOLID_L} (the module's metal) − the pocket.",
          "- Pocket exchange: " + "; ".join(f"{k}: {q:g} L/min" + (f", sweep {s:g} L/min" if s else "")
                                         for k, (q, s) in POCKET_CASES.items()) + ".",
          "- Crevices: " + "; ".join(f"{k}: {v * 1e3:g} cm³, τ {tau:g} min" for k, (v, tau) in CREVICES_BYU.items()) + ".",
          f"- Zaber: body voids as in the rows; the gap under the MK-12 shield {ZABER_SHIELD[0]} L, τ {ZABER_SHIELD[1]} min.",
          ]
    # water
    h = h2o_tables()
    pw = H2O_POWDER_ML_MIN / ML_PER_MOL / 60.0      # mol/s
    L += ["", "## H₂O: what the recoater's polymers and cables add (quasi-steady, estimates)", "",
          "| source | water held at 50 % RH (mg) | at 1 h: 20 / 86 / 5 / 2 L/min (ppm) | at 4 h | at 24 h | of which cables, any time, at 20 L/min (ppm) |",
          "|---|---:|---|---|---|---:|"]

    def ppm(mol_s, Lpm):
        return mol_s / (Lpm * 1000.0 / ML_PER_MOL / 60.0) * 1e6

    for tset, (held, rate, perm) in h.items():
        cells = [" / ".join(fm(ppm(rate[th], q)) for q in FLOWS.values()) for th in (1.0, 4.0, 24.0)]
        L.append(f"| {tset} | {held:.0f} | {cells[0]} | {cells[1]} | {cells[2]} | {fm(ppm(perm, 20.0))} |")
    L.append(f"| powder and box in a build (Gas.h2o_src_mL_min 0.14 mL/min) | – | "
             + " / ".join(fm(ppm(pw, q)) for q in FLOWS.values()) + " | same | same | – |")
    L.append(f"| argon 5.0 itself | – | {H2O_ARGON_PPM:g} at any flow | | | – |")
    L += ["", "- Each polymer part gives up water by diffusion (half thickness and D in the script); after the first day "
          "only the thick, slow parts still give. Cables that run out through a gland have room air in their core, "
          "so their jackets pass water at a steady rate (the last column). The BYU module's PVC cordsets are "
          + "{:.0f} % of 'as bought' at 1 h, {:.0f} % at 4 h and {:.0f} % at 24 h".format(
              *(100 * h['BYU as bought'][2] / h['BYU as bought'][1][th] for th in (1.0, 4.0, 24.0)))
          + " (PVC's upper end, 2,500 Barrer; at its lower end, 500, a fifth of that). They leave through the box's "
          "existing M20 gland, so no new gland is counted.",
          "- With the loop's dryer (option K/L), the dryer takes the whole flow and these sources hardly show; they "
          "matter once-through and at low flow.",
          f"- Room air for the cable cores at 40 % RH and 22 °C ({DP_H2O_PA:.0f} Pa of water vapor, estimate)."]
    (OUT / "purge_model.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
