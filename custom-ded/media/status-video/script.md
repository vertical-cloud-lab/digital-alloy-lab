# Script: Copper DED, the study's answer for the PIs

Issue 524 (ping 12 of the issue 469 study). 24 scenes, 7 questions, 1195 words of narration (Kokoro `af_heart`). Written from [`scenes.py`](scenes.py), which the renderer reads; edit that file, not this one. Each paragraph is one scene; the lines under it say what is on screen and which committed files its numbers come from (the study as merged on `main`, 920f77c410, PR 471).

## The question and the answer

**Copper DED or aluminum LPBF first?**

What if the lab built a custom copper DED instead of the aluminum LPBF? Here's the answer from a one-day design study. Nothing has been bought, built or quoted, and the Laser Safety Officer, EHS and Facilities haven't reviewed it. Seven questions for students and PIs come at the end.

*On screen:* the title, what the study is and isn't, and a still from the animation (labeled).
*Sources:* `custom-ded/README.md`

**The answer**

The answer: don't switch. Build both machines. The aluminum LPBF goes first, as already decided, and the copper DED second. And start the DED's slow steps now, not after the LPBF is running.

*On screen:* the answer in three lines.
*Sources:* `custom-ded/README.md`, `custom-ded/decisions.md`

## Why the LPBF goes first

**The LPBF is ready**

The LPBF goes first because it's ready. PR two ninety-four's pick prints its first sub-size tensile bars about six point seven working weeks after the order, for about seventy-five and a half thousand dollars all-in. It runs on an existing outlet, if Facilities confirms it's free, and EHS has approved the aluminum work. And the lab has no working LPBF today, while it already uses copper DED at Utah and Mines.

*On screen:* weeks from order to first part, LPBF against DED, with their ranges, as bars.
*Sources:* `custom-ded/README.md`, `custom-ded/compare/README.md`

**The DED is not ready**

The DED isn't ready. Its first dense wall is about twenty-one weeks out with one student, or fifteen with two. Thirty-four of its seventy-five bill-of-materials lines are still estimates, and fifty-two of its eighty-two machine parts are envelopes in the CAD. And its one-kilowatt laser needs a new two-oh-eight volt, forty amp circuit, or an interlocked panel on the atomizer's transformer.

*On screen:* four tiles: weeks to the first wall, BOM lines still estimates, CAD parts still envelopes, the new circuit.
*Sources:* `custom-ded/README.md`, `custom-ded/design/out/power-budget.md`

## CuDED-1, the leading design

**CuDED-1, assembled from its CAD**

This is the leading design, CuDED-1, assembled from its CAD. A one-kilowatt fiber laser at ten eighty nanometers feeds a coaxial powder head with four jets. The head moves up and down on the roof of a steel box of point three eight cubic meters, which is both the Class one laser enclosure and the argon chamber. Under it, a three-hundred by three-hundred millimeter ball-screw table carries the plate, on a heater that reaches four hundred degrees.

*On screen:* the text-free animation (0.0–28.0 s of `custom-ded/media/cuded1-assembly-run.mp4`) under the title, labeled as an animation.
*Sources:* `custom-ded/README.md`, `custom-ded/media/README.md`, `custom-ded/design/architecture.md`

**Lower bay, feeders and fiber**

The laser, the controls and the cooling go in the lower bay. There's no chiller: building chilled water runs through a brazed-plate heat exchanger, and a typical build takes about two liters a minute, about thirteen percent of the atomizer's flow. Two disc feeders sit on a shelf at the side. A third, lab-built feeder that weighs its hopper, for the atomizer's half-kilogram lots, isn't drawn yet.

*On screen:* the text-free animation (28.0–52.5 s of `custom-ded/media/cuded1-assembly-run.mp4`) under the title, labeled as an animation.
*Sources:* `custom-ded/README.md`, `custom-ded/media/README.md`, `custom-ded/design/architecture.md`

**Purge, laser on, and a test wall**

