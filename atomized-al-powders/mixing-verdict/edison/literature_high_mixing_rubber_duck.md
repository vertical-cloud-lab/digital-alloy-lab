# literature_high_mixing_rubber_duck

Edison task `0e1a1ae8-aa1b-41aa-8bbf-8ebe2fea72b2` (success).

## Query

Context (a university lab, December 2026). An AMAZEMET rePowder ultrasonic atomizer melts a charge in a small
induction-heated, boron-nitride-coated graphite crucible under argon (oxygen about 20 ppm) and pours it through a
nozzle onto a vibrating plate (about 40 kHz, pure Mo plate).

The charge (run of Oct 2, product lot u23y78): a hollow Al 6063 bar ("cup", 35.9 g, weighed) filled with 8.0 g
(weighed) of the lab's own ultrasonically atomized powder logged as Al 4047 (lot 9fxeqt: unsieved, roughly
30-250 um particles with native oxide skins, made in training runs three days earlier), closed with a 6063 plug of
about 5 g (not weighed). So about 16.4 wt % powder. It was heated to an 830 C setpoint. When it melted, the
operators said: "I see something that looks like the powder might be clumped up again ... No, I think it's mixing
... as the induction happens, it mixes it a little bit". It was held molten about 2.5-3 min and poured. The pour
pressure was too high and the plate too far away, so most of the charge poured un-atomized into the catch
crucible; the analyzed powder is the part that atomized. Two days earlier, the manufacturer's trainer ran the
lab's first mixed charge (commercial AlSi10Mg powder in a 6063 cup). He overheated it "to help homogenize the
material" and, before pouring, still saw "some leftover" on one side of the melt with "a visibly thicker layer of
oxide".

Measurement. EDS at 5 kV (the X-ray range in Al is about 0.3-0.4 um) on loose, uncoated powder on carbon tape,
rastered over areas of many particles, quantified in NIST DTSA-II (XPP) against measured MgO, Al and Si standards
at 5 kV. Analytical totals 23-47 % (gaps, tape, tilted faces). Normalized results:
- lots logged as Al 4047 (9fxeqt, the lot packed into the cup; c3k0n5, a later 4047 rod run): Si 2.1-2.7 wt %,
  Mg 2.0-3.2 wt % (4047 specification: Si 11-13, Mg <= 0.10);
- the Al 6063 lot (4yghtr, a rod run four days after the mixed charge): Si 1.65-1.69, Mg 1.40-1.51 (6063
  specification: Si 0.2-0.6, Mg 0.45-0.9);
- the mixture u23y78: Si 1.50-1.51, Mg 1.39-1.72.
Net Si K-alpha / Al K-alpha peak ratios over three sessions seven weeks apart: 9fxeqt 0.0093-0.0133; 6063 lot
0.0047-0.0065; mixture 0.0054-0.0058; two further lots of unrecorded alloy that read like 6063: 0.004-0.006.
Controls on the same SEM and detector at 5 kV: polished AlSi10Mg gives Si/Al 0.084-0.085 and 11.7-11.9 wt % Si
against the same standards; a pure Al standard gives no Si. Commercial gas-atomized AlSi10Mg powder at 15 kV gave
a Si/Al about 20 % below a polished AlSi10Mg print. Size and shape (from SEM images): the mixture lot is coarse and
irregular (volume-weighted D50 about 260 um; 32 % of particles with aspect ratio >= 0.9), the 6063 lot finer and
rounder (97 um; 70 %).

The inference being tested. A straight line between the end members predicts Si 1.79 wt % (Si/Al 0.0066) for
16.4 % powder; the mixture reads 1.50 (0.0055), slightly below the 6063 lot itself. The implied powder fraction is
-0.03 +/- 0.07 (statistical error of the means only, pooled over sessions), against 0.164 charged.

Questions. Act as a critical reviewer; give numbers with units and DOIs.
1. Does this evidence show that the mixed charge did not homogenize, or is it inconclusive? Weigh the expected
   signal (about +0.12 wt % Si, or +14 % in Si/Al, over the 6063 lot) against effects unrelated to bulk mixing:
   particle size and shape (absorption of Si K-alpha in Al is about 9x that of Al K-alpha), surface oxide
   thickness and Mg enrichment that depend on droplet size, cooling rate and oxygen level, lot-to-lot spread for
   nominally identical rod runs, end members from different runs, a single mixture with no replicate, and the
   fact that both "4047" lots read about a fifth of nominal Si, so either the 5 kV surface signal does not track
   bulk Si in these powders or the stock is not 4047.
2. When oxide-coated Al alloy powder (tens to hundreds of um) is packed inside a solid Al container and remelted
   under argon without flux, does it coalesce into the melt? Give published metal-recovery and coalescence data
   for remelting Al powder, chips or swarf, the role of the alumina/MgO/spinel film, dross formation, and whether
   stirring (induction or mechanical), superheat or time breaks the films up.
3. Mixing and homogenization times in small induction melts (tens to hundreds of grams), electromagnetic
   stirring velocities in such crucibles, and how fast Si from an Al-Si powder (or eutectic/primary Si) dissolves
   into an Al melt at about 830 C.
4. How well does low-kV EDS on loose atomized Al-Si(-Mg) powder represent the bulk? Evidence from XPS/AES depth
   profiles or EDS on atomized Al-Si and Al-Si-Mg powders for surface Si depletion, Mg or oxide enrichment, and
   their dependence on particle size, cooling rate and atmosphere.
5. Your verdict, and the cheapest decisive experiment (for example ICP-OES of the mixture, the packed powder and
   the 6063 stock; polished cross-sections at 15 kV; sampling the un-atomized metal in the catch crucible;
   particle-by-particle EDS on sections).


## Answer

