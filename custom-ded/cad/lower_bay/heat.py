"""Heat in the closed lower bay and in the electrical cabinet of CuDED-1 (issue 521).

    python custom-ded/cad/lower_bay/heat.py       # writes custom-ded/cad/out/lower-bay/heat.md and heat.json

The lower bay is closed by 1.5 mm steel skins and two doors, and holds the pump motor, the electrical cabinet (power
supplies, drives, PC, relays), the buck-boost transformer and the laser. Without a fan its air can only lose heat
through those sheets. This estimates the air temperature in the bay and inside the cabinet with the method in
Rittal's climate-control handbook: the temperature rise is the heat loss divided by k x A, with k = 5.5 W/m2 K for
sheet steel in still indoor air and A the effective surface of IEC TR 60890 (Table 3: exposed top 1.4, covered top
0.7, exposed sides 0.9, covered sides 0.5, floor not counted). It then sizes the fan that holds the bay at a set
rise. The losses come from the parts' data sheets where `cabinet.py` and `cooling.py` record them, otherwise they
are labeled estimates.

Limits: Raycus RFL-C1000 ambient 10-40 C (user guide table 3), and the cabinet's devices (each part's data sheet,
recorded in `cabinet.py`; 40 C used where a device gives none, estimate).
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
OUT = HERE.parent / "out" / "lower-bay"

RITTAL = "https://www.rittal.de/downloads/eBook/TSH/EN/climate_control/pubData/SEO/Page_6.html"
IEC60890 = ("IEC TR 60890:2014 Table 3 (sample pages: https://cdn.standards.iteh.ai/samples/20257/"
            "0106ba740c054f89926fea8a235b67aa/IEC-TR-60890-2014.pdf, read 2026-12-17)")
RAYCUS = "https://RuStan.ru/sites/default/files/instructions/user-guide-raycus-rfl-c1000-1.pdf"
K_STEEL = 5.5           # W/m2 K, sheet steel, indoor, still air (Rittal)
RHO_CP = 1.2 * 1005.0   # J/m3 K, air at 20-40 C
T_ROOM = 26.0           # C, the room cooling.md designs the dew point for (26 C, 70 % RH)
T_LASER_MAX = 40.0      # C, Raycus RFL-C1000 ambient limit (guide table 3)
T_CAB_MAX = 40.0        # C, the tightest device limit in the cabinet (updated from cabinet.py when recorded)


def lb_geometry():
    """Lower bay as an enclosure (model.py): 920 x 770 x 710 mm inside the posts; skins on three sides, two doors."""
    w, d, h = 0.92, 0.77, 0.71          # m: X 40-960, Y 40-810, Z 90-800
    faces = [("front doors", w * h, 0.9, "exposed side face"),
             ("left skin", d * h, 0.9, "exposed side face"),
             ("right skin", d * h, 0.9, "exposed side face (the gas panel covers about a quarter of it)"),
             ("back skin", w * h, 0.5, "covered side face: assume the machine's back is near a wall"),
             ("top (chamber floor plate)", w * d, 0.7, "covered top surface: the chamber sits on it")]
    return faces


def cab_geometry(w=0.610, h=0.610, d=0.203):
    """24 x 24 x 8 in. cabinet in the bay's front-left corner (layout.py)."""
    return [("door", w * h, 0.9, "exposed side face (the lower-bay doors are 48 mm in front)"),
            ("right side", d * h, 0.9, "exposed side face"),
            ("left side", d * h, 0.5, "covered side face: 43 mm from the left skin"),
            ("back", w * h, 0.5, "covered side face: the skid's drip tray is 4 mm behind it"),
            ("top", w * d, 0.7, "covered top surface: 58 mm under the chamber's floor plate")]


def a_eff(faces):
    return sum(a * b for _, a, b, _ in faces)


def losses():
    """(where, what, typical W, maximum W, basis). Values from the parts' records when present."""
    rows = []
    cab = {}
    try:
        from lower_bay import cabinet as CB
        cab = getattr(CB, "HEAT_LOSSES", {}) or {}
    except Exception:
        pass
    cool = {}
    try:
        from lower_bay import cooling as CO
        cool = getattr(CO, "HEAT_LOSSES", {}) or {}
    except Exception:
        pass
    if cab:
        for what, (typ, mx, basis) in cab.items():
            rows.append(("cabinet", what, typ, mx, basis))
    else:
        rows += [("cabinet", "24 V supply (120 W out typical, 240 W max, 90 % efficient)", 13, 27,
                  "estimate (Mean Well NDR-240-24 class efficiency)"),
                 ("cabinet", "48 V drive supply (120 W out typical, 350 W max, 89 % efficient)", 15, 43,
                  "estimate (Mean Well LRS-350-48 class efficiency)"),
                 ("cabinet", "three closed-loop stepper drives", 15, 30, "estimate"),
                 ("cabinet", "mini PC and Mesa cards", 15, 25, "estimate"),
                 ("cabinet", "contactor and relay coils, safety relays", 8, 12, "estimate"),
                 ("cabinet", "breakers, terminals and wiring at load", 5, 12, "estimate")]
    if cool:
        for what, (typ, mx, basis) in cool.items():
            rows.append(("bay", what, typ, mx, basis))
    else:
        rows.append(("bay", "pump motor, 1/3 hp (300 W in, about 55 % efficient)", 135, 180,
                     "estimate (power_budget.py: 300 W typical, 400 W max input)"))
    rows += [("bay", "buck-boost transformer (losses about 3 % of the load it boosts, 0.5 kVA class)", 15, 30,
              "estimate"),
             ("bay", "laser, heat to air (fans and electronics)", 60, 120,
              f"estimate: at 4.0 kW in, 1.0 kW out and over 3.0 kW to water ({RAYCUS}, tables 5 and 6) little "
              "is left for the air")]
    return rows


