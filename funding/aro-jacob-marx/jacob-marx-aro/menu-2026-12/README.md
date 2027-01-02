# A research menu for Jacob Marx (ARO 0013), December 2026

> **Public copy for DAL (Dec 15, 2026).** The reply draft and the funding-tracker note are left out, along with the lines that pointed to them.
>
> **Numbers from PR 457.** Each number below that comes from DAL's feedstock-mechanisms evidence (issue 456) links to its
> figure in [`feedstock-mechanisms/`](../../../../feedstock-mechanisms/README.md). All of them were checked against that PR's final data on Dec 15, after the
> corrections at 75bf07b. They all matched, so none was changed.

Jacob Marx manages ARO's Synthesis and Processing of Materials program (topic ARL-BAA-0013). On
Dec 15, 2026 he answered Sterling's Dec 5 question ("the STIR, an Early Career Program white paper
on the same question, or neither for now?") with:

> I've had a chance to review the STIR topic and do not believe it would be a good fit at this time.
> I still think there are potential overlaps with the program and look forward to keeping the
> conversation going if you had any additional ideas you'd like to discuss.

This folder is the next step: the menu he asked for on Oct 6, with four new ideas. Two sit squarely
in his program and two are high risk.

| File | What it is |
|---|---|
| [`baird-aro-research-menu-2026-12.pdf`](baird-aro-research-menu-2026-12.pdf), [`.pptx`](baird-aro-research-menu-2026-12.pptx) | The 6-slide menu (16:9). Titles 32 pt, all other text 24 pt; the speaker notes hold the details below |
| [`previews/`](previews) | PNG preview of each slide, rendered by LibreOffice from the PPTX |
| [`deck/`](deck) | `make_figures.py` (the four drawn figures), `make_deck.py` (the PPTX), `figs/` (figures and the cropped lab images, with [provenance](deck/figs/README.md)) |
| [`edison/`](edison) | The Edison queries and the four results that came back (literature checks behind ideas 1 to 3) |
| [`routes/`](routes) | The live ARL BAA topic list as of Dec 15, 2026 (79 topics) and the text of the 13 topics this menu touches |

## 1. Why pitch A probably missed

His reply gives no reason, so **everything in this section is inference**. It sets the white paper
as sent on Oct 13 ([`stir-white-papers/`](../stir-white-papers/README.md), pitch A: "A Designed Particle Inventory in Every Powder
Particle") against his Oct 6 words (Sterling's notes on the recordings, summarized in
[`../../FEEDBACK.md`](../../FEEDBACK.md)) and his 40-award portfolio ([`portfolio/`](../portfolio/README.md)).

1. **It read as a study of a process.** The month-3 gate measured process performance: boron mass
   balance within ±10 %, at least half the charged particles reaching the powder, position per
   bin within ±10 %. The no-go deliverable was "the first measured loss budget for this process."
   On Oct 6 he asked whether the work solves a problem "through [reactions], or is it a
   process-based solution?", and he wanted AM as "the tool in the pathway, but not the end-all,
   be-all that we're just solving and trying to make incrementally better."
2. **It sat next to the ODS framing he had set aside.** It put ceramic particles into aluminum
   droplets, had a 10 to 20 vol % arm, and its Army paragraph named dispersion-strengthened alloys.
   On ODS he had said: "I don't think it's a good fit for the program right now, for, like, my side."
3. **The core physics is old, and his program has funded the neighbor twice.** Whether a front
   pushes or engulfs particles has been studied since the 1960s. ARO already funded ultrasound plus
   particles in aluminum: Li, W911NF-14-1-0644 (UCLA), and Agarwal, W911NF-19-1-0097 (FIU,
   ultrasonic-cavitation processing maps). The paper cited both.
4. **One material system.** Aluminum with ceramic particles, plus a single copper transfer test in
   months 7 to 9. He had asked for "problem statements that are more than just individual" and
   "so much broader than just a single material system."
5. **It didn't take either direction he offered.** On the feedstock side he suggested "maybe
   there's a material we can't currently print, how do we make it printable? ... for a range of
   compositions," and, for metals, "a reactive sintering type process." Pitches B (the oxide skin as
   a reactant) and C (tramp iron in scrap aluminum) were closer to those two, but weren't sent.
6. **It skipped the menu step.** He asked for a research menu. He got one finished STIR, so he could
   only answer yes or no to one idea. His reply invites "additional ideas."
