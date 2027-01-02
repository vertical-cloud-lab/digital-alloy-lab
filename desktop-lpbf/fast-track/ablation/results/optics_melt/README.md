# optics_melt stream (issue 558): back-reflection factorial, window, plate temperature

All numbers are in `optics_melt_results.csv` (label column: `simulated`, `model`, `estimate`). Scripts: `../../sims/optics_melt/`.
Figures: `fig1_backreflection_factorial.png`, `fig2_process_window.png`, `fig3_window_cone.png`. Raw data: `data/`.

## What ran (ORC, partition m12, zen3)
- Back-reflection 2^5 factorial: array 16498783 (40 tasks, 2 cores, 10-25 min each). The issue 451 tracer is used unchanged;
  tilt, slide, wedge are traced cells x 4 surfaces (polished, blasted, melt pool, powder); ring and keep-out are applied
  afterwards (a ring only removes rays after tracing; the keep-out only picks which scan points count). Also tilt -1 deg and wedge -2 deg
  (sign errors). 400 W, T3 plate, k 0.58 and 0.86, uncoated slide as in the BOM (row 97), tilt +1 deg = the right way, wedge +2 deg = thick edge +y,
  ring = O12 bore under the collimator (the README's rank 17). Pool = 40 shapes x 8 scan directions, scored with ftctl's hatch rule (the default);
  "any direction" bounds are in the CSV and `data/br_factorial.csv`. Keep-out on = r >= 16 mm; off = the plate out to r 13 mm and the O40 bed (r >= 10 mm).
- Eagar-Tsai maps: job 16498859 (`meltpool.py` `pv_map`; AlSi10Mg, 110 um spot, 0.10 mm hatch, 30 um layer, P 100-400 W x v 0.1-3 m/s).
- laserbeamFoam, 503's reference track (255 W, 1.25 m/s, 110 um, 5 um cells, 64 cores, only T0 changed): T25 job 16497984, T100 job 16497985.
  **Both are still running** (about 0.33 ms and 0.58 ms of 0.82 ms at the last read, 03:10 UTC); the 25 C run needs smaller steps (Courant-limited
  at 2e-8 s against 1e-7 s at 200 C) and will not finish before about 06:00-07:00 UTC. Cases: `$ABL_RUN/melt/cases/ref-AlSi10Mg-255W-1.25-s110-dx5-T{25,100}`.
  Collect: `python lbf_xsec_series.py out.csv <case dirs>` (width/depth at the 3 planes), or 503's `post_meltpool.py` once finished.
- O3 window cone: `window_cone.py` (local, seconds).

## Headline (400 W, worst scan point, melt pool, keep-out on, hatch rule on; limit: core <= 1 W)
| Case | core W | cladding W | collimator housing W |
|---|---|---|---|
| BOM as drawn (no tilt, uncoated slide, level window, no ring) | 4.10 | 16.1 | 58 |
| O1 no cover slide | 4.70 | 18.4 | 66 |
| O2 add 1 deg tilt (the BOM has none) | 1.11 | 8.1 | 34 |
| O5 add 2 deg wedge | 1.43 | 10.7 | 40 |
| O4 add O12 ring (alone) | 4.10 | 16.1 | 8.5 |
| tilt 1 + wedge 2 + ring | 0.89 | 7.3 | 4.7 |
| tilt 1 deg wrong way / wedge 2 deg wrong way | 10.3 / 4.3 | 34 / 24 | 194 / 122 |
Polished, blasted and powder plates stay below 0.3 W into the core in every cell; the pool sets the worst case. If the hatch rule failed,
the pool returns 23-33 W into the core in every cell (no ablation helps). The ring does not change core or cladding; it cuts the housing 5-7x
and clips the forward beam by under 0.14 W at 1.5 mm decenter. The keep-out matters at the mirrors: polished plate 3.9 W on the first mirror at r 16, 9.7 W at r 13, 230 W at r 10.

- **O1:** +15 % core, +15 % cladding, because the uncoated slide's two faces (6.6 %) no longer attenuate the return twice.
  Transmission to the plate rises 7.1 % (0.915 -> 0.980; only 0.5 % if the slide were V-coated). The fume exposure of the bare window is not simulated.
- **O2:** the 1 deg shim is needed: without it the BOM exceeds the 1 W limit 4x; with it 1.11 W (0.89 W with the wedge and ring). Sign must be right (10 W if wrong).
- **O3:** a O50.8 clear aperture cannot pass the T3 plate: it needs O84-95 mm at the window's height (the O100 window has 90 mm clear, so k 0.58 already
  exceeds it by 4.6 mm: check the real k). The O40 bed needs O28-35 mm and passes. Static peak irradiance on the window 7.3 kW/cm2 at 255 W (beam w 1.49 mm);
  14-22 J/cm2 per pass at the measured footprint speed (0.49-0.73 of the scan speed).
