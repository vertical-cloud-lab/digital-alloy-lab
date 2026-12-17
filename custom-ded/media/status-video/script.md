# Script: Copper DED, the study's answer for the PIs

Issue 524 (ping 12 of the issue 469 study). 24 scenes, 7 questions, 1268 words of narration (Kokoro `af_heart`). Written from [`scenes.py`](scenes.py), which the renderer reads; edit that file, not this one. Each paragraph is one scene; the lines under it say what is on screen and which committed files its numbers come from (the study as merged on `main`, 920f77c410, PR 471).

## The question and the answer

**Copper DED or aluminum LPBF first?**

What if the lab built a custom copper DED instead of the aluminum LPBF? Here's the answer from a one-day design study. Nothing has been bought, built or quoted, and the Laser Safety Officer, EHS and Facilities haven't reviewed it.

*On screen:* the title, what the study is and isn't, and a still from the animation (labeled).
*Sources:* `custom-ded/README.md`

**The answer**

The answer: don't switch; build both. The aluminum LPBF goes first, as decided, and the copper DED second. Start the DED's slow steps now, and start building it when the LPBF prints its first bars or the ONR proposal is funded, whichever comes first.

*On screen:* the answer in three lines.
*Sources:* `custom-ded/README.md`, `custom-ded/decisions.md`, `custom-ded/compare/README.md`

## Why the LPBF goes first

**The LPBF is ready**

The LPBF goes first because it's ready. PR two ninety-four's pick prints its first sub-size tensile bars about six point seven working weeks after the order. It runs on an existing outlet, if Facilities confirms it's free, and EHS has approved the aluminum work. And the lab has no working LPBF today, while it already uses copper DED at Utah and Mines.

*On screen:* weeks from order to first part, LPBF against DED, with their ranges, as bars.
*Sources:* `custom-ded/README.md`, `custom-ded/compare/README.md`

**The DED is not ready**

The DED isn't ready. Its first dense wall is about twenty-one to twenty-two weeks out with one student, or about fifteen with two. Thirty-four of its seventy-five bill-of-materials lines are still estimates, and fifty-two of its eighty-two machine parts are envelopes in the CAD. And its one-kilowatt laser needs a new two-oh-eight volt, forty amp circuit, or an interlocked panel on the atomizer's transformer.

*On screen:* four tiles: weeks to the first wall, BOM lines still estimates, CAD parts still envelopes, the new circuit.
*Sources:* `custom-ded/README.md`, `custom-ded/design/out/power-budget.md`

## CuDED-1, the leading design

**CuDED-1, assembled from its CAD**

This is the leading design, CuDED-1. A one-kilowatt fiber laser at ten eighty nanometers feeds a coaxial powder head with four jets. The head moves up and down on the roof of a steel box of point three eight cubic meters, which is both the Class one laser enclosure and the argon chamber. Under it, a three-hundred by three-hundred millimeter ball-screw table carries the plate, on a heater that reaches four hundred degrees Celsius.

*On screen:* the text-free animation (0.0–26.5 s of `custom-ded/media/cuded1-assembly-run.mp4`) under the title, labeled as an animation.
*Sources:* `custom-ded/README.md`, `custom-ded/media/README.md`, `custom-ded/design/architecture.md`

**Lower bay, feeders and fiber**

The lower bay holds the laser, the controls and the cooling. There's no chiller: building chilled water runs through a brazed-plate heat exchanger, if the supply proves cold enough and has flow to spare, neither confirmed yet. A typical build takes about two liters a minute, about thirteen percent of the atomizer's flow. Two disc feeders sit on a shelf at the side; a third, lab-built feeder that weighs its hopper, for the atomizer's half-kilogram lots, isn't drawn yet.

*On screen:* the text-free animation (28.0–54.0 s of `custom-ded/media/cuded1-assembly-run.mp4`) under the title, labeled as an animation.
*Sources:* `custom-ded/README.md`, `custom-ded/media/README.md`, `custom-ded/design/architecture.md`

**Purge, laser on, and a test wall**

The chamber is flow-purged with argon at a hundred liters a minute, which takes twenty-five to forty minutes to reach a hundred parts per million of oxygen. The head comes down to its twelve-millimeter standoff, and the four powder jets meet two millimeters below the surface. The run is illustrative, not a simulation: it grows the CAD's sixty by ten by forty millimeter test wall, with the first layers slowed down and the rest as a time-lapse.

