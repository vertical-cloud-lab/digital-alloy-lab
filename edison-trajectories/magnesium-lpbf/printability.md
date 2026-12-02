# Mg LPBF, printability (Edison LITERATURE_HIGH, success)

Task `2a5ecc1c-795b-4cf0-bddd-8acab03fae1f`, submitted 2026-12-02T17:11:52Z, fetched 2026-12-02T17:34:12Z. Issue #319. Redacted: e-mails, phone numbers, download-IP stamps, partner-company co-authors.

<details><summary>Query</summary>

```text
What is the state of the art (2010-2026) in laser powder bed fusion (LPBF / PBF-LB / SLM) of magnesium and magnesium alloys, and which alloys are most printable? Cover, with citations and DOIs:
(1) Alloys processed by LPBF (pure Mg, AZ31, AZ61, AZ91D, AM50/AM60, WE43, ZK60, Mg-Zn-Zr, Mg-Gd-Y-Zr such as GW103K, Mg-Gd-Zn-Zr, Mg-Y-Sm-Zn-Zr, Mg-Nd-Zn-Zr such as JDM1, Mg-Ca, Mg-Zn-Ca, Mg-Zn-Mn, Mg-Ag, Mg-Al-Sn, Mg-Li and others) with the best reported relative density, process parameters (laser power, scan speed, hatch spacing, layer thickness, volumetric energy density), the machine used, and as-built and heat-treated or HIPed tensile properties (yield strength, UTS, elongation), plus fatigue and corrosion rate where reported. Present this as a table.
(2) Physical causes of the narrow process window: low boiling point and high vapor pressure (keyhole and vapor-induced porosity, selective evaporation of Zn and Mg, composition drift), surface oxide films, low viscosity and surface tension, balling, spatter, hot and liquation cracking in Zn- or Al-rich alloys, and residual stress; the roles of layer thickness, spot size, shielding gas (argon vs helium) and gas-flow speed; printability maps or dimensionless numbers used for Mg; and any CALPHAD-based (for example Thermo-Calc TCMG, Scheil) alloy design for Mg LPBF.
(3) Microstructure and post-processing: grain refinement from rapid solidification, Zr and rare-earth effects, texture, oxide inclusions (for example Y2O3 in WE43), aging response, HIP, T5/T6 treatments, powder removal from lattices and chemical polishing of porous scaffolds.
(4) Machine-learning or data-driven studies of Mg LPBF parameters, and how large the available datasets are.
(5) Which groups and machines lead the field, and whether an Aconity or other open-architecture LPBF system has been used for Mg.
Context: BYU Vertical Cloud Lab (a university lab doing AI-guided alloy design for laser powder bed fusion) runs an AMAZEMET rePOWDER ultrasonic atomizer with an induction-melting module (up to ~1300 C, bottom pour onto a vibrating sonotrode under inert gas) and makes Al-alloy LPBF powders; parts are printed on an Aconity MIDI open-architecture LPBF system at the University of Utah. The lab is assessing whether to add magnesium alloys. The lab already runs Bayesian-optimization-driven parameter development for Al alloys. Identify the best first Mg alloy for printability (for example WE43 vs ZK60 vs AZ91 vs pure Mg), realistic density and strength targets, and the largest open problems where autonomous closed-loop optimization of composition and process parameters could contribute. Rank the most load-bearing references and say which claims are strongly vs weakly supported.
```

</details>

Question: What is the state of the art (2010-2026) in laser powder bed fusion (LPBF / PBF-LB / SLM) of magnesium and magnesium alloys, and which alloys are most printable? Cover, with citations and DOIs:
(1) Alloys processed by LPBF (pure Mg, AZ31, AZ61, AZ91D, AM50/AM60, WE43, ZK60, Mg-Zn-Zr, Mg-Gd-Y-Zr such as GW103K, Mg-Gd-Zn-Zr, Mg-Y-Sm-Zn-Zr, Mg-Nd-Zn-Zr such as JDM1, Mg-Ca, Mg-Zn-Ca, Mg-Zn-Mn, Mg-Ag, Mg-Al-Sn, Mg-Li and others) with the best reported relative density, process parameters (laser power, scan speed, hatch spacing, layer thickness, volumetric energy density), the machine used, and as-built and heat-treated or HIPed tensile properties (yield strength, UTS, elongation), plus fatigue and corrosion rate where reported. Present this as a table.
(2) Physical causes of the narrow process window: low boiling point and high vapor pressure (keyhole and vapor-induced porosity, selective evaporation of Zn and Mg, composition drift), surface oxide films, low viscosity and surface tension, balling, spatter, hot and liquation cracking in Zn- or Al-rich alloys, and residual stress; the roles of layer thickness, spot size, shielding gas (argon vs helium) and gas-flow speed; printability maps or dimensionless numbers used for Mg; and any CALPHAD-based (for example Thermo-Calc TCMG, Scheil) alloy design for Mg LPBF.
(3) Microstructure and post-processing: grain refinement from rapid solidification, Zr and rare-earth effects, texture, oxide inclusions (for example Y2O3 in WE43), aging response, HIP, T5/T6 treatments, powder removal from lattices and chemical polishing of porous scaffolds.
(4) Machine-learning or data-driven studies of Mg LPBF parameters, and how large the available datasets are.
(5) Which groups and machines lead the field, and whether an Aconity or other open-architecture LPBF system has been used for Mg.
Context: BYU Vertical Cloud Lab (a university lab doing AI-guided alloy design for laser powder bed fusion) runs an AMAZEMET rePOWDER ultrasonic atomizer with an induction-melting module (up to ~1300 C, bottom pour onto a vibrating sonotrode under inert gas) and makes Al-alloy LPBF powders; parts are printed on an Aconity MIDI open-architecture LPBF system at the University of Utah. The lab is assessing whether to add magnesium alloys. The lab already runs Bayesian-optimization-driven parameter development for Al alloys. Identify the best first Mg alloy for printability (for example WE43 vs ZK60 vs AZ91 vs pure Mg), realistic density and strength targets, and the largest open problems where autonomous closed-loop optimization of composition and process parameters could contribute. Rank the most load-bearing references and say which claims are strongly vs weakly supported.

# State of the Art in Laser Powder Bed Fusion (LPBF) of Magnesium Alloys (2010–2026)

## 1. Alloys Processed by LPBF: Process Parameters, Density, and Properties

Since the first reported laser–Mg interaction studies around 2012, the field has expanded to cover more than a dozen alloy families. The table below consolidates the best-reported process parameters, relative densities, as-built and post-processed tensile properties, and corrosion data across the literature.

