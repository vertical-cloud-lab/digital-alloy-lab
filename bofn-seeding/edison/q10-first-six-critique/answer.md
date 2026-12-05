# Reviewer verdict

**I would not release `seeds.csv` to students as executable instructions yet.** The mechanism-based seed selection is defensible, and most quoted research strengths are recognizable, but the charge bookkeeping, powder-yield calculation, X1 melt temperature and literature-to-MIDI parameter transfer need correction first.

I inspected all ten uploaded files, independently recalculated recipes and physical-model sensitivities, checked primary literature, and completed **32 additional SAASBO campaigns**. I distinguish **verified** calculations/source statements from **inferences** below. Nothing was physically melted, atomized or printed.

**Naming correction:** your X1 is **S4** in the uploaded README, CSVs and scripts. Resolve that before issuing run labels.

## 1. Corrections ranked by potential damage

1. **Do not approve the hot charges without operator qualification.** README lines **155–166** prescribe **1010–1060°C** with Mg-bearing melts and a Mo atomizing plate. The graphite/nozzle/plate combination, actual bath temperature and composition recovery have not been demonstrated. X1’s **950°C** is particularly problematic: its actual source paper calculates first Al3Ti at **964°C**.
2. **Fix the weighing sheet.** `recipes.csv` calls its charges 250 g, but X1’s listed masses total **251.32 g** and contain **6.528 wt% Mg**, not 6.0; O2 totals **251.47 g** with **6.958 wt% Mg**, not 6.4. The code adds Mg overcharge after balancing without removing base metal, while reporting nominal chemistry.
3. **Withdraw the 57–59% usable-powder mass forecast.** Lang’s 0.34 coefficient predicts a **number-median** diameter, not a mass median. Under the plan’s lognormal assumption, converting the calculated number median to a mass distribution changes the illustrative 20–63 µm mass fraction to **~23%**, not ~57%.
4. **Stop treating 6063 as chemically neutral.** S1’s total Si changes from published **0.20** to **0.33 wt%**. S2 gains **0.35 Si**, where the source does not report Si. O3 becomes **0.52 Mg–0.38 Si**, so it is no longer a Mg-free control. D2’s **0.36 Si** also exceeds the **0.20 maximum** in the inspected Nikon Scalmalloy specification.
5. **Use LPBF centres only as experimental grid centres.** Matching conduction-model depth does not establish freedom from keyholing, lack of fusion or cracking. Several centres lose the model’s overlap margin when absorptivity changes from the assumed **0.35 to 0.20**.
6. **Downgrade “six is as good as nine” to a provisional operational choice.** The README’s main **16-instance** result uses **draft seeds**, not the final six. The uploaded final-seed SAASBO results contain only **three instances** for six and six-plus-three-Sobol.

## 2. Alloy-by-alloy metallurgy and attribution

Strengths below are **YS / UTS / elongation**, in MPa / MPa / %. Published values are not forecasts for the proposed modified powder.

