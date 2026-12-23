# Recompute R12: Room O₂ after an argon release, and the alarm set points

For issue 560's assumptions audit. This brief is all the design information the checker got.

## Ground rules

- **You are an independent checker.** Work from first principles and primary sources only: makers' datasheets and
  manuals, standards, peer-reviewed papers, and textbooks. **Do not open, grep or list any file in this repository
  outside this folder**, and don't search GitHub or the web for this project (the "desktop LPBF" or "FT-1" of
  vertical-cloud-lab). The point is an answer that doesn't lean on the design's own analysis. The design facts below
  are all you get from the design.
- Write only in this folder: `recompute.py` (a self-contained Python script, numpy/scipy are fine, that computes every
  number in your answer and prints it; run it) and `result.md` (your answer).
- `result.md`: start with a short answer (the numbers, each as low / expected / high). Then each assumption with its
  source (URL or DOI, with the page, table or clause), what you couldn't pin down and how you bounded it, and the
  threshold at which your answer would change the decision named in the question.
- Use US spelling. The repository is public: write no personal details or secrets, and never print environment
  variables.
- Finish by 11:50 UTC at the latest (check `date -u`). Your final reply: a summary of your numbers in 250 words or less.

## The design (facts only)

- The machine stands in a containment enclosure inside room CB 154 (BYU, Provo, 1,387 m). The enclosure is about
  1,300 ft³ (about 37 m³), with strip doors to the rest of the room. Its air is recirculated by a dehumidifier at
  337-391 CFM through a MERV 13 filter; how much fresh air it gets isn't known. The building has a lab exhaust.
- Argon: UHP, in size-300 cylinders (look up the contents), one on line and a second one connected or in reserve,
  through a regulator and a flow meter. The machine uses 20 L/min while purging and 86 L/min while lasing, and its
  exhaust goes through a HEPA filter to the building exhaust. An atomizer in the same room also uses argon (8 bar, up
  to 100 L/min while purging, 15 L/min on average), from its own cylinders.
- A room O₂-deficiency monitor (Macurco OX-6) is in the plan.

## The question

1. The O₂ fraction in the enclosure after a release of one full size-300 cylinder, and of two, into still air, with no
   exchange and with a modest exchange (say 1-4 air changes per hour of fresh air). Treat the release as well mixed,
   and then bound stratification (argon is about 1.38 times as dense as air).
2. The time to 19.5 % O₂ for leaks of 86 L/min (a flow meter left open), 200 L/min, and a failed regulator or a broken
   1/4 in. line at cylinder pressure (estimate the choked flow).
3. What alarm set points should the monitor use? Compare OSHA 1910.134's 19.5 %, CGA and ASHRAE guidance, and common
   lab practice (a warning and an evacuation level), the OX-6's own defaults, accuracy and response time.
4. Which mitigations matter most: a flow-limiting orifice in the supply line, an exhaust interlock, cylinder location?

**The decisions these numbers drive:** buying the room O₂ monitor (about $650-1,300) and its set points; whether a
second size-300 cylinder in the room is acceptable (EHS has to agree); a flow-limiting orifice.
