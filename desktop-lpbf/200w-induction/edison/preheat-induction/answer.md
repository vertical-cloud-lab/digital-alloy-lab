Question: A university lab designing new aluminum alloys for laser powder bed fusion (LPBF) has a 200 W single-mode Yb fiber laser (1070 nm, about 76 um 1/e2 spot, up to about 1.25 m/s scan speed) and a small RF induction heater/furnace with a water-cooled copper coil, vacuum and argon. 200 W leaves little energy margin for aluminum alloys, which reflect most 1070 nm light and conduct heat well. One idea is to heat the substrate or a small build plate (25-75 mm across) by induction to 200-500 C under the laser in argon, both to add energy and to reduce cracking and residual stress.

Please review the peer-reviewed literature, with citations, DOIs and quantitative values, on:

1. What build-plate or substrate preheat (100-550 C) does in LPBF and laser remelting of aluminum alloys: melt-pool size and density gained at a fixed laser power, minimum laser power for dense parts, solidification and liquation cracking (for example Uddin et al. 2018 on 6061 at 500 C, and work on 2024, 7075, Al-Cu, Al-Mg-Sc/Zr, AlSi10Mg and A357), residual stress and distortion (for example Buchbinder et al. 2014), in-situ aging or overaging, coarsening of cells and loss of hardness, Mg and Zn evaporation and oxidation at temperature, and powder caking. Give the temperatures that worked and the ones that failed.
2. Induction heating used in LPBF, laser metal deposition, laser cladding or laser remelting: the system designs (coil type and placement, frequency, power, susceptor or direct heating of the plate, temperature reached and its uniformity, control with thermocouples or pyrometers), for example the Politecnico di Milano high-temperature LPBF system with inductive preheating (Caprio, Demir, Previtali), induction-assisted laser cladding and laser-induction hybrid welding of aluminum. How did they keep the coil out of the beam path and protect the optics and window, and what interference with the galvo, sensors or thermocouples was reported.
3. The physics and practice of induction heating aluminum: skin depth and coupling efficiency at 50-500 kHz for aluminum plates versus steel, the efficiency of a pancake or hairpin coil under a thin plate, and the use of steel, graphite or SiC susceptors under an aluminum plate.
4. Published LPBF of aluminum alloys with 200 W or lower lasers (for example EOS M270 at 195 W, Concept Laser M1/M2, Renishaw AM250 at 200 W, Realizer and OR Laser units): which alloys reached above 99 % density, with which spot, layer thickness, speed and preheat, and which alloys did not (pure Al, 6061, 7075, Al-Fe, high-conductivity alloys). Also the measured absorptivity of aluminum alloy powder beds and bare aluminum at 1070 nm in conduction and keyhole mode (for example Trapp et al. 2017, Simonds et al. 2021) and how it changes with temperature.

End with a table of preheat temperature against effect for each aluminum alloy class, and a list of the design rules for an induction-heated small plate under a 200 W galvo laser in argon.

# Induction-Heated Substrate Preheating for LPBF of Aluminum Alloys with a 200 W Yb Fiber Laser: A Literature Review

## 1. Effects of Build-Plate Preheating (100–550 °C) on LPBF of Aluminum Alloys

### 1.1 Melt-Pool Size, Density, and Minimum Laser Power

Preheating reduces thermal gradients and conduction losses, effectively increasing the net enthalpy delivered to the powder bed. For AlSi10Mg, Buchbinder et al. demonstrated that at least 150 W was needed to achieve approximately 100% density with a 50 µm layer thickness and 50 mm/s scan speed using a 1070 nm Yb fiber laser (buchbinder2011highpowerselective pages 1-3). Their laboratory system included an integrated substrate heating system capable of reaching 500 °C and used an approximately 200 µm defocused beam; at 220 °C preheating, relative densities above 99% were ensured for tensile specimens at both 240 W and 960 W build rates (buchbinder2015selectivelasermelting pages 2-4). For A357 (AlSi7Mg), increasing platform temperature from 35 °C to 200 °C shifted the density optimum from 300 W to 370 W laser power, achieving 99.68% relative density; the best mechanical performance window was found at 140–170 °C, yielding 287–295 MPa yield strength and 406–413 MPa UTS (zhdanov2026towardindustrialadoption pages 12-13).

### 1.2 Solidification and Liquation Cracking

**AA6061.** Uddin et al. (2018, DOI: 10.1016/j.addma.2018.05.047) used an induction heater to raise the build platform to 350–500 °C and produced fully dense (>98%), crack-free pure 6061 at 500 °C (rosito2023processabilityofa6061 pages 2-3). At 200 °C, process optimization reduced crack size but could not eliminate cracking in unmodified 6061 (rosito2023processabilityofa6061 pages 1-2).

**AA6182 (AlSi1MgZr).** Riener et al. (2022, DOI: 10.1007/s00170-022-08673-8) systematically varied preheating temperature and found that it had the strongest impact on hot cracking. At 400 °C, the columnar-to-equiaxed transition began and crack density was significantly reduced. At 500 °C with optimized scan parameters (laser powers 260–650 W, speeds 800–2200 mm/s), crack-free parts with fully equiaxed grains and densities >99.0% were manufactured (riener2022processabilityofhighstrength pages 1-2, riener2022processabilityofhighstrength pages 12-14).

**AA7075.** Velikajne et al. (2026, DOI: 10.3390/ma19050970) tested base-plate temperatures of 25, 100, 200, and 400 °C. Moderate preheating at 100 °C and 200 °C showed no significant reduction in crack density or changes in grain morphology. At 400 °C, the crack morphology transitioned to columnar crack networks rather than being eliminated, accompanied by pronounced stress relaxation and grain-boundary weakening from low-melting Zn-Mg-Cu phases. The authors concluded that base-plate preheating alone is insufficient to suppress hot cracking in 7075 (velikajne2026influenceofbase pages 6-8, velikajne2026influenceofbase pages 8-11, velikajne2026influenceofbase pages 1-2).

**AlSi10Mg and A357.** These near-eutectic Al-Si alloys are inherently resistant to solidification cracking due to their narrow freezing range and good fluidity; preheating is primarily used for residual stress control rather than crack suppression (casati2018effectsofplatform pages 1-3, rosito2023processabilityofa6061 pages 1-2).

### 1.3 Residual Stress and Distortion

Buchbinder et al. (2014, DOI: 10.2351/1.4828755) demonstrated that substrate preheating beginning at 150 °C significantly reduced thermally induced residual stresses in AlSi10Mg, while heating to 250 °C eliminated distortion entirely in cantilever-type specimens and prevented stress-induced cracking (aydin2025insitudynamiclaser pages 3-3). Wang et al. (2018, DOI: 10.1155/2018/7814039) found that under chessboard scanning and 160 °C preheating, residual stress in AlSi10Mg specimens reached its minimum in all measured directions (wang2018investigationofperformance pages 1-2).

### 1.4 In-Situ Aging, Overaging, and Hardness

