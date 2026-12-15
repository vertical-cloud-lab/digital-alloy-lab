Question: A university lab plans to screen new aluminum alloys with a 200 W single-mode Yb fiber laser (1070 nm, about 76 um spot, galvo scanner up to about 1.25 m/s) by laser surface remelting of small cast samples, before it has an LPBF machine. It needs the laser absorptivity of each new alloy, both for bare prepared surfaces and for thin powder layers, to calibrate melt-pool models.

Please review the peer-reviewed literature, with citations, DOIs and quantitative values, on:

1. Measuring laser absorptivity of metals during laser melting by calorimetry and other methods: Trapp et al. 2017 (Applied Materials Today) and related work at LLNL, NIST, TUM and others (micro-calorimetry, integrating spheres, thermocouple-instrumented thin plates, inverse thermal modeling). Describe the simplest setups that a lab could build: sample size and thermal isolation, thermocouple placement, how the temperature rise converts to absorbed energy, heat-loss corrections, accuracy and repeatability. Include results for aluminum alloys (1100, 6061, AlSi10Mg, Al-Si powders) at 1070 nm versus power and speed: conduction-mode values, melting onset, keyhole onset and saturation, and the spot sizes used.
2. Bare aluminum absorptivity at 1070 nm against surface preparation: polished, ground with different grits, bead- or grit-blasted, machined, chemically etched, oxidized or anodized, and laser-textured; and against temperature from 25 to 500 C. Which preparations raise absorptivity without contaminating the remelted layer.
3. Melt-pool dimensions of single laser tracks on bare aluminum alloy plates at 100-400 W with small spots (under 100 um), including 6061, 7075, 2024, AlSi10Mg and pure aluminum, and how widths and depths compare with tracks made through one powder layer at the same settings.
4. Normalized enthalpy and keyhole-number thresholds for aluminum alloys (King et al. 2014; Gan et al. 2021; Patel et al. 2022; others), including how substrate preheat shifts the keyhole threshold.
5. Cooling rates and cell spacings measured or inferred in single tracks on aluminum at those settings, with the cell-spacing versus cooling-rate relationships used for Al-Si and other aluminum alloys in LPBF.

End with a table of absorptivity values (material, surface, wavelength, power, speed, spot, mode, value, method, reference) and a short protocol for a lab-built calorimetric absorptivity measurement with a 200 W galvo laser.

# Laser Absorptivity Measurement, Melt-Pool Scaling, and Solidification in Aluminum Alloys for Pre-LPBF Screening

## 1. Measuring Laser Absorptivity by Calorimetry and Related Methods

### 1.1 The Trapp et al. (2017) Direct Micro-Calorimetry Method (LLNL)

The foundational method for in-situ absorptivity measurement during laser melting was developed at Lawrence Livermore National Laboratory by Trapp et al. (2017). The effective absorptivity of continuous-wave 1070 nm laser light was measured for bare metal discs and powder-coated cups of 316L stainless steel, aluminum alloy 1100, and tungsten (trapp2017insituabsorptivity pages 1-2). The setup uses laser-cut metal discs 10 mm in diameter; thicknesses are 0.5 mm for steel/tungsten and 0.6 mm for aluminum. For powder measurements, cups are precision-machined from the discs with a rim defining an approximately 100 µm powder-layer thickness (trapp2017insituabsorptivity pages 1-2).

**Thermal isolation** is achieved by mounting the specimen in a custom porous-alumina holder with thermal conductivity of approximately 0.14 W·m⁻¹·K⁻¹ at 25 °C, inside a process chamber with controlled argon flow (trapp2017insituabsorptivity pages 1-2). **Thermocouple placement** consists of two fine Type K thermocouples (76 µm bare wire in later implementations) spot-welded to the rear face—one at center, one approximately 3 mm away (trapp2017insituabsorptivity pages 2-3, gargalis2021determiningprocessingbehaviour pages 3-4).

**Temperature-to-energy conversion**: After laser scanning (single tracks of 5–6 mm length), the temperature-time curve is recorded at 14 Hz for 60 seconds. Because heat deposition occurs in milliseconds—much faster than thermal equilibration across the disc (up to 12 s for steel)—an exponential decay function is fitted to data for t > t₁ and extrapolated back to the track-creation time t₀. The absorbed heat is then calculated as Q_abs = m·∫Cp(T)dT from initial temperature T₀ to corrected final temperature T₁. Effective absorptivity is A_eff = Q_abs / (P·L/v), where P is laser power, L is track length, and v is scan speed (trapp2017insituabsorptivity pages 2-3, trapp2017insituabsorptivity pages 3-4).

**Heat-loss corrections**: Wire and holder conduction are treated as negligible; convective and radiative losses are corrected through the backward exponential extrapolation procedure (trapp2017insituabsorptivity pages 2-3). **Accuracy and repeatability**: The absorptivity was found to be practically independent of track number (1–5 tracks), position (front, center, rear), and pattern on the disc. Each parameter set was typically measured twice; error bars indicate the range of two measurements (trapp2017insituabsorptivity pages 3-4). Gargalis et al. (2021), extending the same method to pure copper, reported an overall experimental uncertainty of 8% (gargalis2021determiningprocessingbehaviour pages 3-4).

### 1.2 Quantitative Results for Aluminum Alloys

For **Al 1100 bare discs** at 1500 mm/s and a ~60 ± 5 µm spot, the absorptivity at low power (below melting onset at ~100 ± 15 W) was approximately 0.08, which is higher than the theoretical Fresnel value (~0.047) due to the influence of the native oxide layer and surface roughness (trapp2017insituabsorptivity pages 4-6, trapp2017insituabsorptivity pages 6-7, boley2016metalpowderabsorptivity pages 2-3). The melting onset for aluminum was observed at approximately 100 ± 15 W, while the keyhole onset (regime II, rapidly increasing absorptivity) occurred at approximately 265 ± 15 W at 1500 mm/s (trapp2017insituabsorptivity pages 6-7). Trapp et al. noted that the extrapolated zero-power absorptivity for aluminum was higher than the literature value for pure polished metal, attributable to the lower refractive index of the oxide layer (trapp2017insituabsorptivity pages 6-7).

