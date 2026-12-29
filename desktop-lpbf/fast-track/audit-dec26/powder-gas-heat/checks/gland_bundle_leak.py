"""G-10: leak past the well block's lead bundle in the back wall's one-hole M20 gland (retry, Dec 29).

What is drawn (PR 294 499a3a4):
  cad/vendor/motion-powder/mp_leads.py:11, 19-21: 8 x M16878/4 type E 18 AWG (PTFE, Ø1.88) "from the splices to
    the back wall's M20 gland", laid "as a ring of eight wires round the thermocouple, at 2.75 mm"; the block TC's
    TT-K-24 duplex lead runs in the middle; "the M20 gland holds the bundle at the wall".
  bom-full/lines/electrical.csv:57: HUMMEL HSK-K M20, clamping 6-12 mm (substitute Bimed BM-ENX-22-W), one hole.
The pass mark (PR 506 2837a3a wiring/GAS.md:23, 228-236): a leak of at most 0.1 L/min at +10 mbar.

The gland's insert squeezes the outside of the bundle. However hard it squeezes, the gaps between round wires
that touch each other stay open along the insert's length. This counts only those gaps, for the tightest pack
there can be (every wire touching its neighbors, the insert filling every outer cusp), so it is a lower bound:
real gaps are larger (the oval TC lead, wires not seated), and flow goes as the fourth power of a gap's size.

Each gap is the curvilinear triangle between three touching wires. Laminar flow, Darcy friction factor C/Re:
C = 64 (as for a round pipe, the low end) to 26 (the three-cusp duct's value in Shah and London's tables, the
high end; my recollection of the table, so it is used only as the upper bound).
"""
import math

D_WIRE = 1.88e-3        # m, M16878/4 type E 18 AWG over the PTFE (mp_leads.py:11)
MU_AR = 2.27e-5         # Pa s, argon at 25 C
DP = 1000.0             # Pa, +10 mbar, where the pass mark is set
PASS_LPM = 0.1          # L/min at +10 mbar (GAS.md:23)
RHO_AR = 86600 * 0.039948 / (8.314 * 298.15)   # kg/m3 at Provo (86.6 kPa with the box at +10 mbar)


def gap_geometry(d):
    area = (math.sqrt(3) / 4 - math.pi / 8) * d * d        # between three touching circles
    perim = math.pi * d / 2                                 # three 60-degree arcs of radius d/2
    return area, perim, 4 * area / perim


def gap_flow(d, length, c_darcy):
    area, _, dh = gap_geometry(d)
    v = 2 * dh * dh * DP / (c_darcy * MU_AR * length)        # mean velocity, laminar
    return area * v, v, dh


def main():
    area, perim, dh = gap_geometry(D_WIRE)
    print("One gap between three touching wires: area %.3f mm2, hydraulic diameter %.3f mm" % (area * 1e6, dh * 1e3))
    # A ring of 8 wires round a small lead, squeezed into a compact pack, has 6-9 such inner gaps.
    print("\nLeak at +10 mbar, L/min (pass mark %.1f):" % PASS_LPM)
    print("%-24s %-10s %-10s %-10s" % ("insert length, gaps", "C = 64", "C = 26", "Re (C=26)"))
    for length in (0.010, 0.015):
        for n in (6, 9):
            q64, _, _ = gap_flow(D_WIRE, length, 64.0)
            q26, v26, _ = gap_flow(D_WIRE, length, 26.0)
            re = RHO_AR * v26 * dh / MU_AR
            print("%-24s %-10.2f %-10.2f %-10.0f" % ("%2.0f mm, %d gaps" % (length * 1e3, n),
                                                    n * q64 * 6e4, n * q26 * 6e4, re))
    # What one round gap would have to be to pass the whole pass mark by itself.
    for length in (0.010, 0.015):
        q = PASS_LPM / 6e4
        d_eq = (128 * MU_AR * length * q / (math.pi * DP)) ** 0.25
        print("A single round channel %2.0f mm long passes the whole 0.1 L/min at Ø%.2f mm"
              % (length * 1e3, d_eq * 1e3))
    # At the box's own dwell pressure the leak is smaller (laminar: in proportion to the pressure).
    q_lo = 6 * gap_flow(D_WIRE, 0.015, 64.0)[0] * 6e4
    q_hi = 9 * gap_flow(D_WIRE, 0.010, 26.0)[0] * 6e4
    for p_mbar in (2.0, 7.0):
        print("At +%.0f mbar dwell: %.2f-%.2f L/min, against the 2 L/min dwell flow"
              % (p_mbar, q_lo * p_mbar / 10, q_hi * p_mbar / 10))


if __name__ == "__main__":
    main()