For AlSi10Mg, Casati et al. (2018, DOI: 10.3390/met8110954) showed that cold-platform (no preheat) builds retained the highest Si supersaturation and therefore the best response to direct aging, achieving the highest hardness and tensile strength. Hot-platform processing at 160 °C induced substantial overaging already in the as-built state, reducing the subsequent aging response (casati2018effectsofplatform pages 1-3). Platform heating at 250 °C for AlSi10Mg caused a substantial hardness loss attributed to accelerated coarsening of the Al-Si eutectic structure (bosio2021laserpowderbed pages 43-47). Brandl et al. (2012, DOI: 10.1016/j.matdes.2011.07.067) studied AlSi10Mg samples built at 300 °C and found the microstructure was affected by the extended thermal exposure (brandl2012additivemanufacturedalsi10mg pages 2-4). For A357, increasing platform temperature from the optimal 140–170 °C window to 190 °C caused overaging: yield strength fell from ~295 MPa to ~250 MPa and UTS from ~413 MPa to ~364 MPa, a 20–30% decline (zhdanov2026towardindustrialadoption pages 12-13).

### 1.5 Mg and Zn Evaporation and Oxidation

For 7075, ICP measurements showed consistent evaporation of approximately 1 wt.% Zn (from 5.6 wt.% in powder to 4.3–4.5 wt.%) and approximately 0.3 wt.% Mg (from 2.4 to 2.1 wt.%), with little dependence on preheating temperature from 25 to 400 °C (velikajne2026influenceofbase pages 6-8, velikajne2026influenceofbase pages 1-2). This indicates that Mg and Zn loss is primarily driven by laser-induced peak temperatures and vapor pressures in the melt pool rather than by bulk substrate temperature.

### 1.6 Hardness Evolution in 7075

Hardness of LPBF 7075 was highest at 100 °C preheat: 146 ± 3 HV0.5 perpendicular and 103 ± 2 HV0.5 parallel to the build direction, compared with 134 ± 2/96 ± 2 HV0.5 at 25 °C, 139 ± 1/101 ± 3 HV0.5 at 200 °C, and 117 ± 6/83 ± 7 HV0.5 at 400 °C. The drop at 400 °C was attributed to recovery, reduced dislocation density, and thermal relaxation (velikajne2026influenceofbase pages 6-8, velikajne2026influenceofbase pages 8-11).

### 1.7 Powder Caking

At elevated substrate temperatures (above approximately 300–400 °C), sintering of the surrounding powder bed can occur, complicating recoating and powder removal. This effect is well-documented for titanium alloys at high temperature and is expected to be an issue for aluminum at temperatures above 400 °C, particularly with extended build times.

---

## 2. Induction Heating Systems in LPBF and Laser Processing

### 2.1 Project Grisù (Politecnico di Milano)

Caprio, Demir, and Previtali developed the most detailed published induction-heated LPBF system, termed "Project Grisù" (2018, DOI: 10.26153/tsw/17221; 2020, DOI: 10.1088/2515-7647/ab7080). Key design features include:

- **Coil type:** A helical coil made from pure copper tubing, water-cooled; it simultaneously functions as a heat exchanger (caprio2020defectfreelaserpowder pages 7-11, caprio2018developmentofnovel pages 3-5).
- **Susceptor:** A small carbon-steel cylinder embedded in the piston, inductively heated, which transfers heat by conduction to the metallic substrate (caprio2018developmentofnovel pages 3-5).
- **Frequency:** The resonating frequency of the inductive circuit was estimated at approximately 100 kHz (caprio2020defectfreelaserpowder pages 11-14).
- **Power:** A 48 V, 20 A DC power supply (960 W maximum) fed a Zero Voltage Switching (ZVS) circuit (caprio2020defectfreelaserpowder pages 11-14).
- **Temperature achieved:** The system exceeded 840 °C; testing was conducted at 200, 500, 700, and 800 °C. At 800 °C, the temperature was maintained for 450 minutes with oscillations of ±10 °C (caprio2020defectfreelaserpowder pages 11-14).
- **Temperature control:** ON/OFF switching of the magnetic field, with a K-type thermocouple positioned beneath the substrate. The largest control errors occurred below 500 °C due to rapid temperature rise during brief ON periods (caprio2020defectfreelaserpowder pages 11-14).
- **Build plate:** 38 mm diameter (caprio2020defectfreelaserpowder pages 11-14).
- **Cooling:** Controlled cooling at 5 °C/min was demonstrated at the end of the build, essential for crack prevention in γ-TiAl (caprio2020defectfreelaserpowder pages 1-5).
- **Optical system:** 1 kW single-mode fiber laser (nLight Alta Prime), 78 µm spot, Smart Scan scanner head, 420 mm F-theta lens (caprio2020defectfreelaserpowder pages 11-14).

The system suppressed cracking in Ti-48Al-2Cr-2Nb: without preheating, cracking densities exceeded 3 mm/mm² and builds failed after 10 layers; at 800 °C, 50 layers were deposited with no cracks and apparent density above 99% (caprio2018developmentofnovel pages 8-10, caprio2020defectfreelaserpowder pages 22-25).

### 2.2 Beam-Path Clearance and Interference

The helical coil geometry naturally keeps the coil below and around the build cylinder, leaving the vertical laser path clear. The authors identified the influence of the inductive field on process dynamics as an unresolved research question and noted that its effect on metallic powders was unclear (caprio2018developmentofnovel pages 3-5). No specific galvo interference, sensor noise, or optics protection measures were described in detail, suggesting these were not encountered as critical problems with the coil placed below the powder surface at a 100 kHz frequency.

### 2.3 Other Induction-Assisted Laser Systems

Zhang et al. (2026, DOI: 10.3390/met16060585) designed an induction heating coil at 100 kHz for TiAl blade DED repair, achieving blade temperature stability at 1020–1030 K with temperature variation within 10 K over the central 10 cm by using a variable-pitch solenoid with dense turns near the ends. The coil was removed from the airfoil before laser cladding commenced (zhang2026finiteelementsimulation pages 6-8). Wire-feed L-DED systems have used 105 kHz induction at approximately 18.8 A peak current for wire preheating (dutra2026investigationofthe pages 33-37, dutra2026investigationofthe pages 29-33).

---

## 3. Physics and Practice of Induction Heating Aluminum

### 3.1 Skin Depth

The electromagnetic skin depth is given by δ = 1/√(πfμ₀σ), where f is frequency, μ₀ is permeability, and σ is electrical conductivity (dutra2026investigationofthe pages 33-37). For room-temperature aluminum (σ ≈ 3.77 × 10⁷ S/m, μᵣ ≈ 1):

- At 50 kHz: δ ≈ 0.37 mm
- At 100 kHz: δ ≈ 0.26 mm
- At 200 kHz: δ ≈ 0.19 mm
- At 500 kHz: δ ≈ 0.12 mm

As temperature increases, resistivity rises (by a factor of approximately 4–6 at high temperatures), which increases skin depth and makes the current distribution more uniform through thinner plates (dutra2026investigationofthe pages 33-37). For comparison, carbon steel at room temperature (below the Curie point) has much smaller skin depth due to high permeability (μᵣ ~ 100–200), making it an efficient susceptor even at lower frequencies.

### 3.2 Coupling Efficiency

