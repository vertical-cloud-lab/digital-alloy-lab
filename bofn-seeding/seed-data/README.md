# Seed data for the Al and Cu campaigns: what exists, and how we choose it (#275)

At the Dec 4 meeting, seeding came up for every new alloy family: before the optimizer can do
anything there are "initial experiments that have to be done, or there's a literature search".
The data are scarce. The campaign asks for "a lot more data than people have ever collected in
this area", and much of what exists is word of mouth or held by companies. The meeting's answer
was to write our own short review and say "this is how we decided on seeding data". This folder
starts that review for the Al campaign ([#255](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/255))
and the Cu campaign, and writes down the rule.

The survey comes from two Edison Scientific literature tasks run on Dec 5,
[q12 (Al)](../edison/q12-al-seed-data/answer.md) and [q13 (Cu)](../edison/q13-cu-seed-data/answer.md),
plus the datasets already in this repo. A third, [q14](../edison/q14-noise-and-lab-offsets/answer.md),
says how noisy the measurements are and how far a new lab falls from published values. **Edison's
numbers have not been checked against the papers.** Check a value against its source before it
goes into a prior. One citation is already wrong: q12 credits a review to "Martucci et al.
(2023)" while citing pages of Aversa et al. (2019).

## Short version

- **No open dataset covers the whole chain for either family.** Nothing published goes
  composition → powder → print → density and cracking → microstructure → tensile for more than one
  Al composition, and nothing does it for any Cu alloy in our space (q12 §1, q13 §6).
- **What exists is concentrated on one node and one alloy.** For Al, that is relative density of
  AlSi10Mg against print settings: 353 rows from 15 papers in the Barrionuevo dataset. For Cu, it
  is conventional (not AM) processing of precipitation-strengthened alloys (Gorsse et al.,
  1,831 records), which leaves out the bronzes we would make.
- **Ultrasonic atomization data barely exist.** For Al there are mechanistic papers but no table
  of yield or PSD against composition. For Cu there is one experiment on an NAB-like alloy
  (Müller et al. 2023: 77 % yield, d50 96 µm, 125 ppm O). The atomization node starts from our own
  runs either way.
- **Published values don't transfer as they are.** In the Barrionuevo AlSi10Mg rows, papers that
  printed at the same energy density disagree on density by 4.2 % (SD), seven times the median
  0.58 % between replicates within a paper. A GP trained on 25 rows pooled across papers predicts
  held-out rows with R² 0.20; trained on 25 rows of one paper, 0.92
  ([`real_lpbf.json`](../../benchmarks/eifn_synthetic/validation/real_lpbf.json)). For strength,
  q14 puts a new lab 10–20 % from the published values, in either direction, and between-lab
  scatter at up to four times the within-lab variance. Our results will differ from the papers',
  so the literature enters the model with its own source term.
- **The published campaigns we found started from CALPHAD, not from literature data.** They used
  10 to 50 calculated or space-filling points for the surrogate and 5 to 12 experiments before the
  optimizer took over (q12 §6).
- **The rule is below** ([How we choose seed data](#how-we-choose-seed-data)). In short: our own
  baselines and replicates first, then measured literature rows that carry every input their node
  needs, each tagged with its source; CALPHAD and physics models where no data exist;
  space-filling points for what neither covers.

## What exists for the Al campaign

The network (#255): composition → atomization (yield, PSD) → print (density, cracking) →
microstructure → strength, with Sc as the critical-mineral burden.

| Source | What it gives | Size | Nodes it can seed | Access |
|---|---|---|---|---|
| Barrionuevo et al. 2025, [10.1038/s41597-025-04576-x](https://doi.org/10.1038/s41597-025-04576-x); local copy [`database-samples/lpbf_barrionuevo_dataset.xlsx`](../../database-samples/lpbf_barrionuevo_dataset.xlsx) | Laser power, speed, hatch, layer, spot, D50, printer, density method → relative density | 1,579 rows from 85 papers; 353 AlSi10Mg rows (15 papers, 12 printers) and 138 CuCrZr | Print (density), AlSi10Mg only | Open (Harvard Dataverse); check the file licence before redistributing |
| Luo et al. 2024, AlSi10Mg process–structure–property set (Zenodo; see [`alloy-databases.md`](../../alloy-databases.md)) | 60 print-parameter sets with hardness, YS, UTS, elongation, porosity and grain features | 60 conditions | Print → microstructure → strength, AlSi10Mg only | Open |
| Wong et al. 2023 meta-analysis, [10.48550/arXiv.2308.16621](https://doi.org/10.48550/arXiv.2308.16621) | Process and post-processing → density, YS, UTS, elongation, for several LPBF alloys | Over 2,000 extracted entries; about 80 % dropped for missing fields | Print → strength | Preprint; data release not verified |
| Review tables: Aversa et al. 2019, [10.3390/ma12071007](https://doi.org/10.3390/ma12071007); Wang et al. 2024, [10.3390/ma17112553](https://doi.org/10.3390/ma17112553) | Composition with hardness, YS, UTS, elongation | About 15 LPBF Al compositions in Aversa (Scalmalloy, Al–Er–Zr, Al–Mn, 7075+Zr, 2219 and others) | Composition → strength (agent picks, priors) | Must be extracted by hand |
| Dixit and Liu 2022, [10.3390/jmmp6060156](https://doi.org/10.3390/jmmp6060156) | Cracking mechanisms and fixes for 2xxx, 6xxx and 7xxx in LPBF | Review | Cracking (which additions fix it) | Must be extracted by hand |
| NIST AM-Bench 2022, Al 5182 single tracks, [10.1007/s40192-023-00336-0](https://doi.org/10.1007/s40192-023-00336-0) | Absorptance, melt-pool size from X-ray imaging, bare plate | One composition | Melt-pool model calibration | Open |
| Kumar, Kabra and Cole 2024, [10.1038/s41597-024-03979-6](https://doi.org/10.1038/s41597-024-03979-6) | Text-mined stress–strain values, not AM-specific | 720,308 records, about 87 % extraction F-score | Strength priors only after heavy filtering | Open |
| Ultrasonic atomization of Al: Yankin et al. 2025, [10.1038/s41598-025-06086-7](https://doi.org/10.1038/s41598-025-06086-7) (AlSi12); Priyadarshi et al. 2024, [10.1016/j.addma.2024.104033](https://doi.org/10.1016/j.addma.2024.104033) (pure Al); Żrodowski et al. 2021, [10.3390/ma14102541](https://doi.org/10.3390/ma14102541) | PSD and sphericity against amplitude and current; mechanisms | One or two compositions, no yield or oxygen tables | Atomization: trends only | Papers |
| Vendor datasheets (EOS, Nikon SLM Solutions, APWORKS for Scalmalloy, Elementum 3D, and others) | One "typical" property set on the vendor's machine | One point per alloy | Baseline targets | Public, no uncertainty |
| Precedent campaigns: Taheri-Mousavi et al. 2024, [10.48550/arXiv.2406.17457](https://doi.org/10.48550/arXiv.2406.17457); Glaser et al. 2025, [10.1016/j.jmps.2025.106120](https://doi.org/10.1016/j.jmps.2025.106120); Bugelnig et al. 2026 preprint, [10.21203/rs.3.rs-10115028/v1](https://doi.org/10.21203/rs.3.rs-10115028/v1) | How others seeded: CALPHAD and Scheil descriptors over Latin-hypercube compositions, 40 or 10 surrogate points, 9 to 12 compositions tested | | Method | Papers |
| In this repo: COST 507 liquidus and Scheil screens ([`first-six/results/calphad/`](../first-six/results/calphad/)); the six seeds and their recipes ([`first-six/`](../first-six/)) | Calculated node 1 inputs for every candidate; the first measured rows | | Every node, once run | Here |

Not found as open data: anything from NASA, AFRL or America Makes on multi-composition LPBF Al
(reports exist; row-level data are member-only or export-controlled), and any sizeable LPBF Al set
on Materials Data Facility, Zenodo, Figshare or Mendeley Data beyond single-paper deposits (q12 §1,
§5). Wong et al. also found that over 80 % of reported densities exceed 95 %: papers report what
worked, so the literature under-samples the bad regions a model needs to see.

## What exists for the Cu campaign

The Cu campaign is small: about four powders on the ultrasonic atomizer (first feedstock C63000
nickel-aluminium bronze), printed by DED and/or LPBF, in Cu–Al–Ni–Fe–Mn (NAB and aluminium bronzes)
and Cu–Ni (C70600, C71500), possibly Cu–Sn. With four powders, the seeds are most of the
campaign's compositions, so choosing them is the main decision, and the optimizer's room is in the
process settings for each powder.

| Source | What it gives | Nodes it can seed | Notes |
|---|---|---|---|
| Gorsse et al. 2023, [10.1038/s41597-023-02411-9](https://doi.org/10.1038/s41597-023-02411-9); data [10.6084/m9.figshare.c.6475600.v1](https://doi.org/10.6084/m9.figshare.c.6475600.v1) | 1,831 records, about 150 precipitation-strengthened Cu alloys: composition (20 elements), solution and ageing, cold work → hardness, YS, UTS, conductivity | Composition → strength, conventional processing | CC BY 4.0. Excludes bronzes and brasses, so no Cu–Al, Cu–Sn or NAB |
| Barrionuevo et al. 2025 (above) | 138 CuCrZr rows: print settings → density | Print (density), CuCrZr only | Same caveats as for Al |
| Müller et al. 2023, [10.1088/1757-899x/1296/1/012036](https://doi.org/10.1088/1757-899x/1296/1/012036) | Ultrasonic atomization (AMAZEMET rePOWDER, 1,300 °C, 40 kHz) of CuAl10Ni5Fe5 chips: 77 % yield, d10/d50/d90 45/96/179 µm, 125 ppm O, then DED | Atomization (one point) | The only quantitative ultrasonic atomization of an NAB-like alloy found. Uhlmann et al. 2024, [10.3390/ma17143396](https://doi.org/10.3390/ma17143396), compares routes for the same chips |
| NAB by LPBF: Saremi et al. 2026, [10.1080/17452759.2026.2688627](https://doi.org/10.1080/17452759.2026.2688627) (550 °C plate; YS 646, UTS 1,056 MPa, 5.7 %); Barr et al. 2022, [10.1016/j.addma.2022.102771](https://doi.org/10.1016/j.addma.2022.102771) (several compositions); Han et al. 2024, [10.1007/s11771-024-5660-1](https://doi.org/10.1007/s11771-024-5660-1), and 2025, [10.1080/17452759.2025.2478227](https://doi.org/10.1080/17452759.2025.2478227); Rayner et al. 2024, [10.1007/s40964-024-00633-w](https://doi.org/10.1007/s40964-024-00633-w) (C63020) | Process windows, phases, tensile, some corrosion | Print → microstructure → strength | Edison couldn't retrieve the numbers from Barr, Han or Rayner; extract them by hand |
| NAB by DED, WAAM and cold spray: Doyle 2022 thesis (laser DED of C95800: YS 411, UTS 758 MPa, 29 %, 219 HV); Ding et al. 2016, [10.3390/ma9080652](https://doi.org/10.3390/ma9080652); Dharmendra et al. 2019, [10.1016/j.addma.2019.100872](https://doi.org/10.1016/j.addma.2019.100872); Camilleri et al. 2025, [10.1371/journal.pone.0319333](https://doi.org/10.1371/journal.pone.0319333) | Tensile and hardness, as built and heat treated; corrosion mostly as electrochemical currents | Strength (and corrosion) priors | Different processes: use as a separate source, not as LPBF data |
| CuSn10 by LPBF: Deng et al. 2018, [10.3390/ma11040614](https://doi.org/10.3390/ma11040614) (220 J/mm²: YS 399, UTS 490 MPa, 19 %) | Energy-density windows with density and tensile | Print → strength | The most complete Cu-alloy LPBF data in our space; EOS sells a qualified powder |
| Cu–Ni 70/30: Song et al. 2024, [10.3390/ma17040876](https://doi.org/10.3390/ma17040876) (WAAM, corrosion); Nadimi et al. 2025, [10.1016/j.matchar.2025.115605](https://doi.org/10.1016/j.matchar.2025.115605), and Roshan et al. 2025, [10.1016/j.jallcom.2025.183312](https://doi.org/10.1016/j.jallcom.2025.183312) (LPBF microstructure) | Microstructure and corrosion | Microstructure, corrosion | No AM study of 90/10 (C70600) was found |
| NASA GRCop-84 and GRCop-42 reports (NTRS) | Property databases for an AM copper alloy | Method only | Outside our chemistry; PDFs, not tables |

Essentially absent for Cu (q13 §6): composition sweeps of atomization yield, PSD and oxygen; links
from a powder batch to its print window; quantitative κ, β′ and retained-β fractions against print
settings; long-term seawater corrosion against microstructure. No vendor offers a qualified LPBF or
DED datasheet for NAB or cupronickel.

## How noisy the seed data are

From q14, for LPBF Al unless noted. These set the per-source noise in rule 4 below and the
synthetic benchmark's defaults.

| Quantity | Within a build | Build to build | New lab vs the literature |
|---|---|---|---|
| Yield and tensile strength, AlSi10Mg | 3–14 MPa (CV 1–5 %) | 8–23 MPa (CV 3–5 %) | 10–20 %; one lab's own atomized powder gave 13 % higher yield strength than commercial powder at the same settings (Marinucci et al. 2022, [10.3390/ma15217565](https://doi.org/10.3390/ma15217565)) |
| Strength, Scalmalloy | 3–7 MPa (CV 1–2 %) | not reported | as-built means across papers: 244–309 MPa yield, 315–438 MPa UTS |
| Elongation | CV 10–40 % | CV 15–40 % | about the same as within a lab (NIST round robin on IN625, Brown et al. 2016, [10.1007/s11665-016-2169-2](https://doi.org/10.1007/s11665-016-2169-2)) |
| Relative density, Archimedes | 0.03–0.15 points when dense | 0.15–0.30 points | CT and Archimedes differ systematically by 0.9–1.2 %, so record the method |
| Vickers hardness | 1–6 HV | 6–18 HV | 10–30 HV, mostly process and heat treatment |
| Powder D50 | laser diffraction within 1 % | 2–5 % for routine gas-atomized batches | atomizing conditions move it by up to 42 % |
| Mg and Zn in the part | ICP ±0.03–0.04 wt% | LPBF loses 6–19 % of the Mg and 14–27 % of the Zn | depends on gas, machine and energy input |
| CALPHAD liquidus | | 1.6–1.7 K mean error for Al–Si–Cu casting alloys | depends on the database |
| Melt-pool width | | Eagar–Tsai within 10 %; Rosenthal 20 % (depth off by 100 % or more) | |
| Scheil (Kou) cracking index | | ranks alloys; no numerical error, since the units differ from crack length | use as a rank, not a value |

Two consequences for seeding. Strength is repeatable enough within a build that the lab's own
replicate (rule 6) measures its noise in one run, while elongation needs several specimens.
And since the between-lab gap is larger than the scatter, a literature value is a starting guess
with its own offset, never a replacement for running the baseline.

## How we choose seed data

These rules decide what goes into the model before the first optimizer batch, and what gets run
as a seed. They apply to each alloy family (Al now, Cu next) and get re-applied when the design
space changes.

1. **Seed every node, not just the compositions.** List, for each node of the network, which
   sources above can give it training rows, and which can't. A node with no source gets
   space-filling runs (the atomization node, for both families).
2. **Rank sources by how close they are to our own runs.** Our own runs on the same atomizer and
   printer come first; then papers with the same process and a measured composition; then other
   processes for the same alloy (DED, WAAM, cast) and conventional processing; then CALPHAD and
   physics models; then handbook values for wrought or cast alloys, which only set targets.
3. **Take a literature row only if it carries everything its node needs.** That means the measured
   composition (not the nominal one), every input of the node (print settings, heat treatment,
   powder cut), the output with its method and units, and a DOI. Don't fill in a missing input
   from a typical value: drop the row, or keep it for the agent's reading and not for the GP.
4. **Tag every row with its source** (lab, paper, database, vendor, model), process, condition
   (as built or heat treated) and measurement method, and give each source its own noise level.
   Bring the literature in through the model (a source or task term, a prior mean, or an ensemble
   weighted by how well it predicts our data), never pooled as if it were ours. The 4.2 % vs
   0.58 % density numbers above are why.
5. **Never overwrite a pseudo-data or literature row with a measured one.** Add the measured row
   next to it. The gap between them is the lab-vs-literature offset we need to report.
6. **Measure our own baselines and repeat one.** AlSi10Mg (and the 6063 runs) for Al, C63000 for
   Cu: they anchor the offset, and the repeat measures our own scatter. Literature values for the
   same alloys are not a substitute.
7. **Use the literature to pick compositions, not to replace runs.** The agent picks come from
   the measured compositions in the review tables, chosen across different strengthening
   mechanisms and element sets, and screened by CALPHAD for liquidus, freezing range and cracking.
8. **Fill the rest by space-filling around what is already chosen**, inside the real constraints:
   the element caps, at most three or four additions, the melt superheat, the feedstock on the
   shelf ([`seed_design.py`](../seed_design.py)).
9. **Use one seed set for every policy that gets compared** (random, expert, standard BO, BOFN),
   and count agent picks as part of either the shared set or the AI's budget, saying which.
10. **Record unpublished or company data by role, not by name.** If a partner's unpublished
    numbers inform a choice, the register says so ("a powder supplier's process note") without
    copying the numbers or naming anyone, since this repo is public.
11. **Write the register down before running** and freeze it with the protocol: for each seed,
    its node, source, DOI, the rule above it came from, and what it is for (prior, agent pick,
    baseline, space-filling, check).

## How the synthetic benchmark uses this

[`benchmarks/eifn_synthetic/realistic.py`](../../benchmarks/eifn_synthetic/realistic.py) builds
the same choices into the #265 test, so seeding recipes can be compared before real data arrive.
Its literature pseudo-data cluster on six alloy families, report most nodes only sometimes (the
powder in 10 % of rows), carry a systematic offset (published strength looks better by 0.2 of the
room for improvement, about 55 MPa) plus a smooth discrepancy field, and scatter twice as much as
the lab.
`initial_design` builds seed sets from baselines, agent picks from that pseudo-literature,
space-filling and Sobol points, in run order, respecting late feedstock. See the
[benchmark's README](../../benchmarks/eifn_synthetic/README.md#the-campaign-layer).

## What's left

- **Extract the review tables** (Aversa 2019, Wang 2024) into a CSV with measured compositions,
  and check each value against the paper.
- **Pull the NAB LPBF numbers** from Barr 2022, Han 2024 and 2025, and Rayner 2024, which Edison
  couldn't read.
- **Check q14's numbers against the papers** before they become priors. Its between-lab ratio
  comes from an IN625 round robin, since no Al one was found.
- **Decide whether this becomes a written review.** From the meeting: "We could write a
  literature review ourselves, and that would probably be just as relevant."
