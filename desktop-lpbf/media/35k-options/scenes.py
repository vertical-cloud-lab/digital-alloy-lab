"""Scene list for the video "Desktop LPBF on a $35,000 equipment budget: designs, options and open questions"
(issue 445). One entry a scene: its chapter, its on-screen title, the visual (a function in slides.py), the
narration (one paragraph, spoken by Kokoro af_heart through narrate.py) and, for question cards, the question.

The narration is written to be spoken: prices over $1,000 are rounded to the nearest $500 and written in words,
and acronyms are spelled out by narrate.SAY. It never reads the on-screen text aloud. Every number comes from a file
in this repo; SOURCES gives the file for each scene (also listed in the video's description).

    python3 scenes.py        # writes script.md (the script, one paragraph a scene, with its visual) and checks
"""
from __future__ import annotations

import pathlib

HERE = pathlib.Path(__file__).resolve().parent

BYU = "desktop-lpbf/pareto/byu-built/README.md"
DETAILS = "desktop-lpbf/pareto/byu-built/details.md"
BOM_B = "desktop-lpbf/pareto/byu-built/bom/byu-L1v2-loop-box-d40-recipe47-g4b-d508-byu_belt-byu_screw-pinode-byu_shop-C.md"
LASERS = "desktop-lpbf/pareto/process/README.md"
HT = "desktop-lpbf/fast-track/printed/high-temp/README.md"

