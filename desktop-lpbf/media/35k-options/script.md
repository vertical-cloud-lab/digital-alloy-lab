# Script: Desktop LPBF on a $35,000 equipment budget: designs, options and open questions

Issue 445. 26 scenes, 7 questions, 1564 words of narration (Kokoro `af_heart`). Written from [`scenes.py`](scenes.py), which the renderer reads; edit that file, not this one. Each paragraph is one scene; the line under it says what is on screen.

This is the narration as published (youtu.be/OiqsvLdS9lY). Corrections found after the upload are in [the README's errata](README.md#errata).

## What the $35,000 counts

**Desktop LPBF on $35,000 of purchases**

Our lab is building a small laser powder-bed fusion machine at BYU, to print test pieces in an aluminum alloy. The budget is thirty-five thousand dollars, and here we count only what we buy: parts, materials, outside work, tax and shipping. Student time and shop time aren't counted. We'll go through three designs, the laser choices and the calls that are still open. Along the way we'll ask seven numbered questions. If you know lasers, powder-bed fusion, machining or high-temperature plastics, please answer in a comment that starts with the question's number.

*On screen:* the FT-1 CAD render (labeled as a render) under the title.
*Sources:* `desktop-lpbf/pareto/byu-built/README.md`, `desktop-lpbf/fast-track/img/cad-ft-1.png`

**Where the money goes**

Here is where the money goes in design K. B and C split it much the same way. The chamber, gas and bed, the scan head and controls, and the laser and its cooling are the big blocks. Safety equipment is a fixed block that we never trade away. Made parts are a thin slice, because students and the prototyping lab make most of them, so only the stock and the outside work count. Facility work, like circuits, the exhaust run and the field evaluation, is kept out of these totals.

*On screen:* design K's expected purchases by block, as sorted bars; the total beside them.
*Sources:* `desktop-lpbf/pareto/byu-built/bom/`

**K's bill, line by line**

And here is K's bill, line by line: seventy-seven things to buy, plus the five the lab already owns. The refurbished laser is the largest line, at about twenty-five hundred dollars, then the chiller, the scan head, the control cabinet and the frame that holds the scan head. No single line decides the budget. The ten largest add up to just over a third of it, and fifty-five lines cost under five hundred dollars each.

*On screen:* design K's 77 bought lines as sorted bars, the five largest named.
*Sources:* `desktop-lpbf/pareto/byu-built/bom/`

## Three designs: B, K and C

**Function against purchases**

Each dot is a design that passes our safety gate. Higher means more function, and further right means more money. Under thirty-five thousand dollars, nothing prints the standard E8 tensile bars. The best design under the line, B, prints forty-millimeter coupons. K is the knee, the best balance under the line. C is the cheapest design that also prints E8 bars, and it sits about two thousand dollars over.

*On screen:* PR 436's front: function against expected purchases, B, K and C ringed, the $35,000 line.
*Sources:* `desktop-lpbf/pareto/byu-built/README.md`, `desktop-lpbf/pareto/byu-built/front.png`

**B: the most machine under the line**

Design B expects about thirty-five thousand dollars, a hundred and fifty under the line, so its odds of staying under are about even. Its big saving is a used three-hundred-watt IPG laser, imported as-is for about forty-five hundred dollars. If the import fees pass about four hundred dollars, B is over. And we estimate a one-in-four chance that the laser arrives dead, which would lose its whole price.

*On screen:* low, expected and high purchases for B, K and C on one axis with the $35,000 line; B highlighted, its chance of fitting beside it.
*Sources:* `desktop-lpbf/pareto/byu-built/README.md`, `desktop-lpbf/pareto/byu-built/bom/byu-L1v2-loop-box-d40-recipe47-g4b-d508-byu_belt-byu_screw-pinode-byu_shop-C.md`

**K: the balance, with returns**

Design K expects about thirty-four thousand dollars, with a sixty-five to eighty-eight percent chance of fitting. It uses a refurbished two-hundred-watt IPG laser that needs a water chiller, and its seller takes returns. Two hundred watts builds more slowly than three hundred, but if this laser arrives dead, we lose time, not money.

*On screen:* the same chart with K highlighted.
*Sources:* `desktop-lpbf/pareto/byu-built/README.md`, `desktop-lpbf/pareto/byu-built/details.md`

**C: the cheapest that prints E8 bars**

Design C builds both beds: forty-millimeter coupons first, then the T3 bed with three E8 bars. It expects about thirty-seven thousand dollars, and its chance of fitting is under one in four. With no sales tax at all, it's still about thirty-six thousand. It gets to about thirty-four and a half thousand only if the lab also frees up a workbench and a computer. Its chiller, its larger window and its forty-millimeter stage can't go.

*On screen:* the same chart with C highlighted.
*Sources:* `desktop-lpbf/pareto/byu-built/README.md`, `desktop-lpbf/pareto/byu-built/details.md`

## The laser

**The laser sets the price**

These are the laser options, as the cheapest whole design with each one. The used three-hundred-watt unit is the cheapest way to full power, but it's sold as-is. The refurbished two-hundred-watt unit comes with returns and needs a chiller of about two thousand dollars. A new IPG Y L R three hundred is about sixteen thousand dollars by our estimate, and eleven to fifteen weeks away. With it, the cheapest design is about forty-six and a half thousand. A new S P I three-hundred-watt laser, at about nineteen thousand by our estimate, puts it near fifty and a half thousand. Trumpf's equivalent lists no price.

*On screen:* the cheapest safe design's expected purchases with each laser, one bar a laser, the $35,000 line.
*Sources:* `desktop-lpbf/pareto/byu-built/details.md`, `desktop-lpbf/pareto/process/README.md`

**Q1** — card: “Which laser would you pick, and why?”

Question one. Which of these lasers would you pick for a first machine on this budget, and why?

*On screen:* a numbered question card.

**The as-is import**

The as-is unit was made in 2020 and is listed as power-on tested, but not functionally tested. Its photos show a fiber interlock error on the display, and a mains cord with bare wires and no plug. Those may be harmless, or the interlock may mean a damaged delivery fiber. If it fails, B's purchases rise to about thirty-nine and a half thousand dollars.

*On screen:* B's expected purchases as picked, with import fees at their high end, and with a dead laser.
*Sources:* `desktop-lpbf/pareto/process/README.md`, `desktop-lpbf/pareto/byu-built/bom/byu-L1v2-loop-box-d40-recipe47-g4b-d508-byu_belt-byu_screw-pinode-byu_shop-C.md`

**Q2** — card: “Would you risk the as-is import? What would you check first?”

Question two. Would you risk the as-is import? What would you ask the seller, or test when it arrives, before you trusted it?

*On screen:* a numbered question card.

## Coupons first, or E8 bars

**Ø40 coupons, or E8 bars on the T3 bed**

The forty-millimeter bed prints small coupons, for density and microstructure. The T3 bed prints three sub-size E8 tensile bars at once, which is what tensile data needs. Design C, which adds it, expects about three thousand dollars more than K. The T3 bed needs a bore cut by wire E D M, a hundred-millimeter window and its own hopper.

*On screen:* renders of the Ø40 bed and the T3 bed, sectioned, side by side (labeled as renders).
*Sources:* `desktop-lpbf/pareto/byu-built/README.md`, `desktop-lpbf/pareto/byu-built/details.md`, `desktop-lpbf/fast-track/cad/vendor/motion-powder/img/`

**Q3** — card: “Coupons first, or build for E8 bars from the start?”

Question three. Would you print forty-millimeter coupons first and add E8 bars later, or build for E8 bars from the start?

*On screen:* a numbered question card.

## What the lab already owns

**Owned, counted at $0**

Five things the lab already owns count at zero dollars, and three of them need a check first. The explosion-proof vacuum saves about three thousand dollars, but only if its nameplate shows Class two, Division one, Group E, and the maker approves aluminum alloy powder in writing. Each operator needs a fit test on the respirators, and the spare argon regulator needs the right fitting and range. If one check fails, B rises to about thirty-eight and a half thousand dollars.

*On screen:* the five owned items as a short table: item, what it saves, the check it needs.
*Sources:* `desktop-lpbf/pareto/byu-built/README.md`, `desktop-lpbf/pareto/byu-built/inventory.csv`

## Make, buy or send out

**Who makes the made parts**

Most made pieces are cut at BYU, so only their stock counts. For design C, students make nine on the prototyping lab's manual mill and lathe, and the lab's assistants cut nine on its C N C. Three go outside, because no BYU shop does honing or lapping: the window seat, the forty-millimeter well block and the rod-seal gland. Twenty-seven flat pieces go to laser cutters, for about a thousand dollars. And building the recoater and piston stages at BYU, instead of buying them, saves about four and a half thousand.

*On screen:* the made pieces by route (students, the Prototyping Lab's CNC, outside, laser cutters) as bars.
*Sources:* `desktop-lpbf/pareto/byu-built/README.md`, `desktop-lpbf/pareto/byu-built/make_buy.csv`

**Q4** — card: “What would you make, buy or send out differently?”

Question four. Which of these would you make, buy or send out differently? Is there a cheaper way to get the honed and lapped parts?

*On screen:* a numbered question card.

**Design K, inside the box**

Here is a section through the fast-track design that all three build on, drawn with the T3 bed and with bought stages. The beam comes down through the window, the blade spreads powder from the hopper, and the piston stage sits under the box. K keeps the box and the hopper, takes the forty-millimeter bed, and swaps both bought stages for ones built at BYU: a belt-driven recoater on a small linear rail, and a ball-screw piston stage. They were checked against the loads from our earlier simulations, but neither has been drawn in CAD or built yet.

*On screen:* the FT-1 section render (T3 bed, bought stages), labeled as a render, with what K changes.
*Sources:* `desktop-lpbf/pareto/byu-built/details.md`, `desktop-lpbf/pareto/byu-built/checks.md`, `desktop-lpbf/fast-track/img/`

**Q5** — card: “What would go wrong first in design K?”

Question five. What do you think would go wrong first in design K?

*On screen:* a numbered question card.

## Printed high-temperature parts

**What the H2D can print**

We looked again at printing parts for inside the box on the lab's Bambu H2D. It reaches three hundred fifty degrees at the nozzle and sixty-five in its chamber. That covers polycarbonate and the P P A and P P S grades, though Bambu's P P S carbon fiber would like a warmer chamber. The P E I, P E K K and P P S U grades we found want a hotter nozzle or a much hotter chamber. At best a couple sit right at its limits, and we found no report of anyone printing them on an H2D. One glass-filled P P S, once annealed, holds a light load past two hundred degrees, so it's on our list of test coupons.

*On screen:* each grade's nozzle and chamber temperature ranges (makers' data sheets) against the H2D's 350 and 65 C.
*Sources:* `desktop-lpbf/fast-track/printed/high-temp/README.md`, `desktop-lpbf/fast-track/printed/high-temp/sources/filaments-h2d.csv`

**Printed parts near the bed**

In our simulation, a black P P S carbon fiber recoater arm parked beside the bed averages about a hundred degrees, right at its glass transition. Wrapped in aluminum tape or painted white, it stays near sixty, until fumes from the melt darken it.

*On screen:* CalculiX: the parked arm's mean and peak temperature for each surface, with each grade's Tg.
*Sources:* `desktop-lpbf/fast-track/printed/high-temp/README.md`, `desktop-lpbf/fast-track/printed/high-temp/out/fea_coated.md`

**Cool is not stiff**

But even when it's cool, the printed arm lets the blade move thirteen times as far as aluminum does, so the recoater stays metal. None of the sixty-two made pieces changes. The pieces where scattered light was the main worry are mostly laser-cut or bent sheet at one to twenty-three dollars each, so printing them would save almost nothing. We'd rather spend a few hundred dollars on test coupons first, for creep, shrinkage when annealed, mass loss, and whether the carbon fiber carries static away.

*On screen:* CalculiX: blade movement per newton of drag, 6061 against printed grades at their temperature.
*Sources:* `desktop-lpbf/fast-track/printed/high-temp/README.md`, `desktop-lpbf/fast-track/printed/high-temp/out/rescreen.md`, `desktop-lpbf/fast-track/printed/high-temp/out/bill_changes.md`

**Q6** — card: “Seen a PPS, PPA or PEI part hold up near a 1070 nm bed?”

Question six. Have you seen a P P S, P P A or P E I part hold up near a ten-seventy nanometer powder bed, or inside any laser machine? What failed first?

*On screen:* a numbered question card.

## What pushes it over, and what we need from BYU

**What pushes B over**

Any one of these pushes B over: sales tax on everything, the prototyping lab declining the C N C batch, a ten percent contingency held inside the budget, or an owned item failing its check. The biggest unknown is the field evaluation by an approved agency, which we estimate at twenty-five hundred to twenty thousand dollars.

*On screen:* B's expected purchases under each single change, against the $35,000 line.
*Sources:* `desktop-lpbf/pareto/byu-built/README.md`, `desktop-lpbf/pareto/byu-built/bom/byu-L1v2-loop-box-d40-recipe47-g4b-d508-byu_belt-byu_screw-pinode-byu_shop-C.md`

**Before ordering, we need from BYU**

So before ordering, we need three answers from BYU. Will the prototyping lab cut a research batch with no fee? Can small card orders go tax-free? And does the field evaluation come out of the thirty-five thousand?

*On screen:* the three questions for BYU, a few words each.
*Sources:* `desktop-lpbf/pareto/byu-built/README.md`

**Q7** — card: “Had a field evaluation of a lab-built machine? Cost and time?”

Question seven. If you've been through a field evaluation of a lab-built laser or powder machine, what did it cost, and how long did it take?

*On screen:* a numbered question card.

## Your answers

**Seven questions**

That's the plan as it stands. The designs, the bills and the simulations are in our public repository, linked in the description. Please answer any of the seven questions in a comment that starts with its number. Thank you.

*On screen:* the seven questions, numbered.