With the door shut, the run starts. The chamber is flow-purged with argon at a hundred liters a minute, which takes twenty-five to forty minutes to reach a hundred parts per million of oxygen. The head comes down to its twelve-millimeter standoff, and the four powder jets meet two millimeters below the surface. The run is illustrative, not a simulation. It grows the CAD's sixty by ten by forty millimeter test wall, with the first layers slowed down and the rest as a time-lapse.

*On screen:* the text-free animation (74.0–105.0 s of `custom-ded/media/cuded1-assembly-run.mp4`) under the title, labeled as an animation.
*Sources:* `custom-ded/README.md`, `custom-ded/media/README.md`

**The CAD, and a variant under 2 m**

In the CAD, eighty-two machine parts show no clashes in seven build states. The baseline stands two point one meters tall, over the two-meter target, and weighs about six hundred twenty-five kilograms, an estimate. A variant with the laser and controls in a nineteen-inch rack beside it is one thousand nine hundred ninety-two millimeters tall, also with no clashes.

*On screen:* two CAD renders side by side, labeled: the baseline (2,142 mm) and the rack variant (1,992 mm).
*Sources:* `custom-ded/README.md`, `custom-ded/cad/README.md`

**What it costs**

On the LPBF's all-in basis of seventy-five and a half thousand dollars, CuDED-1 is about seventy-three and a half thousand expected. Its audited bill of materials alone is about fifty-four and a half thousand. Not yet in the bill: the return photodiode, a tilt mount, the rack, and freight and duty, about six to eight thousand dollars more, by estimate.

*On screen:* low, expected and high cost on one axis: the LPBF all-in, CuDED-1 all-in, CuDED-1's audited BOM.
*Sources:* `custom-ded/README.md`, `custom-ded/compare/README.md`, `custom-ded/design/audit/README.md`

## What it prints, and safety

**What 1 kW of IR prints (melt-pool model)**

In the melt-pool model, one kilowatt of infrared covers walls of copper-nickel and nickel-aluminum bronze, which need about point four to point seven kilowatts, and copper-nickel pads on a preheated plate. Bronze pads need about one point five kilowatts cold, one reason to take one and a half kilowatts if the circuit allows. Pure copper walls at room temperature need about two kilowatts of infrared, or half a kilowatt of blue.

*On screen:* the committed melt-pool figure `min_power_summary.png`, with the IR column of the naval alloys boxed.
*Sources:* `custom-ded/README.md`, `custom-ded/sim/meltpool/README.md`, `custom-ded/sim/meltpool/figures/min_power_summary.png`

**Safety shapes the machine**

Safety shapes the machine. The beam and its mirror off copper stay above the eye limit for seventy to a hundred eighteen meters, so the enclosure must be Class one. Polished copper square to the beam can send eight hundred ten to nine hundred seventy watts back toward the fiber, so the study asks for a three to six degree head tilt and a return photodiode, neither designed in yet. And nickel fume needs ninety-seven to ninety-nine point nine percent capture.

*On screen:* three tiles: hazard distance, back-reflected power, nickel-fume capture; the head render beside them.
*Sources:* `custom-ded/README.md`, `custom-ded/safety/README.md`

## Why the DED comes second, not never

**The DED is the better discovery machine**

So why build the DED at all? It's the far better discovery machine. In the campaign twin, with the same forty hours a week of people, it screens about five hundred forty compositions a year against the LPBF's thirty-three, at about fifty-three dollars of consumables each against seven hundred sixty-nine. One atomizer run of about a kilogram feeds about fifteen DED pads, while every LPBF composition needs its own atomizer lot.

*On screen:* the committed campaign-twin figure `compare/img/twin.png`.
*Sources:* `custom-ded/README.md`, `custom-ded/compare/README.md`, `custom-ded/compare/img/twin.png`

**Five feeders reach the whole box**

That count assumes five feeders, which reach the whole composition box. CuDED-1 is designed for three, which reach three to five percent of it. Two more cost about six and a half thousand dollars.

*On screen:* share of the Cu-Ni-Al-Fe-Mn box each feeder count reaches, as bars, CuDED-1's three marked.
*Sources:* `custom-ded/README.md`, `custom-ded/decisions.md`, `custom-ded/lab-fit/alloy-discovery.md`

## The fast track