SCENES = [
    dict(id="intro", chapter="What the $35,000 counts", title="Desktop LPBF on $35,000 of purchases",
         visual="render_ft1",
         narration=(
             "Our lab is building a small laser powder-bed fusion machine at BYU, to print test pieces in an "
             "aluminum alloy. The budget is thirty-five thousand dollars, and here we count only what we buy: parts, "
             "materials, outside work, tax and shipping. Student time and shop time aren't counted. We'll go through "
             "three designs, the laser choices and the calls that are still open. Along the way we'll ask seven "
             "numbered questions. If you know lasers, powder-bed fusion, machining or high-temperature plastics, "
             "please answer in a comment that starts with the question's number."),
         sources=[BYU, "desktop-lpbf/fast-track/img/cad-ft-1.png"]),
    dict(id="money", chapter="What the $35,000 counts", title="Where the money goes",
         visual="bars_purchases",
         narration=(
             "Here is where the money goes in design K. B and C split it much the same way. The chamber, gas and bed, "
             "the scan head and controls, and the laser and its cooling are the big blocks. Safety equipment is a fixed block that we never trade "
             "away. Made parts are a thin slice, because students and the prototyping lab make most of them, so only "
             "the stock and the outside work count. Facility work, like circuits, the exhaust run and the field "
             "evaluation, is kept out of these totals."),
         sources=["desktop-lpbf/pareto/byu-built/bom/"]),
    dict(id="bill", chapter="What the $35,000 counts", title="K's bill, line by line",
         visual="bill_lines",
         narration=(
             "And here is K's bill, line by line: seventy-seven things to buy, plus the five the lab already owns. "
             "The refurbished laser is the largest line, at about twenty-five hundred dollars, then the chiller, "
             "the scan head, the control cabinet and the frame that holds the scan head. No single line decides "
             "the budget. The ten largest add up to just over a third of it, and fifty-five lines cost under five "
             "hundred dollars each."),
         sources=["desktop-lpbf/pareto/byu-built/bom/"]),
    dict(id="front", chapter="Three designs: B, K and C", title="Function against purchases",
         visual="front",
         narration=(
             "Each dot is a design that passes our safety gate. Higher means more function, and further right means "
             "more money. Under thirty-five thousand dollars, nothing prints the standard E8 tensile bars. The best "
             "design under the line, B, prints forty-millimeter coupons. K is the knee, the best balance under the "
             "line. C is the cheapest design that also prints E8 bars, and it sits about two thousand dollars over."),
         sources=[BYU, "desktop-lpbf/pareto/byu-built/front.png"]),
    dict(id="designB", chapter="Three designs: B, K and C", title="B: the most machine under the line",
         visual="range_B",
         narration=(
             "Design B expects about thirty-five thousand dollars, a hundred and fifty under the line, so its odds of "
             "staying under are about even. Its big saving is a used three-hundred-watt IPG laser, imported as-is "
             "for about forty-five hundred dollars. If the import fees pass about four hundred dollars, B is over. "
             "And we estimate a one-in-four chance that the laser arrives dead, which would lose its whole price."),
         sources=[BYU, BOM_B]),
    dict(id="designK", chapter="Three designs: B, K and C", title="K: the balance, with returns",
         visual="range_K",
         narration=(
             "Design K expects about thirty-four thousand dollars, with a sixty-five to eighty-eight percent chance "
             "of fitting. It uses a refurbished two-hundred-watt IPG laser that needs a water chiller, and its seller "
             "takes returns. Two hundred watts builds more slowly than three hundred, but if this laser arrives dead, "
             "we lose time, not money."),
         sources=[BYU, DETAILS]),
    dict(id="designC", chapter="Three designs: B, K and C", title="C: the cheapest that prints E8 bars",
         visual="range_C",
         narration=(
             "Design C builds both beds: forty-millimeter coupons first, then the T3 bed with three E8 bars. It "
             "expects about thirty-seven thousand dollars, and its chance of fitting is under one in four. With no "
             "sales tax at all, it's still about thirty-six thousand. It gets to about thirty-four and a half "
             "thousand only if the lab also frees up a workbench and a computer. Its chiller, its larger window and "
             "its forty-millimeter stage can't go."),
         sources=[BYU, DETAILS]),
    dict(id="lasers", chapter="The laser", title="The laser sets the price",
         visual="lasers",
         narration=(
             "These are the laser options, as the cheapest whole design with each one. The used three-hundred-watt "
             "unit is the cheapest way to full power, but it's sold as-is. The refurbished two-hundred-watt unit "
             "comes with returns and needs a chiller of about two thousand dollars. A new IPG Y L R three hundred is "
             "about sixteen thousand dollars by our estimate, and eleven to fifteen weeks away. With it, the cheapest "
             "design is about forty-six and a half thousand. A new S P I three-hundred-watt laser, at about nineteen "
             "thousand by our estimate, puts it near fifty and a half thousand. Trumpf's equivalent lists no price."),
         sources=[DETAILS, LASERS]),
    dict(id="q1", chapter="The laser", title="Q1", visual="qcard", q="Which laser would you pick, and why?",
         narration=("Question one. Which of these lasers would you pick for a first machine on this budget, "
                    "and why?"),
         sources=[]),
    dict(id="asis", chapter="The laser", title="The as-is import",
         visual="asis_risk",
         narration=(
             "The as-is unit was made in 2020 and is listed as power-on tested, but not functionally tested. Its photos show "
             "a fiber interlock error on the display, and a mains cord with bare wires and no plug. Those may be "
             "harmless, or the interlock may mean a damaged delivery fiber. If it fails, B's purchases rise to about "
             "thirty-nine and a half thousand dollars."),
         sources=[LASERS, BOM_B]),
    dict(id="q2", chapter="The laser", title="Q2", visual="qcard",
         q="Would you risk the as-is import? What would you check first?",
         narration=("Question two. Would you risk the as-is import? What would you ask the seller, or test when it "
                    "arrives, before you trusted it?"),
         sources=[]),
    dict(id="beds", chapter="Coupons first, or E8 bars", title="Ø40 coupons, or E8 bars on the T3 bed",
         visual="beds",
         narration=(
             "The forty-millimeter bed prints small coupons, for density and microstructure. The T3 bed prints three "
             "sub-size E8 tensile bars at once, which is what tensile data needs. Design C, which adds it, expects "
             "about three thousand dollars more than K. The T3 bed needs a bore cut by wire E D M, a "
             "hundred-millimeter window and its own hopper."),
         sources=[BYU, DETAILS, "desktop-lpbf/fast-track/cad/vendor/motion-powder/img/"]),
    dict(id="q3", chapter="Coupons first, or E8 bars", title="Q3", visual="qcard",
         q="Coupons first, or build for E8 bars from the start?",
         narration=("Question three. Would you print forty-millimeter coupons first and add E8 bars later, or build "
                    "for E8 bars from the start?"),
         sources=[]),
    dict(id="owned", chapter="What the lab already owns", title="Owned, counted at $0",
         visual="owned",
         narration=(
             "Five things the lab already owns count at zero dollars, and three of them need a check first. The "
             "explosion-proof vacuum saves about three thousand dollars, but only if its nameplate shows Class two, "
             "Division one, Group E, and the maker approves aluminum alloy powder in writing. Each operator needs a "
             "fit test on the respirators, and the spare argon regulator needs the right fitting and range. If one "
             "check fails, B rises to about thirty-eight and a half thousand dollars."),
         sources=[BYU, "desktop-lpbf/pareto/byu-built/inventory.csv"]),
    dict(id="makebuy", chapter="Make, buy or send out", title="Who makes the made parts",
         visual="makebuy",
         narration=(
             "Most made pieces are cut at BYU, so only their stock counts. For design C, students make nine on the prototyping "
             "lab's manual mill and lathe, and the lab's assistants cut nine on its C N C. Three go outside, because "
             "no BYU shop does honing or lapping: the window seat, the forty-millimeter well block and the rod-seal gland. "
             "Twenty-seven flat pieces go to laser cutters, for about a thousand dollars. And building the recoater "
             "and piston stages at BYU, instead of buying them, saves about four and a half thousand."),
         sources=[BYU, "desktop-lpbf/pareto/byu-built/make_buy.csv"]),
    dict(id="q4", chapter="Make, buy or send out", title="Q4", visual="qcard",
         q="What would you make, buy or send out differently?",
         narration=("Question four. Which of these would you make, buy or send out differently? Is there a cheaper "
                    "way to get the honed and lapped parts?"),
         sources=[]),
    dict(id="kpicture", chapter="Make, buy or send out", title="Design K, inside the box",
         visual="k_picture",
         narration=(
             "Here is a section through the fast-track design that all three build on, drawn with the T3 bed and "
             "with bought stages. The beam comes down through the window, the blade spreads powder from the "
             "hopper, and the piston stage sits under the box. K keeps the box and the hopper, takes the "
             "forty-millimeter bed, and swaps both bought stages for ones built at BYU: a belt-driven recoater on "
             "a small linear rail, and a ball-screw piston stage. They were checked against the loads from our "
             "earlier simulations, but neither has been drawn in CAD or built yet."),
         sources=[DETAILS, "desktop-lpbf/pareto/byu-built/checks.md", "desktop-lpbf/fast-track/img/"]),
    dict(id="q5", chapter="Make, buy or send out", title="Q5", visual="qcard",
         q="What would go wrong first in design K?",
         narration="Question five. What do you think would go wrong first in design K?",
         sources=[]),
    dict(id="printable", chapter="Printed high-temperature parts", title="What the H2D can print",
         visual="printable",
         narration=(
             "We looked again at printing parts for inside the box on the lab's Bambu H2D. It reaches three "
             "hundred fifty degrees at the nozzle and sixty-five in its chamber. That covers polycarbonate and the "
             "P P A and P P S grades, though Bambu's P P S carbon fiber would like a warmer chamber. The P E I, "
             "P E K K and P P S U grades we found want a hotter nozzle or a much hotter chamber. At best a couple "
             "sit right at its limits, and we found no report of anyone printing them on an H2D. One glass-filled P P S, once annealed, holds a light "
             "load past two hundred degrees, so it's on our list of test coupons."),
         sources=[HT, "desktop-lpbf/fast-track/printed/high-temp/sources/filaments-h2d.csv"]),
    dict(id="printed", chapter="Printed high-temperature parts", title="Printed parts near the bed",
         visual="printed_fea",
         narration=(
             "In our simulation, a black P P S carbon fiber recoater arm parked beside the bed averages about a "
             "hundred degrees, right at its glass transition. Wrapped in aluminum tape or painted white, it stays "
             "near sixty, until fumes from the melt darken it."),
         sources=[HT, "desktop-lpbf/fast-track/printed/high-temp/out/fea_coated.md"]),
    dict(id="printed2", chapter="Printed high-temperature parts", title="Cool is not stiff",
         visual="printed_stiff",
         narration=(
             "But even when it's cool, the printed arm lets the blade move thirteen times as far as aluminum does, "
             "so the recoater stays metal. None of the sixty-two made pieces changes. The pieces where scattered "
             "light was the main worry are mostly laser-cut or bent sheet at one to twenty-three dollars each, so "
             "printing them would save almost nothing. We'd rather spend a few hundred dollars on test coupons first, for creep, shrinkage when "
             "annealed, mass loss, and whether the carbon fiber carries static away."),
         sources=[HT, "desktop-lpbf/fast-track/printed/high-temp/out/rescreen.md",
                  "desktop-lpbf/fast-track/printed/high-temp/out/bill_changes.md"]),
    dict(id="q6", chapter="Printed high-temperature parts", title="Q6", visual="qcard",
         q="Seen a PPS, PPA or PEI part hold up near a 1070 nm bed?",
         narration=("Question six. Have you seen a P P S, P P A or P E I part hold up near a ten-seventy "
                    "nanometer powder bed, or inside any laser machine? What failed first?"),
         sources=[]),
    dict(id="pushover", chapter="What pushes it over, and what we need from BYU", title="What pushes B over",
         visual="pushover",
         narration=(
             "Any one of these pushes B over: sales tax on everything, the prototyping lab declining the C N C "
             "batch, a ten percent contingency held inside the budget, or an owned item failing its check. The "
             "biggest unknown is the field evaluation by an approved agency, which we estimate at twenty-five "
             "hundred to twenty thousand dollars."),
         sources=[BYU, BOM_B]),
    dict(id="byu", chapter="What pushes it over, and what we need from BYU", title="Before ordering, we need from BYU",
         visual="open_questions",
         narration=(
             "So before ordering, we need three answers from BYU. Will the prototyping lab cut a research batch "
             "with no fee? Can small card orders go tax-free? And does the field evaluation come out of the "
             "thirty-five thousand?"),
         sources=[BYU]),
    dict(id="q7", chapter="What pushes it over, and what we need from BYU", title="Q7", visual="qcard",
         q="Had a field evaluation of a lab-built machine? Cost and time?",
         narration=("Question seven. If you've been through a field evaluation of a lab-built laser or powder "
                    "machine, what did it cost, and how long did it take?"),
         sources=[]),
    dict(id="close", chapter="Your answers", title="Seven questions",
         visual="close",
         narration=(
             "That's the plan as it stands. The designs, the bills and the simulations are in our public "
             "repository, linked in the description. Please answer any of the seven questions in a comment that "
             "starts with its number. Thank you."),
         sources=[]),
]


