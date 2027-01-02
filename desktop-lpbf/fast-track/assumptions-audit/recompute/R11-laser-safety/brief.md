# Recompute R11: Laser-safety numbers: MPE, NOHD, eyewear OD and the Class 1 enclosure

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

- Laser: CW 1070 nm, 400 W maximum, M² ≤ 1.1, a 5 mm (1/e²) collimated beam from the collimator into a 2-axis scan
  head, then an f-theta lens (EFL 254 mm) focusing to a spot about 75 µm across on the plate, about 300 mm below the
  lens. A visible guide laser (red, under 1 mW) shares the path.
- The enclosure: the collimator, scan head and lens sit in a frame; a closed tube runs from the lens to a Ø100 ×
  5 mm fused-silica window in the lid of a 304 stainless NEMA 4X box (16 × 12 × 8 in., sheet about 1.9 mm). The box's
  door and lid are interlocked through a safety relay (Omron G9SE) with two direct-opening tongue switches; opening
  either drops the laser's enable. A bimetal temperature switch sits behind each stray-beam surface. The laser is
  only fired above the guide laser with the box closed.
- Eyewear in the plan: three pairs of a universal-frame laser safety glass for 1070 nm (model "LG1").
- The room: a lab with strip doors, a NOTICE sign at the doors.

## The question

1. The eye and skin MPE at 1070 nm for 0.25 s (aversion doesn't apply at 1070 nm: say what exposure time to use), 10 s
   and 8 h, per ANSI Z136.1 (2014 or 2022) or IEC 60825-1.
2. The NOHD for (a) the collimated 5 mm beam, (b) the beam diverging from the focus, and (c) diffuse reflection from
   the plate and the melt pool, at 400 W.
3. The optical density eyewear needs for each case, and whether a 1070 nm glass called "LG1" (identify it: Thorlabs'
   LG1 family) meets it. How long does the eyewear's filter hold a direct 400 W hit?
4. What makes a machine like this Class 1 under IEC 60825-1 and 21 CFR 1040.10 (protective housing, interlocks,
   labels, accessible emission under single-fault conditions)? Does a stainless box with a fused-silica beam window
   (transparent at 1070 nm: the beam goes through it into the box) qualify, and what must the box's walls withstand
   (time to burn through 1.9 mm 304 at the focus, at 400 W)? What does a Class 1 machine let the lab skip (a
   controlled area, a barrier, eyewear in normal operation)?

**The decisions these numbers drive:** treating FT-1 as a Class 1 machine (no service barrier or curtain, no lit door
sign); buying three pairs of LG1; what to ask the Laser Safety Officer.