Question: Context (a university lab, December 2026). An AMAZEMET rePowder ultrasonic atomizer melts a charge in a small
induction-heated, boron-nitride-coated graphite crucible under argon (oxygen about 20 ppm) and pours it through a
nozzle onto a vibrating plate (about 40 kHz, pure Mo plate).

The charge (run of Oct 2, product lot u23y78): a hollow Al 6063 bar ("cup", 35.9 g, weighed) filled with 8.0 g
(weighed) of the lab's own ultrasonically atomized powder logged as Al 4047 (lot 9fxeqt: unsieved, roughly
30-250 um particles with native oxide skins, made in training runs three days earlier), closed with a 6063 plug of
about 5 g (not weighed). So about 16.4 wt % powder. It was heated to an 830 C setpoint. When it melted, the
operators said: "I see something that looks like the powder might be clumped up again ... No, I think it's mixing
... as the induction happens, it mixes it a little bit". It was held molten about 2.5-3 min and poured. The pour
pressure was too high and the plate too far away, so most of the charge poured un-atomized into the catch
crucible; the analyzed powder is the part that atomized. Two days earlier, the manufacturer's trainer ran the
lab's first mixed charge (commercial AlSi10Mg powder in a 6063 cup). He overheated it "to help homogenize the
material" and, before pouring, still saw "some leftover" on one side of the melt with "a visibly thicker layer of
oxide".

Measurement. EDS at 5 kV (the X-ray range in Al is about 0.3-0.4 um) on loose, uncoated powder on carbon tape,
rastered over areas of many particles, quantified in NIST DTSA-II (XPP) against measured MgO, Al and Si standards
at 5 kV. Analytical totals 23-47 % (gaps, tape, tilted faces). Normalized results:
- lots logged as Al 4047 (9fxeqt, the lot packed into the cup; c3k0n5, a later 4047 rod run): Si 2.1-2.7 wt %,
  Mg 2.0-3.2 wt % (4047 specification: Si 11-13, Mg <= 0.10);
- the Al 6063 lot (4yghtr, a rod run four days after the mixed charge): Si 1.65-1.69, Mg 1.40-1.51 (6063
  specification: Si 0.2-0.6, Mg 0.45-0.9);
- the mixture u23y78: Si 1.50-1.51, Mg 1.39-1.72.
Net Si K-alpha / Al K-alpha peak ratios over three sessions seven weeks apart: 9fxeqt 0.0093-0.0133; 6063 lot
0.0047-0.0065; mixture 0.0054-0.0058; two further lots of unrecorded alloy that read like 6063: 0.004-0.006.
Controls on the same SEM and detector at 5 kV: polished AlSi10Mg gives Si/Al 0.084-0.085 and 11.7-11.9 wt % Si
against the same standards; a pure Al standard gives no Si. Commercial gas-atomized AlSi10Mg powder at 15 kV gave
a Si/Al about 20 % below a polished AlSi10Mg print. Size and shape (from SEM images): the mixture lot is coarse and
irregular (volume-weighted D50 about 260 um; 32 % of particles with aspect ratio >= 0.9), the 6063 lot finer and
rounder (97 um; 70 %).

The inference being tested. A straight line between the end members predicts Si 1.79 wt % (Si/Al 0.0066) for
16.4 % powder; the mixture reads 1.50 (0.0055), slightly below the 6063 lot itself. The implied powder fraction is
-0.03 +/- 0.07 (statistical error of the means only, pooled over sessions), against 0.164 charged.

Questions. Act as a critical reviewer; give numbers with units and DOIs.
1. Does this evidence show that the mixed charge did not homogenize, or is it inconclusive? Weigh the expected
   signal (about +0.12 wt % Si, or +14 % in Si/Al, over the 6063 lot) against effects unrelated to bulk mixing:
   particle size and shape (absorption of Si K-alpha in Al is about 9x that of Al K-alpha), surface oxide
   thickness and Mg enrichment that depend on droplet size, cooling rate and oxygen level, lot-to-lot spread for
   nominally identical rod runs, end members from different runs, a single mixture with no replicate, and the
   fact that both "4047" lots read about a fifth of nominal Si, so either the 5 kV surface signal does not track
   bulk Si in these powders or the stock is not 4047.
2. When oxide-coated Al alloy powder (tens to hundreds of um) is packed inside a solid Al container and remelted
   under argon without flux, does it coalesce into the melt? Give published metal-recovery and coalescence data
   for remelting Al powder, chips or swarf, the role of the alumina/MgO/spinel film, dross formation, and whether
   stirring (induction or mechanical), superheat or time breaks the films up.
3. Mixing and homogenization times in small induction melts (tens to hundreds of grams), electromagnetic
   stirring velocities in such crucibles, and how fast Si from an Al-Si powder (or eutectic/primary Si) dissolves
   into an Al melt at about 830 C.
4. How well does low-kV EDS on loose atomized Al-Si(-Mg) powder represent the bulk? Evidence from XPS/AES depth
   profiles or EDS on atomized Al-Si and Al-Si-Mg powders for surface Si depletion, Mg or oxide enrichment, and
   their dependence on particle size, cooling rate and atmosphere.
5. Your verdict, and the cheapest decisive experiment (for example ICP-OES of the mixture, the packed powder and
   the 6063 stock; polished cross-sections at 15 kV; sampling the un-atomized metal in the catch crucible;
   particle-by-particle EDS on sections).


## Critical Review: Homogenization of a Mixed Al 6063 / "Al 4047" Charge in an Ultrasonic Atomizer

### 1. Does the Evidence Show Failed Homogenization, or Is It Inconclusive?

**Verdict: The evidence is inconclusive.** The expected signal—approximately +0.12 wt% Si or +14% in Si/Al ratio over the 6063 baseline—is smaller than multiple documented systematic effects inherent to 5 kV EDS on loose, uncoated atomized powder. The measurement cannot distinguish failed homogenization from measurement artifact, as detailed below.

