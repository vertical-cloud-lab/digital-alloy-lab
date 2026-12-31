"""Thermal check of the twist-collar joint with the folder's own FEA (analysis/thermal.py: CalculiX, axisymmetric;
the shot lands at 1050 C at t = 0; the pile radiates through Monte-Carlo view factors; an hour is simulated).

Not the current plan (PR 647, 2026-12-28): the all-catalog cup in catalog/ replaced the twist collar.

    python robot/thermal_r.py            # every R case, 4 at a time (about 6 min each); writes robot/out/thermal/
    python robot/thermal_r.py R_816      # one case

Design "R" is B' with the twist-collar joint in place of the 3 in tri-clamp. The parts above the joint are the
same: the KF-50 flange, the neck with the top thermocouple, and the 45 deg inner cone (it ends at 71.9 here, 1.0
under the pot's bore, so the seat gap is shadowed). So are the parts below it: the 3 in tube and end cap, puck,
liner and pile. The new joint, as modeled:
- the adapter's socket (80.0) with the radial AS568-235 in its gland ("oring_r", FKM);
- the spigot to socket fit, H8/f7, about 0.05 mm of argon each side ("GAP_FIT", modeled as a 0.3 mm layer with
  six times the conductivity of a 0.05 mm gap);
- the 1.0 mm seat gap between the spigot's top and the socket floor ("GAP1"), the lead-in pocket and the 1.5 mm gap
  under the adapter ("GAP15");
- the collar (C95400, 59 W/m K) on the pot's shoulder through a 0.3 mm contact layer (h = 1000 W/m2 K, as the KF
  centering ring), with still gas (argon's conductivity, lower than air's) in its 0.25 mm gap to the pot's band,
  its 0.5 mm gap to the adapter's pin band and the pocket between them. The three Ø6 pins are left out: they are a
  small path next to the 360 deg fit, and the model can't hold them (it is axisymmetric).
Seal limits as the folder's: FKM 200 C continuous, 230 C short.
"""

import json
import math
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for p_ in (ROOT, ROOT / "analysis", ROOT / "cad", HERE):
    sys.path.insert(0, str(p_))
import numpy as np  # noqa: E402
from shapely.geometry import Polygon, box  # noqa: E402

import axifea as F  # noqa: E402
import params as P  # noqa: E402
import params_r as R  # noqa: E402
import thermal as T  # noqa: E402

OUT = HERE / "out" / "thermal"
T.OUT = OUT                       # run_case writes each case's folder under here (not analysis/out)

_cards = T.material_cards


def material_cards(names, pile_k=5.0, ring_contact_h=1000.0, puck_contact_h=500.0):
    out = [_cards(names, pile_k=pile_k, ring_contact_h=ring_contact_h, puck_contact_h=puck_contact_h)]

    def add(name, Ts, k, cp, rho):
        out.append(f"*MATERIAL, NAME={name}\n*CONDUCTIVITY\n")
        out.extend(f"{kk:.5g}, {tt}\n" for kk, tt in zip(k, Ts))
        out.append(f"*DENSITY\n{rho * F.KG_M3:.5e}\n*SPECIFIC HEAT\n")
        out.extend(f"{cc * F.J_PER_KGK:.5e}, {tt}\n" for cc, tt in zip(cp, Ts))
    if "BRONZE" in names:             # C95400 aluminum bronze
        add("BRONZE", [20, 300, 600], [58.7, 65.0, 70.0], [419, 460, 500], 7450)
    if "GAP_FIT" in names:
        Tg, kg = T.gap_k(0.05)
        add("GAP_FIT", Tg, [6.0 * x for x in kg], [520] * len(Tg), 1.0)
    if "GAP1" in names:
        Tg, kg = T.gap_k(1.0)
        add("GAP1", Tg, kg, [520] * len(Tg), 1.0)
    return "".join(out)


T.material_cards = material_cards


