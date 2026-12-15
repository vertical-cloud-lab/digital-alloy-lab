Question: A university lab plans to screen new aluminum alloy compositions for laser powder bed fusion (LPBF) by casting 10-30 g buttons and lasing single tracks and small multi-track pads on them (200 W single-mode fiber laser, 76 um spot, 0.1-1.0 m/s, cooling rates about 10^6 K/s), then ranking the alloys by solidification cracking. It wants to know which crack-susceptibility predictions to rank against, and what values to expect for its reference alloys before it has a CALPHAD license.

Please review the peer-reviewed literature, with citations, DOIs and quantitative values, on:

1. Published values of Scheil-based solidification-cracking indices for aluminum alloys: Kou's index |dT/d(fs^1/2)| near fs -> 1 (and the fs range used, e.g. 0.87-0.94 or 0.90-0.99), the Clyne-Davies cracking susceptibility coefficient (CSC), the freezing range, and the Rappaz-Drezet-Gremaud criterion. Give the values reported for AlSi10Mg, AlSi7Mg (A357), 6061, 7075, 2024, 5083 or other Al-Mg alloys, 1100 or pure Al, Al-Mg-Sc-Zr (Scalmalloy), Al-Ce and Al-Ce-Mg alloys, Al-Fe, Al-Mn-Cr-Zr or Al-Mn-Mg-Sc-Zr alloys, Al-Cu-Mg-Ag (A20X) and Al-Cu-Ni. Say which database (Thermo-Calc TCAL version, Pandat PanAl, open databases such as COST 507) and model (Scheil, back-diffusion, solute trapping) produced each value, and how much they differ.
2. How well each index ranked actual LPBF crack density or crack length in published studies (for example Al-Si binaries, 7075 with Si or Zr additions, 6061 with Zr, 2024 with Zr or TiB2), including cases where the ranking failed and why (grain morphology, liquation, back-filling by eutectic, solidification velocity effects on partitioning).
3. Measured crack metrics from laser single tracks or laser surface remelting on bulk aluminum alloys: crack count or length per mm of track, crack area fraction, the number of tracks and sections needed for a statistically useful comparison, and whether single-track crack metrics have been correlated with crack density in LPBF builds of the same alloys.
4. The minimum additions reported to make crack-prone alloys crack-free in LPBF (Si in 6061 and 7075, Zr in 7075, 6061 and 2024, Sc+Zr, TiB2, Ti, Ce), and how those additions change the computed indices.

End with a table of reference alloys, their index values (with source and database), their reported LPBF cracking (crack-free, cracks, or crack density), and a recommended index and threshold for ranking new compositions in a laser-remelting screen.

# Solidification-Cracking Indices for Screening Aluminum Alloys in Laser Powder Bed Fusion: A Literature Review

## 1. Published Scheil-Based Solidification-Cracking Indices for Aluminum Alloys

### 1.1 Kou's Crack Susceptibility Index (CSI)

Kou's index is defined as the maximum of |dT/d(f_s^{1/2})| evaluated near the end of solidification. In his original 2015 formulation, Kou calculated the index as an average steepness over the fraction-solid interval 0.87 < f_s < 0.94 (corresponding to 0.933 < f_s^{1/2} < 0.97), but he subsequently acknowledged this range was arbitrary and proposed using the maximum slope up to f_s^{1/2} = 0.99 (i.e., f_s ≈ 0.98) for aluminum alloys (zhang2021predictionofcracking pages 2-3, kou2015asimpleindex pages 1-2, kou2021predictingsusceptibilityto pages 5-8). The calculations used Pandat software with the PanAluminum (PanAl) database and the diffusionless Scheil–Gulliver model (kou2015asimpleindex pages 5-6, kou2015asimpleindex pages 1-2).

Published Kou CSI values for wrought aluminum alloys evaluated up to f_s^{1/2} = 0.99 are: **6061 = 4848 °C, 7075 = 4152 °C, 2024 = 3309 °C, 2014 = 2564 °C, and 2219 = 1649 °C** (kou2021predictingsusceptibilityto pages 8-10, kou2021predictingsusceptibilityto pages 5-8, kou2021predictingsusceptibilityto media 8464119f). This ranking—6061 highest, 2219 lowest—matches observed cracking severity in welding experiments by Dowd and Dudas and Collins (kou2021predictingsusceptibilityto media 8464119f).

A separate calculation by Li et al. (2021, DOI: 10.1007/s11661-020-06073-9) using **Thermo-Calc 2020a with the TCAL6 database** yielded a Kou CSI of **6504 °C for Al7075**, which decreased to 5966 °C after adjusting Zn and Mg content, and further to **3960 °C** after adding 3.74 wt% Si (li2021investigationofsolidification pages 11-12). The difference between the Pandat/PanAl value (4152 °C) and the Thermo-Calc/TCAL6 value (6504 °C) for the same nominal alloy highlights how database choice and exact composition definition affect the absolute index value.

For **binary Al–Si alloys** (diffusionless Scheil, Pandat/PanAl), Hyer et al. (2021, DOI: 10.1016/j.actamat.2021.116698) reported: Al-0.5Si = 5875 °C, Al-1.0Si = 2292 °C, Al-1.5Si = 1324 °C, Al-2.0Si = 945 °C, Al-2.5Si = 734 °C, Al-4.0Si = 449 °C, Al-10Si = 95 °C, and Al-12.6Si ≈ 0 (eutectic) (hyer2021compositiondependentsolidificationcracking pages 3-4, hyer2021compositiondependentsolidificationcracking pages 3-3).

For **Al–Mg–Si–Ti alloys**, Wen et al. (2024, DOI: 10.1080/17452759.2024.2378930) used the **PanAl2022** database and obtained a CSI of **1624 K** for Al-6Mg-2.5Si-0.7Ti (equivalent to AA6061 + 5Mg + 2Si + 0.7Ti), compared to the high susceptibility of unmodified AA6061 (wen2024calphadaideddesign pages 3-4).

Jordan (2026) used **Thermo-Calc TCAL9** with both classic Scheil and solute-trapping Scheil modes and evaluated CSI as the maximum slope over 0.64 ≤ f_s ≤ 0.96 for all alloy systems (jordan2026acomprehensivehot pages 49-54).

No published Kou CSI values were located for **AlSi10Mg** (multicomponent), **Scalmalloy (Al–Mg–Sc–Zr)**, **Al–Ce alloys**, **Al–Fe**, **Al–Mn–Cr–Zr**, or **Al–Cu–Ni** in the peer-reviewed literature surveyed. These alloys would require dedicated CALPHAD calculations.

### 1.2 Clyne–Davies Cracking Susceptibility Coefficient (CSC)

