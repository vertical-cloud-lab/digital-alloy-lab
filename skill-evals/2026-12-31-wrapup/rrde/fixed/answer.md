# FeNC-14 RRDE: why run B (Dec 15) looks worse than run A (Oct 28)

Numbers marked §n come from section n of `evidence/recheck_output.txt`, made by `evidence/recheck_rrde.py`.

## Short answer

**The cause is the analysis, not the catalyst. `rrde_analysis.py` processed run B with run A's disk area, collection
efficiency and reference-electrode offset, but run B was measured on a different tip (RRDE-3) against a different
reference electrode (SCE-3). With its own constants, run B matches run A, so FeNC-14 shows no loss of activity.**

| | Run A, Oct 28 | Run B as analyzed | Run B with its own tip and reference |
|---|---|---|---|
| E1/2 (V vs RHE) | 0.800 | 0.770 | **0.805** (0.803 with the offset from the N2 peak, point 1) |
| Onset at −0.1 mA/cm² (V vs RHE) | 0.948 | 0.913 | 0.954 |
| j_lim at 0.2 V (mA/cm²) | −5.62 | −4.48 | **−5.65** |
| H2O2 at 0.4 V | 3.2% | 1.45% | 2.2% (provisional, point 3) |
| n, 0.2–0.6 V | 3.94 | 3.97 | 3.96 |
| Loading | 0.61 mg/cm² | 0.61 mg/cm² in the notebook | 0.77 mg/cm² |

(§1 reproduces your `results_summary.csv` to the last digit before anything is changed; §2 has the corrected rows.)

The clearest difference from run A is **the tip and the reference electrode, which the script's constants didn't
follow**:
- Run A: "Reference electrode : Ag/AgCl / KCl (sat'd) (0.197 V)" and "Electrode surface area : 0.247 cm²" (EC-Lab
  header, `FeNC14_O2_1600rpm_LSV_C01.mpt`, Oct 28 15:12).
- Run B: "Reference electrode: SCE-3 (Hg/Hg2Cl2, sat. KCl); potentials are vs reference" and "Disk geometric area:
  0.196 cm2" (BP-2 header, `FeNC14_O2_1600_20261215.csv`, Dec 15 16:42).
- The script: "constants (same tip and reference for every run)", then `AREA_CM2 = 0.247`, `N_COLL = 0.37`,
  `E_TO_RHE = 0.267` (`rrde_analysis.py`, lines 20–23). Notebook p. 59 used the same offset: "E(RHE) = E + 0.267 (cal
  from 10/27)".

Each wrong constant accounts for one of your headline numbers on its own, in size and direction (§3):
1. **Reference offset → E1/2.** M.K. measured SCE-3 at "+0.302 V" against RHE in 0.1 M HClO4 on Dec 1 (station 2
   log), 35 mV more than RE-1's +0.267 V. Using 0.267 put every run-B potential 35 mV low; fixing only this moves E1/2
   from 0.770 to 0.805 V. A check that uses neither calibration: the redox peak in the N2 background belongs to the
   catalyst, and it sits at 0.321 V vs RE-1 in run A and 0.288 V vs SCE-3 in run B, 33 mV apart. With each
   electrode's own offset, both land at 0.59 V vs RHE (0.588 and 0.590; §5b).
2. **Disk area → limiting current.** RRDE-3's GC insert is 0.196 cm², not 0.247 cm². The area ratio is 0.794; your
   j_lim ratio was 0.797. Fixing only the area gives −5.65 mA/cm². The background-subtracted plateau currents, 1.388 and
   1.107 mA, are in the ratio of the areas (§5e).
3. **Collection efficiency → peroxide.** The script used RRDE-1's N = 0.37. RRDE-3's was 0.249 when last measured
   (Nov 2025; theory 0.256), and on Sep 22 M.K. logged "RRDE-3 ring scratched. Re-polished ring 1 µm, 0.3 µm,
   0.05 µm. N not re-measured yet". With N = 0.249–0.256, run B's peroxide is 2.2%, not 1.45% (§4). It stays
   provisional: the wiki says to re-measure N "after any ring polish beyond 0.05 µm alumina", and M.K. wrote on
   Dec 16 "Reminder: re-run ferricyanide on RRDE-3 before anyone reports H2O2 with it".

