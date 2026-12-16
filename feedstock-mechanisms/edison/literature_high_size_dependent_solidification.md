# Edison job-futurehouse-paperqa3-high result: literature_high_size_dependent_solidification

**Task ID:** `989a028d-84a6-4305-8445-dc46c15a5b1a`  
**Status:** success

<details><summary>Query</summary>

```text
Context. A university lab runs a small ultrasonic atomizer (an AMAZEMET rePOWDER: a melt stream poured
onto a vibrating plate on a sonotrode, under argon, 0.2-1.1 kg charges). With the same machine and no
per-alloy parameter search beyond the plate and booster, it has made powder of aluminum alloys (4047,
about Al-12Si; 6063) and of a nickel-aluminum bronze (UNS C63000, Cu-10Al-5Ni-4Fe). The lab wants to
use the atomizer as an instrument for a materials-science question rather than as a powder supply:
what a freezing droplet captures (solute, second phases, oxide skin) and which phase it selects, as a
function of droplet size and composition, and how that state carries into a laser powder bed fusion
(LPBF) or directed energy deposition (DED) part.

Question (literature values). For atomized droplets and powders of (i) hypo- and near-eutectic Al-Si
alloys (AlSi10Mg, AlSi12, 4047) and (ii) nickel-aluminum bronze (Cu-9 to 11Al-4 to 5Ni-3 to 5Fe), what
do published studies report about how microstructure and phase selection change with particle size?
Cover: cooling rate against droplet diameter (Newtonian or other heat-transfer estimates, and measured
values), nucleation undercooling against size, cell or dendrite arm spacing against size with the
fitted relation (lambda = A * cooling_rate^-n, with A and n for these alloys), primary Si against
alpha-Al dendrites against eutectic, Si supersaturation in alpha-Al and where Mg and Fe go; for
nickel-aluminum bronze, retained beta or martensitic beta-prime against alpha plus kappa phases
(kappa I to IV) as a function of particle size or cooling rate; and how Scheil-Gulliver or equilibrium
CALPHAD predictions compare with the phase fractions observed in powder. Report the particle size or
cooling rate at which phase selection switches, with values, units and DOIs, and separate measured
values from model estimates.

```

</details>

Question: Context. A university lab runs a small ultrasonic atomizer (an AMAZEMET rePOWDER: a melt stream poured
onto a vibrating plate on a sonotrode, under argon, 0.2-1.1 kg charges). With the same machine and no
per-alloy parameter search beyond the plate and booster, it has made powder of aluminum alloys (4047,
about Al-12Si; 6063) and of a nickel-aluminum bronze (UNS C63000, Cu-10Al-5Ni-4Fe). The lab wants to
use the atomizer as an instrument for a materials-science question rather than as a powder supply:
what a freezing droplet captures (solute, second phases, oxide skin) and which phase it selects, as a
function of droplet size and composition, and how that state carries into a laser powder bed fusion
(LPBF) or directed energy deposition (DED) part.

Question (literature values). For atomized droplets and powders of (i) hypo- and near-eutectic Al-Si
alloys (AlSi10Mg, AlSi12, 4047) and (ii) nickel-aluminum bronze (Cu-9 to 11Al-4 to 5Ni-3 to 5Fe), what
do published studies report about how microstructure and phase selection change with particle size?
Cover: cooling rate against droplet diameter (Newtonian or other heat-transfer estimates, and measured
values), nucleation undercooling against size, cell or dendrite arm spacing against size with the
fitted relation (lambda = A * cooling_rate^-n, with A and n for these alloys), primary Si against
alpha-Al dendrites against eutectic, Si supersaturation in alpha-Al and where Mg and Fe go; for
nickel-aluminum bronze, retained beta or martensitic beta-prime against alpha plus kappa phases
(kappa I to IV) as a function of particle size or cooling rate; and how Scheil-Gulliver or equilibrium
CALPHAD predictions compare with the phase fractions observed in powder. Report the particle size or
cooling rate at which phase selection switches, with values, units and DOIs, and separate measured
values from model estimates.


## Microstructure and Phase Selection in Atomized Al-Si and Nickel-Aluminum Bronze Powders: Literature Survey

### 1. Cooling Rate versus Droplet Diameter

The cooling rate of an atomized droplet scales inversely with its diameter, governed primarily by convective heat transfer to the atomization gas. The Newtonian lumped-parameter heat balance for a spherical droplet yields a cooling rate that depends on the effective heat-transfer coefficient (itself a function of gas thermal conductivity, Reynolds number, and Prandtl number), droplet density, specific heat, and diameter (yang2019microstructureevolutionof pages 4-6, gianoglio2021onthecooling pages 3-5). For gas-atomized Al-4.5Cu powders, Gianoglio et al. fitted the experimentally measured (cell-spacing-inferred) cooling rate as CR = (2.96 ± 0.12) × 10⁶ × d⁻¹·⁶⁷±⁰·⁰⁸ K s⁻¹ (d in µm), while their Newtonian heat-transfer model yielded CR = (2.310 ± 0.015) × 10⁷ × d⁻¹·⁵⁹±⁰·⁰² K s⁻¹, which systematically overpredicts because it neglects interparticle thermal interactions and uses approximate constant parameters (gianoglio2021onthecooling pages 3-5, gianoglio2021onthecooling pages 5-6). Mullis et al. reported for gas-atomized Al-4Cu that SDAS-inferred cooling rates ranged from approximately 320 K s⁻¹ for the 150–212 µm sieve fraction to approximately 11,000 K s⁻¹ for particles below 38 µm (mullis2013estimationofcooling pages 8-11, mullis2013estimationofcooling pages 14-15, mullis2013estimationofcooling pages 11-14). Convection dominates the heat removal at larger particle sizes (by a factor of ~10 over conduction at 200 µm), while conduction gains relative importance for smaller particles (factor ~3 at 20 µm) (gianoglio2021onthecooling pages 5-6). Radiation is negligible for aluminum alloys across all practical particle sizes (gianoglio2021onthecooling pages 5-6). Helium atomization produces faster cooling than nitrogen because of its superior thermal conductivity and heat-transfer coefficient (genau2004microstructuraldevelopmentin pages 7-12).

For Al-Si12 single powder particles studied via differential fast-scanning calorimetry (DFSC), Yang et al. imposed cooling rates from 100 to 90,000 K s⁻¹ on individual particles of 6–28 µm diameter, providing direct control over both size and cooling rate independently of an atomization process (yang2021nucleationbehaviourand pages 5-6, yang2021nucleationbehaviourand pages 6-8). A single-datum example from the literature compilation by Stella reported a 22 µm Al-Si10 particle solidifying at 50,000 K s⁻¹ (stella2026processabilityofrecycled pages 28-31).

