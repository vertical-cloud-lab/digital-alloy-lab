# Recompute R02: Absorptivity and the AlSi10Mg process window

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

- Laser: CW single-mode fiber laser, 1070 nm, 400 W maximum set point. Assume 90-97 % of the set power reaches the
  plate.
- Spot at the plate: a Gaussian with a 1/e² diameter of about 75 µm (take 65-90 µm as the range).
- Layer thickness: 30 µm (also consider 20 and 40 µm).
- Plate preheat: 200 °C. Argon atmosphere, with a cross-flow over the bed.
- Powder: gas-atomized AlSi10Mg, 20-63 µm, from a commercial supplier at first and later from the lab's own atomizer.
  Later alloys: 316L stainless, and a 319-type Al-Si-Cu alloy.
- Build plate: 6061 aluminum.
- First parts: small cubes, then three sub-size ASTM E8 tensile bars per build.

## The question

1. The absorptivity at 1070 nm of AlSi10Mg as (a) a flat solid (polished and as-built), (b) a powder bed, and (c) a melt
   pool in conduction mode and in keyhole mode, with sources. The same for 316L, and for the 6061 plate.
2. For AlSi10Mg at 30 µm, the process window for near-full density (over 99 %) with this spot: power, scan speed,
   hatch and the resulting volumetric energy density. Use published process maps, and check them with a melt-pool
   model (Rosenthal or Eagar-Tsai, with King et al.'s normalized enthalpy for the keyhole threshold, and a lack-of-
   fusion criterion on melt-pool depth and hatch overlap). Propose a starting set.
3. Is a 400 W maximum enough for a practical build rate (the scan speed at full density, in mm/s and mm³/s)? What is the
   least laser power that still gives a usable window (say, full density at 0.5 m/s or more at 30 µm)? Would 300 W or
   200 W work, and at what build rate?
4. The same questions, briefly, for 316L.

**The decisions these numbers drive:** buying a 400 W laser (against a cheaper 200 or 300 W one); the starting set for
the first coupons; the 30 µm layer.
