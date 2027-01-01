# W51 PA12 tensile bars: why the modulus read 1.1-1.2 GPa

### Short answer

**Short answer: almost certainly nothing went wrong with the molding. W51 was tested without the extensometer, and a
modulus taken from crosshead travel reads low.** The extensometer went out for calibration on 2026-12-15, so W51 ran on
the `v3_noext` method, which turns crosshead travel over the 115 mm between the grips into strain. That travel includes
the grips seating and the load train stretching as well as the bar. Every result computed from force alone came out
within 2 % of W48's. The modulus and the strain at yield, which depend on how strain is measured, both moved, by about
the same factor.

The clearest difference from W48 is **where the strain came from**:
- W48: "Strain source: Extensometer (clip-on, 50 mm gauge)" ([`tensile/batch_W48_export.csv`](tensile/batch_W48_export.csv),
  header). Modulus 1665 MPa (1632-1683), strain at yield 4.84 %, yield stress 47.2 MPa.
- W51: "Strain source: Crosshead (grip separation 115 mm)" ([`tensile/batch_W51_export.csv`](tensile/batch_W51_export.csv),
  header), and "Extensometer still out, so used the v3_noext method." ([`tensile/lab_notes.md`](tensile/lab_notes.md),
  2026-12-21). Modulus 1147 MPa (1125-1168), strain at yield 6.82 %, yield stress 46.5 MPa.

The modulus fell by a factor of 1.45 and the strain at yield rose by a factor of 1.41. The yield stress stayed within
1.5 %, and the bars measured the same (10.0 × 4.0 mm). The start of the curve and the yield point both look like the
old curve with its strain axis stretched by about 1.4, and that is what changing the strain source does. A genuinely
softer PA12 (wetter, less crystalline, or a plasticized or impact-modified grade) would have lost yield stress as well.
For the crosshead to account for the whole drop, the grips and frame must have added about 0.08 mm of travel over the
modulus chord (23 to 115 N). That is about a third of the 0.23 mm the crosshead moved there, or about 0.9 µm per newton
([`postmortem/compare_batches_output.txt`](postmortem/compare_batches_output.txt), section 4).

As I remember ISO 527-1, it bases the modulus on strain measured over the gauge length, accurate to about 1 % of the
extension. On your 50 mm gauge that is about 1 µm. Strain from grip separation, which the standard calls nominal strain,
is meant for strains past yield. Check the strain-measurement clause in your copy, but either way W51's 1.1-1.2 GPa
can't be compared with your 1.6-1.7 GPa history and shouldn't be filed as W51's modulus. Its yield and break stresses
are fine to use.

The resin lot also changed between the two batches, and that isn't ruled out yet. Testing your retained bars by the
same method settles it, and you don't have to wait for the extensometer to come back (see "Before the next test").

### What's still open

1. **The resin lot** changed from 2026-10-A to 2026-11-B (notes, 2026-12-09 and 12-16). The new lot has never been
   tested here with the extensometer: its first batch, W50, "was for a customer, not tested here" (notes, 2026-12-09).
   The method change would hide any real difference in the lot, or in the W51 molding beyond the setpoints in the
   notes. The yield stress argues against a large one. W51's is 0.7 MPa (1.5 %) lower, a small difference but a
   statistically clear one (p ≈ 0.001). If the new material differs at all, that points to a few percent, not a third.
2. **Nobody has measured how much your grips and frame give.** The bar's shape doesn't account for the drop: the wider
   ends stretch less than the middle, so on their own they would make the crosshead read about 8 % stiff. So the whole
   shortfall has to come from the grips and frame. A fixed spring of 0.9 µm/N fits the modulus. But that spring would
   put the crosshead strain at yield at 5.7 %, and it read 6.8 %. By yield the extra travel was about 3.0 mm, against
   1.7 mm for a fixed spring, so the give must grow with load. Wedge grips seating further as they tighten would do
   this, and so would the bar creeping in the jaws. The grips aren't recorded (section 5; the shoulders' share uses an
   assumed curve shape). The alternative is a material 31 % softer with the same yield stress, which is harder to
   explain, so this gap doesn't change the ranking. It is why I say "almost certainly" rather than "the cause is".

