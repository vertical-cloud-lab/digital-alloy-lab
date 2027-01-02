# Long-standing feedstock challenges for the ARO Synthesis and Processing program

For issue 89 in the private source repo, after the one-on-one with Jacob Marx on
2026-10-06. He called the melt-pool field ideas "safe" and incremental and pointed at the feedstock side:

> "There's a much bigger hurdle from, if you're looking at it from the process of the laser powder bed fusion
> side than, say, the feedstock side. ... Maybe there's a material we can't currently print, how do we make it
> printable? ... Could we do that for a range of compositions?" ... "What's an overarching, long-standing
> challenge we have to do, right, that we could overcome? Because I think that's where you can introduce some
> risk." (transcript, Part 3, 1:17 to 3:32; the transcript is not in this copy)

This folder answers: what is the set of long-standing, still-open challenges in the space, feedstock first, and
which of them suit this lab (rePowder with the induction module only, so Al, Mg and Cu alloys up to about
1300 °C)?

Contents:

- [`li-group-slide/`](li-group-slide/): the background slide on ultrasonic dispersion of nanoparticles in molten
  metal (Xiaochun Li's group), built from the papers' own figures.
- [`edison/`](edison/): 19 first-wave Edison tasks (2 `LITERATURE_HIGH`, 13 `LITERATURE`, 4 `PRECEDENT`) and a
  5-task second wave on the three strongest pitches. Digests of every answer are in
  [`edison/digest.md`](edison/digest.md).
- [`papers/`](papers/README.md): the papers this rests on, listed by DOI. The full texts stay in the private
  repository.


## Bottom line

The long-standing challenges are real and old, and the table below dates each one. The first-wave Edison
answers, checked against the papers, all point the same way. Almost every challenge has already been
demonstrated in at least one alloy:

- crack-free 7075 and 6061 (Martin 2017)
- ODS without ball milling (GARS, GRX-810, cast ODS Al in 1995)
- atomized powder with embedded TiB₂ (Chen 2017)
- scrap-derived LPBF powder (Monti 2025)
- an Al alloy designed with CALPHAD plus Bayesian optimization, made into powder and printed by LPBF
  (Taheri-Mousavi, Hart, Olson et al., [arXiv 2406.17457](https://arxiv.org/abs/2406.17457), *Adv. Mater.* 2026).
  Edison says the powder came from ultrasonic atomization with AMAZEMET; the abstract doesn't say.

What has stayed open for decades is the transferable part: a measured, predictive rule for how the state built into a
powder particle survives or steers consolidation, across a range of compositions. That state means what is
dissolved in the particle, what is embedded in it, and what forms on its skin. The roadmap answer reached the
same place on its own: "no transferable design framework that predicts precursor selection, reaction kinetics,
dispersion, phase selection, and printability across broad alloy families" (Edison `00b`, its strongest 6.1
fit). That matches Marx's "maybe there's a material we can't currently print, how do we make it printable? ...
for a range of compositions?" The atomizer and the closed loop are the instrument for building that rule. The
rule itself is the science.

One physical fact shapes every pitch. Laser powder bed fusion fully remelts the powder, so fine microstructure
made in the droplet does not survive into the part (Edison `04`, `07`, `13`). What does survive is:

- composition
- particles embedded in the powder (nucleants, dispersoids)
- the oxide or reaction layer on the particle

To keep droplet-made phases themselves, consolidate in the solid state, for example by cold spray or extrusion.

## The set of long-standing challenges, feedstock first

"Still open" is the part that survives Edison's checks; the feasibility versions are mostly done. Fit is for this
lab: rePowder with induction only (Al, Mg and Cu alloys up to about 1300 °C), OT-2, cameras, robot arm, Bayesian
optimization, and LPBF through a partner. The papers are listed in [`papers/`](papers/README.md) and the per-challenge digests are
in [`edison/digest.md`](edison/digest.md).

| Challenge | Open since | What is actually still open | Fit |
|---|---|---|---|
| **1. Dense nanoparticle and oxide dispersions made through the liquid** (metal matrix nanocomposites; ODS without ball milling) | Sintered aluminum powder (SAP, Al with its own oxide as the dispersoid) in the 1950s; Benjamin's 1970 mechanical alloying became the workaround. Lin et al. 2019: "a long-standing problem". | A retention law from melt to film to droplet to powder to part. Liquid routes stay coarse and sparse: GARS ODS by LPBF reaches 1.7×10²⁰ m⁻³ at 17–57 nm, against about 10²³ m⁻³ at 1–5 nm for milled ODS (Saptarshi 2022). Dense composite melts can't be gas atomized (Lin 2019). The first rePowder try, with 20 vol% micron SiC, kept only a few percent and clogged the outlet (Jedynak 2024). | **High.** Sonotrode film plus in-flight freezing |
| **2. Particles pushed versus engulfed by a solidification front** | Uhlmann, Chalmers and Jackson 1964 | A capture law with measured parameters, for nanoparticles in rapidly freezing real alloys. No dataset gives engulfed fraction against droplet diameter with measured cooling rates (precedent `p4`). | **High**, with a caveat: droplet size does not fix front velocity, and one levitation study saw flat engulfment over 0.1–4 m/s |
| **3. The skin on reactive-metal powder: defect, or resource?** | SAP (1950s); Campbell's bifilms (1990s on, still debated); Anderson and Foley 2001 | A transferable "skin-to-outcome" rule: can droplet atmosphere and thermal history select the chemistry, continuity and fate of the film, not just minimize oxygen (Edison `06`) | **High.** Atmosphere control. nm-scale films need partner XPS and TEM |
| **4. Reactive synthesis and reactive sintering of metals** | Self-propagating synthesis since the late 1960s; Sercombe and Schaffer, *Science* 2003 (Al reacts with N₂ to form an AlN skeleton) | Predicting the reaction pathway, bonding and defects from particle architecture under fast heating. Dense, printable reactive Al composites already exist. | **Medium-high.** Marx named it. Aluminide products are out of the temperature range, so here it means Al-matrix in-situ composites. N₂ atomization alone does not make AlN in flight. |
| **5. Printability of crack-prone alloys across compositions** | Decades of hot cracking in welding (Sokoluk 2019: "a long-standing issue" for 7075); Martin 2017: "the vast majority of the more than 5,500 alloys in use today cannot be additively manufactured" | A composition-general, blind-tested criterion. Fixes so far are alloy-specific, and "2xxx/6xxx/7xxx cannot be printed" is now too strong. | **Medium-high** for Al; needs the LPBF partner |
| **6. Impurity-tolerant alloys and scrap-derived feedstock** | As old as recycling; Raabe, Tasan and Olivetti, *Nature* 2019; Raabe et al. 2022 | Engineering impurity phases that transfer across compositions, verified after consolidation. "More cooling eliminates β-Al₅FeSi" is not a general law. | **High** for Al. Ranked first by importance in the open-ended answer; fits Army expeditionary needs |
| **7. Keeping rapidly solidified (metastable) structures in a bulk part** | Duwez 1960; 1980s rapid-solidification Al | Predicting phase selection droplet by droplet and carrying it into a bonded part. Bulk retention by extrusion was already shown in the 1980s and 2000s. | **High** as an instrument (sieved droplets); consolidation needs a partner |
| **8. Aluminum that holds strength at 250–400 °C** | SAP in the 1950s; Al-Fe-V-Si in the 1980s; L1₂ Al-Sc-Zr-Er alloys | Creep, ductility and reproducible printing in one alloy. "No Al alloy is useful at 250–400 °C" is false. | **High but crowded** (Oak Ridge, Northwestern, MIT). Better as the application target of 1 or 3 |
| **9. Affordable small-batch powder that predicts production powder** | Anderson, White and Dehoff 2018: "experimental alloys should be readily available in affordable small batches of high quality powder feedstocks" | When rapidly made powder is representative of production powder, and why | **Enabling only.** Novelty claims for ultrasonic atomization plus Bayesian optimization "would not survive" (Edison, citing the MIT 2026 alloy-design work) |
| **10. The physics of atomization itself** (gas porosity, satellites, droplet thermal history; for ultrasonic atomization, waves versus cavitation) | Lang 1962; Lierke and Grießhammer 1967 | Waves versus cavitation in molten films (Priyadarshi 2024 imaged cavitation; a 2025 vibrating-film study saw no bubbles), and the thermal history of small oxidizing droplets | **Medium.** It is NSF's question, so tie it to a materials outcome |
| 11. Fine, cohesive powders | Long-standing in powder metallurgy; studied in metal AM for about a decade | Surface state → contact forces → layer mass → part | Low to medium (fluidized-bed idea); mostly 6.2 |
| 12. Dense non-oxide ceramics | Pressure-sintered SiC, 1956 | Placement of additives versus conversion and pore connectivity. Dense pressureless SiC and printed Si-SiC already exist. | Low; outside the temperature range |
| 13. Phases that normally need extreme pressure, made at 1 atm (for example high-nitrogen steels) | Simmons 1996 | Kinetic trapping of more than 1 wt% N at 1 atm | Low for now; needs steel melting. Al-N is only a stand-in |

## The overarching challenge, in one paragraph for Marx

> Since sintered aluminum powder in the 1950s and mechanical alloying in 1970, the best structural metals have
> depended on what is built into the powder: dissolved solute, embedded particles, and the oxide on every
> particle's surface. Each fix has worked for one alloy. Zr nucleants made 7075 printable. GARS and GRX-810
> skipped ball milling. Atomized Al-TiB₂ kept its particles inside the powder. There is still no measured,
> transferable rule for how that built-in state is captured during atomization and what it does during
> consolidation. As a result the dispersions we can make through the liquid are hundreds of times sparser
> than milled ODS, and "make it printable" still has to be solved one composition at a time. We propose to
> measure that rule directly. An ultrasonic atomizer gives droplets of controlled chemistry, atmosphere and
> size in 100 g batches, and closed-loop experiments locate the boundaries: captured versus rejected, film versus
> dispersoid, printable versus cracked.

## Three riskier feedstock pitches (the third and fourth slots of his research menu)

Each one has a second-wave Edison deep dive; its findings are summarized after the three pitches. Task ids are in
[`edison/tasks-wave2.json`](edison/tasks-wave2.json).

**A. A designed particle inventory inside every powder particle** (challenges 1 and 2, payoff in 5 and 8). *Can a
vibrating melt film plus in-flight freezing set a predictable, size-resolved inventory of embedded particles in Al
powder, one that persists through printing?*

- **Start with:** an in-situ TiB₂ master alloy (Al-5Ti-1B) or TiC. These particles are wetted and already
  embedded, which avoids the dry-nanoparticle wetting problem.
- **Decisive measurement:** a full mass balance (charge, residue, plate, every sieve bin) plus where the particles
  sit by size bin: inside grains, at grain boundaries, or at the surface.
- **Controls:** particle-free melt; varied amplitude at a fixed size bin.
- **Prior art to cite and beat:**
  - Jedynak 2024: micron SiC on an induction rePowder; segregation and clogging
  - Chen 2017: gas-atomized Al-Cu-Mg with 7.6 wt% in-situ TiB₂, sieved by size, capture never measured
  - Lin 2019
  - Pohlman 1974: ultrasonic powdering of Al, with an Al/Al₂O₃ mention known only secondhand
  - Sen 2026: an ultrasonic-atomization route to ODS Fe-Cr, text not obtained
  - Li's ARO-funded casting work (W911NF-14-1-0644, confirmed in Cao et al. 2019). Position this pitch as the
    feedstock step that work did not have.
- **Thrusts:** 2 ("ultrasonic arrangement") and 1 (capture and phase selection).

**B. The powder's skin as a designed reactant (SAP revisited)** (challenges 3 and 4, payoff in 8). *Can droplet
atmosphere and thermal history choose the chemistry, continuity and fate of the oxide or nitride film? Can
reactive consolidation turn it into a designed dispersoid network?*

- **Decisive measurement:** at equal bulk oxygen, continuous versus discontinuous films, then where the
  oxide sits and what phase it is after a fixed consolidation.
- **Precedents:**
  - SAP
  - Sercombe and Schaffer 2003
  - Anderson and Foley 2001
  - Lienhard et al. 2020
  - ARL/ARO-funded work on native oxide in impact bonding (Hassani-Gangaraj 2019, per Edison)
  - the GARS density gap
- **Risks:**
  - The nm films need partner XPS and TEM.
  - O₂ would also oxidize the Mo sonotrode.
  - AMAZEMET has not cleared reactive gases.
  - Edison found that N₂ in the atomizer alone does not make AlN in flight.
- **Fit:** directly answers Marx's interest in reactive sintering, and covers "phases ... at 1 atm" in thrust 1.

**C. Tramp iron as a strengthener in scrap aluminum** (challenges 6 and 7). *At fixed Fe-Si-Mn, does droplet
size switch which Fe phase forms, or only shrink it? And does that choice survive remelting?*

- **Design:** sieved, size-fractionated powder; Mn and Sr as positive and negative controls; cold spray (which
  preserves powder phases) versus LPBF (which erases them).
- **Precedents:**
  - Juarez-Islas, Zhou and Lavernia 1999: Al-Fe atomized by size
  - Abul 2022: drop tube
  - Monti 2025: scrap-made LPBF powder
  - the WPI, ARL and MolyWorks Ti armor scrap to cold-spray powder work
- **Army angle:** expeditionary manufacturing from scrap.
- **Risk:** it reads as applied unless framed as phase selection.

### What the second Edison wave added

The second wave was five tasks, run 16:36 to 17:08 UTC. Answers are in [`edison/results/`](edison/results/),
files `w2-*`.

**The generic decisive experiment for "does the feedstock state survive?"** comes from the scrap answer, `w2-3`,
and works for every pitch:

1. Split one assayed, prealloyed melt.
2. Atomize half. Give the other half the same powder, annealed so its phases coarsen without remelting.
3. Sieve both to the same cut, and confirm chemistry, oxygen and surface condition match.
4. Print paired coupons on one build plate with identical parameters.

If the parts differ, the powder carries a memory into the part. If they don't, the laser resets the material,
and composition alone decides the outcome. Either result is publishable 6.1 science. The trivial explanations
to rule out are powder size, flow, oxygen and laser energy.

**Pitch A, embedded particles (`w2-1`, `w2-p5`):**

- **The quantitative ceiling to beat.** Edison found no verified atomized powder with more than about 5 vol% of
  dispersed nanoparticles in an Al, Mg or Cu matrix, by any atomization method:
  - Chen 2017: about 4.8 vol% TiB₂, calculated from 7.6 wt%
  - Xie 2020: 7075 with TiB₂, 4.2 vol%
  - Mistrini 2022: reached only 2.6 wt% of a 7 wt% target, because borides sedimented and clogged the nozzle
  - Patent WO2025219555A1: claims 15 vol% TiB₂ in powder made by electrode-induction gas atomization, but the
    particles are micron-scale
  - Lin 2019 reached 35 vol% TiC only with a salt-flux route, not by atomization
- **Rheology bound (Edison's inference, Krieger–Dougherty, maximum packing fraction 0.5).** Relative viscosity is
  about 1.3, 1.9, 3.1, 7.5 and 18 at 10, 20, 30, 40 and 45 vol%. So 10–20 vol% is plausible, 20–30 vol% is risky
  but testable, and 40 vol% and above is implausible. A 10× higher viscosity takes the Ohnesorge number for
  molten Al from about 0.003–0.01 to 0.03–0.1, which damps capillary breakup. Yield stress from particle
  networks may set in earlier, and has to be measured.
- **Which particles.** TiB₂ and TiC are the robust choices. SiC reacts to form Al₄C₃ above about 940 K. Most oxides
  and nitrides wet poorly.
- **STIR go/no-go at month 3.** At 10–20 vol% TiB₂, more than 90% of powder particles keep a sub-micron dispersion,
  and the film still ejects droplets.

**Pitch B, the skin as a designed reactant (`w2-2`, `w2-p6`):**

- **The full chain has not been shown.** That chain is: an atmosphere-set shell on atomized Al, turned into
  shell-derived dispersoids in an AM or field-assisted-sintered Al part. The nearest precedents:
  - GARS by Rieken 2011: Fe matrix, then HIP
  - Haynes, Walcher and Balog, US9551048B2: native Al skins redistributed into nano-Al₂O₃ by extrusion
  - Sweet 2014: SPS of Al
  - Sorci 2021: Al₂O₃ added after atomization
- **Prior art to address head-on: Lou, EP3565681B1.** It teaches O- or N-rich shells grown during atomization for AM
  powder. Al is listed, but the examples are stainless steel.
- **The risk that could sink it.** The Haynes patent reports that atomization atmosphere barely changes the oxygen
  content of Al powder, and that specific surface area, meaning particle size, controls it. Edison estimates that
  ppm-level O₂ grows only 2–5 nm of oxide during flight, so a designed shell needs percent-level O₂.
- **More failure modes:**
  - The amorphous-to-γ-Al₂O₃ crystallization (density 2.4 to 3.66 g/cm³) cracks the shell.
  - Mg turns alumina into spinel.
  - A continuous shell means more dispersoid but weaker bonds between particles. That is the fundamental tension.
- **Decisive test.** Atomize in UHP Ar, in Ar + 0.5% O₂, and in Ar + N₂ with a little O₂. Consolidate all three by
  the same SPS. Measure interparticle bond fraction, shell phase and continuity (TEM/EELS), tensile elongation,
  and 300 °C nanoindentation creep. The month-3 gate is whether the atomizer can produce reproducibly different
  shells at all. If it can't, pivot to growing shells after atomization.

**Pitch C, scrap Al (`w2-3`):**

- **Frame it as a falsification study:** when does Fe stay in small, tolerable features after two solidifications
  (atomization, then laser)? Use the split-melt test above.
- **Army scrap-to-powder is not new.** ARL evaluated MolyWorks' containerized mobile foundry making AM powder from
  battlefield scrap, including mixed Al (Pepi, Zander and Gillan, JOM 2018). The new part is the phase
  engineering.
- **Watch out:** printed Al-Si is not crack-free just because it is dense. Hyer et al. 2021 have cracked coupons at
  more than 99% density, and two of its coauthors are DEVCOM ARL scientists.

**Not to pitch as the headline:**

- high-temperature Al on its own (crowded, and LPBF erases powder structure)
- "autonomous ultrasonic atomization for alloy discovery" (the MIT group already went from Bayesian design to powder to LPBF in 2026)
- "first to atomize a composite melt" (centrifugal Al/SiC 2007; Jedynak 2024)
- spreading powder below 20 µm
- dense ceramics or high-nitrogen steels with this equipment

## What ARO and ARL already fund nearby

Only Li's award was confirmed in a paper's acknowledgments. The rest come from Edison and still need checking.

| Award | Work |
|---|---|
| ARO W911NF-14-1-0644 | Xiaochun Li, UCLA: nanoparticle-enabled metals by casting (Cao et al., *Sci. Adv.* 2019). **Confirmed.** |
| ARO W911NF-18-1-0129 | Dunand, Northwestern: ODS Ni; 0.5 wt% Y₂O₃ cut the creep rate 8–10× at 800 °C |
| DEVCOM ARL W911NF-19-2-0092 | Glerum and Dunand: reactive elemental Al-Sc-Zr blends in LPBF |
| ARO MURI W911NF-25-2-0164 | Pollock: printability of superalloys |
| ARL W911NF-15-2-0034; ARO ISN W911NF-18-2-0048 | Hassani-Gangaraj: native oxide and impact bonding |
| ARO W911NF1910097; DEVCOM ARL W911NF2020256 | Al7075 with boron nitride nanotubes, by spark plasma sintering |

## Corrections to earlier notes in this issue

- **Atomizing a particle-laden melt is not new.** Earlier comments said nobody had combined cavitation dispersion
  with in-flight freezing. Jedynak et al. 2024 atomized an AlSi9Mg melt carrying 20 vol% micron SiC on an
  induction rePowder. Retention was poor, and segregation and clogging were the failure modes. The open version
  is nanoparticles, with measured retention and capture.
- **Cavitation in the film is contested.** It was imaged in one synchrotron study (Priyadarshi 2024), and a 2025
  vibrating-film study saw none. The slide now says so.
- **Droplet size is not a cooling rate.** Frequency sets droplet size (d ∝ f^-2/3) but not a known cooling rate,
  and there is no validated temperature history for small oxidizing droplets. The "10³–10⁵ K/s" used earlier is an
  estimate.
- **ODS without milling is done; the dispersion density is not.** The open part is reaching milled-ODS dispersoid
  size and density.

## How this was done

- **Edison.** 19 first-wave tasks ran concurrently: 2 `LITERATURE_HIGH`, 13 `LITERATURE`, 4 `PRECEDENT`. All
  answers are in [`edison/results/`](edison/results/). Queries come from
  [`edison/build_queries.py`](edison/build_queries.py); submit and fetch with `scripts/edison/batch.py`. A
  second wave of 5 tasks, all fetched, covers pitches A, B and C.
