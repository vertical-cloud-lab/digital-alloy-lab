"""What holds the chamber door: gravity, the balance springs and the friction pack (decisions.md item 11, decided 2026-12-05).

The 2026-12-05 fold found that the door (every part of lpbf_low's "door" motion group), now 2.30 kg with the latches, their
brackets and actuators on it, has its centre of mass in front of its hinge line when shut, so once unlatched gravity opens it, and
released from shut it reached 1.89 m/s at its free edge. Sterling asked for a door that never swings free, latched or not, powered
or not. This script:

1. takes the door's mass, centre of mass and inertia about the hinge from the CAD (default model, and with the monitoring hardware);
2. compares six ways to hold it (a power-off brake, a catch at shut with a damper, springs alone, springs with friction, taking mass
   off, a self-locking drive) on the same questions;
3. sizes the picked one, a torsion spring at each end of the hinge axis plus a friction pack (lpbf_low.DOOR_BALANCE): the springs'
   preload that best cancels gravity over 0-95 deg, each spring by Shigley's method (stress, fatigue, coil-diameter change, body
   length), the friction it needs with both springs, with one broken and with both broken, the door drive's torque margin, the force
   at the handle for a person or the robot;
4. checks pinch force and energy at the door's edges;
5. releases the door in MuJoCo at every 5 deg from 0 to 95 deg in five cases (as the fold found it, as drawn, one spring broken,
   both broken, friction lost) and runs the drive closing and opening it, with the air lost half way.

Run:  python desktop-lpbf/analysis/door/door_hold.py            (about 3 min: two model builds)
Writes analysis/out/door/door_hold.json and analysis/out/door/door_hold.md.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "cad"))
OUT = HERE.parent / "out" / "door"
G = 9.81
OPEN = 95.0                       # the door's open stop (lpbf_low P["door_open_deg"])

# ASTM A313 (302 stainless) spring wire: Sut = A / d^m (Shigley, 9th ed., Table 10-4), E and G from Table 10-5
A313 = [((0.3, 2.5), 1867.0, 0.146), ((2.5, 5.0), 2065.0, 0.263), ((5.0, 10.0), 2911.0, 0.478)]
# torsion springs: static yield in bending 0.61 Sut for austenitic stainless (Shigley eq. 10-57); in cyclic service the maximum
# recommended bending stress (Ki-corrected) for A228 and 302 stainless, not shot-peened, is 53 % of Sut at 1e5 cycles and 50 % at 1e6
# (Table 10-6, for a minimum-to-maximum stress ratio of 0; the door's springs never unload below their preload, so it is conservative)
SY_FRAC, FAT_FRAC_1E6 = 0.61, 0.50
# the door drive (cad/automation.py): SMC CRQ2 size 20, 1.8 N m at 0.5 MPa (SMC catalogue), proportional to pressure
ACT_NM_PER_MPA = 1.8 / 0.5
ACT_P_MPA = 0.6
ACT_SPEED_DEG_S = OPEN / 2.0       # flow controls set to a 2 s stroke (robot/ops.py job_chamber_door_powered)
# the friction pack: two facings (slip-clutch facing material, about 0.25-0.40 against steel, dry), each Ø22 x Ø12.2
MU = (0.25, 0.40)
FRICTION_SET_TOL = 0.15            # set at assembly to friction_Nm +/- this, by the force to start the door at its handle


def sut_a313(d):
    for (d0, d1), A, m in A313:
        if d0 <= d <= d1:
            return A / d ** m
    raise ValueError(d)


def door_props(monitoring=False, module="M50"):
    """Mass, centre of mass and inertia about the hinge axis of every part that moves with the door (trimesh mass properties at each
    part's material density, or its catalogue mass)."""
    import lpbf_low as M
    import trimesh
    parts = [p for p in M.build(module=module, monitoring=monitoring) if M.moves_with(p, "door")]
    hy, hz = M.DOOR_HINGE
    m_tot, mom, I = 0.0, np.zeros(3), 0.0
    rows = []
    for p in parts:
        vs, fs = p.shape.tessellate(0.2, 0.3)
        v = np.array([(q.x, q.y, q.z) for q in vs]) / 1000.0
        tm = trimesh.Trimesh(v, np.array(fs).reshape(-1, 3), process=True)
        rho = M.MAT.get(p.mat, {}).get("rho", 1000.0)
        vol = abs(tm.volume) if tm.is_volume else float(p.shape.Volume()) * 1e-9
        m = p.mass_kg if p.mass_kg is not None else vol * rho
        c = tm.center_mass if tm.is_volume else np.array(p.shape.Center().toTuple()) / 1000.0
        Ixx = float(tm.moment_inertia[0, 0]) * m / max(abs(tm.volume), 1e-12) if tm.is_volume and vol > 0 else 0.0
        r2 = (c[1] - hy / 1000.0) ** 2 + (c[2] - hz / 1000.0) ** 2
        I += Ixx + m * r2
        m_tot += m
        mom += m * c
        rows.append(dict(part=p.name[:90], kg=round(m, 4), com_mm=[round(x * 1000, 1) for x in c]))
    cg = mom / m_tot
    dy, dz = cg[1] - hy / 1000.0, cg[2] - hz / 1000.0
    r = math.hypot(dy, dz)
    beta = math.degrees(math.atan2(-dy, dz))       # > 0: the centre of mass is in front of the hinge line when shut (gravity opens)
    rows.sort(key=lambda x: -x["kg"])
    return dict(monitoring=monitoring, n_parts=len(parts), mass_kg=m_tot, cog_mm=(cg * 1000).tolist(), hinge_mm=[hy, hz],
                com_in_front_of_hinge_mm=-dy * 1000, com_above_hinge_mm=dz * 1000, r_cg_m=r, beta_deg=beta, I_hinge=I,
                T_max_Nm=m_tot * G * r, parts=rows)


def gravity(d, th_deg):
    """Gravity's torque about the hinge, opening positive, at door angle th (0 shut, 95 open)."""
    return d["T_max_Nm"] * np.sin(np.radians(th_deg + d["beta_deg"]))


def spring(db, k_each=None):
    """One balance spring by Shigley (9th ed., section 10-12): rate, stress, fatigue, coil diameter and body length when wound."""
    import lpbf_low as M
    d, D, Nb, E = db["wire_d"], db["coil_D"], db["body_turns"], db["E_MPa"]
    C = D / d
    Ki = (4 * C * C - C - 1) / (4 * C * (C - 1))
    k = k_each if k_each is not None else M.door_spring_rate(db)            # N m / rad
    th1 = math.radians(db["preload_deg"])
    th2 = math.radians(db["preload_deg"] + OPEN)
    M1, M2 = k * th1, k * th2
    s = lambda Mn: Ki * 32 * Mn * 1000 / (math.pi * d ** 3)                 # MPa (M in N m -> N mm)
    sut = sut_a313(d)
    turns_wound = th2 / (2 * math.pi)
    D_wound = D * Nb / (Nb + turns_wound)
    ID_wound = D_wound - d
    arbor_d = 2 * db["arbor_r"]
    L_free = d * (Nb + 1)
    L_wound = d * (Nb + 1 + turns_wound)
    wire_L = math.pi * D * Nb + 2 * 6.0                                      # axial ends about 6 mm each
    mass = wire_L * math.pi * d * d / 4 * 7.93e-6                             # 302: 7.93 g/cm3
    return dict(wire_d_mm=d, coil_D_mm=D, OD_mm=D + d, ID_mm=D - d, index_C=round(C, 2), Ki=round(Ki, 4), body_turns=Nb,
                rate_Nm_per_rad=round(k, 4), rate_Nmm_per_deg=round(k * 1000 * math.pi / 180, 3),
                wound_at_shut_deg=db["preload_deg"], wound_at_open_deg=db["preload_deg"] + OPEN,
                M_shut_Nm=round(M1, 3), M_open_Nm=round(M2, 3), stress_shut_MPa=round(s(M1), 0), stress_open_MPa=round(s(M2), 0),
                Sut_MPa=round(sut, 0), static_allow_MPa=round(SY_FRAC * sut, 0), fatigue_allow_1e6_MPa=round(FAT_FRAC_1E6 * sut, 0),
                n_static=round(SY_FRAC * sut / s(M2), 2), n_fatigue_1e6=round(FAT_FRAC_1E6 * sut / s(M2), 2),
                ID_wound_mm=round(ID_wound, 2), arbor_d_mm=arbor_d, arbor_to_ID_wound=round(arbor_d / ID_wound, 3),
                body_length_free_mm=round(L_free, 2), body_length_wound_mm=round(L_wound, 2),
                space_mm=db["x_spring"][1] - db["x_spring"][0], wire_length_mm=round(wire_L, 0), mass_g=round(mass * 1000, 1))


def best_preload(d, k_total, lo=0.0, hi=40.0):
    """Preload (deg of wind-up at shut) that minimises the largest residual |springs - gravity| over 0-95 deg for a given rate."""
    th = np.linspace(0.0, OPEN, 951)
    g = gravity(d, th)
    base = k_total * np.radians(th) - g
    p = -(base.max() + base.min()) / 2 / k_total                           # rad: shifts the residual to be symmetric
    return math.degrees(p)


def residuals(d, k_each, n_springs, preload_deg):
    th = np.linspace(0.0, OPEN, 951)
    g = gravity(d, th)
    s = n_springs * k_each * np.radians(th + preload_deg)
    r = s - g                                                               # > 0: net closing
    i_max, i_min = int(np.argmax(r)), int(np.argmin(r))
    return dict(springs=n_springs, max_closing_Nm=round(float(r[i_max]), 3), at_deg=round(float(th[i_max]), 1),
                max_opening_Nm=round(float(-r[i_min]), 3), at_deg_open=round(float(th[i_min]), 1),
                max_abs_Nm=round(float(np.abs(r).max()), 3), at_shut_Nm=round(float(r[0]), 3), at_open_Nm=round(float(r[-1]), 3),
                curve=[[round(float(a), 1), round(float(x), 4)] for a, x in zip(th[::50], r[::50])])


def mj_door(d, stiffness, preload_deg, friction, act=None, damping=0.0):
    """MuJoCo model: one hinged body with the door's mass properties; the springs as joint stiffness about -preload (so the closing
    torque is k (q + preload)), the friction pack as the joint's dry friction (frictionloss), the open stop and the seal as the joint's
    limits. act = (force limit N m, kv) adds a velocity servo for the door drive (meter-out flow controls hold a set speed)."""
    import mujoco
    hy, hz = d["hinge_mm"][0] / 1000, d["hinge_mm"][1] / 1000
    cg = np.array(d["cog_mm"]) / 1000
    rc = cg - np.array([cg[0], hy, hz])
    I_c = max(d["I_hinge"] - d["mass_kg"] * (rc[1] ** 2 + rc[2] ** 2), 1e-6)
    a = ""
    if act:
        a = (f'<actuator><velocity name="drive" joint="hinge" kv="{act[1]}" forcelimited="true" forcerange="{-act[0]} {act[0]}"/>'
             f'</actuator>')
    xml = f"""
<mujoco>
  <compiler angle="radian"/>
  <option timestep="0.0002" gravity="0 0 -9.81" integrator="implicitfast"/>
  <worldbody>
    <body name="door" pos="0 {hy} {hz}">
      <joint name="hinge" type="hinge" axis="1 0 0" range="0 {math.radians(OPEN):.6f}" limited="true" solreflimit="0.002 1"
             stiffness="{stiffness}" springref="{-math.radians(preload_deg):.6f}" frictionloss="{friction}" solreffriction="0.0005 1"
             damping="{damping}" armature="0"/>
      <inertial pos="0 {rc[1]} {rc[2]}" mass="{d['mass_kg']}" diaginertia="{I_c} {I_c} {I_c}"/>
    </body>
  </worldbody>
  {a}
</mujoco>"""
    m = mujoco.MjModel.from_xml_string(xml)
    return m, mujoco.MjData(m)


def release(d, start_deg, stiffness, preload_deg, friction, t_end=4.0, r_edge=0.128, damping=0.0):
    import mujoco
    m, data = mj_door(d, stiffness, preload_deg, friction, damping=damping)
    data.qpos[0] = math.radians(start_deg)
    mujoco.mj_forward(m, data)
    peak_w, peak_lim, qmin, qmax = 0.0, 0.0, start_deg, start_deg
    while data.time < t_end:
        mujoco.mj_step(m, data)
        peak_w = max(peak_w, abs(float(data.qvel[0])))
        peak_lim = max(peak_lim, abs(float(data.qfrc_constraint[0])) if data.nefc and _limit_active(m, data) else 0.0)
        q = math.degrees(float(data.qpos[0]))
        qmin, qmax = min(qmin, q), max(qmax, q)
    end = math.degrees(float(data.qpos[0]))
    moved = max(abs(qmax - start_deg), abs(qmin - start_deg))
    return dict(start=start_deg, end=round(end, 2), moved_deg=round(moved, 2), peak_edge_m_s=round(peak_w * r_edge, 3),
                stop_or_seal_torque_Nm=round(peak_lim, 2))


def _limit_active(m, data):
    import mujoco
    return any(data.efc_type[i] == mujoco.mjtConstraint.mjCNSTR_LIMIT_JOINT for i in range(data.nefc))


def drive_run(d, stiffness, preload_deg, friction, T_act, close=True, lose_air_at=None, kv=50.0, r_edge=0.128):
    """The door drive moves the door at its flow-controlled speed; optionally the air is lost at an angle (actuator torque to 0)."""
    import mujoco
    m, data = mj_door(d, stiffness, preload_deg, friction, act=(T_act, kv))
    w = math.radians(ACT_SPEED_DEG_S)
    data.qpos[0] = math.radians(OPEN if close else 0.0)
    target = 0.0 if close else math.radians(OPEN)
    peak_T, t_done, lost_at, end = 0.0, None, None, None
    steady = []                                     # drive torque between 10 deg from either end, before any air loss
    while data.time < 6.0:
        q = float(data.qpos[0])
        if lose_air_at is not None and lost_at is None and ((close and q <= math.radians(lose_air_at)) or (not close and q >= math.radians(lose_air_at))):
            lost_at = math.degrees(q)
            m.actuator_forcerange[0] = [0.0, 0.0]
        data.ctrl[0] = (-w if close else w) if abs(q - target) > 1e-3 else 0.0
        mujoco.mj_step(m, data)
        peak_T = max(peak_T, abs(float(data.actuator_force[0])))
        qd = math.degrees(float(data.qpos[0]))
        if lost_at is None and 10.0 < qd < OPEN - 10.0:
            steady.append(abs(float(data.actuator_force[0])))
        if t_done is None and abs(float(data.qpos[0]) - target) < math.radians(0.5):
            t_done = float(data.time)
    end = math.degrees(float(data.qpos[0]))
    return dict(direction="close 95 -> 0" if close else "open 0 -> 95", air_lost_at_deg=(round(lost_at, 1) if lost_at is not None else None),
                done_in_s=(round(t_done, 2) if t_done else None), end_deg=round(end, 2), peak_drive_torque_Nm=round(peak_T, 3),
                drive_torque_mid_stroke_Nm=[round(float(np.min(steady)), 3), round(float(np.max(steady)), 3)] if steady else None,
                drive_limit_Nm=T_act, peak_edge_speed_m_s=round(w * r_edge, 3))


def main():
    import lpbf_low as M
    t0 = time.time()
    db = dict(M.DOOR_BALANCE)
    res = dict(date="2026-12-05", balance=db)
    props = {}
    for mon in (False, True):
        props["monitoring" if mon else "default"] = door_props(monitoring=mon)
        print(f"[{time.time() - t0:.0f} s] door props, monitoring={mon}: {props['monitoring' if mon else 'default'] ['mass_kg']:.3f} kg", flush=True)
    res["door"] = {k: {kk: (round(vv, 5) if isinstance(vv, float) else vv) for kk, vv in v.items()} for k, v in props.items()}
    d = props["default"]
    dm = props["monitoring"]
    # geometry for forces: the free (top) edge, the latch line (seal centroid, z 54) and the lower door near the sill
    hy, hz = d["hinge_mm"]
    r_edge = math.hypot(-111.0 - hy, 114.0 - hz) / 1000
    r_latch = math.hypot(-111.0 - hy, 54.0 - hz) / 1000
    r_low = math.hypot(-111.0 - hy, 10.0 - hz) / 1000
    r_handle = math.hypot(-152.0 - hy, 95.0 - hz) / 1000
    res["radii_mm"] = dict(free_edge=round(r_edge * 1000, 1), latch_line=round(r_latch * 1000, 1), lower_door_z10=round(r_low * 1000, 1),
                           handle=round(r_handle * 1000, 1))

    # ---- gravity
    th = np.arange(0.0, OPEN + 0.01, 5.0)
    res["gravity_Nm"] = {f"{a:g}": round(float(gravity(d, a)), 3) for a in th}
    tip = None
    for a in np.arange(-30.0, 30.0, 0.05):
        if gravity(d, a) > 0:
            tip = round(float(a), 2)
            break
    res["gravity_summary"] = dict(opening_at_shut_Nm=round(float(gravity(d, 0.0)), 3), max_Nm=round(d["T_max_Nm"], 3),
                                  max_at_deg=round(90.0 - d["beta_deg"], 1), balance_deg=tip,
                                  monitoring_opening_at_shut_Nm=round(float(gravity(dm, 0.0)), 3), monitoring_max_Nm=round(dm["T_max_Nm"], 3))

    # ---- the picked design: springs + friction
    k1 = M.door_spring_rate(db)
    n = db["n_springs"]
    p_best = best_preload(d, n * k1)
    res["preload"] = dict(minimax_deg=round(p_best, 2), drawn_deg=db["preload_deg"],
                          monitoring_minimax_deg=round(best_preload(dm, n * k1), 2))
    res["spring"] = spring(db)
    cases = {}
    for label, dd in (("default", d), ("monitoring", dm)):
        cases[label] = dict(both=residuals(dd, k1, 2, db["preload_deg"]), one_broken=residuals(dd, k1, 1, db["preload_deg"]),
                            none=residuals(dd, k1, 0, db["preload_deg"]))
    res["residual"] = cases
    Tf = db["friction_Nm"]
    Tf_min, Tf_max = Tf - FRICTION_SET_TOL, Tf + FRICTION_SET_TOL
    worst_both = max(cases[k]["both"]["max_abs_Nm"] for k in cases)
    worst_one = max(max(cases[k]["one_broken"]["max_opening_Nm"], cases[k]["one_broken"]["max_closing_Nm"]) for k in cases)
    # both springs broken: friction alone holds while gravity < Tf_min
    hold_none = float(math.degrees(math.asin(min(1.0, Tf_min / d["T_max_Nm"])))) - d["beta_deg"]
    r_m = (db["washer_r"][0] + db["washer_r"][1]) / 2 / 1000
    res["friction"] = dict(set_Nm=Tf, band_Nm=[round(Tf_min, 2), round(Tf_max, 2)], two_faces_mean_radius_mm=round(r_m * 1000, 2),
                           preload_N_for_mu={f"{mu:g}": round(Tf / (mu * 2 * r_m), 0) for mu in MU},
                           margin_both_springs=round(Tf_min / worst_both, 2), margin_one_spring_broken=round(Tf_min / worst_one, 2),
                           both_broken_holds_to_deg=round(hold_none, 1),
                           energy_per_stroke_J=round(Tf * math.radians(OPEN), 2))
    T_need = Tf_max + worst_both
    T_act = ACT_NM_PER_MPA * ACT_P_MPA
    res["drive"] = dict(product="SMC CRQ2 size 20 (cad/automation.py)", torque_at_0_5_MPa_Nm=1.8, supply_MPa=ACT_P_MPA, torque_Nm=round(T_act, 2),
                        needed_Nm=round(T_need, 3), margin=round(T_act / T_need, 2),
                        margin_at_0_5_MPa=round(1.8 / T_need, 2))
    res["handle"] = dict(force_to_move_N=[round((Tf_min - worst_both) / r_handle, 1), round((Tf_max + worst_both) / r_handle, 1)],
                         nominal_N=round(Tf / r_handle, 1),
                         robot_job_force_N=15.0, note="the robot's chamber_door_open job pulls with 15 N along the handle's path")

    # ---- pinch: stall force at the edges when the drive closes on something, and the energy it brings
    stall = T_act - Tf_min + cases["default"]["both"]["max_closing_Nm"]
    w = math.radians(ACT_SPEED_DEG_S)
    res["pinch"] = dict(
        drive_closing_stall_torque_Nm=round(stall, 3),
        drive_force_N=dict(free_edge=round(stall / r_edge, 1), latch_line=round(stall / r_latch, 1), lower_door_z10=round(stall / r_low, 1)),
        drive_kinetic_energy_mJ=round(0.5 * d["I_hinge"] * w * w * 1000, 2), drive_edge_speed_m_s=round(w * r_edge, 3),
        friction_lost_springs_only_force_N=dict(free_edge=round(cases["default"]["both"]["max_closing_Nm"] / r_edge, 2),
                                                lower_door_z10=round(cases["default"]["both"]["max_closing_Nm"] / r_low, 2)),
        by_hand_or_robot="the door moves only while pushed, and stops when let go: the force on a caught finger is whatever the person "
                         "or robot applies, less the 1.1 N m of friction",
        coils="each spring is inside a 1 mm cover tube on the fixed side; the crank's face turns 1 mm from the cover's end",
        latches="the latch cylinders throw the over-centre latches only with the door shut (drive end switch); they draw it the last "
                "few millimetres onto its cord")

    # ---- MuJoCo: releases at every 5 deg, five cases
    k_tot = n * k1
    mj = {}
    c_damper = round(2.0 / (20 * 2 * math.pi / 60), 3)       # McMaster 6597K124, 2.0 N m taken as linear at 20 rpm (as robot/door_mj.py did)
    sims = {"as the fold found it (no springs, no friction)": (0.0, 0.0, 0.0, 0.0),
            "a catch at shut and the one-way damper (option 2; past the catch)": (0.0, 0.0, 0.0, c_damper),
            "springs alone (option 3)": (k_tot, db["preload_deg"], 0.0, 0.0),
            "as drawn: two springs and the friction pack": (k_tot, db["preload_deg"], Tf_min, 0.0),
            "as drawn, one spring broken": (k1, db["preload_deg"], Tf_min, 0.0),
            "as drawn, both springs broken (friction only)": (0.0, 0.0, Tf_min, 0.0)}
    for label, (k_, p_, f_, c_) in sims.items():
        rows = [release(d, float(a), k_, p_, f_, r_edge=r_edge, damping=c_) for a in np.arange(0.0, OPEN + 0.01, 5.0)]
        mj[label] = dict(stiffness_Nm_per_rad=round(k_, 4), preload_deg=p_, friction_Nm=f_, damping_Nms_per_rad=c_, rows=rows,
                         max_moved_deg=max(r["moved_deg"] for r in rows), max_edge_m_s=max(r["peak_edge_m_s"] for r in rows),
                         max_stop_torque_Nm=max(r["stop_or_seal_torque_Nm"] for r in rows))
        print(f"[{time.time() - t0:.0f} s] {label}: moved up to {mj[label]['max_moved_deg']} deg, edge up to {mj[label]['max_edge_m_s']} m/s", flush=True)
    res["mujoco_release"] = mj
    res["mujoco_drive"] = [drive_run(d, k_tot, db["preload_deg"], Tf_max, T_act, close=True, r_edge=r_edge),
                           drive_run(d, k_tot, db["preload_deg"], Tf_max, T_act, close=False, r_edge=r_edge),
                           drive_run(d, k_tot, db["preload_deg"], Tf_min, T_act, close=True, lose_air_at=50.0, r_edge=r_edge),
                           drive_run(d, k_tot, db["preload_deg"], Tf_min, T_act, close=False, lose_air_at=50.0, r_edge=r_edge),
                           drive_run(d, k_tot, db["preload_deg"], Tf_max, 1.8, close=True, r_edge=r_edge)]
    res["runtime_s"] = round(time.time() - t0, 1)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "door_hold.json").write_text(json.dumps(res, indent=1))
    write_md(res, OUT / "door_hold.md")
    print(f"done in {res['runtime_s']} s")


