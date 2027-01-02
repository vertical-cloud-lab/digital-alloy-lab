# literature_eds_on_loose_powder_and_mixed_melt

Edison task `ec7f084b-f50d-4865-96b7-24d72119ab9c` (success).

## Query

Context. A university lab made aluminum alloy powder on a small ultrasonic atomizer (an AMAZEMET
rePOWDER: a melt stream poured onto a vibrating molybdenum or carbon-fiber plate, under argon with
13-140 ppm O2). Three powders were examined: 4047 (about Al-12Si), 6063 (Al-0.5Mg-0.4Si) and a mixed
melt of 4047 powder packed inside a hollowed 6063 bar. Particles are mostly spherical, 40-110 um. For
SEM/EDS the as-atomized powder was sprinkled on double-sided carbon tape on an aluminum stub, with no
conductive coating, and examined on a field-emission SEM at 15 kV and 3.3 nA (a current chosen for
EDS) with an EDAX Octane Plus SDD at 35 degrees elevation. Spectra were quantified in NIST DTSA-II
(XPP matrix correction) against measured MgO, pure Al and pure Si standards. The analytical totals
came out at only 4-8 %, and the normalized Si of the 4047 powders at about 3.5 wt %, far below the
11-13 wt % of the alloy.

Question. (a) How accurate is standards-based EDS quantification (ZAF or phi-rho-z, for example XPP
or PAP in DTSA-II) on loose, uncoated spherical metal particles much larger than the electron range,
measured as an area scan over many particles at 15 kV? Give published analytical totals and the
relative errors for light elements, especially Si K in an Al matrix, whose absorption in Al is strong
(Si K-alpha lies above the Al K edge), and Mg K. What do particle-geometry effects (local tilt,
shadowing by neighboring particles, the support between particles) and different
working distances or detector geometry between standards and unknowns do to the totals and to
Si/Al and Mg/Al ratios? Which methods correct for them (peak-to-background quantification, the
Small/Newbury/Armstrong particle analyses, normalization), and how much better do they do? Is a
polished cross-section of powder in a mount, or ICP-OES after digestion, the accepted route to bulk
composition? (b) When two aluminum alloys are melted together (here 4047 powder inside a 6063
shell, a few minutes at 810-840 C under argon before pouring), how quickly does the melt homogenize,
should powder made from it follow a linear rule of mixtures in Si, Mg and Fe, and how much Mg is
lost by evaporation or oxidation during induction melting and atomization of Al-Mg-Si alloys? Give
values with units and DOIs.


## Answer

Question: Context. A university lab made aluminum alloy powder on a small ultrasonic atomizer (an AMAZEMET
rePOWDER: a melt stream poured onto a vibrating molybdenum or carbon-fiber plate, under argon with
13-140 ppm O2). Three powders were examined: 4047 (about Al-12Si), 6063 (Al-0.5Mg-0.4Si) and a mixed
melt of 4047 powder packed inside a hollowed 6063 bar. Particles are mostly spherical, 40-110 um. For
SEM/EDS the as-atomized powder was sprinkled on double-sided carbon tape on an aluminum stub, with no
conductive coating, and examined on a field-emission SEM at 15 kV and 3.3 nA (a current chosen for
EDS) with an EDAX Octane Plus SDD at 35 degrees elevation. Spectra were quantified in NIST DTSA-II
(XPP matrix correction) against measured MgO, pure Al and pure Si standards. The analytical totals
came out at only 4-8 %, and the normalized Si of the 4047 powders at about 3.5 wt %, far below the
11-13 wt % of the alloy.

Question. (a) How accurate is standards-based EDS quantification (ZAF or phi-rho-z, for example XPP
or PAP in DTSA-II) on loose, uncoated spherical metal particles much larger than the electron range,
measured as an area scan over many particles at 15 kV? Give published analytical totals and the
relative errors for light elements, especially Si K in an Al matrix, whose absorption in Al is strong
(Si K-alpha lies above the Al K edge), and Mg K. What do particle-geometry effects (local tilt,
shadowing by neighboring particles, the support between particles) and different
working distances or detector geometry between standards and unknowns do to the totals and to
Si/Al and Mg/Al ratios? Which methods correct for them (peak-to-background quantification, the
Small/Newbury/Armstrong particle analyses, normalization), and how much better do they do? Is a
polished cross-section of powder in a mount, or ICP-OES after digestion, the accepted route to bulk
composition? (b) When two aluminum alloys are melted together (here 4047 powder inside a 6063
shell, a few minutes at 810-840 C under argon before pouring), how quickly does the melt homogenize,
should powder made from it follow a linear rule of mixtures in Si, Mg and Fe, and how much Mg is
lost by evaporation or oxidation during induction melting and atomization of Al-Mg-Si alloys? Give
values with units and DOIs.