def design_R(mass_g, pile_mat="PILE", pile_T=None, hangup=False, puck=True, puck_h=None):
    import cad_r as C
    kf, a, p, b = P.JOINT, R.AD, R.POT, dict(P.B)
    g = kf.ring_thk / 2
    top = -g
    rb = a["bore"] / 2
    regs = T.joint_regions()
    # still air round the collar (added first, so every part below wins where they overlap): the 0.25 mm gap
    # between the collar's lip and the pot's band, the pocket between the shoulder and the collar's wall, and the
    # 0.5 mm gap between the wall and the adapter's pin band. Argon's conductivity (lower than air's).
    regs.append(F.Region("air", "GAP15", T.rect(p["band_d"] / 2, R.COL["wall_id"] / 2, R.COL["z_bot"],
                                                R.COL["z_top"] - R.COL["top_chamfer"]), 0.2))
    pts, zz_ = C.adapter_profile()
    if kf.recess_depth:                       # flat KF face, as B' in the FEA
        pts = pts[:-3] + [(rb, top)]
    regs.append(F.Region("vessel_upper", "S316L", pts, 1.2))
    rs_m = a["sock_d"] / 2 - 0.3              # the spigot in the model: 0.3 under the bore, for the fit layer
    zn_m = p["z_top"] - (rs_m - (a["sock_d"] / 2 - p["nose_dr"])) / math.tan(math.radians(p["nose_deg"]))
    pp = C.pot_profile()
    pp[2] = (rs_m, zn_m)
    pp[3] = (rs_m, p["z_shoulder_top"])
    regs.append(F.Region("vessel", "S316L", pp, 1.2))
    rs, ri = a["sock_d"] / 2, p["bore"] / 2
    zf, zgt, zgb = a["z_floor"], a["z_groove_top"], a["z_groove_top"] - a["groove_w"]
    rn = rs - p["nose_dr"]
    regs.append(F.Region("seat_gap", "GAP1", [(ri, p["z_top"]), (rn, p["z_top"]), (rs_m, zn_m), (rs, zn_m), (rs, zf),
                                               (ri, zf)], 0.3))
    regs.append(F.Region("fit_hi", "GAP_FIT", T.rect(rs_m, rs, zgt, zn_m), 0.3))
    regs.append(F.Region("fit_lo", "GAP_FIT", T.rect(rs_m, rs, a["z_mouth"], zgb), 0.3))
    zme = a["z_mouth_end"]
    regs.append(F.Region("shoulder_gap", "GAP15", [(rs_m, p["z_shoulder_top"]), (p["shoulder_od"] / 2, p["z_shoulder_top"]),
                                                    (p["shoulder_od"] / 2, zme), (rs + a["mouth_chamfer"], zme),
                                                    (rs, a["z_mouth"]), (rs_m, a["z_mouth"])], 0.4))
    regs.append(F.Region("oring_r", "FKM", T.rect(rs_m, a["groove_root_d"] / 2, zgb, zgt), 0.4))
    c = R.COL
    zc = c["z_lip_top"] - 0.3                 # the collar's lip, 0.3 under the shoulder: the contact layer
    ri_c, ro_c, wi_c, ch_c = c["lip_id"] / 2, c["wall_od"] / 2, c["wall_id"] / 2, c["top_chamfer"]
    cpoly = [(ri_c, c["z_bot"]), (ro_c, c["z_bot"]), (ro_c, c["z_top"]), (wi_c + ch_c, c["z_top"]),
             (wi_c, c["z_top"] - ch_c), (wi_c, zc), (ri_c, zc)]
    regs.append(F.Region("collar", "BRONZE", cpoly, 1.2))
    regs.append(F.Region("collar_c", "CONTACT_RING", T.rect(R.COL["lip_id"] / 2, p["shoulder_od"] / 2, zc,
                                                            p["z_shoulder_bot"]), 0.3))
    floor, R_i = p["z_inner_floor"], ri
    zz = floor
    if puck_h is not None:
        b["puck_h"] = puck_h
        if puck_h <= 0:
            puck = False
    if puck:
        Rk, cb = b["puck_d"] / 2, b.get("puck_chamfer_bottom", 0.0)
        contact = T.rect(0, Rk - cb, floor, floor + 0.5)
        pk = [(0, floor + 0.5), (Rk - cb, floor + 0.5), (Rk, floor + 0.5 + cb), (Rk, floor + 0.5 + b["puck_h"]),
              (0, floor + 0.5 + b["puck_h"])]
        regs.append(F.Region("puck_contact", "CONTACT_PUCK", contact, 0.5))
        regs.append(F.Region("puck", "S304", pk, 2.5))
        gap = (box(0, floor - 0.01, R_i, floor + 0.5 + b["puck_h"]).difference(Polygon(pp))
               .difference(Polygon(pk)).difference(Polygon(contact)))
        gap = max(getattr(gap, "geoms", [gap]), key=lambda q: q.area)
        regs.append(F.Region("puck_gap", "GAP15", [tuple(c) for c in list(gap.exterior.coords)[:-1]], 0.6))
        zz = floor + 0.5 + b["puck_h"]
    top_liner = p["z_top"] - b.get("liner_gap_top", 3.0)
    lo, li = b["liner_od"] / 2, b["liner_od"] / 2 - b["liner_wall"]
    regs.append(F.Region("liner_contact", "CONTACT_PUCK", T.rect(li, lo, zz, zz + 0.5), 0.4))
    regs.append(F.Region("liner", "S304", T.rect(li, lo, zz + 0.5, top_liner), 1.0))
    regs.append(F.Region("liner_gap", "GAP15", T.rect(lo, R_i, zz, top_liner), 0.7))
    T0 = pile_T if pile_T is not None else T.T_SHOT
    if hangup:
        r_in = 14.0
        h = mass_g * 1e-3 / (P.SHOT["rho"] * T.PILE_FRAC * math.pi * ((rb * 1e-3) ** 2 - (r_in * 1e-3) ** 2)) * 1e3
        z0 = top - 2.0
        regs.append(F.Region("pile", pile_mat, T.rect(r_in, rb, z0 - h, z0), 1.0, init_T=T0))
        info = dict(pile_top=z0, pile_r=rb, pile_rin=r_in, pile_h=h)
    else:
        h = T.pile_height(mass_g, li)
        regs.append(F.Region("pile", pile_mat, T.rect(0, li, zz, zz + h), 2.0, init_T=T0))
        info = dict(pile_top=zz + h, pile_r=li, pile_h=h)
    r_in_ad = a["inner_d"] / 2
    cavity = Polygon([(0, p["z_bot"]), (R_i + 0.01, p["z_bot"]), (R_i + 0.01, zf), (r_in_ad + 0.01, zf),
                      (r_in_ad + 0.01, zz_["z_c1"]), (rb + 0.01, zz_["z_c0"])] + T.joint_cavity_pts(rb))
    probes = {"TC_top": (P.JOINT.hub_od / 2, top - 17.0),
              "TC_bottom": (p["tube_od"] / 2, p["z_bot"] + 13.5),
              "flange_rim": (P.JOINT.flange_od / 2, -g - 1.0),
              "bottom_centre": (0.0, p["z_bot"]),
              "collar_out": (R.COL["wall_od"] / 2, -60.0),
              "collar_ledge": (48.0, R.COL["z_bot"]),
              "tube_pads": (p["tube_od"] / 2, -110.0)}
    return regs, cavity, probes, info