*On screen:* the text-free animation (74.5–100.5 s of `custom-ded/media/cuded1-assembly-run.mp4`) under the title, labeled as an animation.
*Sources:* `custom-ded/README.md`, `custom-ded/media/README.md`

**The CAD, and the suggested rack variant**

In the CAD, eighty-two machine parts show no clashes in seven build states. But the baseline stands two point one meters tall, over the two-meter target, and with the real laser's connectors its fiber bend shrinks to about sixty-seven millimeters, by estimate. A variant that moves the laser and controls into a rack fixes both: one thousand nine hundred ninety-two millimeters tall, with a two-hundred-millimeter bend and no clashes.

*On screen:* two CAD renders side by side, labeled: the baseline (2,142 mm) and the rack variant (1,992 mm).
*Sources:* `custom-ded/README.md`, `custom-ded/cad/README.md`

**What it costs**

In the fast track's model, CuDED-1 costs about seventy-three and a half thousand dollars, close to the LPBF's seventy-five and a half thousand all-in, though the two totals aren't built the same way. The DED's range is far wider, and its audited bill of materials still leaves out about six to eight thousand dollars of known items, by estimate.

*On screen:* low, expected and high cost on one axis: the LPBF all-in, CuDED-1 all-in, CuDED-1's audited BOM.
*Sources:* `custom-ded/README.md`, `custom-ded/compare/README.md`, `custom-ded/fast-track/README.md`, `custom-ded/design/audit/README.md`, `desktop-lpbf/pareto/README.md (PR 294's branch: the LPBF's all-in counts labor)`

## What it prints, and safety

**What 1 kW of IR prints (melt-pool model)**

In the melt-pool model, copper-nickel and nickel-aluminum bronze walls need about point four to point seven kilowatts of infrared, and pads on a cold plate one point one to one point six. So one kilowatt covers the walls, and copper-nickel pads on a preheated plate. Bronze pads are one reason to take one and a half kilowatts, if the circuit allows. Pure copper walls need about two kilowatts cold, or half a kilowatt of blue. Published infrared walls used less power, so these infrared numbers are conservative.

*On screen:* the committed melt-pool figure `min_power_summary.png`, with the IR column of the naval alloys boxed.
*Sources:* `custom-ded/README.md`, `custom-ded/sim/meltpool/README.md`, `custom-ded/sim/meltpool/figures/min_power_summary.png`

**Safety shapes the machine**

The beam, and its mirror image off polished copper, stay above the eye limit for seventy to a hundred eighteen meters, so the enclosure must be Class one. Polished copper square to the beam can send eight hundred and ten to nine hundred and seventy watts back toward a wider fiber than CuDED-1 uses. So the study asks for a three to six degree head tilt and a return photodiode, neither designed in yet. And nickel fume needs ninety-seven to ninety-nine point nine percent capture.

*On screen:* three tiles: hazard distance, back-reflected power, nickel-fume capture; the head render beside them.
*Sources:* `custom-ded/README.md`, `custom-ded/safety/README.md`

## Why the DED comes second, not never

**The DED is the better discovery machine**

So why build the DED at all? It's the far better discovery machine. In the campaign twin, with the same forty hours a week of people, it screens about five hundred forty compositions a year against the LPBF's thirty-three, at about fifty-three dollars of consumables each against seven hundred sixty-nine. One atomizer run of about a kilogram feeds about fifteen DED pads, while every LPBF composition needs its own atomizer lot.

*On screen:* the committed campaign-twin figure `compare/img/twin.png`.
*Sources:* `custom-ded/README.md`, `custom-ded/compare/README.md`, `custom-ded/compare/img/twin.png`

**Five feeders reach the whole box**

The twin assumes five feeders, which reach the whole composition box. CuDED-1 is designed for three: the same count of compositions, but spread over only three to five percent of the box. Two more cost about six and a half thousand dollars, plus a fifth channel.

*On screen:* share of the Cu-Ni-Al-Fe-Mn box each feeder count reaches, as bars, CuDED-1's three marked.
*Sources:* `custom-ded/README.md`, `custom-ded/decisions.md`, `custom-ded/lab-fit/alloy-discovery.md`

## The fast track

**Cheapest dense wall at risk ≤ 0.4 (Pareto study)**

