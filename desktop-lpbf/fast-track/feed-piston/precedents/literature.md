# Feed piston vs hopper for a small LPBF machine: literature on supply packing, layer packing and dose

Compiled 2026-12-16. Scope: what has been **measured (M)** or **simulated (S)** on (1) packing in the supply chamber, (2) spread-layer packing and whether supply packing carries through, (3) dose factor and effective layer thickness, (4) part quality vs feed method, (5) piston-specific and (6) hopper-specific effects.

**How to read this file.**
- Each bullet gives the claim, the number (as a verbatim quote of 25 words or fewer), M/S, alloy/PSD, and source.
- Values copied from tables are marked "table values".
- "(my calc.)" marks my own arithmetic.
- "Abstract only" means only the abstract or a search-result snippet was readable.
- "Secondary" means the number comes from a later paper's citation of the original, not from the original itself.

**Method notes.**
- Sources found by web search, then read on publisher pages, PMC, arXiv/ar5iv and institutional repositories. Every DOI below was checked against its Crossref metadata record (direct DOI lookups, not searches).
- The shared web-search budget for this turn ran out partway through. Three queries about vibratory micro-feeding of fine powders (Yang & Evans, Matsusaka, "vibration-assisted dispensing") were refused by the search tool. Those topics are therefore thin; see "Not found".
- Full text was read for these sources:
  - Ali 2018 (author manuscript)
  - NIST AMS 100-17
  - The EOS/KIT effective-layer paper (manuscript)
  - The ESI/Swansea DEM paper (manuscript)
  - The NIST and ORNL SFF 2016 papers and the UTEP SFF 2025 paper
  - Ovarlez 2001 (arXiv)
  - Lubkowitz 2024
  - Miao 2022 (manuscript)
  - Penny 2021 and the two Penny 2022 papers, Meier 2019, Gaboriault 2025, Sinclair 2021 (all via ar5iv/arXiv HTML)
  - Marinucci 2022, Groarke 2020, Haferkamp 2021, Habiba 2023, Lampitella 2021, Kikuchi 2022, Choi 2017 (all open HTML)
- Publisher PDFs were not downloaded deliberately. The fetch tool auto-cached one (Procedia CIRP, Lubkowitz 2024). I deleted it after reading.
- Naming: following the repo's public-repo rules and the brief, works by national-lab staff (NIST, ORNL, Argonne/APS, PSI, A*STAR, KIMS, Fraunhofer) or company staff (EOS, ESI Group; patents by GE, Boeing, Freemelt, DTM) are cited by institution, title and DOI, without naming individuals. The same goes for a paper whose author appears to work at a national lab now (its record is on ORNL's publication portal). Papers from your candidate list with such authors are cited by description, for example the ESI/Swansea DEM paper (2016), the Fraunhofer single-layer study (2019), the NIST capsule method (2016), the ORNL SFF 2016 paper and the Penn State spreadability-metrics study (2019). Papers with an academic first author are cited by that author (for example, Sinclair et al.) even when a co-author is at a national lab. The one exception is the APS X-ray study, which is cited by its facility.

---

## 1. Packing in the supply chamber

### 1.1 Apparent (bulk) vs tapped density and Hausner ratio

| Alloy / PSD | Apparent (g/cm³) | Tapped (g/cm³) | Hausner | M/S | Source |
|---|---|---|---|---|---|
| AlSi10Mg, commercial CL31, vol. D10/50/90 24.8/35.3/49.8 µm | 1.45 ± 0.02 | 1.65 ± 0.01 | 1.14 | M | Marinucci et al. 2022 |
| AlSi10Mg, lab-atomized HM, vol. D10/50/90 29.5/41.8/57 µm | 1.41 ± 0.03 | 1.53 ± 0.02 | 1.09 | M | Marinucci et al. 2022 |
| 316L CL20ES, D10/50/90 19.76/29.39/42.35 µm | 4.45 | 5.04 | 1.13 | M | KIMS/McGill 2017 |
| 316L LPW316AR, D10/50/90 18.49/31.90/48.10 µm | 4.08 | 4.88 | 1.20 | M | KIMS/McGill 2017 |
| Ti-6Al-4V (CL41) | 2.56 (57.8 vol%) | 61.4 vol% after 1250 taps | about 1.06 (my calc.) | M | Kikuchi et al. 2022 |
| IN625, D10/50/90 13.4/28.4/43.0 µm | 4.71 (about 56% of solid) | not given | not given | M | NIST AMS 100-17 |
| 17-4PH, D92 53 µm | 3.85 (virgin), 3.92 (once recycled) | not given | not given | M | NIST AMS 100-17 |

- **AlSi10Mg (closest to your powder, D50 about 37 µm).**
  - Table 4 rows: "CL31 | No flow | 1.45 ± 0.02 | 1.65 ± 0.01 | 1.14" and "HM | No flow | 1.41 ± 0.03 | 1.53 ± 0.02 | 1.09". Both powders showed **no flow through the Hall and Carney funnels**.
  - Relative to 2.67 g/cm³ solid, that is about 0.53–0.54 apparent and 0.57–0.62 tapped (my calc.).
  - M. Materials 15:7565 (2022), https://doi.org/10.3390/ma15217565 (PMC9656814).
- **AlSi10Mg, 20–63 µm (D50 44.7 µm), vendor data.** The MIT group quotes a "0.73 tap packing fraction calculated from manufacturer's data". This is much higher than the about 0.62 implied by the Marinucci data (my calc.), so treat it with caution. arXiv:2209.04303.
- **Hausner range across 14 LPBF powders (6× 316L, 8× AlSi10Mg; gas-atomized, water-atomized and PREP).**
  - "The values range from 1.05 for Fe-PREP-40 to 1.24 for Fe-WA-40."
  - Single-layer density tracks the Hausner ratio: "linear relationship between the PLD for the 141.4 µm cavity and the Hausner ratio with a PCC of r (12) = –0.89".
  - The individual AlSi10Mg values appear only in a figure.
  - M. Haferkamp et al., Metals 11:418 (2021), https://doi.org/10.3390/met11030418.
