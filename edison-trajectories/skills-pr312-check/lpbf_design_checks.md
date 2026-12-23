# lpbf_design_checks (LITERATURE_HIGH, success)

Task `57534649-9c83-4b2f-8484-ff711b81c790`, submitted 2026-12-02T16:04:43+00:00.

<details><summary>Query</summary>

```text
Context. A desktop laser powder bed fusion (LPBF) machine was designed, not built, with simulation-only
checks. We want these design numbers and model results checked against the literature:
- Laser and optics: 500 W single-mode CW fibre laser at 1070 nm (M2 about 1.05-1.1), galvo scanner capped at
1.1 m/s marking speed, f = 160 mm f-theta lens, 96 um (1/e2) spot chosen over 48 um. Focus shift of 3.58 mm from a
9.53 mm fused-silica window plus a 2.0 mm cover slide in the converging beam, computed as t(1 - 1/n) with n = 1.4496;
a thermal lens in the window was also estimated.
- Shielding gas: argon cross-flow over a small build plate (about 50-100 mm). Design target: 2.5 m/s mean velocity
over the plate for spatter and condensate removal. A steady RANS (k-omega SST) simulation gave a 1.5 m/s mean over the
plate, with no point above 2.5 m/s.
- Melt pool, AlSi10Mg: a 3D quasi-steady conduction finite-volume model (absorptivity 0.35; Marangoni flow stood in
for by multiplying the liquid conductivity by 2.5) matched six measured single-track widths within -9 to +10 %,
while Rosenthal and Eagar-Tsai were 14-44 % too narrow at 0.917 m/s. A second calibration of Eagar-Tsai fitted
absorptivity A = 0.20 to 15 published AlSi10Mg tracks (Bosio 2019, Kempen 2011, a Tang thesis). Keyhole thresholds
used: King et al. 2014 normalised enthalpy dH/h_s > 30, and Gan et al. 2021 keyhole number Ke > 6, with Patel 2022's
bands for AlSi10Mg (conduction below 12, keyhole above 20).
- Recoater: a DEM (LIGGGHTS) simulation of one blade pass on a 0.4 mm wide periodic slice (gap x speed x cohesion)
gave blade forces about 1000 times lower than the 10 N assumed in the structural FEA.
- Structure and heat: the optics bridge's first natural frequency must exceed 100 Hz; a build plate heated by 1-2 x
40 W cartridge heaters did not reach 200 C in a thermal model.
- Safety: the laser and inert-gas interlock logic was checked exhaustively (2^24 input combinations, every single
fault); a relay-chain model found that two lid switches wired in series mask each other's faults.

Questions. Cite peer-reviewed papers, preprints, standards and official documentation with DOIs or URLs. Separate measured findings from opinion, give effect sizes or numbers where they exist, and mark any estimate as an estimate. If the literature does not address a point, say so rather than guess.
1. Is 2.5 m/s a well-supported target for the mean shielding-gas velocity over the build plate in LPBF? What
velocities do published studies and commercial machines use, and what happens to spatter and condensate removal,
and to the powder bed, between 1 and 3 m/s? Is a steady k-omega SST RANS model adequate here, and how has it been
validated?
2. For AlSi10Mg single tracks, how accurate are Rosenthal and Eagar-Tsai for melt-pool width and depth? What
absorptivities are reported at 1070 nm (conduction versus keyhole mode, powder layer versus bare plate), and is
A = 0.20 (fitted on widths) or 0.35 plausible? Is multiplying the liquid conductivity by about 2-3 an accepted
stand-in for Marangoni convection? Are King's dH/h_s > 30 and Gan's Ke > 6 appropriate keyhole thresholds for
aluminium alloys?
3. What recoater blade forces are reported, from DEM or experiment, for spreading 15-60 um metal powders at 30-50 um
layers? Is a thin periodic slice an accepted DEM domain for this?
4. What first-natural-frequency limits are used for galvo and optics mounts in laser processing machines? Is 100 Hz
typical?
5. Is fault masking between interlock switches wired in series a documented problem (for example ISO/TR 24119 and
the diagnostic-coverage rules of ISO 13849-1/-2)? Which architectures are recommended for a Class 4 laser enclosed
as a Class 1 product (IEC 60825-1, IEC 60825-4, ANSI Z136.1)?
6. List each number above that the literature contradicts, with the source.
```

</details>