The CSC is defined as the ratio of the crack-vulnerable time to the stress-relief time. Zhang et al. (2021, DOI: 10.3390/met11091479) defined CSC = t_v / t_R, where t_v is the time for solidification from 90% to 99% solid and t_R is the time from 40% to 90% solid (zhang2021predictionofcracking pages 1-2, zhang2021predictionofcracking pages 3-5). Jordan (2026) similarly defined CSC = (t_{0.99} − t_{0.9}) / (t_{0.9} − t_{0.4}), computed using TCAL9, and found that CSC was the **worst-performing index** for aluminum alloys, achieving only **60% balanced accuracy** at a threshold of 0.23 (jordan2026acomprehensivehot pages 44-49, jordan2026acomprehensivehot pages 49-54, jordan2026acomprehensivehot pages 54-60). No alloy-specific CSC values for individual aluminum alloys (e.g., 6061, 7075) were numerically reported in the accessible texts.

### 1.3 Freezing Range (ΔT)

The solidification temperature range depends strongly on the f_s bounds chosen. Using Scheil–Gulliver and **Thermo-Calc TCAL2** with ΔT defined between f_s = 0.80 and f_s = 0.97, Dreano et al. (2022, DOI: 10.1016/j.addma.2022.102876) reported: **AlSi10Mg ≈ 20 °C, 6061 ≈ 60 °C, 7075 ≈ 100 °C** (dreano2022computationaldesignof pages 4-6). Sonawane (2021) reported full Scheil freezing ranges of approximately **30 °C for AlSi10Mg, 132 °C for 6061, and 175 °C for 7075** (sonawane2021structuralaluminumalloy pages 56-60). The Wen et al. (2024) calculation using PanAl2022 gave **96.0 °C** for AA6061 and **60.7 °C** for the modified Al-6Mg-2.5Si-0.7Ti alloy (wen2024calphadaideddesign pages 3-4). Li et al. (2021) using TCAL6 obtained ~190 °C for 7075 and ~281 °C for Si-modified 7075, illustrating that freezing range alone can **mis-rank** alloys: the Si-modified 7075 has a wider range but lower cracking susceptibility (sonawane2021structuralaluminumalloy pages 60-63, li2021investigationofsolidification pages 11-12).

Jordan (2026) validated ΔT as an index across 101 aluminum alloy compositions (TCAL9) and found a balanced accuracy of **69.7%** at a threshold between **59–79 K** (jordan2026acomprehensivehot pages 54-60).

### 1.4 Rappaz–Drezet–Gremaud (RDG) Criterion

The RDG model calculates a critical strain rate or pressure drop in the mushy zone, incorporating thermal gradient G, solidification velocity v, and the f_s(T) solidification path (sonawane2021structuralaluminumalloy pages 60-63, wu2025advancesincrack pages 9-12). It is physically more rigorous than Kou's index but requires process-specific inputs.

Wimmer et al. (2024, DOI: 10.1007/s40964-023-00523-7) applied the RDG model to **AA7075 and 7075 + 2/4/6 wt% Si** using **Thermo-Calc TCAL2** solidification paths and SPH-simulated temperature gradients. Both RDG and Kou models correctly predicted the **decrease in hot cracking susceptibility with increasing Si content** and RDG additionally predicted the **spatial location** of cracks in the melt pool center (wimmer2024experimentalandnumerical pages 6-9, wimmer2024experimentalandnumerical pages 9-11).

Del Guercio et al. (2024, DOI: 10.1007/s43939-024-00154-x) applied RDG to **single laser tracks on AA2024** substrates, using a critical pressure drop of 176 MPa for crack initiation (guercio2024experimentalandcomputational pages 7-10). The model correctly predicted that larger pulse distances (PD45, PD60) produced higher Δp_max and exhibited hot cracks, while smaller pulse distances (PD15, PD30) stayed below the threshold in single tracks (guercio2024experimentalandcomputational pages 10-13).

## 2. Correlation Between Indices and Actual LPBF Crack Density

### 2.1 Systematic Validation

The most comprehensive validation was performed by Jordan (2026) across **101 aluminum alloy compositions** from 128 published studies, using binary crack/no-crack classification against four indices computed with TCAL9 (jordan2026acomprehensivehot pages 49-54, jordan2026acomprehensivehot pages 54-60):

- **CSI (Kou, classic Scheil)**: 70.3% balanced accuracy, threshold 1468–1664 °C
- **CSI (Kou, solute-trapping Scheil)**: 80.4% balanced accuracy, threshold 2212 °C
- **ΔT (classic Scheil)**: 69.7%, threshold 59–79 K
- **HCS (combining CSC × ΔT × grain size)**: 69.7%, threshold 0.12–0.15
- **CSC (Clyne–Davies, classic)**: 60%, threshold 0.23

The CSI model using classic Scheil was recommended as the primary screening index for aluminum alloys because it minimized false positives while achieving the highest accuracy (jordan2026acomprehensivehot pages 54-60).

### 2.2 Successes

Kou's index correctly ranked wrought alloys 6061 > 7075 > 2024 > 2014 > 2219 in susceptibility, matching welding experiments (kou2021predictingsusceptibilityto pages 8-10, kou2021predictingsusceptibilityto media 8464119f). For Al-Si binaries, the Scheil-based prediction correctly identified crack-free compositions (≥4 wt% Si) and high-susceptibility compositions (0.5–2.0 wt% Si), although the peak susceptibility was predicted at 0.5 wt% Si while experimental maximum crack density was at 1.0–2.0 wt% Si (hyer2021compositiondependentsolidificationcracking pages 5-7, hyer2021compositiondependentsolidificationcracking pages 7-9). Wimmer et al. (2024) showed both Kou and RDG models correctly predicted the ≈65% decrease in susceptibility when adding 2 wt% Si to 7075 (wimmer2024experimentalandnumerical pages 9-11).

### 2.3 Failures and Limitations

**Back-diffusion/solute trapping**: The diffusionless Scheil model predicts peak cracking at 0.5 wt% Si in Al-Si, but accounting for back-diffusion (parameter α ≈ 10⁻⁴ to 10⁻³ at LPBF cooling rates of 10⁵–10⁷ K/s) shifts the peak to ~1.0 wt% Si, matching experiments (hyer2021effectsofalloy pages 4-6, hyer2021compositiondependentsolidificationcracking pages 5-7, hyer2021compositiondependentsolidificationcracking pages 7-9). For Al–Mg binaries, even α = 0.05 drastically reduced the calculated susceptibility (hyer2021effectsofalloy pages 4-6).

**Grain morphology/inoculation**: Kou's index cannot capture the crack-eliminating effect of grain refiners such as Zr, Sc, Ti, or TiB₂, because these modify grain morphology (columnar-to-equiaxed transition) without substantially changing the terminal solidification path (guercio2022crackingbehaviourof pages 33-39, oyedeji2026processingtheunprocessable pages 6-7). For example, 1 wt% Zr addition to 7075 made it crack-free via Al₃Zr nucleation, but a Scheil calculation would show a negligible change in the T–f_s curve (yu2022processingandcharacterization pages 1-2).

