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


def dem_motion(fill=0.5, volts=V_RATED, t_end=0.6, t_stage=0.05, motor=True, path=None, dz_plate=40e-6, hopper="t3",
               pos="mid", model="3d", t_off=None):
    """The DEM's boundary motion. model '3d' (default since 15:10 UTC): the arm as drawn, at one place along the slit;
    'planar': the first-pass model (a 70 mm arm, the hopper on its tip)."""
    if model == "3d":
        tab, info = dem_motion3d(fill=fill, volts=volts, t_end=t_end, t_stage=t_stage, motor=motor, dz_plate=dz_plate,
                                 hopper=hopper, pos=pos, t_off=t_off)
        if path:
            np.savetxt(path, tab, delimiter=",", header="t_s,v_stage_m_s,x_slit_vib_m,z_slit_vib_m,x_cord_vib_m,cord_gap_m",
                       fmt="%.7e")
        return tab, info
    return dem_motion_planar(fill, volts, t_end, t_stage, motor, path, dz_plate)


def dem_motion_planar(fill=0.5, volts=V_RATED, t_end=0.6, t_stage=0.05, motor=True, path=None, dz_plate=40e-6):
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


# ------------------------------------------------------- 3D model (v2) ---------------------------------------------
# The arm as drawn (ft_model: a 16 x 8 mm bar from the carriage bracket's upright at y 92 to the hopper's +y end wall),
# so 55 mm for the T3 (end wall at y 37) and 69 mm for the Ø40 (y 23), with the hopper hanging off its tip: the T3's
# centre is 28.5 mm beyond the tip, so the arm's bending slope rolls the hopper and the far end of the slit moves more
# than the near end. The arm is three rigid segments joined by hinge springs at their mid-lengths (k = EI/l each: tip
# compliance within 3 % of the cantilever's L^3/3EI), bending in z and in x, plus torsion GJ/L about its axis. The motor
# sits on the arm's top face 4-26 mm from the tip (ft_model: the cylinder at y = end wall + 4, 22 long), spinning about y.
# The cord's contact with the bed is three line segments (near, middle and far thirds), each a third of K_CORD.
GEOM = {
    "t3": dict(arm_l=0.055, hop_len=0.057, hop_x=0.030, hop_h=0.095, m_shell=0.135, powder_full=0.175,
               z_arm=0.091, z_slit=0.001, x_cord=-0.017, cord_len=0.057),
    "d40": dict(arm_l=0.069, hop_len=0.046, hop_x=0.020, hop_h=0.035, m_shell=0.045, powder_full=0.042,
                z_arm=0.031, z_slit=0.002, x_cord=-0.012, cord_len=0.046),
}
POS = ("near", "mid", "far")


