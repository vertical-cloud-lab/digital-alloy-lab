"""Hand calculations for the twist-collar cup: loads at each pressure, the pins and collar, the O-ring gland, the
collar's torques, the forces on the tool, and the payload.

Not the current plan (PR 647, 2026-12-28): the all-catalog cup in catalog/ replaced the twist collar.

    python robot/handcalcs_r.py      # writes robot/out/handcalcs_r.{json,md}; reads robot/out/checks.json (masses)

Sources:
- Parker O-Ring Handbook ORD 5700: static radial (rod-type) gland, Design Table 4-2 (gland depth 0.111-0.113 in,
  squeeze 16-23 %, groove 0.187 in for a -2xx section), stretch under 5 %, gland fill under 85-90 %, permeation
  leak L = 0.7 F D P Q (1 - S)^2 (section 3, "Leak rate approximation").
- Trelleborg O-ring design guide: lead-in chamfer at 15-20 deg, at least 2.5 mm long for a 3.53 mm section.
- Seal friction: the folder's own figure (analysis/handcalcs.py) of about 25 N per cm of a 5 mm Shore-75 ring at
  20 % squeeze, scaled to 3.53 mm; friction coefficient 0.15 (PFPE vacuum grease) to 0.35 (dry), as is usual
  for FKM on a ground stainless surface.
- Power-screw torque: T = F r tan(alpha + rho) (Shigley 8-1, a square thread with rho = atan(mu)).
- Universal Robots: UR10e joint torques 330/330/150/54/54/54 N m and the F/T sensor's +/-100 N, +/-10 N m range
  (UR10e datasheet); 12.5 kg for arms built from 2021 ("payload at full CoG offset and in the entire
  workspace", UR's 2023 collective data sheet), 10 kg before. Link masses: UR's ROS 2 description,
  config/ur10e/physical_parameters.yaml. Robotiq 2F-85: 5 kg form-fit payload, 20-235 N grip force.
"""

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
import params as P  # noqa: E402
import params_r as R  # noqa: E402

OUT = HERE / "out"
G = 9.81
INCH = 25.4


def r3(x):
    return round(x, 3) if abs(x) < 10 else round(x, 1)


