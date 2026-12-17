# Transcript: Copper DED or aluminum LPBF first?

The narration as the captions show it ([`captions.en.srt`](captions.en.srt)), one paragraph per scene, each headed by its time in the cut ([on YouTube](https://www.youtube.com/watch?v=R2FNKfitGIg)). The script with each scene's on-screen notes and sources is [`script.md`](script.md); the questions, with where each answer goes, are [`questions.md`](questions.md). Written by `describe.py`.

## The question and the answer

**[0:00](https://www.youtube.com/watch?v=R2FNKfitGIg&t=0s) Copper DED or aluminum LPBF first?** What if the lab built a custom copper DED instead of the aluminum LPBF? Here's the answer from a one-day design study. Nothing has been bought, built or quoted, and the Laser Safety Officer, EHS and Facilities haven't reviewed it.

**[0:16](https://www.youtube.com/watch?v=R2FNKfitGIg&t=16s) The answer.** The answer: don't switch; build both. The aluminum LPBF goes first, as decided, and the copper DED second. Start the DED's slow steps now, and start building it when the LPBF prints its first bars or the ONR proposal is funded, whichever comes first.

## Why the LPBF goes first

**[0:35](https://www.youtube.com/watch?v=R2FNKfitGIg&t=35s) The LPBF is ready.** The LPBF goes first because it's ready. PR 294's pick prints its first sub-size tensile bars about 6.7 working weeks after the order. It runs on an existing outlet, if Facilities confirms it's free, and EHS has approved the aluminum work. And the lab has no working LPBF today, while it already uses copper DED at Utah and Mines.

**[0:59](https://www.youtube.com/watch?v=R2FNKfitGIg&t=59s) The DED is not ready.** The DED isn't ready. Its first dense wall is about 21–22 weeks out with one student, or about 15 with two. 34 of its 75 bill-of-materials lines are still estimates, and 52 of its 82 machine parts are envelopes in the CAD. And its 1 kW laser needs a new 208 V, 40 A circuit, or an interlocked panel on the atomizer's transformer.

## CuDED-1, the leading design

**[1:23](https://www.youtube.com/watch?v=R2FNKfitGIg&t=83s) CuDED-1, assembled from its CAD.** This is the leading design, CuDED-1. A 1 kW fiber laser at 1,080 nm feeds a coaxial powder head with four jets. The head moves up and down on the roof of a steel box of 0.38 m³, which is both the Class 1 laser enclosure and the argon chamber. Under it, a 300 × 300 mm ball-screw table carries the plate, on a heater that reaches 400 °C.

**[1:50](https://www.youtube.com/watch?v=R2FNKfitGIg&t=110s) Lower bay, feeders and fiber.** The lower bay holds the laser, the controls and the cooling. There's no chiller: building chilled water runs through a brazed-plate heat exchanger, if the supply proves cold enough and has flow to spare, neither confirmed yet. A typical build takes about 2 liters a minute, about 13 % of the atomizer's flow. Two disc feeders sit on a shelf at the side; a third, lab-built feeder that weighs its hopper, for the atomizer's 0.5 kg lots, isn't drawn yet.

**[2:16](https://www.youtube.com/watch?v=R2FNKfitGIg&t=136s) Purge, laser on, and a test wall.** The chamber is flow-purged with argon at 100 liters a minute, which takes 25–40 minutes to reach 100 ppm of oxygen. The head comes down to its 12 mm standoff, and the four powder jets meet 2 mm below the surface. The run is illustrative, not a simulation: it grows the CAD's 60 × 10 × 40 mm test wall, with the first layers slowed down and the rest as a time-lapse.

**[2:42](https://www.youtube.com/watch?v=R2FNKfitGIg&t=162s) The CAD, and the suggested rack variant.** In the CAD, 82 machine parts show no clashes in seven build states. But the baseline stands 2.1 m tall, over the 2 m target, and with the real laser's connectors its fiber bend shrinks to about 67 mm, by estimate. A variant that moves the laser and controls into a rack fixes both: 1,992 mm tall, with a 200 mm bend and no clashes.

**[3:06](https://www.youtube.com/watch?v=R2FNKfitGIg&t=186s) What it costs.** In the fast track's model, CuDED-1 costs about $73,500, close to the LPBF's $75,500 all-in, though the two totals aren't built the same way. The DED's range is far wider, and its audited bill of materials still leaves out about $6,000–8,000 of known items, by estimate.

## What it prints, and safety

**[3:28](https://www.youtube.com/watch?v=R2FNKfitGIg&t=208s) What 1 kW of IR prints (melt-pool model).** In the melt-pool model, copper-nickel and nickel-aluminum bronze walls need about 0.4–0.7 kW of infrared, and pads on a cold plate 1.1–1.6 kW. So 1 kW covers the walls, and copper-nickel pads on a preheated plate. Bronze pads are one reason to take 1.5 kW, if the circuit allows. Pure copper walls need about 2 kW cold, or 0.5 kW of blue. Published infrared walls used less power, so these infrared numbers are conservative.

**[4:00](https://www.youtube.com/watch?v=R2FNKfitGIg&t=240s) Safety shapes the machine.** The beam, and its mirror image off polished copper, stay above the eye limit for 70–118 m, so the enclosure must be Class 1. Polished copper square to the beam can send 810–970 W back toward a wider fiber than CuDED-1 uses. So the study asks for a 3–6° head tilt and a return photodiode, neither designed in yet. And nickel fume needs 97–99.9 % capture.

## Why the DED comes second, not never

**[4:30](https://www.youtube.com/watch?v=R2FNKfitGIg&t=270s) The DED is the better discovery machine.** So why build the DED at all? It's the far better discovery machine. In the campaign twin, with the same 40 hours a week of people, it screens about 540 compositions a year against the LPBF's 33, at about $53 of consumables each against $769. One atomizer run of about a kilogram feeds about 15 DED pads, while every LPBF composition needs its own atomizer lot.

**[4:59](https://www.youtube.com/watch?v=R2FNKfitGIg&t=299s) Five feeders reach the whole box.** The twin assumes five feeders, which reach the whole composition box. CuDED-1 is designed for three: the same count of compositions, but spread over only 3–5 % of the box. Two more cost about $6,500, plus a fifth channel.

## The fast track

**[5:16](https://www.youtube.com/watch?v=R2FNKfitGIg&t=316s) Cheapest dense wall at risk ≤ 0.4 (Pareto study).** The Pareto study's cheapest dense copper walls, at a risk score of 0.4 or less: for bronze or copper-nickel, pulsed MIG in a booth, about $36,000 and 11.5 weeks. For pure copper, TIG with cold wire in an argon box, about $40,500. For powder-fed gradients, an 800 W infrared laser, about $68,000 and 21.3 weeks. Arc wire is cheapest, but it can't use the atomizer's powder, and the Mines trial gives the same walls at no capital, so the study would skip the arc machine.

## What to do now

**[5:52](https://www.youtube.com/watch?v=R2FNKfitGIg&t=352s) Do now, with no regrets.** So, this month, with no regrets: ask Facilities for the new circuit and the price of the interlocked panel. Run a trial at Mines and Utah with the lab's bronze powder and a bought copper-nickel lot, before buying. And run the back-reflection study and the six CAD reconstruction children.

**[6:10](https://www.youtube.com/watch?v=R2FNKfitGIg&t=370s) What would put the DED first, or in parallel.** What would move the DED to first? First-year throughput as the only goal: the twin gives 266 compositions in the first year from the order with the DED first, against 183 with the LPBF first. Or no usable aluminum powder from the atomizer, with no blended feed to fall back on. A funded ONR Young Investigator proposal, with a third student, or the LPBF slipping past its 15-week top, would argue for starting the DED in parallel.

## Seven questions

**[6:41](https://www.youtube.com/watch?v=R2FNKfitGIg&t=401s) Q1.** Question one. LPBF first and DED second: do you agree? If not, what would change the order?

**[6:50](https://www.youtube.com/watch?v=R2FNKfitGIg&t=410s) Q2.** Question two. Must the first DED print pure copper, or are copper-nickel and bronze enough to start?

**[6:57](https://www.youtube.com/watch?v=R2FNKfitGIg&t=417s) Q3.** Question three. Once Facilities prices both, which would you fund: a new 40 A circuit, or the panel on the atomizer's transformer, interlocked so the two never run together, with room for 1.5 kW?

**[7:12](https://www.youtube.com/watch?v=R2FNKfitGIg&t=432s) Q4.** Question four. Leave room for five powder feeders, as the study suggests, or stay with three?

**[7:19](https://www.youtube.com/watch?v=R2FNKfitGIg&t=439s) Q5.** Question five. What should the trial at Mines and Utah settle first: laser power, preheat, feeder count, or local shielding?

**[7:28](https://www.youtube.com/watch?v=R2FNKfitGIg&t=448s) Q6.** Question six. Have you seen back reflection damage a laser or a head? Would a 3–6° tilt and a return photodiode have stopped it?

**[7:38](https://www.youtube.com/watch?v=R2FNKfitGIg&t=458s) Q7.** Question seven. Which DED subsystem would you own: laser and fiber, head, feeders and gas, motion, enclosure, or lower bay? What would you buy, and what build?

**[7:50](https://www.youtube.com/watch?v=R2FNKfitGIg&t=470s) Seven questions.** That's the study as merged in PR 471. Please answer in a comment that starts with the question's number. Thank you.