**The cheapest dense copper wall (Pareto study)**

The Pareto study's cheapest dense copper walls: for any copper alloy, pulsed MIG in a welding booth, about thirty-six thousand dollars and eleven and a half weeks. For pure copper, TIG with cold wire in an argon box, about forty and a half thousand. For powder-fed gradients, an eight-hundred-watt infrared laser, about sixty-eight thousand dollars and twenty-one point three weeks. Arc wire is the cheapest dense route, but it can't use the atomizer's powder. That's why the discovery machine is the laser powder design.

*On screen:* the committed Pareto fronts `fast-track/img/cost_vs_weeks_fronts.png`, the three picks named.
*Sources:* `custom-ded/README.md`, `custom-ded/fast-track/README.md`, `custom-ded/pareto/README.md`, `custom-ded/fast-track/img/cost_vs_weeks_fronts.png`

## What to do now

**Do now, with no regrets**

So, this month, with no regrets: ask Facilities for the new circuit and the price of the interlocked panel. Run a trial at Mines and Utah with the lab's bronze powder and a bought copper-nickel lot, before buying. And run the back-reflection study and the six CAD reconstruction children. Each is a drafted ping.

*On screen:* the no-regret steps, each with its drafted ping.
*Sources:* `custom-ded/README.md`, `custom-ded/pings/README.md`

**What would move the DED to first**

What would move the DED to first? The ONR Young Investigator proposal being funded. The atomizer failing to make usable aluminum powder. First-year throughput being the only goal: the twin gives two hundred sixty-six compositions in the first year from the order with the DED first, against a hundred eighty-three with the LPBF first. Or the LPBF slipping past fifteen weeks.

*On screen:* what would move the DED to first; the twin's first-year counts as two bars.
*Sources:* `custom-ded/README.md`, `custom-ded/compare/README.md`

## Seven questions

**Q1** — card: “LPBF first, DED second: do you agree? If not, what would change the order?”

Question one, for the PIs. LPBF first and DED second: do you agree? If not, what would change the order?

*On screen:* a numbered question card, with who it is for.
*Sources:* `custom-ded/README.md`, `custom-ded/decisions.md`

**Q2** — card: “Must the first DED print pure copper, or are CuNi and NAB enough to start?”

Question two. Must the first DED print pure copper, or are copper-nickel and bronze enough to start?

*On screen:* a numbered question card, with who it is for.
*Sources:* `custom-ded/decisions.md`

**Q3** — card: “A new 40 A circuit, or a panel on the atomizer's transformer? A 1 kW laser, or 1.5 kW?”

Question three. For power, a new forty amp circuit, or a panel on the atomizer's transformer? And a one-kilowatt laser, or one and a half?

*On screen:* a numbered question card, with who it is for.
*Sources:* `custom-ded/decisions.md`, `custom-ded/design/out/power-budget.md`

**Q4** — card: “Three feeders as designed, or room for five? Which would you buy, and which build?”

Question four, for students. Three powder feeders as designed, or room for five? Which would you buy, and which build?

*On screen:* a numbered question card, with who it is for.
*Sources:* `custom-ded/decisions.md`

**Q5** — card: “What should the Mines and Utah trial measure first?”

Question five. What should the trial at Mines and Utah measure first: the power for a dense wall, the preheat, or the powder catch?

*On screen:* a numbered question card, with who it is for.
*Sources:* `custom-ded/pings/README.md`

**Q6** — card: “Seen back reflection off copper damage a fiber laser or a head? What stopped it?”

Question six, for anyone who has run copper. Have you seen back reflection damage a fiber laser or a head? What stopped it?

*On screen:* a numbered question card, with who it is for.
*Sources:* `custom-ded/safety/README.md`

**Q7** — card: “Which part of the DED would you want to build and own?”

Question seven, for students. Which part of the DED would you want to build and own?

*On screen:* a numbered question card, with who it is for.
*Sources:* `custom-ded/pings/README.md`

**Seven questions**

That's the study as merged in PR four seventy-one. The designs, models and sources are linked in the description. Please answer in a comment that starts with the question's number. Thank you.

*On screen:* the seven questions, numbered.