The user's data are summarized in the following table:

| Lot ID | Nominal alloy | Measured Si wt% (normalized, 5 kV) | Measured Mg wt% (normalized, 5 kV) | Si Kα/Al Kα peak ratio | Specification Si wt% | Specification Mg wt% | Notes |
|---|---|---:|---:|---:|---:|---:|---|
| **9fxeqt** | Al 4047; unsieved powder packed into cup | 2.1–2.7 | 2.0–3.2 | 0.0093–0.0133 | 11–13 | ≤0.10 | Si is only about one-fifth of nominal, while Mg is far above specification. Si and Mg ranges were reported jointly for the two nominal-4047 lots; separate lot-specific concentrations were not supplied. Loose-powder geometry and surface chemistry can bias EDS substantially (miler2013accuracyandprecision pages 1-2, giunto2026accuratesemedsquantification pages 1-3). |
| **c3k0n5** | Al 4047; later rod run | 2.1–2.7 | 2.0–3.2 | Not reported separately | 11–13 | ≤0.10 | Same jointly reported concentration ranges as 9fxeqt. A second nominal-4047 run also reading far below specification makes either incorrect stock identity or a systematic surface/measurement bias plausible. |
| **4yghtr** | Al 6063; rod run | 1.65–1.69 | 1.40–1.51 | 0.0047–0.0065 | 0.2–0.6 | 0.45–0.9 | Both Si and Mg exceed 6063 specification in the normalized 5 kV results. This end member was produced four days after the mixture rather than during the same melt campaign. |
| **u23y78** | Mixed charge: approximately 83.6 wt% Al 6063 container and 16.4 wt% nominal Al 4047 powder | **1.50–1.51 observed; 1.79 predicted** | 1.39–1.72 | **0.0054–0.0058 observed; 0.0066 predicted** | Charge-model expectation: 1.79 | Not uniquely specified for mixture | Observed Si is about 0.29 wt% below the end-member interpolation and slightly below the measured 6063 lot. The expected enrichment over 6063 was only about +0.12 wt% Si or +14% in Si/Al—small relative to plausible particle-geometry, absorption, oxide, and lot effects (giunto2026accuratesemedsquantification pages 17-19, giunto2026accuratesemedsquantification pages 5-6). |
| **Polished AlSi10Mg control** | AlSi10Mg reference material | 11.7–11.9 | Not reported | 0.084–0.085 | Typically 9–11 | Typically 0.20–0.45 | Correctly recovered bulk-like Si on a polished, flat specimen using the same standards; the pure-Al control showed no Si. This validates detector response and calibration on suitable geometry, but not loose-powder accuracy. Published AlSi10Mg surface work finds Si absent or strongly depleted in the oxide and oxide thicknesses of a few nanometres (raza2021degradationofalsi10mg pages 8-10, raza2021degradationofalsi10mg pages 4-6). |


*Table: Summary of the normalized 5 kV EDS measurements, nominal alloy specifications, and linear-mixture prediction. The comparison highlights that the expected mixture signal is small while all loose-powder and rod-run results show substantial departures from nominal bulk chemistry.*

**Signal-to-noise problem.** The linear interpolation between end members predicts Si = 1.79 wt% (Si/Al = 0.0066) for 16.4 wt% powder; the mixture reads 1.50 wt% (Si/Al = 0.0055), yielding an implied powder fraction of −0.03 ± 0.07. The expected enrichment over 6063 is only about +0.12 wt% Si, which is dwarfed by the confounding effects tabulated below:

| Confounding factor | Direction of bias | Estimated magnitude | Supporting evidence/DOI |
|---|---|---|---|
| Particle geometry and differential absorption | Irregular or tilted faces generally suppress the more strongly absorbed Si Kα signal relative to Al Kα; direction can vary with local slope and detector orientation | Si Kα absorption in Al is approximately **9×** that of Al Kα. Rough-particle EDS showed **24% relative standard deviation**, versus **8%** for polished specimens—already comparable to or larger than the expected **+14% Si/Al** mixture signal | Geometry-dependent escape paths invalidate flat-specimen corrections; rough-particle measurements are substantially less precise (giunto2026accuratesemedsquantification pages 17-19, miler2013accuracyandprecision pages 1-2). DOI: **10.1038/s41467-026-76633-x**; **10.5474/geologija.2013.001** |
| Surface-oxide chemistry: Si depletion and Mg enrichment | Depresses apparent Si and elevates apparent Mg relative to bulk; oxide absorption further attenuates underlying Si | Virgin AlSi10Mg oxide is approximately **4 nm** thick and contains little or no Si. Reported Mg surface-enrichment factors are about **4–8×**, and in gas-atomized Al alloys approximately **7–21×**, depending on particle size and history | XPS/STEM-EDS found Si absent from AlSi10Mg surface oxide and Mg enrichment as MgO/MgAl₂O₄; measured Al-alloy oxide thicknesses were approximately **1.6–2.4 nm** in another study (raza2021degradationofalsi10mg pages 8-10, raza2021degradationofalsi10mg pages 4-6, krajnikov2002surfacechemistryof pages 9-11, raza2021degradationofalsi10mg pages 6-8, davis1995degassingandsurface pages 6-7). DOI: **10.1016/j.matdes.2020.109358**; **10.1016/S0169-4332(02)00148-4**; **10.1007/BF01153939** |
| Particle-size and shape difference between lots | Not uniquely signed: coarser, more irregular particles change take-off angles and absorption; slower-cooled larger droplets may also show stronger Mg segregation and different oxide chemistry | Mixed lot: volume-weighted **D50 ≈260 µm**, only **32%** near-spherical; 6063 lot: **D50 ≈97 µm**, **70%** near-spherical. Published Mg enrichment increased from about **9×** for **4–12 µm** powder to about **21×** for **30–50 µm** powder | Present dataset; larger droplets remain hot longer and can develop greater surface segregation, while particle morphology changes X-ray escape paths (giunto2026accuratesemedsquantification pages 17-19, davis1995degassingandsurface pages 6-7). DOI: **10.1007/BF01153939**; **10.1038/s41467-026-76633-x** |
| Lot-to-lot variability among separate atomization runs | Can shift either end member and imitate enrichment or depletion unrelated to mixing | Nominally similar 6063-like lots span Si/Al approximately **0.004–0.0065**—a relative range of roughly **50%**, much larger than the predicted mixture increase of **+0.0009 absolute** or **+14%** | Present dataset. Atomization conditions, cooling history, oxygen exposure, and oxide evolution can alter surface-sensitive powder measurements (raza2021degradationofalsi10mg pages 8-10, carney1990anxrayphotoelectron pages 78-82). DOI: **10.1016/j.matdes.2020.109358** |
| Low raw analytical totals and normalization | Normalization forces incomplete spectra to 100%, amplifying whatever elements were detected and concealing missing mass; relative Si can shift unpredictably if absorption and substrate contributions differ among lots | Raw totals are only **23–47 wt%**, meaning **53–77%** of the nominal total is missing before normalization. This deficiency is several times larger than the expected **+0.12 wt% Si** signal | Present dataset. Absolute analytical totals are a quality-control metric; normalization can hide particle geometry, substrate, absorption, and unmeasured-element errors (giunto2026accuratesemedsquantification pages 5-6, giunto2026accuratesemedsquantification pages 1-3, conconi2023temedsmicroanalysiscomparison pages 1-2). DOI: **10.1038/s41467-026-76633-x**; **10.1016/j.ultramic.2023.113845** |
| Single mixed-charge run with no process replicate | Prevents separation of a reproducible mixing effect from run-specific atomization, pouring, oxidation, or sampling effects | **n = 1** mixture run; therefore no empirical between-run variance. The reported **−0.03 ± 0.07** inferred powder fraction includes statistical error of spectral means only, not process or systematic uncertainty | Present dataset; no DOI. The atomized subset was also non-random because most metal poured unatomized into the catch crucible |
| End members taken from different runs | Baseline mismatch can create an apparent negative powder fraction even if the charge homogenized | The 6063 comparator was produced **4 days after** the mixture, and the second nominal-4047 comparator came from another run. The expected enrichment is only **+0.12 wt% Si**—smaller than plausible inter-run surface and morphology shifts | Present dataset. Powder surface oxide thickness and chemistry vary with atomization, handling, and thermal history (raza2021degradationofalsi10mg pages 8-10, krajnikov2002surfacechemistryof pages 9-11, carney1990anxrayphotoelectron pages 78-82). DOI: **10.1016/j.matdes.2020.109358**; **10.1016/S0169-4332(02)00148-4** |


*Table: The expected mixture enrichment—only +0.12 wt% Si or about +14% in Si/Al—is smaller than several documented geometry, surface-chemistry, normalization, and between-run effects. These confounders prevent the 5 kV loose-powder measurements alone from establishing failed homogenization.*

**The "4047" anomaly is the most revealing datum.** Both lots logged as Al 4047 read Si ≈ 2.1–2.7 wt%, roughly one-fifth of the 11–13 wt% specification. This >4× discrepancy has two possible explanations, neither of which supports using the 5 kV surface EDS to infer bulk mixing: (a) the rod stock is not actually 4047, in which case the expected Si enrichment in the mixture is far smaller than assumed; or (b) the 5 kV EDS on loose powder systematically under-reports Si relative to the alloy's bulk composition. Either way, the small +0.12 wt% signal sought in the mixture cannot be reliably measured.

---

### 2. Coalescence of Oxide-Coated Al Powder Remelted Under Argon Without Flux

Coalescence is not guaranteed and depends critically on stirring and oxide disruption. The alumina film on aluminum powder is amorphous, impermeable to both Al and O diffusion, and has low charge-carrier mobility, acting as a barrier between liquid-metal droplets (osoba2018reviewonoxide pages 1-2, osoba2018reviewonoxide pages 3-4). Without salt flux, the oxide-breaking and coalescence-promoting interfacial-tension reduction is absent (capuzzi2017optimizationofthea pages 30-33, capuzzi2017optimizationofthe pages 30-33). Fluoride-containing fluxes penetrate pores and defects in the oxide film and react with aluminum, promoting coalescence; chloride–fluoride fluxes also reduce metal–salt interfacial tension (capuzzi2017optimizationofthea pages 30-33).

**Published metal recovery data:**

- **Induction melting + argon + ultrasonic treatment** of briquetted AlSi12Cu1 swarf (no flux): approximately **90–95% metal recovery**, with the best result of 94.6% at 400 bar briquetting pressure and argon atmosphere (puga2012factorsaffectingthe pages 3-5, puga2012factorsaffectingthe pages 5-6). Puga et al. (DOI: 10.1016/j.jmatprotec.2009.03.007) demonstrated that induction stirring mechanically breaks oxide films entrapping liquid aluminum, while ultrasonic cavitation at 19.9 kHz further disrupts oxide skins and degasses the melt (puga2012factorsaffectingthe pages 1-3, puga2009recyclingofaluminium pages 1-2, puga2009recyclingofaluminium pages 5-7).

- **Induction melting without argon protection**: recovery dropped to approximately 60–75% due to increased oxidation and dross (puga2009recyclingofaluminium pages 5-7).

- **Resistance furnace melting (no stirring, argon)**: recovery was below 60%, with approximately 30% of the charge converted to dross, because the static melt could not break the oxide envelope around the aluminum (puga2009recyclingofaluminium pages 3-4).

