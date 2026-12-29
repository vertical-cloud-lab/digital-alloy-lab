"""The lid leak test (README, arrival check 6): is the open water tube "its own relief"?

Own check, written in the seventh pass. Question: once the tube's water is blown out at about 70 mbar, how much gas
can the tube pass, against what the supply can deliver if the needle valve is opened wide by mistake with 30 psig
behind it? If the supply outruns the tube, the box keeps rising.

Formulas, all standard, none read from a maker's sheet here:
- tube: Darcy-Weisbach with the Blasius friction factor (or 64/Re when laminar), plus 1.5 velocity heads for the
  entry and the exit; gas taken as incompressible at the mean pressure (the drop is under 10 % of absolute);
- valve: the choked-flow form of the gas sizing equation used in valve makers' catalogs,
  q[std L/min] = 0.471 * N2 * Cv * p1[bar abs] * sqrt(1 / (Gg * T1[K])), N2 = 6950 (from memory; it gives the
  usual "about 400 std L/min of air per unit Cv at 2 bar abs" to within a few percent);
- box: free volume taken as the empty enclosure, 406 x 305 x 203 mm.
"""
import math

P_AMB = 85.7e3          # Pa, Provo
T = 293.15              # K
R = 8.314
GAS = {"argon": dict(M=0.039948, mu=2.23e-5, Gg=1.379), "air": dict(M=0.028964, mu=1.81e-5, Gg=1.0)}
V_BOX = 0.406 * 0.305 * 0.203          # m3, empty enclosure
P_STD, T_STD = 101.325e3, 293.15       # "standard" liter as PR 506 uses it (20 C, 1 atm)


def tube_flow(d, L, dp, gas, k_minor=1.5):
    """Room L/min an open tube of bore d [m], length L [m] passes at a gauge pressure dp [Pa]."""
    g = GAS[gas]
    rho = (P_AMB + dp / 2) * g["M"] / (R * T)
    v = 5.0
    for _ in range(200):
        re = rho * v * d / g["mu"]
        f = 64.0 / re if re < 2300 else 0.316 / re ** 0.25
        v_new = math.sqrt(2 * dp / (rho * (f * L / d + k_minor)))
        if abs(v_new - v) < 1e-9:
            break
        v = 0.5 * (v + v_new)
    return v * math.pi * d * d / 4 * 60e3, re


def valve_choked(cv, p1_gauge_psi, gas):
    """Std L/min through a valve of flow coefficient cv, choked (downstream under about half of upstream)."""
    p1 = (P_AMB + p1_gauge_psi * 6894.76) / 1e5        # bar abs: 30 psig on a gauge in Provo
    return 0.471 * 6950 * cv * p1 * math.sqrt(1.0 / (GAS[gas]["Gg"] * T))


def std_to_room(q_std):
    return q_std * P_STD / P_AMB * T / T_STD


def settle(d, L, q_room, gas):
    """Gauge pressure [mbar] at which the tube passes q_room (bisection; None if under 70 mbar)."""
    lo, hi = 10.0, 3.0e5
    if tube_flow(d, L, 7000.0, gas)[0] >= q_room:
        return None
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if tube_flow(d, L, mid, gas)[0] < q_room:
            lo = mid
        else:
            hi = mid
    return hi / 100.0


out = []
out.append("# The lid leak test: is the water tube its own relief?\n")
out.append("Written by `checks/leak_test_relief.py`. *Calculated*; formulas in the script's header.\n")
out.append("## The numbers in the advice\n")
rise_room = P_AMB * (2e-3 / 60) / V_BOX / 100
rise_std = P_AMB * (std_to_room(2.0) * 1e-3 / 60) / V_BOX / 100
out.append(f"- Box volume (empty enclosure): {V_BOX*1e3:.1f} L. Rise at 2 L/min: {rise_room:.2f} mbar/s if those are room "
           f"liters, {rise_std:.2f} mbar/s if standard liters. The README says about 1.2.")
out.append(f"- 0.7 m of water: {0.7*998*9.81/100:.1f} mbar.")
for name, a in (("inside the collar, 343 x 241 mm", 0.343 * 0.241), ("the whole door, 406 x 305 mm", 0.406 * 0.305)):
    out.append(f"- Force on the lid, {name}: {a*6000:.0f} N at 60 mbar, {a*34500/1e3:.1f} kN at 345 mbar.")
out.append("")
out.append("## What an open tube passes at 70 mbar, once its water is gone (room L/min)\n")
out.append("| Bore | 1 m, argon | 2 m, argon | 1 m, air | 2 m, air |")
out.append("|---|---:|---:|---:|---:|")
bores = (4.0, 6.0, 10.0, 12.7)
for d in bores:
    row = [f"{tube_flow(d/1e3, L, 7000.0, gas)[0]:.0f}" for gas in ("argon", "air") for L in (1.0, 2.0)]
    out.append(f"| {d:g} mm | " + " | ".join(row) + " |")
