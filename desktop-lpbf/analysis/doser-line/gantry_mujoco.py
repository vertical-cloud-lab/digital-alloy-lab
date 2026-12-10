"""MuJoCo model of the doser on its y-axis bridge over FT-1T3's plate (issue #347): does the axis or the auger shake
the flow, and how soon after a move can the load cell weigh the doser?

Bodies (SI units, z up, x the recoat stroke, y along the line):
  carriage  the base the support hangs from, driven along x by a stiff position servo: fixed for the bridge (the
            'spread' run moves it, for the variant with the doser on the recoater's carriage)
  arm       the support: the bridge's slide, cantilevered 132 mm from its post at the front wall to the line's far
            end (y +26). Its two bending modes are lumped into hinges with torsional springs set from a 28 x 20 mm
            Al section (k = 3EI/L^3); the first concept's carriage arm was a 110 mm, 20 x 10 bar
  shuttle   the slide's carriage along y (the line), a position servo with a trapezoidal profile
  doser     the doser on a 1 kg single-point load cell (z slide with the cell's stiffness, ~0.3 mm at full load)
  tube      the rotating tube (hinge about its tilted axis), a velocity servo, plus the stepper's torque ripple
            (reaction on the doser) at the full-step frequency and the 44/20 gear's mesh frequency

Runs:
  line    lay one 52 mm line: shuttle 0 -> 52 mm at v_line with accel a_line, tube at the line rpm
  spread  the recoat stroke: carriage 0 -> 140.5 mm at 50 mm/s, the doser riding along idle (on-carriage variant)
Writes out/gantry.json and out/gantry.png (outlet acceleration, load-cell signal, settling).

    /tmp/venv/bin/python desktop-lpbf/analysis/doser-line/gantry_mujoco.py
"""
import json
import math
import os

import mujoco
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

E_AL = 69e9
ARM_L, ARM_B, ARM_H = 0.132, 0.028, 0.020          # m: the bridge's slide (cantilever), width (x), depth (z)
M_ARM, M_SHUTTLE, M_DOSER, M_TUBE = 0.25, 0.15, 0.25, 0.30    # kg; the stepped tube includes up to ~140 g of powder
K_LC = 9.81 / 0.3e-3                                # N/m: 1 kg cell, 0.3 mm at full load
ZETA_LC = 0.03
TILT = math.radians(22.5)
GEAR = 44.0 / 20.0
T_RIPPLE = 0.005                                    # N m: ~5 % of a NEMA 11's holding torque, at the full-step rate
T_MESH = 0.003                                      # N m at the gear mesh frequency


def k_rot(I_m4, L):
    """Rotational stiffness of a hinge at the root that gives a tip force/deflection of 3EI/L^3 at radius L."""
    return 3 * E_AL * I_m4 / L ** 3 * L ** 2


def xml():
    Iz = ARM_B * ARM_H ** 3 / 12                       # vertical bending (load in z)
    Iy = ARM_H * ARM_B ** 3 / 12                       # lateral bending (load in x, the stroke)
    kz, kx = k_rot(Iz, ARM_L), k_rot(Iy, ARM_L)
    c_lc = 2 * ZETA_LC * math.sqrt(K_LC * (M_DOSER + M_TUBE))
    ax = (math.cos(TILT), 0, math.sin(TILT))
    return f"""
<mujoco model="doser_on_recoater">
  <option timestep="2e-5" gravity="0 0 -9.81" integrator="implicitfast"/>
  <default><geom contype="0" conaffinity="0"/></default>
  <worldbody>
    <body name="carriage" pos="0 0.106 0">
      <joint name="cx" type="slide" axis="1 0 0" damping="50"/>
      <geom type="box" size="0.03 0.02 0.01" mass="0.4"/>
      <body name="arm" pos="0 0 0">
        <joint name="arm_v" type="hinge" axis="1 0 0" stiffness="{kz:.4g}" damping="{0.02 * kz / (2 * math.pi * 120):.4g}"/>
        <joint name="arm_h" type="hinge" axis="0 0 1" stiffness="{kx:.4g}" damping="{0.02 * kx / (2 * math.pi * 230):.4g}"/>
        <geom type="box" fromto="0 0 0 0 -{ARM_L} 0" size="{ARM_B / 2}" mass="{M_ARM}"/>
        <body name="shuttle" pos="0 -{ARM_L} 0">
          <joint name="sy" type="slide" axis="0 1 0" damping="5"/>
          <geom type="box" size="0.015 0.015 0.008" mass="{M_SHUTTLE}"/>
          <body name="doser" pos="0.010 0 -0.010">
            <joint name="lc" type="slide" axis="0 0 1" stiffness="{K_LC:.4g}" damping="{c_lc:.4g}"/>
            <geom type="box" size="0.015 0.015 0.015" mass="{M_DOSER}"/>
            <site name="outlet" pos="0 0 -0.012"/>
            <body name="tube" pos="0.04 0 0.02">
              <joint name="spin" type="hinge" axis="{ax[0]:.4f} {ax[1]:.4f} {ax[2]:.4f}" damping="1e-4"/>
              <geom type="cylinder" fromto="-0.045 0 -0.019 0.045 0 0.019" size="0.016" mass="{M_TUBE}"/>
            </body>
          </body>
        </body>
      </body>
    </body>
  </worldbody>
  <actuator>
    <position name="cx_servo" joint="cx" kp="4e4" kv="400"/>
    <position name="sy_servo" joint="sy" kp="2e3" kv="60"/>
    <velocity name="spin_servo" joint="spin" kv="0.05"/>
  </actuator>
  <sensor>
    <accelerometer name="acc" site="outlet"/>
    <jointpos name="lc_pos" joint="lc"/>
  </sensor>
</mujoco>"""


