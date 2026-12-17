Our lab at BYU asked whether to build a custom copper directed energy deposition (DED) machine instead of the custom aluminum laser powder-bed fusion (LPBF) machine it has been designing. This is the study's answer for the PIs: build both, the aluminum LPBF first and the copper DED second, and start the DED's slow steps now. It covers the leading DED design (CuDED-1), its cost, what 1 kW of IR prints, safety, why the DED is the better discovery machine, the fast track, and what would move the DED to first.

This is a preliminary cut. It reflects the study as merged in PR 471 (issue 469), a one-day design study: nothing has been bought, built or quoted by a person, and BYU's Laser Safety Officer, EHS and Facilities have not reviewed it. Design work that started after PR 471 (CAD reconstructions, subsystem Pareto studies) is not in it. Prices over $1,000 are rounded to the nearest $500; the ones marked as estimates are ours. The machine shown is a CAD model and its run is an illustrative animation, not a simulation.

We'd like your answers to seven questions. Please reply in a comment that starts with the question's number, for example "Q3: ...".

Q1 (6:31): LPBF first, DED second: do you agree? If not, what would change the order?
Q2 (6:41): Must the first DED print pure copper, or are CuNi and NAB enough to start?
Q3 (6:49): The interlocked panel on the atomizer's transformer, with room for a 1.5 kW laser, or a new 40 A circuit?
Q4 (7:02): Leave room for five powder feeders, as the study suggests, or stay with three?
Q5 (7:10): What should the Mines and Utah trial settle first: laser power, preheat, feeder count or shielding?
Q6 (7:20): Seen back reflection off copper damage a laser or a head? Would a 3–6° tilt and a return photodiode have stopped it?
Q7 (7:33): Which of the six DED subsystems would you take on? Which parts would you buy, and which build?

Chapters
0:00 The question and the answer
0:31 Why the LPBF goes first
1:20 CuDED-1, the leading design
3:24 What it prints, and safety
4:22 Why the DED comes second, not never
5:09 The fast track
5:43 What to do now
6:31 Seven questions

Sources, in our public repository (the study as merged, PR 471):
The answer, the design and every number's source: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/920f77c410b8/custom-ded/README.md
Open decisions: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/920f77c410b8/custom-ded/decisions.md
LPBF against DED, and the campaign twin: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/920f77c410b8/custom-ded/compare/README.md
Melt-pool model: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/920f77c410b8/custom-ded/sim/meltpool/README.md
Fast track and Pareto study: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/920f77c410b8/custom-ded/fast-track/README.md
Safety: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/920f77c410b8/custom-ded/safety/README.md
The animation: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/920f77c410b8/custom-ded/media/README.md (on its own, without narration: https://www.youtube.com/watch?v=fiUeDxkCFAE)
Drafted next steps: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/920f77c410b8/custom-ded/pings/README.md
Script, number check and the code that made this video: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/28bab71a774d/custom-ded/media/status-video/README.md

Narration: Kokoro TTS (voice af_heart). Charts: matplotlib. CAD: CadQuery. Animation: PyVista.