- **316L.** Table values as in the table above. The LPW powder showed "No flow" in the Hall test but still reached a similar layer density (see 2.1). M. KIMS/McGill, Mater. Trans. 58:294 (2017), https://doi.org/10.2320/matertrans.M2016364.
- **Ti-6Al-4V.**
  - "apparent density and tapping density measured after 1250 times of tapping were 2.56 g·cm−3 …"
  - "the relative apparent density and relative tapping density were calculated to be 57.8 vol% and 61.4 vol%".
  - M. Kikuchi et al., Mater. Trans. 63:931 (2022), https://doi.org/10.2320/matertrans.MT-Y2021005.
- **Ti-6Al-4V, 15–45 µm.** "a packing fraction of 0.56 calculated from the manufacturers reported tap density" (vendor data). Penny et al., Addit. Manuf. 46:102197 (2021), https://doi.org/10.1016/j.addma.2021.102197.
- **IN625 and 17-4PH.**
  - "The AD for the virgin IN625 powder taken from the dispenser bin before run #1 was 4.71 g/cm3".
  - "The measured AD is about 56 % of the bulk material density (8.4 g/cm3)".
  - 17-4PH: "AD of the virgin S17-4 powder … was 3.85 g/cm3".
  - M. NIST AMS 100-17 (2018), https://doi.org/10.6028/NIST.AMS.100-17.
- **IN718.** No apparent or tapped values found; only powder-bed values (section 2.1).
- **Bed density sits between apparent and tapped (binder jet: powder piston plus counter-rotating roller).**
  - "the powder bed density is typically between the loose and tapped density values in all cases but one."
  - M. IN625 and IN718, 7–70 µm. ORNL, SFF 2016, https://utw10945.utweb.utexas.edu/sites/default/files/2016/083-Elliott.pdf.

### 1.2 Bulk density vs depth and consolidation stress (compressibility, Janssen)

- **FT4 compressibility of 316L (two gas-atomized powders, D50 about 33–36 µm).**
  - "For Powder A, percentage compressibility at the initial applied stress is approximately 2.3%", rising to about 3.75% at maximum load.
  - Powder B: "around 1.2%".
  - Both: "increase in percentage compressibility between approximately 1–10 kPa before plateauing above 10 kPa".
  - Conditioned bulk density 5.12 and 4.43 g/mL (table values).
  - M. Groarke et al., Materials 13:5537 (2020), https://doi.org/10.3390/ma13235537.
- **FT4 compressibility of AlSi10Mg: no value found.** The FT4 study of coarse (D50 40 µm) vs fine AlSi10Mg could not be read (its repository timed out): Balbaa et al., Addit. Manuf. 37:101630 (2021), https://doi.org/10.1016/j.addma.2020.101630.
- **Janssen screening with moving walls.**
  - "The theoretical exponential increase of the apparent mass with the height of the packing is precisely followed."
  - "The limiting apparent mass at large heights is independent of v and significantly lower than the static value."
  - The abstract also reports a screening length of the order of the tube diameter (paraphrase).
  - M, abstract only. Bertho et al., PRL 90:144301 (2003), https://doi.org/10.1103/PhysRevLett.90.144301.
- **Pushing a column upward with a bottom piston (the feed-piston geometry).**
  - "The resistance force F increases very rapidly with the column's height H."
  - Model: F = ρgλπR²(exp(H/λ) − 1), with λ = R/2Kµ. "any slight change in µ or K is exponentially amplified".
  - Pushing force depended on driving velocity and relative humidity; stick-slip appeared at low velocity.
  - M. 1.58 mm steel beads in a 36 mm tube. Ovarlez, Kolb and Clément, PRE 64:060302 (2001), https://doi.org/10.1103/PhysRevE.64.060302 (arXiv:cond-mat/0103143).
- **Reverse Janssen effect (base force above the weight).**
  - "the force on the base of a column containing granular particles may be larger than the weight".
  - The effect is "strongly influenced by the pouring protocol". Per the abstract (paraphrase), pouring from tens of diameters gives an effect about 10× stronger than pouring from a few.
  - M+S. Shah et al., arXiv:2408.09927 (2024).
- **Time-dependent consolidation (non-metal).** After compression, "the ongoing stress relaxation is found to follow a power law consistently for both cohesive powders". M. Cocoa and limestone; FT4 plus lambdameter. Abstract only. Imole et al., arXiv:1410.2151.
- **Measured density gradients inside LPBF supply chambers or hoppers: no data found.**

### 1.3 Fill method (poured, tapped, vibrated)

- **Tapping gain.** Ti-6Al-4V: 57.8 → 61.4 vol% after 1250 taps (Kikuchi, 1.1). AlSi10Mg: 1.45 → 1.65 g/cm³ (Marinucci, 1.1). M.
- **Pushed column forgets its starting packing.** "starting from a dense or a loose packing, the final average steady state compacity ν does not change ; we have ν≈ 62.5%". M. Steel beads, non-cohesive. Ovarlez 2001.
- **Pouring height** changes the size of the reverse-Janssen excess by about 10× (paraphrase; Shah 2024, 1.2).
- **Can filling (patent).** Free-fall filling segregates fines into the cone center, and periodic vibration of the can raises tap density. Search snippet only. US 9834326, https://patents.google.com/patent/US9834326.
- **No AM study found that compares poured, tapped and vibrated supply-chamber fills.**

### 1.4 Storage time and humidity

- **AlSi10Mg, d10/50/90 28.83/41.88/55.64 µm.**
  - Conditioned "for 72 h at 25 °C at a relative humidity of 50 % or 50 °C and 80 %".
  - Afterward it was sieved "to break up the formed lumps, which result from liquid necks due to the capillary effect".
  - "the achievable sample density decreases with increasing powder moisture content".
  - M. Lubkowitz et al., Procedia CIRP 124:135 (2024), https://doi.org/10.1016/j.procir.2024.08.086.