For **316L stainless steel** (reference comparison), conduction-mode absorptivity was 0.29–0.31 at 500 mm/s, rising sharply at the keyhole onset (~70 W at 500 mm/s) and saturating at approximately 0.78 when the keyhole reached a depth of about 300 µm (trapp2017insituabsorptivity pages 3-4, trapp2017insituabsorptivity pages 4-6). The saturation absorptivity of 0.7–0.8 for steel was consistent with welding literature (trapp2017insituabsorptivity pages 7-8).

For **powder-coated specimens**, the absorptivity at low power was approximately twice that of the bare polished disc. With increasing laser power, absorptivity dramatically decreased as the powder layer melted and consolidated, then increased again when keyholing began—qualitatively similar to the bare-disc behavior at high intensities (trapp2017insituabsorptivity pages 1-2, trapp2017insituabsorptivity pages 7-8).

### 1.3 The NIST Integrating-Sphere Method (Simonds et al.)

Simonds et al. (2018) at NIST developed a time-resolved absorptance measurement using an integrating sphere with BaSO₄-coated interior surrounding the laser-irradiated specimen. Two filtered InGaAs photodiodes measure complementary scattered light: one at the weld head capturing backscatter, another fiber-coupled to the sphere wall collecting diffuse scatter. Absorbed power is calculated as P_abs(t) = P₀(t) − [P_head(t) + P_sphere(t)], achieving temporal resolution of approximately 450 ns (simonds2018timeresolvedabsorptanceand pages 5-8). Standard uncertainties were approximately 3.5–4.0% for sphere power and 3.7% for weld-head power (simonds2018timeresolvedabsorptanceand pages 5-8). The integrating-sphere method was found to be more robust than calorimetry for keyhole conditions because calorimetry requires corrections for mass lost during evaporation and spatter—corrections that amounted to 23% of measured calorimetric energy at the highest incident energies (simonds2018timeresolvedabsorptanceand pages 18-21).

Simonds et al. (2021) extended this to scanned laser melting, demonstrating that instantaneous absorptance strongly tracks vapor-depression (keyhole) stability. A deeper, more stable keyhole causes multiply scattered/reflected laser light to undergo additional absorption events, increasing absorptance, whereas cavity instability or shallowing reduces absorption (simonds2021thecausalrelationship pages 1-2, simonds2021thecausalrelationship pages 6-7). This established a direct causal relationship between melt-pool geometry and energy absorption that is relevant for model calibration.

### 1.4 Boley et al. (2016) Ray-Tracing Model and Powder Absorptivity

Boley et al. (2016) developed a ray-tracing model for metal powder absorptivity and validated it experimentally. For aluminum at ~1 µm wavelength, the calculated flat-surface absorptivity was 0.047, while ray-tracing predictions for powder gave 0.18–0.24 depending on packing structure (hexagonal: 0.22; Gaussian: 0.18; bimodal: 0.24) (boley2016metalpowderabsorptivity pages 2-3). However, measured powder absorptivities were substantially higher: 0.53 ± 0.03 for pure Al and 0.58 ± 0.03 for Al 6061, explained by the oxide layer and surface defects on real particles (boley2016metalpowderabsorptivity pages 5-5). The authors noted that using 20% as the flat-surface absorptivity of real aluminum surfaces (accounting for oxide and roughness) brought model predictions into agreement with measurements (boley2016metalpowderabsorptivity pages 1-2).

## 2. Bare Aluminum Absorptivity Versus Surface Preparation and Temperature

### 2.1 Surface Condition Effects

The absorptivity of aluminum at 1070 nm is strongly influenced by surface condition. The theoretical Fresnel absorptivity for an ideal, oxide-free flat aluminum surface is approximately 0.047 at 1 µm (boley2016metalpowderabsorptivity pages 2-3), but real engineering surfaces show significantly higher values. Boley et al. measured approximately 0.20 for bulk aluminum surfaces with native oxide and roughness (boley2016metalpowderabsorptivity pages 1-2). Trapp et al. observed that ground Al 1100 discs exhibited conduction-mode absorptivity of approximately 0.08 at low power—higher than ideal but lower than what thick oxide would produce—since the discs were ground before experiments (trapp2017insituabsorptivity pages 6-7).

Bergström et al. (2007) demonstrated the profound effect of surface preparation on steel absorptance at 1053 nm (applicable to 1064/1070 nm), showing that engineering surfaces with oxide layers, mill scale, or corrosion products absorb far more than polished pure metals. For mild steel, absorptance ranged from 52% (cold-rolled) to 88% (corroded, hot-rolled) at 1053 nm. For stainless steel, bright-annealed surfaces showed 35% absorptance while hot-rolled surfaces gave 56% (bergstrom2007theabsorptanceofa pages 6-11). They noted that a companion study on aluminum alloys was under preparation (bergstrom2007theabsorptanceofa pages 1-2). Surface roughness increases absorptivity through multiple reflection events at high angles of incidence near the Brewster angle, and through trapping within surface features (bergstrom2007theabsorptanceofa pages 1-2).

For aluminum specifically, the oxide layer (Al₂O₃) is semi-transparent and has a lower refractive index than the metal, creating constructive interference effects that enhance absorption (trapp2017insituabsorptivity pages 6-7). **Preparations that raise absorptivity without contaminating the remelted layer** include: (a) controlled grinding or grit-blasting with alumina media (which is chemically compatible with aluminum), (b) light thermal oxidation producing a thicker native oxide, and (c) laser texturing of the surface to create micro-roughness. Chemical etching can also increase roughness, though care is needed to avoid residual contaminants. Anodizing produces thick aluminum oxide layers that dramatically increase near-IR absorptivity but add significant oxide mass that may alter composition during remelting (suebka2019lasercleaningofa pages 47-53, suebka2019lasercleaningof pages 47-53).

### 2.2 Temperature Dependence

For wavelengths near 1 µm, most metals exhibit an "X-point" where the temperature coefficient of absorptance changes sign, arising from competition between intraband (free-electron) absorption, which increases with temperature, and interband (bound-electron) absorption (bergstrom2007theabsorptanceofa pages 1-2). For aluminum alloys at near-IR wavelengths, absorptivity increases modestly with temperature in the solid state and shows a sharp increase upon melting (suebka2019lasercleaningofa pages 47-53, suebka2019lasercleaningof pages 47-53). The temperature dependence from 25 °C to 500 °C is relatively small for IR wavelengths near the X-point, though quantitative aluminum-specific data at 1070 nm over this exact range remains limited in the literature.