## (a) Quantifying loose aluminum-alloy powder by SEM–EDS

**The reported values are not a defensible bulk assay.** Standards-based ZAF and φ(ρz) procedures, including XPP/PAP, correct electron generation and X-ray absorption for a *flat specimen at a specified take-off angle*. They do not, by themselves, correct a raster that crosses curved particles, gaps and neighboring-particle shadows. For a well-controlled, polished specimen, an unnormalized standards-based analytical total is ordinarily about **98–102 wt%**. A total of **4–8 wt%**, as reported here, means **92–96% of the expected total is missing**—not merely that the result is 4–8% low. Normalization conceals that failure; 3.5 wt% Si versus 12 wt% is approximately **71% low relative to the nominal composition**. (newbury2006quantitativeelectronprobe pages 4-5, newbury2015performingelementalmicroanalysis pages 4-5)

Published particle measurements put both the problem *and its limits* in perspective. The following comparisons involve different materials and geometries; none calibrates the present powder directly. (newbury2006quantitativeelectronprobe pages 5-6, small2002theanalysisof pages 6-7, ruan2025impactofatomization pages 5-7)

| Study | Specimen / conditions | Unnormalized total or quantitative deviations | Scope / limitations |
|---|---|---|---|
| Newbury (2004), *Scanning* 26, 103–114. DOI: [10.1002/sca.4950260302](https://doi.org/10.1002/sca.4950260302) | Individual 80 µm IN-100 metal sphere; conventional standards-based ZAF at top center, ½ radius toward EDS, and ½ radius away. Extreme test: 50 µm sphere at ¾ radius away. | Raw totals: **100.13%** top, **103.69%** toward, **83.4%** away. Extreme backside: **64.14% raw**, **106.4% after peak/background (P/B)**; Al-K relative errors **−96% raw**, **−94% normalized**, **−36% P/B**. (newbury2006quantitativeelectronprobe pages 11-12, newbury2006quantitativeelectronprobe pages 5-6) | Directly demonstrates local tilt and detector-side shadowing in large spheres. Single-particle Ni-alloy data, not an area scan of Al–Si powder; P/B greatly improves many elements but can fail under extreme low-energy absorption. |
| Small (2002). DOI: [10.6028/JRES.107.047](https://doi.org/10.6028/JRES.107.047) | Individual spherical K411 glass particles on carbon tape, bulk-glass reference; Mg-K and Si-K measured versus diameter at 5–25 kV. | At **15 kV**, approximately 4 µm spheres gave particle/bulk intensity ratios of **1.25 for Mg-K** and **1.18 for Si-K**. At **10 kV**, both ratios were **0.9–1.1** for particles larger than 1.4 µm. (small2002theanalysisof pages 6-7, small2002theanalysisof pages 7-9) | Establishes line- and size-dependent particle effects in an oxide glass, not Al matrix. It supplies no evidence that isolated **40–110 µm** spheres intrinsically produce a several-fold Si deficit; neighboring-particle shadowing and area-scan support contributions were not tested. |
| Essani, Brackx & Excoffier (2020). DOI: [10.1016/j.sab.2020.105880](https://doi.org/10.1016/j.sab.2020.105880) | Five individual **0.80 ± 0.02 µm** K411 glass spheres; ZAF peak/background method corrected for electron transmission and substrate continuum. | Certified versus uncorrected versus corrected: **Si 25.6 → 22.8 → 23.8 wt%**; **Mg 9.2 → 11.2 → 8.7 wt%**. After correction, deviations for all reported elements were **≤7% relative**. (essani2020amethodfor pages 11-14) | Validated for submicrometre particles smaller than the interaction volume, where substrate and transmission matter. It is not a direct correction for packed, much-larger Al spheres or interparticle shadowing. |
| Ruan et al. (2025). DOI: [10.1016/S1003-6326(24)66734-8](https://doi.org/10.1016/S1003-6326(24)66734-8) | Bulk ICP-AES of AlSi10Mg powder made from a common ingot batch: gas atomization (GA) at **900 °C** versus rotating-disk atomization (RDA) at **800 °C**. | GA: **10.68 wt% Si, 0.56 wt% Mg**; RDA: **10.46 wt% Si, 0.65 wt% Mg**. Difference: **0.09 percentage point Mg** (GA 13.8% lower relative to RDA); Si differs by 0.22 percentage point. (ruan2025impactofatomization pages 5-7, ruan2025impactofatomization media 25318929) | Bulk chemical analysis, not EDS geometry. Supports temperature-sensitive Mg depletion but does **not** isolate evaporation from all process differences; the actual starting-ingot Mg value was not reported. |


*Table: Published numerical benchmarks for particle-geometry errors, particle-specific corrections, and bulk Mg/Si measurements. The rows deliberately distinguish individual-particle EDS experiments from bulk ICP analysis and do not imply a universal accuracy limit.*

On an **80 µm** spherical alloy particle, Newbury found raw totals of **100.13 wt%** at the top, **103.69 wt%** halfway toward the detector and **83.4 wt%** halfway away. The Al-K result at those latter positions had raw relative errors of **+36%** and **−67%**, respectively. On an exceptionally unfavorable **50 µm** particle position, the total was **64.14 wt%** and Al-K was **−96%** low; even a nearly acceptable total at the detector-facing position therefore cannot certify correct element ratios. These are results for IN-100, **not measurements of Si-K in Al** (Newbury, DOI **10.1002/sca.4950260302**). (newbury2006quantitativeelectronprobe pages 5-6, newbury2006quantitativeelectronprobe pages 11-12)

The distinction between particle size and *where the raster lands* matters. In Small’s glass-sphere experiment, at **15 kV** a roughly **4 µm** sphere gave particle/bulk peak-intensity ratios of **1.18 for Si-Kα (1.74 keV)** and **1.25 for Mg-Kα (1.24 keV)**. For spheres approximately **10.5–15.5 µm** across, Si-K approached the bulk value and Mg-K was approximately **1.10–1.05**; at **10 kV**, both ratios were **0.9–1.1** for particles larger than **1.4 µm**. Small also reports typical conventional particle-analysis relative uncertainties of **10–20%**, versus **2–5%** for polished bulk specimens. These glass results cannot be transferred numerically to an Al matrix, but they show why **40–110 µm spheres are not, simply by being spheres, expected to yield a 4–8 wt% total** (DOI **10.6028/jres.107.047**). (small2002theanalysisof pages 6-7, small2002theanalysisof pages 7-9, small2002theanalysisof pages 1-2)

At the crown of a large, isolated sphere the local surface is approximately flat. Elsewhere, local tilt toward the detector shortens the X-ray escape path; tilt away lengthens it, potentially forcing photons through the particle. Adjacent spheres can shadow the detector, while raster pixels in gaps collect X-rays and continuum from **carbon tape and/or the Al stub**, rather than the intended alloy. Consequently the bias in Si/Al or Mg/Al is **not universally in one direction**: it depends on each line’s attenuation, local orientation, shadowing and the proportion of substrate sampled. Si-Kα lies above the Al K absorption edge, making absorption of Si photons in Al particularly consequential; Mg-Kα is still lower in energy and is also absorption-sensitive. Standard/unknown differences in working distance, detector solid angle or take-off geometry further compromise k-ratios, rather than being repaired by XPP. Standards and unknowns should be acquired at the **same working distance, beam energy, detector geometry and processing conditions**, with comparable count-rate/dead-time behavior (Allaz et al., DOI **10.2138/am-2025-10014**). (newbury2006quantitativeelectronprobe pages 4-5, newbury2006quantitativeelectronprobe pages 11-12, small2002theanalysisof pages 6-7, allaz2026quantitativeanalysesby pages 4-7, allaz2026quantitativeanalysesby pages 11-14)

**Do not attribute the entire 4–8 wt% total to Si absorption or ordinary sphere curvature.** Before interpreting composition, acquire a spectrum from a single isolated particle’s top center and from a flat, known Al-alloy check specimen; then inspect *unnormalized* element results, raw peak and continuum counts, collected dose/current and live time, standard-to-unknown acquisition settings, selected raster pixels, detector view and the tape/stub spectra. A 15 kV, 3.3 nA setting specified for the unknown does not establish that the measured standards and unknown received correctly comparable doses or geometry. Likewise, the available studies do **not** establish a numerical Si-K error for a 40–110 µm **Al–12Si** sphere under this particular packed-powder area scan. (newbury2006quantitativeelectronprobe pages 5-6, newbury2015performingelementalmicroanalysis pages 11-13, allaz2026quantitativeanalysesby pages 11-14)

**Corrections have defined domains.** Newbury’s locally referenced **peak-to-background (P/B)** method exploits continuum measured with the peak to mitigate rough-surface intensity changes. At the extreme IN-100 position, it moved the total from **64.14 to 106.4 wt%** and Al-K error from **−96% to −36%**: a major improvement, but not a cure. For a separate **0.8 µm K411 glass** test, Essani and colleagues’ P/B method explicitly corrected electron transmission and substrate continuum; Si changed from **22.8 to 23.8 wt%** against **25.6 wt% certified** (errors **−10.9% to −7.0%**), and Mg from **11.2 to 8.7 wt%** against **9.2 wt% certified** (**+21.7% to −5.4%**); all corrected elemental deviations were at most **7%**. Those small-particle substrate corrections are **not** a validated correction for a packed bed of large Al spheres (DOIs **10.1002/sca.4950260302**, **10.1016/j.sab.2020.105880**). Armstrong–Buseck particle-ZAF instead models specified particle shapes and absorption: Storms and colleagues found that alternative shapes could differ by as much as **78%** in absolute corrections, although *after particle correction and normalization* their model-to-model differences were below **10%**, usually below **1%**. Normalization **alone** cannot repair a missing or differentially absorbed Si peak. A more recent validated powder-specific P/B workflow reports errors below approximately **5–10%** for its tested materials, not a guarantee for this experiment (DOIs **10.1002/xrs.1300180203**, **10.1038/s41467-026-76633-x**). (newbury2006quantitativeelectronprobe pages 11-12, essani2020amethodfor pages 11-14, storms1989evaluationofthe pages 5-7, giunto2026accuratesemedsquantification pages 1-3)

**Accepted composition checks:** embed representative powder in a mount and polish through particle interiors, then use matched-standard SEM–EDS/EPMA on flat cross-sections to assess *local* composition and its distribution across particles. For **bulk mass-weighted Si, Mg and Fe**, assay representative weighed powder aliquots by **complete, validated digestion followed by ICP–OES/ICP–AES** (or another calibrated bulk alloy method), ideally alongside the feed alloys and a retained melt/casting. Ruan and colleagues used ICP-AES for powder Si and Mg, separately measuring oxygen; polished cross-sections were used to inspect particle interiors. A point spectrum must not be mistaken for whole-powder composition: reported AlSi10Mg cross-sections contain approximately **2 wt% Si** in α-Al regions but **22 wt% Si** in Si-rich eutectic regions (DOIs **10.1016/S1003-6326(24)66734-8**, **10.1184/r1/6720185.v1**). (ruan2025impactofatomization pages 3-5, ruan2025impactofatomization pages 5-7, tang2017inclusionsporosityand pages 76-82)

## (b) Mixing 4047 and 6063 before atomization

**Mass balance is the starting prediction, not an EDS result.** If the entire 6063 shell and 4047 charge become liquid, mix and enter the atomizer without selective loss, let *f* be the **mass fraction of 4047 in the charge**. For each element *i*, the target is *wᵢ,mix = f wᵢ,4047 + (1−f)wᵢ,6063*. Using the approximate compositions in the question gives **Si ≈ 0.4 + 11.6f wt%** and, if 4047 Mg is negligible, **Mg ≈ 0.5(1−f) wt%**. **Fe also follows a mass-weighted average of the two *measured* feed Fe contents**, not an assumed zero: the alloy designations and the hollow-bar geometry do not specify those contents or *f*. For example, *f* = 0.25 would predict approximately **3.3 wt% Si** and **0.375 wt% Mg before loss**. A value near 3.5 wt% Si is therefore numerically possible for a *suitably proportioned mixed charge*, but does not explain the similarly low reported result for the **unmixed 4047 control**, nor validate a 4–8 wt% EDS total. (newbury2006quantitativeelectronprobe pages 5-6, ruan2025impactofatomization pages 5-7)

**Minutes are plausible with circulation, but not a measured homogenization time for this charge.** In one Al–Si liquid simulation, Si self-diffusivity was **8.96 × 10⁻⁹ m² s⁻¹ at 1000 K** (approximately **727 °C**); using it only as an order-of-magnitude illustration gives √(2Dt) ≈ **1.8–2.3 mm in 3–5 min**, versus a characteristic time L²/D of roughly **3 h across 1 cm**. These are *diffusion estimates*, not measured dissolution or mixing times at **810–840 °C**. Induction-driven flow, thermal convection and the final pour can mix a fully molten, centimeter-scale charge much faster than molecular diffusion; oxide-skinned packed powder, incomplete melting, stagnant regions or unmixed early/late pours can prevent uniformity. The literature located does not establish that this particular powder-filled bar is homogeneous after a specified number of minutes. Test **successive powder fractions** or quenched samples by bulk assay to determine that experimentally (Jouhari et al., DOI **10.1007/s11665-026-14145-x**). (jouhari2026moleculardynamicsparametrization pages 5-7, saha2005novelprocessingmethods pages 61-65)

**Mg is the principal selective-loss concern; a universal loss percentage is not supportable.** Ruan and colleagues used a common AlSi10Mg ingot batch but obtained **0.56 wt% Mg** after gas atomization with a **900 °C** melt and **0.65 wt% Mg** after rotating-disk atomization with an **800 °C** melt: a **0.09 wt%-point difference**, or **13.8% less Mg relative to the latter powder**. Their corresponding Si values were **10.68 and 10.46 wt%** and oxygen values **0.027 and 0.0088 wt%**, respectively. Because actual starting-ingot Mg was not quantified in that comparison and the atomization methods also differ, **0.09 wt%-point is not the measured total loss from the ingot** and must not be imposed on a small argon-shielded ultrasonic run. The authors associate stronger Mg depletion at higher melt temperature with Mg volatility (DOI **10.1016/S1003-6326(24)66734-8**). (ruan2025impactofatomization pages 3-5, ruan2025impactofatomization pages 5-7, ruan2025impactofatomization media 25318929)

For a distinct, substantially **higher-Mg** Al–Mg–Si alloy held **10 min under argon**, Deev and colleagues measured post-process Mg contents of **4.415 wt% at 800 °C**, **4.433 wt% at 850 °C** and **4.305 wt% at 900 °C**. These nonmonotonic, between-batch post-process numbers **cannot be converted into an evaporation rate or a before–after loss for 6063** (DOI **10.3390/met11091353**). Oxidation into dross/particle oxide, evaporation and whether that oxide remains in the weighed powder affect different mass balances; **13–140 ppm O₂ in the chamber alone cannot specify an Mg loss**. Measure matched feed, retained melt and powder aliquots to separate a real Mg deficit from measurement bias. Si and Fe should be checked against the same mass balance, with any departure evaluated for incomplete mixing, selective sampling or contamination rather than presumed large evaporative loss. (deev2021effectofmelt pages 2-3, ruan2025impactofatomization pages 5-7)

References

1. (newbury2006quantitativeelectronprobe pages 4-5): Dale E. Newbury. Quantitative electron probe microanalysis of rough targets: testing the peak-to-local background method. Scanning, 26 3:103-14, Dec 2006. URL: https://doi.org/10.1002/sca.4950260302, doi:10.1002/sca.4950260302. This article has 29 citations.

2. (newbury2015performingelementalmicroanalysis pages 4-5): Dale E. Newbury and Nicholas W. M. Ritchie. Performing elemental microanalysis with high accuracy and high precision by scanning electron microscopy/silicon drift detector energy-dispersive x-ray spectrometry (sem/sdd-eds). Journal of Materials Science, 50:493-518, Nov 2014. URL: https://doi.org/10.1007/s10853-014-8685-2, doi:10.1007/s10853-014-8685-2. This article has 704 citations and is from a peer-reviewed journal.

3. (newbury2006quantitativeelectronprobe pages 5-6): Dale E. Newbury. Quantitative electron probe microanalysis of rough targets: testing the peak-to-local background method. Scanning, 26 3:103-14, Dec 2006. URL: https://doi.org/10.1002/sca.4950260302, doi:10.1002/sca.4950260302. This article has 29 citations.

4. (small2002theanalysisof pages 6-7): J.A. Small. The analysis of particles at low accelerating voltages (&lt;= 10 kv) with energy dispersive x-ray spectroscopy (eds). Journal of Research of the National Institute of Standards and Technology, 107:555, Nov 2002. URL: https://doi.org/10.6028/jres.107.047, doi:10.6028/jres.107.047. This article has 70 citations and is from a peer-reviewed journal.

5. (ruan2025impactofatomization pages 5-7): Gang-Hua Ruan, Yu Liang, Li Gan, Ying-Xu Jin, and Xing-Gang Li. Impact of atomization methods on aluminum alloy powder characteristics and 3d printing performance in laser directed energy deposition process. Transactions of Nonferrous Metals Society of China, 35:1057-1074, Apr 2025. URL: https://doi.org/10.1016/s1003-6326(24)66734-8, doi:10.1016/s1003-6326(24)66734-8. This article has 6 citations and is from a peer-reviewed journal.

6. (newbury2006quantitativeelectronprobe pages 11-12): Dale E. Newbury. Quantitative electron probe microanalysis of rough targets: testing the peak-to-local background method. Scanning, 26 3:103-14, Dec 2006. URL: https://doi.org/10.1002/sca.4950260302, doi:10.1002/sca.4950260302. This article has 29 citations.

7. (small2002theanalysisof pages 7-9): J.A. Small. The analysis of particles at low accelerating voltages (&lt;= 10 kv) with energy dispersive x-ray spectroscopy (eds). Journal of Research of the National Institute of Standards and Technology, 107:555, Nov 2002. URL: https://doi.org/10.6028/jres.107.047, doi:10.6028/jres.107.047. This article has 70 citations and is from a peer-reviewed journal.

8. (essani2020amethodfor pages 11-14): Mouad Essani, Emmanuelle Brackx, and Emmanuel Excoffier. A method for the correction of size effects in microparticles using a peak-to-background approach in electron-probe microanalysis. Spectrochimica Acta Part B: Atomic Spectroscopy, 169:105880, Jul 2020. URL: https://doi.org/10.1016/j.sab.2020.105880, doi:10.1016/j.sab.2020.105880. This article has 7 citations and is from a peer-reviewed journal.

9. (ruan2025impactofatomization media 25318929): Gang-Hua Ruan, Yu Liang, Li Gan, Ying-Xu Jin, and Xing-Gang Li. Impact of atomization methods on aluminum alloy powder characteristics and 3d printing performance in laser directed energy deposition process. Transactions of Nonferrous Metals Society of China, 35:1057-1074, Apr 2025. URL: https://doi.org/10.1016/s1003-6326(24)66734-8, doi:10.1016/s1003-6326(24)66734-8. This article has 6 citations and is from a peer-reviewed journal.

10. (small2002theanalysisof pages 1-2): J.A. Small. The analysis of particles at low accelerating voltages (&lt;= 10 kv) with energy dispersive x-ray spectroscopy (eds). Journal of Research of the National Institute of Standards and Technology, 107:555, Nov 2002. URL: https://doi.org/10.6028/jres.107.047, doi:10.6028/jres.107.047. This article has 70 citations and is from a peer-reviewed journal.

11. (allaz2026quantitativeanalysesby pages 4-7): Julien M. Allaz, Lukas Martin, Julian-Christopher Storck, Peter Ulmer, Eric Reusser, Razvan-Gabriel Popa, Arka Chatterjee, and Olivier Bachmann. Quantitative analyses by combined energy- and wavelength-dispersive spectrometry: the best of both worlds. American Mineralogist, 111:1231-1246, Aug 2026. URL: https://doi.org/10.2138/am-2025-10014, doi:10.2138/am-2025-10014. This article has 8 citations and is from a peer-reviewed journal.

12. (allaz2026quantitativeanalysesby pages 11-14): Julien M. Allaz, Lukas Martin, Julian-Christopher Storck, Peter Ulmer, Eric Reusser, Razvan-Gabriel Popa, Arka Chatterjee, and Olivier Bachmann. Quantitative analyses by combined energy- and wavelength-dispersive spectrometry: the best of both worlds. American Mineralogist, 111:1231-1246, Aug 2026. URL: https://doi.org/10.2138/am-2025-10014, doi:10.2138/am-2025-10014. This article has 8 citations and is from a peer-reviewed journal.

13. (newbury2015performingelementalmicroanalysis pages 11-13): Dale E. Newbury and Nicholas W. M. Ritchie. Performing elemental microanalysis with high accuracy and high precision by scanning electron microscopy/silicon drift detector energy-dispersive x-ray spectrometry (sem/sdd-eds). Journal of Materials Science, 50:493-518, Nov 2014. URL: https://doi.org/10.1007/s10853-014-8685-2, doi:10.1007/s10853-014-8685-2. This article has 704 citations and is from a peer-reviewed journal.

14. (storms1989evaluationofthe pages 5-7): Hedwig M. Storms, Koen H. Janssens, Szabina B. Török, and René E. Van Grieken. Evaluation of the armstrong-buseck correction for automated electron probe x-ray microanalysis of particles. X-Ray Spectrometry, 18:45-52, Apr 1989. URL: https://doi.org/10.1002/xrs.1300180203, doi:10.1002/xrs.1300180203. This article has 24 citations and is from a peer-reviewed journal.

15. (giunto2026accuratesemedsquantification pages 1-3): A. Giunto, Yu-Xing Fei, Pragnay Nevatia, B. Rendy, N. Szymanski, and G. Ceder. Accurate sem-eds quantification, automation, and machine learning enable high-throughput compositional characterization of powders. Nature Communications, Aug 2026. URL: https://doi.org/10.1038/s41467-026-76633-x, doi:10.1038/s41467-026-76633-x. This article has 8 citations and is from a highest quality peer-reviewed journal.

16. (ruan2025impactofatomization pages 3-5): Gang-Hua Ruan, Yu Liang, Li Gan, Ying-Xu Jin, and Xing-Gang Li. Impact of atomization methods on aluminum alloy powder characteristics and 3d printing performance in laser directed energy deposition process. Transactions of Nonferrous Metals Society of China, 35:1057-1074, Apr 2025. URL: https://doi.org/10.1016/s1003-6326(24)66734-8, doi:10.1016/s1003-6326(24)66734-8. This article has 6 citations and is from a peer-reviewed journal.

17. (tang2017inclusionsporosityand pages 76-82): Ming Tang. Inclusions, porosity, and fatigue of alsi10mg parts produced by selective laser melting. ArXiv, Apr 2017. URL: https://doi.org/10.1184/r1/6720185.v1, doi:10.1184/r1/6720185.v1. This article has 114 citations.

18. (jouhari2026moleculardynamicsparametrization pages 5-7): Chaimae Jouhari, Yu-Chen Liu, Shi-Song Wang, and Xing-Qiao Deng. Molecular dynamics parametrization of the al-si system for phase-field modeling and multiscale investigation. Journal of Materials Engineering and Performance, 35:29952-29962, May 2026. URL: https://doi.org/10.1007/s11665-026-14145-x, doi:10.1007/s11665-026-14145-x. This article has 3 citations and is from a peer-reviewed journal.

19. (saha2005novelprocessingmethods pages 61-65): D Saha. Novel processing methods and mechanisms to control the cast microstructure in al based alloys–390 and wrought alloys. Unknown journal, 2005.

20. (deev2021effectofmelt pages 2-3): Vladislav Deev, Evgeny Prusov, Ernst Ri, Olga Prihodko, Svetlana Smetanyuk, Xizhang Chen, and Sergey Konovalov. Effect of melt overheating on structure and mechanical properties of al-mg-si cast alloy. Metals, 11:1353, Aug 2021. URL: https://doi.org/10.3390/met11091353, doi:10.3390/met11091353. This article has 32 citations.