| Experiment | Literature/composition check | Microstructure and principal objection | 6063 judgement |
|---|---|---|---|
| **D1** Al–10Si–0.35Mg | Valid benchmark. README **17, 76** quotes **233–270 / 461–466 / 6–10**. The inspected EOS January-2022 M290, 30-µm, 35°C sheet instead gives vertical **230/460/6.3**, horizontal **270/450/10.2**. Cite the actual sheet revision and parameter set. | Fine α-Al cellular–dendritic structure with Si-rich intercellular network is correct. **Cell size is not grain size.** | Reasonable with assayed 4047/6063. Predicted ~0.28 Fe is within that EOS sheet’s **0.55 Fe limit**, but matching a specification limit is not matching commercial powder. |
| **D2** Scalmalloy-type | Nominal **4.6Mg–0.66Sc–0.42Zr–0.49Mn** matches a research composition, not exactly every vendor specification. **325°C/4 h** is established. The README’s aged strength range is plausible across supplier editions, not universal. A separate primary study reports **454±3/509±6/11±2** after that treatment. | Bimodal fine equiaxed boundary regions and columnar interiors, primary nucleants and secondary coherent Al3(Sc,Zr): broadly correct. Oxides and mixed particles also matter. | **Modified benchmark**, not supplier-equivalent: ~0.36 Si exceeds the inspected Nikon **0.20 Si maximum**. Prefer low-Si Al. |
| **S1** Mn–Cr–Zr–Mg | **Verified Alloy F:** **4.8Mn–0.9Cr–1.1Zr–1.2Mg–0.19Fe–0.20Si**. Later tensile paper gives average as-printed YS **389±16.3**, peak-aged **502±3.9**. README **390/450/17** and **500/560/5** are reasonable rounded summaries, but UTS/elongation depend on direction/treatment and include figure readings. | Primary Zr grain refinement, Mn/Cr supersaturation, Mn-rich particles and secondary Al3Zr are credible. Do not imply all Mn/Cr remains in solution. **350°C/4 h** is an exploratory under-age, not the source’s **350°C/24 h** tensile condition. | **Not exact reproduction** at 0.33 Si. Its published 0.20 Si already matters; the increment is **0.13**, not 0.33 extra. |
| **S2** Fe–Mg–Zr | **Verified bulk:** **1.87Fe–1.02Mg–1.03Zr**; powder was **1.77Fe–1.09Mg–1.07Zr**. **Si unreported is not zero.** As-built **217.9±10/310.4±7/13.2±1.1**; 400°C/4 h **376.1±10/405.8±10.8/11.1±0.5**: README agrees. | ~2-µm grains, cellular/lamellar Al–Al6Fe and evolution toward Al13Fe4 plus coherent Al3Zr after ageing are supported. Added Si can change the Fe-phase population. | **Use low-Si base** for a literature reproduction. Otherwise call it a Si-doped S2 experiment and requalify it. |
| **S3** Si–Mg | Nominal **3.5Si–2.5Mg** is correct. Source powder measured **3.3Si–2.3Mg**, **0.43 “other” including Mn, Zr, Fe**, O 0.07 and H 97 ppm. README’s **270/442/12.7**, warmer-plate **381/483/6.1**, and 170°C/1 h **348/484/10.5** are supported. The 2026 paper is genuine but primarily adds hardness/microstructure results. | Si-rich submicrometre cell boundaries and Mg–Si precipitation are supported. A theoretical Mg2Si amount is not a measured eutectic fraction. Neither paper proves this family Zr-free. | Reasonable if Mg/Si and impurities are measured. Do not silently equate the proposed batch to commercial/source powder. |
| **X1 = S4** Ti exploration | I retrieved the full paper, contrary to README **81, 252, 628**’s abstract-only limitation. Nominal **Al–6Mg–2.5Si–0.7Ti** is explicitly stated. Powder: **6.23Mg–2.31Si–0.77Ti–0.09Cu**; part: **5.85Mg–2.25Si–0.75Ti–0.08Cu**. As-built **362.4±4/447.8±6/9.1±0.2**. | Mostly refined equiaxed grains, average **4.6 µm**, Al3Ti and Mg2Si eutectic, with local coarse/columnar regions. This does not establish that Ti replaces Sc/Zr in every Mg alloy. | Proposed ~0.20 Fe and no specified 0.09 Cu make this a different alloy. Temperature and powder/process transfer need resolving. |
| **O1** Mg–Zr | Matches Croteau’s lower-Zr powder **3.60Mg–1.18Zr**. Approximate **220/290/29** as-built and **350/385/17–19** after **400°C/8 h** are consistent. Do not mix with the paper’s higher-Zr batch. | Mixed ~0.8-µm equiaxed and narrow columnar grains; primary grain-nucleating and secondary strengthening Al3Zr are distinct populations. | Prefer low-Si Al; ~0.34 Si changes the supposedly simple ternary control. |
| **O2** Er–Zr | Correct measured alloy-3 identity: **6.40Mg–0.72Mn–0.40Er–1.10Zr**. **325/438/18** as-built and **440/520/15.5** after **375°C/10 h** are supported. | Bimodal grains, primary Al3Zr, secondary core–shell Al3(Er,Zr), also Al6Mn. “D2 microstructure” is too generic. | Modified high-risk batch: high Mg, added Si/Fe, Er oxidation/recovery and proposed 1060°C exposure. |
| **O3** Mn–Cr | Closest source Alloy B is **5.0Mn–0.8Cr powder**, **4.9Mn–0.8Cr printed**, not exactly 4.8. **99 HV**, no tensile data, is supported. Source includes ~0.16–0.17 Si and ~0.14–0.18 Fe. | Coarse columnar grains and Mn/Cr supersaturation/particles are plausible. README **267**’s “no age…” wording conflicts with the reported **~15% hardness increase**. Exact 375°C/1–4 h optimum is not established. | **Not acceptable as Mg-free control on 6063.** Use assayed low-Mg Al or explicitly rename it as a base-contamination experiment. |