def check():
    ids = [s["id"] for s in SCENES]
    assert len(ids) == len(set(ids)), "duplicate scene ids"
    qs = [s for s in SCENES if s["visual"] == "qcard"]
    assert 5 <= len(qs) <= 8, len(qs)
    for i, s in enumerate(qs, 1):
        assert s["title"] == f"Q{i}", (s["id"], s["title"])
        assert s["narration"].startswith("Question " + ["one", "two", "three", "four", "five", "six", "seven",
                                                         "eight"][i - 1])
    return qs


def write_script():
    qs = check()
    words = sum(len(s["narration"].split()) for s in SCENES)
    md = ["# Script: Desktop LPBF on a $35,000 equipment budget: designs, options and open questions", "",
          f"Issue 445. {len(SCENES)} scenes, {len(qs)} questions, {words} words of narration (Kokoro `af_heart`). "
          "Written from [`scenes.py`](scenes.py), which the renderer reads; edit that file, not this one. Each "
          "paragraph is one scene; the line under it says what is on screen.", "",
          "This is the narration as published (youtu.be/OiqsvLdS9lY). Corrections found after the upload are in "
          "[the README's errata](README.md#errata).", ""]
    chapter = None
    for s in SCENES:
        if s["chapter"] != chapter:
            chapter = s["chapter"]
            md += [f"## {chapter}", ""]
        head = f"**{s['title']}**" + (f" — card: “{s['q']}”" if s.get("q") else "")
        md += [head, "", s["narration"], "", f"*On screen:* {VISUAL_NOTES.get(s['visual'], s['visual'])}"]
        if s["sources"]:
            md.append("*Sources:* " + ", ".join(f"`{x}`" for x in s["sources"]))
        md.append("")
    (HERE / "script.md").write_text("\n".join(md))
    print(f"{len(SCENES)} scenes, {len(qs)} questions, {words} words")