- **AlSi10Mg.** "High humidity led to recurrent agglomerate formation"; "increased flow time in the Carney funnel fluidity test after storage". M, abstract only. Peres et al., Mater. Res. 27 (2024), https://doi.org/10.1590/1980-5373-MR-2023-0490.
- **AlSi10Mg.** Humid storage lowered part density and strength, vacuum drying restored processability, water was physically adsorbed, and part surface roughness was unaffected (paraphrase of abstract). M, abstract only. Riener et al., Addit. Manuf. 39:101896 (2021), https://doi.org/10.1016/j.addma.2021.101896.
- **Al 5056 and Ta (not AlSi10Mg).** "Results indicated inconsistent flowability and moisture content changes"; "exposure to laboratory conditions minimally changed powder performance in this study". M. Grubbs et al., Metals 12:603 (2022), https://doi.org/10.3390/met12040603.
- **316L.** Moisture, together with powder surface condition and morphology, changed how layer quality responded to recoating speed and blade type (paraphrase). M, abstract only. Le et al., Addit. Manuf. 39:101890 (2021), https://doi.org/10.1016/j.addma.2021.101890.
- **Effect of dry, sealed storage time on bulk density: no data found.**

### 1.5 Segregation in containers (relevant to how a supply chamber is filled)

- **As-received containers, 17-4PH.**
  - Three 10 kg containers were sampled at about 7, 44 and 88.5 mm height.
  - D50 top/bottom: 31.34/30.74, 37.86/38.10 and 37.40/37.04 µm (table values).
  - "the magnitude of the variation is on the same order as the 1 µm resolution of the particle size analyzer".
  - M. NIST, SFF 2016, https://utw10945.utweb.utexas.edu/sites/default/files/2016/086-Whiting.pdf.
- **Loose bed vs dispenser (same paper).**
  - Bed of 2500 × 20 µm layers spread from "a dispensing bed that moves incrementally up".
  - Dispenser-center D50 35.78 µm vs bed 34.38–35.88 µm.
  - "very little difference in the powder sampled across the loose powder bed."
  - M.
- **Hopper flow patterns (expert slides, general bulk solids, not AM-measured).**
  - Core flow gives "Flow inconsistent: varying … Discharge rate … Bulk density", segregation, and may "rat-hole".
  - A case study notes "Significant change in bulk density during discharge of container".
  - University of Greenwich Wolfson Centre, "Powder flow in the AM process" (2019), https://gala.gre.ac.uk/id/eprint/25662/.

---

## 2. Spread-layer packing and whether supply packing carries through

### 2.1 Measured bed or layer density in piston-fed machines

- **EOS M290 (supply from "the feeding bed"), Hastelloy X, D10/50/90 15/30/46 µm.**
  - Bed of 100 × 20 µm layers, sampled with UV-cured polymer and nano-CT.
  - Front/middle/back relative density 66.4/55.8/52.4 % (SD 3.74/6.44/4.44). D50 rises from 28 to 32 to 34 µm, front to back.
  - The authors attribute the drop to "the variation in the powder volume accumulated ahead of the recoater".
  - Caveat: "the authors use the measurements to quantify the 'relative' change between locations across the build bed and not as 'absolute' density measurement values".
  - M. Ali et al., Mater. Des. 155:495 (2018), https://doi.org/10.1016/j.matdes.2018.06.030 (manuscript http://hdl.handle.net/10012/13444).
- **Dispenser-fed LPBF with a steel blade, 20 µm layers, nine capsules.**
  - IN625: "The PBD/AD ratios are 0.997 and 1.003".
  - 17-4PH: "PBD/AD ratios were 1.215 and 1.198" (PBD 4.677 and 4.694 g/cm³).
  - "the deposition of metal powders in 20 µm thick layers leads to a PBD very close to the AD of the bulk powder".
  - 17-4PH dispenser-to-collector difference: "less than 1.5 %".
  - M. NIST AMS 100-17.
- **Method paper.** Capsule method uncertainty: "U PBD (k = 2), was determined as 0.004 g · cm −3" (search snippet). NIST, Meas. Sci. Technol. 27:115601 (2016), https://doi.org/10.1088/0957-0233/27/11/115601.
- **EOS M290, IN718 (D10/50/90 18/32/49 µm).** "Powder bed density* 4.40 g/cm³", which they convert to "ap = 0.54". M. EOS/KIT, J. Mater. Process. Technol. 298:117305 (2021), https://doi.org/10.1016/j.jmatprotec.2021.117305 (manuscript https://publikationen.bibliothek.kit.edu/1000136297).
- **EOS M270 capsules, IN718 15–53 µm.** "the powder particle packing density varies between 5.0 and 5.1 g/cm3", about 0.61–0.62 of solid (my calc.). M. Habiba & Hebert, Materials 16:2824 (2023), https://doi.org/10.3390/ma16072824.
- **Concept Laser Mlab, 316L, 25/50/75 µm layers.**
  - Layer density 4.61 g/cm³ (58.4 % TD) and 4.41 g/cm³ (55.6 % TD), "(> 55% TD), regardless of the layer thickness".
  - That is above the apparent density (4.45/4.08) and below the tapped density (my comparison).
  - M. KIMS/McGill 2017.
- **Concept Laser Mlab cusing R, rubber recoater; the paper describes a dose chamber ("The dose chamber is filled with particles prepared for the recoating"). Ti-6Al-4V.**
  - "The relative packing density of the first layer of the powder bed was estimated to be 30.2% and 20.3%" (at 75 and 150 mm/s).
  - Bed density then rose with layer count and "finally converged to the apparent density of the Ti–6Al–4V powder."
  - The rise is attributed to rearrangement "stimulated by the supplied powder".
  - M+S. Kikuchi et al. 2022.
- **Single layers, 17-4PH and Ti-6Al-4V, 30 and 50 µm.** "The resulting densities ranged from 44% to 56%" (secondary, quoted by EOS/KIT). M, abstract only. Fraunhofer IAPT/TUHH/RMIT, Addit. Manuf. 28:176 (2019), https://doi.org/10.1016/j.addma.2019.04.019.
- **Thin layer vs container.**
  - "The density of thin layers, as they are deposited in powder bed fusion, differs from the density of powder in large containers."
  - Layer density depends linearly on D50 (wall effect); six monomodal 316L powders, 84.5 µm cavity.
  - M, abstract. Haferkamp et al., Prog. Addit. Manuf. 6:367 (2021; online 2020), https://doi.org/10.1007/s40964-020-00152-4.
