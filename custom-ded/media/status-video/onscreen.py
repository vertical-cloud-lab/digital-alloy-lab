"""Every number the slides draw (issue 524), with the committed file and the exact text it comes from. slides.py
draws these values and nothing else; factcheck.py checks each quote against the study as merged on `main`
(scenes.STUDY). The committed figures shown whole (melt-pool, twin, Pareto) carry their own numbers and are not
repeated here.
"""
from __future__ import annotations

README = "custom-ded/README.md"
DEC = "custom-ded/decisions.md"
PINGS = "custom-ded/pings/README.md"
CMP = "custom-ded/compare/README.md"


def F(say, src, quote):
    return dict(say=say, src=src, quote=quote)


V = {
    # title card
    "issue": (469, F("Issue 469", README, "(issue 469)")),
    "pr": (471, F("PR 471", PINGS, "PR 471")),
    # weeks to first part (compare/README.md, the comparison table's "Time to first part" row)
    "lpbf_weeks": ((4.7, 6.7, 15.1), F("6.7 weeks (4.7–15.1)", CMP,
                                       "first sub-size E8 bars 6.7 working weeks from the order (4.7-15.1)")),
    "ded_weeks_1": ((13.8, 21.3, 38.0), F("21.3 weeks (13.8–38.0), one student", CMP,
                                          "first dense wall 21.3 weeks (13.8-38.0) with one student at 20 h a week")),
    "ded_weeks_2": (15.0, F("15.0 weeks with two students", CMP, "15.0 with two students")),
    "lpbf_allin": (75500, F("$75,500 all-in", README, "It costs about $75,500 all-in")),
    # not ready
    "bom_est": ((34, 75), F("34 of 75 BOM lines", README, "34 of its 75 BOM lines are still estimates")),
    "cad_env": ((52, 82), F("52 of 82 machine parts", README, "52 of the 82 machine parts in its CAD are still envelopes")),
    "circuit": (("208 V", "40 A"), F("208 V, 40 A circuit", README, "a new 208 V 40 A two-pole circuit")),
    # CAD
    "height_base": (2142, F("2,142 mm tall", README, "is 2,142 mm tall (over the 2.0 m target)")),
    "mass": (625, F("about 625 kg (estimate)", README, "weighs about 625 kg (estimate)")),
    "height_rack": (1992, F("1,992 mm tall", README, "the machine is 1,992 mm tall")),
    "clashes": (0, F("0 clashes in 7 build states", README, "with 0 clashes in 7 build states")),
    "rack_clash": (0, F("rack variant: 0 clashes, 200 mm fiber bend", README, "It has 0 clashes and a 200 mm fiber bend")),
    # cost, $ low / expected / high
    "cost_lpbf": ((60500, 75500, 92000), F("LPBF all-in $60,500 / $75,500 / $92,000", CMP,
                                           "$60,500 / $75,500 / $92,000 all-in")),
    "cost_ded": ((41500, 73500, 153500), F("CuDED-1 all-in $41,500 / $73,500 / $153,500", CMP,
                                           "CuDED-1 in the fast track's model $41,500 / $73,500 / $153,500")),
    "cost_bom": ((25000, 54500, 171500), F("CuDED-1 audited BOM $25,000 / $54,500 / $171,500", README,
                                           "**$25,000 low / $54,500 expected / $171,500 high**")),
    "not_carried": ((6000, 8000), F("not carried: about $6,000–8,000", README, "Together they come to about $6,000–8,000")),
    # melt pool takeaway
    "ir_1kw": ("1 kW", F("1 kW IR covers CuNi and NAB walls, CuNi pads on a 200–400 °C plate", README,
                         "So 1 kW covers naval-alloy walls, and CuNi pads on a 200–400 °C plate")),
    # safety
    "hazard_m": ((70, 118), F("70–118 m", README, "stay above the eye limit for 70–118 m")),
    "backrefl_w": ((810, 970), F("810–970 W", README, "can return 810–970 W toward the fiber")),
    "tilt": ((3, 6), F("3–6° head tilt", README, "a 3–6° head tilt and a return photodiode")),
    "fume": ((97, 99.9), F("97–99.9 %", README, "Nickel fume needs 97–99.9 % capture at the source")),
    # twin footnote
    "twin_hours": (40, F("40 hours a week of people", README, "with the same 40 hours a week of people")),
    "twin_feeders": (5, F("five feeders", README, "The twin assumes the five feeders that reach the whole box")),
    # feeders (decisions.md, decision 5)
    "reach": (((3, 5), 40, 100), F("3 feeders 3–5 %, best 4 40 %, 5 100 %", DEC,
                                   "Three feeders reach 3–5 % of the Cu-Ni-Al-Fe-Mn box, the best four 40 %, five 100 %")),
    "two_more": (6500, F("two more disc feeders: about $6,500", README, "Two more disc feeders cost about $6,500")),
    "stops_at_four": (4, F("the design stops at four channels", README, "since the design stops at four")),
    # Pareto picks
    "mig": ((36000, 11.5), F("pulsed MIG: about $36,000, 11.5 weeks", README,
                             "about $36,000 ($15,500–80,500), of which the machine is $23,000 | 11.5 weeks")),
    "tig": ((40500, 15.6), F("TIG cold wire: about $40,500, 15.6 weeks", README, "about $40,500 ($17,500–88,500) | 15.6 weeks")),
    "ir800": ((68000, 21.3), F("800 W IR: about $68,000, 21.3 weeks", README, "about $68,000 ($37,500–148,000) | 21.3 weeks")),
    "ir800_w": (800, F("800 W", README, "800 W air-cooled IR laser")),
    # movers
    "year1": ((266, 183), F("266 against 183 in the first year from the order", README,
                            "the twin gives 266 compositions in the first year from the order with the DED first, "
                            "against 183 with the LPBF first")),
    "slip": (15, F("LPBF slipping past 15 weeks", README, "slipping past its 15-week top")),
    # pings
    "pings": ((1, 2, 3, "4–9"), F("pings 1, 2, 3 and 4–9", PINGS, "Wave B (CAD fidelity):** pings 4–9")),
    # questions
    "laser_sizes": (("1 kW", "1.5 kW"), F("1 kW or 1.5 kW", DEC, "**Laser power: 1 kW or 1.5 kW**")),
}

ONSCREEN = [(k, f) for k, (_, f) in V.items()]


def val(k):
    return V[k][0]
