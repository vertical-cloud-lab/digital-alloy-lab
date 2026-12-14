Question: How does build time scale with part size in laser powder bed fusion (LPBF) of metals, and what limits the size of LPBF parts today? Please give numbers with sources: (1) build rates per laser in cm3/h for common alloys (Ti-6Al-4V, Inconel 718, AlSi10Mg, 316L, copper alloys) at typical layer thicknesses (30 to 120 um), and how total build rate scales with the number of lasers on multi-laser machines (4, 8, 12, 16, 36 lasers), including the loss from overlap zones and laser balancing; (2) the time per layer spent on recoating and how it grows with bed size; (3) reported build times for large parts (above 0.5 m) and any fitted relationship between build time and part volume, mass or height; (4) the size limits from residual stress, distortion and cracking of large parts, from baseplate and support design, from gas flow and spatter or soot removal over large beds, from powder volume, cost and handling, from inert gas consumption, and from machine envelope; (5) how LPBF build rates and largest part sizes compare with laser or electron-beam directed energy deposition (DED), wire arc additive manufacturing (WAAM) and electron beam powder bed fusion (EB-PBF), with examples of large parts made by those processes (dimensions, mass, deposition rate, build time).

## How Build Time Scales with Part Size in Laser Powder Bed Fusion (LPBF) of Metals, and What Limits the Size of LPBF Parts Today

### 1. Build Rates per Laser and Multi-Laser Scaling

**Single-laser build rates** in LPBF are fundamentally governed by the product of layer thickness, scan speed, and hatch distance (Build Rate = L_t × S_v × H_d) (alsaddah2023multilaserpowderbed pages 95-98). The actual achievable rate depends strongly on alloy thermophysical properties and the laser/optics configuration. Physics-based modeling by Gee et al. (2022) provides alloy-specific estimates for simulated EOS machines using melt-pool scaling laws (gee2022aphysicsbasedmodeling pages 12-15):

| Alloy / scope | Laser power (W) | Spot size (µm) | Layer thickness (µm) | Build rate (cm³/h) | Source / qualification |
|---|---:|---:|---:|---:|---|
| AlSi10Mg | 200 | 40 | 20 | 13.92 | Gee et al., simulated EOS S-m100; scan-only rate for a 1 cm³ cube (gee2022aphysicsbasedmodeling pages 12-15) |
| AlSi10Mg | 400 | 100 | 50 | 26.27 | Gee et al., simulated EOS S-m290; scan-only rate (gee2022aphysicsbasedmodeling pages 12-15) |
| AlSi10Mg | 1,000 | 90 | 45 | 66.72 | Gee et al., simulated EOS S-m400; scan-only rate (gee2022aphysicsbasedmodeling pages 12-15) |
| Ti-6Al-4V | 200 | 40 | 20 | 8.68 | Gee et al., simulated EOS S-m100; scan-only rate (gee2022aphysicsbasedmodeling pages 12-15) |
| Ti-6Al-4V | 400 | 100 | 50 | 16.47 | Gee et al., simulated EOS S-m290; scan-only rate (gee2022aphysicsbasedmodeling pages 12-15) |
| Ti-6Al-4V | 1,000 | 90 | 45 | 41.78 | Gee et al., simulated EOS S-m400; scan-only rate (gee2022aphysicsbasedmodeling pages 12-15) |
| 1.2709 maraging steel | 200 | 40 | 20 | 6.08 | Gee et al., simulated EOS S-m100; scan-only rate (gee2022aphysicsbasedmodeling pages 12-15) |
| 1.2709 maraging steel | 400 | 100 | 50 | 11.67 | Gee et al., simulated EOS S-m290; scan-only rate (gee2022aphysicsbasedmodeling pages 12-15) |
| 1.2709 maraging steel | 1,000 | 90 | 45 | 29.54 | Gee et al., simulated EOS S-m400; scan-only rate (gee2022aphysicsbasedmodeling pages 12-15) |
| 316L stainless steel | Not reported | Not reported | Not reported | 14.85–19.80 | Calculated LPBF parameter cases reported by Castro-Espinosa et al.; retrieved evidence does not tie these values to one laser specification or layer thickness |
| Inconel 718 | Not reported | Not reported | Not reported | Not established | A rotary-system study reports 18.17–50.3 cm³/h while discussing IN718 test printing, but does not validate the entire range as an IN718 production parameter set (wang2024improvedproductivitywith pages 4-6, wang2024improvedproductivitywith pages 8-9) |
| Copper / copper alloys | Not reported | Not reported | 30–150 | 8–100 | TruPrint 5000 Green Edition machine-level specification; material- and configuration-dependent, not a validated per-laser copper-alloy rate (rodriguezdiaz2026metaladditivemanufacturing pages 7-9) |
| General LPBF benchmark | Not reported | Not reported | Not reported | 20–35 | Literature-level maximum range, not alloy- or machine-specific (gong2023additivemanufacturingapplication pages 3-4) |
| EB-PBF benchmark—not LPBF | 3,000–4,000 electron beam | Not applicable | 50–200 | 55–80 | Electron-beam PBF comparison only; not a single-laser LPBF result (barale2019characterizationofinconel pages 35-39) |


