# Recompute R18: Layer thickness against particle size, and the recoat speed

For issue 560's assumptions audit. This brief is all the design information the checker got.

## Ground rules

- **You are an independent checker.** Work from first principles and primary sources only: makers' datasheets and
  manuals, standards, peer-reviewed papers, and textbooks. **Do not open, grep or list any file in this repository
  outside this folder**, and don't search GitHub or the web for this project (the "desktop LPBF" or "FT-1" of
  vertical-cloud-lab). The point is an answer that doesn't lean on the design's own analysis. The design facts below
  are all you get from the design.
- **Read the primary sources, don't recall them.** Load the web tools first (ToolSearch with the query
  `select:WebSearch,WebFetch`), then search for and open the datasheets, standards and papers you cite. Mark any
  value you couldn't open as "from memory, unverified".
- Write only in this folder: `recompute.py` (a self-contained Python script, numpy/scipy are fine, that computes every
  number in your answer and prints it; run it) and `result.md` (your answer).
- `result.md`: start with a short answer (the numbers, each as low / expected / high). Then each assumption with its
  source (URL or DOI, with the page, table or clause), what you couldn't pin down and how you bounded it, and the
  threshold at which your answer would change the decision named in the question.
- Use US spelling. The repository is public: write no personal details or secrets, and never print environment
  variables.
- Finish by 12:30 UTC at the latest (check `date -u`). Your final reply: a summary of your numbers in 250 words or less.

## The design (facts only)

- Powder: gas-atomized AlSi10Mg, 20-63 µm (D10 about 25-45, D50 about 37-45, D90 about 55-60 µm), true density
  2.67 g/cm³.
- The machine steps the build piston 30 µm per layer and spreads with a blade (a rigid steel blade on a hopper)
  moving at 26 mm/s (the stage's limit) over a 112 × 51 mm plate; the first layers go on a bare, bead-blasted 6061
  plate.
- Laser: about 75 µm spot, up to 400 W; the process window was set for 30 µm layers.

## The question

1. With this powder, is a 30 µm nominal layer feasible? What is the effective (steady-state) powder layer thickness
   for a 30 µm piston step, given the bed's packing and the melt's shrinkage (published values: the effective layer is
   about the step divided by the packing fraction)? What do commercial machines use for AlSi10Mg with 20-63 µm powder?
2. The first layers: how many layers until the layer reaches steady state, and does a bare plate need a thicker first
   layer?
3. What recoat speed suits blade spreading of this powder (published speeds against layer quality and packing), and
   is 26 mm/s slow, typical, or fast?
4. If the effective layer is 50-60 µm rather than 30 µm, what does that change for the melt depth the process needs?

**The decisions these numbers drive:** the 30 µm layer; the process window's lack-of-fusion margin; the recoat time
per layer (and so the build time).