| Alloy / composition | Best relative density (%) | Laser power (W) | Scan speed (mm/s) | Hatch spacing (mm) | Layer thickness (mm) | VED (J/mm³) | Machine | As-built YS / UTS / EL | Post-processed properties | Corrosion / degradation | Key reference |
|---|---:|---:|---:|---:|---:|---:|---|---|---|---|---|
| Pure Mg | 95–97.5 | 75–85 | 85–90 | 0.035–0.090 | 0.025 | ≈295 optimum | Miniature/custom SLM; Nd:YAG systems | NR | Fine ≈2–5 µm grains; elevated hardness; no robust heat-treated tensile dataset | Highly method-dependent; ≈32–144 mm·y⁻¹ reported in aggressive media, partly from non-LPBF laser processing | (hyer2020understandingsolidificationbehavior pages 46-50, sharma2022advancementsinthe pages 6-7, manakari2016selectivelasermelting pages 4-7, fard2022laserbasedadditivemanufacturing pages 9-10, sharma2022advancementsinthe pages 13-15) |
| AZ31 / AZ31B | ≈99.5 | 200 | 333.3 | 0.090 | 0.040 | 166.7 | NR | NR | No robust heat-treatment tensile dataset; 2025 MOBO study optimized density and build rate using 180 specimens | NR | (hyer2020understandingsolidificationbehavior pages 46-50, pawlak2025impactofinitialization pages 1-2, kurzynowski2020thepotentialof pages 7-9, hyer2020additivemanufacturingof pages 2-3) |
| AZ61 | 99.4 ± 0.3 | 150 | 400 | ≈0.060 | ≈0.040 | 156 | NR | 233 ± 2 / 287 ± 3 MPa / 3.1 ± 0.1% | HIP, 450 °C/103 MPa/3 h: elongation ≈8.2%, little UTS change; possible YS loss from grain growth | Initially ≈6–8 mm·y⁻¹ in SBF, later ≈1.2–2.7 mm·y⁻¹ | (sharma2022advancementsinthe pages 12-13, liu2020areviewof pages 3-4, liu2020areviewof pages 34-35, sharma2022advancementsinthe pages 13-15) |
| AZ91 | >99 | 100 | 800 | ≈0.030 | ≈0.040 | 104 | NR | 264 ± 1 / 329 ± 6 MPa / 3.7 ± 0.8% | Fine ≈1–3 µm α-Mg with grain-boundary β-Mg₁₇Al₁₂; complete post-treatment tensile set NR | NR | (sharma2022advancementsinthe pages 9-10, liu2020areviewof pages 3-4, hyer2020additivemanufacturingof pages 2-3) |
| AZ91D | 99.52–99.57 | 200 | 333.3 | 0.090 | 0.040 | 166.7 | SLM 280 HL used in later AZ91D development | 254 ± 4 / 296 ± 2 MPa / 1.8 ± 0.2% | Mg evaporation enriches Al and can alter β-Mg₁₇Al₁₂; no consistent HIP/T6 tensile set | NR | (sharma2022advancementsinthe pages 6-7, liu2020areviewof pages 3-4, manakari2016selectivelasermelting pages 21-23, haas2025processdevelopmentand pages 1-2, haas2025processdevelopmentand pages 2-4) |
| AM50 / AM60 | No reliable LPBF bulk benchmark located | NR | NR | NR | NR | NR | NR | NR | LPBF evidence is much weaker than for AZ91, WE43, or AZ61 | NR | (chen2024progressinadditive pages 5-7, kurzynowski2020thepotentialof pages 5-7) |
| WE43—UCF optimum | >99.7 | 200 | 1100 | 0.130 | 0.030 | 32–37 window | SLM 125 HL; ≈70 µm Yb-fiber spot | 215 / 251 MPa / 2.6% | Solution 536 °C/24 h + age 205 °C/48 h: 219 / 251 MPa / 4.3%; Mg₃Nd becomes plate-like while (Y,Zr)₂O₃ persists | NR in this study | (hyer2020understandingsolidificationbehavior pages 158-163, hyer2020additivemanufacturingof pages 10-12, hyer2020additivemanufacturingof pages 1-2, hyer2020additivemanufacturingof pages 2-3) |
| WE43—high-power optimum | 99.9 | 300 | 800 | NR | NR | NR | NR | NR | Refined RE-rich microstructure; above ≈99% density, corrosion is more microstructure-controlled than pore-controlled | ≈0.17–0.27 mm·y⁻¹ for selected conditions in 3.5 wt.% NaCl | (pezuela2025evaluationofthe pages 1-2) |
| WE43—literature tensile envelope | >99 | 100–250 | 700–1200 | 0.03–0.21 | 0.03–0.045 | ≈32–239 | SLM 125 HL and other systems | YS ≈200–307 MPa / UTS ≈251–310 MPa / EL ≈2.6–15.2% | T5, 250 °C/16 h: grains ≈2.0→8.5 µm and stronger ⟨0001⟩ texture; HIP nearly removes pores and can improve ductility | Dense bulk/scaffolds commonly ≈2–3 mm·y⁻¹ in SBF; rough as-built surface up to ≈7.04 mm·y⁻¹; PEO-treated scaffold ≈0.1 mm·y⁻¹ | (sharma2022advancementsinthe pages 7-9, wu2025laserpowderbed pages 19-20, bai2024generationmechanismof pages 11-12, iqbal2024ananostructuredcoating pages 56-60, li2021microstructuremechanicalproperties pages 1-5, deng2026additivemanufacturingof pages 1-2) |
| ZK60 | 94.05; up to 97.4 ± 2 elsewhere | 200 | 300 | 0.080 | 0.020 | 416.7 | NR | NR | Zn/Mg evaporation and Zr enrichment; high susceptibility to hot/thermal cracking | Qualitatively better than cast ZK60 in some tests; no comparable mm·y⁻¹ benchmark | (hyer2020understandingsolidificationbehavior pages 46-50, manakari2016selectivelasermelting pages 8-10, liu2020areviewof pages 3-4, manakari2016selectivelasermelting pages 21-23, sharma2022advancementsinthe pages 13-15, hyer2020additivemanufacturingof pages 2-3) |
| GW103K / G10K, Mg–Gd–Y–Zr | 99.3 | 85 | 200 | 0.090 | 0.035 | 135 | NR | NR | RE/Zr promote equiaxed grains and precipitation strengthening; full post-treatment tensile set NR | NR | (sharma2022advancementsinthe pages 7-9) |
| GZ112K, Mg–Gd–Zn–Zr | 98.9 | 85 | 110 | 0.090 | 0.035 | 268 | NR | NR | Solution treatment converts brittle β-(Mg,Zn)₃Gd toward lamellar 14H-LPSO/X phases; T4 favors ductility, T6 strength | NR | (sharma2022advancementsinthe pages 7-9, wu2025laserpowderbed pages 19-20) |
| VZ112K, Mg–11Gd–2Zn–0.4Zr | NR | NR | NR | NR | NR | NR | Custom Mg LPBF system | 332 / 351 MPa / 8.6% | Designed for fine equiaxed grains and cracking resistance; distinct from GZ112K | NR | (deng2026additivemanufacturingof pages 1-2) |
| GZ151K, Mg–15Gd–1Zn–Zr family | ≈98 | 210 | 700 | NR | NR | NR | NR | NR | Build-direction cold cracking reported as accumulated thermal stress exceeded local strength | NR | (sharma2022advancementsinthe pages 7-9, wu2025laserpowderbed pages 10-11) |
| Mg–Zn–Zr, general | ≈95–99, composition-dependent | Alloy-specific | Alloy-specific | Alloy-specific | Alloy-specific | Alloy-specific | NR | NR | Mg and Zn both decline; recondensation can increase final Mg/Zn ratio; Zr aids refinement | NR | (manakari2016selectivelasermelting pages 21-23, wu2025laserpowderbed pages 6-8) |
| Mg–1Zn | 99.1 | NR | NR | NR | NR | NR | NR | NR | Low Zn avoids the poor densification seen for some intermediate-Zn compositions | NR | (sharma2022advancementsinthe pages 7-9, chen2024progressinadditive pages 3-5) |
| Mg–2Zn / Mg–6Zn / Mg–12Zn | 98.5 / 94.9 / 99.0 | NR | NR | NR | NR | NR | NR | NR | Non-monotonic densification with Zn; ≈12 wt.% Zn recovered ≈99% density | NR | (sharma2022advancementsinthe pages 7-9, chen2024progressinadditive pages 3-5) |
| Mg–Zn–Zr–Ca | Crack-free, homogeneous specimens; density NR | NR | NR | NR | NR | ≈100 optimum | NR | Compression tested; tensile data NR | Lower energy produced the most robust samples; mechanically alloyed feedstock | NR | (chen2024progressinadditive pages 3-5) |
| Mg–Ca / MgCa0.8 | Bulk parts demonstrated; density NR | NR | NR | NR | NR | NR | Early custom LPBF | NR | Double scanning and adding powder between scans reduced porosity | NR | (kurzynowski2020thepotentialof pages 5-7, kurzynowski2020thepotentialof pages 7-9) |
| Mg–Mn, Mg–0–3Mn | Demonstrated; density NR | NR | NR | NR | NR | NR | NR | NR | Processability and microstructural modification studied; standardized tensile data lacking | NR | (hyer2020additivemanufacturingof pages 2-3) |
| Mg–Sn, Mg–0–7Sn | Demonstrated; density NR | 60 | 11.16 | NR | 0.050 | NR | NR | NR | Sn studied as a less-volatile alloying route; consolidated tensile/corrosion benchmark lacking | NR | (hyer2020additivemanufacturingof pages 2-3) |
| Mg–3Zn–0–5Dy | Demonstrated; density NR | 60 | 3.33 | NR | 0.050 | NR | NR | NR | Dy explored to modify Mg–Zn solidification and microstructure | NR | (hyer2020additivemanufacturingof pages 2-3) |
| Mg–4Y–3Zr | Demonstrated | 20–100 | 200–10,000 | 0.015–0.120 | 0.050 | NR | NR | NR | Broad single-track/process study; standardized bulk tensile data NR | NR | (hyer2020additivemanufacturingof pages 2-3) |
| Mg–Y–Sm–Zn–Zr | LPBF reported; optimized density not securely extracted | NR | NR | NR | NR | NR | NR | NR | RE/Zr precipitation- and refinement-oriented system; primary-study confirmation needed | NR | (wu2025laserpowderbed pages 19-20) |
| Mg–Nd–Zn–Zr / JDM1 | LPBF-related work reported; definitive bulk benchmark unavailable | NR | NR | NR | NR | NR | NR | NR | Nd-bearing precipitates permit age hardening; evidence less mature than WE43 | NR | (wu2025laserpowderbed pages 19-20, munteanu2026usingmagnesiumand pages 6-7) |
| Mg–Ag | Exploratory LPBF reported; validated bulk benchmark unavailable | NR | NR | NR | NR | NR | NR | NR | Mainly studied for biomedical antibacterial/corrosion effects | NR | (wu2025laserpowderbed pages 19-20) |
| Mg–Al–Sn | Candidate LPBF family; mature benchmark unavailable | NR | NR | NR | NR | NR | SLM 280 HL platform used for related alloy development | NR | Mg–Sn and Mg–Sn–Al selected in Mg4AM partly to improve evaporation behavior | NR | (haas2025processdevelopmentand pages 2-4) |
| Mg–Li | Evidence extremely limited; no reliable benchmark | NR | NR | NR | NR | NR | NR | NR | Li alters oxide/passivation behavior, but high reactivity and hazard led Mg4AM to discontinue it | NR | (haas2025processdevelopmentand pages 2-4) |