**Liquation cracking**: Wimmer et al. (2024) found evidence of liquation cracking in 7075 (segregation of Cu, Mg, Zn, Si at crack flanks, absence of back-filling), which is distinct from solidification cracking and is not predicted by Kou's or Clyne–Davies criteria (wimmer2024experimentalandnumerical pages 9-11).

**Eutectic back-filling**: Li et al. (2021) demonstrated that the Si-modified 7075 (3.74 wt% Si) had a **wider** freezing range (281 °C vs 190 °C) than unmodified 7075 yet was crack-free, because eutectic Al/Si and Mg₂Si phases provided effective liquid back-feeding and grain refinement. This is a case where the freezing range **failed as a predictor** while the reduced Kou CSI (3960 vs 6504 °C) correctly indicated improvement (li2021investigationofsolidification pages 11-12).

## 3. Measured Crack Metrics from Single Tracks and Laser Remelting

### 3.1 Single-Track Studies

Del Guercio et al. (2024) produced **single laser tracks on AA2024 disk substrates** (10 mm diameter, 0.5 mm thick) using a 200 W pulsed Yb laser with an 80 µm spot and varying pulse distances (15–60 µm). Cracks were observed in tracks at PD45 and PD60 but not at PD15 and PD30 (guercio2024experimentalandcomputational pages 5-7). However, when PBF-LB cubic samples were fabricated at PD30, significant cracking was observed, attributed to the much larger number of vulnerable regions and high-angle grain boundaries produced by overlapping hundreds of tracks (guercio2024experimentalandcomputational pages 10-13). This demonstrates that **single-track screens underestimate crack severity relative to full LPBF builds**.

Wimmer et al. (2024) examined **single tracks of AA7075** with a 300 W laser and 40 µm spot radius at velocities of 225–800 mm/s. Hot cracks were observed in the **center of single tracks** (wimmer2024experimentalandnumerical pages 6-9).

### 3.2 Multi-Track and Build Crack Densities

For LPBF-built **AA2024**, Del Guercio et al. (2022, DOI: 10.1016/j.addma.2022.102776) reported crack densities of **2.6 ± 0.4 mm/mm² (high energy) and 1.5 ± 0.3 mm/mm² (low energy)**, measured as crack length per area (guercio2022crackingbehaviourof pages 1-7).

For **6061** multi-track pads on bulk substrates (50 µm hatch spacing), Sonawane (2021) measured **15–37 cracks/mm²** over 700 × 550 µm² cross-sectional areas (sonawane2021structuralaluminumalloy pages 227-231).

### 3.3 Statistical Sampling Requirements

Hyer et al. (2021) used **five optical micrographs with five 1000-µm lines each** (25 total line intersections, ~25 mm cumulative line length) per sample for linear-intercept crack-density measurement (hyer2021compositiondependentsolidificationcracking pages 3-4). Yu et al. (2022) cautioned that 2D measurements may differ from 3D crack populations (yu2022processingandcharacterization pages 3-6). For the lab's planned screening, a minimum of **5 metallographic cross-sections per alloy per condition**, with at least 5 measurement lines per section, would be appropriate based on published practice.

## 4. Minimum Additions for Crack-Free LPBF

### 4.1 Silicon Additions

- **7075 + 3.74 wt% Si**: Crack-free, 99.94% density by µ-CT; Kou CSI reduced from 6504 to 3960 °C (TCAL6) (li2021investigationofsolidification pages 11-12, li2021investigationofsolidification pages 7-9).
- **7075 + ≥4 wt% Si**: Crack-free in 5 × 5 × 0.5 mm³ cuboids; Kou CSI decreased ~65% (TCAL2) (wimmer2024experimentalandnumerical pages 6-9, wimmer2024experimentalandnumerical pages 9-11).
- **5083 + 7 wt% AlSi10Mg powder**: Eliminated solidification cracks >200 µm; grain refinement ~40% (hyer2021effectsofalloy pages 6-7).

### 4.2 Zirconium Additions

- **7075 + 1 wt% Zr**: Crack-free at high volumetric energy density; 0.3 wt% Zr was insufficient (yu2022processingandcharacterization pages 1-2).
- **6061 + 1 wt% Zr**: Crack-free and dense after parameter optimization (dixit2022laseradditivemanufacturing pages 16-18).
- **5083 + 0.7 wt% Zr**: Nearly fully dense and crack-free at optimized parameters (200–350 W, optimized speed); cracking returned at faster scan speeds (hyer2021effectsofalloy pages 4-6, hyer2021effectsofalloy pages 6-7).

### 4.3 Titanium, Scandium, and TiB₂

- **6061 + 5Mg + 2Si + 0.77Ti**: Crack-free, 99.8% dense; CSI = 1624 K (PanAl2022). The vulnerable-zone ΔT (f_s = 0.90–0.94) was reduced from 19.7 °C to 0.9 °C (wen2024calphadaideddesign pages 3-4, wen2024calphadaideddesign pages 4-6).
- **Scalmalloy (Al-4.5Mg-0.7Sc-0.3Zr)**: Inherently crack-free in LPBF due to Al₃(Sc,Zr) primary nucleation and equiaxed grain formation (zhdanov2026towardindustrialadoption pages 13-13).
- **2024-type + 1.3 wt% Zr + 3 wt% TiB₂**: Reported as a modified composition achieving printability (dixit2022laseradditivemanufacturing pages 15-16).
- **7075 + 4 wt% Si + 2 wt% TiB₂**: Produced crack-free Al-7xxx with fully equiaxed microstructure (li2024additivemanufacturingof pages 38-42).

### 4.4 Cerium

Al–Ce alloys (e.g., Al–8Ce, Al–Ce–Mg) are intrinsically crack-resistant due to the near-eutectic solidification path at low Ce content (eutectic at ~10 wt% Ce) and the formation of thermally stable Al₁₁Ce₃ intermetallics. No solidification cracks have been observed across a wide range of compositions and LPBF parameters in the literature surveyed. Specific Kou CSI values for Al–Ce alloys were not located in the peer-reviewed literature.

## 5. Recommended Index and Screening Strategy

The following figure from Kou (2021, DOI: 10.3390/met11091442) illustrates the correspondence between computed Kou CSI values and experimentally observed cracking severity for wrought aluminum alloys (kou2021predictingsusceptibilityto media 8464119f):

Based on the systematic validation by Jordan (2026) across 101 aluminum alloy compositions, **Kou's CSI (classic Scheil–Gulliver) is recommended as the primary screening index**, with the freezing range ΔT as a secondary descriptor (jordan2026acomprehensivehot pages 54-60). Key guidelines for the lab's screening program:

1. **Choose one database and stick with it.** Values from TCAL2, TCAL6, TCAL9, PanAl, and PanAl2022 are **not interchangeable**. The 7075 CSI is 4152 °C (PanAl) versus 6504 °C (TCAL6) for the same nominal alloy (kou2021predictingsusceptibilityto pages 8-10, li2021investigationofsolidification pages 11-12).