The Pareto study's cheapest dense copper walls, at a risk score of point four or less: for bronze or copper-nickel, pulsed MIG in a booth, about thirty-six thousand dollars and eleven and a half weeks. For pure copper, TIG with cold wire in an argon box, about forty and a half thousand. For powder-fed gradients, an eight-hundred-watt infrared laser, about sixty-eight thousand dollars and twenty-one point three weeks. Arc wire is cheapest, but it can't use the atomizer's powder, and the Mines trial gives the same walls at no capital, so the study would skip the arc machine.

*On screen:* the committed Pareto fronts `fast-track/img/cost_vs_weeks_fronts.png`, the three picks named.
*Sources:* `custom-ded/README.md`, `custom-ded/fast-track/README.md`, `custom-ded/decisions.md`, `custom-ded/pareto/README.md`, `custom-ded/fast-track/img/cost_vs_weeks_fronts.png`

## What to do now

**Do now, with no regrets**

So, this month, with no regrets: ask Facilities for the new circuit and the price of the interlocked panel. Run a trial at Mines and Utah with the lab's bronze powder and a bought copper-nickel lot, before buying. And run the back-reflection study and the six CAD reconstruction children.

*On screen:* the no-regret steps, each with its drafted ping.
*Sources:* `custom-ded/README.md`, `custom-ded/pings/README.md`

**What would put the DED first, or in parallel**

What would move the DED to first? First-year throughput as the only goal: the twin gives two hundred sixty-six compositions in the first year from the order with the DED first, against a hundred eighty-three with the LPBF first. Or no usable aluminum powder from the atomizer, with no blended feed to fall back on. A funded ONR Young Investigator proposal, with a third student, or the LPBF slipping past its fifteen-week top, would argue for starting the DED in parallel.

*On screen:* what would move the DED to first; the twin's first-year counts as two bars.
*Sources:* `custom-ded/README.md`, `custom-ded/compare/README.md`

## Seven questions

**Q1** — card: “LPBF first, DED second: do you agree? If not, what would change the order?”

Question one. LPBF first and DED second: do you agree? If not, what would change the order?

*On screen:* a numbered question card, with who it is for.
*Sources:* `custom-ded/README.md`, `custom-ded/decisions.md`

**Q2** — card: “Must the first DED print pure copper, or are CuNi and NAB enough to start? Pure copper makes it later and dearer.”

Question two. Must the first DED print pure copper, or are copper-nickel and bronze enough to start?

*On screen:* a numbered question card, with who it is for.
*Sources:* `custom-ded/decisions.md`, `custom-ded/README.md`

**Q3** — card: “Once Facilities prices both, which would you fund: a new 40 A circuit, or the panel on the atomizer's transformer, interlocked so the DED never runs with the atomizer, with room for 1.5 kW?”

Question three. Once Facilities prices both, which would you fund: a new forty amp circuit, or the panel on the atomizer's transformer, interlocked so the two never run together, with room for one and a half kilowatts?

*On screen:* a numbered question card, with who it is for.
*Sources:* `custom-ded/decisions.md`, `custom-ded/design/out/power-budget.md`

**Q4** — card: “Leave room for five powder feeders, as the study suggests, or stay with three?”

Question four. Leave room for five powder feeders, as the study suggests, or stay with three?

*On screen:* a numbered question card, with who it is for.
*Sources:* `custom-ded/decisions.md`

**Q5** — card: “What should the Mines and Utah trial settle first: laser power, preheat, feeder count or local shielding?”

Question five. What should the trial at Mines and Utah settle first: laser power, preheat, feeder count, or local shielding?

*On screen:* a numbered question card, with who it is for.
*Sources:* `custom-ded/pings/README.md`

**Q6** — card: “Seen back reflection off copper damage a laser or a head? Would a 3–6° tilt and a return photodiode have stopped it?”

Question six. Have you seen back reflection damage a laser or a head? Would a three to six degree tilt and a return photodiode have stopped it?

*On screen:* a numbered question card, with who it is for.
*Sources:* `custom-ded/safety/README.md`

**Q7** — card: “Which DED subsystem would you own: laser and fiber, head, feeders and gas, motion, enclosure, or lower bay? What would you buy, and what build?”

Question seven. Which DED subsystem would you own: laser and fiber, head, feeders and gas, motion, enclosure, or lower bay? What would you buy, and what build?

*On screen:* a numbered question card, with who it is for.
*Sources:* `custom-ded/pings/README.md`, `custom-ded/decisions.md`

**Seven questions**

That's the study as merged in PR four seventy-one. Please answer in a comment that starts with the question's number. Thank you.

*On screen:* the seven questions, numbered.
