**Almost certainly nothing went wrong with the molding: the low modulus comes from testing W51 without the
extensometer.** The extensometer was away for calibration, so W51 ran on `v3_noext`, which takes strain from the
crosshead. Only the strain-based results moved (modulus −31 %, strain at yield +41 %). The stresses, which don't use
the strain measurement, held within 2 %.

### Why

- **The strain measurement changed.** W48's export reads `Strain source: Extensometer (clip-on, 50 mm gauge)`.
  W51's reads `Method: ISO527-2_1A_PA12_v3_noext` and `Strain source: Crosshead (grip separation 115 mm)`. The notes
  give the reason: the extensometer went out for its annual calibration on 2026-12-15. Crosshead travel also picks up
  the jaws seating into the tabs and give in the grips and frame. So the same load reads as more strain, and the
  modulus comes out low.
- **Only the strain-based results moved.** Mean ± SD of six bars each, from the two exports:

  | | W48, extensometer | W51, crosshead | Change |
  |---|---|---|---|
  | Modulus, MPa | 1665 ± 19 | 1147 ± 18 | −31 % |
  | Strain at yield, % | 4.84 ± 0.06 | 6.82 ± 0.04 | +41 % |
  | Yield stress, MPa | 47.2 ± 0.3 | 46.5 ± 0.2 | −1.5 % |
  | Stress at break, MPa | 43.8 ± 0.5 | 42.9 ± 1.0 | −1.9 % |

  Stresses come from the load cell and the measured cross-section. The load cell was the same in both exports (10 kN,
  verified 2026-10), so changing the strain source can't affect them.
- **The size fits.** If the material is unchanged, the 31 % drop needs about 0.08 mm (0.076-0.090 mm) of the 0.23 mm
  of crosshead travel across the modulus chord (0.05-0.25 %) to be taken up outside the bar. That is a plausible
  amount, but nothing in the records measures it on this machine. The checks below do.

### Still open, and what it wasn't

- **Still open: the new resin lot, 2026-11-B.** W51's yield stress is 0.7 MPa lower (95 % CI 0.4-1.0 MPa): a real
  but small shift, the kind a new lot can bring. A lot soft enough to lose 31 % of the modulus would show in the
  yield stress too. The customer's W50 used the same lot, so the check below covers W50's resin as well.
- **Not the molding.** Drying (80 °C for 4 h, W51's dryer log "normal"), melt 240 °C and mold 80 °C were all as for
  W48 (notes 11-25 and 12-16). The bars are the same size (mean width 10.005 against 10.008 mm, thickness 4.00
  against 4.01 mm), and all 12 broke in the gauge section. Voids or under-packing would lower the computed strength along with the
  modulus. Less crystalline bars, from a mold running colder than its setpoint, would lose yield stress as well.
  Strength held.
- **Not moisture.** The humid spell (58 % RH for about 10 h on 12-17) is the only logged route to wetter bars, and
  W51 had 8 h less conditioning than W48 (88 h against 96 h). Water lowers nylon's yield stress along with its
  modulus, but here yield stress moved 1.5 % while modulus moved 31 %.

### Next

- [ ] **Now, without using a bar:** if the tester kept W48's curves with crosshead travel, re-evaluate them with
  `v3_noext`'s settings (crosshead strain over 115 mm, chord 0.05-0.25 %). If the strain source explains the drop,
  W48 comes out at 1.1-1.2 GPa like W51. If it stays near 1.66 GPa, the batch itself is the suspect.
- [ ] **Now, if those curves weren't kept:** pull all ten retained bars (4 W48, 6 W51) on `v3_noext`, alternating
  batches, for modulus only. End each pull at about 0.5 % strain, roughly a tenth of the way to yield, so the bars
  survive. Expect the two batches within a few percent of each other. Compare them with each other, not with
  December's numbers, because the bars have taken up more water since.
- [ ] **When the extensometer is back (about 01-05):** first read the certificate's as-found result. If it was in
  tolerance, W48's 1.66 GPa stands as the reference. Then pull the same bars on `v3`, and expect W51 back at 1.6-1.7
  GPa. If it stays at 1.1-1.2 GPa, the batch really is soft and lot 2026-11-B is the first suspect.
- [ ] Report W51's modulus from that `v3` re-test. Until `v3_noext` has been checked against `v3` on the same bars,
  its moduli can't be compared with your 1.6-1.7 GPa history.
- [ ] Record from now on: the test start time, when the bars go into the conditioning room, and, for each method,
  where strain at break comes from.

### Questions for the operator

- **Has `v3_noext` ever given the same modulus as `v3` on the same batch?** If yes, the strain source can't explain
  W51 and the resin lot moves to the lead. If no, or if the two have never been compared, the verdict stands.
- **Does the tester keep W48's raw curves from 12-02, crosshead travel included?** If yes, the first check above
  settles most of this without using a bar.

Limits: there is one good batch and one suspect batch, six bars each, and only summary results (no curves). Nothing
in the records compares the two strain sources on the same bars.

The run record has the full comparison with W48, a dated timeline, predictions for each check, the crosshead
calculation and what I checked: [`run_record.md`](run_record.md). The numbers come from
[`compare_batches.py`](compare_batches.py).
