"""Scene list for the video "Copper DED: the study's answer, for the PIs" (issue 524, ping 12 of the issue 469 study).
One entry a scene: its chapter, its on-screen title, the visual (a function in slides.py, or a clip of the text-free
animation), the narration (one paragraph, spoken by Kokoro af_heart through narrate.py) and, for question cards, the
question.

Every number spoken is listed in the scene's `facts`: the words as spoken, the committed file that says it, and the
exact text in that file. `factcheck.py` checks each quote against the study as merged on `main` (PR 471, commit
STUDY below), and fails if the narration speaks a number that no fact covers. The narration never reads the screen
aloud word for word; prices over $1,000 are rounded to the nearest $500 and written in words, and acronyms are
spelled out for the voice by narrate.SAY.

    python3 scenes.py        # checks the list and writes script.md (the script, one paragraph a scene)
"""
from __future__ import annotations

import pathlib

HERE = pathlib.Path(__file__).resolve().parent
STUDY = "920f77c410b8bbc9b783b300f767adf418c7d2b5"   # main after PR 471 was merged, 2026-12-17

README = "custom-ded/README.md"
DEC = "custom-ded/decisions.md"
PINGS = "custom-ded/pings/README.md"
CMP = "custom-ded/compare/README.md"
MEDIA = "custom-ded/media/README.md"
MELT = "custom-ded/sim/meltpool/README.md"
FT = "custom-ded/fast-track/README.md"
ANIM = "custom-ded/media/cuded1-assembly-run.mp4"


def F(say, src, quote):
    return dict(say=say, src=src, quote=quote)