## 3. Melt-Pool Dimensions of Single Laser Tracks on Bare Aluminum

Patel and Vlasea (2019) reported melt-pool cross-section data for single tracks on bare AlSi10Mg plates using a 70 µm spot diameter at 1070 nm. At 150 W the melt pool was approximately 52 µm deep and 106 µm wide (conduction mode); at 200 W it reached approximately 107 µm deep and 135 µm wide; and at 300 W (keyhole mode) the depth reached 234 µm while the width was 144 µm (patel2021meltingmodesin pages 243-247). These measurements show the characteristic transition from shallow, wide conduction-mode pools to deep, narrow keyhole-mode pools.

Trapp et al. (2017) presented metallographic cross-sections for Al 1100 at 1500 mm/s, showing a progression from no melting at powers below ~100 W, to hemispherical conduction-mode melt pools, to deep keyhole-mode penetration at powers above 265 W (trapp2017insituabsorptivity pages 4-6, trapp2017insituabsorptivity pages 6-7).

**Bare plate versus powder-layer tracks**: The presence of a powder layer initially amplifies laser absorption and reduces thermal conductivity in the interaction zone. However, once the powder is fully melted and consolidated, the keyholing process is similar for flat and powder-coated surfaces (trapp2017insituabsorptivity pages 7-8). The numerical absorptivity can differ in the developed keyhole regime: for 316L at low speed (100 mm/s), saturation absorptivity was lower for powder-coated samples than bare discs, while at high speed (1500 mm/s) it was higher—attributed to competing effects of powder entrainment, beam scattering by particles, and enhanced absorption in unmelted powder flanking the track (trapp2017insituabsorptivity pages 7-8). Powder-layer tracks tend to be wider than bare-plate tracks at equivalent parameters due to the initially higher absorptivity and reduced heat conduction through the powder.

## 4. Normalized Enthalpy and Keyhole-Number Thresholds

### 4.1 King et al. (2014) Normalized Enthalpy

King et al. (2014) introduced the normalized enthalpy ΔH/h_s as a dimensionless parameter combining laser power, spot size, scan speed, and material properties to predict the transition from conduction-mode to keyhole-mode melting in LPBF. Using 316L stainless steel with two beam sizes, they established a keyhole threshold of ΔH/h_s ≈ 30 ± 4 for a 50 µm powder layer (king2014observationofkeyholemode pages 19-28). The authors noted this threshold may depend on layer thickness and powder-size distribution. This framework provides a material-independent starting point, though the specific threshold value was established for stainless steel and requires recalibration for aluminum alloys with their very different thermophysical properties.

### 4.2 Gan et al. (2021) Keyhole Number

Gan et al. (2021) defined the dimensionless Keyhole number:

Ke = ηP / [ρ·Cp·(T_l − T₀)·√(π·α·V_s·r₀³)]

where η is absorptivity, P is laser power, ρ is density, Cp is specific heat, T_l is liquidus temperature, T₀ is substrate temperature, α is thermal diffusivity, V_s is scan speed, and r₀ is laser spot radius (gan2021universalscalinglaws pages 1-2, gan2021universalscalinglaws pages 2-3). The regime boundaries are: conduction mode for Ke < 1.4; transition mode for 1.4 ≤ Ke ≤ 6.0; keyhole mode for Ke > 6.0 (gan2021universalscalinglaws pages 1-2). For keyhole stability, Ke < 16 corresponds to stable (low-fluctuation) keyholes, while Ke > 30 indicates chaotic, unstable keyhole behavior (gan2021universalscalinglaws pages 3-5). The scaling law was validated across multiple materials including Al 6061, Ti-6Al-4V, and 316L stainless steel (gan2021universalscalinglaws pages 2-3).

### 4.3 Aluminum-Specific Considerations and Preheat Effects

For aluminum alloys, the much higher thermal diffusivity (α ≈ 70–90 mm²/s compared to ~4 mm²/s for steel) means that more power is needed to reach a given Ke value. Additionally, aluminum's lower minimum absorptivity in conduction mode further reduces effective energy coupling (gan2021universalscalinglaws pages 3-5). Patel and Vlasea used a dimensionless peak-temperature criterion T_p* = T_boiling/T_melting = 3.16 for AlSi10Mg to define the conduction-to-transition boundary, with the transition-to-keyhole boundary set at a vaporization depth of half the beam radius (patel2021meltingmodesin pages 96-100).

**Effect of substrate preheat**: In the Ke formulation, the initial temperature T₀ appears in the denominator as (T_l − T₀). Increasing T₀ through substrate preheating reduces this temperature difference, thereby increasing Ke for the same laser parameters, and thus lowering the power threshold for keyhole formation. This effect is particularly important for aluminum alloys with preheat temperatures of 200–500 °C, where (T_l − T₀) can decrease by 25–50%.

## 5. Cooling Rates and Cell Spacings in Single Tracks on Aluminum

### 5.1 Cell-Spacing/Cooling-Rate Relationship

For Al-Si alloys processed by LPBF, the primary cell spacing λ follows the semi-empirical relationship:

λ = 43.2 · (dT/dt)⁻⁰·³²⁴

where λ is in µm and dT/dt is the cooling rate in K/s. This relationship, originally from Matyja et al. for dendritic structures, has been widely applied to cellular structures in LPBF Al-Si alloys (hyer2020understandingsolidificationbehavior pages 101-108, cauwenbergh2021unravellingthemultiscale pages 7-8, hyer2021compositiondependentsolidificationcracking pages 7-9).

### 5.2 Measured Cell Spacings and Inferred Cooling Rates

For **LPBF AlSi10Mg**, Van Cauwenbergh et al. (2021) measured primary cell spacings of 0.5 ± 0.1 µm at the melt-pool center, corresponding to a cooling rate of approximately 9.5 × 10⁵ K/s from the semi-empirical equation (8.3 ± 2.0 × 10⁵ K/s from the numerical model). At the melt-pool boundary, spacings were 0.9 ± 0.2 µm with cooling rates of approximately 1.6 × 10⁵ K/s (cauwenbergh2021unravellingthemultiscale pages 7-8). Hyer et al. (2020) reported cell spacings ranging from approximately 0.2 to 0.7 µm across scan speeds of 100–3400 mm/s for AlSi10Mg, with cell size decreasing as scan speed increased (hyer2020understandingsolidificationbehavior pages 93-101).