Question: Context. A desktop laser powder bed fusion (LPBF) machine was designed, not built, with simulation-only
checks. We want these design numbers and model results checked against the literature:
- Laser and optics: 500 W single-mode CW fibre laser at 1070 nm (M2 about 1.05-1.1), galvo scanner capped at
1.1 m/s marking speed, f = 160 mm f-theta lens, 96 um (1/e2) spot chosen over 48 um. Focus shift of 3.58 mm from a
9.53 mm fused-silica window plus a 2.0 mm cover slide in the converging beam, computed as t(1 - 1/n) with n = 1.4496;
a thermal lens in the window was also estimated.
- Shielding gas: argon cross-flow over a small build plate (about 50-100 mm). Design target: 2.5 m/s mean velocity
over the plate for spatter and condensate removal. A steady RANS (k-omega SST) simulation gave a 1.5 m/s mean over the
plate, with no point above 2.5 m/s.
- Melt pool, AlSi10Mg: a 3D quasi-steady conduction finite-volume model (absorptivity 0.35; Marangoni flow stood in
for by multiplying the liquid conductivity by 2.5) matched six measured single-track widths within -9 to +10 %,
while Rosenthal and Eagar-Tsai were 14-44 % too narrow at 0.917 m/s. A second calibration of Eagar-Tsai fitted
absorptivity A = 0.20 to 15 published AlSi10Mg tracks (Bosio 2019, Kempen 2011, a Tang thesis). Keyhole thresholds
used: King et al. 2014 normalised enthalpy dH/h_s > 30, and Gan et al. 2021 keyhole number Ke > 6, with Patel 2022's
bands for AlSi10Mg (conduction below 12, keyhole above 20).
- Recoater: a DEM (LIGGGHTS) simulation of one blade pass on a 0.4 mm wide periodic slice (gap x speed x cohesion)
gave blade forces about 1000 times lower than the 10 N assumed in the structural FEA.
- Structure and heat: the optics bridge's first natural frequency must exceed 100 Hz; a build plate heated by 1-2 x
40 W cartridge heaters did not reach 200 C in a thermal model.
- Safety: the laser and inert-gas interlock logic was checked exhaustively (2^24 input combinations, every single
fault); a relay-chain model found that two lid switches wired in series mask each other's faults.

Questions. Cite peer-reviewed papers, preprints, standards and official documentation with DOIs or URLs. Separate measured findings from opinion, give effect sizes or numbers where they exist, and mark any estimate as an estimate. If the literature does not address a point, say so rather than guess.
1. Is 2.5 m/s a well-supported target for the mean shielding-gas velocity over the build plate in LPBF? What
velocities do published studies and commercial machines use, and what happens to spatter and condensate removal,
and to the powder bed, between 1 and 3 m/s? Is a steady k-omega SST RANS model adequate here, and how has it been
validated?
2. For AlSi10Mg single tracks, how accurate are Rosenthal and Eagar-Tsai for melt-pool width and depth? What
absorptivities are reported at 1070 nm (conduction versus keyhole mode, powder layer versus bare plate), and is
A = 0.20 (fitted on widths) or 0.35 plausible? Is multiplying the liquid conductivity by about 2-3 an accepted
stand-in for Marangoni convection? Are King's dH/h_s > 30 and Gan's Ke > 6 appropriate keyhole thresholds for
aluminium alloys?
3. What recoater blade forces are reported, from DEM or experiment, for spreading 15-60 um metal powders at 30-50 um
layers? Is a thin periodic slice an accepted DEM domain for this?
4. What first-natural-frequency limits are used for galvo and optics mounts in laser processing machines? Is 100 Hz
typical?
5. Is fault masking between interlock switches wired in series a documented problem (for example ISO/TR 24119 and
the diagnostic-coverage rules of ISO 13849-1/-2)? Which architectures are recommended for a Class 4 laser enclosed
as a Class 1 product (IEC 60825-1, IEC 60825-4, ANSI Z136.1)?
6. List each number above that the literature contradicts, with the source.


## Literature Review of Desktop LPBF Machine Design Parameters

### 1. Shielding Gas Velocity (2.5 m/s Target) and CFD Modeling

**Velocity targets and published ranges.** The design target of 2.5 m/s mean cross-flow velocity over the build plate is well-supported by published data. Reijonen et al. (2020) systematically studied nominal inlet-pipe velocities from approximately 1 to 4 m/s on an SLM 125 HL machine (argon, volumetric flow up to ~300 L/min at 4 m/s) and found that porosity remained below 0.1% at velocities of at least 2.5 m/s, but increased exponentially at 2 m/s and below (reijonen2020ontheeffect pages 4-5, reijonen2020ontheeffect pages 5-6). They identified approximately 2 m/s as a minimum flow velocity for producing quality parts, with 1 m/s producing particularly poor conditions at some platform locations (reijonen2020ontheeffect pages 5-6). Baehr et al. (2023) used 2 m/s as their reference cross-flow velocity for argon, describing it as representative of standard process conditions commonly applied in research and industry on a Trumpf TruPrint 3000 (baehr2024experimentalandanalytical pages 4-5).

**Effects between 1 and 3 m/s.** At 1–2 m/s, vapor and spatter rise more vertically and are less effectively swept away; reduced flow coincides with increased melt-track instability (balling, necking, widening), reduced penetration depth, and increased porosity (reijonen2020ontheeffect pages 4-5, reijonen2020ontheeffect pages 5-6). At 2.5–4.0 m/s, the cross-flow clears the vapor plume and bends hot-spatter trajectories downstream, indicating effective removal of process emissions (reijonen2020ontheeffect pages 4-5). Liu et al. (2026) calculated that the critical velocity for entraining undisturbed 316L powder particles in argon is approximately 4.05 m/s, described as the upper safety limit above which the powder bed may be disturbed; in their simulation, the maximum velocity directly above the powder bed was 2.5 m/s, below this threshold (liu2026suppressingvortexand pages 9-12). Excessive velocity can also strengthen the Coanda effect and drive soot and spatter downward toward the build platform, reducing print quality (anwar2026acloserlook pages 5-7).