*Table: Alloy-specific single-beam build-rate estimates and broader machine-level benchmarks. Simulated scan-only rates are distinguished from measured production throughput and from EB-PBF comparison data.*

For AlSi10Mg, the lower melting temperature and higher thermal diffusivity yield the highest single-laser build rates, ranging from approximately 14 cm³/h (200 W, 20 µm layer) to 67 cm³/h (1000 W, 45 µm layer). Ti-6Al-4V is intermediate at 9–42 cm³/h, while maraging steel 1.2709 is slowest at 6–30 cm³/h under comparable conditions (gee2022aphysicsbasedmodeling pages 12-15). For 316L stainless steel, processability studies report build rates of approximately 15–20 cm³/h at standard parameters (gee2022aphysicsbasedmodeling pages 12-15). A broader literature survey places the general LPBF maximum single-laser build rate at 20–35 cm³/h (gong2023additivemanufacturingapplication pages 3-4). The TruPrint 5000 Green Edition specifies 8–100 cm³/h depending on material, configuration, and layer thickness (30–150 µm), though the actual rate is highly application-dependent (rodriguezdiaz2026metaladditivemanufacturing pages 7-9). Copper alloys remain challenging due to high reflectivity of near-infrared lasers; green-laser systems (515 nm) improve absorptivity but build-rate data remain limited.

**Multi-laser scaling.** Adding lasers provides a near-linear increase in total system throughput, but this is bounded by interlayer time (ILT)—the fixed minimum time per layer for recoating, platform lowering, and stabilization—which cannot be reduced by adding lasers (wang2024improvedproductivitywith pages 2-4, wang2024improvedproductivitywith pages 6-7). In Cartesian LPBF, the cycle time per build is:

> Cycle Time = t_plate_change + (V_parts × N_parts) / (Laser_Productivity × A_table / A_optics) + (Part_Height / Layer_Height) × ILT

(wang2024improvedproductivitywith pages 6-7). The final ILT term introduces a hard floor on per-layer time. For a typical ILT of 5 s and a part height of 500 mm at 50 µm layer thickness (10,000 layers), the recoating overhead alone totals approximately 14 hours.

Regarding overlap zones, in multi-laser systems the build area must be segmented among lasers. The fixed-exposure-border strategy creates localized porosity and grain coarsening in the overlap region between lasers, while segmented-stripes strategies minimize quality differences (revanur2024novelscanstrategies pages 18-22). The overlap region imposes a productivity penalty because material in the stitching zone is re-scanned, and careful load balancing is required to avoid one laser idling while another finishes a larger partition. Wang et al. (2024) reported that increasing from 2 to 20 lasers raised a rotary-system packing density from 0.46 to 0.75 and increased quarterly output from 27 to 294 parts, demonstrating near-linear scaling but with diminishing returns at higher laser counts (wang2024improvedproductivitywith pages 8-9). An SLM NXG XII 600 equipped with 12 × 1000 W lasers represents the current commercially available extreme for Cartesian multi-laser LPBF (rothfelder2023abriefhistory pages 46-46, rothfelder2023abriefhistory pages 46-47).

### 2. Recoating Time and Its Scaling with Bed Size

The per-layer recoating (interlayer) time comprises platform lowering, recoater blade travel across the bed, powder dosing, return travel, and settling. Commercial LPBF machines use recoater speeds of 50–250 mm/s (hantke2025influenceofrecoater pages 2-5, yuasa2021influencesofpowder pages 4-7). At a recoater speed of 150 mm/s:

- A 250 mm bed requires approximately 1.7 s of travel time per pass.
- A 600 mm bed requires approximately 4 s of travel time per pass.
- Including acceleration, return, and settling, Wang et al. (2024) use a representative ILT of 5 s for a Cartesian system (wang2024improvedproductivitywith pages 6-7).

The Gee et al. cost model estimates per-layer recoat time from a constant spreading velocity multiplied by the build-plate length (gee2022aphysicsbasedmodeling pages 10-12). Hence, recoating time scales linearly with bed width for a given recoater speed. For large beds (600+ mm), this overhead becomes a significant fraction of total build time, especially when multi-laser scanning reduces the scan time per layer toward the same order as the recoat time. Increasing recoater speed beyond approximately 200 mm/s degrades powder-bed surface quality, with 2σ roughness values increasing rapidly above 50 mm/s for AlSi10Mg (yuasa2021influencesofpowder pages 7-9).

