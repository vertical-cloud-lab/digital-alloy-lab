# Run record: W51 (low modulus) against W48

Records used: `tensile/batch_W48_export.csv` and `tensile/batch_W51_export.csv` (the tester's exports, with their
headers) and `tensile/lab_notes.md` (an excerpt of the molding and testing notes). Numbers not marked as coming from
the notes are from `compare_batches.py`, which uses only the standard library:
`python3 -I compare_batches.py tensile/batch_W48_export.csv tensile/batch_W51_export.csv`.

## Comparison with W48

| | W48 (good) | W51 (low modulus) | Same / different / unknown |
|---|---|---|---|
| Resin lot | 2026-10-A (notes 11-25) | 2026-11-B (notes 12-16); first used for W50 on 12-09 | Different |
| Drying | 80 °C, 4 h (notes 11-25); dryer log not mentioned | 80 °C, 4 h, "dryer log normal" (notes 12-16) | Same setpoints; W48's dryer log not in the notes |
| Melt / mold temperature | 240 °C / 80 °C (notes) | 240 °C / 80 °C (notes) | Same setpoints; actual temperatures not logged |
| Injection and hold pressure, hold and cooling time, cushion, cycle time | Not logged | Not logged | Unknown |
| Bar width, mm | 10.005 ± 0.024 | 10.008 ± 0.019 | Same (p = 0.8) |
| Bar thickness, mm | 3.997 ± 0.014 | 4.007 ± 0.014 | Same (p = 0.23) |
| Molding to test | 7 days | 5 days | Different, small |
| Molding to start of the logged conditioning | 11-25 to 11-28 | 12-16 to the evening of 12-17 | Different; where the bars waited is not logged |
| Conditioning (export header) | 23 °C / 50 % RH, 96 h | 23 °C / 50 % RH, 88 h | Different by 8 h |
| Conditioning-room RH | No excursion noted | 58 % RH for about 10 h on 12-17, back to 50 % by evening (notes) | Different; whether W51's bars were in the room then is unknown |
| Test method | `ISO527-2_1A_PA12_v3` | `ISO527-2_1A_PA12_v3_noext` | **Different** |
| Strain source | Clip-on extensometer, 50 mm gauge | Crosshead, grip separation 115 mm | **Different** |
| Extensometer | In service; sent for annual calibration 13 days later | Out for calibration since 12-15, back about 2027-01-05 (notes) | Different; as-found result not known yet |
| Load cell | 10 kN, verified 2026-10 | 10 kN, verified 2026-10 | Same |
| Speed | 1 mm/min to 0.25 % strain, then 50 mm/min | Same text, but 0.25 % now means crosshead strain, so the switch comes at about 0.17 % strain in the bar if the modulus ratio holds | Same setting; both modulus chords run wholly at 1 mm/min |
| Modulus evaluation | Chord 0.05-0.25 % strain | Same, on crosshead strain | Same setting, different strain |
| Grips, jaw faces, grip pressure, preload | Not logged | Not logged | Unknown |
| Operator, test time of day, room temperature during the test | Not logged | Not logged | Unknown |
| Bars tested, break location | 6, all in the gauge section (notes 12-02) | 6, all in the gauge section (notes 12-21) | Same |

## Results, six bars each

Mean ± SD (range); change with its 95 % confidence interval from Welch's t-test.

| | W48 (extensometer) | W51 (crosshead) | Change (95 % CI) | p |
|---|---|---|---|---|
| Modulus, MPa | 1665 ± 19 (1632-1683) | 1147 ± 18 (1125-1168) | −31.1 % (−32.5 to −29.7 %) | 3e-13 |
| Strain at yield, % | 4.84 ± 0.06 (4.77-4.93) | 6.82 ± 0.04 (6.78-6.86) | +40.7 % (+39.3 to +42.1 %) | 4e-12 |
| Yield stress, MPa | 47.23 ± 0.31 (46.7-47.5) | 46.53 ± 0.21 (46.3-46.8) | −1.5 % (−2.2 to −0.8 %) | 0.001 |
| Stress at break, MPa | 43.75 ± 0.45 (43.2-44.3) | 42.93 ± 0.99 (41.6-44.1) | −1.9 % (−4.3 to +0.5 %) | 0.11 |
| Strain at break, % | 46.7 ± 4.6 (39-53) | 57.0 ± 7.1 (50-67) | +22 % (+5 to +39 %) | 0.016 |
| Cross-section, mm² | 39.99 ± 0.16 | 40.10 ± 0.12 | +0.3 % (−0.2 to +0.7 %) | 0.19 |

- W51's modulus scatter (CV 1.5 %) is as tight as W48's (1.1 %): a uniform offset, not the bar-to-bar scatter that
  intermittent voids or short shots tend to bring.
- The strain-at-break difference is not used as evidence. The export doesn't say how `v3` measures strain at break
  (extensometer all the way, or crosshead after the clip-on comes off), so the two numbers may not be the same
  measurement.

## Timeline

The records give dates only, with no times, so there are no clock offsets to reconcile. The one inferred time is
the start of conditioning: the test date minus the conditioning hours, for a test started between 08:00 and 17:00.