out.append("")
out.append("## What a needle valve opened wide could deliver from 30 psig (argon)\n")
out.append("| Cv | std L/min | room L/min | box rise, mbar/s |")
out.append("|---|---:|---:|---:|")
cvs = (0.02, 0.05, 0.1, 0.2, 0.4)
for cv in cvs:
    qs = valve_choked(cv, 30.0, "argon")
    qr = std_to_room(qs)
    out.append(f"| {cv:g} | {qs:.0f} | {qr:.0f} | {P_AMB*(qr*1e-3/60)/V_BOX/100:.0f} |")
out.append("")
out.append("## Where the box settles if the valve is wide open (mbar gauge; 'holds' = the tube keeps it at 70 or under)\n")
out.append("Argon, tube 2 m long, no leak at the lid counted.\n")
out.append("| Bore | " + " | ".join(f"Cv {cv:g}" for cv in cvs) + " |")
out.append("|---|" + "---:|" * len(cvs))
for d in bores:
    cells = []
    for cv in cvs:
        p = settle(d / 1e3, 2.0, std_to_room(valve_choked(cv, 30.0, "argon")), "argon")
        cells.append("holds" if p is None else ("over 1,000" if p > 1000 else f"{p:.0f}"))
    out.append(f"| {d:g} mm | " + " | ".join(cells) + " |")
out.append("")
out.append("The supply itself is at 30 psig, about 2,070 mbar, so nothing can exceed that. Above about 1,000 mbar the valve "
           "is no longer choked and this simple balance stops being valid, so those cells say only \"over 1,000\".\n")
out.append("## A source that cannot outrun the tube\n")
for q in (2.0, 5.0, 10.0):
    cells = []
    for d in bores:
        lo, hi = 0.1, 7000.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if tube_flow(d / 1e3, 2.0, mid, "air")[0] < q:
                lo = mid
            else:
                hi = mid
        cells.append(f"{d:g} mm: {hi/100:.2f}")
    out.append(f"- {q:g} L/min of air through a 2 m tube needs (mbar): " + "; ".join(cells) + ".")
out.append("")
# orifice that limits 30 psig argon to a given flow (choked, Cd 0.8)
gam = 5.0 / 3.0
p1 = P_AMB + 30 * 6894.76
crit = math.sqrt(gam * (2 / (gam + 1)) ** ((gam + 1) / (gam - 1)))
out.append("## A fixed orifice in the supply line (argon at 30 psig, choked, discharge coefficient 0.8)\n")
out.append("| Orifice | std L/min |")
out.append("|---|---:|")
for d_um in (100, 150, 200, 300, 500):
    a = math.pi * (d_um * 1e-6) ** 2 / 4
    mdot = 0.8 * a * p1 * crit / math.sqrt(R / GAS["argon"]["M"] * T)
    q_std = mdot / (P_STD * GAS["argon"]["M"] / (R * T_STD)) * 60e3
    out.append(f"| {d_um/1000:.2f} mm | {q_std:.1f} |")
out.append("")
# first yield of the largest flat wall (the door or the floor, 406 x 305 mm), linear flat-plate bending
out.append("## Where the largest wall starts to yield (406 x 305 mm, flat-plate bending, small deflections)\n")
out.append("Coefficients for a/b = 1.33 from the usual plate tables, from memory: stress 0.42 (clamped edges, at the long "
           "edge's middle) and 0.43 (simply supported, at the center); 304's yield taken as 215 MPa (the standard's "
           "minimum; typical sheet is higher). Linear theory overstates the stress once the bow passes the sheet's "
           "thickness, so these are low estimates of first yield, and first yield is a permanent bow, not a burst.\n")
out.append("| Wall | First yield, clamped | First yield, simply supported | Bow at 60 mbar, clamped to simply supported |")
out.append("|---|---:|---:|---:|")
E = 193e9
for name, t in (("14 gauge, 1.9 mm", 1.9e-3), ("16 gauge, 1.5 mm", 1.5e-3)):
    b = 0.305
    q_cl = 215e6 * t * t / (0.42 * b * b) / 100
    q_ss = 215e6 * t * t / (0.43 * b * b) / 100
    w_cl = 0.021 * 6000 * b ** 4 / (E * t ** 3) * 1e3
    w_ss = 0.075 * 6000 * b ** 4 / (E * t ** 3) * 1e3
    out.append(f"| {name} | {q_cl:.0f} mbar | {q_ss:.0f} mbar | {w_cl:.1f} to {w_ss:.1f} mm |")
out.append("")
text = "\n".join(out)
print(text)
import io, os
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
io.open(os.path.join(HERE, "out", "leak_test_relief.md"), "w", encoding="utf-8").write(text + "\n")
