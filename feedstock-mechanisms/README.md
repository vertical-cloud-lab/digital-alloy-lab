# Feedstock mechanisms: what atomized droplets capture and select, across compositions

## Who asked for this evidence, and why

Jacob Marx, the Army Research Office (ARO) program manager for Synthesis and Processing of Materials (ARL-BAA-0013),
told Sterling on Oct 6, 2026 what his program funds: mechanisms, and maps that hold across a range of compositions,
with AM or the atomizer as "the tool in the pathway, but not the end-all, be-all". A study of one process, or of one
material system, is not what he funds ("so much broader than just a single material system"). On Dec 15 he declined
the lab's STIR white paper and asked for other ideas. The four-idea research menu that answers him rests on the figures
below. His feedback, the menu and the pitches are in [`funding/aro-jacob-marx/`](../funding/aro-jacob-marx/README.md).

Which of figure E's gaps each idea needs closed first, cheapest first (rows of the
[next-experiment list](#next-experiments-fastest-first)):

| Menu idea | Figure E gaps to close first |
|---|---|
| 1. What the frozen state passes on (ECP) | NAB phases, literature only so far: XRD of the three sieve cuts (row 2). Bulk composition: ICP-OES of the NAB lot, whose EDS Al spans the whole specification, and of 4047, which has none (row 2b). Composition by sieve class, a gap in every lot (row 3). Then cross-sections and EBSD (row 5), and the same steps for 4047 and 6063 after the Al restart |
| 2. The fate of the powder's skin (SI) | Chamber O₂ during the pour, read only before it for 4047: log at 1 Hz on every run (row 1). Powder oxygen, a gap in every lot: inert gas fusion by sieve class (row 4). Oxide thickness by size class, simulation only: XPS depth profiles (row 7). Then parts from the lab's own powder, a gap in every lot |
| 3. A field that counts atoms in a nucleus (SI) | None of figure E's: it has no Cu–Co or Cu–Fe powder. The idea needs those powders, their supersaturation checked by XRD as in row 2, and access to the 9 T press |
| 4. Impurity-tolerant feedstock (STIR) | Yield of the Al lots, never weighed (row 1). Bulk composition of 4047 (none) and 6063 (unquantified EDS), which sets their iron baseline: ICP-OES (row 2b). Composition by sieve class and phases of the Al cuts, after the restart (rows 3 and 5) |

## Overview

Preliminary evidence for [issue 456](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/456). The
question is what a freezing droplet in the lab's ultrasonic atomizer (an AMAZEMET rePOWDER) captures and selects,
as a function of its size and composition, and how that would carry into a part. Everything here is analysis of
data the lab already has, plus open-source simulation and literature. No hardware was run and no one was
contacted. Every panel says whether it shows a **measurement**, a **simulation** or a **literature** value.
Wherever the data are thin, the figures show the gap.

**In one paragraph.** On the lab's first powder lots, made without a parameter study, satellite capture rises
steeply with particle size in the nickel-aluminum bronze (NAB) and in 6063, but not in near-eutectic 4047
(figure A). The droplet model puts NAB's particles at 4×10⁴–1×10⁵ K/s by number (D10–D90, 35–72 µm), and even the
coarse end by mass (volume D90, 208 µm) at about 5×10³ K/s. All of that is above the ~10³ K/s at which NAB keeps β′
martensite instead of forming the α + κ that equilibrium CALPHAD predicts (figure B). So the powder
should not be the alloy that equilibrium predicts, and the 4047 sizes sit in a published transition from cellular to
eutectic solidification. The two oxygen sources, a native film and in-flight pickup, scale differently with size,
and in two of the four runs where chamber O₂ was also read during the pour, it rose 7–10× (figure C). The first NAB run put 91 % of its
charge below 250 µm, and 89 % of its particles have b/l ≥ 0.9, against 82 % for published ultrasonic and 43 % for
gas-atomized CuAl9.5Fe (figure D). What is missing is just as clear (figure E). No lot has a measured phase, oxygen
content or composition by size class, and no part has been printed from the lab's own powder. Composition matters
as much as size: within C63000's own specification, the Scheil α fraction runs from 0 to 0.3, mostly with Al
(figure S1), and the lot's EDS Al of 9.2 ± 2.4 wt % spans the whole window. Edison's precedent
checks found no study that maps phase selection or the oxide skin against size across alloy families in
ultrasonic powder.

## Figures

### A. Size dependence: shape and satellites by size class, NAB against aluminum

![Figure A](figures/fig_a_size_dependence.png)

**Claim.** In the NAB lot (k7m2q9), the share of particles carrying satellites climbs from 2 % at 32–45 µm to
17 % at 90–125 µm and 29 % at 125–180 µm. The odds rise **5.0× per doubling of size** (95 % CI 4.0–6.4, 5,574
particles). In 6063 (4yghtr) they rise **2.7×** (1.8–4.9, 927 particles), from 6–10 % below 90 µm to 39 % at
125–180 µm. In 4047 (c3k0n5) there is **no rise**: 0.7× (0.3–1.8, 703 particles).

**Data.** SEM fields of 8 lots, segmented with PR 226's pipeline (ISO 9276-6 descriptors, Miles-Lantuejoul edge
weights, bootstrap CIs): NAB from PR 226, and the seven Al lots segmented here from PR 288's images
(`scripts/al_lots_psd.py`, `data/al-lots-psd/`). The odds ratios come from a logistic fit over 32–250 µm
(`data/fig_a_odds_ratios.csv`). The counts differ by step. Of the particles segmented (NAB 5,937, 6063 1,101,
4047 725), A1 shows those that are whole, in their own patch and above the size cut (5,858, 1,055 and 716), and the
odds fits use those of 32–250 µm (5,574, 927 and 703).