7. **The risk was in the engineering, not the science.** The open question was whether the
   particles would survive the process. He placed risk elsewhere: "what's an overarching,
   long-standing challenge ... that we could overcome? Because I think that's where you can
   introduce some risk."
8. **No "why now."** The Army paragraph was generic, and he had asked directly: "Why do we need this
   answer now, given everything else that's going on?" ARO's FY2025 summary of his program names
   "predictive control of grain growth" and "ultrafast non-equilibrium processing" (ARO Year in
   Review FY2025, PDF p. 58). Pitch A offered a measurement, not predictive control.

What can't be inferred: whether "at this time" reflects budget or timing as well as fit. For
scale, about 30 % of the white papers ARO PMs receive from universities go on to full proposals
(ARO Year in Review FY2025, PDF p. 14).

## 2. The menu

All four ideas use the lab's ultrasonic atomizer as an instrument, not as the product: the sieve
cuts of one run are samples that froze at different rates (about 3×10³ to 4×10⁵ K/s for 20 to
250 µm bronze droplets in the lab's droplet model, a simulation: [figure B](../../../../feedstock-mechanisms/README.md#b-phase-selection-predicted-for-each-powder-observed-only-at-the-surface-so-far) and
[`droplet_model.csv`](../../../../feedstock-mechanisms/data/droplet_model.csv)). Each idea is asked across at least
two alloy families, and each was checked against his 40 awards (section 3).