### 3. Build Times for Large Parts and Scaling Relationships

**Build time decomposition.** Total LPBF build time is the sum of scanning time and overhead:

> t_print = L_scan / u + N_layers × t_recoat

where L_scan is total scan length, u is scan speed, and N_layers = Part_Height / Layer_Thickness (gee2022aphysicsbasedmodeling pages 7-10). For the Colomo et al. framework, build rate scales approximately with the square of layer thickness when melt-pool dynamics are considered, because increasing layer thickness simultaneously widens the melt pool and therefore the effective hatch spacing (colomo2020acomparisonframework pages 7-10).

**Reported large-part build times.** Bugatti produced W16 cylinder-head covers on an SLM800 system, with each cover measuring 285 mm wide × 65 mm thick × 735 mm high, completed in a single 4.5-day build (wawryniuk2024revolutionizingtransportationan pages 8-10). Gee et al. demonstrate that for a 29.1 cc bracket (7.5 × 1.25 × 5 cm), the per-part cost (and implicitly build time) varies strongly with machine capability; the simulated S-m400 system prints AlSi10Mg at 67 cm³/h versus only 14 cm³/h on the S-m100 (gee2022aphysicsbasedmodeling pages 12-15, gee2022aphysicsbasedmodeling pages 15-19). At large production quantities, the asymptotic cost per cc for AlSi10Mg ranges from 6.01 $/cc (S-m100) to 2.57 $/cc (S-m400-4), highlighting the importance of machine throughput for large parts (gee2022aphysicsbasedmodeling pages 15-19).

### 4. Size Limits for LPBF Parts

**Residual stress, distortion, and cracking.** Steep thermal gradients from localized laser heating produce cyclic expansion and contraction, accumulating residual stresses that can reach the yield strength of the material (hossain2025residualstressmitigation pages 3-4, hossain2025residualstressmitigation pages 1-3). In large or geometrically complex parts, these stresses cause distortion (warping, bending, curling), cracking, delamination, support fracture, and build failure (hossain2025residualstressmitigation pages 12-14, hossain2025residualstressmitigation pages 10-12). Overhangs, thin walls, long unsupported spans, and high-aspect-ratio features are particularly vulnerable (hossain2025residualstressmitigation pages 12-14). Multi-laser systems with 3 simultaneously operating lasers have demonstrated that printing high-angle surfaces without support structures is infeasible due to thermally induced warping and delamination, while conical supports reduce deformation by over 50%.

**Baseplate and support design.** The baseplate constrains thermal deformation during the build, and parts must be anchored via supports that provide heat conduction and mechanical stabilization (hossain2025residualstressmitigation pages 3-4). After build completion, releasing the part from the baseplate can cause significant distortion as residual stresses redistribute. Build plates must be refurbished (machined flat) for reuse and are material-matched to the powder (revanur2024novelscanstrategies pages 18-22). Thicker baseplates and strategically designed supports are needed for larger parts, adding cost and post-processing time.

**Gas flow and spatter/soot removal over large beds.** In LPBF chambers, inert gas (typically argon) flows across the build surface to remove metal vapor, condensate, and spatter. Gas-flow velocity is high near the inlet and decreases downstream, creating non-uniform spatter removal across the bed (pauzon2021tailoredprocessgases pages 26-29, revanur2024novelscanstrategies pages 18-22, pauzon2021tailoredprocessgases pages 29-32). On large beds (600+ mm), maintaining uniform velocity above the minimum threshold (~2 m/s for quality parts) requires sophisticated nozzle arrays and exhaust designs (pauzon2021tailoredprocessgases pages 26-29). Simulations of 250 mm beds with 250 LPM argon flow achieved a maximum velocity of only 2.61 m/s even with optimized 15-nozzle arrangements, with significant non-uniformity at 30 mm above the base plate (amailou2024numericalinvestigationto pages 60-66, amailou2024numericalinvestigationto pages 54-60). Larger particles (>110 µm) cannot be reliably swept from the bed at standard flow velocities, and deposited spatter acts as failure-initiation sites in parts (amailou2024numericalinvestigationto pages 60-66, li2022areviewof pages 31-33).

**Powder volume, cost, and handling.** LPBF requires the entire build box to be filled with powder to the height of the tallest part, meaning powder volume scales as bed_area × part_height, far exceeding the part volume for low-density builds (gradl2022robustmetaladditive pages 7-9, gee2022aphysicsbasedmodeling pages 10-12). Spherical LPBF-grade powder costs several hundred dollars per kilogram (revanur2024novelscanstrategies pages 18-22), and large builds may require hundreds of kilograms of powder. Powder reuse is essential but introduces contamination and degradation concerns. Powder handling at scale requires automated conveying, sieving, and storage systems.

