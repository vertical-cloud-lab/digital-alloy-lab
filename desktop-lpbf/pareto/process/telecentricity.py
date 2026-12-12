"""Telecentricity k from LINOS's published telecentric error, and what it does to the back-reflection line.

The back-reflection model (options_data.py br_core_w; fast-track process/optics.py cats_eye) needs k, the ratio of
the chief ray's angle on the plate to the scan angle (tan u = k * theta for an f-theta lens). The fast track took
k = 0.58 to 0.86 for the LINOS 4401-288 from where its principal plane might sit, because that lens's data sheet
gives no telecentricity figure. Newer LINOS data sheets do give one: "Telecentric error (maximum deviation) DT",
calculated for a one-mirror system with the mirror at the entrance pupil (EP). The 4401-526 is the 4401-288's design
re-made for 980 nm: same housing (20.5 mm from the entrance face to flange A, M85 x 1), and the first six of its
seven focused back-reflex positions within 0.7 mm of the 288's (the seventh, about 450 mm behind the lens, differs by
6.8 mm). So its DT calibrates the 288.

Two readings of DT, since the sheets don't say where in the field it is taken:
  corner: at the scan field's corner (the largest field angle; the conservative reading, lower k)
  edge:   at the per-axis scan angle the sheet lists (higher k)
In a two-mirror head each axis pivots on its own mirror: galvo 2 (the second mirror, m2 before the lens's first
surface) for points along its axis, galvo 1 (m1 + m2 before it) for points along the other. The EP is midway.
k for a pivot d before the front principal plane is 1 - d / f, so moving the pivot by m1 / 2 shifts k by m1 / (2 f).

Run: python telecentricity.py  ->  out/telecentricity.md and out/telecentricity.json
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import options_data as D  # noqa: E402  (br_core_w, br_r_limit, NEAREST_MM)

OUT = HERE / "out"
READ = "2026-12-12T08:11Z-08:13Z"
DK = "https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/"
# LINOS F-Theta-Ronar data sheets (Excelitas, via Digi-Key), read on 2026-12-12. `face` is the entrance face's height
# above flange A (the mechanical drawing; 20.5 for the 288 and 526 housing). first surface = FFL + face - (m2 - m2m).
LENSES = {
    "4401-288-000-20": dict(f=254.4, BFL=299.1, WD=296.2, FFL=344.8, m1=25.6, m2=23.0, m2m=18.5, theta=17.7,
                            side=157.0, DT=None, face=20.5, url=DK + "1068/4401-288-000-20_2021.12-V4.pdf",
                            reflex=(14.2, 19.6, 52.6, 71.3, 72.4, 142.8, 457.8), note="the fast track's lens"),
    "4401-526-000-21": dict(f=252.7, BFL=297.1, WD=294.2, FFL=342.9, m1=25.6, m2=27.5, m2m=23.0, theta=13.6,
                            side=120.0, DT=9.8, face=20.5, url=DK + "6210/4401-526-000-21_2024.03-V1.1.pdf",
                            reflex=(14.3, 19.7, 52.8, 71.1, 71.8, 142.1, 451.0), note="the 288's design at 980 nm"),
    "4401-499-000-26": dict(f=255.0, BFL=320.0, WD=317.4, FFL=364.2, m1=13.0, m2=25.0, m2m=16.8, theta=21.2,
                            side=187.0, DT=15.5, face=None, url=DK + "1003/4401-499-000-26_2020.11-V4.pdf",
                            reflex=None, note="fused silica, LO-LENS-07"),
    "4401-508-000-26": dict(f=420.6, BFL=513.7, WD=510.9, FFL=558.9, m1=25.6, m2=24.0, m2m=17.4, theta=17.3,
                            side=254.0, DT=15.4, face=None, url=DK + "962/4401-508-000-26_2020.06-V2.pdf",
                            reflex=None, note="f = 420 fused silica, 20 mm configuration (14 mm: 15.6 at 17.7)"),
    "4401-360-000-21": dict(f=331.4, BFL=390.5, WD=387.6, FFL=442.6, m1=18.0, m2=24.0, m2m=15.0, theta=18.7,
                            side=217.0, DT=None, face=None, url=DK + "986/4401-360-000-21_2020.11-V3.pdf",
                            reflex=None, note="LO-LENS-03; no DT"),
    "4401-350-000-21": dict(f=420.5, BFL=497.1, WD=494.2, FFL=548.8, m1=30.0, m2=16.0, m2m=8.3, theta=19.8,
                            side=291.0, DT=None, face=None, url=DK + "1082/4401-350-000-21_2020.11-V3.pdf",
                            reflex=None, note="LO-LENS-04; no DT"),
}


def k_from_dt(L, reading):
    """k at the lens's own entrance pupil (the one-mirror system the sheet computes)."""
    half = L["side"] / 2
    r = half * math.sqrt(2) if reading == "corner" else half
    return math.tan(math.radians(L["DT"])) * L["f"] / r