OPTIONS = [
    ("Power-off brake on the drive (spring-applied, about 3 N m)",
     "yes, at any angle", "only while the brake is applied: whenever the door moves (drive, person or robot) it is released, and the door "
     "is then as free as the fold found it", "only with a release lever, which frees the door", "needs a pressure switch so that air lost "
     "mid-move re-applies it", "a brake, its supply and an interlock; a new controller state"),
    ("Catch or magnet at shut, with the one-way damper", "at 0 deg only", "past the catch the door falls open; the damper slows it "
     "(section 7) but it still moves by itself", "yes", "the door falls open on the damper", "catch, damper"),
    ("Springs alone (counterbalance)", "no: it swings about the angles where springs and gravity balance (section 7)", "no",
     "yes", "drifts", "two springs"),
    ("Springs and a friction pack (picked)", "yes, at every angle, latched or not", "yes: nothing is switched, so there is no state "
     "in which it is free", "yes, about 10 N at the handle", "stops where it is", "two springs, two cranks, a housing, a friction pack"),
    ("Taking mass off (centre of mass back behind the hinge)", "short of its balance angle it falls shut (a pinch at the seal), past it "
     "it falls open", "no", "yes", "falls", "moves the latches and their actuators (0.74 kg) off the door, back behind the optics post"),
    ("Self-locking worm drive in place of the pneumatic one", "yes, at any angle", "yes", "no: a person can't move it, nor can the robot "
     "by the handle", "stops", "a gearmotor and its driver; hand operation lost"),
]


