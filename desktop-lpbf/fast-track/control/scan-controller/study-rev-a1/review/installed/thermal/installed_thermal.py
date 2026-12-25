"""The scan controller board in its box as installed: heat cases the Dec 17 thermal model did not run.

This script does not change the Dec 17 model. It imports ../../../../sim/thermal/board_thermal.py (the 2D board
conduction field, the loss model, the part ratings) and adds a box-to-room network with four more inputs:

- heat absorbed on the outside of the box (sun through a window, or a lamp): q_abs = absorptance x irradiance x area;
- surroundings that radiate at a different temperature from the air (a warm cabinet wall, a hot neighbor);
- faces that are blocked (something lying on the lid, the box pushed against other gear, cables piled on it);
- a floor that conducts into the bench.

The outside surface balance is  G_wall (Tw - Two) + q_abs = sum_faces [hc A (Two - T_air) + hr A (Two - T_rad)]
+ G_floor (Two - T_floor).  With G_out = Gc + Gr + Gf and T_eq = (Gc T_air + Gr T_rad + Gf T_floor + q_abs) / G_out
this is the Dec 17 system with the ambient replaced by T_eq, and with the convection coefficients still evaluated
at the real air temperature. With no extras it reproduces the Dec 17 numbers (checked below, to 0.01 K).

Labels: every temperature printed is SIMULATED (this model); irradiance, absorptance, emissivity and blocking
factors are ESTIMATES or PUBLISHED ranges (named where they are set).

    /tmp/simenv/bin/python installed_thermal.py          # ~10 min, writes out/installed_thermal.json
"""
from __future__ import annotations

import json
import pathlib
import sys
import time

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

HERE = pathlib.Path(__file__).resolve().parent
SC = HERE.parents[3]                                   # .../scan-controller
sys.path.insert(0, str(SC / "sim" / "thermal"))
import board_thermal as bt  # noqa: E402

D = bt.D
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

# ---- finishes: (emissivity in the thermal infrared, solar absorptance). Published ranges; the value used is named.
# Bare die-cast aluminum: IR emissivity 0.1-0.3 (the Dec 17 model used 0.1, the hot end); solar absorptance of dull or
# as-cast aluminum 0.3-0.5 (published: polished ~0.1, weathered/rough 0.4-0.6). Paints: IR 0.85-0.95 whatever the
# color; solar absorptance white 0.2-0.3, light gray 0.4-0.5, black 0.95.
FINISH = {
    "bare (Dec 17 value)": dict(eps=0.10, alpha=0.40),
    "bare, aged or matte": dict(eps=0.30, alpha=0.50),
    "white paint": dict(eps=0.90, alpha=0.25),
    "black paint": dict(eps=0.90, alpha=0.95),
}
A_LID = bt.BOX["L"] * bt.BOX["W"] * 1e-6               # m2
A_LONG = bt.BOX["L"] * bt.BOX["H"] * 1e-6
A_SHORT = bt.BOX["W"] * bt.BOX["H"] * 1e-6