def main():
    a, p, c, f = R.AD, R.POT, R.COL, R.FINGERTIP
    res = {}

    # ---------------------------------------------------------------- masses (from the CAD when it has run)
    m_empty = 2.75
    m_lid = 0.5
    m_tips = 0.13
    ck = OUT / "checks.json"
    if ck.exists():
        s = json.loads(ck.read_text())["mass"]["summary_kg"]
        m_empty, m_lid, m_tips = s["pot_empty_with_puck_liner_collar"], s["lid"], s["fingertips_pair"]
    loads = {"816 g of shot (the design charge)": 0.816, "1.6 kg (a heavy charge)": 1.6}
    res["mass_kg"] = dict(pot_empty=m_empty, lid=m_lid, fingertips_pair=m_tips, charges=loads,
                          source="robot/out/checks.json" if ck.exists() else "estimate (CAD not run)")

    # ---------------------------------------------------------------- pressures and the separating force
    pr = {"full vacuum (0.010 bar abs)": -(1.013 - P.P_VAC_ABS), "vented (0 bar g)": 0.0,
          "run (+0.15 bar g)": P.P_RUN_G, "relief (+0.80 bar g)": P.P_RELIEF_G, "design (+1.2 bar g)": P.P_DESIGN_INT}
    A_nom = math.pi / 4 * a["sock_d"] ** 2              # the O-ring seals on the 80.0 spigot
    A_max = math.pi / 4 * a["groove_root_d"] ** 2       # upper bound: to the groove root
    W_full = (m_empty + 1.6) * G
    rows = {}
    for lab, pg in pr.items():
        F = pg * 0.1 * A_nom                              # bar -> MPa x mm2 = N; + pushes the pot down
        F_hi = pg * 0.1 * A_max
        down = F + W_full
        carried = ("the socket floor (the spigot's top bears on it; the pins carry nothing)" if down < 0 else
                   "the three pins, through the collar's lip and the pot's shoulder")
        rows[lab] = dict(pressure_force_N=r3(F), pressure_force_to_groove_root_N=r3(F_hi),
                         net_down_with_full_pot_N=r3(down), carried_by=carried)
    res["separating_force"] = dict(seal_d_mm=a["sock_d"], area_mm2=round(A_nom, 0), cases=rows,
                                   note="+ is down (out of the socket). The pot hangs on the pins; vacuum pulls it up "
                                        "1 mm onto the floor.")
    F_des = P.P_DESIGN_INT * 0.1 * A_max + W_full
    F_relief = P.P_RELIEF_G * 0.1 * A_max + W_full

    # ---------------------------------------------------------------- pins, collar, ring
    n = a["n_pins"]
    Fp = F_des / n
    d = a["pin_d"]
    lever = ((c["wall_id"] / 2 - a["pin_band_od"] / 2) + (a["pin_r_tip"] - c["wall_id"] / 2) / 2)
    tau = Fp / (math.pi / 4 * d ** 2)
    sig_b = Fp * lever / (math.pi * d ** 3 / 32)
    bear_len = a["pin_r_tip"] - c["wall_id"] / 2
    bear = Fp / (d * bear_len)
    _, d1, ds = (a["pin_d"] / 2 + c["entry"], a["pin_d"] / 2 + c["entry"] + c["lift"],
                 a["pin_d"] / 2 + c["entry"] + c["lift"] - c["dip"])
    hook = ds - c["slot_w"] / 2                            # collar above the pin, seated
    wall_t = (c["wall_od"] - c["wall_id"]) / 2
    tau_hook = Fp / (2 * hook * wall_t)
    A_lip = math.pi / 4 * (p["shoulder_od"] ** 2 - c["lip_id"] ** 2)
    cl = p["circlip"]
    groove_depth = (cl["d"] - cl["groove_d"]) / 2
    groove_cap = math.pi * cl["d"] * groove_depth * 170.0 / 2.0     # 316L yield 170 MPa, factor 2 (Smalley-style)
    res["structure_at_design_pressure"] = dict(
        load_total_N=r3(F_des), per_pin_N=r3(Fp),
        pin_shear_MPa=r3(tau), pin_bending_MPa=r3(sig_b), pin_bending_lever_mm=r3(lever),
        pin_bearing_on_collar_MPa=r3(bear), collar_above_pin_mm=r3(hook), collar_hook_shear_MPa=r3(tau_hook),
        lip_bearing_on_shoulder_MPa=r3(F_des / A_lip),
        retaining_ring_groove_capacity_N=round(groove_cap, 0),
        limits="416 or 17-4PH pins: yield over 700 MPa. C95400 aluminum bronze: yield 240 MPa. All are under 10 % "
               "of yield: the sizes are set by handling and wear, not by load.")

    # ---------------------------------------------------------------- O-ring gland (AS568-235, FKM 75)
    cs, cs_tol = a["oring_cs"], 0.10
    idr, id_tol = a["oring_id"], 0.61
    sp_max, sp_min = a["sock_d"] - 0.030, a["sock_d"] - 0.060          # spigot 80 f7
    gr_min, gr_max = a["groove_root_d"], a["groove_root_d"] + 0.05     # groove root +0.05 / 0
    depth_nom = (a["groove_root_d"] - a["sock_d"] + 0.045) / 2
    depth_min, depth_max = (gr_min - sp_max) / 2, (gr_max - sp_min) / 2
    sq = lambda csx, dep: 100 * (csx - dep) / csx                       # noqa: E731
    stretch = 100 * (a["sock_d"] - idr) / idr
    fill = 100 * (math.pi / 4 * cs ** 2) / (depth_nom * a["groove_w"])
    fill_max = 100 * (math.pi / 4 * (cs + cs_tol) ** 2) / (depth_min * a["groove_w"])
    od_comp = 100 * ((idr + 2 * cs) - a["groove_root_d"]) / (idr + 2 * cs)
    r_or_in = a["groove_root_d"] / 2 - cs                               # the ring's inner face, free in the groove
    nose_r = a["sock_d"] / 2 - p["nose_dr"]
    nose_len = p["nose_dr"] / math.tan(math.radians(p["nose_deg"]))
    res["oring_gland"] = dict(
        oring="AS568-235, FKM 75 Shore A (ID 78.97 +/- 0.61, section 3.53 +/- 0.10)",
        gland_depth_mm=dict(nominal=r3(depth_nom), min=r3(depth_min), max=r3(depth_max),
                            parker_table_4_2=[round(0.111 * INCH, 2), round(0.113 * INCH, 2)]),
        squeeze_pct=dict(nominal=r3(sq(cs, depth_nom)), max=r3(sq(cs + cs_tol, depth_min)),
                         min=r3(sq(cs - cs_tol, depth_max)), parker=[16, 23]),
        stretch_on_spigot_pct=r3(stretch), od_compressed_by_groove_root_pct=r3(od_comp),
        gland_fill_pct=dict(nominal=r3(fill), worst=r3(fill_max), parker_max=85),
        groove_width_mm=a["groove_w"], parker_groove_width_mm=round(0.187 * INCH, 2),
        lead_in=dict(nose_radial_mm=p["nose_dr"], nose_axial_mm=r3(nose_len), angle_deg=p["nose_deg"],
                     nose_top_r=nose_r, oring_inner_face_r=r3(r_or_in),
                     ok=bool(nose_r < r_or_in and nose_len >= 2.5)),
        surface="spigot Ra 0.4 um, turned and polished; socket bore and groove Ra 0.8 um (Trelleborg: Ra <= 0.8 "
                "for a static seal)")
    min_sq = sq(cs - cs_tol, depth_max)
    res["oring_gland"]["note"] = (
        f"Worst-case squeeze {min_sq:.1f} % (the thinnest cord in the deepest gland) is {'above' if min_sq >= 16 else 'under'}"
        f" Parker's 16 % minimum, with {min_sq - 16:+.1f} points to spare; the groove root's +0.05 tolerance uses most of"
        " it, so hold that tolerance.")

    # ---------------------------------------------------------------- friction and the collar's torques
    w_lin = 25.0 / 10.0 * cs / 5.0                       # N per mm of seal circumference (scaled from 5 mm)
    F_rad = w_lin * math.pi * a["sock_d"]
    fr = {"greased (mu 0.15)": 0.15, "dry (mu 0.35)": 0.35}
    F_fric = {k: F_rad * mu for k, mu in fr.items()}
    r_m = (c["wall_id"] + c["wall_od"]) / 4 / 1000.0     # m
    r_t = (p["shoulder_od"] + c["lip_id"]) / 4 / 1000.0
    a_h = c["twist_deg"] - math.degrees(c["dip"] / math.tan(math.radians(c["notch_wall_deg"])) / (r_m * 1000)) \
        - c["dwell_deg"]
    alpha = math.atan(c["lift"] / (r_m * 1000 * math.radians(a_h)))
    beta = math.radians(c["notch_wall_deg"])
    W_e, W_f = (m_empty + 0.816) * G, (m_empty + 1.6) * G
    tq = {}
    for k, mu in fr.items():
        rho = math.atan(0.15 if "greased" in k else 0.25)          # pin on bronze: greased 0.15, dry 0.25
        mu_t = 0.10 if "greased" in k else 0.20                    # lip on shoulder (dry film / bare)
        Ff = F_fric[k]
        # locking: the helix pushes the pot up through the O-ring (friction + weight)
        F_lock = Ff + W_f
        T_lock = F_lock * r_m * math.tan(alpha + rho) + F_lock * mu_t * r_t
        # unlocking, pot hanging on the collar: the 20 deg notch wall lifts it 1 mm through the O-ring
        out = {}
        for lab, pg in (("vented", 0.0), ("run +0.15 bar", P.P_RUN_G), ("relief +0.8 bar", P.P_RELIEF_G)):
            Fu = Ff + W_f + pg * 0.1 * A_nom
            out[lab] = r3(Fu * r_m * math.tan(beta + rho) + Fu * mu_t * r_t)
        # unlocking, pot left up on the socket floor after a vacuum cycle (the O-ring holds it): the collar lifts
        # out of its notch on its own (the ring's 1.3 mm play), then the helix pulls the pot down
        m_col = 0.6
        T_free = m_col * G * r_m * math.tan(beta + rho)
        F_pull = max(Ff - W_e, 0.0)
        T_down = F_pull * r_m * math.tan(alpha + rho) + F_pull * mu_t * r_t
        # back-driving: does the load turn the collar back down the helix by itself? (pin on the dwell is flat,
        # so this is for a collar left part-way up the helix)
        back = {}
        for lab, pg in (("run +0.15 bar", P.P_RUN_G), ("relief +0.8 bar", P.P_RELIEF_G)):
            Fb = W_f + pg * 0.1 * A_nom
            drive = Fb * r_m * math.tan(alpha - rho)
            hold = Fb * mu_t * r_t
            back[lab] = dict(driving_Nm=r3(drive), friction_holding_Nm=r3(hold), self_locking=bool(hold >= drive))
        # does the pot turn with the collar? Nothing keys it: the collar's lip drags it round through the shoulder,
        # the O-ring holds the spigot. While the spigot slides through the O-ring, the ring's friction follows the
        # sliding direction, so it tilts until its turning part matches the lip's drag, and the pot turns a little.
        T_grip = Ff * p["spig_d"] / 2 / 1000.0
        T_drag = F_lock * mu_t * r_t
        turn = math.degrees(math.tan(math.asin(min(T_drag / T_grip, 0.99))) * c["lift"] / (p["spig_d"] / 2))
        pot_turn = dict(oring_grip_Nm=r3(T_grip), lip_drag_Nm=r3(T_drag), ratio=r3(T_grip / T_drag),
                        pot_turns_deg=r3(turn))
        tq[k] = dict(oring_friction_N=r3(Ff), lock_Nm=r3(T_lock), insertion_force_from_helix_N=r3(F_lock),
                     pot_turn=pot_turn,
                     unlock_from_notch_pot_hanging_Nm=out, unlock_from_notch_pot_up_Nm=r3(T_free),
                     unlock_down_the_helix_Nm=r3(T_down), back_driving=back,
                     rib_force_each_N_at_lock=r3(T_lock / (2 * 0.050)))
    # the pressure above which a 9 N m torque limit on the twist can't open it (greased, full pot): a backstop to
    # the pressure interlock
    k_g = r_m * math.tan(beta + math.atan(0.15)) + 0.10 * r_t
    p_lock = (9.0 / k_g - F_fric["greased (mu 0.15)"] - W_f) / A_nom * 10.0
    res["collar"] = dict(helix_deg=r3(a_h), helix_angle_deg=r3(math.degrees(alpha)),
                         torque_limit_Nm=9.0, cannot_open_above_bar_g=round(p_lock, 2),
                         notch_wall_deg=c["notch_wall_deg"], slot_mean_r_mm=r_m * 1000,
                         seal_radial_load_N=r3(F_rad), cases=tq,
                         note="Grease the O-ring (PFPE): every vented torque is then under 4 N m, well inside the "
                              "F/T sensor's 10 N m. Dry, the notch takes nearly 9 N m. With a 9 N m limit on the twist, "
                              "the robot can't open the pot above the pressure given here even if the pressure "
                              "interlock failed.")

    # ---------------------------------------------------------------- payload
    gr = R.GRIPPER
    m_grip = gr["mass"] + gr["cam_mass"]
    m_ch = R.CHANGER["mass"]
    y_flange = 242.5                                     # mm, UR flange face to the pot's axis (cad_r.GRIP)
    z_axis = (c["z_bot"] + f["z_bot"]) / 2               # the tool's axis height in the pot frame
    pay = {}
    for lab, mc in loads.items():
        m_pot = m_empty + mc
        # CoG of the pot: the shell's about mid-height, the charge on the puck near the bottom
        z_pot_shell, z_charge = (p["z_top"] + p["z_bot"]) / 2, p["z_inner_floor"] + 25.0 + 15.0
        z_pot = (m_empty * z_pot_shell + mc * z_charge) / m_pot
        parts = [("pot, loaded", m_pot, y_flange, z_pot - z_axis), ("fingertips", m_tips, y_flange - 10.0, -10.0),
                 ("2F-85 + camera", m_grip, 90.0, 0.0), ("tool changer", m_ch, 15.0, 0.0)]
        M = sum(x[1] for x in parts)
        y_c = sum(x[1] * x[2] for x in parts) / M
        z_c = sum(x[1] * x[3] for x in parts) / M
        off = math.hypot(y_c, z_c)
        # the tool held horizontal: wrist 1/2 see the full moment at the flange, wrist 3 the twist
        M_flange = M * G * off / 1000.0
        pay[lab] = dict(total_kg=r3(M), cog_from_flange_mm=dict(along_tool=r3(y_c), below_axis=r3(-z_c), radius=r3(off)),
                        moment_at_flange_Nm=r3(M_flange), wrist_torque_limit_Nm=54,
                        pot_on_2F85_kg=r3(m_pot + m_tips), gripper_formfit_kg=gr["payload_formfit"],
                        ur10e_2021_rated_kg=R.UR["payload_kg"], ur10e_pre2021_kg=R.UR["payload_kg_old"])
    res["payload"] = dict(cases=pay, note="UR's rating for the 12.5 kg arm holds at full CoG offset across the "
                                          "workspace (UR 2023 data sheet). For a pre-2021 10 kg arm, read the manual's "
                                          "payload-offset chart at the radius above. Joint torques along the path: "
                                          "robot/ur_reach_r.py.")

    # ---------------------------------------------------------------- leak budget and permeation
    F_perm = 1.0e-8                     # std cc cm / (cm2 s bar), FKM to air / argon at room temperature
    D_in = idr / INCH
    S = sq(cs, depth_nom) / 100
    L_std = 0.7 * F_perm * D_in * 14.5 * 1.0 * (1 - S) ** 2       # std cc/s; Q ~ 1 (lubricated, ~20 % squeeze)
    res["leak"] = dict(target_whole_chamber_mbarL_s=1e-3, target_per_joint_mbarL_s=1e-4,
                       source="Edison: rate of rise 0.004 mbar/min to purge well, 10-20 L chamber (README.md)",
                       permeation_one_oring_mbarL_s=float(f"{L_std * 1.013:.2g}"),
                       permeation_at_150C_mbarL_s=float(f"{L_std * 1.013 * 30:.2g}"),
                       note=f"Permeation rises about 30 times from 20 to 150 C: it is about {1e-4 / (L_std * 1.013):.0f} "
                            f"times under a joint's budget cold and {1e-4 / (L_std * 1.013 * 30):.0f} times under it at "
                            "150 C. What uses the budget is a nick, a hair or powder on the seal line.")

    OUT.mkdir(exist_ok=True)
    (OUT / "handcalcs_r.json").write_text(json.dumps(res, indent=1))
    write_md(res)
    print(json.dumps(res, indent=1)[:6000])