- **Direct melting of loose chips (no prior melt pool)**: 0% recovery due to 100% oxidation (ambaye2025anapproachfor pages 1-2). This demonstrates that a pre-existing liquid pool is essential for chip/powder incorporation.

- **Dross formation** increases with melting time (3–8% over 40–105 min), Mg content, and thin-gauge/high-surface-area feedstock (osoba2018reviewonoxide pages 2-3, capuzzi2017optimizationofthe pages 27-30). Without flux, 5–7% residual metallic Al can remain trapped in nonmetallic residues (capuzzi2017optimizationofthe pages 30-33). Salt-free processing under supergravity conditions has achieved approximately 97% recovery in laboratory experiments (pereira2026rotaryfurnacerecyclingof pages 16-19).

**Relevance to the described experiment.** The ~8 g of unsieved, oxide-skinned Al "4047" powder (30–250 µm, with native oxide) packed inside a solid 6063 bar was remelted under argon (20 ppm O₂) in an induction-heated crucible. The conditions are qualitatively favorable for partial coalescence—there is a liquid pool (the 6063 melts first), induction stirring, and argon cover. However, the powder is not briquetted, there is no ultrasonic melt treatment, and the hold time was only 2.5–3 min. The operators' observation of "clumped" material that appeared to mix gradually is consistent with slow, incomplete oxide-film disruption. The trainer's earlier run also showed "some leftover" with "a visibly thicker layer of oxide," indicating that incomplete coalescence is a real risk under these conditions.

---

### 3. Mixing and Homogenization in Small Induction Melts; Si Dissolution Kinetics

**Electromagnetic stirring velocities.** In induction furnaces, the Lorentz force from the interaction of induced currents with the alternating magnetic field drives recirculating flow. Measured or simulated melt velocities in small-to-moderate electromagnetic stirring systems reach approximately **45–82 mm/s** (li2024effectofelectromagnetic pages 1-2). The stirring intensity scales approximately as specific power divided by frequency, k ≈ P_m / f (garciamichelena2023enhancementofvacuum pages 44-47). Turbulent pulsations between upper and lower recirculation vortices promote compositional and thermal homogenization (garciamichelena2023enhancementofvacuum pages 44-47). In vacuum induction melting, achieving compositional homogeneity can require multiple melting steps for complex alloys but is straightforward for simple binary/ternary systems in a single melt (guglielmi2025inductionmeltingin pages 1-3).

**Si dissolution and diffusion.** Ab initio molecular dynamics simulations by Manga and Poirier (DOI: 10.1088/1361-651x/aacdbc) report silicon self-diffusion coefficients in liquid Al–Si melts of D_Si ≈ 8.2 × 10⁻⁹ m²/s at 900 K for Al–12 at% Si, increasing to approximately 7.5–10 × 10⁻⁹ m²/s at 1000 K depending on composition (manga2018abinitiomolecular pages 7-10). At 830 °C (1103 K), D_Si would be on the order of 1 × 10⁻⁸ m²/s. For a crucible of inner diameter ~30 mm, the purely diffusive mixing time scale is L²/D ≈ (0.015)²/(10⁻⁸) ≈ 22,500 s (~6 h). However, with convective stirring at velocities of ~50 mm/s, the characteristic convective mixing time is L/v ≈ 0.03/0.05 ≈ 0.6 s, and turbulent diffusivity far exceeds molecular diffusivity. Thus, **if the powder coalesces into the melt, compositional homogenization of a ~50 g charge should require on the order of seconds to tens of seconds** with induction stirring.

The dissolution of primary Si particles in a superheated melt is controlled by boundary-layer diffusion and is rapid at superheats above the eutectic (Zhang et al., DOI: 10.1016/S1468-6996(01)00017-1) (zhang2001dissolutionkineticsof pages 1-3). At 830 °C (approximately 250 °C above the Al–Si eutectic at 577 °C), fine eutectic Si from an Al–12 wt% Si alloy would dissolve within seconds. The bottleneck is therefore **not Si dissolution or melt homogenization, but oxide-film rupture and powder coalescence.**

---

### 4. How Well Does Low-kV EDS on Loose Atomized Al-Si(-Mg) Powder Represent Bulk?

**It does not represent bulk composition reliably.** Multiple lines of evidence converge:

**Surface Si depletion.** XPS and STEM-EDS of gas-atomized AlSi10Mg powder show that the surface oxide is primarily Al₂O₃ with no detectable Si; Si remains in its elemental or silicide form below the oxide layer (raza2021degradationofalsi10mg pages 4-6, raza2021degradationofalsi10mg pages 6-8). In water-atomized Al alloy powders, XPS/AES similarly found that Si does not incorporate into the oxide film and that the Si LMM fine structure remains elemental (krajnikov2002surfacechemistryof pages 9-11). Thus, the outermost ~4 nm of the particle—which dominates the 5 kV EDS signal given the ~0.3–0.4 µm X-ray range—is enriched in Al₂O₃/MgAl₂O₄ and depleted in Si.

**Mg surface enrichment.** XPS studies on gas-atomized Al-alloy powders report Mg surface enrichment factors (E_f) of approximately:
- 4–8× for water-atomized Al alloys (krajnikov2002surfacechemistryof pages 9-11)
- 7–21× for 1% Mg gas-atomized Al alloy powders, **increasing with particle size**: E_f ≈ 9× for 4–12 µm particles and ≈ 21× for 30–50 µm particles (davis1995degassingandsurface pages 6-7)

This particle-size dependence arises because larger droplets remain molten longer during atomization, allowing more Mg to diffuse to the surface and oxidize (davis1995degassingandsurface pages 6-7). Virgin AlSi10Mg powder (rapidly solidified) shows no detectable Mg₁ₛ signal by XPS, but Mg enrichment as MgAl₂O₄ develops with aging, handling, and thermal exposure (raza2021degradationofalsi10mg pages 4-6, raza2021degradationofalsi10mg pages 6-8).