Aluminum's high conductivity means that the coil efficiency (power dissipated as heat in the workpiece / total input power) is lower than for steel under the same coil configuration. Carrillo (2011, DOI: 10.5772/14138) analyzed the coupling of solenoidal coils and flat-plate (slab) geometries. For a multilayered rectangular coil excited by transverse flux, the optimum coupling occurs at a slab-thickness-to-skin-depth ratio of approximately 2.45 (carrillo2011configurationproposalsfor pages 17-19). The reflection coefficient (measure of electromagnetic coupling) declines beyond this optimum.

### 3.3 Susceptor-Assisted Heating

For weakly coupled loads such as aluminum, adding a susceptor substantially improves system efficiency. Carrillo reported that a dense graphite crucible/susceptor around molten aluminum increased coil efficiency by 19.45% compared to a non-conductive crucible, with power fractions of 0.4442 for the susceptor and 0.3406 for the molten pool at 50 Hz (carrillo2011configurationproposalsfor pages 19-21). While these values were obtained at mains frequency for aluminum melting, the principle applies at higher frequencies: a steel or graphite susceptor beneath or around a thin aluminum plate will couple more efficiently to the induction field and heat the aluminum conductively. SiC susceptors require an electrically conductive grade and are used at temperatures where graphite oxidation is a concern (issam2023designandimplementation pages 29-36, carrillo2011configurationproposalsfor pages 1-3).

### 3.4 Pancake vs. Helical Coil

A pancake (flat spiral) coil placed beneath a thin plate produces transverse flux and can heat the plate from one side. This is suitable for a fixed thin plate but provides less uniform heating as the build grows taller. A helical coil surrounding the build cylinder (as in Project Grisù) maintains coupling as the substrate descends, providing more uniform temperature control over the full build height (caprio2018developmentofnovel pages 1-3, caprio2020defectfreelaserpowder pages 5-7).

---

## 4. LPBF of Aluminum Alloys at ≤200 W

### 4.1 Alloys That Reached >99% Density at ≤200 W

**AlSi10Mg** is the most successfully processed aluminum alloy at 200 W or below. Kempen et al. (cited in Trevisan 2018, DOI: 10.6092/polito/porto/2709711) achieved 99% density at 170–200 W with scanning speeds of 200–1400 mm/s (trevisan2018studyandcharacterisation pages 87-92). Zhdanov et al. (2026, DOI: 10.1007/s44492-026-00031-z) reported approximately 99.4% density at 200 W, 1400 mm/s, and 105 µm hatch spacing (zhdanov2026towardindustrialadoption pages 5-6). The Renishaw AM250 (200 W) and Concept Laser M1 (200 W) have both been used successfully for AlSi10Mg, with as-built UTS values of 333 ± 15 MPa (Renishaw) and 396–399 MPa (Concept Laser) (zhdanov2026towardindustrialadoption pages 11-12).

**AlSi12 and AlMg3** were also demonstrated at approximately 100% density at 150 W laser power, 50 µm layer thickness, and 50 mm/s scan speed by Buchbinder et al. (2011, DOI: 10.1016/j.phpro.2011.03.035) (buchbinder2011highpowerselective pages 1-3).

**A6061 RAM2** (6061 + Ti + B4C for in-situ grain refinement) was processed on a Concept Laser Mlab Cusing R at only 80–95 W, 1070 nm, 50 µm spot, and 15 µm layer thickness (rosito2023processabilityofa6061 pages 3-5). The grain-refining additives enabled crack-free parts, though crack-free pure 6061 at this power level requires high-temperature preheating.

### 4.2 Alloys That Failed at ≤200 W Without Modification

**Unmodified AA6061, AA7075, and AA2024** exhibit heavy solidification cracking in LPBF regardless of laser power. At 200 W without preheating or grain refinement, these alloys cannot be printed crack-free (rosito2023processabilityofa6061 pages 1-2, velikajne2026influenceofbase pages 1-2). Pure aluminum and high-conductivity Al-Fe alloys are extremely difficult due to even higher reflectivity and thermal conductivity.

### 4.3 Absorptivity of Aluminum at 1070 nm

Trapp et al. (2017, DOI: 10.1016/j.apmt.2017.08.006) measured the effective absorptivity of aluminum alloy 1100 at 1070 nm using direct calorimetry. For bare polished aluminum discs at 1500 mm/s:

- **Low-power (conduction) regime:** Absorptivity was nearly constant and relatively low; the extrapolated zero-power value was higher than the theoretical Fresnel value (~6%) due to the oxide layer, but remained below approximately 0.15 (trapp2017insituabsorptivity pages 4-6, trapp2017insituabsorptivity pages 6-7).
- **Powder beds:** At low power, absorptivity was approximately twice that of the bare polished surface (~0.2–0.3), attributed to multiple reflections among powder particles (trapp2017insituabsorptivity pages 1-2).
- **Keyhole transition:** For aluminum at 1500 mm/s, the observed onset of keyhole formation occurred at 265 ± 15 W. No melt pool was generated below approximately 100 W at this speed (trapp2017insituabsorptivity pages 4-6, trapp2017insituabsorptivity pages 6-7).
- **Keyhole saturation:** Absorptivity saturated at approximately 0.7–0.78 for all materials tested (trapp2017insituabsorptivity pages 4-6).

Patel and Vlasea (2019, DOI: 10.2139/ssrn.3490412) used modeling values of approximately 0.15 for conduction mode, 0.425 for transition mode, and 0.70 for keyhole mode for AlSi10Mg with a 60 ± 5 µm beam spot (patel2021meltingmodesin pages 63-66).

**Temperature dependence:** The absorptivity of aluminum at 1070 nm does not increase dramatically with substrate temperature alone in the conduction regime. Trapp et al. showed that absorptivity changes are dominated by phase state and melt-pool morphology (liquid surface, keyhole formation) rather than by a simple monotonic temperature dependence (trapp2017insituabsorptivity pages 8-9, trapp2017insituabsorptivity pages 1-2). Thus, preheating to 200–500 °C adds sensible heat and reduces conduction losses but does not reproduce the absorptivity increase seen in keyhole mode.

The analytically estimated threshold for melting aluminum at 1500 mm/s was approximately 125 W, while the observed melting onset was at 100 ± 15 W. The analytical boiling threshold was 473 W (or 107 W by FEM), and the observed keyhole onset was 265 ± 15 W (trapp2017insituabsorptivity pages 4-6, trapp2017insituabsorptivity pages 6-7). These numbers underscore that a 200 W laser on aluminum operates near or just above the melting threshold and well below the keyhole threshold at high scan speeds.

---

## 5. Summary Table: Preheat Temperature vs. Effect by Alloy Class

The following table compiles the quantitative effects of substrate preheating across all major LPBF aluminum alloy classes discussed above:

