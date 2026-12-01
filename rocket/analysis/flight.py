"""6-DOF flight of the CAD vehicle with RocketPy (LiquidMotor with draining LOX and fuel tanks).

    python analysis/flight.py      # writes out/flight.json, img/flight_profile.png

Mass, CG and inertia come from cad/build.py (out/mass_properties.json); the engine from engine/design.py.
RocketPy computes the Barrowman centre of pressure from the nose, the fins and the body. The drag curve is an
assumed one, shaped like typical OpenRocket estimates for a slender 4-fin body; apogee is reported for
Cd x 0.8 / 1.0 / 1.2 so the assumption is visible. Launch site: Spaceport America (1401 m), ISA atmosphere,
no wind, 12 m (40 ft) launch rail at 85 deg (a 6 m rail gives only ~16 m/s off the rail at T/W 4.8).
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from rocketpy import CylindricalTank, Environment, Flight, Fluid, LiquidMotor, MassFlowRateBasedTank, Rocket

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import params as P  # noqa: E402

MACH = [0.0, 0.3, 0.6, 0.8, 0.9, 1.0, 1.1, 1.2, 1.5, 2.0, 2.5, 3.0]
CD_OFF = [0.45, 0.42, 0.42, 0.44, 0.50, 0.60, 0.62, 0.60, 0.52, 0.44, 0.38, 0.35]
BASE_DRAG_RELIEF = 0.08         # power-on: the plume fills part of the base


def build_rocket(cd_scale=1.0):
    E = P.engine_result()
    mp = json.loads((P.OUT / "mass_properties.json").read_text())
    st = mp["stations_mm"]
    T = P.TANKS
    tb = E["propellant"]["burn_time"]
    F = P.ENGINE["thrust_sl"]
    thrust = [[0.0, 0.0], [0.3, F], [tb - 0.3, F], [tb, 0.0]]
    re = E["geometry"]["re"] * 1e-3
    motor = LiquidMotor(thrust_source=thrust, dry_mass=0.001, dry_inertia=(1e-4, 1e-4, 1e-5), nozzle_radius=re,
                        center_of_dry_mass_position=0.15, nozzle_position=0.0, burn_time=tb,
                        coordinate_system_orientation="nozzle_to_combustion_chamber", reference_pressure=101325.0)
    r_in = st["R_in"] * 1e-3
    he = Fluid("He", 12.0)       # ullage helium at ~3.8 MPa and ~150-290 K
    for name, z0, z1, m, rho, a_red in (
            ("fuel", st["Z_FT0"] + st["bh_in"], st["Z_FT1"] - st["bh_in"], E["propellant"]["m_fuel"],
             T["rho_fuel"], (T["tunnel_od"] / 2e3) ** 2),
            ("lox", st["Z_LT0"] + st["bh_in"], st["Z_LT1"] - st["bh_in"], E["propellant"]["m_ox"], T["rho_lox"], 0)):
        h = (z1 - z0) * 1e-3
        geo = CylindricalTank(radius=math.sqrt(r_in ** 2 - a_red), height=h, spherical_caps=False)
        resid = m * P.ENGINE["residual_frac"] / (1 + P.ENGINE["residual_frac"])
        q_out = (m - resid) / tb
        v_tank = math.pi * (r_in ** 2 - a_red) * h
        m_gas0 = max(v_tank - m / rho, 1e-6) * he.density * 0.995
        tank = MassFlowRateBasedTank(name=f"{name} tank", geometry=geo, flux_time=tb, liquid=Fluid(name, rho), gas=he,
                                     initial_liquid_mass=m, initial_gas_mass=m_gas0, liquid_mass_flow_rate_in=0.0,
                                     gas_mass_flow_rate_in=q_out / rho * he.density, liquid_mass_flow_rate_out=q_out,
                                     gas_mass_flow_rate_out=0.0)
        motor.add_tank(tank, position=(z0 + z1) / 2e3)
    I = np.array(mp["dry_inertia_kgm2_about_cg"])
    cd_off = [[mm, c * cd_scale] for mm, c in zip(MACH, CD_OFF)]
    cd_on = [[mm, (c - BASE_DRAG_RELIEF) * cd_scale] for mm, c in zip(MACH, CD_OFF)]
    rk = Rocket(radius=st["R_out"] * 1e-3, mass=mp["dry_mass_kg"], inertia=(I[0, 0], I[1, 1], I[2, 2]),
                power_off_drag=cd_off, power_on_drag=cd_on, center_of_mass_without_motor=mp["dry_cg_mm"][2] * 1e-3,
                coordinate_system_orientation="tail_to_nose")
    rk.add_motor(motor, position=0.0)
    rk.add_nose(length=st["L_nose"] * 1e-3, kind="von karman", position=st["Z_TIP"] * 1e-3)
    Fn = P.FINS
    z_root_le = (10.0 + Fn["te_from_aft"] + Fn["root"]) * 1e-3
    rk.add_trapezoidal_fins(n=Fn["n"], root_chord=Fn["root"] * 1e-3, tip_chord=Fn["tip"] * 1e-3,
                            span=Fn["span"] * 1e-3, position=z_root_le, sweep_length=Fn["sweep"] * 1e-3)
    rk.set_rail_buttons(upper_button_position=(st["Z_LT1"] + 300) * 1e-3,
                        lower_button_position=(st["Z_IF"] + 160) * 1e-3, angular_position=90)
    rk.add_parachute("drogue", cd_s=1.5 * math.pi * 0.46 ** 2, trigger="apogee", lag=1.0)
    rk.add_parachute("main", cd_s=2.2 * math.pi * 1.52 ** 2, trigger=450.0, lag=1.0)
    return rk, motor


def environment():
    env = Environment(latitude=32.99, longitude=-106.97, elevation=1401.0)
    env.set_atmospheric_model(type="standard_atmosphere")
    return env


def main():
    env = environment()
    out = {}
    for scale in (1.0, 0.8, 1.2):
        rk, motor = build_rocket(scale)
        fl = Flight(rocket=rk, environment=env, rail_length=12.0, inclination=85.0, heading=0.0,
                    terminate_on_apogee=(scale != 1.0), max_time=900)
        out[scale] = (rk, motor, fl)
    rk, motor, fl = out[1.0]
    t = np.linspace(0, fl.apogee_time, 400)
    sm = [float(rk.stability_margin(fl.mach_number(ti), ti)) for ti in t]
    tb = motor.burn_out_time
    res = dict(
        apogee_agl_m=fl.apogee - env.elevation, apogee_time_s=fl.apogee_time,
        apogee_agl_m_cd_scale={str(k): v[2].apogee - env.elevation for k, v in out.items()},
        max_speed_ms=fl.max_speed, max_mach=fl.max_mach_number, max_mach_time_s=fl.max_mach_number_time,
        max_q_Pa=fl.max_dynamic_pressure, max_q_time_s=fl.max_dynamic_pressure_time,
        max_accel_power_on_ms2=fl.max_acceleration_power_on, max_accel_power_on_g=fl.max_acceleration_power_on / P.G0,
        max_accel_any_phase_g=fl.max_acceleration / P.G0,
        rail_exit_speed_ms=fl.out_of_rail_velocity, rail_exit_time_s=fl.out_of_rail_time,
        static_margin_liftoff_cal=float(rk.static_margin(0)), static_margin_burnout_cal=float(rk.static_margin(tb)),
        min_stability_margin_cal=float(min(sm)), burnout_time_s=tb,
        burnout_altitude_agl_m=float(fl.z(tb) - env.elevation), burnout_speed_ms=float(fl.speed(tb)),
        liftoff_mass_kg=float(rk.total_mass(0)), burnout_mass_kg=float(rk.total_mass(tb)),
        impact_velocity_ms=fl.impact_velocity, flight_time_s=fl.t_final,
        max_thrust_N=float(max(motor.thrust.y_array)),
        cg_liftoff_m=float(rk.center_of_mass(0)), cg_burnout_m=float(rk.center_of_mass(tb)),
        cp_m=float(rk.cp_position(0.3)),
    )
    ts = np.linspace(0, fl.apogee_time, 240)
    traj = dict(t=ts.tolist(), x=[float(fl.x(ti)) for ti in ts], y=[float(fl.y(ti)) for ti in ts],
                z=[float(fl.z(ti) - env.elevation) for ti in ts], mach=[float(fl.mach_number(ti)) for ti in ts],
                speed=[float(fl.speed(ti)) for ti in ts], q=[float(fl.dynamic_pressure(ti)) for ti in ts],
                e0=[float(fl.e0(ti)) for ti in ts], e1=[float(fl.e1(ti)) for ti in ts],
                e2=[float(fl.e2(ti)) for ti in ts], e3=[float(fl.e3(ti)) for ti in ts],
                stability=[float(rk.stability_margin(fl.mach_number(ti), ti)) for ti in ts])
    (P.OUT / "flight.json").write_text(json.dumps(dict(summary=res, trajectory=traj,
                                                       drag_curve=dict(mach=MACH, cd_power_off=CD_OFF)), indent=1))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    P.mpl_style()
    fig, axs = plt.subplots(1, 3, figsize=(12, 3.5))
    axs[0].plot(traj["t"], [z / 1e3 for z in traj["z"]], color=P.SERIES[0])
    axs[0].set_title(f"Altitude AGL (apogee {res['apogee_agl_m'] / 1e3:.1f} km)", loc="left")
    axs[0].set_ylabel("km")
    axs[1].plot(traj["t"], traj["mach"], color=P.SERIES[1])
    axs[1].set_title(f"Mach (max {res['max_mach']:.2f})", loc="left")
    axs[2].plot(t, sm, color=P.SERIES[2])
    axs[2].axhline(1.5, color=P.AXIS, lw=1, ls="--")
    axs[2].text(t[-1], 1.5, "1.5 cal ", ha="right", va="bottom", color=P.INK2, fontsize=8.5)
    axs[2].set_title("Stability margin", loc="left")
    axs[2].set_ylabel("calibres")
    for a in axs:
        a.set_xlabel("time (s)")
        a.axvline(tb, color=P.AXIS, lw=1, ls=":")
    fig.savefig(P.IMG / "flight_profile.png")
    plt.close(fig)
    for k, v in res.items():
        print(f"{k:28s} {v}")


if __name__ == "__main__":
    main()