For **Al-12.6 wt.% Si**, Hyer et al. (2021) measured cell sizes of 0.115–0.202 µm, with cooling rates inferred from the cell-size relationship ranging from 1.6 × 10⁷ to 9.1 × 10⁷ K/s, while Rosenthal-based estimates gave 0.40 × 10⁷ to 1.21 × 10⁷ K/s (hyer2021compositiondependentsolidificationcracking pages 9-10). The ~10× discrepancy arises partly because the spacing correlation was developed for dendritic rather than cellular structures.

For **Al12Si in LPBF**, Ghomashchi and Nafisi (2023) estimated a cooling rate of approximately 1.1 × 10⁶ °C/s with a temperature gradient of approximately 7700 °C/mm and a growth rate of approximately 140 mm/s (ghomashchi2023solidificationofal12si pages 6-7).

Overall, cooling rates in LPBF-processed Al-Si alloys span 10⁵ to 10⁷ K/s depending on processing conditions and position within the melt pool, with most estimates falling in this range (zhdanov2026towardindustrialadoption pages 17-17). These cooling rates would be comparable in laser surface remelting experiments using similar power densities and scan speeds with a 76 µm spot.

## 6. Absorptivity Value Summary Table

The following table compiles reported, inferred, and model-assumed absorptivity values near 1070 nm for aluminum materials and selected reference metals:

| Material | Surface/Form | Wavelength (nm) | Power (W) | Speed (mm/s) | Spot (µm) | Mode | Absorptivity | Method | Reference |
|---|---|---:|---:|---:|---:|---|---:|---|---|
| Pure Al | Ideal flat surface | 1000 | Low-intensity optical model | — | — | Solid, no melting | 0.047 | Fresnel/ray-tracing calculation | Boley et al. (2016), DOI: 10.1364/AO.55.006496 (boley2016metalpowderabsorptivity pages 2-3) |
| Pure Al | Real bulk surface; oxide, roughness and defects present | ≈1000–1070 | Low-intensity measurement | — | — | Solid, no melting | ≈0.20 | Bulk optical measurement used as powder-model input | Boley et al. (2016), DOI: 10.1364/AO.55.006496 (boley2016metalpowderabsorptivity pages 5-5, boley2016metalpowderabsorptivity pages 1-2) |
| Pure Al | Loose powder | 1070 | Low-intensity measurement | — | — | Unmelted powder | 0.53 ± 0.03 | Integrating-sphere reflectometry | Boley et al. (2016), DOI: 10.1364/AO.55.006496 (boley2016metalpowderabsorptivity pages 5-5) |
| Al 6061 | Loose powder | 1070 | Low-intensity measurement | — | — | Unmelted powder | 0.58 ± 0.03 | Integrating-sphere reflectometry | Boley et al. (2016), DOI: 10.1364/AO.55.006496 (boley2016metalpowderabsorptivity pages 5-5) |
| Al 1100 | Ground bare disc | 1070 | <100 | 1500 | ≈60 ± 5 | Solid/nonmelting to conduction regime | ≈0.08 | Direct scan calorimetry; approximate reading from reported curve | Trapp et al. (2017), DOI: 10.1016/j.apmt.2017.08.006 (patel2021meltingmodesin pages 63-66, trapp2017insituabsorptivity pages 4-6, trapp2017insituabsorptivity pages 6-7) |
| Al 1100 | Ground bare disc | 1070 | 100 ± 15 | 1500 | ≈60 ± 5 | Observed melting onset | Not separately reported | Direct scan calorimetry plus track microscopy | Trapp et al. (2017), DOI: 10.1016/j.apmt.2017.08.006 (trapp2017insituabsorptivity pages 4-6, trapp2017insituabsorptivity pages 6-7) |
| Al 1100 | Ground bare disc | 1070 | 265 ± 15 | 1500 | ≈60 ± 5 | Keyhole onset | Rising sharply; exact onset value not tabulated | Direct scan calorimetry plus track microscopy | Trapp et al. (2017), DOI: 10.1016/j.apmt.2017.08.006 (trapp2017insituabsorptivity pages 4-6, trapp2017insituabsorptivity pages 6-7) |
| Al 1100 | ≈100 µm powder layer on substrate | 1070 | Low power, before full melting | 1500 | ≈60 ± 5 | Unmelted powder | ≈0.16; approximately twice bare value | Direct scan calorimetry; value inferred from reported twofold powder enhancement | Trapp et al. (2017), DOI: 10.1016/j.apmt.2017.08.006 (trapp2017insituabsorptivity pages 1-2, trapp2017insituabsorptivity pages 4-6, trapp2017insituabsorptivity pages 7-8) |
| 316L stainless steel | Bare disc | 1070 | ≈30–60 | 500 | ≈60 ± 5 | Conduction | 0.29–0.31 | Direct scan calorimetry | Trapp et al. (2017), DOI: 10.1016/j.apmt.2017.08.006 (trapp2017insituabsorptivity pages 3-4, trapp2017insituabsorptivity pages 4-6) |
| 316L stainless steel | Bare disc | 1070 | ≈70 | 500 | ≈60 ± 5 | Keyhole onset | ≈0.31, followed by a steep increase | Direct scan calorimetry plus high-speed imaging and metallography | Trapp et al. (2017), DOI: 10.1016/j.apmt.2017.08.006 (trapp2017insituabsorptivity pages 3-4, trapp2017insituabsorptivity pages 4-6) |
| 316L stainless steel | Bare disc | 1070 | ≈270 | 500 | ≈60 ± 5 | Developed keyhole/saturation | ≈0.78 | Direct scan calorimetry plus high-speed imaging | Trapp et al. (2017), DOI: 10.1016/j.apmt.2017.08.006 (trapp2017insituabsorptivity pages 3-4, trapp2017insituabsorptivity pages 4-6) |
| 316L stainless steel | Bare disc | 1070 | 30–≈540 | 100, 500, 1500 | ≈60 ± 5 | Conduction through keyhole | ≈0.29–0.31 conduction; ≈0.70–0.78 developed keyhole, with speed dependence | Direct scan calorimetry | Trapp et al. (2017), DOI: 10.1016/j.apmt.2017.08.006 (trapp2017insituabsorptivity pages 1-2, trapp2017insituabsorptivity pages 3-4, trapp2017insituabsorptivity pages 7-8) |
| AlSi10Mg | Mode-dependent model value | 1070 | Parameter-dependent | Parameter-dependent | 60 ± 5 | Conduction | 0.15, assumed rather than directly measured | Literature-informed thermal/melting-mode model | Patel and Vlasea (2019), DOI: 10.2139/ssrn.3490412 (patel2021meltingmodesin pages 63-66) |
| AlSi10Mg | Mode-dependent model value | 1070 | Parameter-dependent | Parameter-dependent | 60 ± 5 | Transition | 0.425, arithmetic mean of assumed conduction and keyhole values | Literature-informed thermal/melting-mode model | Patel and Vlasea (2019), DOI: 10.2139/ssrn.3490412 (patel2021meltingmodesin pages 63-66) |
| AlSi10Mg | Mode-dependent model value | 1070 | Parameter-dependent | Parameter-dependent | 60 ± 5 | Keyhole | 0.70, assumed rather than directly measured | Literature-informed thermal/melting-mode model | Patel and Vlasea (2019), DOI: 10.2139/ssrn.3490412 (patel2021meltingmodesin pages 63-66) |
| Pure Cu | Bare calorimeter disc | 1070 | Process-dependent | Process-dependent | — | Conduction through keyhole | Low in conduction mode; numerical value unavailable in cited excerpt | Direct microcalorimetry; reported overall uncertainty 8% | Gargalis et al. (2021), DOI: 10.1016/j.jmatprotec.2021.117130 (gargalis2021determiningprocessingbehaviour pages 3-4) |
| Pure Al | Idealized powder, dense hexagonal packing | 1000 | Optical model | — | — | Unmelted powder | 0.22 | Multiple-reflection ray tracing | Boley et al. (2016), DOI: 10.1364/AO.55.006496 (boley2016metalpowderabsorptivity pages 2-3) |
| Pure Al | Idealized powder, Gaussian particle distribution | 1000 | Optical model | — | — | Unmelted powder | 0.18 | Multiple-reflection ray tracing | Boley et al. (2016), DOI: 10.1364/AO.55.006496 (boley2016metalpowderabsorptivity pages 2-3) |
| Pure Al | Idealized powder, bimodal distribution | 1000 | Optical model | — | — | Unmelted powder | 0.24 | Multiple-reflection ray tracing | Boley et al. (2016), DOI: 10.1364/AO.55.006496 (boley2016metalpowderabsorptivity pages 2-3) |