**Caveats.** There is one lot per alloy, and the runs also differ in plate, booster, melt temperature and chamber
O₂, so alloy and run settings are confounded. A satellite is a shape flag (normalized solidity < 0.96), not a
counted attachment. Three Oct 28 lots (09pol5, by02uy, lo7ty1) have burned-in labels that the segmentation keeps, so
they are left out of A2–A3 entirely (figure D uses them from 45 µm up). Panel A4 shows the gaps: composition by size class has not been measured in any lot (EDS exists only
for bulk NAB and as screenshots for some Al lots), and porosity by size has not been measured at all. An early idea
that a wide freezing range explains capture does not fit. NAB's handbook freezing range is narrow (about 19 K, 1,054 to 1,035 °C), yet
it has the steepest trend, so flight time and spray collisions are the likelier drivers. That needs testing.

**Next experiment.** Sieve the existing NAB cuts into six classes (20–45, 45–63, 63–90, 90–125, 125–180,
180–250 µm). Image at least 1,000 particles per class and take EDS area scans (5 fields per class, 20 kV) on the
lab's SEM. Then mount and polish each class for BSE, standards-based EDS (DTSA-II, as in PR 288) and porosity on at
least 300 sectioned particles. Repeat for the next 4047 and 6063 lots after the Al restart. That is about one day of
sieving and three of SEM.

### B. Phase selection: predicted for each powder, observed only at the surface so far

![Figure B](figures/fig_b_phase_selection.png)

**Claim.** Size sets the cooling rate, and the rate should select the phase.
- **NAB.** The droplet model puts the lot's D10–D90 (35–72 µm) at 4×10⁴–1×10⁵ K/s. That is 40–100× above the
  ~10³ K/s where NAB keeps β′ martensite (literature: Kuprienko 2025; Guerra 2023, N2-atomized NAB: α + β′ + κ by
  XRD). Equilibrium CALPHAD instead predicts α + κ and no β, so the powder should be far from equilibrium.
- **4047.** Its sizes (55–115 µm) sit between the published microcellular regime (below ~27 µm) and the
  eutectic-dominant one (~100 µm) for Al-12.6Si droplets (Trivedi 2003).
- **6063.** Its Scheil path spans 95 K. Al-Fe-Si phases start at 89 % solid, Mg₂Si at 97 %, and second phases
  total 0.9 %.

**Data.**
- **Simulation:** Scheil and equilibrium calculations with pycalphad 0.12 and scheil 0.3 on MatCalc's open mc_al
  and mc_ni databases (`scripts/scheil_powders.py`, `data/scheil/`), and the droplet model
  (`scripts/droplet_model.py`, `data/droplet_model.csv`).