def trapezoid(t, t0, dist, v, a):
    """Position of a trapezoidal move starting at t0."""
    ta = v / a
    if dist < v * ta:
        ta = math.sqrt(dist / a)
        v = a * ta
    tc = (dist - v * ta) / v
    s = t - t0
    if s <= 0:
        return 0.0
    if s < ta:
        return 0.5 * a * s * s
    if s < ta + tc:
        return 0.5 * a * ta * ta + v * (s - ta)
    if s < 2 * ta + tc:
        r = 2 * ta + tc - s
        return dist - 0.5 * a * r * r
    return dist


def simulate(case):
    m = mujoco.MjModel.from_xml_string(xml())
    d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)
    dt = m.opt.timestep
    n = int(case["T"] / dt)
    jlc = m.joint("lc").qposadr[0]
    jspin = m.joint("spin").dofadr[0]
    body_doser = m.body("doser").id
    # settle under gravity first so the load cell starts at rest
    for _ in range(int(0.5 / dt)):
        mujoco.mj_step(m, d)
    lc0 = d.qpos[jlc]
    rows = []
    rpm = case["rpm"]
    w_tube = 2 * math.pi * rpm / 60.0
    f_step = rpm / 60.0 * GEAR * 200.0                  # full steps per second of the motor
    f_mesh = rpm / 60.0 * 44.0
    t_spin0, t_spin1 = case.get("spin", (None, None))
    every = max(1, int(5e-4 / dt))
    for i in range(n):
        t = i * dt
        d.ctrl[0] = trapezoid(t, case.get("x_t0", 0.0), case.get("x_dist", 0.0), case.get("x_v", 0.05), case.get("x_a", 1.0)) if case.get("x_dist") else 0.0
        d.ctrl[1] = trapezoid(t, case.get("y_t0", 0.0), case.get("y_dist", 0.0), case.get("y_v", 0.02), case.get("y_a", 0.5)) if case.get("y_dist") else 0.0
        spinning = t_spin0 is not None and t_spin0 <= t < t_spin1
        d.ctrl[2] = w_tube if spinning else 0.0
        d.qfrc_applied[:] = 0.0
        if spinning:
            tq = T_RIPPLE * math.sin(2 * math.pi * f_step * t) + T_MESH * math.sin(2 * math.pi * f_mesh * t)
            d.qfrc_applied[jspin] += tq
            # the reaction acts on the doser body about the tube axis: apply it as an equal and opposite torque
            ax = np.array([math.cos(TILT), 0, math.sin(TILT)])
            mujoco.mj_applyFT(m, d, np.zeros(3), -tq * ax, d.xpos[body_doser], body_doser, d.qfrc_applied)
        mujoco.mj_step(m, d)
        if i % every == 0:
            acc = d.sensordata[0:3].copy()
            rows.append((t, *acc, (d.qpos[jlc] - lc0) * 1e6, d.qvel[jspin]))
    A = np.array(rows)
    return A, dict(f_step=f_step, f_mesh=f_mesh)


def metrics(A, case, extra):
    t = A[:, 0]
    acc = A[:, 1:4] - np.array([0, 0, 9.81])            # remove gravity's reading
    amag = np.linalg.norm(acc, axis=1)
    lc_um = A[:, 4]
    out = dict(case=case["name"], **extra)
    w = (t > case.get("win", (0, t[-1]))[0]) & (t < case.get("win", (0, t[-1]))[1])
    out["acc_rms_g"] = float(np.sqrt(np.mean(amag[w] ** 2)) / 9.81)
    out["acc_peak_g"] = float(np.max(amag[w]) / 9.81)
    # load-cell reading: deflection x K -> equivalent mass (mg); settling after the last move ends
    mg_equiv = lc_um * 1e-6 * K_LC / 9.81 * 1e6
    out["lc_pp_mg_during"] = float(np.ptp(mg_equiv[w]))
    t_end = case.get("t_still", None)
    if t_end is not None:
        after = t > t_end
        dev = np.abs(mg_equiv[after] - np.median(mg_equiv[after][-200:]))
        bad = np.where(dev > 5.0)[0]
        out["lc_settle_s_to_5mg"] = float(t[after][bad[-1]] - t_end) if len(bad) else 0.0
    return out, mg_equiv


