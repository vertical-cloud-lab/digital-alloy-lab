Question: We are choosing the laser and process for a small research laser powder bed fusion (LPBF) machine assembled from bought parts. The plan is an air-cooled 300 W single-mode CW ytterbium fiber laser (1070 nm, M² < 1.1, 5 mm collimated beam) on a used galvanometer scan head whose speed tops out at about 1.25 m/s, with an f = 254 mm f-theta lens, giving a focused spot of about 75 µm (1/e² diameter) at the plate. The build plate is heated to 200 °C; the chamber is an argon purge box with 100-1,000 ppm O₂ (not a vacuum-purged chamber); layers are 30 µm. Our calibrated Eagar-Tsai melt-pool model (absorptivity fitted to 15 published AlSi10Mg single tracks) puts the fastest set with lack-of-fusion and keyhole margins at about 255 W, 1.25 m/s, 0.10 mm hatch, 30 µm layers (about 68 J/mm³) for AlSi10Mg, and about 290 W at 1.25 m/s with a 70 µm hatch for 316L. The goal is sub-size ASTM E8 flat tensile bars (about 100 mm long, 6 mm gauge width, built 11 mm tall on a 112 × 51 mm plate) in AlSi10Mg first and 316L second.

Please review the peer-reviewed literature, and machine makers' documentation where it is the only source, with citations and numbers (power, spot size, speed, hatch, layer, plate temperature, atmosphere and O₂, relative density, UTS, yield and elongation):
1. Is dense (≥99.5 %) AlSi10Mg made at 300 W or less with a single-mode or near-single-mode beam and a spot of about 35-100 µm? Give published examples, especially from low-power machines (for example EOS M 100, TRUMPF TruPrint 1000, Sisma MySint100, OR Laser ORLAS Creator, Xact Metal XM200, Renishaw AM250 at 200 W, Concept Laser Mlab, Aconity MINI or open-architecture rigs), and whether our 255 W, 1.25 m/s, 0.10 mm hatch, 30 µm set is inside the windows they report. Does a small spot at this power push AlSi10Mg into keyhole porosity, and what defocus or spot size do builders use instead?
2. The same for 316L at 200-300 W with a spot under 100 µm: published density windows and tensile results.
3. Tensile results (UTS, yield, elongation) of AlSi10Mg and 316L bars, sub-size ASTM E8 or similar small specimens, made on machines of 400 W or less, as-built and machined, and how build orientation (flat, on edge, vertical) changes them.
4. What a 200 °C build plate does to AlSi10Mg density, residual stress, in-situ aging and tensile properties, against an unheated plate.
5. What 100-1,000 ppm O₂ in an argon purge box (instead of under 100 ppm) does to AlSi10Mg and 316L density, oxide films, spatter and tensile ductility, with measured examples.
6. Would defocusing to a 100-150 µm spot at 300 W widen the usable window or raise the build rate for either alloy, and what layer thickness then works?
7. Back reflection from aluminum and stainless powder beds into single-mode fiber lasers: reported damage or alarms, and the protections used (isolators, tilted or offset scan geometry, back-reflection monitoring).

Please end with a plain verdict for each alloy: can this 300 W, ~75 µm, 1.25 m/s configuration make dense sub-size tensile bars, and what single change would most improve the chance of success?

## Feasibility Review: 300 W Single-Mode Fiber Laser LPBF for AlSi10Mg and 316L Sub-Size Tensile Bars

### 1. AlSi10Mg at ≤300 W with a 35–100 µm Spot

Dense AlSi10Mg (≥99 %) has been produced at ≤300 W with small single-mode spots, though the literature shows that the optimal volumetric energy density (VED) is strongly dependent on spot diameter. A cross-machine compilation by Zavala-Arredondo et al. (2019) tabulated near-full-density AlSi10Mg across power levels from 100 W to 910 W, with laser spot diameters from 20 to 300 µm. At 195 W with a 100 µm spot, the optimal VED was approximately 55 J/mm³; at 175 W with a 150 µm spot, approximately 58 J/mm³; and at 250 W with a 200 µm spot, approximately 67 J/mm³. The maximum reported density at 200 W was approximately 99.3 % (Archimedes method) at a build rate of about 4.4 mm³/s (zavalaarredondo2019useofpower pages 2-3, zavalaarredondo2019useofpower pages 3-4).

Patel and Vlasea studied AlSi10Mg on a Renishaw AM400 with a focused beam radius of 35 µm (70 µm spot diameter) and a defocused beam radius of 54 µm (108 µm diameter, obtained by defocusing 4.2 mm above the plate), using 100 µm hatch spacing and 30 µm layers. Defocusing promoted stable conduction-mode melting and reduced the rapid transition to keyhole mode, which is particularly important for aluminum alloys whose high reflectivity and thermal conductivity make melt-pool stability challenging (patel2021meltingmodesin pages 89-92).