def mjcf3d(fill, hopper="t3", zeta=0.03, k_scale=1.0):
    g = GEOM[hopper]
    L, ell = g["arm_l"], g["arm_l"] / 3
    mp = g["powder_full"] * fill
    m = g["m_shell"] + mp
    zc = (g["m_shell"] * 0.45 * g["hop_h"] + mp * (powder_cm_height(max(fill, 1e-3)) if hopper == "t3"
                                                    else 0.002 + 0.5 * fill * (g["hop_h"] - 0.004))) / m
    a, b, h = g["hop_x"], g["hop_len"], g["hop_h"]
    Ixx = m * (b ** 2 + h ** 2) / 12 * 1.2
    Iyy = m * (a ** 2 + h ** 2) / 12 * 1.2
    Izz = m * (a ** 2 + b ** 2) / 12 * 1.2
    EIz, EIx, GJ = E_AL * I_Z * k_scale, E_AL * I_X * k_scale, G_AL * J_T * k_scale
    kbz, kbx, kt = EIz / ell, EIx / ell, GJ / L
    m_arm = 0.016 * 0.008 * L * 2700
    # damping: zeta at each spring with the hopper's mass at the tip (bending) or its inertia (torsion)
    keq_z = 3 * EIz / L ** 3
    keq_x = 3 * EIx / L ** 3
    dz_rot = 2 * zeta * math.sqrt(keq_z * m) * L ** 2 / 3          # rotational damping giving ~zeta on the tip mode
    dx_rot = 2 * zeta * math.sqrt(keq_x * m) * L ** 2 / 3
    I_t = Iyy + m * (g["z_arm"] - zc) ** 2
    dt_ = 2 * zeta * math.sqrt(kt * I_t)
    zrel = zc - g["z_arm"]
    yc = -b / 2
    sites = "\n".join(
        f'          <site name="slit_{p}" pos="0 {yy:.5f} {g["z_slit"] - g["z_arm"]:.5f}"/>\n'
        f'          <site name="cord_{p}" pos="{g["x_cord"]} {yy:.5f} {-g["z_arm"]:.5f}"/>'
        for p, yy in zip(POS, (-0.001, -b / 2, -b + 0.001)))
    seg = f'<inertial pos="0 {-ell / 2:.5f} 0" mass="{m_arm / 3:.5f}" diaginertia="1e-6 1e-6 1e-6"/>'
    xml = f"""
<mujoco model="ft1_hopper_3d">
  <option timestep="2e-5" gravity="0 0 -9.81" integrator="RK4"/>
  <worldbody>
    <body name="carriage" pos="0 0 {g['z_arm']}">
      <joint name="stage" type="slide" axis="1 0 0" damping="200"/>
      <inertial pos="0 0 0" mass="0.40" diaginertia="1e-4 1e-4 1e-4"/>
      <body name="s1" pos="0 {-ell / 2:.5f} 0">
        <joint name="tors" armature="1e-6" type="hinge" axis="0 1 0" stiffness="{kt:.6g}" damping="{dt_:.6g}"/>
        <joint name="bz1" armature="1e-6" type="hinge" axis="1 0 0" stiffness="{kbz:.6g}" damping="{dz_rot:.6g}"/>
        <joint name="bx1" armature="1e-6" type="hinge" axis="0 0 1" stiffness="{kbx:.6g}" damping="{dx_rot:.6g}"/>
        {seg}
        <body name="s2" pos="0 {-ell:.5f} 0">
          <joint name="bz2" armature="1e-6" type="hinge" axis="1 0 0" stiffness="{kbz:.6g}" damping="{dz_rot:.6g}"/>
          <joint name="bx2" armature="1e-6" type="hinge" axis="0 0 1" stiffness="{kbx:.6g}" damping="{dx_rot:.6g}"/>
          {seg}
          <body name="s3" pos="0 {-ell:.5f} 0">
            <joint name="bz3" armature="1e-6" type="hinge" axis="1 0 0" stiffness="{kbz:.6g}" damping="{dz_rot:.6g}"/>
            <joint name="bx3" armature="1e-6" type="hinge" axis="0 0 1" stiffness="{kbx:.6g}" damping="{dx_rot:.6g}"/>
            {seg}
            <body name="motor" pos="0 {ell / 2 - 0.004 - 0.011:.5f} {Z_MOTOR - Z_ARM:.5f}">
              <inertial pos="0 0 0" mass="{M_MOTOR - M_E:.6f}" diaginertia="2e-6 2e-6 2e-6"/>
              <body name="rotor" pos="0 0 0">
                <joint name="rot" type="hinge" axis="0 1 0" damping="0" frictionloss="{TAU_F:.6g}"/>
                <inertial pos="{E_CW:.6f} 0 0" mass="{M_E:.6f}" diaginertia="{J_ROTOR:.6g} {J_ROTOR:.6g} {J_ROTOR:.6g}"/>
              </body>
            </body>
            <body name="hopper" pos="0 {-ell / 2:.5f} 0">
              <inertial pos="0 {yc:.5f} {zrel:.5f}" mass="{m:.6f}" diaginertia="{Ixx:.6g} {Iyy:.6g} {Izz:.6g}"/>
{sites}
            </body>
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
    info = dict(hopper=hopper, m=m, zc=zc, arm_l=L, kbz=kbz, kbx=kbx, kt=kt, keq_z=keq_z, keq_x=keq_x)
    return xml, info


def simulate3d(fill, hopper="t3", t_end=0.6, zeta=0.03, volts=V_RATED, k_scale=1.0, stage=False, t_stage=0.05,
               record_every=5, cord=True, dz_plate=40e-6, t_off=None, brake=True):
    """Columns: t, x_cmd, x_carriage, then for near/mid/far: slit x, slit z, cord x, cord gap, cord force; rotor speed.
    t_off: from then on the driver brakes the motor (shorts it, as an H-bridge's brake mode or a changeover relay's
    NC contact does), or with brake=False opens the circuit and lets it coast down on its own friction."""
    import mujoco
    g = GEOM[hopper]
    xml, info = mjcf3d(fill, hopper, zeta, k_scale)
    model = mujoco.MjModel.from_xml_string(xml)
    data = mujoco.MjData(model)
    jst = model.joint("stage").qposadr[0]
    vrot = model.joint("rot").dofadr[0]
    sid = {p: model.site(f"slit_{p}").id for p in POS}
    cid = {p: model.site(f"cord_{p}").id for p in POS}
    hid = model.body("hopper").id
    data.qpos[jst] = X0 if stage else 0.0
    # settle under gravity with the motor off and no cord contact, then take the cord's rest line as the powder plane
    for _ in range(int(0.15 / model.opt.timestep)):
        data.ctrl[0] = data.qpos[jst]
        mujoco.mj_step(model, data)
    data.qvel[:] = 0.0
    mujoco.mj_forward(model, data)
    z_ref = {p: float(data.site_xpos[cid[p]][2]) for p in POS}
    t0 = data.time
    kc = K_CORD * g["cord_len"] / 0.057 / 3
    cc = 2 * ZETA_CORD * math.sqrt(kc * info["m"] / 3)
    n = int(t_end / model.opt.timestep)
    rec = []
    for i in range(n):
        t = data.time - t0
        xs = float(stage_profile(np.array([t]), t_stage)[0]) if stage else 0.0
        data.ctrl[0] = xs
        w = data.qvel[vrot]
        on = t_off is None or t < t_off
        V = volts if on else 0.0
        data.ctrl[1] = KE * (V - KE * w) / RA if (on or brake) else 0.0
        data.xfrc_applied[hid] = 0.0
        forces = {}
        gaps = {}
        for p in POS:
            pc = data.site_xpos[cid[p]]
            floor = z_ref[p] - (dz_plate if (not stage) or abs(pc[0]) < 0.056 else 0.0)
            pen = floor - pc[2]
            gaps[p] = -pen
            fz = 0.0
            if cord and pen > 0:
                vel = np.zeros(6)
                mujoco.mj_objectVelocity(model, data, mujoco.mjtObj.mjOBJ_SITE, cid[p], vel, 0)
                fz = max(0.0, kc * pen - cc * vel[5])
                fx = -MU_CORD * fz * math.tanh(vel[3] / 1e-3)
                f = np.array([fx, 0.0, fz])
                com = data.xipos[hid]
                data.xfrc_applied[hid, :3] += f
                data.xfrc_applied[hid, 3:] += np.cross(pc - com, f)
            forces[p] = fz
        mujoco.mj_step(model, data)
        if i % record_every == 0:
            row = [t, xs, data.qpos[jst]]
            for p in POS:
                s_ = data.site_xpos[sid[p]]
                c_ = data.site_xpos[cid[p]]
                row += [s_[0], s_[2], c_[0], gaps[p], forces[p]]
            row.append(data.qvel[vrot])
            rec.append(row)
    return np.array(rec), info


def steady3d(a, t0=0.3):
    s = a[:, 0] > t0
    w = a[s, -1]
    out = dict(freq_hz=float(np.mean(w) / 2 / math.pi))
    om = 2 * math.pi * out["freq_hz"]
    for k, p in enumerate(POS):
        c = 3 + 5 * k
        xr = a[s, c] - a[s, 2]
        zr = a[s, c + 1]
        gap = a[s, c + 3]
        out[p] = dict(amp_x_um=float(0.5 * np.ptp(xr) * 1e6), amp_z_um=float(0.5 * np.ptp(zr) * 1e6),
                      Gamma_z=float(0.5 * np.ptp(zr) * om ** 2 / 9.81), Gamma_x=float(0.5 * np.ptp(xr) * om ** 2 / 9.81),
                      cord_gap_min_um=float(gap.min() * 1e6), cord_gap_max_um=float(gap.max() * 1e6),
                      cord_contact_fraction=float(np.mean(gap < 0)), cord_force_peak_N=float(a[s, c + 4].max()))
    return out


def modes3d(fill, hopper="t3"):
    """Natural frequencies of the structure (motor locked) from MuJoCo's linearisation."""
    import mujoco
    xml, info = mjcf3d(fill, hopper)
    model = mujoco.MjModel.from_xml_string(xml)
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    nv = model.nv
    M = np.zeros((nv, nv))
    mujoco.mj_fullM(model, data, M)
    # stiffness: the joints' springs (diagonal in joint space); drop the stage and the rotor
    K = np.diag([model.jnt_stiffness[j] for j in range(model.njnt)])
    keep = [model.jnt_dofadr[j] for j in range(model.njnt) if model.joint(j).name not in ("stage", "rot")]
    Mk, Kk = M[np.ix_(keep, keep)], K[np.ix_(keep, keep)]
    ev = np.linalg.eigvals(np.linalg.solve(Mk, Kk))
    return sorted(float(np.sqrt(max(e.real, 0)) / 2 / math.pi) for e in ev)