**Oxide thickness.** Virgin gas-atomized AlSi10Mg has an oxide thickness of approximately 4 nm (raza2021degradationofalsi10mg pages 8-10, raza2021degradationofalsi10mg pages 6-8). For other gas-atomized Al alloys, XPS-determined oxide thicknesses ranged from 1.6 to 2.4 nm, increasing slightly with particle size (davis1995degassingandsurface pages 6-7). With aging and reuse, oxide thickness increases to approximately 18 nm (6 months) and 38 nm (30 months); spatter particles can have oxide nodules of 50–125 nm (raza2021degradationofalsi10mg pages 8-10, raza2021degradationofalsi10mg pages 6-8).

**Particle geometry and absorption.** EDS quantification on rough, irregular powder particles shows approximately 24% relative standard deviation, versus 8% for polished samples (miler2013accuracyandprecision pages 1-2). Only approximately 38% of mineral phases could be identified reliably from rough-particle EDS. The standard flat-specimen absorption correction (path length ℓ(z) = z csc Ψ) is invalid for irregular particles; local surface tilt and curvature alter the effective absorption path, creating composition-dependent systematic errors (giunto2026accuratesemedsquantification pages 17-19). Since the mass absorption coefficient of Al for Si Kα is approximately 9× that for Al Kα, irregular geometry preferentially suppresses the Si signal. Normalization of raw totals of 23–47% to 100% further amplifies whichever elements happen to be detected and conceals substrate, absorption, and geometry artifacts (giunto2026accuratesemedsquantification pages 5-6, giunto2026accuratesemedsquantification pages 1-3, conconi2023temedsmicroanalysiscomparison pages 1-2).

**Consistency check.** The user's polished AlSi10Mg control returns Si = 11.7–11.9 wt% (Si/Al = 0.084–0.085), correctly recovering the bulk value—on a flat, polished specimen. Commercial gas-atomized AlSi10Mg powder at 15 kV gave Si/Al approximately 20% below the polished reference, consistent with the combined surface-depletion and geometry effects discussed above.

---

### 5. Verdict and Cheapest Decisive Experiments

**Verdict: The 5 kV EDS data on loose powder are inconclusive regarding homogenization.** The expected signal (+0.12 wt% Si, or +14% in Si/Al) is smaller than:
- the lot-to-lot spread among nominally identical rod runs (Si/Al spans ~0.004–0.0065, a ~50% relative range);
- the documented geometry-dependent RSD of EDS on rough particles (~24%);
- the systematic Si depletion in the analyzed near-surface volume relative to bulk;
- the normalization artifact from raw totals of only 23–47%;
- the absence of replicate mixture runs (n = 1) and the use of end members from different runs.

Furthermore, both "4047" lots reading approximately one-fifth of nominal Si constitutes strong evidence that **5 kV surface EDS does not track bulk Si in these powders, or the stock is mislabeled.** Either explanation invalidates the inferred powder fraction.

That said, the metallurgical scenario (oxide-coated powder in a small induction melt held only 2.5–3 min, without flux or ultrasonic treatment, with operators observing clumping) is consistent with **plausible incomplete coalescence,** even if this particular measurement cannot prove it.

**Cheapest decisive experiments, ranked by cost and information yield:**

1. **ICP-OES of acid-dissolved powder** (~$50–150 per sample, results in 1–2 days). Dissolve and analyze three samples: (a) the mixture lot u23y78, (b) a portion of the packed "4047" powder lot 9fxeqt, and (c) the 6063 rod stock. This immediately resolves whether the stock is actually 4047 (11–13 wt% Si) or mislabeled, and whether the mixture bulk composition matches the charge-weighted average. This is the single most informative and cheapest experiment.

2. **Mount, polish, and analyze cross-sections at 15 kV.** Embed a sample of the mixture powder in epoxy, grind/polish to expose cross-sections, and perform EDS at 15 kV (interaction volume ~2–3 µm, now sampling bulk rather than the oxide-enriched surface). This eliminates surface and geometry artifacts and provides the actual bulk Si and Mg content of individual particles. Particle-by-particle analysis can further reveal whether two distinct populations (high-Si and low-Si) persist—the definitive test for incomplete homogenization.

3. **Sample the un-atomized metal in the catch crucible.** Most of the charge poured un-atomized. Sectioning, polishing, and performing EDS or optical emission spectroscopy (OES) on this material would reveal whether it homogenized, and whether oxide-rich inclusions or unmixed powder remnants are present.

4. **Replicate mixed-charge atomization runs** with controlled, verified alloy inputs and simultaneous ICP-OES analysis.

Of these, **ICP-OES of three dissolved samples is the decisive experiment at minimum cost.** It eliminates all surface, geometry, normalization, and particle-morphology confounders in a single step.

References

1. (miler2013accuracyandprecision pages 1-2): Miloš Miler and Breda Mirtič. Accuracy and precision of eds analysis for identification of metal-bearing minerals in polished and rough particle samples. Geologija, 56:5-17, Jun 2013. URL: https://doi.org/10.5474/geologija.2013.001, doi:10.5474/geologija.2013.001. This article has 35 citations.

2. (giunto2026accuratesemedsquantification pages 1-3): A. Giunto, Yu-Xing Fei, Pragnay Nevatia, B. Rendy, N. Szymanski, and G. Ceder. Accurate sem-eds quantification, automation, and machine learning enable high-throughput compositional characterization of powders. Nature Communications, Aug 2026. URL: https://doi.org/10.1038/s41467-026-76633-x, doi:10.1038/s41467-026-76633-x. This article has 8 citations and is from a highest quality peer-reviewed journal.