def write_md(res):
    L = ["# Twist-collar cup: hand calculations", "", "Written by `robot/handcalcs_r.py`. Sources are in its header.", ""]
    s = res["separating_force"]
    L += ["## Pressure on the joint", "",
          f"The O-ring seals on the 80.0 spigot: {s['area_mm2']:.0f} mm². Plus is down, out of the socket; the full "
          "pot (1.6 kg charge) is included.", "",
          "| Case | Pressure force (N) | To the groove root (N) | Net, full pot (N) | Carried by |", "|---|---:|---:|---:|---|"]
    for k, v in s["cases"].items():
        L.append(f"| {k} | {v['pressure_force_N']} | {v['pressure_force_to_groove_root_N']} | "
                 f"{v['net_down_with_full_pot_N']} | {v['carried_by']} |")
    st = res["structure_at_design_pressure"]
    L += ["", "## Pins, collar and ring at the design pressure (+1.2 bar)", "",
          f"- {st['load_total_N']} N in all, {st['per_pin_N']} N per pin.",
          f"- Pin shear {st['pin_shear_MPa']} MPa; bending {st['pin_bending_MPa']} MPa at {st['pin_bending_lever_mm']} mm.",
          f"- Bearing on the collar {st['pin_bearing_on_collar_MPa']} MPa. The collar above each pin is "
          f"{st['collar_above_pin_mm']} mm, in shear at {st['collar_hook_shear_MPa']} MPa.",
          f"- The collar's lip on the shoulder: {st['lip_bearing_on_shoulder_MPa']} MPa.",
          f"- The retaining ring's groove holds about {st['retaining_ring_groove_capacity_N']:.0f} N; the most it "
          "sees is the seal's friction, under 200 N.", f"- {st['limits']}", ""]
    o = res["oring_gland"]
    L += ["## O-ring gland", "", f"{o['oring']}, in a groove in the socket, sealing on the spigot.", "",
          "| Check | Value | Parker / Trelleborg |", "|---|---|---|",
          f"| Gland depth (mm) | {o['gland_depth_mm']['nominal']} ({o['gland_depth_mm']['min']}–{o['gland_depth_mm']['max']}) "
          f"| {o['gland_depth_mm']['parker_table_4_2'][0]}–{o['gland_depth_mm']['parker_table_4_2'][1]} |",
          f"| Squeeze (%) | {o['squeeze_pct']['nominal']} ({o['squeeze_pct']['min']}–{o['squeeze_pct']['max']}) | 16–23 |",
          f"| Stretch on the spigot (%) | {o['stretch_on_spigot_pct']} | under 5 |",
          f"| Gland fill (%) | {o['gland_fill_pct']['nominal']} (worst {o['gland_fill_pct']['worst']}) | under 85 |",
          f"| Groove width (mm) | {o['groove_width_mm']} | {o['parker_groove_width_mm']} |",
          f"| Lead-in | {o['lead_in']['nose_radial_mm']} mm radial × {o['lead_in']['nose_axial_mm']} mm at "
          f"{o['lead_in']['angle_deg']}°; starts inside the ring ({o['lead_in']['nose_top_r']} < "
          f"{o['lead_in']['oring_inner_face_r']}) | 15–20°, at least 2.5 mm long |", "",
          o["note"], "", f"Surfaces: {o['surface']}.", ""]
    c = res["collar"]
    L += ["## The collar's torques", "",
          f"Helix {c['helix_deg']}° of turn at {c['helix_angle_deg']}° on a {c['slot_mean_r_mm']:.0f} mm radius; notch wall "
          f"{c['notch_wall_deg']}°. The O-ring's radial load is {c['seal_radial_load_N']} N.", "",
          "| | Greased | Dry |", "|---|---:|---:|"]
    g, d = c["cases"]["greased (mu 0.15)"], c["cases"]["dry (mu 0.35)"]
    rows = [("O-ring friction (N)", g["oring_friction_N"], d["oring_friction_N"]),
            ("Lock: turn 0 → 45° (N m)", g["lock_Nm"], d["lock_Nm"]),
            ("  axial force the helix makes (N)", g["insertion_force_from_helix_N"], d["insertion_force_from_helix_N"]),
            ("Unlock out of the notch, pot hanging, vented (N m)", g["unlock_from_notch_pot_hanging_Nm"]["vented"],
             d["unlock_from_notch_pot_hanging_Nm"]["vented"]),
            ("  same at +0.15 bar (N m)", g["unlock_from_notch_pot_hanging_Nm"]["run +0.15 bar"],
             d["unlock_from_notch_pot_hanging_Nm"]["run +0.15 bar"]),
            ("  same at +0.8 bar (N m)", g["unlock_from_notch_pot_hanging_Nm"]["relief +0.8 bar"],
             d["unlock_from_notch_pot_hanging_Nm"]["relief +0.8 bar"]),
            ("Unlock out of the notch, pot left up after vacuum (N m)", g["unlock_from_notch_pot_up_Nm"],
             d["unlock_from_notch_pot_up_Nm"]),
            ("Unlock down the helix (N m)", g["unlock_down_the_helix_Nm"], d["unlock_down_the_helix_Nm"]),
            ("Force on each rib while locking (N)", g["rib_force_each_N_at_lock"], d["rib_force_each_N_at_lock"]),
            ("The O-ring's grip on the spigot against turning (N m)", g["pot_turn"]["oring_grip_Nm"],
             d["pot_turn"]["oring_grip_Nm"]),
            ("  the collar lip's drag on the shoulder while locking (N m)", g["pot_turn"]["lip_drag_Nm"],
             d["pot_turn"]["lip_drag_Nm"]),
            ("  so the pot turns with the collar, over the helix (deg)", g["pot_turn"]["pot_turns_deg"],
             d["pot_turn"]["pot_turns_deg"])]
    L += [f"| {a} | {b} | {cc} |" for a, b, cc in rows]
    L += ["", "Nothing keys the pot against turning, and it doesn't need it: it is round. The O-ring grips the spigot "
          f"{g['pot_turn']['ratio']:.1f} (greased) to {d['pot_turn']['ratio']:.1f} (dry) times as hard as the collar's "
          "lip drags on the shoulder. While the spigot slides through the ring, the ring's friction follows the "
          "sliding direction, so the pot still turns a little, the degrees above, while the collar turns 45°."]
    L += ["", "Back-driving (a collar left part-way up the helix under pressure):", ""]
    for k in ("greased (mu 0.15)", "dry (mu 0.35)"):
        for lab, v in c["cases"][k]["back_driving"].items():
            L.append(f"- {k}, {lab}: drives {v['driving_Nm']} N m against {v['friction_holding_Nm']} N m of friction: "
                     + ("holds." if v["self_locking"] else "**would turn back; the notch is what holds it.**"))
    L += ["", c["note"] + f" (+{c['cannot_open_above_bar_g']} bar, greased.)", ""]
    py = res["payload"]
    L += ["## Payload", "", "| Charge | Payload (kg) | CoG from the flange (mm) | Moment at the flange (N m) | "
          "Pot + fingertips on the 2F-85 (kg) |", "|---|---:|---:|---:|---:|"]
    for k, v in py["cases"].items():
        L.append(f"| {k} | {v['total_kg']} | {v['cog_from_flange_mm']['along_tool']} along, "
                 f"{v['cog_from_flange_mm']['below_axis']} below | {v['moment_at_flange_Nm']} | {v['pot_on_2F85_kg']} |")
    L += ["", f"Limits: the UR10e built from 2021 carries 12.5 kg (10 kg before); its wrist joints take 54 N m; the "
          f"2F-85 holds 5 kg form-fit. {py['note']}", ""]
    lk = res["leak"]
    L += ["## Leak budget", "", f"- Whole chamber {lk['target_whole_chamber_mbarL_s']:g} mbar·L/s; each cup joint "
          f"{lk['target_per_joint_mbarL_s']:g} ({lk['source']}).",
          f"- Permeation through the O-ring: {lk['permeation_one_oring_mbarL_s']:g} mbar·L/s at 20 °C, about "
          f"{lk['permeation_at_150C_mbarL_s']:g} at 150 °C.", f"- {lk['note']}", ""]
    (OUT / "handcalcs_r.md").write_text("\n".join(L))


if __name__ == "__main__":
    main()
