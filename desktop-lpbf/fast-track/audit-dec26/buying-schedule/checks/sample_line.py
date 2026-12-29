#!/usr/bin/env python3
"""Can the box's own pressure push the trace O2 analyzer's sample? (audit 8, last pass)

The cap plan defers the analyzer's sample pump (`budget-35k/decisions.csv` row G8: "only if the box
can't push the trace analyzer's sample ... (1-5 days)"). This estimates the sample flow from the
figures below. It reads no repo script.

Figures and where they come from:
- box pressure 5 to 10 mbar gauge: `control/README.md` ("the box runs at 0.07-0.15 psig") and row G8;
- the analyzer wants 0.1 to 1.5 psig at its inlet and 0.5 to 1.0 L/min (maker's user manual,
  Rev 4.0619, June 2018, specifications and section 5.2.7); its addendum 3 suggests 0.5 slpm
  (0.2 to 1.2 slpm);
- sample line: list line 234, PTFE tube 1/4 in. OD x 0.047 in. wall, 25 ft (the run may be shorter);
- argon at 20 C: viscosity 2.23e-5 Pa s; room pressure in Provo about 860 mbar.

Assumption (stated, not measured): the analyzer's own flow path is laminar and passes its lowest
specified flow (0.5 L/min) at its lowest specified inlet pressure (0.1 psig). If the used unit has a
flow meter with a needle valve, a filter or a pump, the real figure differs; the unit's flow meter
settles it in minutes.

Usage: python3 sample_line.py > ../out/sample-line.md
"""
import math

MU_AR = 2.23e-5            # Pa s, argon at 20 C
PSI = 68.948               # mbar per psi
ID_M = (0.250 - 2 * 0.047) * 0.0254
P_ROOM = 860e2             # Pa
M_AR, R, T = 0.039948, 8.314, 293.15


def line_drop_mbar(length_ft, flow_lpm):
    """Laminar (Hagen-Poiseuille) pressure drop of the sample line, mbar."""
    q = flow_lpm / 1000 / 60
    length = length_ft * 0.3048
    return 128 * MU_AR * length * q / (math.pi * ID_M ** 4) / 100


def reynolds(flow_lpm):
    rho = P_ROOM * M_AR / (R * T)
    q = flow_lpm / 1000 / 60
    return 4 * rho * q / (math.pi * ID_M * MU_AR)


def main():
    need_mbar = 0.1 * PSI
    r_an = need_mbar / 0.5                     # mbar per L/min, the assumption above
    print("# The trace analyzer's sample, pushed by the box alone (audit 8)\n")
    print("Made by `checks/sample_line.py`. An estimate from the maker's figures and the list's tube;")
    print("nothing was measured.\n")
    print(f"- Tube bore: {ID_M * 1000:.2f} mm. Reynolds number at 1 L/min of argon: {reynolds(1.0):.0f} (laminar).")
    print(f"- The analyzer's lowest inlet pressure: 0.1 psig = {need_mbar:.1f} mbar. The box: 5 to 10 mbar.\n")
    print("## Pressure left at the analyzer's inlet\n")
    print("| line | flow, L/min | line's drop, mbar | inlet at a 5 mbar box | inlet at a 10 mbar box | at least 6.9 mbar? |")
    print("|---|---:|---:|---:|---:|---|")
    for length in (25, 10, 5):
        for flow in (0.2, 0.5, 1.0):
            d = line_drop_mbar(length, flow)
            lo, hi = 5 - d, 10 - d
            ok = "yes at both" if lo >= need_mbar else ("only at 10 mbar" if hi >= need_mbar else "no")
            print(f"| {length} ft | {flow:.1f} | {d:.1f} | {lo:.1f} | {hi:.1f} | {ok} |")
    print("\n## Flow the box would push, on the stated assumption\n")
    print("The analyzer is taken to pass 0.5 L/min at 0.1 psig, in laminar flow "
          f"({r_an:.1f} mbar per L/min).\n")
    print("| line | flow at a 5 mbar box, L/min | flow at a 10 mbar box, L/min | sample's travel time in the line, s |")
    print("|---|---:|---:|---|")
    for length in (25, 10, 5):
        r_line = line_drop_mbar(length, 1.0)
        vol_ml = math.pi / 4 * ID_M ** 2 * length * 0.3048 * 1e6
        f_lo, f_hi = 5 / (r_an + r_line), 10 / (r_an + r_line)
        print(f"| {length} ft | {f_lo:.2f} | {f_hi:.2f} | {vol_ml / (f_hi * 1000) * 60:.0f} to {vol_ml / (f_lo * 1000) * 60:.0f} |")
    print("\nRead with the maker's figures: 0.5 to 1.0 L/min in the specifications, 0.2 to 1.2 slpm in")
    print("addendum 3. The solenoid valve in the line (G-04) is not counted: its orifice is not stated on")
    print("the list, and a 3/64 in. orifice would take about 3 mbar more at 1 L/min.")


if __name__ == "__main__":
    main()