- **Single layer vs bulk (Karapatis 1999, secondary).** "Up to 15% lower densities were measured for a single powder layer of 500 µm compared to a bulk powder bed" (quoted by EOS/KIT).
- **Manual blade spreading into templates.**
  - Ti-6Al-4V 15–45 µm: fit "implies saturation at a packing fraction of 0.50", vs tap 0.56 and DEM "saturation at a packing fraction of 0.55".
  - AlSi10Mg 20–63 µm (D50 44.7 µm, angle of repose 38.2°, table values) "is observed to be the least flowable" and "creates the most sparse layers."
  - M+S. Penny et al. 2021.
- **MIT piston-fed blade testbed.** A cylinder spreader gave AlSi10Mg "an exceptionally high packing fraction of 0.58" (attributed to compaction). M. arXiv:2209.04320 (blade-based paper, Powder Technology per the manuscript).
- **Binder jet, piston plus roller.**
  - 35 µm gas-atomized IN625: bed density "98% of the tapped density".
  - 11 µm water-atomized IN625: bed "(~39%) that is less than the apparent and tap densities".
  - M. ORNL SFF 2016.
- **Metal layer density measured in hopper-fed machines: no data found.** The closest is binder-jet alumina (section 6).

### 2.2 Does the supply or heap packing carry through to the layer?

- **The layer is always looser than the heap.**
  - "it is inevitable to deposit a powder layer with a lower packing fraction than the initial powder heap due to three mechanisms".
  - The mechanisms: "shear-induced dilation during the initiation of powder motion by the spreader; dilation and rearrangement due to powder motion through the gap", plus particle inertia.
  - "The higher the mean normalised velocity in the shear layer the lower the deposited layer packing fraction."
  - S. Mono-sized, non-cohesive Ti-6Al-4V. Abstract. Fouda & Bayly, Granular Matter 22:10 (2020), https://doi.org/10.1007/s10035-019-0971-x.
- **Reservoir vs layer in a piston-fed DEM.**
  - Setup: "a defined amount of powder is provided for the recoating process by driving the platform of the powder reservoir upwards".
  - Reservoir: "mean packing fraction values of approximately <Φ>|γ=0=62% and <Φ>|γ=4γ0=54% result for the initial powder configuration".
  - Densest recoated sub-layer: "<Φ>|γ=0=61% and <Φ>|γ=4γ0=46%".
  - For cohesive powder, "a realistic gravity-driven initial arrangement of the particles is important".
  - S. D50 34 µm; surface energy γ0 = 0.1 mJ/m² (adhesion model with Hamaker constant 40×10⁻²⁰ J).
  - The reservoir packing was **not varied independently** (it follows from the cohesion), so this does not isolate supply compaction.
  - Meier et al., J. Mater. Process. Technol. 266:484 (2019), https://doi.org/10.1016/j.jmatprotec.2018.10.037 (arXiv:1804.06822).
- **Heap structure is inherited.** A "hereditary relationship" between pouring heap and packing layer drives non-uniform size and shape distribution. The authors propose two-step spreading plus shaking. S, abstract only (search snippet). A*STAR IHPC, Comput. Part. Mech. 12:399 (2025), https://doi.org/10.1007/s40571-024-00808-w.
- **Pushed column reaches the same steady packing from dense or loose starts.** This is the granular analog of critical-state behavior. M. Ovarlez 2001, quoted in 1.3.
- **Segregation in the heap.**
  - Larger particles roll down the heap face while fines sink into the reservoir, so the bed gets finer toward the end (paraphrase).
  - "Another critical zone is the end of the powder bed, where the relative density shows an increased variability".
  - S. IN718, 13–42 µm. Lampitella et al., Micromachines 12:392 (2021), https://doi.org/10.3390/mi12040392.
- **Multi-layer densification.**
  - "sudden and unexplained increase in packing density beyond layers 5 to 10".
  - "the layer number at which it starts to occur is correlated to the distance between those two vertical walls".
  - M+S. Ti-6Al-4V 45–106 µm, 100 µm layers. Gaboriault et al., arXiv:2509.26402 (2025).
- **Cohesion.** "As cohesion increases, the overall packing density decreases, and the free surface roughness increases". S. Roy et al., Granular Matter 26:43 (2024), https://doi.org/10.1007/s10035-024-01410-w.
- **Shape and cohesion trade-off.** "more irregular shaped particles, rougher particle surfaces and/or higher interfacial cohesion usually, but not always, lead to worse spreadability". S, snippet. Shaheen et al., Powder Technol. 383:564 (2021), https://doi.org/10.1016/j.powtec.2021.01.058.
- **No study found that varies the supply chamber's compaction (loose vs tapped) and measures the spread layer.**

### 2.3 Other candidates from your list

- **ESI/Swansea DEM (Ti-6Al-4V).**
  - "The 30 μm displacement leads to an average packing density of 20%".
  - "a displacement of 50 μm leads to a packing density of around 38%".
  - Asymptote "approx. 50% for displacements larger than 200 μm".
  - Coating at 4 vs 12.5 mm/s: "35 and 35.6% respectively".
  - S. Metall. Mater. Trans. A 47:3811 (2016), https://doi.org/10.1007/s11661-016-3470-2 (manuscript https://cronfa.swansea.ac.uk/Record/cronfa27029).