T.DESIGNS["R"] = design_R
T.SEAL_SETS["R"] = ["oring", "oring_r"]
CASES = {
    "R_816": ("R", 816, {}), "R_816_k2": ("R", 816, {}, {"pile_k": 2.0}), "R_816_k20": ("R", 816, {}, {"pile_k": 20.0}),
    "R_400": ("R", 400, {}), "R_816_puck12": ("R", 816, {"puck_h": 12.0}),
    "R_816_powder400": ("R", 816, {"pile_mat": "POWDER", "pile_T": 400.0}),
    "R_hangup_25": ("R", 25, {"hangup": True}), "R_hangup_100": ("R", 100, {"hangup": True}),
}
B_TWIN = {"R_816": "B_816_adapter", "R_816_k2": "B_816_k2_adapter", "R_816_k20": "B_816_k20_adapter",
          "R_400": "B_400_adapter", "R_816_puck12": "B_816_puck12_adapter", "R_816_powder400": "B_816_powder400_adapter",
          "R_hangup_25": "B_hangup_25_adapter", "R_hangup_100": "B_hangup_100_adapter"}


def _one(name):
    try:
        return name, T.run_case(name, CASES[name])
    except Exception as ex:  # noqa: BLE001
        return name, repr(ex)[:400]


def time_below(series, limit):
    """First time after the peak that the series falls under limit (s), or None within the hour."""
    t, v = np.array(series["t"]), np.array(series["T"])
    k = int(np.argmax(v))
    below = np.where(v[k:] < limit)[0]
    return round(float(t[k + below[0]]), 0) if len(below) else None