def main():
    L = losses()
    p_cab = [sum(r[2] for r in L if r[0] == "cabinet"), sum(r[3] for r in L if r[0] == "cabinet")]
    p_bay = [p_cab[0] + sum(r[2] for r in L if r[0] == "bay"), p_cab[1] + sum(r[3] for r in L if r[0] == "bay")]
    a_bay, a_cab = a_eff(lb_geometry()), a_eff(cab_geometry())
    dt_bay = [p / (K_STEEL * a_bay) for p in p_bay]
    dt_cab = [p / (K_STEEL * a_cab) for p in p_cab]
    t_bay = [T_ROOM + x for x in dt_bay]
    t_cab = [t_bay[i] + dt_cab[i] for i in range(2)]
    # fan: hold the bay's air within dt_allow of the room at the maximum load
    dt_allow = 6.0
    vdot = p_bay[1] / (RHO_CP * dt_allow) * 3600.0
    # with the fan the bay sits at room + dt_allow at most; the cabinet adds its own rise on top
    t_cab_fan = T_ROOM + dt_allow + dt_cab[1]
    R = {"room_C": T_ROOM, "k_W_m2K": K_STEEL, "A_eff_bay_m2": round(a_bay, 2), "A_eff_cab_m2": round(a_cab, 2),
         "P_cab_W": p_cab, "P_bay_W": p_bay, "T_bay_C": [round(x, 1) for x in t_bay],
         "T_cab_C": [round(x, 1) for x in t_cab], "fan_m3h_for_dT": {"dT_K": dt_allow, "m3h": round(vdot)},
         "T_cab_with_fan_C": round(t_cab_fan, 1), "losses": L}
    ok_laser = t_bay[0] <= T_LASER_MAX
    lines = ["# Heat in the lower bay and the cabinet (generated by `lower_bay/heat.py`)", "",
             f"Method: temperature rise = heat / (k x A), k = {K_STEEL} W/m2 K for sheet steel in still indoor air "
             f"([Rittal]({RITTAL})), A = effective surface per {IEC60890}. Room {T_ROOM:.0f} C (cooling.md's design "
             "room). Typical = depositing; maximum = every load at its maximum.", "",
             "| Heat source | Where | Typical, W | Maximum, W | Basis |", "|---|---|---|---|---|"]
    lines += [f"| {w} | {r} | {t:.0f} | {m:.0f} | {b} |" for r, w, t, m, b in L]
    lines += ["", "| | Typical | Maximum |", "|---|---|---|",
              f"| Heat into the cabinet's air, W | {p_cab[0]:.0f} | {p_cab[1]:.0f} |",
              f"| Heat into the bay's air (cabinet included), W | {p_bay[0]:.0f} | {p_bay[1]:.0f} |",
              f"| Bay air, no fan (A = {a_bay:.2f} m2), C | {t_bay[0]:.1f} | {t_bay[1]:.1f} |",
              f"| Inside the cabinet, no fan (A = {a_cab:.2f} m2), C | {t_cab[0]:.1f} | {t_cab[1]:.1f} |", "",
              f"**Without a fan the bay's air reaches about {t_bay[0]:.0f} C while depositing and {t_bay[1]:.0f} C at "
              f"full load in a {T_ROOM:.0f} C room**, against the laser's {T_LASER_MAX:.0f} C ambient limit "
              f"({'inside' if ok_laser else 'over'} it while depositing), and the cabinet's air about "
              f"{t_cab[1]:.0f} C at full load. A fan moving **{vdot:.0f} m3/h** through the bay holds it within "
              f"{dt_allow:.0f} K of the room at full load, and the cabinet's air at about {t_cab_fan:.0f} C.", ""]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "heat.md").write_text("\n".join(lines) + "\n")
    (OUT / "heat.json").write_text(json.dumps(R, indent=1))
    print("\n".join(lines[-3:]))


if __name__ == "__main__":
    main()
