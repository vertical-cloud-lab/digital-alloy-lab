# Recompute R07: Purge time, the O₂ floor and argon per build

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

- The build box: a 304 stainless NEMA 4X enclosure, 16 × 12 × 8 in. inside, with a gasketed door and lid, about
  1.7 L of internals, so about 23.5 L of gas. A Ø100 window in the lid.
- Purge: UHP argon at 20 L/min (volume flow in the box) through a sintered diffuser low on one wall, with a vent at
  the top of the door open through a ball valve. Then, while lasing, a cross-flow of 86 L/min from a 120 × 4 mm slot
  nozzle to a collector, exhausted through a HEPA filter to the building exhaust. Between scans or in thermal dwells
  the flow can drop to 2-5 L/min.
- A trace O₂ analyzer (Alpha Omega Series 3000, ppm range) samples the box.
- Site: Provo, Utah, 1,387 m (about 85.6 kPa). Argon from size-300 cylinders (UHP).
- A build of three sub-size tensile bars takes about 4-11 h, with the laser (and the full cross-flow) on for about
  80 % of the time with no dwell; with dwells, the full flow runs for less of it.

## The question

1. The time and argon to reach 1000, 500 and 100 ppm O₂ from air: (a) perfect mixing, (b) ideal displacement (argon is
   denser than air and enters low; air leaves at the top), (c) what to expect in practice, with sources (published
   purge measurements of similar chambers, or tracer studies).
2. The O₂ floor once purged: back-diffusion through the vent and the exhaust line, leaks at the gaskets and fittings,
   permeation through elastomer gaskets, and the cylinder's own O₂, at 2-5 L/min and at 86 L/min.
3. What O₂ level does LPBF of AlSi10Mg (and 316L) need: what do commercial machines hold to, and what does the
   literature show for porosity, oxide films and spatter against O₂ (100, 1000, 5000 ppm)? Is 1000 ppm to start, or
   100 ppm, the right target?
4. Argon per build, in liters and in size-300 cylinders (look up the contents), for the build above. How many cylinders
   does a build need, and does a build need a second cylinder on line?

**The decisions these numbers drive:** the purge time in the schedule and the controller; the O₂ thresholds to start
and to abort the laser; buying and installing a second argon cylinder (which needs EHS's OK).