3. (giunto2026accuratesemedsquantification pages 17-19): A. Giunto, Yu-Xing Fei, Pragnay Nevatia, B. Rendy, N. Szymanski, and G. Ceder. Accurate sem-eds quantification, automation, and machine learning enable high-throughput compositional characterization of powders. Nature Communications, Aug 2026. URL: https://doi.org/10.1038/s41467-026-76633-x, doi:10.1038/s41467-026-76633-x. This article has 8 citations and is from a highest quality peer-reviewed journal.

4. (giunto2026accuratesemedsquantification pages 5-6): A. Giunto, Yu-Xing Fei, Pragnay Nevatia, B. Rendy, N. Szymanski, and G. Ceder. Accurate sem-eds quantification, automation, and machine learning enable high-throughput compositional characterization of powders. Nature Communications, Aug 2026. URL: https://doi.org/10.1038/s41467-026-76633-x, doi:10.1038/s41467-026-76633-x. This article has 8 citations and is from a highest quality peer-reviewed journal.

5. (raza2021degradationofalsi10mg pages 8-10): Ahmad Raza, Tobias Fiegl, Imran Hanif, Andreas MarkstrÖm, Martin Franke, Carolin Körner, and Eduard Hryha. Degradation of alsi10mg powder during laser based powder bed fusion processing. Materials & Design, 198:109358, Jan 2021. URL: https://doi.org/10.1016/j.matdes.2020.109358, doi:10.1016/j.matdes.2020.109358. This article has 98 citations and is from a highest quality peer-reviewed journal.

6. (raza2021degradationofalsi10mg pages 4-6): Ahmad Raza, Tobias Fiegl, Imran Hanif, Andreas MarkstrÖm, Martin Franke, Carolin Körner, and Eduard Hryha. Degradation of alsi10mg powder during laser based powder bed fusion processing. Materials & Design, 198:109358, Jan 2021. URL: https://doi.org/10.1016/j.matdes.2020.109358, doi:10.1016/j.matdes.2020.109358. This article has 98 citations and is from a highest quality peer-reviewed journal.

7. (krajnikov2002surfacechemistryof pages 9-11): A. Krajnikov, M. Gastel, H. Ortner, and V. V. Likutin. Surface chemistry of water atomised aluminium alloy powders. Applied Surface Science, 191:26-43, May 2002. URL: https://doi.org/10.1016/s0169-4332(02)00148-4, doi:10.1016/s0169-4332(02)00148-4. This article has 26 citations and is from a domain leading peer-reviewed journal.

8. (raza2021degradationofalsi10mg pages 6-8): Ahmad Raza, Tobias Fiegl, Imran Hanif, Andreas MarkstrÖm, Martin Franke, Carolin Körner, and Eduard Hryha. Degradation of alsi10mg powder during laser based powder bed fusion processing. Materials & Design, 198:109358, Jan 2021. URL: https://doi.org/10.1016/j.matdes.2020.109358, doi:10.1016/j.matdes.2020.109358. This article has 98 citations and is from a highest quality peer-reviewed journal.

9. (davis1995degassingandsurface pages 6-7): S. J. Davis, A. P. Miodownik, and J. F. Watts. Degassing and surface analysis of gas atomized aluminium alloy powders. Journal of Materials Science, 30:3811-3819, Aug 1995. URL: https://doi.org/10.1007/bf01153939, doi:10.1007/bf01153939. This article has 13 citations and is from a peer-reviewed journal.

10. (carney1990anxrayphotoelectron pages 78-82): TJ Carney. An x-ray photoelectron spectroscopy study of rapidly solidified aluminium alloy powders. Unknown journal, 1990.

11. (conconi2023temedsmicroanalysiscomparison pages 1-2): Roberto Conconi, Gennaro Ventruti, Fernando Nieto, and Giancarlo Capitani. Tem-eds microanalysis: comparison among the standardless, cliff &amp; lorimer and absorption correction quantification methods. Ultramicroscopy, 254:113845, Dec 2023. URL: https://doi.org/10.1016/j.ultramic.2023.113845, doi:10.1016/j.ultramic.2023.113845. This article has 32 citations and is from a peer-reviewed journal.

12. (osoba2018reviewonoxide pages 1-2): L. Osoba, O. Owolabi, S. I. Talabi, and S. Adeosun. Review on oxide formation and aluminum recovery mechanism during secondary smelting. ArXiv, 2:45-51, Jul 2018. URL: https://doi.org/10.7494/jcme.2018.2.2.45, doi:10.7494/jcme.2018.2.2.45. This article has 23 citations.

13. (osoba2018reviewonoxide pages 3-4): L. Osoba, O. Owolabi, S. I. Talabi, and S. Adeosun. Review on oxide formation and aluminum recovery mechanism during secondary smelting. ArXiv, 2:45-51, Jul 2018. URL: https://doi.org/10.7494/jcme.2018.2.2.45, doi:10.7494/jcme.2018.2.2.45. This article has 23 citations.

14. (capuzzi2017optimizationofthea pages 30-33): S Capuzzi. Optimization of the aluminium refining process. Unknown journal, 2017.

15. (capuzzi2017optimizationofthe pages 30-33): S Capuzzi. Optimization of the aluminium refining process. Unknown journal, 2017.

16. (puga2012factorsaffectingthe pages 3-5): Hélder Puga, Joaquim Barbosa, and Carlos Silva Ribeiro. Factors affecting the metal recovery yield during induction melting of aluminium swarf. Materials Science Forum, 730-732:781-786, Nov 2012. URL: https://doi.org/10.4028/www.scientific.net/msf.730-732.781, doi:10.4028/www.scientific.net/msf.730-732.781. This article has 7 citations and is from a peer-reviewed journal.

