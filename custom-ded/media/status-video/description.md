Our lab at BYU asked whether to build a custom copper directed energy deposition (DED) machine instead of the custom aluminum laser powder-bed fusion (LPBF) machine it has been designing. This is the study's answer for the PIs: build both, the aluminum LPBF first and the copper DED second, and start the DED's slow steps now. It covers the leading DED design (CuDED-1), its cost, what 1 kW of IR prints, safety, why the DED is the better discovery machine, the fast track, and what would move the DED to first.

This is a preliminary cut, v2. It reflects the study as merged in PR 471 (issue 469), a one-day design study: nothing has been bought, built or quoted by a person, and BYU's Laser Safety Officer, EHS and Facilities have not reviewed it. Design work that started after PR 471 (CAD reconstructions, subsystem Pareto studies) is not in it. Prices over $1,000 are rounded to the nearest $500; the ones marked as estimates are ours. The machine shown is a CAD model and its run is an illustrative animation, not a simulation.

v2 replaces v1 (https://www.youtube.com/watch?v=cHQ6MMo9KQU), uploaded the same day. An independent check of v1 found no wrong numbers, but places where it left out what the study says: when to start building the DED, that starting it in parallel needs a third student, and the baseline's tight fiber bend. v2 adds them, and makes questions 3 and 7 answerable.

The do-now steps are already open GitHub issues, so please add to those rather than starting new requests: power and Facilities https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/512, the Mines and Utah trial https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/513, back reflection https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/514, and the six CAD children https://github.com/vertical-cloud-lab/digital-alloy-lab/issues?q=is%3Aissue+%22CAD+fidelity%22.

We'd like your answers to seven questions. Please reply in a comment that starts with the question's number, for example "Q3: ...".

Q1 (6:41): LPBF first, DED second: do you agree? If not, what would change the order?
Q2 (6:50): Must the first DED print pure copper, or are CuNi and NAB enough to start? Pure copper makes it later and dearer.
Q3 (6:57): Once Facilities prices both, which would you fund: a new 40 A circuit, or the panel on the atomizer's transformer, interlocked so the DED never runs with the atomizer, with room for 1.5 kW?
Q4 (7:12): Leave room for five powder feeders, as the study suggests, or stay with three?
Q5 (7:19): What should the Mines and Utah trial settle first: laser power, preheat, feeder count or local shielding?
Q6 (7:28): Seen back reflection off copper damage a laser or a head? Would a 3–6° tilt and a return photodiode have stopped it?
Q7 (7:38): Which DED subsystem would you own: laser and fiber, head, feeders and gas, motion, enclosure, or lower bay? What would you buy, and what build?

Chapters
0:00 The question and the answer
0:35 Why the LPBF goes first
1:23 CuDED-1, the leading design
3:28 What it prints, and safety
4:30 Why the DED comes second, not never
5:16 The fast track
5:52 What to do now
6:41 Seven questions

Sources, in our public repository (the study as merged, PR 471):
The answer, the design and every number's source: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/920f77c410b8/custom-ded/README.md
Open decisions: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/920f77c410b8/custom-ded/decisions.md
LPBF against DED, and the campaign twin: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/920f77c410b8/custom-ded/compare/README.md
Melt-pool model: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/920f77c410b8/custom-ded/sim/meltpool/README.md
Fast track and Pareto study: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/920f77c410b8/custom-ded/fast-track/README.md
Safety: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/920f77c410b8/custom-ded/safety/README.md
The animation: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/920f77c410b8/custom-ded/media/README.md (on its own, without narration: https://www.youtube.com/watch?v=fiUeDxkCFAE)
Drafted next steps: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/920f77c410b8/custom-ded/pings/README.md
Script, number check and the code that made this video: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/540f1f1c87fa/custom-ded/media/status-video/README.md

Narration: Kokoro TTS (voice af_heart). Charts: matplotlib. CAD: CadQuery. Animation: PyVista.