2. **Use a consistent f_s evaluation range.** The recommended range is maximum slope over 0.64 ≤ f_s ≤ 0.96, which captures the crack-vulnerable period while excluding early-stage features (jordan2026acomprehensivehot pages 49-54). Archive results for f_s^{1/2} = 0.99 for comparison with Kou's original literature values.

3. **Apply the threshold cautiously.** For classic Scheil with TCAL9: CSI < ~1500 °C → low crack risk; CSI 1500–1700 °C → transition; CSI > 1700 °C → high crack risk. The solute-trapping threshold is higher (~2212 °C) but requires scan speed input (jordan2026acomprehensivehot pages 54-60).

4. **Supplement with experimental validation.** Kou's CSI cannot predict the beneficial effect of grain refiners (Zr, Sc, Ti, TiB₂, Ce), which operate through microstructural mechanisms (columnar-to-equiaxed transition, heterogeneous nucleation) not captured by the thermodynamic solidification path (guercio2022crackingbehaviourof pages 33-39, yu2022processingandcharacterization pages 1-2). For alloys relying on inoculation, the CSI should be evaluated on the matrix composition excluding the inoculant effect on nucleation.

5. **Account for single-track vs. build severity.** Single tracks and multi-track pads on cast buttons will **underestimate** crack severity compared to full LPBF builds, because full builds accumulate more high-angle grain boundaries and thermal cycling (guercio2024experimentalandcomputational pages 10-13). The ranking should still be valid, but a composition that is marginally crack-free in single tracks may crack in builds.

The comprehensive reference table below summarizes published index values, databases, and LPBF cracking status for benchmark aluminum alloys:

| Alloy | Kou CSI (°C or K) | $f_s$ range used | $\Delta T$ freezing range (°C) | Database / model | Reported LPBF cracking status | Source |
|---|---:|---|---:|---|---|---|
| AlSi10Mg | NR | Near terminal solidification | ≈20 ($f_s=0.80$–0.97); ≈30 full range | Thermo-Calc TCAL2, Scheil–Gulliver; full-range source did not identify database | Generally crack-free / printable | Dreano et al. 2022, DOI: 10.1016/j.addma.2022.102876; Sonawane 2021 (dreano2022computationaldesignof pages 4-6, sonawane2021structuralaluminumalloy pages 56-60) |
| 6061 | 4,848 | Maximum up to $\sqrt{f_s}=0.99$ ($f_s\approx0.980$) | ≈60 ($f_s=0.80$–0.97); ≈132 full range; 96 in another PanAl calculation | Pandat/PanAluminum, Scheil; Thermo-Calc TCAL2 for restricted $\Delta T$; PanAl2022 for 96°C | Cracks; millimetre-scale cracks reported; multi-track pads gave 15–37 cracks/mm² | Kou 2021, DOI: 10.3390/met11091442; Dreano et al. 2022, DOI: 10.1016/j.addma.2022.102876; Wen et al. 2024, DOI: 10.1080/17452759.2024.2378930 (kou2021predictingsusceptibilityto pages 8-10, kou2021predictingsusceptibilityto pages 5-8, sonawane2021structuralaluminumalloy pages 227-231, dreano2022computationaldesignof pages 4-6, wen2024calphadaideddesign pages 3-4, wen2024calphadaideddesign pages 4-6) |
| 7075 | 4,152; 6,504 in a different TCAL6 calculation/composition convention | Maximum near $\sqrt{f_s}=0.95$ or terminal maximum near 1 | ≈100 ($f_s=0.80$–0.97); ≈175 full range; ≈190 in TCAL6 study | Pandat/PanAluminum, Scheil (4,152); Thermo-Calc TCAL6, Scheil (6,504); TCAL2 for restricted $\Delta T$ | Severe, interconnected cracks extending through builds | Kou 2015/2021; Li et al. 2021, DOI: 10.1007/s11661-020-06073-9; Dreano et al. 2022, DOI: 10.1016/j.addma.2022.102876 (kou2021predictingsusceptibilityto pages 8-10, kou2015asimpleindex pages 7-8, li2021investigationofsolidification pages 3-4, li2021investigationofsolidification pages 7-9, li2021investigationofsolidification pages 11-12, dreano2022computationaldesignof pages 4-6, sonawane2021structuralaluminumalloy pages 56-60) |
| 2024 | 3,309 | Maximum near $\sqrt{f_s}=0.95$; later formulation up to 0.99 | NR | Pandat/PanAluminum, Scheil | Severe cracks; reported build crack density 1.5 ± 0.3 to 2.6 ± 0.4 mm/mm² | Kou 2015/2021; Del Guercio et al. 2022, DOI: 10.1016/j.addma.2022.102776 (kou2021predictingsusceptibilityto pages 8-10, kou2015asimpleindex pages 7-8, guercio2022crackingbehaviourof pages 1-7, guercio2022crackingbehaviourof pages 33-39) |
| 2014 | 2,564 | Maximum up to $\sqrt{f_s}=0.99$ | NR | Pandat/PanAluminum, Scheil | Susceptible in welding ranking; quantitative LPBF status NR | Kou 2021, DOI: 10.3390/met11091442 (kou2021predictingsusceptibilityto pages 8-10, kou2021predictingsusceptibilityto media 8464119f) |
| 2219 | 1,649 | Maximum up to $\sqrt{f_s}=0.99$ | NR | Pandat/PanAluminum, Scheil | Relatively good weldability; LPBF crack density NR | Kou 2021, DOI: 10.3390/met11091442 (kou2021predictingsusceptibilityto pages 8-10, kou2021predictingsusceptibilityto pages 5-8, kou2021predictingsusceptibilityto media 8464119f) |
| 5083 | Binary Al–Mg prediction peaks near 4.5 wt.% Mg; exact multicomponent CSI NR | Terminal maximum before eutectic | NR | Diffusionless Scheil; modified Scheil/back-diffusion parameter $\alpha$ also evaluated | Cracks across tested parameters; cracks ≥200 µm reported in one study | Hyer et al. 2021, DOI: 10.1007/s11669-020-00844-y; Böhm et al. 2022, DOI: 10.3390/ma15020572 (hyer2021effectsofalloy pages 4-6, hyer2021effectsofalloy pages 6-7) |
| Al–0.5Si | 5,874.82 | Terminal maximum before eutectic | NR | Binary Scheil–Gulliver, no solid diffusion | Hairline cracks observed, but difficult to quantify; model overpredicted relative to 1–2Si | Hyer et al. 2021, DOI: 10.1016/j.actamat.2021.116698 (hyer2021compositiondependentsolidificationcracking pages 5-7, hyer2021compositiondependentsolidificationcracking pages 7-9, hyer2021compositiondependentsolidificationcracking pages 3-3) |
| Al–1.0Si | 2,292.17 | Terminal maximum before eutectic | NR | Binary Scheil–Gulliver, no solid diffusion | High LPBF crack density; experimentally near maximum susceptibility | Hyer et al. 2021, DOI: 10.1016/j.actamat.2021.116698 (hyer2021compositiondependentsolidificationcracking pages 5-7, hyer2021compositiondependentsolidificationcracking pages 7-9, hyer2021compositiondependentsolidificationcracking pages 3-3) |
| Al–2.0Si | 944.74 | Terminal maximum before eutectic | NR | Binary Scheil–Gulliver, no solid diffusion | High LPBF crack density despite lower calculated CSI | Hyer et al. 2021, DOI: 10.1016/j.actamat.2021.116698 (hyer2021compositiondependentsolidificationcracking pages 3-4, hyer2021compositiondependentsolidificationcracking pages 5-7, hyer2021compositiondependentsolidificationcracking pages 7-9, hyer2021compositiondependentsolidificationcracking pages 3-3) |
| Al–4.0Si | 449.00 | Terminal maximum before eutectic | NR | Binary Scheil–Gulliver, no solid diffusion | No significant cracking reported in optimized LPBF cubes | Hyer et al. 2021, DOI: 10.1016/j.actamat.2021.116698 (hyer2021compositiondependentsolidificationcracking pages 3-4, hyer2021compositiondependentsolidificationcracking pages 5-7, hyer2021compositiondependentsolidificationcracking pages 3-3) |
| Al–10Si | 94.53 | Terminal maximum before eutectic | NR | Binary Scheil–Gulliver, no solid diffusion | Expected crack-resistant; behavior consistent with printable AlSi10Mg class | Hyer et al. 2021, DOI: 10.1016/j.actamat.2021.116698 (hyer2021compositiondependentsolidificationcracking pages 3-4) |
| Al–12.6Si | 0 | Eutectic composition; no terminal slope interval | ≈0 at equilibrium eutectic | Binary Scheil–Gulliver | Crack-free / dense after parameter optimization | Hyer et al. 2021, DOI: 10.1016/j.actamat.2021.116698 (hyer2021compositiondependentsolidificationcracking pages 3-4, hyer2021compositiondependentsolidificationcracking pages 5-7) |
| 7075 + Zn/Mg adjustment | 5,966 | Near $\sqrt{f_s}=1$ | NR | Thermo-Calc 2020a, TCAL6, Scheil | Intermediate calculated susceptibility; experimental crack-free condition not established for this adjustment alone | Li et al. 2021, DOI: 10.1007/s11661-020-06073-9 (li2021investigationofsolidification pages 3-4, li2021investigationofsolidification pages 11-12, li2021investigationofsolidification pages 14-15) |
| 7075 + 3.74Si | 3,960 | Near $\sqrt{f_s}=1$ | ≈281 full range | Thermo-Calc 2020a, TCAL6, Scheil | Crack-free; 99.94% relative density by micro-CT | Li et al. 2021, DOI: 10.1007/s11661-020-06073-9 (li2021investigationofsolidification pages 3-4, li2021investigationofsolidification pages 7-9, li2021investigationofsolidification pages 11-12) |
| 7075 + 4Si | ≈65% below unmodified 7075; absolute value NR | Maximum to $\sqrt{f_s}=0.97$ ($f_s\approx0.941$) | NR | Thermo-Calc 2022a, TCAL2, Scheil; Kou and RDG models | Considered crack-free in the reported 5 × 5 × 0.5 mm³ builds | Wimmer et al. 2024, DOI: 10.1007/s40964-023-00523-7 (wimmer2024experimentalandnumerical pages 5-6, wimmer2024experimentalandnumerical pages 6-9, wimmer2024experimentalandnumerical pages 9-11) |
| 6061 + 1Zr | NR; thermodynamic CSI alone does not capture Al₃Zr nucleation | NR | NR | Grain-refinement treatment; computed index NR | Crack-free reported after parameter optimization | Mehta et al. 2021, DOI: 10.1016/j.addma.2021.101966; review summary (dixit2022laseradditivemanufacturing pages 16-18) |
| 6061 + 5Mg + 2Si + 0.7Ti | 1,624.1 | Near $\sqrt{f_s}=0.99$ | 60.7; vulnerable-zone $\Delta T_{0.90-0.94}=0.9$ versus 19.7 for 6061 | PanAl2022, Scheil–Gulliver; nominal design Al–6Mg–2.5Si–0.7Ti, measured Ti ≈0.77 wt.% | Crack-free / 99.8% dense; fine equiaxed grains | Wen et al. 2024, DOI: 10.1080/17452759.2024.2378930 (wen2024calphadaideddesign pages 3-4, wen2024calphadaideddesign pages 4-6) |
| 7075 + 1Zr | NR; grain refinement is not represented reliably by composition-only CSI | NR | NR | Elemental-Zr modification; CALPHAD index NR | Crack-free at sufficiently high volumetric energy density; 0.3Zr retained more cracking | Yu et al. 2022, DOI: 10.18063/msam.v1i1.4 (yu2022processingandcharacterization pages 1-2) |
| 5083 + 0.7Zr | NR | NR | NR | Scheil/back-diffusion discussion; Zr promotes primary Al₃Zr nucleation | Nearly fully dense and crack-free at optimum parameters; cracking returned at faster scan speeds | Hyer et al. 2021, DOI: 10.1007/s11669-020-00844-y (hyer2021effectsofalloy pages 4-6, hyer2021effectsofalloy pages 6-7) |
| Scalmalloy / Al–Mg–Sc–Zr | NR | NR | NR | Composition typically 4–4.9Mg–0.6–0.8Sc–0.2–0.5Zr; Al₃(Sc,Zr) nucleation dominates | Generally crack-free in optimized LPBF | Belelli et al. 2022, DOI: 10.1016/j.jallcom.2022.166519; Lu et al. 2023, DOI: 10.3390/cryst13060913 (zhdanov2026towardindustrialadoption pages 13-13) |
| Pure Al / nominal 1100 | ≈0 for compositionally pure Al; no published value located for commercial 1100 | Not applicable for isothermal pure-metal freezing | ≈0 for pure Al; 1100 depends on impurities | Pure-component equilibrium/Scheil limit; commercial 1100 not equivalent to pure Al | Expected intrinsically low solidification-cracking susceptibility; quantitative LPBF crack metric NR | Thermodynamic limiting case; no alloy-specific peer-reviewed value located in reviewed sources |
| **Recommended screen threshold** | **Classic Scheil: low risk <≈1,500; transition ≈1,500–1,700; high risk >≈1,700. Solute-trapping comparison: threshold ≈2,212** | **Use one fixed definition, preferably maximum slope over $0.64\le f_s\le0.96$; also archive Kou’s maximum to $\sqrt{f_s}=0.99$ for literature comparison** | **Classic-Scheil transition ≈59–79 K; use only as a secondary descriptor** | **Thermo-Calc TCAL9 validation set: classic and solute-trapping Scheil. Do not mix numerical thresholds across TCAL, PanAl, $f_s$ windows, or alloy compositions** | **CSI-classic achieved 70.3% balanced accuracy for 101 Al cases; CSI-solute-trapping achieved 80.4% for 87 cases. Confirm rankings experimentally because inoculation, HAGBs, liquation and eutectic back-filling are omitted** | Jordan 2026 validation (jordan2026acomprehensivehot pages 49-54, jordan2026acomprehensivehot pages 54-60) |