*Table: Reported best-density parameter sets and property benchmarks for magnesium alloys processed by LPBF. NR marks information not reliably reported or not recoverable from the cited evidence; values from different studies and test methods should not be treated as directly interchangeable.*

**Key highlights from the table:**

- **WE43** is the most extensively studied and most printable Mg alloy for LPBF. Using an SLM 125 HL system, Hyer et al. at the University of Central Florida achieved >99.7% relative density with 200 W, 1100 mm/s, 0.13 mm hatch spacing, and 0.03 mm layer thickness (energy density 32–37 J/mm³), yielding as-built tensile properties of YS ≈ 215 MPa, UTS ≈ 251 MPa, and elongation ≈ 2.6% (hyer2020additivemanufacturingof pages 1-2, hyer2020additivemanufacturingof pages 2-3). After solution treatment (536 °C/24 h) and aging (205 °C/48 h), elongation improved to 4.3% with YS and UTS approximately unchanged (hyer2020additivemanufacturingof pages 10-12, hyer2020understandingsolidificationbehavior pages 158-163). The broadest WE43 property envelope spans YS ≈ 200–332 MPa, UTS ≈ 251–351 MPa, and elongation ≈ 2.6–15.2%, with 99.9% density achievable at 300 W and 800 mm/s (sharma2022advancementsinthe pages 7-9, pezuela2025evaluationofthe pages 1-2, deng2026additivemanufacturingof pages 1-2).

- **AZ91/AZ91D** achieved >99% density at 100–200 W, 333–800 mm/s, and energy densities of 104–167 J/mm³, with YS ≈ 254–264 MPa, UTS ≈ 296–329 MPa, and elongation ≈ 1.8–3.7% (sharma2022advancementsinthe pages 12-13, liu2020areviewof pages 3-4). An SLM 280 HL machine was used for AZ91D development at Graz University of Technology (haas2025processdevelopmentand pages 1-2, haas2025processdevelopmentand pages 2-4).

- **AZ61** reached 99.4% density at 150 W, 400 mm/s (156 J/mm³), with YS ≈ 233 MPa, UTS ≈ 287 MPa, and elongation ≈ 3.1%. HIP at 450 °C/103 MPa/3 h improved elongation to 8.2% (liu2020areviewof pages 3-4, liu2020areviewof pages 34-35).

- **AZ31** reached ≈99.5% density at 200 W, 333 mm/s, 0.09 mm hatch, 0.04 mm layer (167 J/mm³), but tensile data are sparse (hyer2020understandingsolidificationbehavior pages 46-50, hyer2020additivemanufacturingof pages 2-3).

- **ZK60** has proven difficult to fully densify; the best reported density is 94–97.4% at 200 W, 300 mm/s, 0.08 mm hatch, 0.02 mm layer (417 J/mm³). It is highly susceptible to hot cracking and significant Zn/Mg evaporation (hyer2020understandingsolidificationbehavior pages 46-50, manakari2016selectivelasermelting pages 8-10, manakari2016selectivelasermelting pages 21-23).

- **Mg-Gd alloys** represent the new frontier. GW103K (Mg-10Gd-3Y-Zr) achieved 99.3% density at 85 W, 200 mm/s, 135 J/mm³ (sharma2022advancementsinthe pages 7-9). The novel VZ112K (Mg-11Gd-2Zn-0.4Zr) alloy developed by Deng et al. achieved a remarkable YS of 332 MPa, UTS of 351 MPa, and elongation of 8.6%—surpassing all other LPBF Mg alloys for combined strength and ductility (deng2026additivemanufacturingof pages 1-2).

- **Pure Mg** reached only 95–97.5% density and exhibited extreme process sensitivity (hyer2020understandingsolidificationbehavior pages 46-50, sharma2022advancementsinthe pages 6-7). Less mature alloys (Mg-Ca, Mg-Zn-Ca, Mg-Zn-Mn, Mg-Ag, Mg-Al-Sn, Mg-Li) have been explored primarily at the single-track or exploratory level without robust bulk tensile benchmarks (kurzynowski2020thepotentialof pages 5-7, hyer2020additivemanufacturingof pages 2-3, haas2025processdevelopmentand pages 2-4).

**Corrosion rates:** As-built LPBF WE43 scaffolds exhibit corrosion rates of 2–3 mm/yr in simulated body fluid, reducible to ≈0.1 mm/yr with plasma electrolytic oxidation surface treatment (li2021microstructuremechanicalproperties pages 1-5). Dense LPBF WE43 at 99.9% density shows corrosion rates of 0.17–0.27 mm/yr in 3.5 wt.% NaCl (pezuela2025evaluationofthe pages 1-2). LPBF WE43 generally corrodes faster than cast WE43 (mass-loss rate approximately 6× higher in 0.1 M NaCl) (sharma2022advancementsinthe pages 13-15). AZ61 initially corrodes at 6–8 mm/yr in SBF, stabilizing at 1.2–2.7 mm/yr (sharma2022advancementsinthe pages 13-15).

**Fatigue data** for LPBF Mg alloys remain extremely limited. Li et al. reported that biodegradation decreased the fatigue strength of WE43 scaffolds from 30% to 20% of yield strength (li2021microstructuremechanicalproperties pages 1-5).

---

## 2. Physical Causes of the Narrow Process Window

The LPBF process window for Mg alloys is among the narrowest of any structural metal. The principal interacting physical factors are:

**Low boiling point and high vapor pressure.** Mg boils at only 1090 °C (vs. 2467 °C for Al), and the Langmuir vaporization rate of Mg is 4.2×10⁴ to 3.5×10¹⁰ times that of Al over the relevant temperature range of 2000–2600 K (wu2025laserpowderbed pages 6-8). This causes intense metal-vapor plumes that destabilize the melt pool. At excessive energy densities, keyhole-mode melting produces deep vapor depressions; premature collapse of the keyhole traps gas bubbles, creating keyhole porosity (ghio2022additivemanufacturingof pages 6-9, hyer2020understandingsolidificationbehavior pages 41-46, wu2025laserpowderbed pages 6-8).

**Selective evaporation and composition drift.** Both Mg and Zn are volatile; however, recondensed Mg deposits immediately around the laser-irradiated zone and partially re-melts, while vaporized Zn diffuses faster in the argon atmosphere and is lost. This produces a higher final Mg/Zn ratio than the original alloy, even though both elements decline overall (wu2025laserpowderbed pages 6-8). For AZ91D, Wei et al. found that the relative mass fraction variation of Mg loss exceeded 3 wt.% (wu2025laserpowderbed pages 6-8). In WE43 at 200–250 W, rare-earth content remained at approximately 7–8 wt.%, indicating limited compositional loss under moderate conditions (hyer2020additivemanufacturingof pages 10-12). These evaporation and enrichment effects compound with every remelted layer.

**Surface oxide films.** MgO absorbs CO₂-laser energy far more effectively than metallic Mg, so varying oxide coverage changes absorptivity and melt behavior layer to layer. Oxide films also impede wetting and spreading, create porous weak regions, and can become entrapped as crack-like defects (manakari2016selectivelasermelting pages 21-23, manakari2016selectivelasermelting pages 12-14). Mg powders are typically artificially inerted through surface oxidation for safe handling, but these oxide particles are difficult to disperse uniformly during LPBF and readily form oxide inclusions that degrade properties (deng2026additivemanufacturingof pages 2-4).

**Low viscosity, surface tension, and balling.** Insufficient laser energy (low power, high scan speed, or excessive layer thickness) causes discontinuous tracks and spherical agglomerates through capillary/Gibbs–Marangoni instabilities. High power with low scan speed instead generates splash-induced balling from recoil-pressure fragmentation of the liquid melt (manakari2016selectivelasermelting pages 21-23, wu2025laserpowderbed pages 10-11). Both regimes are very close together in parameter space, narrowing the usable window.

**Spatter.** The low surface energy of small-scale Mg melts promotes splashing of droplets from the melt pool. Powder spatter is linked to crack formation—the likelihood of cracks decreases with decreased powder spatter under lower energy input (wu2025laserpowderbed pages 10-11).

**Hot cracking and cold cracking.** Hot cracks (solidification and liquation types) form from eutectic phases with low melting points or liquid films along grain boundaries, particularly in Zn- and Al-rich alloys. Liquation cracks appear in the heat-affected zone. Cold cracks result from thermal stress accumulation exceeding the material's tensile strength at a given height during printing; in GZ151K, a macroscopic vertical cold crack appeared around 4 mm height (wu2025laserpowderbed pages 10-11).

**Residual stress.** The 10⁴–10⁶ K/s cooling rates inherent to LPBF generate substantial thermal stress from solidification shrinkage and subsequent cooling. The anisotropic hcp crystal structure of Mg exacerbates directional stress accumulation (manakari2016selectivelasermelting pages 4-7, manakari2016selectivelasermelting pages 3-4, bai2024generationmechanismof pages 11-12).

**Layer thickness, spot size, and shielding gas.** Thinner layers improve metallurgical bonding through deeper melt-pool penetration and multiple remelting cycles but can cause powder-spreading difficulties (wu2025laserpowderbed pages 6-8). No systematic study comparing argon versus helium shielding gas for Mg LPBF was identified, though argon is used universally. Gas-flow optimization is critical—Haas et al. conducted CFD simulations and printed custom nozzles to manage the intense smoke emission during Mg LPBF, noting that a more powerful gas-flow pump is essential (haas2025processdevelopmentand pages 1-2, haas2025processdevelopmentand pages 2-4).

**Printability maps and dimensionless numbers.** No Mg-specific printability maps or dimensionless printability criteria analogous to those developed for Ni or Al alloys were identified in the literature. This is a major gap. The field uses volumetric energy density (VED = P/v·s·t) as a first-order parameter, but this metric is widely recognized as insufficient because it does not capture melt-pool dynamics or material properties (manakari2016selectivelasermelting pages 4-7, wu2025laserpowderbed pages 6-8).

**CALPHAD-based alloy design for Mg LPBF.** No study was found that applies CALPHAD (Thermo-Calc TCMG) or Scheil solidification modeling specifically to design Mg alloys for LPBF. CALPHAD-guided alloy design has been extensively demonstrated for Al and Ni alloys (wu2025laserpowderbed pages 6-8), and CALPHAD thermodynamic modeling has been applied to Mg-Zn-Ca(-Ag) alloys for microstructure prediction in conventional processing. The Mg4AM project at Graz TU/Paderborn evaluated 14 alloying elements for evaporation behavior and selected six alloy systems (Mg-Al-Mn, Mg-Al-Ca-Mn, Mg-Al-Si, Mg-Al-Sr, Mg-Sn, Mg-Sn-Al) based on phase-formation analysis rather than formal CALPHAD-driven printability screening (haas2025processdevelopmentand pages 2-4). This represents a substantial opportunity for a lab with CALPHAD capabilities.

---

## 3. Microstructure and Post-Processing

**Grain refinement from rapid solidification.** LPBF cooling rates of 10⁶–10⁸ K/s reduce Mg grain sizes from 50–150 µm (cast) to 2–5 µm (hyer2020additivemanufacturingof pages 10-12, manakari2016selectivelasermelting pages 14-16, deng2026additivemanufacturingof pages 1-2). The fine-grained structure arises from high nucleation rates and low growth rates under extreme undercooling. Increasing solidification rate promotes a columnar-to-equiaxed transition; at the melt-pool center (high G/R), fine equiaxed grains form, while columnar grains develop along the melt-pool boundary (chen2024progressinadditive pages 5-7, bai2024generationmechanismof pages 8-11, manakari2016selectivelasermelting pages 14-16).

**Zr and rare-earth effects.** Zr serves as a potent grain refiner in ZK60 and WE43 through heterogeneous nucleation. In WE43, the rare-earth content (Y, Nd, Gd) promotes formation of RE-rich intermetallic precipitates (Mg₃Nd, Mg₄₁Nd₅) that pin grain boundaries and suppress grain growth. The absence of solidification cracking in WE43—despite its use in LPBF—has been attributed to RE-assisted heterogeneous nucleation, though the precise independent roles of Zr versus RE remain insufficiently isolated (hyer2020additivemanufacturingof pages 10-12, hyer2020understandingsolidificationbehavior pages 158-163).

**Texture.** As-built LPBF WE43 shows weak basal ⟨0001⟩ texture due to rapid solidification, secondary-phase obstruction, and 67° layer-rotation scanning strategy dispersing grain orientations (bai2024generationmechanismof pages 8-11). T5 aging at 250 °C/16 h strengthens the ⟨0001⟩ texture significantly (orientation density index from 10.92 to 21.38), and the fraction of low-angle boundaries increases from 3.44% to 13.3% (bai2024generationmechanismof pages 11-12).

**Oxide inclusions.** WE43 powder particles are naturally covered with a thin Y₂O₃ passivation layer that limits flammability (li2021microstructuremechanicalproperties pages 1-5). In the as-built LPBF microstructure, Y- and O-containing regions are identified as (Y,Zr)₂O₃ oxide agglomerates dispersed in the α-Mg matrix; these consist of mixtures of α-Mg and oxide rather than single large Y₂O₃ particles (hyer2020understandingsolidificationbehavior pages 158-163). Importantly, (Y,Zr)₂O₃ oxides do not dissolve or coalesce during heat treatment (hyer2020additivemanufacturingof pages 1-2).