- **Nan et al. (jamming).** Empty-patch probability and length "increase sharply with the decrease of the gap height". Jamming frequency "decreases exponentially as the survival time increases". S with measured properties; gas-atomized stainless steel. Abstract. Powder Technol. 338:253 (2018), https://doi.org/10.1016/j.powtec.2018.07.030.
- **Penn State spreadability-metrics study (2019).** Four metrics (plate coverage, deposition rate, avalanche angle, its rate of change). A higher angle of repose degraded spreading; speed and blade material mattered (paraphrase). M, abstract only. Addit. Manuf. 28:78 (2019), https://doi.org/10.1016/j.addma.2019.04.017.
- **Parteli & Pöschel (roller).** Higher speed gives a rougher bed; broad PSDs give agglomerates (paraphrase). S, abstract only. Powder Technol. 288:96 (2016), https://doi.org/10.1016/j.powtec.2015.10.035.
- **Haeri et al. and Haeri.** Layer quality "deteriorates by increasing the roller or blade spreader velocity" (snippet). S+M. Powder Technol. 306:45 (2017), https://doi.org/10.1016/j.powtec.2016.11.002; Powder Technol. 321:94 (2017), https://doi.org/10.1016/j.powtec.2017.08.011.
- **Mussatto et al.** "better uniformity is achieved with low spreading velocities, ≤ 80 mm/s" (snippet). M, 316L. Addit. Manuf. 38:101807 (2021), https://doi.org/10.1016/j.addma.2020.101807.
- **Tan Phuc & Seita.** In-line contact-image scanner on the recoater, about 5 µm resolution (method only). Mater. Des. 164:107562 (2019), https://doi.org/10.1016/j.matdes.2018.107562.
- **APS (Argonne) high-speed X-ray study.** Dynamic repose angle about 36° (67 µm) vs about 45° (23 µm) 316L; "the powders with smaller average particle size have a higher dynamic repose angle." M. Sci. Rep. 8:15079 (2018), https://doi.org/10.1038/s41598-018-33376-0.
- **DOIs verified, full text not read:**
  - Chen et al., Acta Mater. 179:158 (2019), https://doi.org/10.1016/j.actamat.2019.08.030
  - Yao et al., Addit. Manuf. 37:101707 (2021), https://doi.org/10.1016/j.addma.2020.101707
  - Wang et al., Powder Technol. 363:602 (2020), https://doi.org/10.1016/j.powtec.2019.12.048
  - ORNL DEM study, IMMI 9:410 (2020), https://doi.org/10.1007/s40192-020-00193-1

---

## 3. Dose factor and effective layer thickness

### 3.1 Dose factor (dosing factor, charge factor, supply ratio)

- **Dose factor changed nothing measurable (EOS M290, IN718).**
  - Tested dose factors of 100 % and 200 % (2 coatings × 20 µm), and 170 % (4 coatings × 10 µm).
  - "the variation of dose factor and multiple coating have no influence on the effective powder layer height".
  - The samples were small, so the part-area fraction was low.
  - M. EOS/KIT 2021.
- **NIST.** The machine moves the dispenser and platform "to set the powder amount per the charge factor" (figure caption). The value is not given. NIST AMS 100-17.
- **MIT piston-fed testbeds (4× dose).**
  - Roller paper: "4 times the nominal amount of powder is expressed by the supply piston", to "ensure that sufficient powder is spread as to fill the gaps and prevent a short-feed." arXiv:2209.04303.
  - Blade paper: "approximately four times the theoretical volume of powder necessary to cover the build platform". arXiv:2209.04320.
- **SLS patent (2:1).**
  - The feed piston rises more than the part piston drops, "(e.g., 10 mils versus 5 mils)".
  - Purpose: "for smooth and thorough distribution of the powder".
  - DTM (now 3D Systems), US 6085122, https://patents.google.com/patent/US6085122A/en.
- **What drives the choice (GE patent).**
  - "required powder dosing varies from layer to layer as a function of cross-sectional area, part perimeter" (plus material and scan parameters).
  - "low dosing can result in short feeds, part defects, and/or build crashes".
  - "high dosing of the powder produces waste in the overflow collector".
  - GE, US 11638959, https://patents.google.com/patent/US11638959B2/en.
- **Faster spreading consumes more powder.**
  - Feed quantity was "chosen to guarantee that the powder entirely covers the deposition zone".
  - At the highest blade speed, "the mass of powder left in the reservoir after the spreading decreases of about 27%".
  - Also at high speed: "the formation of a void can be observed in the first part of the powder bed", and "the particles tend to accumulate in the ending zone".
  - S. IN718. Lampitella et al. 2021.
- **Definitions differ.** One DEM paper defines the dosing factor by mass relative to solid: "The dosing factor relates the powder mass used for the simulation to the mass that the volume comprised by the table area …" (Table 1: "Dosing | 0.5"). S. Habiba & Hebert 2023.
- **Another feed-platform setting.** Platform displacement 2200 µm for layer 0, then 600 µm per 100 µm layer. The area ratio is not given, so this is not a dose factor as such. M. Gaboriault et al. 2025.
- **Short feed at the far edge, measured against dose factor: no measured study found.** Ali 2018 links its front-to-back density drop to the shrinking heap. An EOS M290 dosing-factor bachelor's thesis (University of West Bohemia) exists but was unreachable (see Blocked pages).
- **Typical 1.2–3× values and vendor defaults: not verified.** No published default found.

### 3.2 Effective (steady-state) powder layer thickness

- **Theory: the layer converges to t/φ.**
  - ESI/Swansea: "within 7 table displacements, the powder layer thickness reaches a steady value that is twice the table displacement" (at 50 % packing).
  - EOS/KIT write this as h_pow → h_n/a (their Eq. 1).
- **inspire AG/ETH PSD study, 2011 (secondary, via NIST).**
  - "Such shrinkage also causes an increase in effective powder layer thickness in the next layer, which typically stabilizes after about ten layers."
  - They recommend an effective layer larger than D90, and D90 about 5× D10 (secondary).
  - inspire AG/ETH, Rapid Prototyping J. 17:195 (2011), https://doi.org/10.1108/13552541111124770.
- **NIST shrinkage calculation (20 µm nominal).**
  - "for a 20 µm thick powder layer, the height of the shrinkage would be about 8 µm" (at 60 % packing).
  - "after twelve layers (teff.-12) the calculated effective layer thickness reaches a constant value": about 33 µm (17-4PH, about 60 %) and about 35.7 µm (IN625, about 56 %).
  - t_eff/D90 was 0.66–0.70 for 17-4PH, so coarse particles were pushed to the collector.
  - S (calculation). NIST AMS 100-17.
- **NIST SFF 2016.**
  - "the effective, steady-state layer height for a 20 µm build plate movement is approximately 33 µm, assuming a 99% dense final part."
  - Powder taken from the part surface was finer: D50 31.54 vs 35.08/36.24 µm beside the part.
  - M (PSD), S (layer height).