*Table: Reference values for Kou CSI, freezing interval, CALPHAD method, and observed LPBF cracking across benchmark and modified aluminum alloys. The final row provides internally consistent screening thresholds while emphasizing that values from different databases and solid-fraction windows are not interchangeable.*


References

1. (zhang2021predictionofcracking pages 2-3): Fan Zhang, Songmao Liang, Chuan Zhang, Shuanglin Chen, Duchao Lv, Weisheng Cao, and Sindo Kou. Prediction of cracking susceptibility of commercial aluminum alloys during solidification. Metals, 11:1479, Sep 2021. URL: https://doi.org/10.3390/met11091479, doi:10.3390/met11091479. This article has 32 citations.

2. (kou2015asimpleindex pages 1-2): S Kou. A simple index for predicting the susceptibility to solidification cracking. Unknown journal, 2015.

3. (kou2021predictingsusceptibilityto pages 5-8): Sindo Kou. Predicting susceptibility to solidification cracking and liquation cracking by calphad. Metals, 11:1442, Sep 2021. URL: https://doi.org/10.3390/met11091442, doi:10.3390/met11091442. This article has 61 citations.

4. (kou2015asimpleindex pages 5-6): S Kou. A simple index for predicting the susceptibility to solidification cracking. Unknown journal, 2015.

5. (kou2021predictingsusceptibilityto pages 8-10): Sindo Kou. Predicting susceptibility to solidification cracking and liquation cracking by calphad. Metals, 11:1442, Sep 2021. URL: https://doi.org/10.3390/met11091442, doi:10.3390/met11091442. This article has 61 citations.

6. (kou2021predictingsusceptibilityto media 8464119f): Sindo Kou. Predicting susceptibility to solidification cracking and liquation cracking by calphad. Metals, 11:1442, Sep 2021. URL: https://doi.org/10.3390/met11091442, doi:10.3390/met11091442. This article has 61 citations.

7. (li2021investigationofsolidification pages 11-12): Guichuan Li, Suraj Dinkar Jadhav, Arturo Martín, Maria L. Montero-Sistiaga, Jeroen Soete, Maria San Sebastian, Carmen M. Cepeda-Jiménez, and Kim Vanmeensel. Investigation of solidification and precipitation behavior of si-modified 7075 aluminum alloy fabricated by laser-based powder bed fusion. Metallurgical and Materials Transactions A, 52:194-210, Nov 2020. URL: https://doi.org/10.1007/s11661-020-06073-9, doi:10.1007/s11661-020-06073-9. This article has 88 citations.

8. (hyer2021compositiondependentsolidificationcracking pages 3-4): Holden Hyer, Le Zhou, Abhishek Mehta, Sharon Park, Thinh Huynh, Shutao Song, Yuanli Bai, Kyu Cho, Brandon McWilliams, and Yongho Sohn. Composition-dependent solidification cracking of aluminum-silicon alloys during laser powder bed fusion. Acta Materialia, 208:116698, Apr 2021. URL: https://doi.org/10.1016/j.actamat.2021.116698, doi:10.1016/j.actamat.2021.116698. This article has 263 citations and is from a highest quality peer-reviewed journal.

9. (hyer2021compositiondependentsolidificationcracking pages 3-3): Holden Hyer, Le Zhou, Abhishek Mehta, Sharon Park, Thinh Huynh, Shutao Song, Yuanli Bai, Kyu Cho, Brandon McWilliams, and Yongho Sohn. Composition-dependent solidification cracking of aluminum-silicon alloys during laser powder bed fusion. Acta Materialia, 208:116698, Apr 2021. URL: https://doi.org/10.1016/j.actamat.2021.116698, doi:10.1016/j.actamat.2021.116698. This article has 263 citations and is from a highest quality peer-reviewed journal.

10. (wen2024calphadaideddesign pages 3-4): Taotao Wen, Zhicheng Li, Jianying Wang, Feipeng Yang, Mengzhen Zhu, Yimou Luo, Lijun Zhang, Zhilin Liu, Dong Qiu, Hailin Yang, and Shouxun Ji. Calphad aided design of a crack-free al-mg-si-ti alloy with high strength: heterogeneous nucleation and eutectic filling during additive manufacturing. Virtual and Physical Prototyping, Jul 2024. URL: https://doi.org/10.1080/17452759.2024.2378930, doi:10.1080/17452759.2024.2378930. This article has 38 citations and is from a peer-reviewed journal.

11. (jordan2026acomprehensivehot pages 49-54): AM Jordan. A comprehensive hot cracking model development coupling calphad with machine learning. Unknown journal, 2026.

12. (zhang2021predictionofcracking pages 1-2): Fan Zhang, Songmao Liang, Chuan Zhang, Shuanglin Chen, Duchao Lv, Weisheng Cao, and Sindo Kou. Prediction of cracking susceptibility of commercial aluminum alloys during solidification. Metals, 11:1479, Sep 2021. URL: https://doi.org/10.3390/met11091479, doi:10.3390/met11091479. This article has 32 citations.

13. (zhang2021predictionofcracking pages 3-5): Fan Zhang, Songmao Liang, Chuan Zhang, Shuanglin Chen, Duchao Lv, Weisheng Cao, and Sindo Kou. Prediction of cracking susceptibility of commercial aluminum alloys during solidification. Metals, 11:1479, Sep 2021. URL: https://doi.org/10.3390/met11091479, doi:10.3390/met11091479. This article has 32 citations.

14. (jordan2026acomprehensivehot pages 44-49): AM Jordan. A comprehensive hot cracking model development coupling calphad with machine learning. Unknown journal, 2026.

15. (jordan2026acomprehensivehot pages 54-60): AM Jordan. A comprehensive hot cracking model development coupling calphad with machine learning. Unknown journal, 2026.

16. (dreano2022computationaldesignof pages 4-6): Alixe Dreano, Julien Favre, Christophe Desrayaud, Pauline Chanin-Lambert, Andreas Wimmer, and Michael F. Zaeh. Computational design of a crack-free aluminum alloy for additive manufacturing. Additive Manufacturing, 55:102876, Jul 2022. URL: https://doi.org/10.1016/j.addma.2022.102876, doi:10.1016/j.addma.2022.102876. This article has 51 citations and is from a highest quality peer-reviewed journal.

17. (sonawane2021structuralaluminumalloy pages 56-60): Akash Arun Sonawane. Structural aluminum alloy processed by laser powder bed fusion (l-pbf) : a fundamental understanding of cracking. Unknown journal, 2021. URL: https://doi.org/10.70675/b76c3001z60daz4747zb50bzf30f70232dcd, doi:10.70675/b76c3001z60daz4747zb50bzf30f70232dcd.

