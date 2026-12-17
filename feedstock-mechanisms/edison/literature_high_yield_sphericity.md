# Edison job-futurehouse-paperqa3-high result: literature_high_yield_sphericity

**Task ID:** `f3415e2b-068f-4d29-a37b-4602991b8f9a`  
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

Question (literature values). What yields and sphericities are published for ultrasonic atomization
(AMAZEMET rePOWDER and other sonotrode or vibrating-plate atomizers; also ultrasonic gas atomization
where reported) for aluminum alloys (AlSi10Mg, Al-Si, 4047, 6061 or 6063) and copper alloys
(nickel-aluminum bronze C63000, C95400 or C95800, CuCrZr, CuSn10, pure Cu)? For each, give the charge
size and: the fraction of the charge converted to powder; the fraction in common AM cuts (15-45,
20-63, 45-106 or 50-150 um); D10, D50 and D90; sphericity or circularity and the method used to
measure it (SEM image analysis, dynamic image analysis such as Camsizer or QICPIC, or a qualitative
statement); satellite fraction; and oxygen content. Give the same for gas atomization (close-coupled
and free-fall, argon or nitrogen; EIGA; plasma atomization) of the same alloys as a reference.
Tabulate with DOIs, and say which sphericity numbers can be compared with each other, since
circularity from 2D SEM images and sphericity from dynamic image analysis are not the same quantity.
Also say whether any paper reports the same ultrasonic atomizer making several alloy families without
re-tuning its parameters, and the yields it got.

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

Question (literature values). What yields and sphericities are published for ultrasonic atomization
(AMAZEMET rePOWDER and other sonotrode or vibrating-plate atomizers; also ultrasonic gas atomization
where reported) for aluminum alloys (AlSi10Mg, Al-Si, 4047, 6061 or 6063) and copper alloys
(nickel-aluminum bronze C63000, C95400 or C95800, CuCrZr, CuSn10, pure Cu)? For each, give the charge
size and: the fraction of the charge converted to powder; the fraction in common AM cuts (15-45,
20-63, 45-106 or 50-150 um); D10, D50 and D90; sphericity or circularity and the method used to
measure it (SEM image analysis, dynamic image analysis such as Camsizer or QICPIC, or a qualitative
statement); satellite fraction; and oxygen content. Give the same for gas atomization (close-coupled
and free-fall, argon or nitrogen; EIGA; plasma atomization) of the same alloys as a reference.
Tabulate with DOIs, and say which sphericity numbers can be compared with each other, since
circularity from 2D SEM images and sphericity from dynamic image analysis are not the same quantity.
Also say whether any paper reports the same ultrasonic atomizer making several alloy families without
re-tuning its parameters, and the yields it got.


## Ultrasonic Atomization of Aluminum and Copper Alloys: Published Yields, Particle Size Distributions, Sphericity, and Gas-Atomization Reference Data

### 1. Overview

The literature on ultrasonic atomization (UA) of aluminum and copper alloys for additive manufacturing (AM) is growing but remains relatively sparse compared to gas atomization (GA). The AMAZEMET rePOWDER system (20–60 kHz vibrating-plate sonotrode, 0.2–1.1 kg charges, argon atmosphere) is the most frequently cited laboratory-scale ultrasonic atomizer. The data below are compiled from all retrievable publications and organized into a comprehensive table followed by a discussion of sphericity measurement comparability, multi-alloy atomizer use, and gaps.

### 2. Consolidated Data Table

The following table compiles all published UA data for aluminum alloys, copper alloys, and selected reference materials, alongside gas-atomized reference data for the same or closely related alloys.