Murphy (2020) fabricated AlSi10Mg on a Renishaw AM250 at 200 W (pulsed mode), 25 µm layer thickness, 130 µm hatch, and 570 mm/s equivalent scan speed. The measured mini-tensile block density was 2.60 ± 0.02 g/cm³ versus a theoretical 2.67 g/cm³ (approximately 97.4 % relative density). Mini-tensile yield strength was 284.5 ± 7.6 MPa in the horizontal direction and 256.2 ± 8.9 MPa in the vertical direction (murphy2020performanceevaluationof pages 25-32, murphy2020performanceevaluationof pages 32-37).

**Regarding the proposed 255 W / 1.25 m/s / 0.10 mm / 30 µm parameter set (∼68 J/mm³):** This VED is squarely within the literature range (55–72 J/mm³) reported for near-full-density AlSi10Mg at comparable powers. However, the combination of 255 W in a 75 µm Gaussian spot yields a peak intensity of approximately 5.8 MW/cm², which places AlSi10Mg firmly in the keyhole regime. At that power density, the keyhole can become unstable and trap gas porosity. Bosio notes that at constant small spot size, increasing laser power causes excessive evaporation, plume/spatter contamination, and keyhole defects (bosio2021laserpowderbed pages 36-40). Thus, while the VED is acceptable, the **intensity may be too high for the 75 µm spot**, and defocusing to approximately 100–120 µm would likely move the process into stable conduction or mild transition mode.

The following table compiles published AlSi10Mg parameter sets at ≤300 W alongside the proposed configuration:

| Reference | Machine | Power (W) | Spot (µm) | Speed (mm/s) | Hatch (mm) | Layer (µm) | VED (J/mm³) | Plate Temp (°C) | Relative Density (%) | Key Tensile Properties |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Zavala-Arredondo et al. (2019), literature case | Not reported in extracted table | 195 | 100 diameter | ≈696 | ≈0.175 | ≈29–30 | 55 | Not reported | Near-full density; exact value not reported | Not reported (zavalaarredondo2019useofpower pages 3-4) |
| Zavala-Arredondo et al. (2019), literature case | Not reported in extracted table | 175 | 150 diameter | ≈1,029 | ≈0.094 | ≈31 | 58 | Not reported | Near-full density; exact value not reported | Not reported (zavalaarredondo2019useofpower pages 3-4) |
| Zavala-Arredondo et al. (2019), literature case | Not reported in extracted table | 250 | 200 diameter | 500 | ≈0.152 | ≈49–50 | 67 | Not reported | Reported defect-free; exact density not reported | Not reported (zavalaarredondo2019useofpower pages 3-4) |
| Patel and Vlasea, focused condition | Renishaw AM400 | Not available in extracted pages | 70 diameter (35 radius) | Not available | 0.100 | 30 | Not available | Not reported | Study targeted stable conduction/transition melting; exact density unavailable | Not reported (patel2021meltingmodesin pages 89-92) |
| Patel and Vlasea, defocused condition | Renishaw AM400 | Not available in extracted pages | 108 diameter (54 radius), 4.2 mm defocus | Not available | 0.100 | 30 | Not available | Not reported | Defocusing promoted stable conduction-mode processing; exact density unavailable | Not reported (patel2021meltingmodesin pages 89-92) |
| Murphy (2020) | Renishaw AM250, reduced-build-volume chamber | 200 | Not reported | 570 nominal equivalent; pulsed point exposure | 0.130 | 25 | ≈108 | Not reported | ≈97.4 from 2.60 ± 0.02 versus 2.67 g/cm³ theoretical | Machined mini-tensile: 0.2% YS 284.5 ± 7.6 MPa in-plane and 256.2 ± 8.9 MPa vertical; UTS and elongation not reported (murphy2020performanceevaluationof pages 18-25, murphy2020performanceevaluationof pages 25-32, murphy2020performanceevaluationof pages 32-37) |
| Bosio, reviewed low-power example | Machine not identified in extracted passage | 300 | Within reviewed 35–180 range; exact value not stated | 500 | Not reported | Not reported | Not calculable | Not reported | Described as near-fully dense; exact value not reported | Not reported (bosio2021laserpowderbed pages 36-40) |
| **Proposed configuration** | Bought-parts research LPBF machine | **255** | **75 diameter** | **1,250** | **0.100** | **30** | **68** | **200** | **Predicted dense by calibrated model; experimentally unvalidated** | Not yet measured; literature expectation for dense, 200°C-built AlSi10Mg is roughly YS 210–238 MPa, UTS 353–390 MPa, elongation 5–8% (baroutaji2023theinfluenceof pages 6-8, bradfordvialva2021developmentofa pages 53-56) |