18. (sonawane2021structuralaluminumalloy pages 60-63): Akash Arun Sonawane. Structural aluminum alloy processed by laser powder bed fusion (l-pbf) : a fundamental understanding of cracking. Unknown journal, 2021. URL: https://doi.org/10.70675/b76c3001z60daz4747zb50bzf30f70232dcd, doi:10.70675/b76c3001z60daz4747zb50bzf30f70232dcd.

19. (wu2025advancesincrack pages 9-12): Huabo Wu, Jialiao Zhou, Lan Huang, Zi Wang, Liming Tan, Jin Lv, and Feng Liu. Advances in crack formation mechanisms, evaluation models, and compositional strategies for additively manufactured nickel-based superalloys. Computer Modeling in Engineering &amp; Sciences, 143:2675-2709, Jan 2025. URL: https://doi.org/10.32604/cmes.2025.064854, doi:10.32604/cmes.2025.064854. This article has 23 citations.

20. (wimmer2024experimentalandnumerical pages 6-9): Andreas Wimmer, Hannes Panzer, Christopher Zoeller, Stefan Adami, Nikolaus A. Adams, and Michael F. Zaeh. Experimental and numerical investigations of the hot cracking susceptibility during the powder bed fusion of aa 7075 using a laser beam. Progress in Additive Manufacturing, 9:1589-1603, Oct 2023. URL: https://doi.org/10.1007/s40964-023-00523-7, doi:10.1007/s40964-023-00523-7. This article has 25 citations and is from a peer-reviewed journal.

21. (wimmer2024experimentalandnumerical pages 9-11): Andreas Wimmer, Hannes Panzer, Christopher Zoeller, Stefan Adami, Nikolaus A. Adams, and Michael F. Zaeh. Experimental and numerical investigations of the hot cracking susceptibility during the powder bed fusion of aa 7075 using a laser beam. Progress in Additive Manufacturing, 9:1589-1603, Oct 2023. URL: https://doi.org/10.1007/s40964-023-00523-7, doi:10.1007/s40964-023-00523-7. This article has 25 citations and is from a peer-reviewed journal.

22. (guercio2024experimentalandcomputational pages 7-10): G. Del Guercio, S. Faron, D. G. McCartney, S. Robertson, N. T. Aboulkhair, C. Tuck, A. T. Clare, and M. Simonelli. Experimental and computational studies on hot cracking in single laser tracks of aluminium alloy aa2024 and related implications for laser powder bed fusion. Discover Materials, Nov 2024. URL: https://doi.org/10.1007/s43939-024-00154-x, doi:10.1007/s43939-024-00154-x. This article has 6 citations.

23. (guercio2024experimentalandcomputational pages 10-13): G. Del Guercio, S. Faron, D. G. McCartney, S. Robertson, N. T. Aboulkhair, C. Tuck, A. T. Clare, and M. Simonelli. Experimental and computational studies on hot cracking in single laser tracks of aluminium alloy aa2024 and related implications for laser powder bed fusion. Discover Materials, Nov 2024. URL: https://doi.org/10.1007/s43939-024-00154-x, doi:10.1007/s43939-024-00154-x. This article has 6 citations.

24. (hyer2021compositiondependentsolidificationcracking pages 5-7): Holden Hyer, Le Zhou, Abhishek Mehta, Sharon Park, Thinh Huynh, Shutao Song, Yuanli Bai, Kyu Cho, Brandon McWilliams, and Yongho Sohn. Composition-dependent solidification cracking of aluminum-silicon alloys during laser powder bed fusion. Acta Materialia, 208:116698, Apr 2021. URL: https://doi.org/10.1016/j.actamat.2021.116698, doi:10.1016/j.actamat.2021.116698. This article has 263 citations and is from a highest quality peer-reviewed journal.

25. (hyer2021compositiondependentsolidificationcracking pages 7-9): Holden Hyer, Le Zhou, Abhishek Mehta, Sharon Park, Thinh Huynh, Shutao Song, Yuanli Bai, Kyu Cho, Brandon McWilliams, and Yongho Sohn. Composition-dependent solidification cracking of aluminum-silicon alloys during laser powder bed fusion. Acta Materialia, 208:116698, Apr 2021. URL: https://doi.org/10.1016/j.actamat.2021.116698, doi:10.1016/j.actamat.2021.116698. This article has 263 citations and is from a highest quality peer-reviewed journal.

26. (hyer2021effectsofalloy pages 4-6): Holden Hyer, Le Zhou, Abhishek Mehta, and Yongho Sohn. Effects of alloy composition and solid-state diffusion kinetics on powder bed fusion cracking susceptibility. Journal of Phase Equilibria and Diffusion, 42:5-13, Nov 2020. URL: https://doi.org/10.1007/s11669-020-00844-y, doi:10.1007/s11669-020-00844-y. This article has 48 citations and is from a peer-reviewed journal.

27. (guercio2022crackingbehaviourof pages 33-39): G. Del Guercio, D.G. McCartney, N.T. Aboulkhair, S. Robertson, R. Maclachlan, C. Tuck, and M. Simonelli. Cracking behaviour of high-strength aa2024 aluminium alloy produced by laser powder bed fusion. Additive Manufacturing, 54:102776, Jun 2022. URL: https://doi.org/10.1016/j.addma.2022.102776, doi:10.1016/j.addma.2022.102776. This article has 115 citations and is from a highest quality peer-reviewed journal.

28. (oyedeji2026processingtheunprocessable pages 6-7): Ayodeji Nathaniel Oyedeji. Processing the unprocessable: strategies for mitigating hot cracking in lpbf of high-performance nickel-based superalloys. Canadian Metallurgical Quarterly, pages 1-20, Mar 2026. URL: https://doi.org/10.1080/00084433.2026.2646371, doi:10.1080/00084433.2026.2646371. This article has 3 citations and is from a peer-reviewed journal.

29. (yu2022processingandcharacterization pages 1-2): Wenhui Yu, Zhen Xiao, Xuhui Zhang, Yetao Sun, Peng Xue, Shuai Tan, Yongling Wu, and Hongyu Zheng. Processing and characterization of crack-free 7075 aluminum alloys with elemental zr modification by laser powder bed fusion. Materials Science in Additive Manufacturing, 1:4, Mar 2022. URL: https://doi.org/10.18063/msam.v1i1.4, doi:10.18063/msam.v1i1.4. This article has 85 citations and is from a peer-reviewed journal.

30. (guercio2024experimentalandcomputational pages 5-7): G. Del Guercio, S. Faron, D. G. McCartney, S. Robertson, N. T. Aboulkhair, C. Tuck, A. T. Clare, and M. Simonelli. Experimental and computational studies on hot cracking in single laser tracks of aluminium alloy aa2024 and related implications for laser powder bed fusion. Discover Materials, Nov 2024. URL: https://doi.org/10.1007/s43939-024-00154-x, doi:10.1007/s43939-024-00154-x. This article has 6 citations.

