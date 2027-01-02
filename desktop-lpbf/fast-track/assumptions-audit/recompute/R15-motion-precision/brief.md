# Recompute R15: Motion precision the powder bed needs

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

- The build piston: a 6061 heater platen and plate (the bed for three bars: 112 × 51 mm plate, about 1.5-2 kg with
  its platen, rod and powder) on a rod, driven vertically by a Zaber X-LSM150B linear stage (motorized, 150 mm
  travel). The smaller Ø40 bed uses the same rod.
- Layers are 30 µm thick, of 20-63 µm AlSi10Mg powder.
- The recoater: a blade with a hopper riding on it, moved horizontally across the bed by a second stage at a set
  height, about 120-150 mm of travel.
- No XY stage: the beam is positioned by galvos.

## The question

1. What step size, accuracy and repeatability does the build piston need for 30 µm layers (and for 20 µm)? Use what
   commercial machines specify and what the literature says about layer-thickness error and its effects (lack of
   fusion, spreading defects). Consider the first layers on a bare plate and the steady state.
2. What does the recoater need: height accuracy, straightness and flatness over its travel, parallelism to the plate,
   and speed (typical recoat speeds for blade spreading of 20-63 µm Al powder)?
3. Look up the Zaber X-LSM150B's specs (accuracy, repeatability, microstep size, backlash, maximum thrust and vertical
   load, holding when unpowered, speed). Does it meet question 1 with this load vertically? What needs a brake or a
   counterbalance?
4. What cheap test on day 0 or 1 (a dial indicator, a feeler gauge) checks it?

**The decisions these numbers drive:** keeping the Zaber stage (about $2,900 new, or a used one) against a cheaper
stage or screw; the recoater's build and how it's aligned.
