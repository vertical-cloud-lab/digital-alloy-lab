# FT-1's cross-flow over a 112 × 34 mm plate (FT-1T, issue #338)

Written from [`ft1_cfd.json`](ft1_cfd.json), the output of
[`analysis/tensile/ft1_cfd/ft1_long_plate.py`](../../tensile/ft1_cfd/ft1_long_plate.py). That wrapper re-runs PR 294's
cross-flow CFD (`desktop-lpbf/fast-track/analysis/cfd/` on `claude/desktop-lpbf-fast-track`, commit 555a01d) with the
model's parameters and the scripts' hard-coded numbers changed in memory. No file of PR 294's is edited, and FT-1 as
drawn comes out unchanged: the control reproduces the study's 1.69 / 2.50 / 1.55 m/s over the Ø30 to 0.05 %.

**The setup.**
- **Solver:** k-ω SST, 600 iterations, the study's default mesh (246,000–369,000 cells), 2 MPI ranks, about 10 min a
  case.
- **What FT-1 B changes:**
  - the well block, 80 × 80 → 132 × 80 × 40 mm;
  - the slot nozzle, 45 × 4 → 120 × 4 mm, at the same 0.6 L/min per mm of slot (27 → 72 L/min, 2.5 m/s in the slot);
  - the exhaust collector's opening, 50 × 6 → 125 × 6 mm, and its single port, 10 × 6 → 26.7 × 6 mm (the same 7.5 m/s);
  - the overflow slot, to x 58–65;
  - the hopper's park, to x 73.5.

| | 1. FT-1 as drawn (control) | 2. FT-1 B | 3. FT-1 B at 1.5× the flow | 4. FT-1 B, the port as wide as the collector |
|---|---|---|---|---|
| Flow; per mm of slot | 27 L/min; 0.60 | 72; 0.60 | 108; 0.90 | 72; 0.60 |
| 112 × 34 plate, 1 / 3 / 5 mm up, mean (min–max at 3 mm), m/s | (reference only¹) | 1.58 / **2.43 (0.91–2.68)** / 1.50 | 2.52 / 3.57 (1.35–3.92) / 2.23 | 1.70 / **2.46 (2.13–2.69)** / 1.46 |
| Bar blank at y = +7.5 (downstream), 3 mm | – | 2.33 (1.79–2.47) | 3.44 (2.69–3.63) | 2.36 (2.24–2.48) |
| Bar blank at y = −7.5 (upstream), 3 mm | – | 2.57 (2.48–2.66) | 3.75 (3.62–3.88) | 2.57 (2.48–2.66) |
| Central Ø30, 1 / 3 / 5 mm | 1.69 / **2.50 (2.29–2.66)** / 1.55 | 1.85 / 2.47 / 1.40 | 2.89 / 3.61 / 2.09 | 1.76 / 2.46 / 1.41 |
| Share at ≥ 2.5 m/s, 3 mm: plate / downstream bar, upstream bar / Ø30 | 21 %¹ / – / 52 % | 44 % / 0 %, 92 % / 42 % | 99 % / 100 %, 100 % / 100 % | 44 % / 0 %, 92 % / 42 % |
| Bed shear, mean / max (Pa): plate; Ø30 | –; 0.055 / 0.071 | 0.051 / 0.093; 0.065 / 0.083 | 0.096 / **0.172**; 0.121 / 0.155 | 0.054 / 0.077; 0.056 / 0.076 |
| Fume released 0.5–3 mm over the plate: caught / escaped | – | 75 % / 7 % (56 % caught at \|x\| > 40) | 77 % / 8 % | **94 % / 0** (89 % at \|x\| > 40) |
| Pressure drop, nozzle to port | 86.6 Pa | 88.7 Pa | 198 Pa | 1.5 Pa |

¹ On FT-1 the 112 × 34 rectangle runs past the 80 mm block and under the parked blade and hopper, so it is only a
reference.

Speed 3 mm up along the flow (from the slot's exit, to y = 0, to the plate's downstream edge at y = +17):
- **Control,** x = 0: 2.69 → 2.51 → 2.26. At x = ±50 it is 0.01–0.06, outside the 45 mm jet.
- **FT-1 B:**
  - x = 0: 2.69 → 2.46 → 2.37;
  - x = −50: 2.68 → 2.49 → 1.48;
  - x = +50: 2.68 → 2.49 → 1.14.
- **Run 4:** x = −50, 0 and +50 agree to within 0.03 m/s: 2.68 → 2.50 → 2.20.

**What the runs show.**
- **The same jet.** At the same flow per mm of slot, FT-1 B's jet over the long plate matches FT-1's over the Ø40.
  - On both, 2.5 m/s at 3 mm is reached only on the upstream half of the plate.
  - FT-1's Ø30 mean is 2.50 m/s because the Ø30 is centered where the speed crosses 2.5.
- **The weak downstream corners come from the collector.** A single central port draws mostly in the middle. When the
  port is as wide as the collector (run 4), the speed is even along x, fume capture rises to 94 % with nothing escaping,
  and about 85 Pa of pressure drop goes. So FT-1 B needs a collector that draws evenly along its width: a manifold,
  several ports, or a baffle.
- **1.5× the flow overdoes it.** It clears 2.5 m/s almost everywhere, but a third of the plate then sees more than
  0.118 Pa of bed shear, the top of PR 294's 63 µm powder pick-up band.
- **Not modeled or not checked:**
  - **The nozzle's inlet** is a uniform-velocity face 11 mm behind the slot. How a real 120 mm nozzle spreads 72 L/min
    evenly along its slot is assumed, not modeled.
  - **The mesh:**
    - FT-1 B's meshes fail one more mesh check than the control: two badly oriented faces at the nozzle body's back top
      edge, away from the jet.
    - Residuals at 600 iterations are about five times the control's in runs 2 and 3, though the speeds over the plate
      were steady (standard deviation ≤ 3 mm/s).
    - No finer mesh, no laminar run and no heated bed.

![FT-1 as drawn](ft1_cfd_speed_3mm_ctrl.png)
![FT-1 B](ft1_cfd_speed_3mm_ft1b.png)
![FT-1 B at 1.5× the flow](ft1_cfd_speed_3mm_ft1b_q108.png)
![FT-1 B with the port as wide as the collector](ft1_cfd_speed_3mm_ft1b_port120.png)