### What it probably wasn't

- **The humidity excursion:** the conditioning room was at 58 % RH for about 10 h on 2026-12-17 (notes). In 10 h, water
  gets only about 0.06-0.19 mm into a 4 mm bar. Even if the bars sat through all of it, the effect on the modulus is at
  most about 0.1-0.5 %, against the 31 % seen (section 6, using assumed diffusion and moisture values). The 88 h of
  conditioning before a working-day test on 12-21 began on the afternoon of the 17th at the earliest. The room was
  "back to 50 % by evening", so the bars caught the end of the excursion at most. Water would also have lowered the
  yield stress.
- **The shorter conditioning:** 88 h for W51 against 96 h for W48 (export headers). W51 took up about 4 % less water
  than W48, which would make it slightly stiffer, not softer.
- **The molding settings:** both batches were dried at 80 °C for 4 h and molded at 240 °C melt and 80 °C mold
  temperature, and W51's notes say "dryer log normal". These are setpoints only. The bars match in width (10.01 against
  10.00 mm) and thickness (4.01 against 4.00 mm), and all 12 broke in the gauge section. Voids or a short shot would
  lower the yield stress, which is computed on each bar's measured cross-section, and it moved only 1.5 %. Strain at
  break went up (57 against 47 %). That's the wrong direction for wet, overheated or degraded resin, though the change
  of strain source muddies this comparison too.
- **The force side of the test:** both headers show the same 10 kN load cell, "verified 2026-10", and the same speeds.
  The stresses agree within 2 %.
- **Age at test:** 7 days from molding to test for W48 and 5 days for W51. Two days can't move the modulus by a third,
  and they would have moved the yield stress too.

### Comparison with W48

Results are mean (range), 6 bars each.

| | W48 (last good batch) | W51 (low modulus) | Same / different / unknown |
|---|---|---|---|
| Resin lot | 2026-10-A (notes, 11-25) | 2026-11-B (notes, 12-16) | **Different** |
| Drying | 80 °C, 4 h (notes) | 80 °C, 4 h, "dryer log normal" (notes) | Same; W48's dryer log not mentioned |
| Melt / mold temperature | 240 / 80 °C (notes) | 240 / 80 °C (notes) | Same setpoints |
| Injection and hold settings, cushion, cycle time, part weight | not logged | not logged | Unknown |
| Width / thickness, mm | 10.00 (9.96-10.03) / 4.00 (3.98-4.02) | 10.01 (9.99-10.04) / 4.01 (3.99-4.02) | Same |
| Molding to test | 7 days | 5 days | Different, small |
| Conditioning | 23 °C / 50 % RH, 96 h (header) | 23 °C / 50 % RH, 88 h (header); room at 58 % RH for about 10 h on 12-17 (notes), overlap with these bars not established | Different, small |
| Test method | `ISO527-2_1A_PA12_v3` | `ISO527-2_1A_PA12_v3_noext` | **Different** |
| Strain source | Extensometer (clip-on, 50 mm gauge) | Crosshead (grip separation 115 mm) | **Different** |
| Load cell | 10 kN, verified 2026-10 | 10 kN, verified 2026-10 | Same |
| Speed | 1 mm/min to 0.25 % strain, then 50 mm/min | Same, with the 0.25 % read from the crosshead | Same setting |
| Modulus definition | Chord 0.05-0.25 % strain | Same, on crosshead strain | Same setting |
| Grips, jaw faces, grip pressure, preload | not logged | not logged | Unknown |
| Test-room temperature, operator | not logged | not logged | Unknown |
| Break location | 6 of 6 in the gauge section (notes) | 6 of 6 in the gauge section (notes) | Same |
| Modulus, MPa | 1665 (1632-1683) | 1147 (1125-1168) | −31 % |
| Yield stress, MPa | 47.2 (46.7-47.5) | 46.5 (46.3-46.8) | −1.5 % (p ≈ 0.001) |
| Strain at yield, % | 4.84 (4.77-4.93) | 6.82 (6.78-6.86) | ×1.41 |
| Yield stress / strain at yield, MPa | 975 (963-996) | 683 (675-688) | −30 % |
| Stress at break, MPa | 43.8 (43.2-44.3) | 42.9 (41.6-44.1) | −2 % (p ≈ 0.1) |
| Strain at break, % | 47 (39-53) | 57 (50-67) | ×1.22 (p ≈ 0.02) |