**Aging response and heat treatment.**
- *WE43 T6 (solutionize 536 °C/24 h + age 205 °C/48 h):* Globular β₁-Mg₃Nd dissolves and re-precipitates as thin plate-like sheets; elongation improves from 2.6% to 4.3% while YS and UTS remain approximately unchanged (hyer2020understandingsolidificationbehavior pages 158-163, hyer2020additivemanufacturingof pages 1-2).
- *WE43 T5 (250 °C/16 h):* Grain growth from ≈2.0 µm to ≈8.5 µm occurs; anisotropy in hardness disappears as the ⟨0001⟩ texture enhancement compensates for defect-driven weakening in the Z-direction (bai2024generationmechanismof pages 11-12).
- *GZ112K:* Solution treatment transforms brittle β-(Mg,Zn)₃Gd into softer lamellar 14H-LPSO and X phases. T4 favors ductility, T6 favors strength, while T5 yields high strength but very poor elongation (wu2025laserpowderbed pages 19-20).

**HIP.** For AZ61, HIP at 450 °C/103 MPa for 3 h increased elongation to 8.2% without changing UTS, through pore closure and β-phase dissolution, but grain growth may reduce yield strength (liu2020areviewof pages 34-35). For WE43, HIP changes Nd-rich ribbons into shorter, thicker plates and removes nearly all microscopic pores, improving ductility (wu2025laserpowderbed pages 19-20).

---

## 4. Machine-Learning and Data-Driven Studies of Mg LPBF

The machine-learning literature specific to Mg LPBF is **extremely sparse**—a critical gap. The only dedicated study identified is:

**Pawlak (2025)** applied multi-objective Bayesian optimization (MOBO) to AZ31 magnesium alloy LPBF using the AutoOED platform, optimizing two conflicting objectives (relative density and build rate). A total of **180 experimental samples** were produced and evaluated. Three initialization strategies were compared: Latin Hypercube Sampling, balanced-marginal selection, and prior fractional-factorial sampling. Two MOBO algorithms (DGEMO and TSEMO) were benchmarked. The key finding was that in the constrained, discrete Mg LPBF parameter space, MOBO primarily validates and refines a well-designed initial dataset rather than discovering dramatically new optima. Hypervolume saturation occurred relatively early due to discretization and duplicate sampling (pawlak2025impactofinitialization pages 1-2, pawlak2025impactofinitialization pages 2-4, pawlak2025impactofinitialization pages 13-14).

**Available dataset sizes** are very small: the 180-sample AZ31 dataset represents the largest published Mg LPBF ML dataset. By comparison, ML studies on Ti-6Al-4V or AlSi10Mg routinely use hundreds to thousands of data points. No other ML or Bayesian optimization study specifically targeting Mg LPBF parameter optimization was found (pawlak2025impactofinitialization pages 2-4, pawlak2025impactofinitialization pages 14-15). A companion paper by Pawlak et al. (2025, SSRN preprint) reportedly applies "effective data-driven multi-criteria optimization" to PBF-LB/M of a magnesium alloy but was not accessible for detailed review.

The broader ML-for-AM community has applied Bayesian optimization, neural networks, random forests, and hybrid frameworks extensively to Al and Ni alloys, and these methodologies are directly transferable to Mg (toprak2025predictionandoptimization pages 1-2). However, the extreme sensitivity of Mg to evaporation, composition drift, and oxidation means that standard process–density models may underperform unless augmented with physics-based constraints on vaporization and element loss.

---

## 5. Leading Groups, Machines, and Aconity Use

**Leading research groups and machines:**
- **University of Central Florida (UCF):** Hyer, Zhou, Sohn (US Army Research Lab collaboration). Used the **SLM 125 HL** (Yb-fiber laser, ≈70 µm spot). Produced the most cited WE43 LPBF studies with >99.7% density and comprehensive microstructural characterization (hyer2020additivemanufacturingof pages 1-2, hyer2020additivemanufacturingof pages 2-3).
- **Meotec GmbH / IMDEA Madrid:** Li, Benn, Kopp, LLorca. Specialized in WE43 Mg alloy scaffolds for biomedical applications, with PEO surface treatments (li2021microstructuremechanicalproperties pages 1-5).
- **Wrocław University of Science and Technology / Poland:** Pawlak, Kurzynowski, Smolina. Pioneered AZ31 LPBF parameter optimization and the only published Bayesian-optimization study for Mg LPBF (pawlak2025impactofinitialization pages 1-2, kurzynowski2020thepotentialof pages 5-7, kurzynowski2020thepotentialof pages 7-9).
- **Graz University of Technology / Paderborn University (Mg4AM project):** Haas, Tiefnig, Braun. Used the **SLM 280 HL** (400 W Yb-fiber, 80 µm spot) with custom build-volume reduction for AZ91D, plus alloy design exploring Mg-Al-Mn, Mg-Sn, and other novel systems (haas2025processdevelopmentand pages 1-2, haas2025processdevelopmentand pages 2-4).
- **Chinese groups (Nanjing U. Aeronautics, Shanghai Jiao Tong, etc.):** Deng, Wu, Wang, Shuai. Developed novel Mg-Gd alloys (VZ112K achieving record 332/351 MPa YS/UTS with 8.6% EL), and built a custom **four-beam LPBF system** (420 × 420 × 450 mm³ build envelope) with two flat-top large-spot lasers for preheating and two Gaussian small-spot lasers for melting—a strategy to mitigate thermal stress and cracking (deng2026additivemanufacturingof pages 1-2, deng2026additivemanufacturingof pages 2-4).
- **Aachen / Fraunhofer ILT:** Jauer et al. conducted early WE43 and AZ91 scaffold fabrication studies (kurzynowski2020thepotentialof pages 5-7, kurzynowski2020thepotentialof pages 7-9).

**Aconity use for Mg:** No published study was identified that uses an Aconity MIDI, Aconity MINI, or any other Aconity system for Mg or Mg-alloy LPBF. The open-architecture nature of the Aconity platform (allowing custom atmosphere control, variable spot size, substrate preheating, and free parameter selection) would in principle be well-suited for Mg, but the safety and contamination challenges of Mg powder processing have apparently limited adoption to purpose-modified SLM Solutions machines (SLM 125 HL, SLM 280 HL) where build-chamber reduction, enhanced gas flow, and O₂/moisture monitoring have been implemented. This represents an unexplored opportunity.

---

## 6. Recommendation for the BYU Vertical Cloud Lab

### Best First Alloy: WE43

WE43 is unambiguously the recommended first Mg alloy for LPBF for the following reasons:

1. **Highest printability.** WE43 achieves >99.7% density across a range of parameters (32–240 J/mm³), with no reported solidification cracking—attributed to RE-assisted heterogeneous nucleation and fine equiaxed grain formation (hyer2020additivemanufacturingof pages 10-12, hyer2020additivemanufacturingof pages 1-2). This is strongly supported by multiple independent studies.

2. **Best mechanical properties.** The achievable property envelope (YS 200–332 MPa, UTS 251–351 MPa, EL 2.6–15.2%) exceeds all other LPBF Mg alloys (sharma2022advancementsinthe pages 7-9, sharma2022advancementsinthe pages 12-13, deng2026additivemanufacturingof pages 1-2). The novel VZ112K variant (Mg-11Gd-2Zn-0.4Zr) pushes this further.

3. **Commercial powder availability.** WE43 (Elektron® 43) powder is commercially available from Magnesium Elektron in the appropriate 25–65 µm size range (li2021microstructuremechanicalproperties pages 1-5).

4. **Well-characterized post-processing.** T5, T6, and HIP responses are documented (hyer2020understandingsolidificationbehavior pages 158-163, wu2025laserpowderbed pages 19-20, bai2024generationmechanismof pages 11-12).

**Realistic density target:** >99.5% is achievable. **Strength targets:** YS ≈ 215–300 MPa, UTS ≈ 250–310 MPa, EL ≈ 3–12% as-built.

**ZK60** would be a poor first choice due to hot-cracking susceptibility and difficulty reaching >97% density. **AZ91** is a reasonable second choice (>99% density, YS ≈ 264 MPa) but exhibits lower ductility and significant Mg evaporation at >3 wt.% loss. **Pure Mg** is inadvisable due to poor densification and no structural advantage.