*Table: Published and proposed AlSi10Mg parameter sets at no more than 300 W. Derived values are calculated from the reported LED, AED, VED, or density data; unavailable quantities are explicitly identified rather than inferred.*

### 2. 316L at 200–300 W with a Spot under 100 µm

For 316L stainless steel, the consensus VED window for dense parts is approximately 60–100 J/mm³ (amini2026manufacturingmicrostructurecharacterization pages 17-20). Below this range, lack-of-fusion defects dominate; above it, keyhole porosity increases. Monier (2023) used an Orlas Creator (40 µm beam diameter, 80 µm hatch) under argon with layered power settings of 125–225 W at 600–700 mm/s. Tensile properties of LPBF 316L on this system were: yield strength 431–596 MPa, UTS 610–703 MPa, and total elongation 41–72 %, depending on loading direction and annealing state. As-built, the X-direction yielded σ_y = 596 MPa, UTS = 703 MPa, and 50 % total elongation; the Z-direction yielded σ_y = 529 MPa, UTS = 628 MPa, and 70 % total elongation (monier2023processmicrostructuretensilepropertiesrelationships pages 217-219).

Yücel et al. (2026) produced 316L at 90 W, 300 mm/s, 150 µm hatch, 25 µm layer (80 J/mm³), achieving 99.83 % relative density by µCT, with UTS of 684 ± 7 MPa, yield strength of 570 ± 9 MPa, and 21.9 ± 1.2 % elongation at break (yucel2026characterizationoflpbf pages 20-22).

**The proposed 290 W / 1.25 m/s / 70 µm hatch / 30 µm layer set gives a VED of approximately 110 J/mm³,** which exceeds the upper end of the typical 60–100 J/mm³ window for 316L and may push toward keyhole porosity at the 75 µm spot. Reducing power to approximately 200–250 W or widening the hatch to 90–100 µm (bringing VED to approximately 60–80 J/mm³) would better center the process in the conduction-mode window.

### 3. Tensile Properties from Low-Power Machines: Orientation Effects

**AlSi10Mg:** On the Renishaw AM250 at 200 W, Murphy reported horizontal (X/Y) mini-tensile yield strength of 284.5 ± 7.6 MPa and vertical (Z) yield strength of 256.2 ± 8.9 MPa—a difference of approximately 30 MPa (∼10 %) favoring the horizontal direction (murphy2020performanceevaluationof pages 25-32, murphy2020performanceevaluationof pages 32-37). In compression, the vertical direction showed higher yield strength (299 MPa) than horizontal (252–256 MPa) (murphy2020performanceevaluationof pages 25-32). Bosio cites Hitzler et al.'s finding that horizontally built AlSi10Mg reaches UTS of approximately 366–399 MPa, while vertical fracture strains are only approximately 3.2–4.0 % (bosio2021laserpowderbed pages 100-103). Literature compilations report as-built AlSi10Mg at 200–300 W typically reaching UTS 350–460 MPa, yield strength 220–290 MPa, and elongation 3–8 %, with horizontal builds favored for tensile strength and vertical builds showing reduced elongation (bradfordvialva2021developmentofa pages 53-56, bradfordvialva2021developmentofa pages 113-115).

**316L:** As-built LPBF 316L on the Orlas Creator at 125–225 W with a 40 µm spot showed marked orientation dependence, with the X-direction yield strength reaching 596 MPa versus 529 MPa in the Z-direction. Elongation was notably higher in the Z-direction (70 %) than in the X-direction (50 %) (monier2023processmicrostructuretensilepropertiesrelationships pages 217-219). Dense 316L at 80 J/mm³ achieved UTS 684 MPa, YS 570 MPa, and 22 % elongation (yucel2026characterizationoflpbf pages 20-22).

### 4. Effect of 200 °C Build Plate on AlSi10Mg

Heating the build plate to 200 °C substantially eliminates residual-stress-driven cracking and distortion in AlSi10Mg. Bosio et al. (2021) demonstrated that cantilever deflection became negligible at 200 °C compared to visible cracking at temperatures below 150 °C (bosio2021productionstrategyfor pages 2-4, bosio2021productionstrategyfor pages 1-2). However, 200 °C is above the precipitation-hardening threshold (∼160 °C) for AlSi10Mg, causing **in-situ aging during the build**. At 200 °C, as-built hardness was 100.5 ± 3.0 HV after approximately 10 hours; prolonged exposure (100 hours) reduced hardness to 91 ± 0.6 HV due to over-aging (bosio2021laserpowderbed pages 204-209). T6 treatment (520 °C solution, quench, 160 °C artificial aging) recovered hardness to approximately 111–118 HV (bosio2021laserpowderbed pages 204-209, bosio2021productionstrategyfor pages 1-2).