- **Measured:** the lots' size ranges (number D10–D90 from SEM), and four SEM close-ups of particle surfaces
  (panel B4).

**Caveats.**
- **The NAB calculation is qualitative.** mc_ni puts the NAB liquidus 56 K above the handbook value. κ(NiAl) forms
  first, and the database misses the high-temperature β field that the real alloy freezes through (PR 238).
- **The 4047 and 6063 compositions are nominal**, because no lot chemistry exists.
- **The droplet model leaves out nucleation undercooling.** Published Al-12.6Si droplets undercool by 80–150 K.
  In Gianoglio 2021 (doi:10.1007/s11661-021-06325-2), a model of this kind overpredicted measured cooling rates by
  10–12× over 20–200 µm. Even at a twelfth of the model's rate, NAB below ~130 µm stays above 10³ K/s.
- **A Scheil mass-balance check** passes for binary 4047 (exact), 6063 (every solute within 1 %) and NAB (Ni −3 %,
  Al, Cu and Fe within 0.5 %; Mn, at 0.14 wt %, is off by 8 %). It fails for near-eutectic Al-Si with Fe and Mg:
  AlSi10Mg loses 17 % of its Si, and 4047 with Fe and Mg loses 36–70 % across the spec-window sweep (4047 with
  0.4 Fe alone loses 5 %). So the AlSi10Mg curve in B1 is a reference for temperatures only, and its phase amounts are
  not quoted.
- **No phase has been observed.** There is no XRD, EBSD or cross-section. The close-ups show surfaces only: a patchy
  layer on NAB, radial growth from one surface site on a 4047 particle, and needles on a 6063 particle. None of
  these features has been identified.

**Next experiment.** XRD on the three NAB sieve fractions the lab already has (<63, 64–250, >250 µm), at BYU
Chemistry's diffractometer. Three scans and Rietveld fits take about two days. A β′ → α + κ change toward the
coarse fraction would be the first measured size-dependent phase selection. Add mounted cross-sections of the same
fractions (SEM in BSE, then EBSD if available), which take about three days, and DSC of the powders (the Utah DSC
already planned), which shows the β′ decomposition and checks the liquidus.

### C. The oxide skin: where the oxygen would come from, and why it matters for LPBF

![Figure C](figures/fig_c_oxide_skin.png)

**Claim.**
- **Two oxygen sources scale differently with size (simulation).** A native Al₂O₃ film of fixed thickness puts
  oxygen in proportion to 1/d. Pickup in flight, bounded by gas-phase mass transfer until the droplet is solid, is
  flat in d and proportional to chamber O₂. So oxygen measured by sieve class can tell them apart.
- **The chamber log under-records the pour (measured).** It holds one reading per run, mostly before the pour. Of
  the four runs also read during the pour, two rose 7–10×: 6063 went from 19 to 140 ppm, and NAB from 24 to
  240 ppm (from the run video). The third (4047, Oct 21) rose 15 %. The fourth (NAB, Nov 13, no powder) fell from
  1,000 ppm, read about 15 minutes before the pour, to 352 ppm during it.
- **Predicted oxygen (simulation, against literature).**

  | Lot | Native film, 2–4 nm (ppm) | In-flight bound at the pour reading (ppm) |
  |---|---|---|
  | NAB | 45–186 | up to about 125 |
  | 4047 | 78–327 | about 34 (no pour reading; at the logged 18 ppm) |
  | 6063 | 92–688 | up to about 235 |

  The literature levels these sit against: ultrasonic CuAl9.5Fe at 125 ppm (Müller 2023); pure-Cu EB-PBF parts
  cracked from Cu₂O at 235 ppm (Sharabian 2022); virgin gas-atomized AlSi10Mg at ~500 ppm, and 1,250 ppm after 30
  months of reuse, with lack of fusion (Raza 2021).
- **NAB EDS (measured).** The spectrum has an O K peak, but it was not quantified.

**Data.** The model is `scripts/droplet_model.py`, with outputs in `data/fig_c_predicted_oxygen.csv`. Chamber O₂
comes from PR 286's `atomizer-runs/runs.csv` and the Oct 27 provenance notes. The NAB EDS spectrum is from caliber
PR 28, as copied onto PR 288's branch. Literature values are from Edison's oxide reviews in `edison/`.