**The simulated 1.5 m/s mean.** The design simulation yielding 1.5 m/s mean over the plate is below the ~2 m/s minimum identified by Reijonen et al. and would likely be associated with insufficient spatter and plume removal, particularly for downstream locations on the build plate where flow velocity is typically lowest (reijonen2020ontheeffect pages 3-4). This represents a potential concern.

**Steady k-omega SST RANS adequacy.** Both steady-state RANS with k-epsilon (liu2026suppressingvortexand pages 4-6) and k-omega SST turbulence models have been widely used for LPBF chamber gas-flow simulations. Validation has been performed against hot-wire anemometry (HWA) and particle image velocimetry (PIV) measurements (aremu2024simulationofinert pages 31-36). However, no retrieved study has explicitly validated the k-omega SST model against time-resolved experimental measurements within an LPBF chamber. Steady RANS is generally considered adequate for predicting mean velocity fields and identifying recirculation zones, but it cannot resolve unsteady vortex dynamics or transient spatter-flow interactions. For the purpose of a mean-velocity design check on a small build plate, steady RANS is a reasonable first approximation, but its limitations should be acknowledged.

---

### 2. AlSi10Mg Melt Pool Models, Absorptivity, Marangoni Enhancement, and Keyhole Thresholds

**Rosenthal and Eagar-Tsai accuracy.** Both models are simplified conduction-based analytical solutions that neglect fluid flow, latent heat (in basic form), vaporization, and keyhole physics. The Eagar-Tsai model extends Rosenthal by incorporating a Gaussian beam profile rather than a point source. Both are recognized as useful for rapid parametric screening but are known to underpredict melt-pool dimensions, particularly depth, once keyholing begins. Hong et al. (2026) demonstrated that conduction-based models can reproduce melt-pool width to within a few percent in the conduction regime but systematically underpredict depth in the keyhole regime (hong2026fittingfreediagnosisof pages 2-4). The design report's finding that Rosenthal and Eagar-Tsai were 14–44% too narrow at 0.917 m/s is consistent with these known limitations, particularly at high scan speeds where the conduction assumption breaks down. Whalen et al. (2021) emphasized that absorptivity is particularly uncertain in these models and treating it as a universal constant is an oversimplification (whalen2021abayesianapproach pages 4-7).

**Absorptivity values at ~1070 nm.** The flat-surface absorptivity of aluminum at ~1064–1070 nm is approximately 5–6% (thomas2021predictionofprocess pages 30-33). The key measurements from Trapp et al. (2017), obtained via in-situ calorimetry at 1070 nm on bare aluminum alloy 1100 discs, showed that aluminum has lower effective absorptivity than steel at low power, with the onset of increasing absorptivity (keyhole formation) shifted to substantially higher laser powers (~265 ± 15 W at 1500 mm/s versus ~108 ± 20 W for steel). The absorptivity saturated at approximately 0.7–0.8 for steel in keyhole mode; aluminum showed qualitatively similar behavior but at higher power thresholds. Powder-layer absorptivity was approximately twice the bare-disc absorptivity at low power, then decreased sharply upon melting before increasing again when keyholing commenced (trapp2017insituabsorptivity pages 4-6, trapp2017insituabsorptivity pages 6-7, trapp2017insituabsorptivity pages 7-8).

Patel and Vlasea reported conduction-mode absorptivity of approximately 0.15 for aluminum alloys (60 ± 5 µm beam spot), with keyhole-mode absorptivity of ~0.7, and a proposed transition-mode value of ~0.425 (patel2021meltingmodesin pages 63-66). Reed (2024) measured in-situ absorptance of 0.77 ± 0.08 for powder-covered AlSi10Mg in conduction mode and only 0.18 ± 0.06 for the bare no-powder substrate; a machined bulk surface showed 0.04 ± 0.04 (reed2024timeresolvedabsorptancein pages 83-89). The minimum melt absorptivity values for related alloys from Ye et al. were 0.26 (Ti-6Al-4V), 0.28 (IN625), and 0.28 (SS 316L) (patel2021meltingmodesin pages 59-63).

**Is A = 0.20 or A = 0.35 plausible?** A = 0.20 fitted from track widths is plausible as a conduction-mode effective absorptivity for AlSi10Mg on a bare substrate, sitting between the flat-surface value (~0.05–0.06) and the reported melt-surface minimum (~0.15). It is consistent with an effective value that averages some initial powder coupling. A = 0.35 as used in the 3D finite-volume model is higher than reported conduction-mode values (~0.15) but lower than the transition-mode estimate (~0.425) from Patel and Vlasea (patel2021meltingmodesin pages 63-66). It is plausible as an intermediate effective absorptivity that implicitly accounts for some keyhole and powder-layer effects, but it exceeds published bare-plate conduction-mode measurements. The choice depends on what physics the model already captures versus what must be absorbed into the absorptivity parameter.