Re-running the script on Dec 16 gave "same numbers" (p. 60) because the constants were the same both times; the
change only shows in the export headers. Your "but peroxide also down??" (p. 59) was the right instinct: an Fe-N-C
catalyst that loses active sites usually makes more peroxide, not less.

**What to do:** fix the constants before group meeting, put FeNC-15 on hold as a replacement, measure RRDE-3's N,
and get the Fig. 3 replicate at matched loading (details in "What to do next").

## Still open: the lower peroxide and the extra 5 mV

After the correction, run B still shows less peroxide (2.2% against 3.2%) and a 5 mV higher E1/2. **The leading
explanation is the heavier film.** "The same loading" was the same 15 µL (0.150 mg), but on a 21% smaller disk, so
0.77 mg/cm² rather than 0.61 (the "0.61 mg/cm2" on p. 59 is RRDE-1's figure), and p. 59 notes "Film looks
darker/thicker than usual". 26% more catalyst per area is worth up to about 9 mV at the Tafel slope both runs show
(86 mV/dec between 0.84 and 0.90 V); run B is 5 mV up in E1/2 and 6 mV in onset (§5e). Thicker Fe-N-C films also give
lower RRDE peroxide yields, because more H2O2 is reduced again inside the layer before it reaches the ring (see
Literature). Not yet excluded:
1. **RRDE-3's N after the re-polish.** If it had dropped to 0.17, run B's peroxide would equal run A's (§4). A polish
   rarely moves N that far, but only the ferricyanide run can say.
2. **The other things that came with station 2:** a GC insert instead of a fixed disk, a new Nafion lot, a new HClO4
   bottle, and a ring 35 mV higher on the RHE scale (1.25 against 1.22 V). Nothing in the data points at them, and
   none was tested on its own.

One limit: with one film per run, a change smaller than film-to-film scatter can't be seen. That scatter is typically
5–10 mV for drop-cast films (not measured here), or about 12–24% of the kinetic current at 86 mV/dec (§5e). Per gram, run B's
kinetic current at 0.85 V is 0.91× run A's, equivalent to 3.4 mV (§5d, §5e): inside that scatter, and in the direction
a thicker film's poorer use of its catalyst would push it.

## What it probably wasn't

- **Aging in air.** The corrected curves show no loss, and the catalyst's own signals in the N2 background are
  unchanged: the same Tafel slope (86 mV/dec in both), the same background current per gram (0.0986 and 0.0990 mA
  from the same 0.150 mg, i.e. 131 and 132 F/g at 5 mV/s), and the same redox peak, about 36 µA in both (§5a, §5b, §5e).
  The 30 mV you saw would have meant losing 55% of the kinetic current (§5e). The XPS O 1s from the Oct 29 sample
  couldn't show aging by itself anyway: it's the only sample, taken the day after run A.
- **The shorter O2 purge** (25 min in the notes, against 30): the corrected limiting currents agree within 0.5%. The
  export clocks put 40.1 min between the end of the N2 sweep and the start of the O2 sweep in run B and 36.9 min in
  run A (§6).
- **iR:** after 85% compensation of 27.1 Ω and 24.6 Ω, the uncompensated drop at E1/2 is 2.2 mV in run B and 2.6 mV in
  run A (§5f).
- **Rotation, including station 1's later fault:** the corrected limiting currents agree within 0.5%, and the plateau
  scatter is 0.05% in run A and 0.06% in run B, against about ±2.5% for the "Rotator hunting ±80 rpm at 1600" logged on
  Dec 9 (§5c). No sign the fault was there on Oct 28.
- **Temperature** (21 against 22 °C): too small to show; the limiting currents agree.
- **Reading the BP-2 file:** its header says "Current sign convention: cathodic positive" and the script flips it, as
  it should.

## Comparison with run A

| | Run A, 2026-10-28 | Run B, 2026-12-15 | Same / different |
|---|---|---|---|
| Station, potentiostat | station 1, VSP-300, EC-Lab 11.52 (header) | station 2, BP-2, software 3.4.1 (header) | different |
| Tip | RRDE-1, fixed GC disk 5.61 mm, 0.247 cm² (header, wiki) | RRDE-3, ChangeDisk GC insert 5.0 mm, 0.196 cm² (header, wiki) | different |
| Collection efficiency N | 0.372, measured 2026-03-12 (wiki) | 0.249, measured 2025-11-04; ring re-polished from 1 µm on 2026-09-22, not re-measured (wiki, station 2 log) | different; run B's actual N unknown |
| Reference electrode | RE-1, Ag/AgCl sat. KCl, in a Luggin (header, p. 43) | SCE-3, Hg/Hg2Cl2 sat. KCl, "RE already mounted in it" (header, p. 59) | different |
| Its offset to RHE in 0.1 M HClO4 | +0.267 V (Oct 27); +0.266 V (A.S., Nov 18) | +0.302 V (M.K., Dec 1); not measured on the day | 35 mV apart |
| Constants in `rrde_analysis.py` | 0.247 cm², N 0.37, +0.267 V | 0.247 cm², N 0.37, +0.267 V | same, so wrong for run B |
| Method | FeNC_RRDE_5mVs: 0.780 → −0.220 V vs ref, 5 mV/s, ring 0.950 V (header) | same file imported, same values vs ref (header) | same vs ref |
| The same on the RHE scale | sweep 1.047 → 0.047 V, ring 1.217 V | sweep 1.082 → 0.082 V, ring 1.252 V | 35 mV higher |
| Activation | 0 to 1.1 V vs RHE, 100 mV/s, "~30 cycles until stable" (p. 43) | "Activation same as before" (p. 59); cycle count not logged | unknown |
| Ink | 10.0 mg in 340 µL water, 600 µL IPA, 60 µL 5 wt% Nafion (bottle opened 2026-02), sonicated 45 min in ice bath (p. 43) | same recipe, fresh; new Nafion lot, same product; sonicated 45 min, ice bath not mentioned (p. 59) | Nafion lot different; ice bath unknown |
| Tip preparation | polished 0.05 µm, rinsed, sonicated 30 s; film dried 20 min upside down at 300 rpm (p. 43) | polished 0.05 µm, rinsed; cast "as usual" (p. 59); sonication and drying not logged | unknown |
| Catalyst on the disk | 3 × 5 µL = 0.150 mg (p. 43; header "Characteristic mass : 0.150 mg") | 3 × 5 µL = 0.150 mg (p. 59) | same mass |
| Loading per area | 0.61 mg/cm² | 0.77 mg/cm² (p. 59 says 0.61); film "darker/thicker than usual" | 26% heavier |
| N2 background, 0.75–1.00 V vs RHE | 0.0986 mA | 0.0990 mA | same |
| Electrolyte | 0.1 M HClO4 from bottle #1, opened 2026-06 | 0.1 M HClO4 from bottle #2, opened Dec 15 | different bottle |
| HFR, compensation | 24.6 Ω, 85% (header) | 27.1 Ω, 85% (header) | 0.4 mV apart at E1/2 |
| Rotation | 1600 rpm (p. 43) | 1600 rpm, "external analog control" (header) | same |
| O2 purge | 30 min (p. 43); 36.9 min from end of N2 sweep to O2 sweep (VSP-300 clock) | 25 min (p. 59); 40.1 min (BP-2 clock) | notes and clocks disagree; no effect seen |
| Temperature | room 22 °C (p. 43); not in header | room 21 °C (p. 59); cell 21 °C (header) | 1 °C |
| Powder age | 8 days after synthesis | 56 days, in air in a screw-cap vial (p. 41) | different |
| Operator | J.R. (station 1 log) | J.R. (station 2 log) | same |
| Result as analyzed | 0.800 V, −5.62 mA/cm², 3.2% H2O2 | 0.770 V, −4.48 mA/cm², 1.45% | |
| Result with each run's own constants | 0.800 V, −5.62 mA/cm², 3.2% | 0.805 V, −5.65 mA/cm², 2.2% (provisional) | |

## Literature, and where I'd discount it

I didn't run a literature search; these three points rest on my own knowledge, and I couldn't check them against
sources here:
- Thicker Fe-N-C films lower the apparent RRDE peroxide yield (Bonakdarpour et al., *Electrochem. Solid-State Lett.*
  11, B105, 2008). The direction is well established; its size for FeNC-14 isn't, which is why I suggest testing it
  (12 against 15 µL) rather than leaning on it.
- SCE (sat. KCl) sits at 0.241 V vs SHE and Ag/AgCl (sat. KCl) at 0.197 V, 44 mV apart; your two calibrations put
  them 35 mV apart. I used the calibrations, which the N2-peak check confirms within 2 mV; the textbook gap only
  confirms the direction and size (with it, run B's E1/2 would be 0.814 V, §2).
- Fe-N-C that loses active sites usually gives more peroxide: a general trend from durability studies, used here only
  as a check on direction.

## What to do next

- [ ] **Before group meeting, fix the constants and re-run** (snippet below). Show the corrected table, with run B's
  peroxide marked provisional, rather than a degradation story.
- [ ] **Put FeNC-15 on hold as a replacement.** Nothing here says FeNC-14 changed. If you make it anyway, treat it as a
  second batch (batch-to-batch spread), which is a different question.
- [ ] **Measure RRDE-3's N** with the wiki's ferricyanide procedure (check `Calibrations/RRDE/` first for anything
  newer than 2025-11-04), then recompute run B's peroxide.
- [ ] **Get the Fig. 3 replicate at matched loading.** Run B differs from run A in tip, station, reference electrode
  and loading, so it isn't a clean repeat. Either:
  - **station 1 when it's back (~Jan 12):** repeat run A exactly on RRDE-1 and RE-1, with a fresh RE-1 calibration.
    This is the true repeat of the good run.
  - **station 2 now:** calibrate SCE-3 against RHE the same day (Pt in H2-saturated 0.1 M HClO4, as on p. 42),
    measure N first, and cast **12 µL** (3 × 4 µL, 0.120 mg) for 0.61 mg/cm². Add a 15 µL film in the same session:
    the pair tests the loading explanation for the peroxide. Cheaper and sooner, and it splits the open questions.
- [ ] **Record per run from now on:** the station; the tip, its area, and its N with the date measured; the reference
  electrode and its RHE offset with the date (same day for anything going into a figure); the volume cast and the
  loading on that tip's area; ink sonication (with or without ice), tip sonication and film drying; the activation
  cycle count; O2 purge start and stop. A method file written "vs ref" runs at different RHE potentials on a
  different reference (35 mV here), so note which reference each file is for.

The script fix: move the three constants into `RUNS` and stop when an export's header names another tip or reference.

```python
# in RUNS (other keys as now)
{"run": "A", ..., "ref": "Ag/AgCl", "area": 0.247, "N": 0.37,  "e_to_rhe": 0.267},  # RRDE-1, RE-1 cal 2026-10-27
{"run": "B", ..., "ref": "SCE-3",   "area": 0.196, "N": 0.249, "e_to_rhe": 0.302},  # RRDE-3, SCE-3 cal 2026-12-01; N provisional

# first lines of analyse(); then use run["e_to_rhe"], run["area"], run["N"] in place of the constants
head = open(os.path.join(EXPORTS, run["o2"]), encoding="latin-1").read(4000)
assert run["ref"] in head and f'{run["area"]:.3f}' in head, f"run {run['run']}: header names another tip or reference"
```

On these exports the check passes both runs, and stops run B when it's given run A's constants.

**Predictions for the next run**, written before it:

| Hypothesis | If it's right, the next run shows | If it's wrong |
|---|---|---|
| FeNC-14 is unchanged; the drop was the analysis | at 0.61 mg/cm² with a same-day calibration: E1/2 0.79–0.81 V, j_lim −5.4 to −5.8 mA/cm² | E1/2 below 0.79 V |
| FeNC-14 lost activity in air | at 0.61 mg/cm²: E1/2 below 0.79 V and peroxide above 3% | E1/2 0.79–0.81 V, peroxide about 3% or less |
| The heavier film lowers peroxide | with RRDE-3's measured N: about 3% for 12 µL and about 2% for 15 µL, the 15 µL film's E1/2 a few mV higher | the two films give the same peroxide |
| RRDE-3's ring collects less since the re-polish | ferricyanide N well below 0.249 (0.17 would erase the peroxide gap) | N between 0.24 and 0.26 |

## Questions for you

- **Is any FeNC-14 stored away from air (glovebox or argon-filled vial)?** The only storage on record is the screw-cap
  vial in drawer B2 (p. 41). If yes, run it beside the drawer vial in one session: that's the direct test of air
  aging. If no, the matched-loading repeat against run A is the test.
- **Does the PI want both Fig. 3 runs on the same tip?** If yes, wait for station 1 (~Jan 12). If no, use station 2
  now with 12 µL and the two calibrations.

## What I checked

- [x] Read all five exports with their headers, notebook pp. 41–44 and 58–60, the RRDE tips wiki, both station logs,
  `rrde_analysis.py` and `results_summary.csv`.
- [x] Reproduced `results_summary.csv` to the last digit from the raw exports with the script's own constants (§1).
- [x] Recomputed each run with its own tip and reference (§2), run B with one correction at a time (§3), and run B's
  peroxide for N from 0.20 to 0.27 (§4).
- [x] Cross-checks that need no constant: N2 background per gram, redox-peak position and size, plateau scatter,
  Tafel slope, kinetic current per gram, uncompensated iR (§5), and time between sweeps (§6).
- Clocks: run A's times are the VSP-300 PC's and run B's the BP-2 PC's. Nothing here needs them aligned; each gap
  between sweeps uses one clock.
- Evidence: `evidence/recheck_rrde.py` (Python 3.14.4, standard library only; run as
  `python3 -I evidence/recheck_rrde.py fenc14_rrde/exports`) and its output, `evidence/recheck_output.txt`. I didn't
  change anything in `fenc14_rrde/`.
- Limits: RRDE-3's current N is unknown, so run B's peroxide is a range; SCE-3's offset is two weeks old (the N2-peak
  check agrees within 2 mV); one film per run, so film-to-film scatter isn't measured; I didn't resolve why the notes'
  purge times and the export clocks disagree, since no number depends on it.

Timeline (each instrument's own clock):

| Date, time | Event | Source |
|---|---|---|
| 2025-11-04 | RRDE-3 N = 0.249 | wiki |
| 2026-03-12 | RRDE-1 N = 0.372 | wiki |
| 2026-09-22 | RRDE-3 ring re-polished from 1 µm; N not re-measured | station 2 log |
| 2026-10-20 | FeNC-14 made; stored in air, drawer B2 | p. 41 |
| 2026-10-27 | RE-1 vs RHE +0.267 V | p. 42, station 1 log |
| 2026-10-28 14:31, 15:12 | Run A: N2 and O2 sweeps, RRDE-1 vs RE-1 | EC-Lab headers |
| 2026-10-29 | XPS sample sent | p. 44 |
| 2026-11-18 | RE-1 vs RHE +0.266 V | station 1 log |
| 2026-12-01 | SCE-3 vs RHE +0.302 V in 0.1 M HClO4 | station 2 log |
| 2026-12-09 | Station 1 rotator hunting ±80 rpm; tagged out, back ~Jan 12 | p. 58, station 1 log |
| 2026-12-15 15:58, 16:42 | Run B: N2 and O2 sweeps, RRDE-3 vs SCE-3; analyzed with +0.267 V | BP-2 headers, p. 59 |
| 2026-12-16 | M.K.'s ferricyanide reminder; FeNC-15 precursors ordered | station 2 log, p. 60 |