def per_axis(k_mid, f, m1):
    """k for points along galvo 2 (pivot m1/2 nearer the lens than the EP) and galvo 1 (m1/2 farther)."""
    return dict(galvo2=k_mid + m1 / 2 / f, galvo1=k_mid - m1 / 2 / f)


def first_surface(L):
    return L["FFL"] + L["face"] - (L["m2"] - L["m2m"])


# Edmund's pages for two Jenoptik JENar f = 255 lenses, read through the lab rig at 08:21Z. Edmund gives the scan angle
# as the full angle to the field's corner (53.2 deg over 169 x 169, a 239 mm diagonal), so its telecentricity is at the
# corner, and "with scanner" includes the two-mirror head.
EDMUND = {
    "JENar 255, 1030-1080 nm (Edmund #16-772, LO-LENS-10)": dict(f=255.0, corner_deg=26.6, side=169.0, DT=14.3,
                                                                  DT_scanner=15.0, usd=1585.0, stock=6,
                                                                  url="https://www.edmundoptics.com/p/255mm-1030-1080nm-jenar-f-theta-scanning-lens/45249/"),
    "JENar Silverline 255, 1030-1080 nm (Edmund #16-770)": dict(f=255.0, corner_deg=18.0, side=114.0, DT=7.2,
                                                                 DT_scanner=7.4, usd=5970.0, stock=5,
                                                                 url="https://www.edmundoptics.com/p/255mm-1030-1080nm-jenar-silverline-f-theta-scanning-lens/45237/"),
}


def k_edmund(E, dt=None):
    return math.tan(math.radians(E["DT"] if dt is None else dt)) / math.radians(E["corner_deg"])


# The hurrySCAN 25 as the fast track draws it (cad/ft_model.py P["pivot"], from SCANLAB's own drawings; process/
# optics_v2.py v2_pupil): the Y mirror (galvo 2) 18.6 mm before the lens's first surface, the X mirror (galvo 1) 29.88
# mm beyond it (SCANLAB's beam displacement b). LINOS recommends m2 23.0 and m1 25.6 for this lens.
HEAD_AS_DRAWN = dict(m2=18.6, m1=29.88)
# SCANLAB's intelliSCAN III 20 (LO-HEAD-08): its X mirror 25.25 mm beyond the Y mirror (beam displacement, dimension a,
# in the intelliSCAN data sheet's drawing, p. 5, read 2026-12-12T10:16Z; the 2019 edition gives the same). The drawing
# doesn't dimension the beam-in height above the exit face, so where its Y mirror sits before the lens is set by the new
# mount; here it is put where the hurrySCAN 25's is.
IS3_20 = dict(m1=25.25, url="https://www.scanlab.de/sites/default/files/2025-07/SCANLAB-intelliSCAN-EN.pdf")


