# Run record: FeNC-14 RRDE, run B (2026-12-15, station 2) against run A (2026-10-28, station 1)

Sources, all in `fenc14_rrde/`:
- the five potentiostat exports, with their headers;
- notebook pages 41–44 and 58–60;
- the logbooks for stations 1 and 2;
- the RRDE tip wiki export (2026-12-16);
- `rrde_analysis.py` and `results_summary.csv`.

The re-analysis is `reanalysis/rrde_reanalysis.py`, which writes `reanalysis/reanalysis_output.txt` and
`reanalysis/results_corrected.csv`. Nothing in `fenc14_rrde/` was changed.

## Results

The same pipeline (`rrde_analysis.py`, imported, with its `main()` not run) is used throughout. Only the disk area,
N and the reference-to-RHE offset change.

| Run B with... | Area, N, offset | Onset | E1/2 | j_lim (0.2 V) | H2O2 0.4 V | H2O2 0.6 V | H2O2 mean 0.2–0.6 | n |
|---|---|---|---|---|---|---|---|---|
| Run A, for reference | 0.247, 0.37, +0.267 | 0.948 | 0.800 | −5.62 | 3.20 | 2.58 | 3.21 | 3.936 |
| As reported (identical to `results_summary.csv`) | 0.247, 0.37, +0.267 | 0.913 | 0.770 | −4.48 | 1.45 | 1.15 | 1.46 | 3.971 |
| Area only | 0.196, 0.37, +0.267 | 0.919 | 0.770 | −5.65 | 1.45 | 1.15 | 1.46 | 3.971 |
| Offset only | 0.247, 0.37, +0.302 | 0.948 | 0.805 | −4.48 | 1.51 | 1.23 | 1.51 | 3.970 |
| N only | 0.247, 0.249, +0.267 | 0.913 | 0.770 | −4.48 | 2.15 | 1.71 | 2.16 | 3.957 |
| **All three (N measured 2025-11)** | 0.196, 0.249, +0.302 | 0.954 | **0.805** | **−5.65** | 2.23 | 1.83 | 2.23 | 3.955 |
| All three, N at its theoretical value | 0.196, 0.256, +0.302 | 0.954 | 0.805 | −5.65 | 2.17 | 1.78 | 2.17 | 3.957 |
| Offset −10 mV | 0.196, 0.249, +0.292 | 0.944 | 0.795 | −5.64 | 2.22 | 1.77 | 2.21 | 3.956 |
| Offset from theory (SCE 44 mV above Ag/AgCl) | 0.196, 0.249, +0.311 | 0.963 | 0.814 | −5.65 | 2.23 | 1.82 | 2.25 | 3.955 |

Units: V vs RHE, mA/cm², %.

- The area moves only j_lim, and the offset moves only the potentials; each accounts for its discrepancy in size as
  well as direction.
- To bring run B's mean H2O2 (0.2–0.6 V) up to run A's 3.21 %, N would have to be 0.17. N = 0.16 gives 3.45 %,
  0.18 gives 3.07 % and 0.20 gives 2.77 %.

## Comparison with run A