SCENES = [
    # ---- The question and the answer ----------------------------------------------------------------------------
    dict(id="intro", chapter="The question and the answer", title="Copper DED or aluminum LPBF first?",
         visual="title_card",
         narration=(
             "What if the lab built a custom copper DED instead of the aluminum LPBF? Here's the answer from a "
             "one-day design study. Nothing has been bought, built or quoted, and the Laser Safety Officer, EHS and "
             "Facilities haven't reviewed it."),
         facts=[F("one-day design study", README, "**Status: a one-day design study.**")],
         sources=[README]),
    dict(id="answer", chapter="The question and the answer", title="The answer", visual="answer",
         narration=(
             "The answer: don't switch; build both. The aluminum LPBF goes first, as decided, and the copper DED "
             "second. Start the DED's slow steps now, and start building it when the LPBF prints its first bars or "
             "the ONR proposal is funded, whichever comes first."),
         facts=[F("when the LPBF prints its first bars or the ONR proposal is funded, whichever comes first", CMP,
                  "when the LPBF prints its first bars or the ONR YIP is funded, whichever comes first")],
         sources=[README, DEC, CMP]),
    # ---- Why the LPBF goes first --------------------------------------------------------------------------------
    dict(id="ready", chapter="Why the LPBF goes first", title="The LPBF is ready", visual="weeks",
         narration=(
             "The LPBF goes first because it's ready. PR two ninety-four's pick prints its first sub-size tensile "
             "bars about six point seven working weeks after the order. It runs on an existing outlet, if Facilities confirms it's free, and EHS has approved "
             "the aluminum work. And the lab has no working LPBF today, while it already uses copper DED at Utah "
             "and Mines."),
         facts=[F("two ninety-four", README, "PR 294's pick prints its first sub-size tensile bars"),
                F("six point seven working weeks", README, "about 6.7 working weeks after the order")],
         sources=[README, CMP]),
    dict(id="notready", chapter="Why the LPBF goes first", title="The DED is not ready", visual="notready",
         narration=(
             "The DED isn't ready. Its first dense wall is about twenty-one to twenty-two weeks out with one student, "
             "or about fifteen with two. Thirty-four of its seventy-five bill-of-materials lines are still estimates, "
             "and fifty-two of its eighty-two machine parts are envelopes in the CAD. And its one-kilowatt laser needs "
             "a new two-oh-eight volt, forty amp circuit, or an interlocked panel on the atomizer's transformer."),
         facts=[F("about twenty-one to twenty-two weeks out with one student", README,
                  "about 21–22 weeks out with one student at 20 hours a week"),
                F("about fifteen with two", README, "or about 15 weeks with two"),
                F("Thirty-four of its seventy-five", README, "34 of its 75 BOM lines are still estimates"),
                F("fifty-two of its eighty-two", README, "52 of the 82 machine parts in its"),
                F("one-kilowatt laser", README, "Its 1 kW laser needs a new 208 V 40 A two-pole circuit"),
                F("two-oh-eight volt, forty amp", README, "a new 208 V 40 A two-pole circuit")],
         sources=[README, "custom-ded/design/out/power-budget.md"]),
    # ---- CuDED-1 --------------------------------------------------------------------------------------------------
    dict(id="clipA", chapter="CuDED-1, the leading design", title="CuDED-1, assembled from its CAD",
         visual="clip", clip=(0.0, 26.5),
         narration=(
             "This is the leading design, CuDED-1. A one-kilowatt fiber laser at ten eighty nanometers feeds a coaxial "
             "powder head with four jets. The head moves up and down on the roof of a steel box of point three eight "
             "cubic meters, which is both the Class one laser enclosure and the argon chamber. Under it, a "
             "three-hundred by three-hundred millimeter ball-screw table carries the plate, on a heater that reaches "
             "four hundred degrees Celsius."),
         facts=[F("one-kilowatt fiber laser at ten eighty nanometers", README, "A 1 kW, 1,080 nm fiber laser"),
                F("four jets", README, "on a coaxial 4-jet powder head"),
                F("point three eight cubic meters", README, "0.38 m³ steel Class 1 enclosure that is also the argon chamber"),
                F("Class one", README, "Class 1 enclosure"),
                F("three-hundred by three-hundred millimeter", README, "over a 300 × 300 mm ball-screw table"),
                F("four hundred degrees Celsius", README, "| Substrate | 400 °C heater |")],
         sources=[README, MEDIA, "custom-ded/design/architecture.md"]),
    dict(id="clipB", chapter="CuDED-1, the leading design", title="Lower bay, feeders and fiber",
         visual="clip", clip=(28.0, 54.0),
         narration=(
             "The lower bay holds the laser, the controls and the cooling. There's no chiller: building chilled water "
             "runs through a brazed-plate heat exchanger, if the supply proves cold enough and has flow to spare, "
             "neither confirmed yet. A "
             "typical build takes about two liters a minute, about thirteen percent of the atomizer's flow. Two disc "
             "feeders sit on a shelf at the side; a third, lab-built feeder that weighs its hopper, for the "
             "atomizer's half-kilogram lots, isn't drawn yet."),
         facts=[F("neither confirmed yet", README, "if the supply is near 7 °C with 2–4 L/min to spare (both unconfirmed)"),
                F("two liters a minute", README, "A typical build takes 2.0 L/min, about 13 % of the atomizer's flow"),
                F("thirteen percent", README, "about 13 % of the atomizer's flow"),
                F("Two disc feeders", README, "Two disc feeders plus a lab-built feeder that weighs its hopper"),
                F("a third", README, "CuDED-1 is designed for three (the CAD draws two)"),
                F("half-kilogram lots", README, "for the atomizer's 0.5 kg lots")],
         sources=[README, MEDIA, "custom-ded/design/architecture.md"]),
    dict(id="clipC", chapter="CuDED-1, the leading design", title="Purge, laser on, and a test wall",
         visual="clip", clip=(74.5, 100.5),
         narration=(
             "The chamber is flow-purged with argon at a hundred liters a minute, which takes twenty-five to forty "
             "minutes to reach a hundred parts per million of oxygen. The head comes down to its twelve-millimeter "
             "standoff, and the four powder jets meet two millimeters below the surface. The run is illustrative, not "
             "a simulation: it grows the CAD's sixty by ten by forty millimeter test wall, with the first layers "
             "slowed down and the rest as a time-lapse."),
         facts=[F("a hundred liters a minute", README, "Flow purge at 100 L/min"),
                F("twenty-five to forty minutes", README, "25–40 min to NAB's 100 ppm in practice"),
                F("a hundred parts per million", README, "to NAB's 100 ppm in practice"),
                F("twelve-millimeter standoff", MEDIA, "The head lowers to its 12 mm standoff"),
                F("four powder jets", MEDIA, "Four powder jets converge at the focus, 2 mm below the surface"),
                F("two millimeters below", MEDIA, "2 mm below the surface"),
                F("sixty by ten by forty", MEDIA, "60 x 10 x 40 mm wall")],
         sources=[README, MEDIA]),
    dict(id="cad", chapter="CuDED-1, the leading design", title="The CAD, and the suggested rack variant",
         visual="cad",
         narration=(
             "In the CAD, eighty-two machine parts show no clashes in seven build states. But the baseline stands "
             "two point one meters tall, over the two-meter target, and with the real laser's connectors its "
             "fiber bend shrinks to about sixty-seven millimeters, by estimate. A variant that moves the laser and "
             "controls into a rack fixes both: one thousand nine hundred ninety-two millimeters tall, with "
             "a two-hundred-millimeter bend and no clashes."),
         facts=[F("eighty-two machine parts", README, "82 machine parts plus a 19-part robot scene, with 0 clashes in 7 build states"),
                F("no clashes in seven build states", README, "with 0 clashes in 7 build states"),
                F("two point one meters tall", README, "1.3 × 0.9 m floor, 2.1 m tall"),
                F("two-meter target", README, "is 2,142 mm tall (over the 2.0 m target)"),
                F("sixty-seven millimeters", "custom-ded/cad/README.md", "leaves only a 67 mm fiber bend"),
                F("by estimate", "custom-ded/cad/README.md", "rear water, power and signal connectors (estimate)"),
                F("one thousand nine hundred ninety-two millimeters", README, "the machine is 1,992 mm tall"),
                F("two-hundred-millimeter bend and no clashes", README, "It has 0 clashes and a 200 mm fiber bend")],
         sources=[README, "custom-ded/cad/README.md"]),
    dict(id="cost", chapter="CuDED-1, the leading design", title="What it costs", visual="cost",
         narration=(
             "In the fast track's model, CuDED-1 costs about seventy-three and a half thousand dollars, close to the "
             "LPBF's seventy-five and a half thousand all-in, though the two totals aren't built the same way. The "
             "DED's range is far wider, and its audited bill of materials still leaves out about six to eight "
             "thousand dollars of known items, by estimate."),
         facts=[F("seventy-three and a half thousand dollars", README,
                  "about **$73,500 expected on the same all-in basis"),
                F("seventy-five and a half thousand all-in", README, "It costs about $75,500 all-in"),
                F("six to eight thousand", README, "Together they come to about $6,000–8,000")],
         sources=[README, CMP, FT, "custom-ded/design/audit/README.md",
                  "desktop-lpbf/pareto/README.md (PR 294's branch: the LPBF's all-in counts labor)"]),
    # ---- What it prints, and safety -------------------------------------------------------------------------------
    dict(id="meltpool", chapter="What it prints, and safety", title="What 1 kW of IR prints (melt-pool model)",
         visual="meltpool",
         narration=(
             "In the melt-pool model, copper-nickel and nickel-aluminum bronze walls need about point four to point seven kilowatts "
             "of infrared, and pads on a cold plate one point one to one point six. So one kilowatt covers the walls, "
             "and copper-nickel pads on a preheated plate. Bronze pads are one reason to take one and a half "
             "kilowatts, if the circuit allows. Pure copper walls need about two kilowatts cold, or half a kilowatt "
             "of blue. Published infrared walls used less power, so these infrared numbers are conservative."),
         facts=[F("point four to point seven kilowatts", README, "NAB walls need about 0.4–0.7 kW of IR"),
                F("one point one to one point six", README, "Pads on a cold plate need 1.1–1.6 kW"),
                F("one kilowatt covers the walls", README,
                  "So 1 kW covers naval-alloy walls, and CuNi pads on a 200–400 °C plate"),
                F("one and a half kilowatts, if the circuit allows", README, "take 1.5 kW if the circuit allows"),
                F("two kilowatts cold", README, "Pure-Cu walls need about 2 kW of IR at room temperature"),
                F("half a kilowatt of blue", README, "or about 0.5 kW of blue"),
                F("Published infrared walls used less power", README,
                  "Published IR walls ran at about 44–76 % of the model's liquid-pool power, so the IR numbers are conservative")],
         sources=[README, MELT, "custom-ded/sim/meltpool/figures/min_power_summary.png"]),
    dict(id="safety", chapter="What it prints, and safety", title="Safety shapes the machine", visual="safety",
         narration=(
             "The beam, and its mirror image off polished copper, stay above the eye limit for seventy to a hundred eighteen meters, so "
             "the enclosure must be Class one. Polished copper square to the beam can send eight hundred and ten to "
             "nine hundred and seventy watts back toward a wider fiber than CuDED-1 uses. So the study asks for a three to six "
             "degree head tilt and a return photodiode, neither designed in yet. And nickel fume needs ninety-seven to "
             "ninety-nine point nine percent capture."),
         facts=[F("seventy to a hundred eighteen meters", README, "stay above the eye limit for 70–118 m"),
                F("Class one", README, "so the enclosure must be Class 1"),
                F("eight hundred and ten to nine hundred and seventy watts", README, "can return 810–970 W toward the fiber"),
                F("three to six degree head tilt", README, "the safety study asks for a 3–6° head tilt and a return photodiode"),
                F("ninety-seven to ninety-nine point nine percent", README, "Nickel fume needs 97–99.9 % capture at the source")],
         sources=[README, "custom-ded/safety/README.md"]),
    # ---- Why the DED comes second, not never -------------------------------------------------------------------
    dict(id="twin", chapter="Why the DED comes second, not never", title="The DED is the better discovery machine",
         visual="twin",
         narration=(
             "So why build the DED at all? It's the far better discovery machine. In the campaign twin, with the "
             "same forty hours a week of people, it screens about five hundred forty compositions a year against the "
             "LPBF's thirty-three, at about fifty-three dollars of consumables each against seven hundred "
             "sixty-nine. One atomizer run of about a kilogram feeds about fifteen DED pads, while every LPBF "
             "composition needs its own atomizer lot."),
         facts=[F("forty hours a week", README, "with the same 40 hours a week of people"),
                F("five hundred forty", README, "**540 Cu-Ni-Al-Fe-Mn compositions a year against the LPBF's 33**"),
                F("thirty-three", README, "against the LPBF's 33**"),
                F("fifty-three dollars of consumables each against seven hundred sixty-nine", README,
                  "**$53 against $769** in consumables"),
                F("One atomizer run of about a kilogram", README, "one atomizer run (about 1 kg) feeds about 15 DED pads"),
                F("about fifteen DED pads", README, "feeds about 15 DED pads (10–20)")],
         sources=[README, CMP, "custom-ded/compare/img/twin.png"]),
    dict(id="feeders", chapter="Why the DED comes second, not never", title="Five feeders reach the whole box",
         visual="feeders",
         narration=(
             "The twin assumes five feeders, which reach the whole composition box. CuDED-1 is designed for three: "
             "the same count of compositions, but spread over only three to five percent of the box. Two more cost "
             "about six and a half thousand dollars, plus a fifth channel."),
         facts=[F("five feeders", README, "The twin assumes the five feeders that reach the whole box"),
                F("designed for three", README, "CuDED-1 is designed for three (the CAD draws two)"),
                F("the same count of compositions", CMP, "The count of compositions is the same; their spread is not."),
                F("three to five percent", README, "which reach 3–5 % of it"),
                F("Two more cost about six and a half thousand dollars", README, "Two more disc feeders cost about $6,500"),
                F("a fifth channel", README, "plus a fifth splitter")],
         sources=[README, DEC, "custom-ded/lab-fit/alloy-discovery.md"]),
    # ---- The fast track --------------------------------------------------------------------------------------
    dict(id="pareto", chapter="The fast track", title="Cheapest dense wall at risk ≤ 0.4 (Pareto study)",
         visual="pareto",
         narration=(
             "The Pareto study's cheapest dense copper walls, at a risk score of point four or less: for bronze or "
             "copper-nickel, pulsed MIG in a booth, about thirty-six thousand dollars and eleven and a half weeks. For pure "
             "copper, TIG with cold wire in an argon box, about forty and a half thousand. For powder-fed gradients, "
             "an eight-hundred-watt infrared laser, about sixty-eight thousand dollars and twenty-one point three "
             "weeks. Arc wire is cheapest, but it can't use the atomizer's powder, and the Mines trial gives the same "
             "walls at no capital, so the study would skip the arc machine."),
         facts=[F("point four or less", FT, "expected density of at least 99 % and risk at most 0.4"),
                F("thirty-six thousand dollars and eleven and a half weeks", README,
                  "about $36,000 ($15,500–80,500), of which the machine is $23,000 | 11.5 weeks"),
                F("forty and a half thousand", README, "about $40,500 ($17,500–88,500) | 15.6 weeks"),
                F("eight-hundred-watt infrared laser", README, "800 W air-cooled IR laser (price an estimate)"),
                F("sixty-eight thousand dollars and twenty-one point three weeks", README,
                  "about $68,000 ($37,500–148,000) | 21.3 weeks"),
                F("for bronze or copper-nickel", README, "**Any dense Cu-alloy wall** (NAB or CuNi wire)"),
                F("the same walls at no capital", DEC, "gives the same walls at no capital")],
         sources=[README, FT, DEC, "custom-ded/pareto/README.md", "custom-ded/fast-track/img/cost_vs_weeks_fronts.png"]),
    # ---- What to do now --------------------------------------------------------------------------------------
    dict(id="donow", chapter="What to do now", title="Do now, with no regrets", visual="donow",
         narration=(
             "So, this month, with no regrets: ask Facilities for the new circuit and the price of the interlocked "
             "panel. Run a trial at Mines and Utah with the lab's bronze powder and a bought copper-nickel lot, before "
             "buying. And run the back-reflection study and the six CAD reconstruction children."),
         facts=[F("the six CAD reconstruction children", README,
                  "do the back-reflection study and the six CAD reconstruction children")],
         sources=[README, PINGS]),
    dict(id="movers", chapter="What to do now", title="What would put the DED first, or in parallel",
         visual="movers",
         narration=(
             "What would move the DED to first? First-year throughput as the only goal: the twin gives two hundred "
             "sixty-six compositions in the first year from the order with the DED first, against a hundred "
             "eighty-three with the LPBF first. Or no usable aluminum powder from the atomizer, with no blended feed "
             "to fall back on. A funded ONR Young Investigator proposal, with a third student, or the LPBF slipping "
             "past its fifteen-week top, would argue for starting the DED in parallel."),
         facts=[F("two hundred sixty-six", README, "the twin gives 266 compositions in the first year from the order"),
                F("a hundred eighty-three", README, "against 183 with the LPBF first"),
                F("no blended feed to fall back on", README, "with no blended feed to fall back on"),
                F("starting the DED in parallel", CMP, "the case for starting the DED in parallel grows"),
                F("fifteen-week top", README, "slipping past its 15-week top"),
                F("with a third student", CMP, "in parallel with the LPBF if a third student is funded")],
         sources=[README, CMP]),
    # ---- Seven questions ---------------------------------------------------------------------------------------
    dict(id="q1", chapter="Seven questions", title="Q1", visual="qcard",
         q="LPBF first, DED second: do you agree? If not, what would change the order?", who="For the PIs",
         narration=("Question one. LPBF first and DED second: do you agree? If not, what would change the order?"),
         facts=[], sources=[README, DEC]),
    dict(id="q2", chapter="Seven questions", title="Q2", visual="qcard",
         q="Must the first DED print pure copper, or are CuNi and NAB enough to start? Pure copper makes it later "
           "and dearer.", who="For the PIs",
         narration=("Question two. Must the first DED print pure copper, or are copper-nickel and bronze enough to "
                    "start?"),
         facts=[], sources=[DEC, README]),
    dict(id="q3", chapter="Seven questions", title="Q3", visual="qcard",
         q="Once Facilities prices both, which would you fund: a new 40\u00a0A circuit, or the panel on the "
           "atomizer's transformer, interlocked so the DED never runs with the atomizer, with room for 1.5\u00a0kW?",
         who="For the PIs",
         narration=("Question three. Once Facilities prices both, which would you fund: a new forty amp circuit, or "
                    "the panel on the atomizer's transformer, interlocked so the two never run together, with room "
                    "for one and a half kilowatts?"),
         facts=[F("forty amp", README, "a new 208 V 40 A two-pole circuit"),
                F("the two never run together", README, "interlocked so the two never run together"),
                F("one and a half kilowatts?", DEC, "(c') also lets the laser be 1.5 kW")],
         sources=[DEC, "custom-ded/design/out/power-budget.md"]),
    dict(id="q4", chapter="Seven questions", title="Q4", visual="qcard",
         q="Leave room for five powder feeders, as the study suggests, or stay with three?", who="For the PIs",
         narration=("Question four. Leave room for five powder feeders, as the study suggests, or stay with three?"),
         facts=[F("room for five", DEC, "Leave room for five"),
                F("stay with three", README, "CuDED-1 is designed for three")],
         sources=[DEC]),
    dict(id="q5", chapter="Seven questions", title="Q5", visual="qcard",
         q="What should the Mines and Utah trial settle first: laser power, preheat, feeder count or local "
           "shielding?",
         who="For everyone",
         narration=("Question five. What should the trial at Mines and Utah settle first: laser power, preheat, "
                    "feeder count, or local shielding?"),
         facts=[], sources=[PINGS]),
    dict(id="q6", chapter="Seven questions", title="Q6", visual="qcard",
         q="Seen back reflection off copper damage a laser or a head? Would a 3\u20136\u00b0 tilt and a return photodiode "
           "have stopped it?",
         who="For anyone who has run copper",
         narration=("Question six. Have you seen back reflection damage a laser or a head? Would a three to six "
                    "degree tilt and a return photodiode have stopped it?"),
         facts=[F("three to six degree tilt", README, "the safety study asks for a 3\u20136\u00b0 head tilt and a return photodiode")],
         sources=["custom-ded/safety/README.md"]),
    dict(id="q7", chapter="Seven questions", title="Q7", visual="qcard",
         q="Which DED subsystem would you own: laser and fiber, head, feeders and gas, motion, enclosure, or "
           "lower bay? What would you buy, and what build?",
         who="For students",
         narration=("Question seven. Which DED subsystem would you own: laser and fiber, head, feeders and gas, "
                    "motion, enclosure, or lower bay? What would you buy, and what build?"),
         facts=[F("laser and fiber", PINGS, "| 4 | The laser and the fiber |"),
                F("lower bay", PINGS, "| 9 | Lower bay: cooling, power and safety |")],
         sources=[PINGS, DEC]),
    dict(id="close", chapter="Seven questions", title="Seven questions", visual="close",
         narration=(
             "That's the study as merged in PR four seventy-one. Please answer in a comment that starts with the "
             "question's number. Thank you."),
         facts=[F("four seventy-one", PINGS, "PR 471")],
         sources=[]),
]