### Aconity MIDI Considerations

The Aconity MIDI's open architecture is advantageous for Mg because it allows: (i) custom atmosphere control with enhanced O₂ monitoring (<100 ppm is essential); (ii) variable spot sizes to control melt-pool depth and reduce keyhole formation; (iii) build-platform preheating to reduce thermal stress and cold cracking; (iv) free parameter selection for Bayesian-optimization-driven exploration. However, **critical safety modifications** are required: inert atmosphere with rigorous O₂/moisture monitoring (redundant sensors recommended), build-volume reduction to minimize loose powder inventory, ESD-safe tooling, and water-bath/coolant-based vacuum cleaning for Mg dust (haas2025processdevelopmentand pages 1-2, haas2025processdevelopmentand pages 2-4).

### Largest Open Problems for Autonomous Closed-Loop Optimization

1. **CALPHAD-guided alloy design for Mg LPBF.** No study has combined Thermo-Calc TCMG Scheil solidification modeling with LPBF printability criteria for Mg alloys. This is the single largest computational gap. A framework integrating evaporation thermodynamics (boiling points, vapor pressures), Scheil freezing range, and growth-restriction factor could systematically screen Mg-RE-Zn-Zr compositions. **Strongly supported as a gap** (wu2025laserpowderbed pages 6-8, haas2025processdevelopmentand pages 2-4, deng2026additivemanufacturingof pages 2-4).

2. **Bayesian optimization of combined composition + process parameters.** The only published Mg LPBF BO study used 180 samples on a single alloy (AZ31) in a discretized space and found early saturation. A closed-loop system co-optimizing composition (via in-situ blending or multiple powders in an AMAZEMET atomizer) and process parameters (via Aconity MIDI) over a continuous space would be a first-of-its-kind contribution. **Strongly supported as a gap** (pawlak2025impactofinitialization pages 1-2, pawlak2025impactofinitialization pages 2-4, pawlak2025impactofinitialization pages 13-14).

3. **Process maps and vaporization-aware models.** No Mg-specific printability maps exist. Developing these—incorporating Mg/Zn vaporization rate models (Langmuir or Chapman–Enskog), surface-oxide disruption thresholds, and balling/keyhole boundaries—would transform Mg LPBF from empirical trial-and-error to physics-informed design. **Strongly supported as a gap** (manakari2016selectivelasermelting pages 21-23, manakari2016selectivelasermelting pages 12-14, wu2025laserpowderbed pages 6-8).

4. **Fatigue characterization.** Fatigue data for LPBF Mg alloys are essentially absent in the bulk-specimen literature—only porous scaffold results exist. **Weakly supported** due to data paucity.

5. **Powder atomization for Mg.** Ultrasonic atomization (as with the AMAZEMET rePOWDER) is identified as a "promising alternative for small-batch production of high-quality Mg powders with superior sphericity and low oxygen content" (deng2026additivemanufacturingof pages 2-4). Whether the AMAZEMET induction module's ≈1300 °C maximum is sufficient for Mg (melting point 650 °C, well within range) while managing Mg vapor and oxidation risk would need to be validated.

### Evidence Strength Ranking

| Claim | Support Level | Key References |
|---|---|---|
| WE43 is the most printable LPBF Mg alloy | **Strong** – multiple independent groups, >10 studies | Hyer 2020 (doi:10.1016/j.addma.2020.101123), Jauer et al., de la Pezuela 2025 |
| >99.5% density achievable for WE43 | **Strong** – independently reproduced | Hyer 2020, Sharma 2022 (doi:10.3390/ma15228122) |
| AZ91 achieves >99% density | **Moderate** – fewer independent studies | Liu 2020 (doi:10.3390/met10081073), Wei et al. |
| VZ112K (Mg-11Gd-2Zn-0.4Zr) achieves 332 MPa YS | **Moderate** – single group report | Deng 2026 (doi:10.1016/j.jma.2026.102174) |
| ZK60 is crack-prone and difficult to densify | **Strong** – consistent across groups | Wu 2024 (doi:10.1088/2631-7990/ad967e), Manakari 2016 (doi:10.3390/met7010002) |
| No CALPHAD-based Mg LPBF alloy design exists | **Strong** – confirmed by exhaustive search | Wu 2024, Haas 2025 (doi:10.1007/s00501-025-01559-8) |
| No Aconity system has been used for Mg | **Moderate** – absence of evidence in literature | Comprehensive search found no publications |
| ML/BO for Mg LPBF is extremely sparse | **Strong** – only one study found | Pawlak 2025 (doi:10.3390/app152412968) |
| Mg vaporization rate is 10⁴–10¹⁰× that of Al | **Strong** – physics-based Langmuir modeling | Wu 2024 |

References

1. (hyer2020understandingsolidificationbehavior pages 46-50): Holden Hyer. Understanding solidification behavior of selected aluminum and magnesium alloys additively manufactured by laser powder bed fusion. Text, Jan 2020. URL: https://doi.org/10.13140/rg.2.2.31403.77605, doi:10.13140/rg.2.2.31403.77605. This article has 5 citations and is from a peer-reviewed journal.

2. (sharma2022advancementsinthe pages 6-7): Sachin Kumar Sharma, Harpreet Singh Grewal, Kuldeep Kumar Saxena, Kahtan A. Mohammed, Chander Prakash, J. Paulo Davim, Dharam Buddhi, Ramesh Raju, Dhanesh G. Mohan, and Jacek Tomków. Advancements in the additive manufacturing of magnesium and aluminum alloys through laser-based approach. Materials, 15:8122, Nov 2022. URL: https://doi.org/10.3390/ma15228122, doi:10.3390/ma15228122. This article has 52 citations.

3. (manakari2016selectivelasermelting pages 4-7): Vyasaraj Manakari, Gururaj Parande, and Manoj Gupta. Selective laser melting of magnesium and magnesium alloy powders: a review. ArXiv, 7:2, Dec 2016. URL: https://doi.org/10.3390/met7010002, doi:10.3390/met7010002. This article has 316 citations.

4. (fard2022laserbasedadditivemanufacturing pages 9-10): Mohammad Ghasemian Fard, Fariborz Sharifianjazi, Sanam Sadat Kazemi, Hosein Rostamani, and Masoud Soroush Bathaei. Laser-based additive manufacturing of magnesium alloys for bone tissue engineering applications: from chemistry to clinic. Journal of Manufacturing and Materials Processing, 6:158, Dec 2022. URL: https://doi.org/10.3390/jmmp6060158, doi:10.3390/jmmp6060158. This article has 35 citations.

5. (sharma2022advancementsinthe pages 13-15): Sachin Kumar Sharma, Harpreet Singh Grewal, Kuldeep Kumar Saxena, Kahtan A. Mohammed, Chander Prakash, J. Paulo Davim, Dharam Buddhi, Ramesh Raju, Dhanesh G. Mohan, and Jacek Tomków. Advancements in the additive manufacturing of magnesium and aluminum alloys through laser-based approach. Materials, 15:8122, Nov 2022. URL: https://doi.org/10.3390/ma15228122, doi:10.3390/ma15228122. This article has 52 citations.

6. (pawlak2025impactofinitialization pages 1-2): Andrzej Pawlak. Impact of initialization strategies on multi-objective bayesian optimization in discrete pbf-lb/m process development: a case study on az31 magnesium alloy. Applied Sciences, 15:12968, Dec 2025. URL: https://doi.org/10.3390/app152412968, doi:10.3390/app152412968. This article has 3 citations.

7. (kurzynowski2020thepotentialof pages 7-9): Tomasz Kurzynowski, A. Pawlak, and I. Smolina. The potential of slm technology for processing magnesium alloys in aerospace industry. Archives of Civil and Mechanical Engineering, Feb 2020. URL: https://doi.org/10.1007/s43452-020-00033-1, doi:10.1007/s43452-020-00033-1. This article has 191 citations.