| No. | Question (material-agnostic) | Where it sits | Award type | Best topic | Fallback topics |
|---|---|---|---|---|---|
| 1 | When does the state a droplet froze into decide the path it takes on reheating, and can one kinetic model, started from the measured state, predict it across alloy families? | Core: thrust 1, prior phase → transformed phase | **ECP** (3 years, theory + simulation + experiment) | 0013 Marx | 0012 Materials Design (Runnerstrom) |
| 2 | What decides whether a powder's native oxide film dissolves, breaks up, reacts or persists during consolidation, and do two ratios predict it across metals and routes? | Core: interactions during processing; his "reactive sintering" | **SI** (or ECP if he prefers this one) | 0013 Marx | 0067 Reactive Chemical Systems (Berry), 0001 Mechanical Behavior (Cole) |
| 3 | Can the field dependence of a nucleation rate count the atoms in a critical nucleus? | High risk: thrust 1 "new means of manipulating," thrust 2 "electromagnetic field interactions"; his 9 T hot press | **SI** with the press team (a STIR can't use outside facilities) | 0013 Marx | 0003 Physical Properties of Materials (Qiu) |
| 4 | How much of a harmful impurity can fast freezing make harmless, and can CALPHAD plus nucleation kinetics predict the boundary across compositions? | High risk: his "material we can't currently print ... range of compositions" | **STIR** (runs on BYU equipment alone) | 0013 Marx | 0077 Invincible Materials (Behler, ARD), 0107 Applied (Manning) |

### Idea 1. What the frozen state passes on (core, ECP)

![slide 2](previews/slide-2.png)

- **Question.** Rapid solidification leaves a metastable starting state: retained β′ martensite in
  nickel-aluminum bronze (NAB), or Fe and Zr held in solution in aluminum. When does that state,
  rather than the composition, decide the decomposition path on reheating? Can one kinetic
  framework, started from the measured state, predict both families?
- **Prior work and where it stops** (Edison check 01):
  - Alloy by alloy, the AM state changes aging: AlSi10Mg (Van Cauwenbergh 2021,
    doi:10.1038/s41598-021-85047-2), maraging steel (Kürnsteiner 2017,
    doi:10.1016/j.actamat.2017.02.069), DED IN718, and LPBF NAB, which is mostly β′ and showed a
    "poor response" in DSC at about 350 °C (Guerra 2023, doi:10.3390/met13030459).
  - Sieve fractions have served as starting states for one alloy at a time: duplex stainless powder
    with δ/γ of 0.64, 0.28 and 0.20 for 20–50, 50–100 and 125–250 µm (Kateusz 2023,
    doi:10.1007/s43452-023-00782-9); CuCr (Correia 1997, doi:10.1016/S1359-6454(96)00142-5);
    Al–Cr (Adkins 1989).
  - The frameworks stop short. CALPHAD + Scheil printability maps (Beese's, in his portfolio) end
    at solidification. Precipitation (KWN) codes start from a supersaturation the user gives them
    (TC-PRISMA; kawin, doi:10.1016/j.actamat.2023.118988), but they can't treat eutectoid or
    martensitic reactions such as β′ → α + κ, which is where the starting state should matter
    most.
  - The DAL [precedent check](../../../../feedstock-mechanisms/README.md#novelty-claims-and-what-edison-found) (issue 456) found no size-resolved phase map across two or more alloy
    families from one ultrasonic atomizer. The closest by sieve class is centrifugal Fe–Si–B
    (Cegarra 2025, doi:10.3390/ma18030510); the check lists three other near misses.
- **Hypothesis.** The starting state matters when reheating offers competing reactions, and a model
  initialized from the measured state (retained solute, phase fractions, κ seeds) predicts the path.
  Where only one reaction is available, the cuts converge. That is the counterexample to beat: M789
  steel ages to the same peak from as-built and solutionized states (Morri 2023,
  doi:10.3390/met13091552). Prediction: NAB's fine and coarse cuts temper along different sequences,
  and Zr retained in fine aluminum cuts changes which precipitate wins.
- **Theory.** A criterion for when the starting state should matter: driving forces and nucleation
  barriers of the competing reactions as functions of retained supersaturation.
- **Simulation.** CALPHAD-based precipitation kinetics for the diffusional reactions, and phase
  field for tempering of β′, on BYU's supercomputer. Bayesian calibration of interface energy and
  nucleation-site density across cuts uses the lab's Bayesian optimization work and would test
  whether the same parameters transfer between families.
- **Experiment.** Atomize, sieve into 20–45, 45–63, 63–106 and 106–250 µm. Measure each starting
  state (XRD, EBSD, EDS, DSC). Then run interrupted aging and DSC at several heating rates. Laser
  tracks, from a collaborator now or a desktop LPBF later, would add a faster state.
- **Army relevance and why now.** Parts made from powder (AM, HIP, cold-spray repair) are heat
  treated with schedules written for castings and wrought stock. If the frozen state picks the path,
  a heat treatment that works on a casting can fail on a printed part. NAB is a marine and vehicle
  alloy. AM parts are being qualified now.
- **Lab today.** Oct 27 run k7m2q9 left 187.973 g under 63 µm and 827.063 g at 64–250 µm, together
  with the Oct 28 run ([evidence table](../../../../feedstock-mechanisms/README.md#evidence-table), NAB sieve weights). No cross-sections yet. The 36-run aluminum campaign ([DAL 277](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277)) includes an
  Al–1.9Fe–1.0Mg–1.0Zr seed. The Thermo-Calc license is unsettled, and pycalphad covers NAB
  (simulation).
- **Preliminary data** (DAL issue 456, Dec 15,
  [figure B](../../../../feedstock-mechanisms/README.md#b-phase-selection-predicted-for-each-powder-observed-only-at-the-surface-so-far); simulation and literature, no phase measured
  yet):
  - The lab's droplet model puts the bronze lot's D10–D90 (35–72 µm) at 4×10⁴–1×10⁵ K/s. That is
    40–100× the ~10³ K/s above which NAB keeps β′ martensite (Guerra 2023; Kuprienko 2025), while
    equilibrium CALPHAD predicts α + κ.
  - Taken at face value, even the coarse end by mass (volume D90, 208 µm) cools at about 5×10³ K/s.
    But a model of this kind overpredicted measured rates by 10–12× over 20–200 µm (Gianoglio 2021; figure B's
    [caveats](../../../../feedstock-mechanisms/README.md#b-phase-selection-predicted-for-each-powder-observed-only-at-the-surface-so-far)).
    At a twelfth of this model's rate, particles above ~130 µm would cool below 10³ K/s, and α + κ
    could appear at the coarse end of the 64–250 µm cut. So the two cuts may differ in how much β′
    they keep, not whether they keep it.
  - DAL's next step is XRD of the three sieve cuts (about two days; row 2 of the
    [next-experiment list](../../../../feedstock-mechanisms/README.md#next-experiments-fastest-first)). That is also this idea's first measurement.
  - Composition matters as much as size ([figure S1](../../../../feedstock-mechanisms/README.md#s1-composition-within-specification-supplementary-simulation-only),
    simulation; directions, not numbers). Within C63000's own specification, the Scheil α fraction
    runs from 0 to 0.3, mostly with Al, and the lot's EDS Al (9.2 ± 2.4 wt %) spans the whole window.
    So cuts of one melt are the clean comparison, and each lot needs bulk chemistry by ICP (row 2b of the
    [next-experiment list](../../../../feedstock-mechanisms/README.md#next-experiments-fastest-first)). Whether
    composition also shifts between sieve cuts is not yet measured.

### Idea 2. The fate of the powder's skin (core, SI)

![slide 3](previews/slide-3.png)

- **Question.** When metal powder is consolidated, what decides whether its native oxide film
  dissolves, breaks up into dispersoids, reacts into a new phase, or persists as a weak
  prior-particle boundary? Do two ratios predict the fate across metals and routes: contact strain
  over the strain the film survives, and time at temperature over the time to dissolve or react the
  film?
- **Prior work and where it stops** (Edison check 02, novelty rated high). Each fate is known in
  its own system:
  - films that persist at prior-particle boundaries in HIPed Ni superalloys;
  - oxide fracture and jetting in cold spray (Hassani-Gangaraj, Schuh and coworkers);
  - an oxide-percolation threshold for cold-spray bonding (Dinujaya 2026, preprint);
  - nitridation of aluminum powder in N₂ (Sercombe and Schaffer).

  No map spans fates, metals and routes. Nobody has characterized the film on atomized aluminum
  bronze, which likely mixes stable Al₂O₃ with reducible Cu oxides (inference). The DAL precedent
  check (issue 456, [novelty table](../../../../feedstock-mechanisms/README.md#novelty-claims-and-what-edison-found)) found no size-resolved oxide measurement on ultrasonic powder traced into parts.
- **Hypothesis.** The two ratios place each powder-and-route pair in one of four fates.
  Thermodynamics (CALPHAD) decides dissolve versus react once there is time.
  - Aluminum: Al₂O₃ persists unless strain breaks it; with Mg it can react to spinel, and in N₂ to
    AlN.
  - Copper: Cu₂O dissolves or reduces.
  - Bronze: a mixed case.
- **Theory.** Thin-film fracture under contact strain, and dissolution and reaction kinetics.
- **Simulation.** CALPHAD for which reactions are allowed. Contact strains come from DEM. The lab
  already runs a 3.6-million-particle powder DEM on the supercomputer.
- **Experiment.** Film thickness by XPS depth profile and oxygen by inert-gas fusion, per sieve cut.
  Consolidate by hot press (the 9 T press with the field off is one option), sintering in N₂, and,
  with collaborators, extrusion, HIP and cold spray. Then FIB and TEM of the boundaries, plus bend
  tests for boundary strength.
- **Army relevance and why now.** Cold-spray repair and solid-state AM (additive friction stir
  deposition) depend on breaking these films. HIPed parts fail at them. Turning the film into a
  reactant would make the boundary a strengthening phase: the reactive-sintering direction he
  raised. Keep the framing away from ODS.
- **Lab today.** NAB and aluminum powders. No oxygen or film measurements yet.
- **Preliminary data** (DAL issue 456, Dec 15, [figure C](../../../../feedstock-mechanisms/README.md#c-the-oxide-skin-where-the-oxygen-would-come-from-and-why-it-matters-for-lpbf)):
  - The SEM shows a bright, patchy surface layer on the bronze particles (measured; [figure B](../../../../feedstock-mechanisms/README.md#b-phase-selection-predicted-for-each-powder-observed-only-at-the-surface-so-far),
    panel B4). It is not yet identified: oxide or condensate. Slide 3's caption says so.
  - In two of the four runs where chamber O₂ was also read during the pour, it rose 7–10× (6063: 19
    to 140 ppm; NAB: 24 to 240 ppm; measured). So the skin is set in flight, and the run logs
    under-record it.
  - The two oxygen sources scale differently with size (simulation). A native film goes as 1/d, and
    in-flight pickup is flat, so oxygen by sieve cut tells them apart.
  - No lot's oxygen has been measured ([figure E](../../../../feedstock-mechanisms/README.md#e-evidence-map)). DAL plans inert-gas fusion on the three NAB cuts
    (row 4 of the [next-experiment list](../../../../feedstock-mechanisms/README.md#next-experiments-fastest-first)).

### Idea 3. A field that counts atoms in a nucleus (high risk, SI)

![slide 4](previews/slide-4.png)

- **Question.** Can the field dependence of a nucleation rate measure the size of the critical
  nucleus in a solid? Nuclei are too small and short-lived to image, and the classical nucleation
  parameters are fitted, not measured.
- **Prior work and where it stops** (Edison checks 03 and 08, and web checks):
  - Fields do shift transformations: the bainite start moves up more than 40 K at 10 T (Ohtsuka,
    doi:10.1016/j.msea.2006.02.087), ferrite nucleation increases at 8 T (Zhang and Enomoto,
    doi:10.1016/j.jmmm.2009.07.072), and ORNL's 9 T thermomagnetic processing of cast aluminum
    alloys has been reported (doi:10.2172/1407745).
  - Copper alloys have been aged in high fields before:
    - Cu–30Co annealed at 10 T, which coarsened Co grains already present (Yasuda 2003,
      doi:10.2355/isijinternational.43.869);
    - Co precipitation in Cu under a field (Takeda, Wada et al., Mater. Lett. 98 (2013) 201,
      doi:10.1016/j.matlet.2013.02.040);
    - Cu–2Fe aged in a high field (Zuo et al., J. Alloys Compd. 662 (2016) 355,
      doi:10.1016/j.jallcom.2015.12.046).
  - So field aging is not new. Nobody has used a calibrated dose response to count the atoms in
    the critical nucleus. That rests on a search, not a proof of absence. Read the Takeda and Zuo
    full texts before claiming priority.
- **Hypothesis and theory.** The nucleation theorem (Kashchiev): ∂ln J/∂Δμ equals the number of
  atoms in the critical nucleus, n*. A field adds a magnetic term to Δμ only if the nucleus is
  ferromagnetic. For a superparamagnetic Co nucleus, J(B)/J(0) ≈ sinh(x)/x with x = n*·μ·B/kT, so
  a 0/3/6/9 T series gives n* without imaging the nucleus.
  - With an assumed 1.5 μB per Co atom at 600 °C, 9 T multiplies the rate by 1.05 (50 atoms),
    1.46 (150 atoms) or 11.5 (450 atoms). This is a calculation, not data.
  - Cu–Fe is the control. Coherent fcc Fe nuclei are paramagnetic at aging temperatures (Edison
    03), so a change there points to field effects on transport or interfaces, not on the driving
    force.
- **Simulation.** CALPHAD with magnetic Gibbs terms, a precipitation model with the field term, and
  atomistic magnetic interface energies.
- **Experiment.** Atomize supersaturated Cu–(1–3 at %) Co and Cu–Fe. Fine cuts hold the most solute,
  but rapid solidification doesn't guarantee a homogeneous solid solution, so verify by XRD and,
  where available, atom probe. Age at 0/3/6/9 T and 500–650 °C in the 9 T hot press with no load,
  so pressure is not a second variable. Count early-time precipitates by TEM and small-angle
  scattering, where Co gives magnetic contrast.
- **Army relevance.** He asked for ideas for this press on Oct 6 ("if you had ideas of what you'd
  want to do with something like that"). The idea also makes a field a measuring tool for
  nucleation in alloys.
- **Award type.** A STIR is ruled out: "Proposed research efforts must be 'stand alone' and not
  predicated on the use of any facilities other than those under the direct control of the
  applicant" (BAA, PDF p. 12). So this is an SI, planned with the press team.
- **Risk.** If n* is near 50 atoms the effect is about 5 % and hard to see. The field may also
  change diffusion, as reported for Fe–Cu at 5 and 10 T. Precipitates may not be pure Co. Press
  access is unconfirmed: I found no public record of the press.

### Idea 4. Impurity-tolerant feedstock (high risk, STIR)

![slide 5](previews/slide-5.png)

- **Question.** How much of a harmful impurity can fast freezing make harmless? Can CALPHAD plus
  nucleation kinetics predict the tolerance boundary across compositions?
- **Prior work and where it stops.**
  - Iron in recycled aluminum forms brittle plate-like β-Al₅FeSi. Manganese is the known chemical
    fix, because it switches the iron to compact α-Al₁₅(Fe,Mn)₃Si₂.
  - Laser melting tolerates high iron in designed alloys (Al–7Si–0.7Mg–2.8Fe, Mater. Sci. Eng. A
    2024; Al–8Fe–4Ce, Arcieri, Mater. Sci. Eng. A 2025).
  - Solid-state recycling handles 6063 with about 0.9 % Fe (PNNL friction extrusion).
  - No study maps iron tolerance against cooling rate across compositions, or predicts where the
    iron phase switches identity (web checks in place of the Edison checks that hit the credit
    limit).
- **Hypothesis.** Above a threshold cooling rate, iron stays in solution or forms fine metastable
  phases instead of β plates. The threshold rises with iron and falls with manganese, and CALPHAD
  plus a nucleation model predicts it.
- **Experiment.** 6063 plus 0.2 to 2 wt % Fe, with and without Mn, atomized and sieved (about 2×10³
  to 2×10⁵ K/s in the lab's droplet model, a simulation; [`droplet_model.csv`](../../../../feedstock-mechanisms/data/droplet_model.csv)). Identify the iron phases by SEM, EBSD and
  XRD, and run DSC. Add a corrosion screen on the lab's robotic cell (CubXL; its validation is due
  Jan 15). Scheil and equilibrium calculations run on the supercomputer, and the lab's Bayesian
  optimization picks the compositions.
- **Army relevance.** Expeditionary manufacturing from scrap (Pepi, Zander and Gillan, ARL, JOM
  2018), and an aluminum supply that doesn't depend on primary metal.
- **Why STIR.** Everything runs on BYU equipment, within nine months and $60,000.
- **Risk.** β may still form at high iron even at 10⁵ K/s. Iron held in solution may come out
  harmfully on a later heat treatment, which links this idea to idea 1.
- **Preliminary data** (DAL issue 456, [figure S1](../../../../feedstock-mechanisms/README.md#s1-composition-within-specification-supplementary-simulation-only), simulation):
  - The question starts inside the specification. For 24 compositions sampled within AA 4047,
    equilibrium CALPHAD puts β-AlFeSi plates first in 3, all at 0.72–0.79 wt % Fe.
  - 6063's path barely moves within its specification: second phases stay at 0.4–1.4 mol %. So iron
    added beyond the specification is the variable this idea would control.

## 3. Portfolio check (his 40 awards, [`portfolio/`](../portfolio/README.md))

| Idea | Nearest awards in his portfolio | Why the idea is distinct |
|---|---|---|
| 1 | Harmer and Rickman, TTT diagrams for grain-boundary transitions (W911NF-19-2-0093); Liaw, phase transformations and local order in HEAs (W911NF-19-2-0049); Beese, graded materials by AM with CALPHAD + Scheil (W911NF-23-2-0143); Manukyan, thermal history picks fcc or hcp Co (W911NF-23-1-0070); Schroers, nanomolding to make non-equilibrium phases (W911NF-23-1-0132) | None uses a rapidly frozen starting state as the variable for decomposition, and none reaches eutectoid or martensitic tempering. It adds the kinetics that Beese's map leaves out |
| 2 | van Benthem, electric fields in ceramic densification and grain growth (W911NF-12-1-0491, W911NF-16-1-0364); Dillon, grain boundaries in nanoscale sintering (W911NF-23-1-0406); Sciti and Zoli, liquid-phase sintering of UHTC composites (W911NF-22-2-0088); Manukyan, reduction and oxidation kinetics (W911NF-21-1-0045) | All are ceramics or reaction kinetics. None addresses the native film on metal powder, or a map across consolidation routes |
| 3 | Naleway, magnetic fields during freeze casting (W911NF-21-1-0062); Jayan, microwave fields (W911NF-17-1-0589); Raj, field-driven phase changes and flash sintering (W911NF-16-1-0200); van Benthem, electric fields | Fields act on ceramics or slurries there. None applies a magnetic field to solid-state nucleation in metals, or uses a field as a measurement |
| 4 | Beese (printability across compositions); Manukyan (LiCoO₂ regenerated from battery waste) | No award treats impurity tolerance of metal feedstock |

Also outside the 40, but ARO-funded and cited in pitch A: Li, nanoparticle-controlled solidification
(W911NF-14-1-0644). Ideas 1 to 4 don't use ceramic particles.

## 4. Routes

### 4.1 Does a STIR decline say anything about an ECP white paper on a different question?

No. The BAA (W911NF-23-S-0001, Amendment 04, open to Nov 20, 2027) has no rule about declines,
waiting periods, or a different idea going to the same PM. A white paper gets a recommendation, not
a verdict:

- "a recommendation will be provided to the applicant with either 'encouraged to submit a
  proposal' or 'not encouraged to submit a proposal' based on the review and availability of
  funding. A whitepaper is not required to submit a proposal. Proposals may be submitted at any
  time while this BAA is open." (PDF p. 6)
- "all proposals submitted under the terms and conditions cited in this BAA will be reviewed
  regardless of the recommendation received from the ARL TPOC, or lack of submission of a
  whitepaper." (PDF p. 26)
- ECP: open to those "who have held a tenure-track position at a U.S. institution of higher
  education for fewer than five years at the time of application"; "ECP awards will not exceed
  $120,000 per year for 3 years"; and "discussions with the cognizant ARO TPOC identified for a
  given topic is strongly recommended before submission of a whitepaper or proposal." (PDF p. 12)
  Sterling's tenure-track start of Dec 2025 keeps him eligible through Nov 2030
  ([`aro-arl-jacob-marx-stir-ecp-muri.md`](../../aro-arl-jacob-marx-stir-ecp-muri.md)).
- STIR: "rapid, short-term investigations to assess the merit of innovative new concepts in basic
  research"; "$60,000 or less"; "stand alone" on facilities "under the direct control of the
  applicant"; "completed within nine (9) months of award." (PDF pp. 11–12)
- Topics "should be viewed as suggestive, rather than limiting." (PDF p. 5)
- "Concurrent or later submission of the proposal to other organizations will not prejudice its
  review by ARL if ARL is kept informed of the situation." (PDF p. 29)
- ARO's own summary: "If a STIR effort produces promising results, the investigator may be
  encouraged to submit a proposal for longer-term funding options, such as an SI Program award"
  (ARO Year in Review FY2025, PDF p. 10). FY2025 had 17 ECP awards among 309 new agreements
  (PDF p. 14).

**Reading.** The decline covers one STIR idea. His own words ("look forward to keeping the
conversation going if you had any additional ideas") invite a different one. The practical path
is: send the menu, hold a short call, then write an ECP white paper on the idea he picks.

### 4.2 Other ARO and ARL topics for ideas he won't take

Source: the live ARL BAA topic list, retrieved Dec 15, 2026 ([`routes/`](routes)). Program names are
confirmed in the ARO Year in Review FY2025. Topics are listed with the TPOC the portal names; contact
details stay on the portal.

| Topic | Program | Listed TPOC | Fits | Topic text that fits |
|---|---|---|---|---|
| 0012 | Materials Design (ARO) | Evan L. Runnerstrom | Idea 1, modeling half | (program on engineered, designed materials) |
| 0067 | Reactive Chemical Systems (ARO) | James F. Berry | Idea 2 | "the interfacial activity/reactivity between dissimilar materials" |
| 0001 | Mechanical Behavior of Materials (ARO) | Daniel P. Cole | Idea 2 (boundary strength) | "exploiting interface/interphase interactions in heterogeneous materials" |
| 0003 | Physical Properties of Materials (ARO) | Joe X. Z. Qiu | Idea 3 | "influence of external stimuli such as light, magnetic field" |
| 0077 | Invincible Materials Research (ARL ARD) | Kris Behler | Idea 4 | "development of novel materials or feedstocks ... high through put techniques, machine learning" |
| 0107 | Academic Applied and Advanced Innovation (ARO) | Norman W. Manning | Idea 4, applied version | applied (TRL 3–6) topic |
| 0020 | Modeling of Complex Systems (ARO) | Robert S. Martin | Not this menu: the lab's BOFN/SAASBO work | |
| 0081 | Super-Materials Research (ARL ARD) | Victoria L. Blair | Weak: >1000 °C materials and "dissimilar material joints and interfaces" | |

Branch: per the FY2025 review, Mulugeta Haile is acting branch chief for Sciences of Extreme
Materials, Marx's branch. That review also says "research topics spanning multiple programs may be
co-managed" (PDF p. 10). So if he likes an idea that sits partly outside his program, ask him to
co-manage it rather than send it elsewhere cold.

## 5. Evidence

- **Edison** ([`edison/`](edison)): four of eight checks finished:
  - 01, starting state: novelty moderate to high;
  - 02, oxide-film fate: novelty high;
  - 03, field as a nucleation knob: field-assisted precipitation itself is low novelty; a
    calibrated test of nucleation theory is possibly high, but unverified;
  - 08, precedent: has anyone aged supersaturated Cu–Co at ≥5 T? Not conclusively; Yasuda 2003 is
    closest.

  The account returned "402 Payment Required" after these, so checks 04 (impurity tolerance),
  05 (reactive sintering), 06 (NAB open questions) and 07 (droplet size sets the aging path) were
  replaced by web searches. The DAL run's own Edison checks (issue 456, [novelty table](../../../../feedstock-mechanisms/README.md#novelty-claims-and-what-edison-found)) cover size-resolved phase
  selection and oxide skin.
- **Web checks:**
  - field aging: Zuo 2016; Fe–Cu at 5 and 10 T; martensitic nucleation in Fe–Co particles in Cu
    under field (OSTI 6471516);
  - LPBF NAB tempering: 675 °C for 6 h decomposes β′ to α + κ (Materials 19(1):208); Han et al.
    2025 (Virtual and Physical Prototyping) report 750 °C for 4 h raising elongation from 1.2 to
    21 %;
  - scrap and Fe in aluminum: see idea 4;
  - no public record of the 9 T press. ORNL, Argonne and UNT run high-field equipment, but none
    matched.
- **DAL prelim run** (issue 456, PR 457, figures A to E and S1 in [`feedstock-mechanisms/`](../../../../feedstock-mechanisms/README.md), numbers as
  corrected at 75bf07b):
  - [figure A](../../../../feedstock-mechanisms/README.md#a-size-dependence-shape-and-satellites-by-size-class-nab-against-aluminum) (satellites by size class, measured): the odds that a particle carries satellites
    rise 5.0× per doubling of size in the NAB lot and 2.7× in 6063, with no rise in near-eutectic
    4047. There is one run per alloy, so alloy and run settings are confounded. None of the four
    ideas rests on it;
  - [figure B](../../../../feedstock-mechanisms/README.md#b-phase-selection-predicted-for-each-powder-observed-only-at-the-surface-so-far) (phase selection) and [figure C](../../../../feedstock-mechanisms/README.md#c-the-oxide-skin-where-the-oxygen-would-come-from-and-why-it-matters-for-lpbf) (oxide skin) are summarized under ideas 1 and 2;
  - [figure D](../../../../feedstock-mechanisms/README.md#d-yield-and-shape-without-a-parameter-study-against-published-powder) gives the numbers in slide 6's caption: about 91 % of the Oct 27 charge came out under
    250 µm. 89 % of the particles have a minor-to-major axis ratio of at least 0.9, against 82 % for
    published ultrasonic and 43 % for gas-atomized CuAl9.5Fe (Müller 2023; different instruments,
    so a ranking);
  - [figure E](../../../../feedstock-mechanisms/README.md#e-evidence-map) maps what is measured and what is missing. No lot has a measured phase, oxygen content
    or composition by size class, and no part has been printed from the lab's own powder;
  - [figure S1](../../../../feedstock-mechanisms/README.md#s1-composition-within-specification-supplementary-simulation-only) (added at 19:52) sweeps each alloy's specification window
    with Scheil. It is summarized under ideas 1 and 4.

## 6. Figures and their provenance

The deck's drawn figures are schematics or a calculation and say so on the figure. The photographs
and SEM images are the lab's own, cropped but not otherwise altered; see
[`deck/figs/README.md`](deck/figs/README.md). The DAL run's [figures B to D](../../../../feedstock-mechanisms/README.md) (issue 456) are dense
multi-panel README figures, too small to read at slide scale. So the deck carries their numbers
(slide 6's caption; the notes on slides 2, 3 and 6), not the figures themselves.

## 7. Not settled

- The 9 T press: where it is, who runs it, and whether outside users get time. Ask him.
- Whether he wants an ECP white paper at all, and for which idea.
- None of the four ideas has measured data yet beyond the NAB run's size, shape, yield, surface and
  EDS. The DAL prelim run (issue 456) adds simulation and literature for ideas 1 and 2, and a
  simulation for idea 4 ([figure S1](../../../../feedstock-mechanisms/README.md#s1-composition-within-specification-supplementary-simulation-only)), but no phase or oxygen measurement. XRD of the sieve cuts is the cheapest next measurement for idea 1, and
  inert-gas fusion oxygen for idea 2 (rows 2 and 4 of the [next-experiment list](../../../../feedstock-mechanisms/README.md#next-experiments-fastest-first)).
