# Gas stream: purge ablations G1, G2, Gflow, G3 (issue 558)

**What ran (OpenFOAM v2506, `rhoReactingBuoyantFoam`, ORC `m12`, 16 cores a case).** The repo's own case generator
(`analysis/cfd/make_case.py`, unedited; `sims/gas/make_variant.py` wraps it) on the Ø40 FT-1 box at today's CAD
(25.7 L of gas), laminar two-gas (O2, N2, Ar), isothermal, nozzle off, +700 Pa, from air at rest, coarse purge mesh as
results.md (about 37k cells, 1.6 mm refinement at ports). Door-top vent = 40 x 20 mm hole in the door's inner face
(`vent_door`); diffuser = the repo's 40 x 40 mm low wall face; bare port = 7 x 7 mm (49 mm2, a 3/8 in. bulkhead) at the
same centre. G1 exits through the collector's 60 mm2 port only. Full 2^3 factorial, plus: the repo's wall vent
(`ref`), results.md's own CAD (git 555a01d), a medium mesh, time-step checks, T3 (CAD 99c41ed5; older box, 23.1 L).
Box time = volume-averaged mass fractions; bed = probe 3 mm over the plate centre (the 0-6 mm slab agrees).

## Headline (box average, minutes)
| variant | 1000 ppm raw | 100 ppm raw | 1000 / 100 ppm `model` (x503) | bed 3 mm 1000 / 100 | argon to 100 ppm |
|---|---|---|---|---|---|
| baseline (door vent, diffuser, 20 L/min) | 2.4 | 4.9 | 2.4 / 5.1 | 1.5 / 2.5 | 99 L |
| Gflow half flow (10) | 4.8 | 7.8 | 4.7 / 8.0 | 2.9 / 5.2 | 78 L |
| G2 bare inlet | 7.0 | 10.0 | 6.9 / 10.3 | 7.0 / 10.0 | 201 L |
| G2 + half flow | 13.5 | 19.5 | 13.3 / 20.1 | 13.4 / 19.5 | 195 L |
| **G1 no door vent** | **34.5** | **42.4** | 34.1 / 43.6 | 15 / 40 | 847 L |
| G1 + half flow | 48.9 | 65.7 | 48.3 / 67.5 | 29 / 52 | 657 L |
| G1 + G2 | 6.9 | 9.8 | 6.8 / 10.1 | 6.9 / 9.8 | 196 L |
| G1 + G2 + half flow | 14.3 | 20.3 | 14.2 / 20.9 | 14.3 / 20.3 | 203 L |
| T3 bed baseline | 2.5 | 4.5 | n/a | 1.8 / 3.7 | 90 L |
| T3 bed, G1 | 26.7 | 32.3 | n/a | 13.6 / 27.9 | 647 L |
issue 503 LES (rows `source="issue 503 LES"`): door vent 20 L/min 2.4 / 5.1 min (145 / 304 s), wall vent 4.7 / 7.8 min, 27 L/min 1.9 min.
My baseline matches it to 1 % and 3 %, so scale factors are 0.989 (1000 ppm) and 1.028 (100 ppm); `model` rows apply them.

- **G1 fails.** Without the door vent the bottom-fed argon leaves through a port 65 mm up, and the upper 140 mm of the box
  clears by mixing alone: 35 min to 1000 ppm, 42 min to 100 ppm, 850 L of argon. It also fails at the bed (3 mm bed time above).
- **G2 costs 2.9x / 2.0x the time and 2x the argon, but removes the dependence on the vent:** the jet mixes the box
  (well-mixed ideal 6.9 min to 1000 ppm at 25.7 L). So G1+G2 (no vent, jet) matches G2 alone: the vent buys only
  a faster purge when the inlet is a diffuser. Half flow doubles the time; argon to 100 ppm falls 21 % (diffuser) and does not change (jet).
- **Where the last O2 sits.** Baseline: the door dish's far top corner, opposite the vent (cell at x -148, y 189, z 143 mm
  at 300 s; 38 % of the remaining O2 is above the wall-vent height, in 3.3 L). Jet cases: spread low near the jet (z 53 mm
  centroid, 13 % up high). G1: the dish and the upper box, still 21,000 ppm at 15 min.