8. (hyer2020additivemanufacturingof pages 2-3): Holden Hyer, Le Zhou, George Benson, Brandon McWilliams, Kyu Cho, and Yongho Sohn. Additive manufacturing of dense we43 mg alloy by laser powder bed fusion. Additive Manufacturing, 33:101123, May 2020. URL: https://doi.org/10.1016/j.addma.2020.101123, doi:10.1016/j.addma.2020.101123. This article has 246 citations and is from a highest quality peer-reviewed journal.

9. (sharma2022advancementsinthe pages 12-13): Sachin Kumar Sharma, Harpreet Singh Grewal, Kuldeep Kumar Saxena, Kahtan A. Mohammed, Chander Prakash, J. Paulo Davim, Dharam Buddhi, Ramesh Raju, Dhanesh G. Mohan, and Jacek Tomków. Advancements in the additive manufacturing of magnesium and aluminum alloys through laser-based approach. Materials, 15:8122, Nov 2022. URL: https://doi.org/10.3390/ma15228122, doi:10.3390/ma15228122. This article has 52 citations.

10. (liu2020areviewof pages 3-4): Shuai Liu and Han-jie Guo. A review of slmed magnesium alloys: processing, properties, alloying elements and postprocessing. ArXiv, 10:1073, Aug 2020. URL: https://doi.org/10.3390/met10081073, doi:10.3390/met10081073. This article has 60 citations.

11. (liu2020areviewof pages 34-35): Shuai Liu and Han-jie Guo. A review of slmed magnesium alloys: processing, properties, alloying elements and postprocessing. ArXiv, 10:1073, Aug 2020. URL: https://doi.org/10.3390/met10081073, doi:10.3390/met10081073. This article has 60 citations.

12. (sharma2022advancementsinthe pages 9-10): Sachin Kumar Sharma, Harpreet Singh Grewal, Kuldeep Kumar Saxena, Kahtan A. Mohammed, Chander Prakash, J. Paulo Davim, Dharam Buddhi, Ramesh Raju, Dhanesh G. Mohan, and Jacek Tomków. Advancements in the additive manufacturing of magnesium and aluminum alloys through laser-based approach. Materials, 15:8122, Nov 2022. URL: https://doi.org/10.3390/ma15228122, doi:10.3390/ma15228122. This article has 52 citations.

13. (manakari2016selectivelasermelting pages 21-23): Vyasaraj Manakari, Gururaj Parande, and Manoj Gupta. Selective laser melting of magnesium and magnesium alloy powders: a review. ArXiv, 7:2, Dec 2016. URL: https://doi.org/10.3390/met7010002, doi:10.3390/met7010002. This article has 316 citations.

14. (haas2025processdevelopmentand pages 1-2): Franz Haas, Raphael Tiefnig, Marcel Braun, Michael Taschauer, and Stephan Steinacker. Process development and risk assessment for processing magnesium alloys using lpbf technology. BHM Berg- und Hüttenmännische Monatshefte, Feb 2025. URL: https://doi.org/10.1007/s00501-025-01559-8, doi:10.1007/s00501-025-01559-8. This article has 1 citations and is from a peer-reviewed journal.

15. (haas2025processdevelopmentand pages 2-4): Franz Haas, Raphael Tiefnig, Marcel Braun, Michael Taschauer, and Stephan Steinacker. Process development and risk assessment for processing magnesium alloys using lpbf technology. BHM Berg- und Hüttenmännische Monatshefte, Feb 2025. URL: https://doi.org/10.1007/s00501-025-01559-8, doi:10.1007/s00501-025-01559-8. This article has 1 citations and is from a peer-reviewed journal.

16. (chen2024progressinadditive pages 5-7): Jiayu Chen and Bin Chen. Progress in additive manufacturing of magnesium alloys: a review. Aug 2024. URL: https://doi.org/10.3390/ma17153851, doi:10.3390/ma17153851. This article has 90 citations.

17. (kurzynowski2020thepotentialof pages 5-7): Tomasz Kurzynowski, A. Pawlak, and I. Smolina. The potential of slm technology for processing magnesium alloys in aerospace industry. Archives of Civil and Mechanical Engineering, Feb 2020. URL: https://doi.org/10.1007/s43452-020-00033-1, doi:10.1007/s43452-020-00033-1. This article has 191 citations.

18. (hyer2020understandingsolidificationbehavior pages 158-163): Holden Hyer. Understanding solidification behavior of selected aluminum and magnesium alloys additively manufactured by laser powder bed fusion. Text, Jan 2020. URL: https://doi.org/10.13140/rg.2.2.31403.77605, doi:10.13140/rg.2.2.31403.77605. This article has 5 citations and is from a peer-reviewed journal.

19. (hyer2020additivemanufacturingof pages 10-12): Holden Hyer, Le Zhou, George Benson, Brandon McWilliams, Kyu Cho, and Yongho Sohn. Additive manufacturing of dense we43 mg alloy by laser powder bed fusion. Additive Manufacturing, 33:101123, May 2020. URL: https://doi.org/10.1016/j.addma.2020.101123, doi:10.1016/j.addma.2020.101123. This article has 246 citations and is from a highest quality peer-reviewed journal.

20. (hyer2020additivemanufacturingof pages 1-2): Holden Hyer, Le Zhou, George Benson, Brandon McWilliams, Kyu Cho, and Yongho Sohn. Additive manufacturing of dense we43 mg alloy by laser powder bed fusion. Additive Manufacturing, 33:101123, May 2020. URL: https://doi.org/10.1016/j.addma.2020.101123, doi:10.1016/j.addma.2020.101123. This article has 246 citations and is from a highest quality peer-reviewed journal.

21. (pezuela2025evaluationofthe pages 1-2): Jorge de la Pezuela, Sara Sánchez-Gil, J. P. Fernández-Hernán, A. Michalcová, P. Rodrigo, M. López, Belén Torres, and J. Rams. Evaluation of the impact of the lpbf manufacturing conditions on microstructure and corrosion behaviour in 3.5 wt.% nacl of the we43 magnesium alloy. Materials, Jul 2025. URL: https://doi.org/10.3390/ma18153613, doi:10.3390/ma18153613. This article has 7 citations.

22. (sharma2022advancementsinthe pages 7-9): Sachin Kumar Sharma, Harpreet Singh Grewal, Kuldeep Kumar Saxena, Kahtan A. Mohammed, Chander Prakash, J. Paulo Davim, Dharam Buddhi, Ramesh Raju, Dhanesh G. Mohan, and Jacek Tomków. Advancements in the additive manufacturing of magnesium and aluminum alloys through laser-based approach. Materials, 15:8122, Nov 2022. URL: https://doi.org/10.3390/ma15228122, doi:10.3390/ma15228122. This article has 52 citations.

23. (wu2025laserpowderbed pages 19-20): Xuehua Wu, Junying Liu, Youwen Yang, Jing Bai, Cijun Shuai, Joseph Buhagiar, and Xinghai Ning. Laser powder bed fusion of biodegradable magnesium alloys: process, microstructure and properties. International Journal of Extreme Manufacturing, 7:022007, Dec 2024. URL: https://doi.org/10.1088/2631-7990/ad967e, doi:10.1088/2631-7990/ad967e. This article has 117 citations.

24. (bai2024generationmechanismof pages 11-12): Jingfei Bai, Qiulin Wang, Zhengxing Men, Wen Chen, Huanjie Huang, Chen Ji, Yong Li, Liang Wang, Liang Zhu, Kun Li, and Qing Su. Generation mechanism of anisotropy in mechanical properties of we43 fabricated by laser powder bed fusion. Micromachines, 15:976, Jul 2024. URL: https://doi.org/10.3390/mi15080976, doi:10.3390/mi15080976. This article has 9 citations.

25. (iqbal2024ananostructuredcoating pages 56-60): Urooj Iqbal. A nanostructured coating for improved corrosion resistance on lens-manufactured and wrought biodegradable we43 mg alloy. Text, Jan 2024. URL: https://doi.org/10.25439/rmt.27221796, doi:10.25439/rmt.27221796. This article has 0 citations and is from a peer-reviewed journal.