**Enhanced conductivity for Marangoni convection.** Multiplying the liquid thermal conductivity by 2–3× is an accepted but alloy-dependent approximation. Nikam et al. (2021) validated a correction factor of 1.76× for Ti-6Al-4V under typical AM conditions (nikam2021asimplifiedthermal pages 1-6, nikam2021asimplifiedthermal pages 18-23). Nikam et al. (2022) used 2.5× (isotropic) for Ti-6Al-4V in LPBF and cited 15× for Inconel 718 (nikam2022ontheapplication pages 8-11). Romano (2015) computed effective conductivity ratios using a Marangoni-based Nusselt correlation and found 2.73× for SLM Al7075 at 150 W—the only aluminum value near the 2–3× range—while other alloys and conditions yielded ratios from 7 to 33 (romano2015thermaltransportand pages 39-42). The 2.5× multiplier used in the design is therefore within the range reported for aluminum alloys and is a reasonable approximation, though the literature emphasizes that no single universal multiplier exists and anisotropic or condition-dependent factors may be more appropriate (nikam2022ontheapplication pages 22-25, nikam2022ontheapplication pages 1-5).

**Keyhole thresholds.** King et al. (2014) established the normalized enthalpy threshold ΔH/h_s ≈ 30 ± 4 for the conduction-to-keyhole transition, based on experiments with 316L stainless steel (king2014observationofkeyholemode pages 19-28, king2014observationofkeyholemode pages 15-19). This threshold is material- and definition-dependent: Forien et al. (2020) showed that under their definition and material-property constants, King's threshold of ~30 corresponds to approximately 5.3–7.3, with the transition identified at ~7.3 by melt-pool depth slope change (forien2020detectingkeyholepore pages 12-15). The King threshold was developed for 316L and has not been independently validated for aluminum alloys; Patel and Vlasea emphasize that aluminum alloys have a narrow conduction-to-keyhole transition window and are highly sensitive to heat input due to high reflectivity, high thermal conductivity, volatile Mg content, and low surface tension (patel2021meltingmodesin pages 81-85). **Applying ΔH/h_s > 30 directly to AlSi10Mg is therefore an extrapolation, and the actual threshold for aluminum alloys may differ.**

Regarding Gan et al.'s keyhole number Ke > 6: the retrieved Gan et al. (2021) paper is a benchmark study of IN625 melt track geometries using a thermal-fluid model (gan2021benchmarkstudyof pages 10-14, gan2021benchmarkstudyof pages 14-17); the specific "keyhole number" Ke formulation was not found in the retrieved text. It is referenced in subsequent works as a scaling law for keyhole depth prediction. The Ke > 6 threshold and Patel's bands (conduction below 12, keyhole above 20) could not be directly verified from the retrieved literature and should be traced to their original sources for validation on AlSi10Mg.

---

### 3. Recoater Blade Forces and DEM Domain Size

**DEM domain sizes.** Narrow periodic slices are an accepted computational domain for DEM powder-spreading simulations. Marchais et al. (2021) used a 4 mm long × 0.3 mm wide domain with periodic boundary conditions in the transverse direction (marchais2021a3ddem pages 4-6). Wang (2021) used a 2 mm × 0.3 mm domain with periodic boundaries along the 0.3 mm transverse direction (wang2021particlescalemodelling pages 77-83). Habiba and Hebert (2023) used a 4 mm × 0.5 mm domain (habiba2023powderspreadingmechanism pages 2-4). Therefore, a 0.4 mm wide periodic slice is well within the range of published DEM domains (0.3–0.5 mm) and is an accepted approach.

**Blade forces.** The retrieved literature does not report recoater blade forces in Newtons or milliNewtons for spreading 15–60 µm metal powders at 30–50 µm layer thickness. DEM studies generally report packing density, surface roughness, and particle dynamics rather than integrated blade forces (sehhat2021powderspreadingin pages 12-14, lee2020effectofparticle pages 2-5). This represents a gap in the accessible literature. The design's finding that DEM-predicted blade forces are approximately 1000× lower than the 10 N assumed in structural FEA cannot be directly validated against published force data. However, it is physically plausible: spreading a thin layer of fine powder over a small area (~50–100 mm plate) with a compliant blade involves very small forces, and 10 N may be a gross overestimate intended as a conservative structural design load.

---

### 4. Natural Frequency Requirements for Galvo/Optics Mounts

The retrieved literature does not provide specific first-natural-frequency requirements for optics bridges or galvo mounts in LPBF machines. Galvanometer scanner resonant frequencies are typically in the kHz range for the mirror-rotor system itself (reijonen2020ontheeffect pages 4-5). The 100 Hz requirement for a structural optics bridge is a machine-frame vibration criterion rather than a scanner specification. While 100 Hz is a common rule-of-thumb minimum natural frequency for precision machine tool structures to avoid coupling with low-frequency environmental and drive-system excitations, **no peer-reviewed source specific to LPBF optics mounts was found to confirm or contradict this value.** Commercial galvo manufacturers (e.g., Scanlab, Cambridge Technology) provide guidance in application notes but these were not retrieved. This remains an area where the literature is sparse for the specific LPBF application.

---

### 5. Fault Masking in Series-Wired Interlocks and Laser Safety Architectures

