# LAS (laser and optics): extraction notes (issue 560)

31 rows in `LAS.csv`. Written 2026-12-17 from the checkout and live reads.

## Inconsistencies

- **Cover slide coating (the biggest).** Bought: uncoated Esco P140040, Ø101.6 x 1.0 mm, 2 for $245
  (`fast-track/budget-35k/out/plan-rows.csv:35`; `parts.csv` L8b: "Both slides are uncoated ... 3.4 % at each face").
  Assumed by the analyses: V-coated (`analysis/optics/back-reflection/README.md:16`, 10.6, 10.9;
  `fast-track/process/out/ft1t3-optics.md:70`, "Use a V-coated slide"). Uncoated: stack transmission 0.915 against
  0.975, a 13.5 W ghost focused to about 590 kW/cm2 inside the beam tube against 1 W, and the study's 4.65 W worst
  core return lowered by about 12 %. Current purchase: uncoated.
- **Focus shift of the window stack.** 1.86 mm (Ø100 stack, current for FT-1) in `process/README.md:346` and
  `ft1t3-optics.md:59`; 3.27 mm (old 9.53 mm window, now FT-1V only) in `process/README.md:366` and
  `process/out/optics.json` `plates_focus_shift_mm`. Current: 1.86.
- **f-theta focal length.** 254.4 (datasheet; `optics.py:40`) against 254.0 (`fast_track.py:104`) and 0.2544 m
  (`analysis/coupled/params.py:70`); `parts.csv` L4 says "f = 254 mm". 0.16 %: harmless. Current: 254.4.
- **Absorptivity.** Melt-pool model 0.20 (AlSi10Mg) and 0.32 (316L); heat balances 0.3-0.6, two values in
  `fast_track.py:95` and three (0.3, 0.45, 0.6) in `coupled/params.py:59`, `build_time_v2.py:39`, `optics_t3.py:533`.
  Documented as different "effective" quantities, but the 316L 0.32 against Boley's measured 0.68 is a factor of 2.1.
- **Scan speed cap.** `process_model.py:54` and `process/README.md:611` cap speed at 1.25-1.27 m/s (SCANLAB's
  marking speed); `process/README.md:599` plans 1.75 and 2.5 m/s in rung 2.
- **Spot at M2 1.05 against 1.1.** 72.8 um (`optics.json`, typical) against 76.2 um (used everywhere). Not an error;
  the worse value is used.
- **Datasheet series.** The transcribed IPG spec (`quotes/ipg-ylr-500-u3-sm-ac.md`) is for the YLR-500-U3-SM-AC; the
  plan buys a 2015 YLR-400-SM-EOS. The guide laser, stability, cooling and control-range numbers are borrowed from
  the 500 W sibling (LAS-28, 29, 31).
- `fast-track/README.md:232`, 527 quote 342 W and 4.65 W; both are consistent with `return_model.py`.

## Open PRs

- PR 535 (full-fidelity reruns): no new laser/optics values in its diff; it keeps A = 0.20 and plans reruns of the
  melt pool (rank 1), back reflection (rank 6, "ideal f-theta") and window/thermal lens (rank 8). It also mentions
  spots of 76, 110 (defocused, recommended) and 150 um and powers of 200, 300 and 400 W for other work. Current
  values stay as in the repo.
- PR 563 (returns and incoming tests): L10 chiller goes back in as a substitute for L10w (TEYU CW-6000DN, $1,199,
  Cloudray, no 30-day returns at that price); L1 from OCO with a 30-day guarantee, L3 and L4 30 days. It does not
  change a laser or optics number, but the chiller choice depends on LAS-29.
- PRs 554, 555, 556 (scan controller): XY2-100 drivers, a Pico 2 and a 0-10 V stage. No change to head limits,
  spot or power; they would inherit LAS-31's unknown analog range.

## Sources re-read