def dem_motion3d(fill=0.5, volts=V_RATED, t_end=0.6, t_stage=0.05, motor=True, dz_plate=40e-6, hopper="t3", pos="mid",
                 t_off=None):
    """dem_motion's table from the 3D model at one place along the slit (near / mid / far from the arm). t_off: the
    driver brakes the motor from then on (simulate3d)."""
    a, info = simulate3d(fill, hopper, t_end=t_end, volts=volts if motor else 0.0, stage=True, t_stage=t_stage,
                         record_every=2, dz_plate=dz_plate, t_off=t_off)
    k = 3 + 5 * POS.index(pos)
    t = a[:, 0]
    xc = a[:, 2]
    vs = np.gradient(stage_profile(t, t_stage), t)
    xs = a[:, k] - xc
    zs = a[:, k + 1]
    xcd = a[:, k + 2] - xc
    gap = a[:, k + 3]
    tab = np.c_[t, vs, xs - xs[0], zs - zs[0], xcd - xcd[0], gap]
    return tab, info


def main3d():
    """motor3d.json and motor3d.png: fills, voltages, stiffness and damping, both hoppers; near / mid / far."""
    out = dict(geom=GEOM, modes={}, cases={})
    for hop in ("t3", "d40"):
        for fill in (1.0, 0.5, 0.25, 0.0):
            out["modes"][f"{hop}_fill{fill:g}"] = modes3d(fill, hop)[:4]
    runs = [("t3", f, 12.0, 1.0, 0.03) for f in (1.0, 0.5, 0.25, 0.0)]
    runs += [("t3", 0.5, v, 1.0, 0.03) for v in (9.0, 7.5, 6.0)]
    runs += [("t3", 1.0, v, 1.0, 0.03) for v in (7.5, 6.0)]
    runs += [("t3", 0.5, 12.0, k, 0.03) for k in (0.5, 2.0)]
    runs += [("t3", 0.5, 12.0, 1.0, z) for z in (0.01, 0.10)]
    runs += [("d40", f, v, 1.0, 0.03) for f in (1.0, 0.5, 0.0) for v in (12.0, 7.5)]
    for hop, fill, v, k, z in runs:
        a, info = simulate3d(fill, hop, t_end=0.5, volts=v, k_scale=k, zeta=z)
        key = f"{hop}_fill{fill:g}_{v:g}V" + (f"_k{k:g}" if k != 1.0 else "") + (f"_z{z:g}" if z != 0.03 else "")
        out["cases"][key] = dict(steady3d(a), fill=fill, volts=v, k_scale=k, zeta=z, hopper=hop)
        print(key, round(out["cases"][key]["freq_hz"], 1),
              {p: (round(out["cases"][key][p]["cord_gap_min_um"]), round(out["cases"][key][p]["cord_gap_max_um"]))
               for p in POS}, flush=True)
    dem.save_json("motor3d.json", out)
    figure3d(out)
    return out