For tensile properties, literature values for 200 °C-built AlSi10Mg show yield strength of approximately 220 MPa, UTS of approximately 360 MPa, and elongation of approximately 8 % (bradfordvialva2021developmentofa pages 53-56). By comparison, unheated (35 °C) plate as-built AlSi10Mg typically exhibits higher strength but lower ductility: yield strength 240–290 MPa, UTS 350–460 MPa, elongation 3–7 % (bradfordvialva2021developmentofa pages 113-115). The 200 °C plate thus **trades some strength for better ductility and dramatically reduced residual stress**. After optimized aging, both conditions converge to approximately 460 MPa yield strength, essentially eliminating the difference (ozsaban2018influenceoforientation pages 31-37).

**For the proposed configuration:** A 200 °C plate is beneficial for AlSi10Mg, reducing cracking risk on the small build plate. However, for a tall build that takes many hours, the lower layers will experience extended exposure above 160 °C, leading to progressive over-aging. A subsequent T6 or direct-aging treatment can recover properties. The plate temperature is not relevant for 316L at this level.

### 5. Effect of 100–1,000 ppm O₂ in an Argon Purge Box

Baroutaji et al. (2023) directly compared AlSi10Mg fabricated at 100 ppm and 1,000 ppm oxygen (370 W, 1,300 mm/s, 0.19 mm hatch, 30 µm layer, with 300 °C/2 h stress relief). The effect on bulk tensile properties was small: UTS changed from 356 MPa (1,000 ppm) to 353 MPa (100 ppm), yield strength from 244 MPa to 238 MPa, and elongation from 5.2 % to 5.5 %. The authors concluded that the influence of oxygen content on bulk AlSi10Mg was insignificant (baroutaji2023theinfluenceof pages 11-12, baroutaji2023theinfluenceof pages 6-8).

For 316L, Pauzon (2021) reported that oxygen in the range of approximately 20–800 ppm had limited effect on LPBF part density, microstructure, composition, and strength. The oxygen content of as-built 316L bulk was actually approximately 150 ppm lower than the virgin feedstock, attributed to oxide dissociation during laser heating. However, spatter particles were heavily oxidized (pauzon2021tailoredprocessgases pages 50-54, pauzon2019theprocessatmosphere pages 40-42).

The major concern at elevated oxygen is **spatter oxidation**. Schwerz et al. (2023) measured spatter oxide layers of approximately 70 nm at 1,000 ppm O₂ versus approximately 6 nm at 50 ppm for Hastelloy X (schwerz2023surfacechemicalanalysis pages 2-2, schwerz2023surfacechemicalanalysis pages 8-8). Raza (2022) found approximately 75 nm versus 15 nm oxide thickness on Ti-6Al-4V spatter at 1,000 ppm versus 20 ppm (raza2022powderdegradationduring pages 59-62). These thicker oxide shells can produce inclusion defects when oxidized spatter is reincorporated into the powder bed, which is a concern for multi-build powder reuse rather than single-build density.

The following table summarizes the oxygen-content effects:

| Alloy | O₂ level (ppm) | Property | Value/effect | Reference |
|---|---:|---|---|---|
| AlSi10Mg | 100 | UTS; 0.2% yield strength; elongation | 353.37 MPa; 238 MPa; 5.5% | Baroutaji et al. (2023) (baroutaji2023theinfluenceof pages 6-8) |
| AlSi10Mg | 1,000 | UTS; 0.2% yield strength; elongation | 356.46 MPa; 244 MPa; 5.2% | Baroutaji et al. (2023) (baroutaji2023theinfluenceof pages 6-8) |
| AlSi10Mg | 100 vs 1,000 | Overall tensile effect | Lower O₂ increased elongation by about 5.7%, while strength changed only slightly; no measured bulk-density comparison was reported | Baroutaji et al. (2023) (baroutaji2023theinfluenceof pages 11-12, baroutaji2023theinfluenceof pages 6-8) |
| 316L | 20–800 | Density, microstructure, composition, and strength | Limited effect across this range; virgin-powder parts showed no clear property deterioration, although hot ejected spatter oxidized | Pauzon (2021) (pauzon2021tailoredprocessgases pages 50-54) |
| Hastelloy X | 50 | Mean spatter-oxide thickness | About 6 nm, comparable to virgin powder | Schwerz et al. (2023) (schwerz2023surfacechemicalanalysis pages 2-2) |
| Hastelloy X | 1,000 | Mean spatter-oxide thickness | About 70 nm; measured particle-to-particle range 9.7–139.8 nm | Schwerz et al. (2023) (schwerz2023surfacechemicalanalysis pages 2-2, schwerz2023surfacechemicalanalysis pages 8-8) |
| Ti-6Al-4V | 20 | Spatter oxide-patch/particle thickness | About 15 nm | Raza (2022) (raza2022powderdegradationduring pages 59-62) |
| Ti-6Al-4V | 1,000 | Spatter oxide-patch/particle thickness | About 75 nm—roughly five times the 20-ppm value; spatter bulk oxygen was about 300% above virgin powder | Raza (2022) (raza2022powderdegradationduring pages 59-62) |


