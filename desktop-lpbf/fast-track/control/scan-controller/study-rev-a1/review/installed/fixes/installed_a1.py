"""Board changes from the installed review (PR 653), written the way round3/circuit_a1.py writes its own:
as edits to design.py's part list, so the schematic, board, BOM and simulations can take them from one place.

Nothing here has been applied. To use it, import it after circuit_a1.py in the same build:

    import circuit_a1            # round 3's changes
    import installed_a1          # these

The reference designators continue from round 3's last ones (R84, C77, D12, U61). Reasons and numbers are in
../README.md and ../noise/NOISE.md. Placement notes are suggestions for the layout, not routed positions.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "kicad"))
import design as D  # noqa: E402

P = {p.ref: p for p in D.PARTS}

# 1. GND_L to chassis at J3: the same pair the HEAD side has had since rev A (C32, R23).
#    Without it nothing sets the laser island's voltage, a fast step between the laser and the box lands across
#    U20/U21 (24 to 89 % of it; 1 to 4 % with the pair), and a static discharge onto the laser lead's return
#    reaches 2 to 7 kV across the 0.95 mm gap at PS2's pins (0.25 kV with the pair). Place both within 10 mm of
#    J3 pin 2, on a CHASSIS track brought along the connector edge from J2's shell pad, keeping the usual 3.5 mm
#    between CHASSIS copper and GND_H copper on the way.
D.C("C78", "4.7nF 1kV", "GND_L", "CHASSIS", "LASER", "LASER", size="1206", lcsc="C9192",
    note="GND_L to chassis for fast edges and static (same part as C32)", fields={"near": "J3"})
D.R("R85", "1M", "GND_L", "CHASSIS", "LASER", "LASER", size="1206",
    note="GND_L bleed to chassis; 1206 for its voltage rating across the barrier", fields={"near": "J3"})

# 2. Gate optocouplers with a guaranteed common-mode rating. Everlight's sheet gives none for the plain 6N137
#    (the BOM's 5 kV/us was LCSC's listing). Lite-On's 6N137-L series guarantees 10 kV/us minimum at a 1 kV step,
#    has the same pinout and the same surface-mount outline (10.16 mm lead span against Everlight's 10.3 mm
#    maximum), and LCSC listed about 98,000 in stock on 2026-12-25. Everlight's EL2611S(TA)-V (C6612676) showed none.
#    BOM change only; check JLC's assembly library before relying on it.
for ref in ("U20", "U21"):
    P[ref].lcsc = "C92651"
    P[ref].mpn = "6N137S-TA1-L"
    P[ref].note = (P[ref].note or "") + "; Lite-On 6N137-L: CMH, CML 10 kV/us min at 1 kV (data sheet)"

# 3. A place for a capacitor across the gate output, not fitted. 10 nF takes a 0.25 us upset from 11.2 V to
#    2.6 V at the laser and delays real edges by 0.8 us (simulated). The right value depends on the laser's real
#    input, so it ships empty. Place it at J3 pins 1-2, on the connector side of R34.
D.C("C79", "10nF 50V", "GATE_OUT", "GND_L", "LASER", "LASER", size="0603", dnp=True,
    note="option: filter for upsets shorter than a microsecond; fit only after the gate timing is measured",
    fields={"near": "J3"})

NEW_PASSIVE = ["C78", "R85", "C79"]
CHANGED_BOM = ["U20", "U21"]

# Not changed here, on purpose:
# - R33 stays at round 3's 1 kohm. Raising it would slow channel B's gate edge, which round 3 needs. The 0.25 us
#   that rev A's 10 kohm filtered when disarmed is replaced by fixes 1 and 2.
# - R37 stays 0 ohm and C51 unfitted: the review recommends keeping the solid bond and writing the second 0 V to
#   PE bond into the wiring plan.
# - IN4 (R44, 470 ohm) is on the machine-fit review's list ("make IN4 take 3.3 to 28.8 V"); this review only adds
#   that the terminal next to it in the cabinet, X4:31, is +24 V.