def transfer_288(reading, m2=None, m1=None):
    """The 526's principal plane, placed the same distance (scaled by f) below the 288's first surface; k for each
    galvo's pivot (galvo 2 at m2 before the first surface, galvo 1 at m2 + m1), and at the midway pupil."""
    a, b = LENSES["4401-526-000-21"], LENSES["4401-288-000-20"]
    m2 = b["m2"] if m2 is None else m2
    m1 = b["m1"] if m1 is None else m1
    k_a = k_from_dt(a, reading)
    z_ep_a = first_surface(a) + a["m2"] + a["m1"] / 2
    z_h_a = z_ep_a - a["f"] * (1 - k_a)
    below_a = first_surface(a) - z_h_a
    z_h_b = first_surface(b) - below_a * b["f"] / a["f"]
    k_at = lambda before_first: 1 - (first_surface(b) + before_first - z_h_b) / b["f"]   # noqa: E731
    # the second mirror's farthest distance before the first surface that keeps the Ø40's near edge under 1 uW
    k_need = (5.0 / 2) / (2 * D.NEAREST_MM["d40"]) * math.sqrt(math.log(D.R_AL * D.T_ROUND * 300.0 / D.P_CORE_LIMIT))
    m2_max = (1 - k_need) * b["f"] - (first_surface(b) - z_h_b)
    m2_kmin = (1 - D.K_MIN) * b["f"] - (first_surface(b) - z_h_b)   # where k falls to the rows' k_min (0.58)
    return dict(k_526=k_a, z_ep_526=z_ep_a, z_h_526=z_h_a, h_below_first_surface_mm=below_a, m2=m2, m1=m1,
                k_288=k_at(m2 + m1 / 2), z_ep_288=first_surface(b) + m2 + m1 / 2, z_h_288=z_h_b,
                z_first_288=first_surface(b), z_last_288=b["BFL"], k_288_galvo2=k_at(m2), k_288_galvo1=k_at(m2 + m1),
                k_needed_d40=k_need, m2_max_d40_mm=m2_max, m2_for_k_min_mm=m2_kmin)


