# STR: structure and motion (extraction notes, issue 560)

26 rows in `STR.csv`. Checked 2026-12-17.

## Inconsistencies

- **Head mass, MK-09.** 10.37 kg is current (`analysis/fea/ft_fixture.py:526`, `cad/vendor/laser-optics/out/mass.md:26`).
  `cad/README.md:210` still reads "MK-09 carries 9.67 kg, not 7.14 ... not applied" and scales to about 53 Hz; the FE's
  main tables (`fixturing.md:244-259`) and `ft_struct.py` hang 7.14 kg.
- **Anchored-bench mode, 33.7 vs 33.2 Hz.** `README.md:77` and `:124` and `fixturing.md:252` give 33.7 (7.14 kg head);
  `fixturing.md:45`, `README.md:1444` and `cad/README.md:218` give 33.2 (10.37 kg). On the 9/18 mm mesh the 33.7 Hz mode
  reads share 0.43 and the first past 0.5 is 38.8 Hz (`fixturing.md:322`). Current: 33.2 Hz with the real head.
- **Frame frequency in the pareto vs fixturing.** `pareto/front/space.py:493` and `:507`, and `pareto/chamber`, still carry
  g4b at 55.4 Hz (full head, no bench or base frame) and welded at 74.7 Hz; `fixturing.md` gives 33.2 Hz (bench), 42.9 Hz
  (rigid base) and 66.9 Hz (welded steel, rigid base) for the same model with the real head. `evaluate.py:353` scores
  from the older number. The 62.0 Hz of `struct.md` 4c is also superseded (fixturing.md:51).
- **Bench.** The FE and `parts.csv` B1 use the Global 606987BL ($769). `budget-35k/README.md:238` lists an existing CB 154
  bench as a now-plan option ($0), and PR 562 makes it the default; that bench is unmodeled.
- **Piston precision need.** `desktop-lpbf/README.md:350` asks "<= 2 um repeatability for 20-60 um layers" on an older piston
  (53.8 mm bore, 60 mm stroke); PR 484 says <= 3 um at 30 um layers on the X-VSR20A. The stage's < 1 um covers both.
- **Chiller as a forcing source.** `fixturing.md:341` lists the chiller's 3,450 rpm motor; the building-water loop L10w
  replaced the chiller in the counts on 2026-12-17 (issue 493).

## Open PRs

- **PR 562** (build modules, bench stiffness): the 60 Hz minimum -> first head-to-bed mode >= 25 Hz, >= 15 % from any
  fan/pump/compressor speed, >= 0.3 s settle between spread and scan; the bench becomes the existing CB 154 one (the bought
  $769 bench if it fails the checks); front posts tied to the base rails (not yet modeled). Current on main: 60 Hz.
- **PR 484** (alternatives to the Zaber stages): piston bridged with a Thorlabs KMTS50E/M plus an 8 N counter-spring
  (loop sim 0.71 um RMS, worst 2.4 um), recoater stays the X-LSM150B-E03; requirements P1-P14, R1-R10 in its
  `requirements.csv`. Current on main: both Zaber stages (M1d, M2).
- **PR 498** (fasteners) and **PR 564** (ablation): no structure or motion number in my area changed that I found (564's
  README has no Hz or stage figure on its branch).

## Sources re-read

- Zaber X-LSM150B-E03 page (WebFetch, 2026-12-17): travel 152.4 mm, microstep 0.1905 um, accuracy 65 um, repeatability < 6 um,
  backlash < 16 um, straightness and flatness < 20 um each, 104 mm/s, 25 N continuous, 250 N centered, moments 4 / 10 / 4 N.m,
  0.43 kg, 0-50 C, not vacuum. Matches `parts.csv`; the repo never compares straightness or repeatability to the 30 um layer.
- Zaber X-VSR20A-E01 page: travel 20 mm, microstep 0.09525 um, accuracy 50 um (35 um loaded 10 N), repeatability < 1 um,
  backlash < 35 um (< 10 um loaded), straightness < 30 um, pitch/roll/yaw error 0.12 deg each, 48 mm/s, 100 N continuous /
  200 N peak, 3 N.m moments, 0.609 kg. Matches. The 0.12 deg tilt is nowhere in the repo.
