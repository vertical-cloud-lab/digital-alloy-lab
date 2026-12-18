# Recompute R14: Build time and thermal dwell for three tensile bars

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

- The bed: three blanks, each 104 × 13 mm in plan and 11 mm tall (an 8 mm bar on a 3 mm base), 3 mm apart, on a
  112 × 51 × 6 mm 6061 substrate bolted to a 112 × 51 × 24 mm 6061 heater platen (four 50 W cartridges). The platen
  rides in a 112.2 × 51.2 mm bore through a 6061 well block (136 × 91 × 40 mm, four 50 W cartridges), with about
  0.1 mm of argon between the platen's sides and the bore. The block stands on Macor standoffs. Set point 200 °C.
- Process: 255 W at the laser (about 0.87 of it reaches the plate), 1.25 m/s, 0.10 mm hatch, 30 µm layers (367
  layers), hatch vectors run across the bars (13 mm long), plus a contour.
- Recoat: the recoater stage moves at 26 mm/s over about 150 mm and back each layer (it carries the hopper and the
  blade); the build piston steps 30 µm.
- The controller holds the plate near its set point by waiting (a dwell) after a layer until the plate's mean
  temperature is back within a band of the set point: +5 K in the controller as written (+10 K was used in an
  earlier estimate). The block can also be run below the plate's set point to pull heat out faster.
- The fraction of the laser's power that ends up as heat in the part and plate: 0.3-0.6 (not measured).
- Argon: 86 L/min while lasing, 2-5 L/min in dwells.

## The question

1. Scan time per layer (hatch, contour, jumps and the galvo's delays at a hurrySCAN-25-class head) and recoat time per
   layer; the build time with no dwell.
2. The heat input per layer, and the plate's temperature rise per layer from a lumped heat balance (heat capacities of
   substrate, platen and growing bars).
3. The plate's heat removal: conduction through the argon gap to the block (with the block at the set point and 20 K
   below it), through the standoffs and the rod, and to the gas. An effective conductance in W/K, with a range.
4. The dwell per layer needed to hold the layers' mean within +5 K and within +10 K, for absorbed fractions 0.3, 0.45
   and 0.6; the total build time, low / expected / high; and the argon it uses.

**The decisions these numbers drive:** whether a three-bar build fits in a working day or needs an unattended
overnight run; the argon per build (and so how many cylinders); the dwell band set in the controller.