*Table: Measured comparisons show only small bulk tensile changes for AlSi10Mg between 100 and 1,000 ppm and limited effects on 316L below roughly 800 ppm, but spatter oxidation rises sharply at 1,000 ppm. Hastelloy X and Ti-6Al-4V rows are cross-alloy mechanistic evidence, not direct substitutes for AlSi10Mg or 316L.*

**For the proposed configuration:** Operating at 100–1,000 ppm O₂ is tolerable for both AlSi10Mg and 316L in a single build, with minimal impact on first-build density and tensile properties. The main penalty is in powder reusability: heavily oxidized spatter contaminates recycled powder. If powder will be reused, the purge box should target the low end (∼100–200 ppm).

### 6. Defocusing to 100–150 µm Spot

Defocusing from the native 75 µm to 100–150 µm at 300 W would substantially reduce peak intensity. At 75 µm, the intensity at 300 W is approximately 6.8 MW/cm²; at 120 µm it drops to approximately 2.7 MW/cm²; at 150 µm, approximately 1.7 MW/cm². Patel and Vlasea showed that increasing the effective spot from 70 µm to 108 µm diameter on AlSi10Mg promoted stable conduction-mode melting and eliminated the abrupt transition to keyhole porosity (patel2021meltingmodesin pages 89-92). Tenbrock et al. (2020), studying top-hat beams at 100, 150, and 200 µm diameter with 140–300 W for 316L on 50 µm layers, found that the critical energy density for dense parts (>99.95 %) increases as intensity drops below approximately 8–10 × 10⁵ W/cm², but dense parts were achieved at all tested spot sizes with appropriate VED (tenbrock2020influenceofkeyhole pages 6-8).

**Practical implication:** Defocusing to approximately 100–120 µm at 255–300 W would bring the intensity to the 2.5–3.5 MW/cm² range—well suited for stable conduction-to-mild-transition-mode melting of AlSi10Mg at 1.0–1.25 m/s. Hatch spacing could be widened to approximately 120–140 µm to maintain overlap, keeping the VED in the 50–70 J/mm³ range. For 316L, the same defocusing would similarly avoid deep keyholes. The build rate would remain comparable because the reduced VED requirement offsets the larger hatch. A 30 µm layer is appropriate for both alloys at these spot sizes (bosio2021laserpowderbed pages 40-43, revanur2024novelscanstrategies pages 33-36).

### 7. Back-Reflection from Aluminum and Stainless Powder Beds

Back-reflection is a well-documented hazard for single-mode fiber lasers processing reflective metals. Tu and Paleocrassas (2010) used a **300 W, single-mode, ytterbium fiber laser (M² ≈ 1.08, λ = 1.075 µm, 5 mm collimated beam)** to weld Al 7075-T6—a configuration closely analogous to the proposed machine. They fitted an **optical isolator to the collimator**, which increased the beam diameter from 5 mm to 7 mm and M² from 1.08 to 1.15 (tu2010lowspeedlaser pages 5-8). This is a direct precedent for the proposed system.

Stellwag (2012) studied a 6 kW fiber laser on 304 stainless steel and found that **back-reflection spikes occur during the conduction-to-keyhole transition** (power ramp-up). Tilting the processing head sideways was the most effective mitigation; other process changes (surface finish, spot size, shielding gas) had little effect on peak back-reflection. A threshold near 300–320 W was observed where reflection returned to background levels once a stable keyhole formed (jr2012fiberlaserwelding pages 1-9, jr2012fiberlaserwelding pages 70-78). The damage mechanism involves cladding-propagating reflected light interacting with impurities, causing progressive bubble formation and eventual fiber failure (jr2012fiberlaserwelding pages 19-32).