**Caveats.**
- **No lot's oxygen has been measured.**
- **The in-flight bound assumes every O₂ molecule that reaches the droplet reacts.** It stops when the droplet is
  solid.
- **The film is assumed uniform, but NAB's skin is visibly patchy (figure B4).** In gas-atomized Fe-Cr-Al powder
  the oxide thickened from 9 to 32 nm between 13 and 68 µm (Spicher 2014), which would flatten the 1/d slope.
- **The Cu₂O cracking level is for pure Cu.** In NAB, the aluminum should tie oxygen up as Al₂O₃.
- **EDS at 20 kV samples about 1.7 µm deep in NAB and about 4 µm in Al** (Kanaya-Okayama electron range,
  computed). So it cannot separate a film of a few nm from bulk oxide.

**Next experiment.** O, N and H by inert gas fusion (an outside lab) on the
three NAB sieve fractions and on the next 4047 and 6063 lots, in duplicate: 10–12 samples, results in 2–3 weeks. A
slope near −1 against size class means a film; a flat profile means in-flight pickup. Log chamber O₂ at 1 Hz
through every pour from the next run on; that costs nothing. XPS depth profiles of two size classes per alloy
(BYU, or a user facility) would give the film thickness directly in 1–2 days.

### D. Yield and shape without a parameter study, against published powder

![Figure D](figures/fig_d_yield_sphericity.png)

**Claim.**
- **NAB yield.** The first NAB run (Oct 27) put **91 % of its charge below 250 µm** (at most 94 %). The 64–250 µm
  cut took about 74 % and the <63 µm cut about 17 %. Against literature totals, that compares with 77 % for
  ultrasonic CuAl9.5Fe on the same machine type (Müller 2023) and 94 % for gas-atomized AlSi9Cu3 (Stella 2026).
- **NAB shape.** **89 % of NAB particles have b/l ≥ 0.9** (mean eccentricity 0.28). Published values are 82 % for
  ultrasonic and 43 % for gas-atomized CuAl9.5Fe (Müller 2023, dynamic image analysis). Medapati 2026 reports mean
  eccentricity 0.35–0.37 for ultrasonic and 0.53 for gas-atomized AlSi10Mg (SEM).
- **Al lots.** 4047 and 6063 reach 77 % and 74 % with b/l ≥ 0.9; the other Al lots reach 53–75 %.
- **Size.** The powders are coarse for LPBF: volume D50 is 97–106 µm in the three known-alloy lots, like the
  published rePOWDER CuAl9.5Fe (96 µm).

**Data.** Yields are from PR 286's run table, with the Oct 29 sieve weights. Shapes are from this folder's
segmentation, particles 32–250 µm, or 45–250 µm for the three Oct 28 lots marked † (`data/fig_d_shape_by_lot.csv`). Literature values are from Edison's review
(`edison/literature_high_yield_sphericity.md`), grouped by how each source defines yield.

**Caveats.**
- **The NAB yield is approximate.** Oct 27 and Oct 28 were sieved together, so the Oct 27 shares split the pooled
  weights by estimate.
- **Only one run was weighed.** No Al run was weighed, and the later NAB yields are operator estimates.
- **The shape comparison is a ranking, not a match.** b/l from SEM is not b/l from dynamic image analysis, so read
  the comparison with literature that way.
- **"Without a parameter study"** means the NAB run was the first of its alloy. The Al runs changed setup (plate
  height, booster, pour pressure) but no process parameters were searched.

**Next experiment.**
- **Weigh every run** from the next one on: charge, skull and each ASTM B214 sieve cut.
- **Measure the cuts like the literature does,** with laser diffraction or dynamic image analysis, about a day at
  BYU or an outside lab.
- **Flow and packing** (Hall flow, apparent and tap density) on the 20–63 µm cut take about half a day.

### E. Evidence map

![Figure E](figures/fig_e_evidence_map.png)

**Claim.** Of the 67 applicable cells, 22 hold a measurement, 10 a simulation only, 4 literature only, and 31
nothing. The measurements are almost all of size, shape and surface. Nothing yet ties a powder's chemistry, phases
or oxygen to its size class, and no part has been printed from the lab's own powder. The cells are in
`data/evidence_map.csv`.

