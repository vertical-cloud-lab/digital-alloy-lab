# Recompute R15b: Precision of the BYU-built screw piston

For issue 560's assumptions audit. This brief is all the design information the checker got. (R15's brief described the piston as a Zaber X-LSM150B; the `now` plan builds a screw piston instead, so this re-asks the piston half of R15 on the right hardware.)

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
- Finish by 01:30 UTC on Dec 18 at the latest (check `date -u`). Your final reply: a summary of your numbers in 250 words or less.

## The design (facts only)

- The build piston is built in-house: an SFU1204 rolled ball screw (12 mm, 4 mm lead; the kit is listed as C7, which is the seller's claim, not checked)
  turned by a closed-loop NEMA 17 stepper (52 N·cm holding torque, 200 full steps a turn, a 1000-line encoder that resolves about 1 µm at the nut, and
  an alarm on a lost step), coupled directly. The nut carries the platen on a rod; the carriage runs on two MGN12H
  blocks on miniature rails (rail accuracy class not specified, possibly unclassed).
- The load: the platen, plate and powder of the bed for three bars (112 × 51 mm plate), plus the breakout and drag of
  one or two O-rings sealing the piston in its bore: about 33 N with one O-ring at 10 % squeeze, up to about 62 N with
  two at 15 %.
- The piston only moves down while building, one 30 µm layer at a time (later perhaps 20 µm), over a build of up to
  about 15 mm; the stroke is about 40-60 mm. The plate is 112 mm long.
- The driver microsteps (the step setting isn't fixed yet).

## The question

1. The layer-step resolution and accuracy: a 30 µm layer is 1.5 full steps on this screw. What does microstepping give
   in practice (microstep angle error of a hybrid stepper under load), and what does the closed-loop encoder fix? What
   per-layer thickness error and what cumulative error over 15 mm (the screw's lead error by class, e.g. C7 or C10)?
2. Backlash: with the load always pushing the nut the same way, does it matter? What happens on the first approach
   after homing and on any upward move?
3. Tilt and straightness: the change in the plate's tilt across 112 mm over the stroke, from the rails' running
   parallelism and the blocks' fit (by accuracy class, and for unclassed rails), and what leveling it needs.
4. Back-driving: does a 4 mm lead ball screw back-drive under 33-62 N with the motor unpowered (lead efficiency,
   detent torque of a NEMA 17)? What happens on a power loss, and is a brake, a counterweight or a gearbox needed?
5. The day-0 or day-1 test (a dial indicator) that checks 1-4, and its pass marks.

**The decisions these numbers drive:** building the piston in-house rather than buying the Zaber X-VSR20A ($3,025,
the later upgrade); whether it needs a brake, a gearbox or better rails; the layer thickness it can hold.