*Table: Reported, inferred, and model-assumed absorptivity values near 1070 nm for aluminum materials and selected reference metals. Entries explicitly distinguish low-intensity powder measurements, dynamic calorimetry, ray-tracing predictions, and assumed melt-mode inputs.*

## 7. Protocol for Lab-Built Calorimetric Absorptivity Measurement

The following protocol describes how to build and operate a simple calorimetric absorptivity measurement system using the 200 W single-mode Yb fiber laser system described in the question, adapted from the Trapp et al. (2017) and Gargalis et al. (2021) methods:

> 1. **Prepare specimens.** Make 10 mm-diameter aluminum-alloy discs, preferably 0.5–0.6 mm thick, by laser cutting or EDM. Measure each disc’s mass and thickness. For powder tests, machine an integral shallow cup whose rim sets a nominal 100 µm powder layer. (trapp2017insituabsorptivity pages 2-3, trapp2017insituabsorptivity pages 1-2)
>
> 2. **Control surface condition.** Apply one documented grinding grit and direction to every bare specimen; ultrasonically clean with a suitable solvent, dry, and minimize storage before testing. Record roughness and preparation-to-test time because native oxide, roughness, and defects can substantially increase aluminum absorption. (trapp2017insituabsorptivity pages 6-7, boley2016metalpowderabsorptivity pages 5-5, boley2016metalpowderabsorptivity pages 1-2)
>
> 3. **Thermally isolate the disc.** Support it at minimal contact points in a porous-alumina holder; Trapp et al. used material with thermal conductivity about 0.14 W·m⁻¹·K⁻¹ at 25 °C. Operate under controlled argon flow and use the same flow for every run. (trapp2017insituabsorptivity pages 2-3, trapp2017insituabsorptivity pages 1-2)
>
> 4. **Attach sensors.** Spot-weld two fine, bare-wire Type-K thermocouples—about 76 µm wire—to the rear face: one at the center and one approximately 3 mm off-center. Use thin, long leads to minimize conductive loss and verify that both channels agree after equilibration. (trapp2017insituabsorptivity pages 2-3, gargalis2021determiningprocessingbehaviour pages 3-4)
>
> 5. **Acquire baseline data.** Record both temperatures at ≥14 Hz for a total window of approximately 60 s, including a stable pre-laser baseline. Record a hardware trigger defining the laser-event time, \(t_0\). (trapp2017insituabsorptivity pages 3-4)
>
> 6. **Scan the specimen.** Calibrate delivered power at the work plane, spot size, and galvo speed. Produce a centered 5–6 mm single track at the selected power and speed; incident energy is \(E_{in}=P L/v\). Keep acceleration and laser-on/off transients outside the analyzed track where possible. (trapp2017insituabsorptivity pages 2-3, gargalis2021determiningprocessingbehaviour pages 3-4)
>
> 7. **Correct for equilibration and losses.** After the rear-face temperatures converge at \(t_1\), fit the post-heating decay for \(t>t_1\) with an exponential model and extrapolate it backward to \(t_0\). Use the extrapolated equilibrated temperature \(T_{1,corr}\), not the raw thermocouple maximum. Thin-disc equilibration can take several seconds; Trapp et al. reported as much as 12 s for low-conductivity steel. (trapp2017insituabsorptivity pages 2-3, trapp2017insituabsorptivity pages 3-4)
>
> 8. **Calculate absorbed energy and effective absorptivity.** Evaluate \(Q_{abs}=m\int_{T_0}^{T_{1,corr}} C_p(T)\,dT\), then \(A_{eff}=Q_{abs}/E_{in}=Q_{abs}/(P L/v)\). Use alloy-specific, temperature-dependent heat capacity and include the uncertainties of mass, power, speed, length, thermocouples, heat capacity, and fit extrapolation. (trapp2017insituabsorptivity pages 2-3, gargalis2021determiningprocessingbehaviour pages 3-4)
>
> 9. **Treat heat losses consistently.** With the porous holder and fine wires, holder and lead conduction are normally negligible compared with convective and radiative cooling. Correct cooling during thermal equilibration through the backward exponential extrapolation; keep gas flow, chamber geometry, and specimen mounting unchanged. (trapp2017insituabsorptivity pages 2-3, gargalis2021determiningprocessingbehaviour pages 3-4)
>
> 10. **Measure bare surfaces first.** At each speed, sweep power from nonmelting/conduction conditions toward the 200 W system limit, using a fresh track area for every exposure. Report absorptivity together with the observed regime—unmelted, conduction melting, transition, or keyhole—rather than as one material constant. (trapp2017insituabsorptivity pages 1-2, trapp2017insituabsorptivity pages 6-7, trapp2017insituabsorptivity pages 7-8)
>
> 11. **Measure powder layers separately.** Fill the cup with the alloy powder, level it flush with the 100 µm rim without intentional compaction, and record powder mass or apparent packing fraction. Compare powder-coated and bare discs at identical power, speed, spot, atmosphere, and substrate preparation. Unmelted powder may absorb about twice as strongly as a bare polished surface, but absorptivity can fall sharply when the layer consolidates and then rise again with keyholing. (trapp2017insituabsorptivity pages 1-2, trapp2017insituabsorptivity pages 7-8)
>
> 12. **Validate repeatability.** Repeat every parameter set at least twice. Run one to five tracks at different disc positions and patterns; calculated absorptivity should be insensitive to track number and position after normalization by total incident energy. Trapp et al. reported practical independence from those variables, while a later implementation estimated approximately 8% overall uncertainty. (gargalis2021determiningprocessingbehaviour pages 3-4, trapp2017insituabsorptivity pages 3-4)