NUMBERS = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
           "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty", "thirty",
           "forty", "fifty", "sixty", "seventy", "eighty", "ninety", "hundred", "thousand", "million", "half",
           "point", "percent", "dozen", "zero", "first", "second", "third", "fifth"]
# number words that aren't data: question numbers, ordinal order words and pronoun uses, each as a phrase
NOT_DATA = ["Question one", "Question two", "Question three", "Question four", "Question five", "Question six",
            "Question seven", "goes first", "DED first", "LPBF first", "copper DED second", "the DED second", "DED second",
            "first sub-size", "first dense", "the two totals", "settle first", "first year", "First-year", "first layers", "to first", "That one",
            "one reason", "the first walls", "first DED", "measure first", "the question's number", "CuDED-1",
            "its first bars", "whichever comes first"]


def check():
    ids = [s["id"] for s in SCENES]
    assert len(ids) == len(set(ids)), "duplicate scene ids"
    qs = [s for s in SCENES if s["visual"] == "qcard"]
    assert len(qs) == 7, len(qs)
    for i, s in enumerate(qs, 1):
        assert s["title"] == f"Q{i}", (s["id"], s["title"])
        assert s["narration"].startswith("Question " + ["one", "two", "three", "four", "five", "six", "seven"][i - 1])
    for s in SCENES:
        for f in s["facts"]:
            assert f["say"] in s["narration"], (s["id"], f["say"])
        if s["visual"] == "clip":
            a, b = s["clip"]
            assert 0 <= a < b <= 107.5, s["id"]
    return qs