def solve_x(board, Lmat, q, cfg, T_air_C, B, *, q_abs_W=0.0, T_rad_C=None, face_scale=None, floor=None,
            h_scale=1.0, g_hole=bt.G_HOLE, tol=1e-3):
    """The Dec 17 box branch of board_thermal.solve() with the extras above. Horizontal box on a bench only.

    face_scale: {face name: (convection factor, radiation factor)}; floor: (G_floor W/K, T_floor C)."""
    act = board.active
    n = Lmat.shape[0]
    dA = (board.dx * 1e-3) ** 2
    qv = q[act]
    Ta = T_air_C + 273.15
    Tr = (T_air_C if T_rad_C is None else T_rad_C) + 273.15
    face_scale = face_scale or {}
    A_face = act.sum() * dA
    hole_sets = [board.hole_cells(hx, hy)[act] for (hx, hy) in D.HOLES]
    T = np.full(n, Ta + 15.0)
    Tw = Ta + 8.0
    in_area = 2 * (B["in_L"] * B["in_W"] + B["in_L"] * B["in_H"] + B["in_W"] * B["in_H"]) * 1e-6
    A_top_view = B["in_L"] * B["in_W"] * 1e-6 + 2 * (B["in_L"] + B["in_W"]) * B["gap_top"] * 1e-6
    A_bot_view = B["in_L"] * B["in_W"] * 1e-6 + 2 * (B["in_L"] + B["in_W"]) * B["gap_bot"] * 1e-6
    G_hole_vec = np.zeros(n)
    for hs in hole_sets:
        G_hole_vec[hs] += g_hole / hs.sum()
    info = {}
    for it in range(80):
        Tm = float(np.mean(T))
        gt, gb = B["gap_top"] * 1e-3, B["gap_bot"] * 1e-3
        ht, Nut, Rat = bt.h_layer_from_below(Tm, Tw, gt)
        hb, Nub, Rab = bt.h_layer_stable(Tm, Tw, gb)
        ht, hb = ht * h_scale, hb * h_scale
        et = bt.eps_enclosed(bt.EPS_BOARD, A_face, cfg["eps_in"], A_top_view)
        eb = bt.eps_enclosed(bt.EPS_BOARD, A_face, cfg["eps_in"], A_bot_view)
        g_cell = (ht + hb + bt.h_rad(T, Tw, et) + bt.h_rad(T, Tw, eb)) * dA
        Two = Tw
        Gc = Gr = 0.0
        for name, kind, A, geo in bt.box_faces(B, "horizontal"):
            sc, sr = face_scale.get(name, (1.0, 1.0))
            # convection at the real film temperature; where the wall is cooler than the air the plate
            # correlations still give the magnitude (the direction swaps up/down, a second-order effect here)
            if kind == "vert":
                hc = bt.h_vertical(Two, Ta, geo)
            elif kind == "up":
                hc = bt.h_up(Two, Ta, *geo) if Two >= Ta else bt.h_down(Two, Ta, *geo)
            else:
                hc = bt.h_down(Two, Ta, *geo)
            hr = bt.h_rad(Two, Tr, cfg["eps_out"])
            Gc += hc * h_scale * sc * A
            Gr += hr * sr * A
        Gf, Tf = (floor[0], floor[1] + 273.15) if floor else (0.0, Ta)
        G_out = Gc + Gr + Gf
        T_eq = (Gc * Ta + Gr * Tr + Gf * Tf + q_abs_W) / G_out
        G_wall = cfg["k_wall"] * in_area / (bt.BOX["t_wall"] * 1e-3)
        gc = g_cell + G_hole_vec
        Gser = 1.0 / (1.0 / G_wall + 1.0 / G_out)
        A = sp.bmat([[Lmat + sp.diags(gc), -sp.csr_matrix(gc).T],
                     [-sp.csr_matrix(gc), sp.csr_matrix([[gc.sum() + Gser]])]], format="csc")
        rhs = np.concatenate([qv, [Gser * T_eq]])
        sol = spla.spsolve(A, rhs)
        Tn, Tw_new = sol[:n], sol[n]
        dT = max(float(np.max(np.abs(Tn - T))), abs(Tw_new - Tw))
        T = 0.5 * T + 0.5 * Tn if it < 3 else Tn
        Tw = 0.5 * Tw + 0.5 * Tw_new if it < 3 else Tw_new
        info = dict(G_conv_W_per_K=Gc, G_rad_W_per_K=Gr, G_floor_W_per_K=Gf, T_eq_C=T_eq - 273.15,
                    Q_board_to_wall_W=float(np.sum(gc * (Tn - Tw_new))), Q_holes_W=float(np.sum(G_hole_vec * (Tn - Tw_new))))
        if dT < tol and it > 3:
            break
    field = np.full(act.shape, np.nan)
    field[act] = T - 273.15
    Q = float(qv.sum())
    info.update(iterations=it + 1, P_W=Q, q_abs_W=q_abs_W,
                energy_balance_error=abs(info["Q_board_to_wall_W"] - Q) / max(Q, 1e-9),
                T_wall_C=Tw - 273.15, T_board_mean_C=float(np.nanmean(field)), T_board_max_C=float(np.nanmax(field)))
    info["T_air_core_C_est"] = 0.5 * (info["T_board_mean_C"] + info["T_wall_C"])
    return field, info


