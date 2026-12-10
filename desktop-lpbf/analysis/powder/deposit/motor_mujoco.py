"""FT-1T3's hopper on its arm, shaken by its eccentric motor and carried by the Zaber stage: MuJoCo (issue #346, item 4).

What drives the DEM's hopper walls. Instead of an idealised sine, the slit's motion comes out of a rigid-body model:
  - the X-LSM150B carriage on a stiff position servo, following a trapezoidal move (40 mm/s, 1000 mm/s2: ftctl's
    config.Motion spread_speed and recoater_accel);
  - the carriage bracket and the 70 mm 6061 arm (16 x 8 mm, ft_model.py) as three springs at the arm's tip: bending in z
    (3EI/L^3 with I = 16*8^3/12), bending in x (I = 8*16^3/12) and torsion about the arm's axis (GJ/L, J = 0.229*16*8^3);
  - the hopper (0.79 mm 304 shell, 30 x 57 x 95 mm: 99 g, plus the cord clamp, the cord and the arm's tip share: 135 g
    empty) hanging from the arm's end, with 0-175 g of powder (125 cm3 at 1.40 g/cm3, Kraner 2020's apparent density);
  - the vibration motor, LJ Device QFF-130DHVZ-12290 (the io-list's 'QFF-130 class'): 12 V, 11,000 rpm +-12 % with its
    counterweight, <= 100 mA no load, 8,000 rpm +-12 % at <= 450 mA rated; counterweight sheet iron R 9.0 x 7.2 mm (a
    half disc: 7.2 g with its centre of mass 3.82 mm off the shaft, 27.5 g mm of unbalance); 29.3 g; datasheet rev A,
    2018-07-24. A DC motor model (Ke = Kt = 0.0104 V s/rad from the no-load speed, Ra 7.3 ohm from the rated point,
    1.04 mN m of friction from the no-load current) spins the counterweight on a hinge on the arm's top face, so the
    speed sags where the structure absorbs power (the Sommerfeld effect) instead of being imposed.

    python motor_mujoco.py            # writes out/powder/deposit/motor.json, motor_traj_<fill>.csv and motor.png
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dem  # noqa: E402

# ---------------------------------------------------------------- inputs ------------------------------------------
E_AL, G_AL = 69e9, 26e9
ARM_L, ARM_B, ARM_H = 0.070, 0.016, 0.008          # m: arm length (hopper end wall to the upright), width x, height z
I_Z = ARM_B * ARM_H ** 3 / 12                       # bending under z loads
I_X = ARM_H * ARM_B ** 3 / 12                       # bending under x loads
J_T = 0.229 * ARM_B * ARM_H ** 3                    # torsion, b/t = 2
K_Z = 3 * E_AL * I_Z / ARM_L ** 3
K_X = 3 * E_AL * I_X / ARM_L ** 3
K_T = G_AL * J_T / ARM_L
M_HOPPER = 0.135                                    # kg empty (shell 99 g, clamp 5.5, cord 0.5, arm tip share 6, rivets, motor bracket)
POWDER_FULL = 0.175                                 # kg
Z_ARM = 0.091                                       # m: arm axis above the powder plane (ft_model: arm z0 = bed + 95 - 8, 8 tall)
Z_SLIT = 0.002                                      # m: slit lips above the powder plane
# motor: QFF-130DHVZ-12290
V_RATED = 12.0
W_NL = 11000 * 2 * math.pi / 60
KE = V_RATED / W_NL
RA = (V_RATED - KE * 8000 * 2 * math.pi / 60) / 0.45
TAU_F = KE * 0.100
M_E, R_CW, T_CW = 7.2e-3, 9.0e-3, 7.2e-3
E_CW = 4 * R_CW / (3 * math.pi)                     # 3.82 mm
J_ROTOR = 0.5 * M_E * R_CW ** 2 + 1.0e-7            # counterweight + armature (estimate)
M_MOTOR = 0.0293
Z_MOTOR = Z_ARM + 0.004 + 0.010                     # motor axis on the arm's top face (ft_model: arm_z0 + 13)
# the 3 mm silicone cord on the bed: a one-sided line contact along its 57 mm (cylinder on a flat, F ~ pi/4 E* L delta),
# silicone ~ Shore 50A (E ~ 2.5 MPa, nu 0.49), loss factor ~0.2, friction 0.6 on the block or the powder
K_CORD = math.pi / 4 * (2.5e6 / (1 - 0.49 ** 2)) * 0.057
ZETA_CORD = 0.10
MU_CORD = 0.6
X_CORD = -0.017                                     # cord axis 17 mm behind the slit (ft_model: hx - hl/2 - 2)
# stage
V_SPREAD, A_STAGE = 0.040, 1.0                       # m/s, m/s2
X0, X1 = -0.064, 0.0765


def powder_cm_height(fill):
    """centre of mass height of the powder (m above the powder plane) for a fill fraction: V up to z 30 mm, box above."""
    zs = np.linspace(0.002, 0.095, 400)
    w = np.where(zs < 0.030, 0.0015 + (zs - 0.002) * (0.0284 - 0.0015) / 0.028, 0.0284)
    v = np.cumsum(w) * (zs[1] - zs[0])
    vf = fill * v[-1]
    k = max(2, int(np.searchsorted(v, vf)))
    return float(np.sum(zs[:k] * w[:k]) / np.sum(w[:k]))


def mjcf(fill, zeta=0.03, volts=V_RATED, k_scale=1.0):
    mp = POWDER_FULL * fill
    m = M_HOPPER + mp
    zc_shell = 0.045
    zc = (M_HOPPER * zc_shell + mp * powder_cm_height(max(fill, 1e-3))) / m
    # inertia of the hopper (+ powder) about its own centre of mass, y axis (rocking in x-z): a 30 x 95 box shell
    Iyy = M_HOPPER * (0.030 ** 2 + 0.095 ** 2) / 12 * 1.4 + mp * (0.028 ** 2 + (2 * zc) ** 2) / 12
    # damping from zeta of each spring with the hopper's mass (rotation: its inertia about the arm axis)
    I_arm = Iyy + m * (Z_ARM - zc) ** 2
    kz, kx, kt = K_Z * k_scale, K_X * k_scale, K_T * k_scale
    dz = 2 * zeta * math.sqrt(kz * m)
    dx = 2 * zeta * math.sqrt(kx * m)
    dt_ = 2 * zeta * math.sqrt(kt * I_arm)
    xml = f"""