Primary sources: [S1 composition](https://doi.org/10.1016/j.jallcom.2023.171685), [S1 tensile](https://doi.org/10.1016/j.matdes.2024.113160), [S2](https://doi.org/10.1080/17452759.2025.2516663), [S3](https://doi.org/10.3390/met10040514), [S3 2026](https://doi.org/10.1007/s40964-026-01583-1), [X1](https://doi.org/10.1080/17452759.2024.2378930), [O1](https://doi.org/10.1016/j.actamat.2018.04.053), [O2](https://doi.org/10.1016/j.matdes.2022.111064), [O3](https://doi.org/10.1016/j.jallcom.2022.165870).

### Would I keep the six?

**Mechanistically, yes—with gates.** Two benchmarks, Mn/Cr-based strengthening, Fe-rich eutectic/precipitation, Si–Mg and Ti refinement provide useful diversity.

**For the imminent student campaign, I would conditionally swap X1 for O1 on assayed low-Si Al**, because X1 has unresolved melt/phase and printing-transfer issues, while O1 provides a simpler published Mg–Zr baseline. This sacrifices early Ti coverage; put X1 back among early coverage experiments after qualification. If Zr is unavailable, O1 is not a fallback: defer the Zr-dependent runs or deliberately redesign O3 on pure Al.

## 3. What the extra Si does

README **331**, “Mg-rich seeds barely notice the base,” is too broad.

**Verified:** S1’s proposed total Si is **0.33 versus 0.20 published**. S2 carries **0.35**, with no published Si detection limit. Stoichiometrically, 0.35 Si could consume **0.606 Mg** if all formed Mg2Si—an upper bound, not a phase prediction. At an idealized 1:1 Fe:Si atomic ratio, 0.35 Si could involve **~0.70 Fe**, substantial beside 1.87 Fe.

**Inference:**

- **S1:** α-Al(Mn,Fe)Si/Al–Mn–Si formation can change Mn retained in supersaturation and the later precipitate population. Si can accelerate Zr precipitation, alter terminal liquid, and contribute Mg–Si hardening; strength could rise or fall depending on what forms and when.
- **S2:** Al–Fe–Si phases can partly replace Al6Fe/Al13Fe4, altering morphology, thermal stability and load transfer. Mg–Si formation and terminal eutectic can also change printability.
- **Zr:** Si substitution and coarser **(Al,Si)3Zr** have experimental precedent in other Al–Mg–Si–Zr alloys, but that does **not** prove 0.33 Si destroys LPBF nucleation here. [Relevant experiment](https://doi.org/10.4028/www.scientific.net/MSF.519-521.501).

The supplied calculations themselves warn against simple conclusions: S1’s last-10% freezing range falls **94→48 K**, while Kou index rises **629→893**. S2’s 6063 path ends at **592°C**, versus **446°C** on pure Al, and is explicitly flagged **probably stopped early**. Do not use its short terminal range as validated printability evidence.

## 4. Melt temperatures and dissolution

### Binary diagrams

The COST figures are credible **model-specific binary boundaries**: uploaded values are **834.7°C at 0.6 Zr**, **894.8°C at 1 Zr**. An independent calculation from old COST Round-II parameters reproduced **834.9/894.2°C**. Other assessed Al–Zr descriptions give approximately **816/878°C** and **828/885°C**, respectively. Thus “~835/~900” is reasonable, but not uniquely correct or valid automatically after adding Mg/Si.

Al–Ti, Al–Cr and Al–Mn trends are qualitatively plausible. However, README **383–384** incorrectly assigns one primary phase to every concentration: its own CSV gives **α-Al at 0.5 Cr**, **Al13Cr2 at 1 Cr**, **Al11Cr2 at 2–3 Cr**; **Al6Mn at 4 Mn**, **Al4Mn at 5–7 Mn**. The Al-rich Al–Sc eutectic is near **655°C and 0.5–0.6 wt% Sc**; do not confuse it with Zr-controlled multicomponent liquidus.

### X1: a directly relevant third calculation

**Wen et al., Figure 1b**, using **PanAl2022**, predicts:

- first **Al3Ti: 964.0°C**;
- α-Al: **615.7°C**;
- Mg2Si: **586.6°C**;
- terminal solidification: **450.1°C**.

This is a **CALPHAD prediction, not measured thermal analysis**, and its chemistry is not exactly the proposed Fe-bearing charge. Nevertheless, **964°C is a better directly sourced working estimate than choosing 755°C by intuition**, and it makes **950°C below the predicted first-solid boundary**. The project’s 1009°C prediction involves a different Ti–Si phase and cannot simply be dismissed.

**My setpoint decision: do not release X1 at 950°C as fully liquid.** A protected bath around **1000–1030°C might be a qualification trial only after operator approval and validated disappearance of the relevant solids**; it is not an approved production prescription. If 1009°C is confirmed, sufficient transfer superheat is additionally needed. Alternatively, intentionally qualify a particle-bearing melt, with nucleant size, homogeneity and nozzle-blockage criteria.

### Is +100°C/20 min enough for Al–10Zr?

**Not established.** It depends on the master’s primary Al3Zr size, oxide films, charge order, induction stirring, thermal gradients and sampling. A 250-g charge with 1.1 Zr contains **27.5 g Al–10Zr carrier**. Liquidus+100 is not a dissolution-time law. Verify top/middle/bottom chemistry and residual particles in quenched/filtered samples. AMAZEMET recommends a staged refractory-master/induction-dilution route, but that does not validate this hold time.

Graphite is not automatically chemically inert; Mo forms aluminides and dissolves in liquid Al already at **700–800°C** in published longer static tests. That does not determine 20-min wear, but it invalidates assuming harmlessness at 1060°C. Check **all wetted parts**, coatings, actual nozzle temperature, carbon/Mo pickup, oxide disruption and Sc/Er recovery. Argon pressure alone does not establish low oxygen or moisture.

## 5. Evaporation and charge bookkeeping

### The actual listed charges

I reconstructed composition from the listed masses, not `melt_wt`:

| Seed | Listed mass, g | Nominal Mg, wt% | Pre-loss Mg from listed masses, wt% |
|---|---:|---:|---:|
| D1 | 249.98 | 0.35 | 0.365 |
| D2 | 250.54 | 4.60 | **4.796** |
| S1 | 250.21 | 1.20 | **1.277** |
| S2 | 250.18 | 1.02 | **1.076** |
| S3 | 250.24 | 2.50 | **2.604** |
| X1/S4 | **251.32** | 6.00 | **6.528** |
| O1 | 250.82 | 3.60 | **3.902** |
| O2 | **251.47** | 6.40 | **6.958** |
| O3 | 250.00 | 0 | **0.519** |

`process_models.py` **132–148, 410–412** adds a blanket **5/10% elemental Mg overcharge** without returning the total to 250 g; its returned composition remains nominal. Solve masses simultaneously using real supplier assays and explicit measured recovery targets.

### Vapour-pressure input error

`p_sat()` **187–191** calls the Mg equation a liquid fit, but its coefficients correspond to the **solid-Mg Alcock relation**, extrapolated above Mg’s melting point. An independent modern liquid-metal fit gives, at **940/1040/1060°C**, **22.1/57.1/67.8 kPa**, versus code **32.3/93.7/113.6 kPa**. Activity coefficient **0.9** is also approximate; binary data near 1000 K show ~**0.74** at infinite dilution.

Keeping the rest of the code unchanged, replacing the pressure fit and using Mg activity coefficient **0.75** changes 60-µm flight losses to approximately **0.4% at 820°C**, **3.8–4.3% at 1040–1060°C**, relative to Mg inventory. These are still **model estimates**.

“Negligible crucible loss” assumes **3.5 cm² exposed surface, 8-mm stationary gas film and 15 min**, not measured apparatus transport. A sensitivity case with **15 cm², 1-mm swept boundary layer and 20 min** gives **~9.5% Mg loss for S1** and **~10.8% for O2** even with the alternative pressure/activity. Those are illustrative sensitivities, not forecasts.

The model omits oxidation/dross, changing gas flow, nozzle transfer, realistic freezing/oxide effects and evaporative cooling. **LPBF Mg loss is documented; “most happens in LPBF” is not demonstrated for this atomizer.** Measure charge→bath→powder→part chemistry and recovered/dross masses before setting overcharge. Sources: [Alcock](https://doi.org/10.1179/cmq.1984.23.3.309), [modern pressure fit](https://doi.org/10.3390/ma16010050), [Al–Mg activities](https://doi.org/10.1038/s41598-024-81018-5).

## 6. Droplet-size calculation

For the stated inputs,

\[
\lambda=\left(\frac{8\pi(0.87)}{2375(40000)^2}\right)^{1/3}=179.19\ \mu\mathrm m,
\qquad 0.34\lambda=60.93\ \mu\mathrm m.
\]

**179/61 µm is correct; 135/46 µm is not obtained from those inputs.**

But [Lang’s original paper](https://doi.org/10.1121/1.1909020) explicitly says **number-median**. With a number-lognormal distribution and the assumed \(\sigma_{\ln}=0.29\), mass median becomes

\[
60.93\exp(3\sigma_{\ln}^2)=78.41\ \mu\mathrm m.
\]

Then mass in **20–63 µm is ~22.5%**. Treating 60.93 as an already mass-weighted median yields **~54.6%**, explaining the plan’s ~57% after alloy-property adjustments.

Neither percentage is a measured yield: Lang may not accurately describe this metal apparatus, and the published powder percentiles used for width may already be volume-weighted. **Measure sieved mass and number/volume PSD before budgeting specimens.** Also “pass 63 µm” does not establish a **20-µm lower cut**.

## 7. LPBF centres and heat treatments

README **199–201** says all reference depths are near 105 µm, but its own table has **D2 144, S2 89, O3 65 µm**. Code **359** forces at least two new layers deep. That is a design heuristic, not validated transfer.

| Seed: proposed 350-W speed / hatch / layer | VED, J/mm³ | Main risk / correction |
|---|---:|---|
| D1 **1250/150/50** | 37 | **LOF risk** if absorption lower than assumed. Model overlap index rises **0.67→1.33** at absorptivity 0.35→0.20. 35°C plate is defensible. **165°C/6 h alone is not EOS T6**; EOS T6 includes solution treatment/quench. |
| D2 **900/100/50**, 200°C | 78 | Highest remelting/high-energy concern: inspect **keyhole/Mg loss**. Aconity MIDI **370/1000/100/30 with 200°C heater** is verified in Schimbäck 2024, but with different Sc/Zr chemistry. Test plate×age interaction rather than assume vendor aged strength. |
| S1 **1450/120/50**, 100°C | 40 | Low absorption leaves little margin; **cracking if Zr segregates/low**, plus changed Si. **375°C/8 h** supported; **350°C/4 h** is exploratory. |
| S2 **1450/110/50**, 100°C | 44 | **LOF risk**: overlap index **0.52→1.05**. Published **380/1800/100/30**, 70.4 J/mm³; published spot **75 µm is assumed in your code**, not established. **400°C/4 h** supported for source chemistry; 100°C plate not documented. |
| S3 **1100/100/50**, 50°C | 64 | Reasonable grid centre, not guaranteed. Source maintained 50°C with **3-min pauses per layer**; methods say higher plate **120°C**, results **100°C**. Preserve that inconsistency. **170°C/1 h** supported for cold builds; avoid routine 200°C plate overage. |
| X1 **1250/100/50**, 100°C | 56 | Borrowed S3 transfer is weak. Actual X1 source: **310/1000/100/30**, ~103 J/mm³, much finer powder, **no documented 100°C plate**. Inspect LOF/cracking and refractory particles. 170°C/1–2 h age is exploratory. |
| O1 **1200/130/50**, 100°C | 45 | **LOF risk**; index **0.53→1.08**. Source tensile set **200/200/135/30**, ~247 J/mm³ with fine powder. **400°C/8 h** correct; plate assumption unverified. |
| O2 **1200/130/50**, 100°C | 45 | Near overlap limit under lower absorption; Mg porosity and recovery-sensitive cracking. Source **350/1000/130/30**, ~90 J/mm³. **375°C/10 h** supported; 100°C plate not documented. |
| O3 **1450/140/50**, 35°C | 34 | **LOF risk**, index **0.70→1.32**; added-Mg cracking on 6063. Source **170/1500/100/30 at 40-µm spot** does not validate this 80-µm transfer. Age optimum uncertain. |

These are **risk flags**, not predictions that a particular centre must fail. Use track/cube grids, calibrated optics, cross-sections and CT to distinguish LOF from keyhole, plus crack inspection and chemistry. I would not spend the powder on tensile specimens first.

## 8. SAASBO audit and completed stress tests

**Yes, the toy structurally favors its conclusion, although it is openly labelled a toy.**

- Lines **84–135** impose smooth saturating benefits, fixed positive element potencies, a specific crack-mitigation sigmoid and arbitrary mineral-burden penalties. Jittering coefficients does not remove the assumed mechanisms.
- Lines **223–227** create candidate pools with local moves around **all nine hand-picked alloys**, even for arms that have not observed the extras.
- The hidden pair is deliberately selected from combinations **absent from all hand-picked seeds**.
- New-element introduction has no experimental cost/failure risk.
- “Element absent from seeds” is defined separately for each starting design: six covers eight axes, nine Sobol often nearly all 15. Thus **18/19 versus ~2/16** is not an apples-to-apples discovery metric.
- The free 6063 observation is uncharged. Actual composition losses, failed runs, stock constraints and thermal-history noise are absent.

I reran final seeds with the supplied **25-run budget, three-run batches, one-batch delay, NUTS 96/96/thinning 12**, four matched instances per scenario:

| Objective | Six: mean best | Nine: mean best | Nine − six | 95% paired t interval |
|---|---:|---:|---:|---:|
| Supplied response | 474.9 | 472.7 | **−2.1** | −8.9 to +4.7 |
| No hidden synergy | 475.3 | 466.0 | **−9.3** | −39.1 to +20.4 |
| Sharper cracking cliff | 477.5 | 473.1 | **−4.4** | −13.2 to +4.4 |
| −200 MPa-equivalent penalty for any element absent from final six | 434.4 | 447.3 | **+12.9** | −9.3 to +35.1 |

These are **toy utility units, not measured strength**. The last case reverses the mean ranking (**three nine-seed wins, one tie**), but all intervals are wide. It demonstrates assumption sensitivity, not nine-seed superiority.

**Recommendation:** six then SAASBO, with one **physically feasible coverage pick** in each of the first two batches and a feedstock-constrained pool, is a reasonable **monitored compromise**, not a proven theorem. Filter unsafe/unprintable candidates before max-variance or Thompson selection. Compare against a standard GP, log failures rather than fabricate tensile values, monitor sampler diagnostics and predictive performance, and model density/ductility/strength/cost separately. Do not hand over incomparable six-seed results obtained with uncontrolled bases, plates and ageing states.

## 9. What the operator/developer should add

- **Combustible-metal powder controls:** approved closed/grounded handling and dry sieving, undersize-fines collection, suitable **Class D** extinguishing media, no ordinary shop vacuum and **no water on burning Al/Mg powder**. Obtain local safety approval, not merely an alloy recipe.
- **Mn/Cr dust and fume exposure:** local exhaust and appropriate filtration/PPE; assess actual chromium oxidation state rather than assuming all Cr metal is harmless or all is Cr(VI). Argon oxygen-deficiency monitoring matters too.
- **Hydrogen and oxide skins:** dry feedstock/powder under an approved procedure; monitor O₂/dew point; measure powder O/H/N and melt H when feasible. Oxide bifilms, entrained gas and keyhole pores require different remedies. Heat treatment can expose hydrogen-blistering problems.
- **Cross-contamination:** dedicated/cleaned crucible, nozzle, Mo plate, sieves and recoater path; blank samples; measure **Mo/W/C** and carryover **Sc/Er/Zr/Ti/Mn/Cr**. A trace refractory addition can confound the claimed nucleation mechanism.
- **Recovery and homogeneity:** assay bath, early/middle/late powder and printed cube; weigh dross and retained solids; map particle sections for undissolved intermetallics. Do not assume 100% Sc/Er recovery.
- **Tensile comparability:** publish gauge size, orientation, surface finish, machining, build height/position, thermal history and replicate count. S2’s ~1-mm-thick gauge, X1’s 4×2-mm section and vendor bars have different defect/surface sensitivity.
- **Powder budget:** at a conditional ~23% sieve fraction and 60–80% atomization collection, 250 g yields only **~35–45 g** in cut before handling—not README **520–523**’s **80–110 g**. Replace this illustration with measured yield before scheduling tensile work.

### Verification limits

I reproduced the uploaded process outputs **exactly after restoring their expected `results/calphad/named.csv` directory layout**. Running the uploaded script in the flat upload layout instead silently defaults every first-solid temperature to **660°C** and every setpoint to **820°C** after warnings—another reason not to regenerate student sheets casually.

I could not independently reproduce multicomponent CALPHAD without its missing calculation scripts/databases, or verify the README’s absent `research/`, q4–q9 and facility/stock records. I did not treat those claims as verified.

### Discretionary analytical decisions

- I prioritize **safe, compositionally verified synthesis** over broad initial optimization coverage.
- My X1→O1 swap is **conditional on Zr availability and low-Si base**; retaining Ti exploration is defensible after thermal qualification.
- I compare **condition-specific measured properties**, not pooled vendor ranges or nominal chemistry.
- Evaporation, absorptivity and size-distribution calculations are **sensitivity tests**, not calibrated replacement recipes.
- Four paired SAASBO instances per perturbation establish executable counterexamples but **not statistical equivalence or superiority**.
