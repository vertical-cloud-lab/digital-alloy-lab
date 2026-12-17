# Recompute R08: The cross-flow speed: spatter and fume removal against powder pickup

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

- The bed for three tensile bars: a 112 × 51 mm plate in a heated well block. A slot nozzle 120 mm wide and 4 mm tall
  sits with its exit 7 mm in front of the plate's edge, level with the bed, blowing along the plate's 51 mm direction
  to a collector opening 125 × 6 mm, 7 mm behind the plate. The nozzle has a perforated distributor, a three-screen
  pack and a pin splitting the feed jet.
- The smaller bed: a Ø40 plate with a 45 × 4 mm slot nozzle.
- Argon at about 85.6 kPa (Provo, 1,387 m) and room temperature; the plate at 200 °C.
- Process: AlSi10Mg (later 316L), 255-400 W, a spot about 75 µm across, 30 µm layers of 20-63 µm powder (bulk density
  about 1.3-1.5 g/cm³ for AlSi10Mg).

## The question

1. The mean exit velocity of 86 L/min through the 120 × 4 mm slot, and how the jet's speed decays over 7 + 51 mm
   along the bed (a wall jet or a free plane jet); the speed 1-2 mm above the bed across the plate.
2. What cross-flow speed does spatter and fume (condensate) removal need in LPBF, from the literature (e.g. studies of
   gas flow speed against porosity, plume deflection, spatter redeposition)? Give a range for 200-400 W Al alloys.
3. The speed at which the gas starts to lift powder from a 30 µm layer of 20-63 µm AlSi10Mg (and 316L): the
   friction-velocity threshold for entrainment (Shields, Bagnold, or published LPBF denudation and powder-pickup
   studies), translated into a free-stream speed for this geometry.
4. Is there a window between 2 and 3 at 86 L/min? What flow (L/min) puts the speed over the plate in it?

**The decisions these numbers drive:** the 86 L/min flow (which sets the regulator, flow meter, argon use and
cylinders); the nozzle's design (screens and pin); whether the flow should be lower while recoating.