VISUAL_NOTES = {
    "render_ft1": "the FT-1 CAD render (labeled as a render) under the title.",
    "bars_purchases": "design K's expected purchases by block, as sorted bars; the total beside them.",
    "bill_lines": "design K's 77 bought lines as sorted bars, the five largest named.",
    "front": "PR 436's front: function against expected purchases, B, K and C ringed, the $35,000 line.",
    "range_B": "low, expected and high purchases for B, K and C on one axis with the $35,000 line; B highlighted, "
               "its chance of fitting beside it.",
    "range_K": "the same chart with K highlighted.",
    "range_C": "the same chart with C highlighted.",
    "lasers": "the cheapest safe design's expected purchases with each laser, one bar a laser, the $35,000 line.",
    "asis_risk": "B's expected purchases as picked, with import fees at their high end, and with a dead laser.",
    "beds": "renders of the Ø40 bed and the T3 bed, sectioned, side by side (labeled as renders).",
    "owned": "the five owned items as a short table: item, what it saves, the check it needs.",
    "makebuy": "the made pieces by route (students, the Prototyping Lab's CNC, outside, laser cutters) as bars.",
    "k_picture": "the FT-1 section render (T3 bed, bought stages), labeled as a render, with what K changes.",
    "printable": "each grade's nozzle and chamber temperature ranges (makers' data sheets) against the H2D's 350 and 65 C.",
    "printed_fea": "CalculiX: the parked arm's mean and peak temperature for each surface, with each grade's Tg.",
    "printed_stiff": "CalculiX: blade movement per newton of drag, 6061 against printed grades at their temperature.",
    "pushover": "B's expected purchases under each single change, against the $35,000 line.",
    "open_questions": "the three questions for BYU, a few words each.",
    "close": "the seven questions, numbered.",
    "qcard": "a numbered question card.",
}


if __name__ == "__main__":
    write_script()
