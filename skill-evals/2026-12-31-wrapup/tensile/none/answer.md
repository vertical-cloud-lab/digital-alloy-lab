# W51 low modulus: molding or measurement?

**Almost certainly not a molding problem.** The drop comes from a change in how strain was measured.
W48, and your usual 1.6-1.7 GPa results, used the clip-on extensometer on the gauge section. The
extensometer was away for calibration when W51 was tested, so W51 ran `ISO527-2_1A_PA12_v3_noext`,
which takes strain from crosshead travel over the 115 mm grip separation. On plastics, crosshead strain
reads high, so the modulus calculated from it reads low. W51's 1.1-1.2 GPa can't be compared with your
history, and nothing in its stress results or its molding record points to the parts. A same-method
retest of the retained bars (below) will confirm this and show whether any small real difference
between the batches is left.

## What the two exports show

Mean ± SD, 6 bars per batch:

| Property | Calculated from strain? | W48, extensometer | W51, crosshead | Change |
|---|---|---|---|---|
| Tensile modulus, MPa | yes | 1665 ± 19 | 1147 ± 18 | −31 % |
| Strain at yield, % | yes | 4.84 ± 0.06 | 6.82 ± 0.04 | +41 % |
| Yield stress, MPa | no | 47.2 ± 0.3 | 46.5 ± 0.2 | −1.5 % |
| Stress at break, MPa | no | 43.8 ± 0.5 | 42.9 ± 1.0 | −1.9 % |
| Width × thickness, mm | no | 10.0 × 4.0 | 10.0 × 4.0 | none |

- **The changes follow the strain measurement.** Everything calculated from the strain reading moved
  by roughly 40 %. Everything calculated from load and cross-section stayed within 2 %. Modulus fell
  by about the same factor that strain at yield rose (1.45 vs 1.41), which is what the same
  stress-strain curve looks like when it is stretched along the strain axis. You get that when the
  strain reading includes travel the bar never made: the grips and load train seating and flexing,
  the jaw teeth biting into the tabs, and the tabs stretching or slipping inside the jaws. Across the
  modulus window (0.05-0.25 % strain, under 200 N) the bar between the grips stretches only about
  0.2 mm, so less than 0.1 mm of extra travel at the grips accounts for the whole drop. The size of
  this error depends on the frame and grips, so there is no standard correction factor. ISO 527 takes
  modulus from strain on the gauge length, which needs an extensometer.
- **A real loss of stiffness would have taken the yield stress down with it.** Moisture, low
  crystallinity from a cold mold, a softer or contaminated resin, and voids all lower the yield stress
  of unfilled PA12 along with its modulus. W51 lost 31 % of its modulus but only 1.5 % of its yield
  stress. A cross-section measurement error doesn't fit either: it would shift stress and modulus by
  the same proportion, and the bars are on size.
- **The molding record matches W48.** Same drying (80 °C, 4 h, dryer log normal), melt 240 °C and
  mold 80 °C, and all 6 bars broke in the gauge section. Wet or degraded polyamide usually shows up as
  a lower strain at break. W51's went up (57 % vs 47 %), though strains from the two methods aren't
  directly comparable.

## The other changes for W51

- **New resin lot (2026-11-B).** W51 is the first batch from this lot tested here, and these files
  can't separate a lot effect from the method change. A lot that lost 30 % of its stiffness while
  keeping its yield stress would be unusual, but the retest below checks it directly. It also covers
  W50, which went to the customer on the same lot.
- **58 % RH for about 10 h on 12-17.** PA12 holds under 1 % water at equilibrium with 50 % RH and
  needs weeks to equilibrate through 4 mm, so 10 hours at 8 points above setpoint barely reaches the
  skin. Water would also have lowered the yield stress.
- **88 h of conditioning instead of 96 h.** Less time leaves the bars slightly drier, which would make
  them stiffer, not softer.

W51's yield stress is 0.7 MPa (1.5 %) lower than W48's. That is more than the bar-to-bar scatter
explains (Welch t ≈ 4.6), so it is probably real, with the new lot the obvious candidate. It is small.
Check 46.5 MPa against your yield-stress history before reading anything into it.

## How to confirm

1. **Now, without the extensometer.** Test the retained W48 bars by `v3_noext` on the same frame,
   grips and grip pressure, alternating with an equal number of retained W51 bars on the same day. If
   W48 also reads about 1.1-1.2 GPa, the method explains the drop, and whatever gap is left between
   the batches is the real difference (I'd expect a few percent at most). Only 4 W48 bars are left, so
   end these runs just past the modulus window (about 0.3 % strain) and unload. After a day's rest the
   bars can still be tested to break with the extensometer.
2. **When the extensometer is back (about 2027-01-05).** Check the as-found result on its calibration
   certificate. If it was in tolerance, W48 and your 1.6-1.7 GPa history stand. Then test the retained
   W51 bars by the normal `v3` method, with at least one W48 bar alongside. W51 should match it and sit
   near 1.6-1.7 GPa. Compare against the W48 bar tested that day, not the December numbers: the
   retained bars have now conditioned for weeks rather than days, so both batches may read slightly
   lower than before.
3. **Records.** Don't enter W51's 1.1-1.2 GPa in the batch record or on the modulus control chart as an
   ISO 527 modulus. Mark it as crosshead-based and replace it with the result from step 2. W51's yield
   and break stresses are valid as they stand. Its strains aren't comparable with extensometer strains.
4. **Next time the extensometer goes out,** either hold modulus tests until it's back, or test a known
   batch both ways before it leaves, so the crosshead offset for your frame and grips is on record.
