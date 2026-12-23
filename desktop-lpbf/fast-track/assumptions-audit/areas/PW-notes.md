# PW notes: process windows and build (issue 560)

23 rows in [`PW.csv`](PW.csv). Written 2026-12-17 from the checkout plus `git fetch` of the PR branches; nothing was run
beyond short Python bounding calculations on `process/meltpool.py`.

## Inconsistencies

- **Starting set (PW-01).** `process/scan_program.py:69`, `fast-track/README.md:199`: 255 W, 1.25 m/s, 0.10 mm hatch,
  30 um. `pareto/process/out/first_build.md` (issue 390, merged PR 399): cube A 258.3 W, 101 um hatch, in focus
  (King 22.5); cube B 260.9 W, 110 um spot (defocus 4 mm), 104 um hatch, King 13.1, 14.0 cm3/h, which that run
  recommends. The fast-track files never took it. Current in the scan programs and `ftctl`: 255 W.
- **Laser (PW-18).** The issue-390 numbers (297 W at the laser, 99 % of a 300 W YLR-300-AC) were derived for a 300 W
  laser. The plan buys the used 400 W YLR-400-SM-EOS (`shop/order-now.md:78`). The 255 W set needs 293 W at the laser
  through 0.87 optics, 73 % of 400 W; it does not need the 300 W laser.
- **Build time, Ø40 10 mm (PW-12).** 0.60 h with no dwell (`process/README.md:296`); 0.8-1.6 h (block 20 K under) or
  1.5-3.0 h (block at set point) at a +10 K band (`process/README.md:296`, `fast-track/README.md:195`); 1.4 / 2.9 h at
  30 / 60 % absorbed (`pareto/process/README.md:206`); 1.0 h in PR 562's table (no dwell); 0.92-1.82 h and 2.26-4.22 h
  at ftctl's +5 K band (`control/out/dwell-study-fe.csv`).
- **Dwell band (PW-14).** +10 K in `build_time_v2.py` and the README; `ftctl/config.py:103` `dwell_band_K = 5.0`;
  PR 266 used +3 K. The machine will enforce 5 K, so its builds take longer than the schedule's numbers.
- **Three-bar T3 build (PW-15).** 4.06 h (no dwell, X-LSM150B, `process/README.md:355`); 4.6 h (PR 562, no dwell,
  X-LSM150A); 4.1-6.2 h (block 20 K under, `fast-track/README.md:926`); 5.5-11.0 h (block at set point,
  `fast-track/README.md:347`); 8.3-10.5 h (coupled column model at +5 K, PR 535 `AUDIT.md`, `coupled/q1_bed/`).
- **Recoater speed (PW-16).** The plan buys the used X-LSM150A, 26 mm/s (`budget-35k/README.md:195`); `ftctl/config.py`
  (lines 146-154) and `process/README.md` R3.3 still model the X-LSM150B at 104 mm/s return and 40 mm/s spread. T3
  recoat is 5.6 s (process) or 11.8 s (PR 562). Powder-spreading.md says spread at <= 50 mm/s, 25 for a new powder, so
  26 mm/s agrees with it.
- **Calibration data (PW-05).** `meltpool.py` and `process/README.md` call Bosio 2019's 11 tracks AlSi10Mg. The paper
  (Politecnico di Torino copy, section 2.1-2.2) made them from AlSi10Mg + 4 wt % Cu mixed powder. 11 of the 15 tracks
  that fit A = 0.20 are that alloy.
- **Layer thickness (PW-04).** The lack-of-fusion test uses t = 30 um, the layer step. Bosio says 50 um of loose powder
  matched a 30 um platform step; powder-spreading.md says the steady layer is 60 um at 50 % packing.
- **Kempen's 99 % (PW-19).** `200w-induction/README.md:317` says 99 % dense; the paper's density figure has about
  98.5 % at 200 W, 1.4 m/s, 105 um; the abstract says "up to 99 %".
- **Open-PR, not merged:** PR 562's build table for the same bars (above).

## Open PRs

- **PR 562** (build modules, issue 544): T3 three flat bars 4.6 h (33.8 + 11.8 s a layer, X-LSM150A, no dwell), one bar
  2.4 h; tall Ø40 three vertical bars 3,567 layers 10.6 h (7.0 h with the X-LSM150B); shallow Ø40 one bar 500 layers
  1.0 h (1.0 + 6.1 s). Its heat note: each bar takes about 12 W at 10.7 s layers; holding +30 K would take 17 s layers
  and 17 h. It takes no dwell band into the table. Current value for the schedule is unclear: the table omits the
  dwell that the README's 5.5-11.0 h includes.