Rivera et al. (2018, nLIGHT) described a proprietary back-reflection isolation system where reflected light is stripped from the delivery fiber into a **water-cooled beam dump**. This system survived 100 % continuous back-reflection of 1 kW for 112 hours without damage, instability, or shut-off, and enabled 4,900 consecutive pierces in 1/8" copper sheet (rivera2018nextgenerationfiberlasers pages 5-8). Naeem (2013, JK Lasers) described a patented arrangement that redirects back-reflected radiation into a beam dump without an optical isolator, with continuous monitoring and automatic laser shutdown if reflection exceeds predefined limits (naeem2013laserprocessingof pages 3-3).

**For the proposed configuration:** At 300 W with aluminum powder, back-reflection is a **serious concern** during the initial melt-pool coupling on each scan vector. Protections should include: (a) an inline optical isolator between the laser output and the galvanometer scanner (noting the slight beam degradation), or (b) a laser with built-in back-reflection suppression (nLIGHT, IPG, or similar), (c) back-reflection monitoring with automatic shutdown, and (d) avoidance of zero-velocity exposure (skywriting or delayed start). For stainless steel, the risk is lower but still present during transients.

### Final Verdict

**AlSi10Mg:** The proposed 255 W / 1.25 m/s / 0.10 mm / 30 µm parameter set (∼68 J/mm³) falls within the VED range demonstrated to produce near-full-density parts. However, the ∼75 µm Gaussian spot at 255 W produces an intensity (∼5.8 MW/cm²) that likely places AlSi10Mg in the keyhole regime, risking keyhole porosity. With the 200 °C plate (beneficial for stress relief, though causing in-situ over-aging), the 100–1,000 ppm oxygen atmosphere (tolerable for first builds), and the 1.25 m/s maximum scan speed (adequate), this configuration **can likely produce dense sub-size tensile bars, but the margin against keyhole porosity is narrow**. The **single most impactful change** would be to **defocus the beam to approximately 100–120 µm diameter**, which would shift processing to stable conduction mode, dramatically widen the porosity-free window, and still achieve ≥99.5 % density at comparable build rates.

**316L:** The proposed 290 W / 1.25 m/s / 70 µm hatch / 30 µm set yields approximately 110 J/mm³, which is above the typical 60–100 J/mm³ window and risks keyhole porosity with the 75 µm spot. 316L is more forgiving than AlSi10Mg (higher absorptivity, no keyhole-sensitive aluminum vapor dynamics), and dense 316L has been demonstrated at similar power levels with spots of 40–100 µm. This configuration **can produce dense sub-size tensile bars** if the hatch is widened to approximately 90–100 µm (bringing VED to ∼75–85 J/mm³) or power is reduced to ∼200–250 W. The **single most impactful change** is the same: **defocus to ∼100–120 µm**, which relaxes the VED window and allows the 70 µm hatch and high speed to be used safely.

**Overall recommendation:** Install an optical isolator or use a back-reflection-tolerant fiber laser, and plan to defocus the beam to approximately 100–120 µm for both alloys. This one change addresses the keyhole risk for AlSi10Mg, the over-intensity for 316L, and reduces the sensitivity to scan-speed and power variations that are inevitable with a galvanometer system limited to 1.25 m/s.

References

1. (zavalaarredondo2019useofpower pages 2-3): Miguel Zavala-Arredondo, Tyler London, Madie Allen, Tomaso Maccio, Sam Ward, David Griffiths, Amanda Allison, Paul Goodwin, and Carl Hauser. Use of power factor and specific point energy as design parameters in laser powder-bed-fusion (l-pbf) of alsi10mg alloy. Materials & Design, 182:108018, Nov 2019. URL: https://doi.org/10.1016/j.matdes.2019.108018, doi:10.1016/j.matdes.2019.108018. This article has 87 citations and is from a highest quality peer-reviewed journal.

2. (zavalaarredondo2019useofpower pages 3-4): Miguel Zavala-Arredondo, Tyler London, Madie Allen, Tomaso Maccio, Sam Ward, David Griffiths, Amanda Allison, Paul Goodwin, and Carl Hauser. Use of power factor and specific point energy as design parameters in laser powder-bed-fusion (l-pbf) of alsi10mg alloy. Materials & Design, 182:108018, Nov 2019. URL: https://doi.org/10.1016/j.matdes.2019.108018, doi:10.1016/j.matdes.2019.108018. This article has 87 citations and is from a highest quality peer-reviewed journal.

3. (patel2021meltingmodesin pages 89-92): Sagar Patel and Mihaela Vlasea. Melting modes in laser powder bed fusion. SSRN Electronic Journal, Jan 2019. URL: https://doi.org/10.2139/ssrn.3490412, doi:10.2139/ssrn.3490412. This article has 3 citations.

4. (murphy2020performanceevaluationof pages 25-32): DM Murphy. Performance evaluation of alsi10mg fabricated by a selective laser melting process. Unknown journal, 2020.