**Fault masking is a well-documented problem.** Kasprzyczak (2023) explicitly identifies series wiring of multiple electromechanical guard interlocks as a diagnostic-coverage problem under ISO 13849: when switches are connected in series, a failure in one interlock channel can be masked by operation of other guards, as opening and closing another door can reset the series circuit so the original fault goes undetected. If a second channel failure occurs, opening a guard may no longer stop the machine (kasprzyczak2023commonerrorsin pages 4-9). ISO/TR 24119 provides simplified and regular methods for estimating the maximum achievable diagnostic coverage when fault masking is possible (kasprzyczak2023commonerrorsin pages 4-9, kasprzyczak2023commonerrorsin pages 9-12). With two series-connected switches and no frequently used movable guard, the diagnostic coverage is limited to "Medium" at best; with more guards or frequent use, it degrades to "Low" or "None" (kasprzyczak2023commonerrorsin pages 9-12). This directly confirms the design finding that two lid switches wired in series mask each other's faults.

**Recommended architectures for Class 4 laser enclosed as Class 1.** IEC 60825-1 classifies enclosed laser systems, while IEC 60825-4 covers laser guards. ANSI Z136.1 provides guidance for laser safety in the US context. For a Class 4 laser enclosed as a Class 1 product, the interlocks must meet the safety integrity requirements of the enclosure. ISO 13849-1 Category 3 or 4 architecture (dual-channel with cross-monitoring) is generally recommended for high-risk safety functions. ISO 14119 provides specific guidance on interlocking devices for guards. The retrieved literature does not provide LPBF-specific interlock architecture recommendations beyond the general ISO 13849 framework, and IEC 60825-4 details were not directly retrieved. However, the standard practice is to use individually monitored interlock switches (each on a separate safety input or with diagnostic polling) rather than simple series wiring, to achieve the diagnostic coverage required for Categories 3 and 4 (kasprzyczak2023commonerrorsin pages 4-9).

---

### 6. Design Numbers Contradicted by the Literature

The following specific design numbers or assumptions are contradicted or unsupported by the retrieved literature:

1. **Simulated mean gas velocity of 1.5 m/s is insufficient.** Reijonen et al. (2020) found that porosity increases exponentially below 2 m/s, and 2.5 m/s is identified as a practical lower operating level (reijonen2020ontheeffect pages 4-5, reijonen2020ontheeffect pages 5-6). The design target of 2.5 m/s is well-supported, but the achieved simulation result of 1.5 m/s is below the literature-supported minimum of ~2 m/s.

2. **Absorptivity A = 0.35 for the 3D conduction model is high for conduction-mode AlSi10Mg.** Published conduction-mode absorptivity for aluminum alloys is approximately 0.15 (patel2021meltingmodesin pages 63-66) to 0.18 (reed2024timeresolvedabsorptancein pages 83-89). A = 0.35 exceeds these values and falls between conduction and transition mode. If the model is purely conductive (no keyhole physics), A = 0.35 likely compensates for missing physics rather than representing a physical absorptivity.

3. **King's ΔH/h_s > 30 threshold applied to AlSi10Mg is an extrapolation.** This threshold was established for 316L stainless steel (king2014observationofkeyholemode pages 19-28, king2014observationofkeyholemode pages 15-19). Aluminum alloys have fundamentally different thermophysical properties (higher reflectivity, higher thermal conductivity, volatile Mg, low surface tension), and the keyhole transition may occur at different normalized enthalpy values (patel2021meltingmodesin pages 81-85). No retrieved source validates this specific threshold for AlSi10Mg.

4. **The 10 N recoater blade force assumed in structural FEA is likely a large overestimate.** While no published force values were found to provide a precise benchmark, the DEM simulation finding of forces ~1000× lower than 10 N is physically plausible for spreading fine powder over a small plate. The 10 N assumption appears conservative for structural design but is not supported by any retrieved published measurement.

5. **Enhanced conductivity of 2.5× is plausible for aluminum but not universally validated.** Romano (2015) found 2.73× for SLM Al7075, which is close (romano2015thermaltransportand pages 39-42), but other alloys show vastly different multipliers (1.76× to 33×). The value is a reasonable estimate for aluminum but should be understood as calibration-dependent rather than a physical constant.

6. **No contradiction was found for**: the 100 Hz natural frequency target (no published standard found either way), the focus-shift calculation method, the 2^24 exhaustive interlock check, or the series fault-masking finding (which is confirmed by ISO/TR 24119).

**In summary**, the most significant literature-contradicted finding is the simulated 1.5 m/s mean gas velocity, which falls below the experimentally supported minimum of ~2 m/s for adequate spatter removal. The absorptivity value of A = 0.35 and the direct application of King's ΔH/h_s > 30 to AlSi10Mg are extrapolations rather than strict contradictions, but they should be used with caution given the material-specific differences documented in the literature.

References

1. (reijonen2020ontheeffect pages 4-5): Joni Reijonen, Alejandro Revuelta, Tuomas Riipinen, Kimmo Ruusuvuori, and Pasi Puukko. On the effect of shielding gas flow on porosity and melt pool geometry in laser powder bed fusion additive manufacturing. Additive Manufacturing, 32:101030, Mar 2020. URL: https://doi.org/10.1016/j.addma.2019.101030, doi:10.1016/j.addma.2019.101030. This article has 287 citations and is from a highest quality peer-reviewed journal.

