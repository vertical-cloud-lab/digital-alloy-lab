#!/usr/bin/env python3
"""Chapter 8, v2.1 (issue 476): the beats the Dec 18 purchases and the Dec 19 review changed.

build_storyboard.py still builds v2's beats; its main() calls apply() before writing storyboard.json. Sources, on
PR 294's branch at es.BASE21 (ef2f433):

- budget-35k/bought.csv and README.md row 15: no RTC4 and no PC were bought; both are bought later, and only if the
  scan controller board misses its Jan 12 bench gate;
- shop/rubber-duck-dec18.md section 5: loop R (the laser alone on the chiller's line behind a Procon booster whose
  relief is set to 35 psi, the head on a needle-valved branch of about 1 L/min, the dump on tap water), the chiller
  pick (Boss's CW-6000, else the CW-5200; neither bought), the FS-380 on the laser's line in series with the chiller's
  alarm on WATER_OK, and circuit C's 10.2 A; section 10: $787 of headroom after round 2.
"""
from __future__ import annotations


def F(k, v, tag=None):
    d = {"k": k, "v": v}
    if tag:
        d["tag"] = tag
    return d


def lst(title, rows):
    return {"type": "list", "title": title, "rows": [dict(text=t, value=v, **({"tag": g} if g else {}))
                                                    for t, v, g in rows]}


LOOP_R = lst("Loop R (review section 5)", [
    ("The laser alone on the chiller's line, behind the Procon booster", "", "source"),
    ("Booster relief: cracks at 35 psi", "2.4 bar", "source"),
    ("The laser's inlet then reads", "2.0-2.3 bar", "model"),
    ("A blocked laser line: the inlet reads", "2.64-2.88 bar", "model"),
    ("IPG's window at the laser's inlet", "1.5-3.5 bar", "source"),
    ("The head: a needle-valved branch with a spinner", "about 1 L/min", "model"),
    ("The dump: on tap water, apart from the chiller", "2.84 L/min or more", "source"),
    ("FS-380 on the laser's line, in series with the chiller's alarm", "WATER_OK", "source")])