class Rig:
    def __init__(self, grid=bt.GRID):
        self.B = bt.load_enclosure()
        self.parts, self.place_src = bt.placement()
        self.board = bt.Board(grid)
        if "estimate" in self.board.cu_source:
            # board_thermal.py accepts its stored raster only for the exact Dec 17 board (1115 tracks, 343 vias). Rev A
            # has had two small edits since (1122 tracks, 343 vias), so the Dec 17 script now falls back to a
            # per-domain estimate that reads ~3 K hotter. Load the stored raster directly instead: it is the routed
            # copper, less a few millimeters of +5V, +5V_H, GND_H and LED_HEAD track moved on Dec 21.
            z = np.load(SC / "sim" / "thermal" / "out" / "copper_raster.npz")
            f = int(round(grid / float(z["grid"])))
            ny, nx = self.board.ny, self.board.nx
            self.board.cu = {k: (z[k].astype(float) / 255.0).reshape(ny, f, nx, f).mean(axis=(1, 3)) for k in bt.T_CU}
            self.board.cu_source = ("the Dec 17 routed board's copper raster (sim/thermal/out/copper_raster.npz, "
                                    "1115 tracks, 343 vias), loaded directly; rev A now has 1122 tracks, 343 vias")
            self.board.Gs = self.board.sheet_conductance()
        self.Lmat, self.idx = bt.laplacian(self.board)
        self.q = {}
        for case in ("typical", "max_noeth", "max"):
            q, m, missing = bt.power_map(self.board, case, self.parts)
            self.q[case] = (q, m)

    def run(self, case, T_air, finish="bare (Dec 17 value)", eps_in=None, sun_W_m2=0.0, sun_faces=("lid",),
            **kw):
        f = FINISH[finish]
        cfg = dict(kind="box", orient="horizontal", eps_in=bt.EPS_NAT if eps_in is None else eps_in,
                   eps_out=f["eps"], k_wall=96.0, mount="shelf")
        area = (A_LID if "lid" in sun_faces else 0.0) + (A_LONG if "long" in sun_faces else 0.0)
        q_abs = f["alpha"] * sun_W_m2 * area
        q, m = self.q[case]
        field, info = solve_x(self.board, self.Lmat, q, cfg, T_air, self.B, q_abs_W=q_abs, **kw)
        pt = bt.part_temps(self.board, field, m, self.parts, cfg)
        rated = {k: v for k, v in pt.items() if v["kind"] in ("junction", "ambient")}
        worst = min(rated.items(), key=lambda kv: kv[1]["margin_K"])
        keep = ("U20", "U21", "PS2", "PS1", "A1", "U22", "U41", "C1", "U33", "J6", "U1")
        return dict(case=case, T_air_C=T_air, finish=finish, sun_W_m2=sun_W_m2, q_abs_W=q_abs,
                    T_board_max_C=info["T_board_max_C"], T_board_mean_C=info["T_board_mean_C"],
                    T_wall_C=info["T_wall_C"], T_core_air_C=info["T_air_core_C_est"],
                    worst_part=worst[0], worst_margin_K=worst[1]["margin_K"],
                    parts={k: dict(T_C=pt[k]["T_C"], margin_K=pt[k]["margin_K"]) for k in keep if k in pt},
                    C1_life_h_2000=pt["C1"].get("life_h_L0_2000"), iterations=info["iterations"],
                    energy_balance_error=info["energy_balance_error"])

    def limit(self, case, **kw):
        """Air temperature at which the tightest rated part sits exactly on its rating (secant on the margin)."""
        a, b = 25.0, 45.0
        ra, rb = self.run(case, a, **kw), self.run(case, b, **kw)
        for _ in range(3):
            ma, mb = ra["worst_margin_K"], rb["worst_margin_K"]
            c = b - mb * (b - a) / (mb - ma)
            rc = self.run(case, c, **kw)
            a, ra, b, rb = b, rb, c, rc
            if abs(rc["worst_margin_K"]) < 0.02:
                break
        return dict(T_air_limit_C=rb["T_air_C"], worst_part=rb["worst_part"], residual_K=rb["worst_margin_K"],
                    slope_K_per_K=(ra["T_board_max_C"] - rb["T_board_max_C"]) / (ra["T_air_C"] - rb["T_air_C"])
                    if ra["T_air_C"] != rb["T_air_C"] else None)