<mujoco model="ft1t3_hopper">
  <option timestep="2e-5" gravity="0 0 -9.81" integrator="RK4"/>
  <worldbody>
    <body name="carriage" pos="0 0 {Z_ARM}">
      <joint name="stage" type="slide" axis="1 0 0" damping="200"/>
      <inertial pos="0 0 0" mass="0.40" diaginertia="1e-4 1e-4 1e-4"/>
      <body name="tip" pos="0 0 0">
        <joint name="tz" type="slide" axis="0 0 1" stiffness="{kz:.6g}" damping="{dz:.6g}"/>
        <joint name="tx" type="slide" axis="1 0 0" stiffness="{kx:.6g}" damping="{dx:.6g}"/>
        <joint name="ty" type="hinge" axis="0 1 0" stiffness="{kt:.6g}" damping="{dt_:.6g}"/>
        <inertial pos="0 0 {zc - Z_ARM:.6f}" mass="{m:.6f}" diaginertia="{Iyy:.6g} {Iyy:.6g} {Iyy:.6g}"/>
        <site name="slit" pos="0 0 {Z_SLIT - Z_ARM:.6f}"/>
        <site name="cord" pos="{X_CORD} 0 {-Z_ARM:.6f}"/>
        <body name="motor" pos="0 0 {Z_MOTOR - Z_ARM:.6f}">
          <inertial pos="0 0 0" mass="{M_MOTOR - M_E:.6f}" diaginertia="2e-6 2e-6 2e-6"/>
          <body name="rotor" pos="0 0 0">
            <joint name="rot" type="hinge" axis="0 1 0" damping="0" frictionloss="{TAU_F:.6g}"/>
            <inertial pos="{E_CW:.6f} 0 0" mass="{M_E:.6f}" diaginertia="{J_ROTOR:.6g} {J_ROTOR:.6g} {J_ROTOR:.6g}"/>
          </body>
        </body>
      </body>
    </body>
  </worldbody>
  <actuator>
    <position name="servo" joint="stage" kp="2.0e6" kv="2.0e3"/>
    <motor name="dc" joint="rot" gear="1" ctrllimited="false"/>
  </actuator>
