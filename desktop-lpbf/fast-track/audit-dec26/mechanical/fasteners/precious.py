"""FT-1 fastener audit (Dec 26-28): the joints that carry the scan head, the lens collar, the collimator and the window.
First-principles numbers (my own; not schedule.py). Units N, mm."""
import csv, math
G = 9.81
def thread(d, P):
    d2 = d - 0.6495 * P; d3 = d - 1.2269 * P
    return d2, d3, math.pi / 4 * ((d2 + d3) / 2) ** 2
def preload(T_Nm, d, P, dkm, mu, cone=False):
    d2, _, _ = thread(d, P)
    return T_Nm * 1e3 / (P / (2 * math.pi) + 0.5774 * mu * d2 + mu * dkm / 2 / (math.sin(math.radians(45)) if cone else 1))
def strip(d, P, Le, tau):
    D2 = d - 0.6495 * P
    return tau * math.pi * d * max(Le - P, 0) * (0.5 + 0.57735 * (d - D2) / P)
rows = []
def add(item, case, value, unit, note=""):
    rows.append(dict(item=item, case=case, value=round(value, 2) if isinstance(value, float) else value, unit=unit, note=note))

# 1. scan head on MK-09a: 4 x M6 x 12 A2-70 at 3.5 N m (class VN-M6-SH) into the head's entrance face
W = 10.4 * G                     # head with the f-theta lens
cg = 103.0                       # mm from the entrance face: half the head's 206.9 mm body (model bbox)
rows_z = 60.0                    # the estimated pattern's two rows are 60 mm apart
mu_face = 0.15                   # aluminum on aluminum, dry, low side
for mu, cond in ((0.12, "schedule's mu 0.12"), (0.20, "dry stainless, mu 0.20"), (0.30, "dry stainless, mu 0.30")):
    F = preload(3.5, 6.0, 1.0, 8.3, mu)
    add("scan head, 4 x M6 at 3.5 N m", f"preload a screw, {cond}", F / 1e3, "kN")
    for n, lost in ((4, "all four"), (3, "one screw lost")):
        cap = mu_face * n * F
        add("scan head, 4 x M6 at 3.5 N m", f"slip factor on 1 g, {lost}, {cond}", cap / W, "x", f"friction {cap/1e3:.2f} kN against {W:.0f} N")
        add("scan head, 4 x M6 at 3.5 N m", f"slip factor on a 3 g bump, {lost}, {cond}", cap / (3 * W), "x")
pry = W * cg / (2 * rows_z)
add("scan head, 4 x M6 at 3.5 N m", "prying load on each top screw from the overhung weight", pry, "N", f"{W:.0f} N x {cg:.0f} mm over 2 screws x {rows_z:.0f} mm; {3*pry:.0f} N at 3 g")
for tau, what in ((207.0, "wrought 6061-T6, 207 MPa"), (150.0, "cast housing, 150 MPa assumed")):
    for Le, scr in ((6.6, "M6 x 12 (6.6 mm in)"), (10.6, "M6 x 16 (10.6 mm in)")):
        S = strip(6.0, 1.0, Le, tau)
        add("scan head, 4 x M6 at 3.5 N m", f"thread strip load in the head, {scr}, {what}", S / 1e3, "kN",
            f"{S / preload(3.5, 6.0, 1.0, 8.3, 0.12):.1f} x the preload at mu 0.12; {S / preload(3.5, 6.0, 1.0, 8.3, 0.08):.1f} x if lubricated (mu 0.08)")
add("scan head, 4 x M6 at 3.5 N m", "screw tensile capacity (A2-70, 700 MPa x 20.1 mm2)", 700 * 20.1 / 1e3, "kN", "the tap in the head strips before the screw breaks at 6.6 mm")

# 2. top flange MK-09d on the cross-beams: 4 x M6 into 13117 T-nuts at 4.5 N m
slot = 9.18; under = 12.0 - 6.6
for L in (20.0, 16.0, 12.0):
    into = L - under
    add("top flange MK-09d, 4 x M6 into T-nuts", f"M6 x {L:.0f}: length in the 9.18 mm slot", into, "mm",
        "BOTTOMS %.1f mm early" % (into - slot) if into > slot else "clear of the core by %.1f mm; %.1f mm in the 6.0 mm nut" % (slot - into, min(into - 2.21, 6.0)))
add("top flange MK-09d, 4 x M6 into T-nuts", "deepest a screw could ever go before the 6.65 mm center bore", (30 - 6.65) / 2, "mm", "80/20's own numbers for 30-3030: 30 mm square, 6.65 mm bore; an x 20 needs 14.6 mm")

# 3. lens collar MK-10c on the f-theta lens: 2 nylon-tip M4 set screws at 0.2 N m
Fs = 0.2e3 / (0.25 * 4.0)
add("lens collar, 2 nylon-tip M4 at 0.2 N m", "thrust a screw (T = 0.25 d F)", Fs, "N")
add("lens collar, 2 nylon-tip M4 at 0.2 N m", "grip factor on the collar's weight (0.44 kg, nylon on the lens body mu 0.2)", 2 * 0.2 * Fs / (0.44 * G), "x", "if it slips it lands on the beam tube under it, not on the window")

# 4. collimator adapter MK-22b: 4 x M4 x 12 into the input plate (4.0 mm), 1.6 N m
for mu in (0.12, 0.08):
    F = preload(1.6, 4.0, 0.7, 5.75, mu)
    add("collimator adapter MK-22b, 4 x M4 x 12", f"thread strip factor at 4.0 mm in the input plate, mu {mu}", strip(4.0, 0.7, 4.0, 207.0) / F, "x", f"preload {F/1e3:.2f} kN")
add("collimator adapter MK-22b, 4 x M4 x 12", "what holds the collimator if the clamp screw is lost", "the 3 mm lip under the bore", "", "bore 27.10 x 33 deep to a lip with an 18 mm beam hole: it cannot drop onto the input mirror")

# 5. window stack: 8 x M3 x 20 flat heads at 0.6 N m into MK-02c (3.8 mm)
F = preload(0.6, 3.0, 0.5, 4.6, 0.12, cone=True)
add("window stack, 8 x M3 flat heads at 0.6 N m", "preload a screw, mu 0.12", F / 1e3, "kN")
add("window stack, 8 x M3 flat heads at 0.6 N m", "thread strip factor at 3.8 mm in 6061", strip(3.0, 0.5, 3.8, 207.0) / F, "x")
add("window stack, 8 x M3 flat heads at 0.6 N m", "what limits the squeeze on the window", "the flange's 0.70 mm recess (metal stop)", "", "the gaskets go from 1.6 to 1.2 mm and the flange seats on the ring; the screws cannot crush the window")
with open("precious.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows: print(f"{r['item'][:40]:40s} | {r['case'][:74]:74s} | {r['value']} {r['unit']} | {r['note'][:90]}")