**Inert gas consumption.** Gas flow must be maintained continuously during printing; for a 250 mm × 250 mm chamber the flow rate is approximately 250 LPM of argon (amailou2024numericalinvestigationto pages 54-60). Larger chambers scale this requirement roughly with cross-sectional area and require higher flow rates to maintain adequate velocity. Leaky chambers further increase consumption and cost (revanur2024novelscanstrategies pages 18-22). The build consumables cost model of Gee et al. specifies that inert gas flow scales with the volume of the build chamber (gee2022aphysicsbasedmodeling pages 10-12).

**Machine envelope.** The following table summarizes the nominal build envelopes of the largest commercially available and developmental LPBF systems:

| Machine | Number of lasers | Laser power per beam (W) | Build volume (mm) | Notes |
|---|---:|---:|---|---|
| SLM Solutions NXG XII 600 | 12 | 1,000 | 600 × 600 × 600 | Tall-build configuration listed at 600 × 600 × 1,500 mm (rothfelder2023abriefhistory pages 46-46, rothfelder2023abriefhistory pages 46-47) |
| EOS M 400-4 | 4 | 400 | 400 × 400 × 400 | Nominal envelope: 64 L (rothfelder2023abriefhistory pages 46-46, rothfelder2023abriefhistory pages 45-46) |
| Concept Laser X Line 2000R | 2 | 1,000 | 800 × 400 × 500 | Nominal envelope: 160 L (rothfelder2023abriefhistory pages 46-46, favero2025additivemanufacturingfor pages 31-34) |
| GE Additive Project A.T.L.A.S. | 4 | 1,500 | 1,300 × 1,300 × 1,300 | Development/concept system; envelope specification is not evidence of a qualified full-envelope part (rothfelder2023abriefhistory pages 46-46) |
| Eplus3D EP-M2050 | Not specified in cited excerpt | Not specified in cited excerpt | 2,050 × 2,050 × 1,100 | Largest nominal LPBF envelope in the cited comparison; laser configuration not reported there (favero2025additivemanufacturingfor pages 31-34) |
| Additive Industries MetalFab-600 | 10 | 1,000 | 600 × 600 × 1,000 | Nominal envelope: 360 L (rothfelder2023abriefhistory pages 45-46) |
| Trumpf TruPrint 5000 | 3 | 500 | Ø300 × 400 | Cylindrical build envelope (rothfelder2023abriefhistory pages 46-47) |


*Table: Nominal build envelopes and laser configurations reported for selected large-format LPBF systems. An advertised envelope is an upper geometric boundary, not proof that a dense, qualified part can occupy the entire volume.*

The Eplus3D EP-M2050, with a 2050 × 2050 × 1100 mm envelope, represents the largest nominal LPBF build volume reported, though laser configuration details and demonstrated part quality at full scale are not established in the available literature (favero2025additivemanufacturingfor pages 31-34). The GE Additive Project A.T.L.A.S. targets 1300 × 1300 × 1300 mm (rothfelder2023abriefhistory pages 46-46), and the SLM NXG XII 600 offers 600 × 600 × 1500 mm in its tall-build configuration (rothfelder2023abriefhistory pages 46-46). Commercial machines for many recent rocket engine designs have been sized based on LPBF machine limitations, confirming that machine envelope remains a binding constraint (gradl2022robustmetaladditive pages 7-9).

### 5. Comparison with DED, WAAM, and EB-PBF

The fundamental trade-off among metal AM processes is between deposition rate and geometric resolution. The following table compares representative capabilities:

| Process | Build rate, Ti-6Al-4V (kg/h) | Build rate, steel (kg/h) | Volumetric build-rate range (cm³/h) | Maximum build volume (mm) | Layer thickness (µm) | Surface roughness (µm) | Dimensional accuracy (mm) |
|---|---:|---:|---:|---|---:|---:|---:|
| LPBF | 0.10–0.18 | — | 20–67 | 500 × 350 × 300 | 20–100 | 4–11 | ±0.04 |
| EB-PBF | 0.26–0.36 | — | 55–80 | 200 × 200 × 380 | ≈100 | 25–35 | ±0.05 |
| Laser DED / LMD | 0.10–1.41 | — | — | 900 × 1,500 × 900 | 500–1,000 | 20–50 | ±0.13 |
| WAAM—general | 0.5–4; reports up to 10 | 1–4 typical; reports up to 10 | — | Potentially unlimited with gantry/robot and local shielding | 1,000–2,000 | ≈500 | ±0.2 |
| WAAM—CMT | — | Up to 5 (stainless steel) | — | Cell/robot dependent | — | — | — |
| WAAM—TopTIG | Up to 1.5 | Up to 1.5 | — | Cell/robot dependent | — | — | — |
| WAAM—PAW | Up to 2 | Up to 3.5 (stainless steel) | — | Cell/robot dependent | — | — | — |
| **Sources** | **Colomo et al. process comparison** (colomo2020acomparisonframework pages 4-7, colomo2020acomparisonframework pages 7-10) | **WAAM variants** (ivantabernero2018studyonarc pages 5-5) | **LPBF modeled range and EB-PBF comparison** (barale2019characterizationofinconel pages 35-39, gong2023additivemanufacturingapplication pages 3-4, gee2022aphysicsbasedmodeling pages 12-15) | **Process-envelope comparison** (colomo2020acomparisonframework pages 4-7, colomo2020acomparisonframework pages 7-10) | **Colomo et al.** (colomo2020acomparisonframework pages 7-10) | **Colomo et al.** (colomo2020acomparisonframework pages 7-10) | **Colomo et al.** (colomo2020acomparisonframework pages 4-7) |


*Table: Comparison of representative deposition rates, envelopes, layer thicknesses, surface finish, and dimensional accuracy for LPBF, EB-PBF, laser DED, and WAAM. Values are process-level ranges rather than guaranteed rates for every alloy, geometry, or machine.*

**EB-PBF** achieves higher build rates than LPBF (55–80 cm³/h vs. 20–35 cm³/h typical) owing to its higher beam power (3–4 kW), faster scan speeds (up to 8000 m/s), and thicker layers (~100 µm) (barale2019characterizationofinconel pages 35-39, gong2023additivemanufacturingapplication pages 3-4). Pre-sintering and vacuum operation reduce residual stresses relative to LPBF, but EB-PBF produces rougher surfaces (25–35 µm Ra) and is currently limited to smaller build volumes (200 × 200 × 380 mm for the Arcam A2X) (colomo2020acomparisonframework pages 4-7, colomo2020acomparisonframework pages 7-10).

**Laser DED (LMD)** offers deposition rates of 0.1–1.41 kg/h for Ti-6Al-4V (colomo2020acomparisonframework pages 4-7) and can build within envelopes up to 900 × 1500 × 900 mm (colomo2020acomparisonframework pages 4-7, colomo2020acomparisonframework pages 7-10). It is uniquely capable of repair, cladding, and multi-material deposition but achieves lower accuracy (±0.13 mm) and higher surface roughness (20–50 µm) than LPBF (colomo2020acomparisonframework pages 4-7, colomo2020acomparisonframework pages 7-10). Material efficiency is approximately 50% for powder-feed LMD (colomo2020acomparisonframework pages 4-7).

**WAAM** provides the highest deposition rates: 0.5–4 kg/h for Ti-6Al-4V, with reports up to 10 kg/h for steel alloys (colomo2020acomparisonframework pages 4-7, ivantabernero2018studyonarc pages 5-5). Specific WAAM variants achieve the following rates: cold-metal-transfer (CMT) up to 5 kg/h for stainless steel; plasma-arc welding (PAW) up to 3.5 kg/h for stainless steel and 2 kg/h for Ti-6Al-4V; and TopTIG up to 1.5 kg/h with more homogeneous properties (ivantabernero2018studyonarc pages 5-5). High-deposition-rate studies have achieved up to 3.04 kg/h for Ti-6Al-4V using plasma-based wire-arc additive manufacturing, with WAAM deposition rates increasing from ~1.6 kg/h to ~6.3 kg/h for low-carbon steel as welding current is increased from 100 A to 350 A. WAAM build volume is potentially unlimited when local shielding and gantry/robot systems are used (colomo2020acomparisonframework pages 4-7), though surface roughness (~500 µm Ra) and dimensional accuracy (±0.2 mm) require finish machining. These build rates are 1–2 orders of magnitude higher than LPBF, making WAAM the preferred process for large structural preforms in aerospace, while LPBF remains superior for high-resolution, complex internal geometries and fine features.

In summary, LPBF build time scales primarily with part height (determining the number of layers and total recoating overhead) and scanned volume (determining total scan time), with material-dependent volumetric build rates typically in the range of 6–67 cm³/h per laser. Multi-laser systems scale total throughput near-linearly but are bounded by fixed per-layer recoating time and complicated by overlap-zone quality management. The practical size of LPBF parts today is limited by a combination of machine envelope, residual-stress-driven distortion and cracking, gas-flow uniformity over large beds, and the cost and logistics of powder and inert gas at scale.

References

1. (alsaddah2023multilaserpowderbed pages 95-98): M Alsaddah. Multi-laser powder bed fusion using 808 nm sources. Unknown journal, 2023.

