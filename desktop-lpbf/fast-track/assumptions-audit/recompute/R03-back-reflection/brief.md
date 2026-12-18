# Recompute R03: Back reflection into the fiber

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

- Laser: a used IPG YLR-400-SM-EOS, CW single-mode ytterbium fiber laser, 1070 nm, 400 W, M² ≤ 1.1, single-mode
  delivery fiber, a collimator giving a 5 mm (1/e²) beam. No separate optical isolator is in the plan.
- Scan head: SCANLAB hurrySCAN 25 (25 mm aperture, 1064 nm mirrors). F-theta: LINOS 4401-288-000-20, EFL 254.4 mm,
  designed for 1064 nm and a 20 mm beam, AR-coated surfaces. The lens is not telecentric: the chief ray's angle at the
  plate is u = k·r/F for a point r from the lens axis, with k between 0.58 and 0.86.
- Below the lens: a window (Ø100 × 5 mm fused silica, broadband NIR AR coat) about 152 mm above the plate, then a
  Ø101.6 × 1.0 mm fused-silica cover slide (coating unspecified). Both lie flat, normal to the lens axis.
- The lens axis is 30 mm in front of the plate's center. Parts lie between 16 mm and about 61 mm from the axis in one
  direction and within ±52 mm in the other. The controller refuses marks within 15 mm of the lens axis.
- Build plate: 6061, machined or bead-blasted. Powder: AlSi10Mg (later 316L). The process runs mostly in conduction
  mode, at up to 400 W with a spot of about 75 µm.

## The question

1. What does IPG allow for back-reflected power into a YLR-SM laser (watts, or a fraction of output, by wavelength
   band), and what does its manual say about protection (a back-reflection sensor or shutdown)? Cite it.
2. The worst-case power coupled back into the fiber's core at 400 W, for:
   (a) a flat specular surface at the focal plane (a polished or as-machined plate, a flat melt pool), on the axis and
       at the field positions above (16-61 mm from the axis);
   (b) a melt-pool surface tilted by its ripples or its depression, over a range of tilts;
   (c) a keyhole;
   (d) ghost reflections from the window, the slide and the lens surfaces.
   Model the coupling as the overlap of the returning beam with the fiber's mode at the collimator, given where the
   return lands in angle and position at the scan head's aperture.
3. Which geometric rules keep the return below IPG's limit: a keep-off distance from the lens axis, scan directions,
   window tilt? Is an isolator needed?

**The decisions these numbers drive:** the 15 mm keep-off from the lens axis and the hatch-direction rule in the
controller; whether to buy an isolator or a back-reflection monitor; the risk to a used laser bought without a
warranty.