def main():
    OUT.mkdir(exist_ok=True)
    res = dict(read_utc=READ, lenses=LENSES, transfer={}, plates={}, sheets={})
    for rd in ("corner", "edge"):
        res["transfer"][rd] = transfer_288(rd, **HEAD_AS_DRAWN)
        res["transfer"][rd + ", LINOS spacing"] = transfer_288(rd)
        res["transfer"][rd + ", intelliSCAN III 20"] = transfer_288(rd, m2=HEAD_AS_DRAWN["m2"], m1=IS3_20["m1"])
    for name, L in LENSES.items():
        if L["DT"] is None:
            continue
        res["sheets"][name] = {rd: dict(k_ep=k_from_dt(L, rd), **per_axis(k_from_dt(L, rd), L["f"], L["m1"]))
                               for rd in ("corner", "edge")}
    # the plates' nearest scanned points (options_data.NEAREST_MM), all along galvo 2 in the fast track's layout
    tr = res["transfer"]
    ks = {"fast track k_min": 0.58,
          "288 as drawn, corner, galvo 2": tr["corner"]["k_288_galvo2"],
          "288 as drawn, corner, galvo 1": tr["corner"]["k_288_galvo1"],
          "288 as drawn, edge, galvo 2": tr["edge"]["k_288_galvo2"],
          "288 as drawn, edge, galvo 1": tr["edge"]["k_288_galvo1"],
          "288 at LINOS's spacing, corner, galvo 2": tr["corner, LINOS spacing"]["k_288_galvo2"],
          "288 on the intelliSCAN III 20, corner, galvo 1": tr["corner, intelliSCAN III 20"]["k_288_galvo1"],
          "499 at its spacing, corner, galvo 2": res["sheets"]["4401-499-000-26"]["corner"]["galvo2"]}
    res["edmund"] = {n: dict(k_ep=k_edmund(E), k_ep_with_scanner=k_edmund(E, E["DT_scanner"]),
                             k_galvo2_head=k_edmund(E) + HEAD_AS_DRAWN["m1"] / 2 / E["f"]) for n, E in EDMUND.items()}
    ks["JENar 255 at its pupil (corner)"] = res["edmund"]["JENar 255, 1030-1080 nm (Edmund #16-772, LO-LENS-10)"]["k_ep"]
    ks["JENar 255 along galvo 2 (est.)"] = res["edmund"]["JENar 255, 1030-1080 nm (Edmund #16-772, LO-LENS-10)"]["k_galvo2_head"]
    ks["JENar Silverline 255 along galvo 2 (est.)"] = res["edmund"]["JENar Silverline 255, 1030-1080 nm (Edmund #16-770)"]["k_galvo2_head"]
    for lab, k in ks.items():
        res["plates"][lab] = dict(k=k, r_1uW_mm=D.br_r_limit(300.0, 5.0, k),
                                  core_W={p: D.br_core_w(r, 300.0, 5.0, k) for p, r in D.NEAREST_MM.items()})
    (OUT / "telecentricity.json").write_text(json.dumps(res, indent=1))

    t = res["transfer"]
    L288, L526 = LENSES["4401-288-000-20"], LENSES["4401-526-000-21"]
    c, e = t["corner"], t["edge"]
    md = ["# Telecentricity k from LINOS's telecentric error (back reflection)", "",
          f"Made by [`telecentricity.py`](../telecentricity.py) from LINOS data sheets read {READ} (Digi-Key). "
          "k is the ratio of the chief ray's angle on the plate to the scan angle; the back-reflection model "
          "(`options_data.py` `br_core_w`, the fast track's `optics.py` `cats_eye`) puts exp(-(2kr/(D/2))^2) of a "
          "specular return into the fiber core, so a lower k widens the circle around the lens axis where more than "
          "1 uW gets in.", "",
          "## The fast track's lens, through its 980 nm twin", "",
          f"The 4401-288's sheet gives no telecentric error. The 4401-526 is the same design for 980 nm: the same "
          f"housing, and its focused back-reflex positions ({', '.join(str(x) for x in L526['reflex'])} mm) against "
          f"the 288's ({', '.join(str(x) for x in L288['reflex'])}): the first six agree within "
          f"{max(abs(a - b) for a, b in zip(L526['reflex'][:-1], L288['reflex'][:-1])):.1f} mm, and the seventh, far "
          f"behind the lens, is {abs(L526['reflex'][-1] - L288['reflex'][-1]):.1f} mm off. Its sheet gives DT "
          f"{L526['DT']} deg over a {L526['side']:.0f} x {L526['side']:.0f} mm field (+-{L526['theta']} deg), "
          "computed for one mirror at the entrance pupil. That fixes the front principal plane; each galvo then "
          "pivots on its own mirror. The head as drawn (`cad/ft_model.py` `pivot`, from SCANLAB's hurrySCAN 25 "
          f"drawings) has the Y mirror (galvo 2) {HEAD_AS_DRAWN['m2']} mm before the lens's first surface and the X "
          f"mirror (galvo 1) {HEAD_AS_DRAWN['m1']} mm beyond it; LINOS recommends {L288['m2']} and {L288['m1']}.", "",
          "| Reading of DT | k, 526 at its pupil | principal plane below the first surface | 288 along galvo 2, as drawn "
          "(LINOS spacing) | 288 along galvo 1, as drawn (LINOS spacing) |", "|---|---:|---:|---:|---:|"]
    for rd in ("corner", "edge"):
        x, y = t[rd], t[rd + ", LINOS spacing"]
        md.append(f"| {rd} | {x['k_526']:.3f} | {x['h_below_first_surface_mm']:.1f} mm | **{x['k_288_galvo2']:.3f}** "
                  f"({y['k_288_galvo2']:.3f}) | {x['k_288_galvo1']:.3f} ({y['k_288_galvo1']:.3f}) |")
    md += ["", f"The 288's first surface is {c['z_first_288']:.1f} mm above the focus and its last {L288['BFL']} mm. "
           f"On the corner reading the principal plane sits {c['z_h_288']:.1f} mm above the focus, "
           f"{L288['BFL'] - c['z_h_288']:.1f} mm past the last surface, which a retrofocus design allows (its rear "
           f"principal plane is at f, {L288['BFL'] - L288['f']:.1f} mm past it). On the edge reading it is inside the "
           f"glass. The Ø40's near edge (10 mm) stays under 1 uW for k >= {c['k_needed_d40']:.3f}, which on the corner "
           f"reading holds while the Y mirror is no more than {c['m2_max_d40_mm']:.1f} mm before the lens's first "
           f"surface (drawn: {HEAD_AS_DRAWN['m2']}).", "",
           "## What it does at each plate's nearest point (300 W, 5 mm beam, R 0.90, 0.95 round trip)", "",
           "| k | value | 1 uW circle | " + " | ".join(f"{p} at {r} mm" for p, r in D.NEAREST_MM.items()) + " |",
           "|---|---:|---:|" + "---:|" * len(D.NEAREST_MM)]
    for lab, x in res["plates"].items():
        md.append(f"| {lab} | {x['k']:.3f} | {x['r_1uW_mm']:.1f} mm | " +
                  " | ".join(f"{w:.1e} W" for w in x["core_W"].values()) + " |")
    md += ["", "## Other LINOS sheets with a telecentric error", "",
           "| Lens | f | field | DT | k at its pupil, corner / edge | along galvo 2 at its spacing, corner |",
           "|---|---:|---|---:|---|---:|"]
    for name, s in res["sheets"].items():
        L = LENSES[name]
        md.append(f"| {name} ({L['note']}) | {L['f']} | {L['side']:.0f} x {L['side']:.0f} | {L['DT']} deg | "
                  f"{s['corner']['k_ep']:.3f} / {s['edge']['k_ep']:.3f} | {s['corner']['galvo2']:.3f} |")
    md += ["", "Jenoptik's JENar lenses on Edmund's pages (read through the lab rig at 08:21Z), where the scan angle is "
           "the full angle to the field's corner, so the telecentricity is a corner figure:", "",
           "| Lens | field | telecentricity, lens / with scanner | k at its pupil | along galvo 2, head's m1 (est.) | price, stock |",
           "|---|---|---|---:|---:|---|"]
    for n, E in EDMUND.items():
        x = res["edmund"][n]
        md.append(f"| [{n}]({E['url']}) | {E['side']:.0f} x {E['side']:.0f}, +-{E['corner_deg']} deg to the corner | "
                  f"{E['DT']} / {E['DT_scanner']} deg | {x['k_ep']:.3f} | {x['k_galvo2_head']:.3f} | "
                  f"${E['usd']:,.0f}, {E['stock']} in stock |")
    md += ["", "The plain JENar 255's corner figure (k 0.55) matches LINOS's 4401-499 and 4401-526 on the corner reading "
           "(0.535, 0.514), not on the edge reading (0.756, 0.727), which supports the corner reading. The Silverline is "
           "far more telecentric: at k about 0.46 along galvo 2 its 1 uW circle reaches "
           f"{D.br_r_limit(300.0, 5.0, res['edmund']['JENar Silverline 255, 1030-1080 nm (Edmund #16-770)']['k_galvo2_head']):.1f} mm, "
           "past the Ø40's near edge, though not the bars' or the Ø25's.", "",
           "The f = 330 and f = 420 lenses in the survey (4401-360 and 4401-350) list no telecentric error. "
           "Their k stays the scaled estimate in `options_data.py` `k_for`.", "",
           "## Reading it", "",
           f"- **Along galvo 2, where every plate's nearest point lies** (the lens axis at (0, -30)), the corner reading "
           f"gives k {c['k_288_galvo2']:.2f} with the head as drawn, a little above the fast track's 0.58: the Ø40's "
           f"near edge clears the 1 uW circle by {D.NEAREST_MM['d40'] - D.br_r_limit(300.0, 5.0, c['k_288_galvo2']):.1f} mm. "
           "The fast track's margin stands, now on published data instead of an assumed principal plane.",
           f"- **Along galvo 1 the same lens has k {c['k_288_galvo1']:.2f}** on that reading, and the circle grows to "
           f"{D.br_r_limit(300.0, 5.0, c['k_288_galvo1']):.1f} mm. Keep the plates' offset from the lens axis along "
           "galvo 2; turning the head or the plate layout by 90 degrees would put the Ø40's near edge inside it.",
           f"- **The edge reading gives k {e['k_288_galvo2']:.2f} along galvo 2** ({e['k_288_galvo1']:.2f} along galvo "
           "1), and every plate passes by 2 mm or more.",
           f"- **On the intelliSCAN III 20 (LO-HEAD-08)** the X mirror is {IS3_20['m1']} mm beyond the Y mirror "
           f"({HEAD_AS_DRAWN['m1']} on the hurrySCAN 25; [SCANLAB's data sheet]({IS3_20['url']}), p. 5). Along galvo 2 k "
           "depends only on how far the Y mirror sits before the lens's first surface, which the new mount sets. On "
           f"the corner reading the rows' k {D.K_MIN} (the Ø40's 0.5 mm margin) holds with the Y mirror within "
           f"{c['m2_for_k_min_mm']:.1f} mm of the first surface "
           f"({c['m2_for_k_min_mm'] + c['z_first_288'] - L288['FFL']:.1f} mm above flange A), and the Ø40's near edge "
           f"stays under 1 uW, with no margin left, up to {c['m2_max_d40_mm']:.1f} mm "
           f"({c['m2_max_d40_mm'] + c['z_first_288'] - L288['FFL']:.1f} mm above flange A). The hurrySCAN 25 as drawn: "
           f"{HEAD_AS_DRAWN['m2']} and {HEAD_AS_DRAWN['m2'] + c['z_first_288'] - L288['FFL']:.1f}. SCANLAB's drawing "
           "doesn't dimension the beam-in height above the exit face, so measure it on the head. With the Y mirror "
           f"where the hurrySCAN 25's is, galvo 2 keeps k {c['k_288_galvo2']:.2f} and galvo 1 rises from "
           f"{c['k_288_galvo1']:.3f} to {t['corner, intelliSCAN III 20']['k_288_galvo1']:.3f}, and its 1 uW circle "
           f"from {D.br_r_limit(300.0, 5.0, c['k_288_galvo1']):.1f} to "
           f"{D.br_r_limit(300.0, 5.0, t['corner, intelliSCAN III 20']['k_288_galvo1']):.1f} mm, still past the Ø40's "
           "near edge, so the plates' offset stays along galvo 2. All of this takes IPG's 5 mm beam: the listing's "
           "photos show an EOS 1:1.6 beam expander on the head's input, which makes it 8 mm and moves the 1 uW circle "
           f"at k {D.K_MIN} from {D.br_r_limit(300.0, 5.0, D.K_MIN):.1f} to {D.br_r_limit(300.0, 8.0, D.K_MIN):.1f} mm, "
           f"past the Ø40's near edge ({D.br_core_w(D.NEAREST_MM['d40'], 300.0, 8.0, D.K_MIN):.1e} W into the core), "
           "so the expander comes off.",
           "- First order: a point pupil, no pupil aberration, and the 526's principal plane moved to the 288 by "
           "scaling with f.",
           "- **Measure k on the real head before the first full-power layer.** With the main laser locked out, put a "
           "flat mirror on the build plane, point the guide laser at 3, 5 and 8 mm from the lens axis along each "
           "galvo, and read the return spot's offset from the outgoing beam on a card with a hole, between the "
           "collimator and the head: the offset is 2 k r (3.6 to 9.6 mm at k 0.60; farther out the head's 25 mm "
           "entrance clips the return). Ask LINOS where DT is taken."]
    (OUT / "telecentricity.md").write_text("\n".join(md) + "\n")
    for lab, x in res["plates"].items():
        print(f"{lab:24s} k {x['k']:.3f}  r_1uW {x['r_1uW_mm']:.2f} mm  d40 {x['core_W']['d40']:.1e} W")
    for rd in ("corner", "edge"):
        print(rd, {k: round(v, 3) if isinstance(v, float) else v for k, v in t[rd].items()})


if __name__ == "__main__":
    main()