| Alloy class | Preheat temperature (°C) | Cracking | Density (%) | Hardness | Microstructure | Residual stress / distortion | Mg/Zn evaporation | Aging effect | Key reference |
|---|---:|---|---:|---|---|---|---|---|---|
| AlSi10Mg | No intentional preheat / ~30–35 | Generally printable; baseline risk of stress-induced cracking in constrained geometries | Typically >99 after parameter optimization | High as-built hardness from fine cellular Al–Si network and supersaturated solid solution | Finest cells; greatest Si supersaturation | Highest residual stress and distortion of the listed conditions | Mg loss can occur during LPBF; no preheat-specific value reported | Best response to post-build direct aging because supersaturation is retained | Casati et al., DOI: 10.3390/met8110954 (casati2018effectsofplatform pages 1-3) |
| AlSi10Mg | 150–160 | Stress-induced cracking reduced; 160 °C builds remained readily processable | Not reported as preheat-dependent | Lower aging potential than cold-platform material | Some in-situ precipitation; less supersaturated Si than cold-platform builds | Residual stress substantially reduced from about 150 °C; minimum stresses reported near 160 °C | Not quantified | Acts as in-situ aging; prolonged exposure can begin overaging and diminish subsequent aging response | Wang et al., DOI: 10.1155/2018/7814039; Casati et al., DOI: 10.3390/met8110954 (aydin2025insitudynamiclaser pages 3-3, casati2018effectsofplatform pages 1-3) |
| AlSi10Mg | 250 | Stress-induced cracks prevented in the reported distortion study | Not reported | Substantial hardness loss reported | Coarsening of the fine Al–Si eutectic/cellular structure | Distortion eliminated in Buchbinder’s cantilever-type study | Not quantified | Significant in-situ aging/overaging; reduced post-build aging response | Buchbinder et al., DOI: 10.2351/1.4828755 (bosio2021laserpowderbed pages 43-47, aydin2025insitudynamiclaser pages 3-3) |
| AlSi10Mg | 300 | No preheat-induced cracking problem reported in fatigue specimens | Not reported | Lower than fine-cell cold-platform state expected | Thermal exposure promotes cell/eutectic coarsening | Stress-relieving effect expected; quantitative reduction not reported in the cited fatigue study | Not quantified | Strong in-situ aging or overaging; post-build peak hardening offers less benefit than for cold-platform material | Brandl et al., DOI: 10.1016/j.matdes.2011.07.067 (brandl2012additivemanufacturedalsi10mg pages 2-4) |
| A357 / AlSi7Mg | 35 | Baseline; alloy normally has good LPBF crack resistance | Density optimum reported at lower laser power than at 200 °C | Not reported | Fine rapidly solidified Al–Si cellular structure | Baseline residual-stress condition | Mg loss not quantified | High supersaturation retained; suitable for direct aging | Review synthesis (zhdanov2026towardindustrialadoption pages 12-13) |
| A357 / AlSi7Mg | 140–170 | No detrimental cracking reported | Not reported | Not reported | Partial in-situ precipitation without severe coarsening | Thermal gradients reduced | Mg loss not quantified | Best reported strength window: yield strength 287–295 MPa and UTS 406–413 MPa | Review synthesis (zhdanov2026towardindustrialadoption pages 12-13) |
| A357 / AlSi7Mg | 190–200 | No cracking benefit quantified | 99.68 at 200 °C in the cited study; density optimum shifted from 300 W at 35 °C to 370 W at 200 °C | Not reported | Increased thermal exposure and precipitate coarsening | Lower gradients expected, but no quantitative distortion result reported | Mg loss not quantified | Overaging: strength fell about 20–30%; at 190 °C, yield strength ≈250 MPa and UTS ≈364 MPa | Review synthesis (zhdanov2026towardindustrialadoption pages 12-13) |
| AA6061 | No intentional preheat | Heavy solidification cracking; parameter optimization can reduce crack size but generally does not eliminate cracks | Dense-looking material may still contain crack networks | Not consistently reported | Coarse/columnar dendritic grains; cracks follow interdendritic or high-angle boundaries | High thermal gradients and restraint contribute to cracking | Mg is volatile; quantitative baseline loss varies with energy input | Rapid cooling preserves supersaturation, but cracking dominates performance | Rosito et al., DOI: 10.3390/met13061128 (rosito2023processabilityofa6061 pages 1-2) |
| AA6061 | 200 | Cracks generally remain; this temperature is insufficient by itself for conventional unmodified 6061 | Not established as fully dense and crack-free | Not reported | Predominantly columnar solidification structure | Thermal stress reduced, but not enough to suppress solidification cracking | Not quantified | Some in-situ aging is possible | Ince et al., DOI: 10.36922/msam.3652; review evidence (rosito2023processabilityofa6061 pages 2-3) |
| AA6061 | 350–500 | Crack density decreases with increasing temperature; Uddin et al. reported crack-free nominal 6061 at 500 °C | >98 (“fully dense” in the source’s terminology) at the successful high-temperature condition | Strength/hardness can be sacrificed by recovery, coarsening, and precipitate evolution | Altered LPBF structure with incoherent precipitates; lower gradients permit interdendritic feeding | Strong stress reduction; high-temperature build must be cooled in a controlled manner | Mg loss remains a concern, especially with high laser energy and long hot exposure | Strong in-situ aging followed by overaging/coarsening; conventional T6 response may be reduced | Uddin et al., DOI: 10.1016/j.addma.2018.05.047 (rosito2023processabilityofa6061 pages 2-3) |
| AA6182 / AlSi1MgZr | Room temperature | Heavy hot/solidification cracking | Parameter-dependent; crack-free condition not obtained | Not reported | Predominantly columnar grains | High thermal gradients | Not quantified | No beneficial in-situ-aging result reported | Riener et al., DOI: 10.1007/s00170-022-08673-8 (riener2022processabilityofhighstrength pages 1-2) |
| AA6182 / AlSi1MgZr | 400 | Crack number significantly reduced, but complete suppression not demonstrated | Parameter-dependent | Not reported | Columnar-to-equiaxed transition begins | Thermal gradients and solidification velocity reduced | Not quantified | High-temperature exposure may reduce later age-hardening potential | Riener et al., DOI: 10.1007/s00170-022-08673-8 (riener2022processabilityofhighstrength pages 1-2) |
| AA6182 / AlSi1MgZr | 500 | Crack-free with optimized scan parameters | >99.0; values >99.5 also reported for selected conditions | Not reported | Fully equiaxed grains; reduced solidification velocity improves residual-liquid backfilling | Strong thermal-gradient reduction | Not quantified | Likely substantial in-situ aging/overaging; mechanical-property trade-off was not fully quantified | Riener et al., DOI: 10.1007/s00170-022-08673-8 (riener2022processabilityofhighstrength pages 1-2, riener2022processabilityofhighstrength pages 12-14) |
| AA7075 | 25 | Extensive hot/solidification cracking | Not reported as crack-free | 134 ± 2 HV0.5 perpendicular and 96 ± 2 HV0.5 parallel to build direction | Conventional columnar LPBF structure with segregated grain-boundary liquid | Highest retained local strain among the elevated-temperature comparison | Powder-to-part change: Zn 5.6→4.3–4.5 wt.% and Mg 2.4→2.1 wt.% | Rapid cooling retains strain hardening and supersaturation, but cracking remains | Velikajne et al., DOI: 10.3390/ma19050970 (velikajne2026influenceofbase pages 6-8, velikajne2026influenceofbase pages 1-2) |
| AA7075 | 100 | Cracks remain; no significant reduction in crack density | Not reported as crack-free | Peak reported hardness: 146 ± 3 HV0.5 perpendicular and 103 ± 2 HV0.5 parallel | Grain size and morphology broadly similar to 25 °C | Some local-strain reduction; simulated displacement ≈0.22 mm | Approximately 1 wt.% Zn and 0.3 wt.% Mg lost; little dependence on preheat temperature | Limited recovery; retained strain hardening raises hardness | Velikajne et al., DOI: 10.3390/ma19050970 (velikajne2026influenceofbase pages 6-8, velikajne2026influenceofbase pages 8-11) |
| AA7075 | 200 | No significant reduction in crack density relative to 25 or 100 °C | Not reported as crack-free | 139 ± 1 HV0.5 perpendicular and 101 ± 3 HV0.5 parallel | Grain morphology remains broadly unchanged | Simulated displacement ≈0.34 mm; preheat did not guarantee less total displacement | Approximately 1 wt.% Zn and 0.3 wt.% Mg lost; little dependence on preheat temperature | Recovery begins; no decisive cracking benefit | Velikajne et al., DOI: 10.3390/ma19050970 (velikajne2026influenceofbase pages 8-11, velikajne2026influenceofbase pages 1-2) |
| AA7075 | 400 | Failed to suppress cracking; distinct columnar crack networks developed | Not reported as crack-free | 117 ± 6 HV0.5 perpendicular and 83 ± 7 HV0.5 parallel | Modified grain orientation and smaller grains along build direction; grain-boundary low-melting phases remain damaging | Pronounced stress relaxation and lower dislocation density; simulated displacement ≈0.33 mm | Approximately 1 wt.% Zn and 0.3 wt.% Mg lost; little dependence on preheat temperature | Recovery/overaging causes marked hardness loss; prolonged hot exposure weakens boundaries | Velikajne et al., DOI: 10.3390/ma19050970 (velikajne2026influenceofbase pages 6-8, velikajne2026influenceofbase pages 8-11, velikajne2026influenceofbase pages 1-2) |