The following table summarizes cooling-rate–diameter relationships from the literature:

| Reference | Alloy | Method | Particle-size range, *d* | Cooling-rate range, CR | Diameter relation (*d* in µm; CR in K·s⁻¹) | DOI |
|---|---|---|---:|---:|---|---|
| Yang et al. (2021) | Al–12Si (mass%) | **Measured:** differential fast-scanning calorimetry (DFSC) of individual particles; imposed cooling rate | 6–28 µm for quantitative nucleation analysis | 100–90,000 K·s⁻¹; for particles >23 µm, high-rate thermal lag limits reliable undercooling measurements above ≈10,000 K·s⁻¹ | No atomization diameter–CR fit reported; cooling rate was imposed independently of diameter (yang2021nucleationbehaviourand pages 5-6, yang2021nucleationbehaviourand pages 6-8) | [10.1007/s10853-021-06096-6](https://doi.org/10.1007/s10853-021-06096-6) |
| Mullis et al. (2013) | Al–4Cu | **Estimated from measurements:** mean SDAS converted to cooling rate using five literature calibrations | <38 to 150–212 µm | ≈11,000 K·s⁻¹ (<38 µm) to ≈320 K·s⁻¹ (150–212 µm) | Reported fit: CR = 0.187 × 10⁶ *d*⁻⁰·¹⁶⁷; exponent/value should be checked against the typeset original because it appears inconsistent with the stated endpoint rates (mullis2013estimationofcooling pages 8-11, mullis2013estimationofcooling pages 14-15, mullis2013estimationofcooling pages 11-14) | [10.1007/s11663-013-9856-2](https://doi.org/10.1007/s11663-013-9856-2) |
| Gianoglio et al. (2021) | Al–4.5Cu | **Measured/inferred:** cell spacing; **model:** Newtonian lumped heat balance including conduction, convection, radiation, and latent heat | ≈20–200 µm | Size-dependent values presented graphically | Experimental: CR = (2.96 ± 0.12) × 10⁶ *d*⁻¹·⁶⁷±⁰·⁰⁸; heat-transfer model: CR = (2.310 ± 0.015) × 10⁷ *d*⁻¹·⁵⁹±⁰·⁰². The model overpredicts CR because it neglects interparticle thermal interaction and uses approximate heat-transfer parameters (gianoglio2021onthecooling pages 3-5, gianoglio2021onthecooling pages 5-6) | [10.1007/s11661-021-06325-2](https://doi.org/10.1007/s11661-021-06325-2) |
| Stella (2026) | AlSi10Mg / Al–Si10 | **Literature compilation/example:** controlled rapid solidification of one particle | 22 µm datum | 50,000 K·s⁻¹ at 22 µm | Single datum; no fitted diameter law (stella2026processabilityofrecycled pages 28-31) | Not reported in retrieved source |
| Genau (2004) | Al–Si alloys | **Model:** Newtonian convective cooling of spherical Al droplets at relative gas velocity ≈Mach 1 | Diameter-dependent curve; numerical range not recoverable from retrieved text | Numerical range not recoverable from retrieved text | Qualitative inverse diameter dependence; helium predicts faster cooling than nitrogen because of its larger thermal conductivity and heat-transfer coefficient (genau2004microstructuraldevelopmentin pages 7-12) | [10.2172/835374](https://doi.org/10.2172/835374) |


*Table: Comparison of measured, microstructure-inferred, and Newtonian-model cooling rates for atomized Al–Si and Al–Cu droplets. It distinguishes imposed DFSC rates from atomization-derived diameter laws and flags an apparent inconsistency in the retrieved Mullis fit.*

### 2. Nucleation Undercooling versus Droplet Size

Nucleation undercooling increases with decreasing particle diameter because finer droplets statistically contain fewer heterogeneous nucleation sites and thus require greater supercooling before nucleation occurs (das2001undercoolingandglass pages 1-2). Yang et al. identified a critical diameter threshold at approximately 23 µm for Al-Si12 particles: below 23 µm (Group I), only surface heterogeneous nucleation on the inherent Al₂O₃ oxide layer dominates across all studied cooling rates (contact angle ~103–114°), while above 23 µm (Group II), the dominant nucleation mechanism transitions from surface to bulk heterogeneous nucleation (on internal impurities, contact angle ~34°) with increasing cooling rate (yang2021nucleationbehaviourand pages 6-8, yang2021nucleationbehaviourand pages 8-10). This was interpreted through a modified classical nucleation theory (CNT) model. The measured undercoolings for Group I particles ranged from 89 K (20 µm, 100 K s⁻¹) to 137 K (21 µm, 50,000 K s⁻¹), while Group II particles showed lower undercoolings of 76–96 K across the same cooling-rate range (yang2021nucleationbehaviourand pages 8-10).

Trivedi, Jin, and Anderson measured eutectic spacing in gas-atomized Al-12.6Si droplets (10–106 µm) and used the Trivedi-Magnin-Kurz (TMK) rapid-solidification eutectic model to infer interface velocity and undercooling as functions of distance within each droplet (trivedi2003dynamicalevolutionof pages 4-7, trivedi2003dynamicalevolutionof pages 7-9, trivedi2003dynamicalevolutionof pages 9-11). The apparent nucleation undercooling was approximately 119.5 K for a 15 µm droplet and 79.6 K for a 27 µm droplet; the maximum undercooling reached approximately 150 K at 15 µm (trivedi2003dynamicalevolutionof pages 7-9, trivedi2003dynamicalevolutionof pages 9-11). Interface velocities ranged from 0.8–4.2 cm s⁻¹ in 15 µm droplets to 0.6–2.9 cm s⁻¹ in 27 µm droplets, with both velocity and undercooling decreasing during solidification due to recalescence (trivedi2003dynamicalevolutionof pages 7-9).

Das et al. reported for eutectic Al-Si powders below 20 µm that crystallization typically occurred at approximately 140 K undercooling, with a maximum of about 160 K at 20 K min⁻¹ cooling rate, increasing to 175 K at 500 K s⁻¹ and approximately 195 K at 10⁴–10⁵ K s⁻¹ (das2001undercoolingandglass pages 2-4, das2001undercoolingandglass pages 1-2).

| Reference | Alloy | Droplet diameter (µm) | Undercooling (K) | Cooling rate (K·s⁻¹) | Method / interpretation | DOI |
|---|---:|---:|---:|---:|---|---|
| Yang et al. (2021) (yang2021nucleationbehaviourand pages 8-10) | Al–12Si | 20 | 89 | 100 | DFSC measurement; Group I, surface heterogeneous nucleation | [10.1007/s10853-021-06096-6](https://doi.org/10.1007/s10853-021-06096-6) |
| Yang et al. (2021) (yang2021nucleationbehaviourand pages 8-10) | Al–12Si | 22 | 113 | 500 | DFSC measurement; Group I, surface heterogeneous nucleation | [10.1007/s10853-021-06096-6](https://doi.org/10.1007/s10853-021-06096-6) |
| Yang et al. (2021) (yang2021nucleationbehaviourand pages 8-10) | Al–12Si | 19 | 115 | 5,000 | DFSC measurement; Group I, surface heterogeneous nucleation | [10.1007/s10853-021-06096-6](https://doi.org/10.1007/s10853-021-06096-6) |
| Yang et al. (2021) (yang2021nucleationbehaviourand pages 8-10) | Al–12Si | 21 | 137 | 50,000 | DFSC measurement; Group I, surface heterogeneous nucleation | [10.1007/s10853-021-06096-6](https://doi.org/10.1007/s10853-021-06096-6) |
| Yang et al. (2021) (yang2021nucleationbehaviourand pages 8-10) | Al–12Si | 33 | 76 | 100 | DFSC measurement; Group II, surface nucleation at low rate | [10.1007/s10853-021-06096-6](https://doi.org/10.1007/s10853-021-06096-6) |
| Yang et al. (2021) (yang2021nucleationbehaviourand pages 8-10) | Al–12Si | 34 | 91 | 500 | DFSC measurement; Group II, surface-to-bulk transition | [10.1007/s10853-021-06096-6](https://doi.org/10.1007/s10853-021-06096-6) |
| Yang et al. (2021) (yang2021nucleationbehaviourand pages 8-10) | Al–12Si | 32 | 93 | 5,000 | DFSC measurement; Group II, increasing bulk heterogeneous contribution | [10.1007/s10853-021-06096-6](https://doi.org/10.1007/s10853-021-06096-6) |
| Yang et al. (2021) (yang2021nucleationbehaviourand pages 8-10) | Al–12Si | 31 | 96 | 50,000 | DFSC measurement; Group II, surface plus bulk nucleation | [10.1007/s10853-021-06096-6](https://doi.org/10.1007/s10853-021-06096-6) |
| Yang et al. (2021) (yang2021nucleationbehaviourand pages 6-8, yang2021nucleationbehaviourand pages 10-12) | Al–12Si | 23 (threshold) | ≈95 characteristic crossover | Rate-dependent | CNT fit plus DFSC: below 23 µm, surface nucleation dominates throughout; above 23 µm, the dominant mechanism changes from surface to bulk with increasing rate | [10.1007/s10853-021-06096-6](https://doi.org/10.1007/s10853-021-06096-6) |
| Trivedi et al. (2003) (trivedi2003dynamicalevolutionof pages 7-9, trivedi2003dynamicalevolutionof pages 9-11) | Al–12.6Si | 15 | 119.5 apparent; maximum ≈150 | Not reported directly | Inferred from measured eutectic spacing using rapid-solidification growth model; interface velocity 0.8–4.2 cm·s⁻¹ | [10.1016/S1359-6454(02)00226-4](https://doi.org/10.1016/S1359-6454(02)00226-4) |
| Trivedi et al. (2003) (trivedi2003dynamicalevolutionof pages 7-9, trivedi2003dynamicalevolutionof pages 9-11) | Al–12.6Si | 27 | 79.6 apparent | Not reported directly | Inferred from measured eutectic spacing using rapid-solidification growth model; interface velocity 0.6–2.9 cm·s⁻¹ | [10.1016/S1359-6454(02)00226-4](https://doi.org/10.1016/S1359-6454(02)00226-4) |
| Das et al. (2001) (das2001undercoolingandglass pages 2-4, das2001undercoolingandglass pages 1-2) | Eutectic Al–Si | <20 | ≈140 typical; maximum ≈160 | 0.333 (20 K·min⁻¹) | Powder crystallization measurement; isolated fine droplets commonly nucleated near 140 K undercooling | [10.1016/S0921-5093(00)01483-0](https://doi.org/10.1016/S0921-5093(00)01483-0) |
| Das et al. (2001) (das2001undercoolingandglass pages 2-4) | Eutectic Al–Si | Not assigned | ≈175 maximum | 500 | Rapid-cooling measurement; size not specified for this maximum | [10.1016/S0921-5093(00)01483-0](https://doi.org/10.1016/S0921-5093(00)01483-0) |
| Das et al. (2001) (das2001undercoolingandglass pages 2-4) | Eutectic Al–Si | Not assigned | ≈195 maximum | 10⁴–10⁵ | Rapid-solidification measurement; size not specified for this maximum | [10.1016/S0921-5093(00)01483-0](https://doi.org/10.1016/S0921-5093(00)01483-0) |


*Table: Measured and model-inferred nucleation undercooling data show increasing undercooling with decreasing droplet size and increasing cooling rate. The clearest mechanistic switch is near 23 µm in Al–12Si, below which oxide-surface nucleation dominates.*

### 3. Cell/Dendrite Arm Spacing versus Cooling Rate

The widely used power-law relationship λ = A × CR⁻ⁿ (with λ in µm and CR in K s⁻¹) for rapidly cooled aluminum alloys was established by Matyja et al. with A = 43.2 µm and n = 0.324, based on splat-quenching experiments (yang2021nucleationbehaviourand pages 10-12, hyer2021compositiondependentsolidificationcracking pages 7-9). This calibration has been adopted for LPBF Al-Si alloys: Hyer et al. used it to estimate cooling rates of 10⁶–10⁷ K s⁻¹ from measured cell sizes of approximately 300 nm in LPBF Al-12.6Si, with a freezing time of approximately 10⁻⁶ s (hyer2021compositiondependentsolidificationcracking pages 7-9).

However, Yang et al. found that for single Al-Si12 particles solidified in DFSC, the fitted exponents were much smaller: n = 0.08 for Group I (< 23 µm) and n = 0.09 for Group II (> 23 µm) particles (yang2021nucleationbehaviourand pages 10-12). These unusually low exponents indicate that in constrained micro-volumes, the dendrite arm spacing is controlled not only by coarsening but also by the high nucleation undercooling and finite-volume heat distribution, making the standard A = 43.2, n = 0.324 calibration inapplicable to individual small particles (yang2021nucleationbehaviourand pages 10-12). At high cooling rates (~50,000 K s⁻¹), the Group II single-particle DAS approached approximately 1 µm, comparable to values observed in LPBF-built AlSi10Mg and laser-deposited Al4047 (yang2021nucleationbehaviourand pages 10-12). For hypoeutectic Al-Si castings under directional solidification (0.3–4 °C s⁻¹), Sales et al. reported n = 0.61 for Al-3Si and n = 0.48 for Al-5Si (sales2018effectofsolidification pages 5-7).

### 4. Phase Selection in Al-Si Alloys: Microstructure Transitions with Size

The Al-Si system has a **skewed coupled zone** that widens toward the Al-rich side at high growth rates (trivedi2003dynamicalevolutionof pages 9-11, marola2018acomparisonof pages 11-15). This has profound consequences for phase selection in atomized droplets of eutectic and near-eutectic composition:

**Large droplets (> ~100 µm):** At moderate undercoolings, the solidification condition remains within the coupled zone, producing predominantly eutectic microstructure. In hypereutectic compositions (e.g., Al-15Si, Al-18Si), large faceted primary Si crystals nucleate first, followed by α-Al and eutectic (genau2004microstructuraldevelopmentin pages 29-37).

**Intermediate droplets (~30–100 µm):** As undercooling increases beyond approximately 9 K (the threshold for the coupled zone in Al-12.6Si), the growth condition moves outside the coupled zone. The fraction of dendritic α-Al increases at the expense of eutectic, and the eutectic fraction decreases progressively. Atomized AlSi10Mg powders of 10–100 µm reportedly contained 20–60% eutectic, always below the equilibrium lever-rule prediction (marola2018acomparisonof pages 11-15).

**Small droplets (< ~27 µm):** A dendritic-to-microcellular transition occurs. In Trivedi et al.'s Al-12.6Si study, microcellular morphology appeared at d ≲ 27 µm, corresponding to undercooling of approximately 80 K at the nucleation site (trivedi2003dynamicalevolutionof pages 9-11). At the finest diameters (< ~20 µm), the microcellular spacing approached only about twice the eutectic spacing (trivedi2003dynamicalevolutionof pages 9-11).

**Suppression of primary Si:** In nitrogen-atomized Al-13Si, Genau found that faceted primary Si crystals were absent below approximately 20 µm diameter; finer particles instead contained only branched α-Al dendrites surrounded by coupled eutectic (genau2004microstructuraldevelopmentin pages 29-37). This is because smaller droplets achieve higher cooling rates where the nucleation undercooling is sufficient to bypass primary Si and allow metastable α-Al to nucleate first. With helium atomization, the morphology was more uniform, with fine Al dendrites plus very fine coupled eutectic being the norm (genau2004microstructuraldevelopmentin pages 29-37).

### 5. Silicon Supersaturation and Solute Partitioning in α-Al

The equilibrium maximum solid solubility of Si in α-Al is approximately 1.6 wt% (1.8 at%) at the eutectic temperature (marola2018acomparisonof pages 15-19, giovagnoli2021ontheprocessmicrostructureproperties pages 65-69). Rapid solidification extends this considerably through solute trapping. Marola et al. used XRD lattice-parameter measurements (Vegard's law: a = −0.0174·x_Si + 0.40515 nm) and DSC precipitation enthalpy to quantify Si retention in AlSi10Mg processed at different cooling rates (marola2018acomparisonof pages 15-19):
- **Melt spinning:** ~1 at% Si retained in α-Al
- **Copper-mould casting:** ~2 at% Si retained
- **Selective laser melting:** ~4 at% Si retained
- **Equilibrium solidified:** reference lattice parameter 0.40515 ± 0.0003 nm

The SLM material was the most supersaturated, as evidenced by its lowest lattice parameter and highest DSC precipitation enthalpy of 33 ± 9 J g⁻¹ for the first Si precipitation exotherm near 200 °C (marola2018acomparisonof pages 11-15). Published LPBF measurements span approximately 2–7 wt% Si in solid solution depending on measurement method and location within the melt pool (giovagnoli2021ontheprocessmicrostructureproperties pages 65-69). The gas-atomized powder feedstock also showed a low lattice parameter consistent with supersaturation, with average particle sizes of 3–4 µm potentially giving cooling rates faster than melt spinning (marola2018acomparisonof pages 15-19).

**Mg partitioning:** In SLM-processed AlSi10Mg, a DSC exotherm at approximately 317 °C was assigned to the precipitation of Mg₂Si from Mg-supersaturated α-Al. The maximum possible heat release for 0.35 wt% Mg was estimated at approximately 8 J g⁻¹, consistent with the measured signal (marola2018acomparisonof pages 15-19). This signal was absent in melt-spun and copper-mould-cast samples, suggesting that Mg was retained at or below its equilibrium solubility in those processes (marola2018acomparisonof pages 15-19).

**Fe partitioning:** Fe decreases the α-Al lattice parameter and is primarily contained in eutectic and minority intermetallic compounds. A minor DSC signal at approximately 340 °C, present in all processing routes, was tentatively attributed to Fe-containing precipitate formation (marola2018acomparisonof pages 15-19).

### 6. Scheil-Gulliver and Equilibrium Predictions versus Observed Phase Fractions in Al-Si

The standard Scheil-Gulliver (no back-diffusion) solidification model and the equilibrium lever rule both overestimate the eutectic fraction relative to what is observed in rapidly solidified Al-Si powders (marola2018acomparisonof pages 11-15). The discrepancy arises because (a) Si is trapped in the primary α-Al through solute trapping at high interface velocities, shifting the effective metastable eutectic composition to higher Si content, and (b) the coupled zone is skewed such that at sufficient undercooling, α-Al dendrites form even at eutectic composition (marola2018acomparisonof pages 11-15, trivedi2003dynamicalevolutionof pages 9-11).

Marola et al. applied a dendritic-growth model incorporating the Aziz solute-trapping formalism and showed that the metastable eutectic shifts to higher Si content as growth velocity increases. Their calculations reproduced the observed eutectic fractions and interface growth velocities of 0.45–0.7 m s⁻¹ for copper-mould casting and 0.66–1.025 m s⁻¹ for SLM (marola2018acomparisonof pages 15-19). Hyer et al. employed a modified Scheil equation incorporating a solid-state back-diffusion parameter α (Eq. α = 4D_s·t_f/λ₂²) and demonstrated that even modest diffusion coefficients significantly alter the predicted solidification path and cracking susceptibility of LPBF Al-Si alloys (hyer2021compositiondependentsolidificationcracking pages 7-9).

### 7. Nickel-Aluminum Bronze (Cu-9–11Al-4–5Ni-3–5Fe): Phase Selection with Cooling Rate

**Equilibrium phase transformation sequence:** Under slow cooling, NAB solidifies as β (bcc), with primary α (fcc Cu-rich) forming below approximately 1010 °C. The κ-phase intermetallics precipitate in sequence: κ_II (globular Fe₃Al, DO₃ structure) near 930 °C, κ_IV (fine intragranular Fe₃Al dispersion in α) near 860 °C, and κ_III (lamellar B2-NiAl, produced by the eutectoid reaction β → α + κ_III) near 800 °C. κ_I (large Fe-rich rosettes, Fe₃Al) is favored when Fe exceeds approximately 5 wt% and Fe/Ni is high (kuprienko2025analysisofnickel pages 30-36, iorio2015determinationofrolling pages 17-23, kuprienko2025analysisofnickel pages 36-41).

**Rapid solidification and atomized powder:** Nitrogen-atomized Cu-11Al-5Ni-4Fe powder with d₅₀ < 17 µm and P90 < 30 µm was found by XRD to consist predominantly of α-Cu plus β′ martensite (orthorhombic 18R and monoclinic P2₁/m) and κ intermetallic phases (guerra2023microstructureandmechanical pages 2-4, guerra2023microstructureandmechanical pages 4-6). The martensitic β′ is a non-equilibrium phase retained because the rapid cooling during atomization suppresses the diffusion-dependent β → α + κ_III decomposition. The powder thus "captures" the high-temperature β phase in its ordered/martensitic form.

**Cooling-rate threshold for martensite retention:** Cooling rates above approximately 10³ °C s⁻¹ commonly produce martensite-dominated microstructures in NAB (kuprienko2025analysisofnickel pages 50-55). At the lowest heat inputs in laser welding/cladding, the deposit can be almost entirely martensitic, while increasing heat input (slower cooling) promotes secondary and then primary intragranular Widmanstätten α formation and reduces hardness (kuprienko2025analysisofnickel pages 50-55). DED-Arc deposits, with moderate cooling rates of approximately 100–1000 °C s⁻¹, showed Widmanstätten α plus fine κ_II and lamellar κ_III without retained β′ martensite, as confirmed by STEM-HAADF and selected-area diffraction (kuprienko2025analysisofnickel pages 45-50). This establishes the approximate cooling-rate window: above ~10³ °C s⁻¹, β′ martensite is retained; below ~10² °C s⁻¹, the equilibrium α + κ phase assembly develops. No universal particle-diameter-based threshold has been published for atomized NAB powders specifically (kuprienko2025analysisofnickel pages 50-55).

**κ_IV refinement:** Under rapid cooling, intragranular κ_IV precipitates in α are extremely fine, approximately 5–10 nm, and may be invisible by optical microscopy. Under slow cooling, they coarsen to below 2 µm (kuprienko2025analysisofnickel pages 36-41). In laser-welded NAB, 10–50 nm cuboidal Fe-rich precipitates within martensite were tentatively identified as κ_IV (kuprienko2025analysisofnickel pages 50-55).

**LPBF inheritance:** LPBF-processed Cu-11Al-5Ni-4Fe retained the martensitic microstructure present in the atomized feedstock. XRD of as-built parts showed β′ martensite, α, and κ; DSC indicated poor response to temperature-induced phase transformation at approximately 350 °C, confirming relative stability of the martensitic phase below that temperature (guerra2023microstructureandmechanical pages 4-6, guerra2023microstructureandmechanical pages 8-10). Compressive strengths of up to 1300 MPa at 20% strain were achieved in LPBF parts (guerra2023microstructureandmechanical pages 2-4).

**CALPHAD comparison:** No direct published comparison of CALPHAD/Scheil-Gulliver phase-fraction predictions with measured atomized NAB powder phase fractions was found in the retrieved literature. However, the qualitative discrepancy is clear: equilibrium thermodynamic predictions yield α + κ_I–IV without retained β, while rapidly solidified powder and LPBF parts contain substantial β′ martensite—a phase that only persists because kinetic suppression of diffusional decomposition is not captured by equilibrium or Scheil models (kuprienko2025analysisofnickel pages 30-36, guerra2023microstructureandmechanical pages 4-6).

The following table consolidates the key phase-selection thresholds and microstructural parameters for both alloy systems:

| Alloy system | Parameter | Values / thresholds | Method | Reference | DOI |
|---|---|---|---|---|---|
| Al–Si / rapidly cooled Al alloys | DAS/SDAS law, λ = A·CR⁻ⁿ | General calibration: A = 43.2 µm and n = 0.324, with CR in K·s⁻¹. Single AlSi12 particles gave much smaller fitted n = 0.08 and 0.09 for the <23 µm and >23 µm groups, respectively, because nucleation undercooling, surface nucleation, and finite-volume heat flow also control spacing. Al–3Si and Al–5Si castings gave n = 0.61 and 0.48, respectively. (sales2018effectofsolidification pages 5-7, yang2021nucleationbehaviourand pages 10-12, hyer2021compositiondependentsolidificationcracking pages 7-9) | Measured spacing followed by empirical fitting; the A = 43.2, n = 0.324 calibration was adopted from rapidly quenched Al alloys | Matyja et al., cited by Yang et al. (2021) and Hyer et al. (2021); Sales et al. (2018) | [10.1007/s10853-021-06096-6](https://doi.org/10.1007/s10853-021-06096-6); [10.1016/j.actamat.2021.116698](https://doi.org/10.1016/j.actamat.2021.116698); [10.1590/1980-5373-MR-2018-0333](https://doi.org/10.1590/1980-5373-MR-2018-0333) |
| Al–12.6Si | Eutectic → α-Al dendritic selection | The calculated coupled-zone boundary is crossed at ΔT > 9 K; decreasing diameter raises undercooling and changes the dominant morphology from eutectic to α-Al dendritic plus interdendritic eutectic. Eutectic is dominant near the largest studied droplets (~100–107 µm) and becomes a minority as diameter approaches <30 µm. (trivedi2003dynamicalevolutionof pages 4-7, trivedi2003dynamicalevolutionof pages 9-11) | Measured morphology fractions and eutectic spacing; interface state reconstructed with Jackson–Hunt/TMK growth models | Trivedi, Jin & Anderson (2003) | [10.1016/S1359-6454(02)00226-4](https://doi.org/10.1016/S1359-6454(02)00226-4) |
| Al–12.6Si | Dendritic → microcellular selection | Microcellular material appears at d ≲ 27 µm; at d = 27 µm the apparent nucleation undercooling was ~79.6–80 K. A 15 µm droplet reached ~119.5 K apparent nucleation undercooling and ~150 K maximum undercooling. (trivedi2003dynamicalevolutionof pages 7-9, trivedi2003dynamicalevolutionof pages 9-11) | Measured morphology and spacing; model-inferred interface undercooling and velocity | Trivedi, Jin & Anderson (2003) | [10.1016/S1359-6454(02)00226-4](https://doi.org/10.1016/S1359-6454(02)00226-4) |
| Al–13Si | Suppression of primary Si | In N₂-atomized powder, faceted primary Si was absent below approximately 20 µm; finer droplets instead contained increasingly extensive branched α-Al dendrites surrounded by eutectic. (genau2004microstructuraldevelopmentin pages 29-37) | Measured powder cross-sectional microstructures | Genau (2004) | [10.2172/835374](https://doi.org/10.2172/835374) |
| AlSi10Mg | Si supersaturation in α-Al | Equilibrium maximum near the eutectic temperature is ~1.6 wt% (~1.8 at%); inferred retained Si was ~1 at% after melt spinning, ~2 at% after copper-mould casting, and ~4 at% after SLM. Published LPBF measurements span ~2–7 wt% Si in α-Al. (marola2018acomparisonof pages 15-19, giovagnoli2021ontheprocessmicrostructureproperties pages 65-69) | XRD lattice parameter and Vegard-law analysis, corroborated by DSC precipitation enthalpy | Marola et al. (2018); Giovagnoli (2021 review/thesis) | [10.1016/j.jallcom.2018.01.309](https://doi.org/10.1016/j.jallcom.2018.01.309) |
| AlSi10Mg | Eutectic fraction versus equilibrium | Atomized powders of 10–100 µm reportedly contained ~20–60% eutectic. The rapidly solidified fraction remained below the equilibrium lever-rule prediction because Si was trapped in primary α-Al and the metastable eutectic shifted to higher Si content as growth rate increased. (marola2018acomparisonof pages 11-15, marola2018acomparisonof pages 15-19) | Quantitative image analysis compared with equilibrium lever rule and rapid-growth modeling | Marola et al. (2018) | [10.1016/j.jallcom.2018.01.309](https://doi.org/10.1016/j.jallcom.2018.01.309) |
| AlSi10Mg | Mg and Fe disposition | A DSC exotherm at ~317 °C was assigned to Mg₂Si precipitation from Mg-supersaturated α-Al; its maximum possible heat for 0.35 wt% Mg was ~8 J·g⁻¹. Fe lowers the α-Al lattice parameter and is assigned principally to eutectic/minority intermetallic compounds; a smaller high-temperature DSC event may involve an Fe-bearing impurity phase. (marola2018acomparisonof pages 11-15, marola2018acomparisonof pages 15-19) | XRD lattice-parameter interpretation and DSC | Marola et al. (2018) | [10.1016/j.jallcom.2018.01.309](https://doi.org/10.1016/j.jallcom.2018.01.309) |
| Cu–11Al–5Ni–4Fe NAB | Atomized-powder phase selection | N₂-atomized powder was <40 µm, with P90 <30 µm and d50 <17 µm. XRD identified predominantly α-Cu plus β′ martensite and κ; rapid atomization suppressed full diffusional decomposition of β. (guerra2023microstructureandmechanical pages 2-4, guerra2023microstructureandmechanical pages 4-6) | Measured particle-size distribution, SEM, and powder XRD | Guerra et al. (2023) | [10.3390/met13030459](https://doi.org/10.3390/met13030459) |
| Cu–9–11Al–4–5Ni–3–5Fe NAB | Cooling-rate-dependent β′ versus α + κ | Cooling rates >~10³ °C·s⁻¹ commonly give martensite-dominated structures; lower heat input can make deposits nearly fully martensitic. Moderate DED-Arc rates of ~10²–10³ °C·s⁻¹ can instead permit Widmanstätten α + κII + κIII with no verified retained β′. A universal powder-diameter switch has not been published. (kuprienko2025analysisofnickel pages 45-50, kuprienko2025analysisofnickel pages 50-55) | Comparison of laser welding/cladding and DED microstructures; microscopy and diffraction | Kuprienko (2025 synthesis) | DOI not reported in retrieved source |
| Cu–9–11Al–4–5Ni–3–5Fe NAB | Equilibrium/slow-cooling transformation sequence | Primary α begins below ~1010 °C; κII appears around ~930 °C; κIV around ~860 °C; residual β undergoes β → α + κIII near ~800 °C. β orders to β₁ around 600–400 °C and, if diffusional decomposition is bypassed, transforms toward retained β′ near ~200 °C. (kuprienko2025analysisofnickel pages 30-36, iorio2015determinationofrolling pages 17-23) | Literature phase-transformation measurements and equilibrium/continuous-cooling interpretation | Kuprienko (2025); Iorio (2015) | DOI not reported in retrieved sources |
| Cu–9–11Al–4–5Ni–3–5Fe NAB | κI–κIV identities and morphology | κI: large Fe-rich rosettes, favored above ~5 wt% Fe and at high Fe/Ni ratio; κII: globular/rosette Fe₃Al, often at prior-β or α/β boundaries; κIII: lamellar B2 NiAl produced during β decomposition; κIV: fine Fe₃Al-type intragranular dispersion in α, ~5–10 nm after rapid cooling but up to <2 µm after slow cooling. (iorio2015determinationofrolling pages 17-23, kuprienko2025analysisofnickel pages 36-41) | Electron microscopy/diffraction synthesis across cast, welded, and additively manufactured NAB | Kuprienko (2025); Iorio (2015) | DOI not reported in retrieved sources |
| Cu–11Al–5Ni–4Fe NAB | LPBF phase inheritance | LPBF retained α plus κ and acicular β′; β′ was indexed as monoclinic P2₁/m and orthorhombic 18R martensite. Thus, laser remelting did not necessarily erase the martensitic phase selection already present in fine atomized feedstock. (guerra2023microstructureandmechanical pages 4-6, guerra2023microstructureandmechanical pages 8-10) | XRD, optical microscopy, SEM, and DSC | Guerra et al. (2023) | [10.3390/met13030459](https://doi.org/10.3390/met13030459) |


*Table: Measured and model-derived thresholds for microstructural refinement, solute trapping, and competing phase selection in Al–Si and nickel–aluminum bronze. The table distinguishes direct powder observations from inferred cooling-rate transitions and flags where no universal particle-size threshold has been reported.*

### 8. Implications for Using an Ultrasonic Atomizer as a Materials-Science Instrument

The literature reviewed above establishes that atomized powder particles serve as individual rapid-solidification experiments whose outcome (phase selection, solute trapping, microstructure scale) is a strong function of droplet size. For an ultrasonic atomizer producing the 0.2–1.1 kg charges in the range typical of the AMAZEMET rePOWDER, the sieved particle-size fractions directly map to different solidification regimes: coarser fractions (> 100 µm) approach near-equilibrium solidification with well-developed eutectic and, in NAB, α + κ assemblages; fine fractions (< 30 µm) capture non-equilibrium states including supersaturated α-Al, suppressed primary Si, and retained β′ martensite. By characterizing each sieved fraction by XRD, DSC, and electron microscopy—and comparing with CALPHAD predictions—a single atomization run can map the size-dependent trajectory of non-equilibrium solidification for a given alloy, providing input data for predicting the microstructure that will develop during LPBF or DED remelting of the same powder.

References

1. (yang2019microstructureevolutionof pages 4-6): Qian Yang, Yanfeng Liu, Jun Liu, Li-Shun Wang, Zhi-jiu Chen, M. Wang, S. Zhong, Y. Wu, and Huiying Wang. Microstructure evolution of the rapidly solidified alloy powders and composite powders. Materials & Design, 182:108045, Nov 2019. URL: https://doi.org/10.1016/j.matdes.2019.108045, doi:10.1016/j.matdes.2019.108045. This article has 40 citations and is from a highest quality peer-reviewed journal.

2. (gianoglio2021onthecooling pages 3-5): Dario Gianoglio, Nevaf Ciftci, Sarah Armstrong, Volker Uhlenwinkel, and Livio Battezzati. On the cooling rate-microstructure relationship in molten metal gas atomization. Metallurgical and Materials Transactions A, 52:3750-3758, Jun 2021. URL: https://doi.org/10.1007/s11661-021-06325-2, doi:10.1007/s11661-021-06325-2. This article has 55 citations.

3. (gianoglio2021onthecooling pages 5-6): Dario Gianoglio, Nevaf Ciftci, Sarah Armstrong, Volker Uhlenwinkel, and Livio Battezzati. On the cooling rate-microstructure relationship in molten metal gas atomization. Metallurgical and Materials Transactions A, 52:3750-3758, Jun 2021. URL: https://doi.org/10.1007/s11661-021-06325-2, doi:10.1007/s11661-021-06325-2. This article has 55 citations.

4. (mullis2013estimationofcooling pages 8-11): Andrew M. Mullis, Leane Farrell, Robert F. Cochrane, and Nicholas J. Adkins. Estimation of cooling rates during close-coupled gas atomization using secondary dendrite arm spacing measurement. Metallurgical and Materials Transactions B, 44:992-999, Apr 2013. URL: https://doi.org/10.1007/s11663-013-9856-2, doi:10.1007/s11663-013-9856-2. This article has 157 citations.

5. (mullis2013estimationofcooling pages 14-15): Andrew M. Mullis, Leane Farrell, Robert F. Cochrane, and Nicholas J. Adkins. Estimation of cooling rates during close-coupled gas atomization using secondary dendrite arm spacing measurement. Metallurgical and Materials Transactions B, 44:992-999, Apr 2013. URL: https://doi.org/10.1007/s11663-013-9856-2, doi:10.1007/s11663-013-9856-2. This article has 157 citations.

6. (mullis2013estimationofcooling pages 11-14): Andrew M. Mullis, Leane Farrell, Robert F. Cochrane, and Nicholas J. Adkins. Estimation of cooling rates during close-coupled gas atomization using secondary dendrite arm spacing measurement. Metallurgical and Materials Transactions B, 44:992-999, Apr 2013. URL: https://doi.org/10.1007/s11663-013-9856-2, doi:10.1007/s11663-013-9856-2. This article has 157 citations.

7. (genau2004microstructuraldevelopmentin pages 7-12): Amber Lynn Genau. Microstructural development in al-si powder during rapid solidification. ArXiv, Dec 2004. URL: https://doi.org/10.2172/835374, doi:10.2172/835374. This article has 7 citations.

8. (yang2021nucleationbehaviourand pages 5-6): Bin Yang, Qin Peng, Benjamin Milkereit, Armin Springer, Dongmei Liu, Markus Rettenmayr, Christoph Schick, and Olaf Keßler. Nucleation behaviour and microstructure of single al-si12 powder particles rapidly solidified in a fast scanning calorimeter. Journal of Materials Science, 56:12881-12897, Apr 2021. URL: https://doi.org/10.1007/s10853-021-06096-6, doi:10.1007/s10853-021-06096-6. This article has 23 citations and is from a peer-reviewed journal.

9. (yang2021nucleationbehaviourand pages 6-8): Bin Yang, Qin Peng, Benjamin Milkereit, Armin Springer, Dongmei Liu, Markus Rettenmayr, Christoph Schick, and Olaf Keßler. Nucleation behaviour and microstructure of single al-si12 powder particles rapidly solidified in a fast scanning calorimeter. Journal of Materials Science, 56:12881-12897, Apr 2021. URL: https://doi.org/10.1007/s10853-021-06096-6, doi:10.1007/s10853-021-06096-6. This article has 23 citations and is from a peer-reviewed journal.

10. (stella2026processabilityofrecycled pages 28-31): E Rossetto Stella. Processability of recycled aluminum alloy powders: a study of secondary alsi10mg and alsi9cu3 powders. Unknown journal, 2026.

11. (das2001undercoolingandglass pages 1-2): S.K. Das, J.H. Perepezko, R.I. Wu, and G. Wilde. Undercooling and glass formation in al-based alloys. Materials Science and Engineering A-structural Materials Properties Microstructure and Processing, 304:159-165, May 2001. URL: https://doi.org/10.1016/s0921-5093(00)01483-0, doi:10.1016/s0921-5093(00)01483-0. This article has 82 citations.

12. (yang2021nucleationbehaviourand pages 8-10): Bin Yang, Qin Peng, Benjamin Milkereit, Armin Springer, Dongmei Liu, Markus Rettenmayr, Christoph Schick, and Olaf Keßler. Nucleation behaviour and microstructure of single al-si12 powder particles rapidly solidified in a fast scanning calorimeter. Journal of Materials Science, 56:12881-12897, Apr 2021. URL: https://doi.org/10.1007/s10853-021-06096-6, doi:10.1007/s10853-021-06096-6. This article has 23 citations and is from a peer-reviewed journal.

13. (trivedi2003dynamicalevolutionof pages 4-7): R. Trivedi, F. Jin, and I.E. Anderson. Dynamical evolution of microstructure in finely atomized droplets of al-si alloys. Acta Materialia, 51:289-300, Jan 2003. URL: https://doi.org/10.1016/s1359-6454(02)00226-4, doi:10.1016/s1359-6454(02)00226-4. This article has 119 citations and is from a highest quality peer-reviewed journal.

14. (trivedi2003dynamicalevolutionof pages 7-9): R. Trivedi, F. Jin, and I.E. Anderson. Dynamical evolution of microstructure in finely atomized droplets of al-si alloys. Acta Materialia, 51:289-300, Jan 2003. URL: https://doi.org/10.1016/s1359-6454(02)00226-4, doi:10.1016/s1359-6454(02)00226-4. This article has 119 citations and is from a highest quality peer-reviewed journal.

15. (trivedi2003dynamicalevolutionof pages 9-11): R. Trivedi, F. Jin, and I.E. Anderson. Dynamical evolution of microstructure in finely atomized droplets of al-si alloys. Acta Materialia, 51:289-300, Jan 2003. URL: https://doi.org/10.1016/s1359-6454(02)00226-4, doi:10.1016/s1359-6454(02)00226-4. This article has 119 citations and is from a highest quality peer-reviewed journal.

16. (das2001undercoolingandglass pages 2-4): S.K. Das, J.H. Perepezko, R.I. Wu, and G. Wilde. Undercooling and glass formation in al-based alloys. Materials Science and Engineering A-structural Materials Properties Microstructure and Processing, 304:159-165, May 2001. URL: https://doi.org/10.1016/s0921-5093(00)01483-0, doi:10.1016/s0921-5093(00)01483-0. This article has 82 citations.

17. (yang2021nucleationbehaviourand pages 10-12): Bin Yang, Qin Peng, Benjamin Milkereit, Armin Springer, Dongmei Liu, Markus Rettenmayr, Christoph Schick, and Olaf Keßler. Nucleation behaviour and microstructure of single al-si12 powder particles rapidly solidified in a fast scanning calorimeter. Journal of Materials Science, 56:12881-12897, Apr 2021. URL: https://doi.org/10.1007/s10853-021-06096-6, doi:10.1007/s10853-021-06096-6. This article has 23 citations and is from a peer-reviewed journal.

18. (hyer2021compositiondependentsolidificationcracking pages 7-9): Holden Hyer, Le Zhou, Abhishek Mehta, Sharon Park, Thinh Huynh, Shutao Song, Yuanli Bai, Kyu Cho, Brandon McWilliams, and Yongho Sohn. Composition-dependent solidification cracking of aluminum-silicon alloys during laser powder bed fusion. Acta Materialia, 208:116698, Apr 2021. URL: https://doi.org/10.1016/j.actamat.2021.116698, doi:10.1016/j.actamat.2021.116698. This article has 263 citations and is from a highest quality peer-reviewed journal.

19. (sales2018effectofsolidification pages 5-7): Roberto Carlos Sales, Paulo Felipe Junior, Késsia Gomes Paradela, Wysllan Jefferson Lima Garção, and Alexandre Furtado Ferreira. Effect of solidification processing parameters and silicon content on the dendritic spacing and hardness in hypoeutectic al-si alloys. Materials Research, Sep 2018. URL: https://doi.org/10.1590/1980-5373-mr-2018-0333, doi:10.1590/1980-5373-mr-2018-0333. This article has 33 citations.

20. (marola2018acomparisonof pages 11-15): Silvia Marola, Diego Manfredi, Gianluca Fiore, Marco Gabriele Poletti, Mariangela Lombardi, Paolo Fino, and Livio Battezzati. A comparison of selective laser melting with bulk rapid solidification of alsi10mg alloy. Journal of Alloys and Compounds, 742:271-279, Apr 2018. URL: https://doi.org/10.1016/j.jallcom.2018.01.309, doi:10.1016/j.jallcom.2018.01.309. This article has 203 citations and is from a peer-reviewed journal.

21. (genau2004microstructuraldevelopmentin pages 29-37): Amber Lynn Genau. Microstructural development in al-si powder during rapid solidification. ArXiv, Dec 2004. URL: https://doi.org/10.2172/835374, doi:10.2172/835374. This article has 7 citations.

22. (marola2018acomparisonof pages 15-19): Silvia Marola, Diego Manfredi, Gianluca Fiore, Marco Gabriele Poletti, Mariangela Lombardi, Paolo Fino, and Livio Battezzati. A comparison of selective laser melting with bulk rapid solidification of alsi10mg alloy. Journal of Alloys and Compounds, 742:271-279, Apr 2018. URL: https://doi.org/10.1016/j.jallcom.2018.01.309, doi:10.1016/j.jallcom.2018.01.309. This article has 203 citations and is from a peer-reviewed journal.

23. (giovagnoli2021ontheprocessmicrostructureproperties pages 65-69): M Giovagnoli. On the process-microstructure-properties relationship of a laser additively manufactured alsi10mg alloy. Unknown journal, 2021.

24. (kuprienko2025analysisofnickel pages 30-36): A Kuprienko. Analysis of nickel aluminum bronze weld metal microstructure and mechanical response as a function of cooling rate. Unknown journal, 2025.

25. (iorio2015determinationofrolling pages 17-23): G Iorio. Determination of rolling parameters for numerical simulation of cold rolling of nickel aluminum bronze. Unknown journal, 2015.

26. (kuprienko2025analysisofnickel pages 36-41): A Kuprienko. Analysis of nickel aluminum bronze weld metal microstructure and mechanical response as a function of cooling rate. Unknown journal, 2025.

27. (guerra2023microstructureandmechanical pages 2-4): Carolina Guerra, Jorge A. Ramos-Grez, Iván La Fé-Perdomo, Alejandro Castillo, and Magdalena Walczak. Microstructure and mechanical properties of cu-11al-5ni-4fe wt% manufactured by lpbf. Metals, 13:459, Feb 2023. URL: https://doi.org/10.3390/met13030459, doi:10.3390/met13030459. This article has 11 citations.

28. (guerra2023microstructureandmechanical pages 4-6): Carolina Guerra, Jorge A. Ramos-Grez, Iván La Fé-Perdomo, Alejandro Castillo, and Magdalena Walczak. Microstructure and mechanical properties of cu-11al-5ni-4fe wt% manufactured by lpbf. Metals, 13:459, Feb 2023. URL: https://doi.org/10.3390/met13030459, doi:10.3390/met13030459. This article has 11 citations.

29. (kuprienko2025analysisofnickel pages 50-55): A Kuprienko. Analysis of nickel aluminum bronze weld metal microstructure and mechanical response as a function of cooling rate. Unknown journal, 2025.

30. (kuprienko2025analysisofnickel pages 45-50): A Kuprienko. Analysis of nickel aluminum bronze weld metal microstructure and mechanical response as a function of cooling rate. Unknown journal, 2025.

31. (guerra2023microstructureandmechanical pages 8-10): Carolina Guerra, Jorge A. Ramos-Grez, Iván La Fé-Perdomo, Alejandro Castillo, and Magdalena Walczak. Microstructure and mechanical properties of cu-11al-5ni-4fe wt% manufactured by lpbf. Metals, 13:459, Feb 2023. URL: https://doi.org/10.3390/met13030459, doi:10.3390/met13030459. This article has 11 citations.