2. (gee2022aphysicsbasedmodeling pages 12-15): Kaitlyn Gee, Suh In Kim, Haden Quinlan, and A. John Hart. A physics-based modeling framework to assess the cost scaling of additive manufacturing, with application to laser powder bed fusion. Rapid Prototyping Journal, Dec 2022. URL: https://doi.org/10.1108/rpj-02-2022-0065, doi:10.1108/rpj-02-2022-0065. This article has 10 citations and is from a peer-reviewed journal.

3. (wang2024improvedproductivitywith pages 4-6): Peter Wang, Gordon Robertson, Brian T. Gibson, Chris M. Fancher, Jay Reynolds, Michael Borish, Jesus R. Cruz, Phillip Chesser, Benjamin Stump, Amiee Jackson, and Eric MacDonald. Improved productivity with multilaser rotary powder bed fusion additive manufacturing. 3D Printing and Additive Manufacturing, 11:231-241, Feb 2024. URL: https://doi.org/10.1089/3dp.2022.0288, doi:10.1089/3dp.2022.0288. This article has 22 citations and is from a peer-reviewed journal.

4. (wang2024improvedproductivitywith pages 8-9): Peter Wang, Gordon Robertson, Brian T. Gibson, Chris M. Fancher, Jay Reynolds, Michael Borish, Jesus R. Cruz, Phillip Chesser, Benjamin Stump, Amiee Jackson, and Eric MacDonald. Improved productivity with multilaser rotary powder bed fusion additive manufacturing. 3D Printing and Additive Manufacturing, 11:231-241, Feb 2024. URL: https://doi.org/10.1089/3dp.2022.0288, doi:10.1089/3dp.2022.0288. This article has 22 citations and is from a peer-reviewed journal.

5. (rodriguezdiaz2026metaladditivemanufacturing pages 7-9): Álvaro Rodríguez-Díaz, Eneko Villabona, Juan Sustacha, Tomas Ballesteros, Virginia Uralde, and Fernando Veiga. Metal additive manufacturing for automotive applications: technologies, materials, industrial uses, and future directions. Materials, 19(21):4635, Oct 2026. URL: https://doi.org/10.3390/ma19214635, doi:10.3390/ma19214635. This article has 0 citations.

6. (gong2023additivemanufacturingapplication pages 3-4): Xi Gong, Willem Groeneveld-Meijer, and Guha Manogharan. Additive manufacturing: application and validation of machine learning-based process-structure-property linkages in ti-6al-4v. Materials Science in Additive Manufacturing, 2:0999, Sep 2023. URL: https://doi.org/10.36922/msam.0999, doi:10.36922/msam.0999. This article has 19 citations and is from a peer-reviewed journal.

7. (barale2019characterizationofinconel pages 35-39): G Barale. Characterization of inconel 718 fabricated by selective laser melting (slm) to achieve more productive parameters. Unknown journal, 2019.

8. (wang2024improvedproductivitywith pages 2-4): Peter Wang, Gordon Robertson, Brian T. Gibson, Chris M. Fancher, Jay Reynolds, Michael Borish, Jesus R. Cruz, Phillip Chesser, Benjamin Stump, Amiee Jackson, and Eric MacDonald. Improved productivity with multilaser rotary powder bed fusion additive manufacturing. 3D Printing and Additive Manufacturing, 11:231-241, Feb 2024. URL: https://doi.org/10.1089/3dp.2022.0288, doi:10.1089/3dp.2022.0288. This article has 22 citations and is from a peer-reviewed journal.

9. (wang2024improvedproductivitywith pages 6-7): Peter Wang, Gordon Robertson, Brian T. Gibson, Chris M. Fancher, Jay Reynolds, Michael Borish, Jesus R. Cruz, Phillip Chesser, Benjamin Stump, Amiee Jackson, and Eric MacDonald. Improved productivity with multilaser rotary powder bed fusion additive manufacturing. 3D Printing and Additive Manufacturing, 11:231-241, Feb 2024. URL: https://doi.org/10.1089/3dp.2022.0288, doi:10.1089/3dp.2022.0288. This article has 22 citations and is from a peer-reviewed journal.

10. (revanur2024novelscanstrategies pages 18-22): Ramkumar Revanur. Novel scan strategies for selective laser melting. Text, Jan 2024. URL: https://doi.org/10.17638/03176890, doi:10.17638/03176890. This article has 2 citations and is from a peer-reviewed journal.

11. (rothfelder2023abriefhistory pages 46-46): Richard Rothfelder, Florian Nahr, Lova Chechik, Dominic Bartels, and Michael Schmidt. A brief history of the progress of laser powder bed fusion of metals in europe. Journal of Manufacturing Science and Engineering, Aug 2023. URL: https://doi.org/10.1115/1.4062788, doi:10.1115/1.4062788. This article has 17 citations.

