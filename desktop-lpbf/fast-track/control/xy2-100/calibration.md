# Field correction without correXion (issue 549, question 4)

## The answer

- **Reuse the plan's grid step unchanged.** Same state, target and place in the schedule:
  - the S2 step "burn the correXion grid through the window and slide" (`../../process/README.md` §1.2);
  - the 80 × 80 mm black-anodized MK-18b target on the printed stand at the powder plane.

  Only the software changes. [`../ftctl/fieldcal.py`](../ftctl/fieldcal.py) does what correXion did. The step's
  storyboard beat (video ch6, 6.0043) listed "the grid pattern and its acceptance error" as not designed yet. They
  are set here, for either scan path.
- **The grid:** crosses at a **5 mm pitch**, inside S2's Ø62.1 field (Ø60 used) and inside the target (±38 mm),
  **113 points**. The minimum is a 10 mm pitch, 29 points. One L mark beside the corner cross shows which way the axes
  run.
- **Expected residual** (simulated, §3):
  - **113 points:** about **9 µm RMS and 21 µm at worst** where the spot lands, when the crosses are measured to
    ±15 µm an axis.
  - **29 points:** 13 µm RMS and 25 µm at worst.
  - **Uncorrected:** about 320 µm RMS and 430 µm at worst on the made-up head.
- **Acceptance:** a check burn half a pitch off the first grid, measured the same way, reads **≤ 30 µm RMS and
  ≤ 75 µm at any point** inside the bed (r ≤ 20 mm for the Ø40). The check's own measurement adds about 21 µm RMS,
  so the simulated check reads 23 µm RMS and 65 µm at worst.

## 1. What the grid sets

| From | Sets | Where it goes |
|---|---|---|
| the fit's scale | K (bits per mm) | `config.Scan.K_bits_per_mm` |
| the fit's axis | where the undeflected beam really lands | `config.Scan.x_offset_mm`, `y_offset_mm`; the scan fields and the back-reflection keep-out are rechecked against it (`cad/ft_checks.py`) |
| the L mark | which way the axes run | `config.Scan.swap_xy`, `flip_x`, `flip_y` |
| the fit's polynomial | rotation, pincushion, the window's sideways shift (up to 0.5 mm, process §1.2) | the 65 × 65 table, loaded with CORR_BEGIN, CORR_DATA, CORR_END (`PROTOCOL.md` §3.1) |

**Same table as the RTC4.** It is 65 × 65, the size of an RTC4 `.ctb` table. Like the RTC, the controller applies it
to every 10 µs point with bilinear interpolation, not only at vector ends, so long vectors stay straight.

**The split between config and table.** The grid sits off the lens axis: FT-1's plate center is 30 mm from it. So
part of the distortion fits as scale and axis shift. The K and offsets the fit returns are therefore the best linear
part over the grid, not the paraxial values, and the table takes the rest. Together they put the spot where it
belongs. In the simulation, K comes out 0.3 % from the paraxial value and the axis 85 µm, while the spot lands within
9 µm RMS.

## 2. Procedure

1. **Before the burn:**
   - Warm the head up for 30 minutes. The galvos are from 2003, and their drift is largest cold.
   - Fit the window and cover slide.
   - Put MK-18b on the stand at the powder plane, in S2 with the box closed.
   - Trace the grid with the **guide beam** (`Xy2Scan.goto` to each point) and check that every point lands on the
     target.
2. **Burn:**

   ```python
   grid = fieldcal.grid_points(5.0, 60.0)
   card.load_layer(fieldcal.grid_layer(grid))
   ```

   That is 113 crosses, ±0.6 mm, and the L. The starting values are 40 W and 500 mm/s, one pass. Tune them on the
   second MK-18b first: the anodizing should whiten without a deep cut.
3. **Measure each cross's center in machine mm,** from the plate's datum: its edges or two of its countersunk holes.
   - **Flatbed scanner (default):** scan at 2400 dpi (10.6 µm pixels) with a glass reference grid on the same scan, to
     take out the scanner's own distortion. Fit a line to each stroke and intersect the two lines. This gives about
     ±10-20 µm an axis (estimate).
   - **Better:** a microscope on an XY stage with a readout, or a vision CMM if the college has one. That gives about
     ±5 µm.