- Noctua NF-F12 industrialPPC-24V-2000 (web search; the page returned 429): 2000 rpm at 24 V +/- 10 %, 1050 rpm at 12 V;
  discontinued. Matches 33.3 Hz.
- Edison joint-stiffness answer (`pareto/chamber/edison/joint-stiffness/answer.md`): no measured spring set for an 80/20
  corner bracket.
- PR 562's spot-motion table: I recomputed the recoater-stop (4.7 um) and fan-unbalance (1.2 um) entries by hand from its
  stated inputs; they match.

## Blocked

None needed. Global Industrial's bench page and Noctua's page were not re-read (not fetched; Noctua gave 429): the Pi rig could
confirm the bench's top and leg specs and the fan's speed table.

## Most consequential

1. **60 Hz minimum** (STR-01): no derivation, not Sterling's. Decides T-slot as drawn vs welded steel on a rigid stand (unpriced).
   Flips if the forcing is within about 3x of PR 562's estimates (then 25 Hz is enough).
2. **Bench** (STR-09): FE on the bought bench; the now plan may use CB 154's unknown bench. Soft below about 15 Hz joins the loop.
3. **Joint stiffness** (STR-10): estimated, no measured bracket value. A 2x softer joint takes 34 Hz toward 28 Hz.
4. **Piston backlash/float** (STR-18): < 35 um unloaded; if the O-ring drag drops under the 4.2 N lifted the plate floats a layer.
5. **Piston tilt 0.12 deg** (STR-19): up to 30 um (one layer) across a 15 mm build; not in the repo.
6. **Blade height repeatability** (STR-21): the vendor's < 6 um is along x, not in z; needs a dial indicator.

## Cheap measurements

- Tap test of the built frame with the head on, phone with phyphox, <= 1 hour: first head-to-bed mode, fan-band modes.
- Knock test of the CB 154 bench (PR 562 section D), 15 minutes.
- Dial indicator ($30-60) on the build plate at 4 points at the top and bottom of the piston's travel: tilt change and
  repeatability in z; the same on the blade at three x positions over 10 strokes.
- An accelerometer (phone) on the head with the fans and pump running: the actual forcing amplitude.

## Design facts

- Frame: 80/20 30-series T-slot gantry, variant g4b (low front diagonal, back diagonal), four 45 mm posts, B10 knee braces (8 x 30-2565);
  front posts on B2 plates (5/8 in. 6061, 150 x 130, M12 flat-head + 4 x M8 x 80); base frame held by B3 (6 x M6 x 60).
- Bench B1: Global 606987BL, 72 x 36 in., 1-3/4 in. maple, 2 in. 14 ga legs, 36 in. high, 5,000 lb rating; floor anchors B7 (4 x Titen HD THD37300H).
- Head: MK-09 10.37 kg, CG -56, -5, -8 mm; modeled at 7.14 kg in the headline run.
- Equipment on bench: laser 50 kg, cabinet 47.6 kg, PC 10 kg, gas panel 6 kg, O2 analyzer 6 kg, box 15 kg on 4 x M6.
- Forcing: Noctua NF-F12 24V-2000 33.3 Hz, E3 pump 28.75 Hz, chiller/pump 3,450 rpm 57.5 Hz, mains 60 Hz, hopper vibrator 11,000 rpm (183 Hz).
- FEA: CalculiX C3D10 modal, shifted eigensolve; mesh 12/25 mm (9/18 mm check); joints 3 kN.m/rad, 20 kN/mm.
- Motion: X-VSR20A-E01 piston (20 mm, 48 mm/s, config 5 mm/s steps); X-LSM150B-E03 recoater (152.4 mm, parks within 5.95 mm of each end, spread 40 mm/s, return 104 mm/s, 1000 mm/s^2); X-LSM100B-E03 on FT-1V.
- Layer 30 um; plate step settle 0.10 s (`config.py:156`); recoater stroke force about 1.9 N.