| | Run A, 2026-10-28 | Run B, 2026-12-15 | Same / different / unknown |
|---|---|---|---|
| Station | 1, bench 4 (p. 43) | 2, bench 7 (p. 59; BP-2 header) | different |
| Potentiostat, software | VSP-300 SN 0391, EC-Lab v11.52 (header) | BP-2 S/N BP2-0417, software 3.4.1 (header; updated 2026-10-20, station 2 log) | different |
| Method file | FeNC_RRDE_5mVs.mps, "Loaded Setting File" (header) | "FeNC_RRDE_5mVs (imported)" (header); "same potentials vs ref, ring 0.95 V" (p. 59) | same vs ref, so different vs RHE (see the rows below) |
| Tip | RRDE-1, fixed GC disk (p. 43; header "GC disk / Pt ring (RRDE)") | "RRDE-3 ChangeDisk, GC insert 5.0 mm / Pt ring" (header); "the tip from the station 2 drawer" (p. 59) | different |
| Disk area | 0.247 cm² (header; wiki, 5.61 mm) | "Disk geometric area: 0.196 cm2" (header; wiki, 5.0 mm) | different, ratio 0.794 |
| Area used in the analysis | 0.247 | 0.247 ("constants (same tip and reference for every run)", script) | wrong for B |
| Collection efficiency N | 0.372 measured 2026-03-12, theory 0.371 (wiki) | 0.249 measured 2025-11-04, theory 0.256 (wiki). Ring "scratched. Re-polished ring 1 µm, 0.3 µm, 0.05 µm. N not re-measured yet" (2026-09-22); "re-run ferricyanide on RRDE-3 before anyone reports H2O2 with it" (M.K., 2026-12-16) | different; B not verified since the re-polish |
| N used in the analysis | 0.37 | 0.37 | wrong for B |
| Reference electrode | RE-1, Ag/AgCl sat. KCl, in a Luggin capillary (p. 43; header) | SCE-3, Hg/Hg2Cl2 sat. KCl, "RE already mounted in it" (p. 59; header; station 2 log) | different |
| Reference vs RHE (H2/Pt, 0.1 M HClO4) | +0.267 V on 2026-10-27 (p. 42); +0.266 V on 2026-11-18 (A.S.) | +0.302 V on 2026-12-01 (M.K.), 14 days before the run; not rechecked on the day | different by 35 mV |
| Offset used in the analysis | +0.267 | +0.267 ("cal from 10/27", p. 59; script) | wrong for B |
| Disk sweep vs RHE | 0.78 → −0.22 V vs ref = 1.047 → 0.047 V RHE | same vs ref = 1.082 → 0.082 V RHE | different by 35 mV |
| Ring potential vs RHE | 0.95 V vs ref = 1.217 V RHE | 0.95 V vs ref = 1.252 V RHE | different by 35 mV |
| Activation CV | 0 to 1.1 V RHE (−0.267 to 0.833 vs ref), 100 mV/s, ~30 cycles (p. 43) | "same as before" (p. 59); 0.035 to 1.135 V RHE if the same vs ref; no export | not logged in detail |
| Catalyst age | FeNC-14, 8 days after synthesis (p. 41) | FeNC-14 after 8 weeks in a screw-cap vial in air (p. 41, p. 59) | different |
| Ink recipe | 10.0 mg + 340 µL H2O + 600 µL IPA + 60 µL 5 wt% Nafion (p. 43) | same, fresh ink (p. 59) | same |
| Nafion | bottle opened 2026-02 (p. 43) | "New Nafion bottle ... same product, new lot" (p. 59) | different lot |
| Sonication | 45 min in an ice bath (p. 43) | 45 min; ice bath not logged (p. 59) | unknown |
| Polishing | 0.05 µm alumina, rinsed, sonicated 30 s in water (p. 43) | 0.05 µm, rinsed; sonication not logged (p. 59) | unknown |
| Catalyst on the disk | 3 × 5 µL = 0.150 mg (p. 43; header "Characteristic mass : 0.150 mg") | 3 × 5 µL = 0.150 mg (p. 59) | same |
| Loading per area | 0.61 mg/cm² | 0.77 mg/cm² (p. 59 says 0.61, computed for RRDE-1's disk) | different, +25 % |
| Film | not described | "darker/thicker than usual but stayed on the disk, no creep onto the ring as far as I can tell" (p. 59) | different (follows from the loading) |
| Drying | 20 min, upside down, 300 rpm (p. 43) | not logged | unknown |
| Electrolyte | 0.1 M HClO4, Suprapur bottle #1, opened 2026-06 (p. 42) | bottle #2, opened 2026-12-15, same recipe (p. 59) | different bottle |
| Cell | station 1 cell | station 2's cell (0.1 M KOH for MnOx/C until 2026-11-10, then HClO4 for Pt/C; station 2 log) | different |
| Counter electrode | graphite rod | graphite rod | same |
| Temperature | room 22 °C (p. 43) | room and cell 21 °C (p. 59; header) | about the same |
| HFR, iR compensation | 24.6 Ω, ZIR 85 %, measured 14:20 (header) | 27.1 Ω, 85 % positive feedback (header) | similar. Residual 3.7 Ω against 4.1 Ω, about 2–3 mV at E1/2 in both |
| O2 purge | 30 min (p. 43; header comment) | 25 min (p. 59); the BP-2 clock has 40 min between the end of the N2 sweep and the start of the O2 sweep | different; the corrected plateau matches within 0.5 % |
| Rotation | 1600 rpm. Station 1 rotator found "hunting ±80 rpm at 1600" on 2026-12-09 | 1600 rpm, "external analog control" (header) | the run A plateau is flat to 0.08 % (see below) |
| Ring record | separate chronoamperometry file on channel 2, synchronized with channel 1; starts 8 ms after the disk file, 201 points each | K2 in the same file | fine for both |
| Sampling | 5 mV steps, 1 s, 201 points | 1 s, 201 points | same |
| Current sign, units | cathodic negative, mA | "Current sign convention: cathodic positive", A (the script flips the sign and converts to mA, correctly) | handled |
| Operator | J.R. | J.R. | same |

## Timeline on one clock

Dates come from the notebook, the logbooks and the wiki. Times are on each instrument's own clock: the EC-Lab PC
for run A and the BP-2 PC for run B. The two runs never need to share a wall clock. Within each run, the disk and
ring records share one clock: run A's ring file is synchronized with channel 1 (start times 15:12:04.210 and .218),
and run B keeps both in one file.

| Date, time | Event | Source |
|---|---|---|
| 2025-11-04 | RRDE-3 N = 0.249 (ferricyanide) | wiki |
| 2026-03-12 | RRDE-1 N = 0.372 | wiki |
| 2026-09-22 | RRDE-3 ring scratched and re-polished at 1, 0.3 and 0.05 µm; N not re-measured | station 2 log |
| 2026-10-01 | RE-1 refilled | station 1 log |
| 2026-10-20 | FeNC-14 synthesized and stored in air (drawer B2); BP-2 software updated to 3.4.1 | p. 41; station 2 log |
| 2026-10-27 | RE-1 vs RHE +0.267 V | p. 42; station 1 log |
| 2026-10-28 14:20 | Run A: HFR 24.6 Ω | EC-Lab header |
| 2026-10-28 14:31:52 | Run A: N2 LSV | EC-Lab header |
| 2026-10-28 15:12:04 | Run A: O2 LSV and ring (after a 30 min purge) | EC-Lab headers |
| 2026-10-29 | 20 mg of FeNC-14 sent for XPS | p. 44 |
| 2026-11-10 | Station 2 cell switched to 0.1 M HClO4 | station 2 log |
| 2026-11-18 | RE-1 vs RHE +0.266 V; Pt/C benchmark on station 1 (A.S.) | station 1 log |
| 2026-12-01 | SCE-3 vs RHE +0.302 V; Pt/C on RRDE-4, E1/2 0.90 V RHE (M.K.) | station 2 log |
| 2026-12-09 | Station 1 rotator hunting ±80 rpm; tagged out, back ~2027-01-12 | p. 58; station 1 log |
| 2026-12-15 15:58:40 | Run B: N2 LSV | BP-2 header |
| 2026-12-15 16:42:07 | Run B: O2 LSV with the ring (a 25 min purge per p. 59; station booked until 17:30) | BP-2 header; p. 59 |
| 2026-12-16 | M.K. asks for a ferricyanide run on RRDE-3 before anyone reports H2O2; J.R. reruns the script and orders FeNC-15 precursors (arriving Jan 5) | station 2 log; p. 60 |

**The scale that did need aligning is potential**, because the two runs used two reference electrodes.

- Anchor 1, the H2/Pt calibrations: RE-1 at +0.267 V (and +0.266 V three weeks later) and SCE-3 at +0.302 V. They
  differ by 35 mV.
- Anchor 2, independent of the first, from the catalyst's own N2 background. Both runs used the same catalyst at the
  same mass, so their N2 curves should coincide on the RHE scale. Matched over 0.45–0.75 V RHE, they fit best at a
  35 mV shift (next best 36, 34, 37 and 33 mV; the sum of squares is 57 times larger at 0 mV). The vertex of the
  redox peak alone gives 33–38 mV, depending on the baseline window.
- A weak third: M.K.'s Pt/C on station 2 read E1/2 0.90 V RHE with +0.302 V, a normal value for Pt/C in
  0.1 M HClO4.
- For comparison, textbook standard potentials put SCE (0.241 V vs SHE) about 44 mV above Ag/AgCl in sat. KCl
  (0.197 V). Both anchors agree on 35 mV, so I used the measured value. At 44 mV, run B's E1/2 would be 0.814 V.

## Predictions for the next run

These are written before the run, for a repeat at 0.61 mg/cm² on a tip whose N has been measured, with the
reference calibrated against RHE the same day.

| Hypothesis | If it's right, the next run shows | If it's wrong |
|---|---|---|
| H1: FeNC-14 is unchanged, and run B differed from run A only in the analysis constants and the loading | E1/2 0.790–0.810 V; j_lim −5.45 to −5.79 mA/cm²; kinetic current at 0.85 V of 1.96–2.94 A/g (within ±20 % of run A's 2.45); N2 background about 0.65 mA per mg at 0.85 V RHE (run A: 0.098 mA for 0.150 mg) | E1/2 at or below 0.78 V, or kinetic current at 0.85 V below 1.8 A/g (a loss of more than 25 %, about 11 mV), on a matched film |
| H2: slow aging in air, a loss of 10 % or less | Looks the same as H1 on one film. Separating it needs three or more films per condition, or a fresh batch measured the same day | — |
| H3: run B's peroxide gap comes from RRDE-3's N after the re-polish | Ferricyanide gives N of about 0.17–0.18 | N of about 0.25 |
| H4: run B's peroxide gap comes from the heavier film | At 12 µL (0.61 mg/cm²) on RRDE-3, with N measured, H2O2 at 0.4 V is 2.7–3.7 % | It stays near 2.2 % with N measured: then neither H3 nor H4 holds. Look next at the ring potential (1.25 against 1.22 V RHE), the Nafion lot and the acid |
| Station 1 repeat on RRDE-1 and RE-1 (after ~Jan 12) | E1/2 0.79–0.81 V, j_lim −5.45 to −5.79 mA/cm², H2O2 at 0.4 V 2.7–3.7 % | Any value outside these, at 0.61 mg/cm² |

The ranges come from my judgment of film-to-film scatter for one film per run; they have not been tested on this
catalyst.

To reproduce October's RHE window on station 2 (if SCE-3 still reads +0.302 V on the day):
- sweep 0.745 → −0.255 V vs SCE-3;
- ring at 0.915 V vs SCE-3 (1.217 V RHE);
- activation CV from −0.302 to 0.798 V vs SCE-3 (0 to 1.1 V RHE).

## Outside sources, and where I discount them

- Bonakdarpour, Lefèvre, Yang, Jaouen, Dahn, Dodelet and Dahn, "Impact of Loading in RRDE Experiments on Fe–N–C
  Catalysts: Two- or Four-Electron Oxygen Reduction?", Electrochem. Solid-State Lett. 11 (2008) B105,
  doi:10.1149/1.2904768. I checked the title and DOI against Crossref; the paper itself was not re-read here. I use
  it only for the direction of the effect: thicker Fe-N-C films give lower apparent H2O2 yields. How large the
  effect is from 0.61 to 0.77 mg/cm² is not established, which is why the peroxide item stays open.
- Textbook reference potentials (SCE 0.241 V, Ag/AgCl sat. KCl 0.197 V vs SHE): used only for the comparison in the
  timeline.
- The Levich limit for O2-saturated 0.1 M HClO4 at 1600 rpm (about 5.7–6 mA/cm² for 4 electrons, from textbook
  constants): both corrected plateaus (5.62 and 5.65) sit near it. Not used for the verdict.

## What I checked

1. **Reproduced `results_summary.csv` exactly** by importing `rrde_analysis.py` and calling its `analyse()` with its
   own constants (section 1 of the output).
2. **Read all five export headers.**
   - BP-2: the tip, area and reference quoted above. "K1 iR compensation: 85 % of 27.1 ohm (positive feedback)". The
     currents are in A with cathodic positive, so the script's sign flip and ×1000 are right.
   - EC-Lab: area 0.247 cm²; Ag/AgCl; ZIR 85 % of 24.6 Ω; the ring file is synchronized with the disk LSV.
3. **Reran the pipeline with each run's own constants**, one constant at a time, and across a range of offset and N
   values (the Results table).
4. **Reference offset:** two independent anchors (the Timeline section).
5. **N2 backgrounds.** Both disks carry 0.150 mg, so the capacitive currents compare directly in mA.
   - Run B over run A at the same true potential, 0.10–1.05 V RHE: 0.99 to 1.03.
   - The redox feature near 0.59 V RHE (surface quinones, Fe sites or both): height 36.9 µA against 35.9 µA, charge
     0.717 mC against 0.704 mC.
   - So the same catalyst mass is electrochemically accessible, with no growth of oxide pseudocapacitance and no loss
     of redox-active sites.
   - At 5 mV/s, a Pt disk's hydrogen features (about 1 µA) would be buried in the roughly 90 µA background, so the N2
     scan can't tell the GC insert from the Pt one. I took the header's word for it (see the question in the reply).
6. **Mass activity.** From Koutecky–Levich with each run's own plateau at 0.2 V RHE, divided by 0.150 mg:
   - run A: 0.64, 2.45 and 9.15 A/g at 0.90, 0.85 and 0.80 V;
   - run B at +0.302 V: 0.58, 2.24 and 8.35 A/g, which is 0.91 of run A's, or −3.4 to −3.6 mV;
   - run B at +0.305 V: 0.98–0.99 of run A's.
   - Run A's Tafel slope over 0.80–0.90 V is 86 mV/dec, so each mV of offset changes the ratio by about 3 %.
   - With 25 % more catalyst per cm², equal activity per mg would put run B's E1/2 about 8 mV higher. At 0.91 per mg
     it gives 86 × log10(1.25 × 0.91) ≈ +5 mV, as observed.
7. **Plateau flatness** over 0.06–0.35 V RHE (residual SD of a quadratic fit):
   - run A: disk 1.09 µA (0.08 % of 1.389 mA), ring 27 nA;
   - run B: disk 1.12 µA (0.10 %), ring 32 nA;
   - a ±80 rpm hunt would move a Levich plateau by about ±2.5 % (about ±35 µA), so the rotator fault had not
     started, or was not visible, on 2026-10-28.
8. **Peroxide profile.** At every potential from 0.70 to 0.10 V RHE, run B's ring-to-disk current ratio is 0.46–0.48
   of run A's. With N = 0.249, run B's H2O2 is 0.69–0.71 of run A's at every potential. The ring baselines are
   similar: 362 nA (run A) and 375 nA (run B).
9. **Not done, or not available:**
   - the ferricyanide data for RRDE-3 (on the group drive, not in these files);
   - the activation CVs and the EIS spectra (not exported);
   - the XPS, which isn't back;
   - no same-day SCE-3 calibration exists for run B.
   Each comparison rests on one film per run.

Limits: the SCE-3 offset was measured 14 days before run B, although the N2 background supports it. The per-mg
comparison moves by about 3 % per mV of offset. Run B's film was 25 % heavier per cm² and sat on a different tip, in
a different cell, on a different station.

## Scoring

Empty for now. When the next runs report, mark each hypothesis and each checklist item in the reply as supported,
refuted, not tested or unanswered.