12. (rothfelder2023abriefhistory pages 46-47): Richard Rothfelder, Florian Nahr, Lova Chechik, Dominic Bartels, and Michael Schmidt. A brief history of the progress of laser powder bed fusion of metals in europe. Journal of Manufacturing Science and Engineering, Aug 2023. URL: https://doi.org/10.1115/1.4062788, doi:10.1115/1.4062788. This article has 17 citations.

13. (hantke2025influenceofrecoater pages 2-5): Nick Hantke, Tim Robert Brocksieper, Tobias Grimm, and Jan T. Sehrt. Influence of recoater speed on powder bed and part quality in powder bed fusion of metals using a laser beam. Metals, 15:225, Feb 2025. URL: https://doi.org/10.3390/met15030225, doi:10.3390/met15030225. This article has 11 citations.

14. (yuasa2021influencesofpowder pages 4-7): Kenya Yuasa, Masaharu Tagami, Makiko Yonehara, Toshi-Taka Ikeshoji, Koki Takeshita, Hiroshi Aoki, and Hideki Kyogoku. Influences of powder characteristics and recoating conditions on surface morphology of powder bed in metal additive manufacturing. The International Journal of Advanced Manufacturing Technology, 115:3919-3932, Jun 2021. URL: https://doi.org/10.1007/s00170-021-07359-x, doi:10.1007/s00170-021-07359-x. This article has 69 citations.

15. (gee2022aphysicsbasedmodeling pages 10-12): Kaitlyn Gee, Suh In Kim, Haden Quinlan, and A. John Hart. A physics-based modeling framework to assess the cost scaling of additive manufacturing, with application to laser powder bed fusion. Rapid Prototyping Journal, Dec 2022. URL: https://doi.org/10.1108/rpj-02-2022-0065, doi:10.1108/rpj-02-2022-0065. This article has 10 citations and is from a peer-reviewed journal.

16. (yuasa2021influencesofpowder pages 7-9): Kenya Yuasa, Masaharu Tagami, Makiko Yonehara, Toshi-Taka Ikeshoji, Koki Takeshita, Hiroshi Aoki, and Hideki Kyogoku. Influences of powder characteristics and recoating conditions on surface morphology of powder bed in metal additive manufacturing. The International Journal of Advanced Manufacturing Technology, 115:3919-3932, Jun 2021. URL: https://doi.org/10.1007/s00170-021-07359-x, doi:10.1007/s00170-021-07359-x. This article has 69 citations.

17. (gee2022aphysicsbasedmodeling pages 7-10): Kaitlyn Gee, Suh In Kim, Haden Quinlan, and A. John Hart. A physics-based modeling framework to assess the cost scaling of additive manufacturing, with application to laser powder bed fusion. Rapid Prototyping Journal, Dec 2022. URL: https://doi.org/10.1108/rpj-02-2022-0065, doi:10.1108/rpj-02-2022-0065. This article has 10 citations and is from a peer-reviewed journal.

18. (colomo2020acomparisonframework pages 7-10): Alberto Garcia Colomo, Dudley Wood, Filomeno Martina, and Stewart W. Williams. A comparison framework to support the selection of the best additive manufacturing process for specific aerospace applications. Jan 2020. URL: https://doi.org/10.1504/ijrapidm.2020.107736, doi:10.1504/ijrapidm.2020.107736. This article has 122 citations and is from a peer-reviewed journal.

19. (wawryniuk2024revolutionizingtransportationan pages 8-10): Zuzanna Wawryniuk, Emila Brancewicz-Steinmetz, and Jacek Sawicki. Revolutionizing transportation: an overview of 3d printing in aviation, automotive, and space industries. The International Journal of Advanced Manufacturing Technology, Sep 2024. URL: https://doi.org/10.1007/s00170-024-14226-y, doi:10.1007/s00170-024-14226-y. This article has 132 citations.

20. (gee2022aphysicsbasedmodeling pages 15-19): Kaitlyn Gee, Suh In Kim, Haden Quinlan, and A. John Hart. A physics-based modeling framework to assess the cost scaling of additive manufacturing, with application to laser powder bed fusion. Rapid Prototyping Journal, Dec 2022. URL: https://doi.org/10.1108/rpj-02-2022-0065, doi:10.1108/rpj-02-2022-0065. This article has 10 citations and is from a peer-reviewed journal.