### Outside knowledge I relied on, and where to discount it

I didn't search the literature. The following came from my own knowledge, and I didn't check any of it against a
source:
- **ISO 527-1's requirements for measuring strain for the modulus.** Paraphrased from memory, so check your copy before
  you quote it to anyone.
- **Type 1A bar dimensions** (80 mm narrow section, 20-25 mm shoulder radius, 20 mm wide ends). I used them only for the
  grip-compliance estimate. The 115 mm grip distance in the W51 header matches, and the result barely moves across the
  20, 24 and 25 mm radii the script tries.
- **How water behaves in PA12.** I assumed a range for how fast water diffuses into polyamides near room temperature
  (1e-9 to 1e-8 cm²/s) and for how much PA12's modulus drops from dry to conditioned (15-30 %). These ranges are used
  only to rule out the humidity excursion and to estimate how far the retained bars have drifted. Even with diffusion
  ten times faster, the excursion stays under 2 %.

### Before the next test

- [ ] **Hold W51's modulus, strain at yield and strain at break.** All three are crosshead-based, so don't release them
  or file them as ISO 527 values. Its yield and break stresses stand.
- [ ] **Now, using no bars:** if the tester saved crosshead travel with W48's tests, rerun W48's curves through the
  `v3_noext` calculation (crosshead travel over 115 mm, chord 0.05-0.25 %).
- [ ] **Now, on the retained bars:** run all 4 W48 bars and all 6 W51 bars on `v3_noext` for the modulus only. Alternate
  the batches, use the grips and grip pressure W51 was tested with, and grip each bar fresh. Stop just past the chord, at
  about 0.3 % strain. That is roughly 150-200 N, a tenth of the yield load, so the bars can be used again.
- [ ] **When the extensometer is back (about 2027-01-05),** read the "as found" results on its certificate. If it was in
  tolerance, your 1.6-1.7 GPa history stands. Then run the same 10 bars on `v3` with crosshead travel recorded as well,
  and compute the chord modulus from both channels for every bar. Afterwards, run them to break if you need full W51
  results, and note that they had about 18 days of conditioning instead of 88 h.
- [ ] **Compare batches only within one session.** The retained bars have kept taking up water on the shelf, W48's for
  five weeks. Expect both batches to read below their first results; W48 perhaps 3-17 % lower on the extensometer
  (section 7, rough, from the assumed water values).
- [ ] **If W51 still reads about 30 % below W48 on the same method,** the cause is the lot or this molding run. Compare
  the two lots' certificates, weigh bars from both batches, and check crystallinity by DSC. W50 went to a customer on
  the same lot.
- [ ] **Next time the extensometer goes out,** either test the last batch before it goes with both channels, borrow
  an extensometer, or set `v3_noext` not to report a modulus.
- [ ] **Record from now on:** injection and hold settings, cushion, cycle time and part weight for each batch; the
  grips, jaw faces, grip pressure and preload in the export header; the test-room temperature and the operator; the date
  and time bars go into and come out of conditioning, with the room's RH log; which strain channel each reported result
  came from; each lot's certificate; and the extensometer's as-found and as-left calibration values. Keep the raw curves
  with the crosshead channel.

Predictions, written before the tests:

| Hypothesis | If it's right, the next tests show | If it's wrong |
|---|---|---|
| The crosshead reads the modulus low, and the bars are fine | W48's curves recomputed from the crosshead give about 1.1-1.2 GPa. On the same method, W48/W51 comes out about 0.92-0.99, with W48 a little lower because of its extra water. On each bar the crosshead modulus is about 0.7 times the extensometer modulus. W51 on the extensometer gives about 1.5-1.65 GPa | W48 reads 1.5 GPa or more from the crosshead, or W51 stays near 1.1 GPa on the extensometer |
| Lot 2026-11-B, or the W51 molding run, is about 30 % softer | W48/W51 comes out about 1.35-1.45 on either method. On each bar the crosshead and extensometer moduli match (ratio 1.0-1.09). W51 on the extensometer gives about 1.0-1.15 GPa | W48/W51 is near 1 on the same method |
| Both: the bias plus a smaller real difference | W48/W51 falls between about 1.0 and 1.35 on the same method, and the per-bar ratio between 0.7 and 1.0 | One of the clean outcomes above |

### Questions for the operator

- **Does the tester save crosshead travel alongside the extensometer in W48's raw files?** If yes, the recompute answers
  the question without using a bar. If no, the retained bars answer it.
- **Has `v3_noext` been run on this PA12 before, for instance during last year's calibration?** If yes and it read
  about 1.1-1.2 GPa, the bias is already shown on your machine. If it read about 1.6 GPa, the crosshead isn't the
  explanation and the lot moves to the top.
- **Were the W51 bars held in the same grips, jaw faces and grip pressure as W48's?** If yes, the W48 recompute compares
  like with like. If no, only the side-by-side test on retained bars does.
- **Is lot 2026-11-B the same grade from the same supplier as 2026-10-A?** If no, the lot becomes a real suspect, and
  the certificates are worth comparing now.

### What I checked

- [x] **Export headers, line by line** (section 1 of the output). They differ in test method (`v3` against `v3_noext`),
  strain source, conditioning time (96 against 88 h) and dates. Load cell, speeds and the modulus definition are the
  same.
- [x] **Notes.** They record the lot change starting with W50 (12-09), the extensometer out from 12-15 to about 01-05,
  the humidity excursion on 12-17, `v3_noext` on 12-21, and the retained bars: 4 from W48 and 6 from W51.
- [x] **One clock.** The notes and headers give dates only, and every date agrees between them. There are no times of
  day, so it isn't established whether W51's conditioning overlapped the 58 % RH period.

  | Date | Event | Source |
  |---|---|---|
  | 2026-10 | Load cell verified | Both headers |
  | 2026-11-25 | W48 molded, lot 2026-10-A | Notes, W48 header |
  | 11-28 (derived) | W48 conditioning starts, 96 h before its test | W48 header |
  | 12-02 | W48 tested on `v3` with the extensometer | Notes, W48 header |
  | 12-09 | Lot 2026-11-B started with W50 (customer, not tested here) | Notes |
  | 12-15 | Extensometer out for annual calibration, back about 2027-01-05 | Notes |
  | 12-16 | W51 molded, lot 2026-11-B | Notes, W51 header |
  | 12-17 | Conditioning room at 58 % RH for about 10 h, back to 50 % by evening | Notes |
  | 12-17 afternoon to 12-18 early (derived) | W51 conditioning starts, 88 h before its test | W51 header |
  | 12-21 | W51 tested on `v3_noext` from the crosshead | Notes, W51 header |

- [x] **Numbers.** The script computes statistics and Welch tests on every column. It runs the strain-axis check
  (modulus ratio 0.689, ratio of yield stress over yield strain 0.700, yield-strain ratio 1.407). It estimates the grip
  compliance over the chord (0.83-0.99 µm/N) and at yield, the moisture effects, and the drift of the retained bars. The
  script is [`postmortem/compare_batches.py`](postmortem/compare_batches.py) (Python 3.14, standard library only), and
  its output is in [`postmortem/compare_batches_output.txt`](postmortem/compare_batches_output.txt). To rerun it:
  `python3 -I postmortem/compare_batches.py tensile/batch_W48_export.csv tensile/batch_W51_export.csv`.
- **Limits.** I had only the summary exports and no raw curves, so I couldn't look for a toe at the start of W51's
  curves, which would show grip seating. The molding records are setpoints only. The folder has no dryer log and no
  conditioning-room log. The ISO 527 details, the type 1A geometry and the moisture values are from memory. There is
  only one good batch to compare with.
