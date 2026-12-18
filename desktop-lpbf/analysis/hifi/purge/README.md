# Start-up purge as 3D LES (issue 503, audit item 2)

**Answer (simulated, leak-free, isothermal).** With the purge as PR 509 set it up, the FT-1 box reaches **1000 ppm O₂
(box average) at 145 s (2.4 min)**. The exhaust, where the trace cell samples, gets there at 165 s (2.75 min). The box
reaches **100 ppm at 304–325 s (5.1–5.4 min)**. The setup is:

- 20 L/min of argon through G9's diffuser, low on one wall;
- out through the vent at the top of the door;
- nozzle off.

**The 1000 ppm time is converged.** It is the same within 0.2 s across Courant numbers 0.9, 2.5 and 5 on the L1 mesh,
and within 0.5 % between meshes L1 (0.70 M cells) and L2 (1.89 M cells). The L3 mesh (5.06 M cells) is still running
at 30 s.

**`ftctl` should use `purge_mixing_factor = 0.43`, down from 0.48.** That is the value at which its well-mixed box
(23.5 L, 20 L/min, 150 ppm leak floor) reaches 1000 ppm at the LES's exhaust time: 2.75 min (simulated), against
3.1 min now. Fit to the box average instead (2.4 min), the factor would be 0.37. The exhaust is what the trace cell
reads, so 0.43 is the one that matches how `ftctl` decides the purge is done.

- **Leave `purge_timeout_s` (3600 s) as it is.** It is 20× the simulated time and still covers a purge through the
  nozzle alone (33–50 min).
- **The heaters start at < 1 % O₂.** The LES reaches 10,000 ppm at 91 s (simulated).

**How the three earlier numbers compare:**