def figure3d(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(15, 3.8))
    cols = dict(near="#1f77b4", mid="#2ca02c", far="#d62728")
    volts = (6.0, 7.5, 9.0, 12.0)
    for p in POS:
        lo = [out["cases"][f"t3_fill0.5_{v:g}V"][p]["cord_gap_min_um"] for v in volts]
        hi = [out["cases"][f"t3_fill0.5_{v:g}V"][p]["cord_gap_max_um"] for v in volts]
        ax[0].fill_between(volts, lo, hi, color=cols[p], alpha=0.25)
        ax[0].plot(volts, lo, "o-", color=cols[p], label=f"{p} end" if p != "mid" else "middle")
        ax[0].plot(volts, hi, "o-", color=cols[p])
    ax[0].axhline(40, color="0.4", ls="--", lw=1)
    ax[0].axhline(0, color="k", lw=0.8)
    ax[0].set_xlabel("motor voltage (V)")
    ax[0].set_ylabel("cord gap over a 40 µm layer (µm)")
    ax[0].set_title("T3, half full: range of the cord's gap")
    ax[0].legend(frameon=False, fontsize=8)
    fills = (0.0, 0.25, 0.5, 1.0)
    for p in POS:
        ax[1].plot([f * 100 for f in fills], [out["cases"][f"t3_fill{f:g}_12V"][p]["cord_gap_min_um"] for f in fills],
                   "o-", color=cols[p], label=f"{p}: lowest")
        ax[1].plot([f * 100 for f in fills], [out["cases"][f"t3_fill{f:g}_12V"][p]["cord_gap_max_um"] for f in fills],
                   "s--", color=cols[p], label=f"{p}: highest")
    ax[1].axhline(40, color="0.4", ls="--", lw=1)
    ax[1].axhline(0, color="k", lw=0.8)
    ax[1].set_xlabel("hopper fill (%)")
    ax[1].set_ylabel("cord gap (µm)")
    ax[1].set_title("T3 at 12 V, as it empties")
    ax[1].legend(frameon=False, fontsize=7, ncol=2)
    a, info = simulate3d(0.5, "t3", t_end=0.5, volts=12.0, record_every=1)
    t = a[:, 0]
    s = (t > 0.45) & (t < 0.47)
    for k, p in enumerate(POS):
        ax[2].plot((t[s] - 0.45) * 1e3, a[s, 3 + 5 * k + 3] * 1e6, color=cols[p], label=p)
    ax[2].axhline(40, color="0.4", ls="--", lw=1)
    ax[2].axhline(0, color="k", lw=0.8)
    ax[2].set_xlabel("time (ms), 12 V, half full")
    ax[2].set_ylabel("cord gap (µm)")
    ax[2].legend(frameon=False, fontsize=8)
    for a_ in ax:
        a_.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(dem.OUT, "motor3d.png"), dpi=140)