def write_script():
    qs = check()
    words = sum(len(s["narration"].split()) for s in SCENES)
    md = ["# Script: Copper DED, the study's answer for the PIs", "",
          f"Issue 524 (ping 12 of the issue 469 study). {len(SCENES)} scenes, {len(qs)} questions, {words} words of "
          "narration (Kokoro `af_heart`). Written from [`scenes.py`](scenes.py), which the renderer reads; edit that "
          "file, not this one. Each paragraph is one scene; the lines under it say what is on screen and which "
          f"committed files its numbers come from (the study as merged on `main`, {STUDY[:10]}, PR 471).", ""]
    chapter = None
    for s in SCENES:
        if s["chapter"] != chapter:
            chapter = s["chapter"]
            md += [f"## {chapter}", ""]
        head = f"**{s['title']}**" + (f" — card: “{s['q']}”" if s.get("q") else "")
        md += [head, "", s["narration"], ""]
        vis = VISUAL_NOTES.get(s["visual"], s["visual"])
        if s["visual"] == "clip":
            vis = vis.format(a=s["clip"][0], b=s["clip"][1])
        md.append(f"*On screen:* {vis}")
        if s["sources"]:
            md.append("*Sources:* " + ", ".join(f"`{x}`" for x in s["sources"]))
        md.append("")
    (HERE / "script.md").write_text("\n".join(md))
    print(f"{len(SCENES)} scenes, {len(qs)} questions, {words} words")