### S1. Composition within specification (supplementary, simulation only)

![Figure S1](figures/fig_s1_spec_window.png)

**Claim.** Lot-to-lot chemistry inside one specification can move the predicted solidification as much as size
does, and by how much depends on the alloy.
- **NAB.** Across 24 compositions within C63000, the Scheil α (fcc) fraction falls from 0.12–0.16 near 9.0–9.3 wt %
  Al to at most 0.01 above 10.5 wt % Al. Around the lot's own EDS composition, moving one element at a time across
  its window takes α from 0.30 to 0.01 (Al 9 → 11), 0.24 to 0.11 (Mn 0 → 1.5) and 0.15 to 0.26 (Ni 4 → 5.5).
  Fe (2 → 4) barely moves it (0.27 to 0.24). The lot itself, at 0.24, sits above the 24-point sweep, mainly because
  of its low Mn (0.14) and high Ni (5.33). The equilibrium liquidus moves 74 K (1,080–1,154 °C) and the Scheil freezing
  range 80–148 K.
- **6063.** Second phases total 0.4–1.4 mol % at the end of Scheil, and the freezing range stays at 92–97 K. Within
  its specification, 6063's solidification path is set by the alloy, not the lot.
- **4047.** The specification straddles the Al-Si eutectic, so at equilibrium the first solid is (Al) in 15 of 24
  compositions, Si in 2 (both at 12.9 % Si), β-AlFeSi plates in 3 (Fe 0.72–0.79 wt %), and two or
  three phases within 2 K in 4. The liquidus moves 12 K (578–590 °C).

**Data.** `scripts/spec_window_scheil.py`: 24 Latin-hypercube compositions per alloy (seed 456), plus a
one-at-a-time scan of NAB around lot k7m2q9 (`oat` mode, 5 points per element). The results are in
`data/spec_window/` (one JSON per composition, a provenance record per run, `spec_window_scheil.csv` and
`oat_nab.csv`). The 4047 primary phases are equilibrium calculations 2 K below each liquidus
(`data/spec_window/al4047_primary.csv`).

**Caveats.**
- **NAB numbers are directions.** mc_ni misses NAB's high-temperature β field and puts the liquidus 26–100 K above
  the handbook's 1,054 °C.
- **Mass balance.** Every Scheil run is checked for solute mass balance. 23 of 24 NAB and 24 of 24 6063 runs balance
  within 5 % for every solute above 0.5 at. %. 4047 with Fe and Mg loses 36–70 % of its Si, so S1d uses
  equilibrium only.
- **4047 at droplet rates.** Al-Si's coupled zone is skewed toward Si, so fast-cooled droplets can grow (Al)
  dendrites even a little above the eutectic. S1d marks where Si or β-AlFeSi could appear, not where they will.
- **Minor elements are left out:** Si, Zn, Sn and Pb in NAB, and Cu, Mn, Cr, Zn and Ti in the Al alloys.

**Next experiment.** Bulk chemistry of every lot by ICP-OES after acid digestion: Al, Ni, Fe and Mn in NAB, and
Si, Fe and Mg in the Al alloys, to a few tenths of a wt % or better (estimate). EDS's ±2.4 wt % on Al cannot place the NAB lot within its own
specification, and figure B's NAB prediction depends on where it sits. That is one sample per lot, at BYU or an
outside lab, in about a week. Then rerun figure B's NAB column at the measured composition, and run the same job at
500 compositions per alloy on ORC (`orc/`, about 1 hour of wall clock).

## Evidence table

Every item is on an unmerged branch; none of it is on `main`. *n* counts the samples behind the number quoted.