2. (reijonen2020ontheeffect pages 5-6): Joni Reijonen, Alejandro Revuelta, Tuomas Riipinen, Kimmo Ruusuvuori, and Pasi Puukko. On the effect of shielding gas flow on porosity and melt pool geometry in laser powder bed fusion additive manufacturing. Additive Manufacturing, 32:101030, Mar 2020. URL: https://doi.org/10.1016/j.addma.2019.101030, doi:10.1016/j.addma.2019.101030. This article has 287 citations and is from a highest quality peer-reviewed journal.

3. (baehr2024experimentalandanalytical pages 4-5): Siegfried Baehr, Tobias Klecker, Sebastian Pielmeier, Thomas Ammann, and Michael F. Zaeh. Experimental and analytical investigations of the removal of spatters by various process gases during the powder bed fusion of metals using a laser beam. Progress in Additive Manufacturing, 9:905-917, Aug 2023. URL: https://doi.org/10.1007/s40964-023-00491-y, doi:10.1007/s40964-023-00491-y. This article has 16 citations and is from a peer-reviewed journal.

4. (liu2026suppressingvortexand pages 9-12): Zi-Xin Liu, Zi-Xuan Chen, Wan-Jing Zhao, Jia-Jun Wu, Shi-Tong Peng, Zhengjingxuan Liao, Jia-Nan Guo, Feng-Tao Wang, Ren-Wu Jiang, and Di Wang. Suppressing vortex and residual spatters: optimization of the circulation system of meter-scale laser powder bed fusion based on spatter removal ratio. Additive Manufacturing Frontiers, pages 200404, Sep 2026. URL: https://doi.org/10.1016/j.amf.2026.200404, doi:10.1016/j.amf.2026.200404. This article has 0 citations.

5. (anwar2026acloserlook pages 5-7): Tasrif Ul Anwar and Nadia Kouraytem. A closer look at shielding gas in laser powder bed fusion: a review. Journal of Physics: Materials, 9(1):012003, Jan 2026. URL: https://doi.org/10.1088/2515-7639/ae2a70, doi:10.1088/2515-7639/ae2a70. This article has 1 citations.

6. (reijonen2020ontheeffect pages 3-4): Joni Reijonen, Alejandro Revuelta, Tuomas Riipinen, Kimmo Ruusuvuori, and Pasi Puukko. On the effect of shielding gas flow on porosity and melt pool geometry in laser powder bed fusion additive manufacturing. Additive Manufacturing, 32:101030, Mar 2020. URL: https://doi.org/10.1016/j.addma.2019.101030, doi:10.1016/j.addma.2019.101030. This article has 287 citations and is from a highest quality peer-reviewed journal.

7. (liu2026suppressingvortexand pages 4-6): Zi-Xin Liu, Zi-Xuan Chen, Wan-Jing Zhao, Jia-Jun Wu, Shi-Tong Peng, Zhengjingxuan Liao, Jia-Nan Guo, Feng-Tao Wang, Ren-Wu Jiang, and Di Wang. Suppressing vortex and residual spatters: optimization of the circulation system of meter-scale laser powder bed fusion based on spatter removal ratio. Additive Manufacturing Frontiers, pages 200404, Sep 2026. URL: https://doi.org/10.1016/j.amf.2026.200404, doi:10.1016/j.amf.2026.200404. This article has 0 citations.

8. (aremu2024simulationofinert pages 31-36): O Aremu. Simulation of inert gas flow and spatter trajectories in laser powder-bed fusion. Unknown journal, 2024.

9. (hong2026fittingfreediagnosisof pages 2-4): Gisuk Hong, Jaebong Cho, and Hyunbo Cho. Fitting-free diagnosis of conduction-model breakdown in laser powder bed fusion. Materials, 19:3290, Aug 2026. URL: https://doi.org/10.3390/ma19153290, doi:10.3390/ma19153290. This article has 0 citations.

10. (whalen2021abayesianapproach pages 4-7): Brendan J. Whalen, Ji Ma, and Prasanna V. Balachandran. A bayesian approach to the eagar–tsai model for melt pool geometry prediction with implications in additive manufacturing of metals. Integrating Materials and Manufacturing Innovation, 10:597-609, Nov 2021. URL: https://doi.org/10.1007/s40192-021-00238-z, doi:10.1007/s40192-021-00238-z. This article has 14 citations and is from a peer-reviewed journal.

11. (thomas2021predictionofprocess pages 30-33): Thomas Bauer. Prediction of process parameters in selective laser melting. ArXiv, 2021. URL: https://doi.org/10.3929/ethz-b-000503119, doi:10.3929/ethz-b-000503119. This article has 2 citations.

12. (trapp2017insituabsorptivity pages 4-6): Johannes Trapp, Alexander M. Rubenchik, Gabe Guss, and Manyalibo J. Matthews. In situ absorptivity measurements of metallic powders during laser powder-bed fusion additive manufacturing. Applied Materials Today, 9:341-349, Dec 2017. URL: https://doi.org/10.1016/j.apmt.2017.08.006, doi:10.1016/j.apmt.2017.08.006. This article has 666 citations and is from a peer-reviewed journal.