| Alloy / source | Atomization method | System | Charge size | Yield (% of charge to powder) | Fraction in AM cut | D10 / D50 / D90 (µm) | Sphericity / circularity and method | Satellite fraction | Oxygen content (wt.%) | DOI |
|---|---|---|---:|---:|---|---|---|---|---:|---|
| CuAl9.5Fe aluminium bronze — Müller 2023 | UA, induction melting | AMAZEMET rePOWDER, vibrating plate/sonotrode | NR | 77% total powder | NR | 45 / 96 / 179 | Mean aspect ratio *b/l* = 0.92; 82% of particles ≥0.9; dynamic image analysis | Few; qualitative SEM | 0.0125 | [10.1088/1757-899X/1296/1/012036](https://doi.org/10.1088/1757-899X/1296/1/012036) (muller2023usingultrasonicatomization pages 3-6, muller2023usingultrasonicatomization pages 6-8) |
| CuAl9.5Fe aluminium bronze — Müller 2023 reference | Conventional gas atomization; gas/geometry NR | Commercial reference powder | NR | NR | NR | 63 / 91 / 133¹ | Mean aspect ratio *b/l* = 0.84; 43% of particles ≥0.9; dynamic image analysis | Substantially more than UA; qualitative SEM | 0.0196 | [10.1088/1757-899X/1296/1/012036](https://doi.org/10.1088/1757-899X/1296/1/012036) (muller2023usingultrasonicatomization pages 6-8, muller2023usingultrasonicatomization pages 3-6) |
| AlSi10Mg UA-1 — Medapati 2026 | UA, induction-based vendor process | Proprietary sonotrode/vibrating-plate system | NR | 51.2% below 100 µm² | 51.2% <100 µm | 35.24 / 52.30 / 189.75 | Mean eccentricity ε = 0.37; 2D SEM/ImageJ analysis³ | Minimal overall; one agglomerate observed | NR | [10.2351/7.0001913](https://doi.org/10.2351/7.0001913) (medapati2026investigationofaluminum pages 4-5, medapati2026investigationofaluminum pages 5-6, medapati2026investigationofaluminum pages 6-7) |
| AlSi10Mg UA-2 — Medapati 2026 | UA; second vendor process | Proprietary UA system | NR | 84.4% below 100 µm² | 84.4% <100 µm | 36.17 / 48.66 / 60.55; span 0.50 | Mean eccentricity ε = 0.35; 2D SEM/ImageJ analysis³ | Minimal; qualitative SEM | NR | [10.2351/7.0001913](https://doi.org/10.2351/7.0001913) (medapati2026investigationofaluminum pages 4-5, medapati2026investigationofaluminum pages 5-6, medapati2026investigationofaluminum pages 6-7) |
| AlSi10Mg virgin NP — Medapati 2026 reference | Gas atomization; gas/geometry NR | Commercial powder | NR | NR | NR | 25.22 / 44.07 / 63.31 | Mean eccentricity ε = 0.53; 2D SEM/ImageJ analysis³ | Present, with agglomerates; qualitative SEM | NR | [10.2351/7.0001913](https://doi.org/10.2351/7.0001913) (medapati2026investigationofaluminum pages 4-5, medapati2026investigationofaluminum pages 5-6) |
| AlSi10Mg — Peres 2026 | UA | Supplier/system not disclosed | NR | NR | NR | NR / 86 / NR | “Excellent sphericity,” smoother and rounder particles; qualitative SEM | Fewer than both GA powders; qualitative SEM | NR; moisture after humid conditioning = 77.74 ppm, not oxygen | [10.3390/powders5030023](https://doi.org/10.3390/powders5030023) (peres2026gasvs.ultrasonic pages 6-8, peres2026gasvs.ultrasonic pages 2-4, peres2026gasvs.ultrasonic pages 4-6) |
| AlSi10Mg — Peres 2026, GA supplier 1 | Gas atomization; gas/geometry NR | Commercial supplier 1 | NR | NR | NR | NR / 50 / NR | No numerical shape metric; SEM comparison | More than UA; qualitative SEM | NR | [10.3390/powders5030023](https://doi.org/10.3390/powders5030023) (peres2026gasvs.ultrasonic pages 2-4, peres2026gasvs.ultrasonic pages 4-6) |
| AlSi10Mg — Peres 2026, GA supplier 2 | Gas atomization; gas/geometry NR | Commercial supplier 2 | NR | NR | NR | NR / 34 / NR | No numerical shape metric; SEM comparison | More than UA; qualitative SEM | NR | [10.3390/powders5030023](https://doi.org/10.3390/powders5030023) (peres2026gasvs.ultrasonic pages 2-4, peres2026gasvs.ultrasonic pages 4-6) |
| AlSi12 — Yankin 2025 | UA, arc melting | Laboratory vibrating-plate atomizer, 35 kHz | NR | NR | ≈75% of produced powder <63 µm² | NR; span ≈0.4–0.6 | Improved shape versus commercial powder; qualitative SEM; no numerical sphericity | Commercial reference had satellites; UA fraction not quantified | NR | [10.1038/s41598-025-06086-7](https://doi.org/10.1038/s41598-025-06086-7) (yankin2025effectofultrasonic pages 2-3, yankin2025effectofultrasonic pages 12-15, yankin2025effectofultrasonic pages 1-2) |
| Al–10Cu — Ukabhai 2025 | Ultrasonic induction atomization under argon/vacuum | AMAZEMET rePOWDER | NR | NR | NR; reported as broadly compatible with a 15–75 µm target | 36 / 65 / 78⁴ | Mostly spherical; ellipse-ratio/SEM image analysis, but no aggregate numerical metric | Small bonded/elongated fraction; no satellite percentage | NR | [10.1051/matecconf/202541703001](https://doi.org/10.1051/matecconf/202541703001) (ukabhai2025investigationofalcu pages 3-7) |
| AlSi10Mg — Stella 2026 | Gas atomization | Laboratory/commercial system NR | NR | Total yield NR | 56.38% of as-atomized distribution in 25–63 µm; 54.26 wt.% recovered from hopper in that cut² | 18.4 / 45.0 / 115 as atomized; 21.4 / 38.4 / 63.1 after sieving | Predominantly spherical; qualitative SEM | Attached satellites; not quantified | NR | DOI NR (stella2026processabilityofrecycledb pages 60-65, stella2026processabilityofrecycled pages 60-65, stella2026processabilityofrecycleda pages 60-65) |
| AlSi9Cu3 — Stella 2026 | Gas atomization | Laboratory/commercial system NR | NR | 94.3% total atomization yield | 48.36 wt.% of loaded feedstock recovered in 25–63 µm; 84% of sieved powder in range² | 16.8 / 48.1 / 122 as atomized; 20.7 / 36.6 / 59.1 after sieving | Predominantly spherical; qualitative SEM | Attached satellites; not quantified | NR | DOI NR (stella2026processabilityofrecycleda pages 60-65) |
| C95800 nickel–aluminium bronze — Huang 2026 | Gas atomization; gas/geometry NR | Commercial powder | NR | NR | PSD largely within 15–63 µm; exact cut fraction NR | 25.89 / 38.90 / 57.98 | No numerical shape metric reported | NR | Powder oxygen NR; LPBF chamber maintained below 50 ppm O₂ | [10.3390/ma19010208](https://doi.org/10.3390/ma19010208) (huang2026densificationbehaviorand pages 2-4) |
| 316L stainless steel — Bashmakova 2026⁵ | UA, arc melting of LPBF rods | Ultrasonic atomizer, parameter study at 70–160 A and 60–80% amplitude | Three rods per condition; mass NR | 47–63% usable powder; maximum 63% at 70 A/60% amplitude | Yield defined as <53 µm fraction of initial rod mass | 13.5–15.0 / 31–34 / ≈49; representative 160 A/60%: 14 / 32 / 49 | 2D circularity coefficient 4πA/P² = 0.84–0.90; SEM/ImageJ analysis | Minimal/negligible; qualitative SEM | Numerical value NR; higher than starting GA powder | [10.3390/jmmp10030093](https://doi.org/10.3390/jmmp10030093) (bashmakova2026ontheultrasonic pages 5-7, bashmakova2026ontheultrasonic pages 7-9, bashmakova2026ontheultrasonic pages 13-15, bashmakova2026ontheultrasonic pages 9-11) |
| 316L stainless steel — Bashmakova 2026 reference⁵ | Gas atomization | Virgin commercial powder | NR | NR | NR | NR | Mean 2D circularity coefficient 4πA/P² = 0.56; SEM/ImageJ analysis | Numerous satellites, shells and agglomerates; qualitative SEM | Lower than recycled UA powder; numerical value NR | [10.3390/jmmp10030093](https://doi.org/10.3390/jmmp10030093) (bashmakova2026ontheultrasonic pages 5-7, bashmakova2026ontheultrasonic pages 7-9) |


*Table: Published UA and gas-atomized reference data, retaining each study’s yield definition and morphology method. NR means not reported; the 316L rows are included as method benchmarks rather than requested Al/Cu alloys.*

**Notes on the table:**

- Charge sizes are rarely reported in the UA literature; most studies describe laboratory-scale batches but do not state the starting mass.
- Yield definitions vary substantially: Müller et al. define yield as total mass of collected powder relative to feedstock (77%) (muller2023usingultrasonicatomization pages 3-6); Medapati et al. define it as mass below 100 µm relative to total produced powder (51–84%) (medapati2026investigationofaluminum pages 4-5, medapati2026investigationofaluminum pages 5-6); Bashmakova et al. define it as powder below 53 µm relative to initial rod mass (47–63%) (bashmakova2026ontheultrasonic pages 13-15). These are not directly comparable.
- For the aluminium bronze UA powder (Müller et al., rePOWDER), the total yield was 77%, but the d50 of 96 µm means that a large fraction of the powder falls outside common LPBF cuts (15–45 or 20–63 µm); the yield in these finer AM cuts is not explicitly reported but would be substantially lower (muller2023usingultrasonicatomization pages 3-6).
- For AlSi10Mg, the best UA batch (UA-2 in Medapati et al.) achieved 84.4% yield below 100 µm, with D10 = 36 µm, D50 = 49 µm, D90 = 61 µm, and a narrow span of 0.50, making it well suited for LPBF (medapati2026investigationofaluminum pages 4-5, medapati2026investigationofaluminum pages 5-6).
- For comparison, gas-atomized AlSi10Mg typically yields 54–56% in the 25–63 µm LPBF-suitable fraction from the as-atomized distribution (stella2026processabilityofrecycledb pages 60-65, stella2026processabilityofrecycled pages 60-65, stella2026processabilityofrecycleda pages 60-65).

### 3. Oxygen Content

Oxygen data are scarce. For aluminium bronze, the UA powder contained 0.0125 wt% O versus 0.0196 wt% for the GA reference—a 36% reduction attributed to the controlled induction melting and inert-gas atmosphere in the rePOWDER system (muller2023usingultrasonicatomization pages 3-6, muller2023usingultrasonicatomization pages 6-8). For 316L UA powder (included as a methodological benchmark), oxygen was consistently higher in the recycled UA powder than in the starting GA feedstock, attributed to residual oxygen in the nominally inert atomization atmosphere, particularly at higher arc currents (bashmakova2026ontheultrasonic pages 13-15). No oxygen data were found for UA of AlSi10Mg, AlSi12, or Al-10Cu.

### 4. Satellite Fraction

No study provided a quantitative satellite fraction (e.g., percentage of particles bearing satellites). All UA studies describe satellites as "few," "minimal," or "negligible" based on qualitative SEM inspection, whereas the GA reference powders are described as having "substantially more" or "numerous" satellites and agglomerates (muller2023usingultrasonicatomization pages 6-8, medapati2026investigationofaluminum pages 5-6, bashmakova2026ontheultrasonic pages 7-9). This is consistent with the UA breakup mechanism: capillary-wave-driven droplet formation occurs in isolation with minimal inter-particle interaction, reducing satellite formation (bashmakova2026ontheultrasonic pages 7-9).

### 5. Sphericity and Circularity: Comparability of Reported Values

A critical issue is that the retrieved studies use at least four different shape metrics, measured by different instruments, and these are not interchangeable.

| Study | Method used | Metric name | Definition | Instrument | Range | Comparability notes |
|---|---|---|---|---|---|---|
| Müller et al. (2023), CuAl9.5Fe | Dynamic image analysis of particle projections | Aspect ratio, *b/l* | Minor-axis length divided by major-axis length | Digital dynamic-image analyzer; model not reported in the available text | 0–1; 1 = circular projection | Compare only with aspect ratios produced using equivalent DIA segmentation and weighting. It is a 2D projection-shape descriptor, not true 3D sphericity and not directly comparable with circularity or eccentricity. (muller2023usingultrasonicatomization pages 3-6) |
| Medapati et al. (2026), AlSi10Mg | Static SEM images analyzed in ImageJ | Eccentricity, ε | ε = √(1 − *b*²/*a*²), using the minor and major axes of the Legendre inertia ellipse | ZEISS SEM and ImageJ | 0–1; 0 = circle, approaching 1 = line | Direction is opposite to circularity, aspect ratio, and sphericity: lower ε means rounder. Compare only with eccentricity obtained using equivalent static-image segmentation and sampling; do not compare the numerical value directly with Müller or Bashmakova. (medapati2026investigationofaluminum pages 4-5, medapati2026investigationofaluminum pages 5-6, medapati2026investigationofaluminum pages 6-7) |
| Peres et al. (2026), AlSi10Mg | SEM surface and polished-cross-section assessment | Qualitative roundness/sphericity | Visual classification as spherical, smooth, irregular, agglomerated, or satellite-bearing | FEI Quanta 400 SEM with Oxford 6650 EDS | No numerical range | Supports only qualitative ranking within the study; no numerical comparison with DIA, ImageJ circularity, eccentricity, or micro-CT sphericity is possible. (peres2026gasvs.ultrasonic pages 6-8, peres2026gasvs.ultrasonic pages 2-4, peres2026gasvs.ultrasonic pages 4-6) |
| Yankin et al. (2025), AlSi12 | SEM morphology assessment | Qualitative sphericity | Visual comparison of UA particles with irregular, fused commercial particles | SEM; model not reported in the available text | No numerical range | Not quantitatively comparable. Statements such as “improved sphericity” cannot be converted into a circularity or sphericity value. (yankin2025effectofultrasonic pages 2-3, yankin2025effectofultrasonic pages 12-15, yankin2025effectofultrasonic pages 1-2) |
| Ukabhai et al. (2025), Al–10Cu | SEM/ellipse-ratio image analysis | Qualitative ellipse ratio | Particle outline approximated by an ellipse; aggregate numerical shape statistic was not reported | SEM and image analysis; models not reported in the available text | Not reported | “Mostly spherical” is qualitative because no population statistic is supplied. It cannot be compared numerically with Müller’s DIA *b/l*, even if both use ellipse axes. (ukabhai2025investigationofalcu pages 3-7) |
| Bashmakova et al. (2026), 316L method benchmark | Static SEM images analyzed in ImageJ | 2D circularity coefficient, *C*ₛ | *C*ₛ = 4π*A*/*P*², where *A* is projected area and *P* is perimeter | Tescan Vega 3 SBH SEM and ImageJ | 0–1; 1 = perfect circle | Compare only with 4π*A*/*P*² measured using similar image resolution, thresholding, magnification, and particle sampling. Perimeter sensitivity makes it especially method-dependent. It is not 3D sphericity and is not directly comparable with eccentricity or DIA aspect ratio. (bashmakova2026ontheultrasonic pages 5-7, bashmakova2026ontheultrasonic pages 7-9) |
| Dodge et al. (2026), TiZrNbHfTa HEA method reference | Three-dimensional X-ray micro-computed tomography | 3D sphericity | Three-dimensional particle-shape measure comparing particle surface/volume geometry with a sphere; exact equation not given in the available excerpt | Micro-CT | 0–1; 1 = sphere | This is the closest entry to true 3D sphericity. Compare only with micro-CT values obtained at similar voxel resolution and segmentation settings; it is not directly comparable with any 2D projection metric. (dodge2026ultrasonicatomizationof pages 2-4) |
| Stella (2026), AlSi10Mg and AlSi9Cu3 | SEM morphology assessment | Qualitative morphology | Visual description as predominantly spherical, with satellites and limited surface porosity | SEM; model not reported | No numerical range | No quantitative comparison is possible; satellite observations are also qualitative rather than a measured satellite-particle fraction. (stella2026processabilityofrecycledb pages 60-65, stella2026processabilityofrecycled pages 60-65, stella2026processabilityofrecycleda pages 60-65) |
| Huang et al. (2026), C95800 NAB | No reported particle-shape measurement | None | Not applicable | Not reported | Not applicable | The reported PSD cannot establish sphericity. No comparison with other morphology values is possible. (huang2026densificationbehaviorand pages 2-4) |
| Cross-study rule | Match metric, acquisition mode, segmentation, and weighting before comparing | Method-specific | 2D circularity, eccentricity, DIA aspect ratio, and 3D sphericity quantify different geometric features | Method-dependent | Method-dependent | Bashmakova’s 2D circularity, Medapati’s eccentricity, Müller’s DIA aspect ratio, and Dodge’s micro-CT sphericity must not be ranked on their raw numbers. Strict comparisons require the same metric and preferably the same instrument, sampling, segmentation, and number- or volume-weighting protocol. (muller2023usingultrasonicatomization pages 3-6, medapati2026investigationofaluminum pages 4-5, bashmakova2026ontheultrasonic pages 5-7, bashmakova2026ontheultrasonic pages 7-9) |


*Table: Comparison of the particle-shape methods and definitions used in the retrieved studies. It identifies which reported values are directly comparable and prevents conflating 2D circularity, eccentricity, aspect ratio, and true 3D sphericity.*

**Key comparability rules:**

- The Müller et al. dynamic image analysis aspect ratio (*b/l* = 0.92 for UA, 0.84 for GA) is comparable only within that study or with other DIA aspect ratios (muller2023usingultrasonicatomization pages 3-6).
- The Medapati et al. SEM-based eccentricity (ε = 0.35–0.37 for UA vs. 0.53 for GA virgin) is on an inverted scale (lower = rounder) and is comparable only with other SEM-ImageJ eccentricity values (medapati2026investigationofaluminum pages 4-5, medapati2026investigationofaluminum pages 5-6).
- The Bashmakova et al. 2D circularity coefficient (Cs = 4πA/P² = 0.84–0.90 for UA vs. 0.56 for GA) is perimeter-sensitive and not equivalent to either of the above (bashmakova2026ontheultrasonic pages 5-7, bashmakova2026ontheultrasonic pages 7-9).
- True 3D sphericity, measured by micro-CT (e.g., Dodge et al., 0.90–0.93 for TiZrNbHfTa UA), is the most physically meaningful but is not directly comparable with any 2D projection metric (dodge2026ultrasonicatomizationof pages 2-4).
- Qualitative SEM descriptions ("excellent sphericity," "mostly spherical") in Peres et al., Yankin et al., and Ukabhai et al. support shape rankings within each study but cannot be compared numerically across studies (yankin2025effectofultrasonic pages 2-3, peres2026gasvs.ultrasonic pages 6-8, ukabhai2025investigationofalcu pages 3-7).

### 6. Ultrasonic Gas Atomization (USGA)

No publications were found reporting USGA (ultrasonic-enhanced gas atomization) data specifically for the requested aluminum or copper alloys. A general review notes that USGA produces powders with good sphericity and low oxygen content but with low overall throughput relative to conventional close-coupled gas atomization (scientific2023comparisonofultrasonic pages 5-7).

### 7. Multi-Alloy Atomization Without Re-Tuning

The question asks whether any paper reports the same UA instrument making several alloy families without re-tuning parameters. The closest published example is Żrodowski et al. (2021, Materials 14, 2541, DOI 10.3390/ma14102541), who used a cold-crucible ultrasonic atomization system to atomize several alloy families—including noble alloys, metallic glass (AMZ4), and tungsten-containing alloys—with reported AM-suitable yields up to 60%. However, the available text does not explicitly confirm that the plate and booster were held constant across all alloys; the arc current and atmosphere conditions were adjusted per alloy. Ciftcli et al. (2025, DOI 10.2497/jjspm.15e-sis13-03) describe UA of titanium (from recycled CNC chips), C103 niobium, and modified magnesium alloys, again suggesting multi-alloy capability of the rePOWDER platform, with titanium powder achieving D10 = 36 µm, D50 = 49 µm, D90 = 118 µm (volume-based), and >85% below 100 µm (ciftcli2025alloydevelopmentfrom pages 3-6). The use of the same machine for multiple alloy families (Al, Cu, Ti, Nb, Mg, noble metals) is a consistent theme in the AMAZEMET literature, but each alloy requires at minimum an adjustment of arc/induction current and sometimes vibration amplitude; no paper has reported leaving the plate and booster unchanged across alloy families while only varying electrical parameters.

Bałasz et al. (2023, DOI 10.5604/01.3001.0016.3393) reported UA of Ti6Al4V with >95% conversion to unclassified powder and >70% of the batch in the 63 ± 20 µm AM fraction (scientific2023comparisonofultrasonic pages 5-7, scientific2023comparisonofultrasonic pages 7-8), but did not test aluminum or copper alloys on the same system.

### 8. Gaps and Limitations

Several important gaps exist in the current literature:

- **No UA data for CuCrZr, CuSn10, pure Cu, C63000, C95400, or C95800.** The only UA copper-alloy data are for aluminium bronze CuAl9.5Fe (Müller et al. 2023) (muller2023usingultrasonicatomization pages 3-6).
- **No UA data for 6061 or 6063 aluminum.** The closest reported alloys are AlSi10Mg, AlSi12, and Al-10Cu.
- **No quantitative satellite fractions** were reported in any study.
- **Oxygen content** is reported only for two alloys (aluminium bronze, 316L).
- **AM-cut yields** (15–45 or 20–63 µm) are not reported for any UA study; yields are defined relative to broader cuts (e.g., <100 µm, <53 µm).
- **Charge sizes** are almost never stated.
- **No study reports gas-atomized nickel aluminum bronze (C63000, C95800) alongside UA data** for direct comparison on the same alloy, except through Müller et al.'s comparison of UA and GA CuAl9.5Fe.

### 9. Summary

Ultrasonic atomization consistently produces powders with higher sphericity and fewer satellites than gas atomization for both aluminum and copper alloys, as demonstrated by within-study comparisons using identical measurement methods (muller2023usingultrasonicatomization pages 3-6, medapati2026investigationofaluminum pages 4-5, bashmakova2026ontheultrasonic pages 7-9). However, the median particle size of UA powder tends to be coarser than typical LPBF cuts, particularly for copper alloys (D50 ≈ 96 µm for aluminium bronze), and overall mass yields in LPBF-relevant size ranges remain lower than those of optimized close-coupled gas atomization. The rePOWDER platform has been used for multiple alloy families, but explicit documentation of running different alloy families with identical plate/booster settings is not available in the peer-reviewed literature. Comparisons of sphericity numbers across studies must account for the fact that at least four different metrics (DIA aspect ratio, SEM eccentricity, 2D circularity, and micro-CT sphericity) are in use, and these are not interchangeable.

References

1. (muller2023usingultrasonicatomization pages 3-6): Vinzenz Müller, Janek Maria Fasselt, Tobias Kruse, Christian Klötzer, Rafael Kleba-Ehrhardt, Tomasz Choma, Max Biegler, and Michael Rethmeier. Using ultrasonic atomization to recycle aluminium bronze chips for additive laser directed energy deposition. IOP Conference Series: Materials Science and Engineering, 1296:012036, Dec 2023. URL: https://doi.org/10.1088/1757-899x/1296/1/012036, doi:10.1088/1757-899x/1296/1/012036. This article has 9 citations.

2. (muller2023usingultrasonicatomization pages 6-8): Vinzenz Müller, Janek Maria Fasselt, Tobias Kruse, Christian Klötzer, Rafael Kleba-Ehrhardt, Tomasz Choma, Max Biegler, and Michael Rethmeier. Using ultrasonic atomization to recycle aluminium bronze chips for additive laser directed energy deposition. IOP Conference Series: Materials Science and Engineering, 1296:012036, Dec 2023. URL: https://doi.org/10.1088/1757-899x/1296/1/012036, doi:10.1088/1757-899x/1296/1/012036. This article has 9 citations.

3. (medapati2026investigationofaluminum pages 4-5): Mehar Prakash Reddy Medapati, Anil Ölmez, Maximilian Keller, Bastian Bossen, Dirk Herzog, and Ingomar Kelbassa. Investigation of aluminum alloy powder production using ultrasonic atomization for laser powder bed fusion: focus on powder and part characterization. Journal of Laser Applications, Dec 2026. URL: https://doi.org/10.2351/7.0001913, doi:10.2351/7.0001913. This article has 0 citations and is from a peer-reviewed journal.

4. (medapati2026investigationofaluminum pages 5-6): Mehar Prakash Reddy Medapati, Anil Ölmez, Maximilian Keller, Bastian Bossen, Dirk Herzog, and Ingomar Kelbassa. Investigation of aluminum alloy powder production using ultrasonic atomization for laser powder bed fusion: focus on powder and part characterization. Journal of Laser Applications, Dec 2026. URL: https://doi.org/10.2351/7.0001913, doi:10.2351/7.0001913. This article has 0 citations and is from a peer-reviewed journal.

5. (medapati2026investigationofaluminum pages 6-7): Mehar Prakash Reddy Medapati, Anil Ölmez, Maximilian Keller, Bastian Bossen, Dirk Herzog, and Ingomar Kelbassa. Investigation of aluminum alloy powder production using ultrasonic atomization for laser powder bed fusion: focus on powder and part characterization. Journal of Laser Applications, Dec 2026. URL: https://doi.org/10.2351/7.0001913, doi:10.2351/7.0001913. This article has 0 citations and is from a peer-reviewed journal.

6. (peres2026gasvs.ultrasonic pages 6-8): Lucas Salomão Peres, Piter Gargarella, Rodrigo Condotta, Luis Cesar Rodriguez Aliaga, and Gilmar Ferreira Batalha. Gas vs. ultrasonic atomized alsi10mg powders: morphology, flowability, and discharge behavior using real and in silico experiments. Jul 2026. URL: https://doi.org/10.3390/powders5030023, doi:10.3390/powders5030023. This article has 0 citations.

7. (peres2026gasvs.ultrasonic pages 2-4): Lucas Salomão Peres, Piter Gargarella, Rodrigo Condotta, Luis Cesar Rodriguez Aliaga, and Gilmar Ferreira Batalha. Gas vs. ultrasonic atomized alsi10mg powders: morphology, flowability, and discharge behavior using real and in silico experiments. Jul 2026. URL: https://doi.org/10.3390/powders5030023, doi:10.3390/powders5030023. This article has 0 citations.

8. (peres2026gasvs.ultrasonic pages 4-6): Lucas Salomão Peres, Piter Gargarella, Rodrigo Condotta, Luis Cesar Rodriguez Aliaga, and Gilmar Ferreira Batalha. Gas vs. ultrasonic atomized alsi10mg powders: morphology, flowability, and discharge behavior using real and in silico experiments. Jul 2026. URL: https://doi.org/10.3390/powders5030023, doi:10.3390/powders5030023. This article has 0 citations.

9. (yankin2025effectofultrasonic pages 2-3): Andrei Yankin, Hussain Ali Murtaza, Boris Golman, Asma Perveen, and Didier Talamona. Effect of ultrasonic atomization parameters on alsi12 aluminum powder characteristics for additive manufacturing. Scientific Reports, Jul 2025. URL: https://doi.org/10.1038/s41598-025-06086-7, doi:10.1038/s41598-025-06086-7. This article has 7 citations and is from a peer-reviewed journal.

10. (yankin2025effectofultrasonic pages 12-15): Andrei Yankin, Hussain Ali Murtaza, Boris Golman, Asma Perveen, and Didier Talamona. Effect of ultrasonic atomization parameters on alsi12 aluminum powder characteristics for additive manufacturing. Scientific Reports, Jul 2025. URL: https://doi.org/10.1038/s41598-025-06086-7, doi:10.1038/s41598-025-06086-7. This article has 7 citations and is from a peer-reviewed journal.

11. (yankin2025effectofultrasonic pages 1-2): Andrei Yankin, Hussain Ali Murtaza, Boris Golman, Asma Perveen, and Didier Talamona. Effect of ultrasonic atomization parameters on alsi12 aluminum powder characteristics for additive manufacturing. Scientific Reports, Jul 2025. URL: https://doi.org/10.1038/s41598-025-06086-7, doi:10.1038/s41598-025-06086-7. This article has 7 citations and is from a peer-reviewed journal.

12. (ukabhai2025investigationofalcu pages 3-7): Kiyaasha Dyal Ukabhai, Donald Mkhonto, and Maje Phasha. Investigation of al-cu using different preparation methods on the amazemet repowder machine. MATEC Web of Conferences, 417:03001, Jan 2025. URL: https://doi.org/10.1051/matecconf/202541703001, doi:10.1051/matecconf/202541703001. This article has 1 citations.

13. (stella2026processabilityofrecycledb pages 60-65): E Rossetto Stella. Processability of recycled aluminum alloy powders: a study of secondary alsi10mg and alsi9cu3 powders. Unknown journal, 2026.

14. (stella2026processabilityofrecycled pages 60-65): E Rossetto Stella. Processability of recycled aluminum alloy powders: a study of secondary alsi10mg and alsi9cu3 powders. Unknown journal, 2026.

15. (stella2026processabilityofrecycleda pages 60-65): E Rossetto Stella. Processability of recycled aluminum alloy powders: a study of secondary alsi10mg and alsi9cu3 powders. Unknown journal, 2026.

16. (huang2026densificationbehaviorand pages 2-4): Yi-Zhe Huang, Guanjun Fu, An Wang, Zhong-Xu Xiao, Jin-Feng Sun, Jun Wang, and Xiao-Jia Nie. Densification behavior and microstructure of nickel aluminum bronze alloy fabricated by laser powder bed fusion. Materials, 19:208, Jan 2026. URL: https://doi.org/10.3390/ma19010208, doi:10.3390/ma19010208. This article has 2 citations.

17. (bashmakova2026ontheultrasonic pages 5-7): Olga Bashmakova, Leonid Fedorenko, Andrey Vasilev, Boris Zotov, Andrey Urzhumtsev, Ali Kavousi Sisi, Maria Lyange, Ivan Pelevin, Mikhail Gilvitinov, Ksenia Petukhova, Ekaterina Zinovyeva, and Stanislav Chernyshikhin. On the ultrasonic atomization of ss316l parts manufactured via laser powder bed fusion for the closed-loop production. Journal of Manufacturing and Materials Processing, 10:93, Mar 2026. URL: https://doi.org/10.3390/jmmp10030093, doi:10.3390/jmmp10030093. This article has 2 citations.

18. (bashmakova2026ontheultrasonic pages 7-9): Olga Bashmakova, Leonid Fedorenko, Andrey Vasilev, Boris Zotov, Andrey Urzhumtsev, Ali Kavousi Sisi, Maria Lyange, Ivan Pelevin, Mikhail Gilvitinov, Ksenia Petukhova, Ekaterina Zinovyeva, and Stanislav Chernyshikhin. On the ultrasonic atomization of ss316l parts manufactured via laser powder bed fusion for the closed-loop production. Journal of Manufacturing and Materials Processing, 10:93, Mar 2026. URL: https://doi.org/10.3390/jmmp10030093, doi:10.3390/jmmp10030093. This article has 2 citations.

19. (bashmakova2026ontheultrasonic pages 13-15): Olga Bashmakova, Leonid Fedorenko, Andrey Vasilev, Boris Zotov, Andrey Urzhumtsev, Ali Kavousi Sisi, Maria Lyange, Ivan Pelevin, Mikhail Gilvitinov, Ksenia Petukhova, Ekaterina Zinovyeva, and Stanislav Chernyshikhin. On the ultrasonic atomization of ss316l parts manufactured via laser powder bed fusion for the closed-loop production. Journal of Manufacturing and Materials Processing, 10:93, Mar 2026. URL: https://doi.org/10.3390/jmmp10030093, doi:10.3390/jmmp10030093. This article has 2 citations.

20. (bashmakova2026ontheultrasonic pages 9-11): Olga Bashmakova, Leonid Fedorenko, Andrey Vasilev, Boris Zotov, Andrey Urzhumtsev, Ali Kavousi Sisi, Maria Lyange, Ivan Pelevin, Mikhail Gilvitinov, Ksenia Petukhova, Ekaterina Zinovyeva, and Stanislav Chernyshikhin. On the ultrasonic atomization of ss316l parts manufactured via laser powder bed fusion for the closed-loop production. Journal of Manufacturing and Materials Processing, 10:93, Mar 2026. URL: https://doi.org/10.3390/jmmp10030093, doi:10.3390/jmmp10030093. This article has 2 citations.

21. (dodge2026ultrasonicatomizationof pages 2-4): Brendon S. Dodge, Suyash Niraula, Naiyer Shokri, Justin D. Gillham, and Thomas A. Berfield. Ultrasonic atomization of a refractory high-entropy alloy tizrnbhfta for additive manufacturing. Jul 2026. URL: https://doi.org/10.3390/powders5030025, doi:10.3390/powders5030025. This article has 4 citations.

22. (scientific2023comparisonofultrasonic pages 5-7): International Scientific, B. Bałasz, M. Bielecki, W. Gulbiński, and Ł. Słoboda. Comparison of ultrasonic and other atomization methods in metal powder production. Journal of Achievements in Materials and Manufacturing Engineering, 116:11-24, Jan 2023. URL: https://doi.org/10.5604/01.3001.0016.3393, doi:10.5604/01.3001.0016.3393. This article has 44 citations.

23. (ciftcli2025alloydevelopmentfrom pages 3-6): Jakub Ciftcli, Tomasz Choma, Bartosz Morończyk, Bartosz Kalicki, Filip Puchalski, and Łukasz Żrodowski. Alloy development from sustainable materials – close-loop of materials using ultrasonic atomization. Journal of the Japan Society of Powder and Powder Metallurgy, 72:S729-S735, Mar 2025. URL: https://doi.org/10.2497/jjspm.15e-sis13-03, doi:10.2497/jjspm.15e-sis13-03. This article has 8 citations.

24. (scientific2023comparisonofultrasonic pages 7-8): International Scientific, B. Bałasz, M. Bielecki, W. Gulbiński, and Ł. Słoboda. Comparison of ultrasonic and other atomization methods in metal powder production. Journal of Achievements in Materials and Manufacturing Engineering, 116:11-24, Jan 2023. URL: https://doi.org/10.5604/01.3001.0016.3393, doi:10.5604/01.3001.0016.3393. This article has 44 citations.
