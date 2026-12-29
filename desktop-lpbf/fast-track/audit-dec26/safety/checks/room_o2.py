"""FT-1 safety audit (Dec 26), check 3: room oxygen when argon gets out.

My own well-mixed model with fresh air: V dC/dt = Qv (C_air - C) - q C, C in percent O2 by volume, q the argon flow and
Qv the fresh-air flow, both at room conditions. Provo is at about 1,390 m, where the standard atmosphere is 85.7 kPa
(0.846 atm): a standard liter of argon takes 1.18 L of room, and a cylinder's "9.5 m3" is about 11.2 m3 there. The repo's tables use standard
volumes, so its percentages are a little high. Well mixed is the kind case for a dense gas: argon is 1.38 times air's
density and pools low when it leaks cold and slowly.

    python room_o2.py     # prints the tables, writes out/room_o2.json and out/room_o2.md
"""
from __future__ import annotations

import json
import math
from pathlib import Path

C_AIR = 20.9
P_PROVO_KPA = 85.7           # standard atmosphere at 1,390 m (the first version of this file used 0.857 atm, which
P_PROVO_ATM = P_PROVO_KPA / 101.325   # was 85.7 kPa misread as atmospheres; 0.846 atm is right, a 1.3 % change)
T_ROOM = 293.15
T_STD = 294.26               # 70 F, the basis cylinder contents and "standard" flows are usually quoted on
STD_TO_ROOM = (1.0 / P_PROVO_ATM) * (T_ROOM / T_STD)      # std L (70 F, 1 atm) -> L in the room
CYL_STD_M3 = 9.5             # size-300 argon cylinder as the repo counts it (parts.csv G2b)
SPACES = {"powder enclosure, about 37 m3": 37.0, "CB 154 at a 9 ft ceiling, 206 m3": 206.0}
CFM = 0.0283168 * 1000.0     # L/min per CFM


def t_to(c_target: float, q_lpm: float, v_m3: float, qv_lpm: float = 0.0) -> float | None:
    """Minutes for a space at 20.9 % to fall to c_target; None if it never does."""
    v = v_m3 * 1000.0
    c_ss = C_AIR * qv_lpm / (qv_lpm + q_lpm) if (qv_lpm + q_lpm) > 0 else C_AIR
    if c_ss >= c_target:
        return None
    tau = v / (qv_lpm + q_lpm)
    return tau * math.log((C_AIR - c_ss) / (c_target - c_ss))


def after_release(vol_room_m3: float, v_m3: float) -> float:
    """Percent O2 after a volume of argon (at room conditions) has mixed in, the space venting the excess."""
    return C_AIR * math.exp(-vol_room_m3 / v_m3)


def vent_needed(q_lpm: float, c_min: float = 19.5) -> float:
    """Fresh air, L/min, that holds c_min against a steady argon flow q."""
    return q_lpm * c_min / (C_AIR - c_min)


SOURCES = [
    # (label, std L/min, note)
    ("build exhaust left in the room, Ø40 bed (27 L/min in the box)", 27.0 / STD_TO_ROOM, "no duct to the building exhaust is drawn"),
    ("build exhaust left in the room, T3 bed (86 L/min in the box)", 86.0 / STD_TO_ROOM, "the same"),
    ("downstream of the flow cap, anything wide open (96.7 std L/min at 30 psig)", 96.7, "the O'Keefe No. 81 orifice's choked flow, PR 506 GAS.md"),
    ("hose off between the regulator and the flow cap, low estimate", 150.0, "regulator droop; estimate"),
    ("hose off between the regulator and the flow cap, middle estimate", 300.0, "Fanno flow through 3.8 m of 1/4 in. hose from 30 psig; estimate"),
    ("regulator seat failed open (PR 506's model figure)", 950.0, "GAS.md's own figure for the 25GX seat from 2,000 psig"),
]


def main() -> None:
    rows = []
    for label, q_std, note in SOURCES:
        q = q_std * STD_TO_ROOM
        for sp, v in SPACES.items():
            cyl_min = CYL_STD_M3 * 1000.0 / q_std
            r = dict(source=label, std_lpm=round(q_std, 1), room_lpm=round(q, 1), space=sp,
                     min_to_19p5=t_to(19.5, q, v), min_to_18=t_to(18.0, q, v), min_to_16=t_to(16.0, q, v),
                     one_cylinder_lasts_min=round(cyl_min, 0),
                     pct_after_one_cylinder=round(after_release(CYL_STD_M3 * STD_TO_ROOM, v), 1),
                     pct_after_two_cylinders=round(after_release(2 * CYL_STD_M3 * STD_TO_ROOM, v), 1),
                     fresh_air_to_hold_19p5_cfm=round(vent_needed(q) / CFM, 0), note=note)
            for kx in ("min_to_19p5", "min_to_18", "min_to_16"):
                # a time longer than the cylinder lasts is never reached with one cylinder
                r[kx] = None if r[kx] is None else round(r[kx], 1)
            rows.append(r)
    extra = dict(std_to_room=round(STD_TO_ROOM, 3),
                 one_cylinder_room_m3=round(CYL_STD_M3 * STD_TO_ROOM, 2),
                 sea_level_equivalent_of_19p5_pct_in_provo=round(19.5 * P_PROVO_ATM, 1),
                 sea_level_equivalent_of_20p9_pct_in_provo=round(20.9 * P_PROVO_ATM, 1),
                 sea_level_equivalent_of_16_pct_in_provo=round(16.0 * P_PROVO_ATM, 1),
                 dehumidifier_cfm=(337, 391),
                 note_dehumidifier="337-391 CFM only counts if it brings air from outside the enclosure; a dehumidifier that "
                                   "recirculates the enclosure's own air dilutes nothing")
    out = Path(__file__).with_name("out")
    out.mkdir(exist_ok=True)
    (out / "room_o2.json").write_text(json.dumps(dict(rows=rows, extra=extra), indent=1) + "\n")
    f = lambda v: "never" if v is None else f"{v:g}"
    md = ["| Source | Argon, std L/min (L/min in the room) | Space, no fresh air | To 19.5 %, min | To 18 %, min | To 16 %, min | One cylinder lasts, min | After one cylinder (two), % O₂ | Fresh air that holds 19.5 %, CFM |",
          "|---|---:|---|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        md.append(f"| {r['source']} | {r['std_lpm']:g} ({r['room_lpm']:g}) | {r['space']} | {f(r['min_to_19p5'])} | {f(r['min_to_18'])} | "
                  f"{f(r['min_to_16'])} | {r['one_cylinder_lasts_min']:g} | {r['pct_after_one_cylinder']} ({r['pct_after_two_cylinders']}) | {r['fresh_air_to_hold_19p5_cfm']:g} |")
    md += ["", f"One standard liter is {STD_TO_ROOM:.3f} L in the room ({P_PROVO_KPA:g} kPa, 20 °C); one size-300 cylinder is "
               f"{CYL_STD_M3 * STD_TO_ROOM:.1f} m³ there. Times longer than the cylinder lasts need a second cylinder. "
               f"At Provo's pressure 20.9 % O₂ is what {20.9 * P_PROVO_ATM:.1f} % is at sea level, 19.5 % is {19.5 * P_PROVO_ATM:.1f} % "
               f"and 16 % is {16 * P_PROVO_ATM:.1f} %."]
    (out / "room_o2.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