*Table: Temperature-by-temperature comparison of cracking, densification, microstructure, residual stress, volatilization, and aging effects for major LPBF aluminum-alloy classes. It distinguishes successful high-temperature crack suppression in 6xxx alloys from overaging and ineffective or detrimental preheating in Al–Si and 7075 systems.*

---

## 6. Design Rules for an Induction-Heated Small Plate Under a 200 W Galvo Laser in Argon

The following fourteen rules synthesize the published literature and engineering principles for integrating an RF induction heater with a small-format LPBF system:

> 1. **Prefer indirect heating through a carbon- or mild-steel susceptor beneath or around the aluminum plate.** Aluminum can be heated directly, but its high conductivity and relative permeability near unity make load matching less forgiving. A steel insert provides stronger coupling and heats the aluminum conductively. Graphite is a viable nonmagnetic alternative; SiC requires an electrically conductive grade. (caprio2020defectfreelaserpowder pages 7-11, caprio2018developmentofnovel pages 3-5, carrillo2011configurationproposalsfor pages 19-21, carrillo2011configurationproposalsfor pages 17-19)
>
> 2. **Start near 100 kHz and commission over roughly 50–200 kHz.** Using skin depth δ = 1/√(πfμσ), room-temperature aluminum has δ ≈ 0.37, 0.26, 0.19, and 0.12 mm at 50, 100, 200, and 500 kHz, respectively. Steel skin depth depends strongly on alloy, permeability, field, and temperature; approximately 0.2 mm at 100 kHz is only an order-of-magnitude estimate. Heating raises resistivity and therefore increases skin depth. (carrillo2011configurationproposalsfor pages 17-19, dutra2026investigationofthe pages 33-37)
>
> 3. **Use a water-cooled helical coil around the build piston or cylinder when practical.** Project Grisù selected this arrangement instead of a pancake coil so the substrate remained enclosed by the active coil as the piston descended. A close-coupled pancake coil can work for a fixed thin plate, but requires careful edge compensation and spacing optimization. (caprio2018developmentofnovel pages 1-3, caprio2020defectfreelaserpowder pages 5-7, caprio2018developmentofnovel pages 3-5)
>
> 4. **Make the coil from water-cooled copper tubing and thermally isolate the mechanics.** In Grisù, the pure-copper helical coil doubled as a heat exchanger; water cooling and thermal barriers were intended to keep the Z-axis and surrounding mechanical components below approximately 100 °C. Interlock RF power to coolant flow, outlet temperature, and chamber pressure. (caprio2020defectfreelaserpowder pages 7-11, caprio2018developmentofnovel pages 3-5)
>
> 5. **Use at least two temperature measurements.** Put a mechanically attached K-type thermocouple immediately beneath the plate for control and add a calibrated two-color pyrometer or IR camera viewing the plate or powder surface. Grisù used one underside K-type thermocouple and ON/OFF control; its 800 °C hold oscillated by about ±10 °C. PID or burst-density control should reduce cycling, especially below 500 °C, where overshoot was greatest. (caprio2020defectfreelaserpowder pages 11-14)
>
> 6. **Keep every coil turn below the powder plane and outside the optical scan envelope.** A helical coil around the piston naturally leaves the vertical laser path open. Recess the uppermost turn sufficiently that neither direct nor specularly reflected 1070 nm radiation can strike copper tubing, insulation, or feedthroughs. Verify clearance at maximum galvo field angle, not only on axis. (caprio2020defectfreelaserpowder pages 7-11, caprio2020defectfreelaserpowder pages 5-7, caprio2020defectfreelaserpowder pages 11-14)
>
> 7. **Operate in high-purity argon and actively protect the optical window.** Use cross-flow above the powder bed to remove plume and condensate, plus a clean argon curtain across a replaceable sacrificial window. Grisù evacuated to about 50 mbar before argon backfill and used gas flow above the build region; window purging is a prudent engineering addition rather than a specifically reported Grisù feature. (caprio2020defectfreelaserpowder pages 7-11, caprio2020defectfreelaserpowder pages 11-14)
>
> 8. **Treat galvo and sensor compatibility as an EMC qualification task.** Place the resonant tank, bus bars, and coil leads low in the chamber; minimize loop area; twist or coaxially route supply conductors; bond the chamber at one controlled point; and use shielded, differential, or fiber-isolated signal links. Literature identifies possible induction-field effects on the powder or melt environment but does not report a demonstrated galvo failure. If position or photodiode noise appears, test RF blanking during scanner settling or layer changes. (caprio2018developmentofnovel pages 8-10, caprio2018developmentofnovel pages 3-5, dutra2026investigationofthe pages 29-33)
>
> 9. **Choose temperature by alloy rather than using 500 °C universally.** For AlSi10Mg and A357, begin around 150–200 °C; 150–160 °C reduces residual stress, while 250 °C can eliminate distortion but promotes cell coarsening and loss of hardness or aging response. Reserve 400–500 °C for crack-sensitive unmodified 6xxx alloys: AA6182 became crack-free and fully equiaxed at 500 °C, and AA6061 was reported crack-free above 98% density at 500 °C. At high temperature, qualify powder caking, recoating force, oxide growth, and powder reuse experimentally. (riener2022processabilityofhighstrength pages 1-2, aydin2025insitudynamiclaser pages 3-3, bosio2021laserpowderbed pages 43-47, casati2018effectsofplatform pages 1-3, rosito2023processabilityofa6061 pages 2-3)
>
> 10. **Provide approximately 0.5–1.0 kW of controllable RF electrical input for a well-insulated 25–75 mm fixture, then size from measured losses.** Grisù used a 48 V, 20 A supply—960 W maximum—at an estimated 100 kHz resonant frequency and heated a 38 mm system beyond 840 °C. This is a feasibility benchmark, not a guarantee: plate diameter, argon flow, supports, and water-cooled surroundings can substantially increase required power. (caprio2020defectfreelaserpowder pages 11-14)
>
> 11. **Program cool-down as part of the build recipe.** Caprio et al. demonstrated controlled cooling at 5 °C/min after an 800 °C build. For aluminum, begin with approximately 5–20 °C/min through the stress- and precipitation-sensitive range, maintain argon during cooling, and validate the schedule against distortion, cracking, and desired temper. (caprio2020defectfreelaserpowder pages 1-5, caprio2020defectfreelaserpowder pages 11-14)
>
> 12. **Do not expect preheat alone to make conventional 7075 printable.** Preheating at 100 and 200 °C did not significantly reduce crack density, and 400 °C produced columnar crack networks while reducing hardness. Use Zr-, Sc-, Ti-, or ceramic-based grain refinement or composition modification; use preheat mainly to manage stress. Preheat is most clearly successful for high-temperature 6xxx crack suppression and moderate-temperature Al–Si distortion control. (velikajne2026influenceofbase pages 6-8, velikajne2026influenceofbase pages 8-11, velikajne2026influenceofbase pages 1-2, riener2022processabilityofhighstrength pages 1-2)
>
> 13. **Harden thermocouple instrumentation against RF pickup.** Use twisted, shielded thermocouple extension wire, keep it orthogonal to and distant from coil leads, bond the shield at the acquisition end, use an isolated low-pass-filtered amplifier, and avoid large sensor loops. Validate against a noncontact pyrometer; if pickup persists, sample during RF-OFF intervals. The literature reports thermocouple control but does not quantify RF error, so these are EMC design rules rather than published failure observations. (caprio2018developmentofnovel pages 3-5, caprio2020defectfreelaserpowder pages 11-14)
>
> 14. **Use preheat to reduce the laser’s enthalpy burden, not to assume a large intrinsic absorptivity increase.** With a 200 W, approximately 76 µm beam, begin with 20–30 µm layers, tight hatching, short scan vectors, and speeds below the 1.25 m/s machine limit while mapping lack-of-fusion and keyhole boundaries. Aluminum-alloy modeling commonly uses absorptivity near 0.15 in conduction mode, about 0.425 in transition, and about 0.70 in keyhole mode. Trapp et al. found bare-aluminum absorptivity nearly constant through the low-power regime and increasing sharply only when a vapor depression or keyhole formed. Thus, 200–500 °C preheat chiefly supplies sensible heat and reduces conduction losses; it does not reproduce keyhole-level absorption. (patel2021meltingmodesin pages 63-66, trapp2017insituabsorptivity pages 8-9, trapp2017insituabsorptivity pages 4-6, trapp2017insituabsorptivity pages 6-7)