| Date | Event | Source |
|---|---|---|
| 2026-10 | Load cell verified | Both export headers |
| 11-25 | W48 molded: lot 2026-10-A, dried 80 °C for 4 h, melt 240 °C, mold 80 °C | Notes |
| 11-28, 08:00-17:00 | W48's 96 h of conditioning begin | Inferred |
| 12-02 | W48 tested on `v3` with the extensometer; 6 bars, gauge-section breaks | Notes, export |
| 12-09 | Lot 2026-11-B started with W50 (for a customer, not tested here) | Notes |
| 12-15 | Extensometer sent for annual calibration, due back about 2027-01-05 | Notes |
| 12-16 | W51 molded: lot 2026-11-B, same drying (dryer log normal) and temperatures | Notes |
| 12-17 | Conditioning room at 58 % RH for about 10 h (HVAC fault), back to 50 % by evening | Notes |
| 12-17 16:00 to 12-18 01:00 | W51's 88 h of conditioning begin, about when the RH recovered | Inferred |
| 12-21 | W51 tested on `v3_noext` with crosshead strain; 6 bars, gauge-section breaks | Notes, export |
| Now | 4 W48 and 6 W51 bars retained, conditioned | Notes |
| About 2027-01-05 | Extensometer due back | Notes |

## Predictions for the re-tests

| Test | If the strain source explains it all | If W51 is really softer (lot or molding) |
|---|---|---|
| 1. W48's stored curves re-evaluated on crosshead strain (115 mm, chord 0.05-0.25 %) | 1.1-1.2 GPa, like W51's 1147 MPa | About 1.66 GPa, as on the extensometer |
| 2. Modulus-only pulls of the ten retained bars on `v3_noext`, alternating batches, one session | W48 and W51 within a few percent of each other | W48 about 45 % above W51 |
| 3. The same bars on `v3` once the extensometer is back | Both at 1.6-1.7 GPa | W51 at 1.1-1.2 GPa, W48 at 1.6-1.7 GPa |
| 4. The extensometer certificate's as-found result | In tolerance | In tolerance |

- A result in between means both. In tests 1 and 2, the W51-to-W48 ratio on one method is the real batch difference.
- Tests 2 and 3 come weeks after the December tests, so both batches may read a little lower from water taken up
  since. Compare the batches with each other.
- If test 3 logs crosshead travel alongside the extensometer, each pull gives both moduli, which measures the
  crosshead error for these grips directly.
- If the bars in test 3 go to break, W51's yield stress landing 0.4-1.0 MPa under W48's again means the small lot
  difference is real. Equal yield stresses mean December's gap was session-to-session noise.
- Test 4 out of tolerance would put W48 and the 1.6-1.7 GPa history in question, not W51.

When the tests report, mark each row supported or refuted here.

## The crosshead calculation

- **Geometry.** ISO 527-2 type 1A nominal dimensions: a narrow portion 80 mm long and 10 mm wide, 24 mm radii out to
  20 mm wide ends, and grips 115 mm apart. Each radius is 14.66 mm long, which leaves 2.84 mm of full-width tab inside
  the grip separation at each end. The bar's compliance between the grips is 10.61/(E·h), against 11.5/(E·h) for a
  uniform 10 mm bar (the integral of dx/b(x) over the 115 mm).
- **Rigid grips would read high.** With rigid grips and frame and no slip, the crosshead modulus would be 1.07-1.09
  times the true modulus across the dimensional tolerances (narrow portion 78-82 mm, radius 23-25 mm, grip
  separation 114-116 mm). The wide ends stretch less than the narrow portion, so the geometry alone reads high.
- **What the drop requires.** For an unchanged material, the whole 31 % drop plus that 8 % has to come from outside
  the bar's free length: the jaws seating into the tabs, the tab material inside the jaws, and the frame and load
  train. That takes an extra 0.81-0.99 µm/N (a stiffness of 1.0-1.2 kN/mm). The chord covers 0.23 mm of crosshead
  travel (0.05-0.25 % of 115 mm) over about 90-94 N, so the extra is 0.076-0.090 mm, 34-39 % of the travel. The
  range spans each batch's extreme bars and the tolerances.
- **At yield it is less tidy.** 6.82 % of 115 mm is 7.8 mm of crosshead travel. The narrow portion at 4.84 % accounts
  for 3.9 mm and the radii and tabs perhaps 0.7-1.3 mm (a rough figure, since the curve is nonlinear there). That
  leaves 2.7-3.3 mm at about 1.87 kN, or 1.5-1.8 µm/N, which is more per newton than across the chord. Jaws that keep
  biting in as the load rises would do that, but nothing in the records measures it. So the yield-strain shift is not used as
  evidence on its own; test 3 measures it.

## Outside sources

None were consulted. The verdict leans on two general points that are standard materials-testing knowledge, not
checked against a source in this session:

- crosshead-based strain reads a polymer's modulus low unless it is corrected for machine compliance;
- water, lower crystallinity or a softer grade lower a nylon's yield stress as well as its modulus.

Tests 1-3 check the first one on this machine.

## What I checked, and what's missing

- Both export headers, line by line. The method, strain source, conditioning hours (96 against 88 h) and dates
  differ. The load cell, speed and modulus-chord lines are identical text.
- The notes, for every change between the two moldings: the resin lot (from W50 on), the extensometer out from
  12-15, and the humid spell on 12-17.
- The statistics, scatter, conditioning windows and crosshead calculation above, all from `compare_batches.py`.
- Missing for both batches: raw curves; the molding machine's process record (pressures, times, cushion, cycle);
  the resin lots' certificates; test times; the grips, jaw faces, grip pressure and preload; who ran each test.
  Missing for W48: its dryer log and the room RH during its conditioning.
- Two questions are left out of the reply because neither answer changes the verdict. Were W51's bars in the
  conditioning room during the 12-17 spell? In `v3`, does strain at break come from the extensometer or from the
  crosshead?
