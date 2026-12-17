# Downtime re-sampled from PR 294's cause model (`twin.py`)

2000 simulated years a row, seed 469; lognormal year-to-year spread 0.15 on rates and 0.15 on durations; event durations gamma with CV 0.7; events only while running, as in PR 294. PR 294's own figures are from `desktop-lpbf/reliability/out/summary.md` (branch `claude/desktop-lpbf-fast-track`).

| Machine | Level | Availability mean (P10-P90), this re-sampling | PR 294's model | Down days a year, mean | Expected down days from the table |
|---|---|---|---|---:|---:|
| FT-1 (Al LPBF) | as designed | 59% (47%-70%) | 59% (49%-68%), 103 days | 102 | 104 |
| FT-1 (Al LPBF) | with the changes | 84% (78%-90%) | 84% (77%-91%), 39 days | 39 | 39 |
| CuDED-1 (Cu DED) | as designed | 54% (42%-65%) | none (estimate) | 115 | 118 |
| CuDED-1 (Cu DED) | with the changes | 82% (76%-89%) | none (estimate) | 44 | 44 |

Events fall only in running time and are laid end to end on the calendar, so the calendar availability is about U / (U + D), as in PR 294's model; the table's days are calendar-year means, so rates are scaled by 250 / (250 - table days). The DED's causes are FT-1's with the multipliers below (all estimates):

| Cause | Events x | Days per event x | Basis |
|---|---:|---:|---|
| X4 First-year design faults (home-built only) | 1.2 | 1 | more novel subsystems (feeders, head, bellows, Z through the roof): estimate |
| O3 Galvo scanner and scan card | 1 | 0.3 | no galvo: CNC ball-screw axes with generic drives in stock (custom-ded/design/architecture.md section 5); parts wait cut to 0.3x: estimate |
| G4 Leaks, seals and failed purges | 1.5 | 1 | 0.38 m3 chamber with glove ports, a bellows and more feedthroughs than a 24 L box: estimate |
| G1 Filter loading and changes | 2 | 1 | half the powder fed misses the pool at 50 % catchment (lab-fit/alloy-discovery.md): estimate |
| G5 Argon runs out | 1.5 | 1 | one size-300 cylinder per 4 h build day (design/out/gas-budget.md) against 2.4-3.4 Ø40 builds a cylinder (fast-track/out/summary.md): estimate |
| O2 Window or f-theta lens damage | 1.5 | 1 | head optics see Cu spatter and back reflection: estimate |
| L2 Back reflection, fiber and collimator damage | 3 | 1 | Cu reflects 0.973 at 1070 nm (safety/README.md) against 0.85-0.94 for Al; the documented damage cases are copper (PR 294 issue 451): estimate |
| P1 Piston or platform jam | 0 | 1 | no piston |
| R1 Blade wear | 0 | 1 | no recoater |
| R2 Recoater crash (blade only) | 0 | 1 | no recoater |
| R3 Crash damages the drive | 2 | 1 | the nozzle can crash into a growing deposit: estimate |
| L3 Interlock trips and faults | 1.2 | 1 | door, hood and glove-port switches: estimate |
| H1 Powder handling: sieving, drying, loading | 1.2 | 1 | two to five master powders instead of one alloy: estimate |
| H2 Short feeds and dosing | 1.5 | 1 | feeder clogs, pulsing and calibration drift; a lab-built two-channel feeder missed its set rate by 2.9-28.8 % (survey/systems.md): estimate |
| N1 Nozzle tip clog or damage (new) | 8 a year (6 with changes) | 1.6 days a year (0.6) | reflected light and a hot tip melt powder into the nozzle (survey/systems.md, US 6,423,926); spare tips on the shelf (design/bom.csv H02): estimate |