| Number | What it was | What the LES says |
|---|---|---|
| **3.1 min** (laminar CFD R3.3, now `ftctl`'s 0.48) | 35k cells, Courant up to 30, tail extrapolated, **wall vent** | The wall vent takes **4.7 min** (283 s) to 1000 ppm and 7.8 min to 100 ppm, so R3.3 was 1.5× optimistic for its own geometry. The door-top vent PR 509 chose is faster than R3.3 said: 2.4 min |
| **14.6 min** (old `ftctl`, 0-D × 3 at 27 L/min) | well-mixed with a placeholder slow-down | Superseded by PR 509. At 27 L/min the LES reaches 1000 ppm at 115 s (1.9 min) |
| **13–31 min** (the study, 0-D × 2–5) | placeholder penalty "until the O2 log of the first purge" | Displacement, not slow mixing: the argon fills the box from the floor and the air leaves through the top, 2.6× faster than perfect mixing |

![Purge LES](out/purge.png)

## Cases and times to threshold (simulated)

| Case | Mesh (cells) | Courant | Simulated so far | Box: 10,000 / 1000 / 100 ppm | Exhaust: 1000 / 100 ppm |
|---|---|---|---|---|---|
| Door-top vent, 20 L/min | L1 (0.70 M) | 0.9 | 257 s of 600 | 91 s / **145 s** / (154 ppm at 257 s) | 165 s / – |
| Door-top vent, 20 L/min | L1 | 2.5 | 497 s | 91 s / **145 s** / 304 s | 165 s / 271 s |
| Door-top vent, 20 L/min | L1 | 5 | 600 s (done) | 91 s / **145 s** / 305 s | 165 s / 272 s |
| Door-top vent, 20 L/min | L2 (1.89 M) | 0.9 | 100 s | 90 s / (5,551 ppm at 100 s) | – |
| Door-top vent, 20 L/min | L2 | 2.5 | 345 s | 90 s / **144 s** / 325 s | 164 s / 273 s |
| Door-top vent, 20 L/min | L3 (5.06 M) | 0.9 | 30 s | – | – |
| Door-top vent, 27 L/min | L2 | 0.9 | 126 s | 67 s / **115 s** / – | – |
| Wall vent (R3.3's), 20 L/min | L1 | 5 | 600 s (done) | 142 s / **283 s** / 471 s | 294 s / 437 s |
| Wall vent, 20 L/min | L1 | 2.5 | 226 s | 142 s / (2,494 ppm at 226 s) | – |
| Wall vent, 20 L/min | L2 | 0.9 | 167 s | 142 s / (6,495 ppm at 167 s) | – |
| T3 cube box, door-top vent, 20 L/min | L1 (5.31 M) | 5 | 42 s | – (101,000 ppm at 42 s) | – |

The strict runs (Courant 0.9) and the Courant-2.5 runs are still going on ORC (jobs 16478107–11 and 16478113–15, 3-day
limit). So is the T3 run (16478331). [`out/purge_summary.csv`](out/purge_summary.csv) has every threshold and the tail
fits, and [`out/purge_timeseries.csv`](out/purge_timeseries.csv) has the curves.

## What changes

| Decision (where) | Before | After (simulated) | Change |
|---|---|---|---|
| `ftctl` `Gas.purge_mixing_factor` (`fast-track/control/ftctl/config.py`) | 0.48: 3.1 min to 1000 ppm (laminar R3.3, wall vent) | 0.43: 2.75 min at the exhaust (door-top vent) | −10 % on the purge time; −6 L of argon a purge (55 L against 62 L to 1000 ppm) |
| Vent position (PR 509's door-top vent against the R3.3 wall vent) | R3.3: 3.1 min for the wall vent | Door-top 2.4 min, wall 4.7 min (box, 1000 ppm) | Confirms the door-top vent; keep it |
| `purge_timeout_s` | 3600 s | 2–3 min expected | No change |
| The study's purge table (`fast_track.py purge()`, 13–31 min) | 0-D × 2–5 | 2.4–2.75 min at 20 L/min | Replace the penalty with the LES time (or `ftctl`'s factor) |

## Method

- **Case writer.** [`make_purge.py`](make_purge.py) takes the repo's own geometry and buoyant case writer,
  `fast-track/analysis/cfd/make_case.py --kind buoyant` (FT-1 with the Ø40 bed: G9's 40 × 40 mm diffuser low on the
  left wall, the vent at the top of the door, nozzle off). It changes only what had been cut to fit the runner:
  - WALE LES in place of laminar;
  - meshes L1 / L2 / L3, with background cells of 4 × 6 × 2, 2.8 × 4.2 × 1.4 and 2 × 3 × 1 mm, against 12.8 × 19.2 ×
    6.4 mm before;
  - Courant ≤ 0.9, with 2.5 and 5 at three outer correctors as checks;
  - 10 min of purge, with no extrapolation;
  - wall functions on true walls only;
  - every write kept.
- **Solver.** `rhoReactingBuoyantFoam` (OpenFOAM v2506), with O₂, N₂ and Ar at their real densities and gravity. The
  box starts as air at rest.
- **Read-out.** The box average is the volume average of the mass fractions, converted to O₂ mole fraction. The exhaust
  value is the flux-weighted average on the vent patch.
- **Post-processing.** [`post_purge.py`](post_purge.py) gives the thresholds and tail fits, and
  [`plot_purge.py`](plot_purge.py) draws the figure.

**Cost (measured, `sacct`, to 23:32 UTC on 2026-12-17):** 15.5k core-hours over 23 jobs on zen3 nodes. That includes
the first session's failed starts.

- The finished Courant-5 L1 runs took 5.2–5.7 h each on 128 cores: about 700 core-hours for 10 minutes of purge.
- The strict L2 runs simulate 7–11 s an hour on 128 cores, so a full 600 s needs a resubmit past the 3-day limit. They
  resume from their last write.

## Caveats

- **No leaks and no heat.** The plate stays cold. The real box has a leak floor (`ftctl` assumes 150 ppm, an estimate).
- **The ports are G9's design.** The diffuser and vent are in `make_case.py`, not yet in the CAD.
- **T3's box is not settled here.** Its purge (job 16478331) is a slower, larger case and is still at 42 s.