- **O4:** worth it only for the collimator housing (rating unpublished); not for the fiber.
- **O5:** a 2 deg wedge acts like a 0.5 deg tilt; the BOM has no wedge or tilt, so this is an add.
- **H1 (E-T, calibrated to laserbeamFoam):** at 255 W, 1.25 m/s, Tang sum 0.81-0.82 at 200 C but 1.30-1.32 at 25 C (A 0.14 and 0.199): lack of fusion at the fast-track point;
  lowest fusing power at 1.25 m/s 215-220 W at 200 C, 315-320 W at 25 C; widest hatch for Tang <= 1 is 0.08 mm at 25 C against 0.11 mm.
  Window area (no lack of fusion, King < 30) at A 0.14: 460 -> 199 W*m/s (calibrated), 544 -> 265 (raw E-T). Removing the slides (+7.1 %) trims the 25 C Tang to 1.20.
  laserbeamFoam so far (width/depth below the substrate at the x1 plane, beam 125-350 um past): 200 C 150/29 um, 100 C 120/24, 25 C 110/17.5 um (partial), x1-plane Tang sums of 0.70, 1.00, 1.22 with D + 30 um: the same trend as the model.
  Update 04:30 UTC (main session, job 16502369): the 100 C run finished (0.82 ms) and the 25 C mid-track section has settled (unchanged once the beam is 143 um past it).
  Mid-track (0.60 mm) width/depth: 200 C 126/38 um, 100 C 121/27.5 um, 25 C 125/22.5 um; Tang sums 0.82, 0.96, 0.97 (simulated).
  So mid-track the cold plate stays just inside Tang <= 1, and the calibrated Eagar-Tsai 1.32 at 25 C overstates the loss of fusion; the track start (x1) still fuses short (1.23).
  `build_results.py` now writes these as "Tang sum at ..." rows.

## Limits and sources
Core 1 W: the fiber-fuse threshold, `analysis/optics/back-reflection/README.md` section 1 (Thresholds D and the fiber-fuse paragraph); no maker publishes a limit (data gap), so cladding and housing are compared with the baseline only.
Tang <= 1 and King < 30: `fast-track/process/meltpool.py` (KING_TH). Calibration: median laserbeamFoam / E-T over 10 AlSi10Mg tracks at 200 C (503): width x0.84, depth (+30 um layer, as 503 forms Tang) x1.12 at A 0.14; sub-substrate depth alone x0.61.

## Caveats
The tracer's k (0.58-0.86), mirror and lens apertures and the melt-pool shapes are the issue 451 estimates. The 25 C and 100 C laserbeamFoam widths are partial (x1 plane sits in the track-start transient; the 200 C x1 value is the comparison).
Calibration factors from 200 C are assumed to hold at 25 C. The ring bore Ø12 and the Ø100 window's 90 mm clear aperture are assumptions. Maps stop at 400 W.
