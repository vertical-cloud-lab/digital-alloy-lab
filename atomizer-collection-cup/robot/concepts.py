"""Loads behind the concept table in robot/README.md: what each joint has to hold, and what each clamp gives.

    python robot/concepts.py      # writes robot/out/concepts.json

Pressures come from ../params.py (vacuum 0.010 bar abs, run +0.15 bar, relief +0.8 bar, design +1.2 bar = 1.5 x
relief). Forces in N, lengths in mm. Sources for the coefficients:
- O-ring squeeze load: Parker O-Ring Handbook (ORD 5700), compression-load curves. ../analysis/handcalcs.py uses
  25 N per cm of a 5.33 mm Shore-75 ring at 20 %; a 3.53 mm ring at 20-25 % is taken as 18 N/cm (range 12-30).
- O-ring insertion friction (radial seal): Parker ORD 5700, section 5 (F = f_c x L), f_c about 0.3-0.7 N/mm for a
  2.6-3.5 mm FKM ring at 15-20 % squeeze, dry or with a trace of PFPE grease.
- Tri-clamp and V-band axial force: F_ax = pi T / tan(theta + phi) for two half-shells (../analysis/handcalcs.py),
  theta = 20 deg (3 in tri-clamp flank), phi = atan(0.15); wing nut 3/8-16, T = M / (0.2 d) (Shigley).
- Ramp (bayonet) torque: T = F r tan(lambda + phi) + mu F r_thrust (power-screw form, Shigley ch. 8).
"""

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import params as P  # noqa: E402

OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

P_RUN = P.P_RUN_G * 0.1            # MPa
P_REL = P.P_RELIEF_G * 0.1
P_DES = P.P_DESIGN_INT * 0.1
P_VAC = (1.0 - P.P_VAC_ABS) * 0.1  # MPa pushing the pot up under full vacuum
W_POT = 4.8 * 9.81                 # loaded pot: 3.2 kg of steel, puck and liner, 1.6 kg of NAB powder (byu-vcl's
                                   # largest charge), as the hand calcs' "generous" case


def area(d):
    return math.pi / 4 * d ** 2


def sep(d):
    """Pressure force on a seal of diameter d (pushing the pot off), at run, relief and design pressure."""
    return {k: round(p * area(d), 0) for k, p in (("run", P_RUN), ("relief", P_REL), ("design", P_DES))}


def triclamp_axial(wing_torque_Nm):
    T = wing_torque_Nm / (0.2 * 9.525e-3)
    return math.pi * T / math.tan(math.radians(20.0) + math.atan(0.15))


def main():
    R = {}
    # --- the four concepts' seals
    d_tc = 90.9          # 3 in tri-clamp gasket OD (pressure acts out to the gasket's outer edge: conservative)
    d_face = 84.0        # face O-ring, 3.53 mm, mean diameter (concepts 3 and 4)
    d_rad = 80.0         # radial O-ring: the socket bore (concept 2, the recommendation)
    L_face = math.pi * d_face
    L_rad = math.pi * d_rad
    sq_face = 1.8 * L_face            # N, 18 N/cm
    ins_rad = (0.3 * L_rad, 0.7 * L_rad)

    R["weight_of_loaded_pot_N"] = round(W_POT, 0)
    R["vacuum_force_up_on_pot_N"] = {"radial d80": round(P_VAC * area(d_rad), 0), "face d84": round(P_VAC * area(d_face), 0)}

    # 1. actuated tri-clamp (B' unchanged): the hand clamp's force, which an actuator must match
    R["1_actuated_triclamp"] = dict(
        separating_N=sep(d_tc),
        hand_clamp_axial_N={"1 N m on the wing nut": round(triclamp_axial(1.0), 0),
                            "2 N m": round(triclamp_axial(2.0), 0)},
        band_tension_for_2Nm_N=round(2.0 / (0.2 * 9.525e-3), 0),
        note="A PTFE tri-clamp gasket seals by being crushed; an actuator has to give the band about 0.5-1 kN of "
             "tension, like a hand on the wing nut. A spring-closed, air-opened clamp holds when air is lost, but "
             "the cell has no compressed air (byu-vcl notes/atomizer_automation.md).")

    # 2. twist collar + radial O-ring (the recommendation). Its numbers are the final layout's, from
    # handcalcs_r.py (pins on the adapter, Ø6, a 45 deg twist that draws the spigot 7 mm through an AS568-235).
    hc = json.loads((OUT / "handcalcs_r.json").read_text())
    st, col = hc["structure_at_design_pressure"], hc["collar"]
    g, d_ = col["cases"]["greased (mu 0.15)"], col["cases"]["dry (mu 0.35)"]
    R["2_twist_collar_radial_oring"] = dict(
        separating_N=sep(d_rad), hold_N=st["load_total_N"], pin_d_mm=6.0, n_pins=3,
        pin_shear_MPa=st["pin_shear_MPa"], helix_deg=col["helix_angle_deg"], twist_deg=45.0, lift_mm=7.0,
        insertion_N=[g["insertion_force_from_helix_N"], d_["insertion_force_from_helix_N"]],
        lock_torque_Nm=[g["lock_Nm"], d_["lock_Nm"]],
        unlock_torque_vented_Nm=[g["unlock_from_notch_pot_hanging_Nm"]["vented"],
                                 d_["unlock_from_notch_pot_hanging_Nm"]["vented"]],
        cannot_open_above_bar_g=col["cannot_open_above_bar_g"],
        note="The helix draws the spigot 7 mm through the O-ring while the collar turns 45 deg, so the arm pushes "
             "only the pot's weight and turns 2.5-6.6 N m, inside the UR10e flange sensor's 10 N m range. The pins "
             "hold pressure and weight; at the end they drop 1 mm into a notch, so the collar can't be turned back "
             "with a 9 N m limit while the chamber is above about +0.3 bar (handcalcs_r.py).")

    # 3. lift yoke on a face O-ring (springs close it)
    need3 = sq_face + sep(d_face)["design"] + W_POT
    R["3_lift_yoke_face_oring"] = dict(
        separating_N=sep(d_face), oring_squeeze_N=round(sq_face, 0), needed_N=round(need3, 0),
        spring_set_N=round(1.5 * need3, 0),
        note="Springs (disc-spring stacks on two guide rods) hold the yoke up; a cam lever or an electric "
             "actuator pulls it down against them to release. The springs keep it shut when power is lost.")

    # 4. three over-center latches on a face O-ring
    need4 = sq_face + sep(d_face)["design"] + W_POT
    R["4_latches_face_oring"] = dict(
        separating_N=sep(d_face), needed_N=round(need4, 0), per_latch_N=round(need4 / 3, 0),
        note="Each latch's preload is set by its hook; over-center latches stay shut without power. One arm "
             "can't hold the pot up and flip the first latch, so the robot version needs a second arm or a "
             "pre-catch.")

    (OUT / "concepts.json").write_text(json.dumps(R, indent=1))
    print(json.dumps(R, indent=1))


if __name__ == "__main__":
    main()