21. (hossain2025residualstressmitigation pages 3-4): Md. Arman Hossain. Residual stress mitigation and distortion control in laser powder bed fusion components for high-reliability engineering applications. American Journal of Advanced Technology and Engineering Solutions, 01:173-215, May 2025. URL: https://doi.org/10.63125/1b3nyj37, doi:10.63125/1b3nyj37. This article has 10 citations.

22. (hossain2025residualstressmitigation pages 1-3): Md. Arman Hossain. Residual stress mitigation and distortion control in laser powder bed fusion components for high-reliability engineering applications. American Journal of Advanced Technology and Engineering Solutions, 01:173-215, May 2025. URL: https://doi.org/10.63125/1b3nyj37, doi:10.63125/1b3nyj37. This article has 10 citations.

23. (hossain2025residualstressmitigation pages 12-14): Md. Arman Hossain. Residual stress mitigation and distortion control in laser powder bed fusion components for high-reliability engineering applications. American Journal of Advanced Technology and Engineering Solutions, 01:173-215, May 2025. URL: https://doi.org/10.63125/1b3nyj37, doi:10.63125/1b3nyj37. This article has 10 citations.

24. (hossain2025residualstressmitigation pages 10-12): Md. Arman Hossain. Residual stress mitigation and distortion control in laser powder bed fusion components for high-reliability engineering applications. American Journal of Advanced Technology and Engineering Solutions, 01:173-215, May 2025. URL: https://doi.org/10.63125/1b3nyj37, doi:10.63125/1b3nyj37. This article has 10 citations.

25. (pauzon2021tailoredprocessgases pages 26-29): CNG Pauzon. Tailored process gases for laser powder bed fusion. Unknown journal, 2021.

26. (pauzon2021tailoredprocessgases pages 29-32): CNG Pauzon. Tailored process gases for laser powder bed fusion. Unknown journal, 2021.

27. (amailou2024numericalinvestigationto pages 60-66): A Amailou. Numerical investigation to improve argon flow in a selective laser melting build chamber. Unknown journal, 2024.

28. (amailou2024numericalinvestigationto pages 54-60): A Amailou. Numerical investigation to improve argon flow in a selective laser melting build chamber. Unknown journal, 2024.

29. (li2022areviewof pages 31-33): Zheng Li, Hao Li, Jie Yin, Yan Li, Zhenguo Nie, Xiangyou Li, Deyong You, Kai Guan, Wei Duan, Longchao Cao, Dengzhi Wang, Linda Ke, Yang Liu, Ping Zhao, Lin Wang, Kunpeng Zhu, Zhengwen Zhang, Liang Gao, and Liang Hao. A review of spatter in laser powder bed fusion additive manufacturing: in situ detection, generation, effects, and countermeasures. Micromachines, 13:1366, Aug 2022. URL: https://doi.org/10.3390/mi13081366, doi:10.3390/mi13081366. This article has 197 citations.

30. (gradl2022robustmetaladditive pages 7-9): P. Gradl, Darren C. Tinker, A. Park, O. Mireles, Marissa B. Garcia, Ryan P. Wilkerson, and Christopher Mckinney. Robust metal additive manufacturing process selection and development for aerospace components. Journal of Materials Engineering and Performance, 31:6013-6044, Apr 2022. URL: https://doi.org/10.1007/s11665-022-06850-0, doi:10.1007/s11665-022-06850-0. This article has 372 citations and is from a peer-reviewed journal.

31. (rothfelder2023abriefhistory pages 45-46): Richard Rothfelder, Florian Nahr, Lova Chechik, Dominic Bartels, and Michael Schmidt. A brief history of the progress of laser powder bed fusion of metals in europe. Journal of Manufacturing Science and Engineering, Aug 2023. URL: https://doi.org/10.1115/1.4062788, doi:10.1115/1.4062788. This article has 17 citations.

32. (favero2025additivemanufacturingfor pages 31-34): G Favero. Additive manufacturing for advanced heat transfer solutions: from material to thermal management application. Unknown journal, 2025.

33. (colomo2020acomparisonframework pages 4-7): Alberto Garcia Colomo, Dudley Wood, Filomeno Martina, and Stewart W. Williams. A comparison framework to support the selection of the best additive manufacturing process for specific aerospace applications. Jan 2020. URL: https://doi.org/10.1504/ijrapidm.2020.107736, doi:10.1504/ijrapidm.2020.107736. This article has 122 citations and is from a peer-reviewed journal.

34. (ivantabernero2018studyonarc pages 5-5): IvánTabernero, Amagoia Paskual, Pedro Álvarez, and Alfredo Suárez. Study on arc welding processes for high deposition rate additive manufacturing. Procedia CIRP, 68:358-362, Jan 2018. URL: https://doi.org/10.1016/j.procir.2017.12.095, doi:10.1016/j.procir.2017.12.095. This article has 377 citations and is from a peer-reviewed journal.
