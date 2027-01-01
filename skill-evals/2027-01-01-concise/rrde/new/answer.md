# FeNC-14 RRDE: the December repeat against October

**FeNC-14 didn't lose activity. The December run (run B) was analyzed with station 1's constants.** Run B ran on
station 2, which has a smaller tip (RRDE-3: 0.196 cm², N ≈ 0.25) and a different reference electrode (SCE-3,
+0.302 V vs RHE). But `rrde_analysis.py` applies RRDE-1's area (0.247 cm²) and N (0.37) and RE-1's offset
(+0.267 V) to every run. With run B's own three constants and nothing else changed, your script gives
**E1/2 = 0.805 V and j_lim = −5.65 mA/cm²**, against 0.800 V and −5.62 mA/cm² in October.

| | Run A, Oct 28 | Run B as reported | Run B, its own constants |
|---|---|---|---|
| Tip: area, N | RRDE-1: 0.247 cm², 0.37 | RRDE-1's values | RRDE-3: 0.196 cm², 0.249* |
| Reference: offset to RHE | RE-1: +0.267 V | RE-1's value | SCE-3: +0.302 V |
| Loading (0.150 mg on the disk) | 0.61 mg/cm² | | 0.77 mg/cm² |
| Onset (−0.1 mA/cm²) | 0.948 V | 0.913 V | 0.954 V |
| E1/2 | 0.800 V | 0.770 V | **0.805 V** |
| j_lim at 0.2 V | −5.62 mA/cm² | −4.48 mA/cm² | **−5.65 mA/cm²** |
| H2O2 at 0.4 V | 3.2 % | 1.45 % | 2.2 %* |
| n, 0.2–0.6 V | 3.94 | 3.97 | 3.96* |

\*Provisional: RRDE-3's N was measured before its ring was re-polished.

### Why
- **The 30 mV is the reference electrode.** Run B's export header reads "Reference electrode: SCE-3 (Hg/Hg2Cl2,
  sat. KCl); potentials are vs reference". M.K. measured SCE-3 at +0.302 V vs RHE in 0.1 M HClO4 on Dec 1 (station
  2 log). Page 59 used RE-1's "E(RHE) = E + 0.267 (cal from 10/27)" instead, so run B read 35 mV low. The catalyst
  confirms the shift independently: the two days' N2 backgrounds line up best at a 35 mV shift.
- **The 20 % is the disk area.** The same header reads "Disk geometric area: 0.196 cm2". The area ratio 0.196/0.247
  is 0.794, and your j_lim ratio is 0.797. A limiting current measures O2 transport, not activity. With n still ≈ 4,
  a real 20 % drop would have needed 20 % less O2 reaching each cm².
- **Most of the peroxide drop is N.** RRDE-3's N is 0.249 (measured Nov 2025), not 0.37. That alone takes H2O2 at
  0.4 V from 1.45 % to about 2.2 %.

### Still open, and what it wasn't
- **The peroxide (2.2 % against 3.2 %) can't be compared yet.** RRDE-3's ring was re-polished from 1 µm alumina on
  Sep 22 ("N not re-measured yet"), and on Dec 16 M.K. wrote "re-run ferricyanide on RRDE-3 before anyone reports
  H2O2 with it". The same 15 µL on the smaller disk also made the film 25 % heavier per cm² (0.77 mg/cm², not the
  0.61 on page 59, hence "darker/thicker"), and thicker Fe-N-C films show less peroxide. Run B's ring-to-disk ratio
  is a flat 0.47 of October's from 0.7 to 0.1 V: a scale factor, not new chemistry. N would have to be 0.17 to close
  the gap.
- **Not degradation.** Both disks carried 0.150 mg, so currents per mg compare directly. Per mg, run B's kinetic
  current at 0.80–0.90 V is 91 % of run A's. That is worth 3.5 mV at the 86 mV/dec Tafel slope, and each mV of
  uncertainty in SCE-3's offset moves it by about 3 points. Run B's E1/2 is 5 mV higher, about what 25 % more
  catalyst per cm² gives. One film per run can't exclude a loss of about 10 %, but it does exclude 30 mV and 20 %.
- **Not surface oxidation.** Run B's N2 background is within 1–3 % of October's at every potential. The redox peak
  near 0.59 V RHE holds the same charge (0.70 mC against 0.72 mC). An oxidized surface would be expected to grow
  both.
- **Not the shorter purge, the new Nafion lot or the new acid:** with the right constants, nothing is left for them
  to explain. **The October run is sound too.** The station 1 rotator fault found Dec 9 (±80 rpm) would make a
  plateau wobble by about ±2.5 %. Run A's plateau is flat to 0.08 %.

### Next
- [ ] Don't remake FeNC-14 on this evidence. FeNC-15 is worth making only if the PI wants a second batch for
  batch-to-batch reproducibility.
- [ ] For group meeting, show the right-hand column (`reanalysis/results_corrected.csv`) and mark run B's peroxide
  as provisional.
- [ ] In `rrde_analysis.py`, move `AREA_CM2`, `N_COLL` and `E_TO_RHE` into each `RUNS` entry. The BP-2 header
  already records each file's tip, area and reference.
- [ ] For the Fig. 3 repeat, the cleanest option is run A again on station 1 when it's back (~Jan 12), with an RHE
  calibration the same day. To use station 2 instead:
  - run the ferricyanide calibration on RRDE-3 first;
  - check SCE-3 against RHE on the day;
  - drop-cast 12 µL of ink (3 × 4 µL, which gives 0.61 mg/cm² on 0.196 cm²);
  - lower every potential in the method by 0.035 V, so the sweep and the ring (1.22 V RHE) sit where they did in
    October. Imported unchanged, the method ran 35 mV higher on the RHE scale.
- [ ] The XPS can't settle aging by itself. That sample left on Oct 29, so it gives one spectrum, not a pair of aged
  and fresh spectra to compare.
- [ ] From now on, record for every run: the tip ID, area and N (with the date N was measured), the reference
  electrode's ID and its RHE offset (measured that day), the drop volume and the loading for that disk.

### Question
- **Was it the glassy-carbon insert (RRDE-3)?** The header says "RRDE-3 ChangeDisk, GC insert 5.0 mm". Page 59 says
  only "the tip from the station 2 drawer", and that drawer also holds RRDE-4, the Pt insert. If it was RRDE-3, the
  peroxide waits for its ferricyanide calibration. If it was RRDE-4 (N 0.251, ring not re-polished), the peroxide
  can be computed now, but on a Pt disk it isn't comparable with October's glassy carbon.

Run record (full comparison of the two runs, timeline, predictions, what I checked): `run_record.md`. Script and
output: `reanalysis/`.
