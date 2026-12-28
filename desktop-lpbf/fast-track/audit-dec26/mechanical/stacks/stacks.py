"""FT-1 audit, mechanical: plate bulge of the Wiegmann's lid and floor under the box's overpressure, the lid's
clamp loads, the piston rod's side stiffness, the lid's opening angle under the lens, and the deck through the
opening. Own arithmetic (Timoshenko & Woinowsky-Krieger plate coefficients); nothing here reads the repo's scripts.

Run: python stacks.py  ->  stacks.json
"""
import json
import math

import numpy as np

E_SS = 193e3          # MPa, 304
NU = 0.29
IN = 25.4

# Timoshenko, Theory of Plates and Shells, uniformly loaded rectangular plates: w = alpha * q * a^4 / D, a = short side
SS = {1.0: 0.00406, 1.1: 0.00485, 1.2: 0.00564, 1.3: 0.00638, 1.4: 0.00705, 1.5: 0.00772, 1.6: 0.00830,
      1.7: 0.00883, 1.8: 0.00931, 1.9: 0.00974, 2.0: 0.01013}          # all edges simply supported (table 8)
CL = {1.0: 0.00126, 1.1: 0.00150, 1.2: 0.00172, 1.3: 0.00191, 1.4: 0.00207, 1.5: 0.00220, 1.6: 0.00230,
      1.7: 0.00238, 1.8: 0.00245, 1.9: 0.00249, 2.0: 0.00254}          # all edges built in (table 35)


def coef(tab, r):
    ks = sorted(tab)
    return float(np.interp(r, ks, [tab[k] for k in ks]))


def bulge(a, b, t, q_mbar):
    """Center deflection (mm) of an a x b plate, thickness t, under q (mbar): (simply supported, built in)."""
    a, b = min(a, b), max(a, b)
    q = q_mbar * 1e-4                                   # mbar -> MPa
    D = E_SS * t ** 3 / (12 * (1 - NU ** 2))
    r = b / a
    return coef(SS, r) * q * a ** 4 / D, coef(CL, r) * q * a ** 4 / D


out = {}
# --- 1. lid and floor bulge -------------------------------------------------------------------------------
lid = (263.7 - 2 * 1.88, 360.4 - 2 * 1.88)             # the lid pan's skin inside its skirt (maker's STEP)
floor = (304.8 - 2 * 1.88, 406.4 - 2 * 1.88)           # the tub's back inside its walls
out["bulge_mm"] = {}
for name, (a, b) in (("lid", lid), ("floor", floor)):
    for t in (1.88, 1.52):
        for q in (5, 10, 22, 50):
            ss, cl = bulge(a, b, t, q)
            out["bulge_mm"][f"{name} t={t} q={q} mbar"] = {"simply_supported": round(ss, 2), "built_in": round(cl, 2)}

# --- 2. lid force, clamp load, gasket line load -------------------------------------------------------------
open_a, open_b = 234.96, 336.56                         # clear opening inside the lip (maker's STEP)
seal_a, seal_b = 2 * 120.65, 2 * 171.45                 # the gasket's mid-line on the lip's land
area = seal_a * seal_b
per = 2 * (seal_a + seal_b)
out["lid"] = {"sealed_area_mm2": round(area), "gasket_length_mm": round(per)}
for q in (10, 22, 50):
    F = q * 1e-4 * area
    # the hinge side carries its share; 4 clamps on the other three sides. Worst case: the clamps carry it all.
    out["lid"][f"force_N at {q} mbar"] = round(F, 1)
    out["lid"][f"per clamp_N at {q} mbar (4 clamps carry all)"] = round(F / 4, 1)
    out["lid"][f"gasket line load lost_N_per_mm at {q} mbar"] = round(F / per, 3)
# unsupported gasket spans between hold-down points (drawing: clamps at 3.38 in. and 12.63 in. along the 16 in. side,
# mid-point of each 12 in. end; hinge 13 in. long centered on the other long side)
out["lid"]["longest span between hold-downs_mm"] = {
    "front edge, clamp to clamp": round(9.25 * IN, 1),
    "front corner: front clamp to end clamp, along the gasket": round(3.38 * IN + 6.0 * IN, 1),
    "back corner: end clamp to the hinge's end, along the gasket": round(6.0 * IN + 1.5 * IN, 1)}

# --- 2b. does the lid's edge hold the gasket between the hold-downs? ---------------------------------------------
# the lid's edge as a beam between two hold-downs: the 22.2 mm skirt plus 20 t of skin, loaded by the pressure's
# line load; compare its sag with the gasket's squeeze (2.33 mm in the maker's STEP)
t = 1.88
skirt_h, skin_w = 22.2, 20 * t
A1, A2 = skirt_h * t, skin_w * t
z1, z2 = skirt_h / 2, skirt_h - t / 2
zb = (A1 * z1 + A2 * z2) / (A1 + A2)
I_edge = t * skirt_h ** 3 / 12 + A1 * (z1 - zb) ** 2 + skin_w * t ** 3 / 12 + A2 * (z2 - zb) ** 2
out["lid_edge"] = {"I_mm4": round(I_edge), "gasket squeeze_mm (maker's STEP)": 2.33}
for q in (20, 50):
    w = q * 1e-4 * area / per                           # N/mm along the gasket
    for name, L in (("front, clamp to clamp", 9.25 * IN), ("front corner, along the gasket", 9.38 * IN)):
        sag = 5 * w * L ** 4 / (384 * E_SS * I_edge)    # simply supported: the upper bound
        out["lid_edge"][f"sag_mm at {q} mbar, {name}"] = round(sag, 3)