- IPG YLR-SM 2012 brochure (http://download.rockweld.cz/IPG-Laser/PROSPEKT/YLR_SM_Series_IPG.pdf, text extracted):
  models 100, 300, 500, 1000 W (no 400 W), 1070 nm, output stability +-0.5 %, BPP 0.37 mm mrad, M2 < 1.05, 50 kHz
  modulation, 448 x 580 x 133 mm for the water-cooled 3U; cooling just "Water". **No water temperature, no
  back-reflection rating.** Conditions differ from ours: a 2012 family sheet, not the 2015 -EOS.
- `quotes/ipg-ylr-500-u3-sm-ac.md` (IPG G22-29856 rev 00, 2025): stability 1 % rms short, +-1 % (+-3 % max) 4 h;
  guide 0.1-1 mW; no back-reflection spec ("ask IPG"). A different laser (U3, 500 W, air-cooled).
- SCANLAB hurrySCAN 25 page (https://www.scanlab.de/en/print-product/609): 25 mm, 1500 W at 1064 nm, 100 % duty,
  +-0.26 / +-0.40 rad, tracking error 0.50 ms, step 0.90 ms (1 %) and 3.2 ms (10 %), marking 0.8 m/s and
  positioning 5.0 m/s at f = 160, +-(15+1.5) V at up to 6 A. Matches the repo; conditions differ (new systems).
- Boley et al. 2016, Appl. Opt. 55:6496 (OSTI PDF, read): calorimetry at **970 nm**, room temperature, powder A0
  +-0.03: Al 6061 0.58, pure Al 0.53, 316L 0.68, Ti-6Al-4V 0.74; flat Al "about 5 %" ideal, ~20 % measured.
  The repo's quote "0.53-0.58 at 970 nm" is right but it is 970 nm, not 1070.
- Trapp et al. 2017 (doi:10.1016/j.apmt.2017.08.006): 1070 nm CW, Al 1100 and 316L, powder ~2x bare at low power,
  keyhole raises it; only the abstract and the 2019 LLNL scaling paper's text were read (no numbers extracted).
- Edmund Optics coatings: NIR II 750-1550 nm, R_abs <= 1.0 % at 800-1550, R_avg <= 0.7 %; NIR I 600-1050 nm, R_avg
  <= 0.5 % (product pages via search). **#29-605 (NIR I), the order list's in-stock fallback, does not cover 1070 nm.**
- Cooling: `cooling/README.md` cites IPG G22-15681 rev 05 (YLR-500-WC): 21-25 C inlet, 3.5 L/min, 1.5-3.5 bar.
  Not re-opened (third-party host); it is a sibling, not the 400-SM-EOS.

## Blocked

- IPG's own YLR-SM / YLR-400 datasheet and user guide (ipgphotonics.com, cdn.ipgphotonics.com): not fetched here.
  Check the YLR-SM-EOS model for water temperature and flow, power control range, guide laser, and any back-reflection
  rating. The third-party PDFs that came through carry the 2012 and 2025 sheets only.
- SCANLAB's hurrySCAN 25 full datasheet and mirror coating band (page read; PDF not).
- Trapp 2017 full text (ScienceDirect) for the 1070 nm Al and 316L values.
- LINOS 4401-288-000-20 datasheet (Digi-Key / Excelitas): the repo quotes it; not re-opened.

## Most consequential

1. **Cover slide coating (LAS-10).** Uncoated slide ordered, V-coated assumed: 6 % less power, a 13.5 W ghost at ~590
   kW/cm2 on the tube. Decide before ordering B0096; a V-coated slide costs a few hundred dollars (estimate).
2. **Collimated beam diameter (LAS-04).** 5 mm unverified; 7.5 mm gives 51 um, z_R 1.7 mm, a 0.8 mm focus tolerance.
   Read the collimator label on arrival.
3. **Back-reflection limit and alarm (LAS-18, 19).** 4.65 W core / 18 W cladding at best, with no IPG limit and no
   confirmed STA bit 3. Flip: a limit under ~5 W / ~20 W needs the 1 degree head tilt or an isolator.
4. **Absorptivity (LAS-13, 14, 15).** A = 0.20 is a fit; at 0.30 the 255 W set has King ~33 (keyhole). 316L's 0.32
   against a measured 0.68 means the 316L windows are the least trustworthy.
5. **Coolant (LAS-29).** 21-25 C is the 500 W sibling's; chiller ($1,000 + a 20 A circuit) against the $3,500 loop
   depends on the real 400-SM-EOS spec.
6. **Window fallback (LAS-21).** NIR I is out of band at 1070 nm; use NIR II or accept uncoated with the bare tube.

## Cheap measurements

- Day 0, no laser power: read the collimator and laser labels (beam diameter, model, serial, cooling), photograph
  them; read STA over RS-232 with the laser off (does bit 3 exist?). Ask IPG with the serial for core and cladding
  return limits, water spec and guide-laser class. Free.
- Day 0/1: power at the plate through the real stack with L9's beam dump and a thermocouple tee at 50, 100, 200 W
  (settles LAS-09, 10, 11, 31 in an hour; L9 is already bought).
- Day 1: burn a thermal-paper or anodized-foil spot at 50 W at 3 focus heights: spot diameter and collimator
  diameter (LAS-04, 05); a transmission reading before and after one build for soot (LAS-23).
- Day 1: bare-plate lines at 50 W (rung 1) give the absorptivity of blasted Al (LAS-16) from the line width.
- Under $100: a Class 2 visible check that the guide laser is on the process fiber; a cheap NIR card to see the
  1070 nm return ghosts on the tube.

## Design facts

- Laser: IPG YLR-400-SM-EOS (OCO M6860), used, made Feb 2015, 19 in rack, 1/N/PE 200-240 VAC 10 A, water-cooled
  (inferred: no fans, water in/out on a rear block; sibling label 3.5 bar); fiber ends in IPG's own collimator (about
  Ø27-30 mm); INTERLOCK, MODULATION, RESET, RS-232, ANALOG CONTROL connectors; 400 W CW at 1070 nm; M2 <= 1.1.
- Beam: 5 mm collimated (assumed) -> hurrySCAN 25 (25 mm aperture, 1500 W at 1064 nm, 2003 build, water-cooled
  entrance aperture, +-15 V) -> LINOS F-Theta-Ronar 4401-288-000-20 (EFL 254.4, WD 296.2, FFL 344.8, field 157 mm,
  +-17.7 deg, T > 96 %, design beam 20 mm, back-reflex foci 14.2-457.8 mm). Lens axis 30 mm in front of the plate; no
  mark closer than 15 mm to it, speed floor 100 mm/s.
- Spot: 76 um (1/e2), z_R 3.88 mm at M2 1.1; 72.8 um and 3.70 mm at 1.05; 7.5 mm beam would be 51 um, 1.7 mm.
- Box stack: Ø100 x 5 mm Corning 7980 NIR II window (Edmund 29-606), cover slide Ø101.6 x 1.0 mm uncoated fused
  silica (Esco P140040); focus shift 1.86 mm; lens WD 298.1 mm, FFL 346.7 mm. FT-1V: Ø50.8 x 9.53 mm 38-990 and 1 mm
  slide, shift 3.27 mm, WD 299.5.
- Process: 255 W, 1.25 m/s, 0.10 mm hatch, 30 um layers, 200 C plate; A 0.20 (AlSi10Mg), 0.32 (316L).
- Back-reflection (400 W): polished Al, R 0.90, round-trip T 0.95: 342 W; after changes (V-coated slide): 4.65 W core,
  18 W cladding worst; ghosts 4 W per NIR II face, 13.5 W per uncoated slide face.
- Scan: tracking error 0.50 ms, jump 7 m/s, delays mark 550, jump 700, polygon 250, laser on 250, off 500 us.
- Cooling: 21-25 C inlet (sibling), 1,060-1,790 W to water, TEYU CW-6000DN 110 V (3.14 kW) as the chiller option.