- **Measured values are several times larger than t/φ.**
  - Fraunhofer IAPT/TUHH/RMIT: "the powder layer height is between 4 and 5.5 times the leveling height of the build platform" (abstract via snippet). M. 17-4PH and Ti-6Al-4V, 30 and 50 µm.
  - **EOS/KIT, measured on an EOS M290 with IN718, h_pow vs h_n (table values):** 10 → 72, **20 → 118, 30 → 158**, 40 → 191, 60 → 269, 80 → 358 µm. The factor F is 7.2, **5.9, 5.3**, 4.8, 4.5, 4.5. A second laser set (L2) gave 4.9, 4.4, 4.1 and 3.7 (at 10, 20, 40 and 80 µm).
  - EOS/KIT at 40 µm: "With a value of 191 ± 13 μm, the effective powder layer height hpow is 4.5 times higher than the determined effective melted layer height".
  - EOS/KIT on the cause: the "increase in powder layer height hpow_x due to spatter and denudation effects amounts to 112 μm", and "This corresponds to 58% of the total effective powder layer height".
  - Mahmoodkhani et al.: 17-4PH at 20 µm nominal, "larger than 100 µm, which is far beyond the values reported in the literature" (abstract snippet). EOS/KIT cite the same work as "150 µm for 17-4 PH which is 7.5 times the nominal layer thickness of 20 µm". M. Prog. Addit. Manuf. 4:109 (2019; online 2018), https://doi.org/10.1007/s40964-018-0064-0.
  - Bidare et al. (hopper-type, gravity-fed open-architecture machine; secondary via EOS/KIT): "Steady state with a melted layer height of 40 µm and an effective layer thickness of 133 µm was reached after 10 layers" (3.3×). M, 316L.
  - Penny et al. 2021, worked example: "a powder layer of 50/0.35=143 µm is necessary to form a solidified layer of 50 µm thickness" (15–45 µm Ti-6Al-4V).

---

## 4. Part quality vs feed method, supply compaction or dose

- **No study found that compares parts made with a feed piston and with a hopper** (density, roughness or tensile).
- **Front-to-back on a piston-fed EOS M290 (Hastelloy X, parts built at 60 µm layers).**
  - "the density decreases slightly from the Front (99.86%) to the Back (99.79%) of the build bed".
  - "minimum roughness is observed on the parts manufactured at the Front (7.2 µm) followed by the Middle (7.6 µm) and Back (8.6 µm)".
  - M. Ali et al. 2018.
