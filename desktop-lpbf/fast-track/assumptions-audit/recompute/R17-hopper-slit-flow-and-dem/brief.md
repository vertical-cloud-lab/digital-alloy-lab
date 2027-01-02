# Recompute R17: Powder flow through the hopper's 1.5 mm slit, and the DEM's contact parameters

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

- The hopper: bent 304 stainless sheet, a V bottom (64° included angle) ending in a slit 1.5 mm wide along its length
  (30-57 mm long depending on the bed), with the slit's lips 1.0 mm up. A small vibration motor on the hopper is pulsed
  to dose; with the motor off the powder is meant to stop.
- Powders: gas-atomized AlSi10Mg, 20-63 µm (D10 about 25-45, D50 about 37-45, D90 about 55-60 µm), true density
  2.67 g/cm³; 316L, 15-45 or 20-63 µm, 7.9 g/cm³. The lab's own atomized powder may be coarser and less spherical.
- The design was simulated with a DEM (LAMMPS granular, Hertz-Mindlin with JKR cohesion), with Young's modulus
  softened to 1-5 MPa, a surface energy of about 1 mJ/m², and particles larger than real in some runs.

## The question

1. Will 20-63 µm AlSi10Mg flow through a 1.5 mm slit by gravity, arch, or need vibration? Use Beverloo (or its slot
   form) for the flow rate, and Jenike's arching criterion or the cohesive Bond number (van der Waals against weight)
   for the critical outlet. Published Hall and Carney flow data for 20-63 µm AlSi10Mg (some commercial lots don't flow
   in a Hall funnel at all) are the check. The same for 316L.
2. Will the slit stop when the vibrator stops, for each powder?
3. Published DEM contact parameters for AlSi10Mg and 316L powders in LPBF (Young's modulus and its scaling, Poisson,
   restitution, sliding and rolling friction, surface energy), with sources. How should the surface energy be scaled
   when the modulus is softened (JKR: the pull-off force is independent of E, but contact time and overlap aren't)?
   Is 1 mJ/m² with E = 1-5 MPa a reasonable calibration, or too low or high, judged against the flow data?

**The decisions these numbers drive:** the 1.5 mm slit; whether the hopper needs a shutter (for 316L, and maybe for
AlSi10Mg); whether a piston feed (about $2,000) is needed instead of a gravity hopper.