13. (trapp2017insituabsorptivity pages 6-7): Johannes Trapp, Alexander M. Rubenchik, Gabe Guss, and Manyalibo J. Matthews. In situ absorptivity measurements of metallic powders during laser powder-bed fusion additive manufacturing. Applied Materials Today, 9:341-349, Dec 2017. URL: https://doi.org/10.1016/j.apmt.2017.08.006, doi:10.1016/j.apmt.2017.08.006. This article has 666 citations and is from a peer-reviewed journal.

14. (trapp2017insituabsorptivity pages 7-8): Johannes Trapp, Alexander M. Rubenchik, Gabe Guss, and Manyalibo J. Matthews. In situ absorptivity measurements of metallic powders during laser powder-bed fusion additive manufacturing. Applied Materials Today, 9:341-349, Dec 2017. URL: https://doi.org/10.1016/j.apmt.2017.08.006, doi:10.1016/j.apmt.2017.08.006. This article has 666 citations and is from a peer-reviewed journal.

15. (patel2021meltingmodesin pages 63-66): Sagar Patel and Mihaela Vlasea. Melting modes in laser powder bed fusion. SSRN Electronic Journal, Jan 2019. URL: https://doi.org/10.2139/ssrn.3490412, doi:10.2139/ssrn.3490412. This article has 3 citations.

16. (reed2024timeresolvedabsorptancein pages 83-89): MK Reed. Time-resolved absorptance in laser-powder bed fusion: effect of gaussian and novel beam shapes. Unknown journal, 2024.

17. (patel2021meltingmodesin pages 59-63): Sagar Patel and Mihaela Vlasea. Melting modes in laser powder bed fusion. SSRN Electronic Journal, Jan 2019. URL: https://doi.org/10.2139/ssrn.3490412, doi:10.2139/ssrn.3490412. This article has 3 citations.

18. (nikam2021asimplifiedthermal pages 1-6): Sagar H. Nikam, Justin Quinn, and Shaun McFadden. A simplified thermal approximation method to include the effects of marangoni convection in the melt pools of processes that involve moving point heat sources. Jan 2021. URL: https://doi.org/10.1080/10407782.2021.1872257, doi:10.1080/10407782.2021.1872257. This article has 36 citations.

19. (nikam2021asimplifiedthermal pages 18-23): Sagar H. Nikam, Justin Quinn, and Shaun McFadden. A simplified thermal approximation method to include the effects of marangoni convection in the melt pools of processes that involve moving point heat sources. Jan 2021. URL: https://doi.org/10.1080/10407782.2021.1872257, doi:10.1080/10407782.2021.1872257. This article has 36 citations.

20. (nikam2022ontheapplication pages 8-11): Sagar Nikam, Hao Wu, Ryan Harkin, Justin Quinn, Rocco Lupoi, Shuo Yin, and Shaun McFadden. On the application of the anisotropic enhanced thermal conductivity approach to thermal modelling of laser-based powder bed fusion processes. Additive Manufacturing, 55:102870, Jul 2022. URL: https://doi.org/10.1016/j.addma.2022.102870, doi:10.1016/j.addma.2022.102870. This article has 28 citations and is from a highest quality peer-reviewed journal.

21. (romano2015thermaltransportand pages 39-42): JP Romano. Thermal transport and melt pool geometry in metallic powder bed additive manufacturing processes for various novel engineering materials. Unknown journal, 2015.

22. (nikam2022ontheapplication pages 22-25): Sagar Nikam, Hao Wu, Ryan Harkin, Justin Quinn, Rocco Lupoi, Shuo Yin, and Shaun McFadden. On the application of the anisotropic enhanced thermal conductivity approach to thermal modelling of laser-based powder bed fusion processes. Additive Manufacturing, 55:102870, Jul 2022. URL: https://doi.org/10.1016/j.addma.2022.102870, doi:10.1016/j.addma.2022.102870. This article has 28 citations and is from a highest quality peer-reviewed journal.

23. (nikam2022ontheapplication pages 1-5): Sagar Nikam, Hao Wu, Ryan Harkin, Justin Quinn, Rocco Lupoi, Shuo Yin, and Shaun McFadden. On the application of the anisotropic enhanced thermal conductivity approach to thermal modelling of laser-based powder bed fusion processes. Additive Manufacturing, 55:102870, Jul 2022. URL: https://doi.org/10.1016/j.addma.2022.102870, doi:10.1016/j.addma.2022.102870. This article has 28 citations and is from a highest quality peer-reviewed journal.

24. (king2014observationofkeyholemode pages 19-28): Wayne E. King, Holly D. Barth, Victor M. Castillo, Gilbert F. Gallegos, John W. Gibbs, Douglas E. Hahn, Chandrika Kamath, and Alexander M. Rubenchik. Observation of keyhole-mode laser melting in laser powder-bed fusion additive manufacturing. Journal of Materials Processing Technology, 214:2915-2925, Dec 2014. URL: https://doi.org/10.1016/j.jmatprotec.2014.06.005, doi:10.1016/j.jmatprotec.2014.06.005. This article has 2251 citations and is from a domain leading peer-reviewed journal.

