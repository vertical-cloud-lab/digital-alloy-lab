"""Argon (O2 depletion) and fume/exhaust screening for the custom copper DED study (issue 469).

    python custom-ded/safety/gas_fume.py      # writes out/gas_fume.md and out/gas_fume.csv

Part A: oxygen in CB 154 when argon goes into the room (well-mixed room model, plus the purge gas a chamber needs).
Part B: fume from laser powder DED and from arc DED, what share of it must be captured so the room stays under the
exposure limits, and the airflow a capture hood or an enclosed cell needs.

Sources (every input is one of these or labeled "estimate"):
- Room: CB 154 floor 25.8 x 31.4 ft from the public plan with an assumed 9 ft ceiling = 206 m3, and the ~1,300 ft3
  (37 m3) containment enclosure inside it, as used in desktop-lpbf/pareto/safety/README.md (branch
  claude/desktop-lpbf-fast-track). The ceiling height is an estimate; the brief's 7 x 9 x 3.5 m (220 m3) gives
  numbers within a few percent. The enclosure's dehumidifier recirculates its air through MERV 13, so it gives no
  argon dilution (same README).
- Free flow through a failed regulator: ~3,600 L/min through a flow orifice at cylinder pressure (the LPBF safety
  gate's figure, same README).
- O2-deficient atmosphere < 19.5 % by volume: OSHA 29 CFR 1910.134(b),
  https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.134.
- Argon contents: Airgas size 300 cylinder ~336 ft3 (9.5 m3), 180 L liquid cylinder ~5,048 ft3 (143 m3) of gas
  (Airgas product pages as logged in desktop-lpbf/notes/2026-11-20-safety-sources.md, branch
  claude/desktop-lpbf-fast-track).
- Well-mixed room with fresh air Q_v and inert inflow Q_g: dC/dt = (0.209 Q_v - (Q_v + Q_g) C) / V, so
  C(t) = C_ss + (0.209 - C_ss) exp(-(Q_v + Q_g) t / V), C_ss = 0.209 Q_v / (Q_v + Q_g). Instant release of V_g:
  0.209 V / (V + V_g) mixed, or 0.209 (1 - V_g / V) if the argon pushes out unmixed air (conservative).
- Flow purge of a chamber to a target O2: n = ln(C0 / C_target) chamber volumes (perfect mixing; real chambers need
  more, estimate x1.5).
- Exposure limits: OSHA PEL / NIOSH REL / ACGIH TLV as listed in LIMITS below with their URLs.
- Fume formation rates: FFR below, each with its source or "estimate".
- Capture hood airflow: Dalla Valle, Q = V (10 x^2 + A) for a plain hood, 0.75 of that flanged (ACGIH Industrial
  Ventilation manual), with capture velocity 100 fpm (0.51 m/s) for welding (OSHA 29 CFR 1910.252(c)(3),
  https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.252).
- HEPA: >= 99.97 % at 0.3 um (OSHA 1910.134(b) definition of a HEPA filter).
"""
from __future__ import annotations

import csv
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"

O2_AIR = 0.209
FT3 = 0.0283168
ROOM_M3 = 25.8 * 31.4 * 9.0 * FT3   # 206 m3: public-plan floor, assumed 9 ft ceiling (see header)
SPACES_M3 = {"CB 154 (206 m3)": ROOM_M3, "containment enclosure (37 m3)": 1300 * FT3}

RELEASES_M3 = {                     # instant releases (gas at ~1 atm)
    "size-300 argon cylinder (~336 ft3)": 336 * FT3,
    "two size-300 cylinders on a manifold": 2 * 336 * FT3,
    "180 L liquid argon cylinder (~5,048 ft3 gas)": 5048 * FT3,
    "1 m3 argon-filled chamber opened": 1.0,
}
FLOWS_LPM = {                       # continuous argon into the room, L/min
    "laser DED nozzle (carrier + shield), estimate": 20.0,
    "arc DED shielding + trailing shield, estimate": 30.0,
    "atomizer purge (up to 100 L/min per the LPBF safety kit notes)": 100.0,
    "DED glovebox flow purge, estimate": 200.0,
}
ACH = (0.0, 2.0, 6.0)               # room air changes per hour of fresh air (0 = HVAC off at night; 6 typical lab)

