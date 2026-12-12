# Pareto study: chamber and frame from ready-made parts (issue #387)

**Status: first partial push (2026-12-12 07:30 UTC).** The rows in [`options.csv`](options.csv) are complete
enough for the optimizer to read. This README will be rewritten with the full answer, methods and limits before the
run ends. Until then, the summary table is [`out/options_table.md`](out/options_table.md).

## Answer so far

- **The enclosure is not the hard part. The head mount is.** Every stock metal box with at least two clamps on its
  door seals well past the 30 mbar this study asks for (1.5 × the +20 mbar relief setting). Three such boxes:
  - FT-1's Saginaw with two latches: 85 mbar once the limit is capped by an assumed latch rating;
  - a Wiegmann 16x12x8 with 4 clamps: 345 mbar;
  - a 20x16x8 box with 4 clamps: 176 mbar.

  Sources: [`out/lid_fea.md`](out/lid_fea.md) and the caps in [`sim/options.py`](sim/options.py).
- **A bolted 80/20 frame misses the 60 Hz minimum with the full 10.37 kg head:**
  - FT-1's g3 frame: 43.1 Hz;
  - the braced g4b frame: 55.4 Hz (both from the repo's own model);
  - a bolted bridge over an 80/20 panel box: 29 Hz (17–52 Hz across the joint range,
    [`out/frame_fea.md`](out/frame_fea.md)).
- **Two ways clear 60 Hz.** One is a welded gantry: 74.7 Hz with rigid joints in the repo's model, the weld's upper
  bound. The other is a closed four-wall riser bolted to a rigid chamber top: 77–167 Hz from soft to stiff joints on
  the 12 in. cube ([`out/frame_fea.md`](out/frame_fea.md)).
- **The 12 in. vacuum cube with a closed riser is the stiffest and best-sealed option, but only the Ø40 bed fits.**
  So it can't print sub-size E8 bars. The stock vacuum chambers that take the T3 bed (Ideal 12×12×16 in., Lesker
  BX1616S) are $11,000–13,000 all-in. Ideal's needs 6–8 weeks of fabrication; Lesker shows no lead time.
- **Gloveboxes:** the acrylic one fails the laser enclosure, because acrylic transmits 1070 nm. Its relief is also
  set below the T3's running pressure. A stainless vacuum glovebox can only be used with a switched cover over its
  viewing window and capped glove ports, and it needs the most argon of any option.
- **Purge to 1000 ppm at 20 L/min:**
  - 2.1 min for the cube and 3.1 min for FT-1's box (the repo's CFD);
  - 3.0–5.2 min for the other boxes;
  - 7.6–12.9 min for the gloveboxes.

  The cube and FT-1 figures come from the repo's CFD; the rest are estimates from a 0-D model calibrated on that
  CFD ([`out/purge0d.md`](out/purge0d.md)).

## Files

| File | What it is |
|---|---|
| [`options.csv`](options.csv) | one row per architecture, in the shared Pareto format (`area = chamber`) |
| [`sim/options.py`](sim/options.py) | builds `options.csv`; every cost item carries its source or an `estimate` label |
| [`sim/lid_fea.py`](sim/lid_fea.py), [`sim/lid_cases.json`](sim/lid_cases.json), [`out/lid_fea.md`](out/lid_fea.md) | lid and door seal limit (CalculiX shells on gasket springs; checked against the repo's `ft_struct` 4a) |
| [`sim/purge0d.py`](sim/purge0d.py), [`sim/purge_inputs.json`](sim/purge_inputs.json), [`out/purge0d.md`](out/purge0d.md) | purge time and argon (0-D, calibrated on the repo's purge CFD) |
| [`sim/frame_fea.py`](sim/frame_fea.py), [`out/frame_fea.md`](out/frame_fea.md) | head-mount first mode (CalculiX, reusing `ft_joints.py`'s bolted-joint springs) |
