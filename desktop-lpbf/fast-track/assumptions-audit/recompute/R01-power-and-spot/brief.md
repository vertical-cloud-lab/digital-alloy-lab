# Recompute R01: Laser power and spot size at the plate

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

- Laser: a used IPG YLR-400-SM-EOS, a CW single-mode ytterbium fiber laser, 1070 nm, rated 400 W, M² 1.05 typical and
  1.1 maximum (IPG's YLR-SM figures). Its output collimator gives a 5 mm (1/e²) collimated beam (IPG's standard
  collimators are 5 mm and 7.5 mm).
- Scan head: a used SCANLAB hurrySCAN 25 (about 2003), 25 mm aperture, mirrors coated for 1064 nm, rated 1500 W.
- F-theta lens: a used LINOS (Excelitas) F-Theta-Ronar 4401-288-000-20: EFL 254.4 mm, designed for 1064 nm and a
  20 mm beam, transmission over 96 % in its datasheet.
- Below the lens: a closed tube to a window in the lid of the build box, then a cover slide under the window. The window
  is Edmund Optics #29-606, Ø100 × 5 mm Corning 7980 fused silica with Edmund's broadband NIR II coating. The cover
  slide is a Ø101.6 × 1.0 mm fused-silica disk (its coating isn't specified: treat it as uncoated, and say what an AR
  coat changes). The window is about 152 mm above the build plate. The box is filled with argon. Soot and condensate
  from the process deposit on the slide over a build.
- The lens axis is 30 mm in front of the plate's center (non-telecentric lens). Parts are built from about 16 mm to
  about 61 mm from the axis in one direction and ±52 mm in the other.
- Layers are 30 µm thick; the powder is 20-63 µm AlSi10Mg.

## The question

1. What fraction of the laser's set power reaches the plate, element by element (collimator, the two galvo mirrors,
   the f-theta, the window, the slide), with a clean slide and with a sooted one? Give watts at the plate for a 400 W
   set point, low / expected / high.
2. What is the 1/e² spot diameter at focus? How far can the plate be from focus before the diameter grows by 5 % and
   by 10 %? How much do the field position (the lens's field curvature and the off-axis angle) and the plate's
   flatness add? Bound what you can't pin down.
3. How far do the 5 mm window and the 1.0 mm slide move the focus?
4. How strong is the thermal lens in the window and the slide at 400 W (beam about 3 mm across at the window), clean
   and sooted, and does it move the focus by more than the depth of focus from question 2?

**The decisions these numbers drive:** whether the power at the plate is enough for the process (a 400 W laser was
bought rather than a cheaper 200 or 300 W one); the energy density of the starting parameters; the focus tolerance at
assembly and the plate's flatness; whether the slide has to be changed during a build.