# Exposure limits in mg/m3 (8 h TWA unless noted). NIOSH Pocket Guide pages give REL and PEL; OSHA's Occupational
# Chemical Database pages (osha.gov/chemicaldata/<id>) quote the ACGIH TLV with its year.
LIMITS = {
    "Cu fume": {"OSHA PEL": 0.1, "NIOSH REL": 0.1, "ACGIH TLV": 0.2,
                "url": "https://www.cdc.gov/niosh/npg/npgd0151.html; TLV https://www.osha.gov/chemicaldata/1031"},
    # ACGIH: elemental Ni 1.5 (inhalable); insoluble inorganic compounds (NiO in fume) 0.2 (inhalable)
    "Ni (metal, insoluble)": {"OSHA PEL": 1.0, "NIOSH REL": 0.015, "ACGIH TLV": 0.2,
                              "url": "https://www.cdc.gov/niosh/npg/npgd0445.html; TLV https://www.osha.gov/chemicaldata/509"},
    "Mn fume": {"OSHA PEL": 5.0, "NIOSH REL": 1.0, "ACGIH TLV": 0.02,
                "url": "https://www.cdc.gov/niosh/npg/npgd0379.html; TLV https://www.osha.gov/chemicaldata/501"},
    # Al welding fume: NIOSH REL 5 (npgd0023), no OSHA PEL for the fume (respirable Al dust PEL 5, npgd0022);
    # ACGIH respirable 1 mg/m3 not confirmed (estimate)
    "Al (welding fume/respirable)": {"OSHA PEL": 5.0, "NIOSH REL": 5.0, "ACGIH TLV": 1.0,
                                     "url": "https://www.cdc.gov/niosh/npg/npgd0023.html; https://www.cdc.gov/niosh/npg/npgd0022.html"},
    "Fe oxide fume": {"OSHA PEL": 10.0, "NIOSH REL": 5.0, "ACGIH TLV": 5.0,
                      "url": "https://www.cdc.gov/niosh/npg/npgd0344.html; TLV https://www.osha.gov/chemicaldata/206"},
}

# Alloy compositions, wt % (nominal: C71500, C70600, C95800; copper.org / ASTM nominal values as in the PR 245 survey)
ALLOYS = {
    "CuNi 70/30 (C71500)": {"Cu fume": 0.69, "Ni (metal, insoluble)": 0.30, "Mn fume": 0.007, "Fe oxide fume": 0.006},
    "CuNi 90/10 (C70600)": {"Cu fume": 0.88, "Ni (metal, insoluble)": 0.10, "Mn fume": 0.005, "Fe oxide fume": 0.014},
    "NAB (C95800)": {"Cu fume": 0.81, "Al (welding fume/respirable)": 0.09, "Ni (metal, insoluble)": 0.045,
                     "Fe oxide fume": 0.04, "Mn fume": 0.013},
}
MN_ENRICH = 3.0                     # estimate: Mn boils far lower than Cu and Ni, so the fume carries more of it

# Fume formation rate (g/min), low / high, by route.
# - GMAW/CMT: Keane et al. 2014, https://doi.org/10.1093/annhyg/meu007 (mild steel): CMT 34.8 mg/min (0.92 mg per g of
#   wire), pulsed spray 89 mg/min (1.5 mg/g), axial spray 212 mg/min, spray mode up to ~390 mg/min; Castner 1994,
#   https://www.osti.gov/biblio/115455: steady-current GMAW 0.2-0.8 g/min. No Cu or CuNi wire rate was found, so the
#   high end is the pulsed-spray steel value x3 (estimate: Cu boils lower than Fe, and Mn and Al enrich the fume).
# - Laser powder DED: no mass emission rate was found. van Ree et al. 2023, https://doi.org/10.3390/ijerph20136206,
#   report 1e6-1e9 submicron particles/min (IN718, LENS and LMD); Kugler et al. 2021,
#   https://doi.org/10.1016/j.sab.2021.106110, 71.7 ug/m3 at the sampling point for 361 W cladding at 5.3 g/min powder.
#   The rate below is an estimate (0.5-2 % of a 5-15 g/min powder feed ends as fume).
# - GTAW and PTA: no rate found; estimates, below GMAW (no metal transfer through the arc for TIG).
FFR_G_MIN = {
    "laser powder DED, 1-2 kW (estimate: 0.5-2 % of a 5-15 g/min powder feed ends as fume)": (0.025, 0.30),
    "GTAW (TIG) wire DED, 150-250 A (estimate)": (0.005, 0.05),
    "PTA powder/wire DED, 100-200 A (estimate)": (0.01, 0.10),
    "pulsed GMAW / CMT wire DED, 120-200 A (Keane 2014 steel CMT 0.035; pulsed spray 0.089 x3 for Cu alloys)": (0.035, 0.27),
}
MIXING_K = 5.0                      # estimate: room mixing safety factor (3-10 is the usual range for dilution design)
CAPTURE_V = 0.51                    # m/s = 100 fpm (OSHA 1910.252(c)(3))
HEPA_EFF = 0.9997