- **PR 481** (on main): atomizer data for a 319-type Al-Si-Cu bar. No process parameters. Relevant here only for the
  powder supply: the lab's Al lots hold 1.6-30.5 % of mass in 15-63 um (counts).
- **PR 535** (hifi reruns): its `AUDIT.md` flags the Eagar-Tsai kernel, the fitted A = 0.20, the 76 um extrapolation and
  the unmeasured 30-60 % absorbed share as the single points of failure; its melt-pool VOF runs on ORC will test them.
  No number changed yet.
- **PR 564** (ablation): the README is a stub; no numbers yet.
- **PR 540, 539:** DEM and 3D spreading, running; they will replace the 60 um gap and 50 % packing in PW-04, PW-23.

## Sources re-read

- **SCANLAB hurrySCAN 25** (scanlab.de standard-series page, via search): marking 0.8 m/s, positioning 5.0 m/s at
  f = 160 mm; tracking error 0.50 ms; step response 0.90 ms / 3.20 ms. Matches `scan_program.py`. Conditions match
  (f scaling). Caveat: typical marking speed.
- **Bosio et al. 2019** (doi 10.1016/j.matdes.2019.107949, Politecnico di Torino copy, full text): EOSINT M270, 100 um
  spot, 200 W laser, 100 C platform, 50 um powder layer on 40 mm cast AlSi10Mg discs, 9 mm tracks; **powder is
  AlSi10Mg + 4Cu**; Table A1 matches the `BOSIO` list. Conditions do not match: Cu alloy, 100 um spot, 100 C.
- **Kempen et al. 2011** (utexas.edu PDF, full text): modified Concept Laser M1, 200 W, D99 about 150 um, island
  scanning; optimum 200 W, 1400 mm/s, 105 um, 4.4 mm3/s (so 30 um layer), 98.5 % density in the figure, abstract "up
  to 99 %"; preheat not stated. Conditions differ from FT-1 (150 um beam, hence not our 76 um; no preheat stated).
- **Uddin et al. 2018** (secondary pages only): 500 C bed gave crack-free 6061. Not re-read in full.
- **Not retrieved:** Zavala-Arredondo 2019's table (search gave fragments only, peak 99.3 % at 200 W), King 2014,
  Tang 2017 thesis, Patel 2022, Gan 2021, Boley 2016, Kamath 2014, Velikajne 2026, Kaufmann 2016.
- **Bounding runs (mine, `meltpool.py` functions):** at 255 W, 1.25 m/s, 200 C, 76 um: A 0.12 / 0.15 / 0.175 / 0.20 /
  0.25 / 0.30 / 0.35 gives W 131 / 149 / 163 / 177 / 202 / 224 / 245 um, D 57 / 68 / 76 / 83 / 96 / 108 / 119 um, Tang
  0.86 / 0.64 / 0.53 / 0.45 / 0.34 / 0.28 / 0.23, King 13.4 / 16.7 / 19.5 / 22.3 / 27.8 / 33.4 / 39.0. So the set stays
  between lack of fusion (A below 0.105) and King 30 (A above 0.27). With a powder layer of 50 / 60 um instead of 30 um
  the Tang sum is 0.68 / 0.84.

## Blocked

- Elsevier DOI pages for Bosio 2019, King 2014, Patel 2022, Tang 2017 (publisher redirect); the open Politecnico copy
  worked for Bosio. Check King 2014 Eq. 2.6 (which beam radius) and Table 3, and Patel 2022 for the Ke bands.
- Zavala-Arredondo 2019 table of dense AlSi10Mg sets (the 195 W / 175 W / 250 W rows). Check power, spot, speed, hatch,
  layer and preheat as reported.

## Most consequential

1. **Absorptivity A = 0.20 (PW-05).** Sets every window and which alloys open at 200 W. 11 of 15 calibration tracks
   are Cu-bearing powder at 100 um spots. Flip: A below 0.105 (lack of fusion) or above 0.27 (keyhole) at the 255 W
   set; below 0.12-0.13 the 200 W window closes.
2. **Absorbed share of laser energy in the plate, 0.3-0.6 (PW-13) with the dwell band (PW-14).** Sets the T3 three-bar
   build at 5.5-11.0 h (10.5 h at +5 K): a factor of 2 in schedule and argon. Flip: past about 14 h a bar build needs an
   overnight plan.