- **Aconity MIDI+ with a "displacement-fed" recoater (the paper's term for a rising supply), IN718.**
  - "displacement-fed recoaters, such as those in the ACONITY MIDI+ system, cause PSD gradients across the substrate plate, with significant variation along the recoater's travel direction".
  - First-contact vs last-contact D50: 29.7 vs 33.3 µm (table values).
  - In their tests "the finer powder exhibited approximately 6.8 % higher hardness compared to coarser powder", and finer powder gave higher surface roughness.
  - M. UTEP, SFF 2025, https://utw10945.utweb.utexas.edu/sites/default/files/2025/29%20Effects%20of%20Induced%20Powder%20Bed%20Feedstock%20Particl.pdf.
- **Layer density vs part density.** "The increase in PLD did, however, not positively influence the part density." M. 316L and AlSi10Mg; Concept Laser M2. Haferkamp et al. 2021.
- **Hopper parameter vs (green) part density.**
  - In binder-jet alumina, "recoat speed and oscillator speed, significantly influence green densities".
  - Densities "can be increased by decreasing the recoat speed and increasing the oscillator speed".
  - M, abstract only (snippet). Mendoza Jimenez et al., Addit. Manuf. 30:100864 (2019), https://doi.org/10.1016/j.addma.2019.100864.
- **Moisture lowers AlSi10Mg part density.** Riener 2021 and Lubkowitz 2024 (section 1.4).
- **Dose factor vs effective layer height: no effect** (EOS/KIT, 3.1). Part properties vs dose were not reported.
- **Supply-chamber compaction vs part quality: no data found.**

---

## 5. Feed-piston-specific effects

- **Powder leakage past the piston.**
  - Freemelt patent: "To prevent leakage of powder, it is common practice to have a compressible sealing material", e.g., "an elastomer, a textile felt or a braided rope".
  - Same patent: "In such machines there are often problems with powder leakage due to a defective seal". Seals degrade, and parts "could be contaminated by debris from the degraded seal." Freemelt, US 11214004, https://patents.google.com/patent/US11214004.
  - Boeing patent: "a woven nylon ring is used to form a rudimentary seal"; "loose powder will tend to drop past the ring and below the powder platform"; "the friction of the ring rubbing against the shaft can cause the ring to shed fibers onto the powder bed". Boeing, US 11897032, https://patents.google.com/patent/US11897032.
- **Compaction by the rising piston (passive or "reverse" Janssen).**
  - The force needed to push a column grows as exp(H/λ), and the column reaches a steady packing whatever its start, with stick-slip at low speed (M, Ovarlez 2001; see 1.2 and 1.3).
  - The moving-wall Janssen limit is "significantly lower than the static value" (Bertho 2003).
  - No AM-specific measurement found.
- **Segregation in the chamber.** As-received containers and dispenser vs bed differences were at the 1 µm resolution limit (NIST SFF 2016, 1.5). Segregation in the spreading heap is documented (Lampitella 2021; Ali 2018; UTEP 2025).
- **First layers off a freshly filled chamber: no data found.** The low first-layer densities in Kikuchi 2022 and ESI/Swansea 2016 concern the build plate, not the supply.
- **Refill mid-build: no data found for piston machines.** For contrast, a hopper machine datasheet: "The AM250 features an external powder hopper with valve interlocks to allow additional material to be added whilst the process is running." This is vendor text seen in a search result; I did not open it. https://www.starrapid.com/wp-content/uploads/2015/09/DMLM-Datasheet-AM250-machine.pdf
- **Surface "crust" or cratering of the supply under the blade: no data found.**

---

## 6. Hopper-specific effects

- **MIT testbed: vibrating hopper for powders that a piston pile cannot supply.**
  - "Extremely cohesive powders (e.g. 0−25 µm Ti-6Al-4V) cannot be spread by this method" (piston supply plus roller).
  - "However, such powders can be directly deposited over the build area with a vibrating hopper".
  - "this apparatus deposits powder at approximately 0.3 g/s as it is moved across the build area."
  - Citing Mendoza Jimenez 2019, alumina layer density "depends strongly on the amount of powder deposited by the hopper".
  - M. arXiv:2209.04303.
- **MIT testbeds also offer hopper dispensing.**
  - "including the capability for dispensing of fine, cohesive powders using a vibrating hopper". Oropeza et al., Rev. Sci. Instrum. 92:015114 (2021), https://doi.org/10.1063/5.0031191.
  - "A hopper dispensing system may alternatively be used for direct deposition of powder on the build platform, followed by spreading using the motorized tool." Oropeza & Hart, Int. J. Adv. Manuf. Technol. 114:3459 (2021), https://doi.org/10.1007/s00170-021-07123-1.
  - Neither paper reports dose repeatability.
- **Vibratory (voice-coil) feeder.**
  - At fixed 57 Hz, flow rose nearly linearly with displacement above a threshold.
  - Frequency control was hard; "significant scatter exists within the data".
  - No flow when the feeder is off, because the feed channel holds a stable angle of repose.
  - At high amplitude, flow into the channel drops.
  - No difference in air vs vacuum.
  - DEM showed no size segregation and about 2 % density segregation.
  - No coefficient of variation or pulse-to-pulse repeatability is reported.
  - M+S. Ti-6Al-4V 45–106 µm (AD 2.47 g/cm³) and water-atomized Fe-4Ni. Sinclair et al., Materials 14:3548 (2021), https://doi.org/10.3390/ma14133548 (arXiv:2105.06538).
- **Hopper-riding recoaters on small or in-situ machines.**
  - PSI miniaturized LPBF: "Powder recoating is achieved via a hopper-based feeding system"; "the powder reservoir is translated across the build plate using a motor-driven spindle assembly"; "ensuring reproducible layer deposition". No dosing data. Device paper: Additive Manufacturing 34:101194 (2020), https://doi.org/10.1016/j.addma.2020.101194. Web page: https://www.psi.ch/en/smam/operando-xray-diffraction-and-imaging.
  - Heriot-Watt open-architecture LPBF: powder reservoir and spreader block move as one unit (stepper motor and lead screw) and powder is gravity-fed (paraphrase of a search snippet). For the effective layer of 133 µm at 40 µm, see 3.2. Bidare et al., Addit. Manuf. 16:177 (2017), https://www.sciencedirect.com/science/article/pii/S2214860416303700.
  - TU Berlin LPBF at PETRA III: the abstract gives "a layer thickness of Δz = 50 µm" but **no powder-supply or funnel details**. The full text is a publisher PDF marked "personal use only"; not read. Uhlmann et al., Rev. Sci. Instrum. 91:075104 (2020), https://doi.org/10.1063/1.5143766.
- **Context.**
  - "the typical setup comprises a powder reservoir (typically a piston-actuated reservoir, or a moving hopper)".
  - "For BJ, the setup commonly comprises a hopper to dispense the powder instead of a piston-actuated reservoir."
  - Weissbach et al., arXiv:2306.06013 (2023; Powder Technology 443, 2024, per search result).
  - The review by Miao et al. says the spreading step is the same either way: "although the methods to supply powder to the powder bed are different, the spreading process … is similar". Addit. Manuf. 58:103029 (2022), https://doi.org/10.1016/j.addma.2022.103029.
- **Arching, rat-holing, humidity.**
  - AlSi10Mg does not flow through Hall or Carney funnels (Marinucci 2022), which points to vibration-assisted discharge from any narrow slit.
  - Humidity produces agglomerates and lumps (Peres 2024; Lubkowitz 2024).
  - Core-flow hoppers give varying discharge rate and bulk density and can rat-hole (Wolfson slides, 1.5).
  - Measured arching or slit-dosing data for 15–63 µm metal AM powders: not found.

---

## What this means for piston vs hopper (my synthesis, not a finding of any single source)

**Supply packing probably does not set the layer packing.** No paper tests the specific claim that tapped supply powder gives a more uniform layer, and the indirect evidence points the other way:
- Shear at the blade dilates the heap and the layer always ends up looser than its source (Fouda & Bayly; Meier: 62→61 % non-cohesive, 54→46 % cohesive).
- First layers start at 20–38 % and multi-layer beds converge to about the apparent density (Kikuchi; NIST, PBD/AD about 1.0 for IN625) or sit between apparent and tapped (ORNL; KIMS).
- A column pushed by a piston forgets whether it started dense or loose (Ovarlez).

So the layer's packing looks set mainly by the blade, gap, speed, PSD and cohesion. Your LAMMPS/JKR run should test this directly: poured vs tapped supply, same blade, compare layer φ and its spread.

**What supply density does change is dose mass.** A piston meters a fixed volume, so dose mass scales with the supply's bulk density. In a lab-scale chamber that variation looks small:
- Self-weight stress is about ρgh ≈ 0.7 kPa under 50 mm of AlSi10Mg at 1.45 g/cm³, and Janssen screening caps it further (my calc.).
- FT4 data for 316L show only about 1.2–2.3 % compressibility at the lowest applied stress, about 1 kPa (Groarke).
- So a top-to-bottom bulk-density difference of a few percent is plausible. No AlSi10Mg or LPBF-chamber data exist to confirm it.
- Tapping the chamber should shrink that gradient further, since tapped powder has less compressibility left (my inference; no data). This matters only if the dose margin is cut close.

**The piston brings its own risks:**
- Pushing a tall, narrow column costs force that rises exponentially with height over chamber width, with possible stick-slip at slow speeds (Ovarlez). This argues for a wide, shallow chamber and smooth walls.
- Seals leak powder and shed fibers (Freemelt and Boeing patents).

**The dose margin needed swamps those few percent.**
- Over a part, the powder layer at steady state was measured at 5.9× nominal at 20 µm and 5.3× at 30 µm (IN718, EOS M290). Over loose powder it is about 1× nominal.
- So the required dose scales roughly as 1 + f_part·(h_pow/t − 1): about 1.5× for 10 % part-area fraction and about 2.5× for 30 % at 20 µm (my calc.). This treats supply and layer as equally packed. With a tapped AlSi10Mg supply (1.65 g/cm³) feeding a layer near apparent density (1.45 g/cm³), the piston travel needed drops by about 12 %, but the mass needed does not change (my calc. from Marinucci's values).
- On top of that, the heap thins and coarsens toward the far edge (Ali; Lampitella; UTEP).
- This is consistent with the 2× (SLS patent) to 4× (MIT testbeds) overfeeds in the literature.

**A hopper meters by flow, not by volume.** Its dose depends on cohesion, humidity and vibration amplitude:
- AlSi10Mg shows no funnel flow.
- Humid AlSi10Mg forms lumps.
- Vibratory-feeder flow is near-linear above a threshold but scattered.
- No dose repeatability data exist for 15–63 µm metal powder.

The hopper's measured strengths are handling powders too cohesive to spread from a piston pile (MIT, 0–25 µm Ti-6Al-4V), refill during a build, and no piston seal.

**On the evidence, the piston's real advantage is a repeatable, positive-displacement dose, not a denser layer.** The hopper's weak point is unquantified dose scatter. Both are worth checking in your DEM:
- dose mass per piston step vs depth and chamber aspect ratio;
- mass per hopper pulse vs slit width and amplitude;
- a cohesion calibration target: AlSi10Mg 20–63 µm angle of repose 38.2° (Penny 2021).

---

## Blocked pages (not bypassed)

- https://core.ac.uk/download/159785652.pdf (403): Ali 2018. Read from the UWSpace author copy instead.
- https://core.ac.uk/works/85710059 (403): full abstract of the Fraunhofer single-layer study (2019).
- https://otik.zcu.cz/bitstream/11025/44424/1/BP_Kreps%20Radek_S19B0604P.pdf (host not resolvable): EOS M290 bachelor's thesis testing three dosing factors. Hoped for dose values and their effect on powder amount.
- https://www.utupub.fi/bitstreams/884b9b9c-54c8-4006-b721-8a43983e08dc/download (403): Turku thesis on EOS M290 recoating simulation. Hoped for the dosing-factor definition and heap packing.
- https://oar.a-star.edu.sg/storage/e/e66x5326rq/dem-accepted-version.pdf (bot verification page): A*STAR heap-to-layer DEM. Hoped for heap packing and heredity numbers.
- https://www.metal-am.com/articles/understanding-build-failures-in-laser-powder-bed-fusion-an-overview/ (403): short feed and dosing failure modes.
- https://researchportal.hw.ac.uk/... and https://shura.shu.ac.uk/33282 (403 and Anubis bot check): Bidare 2017 hopper recoater details and its own effective-layer data.
- https://pure.psu.edu/... and https://impact.ornl.gov/... (403): abstract and numbers of the Penn State spreadability-metrics study (2019).
- https://pure.kfupm.edu.sa/... (403): Mahmoodkhani abstract.
- https://lirias.kuleuven.be/retrieve/589546 (timed out twice): Balbaa 2021 FT4 data for D50 40 µm AlSi10Mg (compressibility, BFE).
- https://webthesis.biblio.polito.it/6679/1/tesi.pdf (timed out): AlSi10Mg flow-test thesis (FT4, shear cell).
- https://eprints.whiterose.ac.uk/id/eprint/222255/... (over the 10 MB fetch limit): AlSi10Mg flowability vs temperature (shear and FT4).
- https://doaj.org/article/d923e012bacc46218ac22631b3646fb2 (403): AlSi10Mg reuse and hydroxide porosity paper (Materials & Design 2021).
- https://libmast.utm.my/Record/ntu-10356%2F146794 (timed out) and vufind-test.katalog.k.utb.cz (host not resolvable): verbatim abstracts of Le 2021 and Riener 2021.
- https://dspace.mit.edu/bitstreams/fefc73f7-.../download (405): Oropeza 2021 RSI author manuscript, for vibrating-hopper design and repeatability.
- link.springer.com (Fouda & Bayly, A*STAR) and nature.com (Sci. Rep. 2020 comparison of ring shear, FT4 and Brookfield on SLM powders): redirected to login/cookie pages; not followed.

Not opened by choice because they are publisher PDFs: the Fouda & Bayly and Nan 2018 versions of record (White Rose), the Bidare version of record (SHURA), the Uhlmann 2020 AIP PDF (DepositOnce, personal use only), and the 2024 Augsburg recoater-comparison paper.

## Not found

- **Feed method vs parts.** No direct comparison of parts made with a feed piston vs a hopper, nor of parts made from loose vs tapped supply.
- **Inside the supply chamber.** No measured density gradient (top to bottom) in an LPBF supply chamber or hopper. Nothing on first layers off a freshly filled chamber, on refilling a piston chamber mid-build, or on crust or cratering of the supply surface.
- **Supply packing in DEM.** No DEM study that varies the initial pile or supply packing (loose vs compacted) and reports the layer. Closest: Fouda & Bayly, Meier, A*STAR 2025, Ovarlez 2001.
- **Compressibility data.** No FT4 compressibility or shear-cell ffc for AlSi10Mg (also none for Ti-6Al-4V or IN718).
- **Dose factor.** No published dose-factor defaults (EOS or others) and no source for a "1.2–3×" typical range. No measured coverage or short-feed vs dose-factor study.
- **Hopper metering.** No dose repeatability (coefficient of variation) for slit or vibratory hoppers with 15–63 µm metal powder.
- **Feeder papers.** Yang & Evans, Matsusaka, and "Chen et al., vibration-assisted powder dispensing" were not retrieved; the search tool refused those queries.
- **Uhlmann/PETRA III.** Funnel details not found.
- **Storage.** No effect of dry, sealed storage time on bulk density.
- **Full texts not read.** Chen 2019 (Acta), Yao 2021, Wang 2020 and the ORNL IMMI 2020 DEM paper; DOIs verified only.