4. **Fit and load:**

   ```python
   ff = fieldcal.fit(fieldcal.to_field(scan, grid), fieldcal.to_field(scan, measured), deg=4)
   up = fieldcal.config_update(scan, ff)
   tab = fieldcal.table(ff, K16_burn)
   card.load_correction(tab)
   ```

   - `up` holds the new K and lens-axis offsets. Write them into `config.Scan`.
   - `K16_burn` is the K used for the burn, divided by 16.
   - `ff.resid_um` should be about the measurement noise. A few points far above it are mis-measured crosses.
5. **Check:** burn a second grid half a pitch off the first, using the new config and the table. Measure it the same
   way and run `fieldcal.residuals(target, measured)` against the acceptance above.
6. **If the check fails:** fit again on the check burn with the table loaded, add the new table to the old one, and
   burn the check again. Two rounds should do. A check that still fails points at the measurement or at drift, not
   at the fit.
7. **Record** the table, K, the offsets and the check's numbers in the build log. The plan's reference cross on the
   plate margin, at the start and end of each build, then watches drift. The table can't remove drift.

## 3. Expected residual

`fieldcal.simulate()` runs the whole loop on a made-up head:
- K off by 0.3 %;
- the lens axis off by (0.35, −0.25) mm;
- a 2.6 mrad rotation;
- a smooth third-order distortion of 0.4 mm at the grid's farthest point from the axis (two-mirror pincushion and
  a radial term, the kind the window's sideways shift adds).

The loop is:
1. burn with the configured K and offsets;
2. measure with Gaussian noise;
3. fit, update the config, and build the table;
4. land a check grid half a pitch off.

Errors are in µm, as RMS / 95th percentile / max. Run 2026-12-17, seed 0.

| Pitch, points | Measured to (an axis) | Uncorrected | After: where the spot lands | After: as the check burn reads |
|---|---|---|---|---|
| 10 mm, 29 | ±5 µm | 323 / 428 / 433 | 4 / 7 / 9 | 8 / 14 / 16 |
| 10 mm, 29 | ±15 µm | 323 / 428 / 433 | 13 / 23 / 25 | 26 / 41 / 43 |
| 10 mm, 29 | ±30 µm | 323 / 428 / 433 | 25 / 45 / 48 | 50 / 85 / 85 |
| **5 mm, 113** | ±5 µm | 322 / 424 / 433 | 3 / 6 / 7 | 8 / 14 / 22 |
| **5 mm, 113** | **±15 µm** | 322 / 424 / 433 | **9 / 14 / 21** | 23 / 44 / 65 |
| 5 mm, 113 | ±30 µm | 322 / 424 / 433 | 16 / 24 / 41 | 46 / 88 / 128 |

**What sets the residual: the measurement.** Halving the measurement error does more than quadrupling the points.

**The rest of the error budget** (estimates):
- **The 16-bit field:** 2.7 µm a bit, ±1.4 µm.
- **Galvo repeatability:** a few µrad, about 1 µm at f = 254 mm.
- **Each mark's center:** about ±5 µm.
- **Galvo drift, not in the table.** The 2003 galvos' thermal and long-term drift can exceed all of the above. The
  warm-up and the reference cross handle it.

**Against the RTC4 path:** correXion works from the same measured grid, so it meets the same measurement limit.
What it adds is SCANLAB's own head and lens model as a first table, and a GUI. Nothing on the controller's path needs
SCANLAB software.

## 4. Fields wider than the target

S2's field (Ø62.1, the dump's aperture) and the 80 mm target cover FT-1's Ø40 and Ø25 beds. The T3 plate's blanks
span x ±52 mm, past both.
- **For T3:** repeat the procedure on a sacrificial plate in FT-1 (Ø120.3 field), at the same pitch, with the same
  code.
- **Until then:** `fieldcal` holds the polynomial flat beyond the measured grid, so the table can't throw the beam
  where nothing was measured. The scan-field checks keep marks inside the fields anyway.

## 5. Tested

`tests/test_fieldcal.py`:
- **The grid:** 113 points at 5 mm inside Ø60 and ±38 mm.
- **The burn layer:** builds through `Xy2Scan` against the fake controller.
- **Exact measurements:** give under 3 µm RMS.
- **The simulated calibration:** meets the target.
- **The table:** loads on the controller, and the controller holds the same values.