3. **Laser on hand (PW-18).** The 400 W YLR-400-SM-EOS ended on eBay on 2026-12-06 and OCO's store listed one on
   2026-12-15. If it fails, the 200 W fallback gives 174 W at the powder, 74 % of the 255 W set.
4. **Spot at the plate (PW-07).** 76 um assumes IPG's 5 mm collimator on a used 2015 EOS-variant laser. Feeds the
   safety gate's irradiance, the window and the optics. Flip: 51 um (7.5 mm beam) closes the 200 W window.
5. **Keyhole threshold (PW-06).** King 30 comes from 316L; the in-focus set is at 22.3, near the Al transition band
   (Ke 12-20). The defocused 110 um cube is at King 13.
6. **Layer thickness basis (PW-04).** Model uses t = 30 um against a 50-60 um loose layer; Tang sum 0.45 becomes 0.84.

## Cheap measurements

- **Laser at the plate on day 0** (power meter or the calorimetric dump, planned): confirms 293 W at 100 % and the 0.87.
- **Beam size from the collimator** (camera or razor-edge, an hour): confirms the 5 mm beam and the 76 um spot.
- **Plate temperature rise on the first single-layer test** (thermocouple on the plate, 30 min): gives the absorbed
  share for the dwell directly.
- **Rung 2 single tracks** (25 tracks, the programs exist): widths and depths re-fit A, spot, and the 30 vs 50-60 um
  layer question; also Cu vs no-Cu is not needed for AlSi10Mg.
- **Weigh one loose-powder layer** on a known area (a pan on the plate, minutes): gives the real layer thickness and
  the dose per layer.
- **Recoater speed:** run the used X-LSM150A over its stroke and time it (minutes); replaces 26 vs 40 vs 104 mm/s.

## Design facts

- **Laser:** bought as drawn, IPG YLR-400-SM-EOS, 1070 nm, M2 < 1.1 (max), 5 mm collimated beam assumed; 200-240 V,
  10 A label, water-cooled; fallback YLR-200-SM-EOS (L1b).
- **Optics:** hurrySCAN 25 (25 mm aperture, 0.50 ms tracking, 0.8 / 5.0 m/s at f = 160) with LINOS f = 254.4 and
  RTC4; spot 76 um, Rayleigh range 3.9 mm; transmission 0.87 (0.99 x 0.96 x 0.98 x 0.934).
- **Starting set (AlSi10Mg, 6061 plate at 200 C):** 255 W at the powder, 1.25 m/s, hatch 0.10 mm, layer 30 um, hatch
  rotated 67 deg a layer with a 30 deg exclusion about the gas flow; contour 150 W, 0.8 m/s, offset 0.08 mm, hatch
  offset 0.06 mm. Cubes: three 10 mm and two 5 mm in the Ø30 build area of the Ø40 plate.
- **Ladder (pareto):** cubes A-E at 215-261 W, 76-150 um spots (defocus 0-6.6 mm), 85-107 um hatch, 1.25 m/s.
- **Timing model:** jump 7 m/s; jump delay 700 us (300 us under 5 mm); mark 550 us, polygon 250 us, laser on 250 us,
  laser off 500 us; list overhead 0.05 s a layer.
- **Build geometry:** Ø40 coupons 5-15 mm (167-500 layers); T3 three blanks 104 x 13 mm, 11 mm tall with 3 mm bases,
  366 layers, 666,456 vectors; tall Ø40 vertical bars 104 mm tall, 3,567 layers (PR 562).
- **Recoater:** plan buys the used Zaber X-LSM150A, 26 mm/s max, no encoder; models use X-LSM100B / 150B at 104 mm/s
  and 40 mm/s spread; Ø40 stroke 66.6 mm, T3 140.5 mm; powder studies spread at 20-100 mm/s, start 10-50.
- **Thermal:** plate and well block 200 C; mean absorbed power allowed 14.0 W (block at set point) or 26.7 W (block
  20 K under) at +10 K on the Ø40; 46.1 W for T3; 746 J mean laser energy a layer on the Ø40; 8.32 kJ a layer on T3.
- **Powder:** 15-63 um gas-atomized AlSi10Mg (D50 about 35 um, packing 52-57 %), blade gap 60 um (D90), first layers
  dosed 2.5-3x then 1.8x; plate lifts about 110 um hot.
