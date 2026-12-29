"""FT-1 safety audit (Dec 26), check 10: does the after-build air vent move any air?

The design ends a build with "argon off, trace cell isolated, air in slowly through the inlet filter at ~10 L/min until
the percent sensor reads >= 19.5 %" (control/README.md section 1.1; ftctl/supervisor.py, state VENT). As drawn on PR 506
(wiring/GAS.md, the line order), the vent valve G-03 is a tee on the feed line after the flowmeter, open to the room
through a sintered filter, and the box's only other opening is the exhaust: HEPA, then a check valve that cracks at
0.1 psi (6.9 mbar). No fan, pump or air supply is on the vent, and no duct pulls on the exhaust. So with the argon off
there is no pressure difference across the box. This script puts numbers on what is left:

  1. diffusion of air up the vent branch;
  2. air drawn in as the box cools from the 60 C at which the vent starts;
  3. for comparison, what a real 10 L/min would do;
  4. (added Dec 29) whether argon's own weight could drive a flow: the head it makes over the box's height,
     against the exhaust check valve's cracking pressure.

    python vent.py        # prints, and writes out/vent.md
"""
from __future__ import annotations

import math
from pathlib import Path

V_BOX_L = 23.5                 # free gas volume of the box (the design's figure, P-08b scenario 2)
D_AR_AIR = 0.19e-4             # m2/s, argon-air binary diffusion at about 300 K and 0.85 bar (0.16e-4 at 1 atm, scaled)
TUBE_ID = 4.6e-3               # 1/4 in. tube, 0.035 in. wall
TUBE_L = 0.5                   # m, G-03's tee to the box: a short guess; longer is slower
T_START, T_END = 333.15, 293.15
C_AIR = 20.9
P_ROOM, R_GAS = 85.7e3, 8.314     # Pa (Provo), J/mol/K
M_AR, M_AIR = 39.95e-3, 28.97e-3  # kg/mol
H_BOX = 0.2265                    # m, the box's inside height (floor to the lid's underside, the CAD)
CRACK_MBAR = 6.9                  # the exhaust check valve, 0.1 psi


def main() -> None:
    a = math.pi * TUBE_ID ** 2 / 4.0
    diff_lpm = D_AR_AIR * a / TUBE_L * 1000.0 * 60.0            # L/min of air against a full concentration difference
    drawn = V_BOX_L * (1.0 - T_END / T_START)                   # L of air drawn in by cooling at constant pressure
    o2_after_cooling = C_AIR * drawn / V_BOX_L
    # a real, well-mixed 10 L/min: time to 19.5 %, from a box at 0.1 % O2
    q = 10.0
    t_mixed = V_BOX_L / q * math.log((C_AIR - 0.1) / (C_AIR - 19.5))
    hours_by_diffusion = V_BOX_L * math.log((C_AIR - 0.1) / (C_AIR - 19.5)) / diff_lpm / 60.0
    d_rho = P_ROOM * (M_AR - M_AIR) / (R_GAS * T_END)           # kg/m3, argon against air at room conditions
    head_mbar = d_rho * 9.81 * H_BOX / 100.0
    md = [
        "| What moves air into the box during the vent, as drawn | Value |", "|---|---|",
        f"| Diffusion up the vent branch ({TUBE_ID * 1e3:.1f} mm bore, {TUBE_L:g} m) | {diff_lpm * 1000:.3f} mL/min, against the 10,000 mL/min assumed |",
        f"| Time for diffusion alone to bring the box to 19.5 % | about {hours_by_diffusion:,.0f} hours |",
        f"| Air drawn in as the box cools from 60 to 20 °C | {drawn:.1f} L of the box's {V_BOX_L} L, which leaves the box at about {o2_after_cooling:.1f} % O₂ |",
        f"| Argon's weight over the box's {H_BOX * 1e3:.0f} mm height (argon {d_rho:.2f} kg/m³ heavier than air here) | {head_mbar:.4f} mbar, against the exhaust check valve's {CRACK_MBAR} mbar: {CRACK_MBAR / head_mbar:,.0f} times too little to open it |",
        f"| A real, well-mixed 10 L/min, for comparison | 19.5 % after {t_mixed:.1f} min (the design's 19 min allows a factor of 3 for poor mixing) |",
    ]
    out = Path(__file__).with_name("out")
    out.mkdir(exist_ok=True)
    (out / "vent.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