| Item | What it shows | *n* | Provenance | State |
|---|---|---|---|---|
| Run table | Settings, chamber O₂, outcome and result basis for every atomizer run, Oct 2 to Nov 13 | 10 runs (5 Al, 5 NAB) | [PR 286](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/286), `atomizer-runs/runs.csv` at 8320f13 | branch |
| Al atomizer runs | Run logs and outcomes of the Al runs; 4047 lot c3k0n5 (Oct 22) made more powder than the Oct 21 run, still below target (no Al run was weighed) | 5 runs | [issue 159](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/159) | issue |
| NAB runs | Oct 27 (lot k7m2q9, 1,079.9 g charge), Oct 28 failure diagnosis, Nov 5 and Nov 10 runs, Nov 13 (no powder) | 5 runs | [issue 219](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219), [PR 230](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/230) (Oct 28), [PR 252](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/252) (Nov 5, Nov 10), [PR 286](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/286) (provenance of k7m2q9) | branches |
| NAB sieve weights | Pooled Oct 27 + 28 charge (1,938.3 g) cut at 63 and 250 µm: 188.0 / 827.1 / 181.9 g, skull 732.0 g | 1 sieving | PR 286 provenance, [issue 219 comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6509252104) | branch |
| NAB size and shape | Number D10/50/90 34.8/46.9/71.5 µm, volume 45.8/103.7/208.5 µm, median form factor 0.987 | 5,937 particles, 9 fields | [PR 226](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/226) (issue 225), `atomizer-runs/2026-10-27-nab-k7m2q9/psd/` at 80f3fa5 | branch |
| NAB EDS | Al 9.2 ± 2.4, Ni 5.33, Fe 3.42, Mn 0.14 wt % at 20 kV, inside C63000; O peak present, not quantified | 3 voltages | caliber PR 28; spectrum copied in PR 288's `sem-eds-atomized-powders/nab-c63000-k7m2q9/` | branch |
| Al lot SEM | 22 SEM images of 8 Al lots (2–4 per lot, close-ups included); EDS spectrum screenshots for 6 lots | 8 lots | [PR 288](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/288), `preliminary-data/sem-eds-atomized-powders/al-lots-issue-157/` at 9ae2c34 | branch |
| Al lot size and shape | Number and volume PSDs, shape descriptors, satellites by size (this folder) | 5,252 particles, 7 lots | `data/al-lots-psd/`, `data/al_sem_fields.csv` (calibration read from the data bars) | this PR |
| AlSi10Mg tensile (Utah coupons, commercial powder) | Rp0.2 228 ± 13 MPa, UTS 376 ± 10 MPa, elongation 4.5 ± 0.5 % | 4 valid tests of 5 (test 4 broke in the grip) | PR 288, `preliminary-data/tensile-alsi10mg-utah/` | branch |
| AlSi10Mg high-temperature data | None exists | 0 | PR 288 | branch |
| Utah coupon EDS | Mg 0.35, Si 11.1 wt % | 1 valid run of 17 | PR 288, `preliminary-data/eds-standards-alsi10mg-utah/` | branch |
| Thermo-Calc measurement plan | Which measurement checks each Thermo-Calc quantity: SOPs, analysis code, no results | plan only | [issue 262](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/262), [PR 263](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/263) | branch |
| Open CALPHAD setup | pycalphad with the open mc_al and mc_ni databases; known mc_ni limits for NAB | — | [PR 238](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/238), `arroyave-orchid-tools/pycalphad-al-cu/` | branch |
| Alloy campaign | 48-composition CALPHAD screen for the campaign | 48 compositions | [issue 277](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277), branch `claude/issue-277-20261127-1859`, `al-campaign-paper/data/calphad_screen.csv` | branch |
| Oxide model, earlier | A 3 nm native-film oxygen budget for an atomizer charge | — | [PR 194](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/194), `charge_oxide_budget.py` | branch |
| Sieve cut choice | No. 60 scalp and a 20–63 µm LPBF cut; <20 µm is 2.1 % by number, 0.016 % by mass of NAB | — | [PR 175](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/175) | branch |
| Scheil and equilibrium, the lab's powders | Freezing paths of 4047, 6063, AlSi10Mg and NAB (this folder) | 5 compositions | `scripts/scheil_powders.py`, `data/scheil/` | this PR |
| Droplet model | Cooling rate, time and flight path to solid, oxygen bounds by size (this folder) | 3 alloys × 10 sizes × 3 speeds × 2 O₂ | `scripts/droplet_model.py`, `data/droplet_model.csv` | this PR |
| Spec-window sweep | How far the freezing path moves within each specification, and which NAB element moves it near the lot (figure S1) | 24 compositions per alloy, plus 20 one-at-a-time NAB runs | `scripts/spec_window_scheil.py`, `data/spec_window/`; ORC job in `orc/` | this PR |
| Capture, solidification or oxide-skin simulations before this folder | None found besides PR 194's film budget | — | — | — |
| Edison checks | 2 precedent checks and 3 literature reviews, with full trajectories | 5 tasks | `edison/` | this PR |

