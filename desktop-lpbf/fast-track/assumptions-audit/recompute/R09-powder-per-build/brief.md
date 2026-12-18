# Recompute R09: Powder per build and the hopper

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

- Build beds: (a) a Ø40 mm plate (with a Ø25 sleeve option), for small cubes; (b) a 112 × 51 mm plate carrying three
  sub-size ASTM E8 tensile blanks, each 104 × 13 mm in plan and 11 mm tall including a 3 mm base (8 mm of bar on a
  3 mm base).
- Layer thickness 30 µm: the build piston drops one layer, the recoater spreads, and the excess goes to an overflow
  slot at the plate's end.
- The powder comes from a hopper that rides with the recoater and doses through a 1.5 mm slit when vibrated, with the
  hopper parked for the Ø40 and Ø25 beds. The hopper holds about 42 g of AlSi10Mg (its V-bottom body is about
  30 × 57 mm in plan and 95 mm tall, about 125 cm³ inside).
- Powder: AlSi10Mg (true density about 2.67 g/cm³), 20-63 µm.

## The question

1. The powder used per layer and per build for each bed: the build piston's displacement times the bed's packing
   density, with the dose factor that commercial machines and the literature use (spreading over a dosed bed needs
   1.2-2 times the layer's volume; say what you use and why), plus the first layers' fill and the overflow.
2. How many layers does a 42 g hopper dose before refilling, for each bed? How many refills does each build need?
3. The total powder to buy or make for the first campaign: say five Ø40 builds of 10-15 mm cubes and three builds of
   the three tensile bars, with sieving losses and what can be reused.
4. Check the hopper's 42 g against its ~125 cm³ and AlSi10Mg's apparent and tap densities (look them up).

**The decisions these numbers drive:** the hopper's size (refills mean opening the box, which costs a purge each
time); how much powder to buy for the first builds; how many atomizer runs the lab's own powder needs.