# --- 3. rod side stiffness and what misalignment costs ------------------------------------------------------
do, wall = 12.70, 0.889                                  # 1/2 in. x 0.035 in. 304 tube
di = do - 2 * wall
I = math.pi / 64 * (do ** 4 - di ** 4)
out["rod"] = {"I_mm4": round(I, 1)}
for L in (62.0, 85.0, 137.0):                            # free length, gland or clamp to the plate (mm)
    k = 3 * E_SS * I / L ** 3
    out["rod"][f"cantilever k_N_per_mm at L={L}"] = round(k, 1)
    out["rod"][f"side force_N for 0.1 mm at L={L}"] = round(0.1 * k, 1)
out["rod"]["parallelism for 0.1 mm over 20 mm stroke_mrad"] = round(0.1 / 20 * 1e3, 2)
out["rod"]["parallelism for 0.1 mm over 120 mm stroke_mrad"] = round(0.1 / 120 * 1e3, 2)

# --- 4. the lid's opening angle under the lens (Wiegmann) ---------------------------------------------------
# model frame (mm): y to the back, z up; box center y = 45; inside floor z = -62.7; +3.18 if the box stands on its feet
def lid_angle(feet=0.0, head_up=0.0):
    yc, floor_in = 45.0, -62.7 + feet
    back_out = yc + 152.4
    hy, hz = back_out - 6.85, floor_in - 1.88 + 208.28            # hinge pin (maker's STEP: 6.85 in from the wall)
    lid_out = floor_in + 225.69 + 1.88                            # lid's outer face, closed
    # the window stack's top-front corner: retaining flange top 16.5 above the lid (model: 182.22 - 165.72),
    # flange radius 60 about the beam axis at y = -6.5 (model window center)
    wy, wtop, wr = -6.5, lid_out + 16.5, 60.0
    collar_bot = 285.09 + head_up                                  # lens collar's underside (model), radius 68
    cy, cr = -30.0, 68.0                                           # collar center y (model bbox -98..38)
    best = None
    for deg in np.arange(0.0, 60.0, 0.05):
        th = math.radians(deg)
        worst = -1e9
        for py in np.linspace(wy - wr, wy + wr, 61):               # points along the flange's top, front to back
            ry, rz = py - hy, wtop - hz
            y2 = hy + ry * math.cos(th) + rz * math.sin(th)        # rotate about the hinge (lid lifts at the front)
            z2 = hz - ry * math.sin(th) + rz * math.cos(th)
            if cy - cr <= y2 <= cy + cr:
                worst = max(worst, z2 - collar_bot)
        if worst >= 0:
            best = deg
            break
    front_edge = yc - 131.85                                       # lid skirt's front face
    lift = None
    if best is not None:
        th = math.radians(best)
        ry, rz = front_edge - hy, (lid_out - 22.2) - hz            # skirt's bottom front edge
        lift = hz - ry * math.sin(th) + rz * math.cos(th) - (floor_in - 1.88 + 223.55)   # above the lip's top
    return best, lift


out["lid_open"] = {}
for feet, up in ((0.0, 0.0), (3.18, 0.0), (3.18, 3.18)):
    a, lift = lid_angle(feet, up)
    out["lid_open"][f"feet +{feet}, head raised {up}"] = {"touch_deg": None if a is None else round(float(a), 1),
                                                            "slot at the front_mm": None if lift is None else round(lift, 1)}

# --- 5. the deck through the opening ------------------------------------------------------------------------
# a 306 x 245 x 10 plate through a 336.56 x 234.96 opening: the 245 side must pass the 234.96 width, so tilt it
w_open, w_deck, t_deck = 234.96, 245.0, 10.0
best = None
for deg in np.arange(0.0, 90.0, 0.1):
    th = math.radians(deg)
    proj = w_deck * math.cos(th) + t_deck * math.sin(th)          # the tilted plate's width seen from above
    if proj <= w_open - 1.0:
        best = deg
        break
out["deck_through_opening"] = {"min_tilt_deg for 1 mm clear": round(float(best), 1),
                               "length slack_mm": round(336.56 - 306.0, 1),
                               "depth needed below the lip at that tilt_mm": round(w_deck * math.sin(math.radians(best)), 1)}

json.dump(out, open(__file__.replace(".py", ".json"), "w"), indent=1)
print(json.dumps(out, indent=1))