</mujoco>
"""
    return xml, dict(m=m, zc=zc, Iyy=Iyy, I_arm=I_arm, kz=kz, kx=kx, kt=kt,
                     f_z=math.sqrt(kz / m) / 2 / math.pi, f_x=math.sqrt(kx / m) / 2 / math.pi,
                     f_t=math.sqrt(kt / I_arm) / 2 / math.pi)


def stage_profile(t, t_start=0.05):
    """position (m) of a trapezoidal move X0 -> X1 at V_SPREAD, A_STAGE, starting at t_start."""
    L = X1 - X0
    ta = V_SPREAD / A_STAGE
    tc = L / V_SPREAD - ta
    s = np.clip(t - t_start, 0, None)
    x = np.where(s < ta, 0.5 * A_STAGE * s ** 2,
                 np.where(s < ta + tc, 0.5 * A_STAGE * ta ** 2 + V_SPREAD * (s - ta),
                          L - 0.5 * A_STAGE * np.clip(2 * ta + tc - s, 0, None) ** 2))
    return X0 + np.where(s > 2 * ta + tc, L, x)


def simulate(fill, t_end=0.6, zeta=0.03, volts=V_RATED, k_scale=1.0, motor_on=0.0, stage=False, t_stage=0.05,
             record_every=5, cord=True, dz_plate=40e-6):
    import mujoco
    xml, info = mjcf(fill, zeta, volts, k_scale)
    model = mujoco.MjModel.from_xml_string(xml)
    data = mujoco.MjData(model)
    jid = {n: model.joint(n).qposadr[0] for n in ("stage", "tz", "tx", "ty", "rot")}
    vid = {n: model.joint(n).dofadr[0] for n in ("stage", "tz", "tx", "ty", "rot")}
    sid = model.site("slit").id
    cid = model.site("cord").id
    bid = model.body("tip").id
    # start: carriage at X0 (or 0 if no stage motion), the arm at its static sag; the cord then just touches the block
    data.qpos[jid["stage"]] = X0 if stage else 0.0
    data.qpos[jid["tz"]] = -info["m"] * 9.81 / info["kz"]
    mujoco.mj_forward(model, data)
    z_ref = float(data.site_xpos[cid][2])                  # cord bottom at rest = the powder plane (block top)
    c_cord = 2 * ZETA_CORD * math.sqrt(K_CORD * info["m"])
    rec = []
    n = int(t_end / model.opt.timestep)
    for i in range(n):
        t = data.time
        xs = float(stage_profile(np.array([t]), t_stage)[0]) if stage else 0.0
        data.ctrl[0] = xs
        w = data.qvel[vid["rot"]]
        V = volts if t >= motor_on else 0.0
        data.ctrl[1] = KE * (V - KE * w) / RA
        data.xfrc_applied[bid] = 0.0
        pc = data.site_xpos[cid]
        floor = z_ref - (dz_plate if (stage and abs(pc[0]) < 0.056) or (not stage) else 0.0)
        pen = floor - pc[2]
        fz = 0.0
        if cord and pen > 0:
            vel = np.zeros(6)
            mujoco.mj_objectVelocity(model, data, mujoco.mjtObj.mjOBJ_SITE, cid, vel, 0)
            fz = max(0.0, K_CORD * pen - c_cord * vel[5])
            vx = vel[3]
            fx = -MU_CORD * fz * math.tanh(vx / 1e-3)
            f = np.array([fx, 0.0, fz])
            com = data.xipos[bid]
            data.xfrc_applied[bid, :3] = f
            data.xfrc_applied[bid, 3:] = np.cross(pc - com, f)
        mujoco.mj_step(model, data)
        if i % record_every == 0:
            p = data.site_xpos[sid]
            rec.append((data.time, xs, data.qpos[jid["stage"]], p[0], p[2], data.qvel[vid["rot"]], pc[0], pc[2] - floor,
                        fz, data.qpos[jid["ty"]]))
    a = np.array(rec)
    return a, info


def steady_stats(a, t0):
    s = a[:, 0] > t0
    xr = a[s, 3] - a[s, 2]                            # slit x relative to the carriage
    zr = a[s, 4]
    w = a[s, 5]
    f = np.mean(w) / 2 / math.pi
    om = 2 * math.pi * f
    ax = 0.5 * (xr.max() - xr.min())
    az = 0.5 * (zr.max() - zr.min())
    # peak accelerations from the motion's second derivative (smoothed)
    dt = a[1, 0] - a[0, 0]
    accx = np.gradient(np.gradient(xr, dt), dt)
    accz = np.gradient(np.gradient(zr, dt), dt)
    gap = a[s, 7]
    cf = a[s, 8]
    return dict(freq_hz=f, rpm=f * 60, amp_x_um=ax * 1e6, amp_z_um=az * 1e6,
                cord_gap_max_um=float(gap.max() * 1e6), cord_gap_min_um=float(gap.min() * 1e6),
                cord_contact_fraction=float(np.mean(gap < 0)), cord_force_peak_N=float(cf.max()),
                cord_force_mean_N=float(cf.mean()),
                Gamma_x=float(np.percentile(np.abs(accx), 99) / 9.81), Gamma_z=float(np.percentile(np.abs(accz), 99) / 9.81),
                Gamma_x_sine=ax * om ** 2 / 9.81, Gamma_z_sine=az * om ** 2 / 9.81)


def main():
    out = dict(inputs=dict(K_Z=K_Z, K_X=K_X, K_T=K_T, KE=KE, RA=RA, TAU_F=TAU_F, M_E=M_E, E_CW=E_CW, J_ROTOR=J_ROTOR,
                           unbalance_g_mm=M_E * E_CW * 1e6, M_HOPPER=M_HOPPER, POWDER_FULL=POWDER_FULL))
    res = {}
    os.makedirs(dem.OUT, exist_ok=True)
    for fill in (1.0, 0.5, 0.25, 0.0):
        a, info = simulate(fill, t_end=0.6)
        st = steady_stats(a, 0.35)
        rise = a[np.argmax(a[:, 5] > 0.9 * np.mean(a[a[:, 0] > 0.35, 5])), 0]
        st.update(info, rise_90_s=float(rise))
        res[f"fill{fill:g}"] = st
        print(f"fill {fill:4.2f}: {st['rpm']:.0f} rpm ({st['freq_hz']:.1f} Hz), slit x {st['amp_x_um']:.1f} um, z "
              f"{st['amp_z_um']:.1f} um, Gamma_x {st['Gamma_x_sine']:.2f} Gamma_z {st['Gamma_z_sine']:.2f}; modes z/x/t "
              f"{info['f_z']:.0f}/{info['f_x']:.0f}/{info['f_t']:.0f} Hz; 90 % speed in {rise*1e3:.0f} ms; cord gap "
              f"{st['cord_gap_min_um']:.0f}..{st['cord_gap_max_um']:.0f} um (40 um layer), in contact "
              f"{st['cord_contact_fraction']*100:.0f} % of the time, peak {st['cord_force_peak_N']:.1f} N", flush=True)
        np.savetxt(os.path.join(dem.OUT, f"motor_traj_fill{fill:g}.csv"), a[::2, :10], delimiter=",",
                   header="t_s,x_cmd_m,x_carriage_m,x_slit_m,z_slit_m,omega_rad_s,x_cord_m,cord_gap_m,cord_force_N,theta_rad",
                   fmt="%.7e")
    out["fills"] = res
    # sensitivity: arm stiffness x0.5 / x2, damping 1 / 10 %, motor at 9 V
    sens = {}
    for tag, kw in (("k_x0.5", dict(k_scale=0.5)), ("k_x2", dict(k_scale=2.0)), ("zeta0.01", dict(zeta=0.01)),
                    ("zeta0.10", dict(zeta=0.10)), ("9V", dict(volts=9.0)), ("7.5V", dict(volts=7.5)),
                    ("6V", dict(volts=6.0)), ("no_cord_contact", dict(cord=False))):
        a, info = simulate(0.5, t_end=0.5, **kw)
        st = steady_stats(a, 0.3)
        st.update(info)
        sens[tag] = st
        print(f"half full, {tag}: {st['rpm']:.0f} rpm, x {st['amp_x_um']:.1f} um z {st['amp_z_um']:.1f} um, "
              f"Gamma_x {st['Gamma_x_sine']:.2f} Gamma_z {st['Gamma_z_sine']:.2f}, cord gap {st['cord_gap_min_um']:.0f}.."
              f"{st['cord_gap_max_um']:.0f} um", flush=True)
    out["sensitivity_half_full"] = sens
    # a full stroke with the stage moving (motor on at t 0, stage starts at 0.05 s), half full
    a, info = simulate(0.5, t_end=3.9, stage=True, t_stage=0.05, record_every=10)
    np.savetxt(os.path.join(dem.OUT, "motor_traj_stroke_fill0.5.csv"), a[::2, :10], delimiter=",",
               header="t_s,x_cmd_m,x_carriage_m,x_slit_m,z_slit_m,omega_rad_s,x_cord_m,cord_gap_m,cord_force_N,theta_rad",
               fmt="%.7e")
    lag = a[:, 2] - a[:, 1]
    out["stroke"] = dict(max_following_error_um=float(np.max(np.abs(lag)) * 1e6), t_end=3.9)
    dem.save_json("motor.json", out)
    figure(res)


def figure(res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 3, figsize=(13, 3.6))
    for fill, c in ((1.0, "#1f77b4"), (0.5, "#2ca02c"), (0.0, "#d62728")):
        a = np.loadtxt(os.path.join(dem.OUT, f"motor_traj_fill{fill:g}.csv"), delimiter=",")
        t = a[:, 0]
        axs[0].plot(t * 1e3, a[:, 5] * 60 / 2 / math.pi, color=c, label=f"{fill*100:.0f} % full")
        s = (t > 0.45) & (t < 0.47)
        axs[1].plot((a[s, 3] - a[s, 2]) * 1e6, a[s, 4] * 1e6 - np.mean(a[s, 4]) * 1e6, color=c)
        axs[2].plot((t[s] - 0.45) * 1e3, a[s, 4] * 1e6 - np.mean(a[s, 4] * 1e6), color=c)
    axs[0].set_xlabel("time from switch-on (ms)")
    axs[0].set_ylabel("motor speed (rpm)")
    axs[0].legend(frameon=False)
    axs[1].set_xlabel("slit x about the carriage (µm)")
    axs[1].set_ylabel("slit z (µm)")
    axs[1].set_aspect("equal", adjustable="datalim")
    axs[1].set_title("slit orbit, steady")
    axs[2].set_xlabel("time (ms)")
    axs[2].set_ylabel("slit z (µm)")
    for ax in axs:
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(dem.OUT, "motor.png"), dpi=150)


if __name__ == "__main__":
    main()


def dem_motion(fill=0.5, volts=V_RATED, t_end=0.6, t_stage=0.05, motor=True, path=None, dz_plate=40e-6, hopper="t3"):
    """Motion table for the DEM boundaries, in the carriage's frame: time from motor-on, stage speed, the slit's
    vibration (x, z) about its rest position, the cord's vibration in x and the cord's gap above the floor (the floor
    40 um below the cord's rest line, as over the plate). Motor off: the hopper rides the stage rigidly (zeros)."""
    a, info = simulate(fill, t_end=t_end, volts=volts if motor else 0.0, stage=True, t_stage=t_stage, record_every=2,
                       dz_plate=dz_plate)
    t = a[:, 0]
    xc = a[:, 2]                                   # carriage
    vs = np.gradient(stage_profile(t, t_stage), t)
    xs = a[:, 3] - xc
    zs = a[:, 4]
    # rest values: before the motor starts (t < 2 ms) -- the static sag
    xs0, zs0 = xs[0], zs[0]
    xcd = a[:, 6] - xc
    gap = a[:, 7]
    tab = np.c_[t, vs, xs - xs0, zs - zs0, xcd - xcd[0], gap]
    if path:
        np.savetxt(path, tab, delimiter=",", header="t_s,v_stage_m_s,x_slit_vib_m,z_slit_vib_m,x_cord_vib_m,cord_gap_m",
                   fmt="%.7e")
    return tab, info


def figure_gap(volts=(12.0, 9.0, 7.5, 6.0), fill=0.5):
    """The cord's gap over a 40 um layer at each motor voltage, half full: motor_gap.png."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(12, 3.6), gridspec_kw=dict(width_ratios=[2, 1]))
    cols = ("#d62728", "#ff7f0e", "#2ca02c", "#1f77b4")
    rows = []
    for v, c in zip(volts, cols):
        a, info = simulate(fill, t_end=0.5, volts=v, record_every=2)
        t = a[:, 0]
        s = (t > 0.45) & (t < 0.48)
        ax[0].plot((t[s] - 0.45) * 1e3, a[s, 7] * 1e6, color=c, label=f"{v:g} V")
        st = steady_stats(a, 0.3)
        rows.append((v, st["freq_hz"], st["cord_gap_min_um"], st["cord_gap_max_um"], st["Gamma_z"]))
    ax[0].axhline(40, color="0.4", ls="--", lw=1)
    ax[0].axhline(0, color="k", lw=0.8)
    ax[0].text(0.3, 44, "40 µm layer (cord at rest)", fontsize=8, color="0.3")
    ax[0].text(0.3, -18, "below 0: the cord presses into the bed", fontsize=8)
    ax[0].set_xlabel("time (ms), steady running, half full")
    ax[0].set_ylabel("cord's lowest point above the plate (µm)")
    ax[0].legend(frameon=False, ncol=4, fontsize=8, loc="upper right")
    v_, f_, lo, hi, gz = map(np.array, zip(*rows))
    ax[1].fill_between(v_, lo, hi, color="0.85", label="gap range")
    ax[1].plot(v_, lo, "o-", color="#d62728", label="lowest")
    ax[1].plot(v_, hi, "o-", color="#1f77b4", label="highest")
    ax[1].axhline(40, color="0.4", ls="--", lw=1)
    ax[1].axhline(0, color="k", lw=0.8)
    for vv, ff in zip(v_, f_):
        ax[1].annotate(f"{ff:.0f} Hz", (vv, hi[list(v_).index(vv)]), textcoords="offset points", xytext=(0, 6),
                       ha="center", fontsize=7)
    ax[1].set_xlabel("motor voltage (V)")
    ax[1].set_ylabel("cord gap (µm)")
    ax[1].legend(frameon=False, fontsize=8)
    for a_ in ax:
        a_.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(dem.OUT, "motor_gap.png"), dpi=150)
    return rows