def stop_transient(t_off=0.3, t_end=1.0, fill=0.5):
    """motor_stop.json: the T3 at 12 V, half full, the driver switching off at t_off, braking the motor or letting it
    coast. Rotor speed, the slit's vertical swing (peak to peak over 10 ms) and its peak vertical acceleration (g)."""
    out = dict(t_off=t_off, fill=fill, volts=12.0)
    for brake in (True, False):
        a, info = simulate3d(fill, "t3", t_end=t_end, volts=12.0, stage=True, t_stage=0.05, record_every=2, t_off=t_off,
                             brake=brake)
        t, w = a[:, 0], a[:, -1]
        rows = []
        for tt in np.arange(t_off, t_end - 1e-9, 0.01):
            win = (t > tt - 0.01) & (t <= tt + 1e-9)
            row = dict(t=round(float(tt), 3), rpm=float(w[np.searchsorted(t, tt)] * 60 / 2 / math.pi))
            for i, p in enumerate(POS):
                z = a[win, 3 + 5 * i + 1]
                acc = np.gradient(np.gradient(z, t[win]), t[win])
                row[f"z_pp_um_{p}"] = float(1e6 * (z.max() - z.min()))
                row[f"gz_{p}"] = float(np.abs(acc).max() / 9.81)
            rows.append(row)
        quiet = [r["t"] for r in rows if r["gz_far"] < 1.0]
        out["brake" if brake else "coast"] = dict(rows=rows, under_1g_far_after_s=(quiet[0] - t_off) if quiet else None,
                                                  stopped_after_s=next((r["t"] - t_off for r in rows if abs(r["rpm"]) < 100), None),
                                                  peak_z_pp_um_far=max(r["z_pp_um_far"] for r in rows),
                                                  peak_gz_far=max(r["gz_far"] for r in rows))
    with open(os.path.join(dem.OUT, "motor_stop.json"), "w") as f:
        json.dump(out, f, indent=1)
    return out


if __name__ == "__main__":
    import sys
    what = sys.argv[1] if len(sys.argv) > 1 else "3d"
    if what == "planar":
        main()
    elif what == "3d":
        main3d()
    elif what == "stop":
        r = stop_transient()
        for k in ("brake", "coast"):
            print(k, {kk: v for kk, v in r[k].items() if kk != "rows"})