def edits() -> dict:
    E = {}
    E["8.0005"] = ("What the cap changes for service", dict(
        facts=[F("Bought Dec 18", "12 orders, $8,820", "source"), F("Now total, Dec 19", "$34,213", "model"),
               F("Under the cap by", "$787", "model"), F("Later lines", "30", "source"), F("Cap", "$35,000", "source")],
        rows={5: {"text": "No Windows PC and no RTC4: bought only if the board misses Jan 12"}}))
    E["8.0014"] = ("Before each build: the chiller, under 3.5 bar", dict(
        gap="Not bought yet: the chiller (Boss CW-6000 or CW-5200) and loop R's booster and relief (Jan 4 list)",
        say="Start the chiller and check it flows before the laser comes on. The used laser takes 1.5 to 3.5 bar at "
            "its inlet. The review's loop R puts the laser alone on the chiller's line, behind a booster whose "
            "relief cracks at 35 P S I, so the inlet reads 2.0 to 2.3 bar, and still under 2.9 if the line "
            "blocks. Read the gauge at the laser's inlet before every build. Neither the chiller nor the booster "
            "is bought yet.",
        visual=LOOP_R,
        facts=[F("Chiller", "CW-6000DN ruled out; pick not bought", "gap"), F("Set point", "22 °C, constant mode", "estimate"),
               F("Laser's inlet", "1.5-3.5 bar (IPG)", "source"), F("Relief", "35 psi (2.4 bar)", "source"),
               F("Inlet, loop R", "2.0-2.3 bar", "model"), F("Line blocked", "2.64-2.88 bar", "model")]))
    E["8.0019"] = ("During the build: what stops it", dict(
        rows={4: {"text": "Cooling string: the laser line's flow switch and the chiller's alarm"}}))
    E["8.0034"] = ("The chiller: fill, set, and its alarm", dict(
        say="The chiller's own service is short: distilled water to the green band, constant temperature at 22 "
            "degrees, never the mode that follows the room. Its alarm is in series with the flow switch on the "
            "laser's line, so any alarm stops the laser, and the booster runs only while the chiller's alarm "
            "contact is closed. It draws 10.2 amps or less on its own circuit.",
        visual=lst("The chiller, on loop R (review section 5)", [
            ("Fill: distilled water to the level gauge's green band", "", "source"),
            ("Mode: constant temperature, not intelligent", "22 °C", "estimate"),
            ("Booster relief, on its gauge", "35 psi", "source"),
            ("Alarm contact + the laser line's FS-380, in series", "WATER_OK", "source"),
            ("The booster's motor: only while the alarm contact is closed", "relay", "source"),
            ("Circuit C: the chiller draws", "10.2 A or less", "source"),
            ("Coolant and filter", "6 months", "source")]),
        facts=[F("Chiller", "Boss CW-6000 or CW-5200, not bought", "gap"), F("Fault", "COOLING_FAULT", "source"),
               F("Laser line switch", "Gems FS-380, Jan 4 list", "source"), F("Current", "10.2 A or less", "source")]))
    E["8.0038"] = ("Falling back to the RTC4", dict(
        say="If the board misses its January 12 bench gate, buy a used R T C four card, about a week, and put it in "
            "a Windows P C: C A E D M's, or a refurbished tower bought in 3 to 7 days. Neither was bought on "
            "December 18. Test the card inside its return window, and keep that P C off automatic updates.",
        facts=[F("RTC4 card", "not bought: about $400, later", "source"), F("Bought if", "the board misses Jan 12", "source"),
               F("Lead", "about a week, used", "estimate"), F("PC", "CAEDM's, or $414.99 in 3-7 days", "source"),
               F("Forced reboot kills", "a 10-20 h build", "source")],
        caption="An RTC4 card (v4; not bought: the fallback)"))
    E["8.0041"] = ("Spares bought now", dict(
        say="Under the cap, few spares are bought: 2 cover slides with the window, and 4 spare scan boards. The "
            "R T C four card isn't one of them now: it is bought only if the board fails its gate. The rest of the "
            "plan's spares wait.",
        facts=[F("Plan's spares", "$6,000–12,000", "estimate"), F("Left under the cap", "$787 (Dec 19)", "model"),
               F("Cheapest to bring forward", "a second Pi card, $22", "source")],
        rows={2: {"text": "RTC4 card: the fallback, bought only if the board misses Jan 12", "value": "$400, later"}}))
    E["8.0042"] = ("The plan's spares: what waits (1 of 2)", dict(
        say="The optics and the laser wait: a spare window, lens, scan head and a second used laser. The R T C four "
            "card waits too: it is bought only if the scan board misses its gate."))
    E["8.0051"] = ("Risks that would show up as faults", dict(
        trows={2: ["Chiller line pressure", "loop R: 2.0-2.3 bar, 2.64-2.88 blocked", "under IPG's 3.5 bar", "risk 3"],
               5: ["The scan board on the bench", "not run yet", "RTC4 and a PC, bought then", "CTL-10"]},
        ttags={2: "model"}))
    E["8.0055"] = ("The laser: diagnose", dict(
        rows={4: {"text": "The gauge at the laser's inlet (loop R)", "value": "2.0-2.3 bar"}}))
    E["8.0072"] = ("10 · The chiller stops, or pushes too hard", dict(
        say="The laser is cooled by a chiller beside the machine, not the building's water. If it stops, the laser "
            "stops: safe, but the build is lost or held. If a line blocks, the booster's relief keeps the laser's "
            "inlet under 2.9 bar, against I P G's 3.5. Which chiller is still open: Boss Laser's C W six thousand, "
            "or the C W fifty-two hundred.",
        visual=LOOP_R,
        facts=[F("Chiller", "Boss CW-6000 or CW-5200, not bought", "gap"), F("Load", "1.2-1.5 kW", "estimate"),
               F("Fault", "COOLING_FAULT: may hold", "source"), F("Ride-through", "not computed for the chiller", "gap"),
               F("Days a year, as studied", "2.9 → 0.9 d", "model")]))
    E["8.0073"] = ("Cooling: diagnose and fix", dict(
        facts_set={"Chiller bought now": F("Chiller", "not bought: $747 or $1,395", "source"),
                   "Laser's flow, bucket test": F("Laser's flow, loop R", "3.7-6.1 L/min", "model")}))
    E["8.0087"] = ("What this chapter still lacks", dict(
        rows={6: {"text": "The chiller and loop R's booster: on the Jan 4 list; the nozzle's cleaning"}}))
    E["8.0088"] = ("Where the files disagree", dict(
        rows={1: {"value": "$787 under (Dec 19); $971 (PR 562)", "tag": "model"}}))
    return E


def apply(beats: list[dict]) -> list[dict]:
    E = edits()
    seen = set()
    for b in beats:
        if b["id"] not in E:
            continue
        want, ch = E[b["id"]]
        assert b["heading"] == want, (b["id"], want, b["heading"])
        for k in ("say", "gap", "visual", "facts"):
            if k in ch:
                b[k] = ch[k]
        if "caption" in ch:
            b["visual"] = dict(b["visual"], caption=ch["caption"])
        for k, f in (ch.get("facts_set") or {}).items():
            assert any(x["k"] == k for x in b["facts"]), (b["id"], k)
            b["facts"] = [f if x["k"] == k else x for x in b["facts"]]
        for i, r in (ch.get("rows") or {}).items():
            b["visual"]["rows"][i] = dict(b["visual"]["rows"][i], **r)
        for i, r in (ch.get("trows") or {}).items():
            b["visual"]["rows"][i] = r
        for i, t in (ch.get("ttags") or {}).items():
            b["visual"]["tags"][i] = t
        b["v21"] = "changed"
        seen.add(b["id"])
    assert seen == set(E), set(E) - seen
    return beats