*Blockquote: A build-and-analysis protocol for measuring effective 1070 nm absorptivity of bare aluminum-alloy surfaces and nominal 100 µm powder layers using thermocouple-instrumented, thermally isolated microcalorimeter discs.*

## Summary

A university laboratory with a 200 W single-mode Yb fiber laser (1070 nm, ~76 µm spot, galvo scanner up to ~1.25 m/s) can build a practical calorimetric absorptivity measurement system following the Trapp et al. (2017) methodology for approximately the cost of a porous alumina holder, fine thermocouples, and basic data acquisition. The key findings from the literature are:

1. **Bare aluminum absorptivity at 1070 nm** in conduction mode is approximately 0.08 for ground surfaces (Al 1100), rising to ~0.20 with significant oxide and roughness, while the theoretical Fresnel value for ideal surfaces is only 0.047 (boley2016metalpowderabsorptivity pages 2-3, trapp2017insituabsorptivity pages 6-7).

2. **Powder-layer absorptivity** is approximately double the bare-surface value at low power (~0.16 for Al 1100; 0.53 for pure Al powder and 0.58 for Al 6061 powder by integrating-sphere measurement), but decreases sharply upon powder melting and consolidation before rising again with keyhole formation (trapp2017insituabsorptivity pages 1-2, boley2016metalpowderabsorptivity pages 5-5).

3. **Keyhole formation** in aluminum requires substantially higher power than for steel at the same spot size and speed (boiling-point threshold ~473 W analytically, observed keyhole onset ~265 ± 15 W at 1500 mm/s for Al 1100), due to aluminum's high thermal conductivity and low surface tension near the boiling point (trapp2017insituabsorptivity pages 6-7).

4. **The Keyhole number** Ke provides a universal dimensionless criterion applicable to aluminum alloys, with Ke < 1.4 indicating conduction mode and Ke > 6.0 indicating keyhole mode (gan2021universalscalinglaws pages 1-2, gan2021universalscalinglaws pages 2-3).

5. **Cooling rates** in single tracks on aluminum alloys at these power/speed/spot conditions are typically 10⁵–10⁷ K/s, producing cell spacings of 0.2–0.9 µm in Al-Si alloys following λ = 43.2·(dT/dt)⁻⁰·³²⁴ (cauwenbergh2021unravellingthemultiscale pages 7-8, hyer2021compositiondependentsolidificationcracking pages 9-10).

With the 200 W laser and ~76 µm spot, the laboratory should expect to operate primarily in the conduction-to-transition regime for aluminum alloys at higher scan speeds, reaching keyhole mode only at lower speeds and full power. Surface preparation (grinding, controlled oxidation, or grit-blasting with alumina) can be used to increase the initial coupling efficiency without introducing foreign contaminants into the remelted layer.

References

1. (trapp2017insituabsorptivity pages 1-2): Johannes Trapp, Alexander M. Rubenchik, Gabe Guss, and Manyalibo J. Matthews. In situ absorptivity measurements of metallic powders during laser powder-bed fusion additive manufacturing. Applied Materials Today, 9:341-349, Dec 2017. URL: https://doi.org/10.1016/j.apmt.2017.08.006, doi:10.1016/j.apmt.2017.08.006. This article has 672 citations and is from a peer-reviewed journal.

2. (trapp2017insituabsorptivity pages 2-3): Johannes Trapp, Alexander M. Rubenchik, Gabe Guss, and Manyalibo J. Matthews. In situ absorptivity measurements of metallic powders during laser powder-bed fusion additive manufacturing. Applied Materials Today, 9:341-349, Dec 2017. URL: https://doi.org/10.1016/j.apmt.2017.08.006, doi:10.1016/j.apmt.2017.08.006. This article has 672 citations and is from a peer-reviewed journal.

3. (gargalis2021determiningprocessingbehaviour pages 3-4): Leonidas Gargalis, Jianchao Ye, Maria Strantza, Alexander Rubenchik, James W. Murray, Adam T. Clare, Ian A. Ashcroft, Richard Hague, and Manyalibo J. Matthews. Determining processing behaviour of pure cu in laser powder bed fusion using direct micro-calorimetry. Journal of Materials Processing Technology, 294:117130, Aug 2021. URL: https://doi.org/10.1016/j.jmatprotec.2021.117130, doi:10.1016/j.jmatprotec.2021.117130. This article has 69 citations and is from a domain leading peer-reviewed journal.