def o2_instant(vg: float, v: float = ROOM_M3) -> tuple[float, float]:
    return O2_AIR * v / (v + vg), O2_AIR * max(0.0, 1 - vg / v)


def o2_t(t_min: float, qg_lpm: float, ach: float, v: float = ROOM_M3) -> float:
    qv = ach * v / 60.0                      # m3/min
    qg = qg_lpm / 1000.0
    css = O2_AIR * qv / (qv + qg)
    return css + (O2_AIR - css) * math.exp(-(qv + qg) * t_min / v)


def time_to(c_target: float, qg_lpm: float, ach: float, v: float = ROOM_M3) -> float:
    qv = ach * v / 60.0
    qg = qg_lpm / 1000.0
    css = O2_AIR * qv / (qv + qg)
    if css >= c_target:
        return math.inf
    return -v / (qv + qg) * math.log((c_target - css) / (O2_AIR - css))


def purge_volumes(c_target_ppm: float) -> float:
    return math.log(O2_AIR * 1e6 / c_target_ppm)


def dalla_valle_m3s(x_m: float, a_m2: float, v: float = CAPTURE_V, flanged: bool = True) -> float:
    return (0.75 if flanged else 1.0) * v * (10 * x_m ** 2 + a_m2)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    rows: list[dict] = []
    md: list[str] = ["# Argon and fume screening for the copper DED routes\n",
                     "Written by `custom-ded/safety/gas_fume.py`. Room: CB 154 taken as 7 x 9 x 3.5 m = "
                     f"{ROOM_M3:.0f} m³ (estimate). Inputs and sources are in the script's header.\n"]

    def add(part, quantity, value, unit, basis):
        rows.append({"part": part, "quantity": quantity,
                     "value": f"{value:.4g}" if isinstance(value, float) else value, "unit": unit, "basis": basis})

    # A1 instant releases
    md.append("## A1. Instant release into the room (no ventilation)\n")
    md.append("| Release | Gas | Space | O2 mixed | O2 if unmixed air is pushed out |")
    md.append("|---|---|---|---|---|")
    for name, vg in RELEASES_M3.items():
        for sp, v in SPACES_M3.items():
            mixed, worst = o2_instant(vg, v)
            md.append(f"| {name} | {vg:.1f} m³ | {sp} | {mixed * 100:.1f} % | {worst * 100:.1f} % |")
            add("A1", f"O2 after instant release: {name}, {sp}", mixed * 100, "% (mixed)", "0.209 V/(V+Vg)")
            add("A1", f"O2 after instant release, conservative: {name}, {sp}", worst * 100, "%", "0.209 (1 - Vg/V)")
    md.append("")
    md.append("A failed regulator lets a size-300 cylinder out at ~3,600 L/min, so it empties in "
              f"{336 * FT3 / 3.6:.1f} min and counts as an instant release. In the room one cylinder can't make the "
              "air deficient, but a liquid cylinder can; in the containment enclosure one cylinder can. The room "
              "falls below 19.5 % once more than "
              f"{ROOM_M3 * (1 - 0.195 / O2_AIR):.0f} m³ escapes. Argon is 1.38 times as dense as air, so it pools "
              "low before it mixes; the numbers above are room averages, and a pit, a floor trench or the inside "
              "of a chamber can be far lower.\n")

    # A2 continuous flows
    md.append("## A2. Continuous argon into the room\n")
    md.append("| Flow | ACH | O2 steady state | Time to 19.5 % | Time to 18 % | O2 after 8 h |")
    md.append("|---|---|---|---|---|---|")
    for name, q in FLOWS_LPM.items():
        for ach in ACH:
            qv = ach * ROOM_M3 / 60
            css = O2_AIR * qv / (qv + q / 1000) if qv > 0 else 0.0
            t195, t18 = time_to(0.195, q, ach), time_to(0.18, q, ach)
            o8 = o2_t(480, q, ach)
            fmt = lambda t: "never" if math.isinf(t) else (f"{t:.0f} min" if t < 120 else f"{t / 60:.1f} h")
            css_txt = "falls toward 0 (no fresh air)" if ach == 0 else f"{css * 100:.2f} %"
            md.append(f"| {name}: {q:g} L/min | {ach:g} | {css_txt} | {fmt(t195)} | {fmt(t18)} | {o8 * 100:.1f} % |")
            add("A2", f"time to 19.5 % O2, {q:g} L/min, {ach:g} ACH", t195 if not math.isinf(t195) else "never", "min",
                "well-mixed room")
            add("A2", f"O2 after 8 h, {q:g} L/min, {ach:g} ACH", o8 * 100, "%", "well-mixed room")
    md.append("")
    md.append("With the room ventilated (2-6 ACH) no process flow takes the room average below 19.5 %. With the "
              "HVAC off (nights, setbacks, a fan failure), a 200 L/min chamber purge vented into the room gets there "
              "in about an hour and the atomizer's 100 L/min purge in about 2.5 h, so the purge and exhaust go to the building "
              "exhaust, not the room, and an O2 monitor closes the argon supply.\n")

    # A3 purge gas
    md.append("## A3. Argon to purge a chamber (flow purge, perfect mixing x 1.5)\n")
    md.append("| Chamber | to 1000 ppm O2 | to 100 ppm O2 | to 10 ppm O2 |")
    md.append("|---|---|---|---|")
    for name, vol in (("0.25 m³ glovebox", 0.25), ("1 m³ glovebox", 1.0), ("8 m³ walk-in cobot cell (2x2x2 m)", 8.0)):
        vals = [1.5 * vol * purge_volumes(c) for c in (1000, 100, 10)]
        md.append(f"| {name} | {vals[0]:.1f} m³ | {vals[1]:.1f} m³ | {vals[2]:.1f} m³ |")
        for c, v in zip((1000, 100, 10), vals):
            add("A3", f"argon to purge {name} to {c} ppm", v, "m3", "1.5 ln(C0/C) volumes; estimate factor")
    md.append("")
    md.append(f"A size-300 cylinder holds {336 * FT3:.1f} m³, so one cylinder purges a 1 m³ glovebox about once "
              "(to 100 ppm). Purging a walk-in cell is neither practical nor safe: a person must never enter an "
              "argon-filled enclosure, so a cobot cell uses local shielding (nozzle, trailing shield, a small "
              "tent) and not a purged room.\n")

    # A4 argon per working day (estimate: 6 h of deposition, one purge a day)
    md.append("## A4. Argon per working day (6 h of deposition and one purge, estimate)\n")
    md.append("| Route | Process flow | Purge | Argon a day | Size-300 cylinders a day |")
    md.append("|---|---|---|---|---|")
    cyl = 336 * FT3
    for name, lpm, vol in (("laser powder DED, 0.25 m³ chamber", 20.0, 0.25), ("laser powder DED, 1 m³ glovebox", 20.0, 1.0),
                           ("arc wire DED, local shielding only", 30.0, 0.0)):
        purge = 1.5 * vol * purge_volumes(100) if vol else 0.0
        day = lpm / 1000 * 360 + purge
        md.append(f"| {name} | {lpm:g} L/min | {purge:.1f} m³ to 100 ppm | {day:.1f} m³ | {day / cyl:.1f} |")
        add("A4", f"argon a day: {name}", day, "m3", "6 h x flow + one purge to 100 ppm (x1.5); estimate")
    md.append("")
    md.append("A liquid cylinder (143 m³) would last 8-14 such days, which is why labs choose it, and why its place "
              "(outside the room, or on the O2 monitor's shutoff) matters.\n")

    # B fume
    md.append("## B1. Fume: how much must be captured\n")
    md.append(f"Allowed escape into the room = limit x fresh air / K, with K = {MIXING_K:g} (estimate) for imperfect "
              "mixing. Fume composition = alloy composition, with Mn enriched x3 (estimate).\n")
    md.append("| Route (fume rate, high) | CuNi 70/30: Cu vs OSHA PEL | CuNi 70/30: Ni vs NIOSH REL | "
              "CuNi 70/30: Mn vs ACGIH TLV | NAB: Cu vs OSHA PEL | NAB: Ni vs NIOSH REL | NAB: Mn vs ACGIH TLV |")
    md.append("|---|---|---|---|---|---|---|")
    q6 = 6 * ROOM_M3 / 60.0           # m3/min
    pick = (("Cu fume", "OSHA PEL"), ("Ni (metal, insoluble)", "NIOSH REL"), ("Mn fume", "ACGIH TLV"))
    for route, (ffr_lo, ffr_hi) in FFR_G_MIN.items():
        cells = []
        for alloy, comp in ALLOYS.items():
            for el, frac in comp.items():
                f = frac * (MN_ENRICH if el.startswith("Mn") else 1.0)
                g_mg_min = ffr_hi * 1000 * f
                for lim_name in ("OSHA PEL", "NIOSH REL", "ACGIH TLV"):
                    lim = LIMITS[el][lim_name]
                    allowed = lim * q6 / MIXING_K          # mg/min
                    need = max(0.0, 1 - allowed / g_mg_min)
                    hepa_out = g_mg_min * (1 - HEPA_EFF)
                    add("B1", f"capture needed: {route} | {alloy} | {el} | {lim_name}", need * 100, "%",
                        f"FFR {ffr_hi} g/min; {el} {g_mg_min:.3g} mg/min; allowed escape {allowed:.3g} mg/min at 6 ACH, "
                        f"K {MIXING_K:g}; after HEPA {hepa_out:.3g} mg/min; limit {lim} mg/m3; {LIMITS[el]['url']}")
                    if alloy != "CuNi 90/10 (C70600)" and (el, lim_name) in pick:
                        cells.append((alloy, el, need, g_mg_min, allowed, hepa_out))
        order = [(a, e) for a in ("CuNi 70/30 (C71500)", "NAB (C95800)") for e, _ in pick]
        by = {(c[0], c[1]): c for c in cells}
        md.append(f"| {route.split(' (')[0]} ({ffr_hi:g} g/min) | "
                  + " | ".join(f"{by[k][2] * 100:.1f} % ({by[k][3]:.1f} mg/min in, {by[k][4]:.2f} allowed)"
                               + ("" if by[k][5] < by[k][4] else " HEPA alone short") for k in order) + " |")
    md.append("")
    md.append("Every route needs the fume captured at the source (or the process sealed in a chamber) with well over "
              "99 % efficiency for Ni-bearing alloys against the NIOSH REL; general room ventilation alone can't do "
              "it. A sealed laser-DED chamber exhausted through a HEPA filter to the building exhaust meets it; an "
              "open arc on a cobot needs an extracting torch plus a hood or a ventilated enclosure.\n")

    room_ft3 = ROOM_M3 / FT3
    md.append("**OSHA 1910.252(c)(2) for the arc routes.** Mechanical ventilation is required when welding in a space "
              f"of less than 10,000 ft³ per welder or under a ceiling lower than 16 ft. CB 154 is about {room_ft3:,.0f} ft³ "
              "with a ~9 ft ceiling, so both triggers apply: 2,000 CFM of general ventilation per welder, unless local "
              "exhaust hoods or booths per (c)(3) (100 fpm toward the hood at the arc) or airline respirators are "
              "used. The local-exhaust route is the practical one.\n")
    add("B1", "CB 154 volume", room_ft3, "ft3", "206 m3; OSHA 1910.252(c)(2) trigger is < 10,000 ft3 per welder")
    md.append("## B2. Capture hood and enclosure airflow\n")
    md.append("| Case | Airflow |")
    md.append("|---|---|")
    for x in (0.15, 0.3):
        for a in (0.03, 0.06):
            q = dalla_valle_m3s(x, a)
            md.append(f"| flanged hood, {a * 1e4:.0f} cm² face, arc at {x * 100:.0f} cm, 100 fpm | {q * 2118.88:.0f} CFM "
                      f"({q * 3600:.0f} m³/h) |")
            add("B2", f"flanged hood {a} m2 at {x} m", q * 2118.88, "CFM", "Dalla Valle x 0.75, 100 fpm")
    for dist_in, cfm, duct in ((5, 150, 3.0), (7, 275, 3.5), (9, 425, 4.5), (11, 600, 5.5)):
        md.append(f"| OSHA 1910.252(c)(3)(i) table: hood {dist_in - 1}-{dist_in + 1} in from the arc, {duct:g} in duct | "
                  f"{cfm} CFM |")
        add("B2", f"OSHA 1910.252(c)(3)(i) hood {dist_in - 1}-{dist_in + 1} in from arc", float(cfm), "CFM", "OSHA table")
    for openings in (0.05, 0.2):
        q = openings * CAPTURE_V
        md.append(f"| ventilated arc enclosure, {openings:g} m² of openings at 100 fpm inflow | {q * 2118.88:.0f} CFM |")
        add("B2", f"enclosure with {openings} m2 openings at 100 fpm", q * 2118.88, "CFM", "Q = V A")
    for lpm in (20, 200):
        md.append(f"| sealed argon chamber exhaust = purge flow {lpm} L/min | {lpm / 1000 * 35.3147:.1f} CFM |")
    md.append("")
    md.append("HEPA (99.97 % at 0.3 µm, higher for the ultrafine fume) after a spark arrestor and pre-filter cuts "
              "each element's escape by a factor of about 3,000, which puts every case in B1 under its allowed escape "
              "(per element, out/gas_fume.csv) if the hood or enclosure catches the fume in the first place. Ducting "
              "the exhaust out of the building is still the better choice, because the same duct carries the argon.\n")

    with open(OUT / "gas_fume.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    (OUT / "gas_fume.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