31. (guercio2022crackingbehaviourof pages 1-7): G. Del Guercio, D.G. McCartney, N.T. Aboulkhair, S. Robertson, R. Maclachlan, C. Tuck, and M. Simonelli. Cracking behaviour of high-strength aa2024 aluminium alloy produced by laser powder bed fusion. Additive Manufacturing, 54:102776, Jun 2022. URL: https://doi.org/10.1016/j.addma.2022.102776, doi:10.1016/j.addma.2022.102776. This article has 115 citations and is from a highest quality peer-reviewed journal.

32. (sonawane2021structuralaluminumalloy pages 227-231): Akash Arun Sonawane. Structural aluminum alloy processed by laser powder bed fusion (l-pbf) : a fundamental understanding of cracking. Unknown journal, 2021. URL: https://doi.org/10.70675/b76c3001z60daz4747zb50bzf30f70232dcd, doi:10.70675/b76c3001z60daz4747zb50bzf30f70232dcd.

33. (yu2022processingandcharacterization pages 3-6): Wenhui Yu, Zhen Xiao, Xuhui Zhang, Yetao Sun, Peng Xue, Shuai Tan, Yongling Wu, and Hongyu Zheng. Processing and characterization of crack-free 7075 aluminum alloys with elemental zr modification by laser powder bed fusion. Materials Science in Additive Manufacturing, 1:4, Mar 2022. URL: https://doi.org/10.18063/msam.v1i1.4, doi:10.18063/msam.v1i1.4. This article has 85 citations and is from a peer-reviewed journal.

34. (li2021investigationofsolidification pages 7-9): Guichuan Li, Suraj Dinkar Jadhav, Arturo Martín, Maria L. Montero-Sistiaga, Jeroen Soete, Maria San Sebastian, Carmen M. Cepeda-Jiménez, and Kim Vanmeensel. Investigation of solidification and precipitation behavior of si-modified 7075 aluminum alloy fabricated by laser-based powder bed fusion. Metallurgical and Materials Transactions A, 52:194-210, Nov 2020. URL: https://doi.org/10.1007/s11661-020-06073-9, doi:10.1007/s11661-020-06073-9. This article has 88 citations.

35. (hyer2021effectsofalloy pages 6-7): Holden Hyer, Le Zhou, Abhishek Mehta, and Yongho Sohn. Effects of alloy composition and solid-state diffusion kinetics on powder bed fusion cracking susceptibility. Journal of Phase Equilibria and Diffusion, 42:5-13, Nov 2020. URL: https://doi.org/10.1007/s11669-020-00844-y, doi:10.1007/s11669-020-00844-y. This article has 48 citations and is from a peer-reviewed journal.

36. (dixit2022laseradditivemanufacturing pages 16-18): Som Dixit and Shunyu Liu. Laser additive manufacturing of high-strength aluminum alloys: challenges and strategies. Journal of Manufacturing and Materials Processing, 6:156, Dec 2022. URL: https://doi.org/10.3390/jmmp6060156, doi:10.3390/jmmp6060156. This article has 100 citations.

37. (wen2024calphadaideddesign pages 4-6): Taotao Wen, Zhicheng Li, Jianying Wang, Feipeng Yang, Mengzhen Zhu, Yimou Luo, Lijun Zhang, Zhilin Liu, Dong Qiu, Hailin Yang, and Shouxun Ji. Calphad aided design of a crack-free al-mg-si-ti alloy with high strength: heterogeneous nucleation and eutectic filling during additive manufacturing. Virtual and Physical Prototyping, Jul 2024. URL: https://doi.org/10.1080/17452759.2024.2378930, doi:10.1080/17452759.2024.2378930. This article has 38 citations and is from a peer-reviewed journal.

38. (zhdanov2026towardindustrialadoption pages 13-13): Vladislav Zhdanov, Julia Bondareva, Ksenia Antrushina, Dmitry Bondarenko, and Stanislav Evlashin. Toward industrial adoption of additively manufactured aluminum alloys: processing, microstructure, properties, and remaining challenges. Journal of Materials Science: Metallurgy, Dec 2026. URL: https://doi.org/10.1007/s44492-026-00031-z, doi:10.1007/s44492-026-00031-z. This article has 0 citations.

39. (dixit2022laseradditivemanufacturing pages 15-16): Som Dixit and Shunyu Liu. Laser additive manufacturing of high-strength aluminum alloys: challenges and strategies. Journal of Manufacturing and Materials Processing, 6:156, Dec 2022. URL: https://doi.org/10.3390/jmmp6060156, doi:10.3390/jmmp6060156. This article has 100 citations.

40. (li2024additivemanufacturingof pages 38-42): Ying-Jie Li. Additive manufacturing of 6061 and 7075 aluminium alloy with selective laser melting. Unknown journal, 2024. URL: https://doi.org/10.70675/5f083431z1407z40f1z83bfz19a675dc42f6, doi:10.70675/5f083431z1407z40f1z83bfz19a675dc42f6.

41. (kou2015asimpleindex pages 7-8): S Kou. A simple index for predicting the susceptibility to solidification cracking. Unknown journal, 2015.

42. (li2021investigationofsolidification pages 3-4): Guichuan Li, Suraj Dinkar Jadhav, Arturo Martín, Maria L. Montero-Sistiaga, Jeroen Soete, Maria San Sebastian, Carmen M. Cepeda-Jiménez, and Kim Vanmeensel. Investigation of solidification and precipitation behavior of si-modified 7075 aluminum alloy fabricated by laser-based powder bed fusion. Metallurgical and Materials Transactions A, 52:194-210, Nov 2020. URL: https://doi.org/10.1007/s11661-020-06073-9, doi:10.1007/s11661-020-06073-9. This article has 88 citations.

43. (li2021investigationofsolidification pages 14-15): Guichuan Li, Suraj Dinkar Jadhav, Arturo Martín, Maria L. Montero-Sistiaga, Jeroen Soete, Maria San Sebastian, Carmen M. Cepeda-Jiménez, and Kim Vanmeensel. Investigation of solidification and precipitation behavior of si-modified 7075 aluminum alloy fabricated by laser-based powder bed fusion. Metallurgical and Materials Transactions A, 52:194-210, Nov 2020. URL: https://doi.org/10.1007/s11661-020-06073-9, doi:10.1007/s11661-020-06073-9. This article has 88 citations.

44. (wimmer2024experimentalandnumerical pages 5-6): Andreas Wimmer, Hannes Panzer, Christopher Zoeller, Stefan Adami, Nikolaus A. Adams, and Michael F. Zaeh. Experimental and numerical investigations of the hot cracking susceptibility during the powder bed fusion of aa 7075 using a laser beam. Progress in Additive Manufacturing, 9:1589-1603, Oct 2023. URL: https://doi.org/10.1007/s40964-023-00523-7, doi:10.1007/s40964-023-00523-7. This article has 25 citations and is from a peer-reviewed journal.