def write_md(r, path):
    d, dm = r["door"]["default"], r["door"]["monitoring"]
    s, f, dr, pz = r["spring"], r["friction"], r["drive"], r["pinch"]
    rb, rbm = r["residual"]["default"], r["residual"]["monitoring"]
    L = ["# The chamber door: what holds it (decisions.md item 11, decided 2026-12-05)", "",
         "From `analysis/door/door_hold.py` on the model as drawn (`lpbf_low.DOOR_BALANCE`). Torques are about the hinge axis; "
         "positive angles open the door (0 shut, 95 open).", "",
         "## 1. The door", "",
         "| | Default model | With the monitoring hardware |", "|---|---|---|",
         f"| Parts that move with the door | {d['n_parts']} | {dm['n_parts']} |",
         f"| Mass | {d['mass_kg']:.3f} kg | {dm['mass_kg']:.3f} kg |",
         f"| Centre of mass in front of the hinge line, shut | {d['com_in_front_of_hinge_mm']:.1f} mm | {dm['com_in_front_of_hinge_mm']:.1f} mm |",
         f"| Centre of mass above the hinge | {d['com_above_hinge_mm']:.1f} mm | {dm['com_above_hinge_mm']:.1f} mm |",
         f"| Inertia about the hinge | {d['I_hinge']:.5f} kg m² | {dm['I_hinge']:.5f} kg m² |",
         f"| Gravity's opening torque at shut | {r['gravity_summary']['opening_at_shut_Nm']} N m | {r['gravity_summary']['monitoring_opening_at_shut_Nm']} N m |",
         f"| Gravity's largest torque (near {r['gravity_summary']['max_at_deg']}°) | {r['gravity_summary']['max_Nm']} N m | {r['gravity_summary']['monitoring_max_Nm']} N m |",
         "", f"The door balances at {r['gravity_summary']['balance_deg']}°, behind shut: from shut, gravity opens it at every angle.", "",
         "## 2. Six ways to hold it", "",
         "| Way | Holds unpowered, unlatched | Never free, powered or not | A person can move it with the power off | Air lost mid-move | Adds |",
         "|---|---|---|---|---|---|"]
    for o in OPTIONS:
        L.append("| " + " | ".join(o) + " |")
    L += ["", "**Picked: springs and a friction pack.** It is the only one that holds at every angle in every state without anything "
          "being switched: the brake and the worm drive hold, but the brake has to be released whenever the door moves, and the worm "
          "drive takes hand operation away. A catch holds only at shut; springs alone and taking mass off leave the door moving by "
          "itself. The friction pack needs one setting at assembly and a check at service.", "",
          "## 3. The springs (Shigley, 9th ed., §10-12)", "",
          f"Two springs, one at each end of the hinge axis. The preload that best cancels gravity for their rate is {r['preload']['minimax_deg']}° "
          f"({r['preload']['monitoring_minimax_deg']}° with the monitoring hardware); drawn and set at {r['preload']['drawn_deg']}°.", "",
          "| | Each spring |", "|---|---|",
          f"| Wire | ASTM A313 302 stainless, Ø{s['wire_d_mm']} mm |",
          f"| Coil | mean Ø{s['coil_D_mm']} (OD {s['OD_mm']}, ID {s['ID_mm']}), index {s['index_C']}, {s['body_turns']} body turns, axial ends |",
          f"| Rate | {s['rate_Nm_per_rad']} N m/rad ({s['rate_Nmm_per_deg']} N mm/°) |",
          f"| Wound at shut / at 95° | {s['wound_at_shut_deg']}° / {s['wound_at_open_deg']}° |",
          f"| Moment at shut / at 95° | {s['M_shut_Nm']} / {s['M_open_Nm']} N m |",
          f"| Bending stress at 95° (Ki {s['Ki']}) | {s['stress_open_MPa']:.0f} MPa |",
          f"| Sut, static allowable (0.61 Sut), fatigue allowable at 10⁶ cycles (0.50 Sut) | {s['Sut_MPa']:.0f}, {s['static_allow_MPa']:.0f}, {s['fatigue_allow_1e6_MPa']:.0f} MPa |",
          f"| Safety factor, static / fatigue at 10⁶ cycles | {s['n_static']} / {s['n_fatigue_1e6']} |",
          f"| ID wound to 95° / arbor | {s['ID_wound_mm']} / Ø{s['arbor_d_mm']} mm (ratio {s['arbor_to_ID_wound']}) |",
          f"| Body length free / wound to 95° / space | {s['body_length_free_mm']} / {s['body_length_wound_mm']} / {s['space_mm']} mm |",
          f"| Wire length, mass | {s['wire_length_mm']:.0f} mm, {s['mass_g']} g |", "",
          "10⁶ cycles is about 270 door cycles a day for ten years.", "",
          "## 4. What is left for the friction to hold", "",
          "Residual = springs − gravity (positive closes the door).", "",
          "| Springs | Largest closing (at) | Largest opening (at) | Default model | With monitoring |", "|---|---|---|---|---|"]
    for key, lab in (("both", "both"), ("one_broken", "one broken"), ("none", "both broken")):
        x, y = rb[key], rbm[key]
        L.append(f"| {lab} | {x['max_closing_Nm']} N m ({x['at_deg']}°) | {x['max_opening_Nm']} N m ({x['at_deg_open']}°) | "
                 f"max {x['max_abs_Nm']} N m | max {y['max_abs_Nm']} N m |")
    L += ["", f"The friction pack is set to {f['set_Nm']} N m (band {f['band_Nm'][0]}–{f['band_Nm'][1]} N m, by the force to start the door "
          f"at its handle). At the bottom of the band it is {f['margin_both_springs']}× the largest residual with both springs and "
          f"{f['margin_one_spring_broken']}× with one broken, so the door stays where it is put in both cases. With both broken, "
          f"friction alone holds it up to {f['both_broken_holds_to_deg']}°. Two facings on a {f['two_faces_mean_radius_mm']} mm mean radius need "
          f"{f['preload_N_for_mu']['0.4']:.0f}–{f['preload_N_for_mu']['0.25']:.0f} N of disc-spring preload for friction coefficients 0.40–0.25; "
          "since the coefficient varies, the torque, not the preload, is what is set. Each full stroke dissipates "
          f"{f['energy_per_stroke_J']} J.", "",
          "## 5. Moving it", "",
          f"- **The door drive** needs at most {dr['needed_Nm']} N m (top of the friction band plus the largest residual). The CRQ2 size 20 "
          f"gives 1.8 N m at 0.5 MPa ({dr['margin_at_0_5_MPa']}×) and {dr['torque_Nm']} N m at {dr['supply_MPa']} MPa ({dr['margin']}×), "
          "so its regulator is set to 0.6 MPa.",
          f"- **By hand or by the robot** at the handle ({r['radii_mm']['handle']} mm from the hinge): {r['handle']['force_to_move_N'][0]}–"
          f"{r['handle']['force_to_move_N'][1]} N, {r['handle']['nominal_N']} N nominal. The robot's door job pulls with 15 N.", "",
          "## 6. Pinch points", "",
          f"- **The drive closing on a finger** stalls at {pz['drive_closing_stall_torque_Nm']} N m (0.6 MPa, friction at the bottom of its band, "
          f"the largest closing residual): {pz['drive_force_N']['free_edge']} N at the free edge ({r['radii_mm']['free_edge']} mm), "
          f"{pz['drive_force_N']['latch_line']} N at the latch line, {pz['drive_force_N']['lower_door_z10']} N between the lower door and the "
          f"chamber's front face 22 mm above the hinge (the hinge-side gap). It moves at {pz['drive_edge_speed_m_s']} m/s at the edge with "
          f"{pz['drive_kinetic_energy_mJ']} mJ. So the drive closes only with nobody at the door: the guard door's interlock, or the robot's "
          "cell with no person in it.",
          f"- **Unpowered** the door does not move by itself, so it pinches nothing. With the friction lost, the springs' largest closing "
          f"residual gives {pz['friction_lost_springs_only_force_N']['free_edge']} N at the free edge.",
          f"- **The coils:** {pz['coils']}.",
          f"- **The latches:** {pz['latches']}.", "",
          "## 7. MuJoCo: the door let go at every 5° from 0 to 95°", "",
          "Friction at the bottom of its band. One hinged body with the door's mass properties; springs as joint stiffness, the friction "
          "pack as the joint's dry friction, the seal and the open stop as joint limits; 4 s each. The stop or seal torque depends on "
          "MuJoCo's soft joint limit, so compare it between rows only.", "",
          "| Case | Largest movement | Fastest free edge | Largest stop or seal torque |", "|---|---|---|---|"]
    for lab, x in r["mujoco_release"].items():
        L.append(f"| {lab} | {x['max_moved_deg']}° | {x['max_edge_m_s']} m/s | {x['max_stop_torque_Nm']} N m |")
    L += ["", "The door drive as a velocity servo at the flow controls' speed (95° in 2 s), limited to the actuator's torque at its supply "
          "pressure, friction at the top of its band (at the bottom where the air is lost). The torque at the start of a stroke is the "
          "limit for a few milliseconds while the door accelerates.", "",
          "| Drive run | Torque limit | Air lost at | Done in | Ends at | Drive torque from 10° to 85° |", "|---|---|---|---|---|---|"]
    for x in r["mujoco_drive"]:
        mid = x["drive_torque_mid_stroke_Nm"]
        L.append(f"| {x['direction']} | {x['drive_limit_Nm']} N m | {str(x['air_lost_at_deg']) + '°' if x['air_lost_at_deg'] is not None else '—'} | "
                 f"{str(x['done_in_s']) + ' s' if x['done_in_s'] is not None else 'stops'} | {x['end_deg']}° | "
                 f"{(str(mid[0]) + '–' + str(mid[1]) + ' N m') if mid else '—'} |")
    L += ["", "## 8. Hinge or latches", "",
          "Settled with this: **keep the fixed, shimmed hinge.** The cranks, springs and friction pack sit on the hinge axis, so the "
          "axis has to stay put; the floating hinge (the ±0.6 mm slot of before 2026-11-25) would move it against the friction pack. "
          "The latches stay as drawn (McMaster 1807A61, set to about 0.75 kN): they squeeze the seal, and nothing about holding the door "
          "depends on them any more.", ""]
    path.write_text("\n".join(L))


if __name__ == "__main__":
    main()