def main():
    os.makedirs(OUT, exist_ok=True)
    cases = [
        # the rig tube at 60 rpm (231 mg/rev) and the line tube at 120 rpm (the DEM's 133 mg/rev once steady), each
        # laying 13.1 mg/mm
        dict(name="line_60rpm", T=4.5, rpm=60, spin=(0.3, 3.25), y_t0=0.3, y_dist=0.052, y_v=0.0176, y_a=0.5,
             win=(0.5, 3.2), t_still=3.35),
        dict(name="line_120rpm", T=4.2, rpm=120, spin=(0.3, 2.95), y_t0=0.3, y_dist=0.052, y_v=0.020, y_a=0.5,
             win=(0.5, 2.85), t_still=3.0),
        dict(name="spread_50mm_s", T=4.5, rpm=0, x_t0=0.3, x_dist=0.1405, x_v=0.05, x_a=1.0, win=(0.3, 3.4),
             t_still=3.25),
    ]
    res = []
    traces = {}
    for c in cases:
        A, extra = simulate(c)
        r, mg = metrics(A, c, extra)
        res.append(r)
        traces[c["name"]] = (A, mg)
        print(json.dumps(r))
    # the doser-on-load-cell mode from the ring-down after each stop, and the lumped arm modes from k and m
    fr = {}
    for c in cases:
        A, mg = traces[c["name"]]
        t = A[:, 0]
        sel = t > c["t_still"]
        y = mg[sel] - mg[sel].mean()
        sp = np.abs(np.fft.rfft(y * np.hanning(len(y))))
        f = np.fft.rfftfreq(len(y), d=float(t[1] - t[0]))
        fr[c["name"] + "_ringdown_hz"] = float(f[1 + np.argmax(sp[1:])])
    m_tot = M_SHUTTLE + M_DOSER + M_TUBE
    fr["load_cell_analytic_hz"] = math.sqrt(K_LC / (M_DOSER + M_TUBE)) / (2 * math.pi)
    fr["arm_vertical_analytic_hz"] = math.sqrt(3 * E_AL * (ARM_B * ARM_H ** 3 / 12) / ARM_L ** 3 / (m_tot + 0.24 * M_ARM)) / (2 * math.pi)
    fr["arm_lateral_analytic_hz"] = math.sqrt(3 * E_AL * (ARM_H * ARM_B ** 3 / 12) / ARM_L ** 3 / (m_tot + 0.24 * M_ARM)) / (2 * math.pi)
    print("modes (Hz):", {k: round(v, 1) for k, v in fr.items()})
    out = dict(cases=res, modes_hz=fr, params=dict(K_LC=K_LC, ZETA_LC=ZETA_LC, arm=(ARM_L, ARM_B, ARM_H),
                                                    masses=(M_ARM, M_SHUTTLE, M_DOSER, M_TUBE),
                                                    ripple_Nm=T_RIPPLE, mesh_Nm=T_MESH))
    json.dump(out, open(os.path.join(OUT, "gantry.json"), "w"), indent=1)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 3, figsize=(12, 5.5), sharex="col")
    for k, c in enumerate(cases):
        A, mg = traces[c["name"]]
        t = A[:, 0]
        acc = np.linalg.norm(A[:, 1:4] - np.array([0, 0, 9.81]), axis=1) / 9.81
        ax[0, k].plot(t, acc, lw=0.5, color="#4C78A8")
        ax[0, k].set_title(c["name"].replace("_", " "), fontsize=10)
        ax[0, k].set_ylabel("outlet |a| (g)" if k == 0 else "")
        ax[1, k].plot(t, mg, lw=0.6, color="#F58518")
        ax[1, k].set_ylabel("load cell, mg equiv." if k == 0 else "")
        ax[1, k].set_xlabel("time (s)")
        if c.get("t_still"):
            for a_ in ax[:, k]:
                a_.axvline(c["t_still"], color="0.5", lw=0.8, ls="--")
        for a_ in ax[:, k]:
            a_.grid(alpha=0.3)
    fig.suptitle("Doser on its bridge over FT-1T3 (MuJoCo): outlet acceleration and the load cell's reading "
                 "(right: the on-carriage variant during a stroke)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "gantry.png"), dpi=140)


if __name__ == "__main__":
    main()
