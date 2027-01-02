# Recompute R16: Scan-head speed limits at f = 254 mm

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

- Scan head: a used SCANLAB hurrySCAN 25 (about 2003, 25 mm aperture, analog XY2-100 interface), driven by a SCANLAB
  RTC4 card. F-theta lens: EFL 254.4 mm.
- The process wants 1.25 m/s for hatching at a 0.10 mm hatch, with hatch vectors about 13 mm long (across the bars) and
  contours, on a field about 104 × 45 mm.

## The question

1. What are the hurrySCAN 25's dynamic specs (tracking error, step response for 1 % and 10 % of the field, maximum
   marking and positioning speeds at a stated focal length, and how they scale to 254.4 mm)? Cite SCANLAB's datasheet.
2. Can the head mark at 1.25 m/s at f = 254.4 mm with acceptable quality? What limits it (the galvo's acceleration, the
   tracking error, the "marking speed" definition)?
3. For 13 mm hatch vectors at 1.25 m/s, how much time per vector goes to acceleration, delays (laser on/off, mark and
   polygon delays) or skywriting, and what fraction of the layer time is that? Compare with 104 mm vectors.
4. What happens to the process (the energy at vector ends, the build time) if the head can only do 0.8 or 1.0 m/s?

**The decisions these numbers drive:** the starting scan speed (the process window was set at about 1.25 m/s); the
build time; whether a faster head is needed.
