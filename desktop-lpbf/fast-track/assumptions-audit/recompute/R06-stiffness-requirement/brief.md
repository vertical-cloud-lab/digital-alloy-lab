# Recompute R06: The stiffness the scan-head mount actually needs (the 60 Hz requirement)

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

- The scan head (SCANLAB hurrySCAN 25, 5.8 kg), the f-theta lens (EFL 254 mm) and their mount weigh 10.37 kg in all,
  carried on an 80/20 30-series aluminum T-slot frame about 0.6 m above a workbench (a 72 × 36 in., 1-3/4 in. maple
  top on a steel frame, anchored to the slab). The build box sits on the same bench, under the head. A finite-element
  model puts the frame's first mode that moves the spot against the plate at 30-40 Hz on the bench, and at about
  46 Hz on a rigid base.
- Moving parts on or near the bench: two 24 V fans (Noctua NF-F12 industrialPPC-24V-2000, up to 2,000 rpm) and a
  120 mm fan (ebm-papst 4414 F); a water-loop pump (a Procon rotary-vane pump on a 1,725 rpm motor) on the floor or a
  cart nearby; a vibrator on the powder hopper; the stages; the galvos themselves. The building is a university lab
  building on a slab.
- The process: a Gaussian spot about 75 µm across (1/e²), hatch spacing 0.1 mm, 30 µm layers, scan speeds of
  0.5-1.5 m/s. The lens is about 300 mm above the plate.

## The question

1. How much relative motion between the spot and the plate is acceptable in laser powder bed fusion (amplitude, and
   over what frequency range)? Base it on track placement against the hatch spacing and the spot size, and cite what
   commercial machines or the literature hold to.
2. For each source above, estimate the forcing (fans and pump from their balance grade, e.g. ISO 21940-11 G6.3 or
   G2.5; the galvos' reaction torque; floor vibration from VC curves for a lab building) and the resulting spot motion
   as a function of the mount's first natural frequency, for damping ratios of 0.02-0.05, with resonance when a
   forcing frequency is near the mode. Remember a rotation of the head moves the spot by the lever arm to the plate.
3. What natural frequency (or stiffness) keeps the spot motion below the acceptable amplitude? Is 60 Hz a sound
   requirement, too strict, or too loose? What matters more: the frequency, or keeping forcing frequencies off the
   modes?
4. What cheap test on day 0 or 1 would settle it (a tap test with a phone accelerometer, a run with the fans on)?

**The decisions these numbers drive:** building the T-slot frame as drawn (first mode about 34 Hz on the bench)
against a welded steel frame on a rigid stand; where the fans and the pump may run.