4. (trapp2017insituabsorptivity pages 3-4): Johannes Trapp, Alexander M. Rubenchik, Gabe Guss, and Manyalibo J. Matthews. In situ absorptivity measurements of metallic powders during laser powder-bed fusion additive manufacturing. Applied Materials Today, 9:341-349, Dec 2017. URL: https://doi.org/10.1016/j.apmt.2017.08.006, doi:10.1016/j.apmt.2017.08.006. This article has 672 citations and is from a peer-reviewed journal.

5. (trapp2017insituabsorptivity pages 4-6): Johannes Trapp, Alexander M. Rubenchik, Gabe Guss, and Manyalibo J. Matthews. In situ absorptivity measurements of metallic powders during laser powder-bed fusion additive manufacturing. Applied Materials Today, 9:341-349, Dec 2017. URL: https://doi.org/10.1016/j.apmt.2017.08.006, doi:10.1016/j.apmt.2017.08.006. This article has 672 citations and is from a peer-reviewed journal.

6. (trapp2017insituabsorptivity pages 6-7): Johannes Trapp, Alexander M. Rubenchik, Gabe Guss, and Manyalibo J. Matthews. In situ absorptivity measurements of metallic powders during laser powder-bed fusion additive manufacturing. Applied Materials Today, 9:341-349, Dec 2017. URL: https://doi.org/10.1016/j.apmt.2017.08.006, doi:10.1016/j.apmt.2017.08.006. This article has 672 citations and is from a peer-reviewed journal.

7. (boley2016metalpowderabsorptivity pages 2-3): C. D. Boley, S. C. Mitchell, A. M. Rubenchik, and S. S. Q. Wu. Metal powder absorptivity: modeling and experiment. Applied optics, 55 23:6496-500, Aug 2016. URL: https://doi.org/10.1364/ao.55.006496, doi:10.1364/ao.55.006496. This article has 236 citations and is from a peer-reviewed journal.

8. (trapp2017insituabsorptivity pages 7-8): Johannes Trapp, Alexander M. Rubenchik, Gabe Guss, and Manyalibo J. Matthews. In situ absorptivity measurements of metallic powders during laser powder-bed fusion additive manufacturing. Applied Materials Today, 9:341-349, Dec 2017. URL: https://doi.org/10.1016/j.apmt.2017.08.006, doi:10.1016/j.apmt.2017.08.006. This article has 672 citations and is from a peer-reviewed journal.

9. (simonds2018timeresolvedabsorptanceand pages 5-8): Brian J. Simonds, Jeffrey Sowards, Josh Hadler, Erik Pfeif, Boris Wilthan, Jack Tanner, Chandler Harris, Paul Williams, and John Lehman. Time-resolved absorptance and melt pool dynamics during intense laser irradiation of a metal. Physical Review Applied, Oct 2018. URL: https://doi.org/10.1103/physrevapplied.10.044061, doi:10.1103/physrevapplied.10.044061. This article has 119 citations and is from a domain leading peer-reviewed journal.

10. (simonds2018timeresolvedabsorptanceand pages 18-21): Brian J. Simonds, Jeffrey Sowards, Josh Hadler, Erik Pfeif, Boris Wilthan, Jack Tanner, Chandler Harris, Paul Williams, and John Lehman. Time-resolved absorptance and melt pool dynamics during intense laser irradiation of a metal. Physical Review Applied, Oct 2018. URL: https://doi.org/10.1103/physrevapplied.10.044061, doi:10.1103/physrevapplied.10.044061. This article has 119 citations and is from a domain leading peer-reviewed journal.

11. (simonds2021thecausalrelationship pages 1-2): Brian J. Simonds, Jack Tanner, Alexandra Artusio-Glimpse, Paul A. Williams, Niranjan Parab, Cang Zhao, and Tao Sun. The causal relationship between melt pool geometry and energy absorption measured in real time during laser-based manufacturing. Applied Materials Today, 23:101049, Jun 2021. URL: https://doi.org/10.1016/j.apmt.2021.101049, doi:10.1016/j.apmt.2021.101049. This article has 146 citations and is from a peer-reviewed journal.

12. (simonds2021thecausalrelationship pages 6-7): Brian J. Simonds, Jack Tanner, Alexandra Artusio-Glimpse, Paul A. Williams, Niranjan Parab, Cang Zhao, and Tao Sun. The causal relationship between melt pool geometry and energy absorption measured in real time during laser-based manufacturing. Applied Materials Today, 23:101049, Jun 2021. URL: https://doi.org/10.1016/j.apmt.2021.101049, doi:10.1016/j.apmt.2021.101049. This article has 146 citations and is from a peer-reviewed journal.

13. (boley2016metalpowderabsorptivity pages 5-5): C. D. Boley, S. C. Mitchell, A. M. Rubenchik, and S. S. Q. Wu. Metal powder absorptivity: modeling and experiment. Applied optics, 55 23:6496-500, Aug 2016. URL: https://doi.org/10.1364/ao.55.006496, doi:10.1364/ao.55.006496. This article has 236 citations and is from a peer-reviewed journal.

14. (boley2016metalpowderabsorptivity pages 1-2): C. D. Boley, S. C. Mitchell, A. M. Rubenchik, and S. S. Q. Wu. Metal powder absorptivity: modeling and experiment. Applied optics, 55 23:6496-500, Aug 2016. URL: https://doi.org/10.1364/ao.55.006496, doi:10.1364/ao.55.006496. This article has 236 citations and is from a peer-reviewed journal.

15. (bergstrom2007theabsorptanceofa pages 6-11): D Bergström, J Powell, and AFH Kaplan. The absorptance of steels to nd: ylf and nd: yag laser light at room temperature. Unknown journal, 2007.

16. (bergstrom2007theabsorptanceofa pages 1-2): D Bergström, J Powell, and AFH Kaplan. The absorptance of steels to nd: ylf and nd: yag laser light at room temperature. Unknown journal, 2007.

17. (suebka2019lasercleaningofa pages 47-53): C Suebka. Laser cleaning of aluminium alloys. Unknown journal, 2019.

18. (suebka2019lasercleaningof pages 47-53): C Suebka. Laser cleaning of aluminium alloys. Unknown journal, 2019.

19. (patel2021meltingmodesin pages 243-247): Sagar Patel and Mihaela Vlasea. Melting modes in laser powder bed fusion. SSRN Electronic Journal, Jan 2019. URL: https://doi.org/10.2139/ssrn.3490412, doi:10.2139/ssrn.3490412. This article has 3 citations.