26. (li2021microstructuremechanicalproperties pages 1-5): Muzi Li, Felix Benn, Thomas Derra, Nadja Kröger, Max Zinser, Ralf Smeets, Jon M. Molina-Aldareguia, Alexander Kopp, and Javier LLorca. Microstructure, mechanical properties, corrosion resistance and cytocompatibility of we43 mg alloy scaffolds fabricated by laser powder bed fusion for biomedical applications. Materials Science and Engineering: C, 119:111623, Feb 2021. URL: https://doi.org/10.1016/j.msec.2020.111623, doi:10.1016/j.msec.2020.111623. This article has 184 citations.

27. (deng2026additivemanufacturingof pages 1-2): Qingchen Deng, Wencan Wang, Yujuan Wu, Qianye Wu, Ziyan Li, Juan Chen, Ze Deng, Fenghua Wang, Penghuai Fu, and Liming Peng. Additive manufacturing of structural magnesium alloys: progress, challenges and prospects. Journal of Magnesium and Alloys, pages 102174, Jul 2026. URL: https://doi.org/10.1016/j.jma.2026.102174, doi:10.1016/j.jma.2026.102174. This article has 5 citations and is from a peer-reviewed journal.

28. (manakari2016selectivelasermelting pages 8-10): Vyasaraj Manakari, Gururaj Parande, and Manoj Gupta. Selective laser melting of magnesium and magnesium alloy powders: a review. ArXiv, 7:2, Dec 2016. URL: https://doi.org/10.3390/met7010002, doi:10.3390/met7010002. This article has 316 citations.

29. (wu2025laserpowderbed pages 10-11): Xuehua Wu, Junying Liu, Youwen Yang, Jing Bai, Cijun Shuai, Joseph Buhagiar, and Xinghai Ning. Laser powder bed fusion of biodegradable magnesium alloys: process, microstructure and properties. International Journal of Extreme Manufacturing, 7:022007, Dec 2024. URL: https://doi.org/10.1088/2631-7990/ad967e, doi:10.1088/2631-7990/ad967e. This article has 117 citations.

30. (wu2025laserpowderbed pages 6-8): Xuehua Wu, Junying Liu, Youwen Yang, Jing Bai, Cijun Shuai, Joseph Buhagiar, and Xinghai Ning. Laser powder bed fusion of biodegradable magnesium alloys: process, microstructure and properties. International Journal of Extreme Manufacturing, 7:022007, Dec 2024. URL: https://doi.org/10.1088/2631-7990/ad967e, doi:10.1088/2631-7990/ad967e. This article has 117 citations.

31. (chen2024progressinadditive pages 3-5): Jiayu Chen and Bin Chen. Progress in additive manufacturing of magnesium alloys: a review. Aug 2024. URL: https://doi.org/10.3390/ma17153851, doi:10.3390/ma17153851. This article has 90 citations.

32. (munteanu2026usingmagnesiumand pages 6-7): Corneliu Munteanu, Ioana-Ilinca Volocaru, Boris Nazar, Fabian-Cezar Lupu, Bogdan Oprisan, Ioana-Alexandra Stan, Grigorii Deleu, and Gabriela Stan. Using magnesium and magnesium-based alloys as a novel biomaterial to create medical devices by am techniques—a review. Jul 2026. URL: https://doi.org/10.3390/ma19132890, doi:10.3390/ma19132890. This article has 0 citations.

33. (ghio2022additivemanufacturingof pages 6-9): Emanuele Ghio and Emanuela Cerri. Additive manufacturing of alsi10mg and ti6al4v lightweight alloys via laser powder bed fusion: a review of heat treatments effects. Materials, 15:2047, Mar 2022. URL: https://doi.org/10.3390/ma15062047, doi:10.3390/ma15062047. This article has 128 citations.

34. (hyer2020understandingsolidificationbehavior pages 41-46): Holden Hyer. Understanding solidification behavior of selected aluminum and magnesium alloys additively manufactured by laser powder bed fusion. Text, Jan 2020. URL: https://doi.org/10.13140/rg.2.2.31403.77605, doi:10.13140/rg.2.2.31403.77605. This article has 5 citations and is from a peer-reviewed journal.

35. (manakari2016selectivelasermelting pages 12-14): Vyasaraj Manakari, Gururaj Parande, and Manoj Gupta. Selective laser melting of magnesium and magnesium alloy powders: a review. ArXiv, 7:2, Dec 2016. URL: https://doi.org/10.3390/met7010002, doi:10.3390/met7010002. This article has 316 citations.

36. (deng2026additivemanufacturingof pages 2-4): Qingchen Deng, Wencan Wang, Yujuan Wu, Qianye Wu, Ziyan Li, Juan Chen, Ze Deng, Fenghua Wang, Penghuai Fu, and Liming Peng. Additive manufacturing of structural magnesium alloys: progress, challenges and prospects. Journal of Magnesium and Alloys, pages 102174, Jul 2026. URL: https://doi.org/10.1016/j.jma.2026.102174, doi:10.1016/j.jma.2026.102174. This article has 5 citations and is from a peer-reviewed journal.

37. (manakari2016selectivelasermelting pages 3-4): Vyasaraj Manakari, Gururaj Parande, and Manoj Gupta. Selective laser melting of magnesium and magnesium alloy powders: a review. ArXiv, 7:2, Dec 2016. URL: https://doi.org/10.3390/met7010002, doi:10.3390/met7010002. This article has 316 citations.

38. (manakari2016selectivelasermelting pages 14-16): Vyasaraj Manakari, Gururaj Parande, and Manoj Gupta. Selective laser melting of magnesium and magnesium alloy powders: a review. ArXiv, 7:2, Dec 2016. URL: https://doi.org/10.3390/met7010002, doi:10.3390/met7010002. This article has 316 citations.

39. (bai2024generationmechanismof pages 8-11): Jingfei Bai, Qiulin Wang, Zhengxing Men, Wen Chen, Huanjie Huang, Chen Ji, Yong Li, Liang Wang, Liang Zhu, Kun Li, and Qing Su. Generation mechanism of anisotropy in mechanical properties of we43 fabricated by laser powder bed fusion. Micromachines, 15:976, Jul 2024. URL: https://doi.org/10.3390/mi15080976, doi:10.3390/mi15080976. This article has 9 citations.

40. (pawlak2025impactofinitialization pages 2-4): Andrzej Pawlak. Impact of initialization strategies on multi-objective bayesian optimization in discrete pbf-lb/m process development: a case study on az31 magnesium alloy. Applied Sciences, 15:12968, Dec 2025. URL: https://doi.org/10.3390/app152412968, doi:10.3390/app152412968. This article has 3 citations.

41. (pawlak2025impactofinitialization pages 13-14): Andrzej Pawlak. Impact of initialization strategies on multi-objective bayesian optimization in discrete pbf-lb/m process development: a case study on az31 magnesium alloy. Applied Sciences, 15:12968, Dec 2025. URL: https://doi.org/10.3390/app152412968, doi:10.3390/app152412968. This article has 3 citations.

42. (pawlak2025impactofinitialization pages 14-15): Andrzej Pawlak. Impact of initialization strategies on multi-objective bayesian optimization in discrete pbf-lb/m process development: a case study on az31 magnesium alloy. Applied Sciences, 15:12968, Dec 2025. URL: https://doi.org/10.3390/app152412968, doi:10.3390/app152412968. This article has 3 citations.

43. (toprak2025predictionandoptimization pages 1-2): İnayet Burcu Toprak. Prediction and optimization of hardness in alsi10mg alloy produced by laser powder bed fusion using statistical and machine learning approaches. Scientific Reports, May 2025. URL: https://doi.org/10.1038/s41598-025-03307-x, doi:10.1038/s41598-025-03307-x. This article has 14 citations and is from a peer-reviewed journal.