*Blockquote: Fourteen evidence-based design rules for integrating induction heating with a 25–75 mm aluminum LPBF plate under a 200 W galvo laser. The rules distinguish published results from engineering recommendations and address coupling, thermal control, optics, EMC, alloy selection, and process operation.*

---

## Key References with DOIs

1. Velikajne, N. et al. (2026). *Materials*, 19, 970. DOI: 10.3390/ma19050970
2. Riener, K. et al. (2022). *Int. J. Adv. Manuf. Technol.*, 119, 4963–4977. DOI: 10.1007/s00170-022-08673-8
3. Zhdanov, V. et al. (2026). *J. Mater. Sci.: Metallurgy*, 1(1). DOI: 10.1007/s44492-026-00031-z
4. Caprio, L. et al. (2020). *J. Phys.: Photonics*, 2, 024001. DOI: 10.1088/2515-7647/ab7080
5. Caprio, L. et al. (2018). Proc. SFF Symposium. DOI: 10.26153/tsw/17221
6. Trapp, J. et al. (2017). *Appl. Mater. Today*, 9, 341–349. DOI: 10.1016/j.apmt.2017.08.006
7. Patel, S. & Vlasea, M. (2019). *SSRN Electronic J.* DOI: 10.2139/ssrn.3490412
8. Buchbinder, D. et al. (2015). *J. Laser Appl.*, 27(S2). DOI: 10.2351/1.4906389
9. Buchbinder, D. et al. (2011). *Phys. Procedia*, 12, 271–278. DOI: 10.1016/j.phpro.2011.03.035
10. Buchbinder, D. et al. (2014). *J. Laser Appl.*, 26, 012004. DOI: 10.2351/1.4828755
11. Casati, R. et al. (2018). *Metals*, 8, 954. DOI: 10.3390/met8110954
12. Wang, L. et al. (2018). *Adv. Mater. Sci. Eng.*, 2018, 7814039. DOI: 10.1155/2018/7814039
13. Brandl, E. et al. (2012). *Mater. Des.*, 34, 159–169. DOI: 10.1016/j.matdes.2011.07.067
14. Rosito, M. et al. (2023). *Metals*, 13, 1128. DOI: 10.3390/met13061128
15. Uddin, S.Z. et al. (2018). *Addit. Manuf.*, 22, 405–415. DOI: 10.1016/j.addma.2018.05.047
16. Aydin, A. et al. (2025). *Mater. Des.*, 260, 114985. DOI: 10.1016/j.matdes.2025.114985
17. Carrillo, E. (2011). In *Induction Heating*, InTech. DOI: 10.5772/14138
18. Zhang, Y. et al. (2026). *Metals*, 16(6), 585. DOI: 10.3390/met16060585
19. Trevisan, F. (2018). PhD thesis, Politecnico di Torino. DOI: 10.6092/polito/porto/2709711

References

1. (buchbinder2011highpowerselective pages 1-3): D. Buchbinder, H. Schleifenbaum, S. Heidrich, W. Meiners, and Jan Bültmann. High power selective laser melting (hp slm) of aluminum parts. Physics Procedia, 12:271-278, Jan 2011. URL: https://doi.org/10.1016/j.phpro.2011.03.035, doi:10.1016/j.phpro.2011.03.035. This article has 986 citations and is from a peer-reviewed journal.

2. (buchbinder2015selectivelasermelting pages 2-4): D. Buchbinder, W. Meiners, K. Wissenbach, and R. Poprawe. Selective laser melting of aluminum die-cast alloy—correlations between process parameters, solidification conditions, and resulting mechanical properties. Journal of Laser Applications, Feb 2015. URL: https://doi.org/10.2351/1.4906389, doi:10.2351/1.4906389. This article has 238 citations and is from a peer-reviewed journal.

3. (zhdanov2026towardindustrialadoption pages 12-13): Vladislav Zhdanov, Julia Bondareva, Ksenia Antrushina, Dmitry Bondarenko, and Stanislav Evlashin. Toward industrial adoption of additively manufactured aluminum alloys: processing, microstructure, properties, and remaining challenges. Journal of Materials Science: Metallurgy, Dec 2026. URL: https://doi.org/10.1007/s44492-026-00031-z, doi:10.1007/s44492-026-00031-z. This article has 0 citations.