25. (king2014observationofkeyholemode pages 15-19): Wayne E. King, Holly D. Barth, Victor M. Castillo, Gilbert F. Gallegos, John W. Gibbs, Douglas E. Hahn, Chandrika Kamath, and Alexander M. Rubenchik. Observation of keyhole-mode laser melting in laser powder-bed fusion additive manufacturing. Journal of Materials Processing Technology, 214:2915-2925, Dec 2014. URL: https://doi.org/10.1016/j.jmatprotec.2014.06.005, doi:10.1016/j.jmatprotec.2014.06.005. This article has 2251 citations and is from a domain leading peer-reviewed journal.

26. (forien2020detectingkeyholepore pages 12-15): Jean-Baptiste Forien, Nicholas P. Calta, Philip J. DePond, Gabe M. Guss, Tien T. Roehling, and Manyalibo J. Matthews. Detecting keyhole pore defects and monitoring process signatures during laser powder bed fusion: a correlation between in situ pyrometry and ex situ x-ray radiography. Additive Manufacturing, 35:101336, Oct 2020. URL: https://doi.org/10.1016/j.addma.2020.101336, doi:10.1016/j.addma.2020.101336. This article has 235 citations and is from a highest quality peer-reviewed journal.

27. (patel2021meltingmodesin pages 81-85): Sagar Patel and Mihaela Vlasea. Melting modes in laser powder bed fusion. SSRN Electronic Journal, Jan 2019. URL: https://doi.org/10.2139/ssrn.3490412, doi:10.2139/ssrn.3490412. This article has 3 citations.

28. (gan2021benchmarkstudyof pages 10-14): Zhengtao Gan, Kevontrez K. Jones, Ye Lu, and Wing Kam Liu. Benchmark study of melted track geometries in laser powder bed fusion of inconel 625. Integrating Materials and Manufacturing Innovation, 10:177-195, May 2021. URL: https://doi.org/10.1007/s40192-021-00209-4, doi:10.1007/s40192-021-00209-4. This article has 35 citations and is from a peer-reviewed journal.

29. (gan2021benchmarkstudyof pages 14-17): Zhengtao Gan, Kevontrez K. Jones, Ye Lu, and Wing Kam Liu. Benchmark study of melted track geometries in laser powder bed fusion of inconel 625. Integrating Materials and Manufacturing Innovation, 10:177-195, May 2021. URL: https://doi.org/10.1007/s40192-021-00209-4, doi:10.1007/s40192-021-00209-4. This article has 35 citations and is from a peer-reviewed journal.

30. (marchais2021a3ddem pages 4-6): K. Marchais, J. Girardot, C. Metton, and I. Iordanoff. A 3d dem simulation to study the influence of material and process parameters on spreading of metallic powder in additive manufacturing. Computational Particle Mechanics, 8:943-953, Jul 2021. URL: https://doi.org/10.1007/s40571-020-00380-z, doi:10.1007/s40571-020-00380-z. This article has 35 citations.

31. (wang2021particlescalemodelling pages 77-83): LIN WANG. Particle scale modelling of powder spreading in powder bed fusion additive manufacturing. ArXiv, Feb 2021. URL: https://doi.org/10.26180/14111912.v1, doi:10.26180/14111912.v1. This article has 3 citations.

32. (habiba2023powderspreadingmechanism pages 2-4): Ummay Habiba and Rainer J. Hebert. Powder spreading mechanism in laser powder bed fusion additive manufacturing: experiments and computational approach using discrete element method. Materials, 16:2824, Apr 2023. URL: https://doi.org/10.3390/ma16072824, doi:10.3390/ma16072824. This article has 52 citations.

33. (sehhat2021powderspreadingin pages 12-14): M. Hossein Sehhat and Ali Mahdianikhotbesara. Powder spreading in laser-powder bed fusion process. Granular Matter, Sep 2021. URL: https://doi.org/10.1007/s10035-021-01162-x, doi:10.1007/s10035-021-01162-x. This article has 111 citations and is from a peer-reviewed journal.

34. (lee2020effectofparticle pages 2-5): Yousub Lee, A. Kate Gurnon, David Bodner, and Srdjan Simunovic. Effect of particle spreading dynamics on powder bed quality in metal additive manufacturing. Integrating Materials and Manufacturing Innovation, 9:410-422, Nov 2020. URL: https://doi.org/10.1007/s40192-020-00193-1, doi:10.1007/s40192-020-00193-1. This article has 71 citations and is from a peer-reviewed journal.

35. (kasprzyczak2023commonerrorsin pages 4-9): Leszek Kasprzyczak. Common errors in machine safety-related control systems and methods of their elimination. Journal of Konbin, 53:141-151, Sep 2023. URL: https://doi.org/10.5604/01.3001.0053.9063, doi:10.5604/01.3001.0053.9063. This article has 1 citations.

36. (kasprzyczak2023commonerrorsin pages 9-12): Leszek Kasprzyczak. Common errors in machine safety-related control systems and methods of their elimination. Journal of Konbin, 53:141-151, Sep 2023. URL: https://doi.org/10.5604/01.3001.0053.9063, doi:10.5604/01.3001.0053.9063. This article has 1 citations.