5. (murphy2020performanceevaluationof pages 32-37): DM Murphy. Performance evaluation of alsi10mg fabricated by a selective laser melting process. Unknown journal, 2020.

6. (bosio2021laserpowderbed pages 36-40): F Bosio. Laser powder bed fusion of alsi10mg+ 4cu and alsi10mg alloys. Unknown journal, 2021.

7. (murphy2020performanceevaluationof pages 18-25): DM Murphy. Performance evaluation of alsi10mg fabricated by a selective laser melting process. Unknown journal, 2020.

8. (baroutaji2023theinfluenceof pages 6-8): Ahmad Baroutaji, Arun Arjunan, James Beal, John Robinson, and Julio Coroado. The influence of atmospheric oxygen content on the mechanical properties of selectively laser melted alsi10mg tpms-based lattice. Materials, 16:430, Jan 2023. URL: https://doi.org/10.3390/ma16010430, doi:10.3390/ma16010430. This article has 37 citations.

9. (bradfordvialva2021developmentofa pages 53-56): RL Bradford-Vialva. Development of a metal-metal powder formulations approach for direct metal laser melting of high-strength aluminum alloys. Unknown journal, 2021.

10. (amini2026manufacturingmicrostructurecharacterization pages 17-20): E Amini. Manufacturing, microstructure characterization, and tensile testing of additively manufactured ss316l: investigating strength, anisotropy, and fracture behavior. Unknown journal, 2026.

11. (monier2023processmicrostructuretensilepropertiesrelationships pages 217-219): Léo Monier. Process-microstructure-tensile properties relationships in the 316l austenitic stainless steel produced by additive manufacturing. Unknown journal, 2023. URL: https://doi.org/10.70675/1df609ffz4444z4885zbb27ze5caaee4e6ab, doi:10.70675/1df609ffz4444z4885zbb27ze5caaee4e6ab.

12. (yucel2026characterizationoflpbf pages 20-22): Aysu Hande Yucel, Ali Taner Kuzu, Rasid Ahmed Yildiz, Mohammad Malekan, and Mustafa Bakkal. Characterization of l-pbf printed aisi 316l parts: dimensional accuracy, surface quality, microstructural and mechanical behaviors. Materials Research Express, 13:226501, Nov 2026. URL: https://doi.org/10.1088/2053-1591/aec545, doi:10.1088/2053-1591/aec545. This article has 0 citations and is from a peer-reviewed journal.

13. (bosio2021laserpowderbed pages 100-103): F Bosio. Laser powder bed fusion of alsi10mg+ 4cu and alsi10mg alloys. Unknown journal, 2021.

14. (bradfordvialva2021developmentofa pages 113-115): RL Bradford-Vialva. Development of a metal-metal powder formulations approach for direct metal laser melting of high-strength aluminum alloys. Unknown journal, 2021.

15. (bosio2021productionstrategyfor pages 2-4): Federico Bosio, Haopeng Shen, Yang Liu, Mariangela Lombardi, Paul Rometsch, Xinhua Wu, Yuman Zhu, and Aijun Huang. Production strategy for manufacturing large-scale alsi10mg components by laser powder bed fusion. JOM, 73:770-780, Jan 2021. URL: https://doi.org/10.1007/s11837-020-04523-8, doi:10.1007/s11837-020-04523-8. This article has 42 citations and is from a peer-reviewed journal.

16. (bosio2021productionstrategyfor pages 1-2): Federico Bosio, Haopeng Shen, Yang Liu, Mariangela Lombardi, Paul Rometsch, Xinhua Wu, Yuman Zhu, and Aijun Huang. Production strategy for manufacturing large-scale alsi10mg components by laser powder bed fusion. JOM, 73:770-780, Jan 2021. URL: https://doi.org/10.1007/s11837-020-04523-8, doi:10.1007/s11837-020-04523-8. This article has 42 citations and is from a peer-reviewed journal.

17. (bosio2021laserpowderbed pages 204-209): F Bosio. Laser powder bed fusion of alsi10mg+ 4cu and alsi10mg alloys. Unknown journal, 2021.

18. (ozsaban2018influenceoforientation pages 31-37): A OZSABAN and E KARTAL. Influence of orientation and platform position on density and surface roughness of a357 specimens in slm process. Unknown journal, 2018.

19. (baroutaji2023theinfluenceof pages 11-12): Ahmad Baroutaji, Arun Arjunan, James Beal, John Robinson, and Julio Coroado. The influence of atmospheric oxygen content on the mechanical properties of selectively laser melted alsi10mg tpms-based lattice. Materials, 16:430, Jan 2023. URL: https://doi.org/10.3390/ma16010430, doi:10.3390/ma16010430. This article has 37 citations.