## Simulations run in this session

All of these are open source, run on the runner, and are labeled SIMULATION in the figures.

1. **Scheil and equilibrium solidification** (`scripts/scheil_powders.py`, 45 s). pycalphad 0.12 and scheil 0.3,
   with MatCalc's mc_al v2.032 and mc_ni v2.036 checked against PR 238's SHA-256. Results:

   | Alloy | Freezing range | Notes |
   |---|---|---|
   | 4047 | 3.5 K | |
   | 6063 | 95 K | |
   | AlSi10Mg | 36 K | temperatures only, see the mass-balance note |
   | NAB | 83 K | qualitative; handbook ~19 K |

2. **Droplet flight, solidification and oxygen** (`scripts/droplet_model.py`, seconds). It uses a lumped droplet in
   still argon, Ranz-Marshall heat and mass transfer, radiation, and Scheil latent heat. The grid is three alloys,
   ten sizes from 10 to 250 µm, three ejection speeds and two O₂ levels.
3. **Spec-window sweep** (`scripts/spec_window_scheil.py`, 24 Latin-hypercube compositions per alloy on the runner,
   12–54 s each, with a solute mass-balance check on every Scheil run). It also runs a one-at-a-time scan of
   NAB around lot k7m2q9. The results are in `data/spec_window/` and figure S1:

   | Alloy | Equilibrium liquidus | Scheil freezing range | What moves within the specification |
   |---|---|---|---|
   | NAB | 1,080–1,154 °C | 80–148 K | Scheil α 0–0.16 in the sweep and 0.24 at the lot; Al, Mn and Ni each move it by 0.1–0.3 |
   | 6063 | 652–658 °C | 92–97 K | second phases 0.4–1.4 mol %; little else |
   | 4047 | 578–590 °C | not used (Si mass balance off by 36–70 %) | first solid (Al), Si or β-AlFeSi, by Si and Fe |

   The same job at 500 per alloy is ready for ORC in [`orc/`](orc/) (12–20 CPU-hours).

## Novelty claims and what Edison found

The two precedent checks ran on Edison's precedent job (2026-12-15), and their answers and full trajectories are
in `edison/`. Edison found **no precedent for either full combination**. That is a qualified finding, not proof:

| Claim | Edison verdict | Closest work it found | How ours differs |
|---|---|---|---|
| Phase selection mapped against particle size across two or more alloy families in ultrasonically atomized powder, against CALPHAD | **No precedent** for the full combination | Singh 2026, doi:10.1007/978-3-032-13832-3_51 (AMAZEMET, four Al chemistries, one 32–53 µm class, no CALPHAD); Atabay 2026, doi:10.1016/j.matdes.2026.116623 (ultrasonic Ni-W, four compositions of one alloy system, size-correlated EDS); Müller 2023, doi:10.1088/1757-899X/1296/1/012036 (rePOWDER NAB into DED, no size-resolved phases); Cegarra 2025, doi:10.3390/ma18030510 (centrifugal Fe-Si-B, five size classes) | Several alloy families from one machine, sieve classes, CALPHAD and droplet-model predictions side by side |
| The oxide skin measured by size class in ultrasonic Al-Si-Mg or NAB powder and followed into an LPBF or DED part | **No precedent** for the full combination | Anokhin 2026, doi:10.3390/ma19235212 (ultrasonic Ti: 0.685 against 0.735 wt % O in two size bins, not printed); Medapati 2026 and Bashmakova 2026 (ultrasonic powders printed, no size-class oxygen); Spicher 2014, doi:10.31274/etd-180810-649 (gas-atomized Fe-Cr-Al, oxide 9–32 nm by size) | Al and Cu alloys, oxygen by sieve class, the film-against-pickup slope test, and the carry-over into a part |
| Satellite capture rises with size, and differently by alloy (figure A) | **Not checked.** Edison refused the extra precedent task with HTTP 402 (payment required) at 19:23 UTC and again at 19:53 UTC. The query is ready in `edison/run_edison.py` (`EDISON_ROUND=2`) | — | Do not claim this as new until it is checked |