4. (rosito2023processabilityofa6061 pages 2-3): Michele Rosito, Matteo Vanzetti, Elisa Padovano, Flavia Gili, Roberta Sampieri, Federica Bondioli, and Claudio Francesco Badini. Processability of a6061 aluminum alloy using laser powder bed fusion by in situ synthesis of grain refiners. Metals, 13:1128, Jun 2023. URL: https://doi.org/10.3390/met13061128, doi:10.3390/met13061128. This article has 25 citations.

5. (rosito2023processabilityofa6061 pages 1-2): Michele Rosito, Matteo Vanzetti, Elisa Padovano, Flavia Gili, Roberta Sampieri, Federica Bondioli, and Claudio Francesco Badini. Processability of a6061 aluminum alloy using laser powder bed fusion by in situ synthesis of grain refiners. Metals, 13:1128, Jun 2023. URL: https://doi.org/10.3390/met13061128, doi:10.3390/met13061128. This article has 25 citations.

6. (riener2022processabilityofhighstrength pages 1-2): Kirstin Riener, Tino Pfalz, Florian Funcke, and Gerhard Leichtfried. Processability of high-strength aluminum 6182 series alloy via laser powder bed fusion (lpbf). The International Journal of Advanced Manufacturing Technology, 119:4963-4977, Jan 2022. URL: https://doi.org/10.1007/s00170-022-08673-8, doi:10.1007/s00170-022-08673-8. This article has 59 citations.

7. (riener2022processabilityofhighstrength pages 12-14): Kirstin Riener, Tino Pfalz, Florian Funcke, and Gerhard Leichtfried. Processability of high-strength aluminum 6182 series alloy via laser powder bed fusion (lpbf). The International Journal of Advanced Manufacturing Technology, 119:4963-4977, Jan 2022. URL: https://doi.org/10.1007/s00170-022-08673-8, doi:10.1007/s00170-022-08673-8. This article has 59 citations.

8. (velikajne2026influenceofbase pages 6-8): Nejc Velikajne, Jožef Medved, Črtomir Donik, and Irena Paulin. Influence of base plate preheating on laser powder bed fusion–processed en aw-7075 aluminium alloy. Materials, 19:970, Mar 2026. URL: https://doi.org/10.3390/ma19050970, doi:10.3390/ma19050970. This article has 3 citations.

9. (velikajne2026influenceofbase pages 8-11): Nejc Velikajne, Jožef Medved, Črtomir Donik, and Irena Paulin. Influence of base plate preheating on laser powder bed fusion–processed en aw-7075 aluminium alloy. Materials, 19:970, Mar 2026. URL: https://doi.org/10.3390/ma19050970, doi:10.3390/ma19050970. This article has 3 citations.

10. (velikajne2026influenceofbase pages 1-2): Nejc Velikajne, Jožef Medved, Črtomir Donik, and Irena Paulin. Influence of base plate preheating on laser powder bed fusion–processed en aw-7075 aluminium alloy. Materials, 19:970, Mar 2026. URL: https://doi.org/10.3390/ma19050970, doi:10.3390/ma19050970. This article has 3 citations.

11. (casati2018effectsofplatform pages 1-3): Riccardo Casati, Milad Hamidi Nasab, Mauro Coduri, Valeria Tirelli, and Maurizio Vedani. Effects of platform pre-heating and thermal-treatment strategies on properties of alsi10mg alloy processed by selective laser melting. Metals, 8:954, Nov 2018. URL: https://doi.org/10.3390/met8110954, doi:10.3390/met8110954. This article has 213 citations.

12. (aydin2025insitudynamiclaser pages 3-3): Alkim Aydin, Erhan Cetin, and Kamran Mumtaz. In-situ dynamic laser area heating during diode point melting for thermal gradient reduction in laser powder bed fusion. Materials &amp; Design, 260:114985, Dec 2025. URL: https://doi.org/10.1016/j.matdes.2025.114985, doi:10.1016/j.matdes.2025.114985. This article has 12 citations and is from a highest quality peer-reviewed journal.

13. (wang2018investigationofperformance pages 1-2): Lianfeng Wang, Xiaohui Jiang, Yihong Zhu, Zishan Ding, Xiaogang Zhu, Jing Sun, and Biao Yan. Investigation of performance and residual stress generation of alsi10mg processed by selective laser melting. Advances in Materials Science and Engineering, 2018:1-12, Apr 2018. URL: https://doi.org/10.1155/2018/7814039, doi:10.1155/2018/7814039. This article has 74 citations.

14. (bosio2021laserpowderbed pages 43-47): F Bosio. Laser powder bed fusion of alsi10mg+ 4cu and alsi10mg alloys. Unknown journal, 2021.

15. (brandl2012additivemanufacturedalsi10mg pages 2-4): Erhard Brandl, Ulrike Heckenberger, Vitus Holzinger, and Damien Buchbinder. Additive manufactured alsi10mg samples using selective laser melting (slm): microstructure, high cycle fatigue, and fracture behavior. Materials & Design, 34:159-169, Feb 2012. URL: https://doi.org/10.1016/j.matdes.2011.07.067, doi:10.1016/j.matdes.2011.07.067. This article has 1568 citations and is from a highest quality peer-reviewed journal.

16. (caprio2020defectfreelaserpowder pages 7-11): Leonardo Caprio, Ali Gökhan Demir, Gianmarco Chiari, and Barbara Previtali. Defect-free laser powder bed fusion of ti–48al–2cr–2nb with a high temperature inductive preheating system. Journal of Physics: Photonics, 2:024001, Feb 2020. URL: https://doi.org/10.1088/2515-7647/ab7080, doi:10.1088/2515-7647/ab7080. This article has 84 citations.

17. (caprio2018developmentofnovel pages 3-5): L. Caprio, G. Chiari, A.G. Demir, and B. Previtali. Development of novel high temperature laser powder bed fusion system for the processing of crack-susceptible alloys. Jan 2018. URL: https://doi.org/10.26153/tsw/17221, doi:10.26153/tsw/17221. This article has 14 citations.

18. (caprio2020defectfreelaserpowder pages 11-14): Leonardo Caprio, Ali Gökhan Demir, Gianmarco Chiari, and Barbara Previtali. Defect-free laser powder bed fusion of ti–48al–2cr–2nb with a high temperature inductive preheating system. Journal of Physics: Photonics, 2:024001, Feb 2020. URL: https://doi.org/10.1088/2515-7647/ab7080, doi:10.1088/2515-7647/ab7080. This article has 84 citations.

19. (caprio2020defectfreelaserpowder pages 1-5): Leonardo Caprio, Ali Gökhan Demir, Gianmarco Chiari, and Barbara Previtali. Defect-free laser powder bed fusion of ti–48al–2cr–2nb with a high temperature inductive preheating system. Journal of Physics: Photonics, 2:024001, Feb 2020. URL: https://doi.org/10.1088/2515-7647/ab7080, doi:10.1088/2515-7647/ab7080. This article has 84 citations.

20. (caprio2018developmentofnovel pages 8-10): L. Caprio, G. Chiari, A.G. Demir, and B. Previtali. Development of novel high temperature laser powder bed fusion system for the processing of crack-susceptible alloys. Jan 2018. URL: https://doi.org/10.26153/tsw/17221, doi:10.26153/tsw/17221. This article has 14 citations.