def summary():
    rows = {}
    for name in CASES:
        f = OUT / name / "result.json"
        if not f.exists():
            continue
        r = json.loads(f.read_text())
        b = ROOT / "analysis" / "out" / "thermal" / B_TWIN[name] / "result.json"
        bt = json.loads(b.read_text()) if b.exists() else None
        pk = r["peaks"]
        row = dict(kf_oring=pk.get("N_ORING", {}).get("T_max"), radial_oring=pk.get("N_ORING_R", {}).get("T_max"),
                   radial_oring_t_s=pk.get("N_ORING_R", {}).get("t_at_max_s"),
                   tc_top=pk.get("TC_TOP", {}).get("T_max"), tc_bottom=pk.get("TC_BOTTOM", {}).get("T_max"),
                   collar_out=pk.get("COLLAR_OUT", {}).get("T_max"), collar_ledge=pk.get("COLLAR_LEDGE", {}).get("T_max"),
                   tube_pads=pk.get("TUBE_PADS", {}).get("T_max"),
                   collar_ledge_at_1h=pk.get("COLLAR_LEDGE", {}).get("T_at_3600s"),
                   tube_pads_at_1h=pk.get("TUBE_PADS", {}).get("T_at_3600s"),
                   tc_bottom_at_1h=pk.get("TC_BOTTOM", {}).get("T_at_3600s"),
                   pads_below_60C_s=time_below(r["series"]["TUBE_PADS"], 60.0) if "TUBE_PADS" in r["series"] else None,
                   pile_h_mm=r["pile_h_mm"], runtime_s=r["runtime_s"])
        if bt:
            row.update(B_kf_oring=bt["peaks"].get("N_ORING", {}).get("T_max"),
                       B_gasket=bt["peaks"].get("N_GASKET", {}).get("T_max"),
                       B_tc_bottom=bt["peaks"].get("TC_BOTTOM", {}).get("T_max"))
        rows[name] = row
    (OUT / "summary.json").write_text(json.dumps(rows, indent=1) + "\n")
    L = ["# Twist-collar joint: thermal FEA", "", "Written by `robot/thermal_r.py` with `analysis/thermal.py` (CalculiX, "
         "axisymmetric, the shot landing at 1050 °C at t = 0, an hour simulated). B′'s numbers are the folder's own "
         "runs of the same cases (`analysis/out/thermal/`). Peak temperatures, °C.", "",
         "| Case | KF O-ring | Radial O-ring [at s] | B′ KF O-ring | B′ tri-clamp gasket | Collar, outside | "
         "Collar, ledge face | Tube at the pads | Pads at 1 h | TC bottom (B′) |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    f = lambda x: "–" if x is None else f"{x:.0f}"     # noqa: E731
    for n, r in rows.items():
        L.append(f"| {n} | {f(r['kf_oring'])} | {f(r['radial_oring'])} [{f(r['radial_oring_t_s'])}] | "
                 f"{f(r.get('B_kf_oring'))} | {f(r.get('B_gasket'))} | {f(r['collar_out'])} | {f(r['collar_ledge'])} | "
                 f"{f(r['tube_pads'])} | {f(r['tube_pads_at_1h'])} | {f(r['tc_bottom'])} ({f(r.get('B_tc_bottom'))}) |")
    L += ["", "FKM's limits: 200 °C continuous, 230 °C short. The fields are in each case's `field.png`.", ""]
    (OUT / "summary.md").write_text("\n".join(L))
    print("\n".join(L))


def plot_seals():
    """Seal temperatures against time, the twist-collar cup against B', for the full charge and the 100 g hang-up.
    Colors: the reference categorical order (validated: robot/README.md); every line is labeled at its peak."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, ink2, grid, axis = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
    blue, orange, aqua = "#257de0", "#f47230", "#00b894"
    cases = [("R_816", "B_816_adapter", "816 g of shot lands in the pot"),
             ("R_hangup_100", "B_hangup_100_adapter", "100 g hangs up at the KF joint")]
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    for ax, (rn, bn, title) in zip(axs, cases):
        r = json.loads((OUT / rn / "result.json").read_text())["series"]
        b = json.loads((ROOT / "analysis" / "out" / "thermal" / bn / "result.json").read_text())["series"]
        lines = [(r["N_ORING_R"], blue, "twist collar: radial O-ring"),
                 (b["N_GASKET"], orange, "B′: tri-clamp gasket"),
                 (r["N_ORING"], aqua, "KF O-ring (both designs)")]
        for s_, c, lab in lines:
            t, v = np.array(s_["t"]) / 60.0, np.array(s_["T"])
            ax.plot(t, v, color=c, lw=2.0, label=lab, solid_capstyle="round")
            k = int(np.argmax(v))
            ax.plot(t[k], v[k], "o", ms=6, color=c, mec="white", mew=1.5, zorder=5)
            ax.annotate(f"{v[k]:.0f} °C", (t[k], v[k]), (6, 4), textcoords="offset points", fontsize=8.5,
                        color=ink)
        ax.axhline(200, color=ink2, lw=1.0, ls=(0, (4, 3)))
        ax.text(59, 204, "FKM, continuous limit 200 °C", ha="right", va="bottom", fontsize=8, color=ink2)
        ax.set_title(title, fontsize=10, color=ink, loc="left")
        ax.set_xlim(0, 60)
        ax.set_ylim(0, 400)
        ax.set_xlabel("minutes after the pour", fontsize=9, color=ink2)
        ax.grid(True, color=grid, lw=0.6)
        ax.set_axisbelow(True)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        for sp in ("left", "bottom"):
            ax.spines[sp].set_color(axis)
        ax.tick_params(colors=ink2, labelsize=8)
    axs[0].set_ylabel("hottest point of the seal (°C)", fontsize=9, color=ink2)
    axs[0].legend(loc="upper right", fontsize=8, frameon=False, labelcolor=ink)
    fig.suptitle("Seal temperatures, folder's FEA (analysis/thermal.py), twist-collar cup against B′", fontsize=10,
                 color=ink, x=0.01, ha="left")
    fig.tight_layout()
    img = HERE / "out" / "img"
    img.mkdir(parents=True, exist_ok=True)
    fig.savefig(img / "thermal_seals.png", dpi=120)
    plt.close(fig)
    import shutil
    for n in ("R_816", "R_hangup_100"):
        if (OUT / n / "field.png").exists():
            shutil.copy(OUT / n / "field.png", img / f"thermal_field_{n}.png")


def main(argv):
    if argv[:1] == ["summary"]:
        summary()
        plot_seals()
        return
    names = [a for a in argv if a in CASES] or list(CASES)
    OUT.mkdir(parents=True, exist_ok=True)
    from multiprocessing import Pool
    with Pool(int(__import__("os").environ.get("THERMAL_JOBS", "4"))) as pool:
        for name, res in pool.imap_unordered(_one, names):
            if isinstance(res, dict):
                print(time.strftime("%H:%M:%S"), name, {k: v["T_max"] for k, v in res["peaks"].items() if "T_max" in v},
                      flush=True)
            else:
                print(time.strftime("%H:%M:%S"), "FAILED", name, res, flush=True)
    summary()
    plot_seals()


if __name__ == "__main__":
    main(sys.argv[1:])