What is *not* new, and should be cited rather than claimed:
- the cooling-rate scaling with droplet size (Gianoglio 2021; Trivedi 2003);
- β′ in rapidly solidified NAB (Guerra 2023);
- ultrasonic powder being rounder than gas-atomized powder (Müller 2023; Bashmakova 2026; Medapati 2026);
- oxygen scaling with specific surface area.

## Next experiments, fastest first

| # | Figure | What to measure | Samples | Equipment | Time |
|---|---|---|---|---|---|
| 1 | C, D | Log chamber O₂ at 1 Hz through every pour, and weigh charge, skull and every sieve cut | every run from the Al restart on | the atomizer's O₂ sensor, a balance, ASTM B214 sieves | no added time |
| 2 | B | XRD of the three existing NAB sieve fractions (<63, 64–250, >250 µm): β′ against α + κ | 3 | BYU Chemistry XRD | 2 days with Rietveld fits |
| 2b | B, S1 | Bulk chemistry of each lot by ICP-OES after acid digestion (NAB: Al, Ni, Fe, Mn; Al alloys: Si, Fe, Mg), to a few tenths of a wt % or better (estimate) | 1 per lot (up to 8) | BYU or an outside lab | about 1 week |
| 3 | A | Sub-sieve NAB into six classes; ≥1,000 particles imaged and EDS area scans per class | 6 classes, then 4047 and 6063 after the restart | sieve shaker, the lab's SEM (Apreo) | 1 day sieving, 3 days SEM |
| 4 | C | O, N, H by inert gas fusion on sieve classes, in duplicate | 10–12 | outside lab | 2–3 weeks turnaround (estimate) |
| 5 | B | Cross-sections of each sieve class: BSE, then EBSD of β′, α and κ | 3–6 mounts | BYU metallography and SEM; EBSD at BYU or a user facility | 3–5 days |
| 6 | B | DSC of the NAB fractions: β′ decomposition on heating, and the real liquidus against mc_ni's | 3 | the planned DSC at Utah | 1–2 days |
| 7 | C | XPS depth profiles of the surface oxide, two size classes per alloy | 4–6 | BYU or a user facility | 1–2 days |
| 8 | D | Laser diffraction or dynamic image analysis of the cuts; Hall flow and apparent and tap density of the 20–63 µm cut | 3–6 | BYU or an outside lab | 1 day |
| Sim 1 | B, S1 | Spec-window Scheil sweep at 500 compositions per alloy | 1,500 | ORC, job ready in `orc/` | about 1 hour wall clock |
| Sim 2 | B, A | Add nucleation undercooling and recalescence to the droplet model, using the published Al-12.6Si undercooling by size | — | runner | hours |
| Sim 3 | B | Phase-field solidification of single droplets (open-source PRISMS-PF or OpenPhase) for the cellular-to-eutectic change in 4047 by size | 5–10 sizes | ORC | weeks to set up |

## Files

- `figures/`: the five figures and supplementary figure S1 (PNG). Each comes from the script of the same name in
  `scripts/`.
- `scripts/`:
  - `common.py`: style, palette and particle loading;
  - `sem_psd.py`: PR 226's pipeline, unchanged;
  - `al_lots_psd.py`: segmentation of the Al lots;
  - `scheil_powders.py`, `droplet_model.py`, `spec_window_scheil.py`: the simulations;
  - `fig_*.py`: the figures.
- `data/`: every number the figures use.
- `edison/`: queries, answers and trajectories (`run_edison.py submit | wait | fetch`).
- `orc/`: the ready-to-run sweep for BYU's supercomputer.

To rebuild: `cd scripts && python scheil_powders.py && python droplet_model.py && for f in fig_*.py; do python $f; done`.
Figure S1 reads `data/spec_window/`; to recompute it, run `spec_window_scheil.py run` for each alloy, then `combine`, then
`oat --alloy nab` (about 15 minutes on 4 cores).
The figure scripts read other branches' files with `git show <commit>:<path>`, so fetch PR 226, 286 and 288's heads
first.