21. (caprio2020defectfreelaserpowder pages 22-25): Leonardo Caprio, Ali Gökhan Demir, Gianmarco Chiari, and Barbara Previtali. Defect-free laser powder bed fusion of ti–48al–2cr–2nb with a high temperature inductive preheating system. Journal of Physics: Photonics, 2:024001, Feb 2020. URL: https://doi.org/10.1088/2515-7647/ab7080, doi:10.1088/2515-7647/ab7080. This article has 84 citations.

22. (zhang2026finiteelementsimulation pages 6-8): Yunchuan Zhang, Puwei Dang, and Huiyu Xu. Finite element simulation and experimental validation of induction heating coil design for tial blade. Metals, 16(6):585, May 2026. URL: https://doi.org/10.3390/met16060585, doi:10.3390/met16060585. This article has 1 citations.

23. (dutra2026investigationofthe pages 33-37): MK Dutra. Investigation of the effect of hot-wire, electromagnetic field (emf), and dynamic wire feeding techniques on wire-feed laser directed energy deposition (l-ded). Unknown journal, 2026.

24. (dutra2026investigationofthe pages 29-33): MK Dutra. Investigation of the effect of hot-wire, electromagnetic field (emf), and dynamic wire feeding techniques on wire-feed laser directed energy deposition (l-ded). Unknown journal, 2026.

25. (carrillo2011configurationproposalsfor pages 17-19): Elias Carrillo. Configuration proposals for an optimal electromagnetic coupling in induction heating systems. ArXiv, Feb 2011. URL: https://doi.org/10.5772/14138, doi:10.5772/14138. This article has 0 citations.

26. (carrillo2011configurationproposalsfor pages 19-21): Elias Carrillo. Configuration proposals for an optimal electromagnetic coupling in induction heating systems. ArXiv, Feb 2011. URL: https://doi.org/10.5772/14138, doi:10.5772/14138. This article has 0 citations.

27. (issam2023designandimplementation pages 29-36): CI HAMADOUCHE Issam. Design and implementation of an induction heater. Unknown journal, 2023.

28. (carrillo2011configurationproposalsfor pages 1-3): Elias Carrillo. Configuration proposals for an optimal electromagnetic coupling in induction heating systems. ArXiv, Feb 2011. URL: https://doi.org/10.5772/14138, doi:10.5772/14138. This article has 0 citations.

29. (caprio2018developmentofnovel pages 1-3): L. Caprio, G. Chiari, A.G. Demir, and B. Previtali. Development of novel high temperature laser powder bed fusion system for the processing of crack-susceptible alloys. Jan 2018. URL: https://doi.org/10.26153/tsw/17221, doi:10.26153/tsw/17221. This article has 14 citations.

30. (caprio2020defectfreelaserpowder pages 5-7): Leonardo Caprio, Ali Gökhan Demir, Gianmarco Chiari, and Barbara Previtali. Defect-free laser powder bed fusion of ti–48al–2cr–2nb with a high temperature inductive preheating system. Journal of Physics: Photonics, 2:024001, Feb 2020. URL: https://doi.org/10.1088/2515-7647/ab7080, doi:10.1088/2515-7647/ab7080. This article has 84 citations.

31. (trevisan2018studyandcharacterisation pages 87-92): FRANCESCO TREVISAN. Study and characterisation of different metal alloys processed through laser powder bed fusion. ArXiv, Jun 2018. URL: https://doi.org/10.6092/polito/porto/2709711, doi:10.6092/polito/porto/2709711. This article has 7 citations.

32. (zhdanov2026towardindustrialadoption pages 5-6): Vladislav Zhdanov, Julia Bondareva, Ksenia Antrushina, Dmitry Bondarenko, and Stanislav Evlashin. Toward industrial adoption of additively manufactured aluminum alloys: processing, microstructure, properties, and remaining challenges. Journal of Materials Science: Metallurgy, Dec 2026. URL: https://doi.org/10.1007/s44492-026-00031-z, doi:10.1007/s44492-026-00031-z. This article has 0 citations.

33. (zhdanov2026towardindustrialadoption pages 11-12): Vladislav Zhdanov, Julia Bondareva, Ksenia Antrushina, Dmitry Bondarenko, and Stanislav Evlashin. Toward industrial adoption of additively manufactured aluminum alloys: processing, microstructure, properties, and remaining challenges. Journal of Materials Science: Metallurgy, Dec 2026. URL: https://doi.org/10.1007/s44492-026-00031-z, doi:10.1007/s44492-026-00031-z. This article has 0 citations.

34. (rosito2023processabilityofa6061 pages 3-5): Michele Rosito, Matteo Vanzetti, Elisa Padovano, Flavia Gili, Roberta Sampieri, Federica Bondioli, and Claudio Francesco Badini. Processability of a6061 aluminum alloy using laser powder bed fusion by in situ synthesis of grain refiners. Metals, 13:1128, Jun 2023. URL: https://doi.org/10.3390/met13061128, doi:10.3390/met13061128. This article has 25 citations.

35. (trapp2017insituabsorptivity pages 4-6): Johannes Trapp, Alexander M. Rubenchik, Gabe Guss, and Manyalibo J. Matthews. In situ absorptivity measurements of metallic powders during laser powder-bed fusion additive manufacturing. Applied Materials Today, 9:341-349, Dec 2017. URL: https://doi.org/10.1016/j.apmt.2017.08.006, doi:10.1016/j.apmt.2017.08.006. This article has 672 citations and is from a peer-reviewed journal.

36. (trapp2017insituabsorptivity pages 6-7): Johannes Trapp, Alexander M. Rubenchik, Gabe Guss, and Manyalibo J. Matthews. In situ absorptivity measurements of metallic powders during laser powder-bed fusion additive manufacturing. Applied Materials Today, 9:341-349, Dec 2017. URL: https://doi.org/10.1016/j.apmt.2017.08.006, doi:10.1016/j.apmt.2017.08.006. This article has 672 citations and is from a peer-reviewed journal.

37. (trapp2017insituabsorptivity pages 1-2): Johannes Trapp, Alexander M. Rubenchik, Gabe Guss, and Manyalibo J. Matthews. In situ absorptivity measurements of metallic powders during laser powder-bed fusion additive manufacturing. Applied Materials Today, 9:341-349, Dec 2017. URL: https://doi.org/10.1016/j.apmt.2017.08.006, doi:10.1016/j.apmt.2017.08.006. This article has 672 citations and is from a peer-reviewed journal.

38. (patel2021meltingmodesin pages 63-66): Sagar Patel and Mihaela Vlasea. Melting modes in laser powder bed fusion. SSRN Electronic Journal, Jan 2019. URL: https://doi.org/10.2139/ssrn.3490412, doi:10.2139/ssrn.3490412. This article has 3 citations.

39. (trapp2017insituabsorptivity pages 8-9): Johannes Trapp, Alexander M. Rubenchik, Gabe Guss, and Manyalibo J. Matthews. In situ absorptivity measurements of metallic powders during laser powder-bed fusion additive manufacturing. Applied Materials Today, 9:341-349, Dec 2017. URL: https://doi.org/10.1016/j.apmt.2017.08.006, doi:10.1016/j.apmt.2017.08.006. This article has 672 citations and is from a peer-reviewed journal.