VISUAL_NOTES = {
    "title_card": "the title, what the study is and isn't, and a still from the animation (labeled).",
    "answer": "the answer in three lines.",
    "weeks": "weeks from order to first part, LPBF against DED, with their ranges, as bars.",
    "notready": "four tiles: weeks to the first wall, BOM lines still estimates, CAD parts still envelopes, the new "
                "circuit.",
    "clip": "the text-free animation ({a:.1f}–{b:.1f} s of `custom-ded/media/cuded1-assembly-run.mp4`) under the "
            "title, labeled as an animation.",
    "cad": "two CAD renders side by side, labeled: the baseline (2,142 mm) and the rack variant (1,992 mm).",
    "cost": "low, expected and high cost on one axis: the LPBF all-in, CuDED-1 all-in, CuDED-1's audited BOM.",
    "meltpool": "the committed melt-pool figure `min_power_summary.png`, with the IR column of the naval alloys "
                "boxed.",
    "safety": "three tiles: hazard distance, back-reflected power, nickel-fume capture; the head render beside them.",
    "twin": "the committed campaign-twin figure `compare/img/twin.png`.",
    "feeders": "share of the Cu-Ni-Al-Fe-Mn box each feeder count reaches, as bars, CuDED-1's three marked.",
    "pareto": "the committed Pareto fronts `fast-track/img/cost_vs_weeks_fronts.png`, the three picks named.",
    "donow": "the no-regret steps, each with its drafted ping.",
    "movers": "what would move the DED to first; the twin's first-year counts as two bars.",
    "qcard": "a numbered question card, with who it is for.",
    "close": "the seven questions, numbered.",
}


if __name__ == "__main__":
    write_script()