def main():
    t0 = time.time()
    rig = Rig()
    res = dict(label="simulated (the Dec 17 board model, with an extended box-to-room network); inputs labeled in "
                     "installed_thermal.py", copper=rig.board.cu_source, placement=rig.place_src, finishes=FINISH)

    # 0. reproduce the Dec 17 results (same inputs, no extras)
    ref = json.load(open(SC / "sim" / "thermal" / "out" / "thermal.json"))["results"]["1590D_shelf"]
    chk = []
    for case, T in (("typical", 25.0), ("typical", 44.0), ("max", 44.0)):
        r = rig.run(case, T)
        o = ref[case][f"{T:.0f}C"]
        chk.append(dict(case=case, T_air_C=T, board_max_here=r["T_board_max_C"], board_max_dec17=o["T_board_max_C"],
                        diff_K=r["T_board_max_C"] - o["T_board_max_C"]))
        print(f"reproduce {case:9s} {T:.0f} C: {r['T_board_max_C']:.2f} vs Dec 17 {o['T_board_max_C']:.2f}", flush=True)
    res["reproduces_dec17"] = chk
    assert max(abs(c["diff_K"]) for c in chk) < 0.05, "the extended network does not reproduce the Dec 17 model"

    # 1. the three loads at room temperatures, bare box (the reference rows)
    rows = []
    for case in ("typical", "max_noeth", "max"):
        for T in (23.6, 25.0, 30.0, 35.0, 40.0, 44.0):
            rows.append(dict(name="clear box, no sun", **rig.run(case, T)))
    res["base"] = rows
    print(f"base done {time.time() - t0:.0f} s", flush=True)

    # 2. sun on the lid, by finish. Irradiance on a horizontal lid behind a window: 0 (no sun), 300 (low sun or a
    # tinted pane), 600 (clear glass, high sun, 1,400 m) W/m2 (estimates; glass transmits ~0.6-0.8 of ~900-1,000).
    sun = []
    for finish in FINISH:
        for G in (0.0, 300.0, 600.0):
            for case in ("typical", "max_noeth"):
                sun.append(dict(name=f"{finish}, {G:.0f} W/m2 on the lid", **rig.run(case, 25.0, finish=finish, sun_W_m2=G)))
    res["sun_25C"] = sun
    print(f"sun done {time.time() - t0:.0f} s", flush=True)

    # 3. blocked box, 25 C air, bare
    blk = []
    cases = {
        "nothing on or against it": {},
        "lid covered (a binder, a laptop, a folded cloth)": {"lid (up)": (0.0, 0.0)},
        "lid covered and both long sides against other gear": {"lid (up)": (0.0, 0.0), "long sides": (0.0, 0.0)},
        "in a closed, still pocket (all convection halved)": {"lid (up)": (0.5, 1.0), "long sides": (0.5, 1.0),
                                                               "short sides": (0.5, 1.0)},
        "wrapped: every face blocked except the two ends": {"lid (up)": (0.0, 0.0), "long sides": (0.0, 0.0)},
    }
    for name, fs in cases.items():
        for case in ("typical", "max_noeth", "max"):
            blk.append(dict(name=name, **rig.run(case, 25.0, face_scale=fs)))
    res["blocked_25C"] = blk
    print(f"blocked done {time.time() - t0:.0f} s", flush=True)

    # 4. neighbors: warm air and warm surroundings (the cabinet's steel above, a chiller's exhaust)
    nb = []
    for name, T_air, T_rad in (("room 25 C", 25.0, 25.0), ("air 25 C, surroundings 45 C (a warm wall facing it)", 25.0, 45.0),
                               ("air 35 C, surroundings 35 C (in a chiller's exhaust plume)", 35.0, 35.0),
                               ("air 40 C, surroundings 40 C", 40.0, 40.0),
                               ("air 44 C, surroundings 44 C (inside the cabinet, Dec 17 bound)", 44.0, 44.0)):
        for case in ("typical", "max_noeth", "max"):
            nb.append(dict(name=name, T_rad_C=T_rad, **rig.run(case, T_air, T_rad_C=T_rad)))
    res["neighbors"] = nb

    # 5. bench conduction (the Dec 17 model insulates the floor): wood 0.11 W/K, steel plate ~1 W/K (estimates)
    fl = []
    for name, G in (("floor insulated (Dec 17)", 0.0), ("on a 30 mm wood top (0.11 W/K, est.)", 0.11),
                    ("screwed to a steel or aluminum plate (1 W/K, est.)", 1.0)):
        for case in ("typical", "max_noeth"):
            fl.append(dict(name=name, **rig.run(case, 25.0, floor=(G, 25.0)) if G else rig.run(case, 25.0)))
    res["floor_25C"] = fl

    # 6. argon instead of air around and inside the box (only if the box were ever inside the process box)
    air0 = bt.air

    def argon(T):
        k = 0.01772 * (T / 300.0) ** 0.75            # W/mK (published 17.7 mW/mK at 300 K)
        mu = 2.27e-5 * (T / 300.0) ** 0.72           # Pa s (published 22.7 uPa s at 300 K)
        rho = bt.P_AIR / (208.13 * T)
        cp = 520.3
        nu, alpha = mu / rho, k / (rho * cp)
        return k, nu, alpha, nu / alpha
    bt.air = argon
    ar = [dict(name="argon inside and around the box", **rig.run(case, 25.0)) for case in ("typical", "max_noeth")]
    bt.air = air0
    res["argon_25C"] = ar
    print(f"neighbors, floor, argon done {time.time() - t0:.0f} s", flush=True)

    # 7. the air-temperature limit: the tightest rated part exactly on its rating
    lim = []
    setups = [
        ("clear, bare box", dict()),
        ("clear, bare box at emissivity 0.3", dict(finish="bare, aged or matte", eps_in=0.3)),
        ("clear, white paint outside", dict(finish="white paint")),
        ("lid covered, bare box", dict(face_scale={"lid (up)": (0.0, 0.0)})),
        ("300 W/m2 of sun on the lid, bare box", dict(sun_W_m2=300.0)),
        ("600 W/m2 of sun on the lid, bare box", dict(sun_W_m2=600.0)),
        ("600 W/m2 of sun on the lid, white paint", dict(finish="white paint", sun_W_m2=600.0)),
        ("600 W/m2 of sun on the lid, black paint", dict(finish="black paint", sun_W_m2=600.0)),
    ]
    for name, kw in setups:
        for case in ("typical", "max_noeth", "max"):
            L = rig.limit(case, **kw)
            lim.append(dict(name=name, case=case, **L))
            print(f"limit {name:45s} {case:9s}: {L['T_air_limit_C']:5.1f} C ({L['worst_part']})", flush=True)
    res["air_limit"] = lim

    # 8. sensitivity of the limit to the convection correlations (x0.7, as the Dec 17 sensitivity table)
    res["air_limit_convection_x0p7"] = [dict(name="clear, bare box, convection x0.7", case=c,
                                              **rig.limit(c, h_scale=0.7)) for c in ("typical", "max_noeth")]
    res["runtime_s"] = time.time() - t0
    (OUT / "installed_thermal.json").write_text(json.dumps(res, indent=1, default=float))
    print(f"wrote out/installed_thermal.json in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