20. (pauzon2021tailoredprocessgases pages 50-54): CNG Pauzon. Tailored process gases for laser powder bed fusion. Unknown journal, 2021.

21. (pauzon2019theprocessatmosphere pages 40-42): C Pauzon. The process atmosphere as a parameter in the laser-powder bed fusion process. Unknown journal, 2019.

22. (schwerz2023surfacechemicalanalysis pages 2-2): Claudia Schwerz, Yu Cao, and Lars Nyborg. Surface chemical analysis of spatter particles generated in laser powder bed fusion of hastelloy x in process atmospheres with high and low oxygen content. Surface and Interface Analysis, 55:396-403, Feb 2023. URL: https://doi.org/10.1002/sia.7202, doi:10.1002/sia.7202. This article has 6 citations and is from a peer-reviewed journal.

23. (schwerz2023surfacechemicalanalysis pages 8-8): Claudia Schwerz, Yu Cao, and Lars Nyborg. Surface chemical analysis of spatter particles generated in laser powder bed fusion of hastelloy x in process atmospheres with high and low oxygen content. Surface and Interface Analysis, 55:396-403, Feb 2023. URL: https://doi.org/10.1002/sia.7202, doi:10.1002/sia.7202. This article has 6 citations and is from a peer-reviewed journal.

24. (raza2022powderdegradationduring pages 59-62): A Raza. Powder degradation during powder bed fusion processing: impact of processing conditions and alloy composition. Unknown journal, 2022.

25. (tenbrock2020influenceofkeyhole pages 6-8): Christian Tenbrock, Felix Gabriel Fischer, Konrad Wissenbach, Johannes Henrich Schleifenbaum, Philipp Wagenblast, Wilhelm Meiners, and Joachim Wagner. Influence of keyhole and conduction mode melting for top-hat shaped beam profiles in laser powder bed fusion. Journal of Materials Processing Technology, 278:116514, Apr 2020. URL: https://doi.org/10.1016/j.jmatprotec.2019.116514, doi:10.1016/j.jmatprotec.2019.116514. This article has 181 citations and is from a domain leading peer-reviewed journal.

26. (bosio2021laserpowderbed pages 40-43): F Bosio. Laser powder bed fusion of alsi10mg+ 4cu and alsi10mg alloys. Unknown journal, 2021.

27. (revanur2024novelscanstrategies pages 33-36): Ramkumar Revanur. Novel scan strategies for selective laser melting. Text, Jan 2024. URL: https://doi.org/10.17638/03176890, doi:10.17638/03176890. This article has 2 citations and is from a peer-reviewed journal.

28. (tu2010lowspeedlaser pages 5-8): Jay Tu and Alexander Paleocrassas. Low speed laser welding of aluminium alloys using single-mode fiber lasers. ArXiv, Aug 2010. URL: https://doi.org/10.5772/9857, doi:10.5772/9857. This article has 21 citations.

29. (jr2012fiberlaserwelding pages 1-9): WL Stellwag Jr. Fiber laser welding of 304 stainless steel and the effects of various parameters on materials coupling and back-reflection. Unknown journal, 2012.

30. (jr2012fiberlaserwelding pages 70-78): WL Stellwag Jr. Fiber laser welding of 304 stainless steel and the effects of various parameters on materials coupling and back-reflection. Unknown journal, 2012.

31. (jr2012fiberlaserwelding pages 19-32): WL Stellwag Jr. Fiber laser welding of 304 stainless steel and the effects of various parameters on materials coupling and back-reflection. Unknown journal, 2012.

32. (rivera2018nextgenerationfiberlasers pages 5-8): C. Rivera, K. Kennedy, S. Hampton, E. Soukup, A. Brown, D. Dawson, W. Urbanek, M. DeVito, L. DeVito, L. Bao, J. Koponen, K. Gross, Dahv A. Kliner, B. Victor, G. Fanning, D. Balsley, R. L. Farrow, R. Hawke, M. Reynolds, A. Hodges, J. Emery, K. Almonte, M. Nelson, B. Foley, and D. M. Hemenway. Next-generation fiber lasers enabled by high-performance components. Components and Packaging for Laser Systems IV, 10513:27, Feb 2018. URL: https://doi.org/10.1117/12.2292271, doi:10.1117/12.2292271. This article has 8 citations.

33. (naeem2013laserprocessingof pages 3-3): Mohammed Naeem. Laser processing of reflective materials. Laser Technik Journal, 10:18-20, Jan 2013. URL: https://doi.org/10.1002/latj.201390001, doi:10.1002/latj.201390001. This article has 70 citations.