- **G3 (0-D, `model`; CFD `leak` kind has no pressure difference).** Floor at the exhaust, 27 L/min argon 5.0, repo's seal
  budget (2.5 ppm tight) and gap assumptions; bed = 2 + 0.1 x (floor - 2) from R3.5's ratio. A 3 um gap on the whole seam
  (worst size): +5 mbar 5.4 ppm, 0 mbar 7.0, -0.5 / -1 / -2 mbar 2.9 / 3.3 / 4.0. A 30 um x 20 mm defect: 2.5, 3.2, 8.3, 14, 26.
  A 30 um gap on the whole seam (a lid not seated): 2.5, 47, 373, 743, 1478 ppm (over the 1000 ppm start limit at -2 mbar). Dropping the valve is safe only with a sound seam. Room air backing up the exhaust if the fan stops is not modeled.

## Acceptance limits used
- Start the laser below **1000 ppm O2**, trip **1500 ppm** (`control/README.md` lines 130, 321; `ftctl`).
- Purge expectation: **3.1 min to 1000 ppm, about 4.9 min to 100 ppm** at 20 L/min (`README.md` lines 846-850; line 179-181);
  soap-test the seals if the purge takes **> 15 min** to < 500 / < 100 ppm (line 1350); stall above ~500 ppm means swap the gasket (line 894).
- So: baseline passes; half flow passes (7.8 min); G2 passes at 20 L/min (10 min) but not at half flow (19.5 min to 100 ppm);
  G1 fails (> 15 min); G1+G2 passes at 20 L/min.

## Convergence and checks
- Mesh: medium (1.0, 32 ranks) baseline 2.5 / 4.9 min vs coarse 2.4 / 4.9 (box); bed t1000 equal (90 s), bed t100 209 vs 147 s (a
  shoulder at ~35 ppm makes that crossing soft: bed 100 ppm +-40 %). Medium wall vent 272 / 447 s vs coarse 257 / 437 s.
- Time step (max Courant): baseline 30 vs 150 identical; G1 50 / 150 / 400 agree to 1.2 % / 0.1 %; G2 50 vs 150 differ 5 % in O2 at
  400 s (t100 about 1.5 %). G1 runs: 0-600 s (20 L/min) and 0-900 s (10) at 150, then restarted at 400. T3 G1 at 800: stopped by its 90 min limit at 1,718 s of 2,500 s (job 16500912); the main session posted it at that point (16503209): box 1000 ppm reached at 1,604 s, bed (3 mm) 1000 / 100 ppm at 815 / 1,672 s. It was then continued from 1,710 s with the same decomposition (16504853, `gas/restart_proc.sh`) to 2,500 s: box 100 ppm at 1,940 s and 10 ppm at 2,179 s, 647 L of argon to 100 ppm (simulated). The tail extrapolation had given 2,092 s and 697 L, 8 % long.
- Reproduction: results.md's CAD (555a01d), repo wall vent: 3.1 / 6.0 min (results.md: 3.1 / ~4.9, its 100 ppm extrapolated from 3.5 min).
  Today's CAD (taller dished door, 25.7 L): wall vent 4.3 / 7.3 min, door vent 2.4 / 4.9, as 503's LES found (4.7 / 7.8 vs 2.4 / 5.1).

## Caveats
Laminar, Sc = 1 (D 30 % low), isothermal, nozzle off, no leaks or powder; vent and port sizes are the repo's assumptions.
T3's older geometry. The T3 G1 box time to 100 ppm and its argon are simulated (continued run); the tail extrapolations overshot every time they were checked (d40: 14 % / 36 %; T3: 8 %).
Runs stopped by the 2 h limit (`G2_door_bare_20_co50`, `T3_G1_none_dif_20_co150`) have no PROVENANCE.json; used only as checks.
Files: `gas_results.csv`, `g3_floor.csv`, three PNGs; scripts in `sims/gas/`; ORC `$ABL_RUN/out/gas-purge/*`, `gas/metrics/*.json`.