17. (puga2012factorsaffectingthe pages 5-6): Hélder Puga, Joaquim Barbosa, and Carlos Silva Ribeiro. Factors affecting the metal recovery yield during induction melting of aluminium swarf. Materials Science Forum, 730-732:781-786, Nov 2012. URL: https://doi.org/10.4028/www.scientific.net/msf.730-732.781, doi:10.4028/www.scientific.net/msf.730-732.781. This article has 7 citations and is from a peer-reviewed journal.

18. (puga2012factorsaffectingthe pages 1-3): Hélder Puga, Joaquim Barbosa, and Carlos Silva Ribeiro. Factors affecting the metal recovery yield during induction melting of aluminium swarf. Materials Science Forum, 730-732:781-786, Nov 2012. URL: https://doi.org/10.4028/www.scientific.net/msf.730-732.781, doi:10.4028/www.scientific.net/msf.730-732.781. This article has 7 citations and is from a peer-reviewed journal.

19. (puga2009recyclingofaluminium pages 1-2): H. Puga, J. Barbosa, D. Soares, F. Silva, and S. Ribeiro. Recycling of aluminium swarf by direct incorporation in aluminium melts. Journal of Materials Processing Technology, 209:5195-5203, Jun 2009. URL: https://doi.org/10.1016/j.jmatprotec.2009.03.007, doi:10.1016/j.jmatprotec.2009.03.007. This article has 137 citations and is from a domain leading peer-reviewed journal.

20. (puga2009recyclingofaluminium pages 5-7): H. Puga, J. Barbosa, D. Soares, F. Silva, and S. Ribeiro. Recycling of aluminium swarf by direct incorporation in aluminium melts. Journal of Materials Processing Technology, 209:5195-5203, Jun 2009. URL: https://doi.org/10.1016/j.jmatprotec.2009.03.007, doi:10.1016/j.jmatprotec.2009.03.007. This article has 137 citations and is from a domain leading peer-reviewed journal.

21. (puga2009recyclingofaluminium pages 3-4): H. Puga, J. Barbosa, D. Soares, F. Silva, and S. Ribeiro. Recycling of aluminium swarf by direct incorporation in aluminium melts. Journal of Materials Processing Technology, 209:5195-5203, Jun 2009. URL: https://doi.org/10.1016/j.jmatprotec.2009.03.007, doi:10.1016/j.jmatprotec.2009.03.007. This article has 137 citations and is from a domain leading peer-reviewed journal.

22. (ambaye2025anapproachfor pages 1-2): Mebrhit Ambaye, Elias Berhe, B. Selvam, and Andinet Tilahun. An approach for recycling of aluminum machining chips and characterizing its castings. Advances in Materials Science and Engineering, Jan 2025. URL: https://doi.org/10.1155/amse/8852669, doi:10.1155/amse/8852669. This article has 2 citations.

23. (osoba2018reviewonoxide pages 2-3): L. Osoba, O. Owolabi, S. I. Talabi, and S. Adeosun. Review on oxide formation and aluminum recovery mechanism during secondary smelting. ArXiv, 2:45-51, Jul 2018. URL: https://doi.org/10.7494/jcme.2018.2.2.45, doi:10.7494/jcme.2018.2.2.45. This article has 23 citations.

24. (capuzzi2017optimizationofthe pages 27-30): S Capuzzi. Optimization of the aluminium refining process. Unknown journal, 2017.

25. (pereira2026rotaryfurnacerecyclingof pages 16-19): Antonio Clareti Pereira. Rotary-furnace recycling of aluminum scrap and dross: a critical review of feedstock–flux–furnace interactions, metal recovery, emissions, and circularity. Journal International Review of Research Studies, Aug 2026. URL: https://doi.org/10.66104/vnhbpj53, doi:10.66104/vnhbpj53. This article has 1 citations.

26. (li2024effectofelectromagnetic pages 1-2): ZeWen Li, Hao Chen, and Zheng Liu. Effect of electromagnetic stirring method on flow characteristics of a356 aluminum alloy melt. International Journal of Lightweight Materials and Manufacture, Dec 2024. URL: https://doi.org/10.1016/j.ijlmm.2024.12.004, doi:10.1016/j.ijlmm.2024.12.004. This article has 3 citations and is from a peer-reviewed journal.

27. (garciamichelena2023enhancementofvacuum pages 44-47): Pablo Garcia-Michelena. Enhancement of vacuum induction melting through numerical and experimental investigation. Dissertation, Jan 2023. URL: https://doi.org/10.48764/s1j3-q157, doi:10.48764/s1j3-q157. This article has 1 citations.

28. (guglielmi2025inductionmeltingin pages 1-3): M. Guglielmi, E. Baake, A. Koppen, E. Holzmann, and S. Herbst. Induction melting in cold crucible furnace for the production of components in turbine applications. Magnetohydrodynamics, 61:43-54, Jan 2025. URL: https://doi.org/10.22364/mhd.61.1-2.5, doi:10.22364/mhd.61.1-2.5. This article has 0 citations and is from a peer-reviewed journal.

29. (manga2018abinitiomolecular pages 7-10): Venkateswara Rao Manga and D R Poirier. Ab initio molecular dynamics simulation of self-diffusion in al–si binary melts. Modelling and Simulation in Materials Science and Engineering, 26:065006, Jul 2018. URL: https://doi.org/10.1088/1361-651x/aacdbc, doi:10.1088/1361-651x/aacdbc. This article has 25 citations and is from a peer-reviewed journal.

30. (zhang2001dissolutionkineticsof pages 1-3): Rong Zhang, Qiufang Cao, Shuxian Pang, Yun Wei, and Liu Liu. Dissolution kinetics of primary silicon in hypereutectic al–si melt. Science and Technology of Advanced Materials, 2:3-5, Jan 2001. URL: https://doi.org/10.1016/s1468-6996(01)00017-1, doi:10.1016/s1468-6996(01)00017-1. This article has 55 citations and is from a peer-reviewed journal.