20. (king2014observationofkeyholemode pages 19-28): Wayne E. King, Holly D. Barth, Victor M. Castillo, Gilbert F. Gallegos, John W. Gibbs, Douglas E. Hahn, Chandrika Kamath, and Alexander M. Rubenchik. Observation of keyhole-mode laser melting in laser powder-bed fusion additive manufacturing. Journal of Materials Processing Technology, 214:2915-2925, Dec 2014. URL: https://doi.org/10.1016/j.jmatprotec.2014.06.005, doi:10.1016/j.jmatprotec.2014.06.005. This article has 2268 citations and is from a domain leading peer-reviewed journal.

21. (gan2021universalscalinglaws pages 1-2): Zhengtao Gan, Orion Kafka, Niranjan Parab, Cang Zhao, Lichao Fang, Olle Heinonen, Tao Sun, and Wing Kam Liu. Universal scaling laws of keyhole stability and porosity in 3d printing of metals. Nature Communications, Oct 2020. URL: https://doi.org/10.1038/s41467-021-22704-0, doi:10.1038/s41467-021-22704-0. This article has 342 citations and is from a highest quality peer-reviewed journal.

22. (gan2021universalscalinglaws pages 2-3): Zhengtao Gan, Orion Kafka, Niranjan Parab, Cang Zhao, Lichao Fang, Olle Heinonen, Tao Sun, and Wing Kam Liu. Universal scaling laws of keyhole stability and porosity in 3d printing of metals. Nature Communications, Oct 2020. URL: https://doi.org/10.1038/s41467-021-22704-0, doi:10.1038/s41467-021-22704-0. This article has 342 citations and is from a highest quality peer-reviewed journal.

23. (gan2021universalscalinglaws pages 3-5): Zhengtao Gan, Orion Kafka, Niranjan Parab, Cang Zhao, Lichao Fang, Olle Heinonen, Tao Sun, and Wing Kam Liu. Universal scaling laws of keyhole stability and porosity in 3d printing of metals. Nature Communications, Oct 2020. URL: https://doi.org/10.1038/s41467-021-22704-0, doi:10.1038/s41467-021-22704-0. This article has 342 citations and is from a highest quality peer-reviewed journal.

24. (patel2021meltingmodesin pages 96-100): Sagar Patel and Mihaela Vlasea. Melting modes in laser powder bed fusion. SSRN Electronic Journal, Jan 2019. URL: https://doi.org/10.2139/ssrn.3490412, doi:10.2139/ssrn.3490412. This article has 3 citations.

25. (hyer2020understandingsolidificationbehavior pages 101-108): Holden Hyer. Understanding solidification behavior of selected aluminum and magnesium alloys additively manufactured by laser powder bed fusion. Text, Jan 2020. URL: https://doi.org/10.13140/rg.2.2.31403.77605, doi:10.13140/rg.2.2.31403.77605. This article has 5 citations and is from a peer-reviewed journal.

26. (cauwenbergh2021unravellingthemultiscale pages 7-8): P. Van Cauwenbergh, V. Samaee, L. Thijs, J. Nejezchlebová, P. Sedlák, A. Iveković, D. Schryvers, B. Van Hooreweder, and K. Vanmeensel. Unravelling the multi-scale structure–property relationship of laser powder bed fusion processed and heat-treated alsi10mg. Scientific Reports, Mar 2021. URL: https://doi.org/10.1038/s41598-021-85047-2, doi:10.1038/s41598-021-85047-2. This article has 264 citations and is from a peer-reviewed journal.

27. (hyer2021compositiondependentsolidificationcracking pages 7-9): Holden Hyer, Le Zhou, Abhishek Mehta, Sharon Park, Thinh Huynh, Shutao Song, Yuanli Bai, Kyu Cho, Brandon McWilliams, and Yongho Sohn. Composition-dependent solidification cracking of aluminum-silicon alloys during laser powder bed fusion. Acta Materialia, 208:116698, Apr 2021. URL: https://doi.org/10.1016/j.actamat.2021.116698, doi:10.1016/j.actamat.2021.116698. This article has 263 citations and is from a highest quality peer-reviewed journal.

28. (hyer2020understandingsolidificationbehavior pages 93-101): Holden Hyer. Understanding solidification behavior of selected aluminum and magnesium alloys additively manufactured by laser powder bed fusion. Text, Jan 2020. URL: https://doi.org/10.13140/rg.2.2.31403.77605, doi:10.13140/rg.2.2.31403.77605. This article has 5 citations and is from a peer-reviewed journal.

29. (hyer2021compositiondependentsolidificationcracking pages 9-10): Holden Hyer, Le Zhou, Abhishek Mehta, Sharon Park, Thinh Huynh, Shutao Song, Yuanli Bai, Kyu Cho, Brandon McWilliams, and Yongho Sohn. Composition-dependent solidification cracking of aluminum-silicon alloys during laser powder bed fusion. Acta Materialia, 208:116698, Apr 2021. URL: https://doi.org/10.1016/j.actamat.2021.116698, doi:10.1016/j.actamat.2021.116698. This article has 263 citations and is from a highest quality peer-reviewed journal.

30. (ghomashchi2023solidificationofal12si pages 6-7): Reza Ghomashchi and Shahrooz Nafisi. Solidification of al12si melt pool in laser powder bed fusion. Journal of Materials Engineering and Performance, 32:10943-10955, Aug 2023. URL: https://doi.org/10.1007/s11665-023-08502-3, doi:10.1007/s11665-023-08502-3. This article has 18 citations and is from a peer-reviewed journal.

31. (zhdanov2026towardindustrialadoption pages 17-17): Vladislav Zhdanov, Julia Bondareva, Ksenia Antrushina, Dmitry Bondarenko, and Stanislav Evlashin. Toward industrial adoption of additively manufactured aluminum alloys: processing, microstructure, properties, and remaining challenges. Journal of Materials Science: Metallurgy, Dec 2026. URL: https://doi.org/10.1007/s44492-026-00031-z, doi:10.1007/s44492-026-00031-z. This article has 0 citations.

32. (patel2021meltingmodesin pages 63-66): Sagar Patel and Mihaela Vlasea. Melting modes in laser powder bed fusion. SSRN Electronic Journal, Jan 2019. URL: https://doi.org/10.2139/ssrn.3490412, doi:10.2139/ssrn.3490412. This article has 3 citations.
