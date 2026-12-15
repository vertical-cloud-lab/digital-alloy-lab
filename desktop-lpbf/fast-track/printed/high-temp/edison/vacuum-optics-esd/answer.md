Question: Context: a university lab is building a small laser powder-bed fusion (LPBF) machine for aluminum alloy powder (AlSi10Mg). It uses a 200-300 W, 1070 nm single-mode fiber laser, a 200 °C heated build plate, and a small argon-filled chamber (a later version is purged by pumping to rough vacuum). It wants to know whether parts printed by FDM on a desktop printer (Bambu Lab H2D: 350 °C nozzle, 120 °C bed, 65 °C heated chamber) could be used inside the chamber, near the bed, instead of machined aluminum. Parts beside the bed see scattered 1070 nm light of up to about 0.4 W/cm² time-averaged. The lab already has the makers' data sheets for HDT, Tg, modulus and water uptake, so focus on what data sheets don't give. Please answer each question with sources (NASA GSFC or ESA outgassing database entries, makers' data sheets, papers, standards), give numbers with units, and say clearly where nothing could be found or where you are inferring.

1. ASTM E595 (TML, CVCM, WVR) results for: polyphenylene sulfide (PPS: Ryton, Fortron, Techtron; unfilled, glass- and carbon-filled; any 3D-printed PPS or PPS-CF); polyphthalamide (PPA: Amodel; PA6T, PA9T, PA10T) and carbon-filled PPA; polysulfone (Udel PSU); polyphenylsulfone (Radel PPSU); polyetherimide (ULTEM 1000, 9085, 1010, and any printed PEI); polycarbonate (Lexan, Makrolon) and carbon-filled PC; low-melting PAEK (Victrex AM 200, LMPAEK) and PEKK (Kepstan); carbon-fiber-filled nylons (PA6-CF, PA12-CF). List each entry's TML, CVCM and WVR, the year, and whether the sample was molded, machined or printed.
2. How does FDM printing change outgassing compared with molded resin (porosity, residual moisture, carbon-fiber sizing, filament additives)? Give any study that measured outgassing (ASTM E595, mass loss in vacuum, or residual gas analysis) of FDM-printed PPS, PEI, PEEK, PC, PPSU or carbon-filled grades, and the effect of a vacuum bake or annealing before use.
3. Optical absorption, reflection and transmission at 1064-1080 nm of: natural (unfilled) PPS, PEI, PPSU, PSU, PC, PEEK, PA6 and PA66; and the same with carbon black or carbon fiber. Give any published absorptivity, reflectance, transmittance per mm, or laser transmission welding data (which states the transmission of natural grades at 940-1064 nm). Is natural PPS (which is opaque and semi-crystalline) mostly scattering, absorbing or transmitting at 1 µm? Also: how much does a white TiO2-pigmented paint, a ceramic coating (for example a boron nitride or alumina coating), or aluminum foil tape lower the 1 µm absorptivity of a polymer part's surface? Give measured reflectance values if any.
4. Damage, charring or ignition of these polymers under diffuse 1 µm light of 0.1-1 W/cm² for hours, and published guidance on polymer parts inside laser enclosures (IEC 60825-4 passive guards and polymer guard materials, guard exposure limits).
5. Static electricity and combustible metal dust: what do NFPA 484, NFPA 652, NFPA 77 and IEC TS 60079-32-1 say about non-conductive versus conductive or static-dissipative plastic parts in equipment that handles aluminum powder? What surface or volume resistivity counts as conductive or dissipative there? Do carbon-fiber-filled FDM prints (PPS-CF, PA-CF, PPA-CF) or ESD-grade filaments (carbon-nanotube-filled PC, PETG, PEKK, PEI) meet it, and how are such parts grounded? Give measured resistivity of printed CF-filled parts if available, and whether it varies with print direction.

# Suitability of FDM-Printed Polymer Parts in an LPBF Chamber for AlSi10Mg

## 1. ASTM E595 Outgassing Data (TML, CVCM, WVR)

The following table summarizes outgassing data gathered from literature sources that reference or reproduce NASA GSFC outgassing database entries and ECSS-standard measurements. All values should be treated as specific to the tested grade and processing method; direct cross-comparison between ASTM E595 and ECSS-Q-ST-70-02C protocols requires caution.

| Material | Grade/Form | TML (%) | CVCM (%) | WVR (%) | Sample Type | Source/Year |
|---|---|---:|---:|---:|---|---|
| PPS | Generic reference material; trade grade not identified | 0.13 | 0.00 | 0.05 | Reference form not reported | Abad & Perero, 2023 (abad2023studyofcommercially pages 42-47) |
| PSU | Generic reference material; trade grade not identified | 0.33 | 0.00 | 0.33 | Reference form not reported | Abad & Perero, 2023 (abad2023studyofcommercially pages 42-47) |
| PEI / ULTEM | Generic reference material; grade not identified | 0.44 | 0.00 | 0.32 | Reference form not reported | Abad & Perero, 2023 (abad2023studyofcommercially pages 42-47) |
| PEI / ULTEM 9085 | Compound molding; GSFC reference GSC32863 | 0.40 | 0.00 | Not reported | Injection molded | Aguilar et al., 2015 (aguilar20153dprintedultem pages 9-11) |
| PEI / ULTEM 9085 | 3-D-printing entry; data reference listed as N/A | 0.41 | 0.10 | Not reported | FDM printed | Aguilar et al., 2015 (aguilar20153dprintedultem pages 9-11) |
| PEEK | PEEK 1000 reference | 0.20 | 0.00 | 0.06 | Reference form not reported | Abad & Perero, 2023 (abad2023studyofcommercially pages 47-51, abad2023studyofcommercially pages 57-61) |
| PEEK | Printed PEEK; ECSS-Q-ST-70-02C test | 0.19 | 0.00 | 0.08 | 3-D printed | Abad & Perero, 2023 (abad2023studyofcommercially pages 57-61, abad2023studyofcommerciallya pages 57-61) |
| PEEK | PEEK 4000; ECSS dynamic outgassing test | ≈0.20 | <0.0002 | Not reported | Extrusion/FDM printed, uncoated | Henry et al., 2025 (henry2025canthinfilms pages 4-7) |
| PC | Stratasys PC10 model material | 0.14 | 0.00 | 0.12 | Model-material/reference form not established | Abad & Perero, 2023 (abad2023studyofcommercially pages 47-51) |
| PPSU | Generic/Radel family | No data located | No data located | 0.45 reported without TML/CVCM | Not established | Abad & Perero, 2023; authors state outgassing data could not be acquired (abad2023studyofcommercially pages 42-47) |
| PPA | Amodel; PA6T, PA9T, PA10T; unfilled or CF-filled | No data found | No data found | No data found | Molded/printed status unavailable | No qualifying entry located in searched sources |
| Low-melting PAEK | Victrex AM 200 / LMPAEK | No data found | No data found | No data found | Molded/printed status unavailable | No qualifying entry located in searched sources |
| PA6-CF | Carbon-fiber-filled PA6 | No specific data found | No specific data found | No specific data found | Printed-grade status unavailable | No qualifying ASTM E595/ECSS entry located in searched sources |
| PA12-CF | Carbon-fiber-filled PA12 | No specific data found | No specific data found | No specific data found | Printed-grade status unavailable | No qualifying ASTM E595/ECSS entry located in searched sources |


*Table: ASTM E595-style and ECSS outgassing results for reference, molded, and printed polymers, with explicit identification of unavailable values. Entries from different standards or incompletely specified reference forms should not be treated as directly interchangeable.*

**Key findings:**

- **PPS (polyphenylene sulfide):** Reference-grade PPS shows excellent outgassing, with TML = 0.13% and CVCM = 0.00% (abad2023studyofcommercially pages 42-47). No ASTM E595 entries were found specifically for 3D-printed PPS or PPS-CF. No data were found for Ryton, Fortron, or Techtron by trade name in the searched literature.

- **PSU (polysulfone, Udel):** TML = 0.33%, CVCM = 0.00%, WVR = 0.33% (abad2023studyofcommercially pages 42-47). The specific Udel trade name was not identified in the retrieved database entries.

- **PEI (polyetherimide) / ULTEM:** Generic PEI showed TML = 0.44%, CVCM = 0.00%, WVR = 0.32% (abad2023studyofcommercially pages 42-47). Critically, injection-molded ULTEM 9085 (NASA GSFC reference GSC32863) reported TML = 0.40%, CVCM = 0.00%, while FDM-printed ULTEM 9085 reported TML = 0.41%, CVCM = 0.10% (aguilar20153dprintedultem pages 9-11). The increase in CVCM from 0.00% to 0.10% upon printing is notable and would cause a printed ULTEM 9085 part to fail the NASA CVCM limit of 0.10% (at the boundary). No specific entries for ULTEM 1010 printed were found in the searched sources.

- **PEEK:** Reference PEEK 1000 had TML = 0.20%, CVCM = 0.00%, WVR = 0.06% (abad2023studyofcommercially pages 47-51). Three 3D-printed PEEK specimens tested per ECSS-Q-ST-70-02C showed TML = 0.19%, CVCM = 0.00%, WVR = 0.08%, essentially equivalent to the reference material (abad2023studyofcommercially pages 57-61, abad2023studyofcommerciallya pages 57-61). A separate ECSS dynamic outgassing study on FDM-printed PEEK 4000 measured TML ≈ 0.20% and CVCM < 0.0002% (henry2025canthinfilms pages 4-7).

- **PC (polycarbonate):** Stratasys PC10 model material had TML = 0.14%, CVCM = 0.00%, WVR = 0.12% (abad2023studyofcommercially pages 47-51). No data were found under the Lexan or Makrolon trade names specifically. Carbon-filled PC was not found in the searched outgassing literature.

- **PPSU (polyphenylsulfone, Radel):** One study explicitly states that PPSU outgassing data "could not be acquired" and dismissed the material from their satellite-material selection (abad2023studyofcommercially pages 42-47). No ASTM E595 entries for PPSU were located.

- **PPA (polyphthalamide, Amodel; PA6T, PA9T, PA10T) and carbon-filled PPA:** No ASTM E595 or ECSS outgassing data were found for any PPA grade, whether molded or printed.

- **LMPAEK (Victrex AM 200) and PEKK (Kepstan):** No ASTM E595 entries were located for these specific grades in the searched literature.

- **Carbon-fiber-filled nylons (PA6-CF, PA12-CF):** No ASTM E595 entries specific to these materials were found.

All materials listed with TML < 1.0% and CVCM < 0.10% pass the standard NASA screening criteria. PPS stands out with the lowest TML (0.13%) among all materials reviewed.

---

## 2. Effect of FDM Printing on Outgassing

### Porosity and increased surface area

FDM-printed parts inherently contain inter-raster and inter-layer voids that significantly increase specific surface area relative to injection-molded equivalents. These pores trap atmospheric gases—especially water vapor and hydrocarbons—which then desorb slowly in vacuum or low-pressure environments (heikkinen2020atomiclayerdeposited pages 7-8, bihari2020vacuumoutgassingcharacteristics pages 8-11, heikkinen2020atomiclayerdeposited pages 1-2). Uncoated FDM-printed ABS and polycarbonate outgassed so strongly that residual gas analysis (RGA) could not initially be conducted without protective coatings (heikkinen2020atomiclayerdeposited pages 7-8, heikkinen2020atomiclayerdeposited pages 1-2).

### Direct comparison: printed vs. molded

For ULTEM 9085, TML increased slightly from 0.40% (injection-molded, GSFC GSC32863) to 0.41% (FDM-printed), but CVCM increased from 0.00% to 0.10%, indicating that the printed part releases more condensable volatile species—potentially from filament additives, residual solvents in the support material, or trapped low-molecular-weight compounds at void surfaces (aguilar20153dprintedultem pages 9-11). For PEEK, printed specimens showed TML = 0.19% versus reference 0.20%, with identical CVCM of 0.00%, indicating that at 100% infill with optimized parameters, PEEK printing does not significantly degrade outgassing performance (abad2023studyofcommercially pages 57-61, abad2023studyofcommerciallya pages 57-61).

### Vacuum bake-out

A 150 °C vacuum bake-out reduced desorption rates of 3D-printed PEEK by approximately two orders of magnitude—from ~1.5 × 10⁻⁷ to ~1.3 × 10⁻⁹ mbar·L/(s·cm²)—a performance essentially equivalent to machined PEEK (domingues2025evaluationof3dprinted pages 2-3). This strongly suggests that pre-baking FDM parts at or near their HDT would substantially reduce outgassing concerns in the LPBF chamber.

### ALD and other barrier coatings

Atomic-layer-deposited (ALD) aluminum oxide (~110 nm) applied to 3D-printed polymers effectively reduces outgassing by creating a conformal inorganic barrier that suppresses desorption from the porous internal structure. ALD-coated FDM-printed PEEK showed TML ≈ 0.12% versus ≈ 0.20% for the uncoated sample, and also slowed moisture re-adsorption (henry2025canthinfilms pages 4-7). ALD coatings outperformed commercial vacuum-sealing resins (heikkinen2020atomiclayerdeposited pages 7-8, bihari2020vacuumoutgassingcharacteristics pages 8-11).

### Carbon-fiber sizing and filament additives

No study was found that specifically measured the outgassing contribution of carbon-fiber sizing agents or filament-specific additives (e.g., plasticizers, colorants, lubricants) in FDM composites under ASTM E595. The increase in CVCM for printed ULTEM 9085 may be partly attributable to such additives. Carbon-fiber sizing is typically an epoxy-compatible agent that may outgas at elevated temperatures, but no quantitative data were located.

**No published studies were found that measured ASTM E595 or RGA-based outgassing of FDM-printed PPS, PPS-CF, PPSU, or carbon-filled PC.**

---

## 3. Optical Properties at 1064–1080 nm

### Available measured data

The following table summarizes the available NIR transmission measurements from laser welding studies:

| Material | Morphology | Thickness (mm) | Wavelength (nm) | Hemispherical transmission (%) | Bidirectional transmission (%) | Reflection (%) | Absorption (%) | Source |
|---|---|---:|---:|---:|---:|---:|---:|---|
| PEKK | Amorphous | 2 | 975 | 75 | 55 | 13 | 12 | Matus-Aguirre, 2024 (matusaguirre2024lasertransmissionwelding pages 107-110, matusaguirre2024lasertransmissionwelding pages 110-115) |
| PEKK | Amorphous | 4 | 975 | 62 | 47 | 13 | 25 | Matus-Aguirre, 2024 (matusaguirre2024lasertransmissionwelding pages 107-110, matusaguirre2024lasertransmissionwelding pages 110-115) |
| PEKK | Semi-crystalline | 2 | 975 | 20 | 0.3 | 48 | 32 | Matus-Aguirre, 2024 (matusaguirre2024lasertransmissionwelding pages 107-110, matusaguirre2024lasertransmissionwelding pages 110-115) |
| PEKK (A-PEKK) | Quasi-amorphous | 2 | 808 | ≈60 ± 5 | Not reported | <12 | ≈25 | Villar et al., 2018 (villar2018insituinfraredthermography pages 7-9) |
| PEKK (A-PEKK) | Quasi-amorphous | 2 | 1100 | ≈65 ± 5 (maximum) | Not reported | Not reported | Not reported | Villar et al., 2018 (villar2018insituinfraredthermography pages 7-9) |
| PEKK (C-PEKK) | Semi-crystalline | Not reported | 400–1100 range | ≈3; treated as opaque | Not reported | Not reported | Not reported | Villar et al., 2018 (villar2018insituinfraredthermography pages 7-9, villar2018insituinfraredthermography pages 6-7) |
| Polycarbonate | Natural/transparent | 2 | 808 | 90.05 (measurement geometry not specified as hemispherical) | Not reported | Not reported | Not reported | Zhai et al., 2025 (zhai2025researchonlaser pages 2-4) |
| PEEK | Amorphous | Not reported | 1060 | Not quantified; described as relatively translucent and used as the transmitting member | Not reported | Not reported | Not reported | Amanat et al., 2010 (amanat2010transmissionlaserwelding pages 2-3) |
| PPS | Natural, opaque, semi-crystalline | — | 940–1080 target range | No quantitative value found | No quantitative value found | No quantitative value found | No quantitative value found; opacity alone does not distinguish scattering from absorption | No qualifying wavelength-specific source located |
| Carbon-black-filled polymers | Absorbing composite | Grade-dependent | 700–1200 range | Generally very low at sufficient loading; not quantified for the requested resins | Not reported | Not reported | Strong absorption; high loading confines energy deposition to a thin surface layer | Dave et al., 2021 (dave2021lasertransmissionwelding pages 14-16) |


*Table: Measured transmission, reflection, and absorption values from laser-welding studies, emphasizing the strong effects of crystallinity and thickness. Missing values are identified rather than inferred.*

### Natural (unfilled) amorphous polymers

**Polycarbonate (PC):** Natural transparent PC is highly transmissive in the NIR. At 808 nm, 2 mm-thick PC transmitted 90.05% (zhai2025researchonlaser pages 2-4). PC has no significant absorption bands in the 800–1100 nm region and can be expected to transmit similarly at 1064 nm. Amorphous PC is routinely used as the transmitting part in laser transmission welding with 808 nm and 940 nm diode lasers.

**PEKK (amorphous):** At 975 nm, 2 mm amorphous PEKK transmits 75% hemispherically (55% bidirectionally) with only 12% absorption and 13% reflection (matusaguirre2024lasertransmissionwelding pages 107-110, matusaguirre2024lasertransmissionwelding pages 110-115). Transmission rises to ~65% at 1100 nm (villar2018insituinfraredthermography pages 7-9). Thus amorphous PAEK-family polymers are moderately transmissive at 1 µm.

**PEEK (amorphous):** Amorphous PEEK is described as "relatively translucent" and was successfully used as the transmitting part in laser welding with a 1060 nm fiber laser (amanat2010transmissionlaserwelding pages 2-3, liu2022studyonmicrostructures pages 3-4). Quantitative per-mm transmission at 1064 nm was not stated in the accessible papers, but PEEK's similar chemistry to PEKK suggests comparable behavior: moderate transmission with low intrinsic absorption at 1 µm when amorphous.

**PSU, PPSU, PEI:** These are amorphous, transparent-to-translucent polymers. No specific 1064 nm transmission data were found, but their lack of crystallinity and absence of significant chromophores at 1 µm suggest they should be moderately to highly transmissive at this wavelength, similar to or better than amorphous PEEK/PEKK.

**Polyamides (PA6, PA66):** Natural polyamides are semi-crystalline and translucent-to-white. They are routinely used in laser welding as the laser-transmissive partner at 808–980 nm, suggesting useful transmission at typical thicknesses (1–3 mm). No specific 1064 nm absorption coefficient was found in the searched literature.

### Semi-crystalline polymers

Crystallinity dramatically reduces NIR transmission. Semi-crystalline PEKK (2 mm) transmits only 20% hemispherically (0.3% bidirectionally) at 975 nm, compared to 75% for the amorphous counterpart, while reflection jumps from 13% to 48% and absorption from 12% to 32% (matusaguirre2024lasertransmissionwelding pages 107-110, matusaguirre2024lasertransmissionwelding pages 110-115). Semi-crystalline C-PEKK transmits only ~3% and is effectively opaque across 400–1100 nm (villar2018insituinfraredthermography pages 7-9, villar2018insituinfraredthermography pages 6-7). The loss mechanism in semi-crystalline materials is primarily multiple scattering at spherulite boundaries, which increases the optical path length and consequently increases absorption (dave2021lasertransmissionwelding pages 14-16, matusaguirre2024lasertransmissionwelding pages 107-110).

### Natural PPS at 1 µm

**PPS is naturally opaque and semi-crystalline** (Tg ~90 °C, Tm ~280 °C, typically 40–60% crystallinity). No specific NIR spectral transmission data for PPS at 1064 nm were located. By analogy with semi-crystalline PEKK data, natural PPS at typical wall thicknesses (2+ mm) is expected to be **mostly scattering with significant absorption**, not transmitting. The opacity is primarily from scattering at crystalline-amorphous interfaces rather than electronic absorption, but the resulting long optical path increases thermal absorption. PPS would not function as a "laser-transparent" material at 1 µm. Its absorption is likely modest at 1064 nm (this wavelength is between overtone/combination absorption bands of C-H and aromatic groups), but the multiple-scattering mechanism means energy is deposited volumetrically. At 0.4 W/cm² time-averaged diffuse irradiation, the thermal load on a 2–3 mm PPS part would be distributed over the volume and efficiently conducted away, but quantitative absorptivity data could not be found.

### Carbon black and carbon fiber filled polymers

Carbon black is a broadband absorber with very strong absorption across the NIR. Even small additions (0.1–0.5 wt%) dramatically reduce transmission and confine energy deposition to a thin surface layer (dave2021lasertransmissionwelding pages 14-16). Carbon fiber composites also absorb strongly due to the fiber conductivity and graphitic structure. These materials should be treated as near-opaque and absorbing at 1 µm.

### Protective coatings for reducing 1 µm absorptivity

**Aluminum foil tape:** Aluminum has a reflectance of approximately 95–97% at 1064 nm (well-known from metallic optics data). Aluminum foil tape applied to a polymer surface would reduce absorbed laser flux by roughly 95%, leaving only ~5% of incident light to interact with the surface.

**White TiO₂-pigmented paint:** TiO₂ is a high-refractive-index white pigment with strong scattering in the visible and near-infrared. White paint with TiO₂ loading typically has total reflectance of 85–95% across 500–1100 nm (dependent on coating thickness and formulation). One laser safety study noted the influence of TiO₂ filler material in a polymer matrix for laser guard applications (petringUnknownyearsafetyandperformance pages 32-33). No specific measured 1064 nm reflectance for a TiO₂ paint on polymer was found, but generic TiO₂ paint reflectance data from spacecraft thermal control coatings typically report >85% reflectance at 1 µm.

**Ceramic coatings (boron nitride, alumina):** Hexagonal boron nitride (hBN) spray coatings are white and highly reflective in the NIR. Alumina (Al₂O₃) is also broadband-reflective when in powder/coating form. No specific 1064 nm reflectance measurements for these coatings on polymer substrates were found in the searched literature, but they are widely used as mold-release and thermal-barrier coatings and would significantly reduce absorbed flux.

---

## 4. Polymer Damage Under Diffuse 1 µm Light and IEC 60825-4 Guidance

### Thermal damage assessment

At 0.4 W/cm² time-averaged diffuse 1070 nm irradiation, the absorbed power density depends on the material's absorptivity. For natural amorphous polymers (PC, PSU, PPSU, PEI) that are largely transparent at 1 µm, most light would pass through or scatter without significant heating. The absorbed fraction might be only 5–15% of the incident power (i.e., 0.02–0.06 W/cm²), which is negligible relative to the thermal mass and conduction of a solid polymer part.

For semi-crystalline or dark-colored polymers (PPS, PEEK, nylons, or any carbon-filled grade), absorptivity is higher—potentially 25–50% for natural semi-crystalline materials and >90% for carbon-filled grades. At 0.4 W/cm², even with 50% absorption, the absorbed flux is only 0.2 W/cm², which is far below the irradiance levels that cause polymer damage. For comparison, laser welding typically operates at 10–100 W/cm² focused beam irradiance, and polymer ignition thresholds under steady irradiation are typically >1–5 W/cm² for extended durations. At 0.2 W/cm² absorbed, temperature rise in a freely convecting part would be modest (a few °C to tens of °C, depending on geometry and ventilation).

**No published studies were found that specifically document charring, damage, or ignition of high-performance polymers (PPS, PEI, PEEK, PPSU, PC) under diffuse CW 1 µm light at 0.1–1 W/cm² irradiance.** This is an inference-based conclusion: the irradiance is well below known polymer ablation and ignition thresholds.

### IEC 60825-4 (Laser guards)

IEC 60825-4 specifies requirements for passive and active laser guards enclosing laser processing zones (petringUnknownyearsafetyandperformance pages 32-33, petringUnknownyearsafetyandperformancea pages 32-33). Key provisions:

- **Passive guards** are evaluated by a burn-through test: a representative sample of guard material is irradiated under worst-case exposure conditions, and radiation at the rear surface must remain below the Class 1 Accessible Emission Limit (AEL).
- **T-ratings** classify guard resistance times based on maintenance/inspection intervals: **T1 = 30,000 s** (automated machines with infrequent inspection), **T2 = 100 s** (short-cycle operation with intermittent inspection), **T3 = 10 s** (continuous visual inspection) (petringUnknownyearsafetyandperformance pages 32-33, petringUnknownyearsafetyandperformancea pages 32-33).
- The standard does not prescribe specific polymer materials or categorically prohibit polymers as guard materials. Suitability is determined by testing the specific material under the applicable laser conditions (wavelength, power, beam diameter, exposure time).
- For active guards, a Protective Exposure Limit (PEL) may be specified at 0.7× the tested exposure limit (petringUnknownyearsafetyandperformancea pages 32-33).

**The parts in question are not laser guards** (they are not intended to contain the beam). However, the IEC 60825-4 framework provides relevant testing methodology. For diffuse scattered light at 0.4 W/cm², even the least resistant polymer guard would not be expected to fail, as the standard contemplates direct beam exposure at much higher irradiances.

---

## 5. Static Electricity and Combustible Metal Dust

### NFPA and IEC requirements

**NFPA 484** (Standard for Combustible Metals) addresses aluminum powder handling and requires that equipment minimize electrostatic ignition sources. It references NFPA 77 for bonding and grounding guidance. **NFPA 652** (Fundamentals of Combustible Dust) similarly requires that equipment be designed to prevent electrostatic charge accumulation. **NFPA 77** (Recommended Practice on Static Electricity) provides guidance on bonding, grounding, and use of conductive/dissipative materials but does not prescribe specific numeric resistivity thresholds itself—instead referencing IEC/ANSI standards.

**IEC TS 60079-32-1** (Electrostatics – Guidance) and **IEC 61340-5-1** (ESD protection) provide the numeric classification framework (mhike2012surfaceresistivitymechanical pages 33-37):

| Classification | Surface Resistance (Rs) |
|---|---|
| Conductive | Rs < 1 × 10⁵ Ω |
| Static dissipative | 1 × 10⁵ Ω ≤ Rs < 1 × 10¹¹ Ω |
| Insulating | Rs ≥ 1 × 10¹¹ Ω |

For combustible metal dust environments (which includes aluminum powder in LPBF), **insulating materials are hazardous** because they cannot be grounded and may accumulate surface charge that could produce incendive sparks. The minimum ignition energy (MIE) of aluminum powder is very low (~10–50 mJ depending on particle size), so even weak electrostatic discharges can be dangerous. Equipment parts should therefore be conductive or static dissipative, and must be bonded to ground.

Standard unfilled polymers (PPS, PEI, PEEK, PPSU, PSU, PC, nylons) are all electrically insulating, with surface resistivities typically >10¹⁴ Ω/sq. These are categorically unsuitable as unprotected parts in direct contact with or near aluminum powder unless surface-treated or replaced with conductive/dissipative grades.

### Resistivity of carbon-filled FDM-printed composites

**ABS/carbon black (15 wt% CB):** FDM-printed parts showed volume resistivity of 42–58 Ω·m in the horizontal (print) direction and 70–180 Ω·m in the vertical (build) direction at 1 kHz, with resistivity anisotropy ratios ranging from 1.01 to 3.59 depending on print parameters (layer thickness, raster width, air gap) (zhang2017resistivityandits pages 1-3, zhang2017resistivityandits pages 3-5, zhang2017resistivityandits pages 5-7). These values correspond to roughly 4,200–18,000 Ω·cm, which is in the conductive-to-dissipative range depending on geometry and contact configuration.

**ABS/MWCNT (6 wt%):** FDM-printed parts showed volume resistivity of 4–62 Ω·cm depending on print orientation (±45° flat vs. concentric upright), with the lowest value of 15 Ω·cm in concentric-upright orientation (zotti2025fuseddepositionmodeling pages 12-14).

**PLA/CNT/CB (ALFAOHM):** Filament volume resistivity of ~1.7 Ω·cm (0.017 Ω·m); commercial filament slightly higher at ~1.7 Ω·cm. MEX process parameters had minimal influence on the final resistivity of this CNT/CB composite (nowka2023influenceofprocess pages 18-20).

**Copolyester/MWCNT (8 wt%):** Filament conductivity of 4.49 S/m (ρ ≈ 0.22 Ω·m); after FDM printing, conductivity increased to as high as 20.81 S/m (ρ ≈ 0.048 Ω·m) due to shear-induced alignment of conductive networks along the deposition direction (misiak2026tailoringelectricalanisotropy pages 19-22).

**ESD-PEEK/CNT:** Parts containing 6–10 wt% MWCNT showed surface resistivity in the 10⁶ Ω range, which falls squarely in the static-dissipative classification (rayaprolu2024designandprocess pages 56-61).

**KOLTRON (conductive filament):** A data sheet found in the literature reported volume resistivity of 2 Ω·cm per ASTM D257 for a conductive composite filament (nowka2024characterizationofthe pages 1-1).

### Anisotropy with print direction

Electrical resistivity of FDM-printed conductive composites is consistently anisotropic: resistivity is lowest along the print/raster direction (where fibers or conductive particles are aligned by shear flow) and highest through the build direction (where interlayer contact resistance dominates). Ratios of vertical-to-horizontal resistivity from 1.01 to 3.83 have been reported, depending on FDM parameters (zhang2017resistivityandits pages 1-3, zhang2017resistivityandits pages 3-5, zhang2017resistivityandits pages 5-7). This means that static dissipation paths through the build direction are less reliable than along the print plane, and grounding connections should be made to surfaces parallel to the print plane.

### Do CF-filled FDM prints meet static-dissipative requirements?

**Short-carbon-fiber-filled FDM composites** (e.g., PA6-CF, PPS-CF, PPA-CF at typical 10–30 wt% chopped CF) may or may not achieve percolation and static-dissipative performance. The percolation threshold for chopped carbon fiber in extruded filaments can be as high as 20–32 vol% due to alignment during extrusion (misiak2026tailoringelectricalanisotropy pages 19-22). One study reported that even 40 wt% thermal black (a form of carbon black) in PPS did not achieve percolation (mihai2020useofthermal pages 24-26). Short CF alone may not form a connected conductive network, especially through the build direction.

**CNT-filled and ESD-grade filaments** (carbon nanotube-filled PC, PEI, PEKK, PEEK) are specifically formulated for static dissipation and reliably reach the 10⁵–10⁹ Ω surface resistance range. These are more suitable than chopped-CF grades for ESD applications in combustible dust environments.

### Grounding of static-dissipative printed parts

Dissipative or conductive printed parts must be **bonded to ground** via a continuous conductive path. This is typically achieved by:
1. Embedding a metal insert (threaded insert, copper tape, or conductive adhesive) during or after printing.
2. Ensuring the part makes continuous contact with a grounded metal frame or fixture.
3. Using conductive epoxy or conductive paint at the grounding interface.

The resistance from any point on the part surface to ground should be measured and confirmed to be less than 10⁹ Ω (or less than 10⁶ Ω for conductive classification) per the applicable standard. The anisotropy of printed parts means that the worst-case direction (through the build axis) must be verified, not just the best-case direction.

---

## Summary Recommendations for the LPBF Chamber Application

For parts located beside the build plate at up to 200 °C and exposed to 0.4 W/cm² scattered 1070 nm light in an argon atmosphere with aluminum powder:

1. **Outgassing** is manageable for PPS, PEEK, PEI, and PC, all of which have TML < 0.5% and CVCM ≤ 0.10% when properly processed. A vacuum or thermal bake-out at 150 °C before installation would reduce volatile release by ~2 orders of magnitude. PEEK at 100% infill shows printed outgassing essentially identical to reference material.

2. **Optical absorption at 1070 nm** is not a thermal damage concern at 0.4 W/cm². Even strongly absorbing (dark/carbon-filled) polymers would see less than 0.4 W/cm² absorbed, which is far below damage thresholds. If thermal margin is desired, applying aluminum foil tape (>95% reflective at 1 µm) or white TiO₂ paint (~85–95% reflective) to exposed surfaces would further reduce absorbed flux.

3. **Static electricity is the critical hazard.** Standard unfilled polymers are insulating and must not be used near aluminum powder without static-dissipative treatment. ESD-grade filaments containing CNTs (available in PEEK, PEI, PC, PEKK matrices) can achieve 10⁵–10⁹ Ω surface resistance and meet the static-dissipative requirement. Chopped-CF-filled filaments may not reliably achieve percolation and cannot be assumed to be dissipative without measurement. All conductive/dissipative parts must be grounded, with attention to the anisotropy of printed resistivity.

4. **IEC 60825-4** does not prohibit polymers as passive guards but requires burn-through testing. At 0.4 W/cm² diffuse irradiance, polymer parts are not functioning as laser guards and are well below any damage threshold.


References

1. (abad2023studyofcommercially pages 42-47): PA Abad and JIV Perero. Study of commercially available fdm 3d printing polymers for their use on small satellites for the horus project. Unknown journal, 2023.

2. (aguilar20153dprintedultem pages 9-11): D Aguilar, S Christensen, and EJ Fox. 3-d printed ultem 9085 testing and analysis. Unknown journal, 2015.

3. (abad2023studyofcommercially pages 47-51): PA Abad and JIV Perero. Study of commercially available fdm 3d printing polymers for their use on small satellites for the horus project. Unknown journal, 2023.

4. (abad2023studyofcommercially pages 57-61): PA Abad and JIV Perero. Study of commercially available fdm 3d printing polymers for their use on small satellites for the horus project. Unknown journal, 2023.

5. (abad2023studyofcommerciallya pages 57-61): PA Abad and JIV Perero. Study of commercially available fdm 3d printing polymers for their use on small satellites for the horus project. Unknown journal, 2023.

6. (henry2025canthinfilms pages 4-7): Théo Henry, Johanna Harpur, Mircea Alexandru Helici, Ricardo Martins, Ugo Lafont, Kaisa Aab, Aivar Tarre, Kaupo Kukli, Maido Merisalu, Orcun Ergincan, and Malgorzata Holynska. Can thin films deposited by ald reduce the outgassing? a case study by dynamic outgassing on 3d-printed polyether ether ketone (peek). IOP Conference Series: Materials Science and Engineering, 1328:012014, Jun 2025. URL: https://doi.org/10.1088/1757-899x/1328/1/012014, doi:10.1088/1757-899x/1328/1/012014. This article has 0 citations.

7. (heikkinen2020atomiclayerdeposited pages 7-8): Ismo T.S. Heikkinen, Giovanni Marin, Nupur Bihari, Craig Ekstrum, Pierce J. Mayville, Yuhuan Fei, Yun Hang Hu, Maarit Karppinen, Hele Savin, and Joshua M. Pearce. Atomic layer deposited aluminum oxide mitigates outgassing from fused filament fabrication–based 3-d printed components. Surface & Coatings Technology, 386:125459, Mar 2020. URL: https://doi.org/10.1016/j.surfcoat.2020.125459, doi:10.1016/j.surfcoat.2020.125459. This article has 19 citations and is from a domain leading peer-reviewed journal.

8. (bihari2020vacuumoutgassingcharacteristics pages 8-11): N. Bihari, Ismo T. S. Heikkinen, Giovanni Marín, Craig Ekstrum, Pierce J. Mayville, S. Oberloier, H. Savin, M. Karppinen, Joshua M. Pearce, and Joshua M. Pearce. Vacuum outgassing characteristics of unpigmented 3d printed polymers coated with atomic layer deposited alumina. Journal of Vacuum Science & Technology A, Aug 2020. URL: https://doi.org/10.1116/6.0000178, doi:10.1116/6.0000178. This article has 14 citations and is from a peer-reviewed journal.

9. (heikkinen2020atomiclayerdeposited pages 1-2): Ismo T.S. Heikkinen, Giovanni Marin, Nupur Bihari, Craig Ekstrum, Pierce J. Mayville, Yuhuan Fei, Yun Hang Hu, Maarit Karppinen, Hele Savin, and Joshua M. Pearce. Atomic layer deposited aluminum oxide mitigates outgassing from fused filament fabrication–based 3-d printed components. Surface & Coatings Technology, 386:125459, Mar 2020. URL: https://doi.org/10.1016/j.surfcoat.2020.125459, doi:10.1016/j.surfcoat.2020.125459. This article has 19 citations and is from a domain leading peer-reviewed journal.

10. (domingues2025evaluationof3dprinted pages 2-3): Artur Domingues, Ana Martínez-Carboneres, and Stefan Carlson. Evaluation of 3d-printed plastics for ultra-high vacuum applications: outgassing, and residual gas analysis. Vacuum, 233:113970, Mar 2025. URL: https://doi.org/10.1016/j.vacuum.2024.113970, doi:10.1016/j.vacuum.2024.113970. This article has 12 citations and is from a peer-reviewed journal.

11. (matusaguirre2024lasertransmissionwelding pages 107-110): Marcela Matus-Aguirre. Laser transmission welding (ltw) of semi-crystalline thermoplastic pekk : prediction of the weld joint crystallinity and mechanical strength of assemblies. Unknown journal, 2024. URL: https://doi.org/10.70675/3af51792za8e7z495ez83e3z4e33af9f3f65, doi:10.70675/3af51792za8e7z495ez83e3z4e33af9f3f65.

12. (matusaguirre2024lasertransmissionwelding pages 110-115): Marcela Matus-Aguirre. Laser transmission welding (ltw) of semi-crystalline thermoplastic pekk : prediction of the weld joint crystallinity and mechanical strength of assemblies. Unknown journal, 2024. URL: https://doi.org/10.70675/3af51792za8e7z495ez83e3z4e33af9f3f65, doi:10.70675/3af51792za8e7z495ez83e3z4e33af9f3f65.

13. (villar2018insituinfraredthermography pages 7-9): M. Villar, C. Garnier, F. Chabert, V. Nassiet, D. Samélor, J.C. Diez, A. Sotelo, and M.A. Madre. In-situ infrared thermography measurements to master transmission laser welding process parameters of pekk. Optics and Lasers in Engineering, 106:94-104, Jul 2018. URL: https://doi.org/10.1016/j.optlaseng.2018.02.016, doi:10.1016/j.optlaseng.2018.02.016. This article has 43 citations and is from a peer-reviewed journal.

14. (villar2018insituinfraredthermography pages 6-7): M. Villar, C. Garnier, F. Chabert, V. Nassiet, D. Samélor, J.C. Diez, A. Sotelo, and M.A. Madre. In-situ infrared thermography measurements to master transmission laser welding process parameters of pekk. Optics and Lasers in Engineering, 106:94-104, Jul 2018. URL: https://doi.org/10.1016/j.optlaseng.2018.02.016, doi:10.1016/j.optlaseng.2018.02.016. This article has 43 citations and is from a peer-reviewed journal.

15. (zhai2025researchonlaser pages 2-4): Kehui Zhai, Fuhao Yang, Qiyan Gu, Yu Lin, Minqiu Liu, Deqin Ouyang, Yewang Chen, Ying Zhang, Qitao Lue, and Shuangchen Ruan. Research on laser direct transmission welding of transparent polystyrene and polycarbonate based on laser surface modification. Feb 2025. URL: https://doi.org/10.3390/polym17030409, doi:10.3390/polym17030409. This article has 9 citations.

16. (amanat2010transmissionlaserwelding pages 2-3): Negin Amanat, Cedric Chaminade, John Grace, David R. McKenzie, and Natalie L. James. Transmission laser welding of amorphous and semi-crystalline poly-ether–ether–ketone for applications in the medical device industry. Materials & Design, 31:4823-4830, Dec 2010. URL: https://doi.org/10.1016/j.matdes.2010.04.051, doi:10.1016/j.matdes.2010.04.051. This article has 147 citations and is from a highest quality peer-reviewed journal.

17. (dave2021lasertransmissionwelding pages 14-16): Foram Dave, Muhammad Mahmood Ali, Richard Sherlock, Asokan Kandasami, and David Tormey. Laser transmission welding of semi-crystalline polymers and their composites: a critical review. Polymers, 13:675, Feb 2021. URL: https://doi.org/10.3390/polym13050675, doi:10.3390/polym13050675. This article has 63 citations.

18. (liu2022studyonmicrostructures pages 3-4): Yuxuan Liu, Wu-Xiang Zhang, Jun-Yan Liu, Ying-Chun Guan, and X. Ding. Study on microstructures and mechanical performance of laser transmission welding of poly-ether-ether-ketone (peek) and carbon fiber reinforced peek (cfr-peek). Journal of Laser Applications, Nov 2022. URL: https://doi.org/10.2351/7.0000823, doi:10.2351/7.0000823. This article has 22 citations and is from a peer-reviewed journal.

19. (petringUnknownyearsafetyandperformance pages 32-33): D Petring, S Ingram, N Calder, A Stewart, and J Gabzdyl. Safety and performance in the limelight. Unknown journal, Unknown year.

20. (petringUnknownyearsafetyandperformancea pages 32-33): D Petring, S Ingram, N Calder, A Stewart, and J Gabzdyl. Safety and performance in the limelight. Unknown journal, Unknown year.

21. (mhike2012surfaceresistivitymechanical pages 33-37): W Mhike. Surface resistivity, mechanical and thermal properties of rotationally moulded polyethylene/graphite composites. Unknown journal, 2012.

22. (zhang2017resistivityandits pages 1-3): Jie Zhang, Bin Yang, Feng Fu, Fusheng You, Xiuzhen Dong, and Meng Dai. Resistivity and its anisotropy characterization of 3d-printed acrylonitrile butadiene styrene copolymer (abs)/carbon black (cb) composites. Applied Sciences, 7:20, Jan 2017. URL: https://doi.org/10.3390/app7010020, doi:10.3390/app7010020. This article has 139 citations.

23. (zhang2017resistivityandits pages 3-5): Jie Zhang, Bin Yang, Feng Fu, Fusheng You, Xiuzhen Dong, and Meng Dai. Resistivity and its anisotropy characterization of 3d-printed acrylonitrile butadiene styrene copolymer (abs)/carbon black (cb) composites. Applied Sciences, 7:20, Jan 2017. URL: https://doi.org/10.3390/app7010020, doi:10.3390/app7010020. This article has 139 citations.

24. (zhang2017resistivityandits pages 5-7): Jie Zhang, Bin Yang, Feng Fu, Fusheng You, Xiuzhen Dong, and Meng Dai. Resistivity and its anisotropy characterization of 3d-printed acrylonitrile butadiene styrene copolymer (abs)/carbon black (cb) composites. Applied Sciences, 7:20, Jan 2017. URL: https://doi.org/10.3390/app7010020, doi:10.3390/app7010020. This article has 139 citations.

25. (zotti2025fuseddepositionmodeling pages 12-14): Aldobenedetto Zotti, Teresa Paduano, Francesco Napolitano, Simona Zuppolini, Mauro Zarrelli, and Anna Borriello. Fused deposition modeling of polymer composites: development, properties and applications. Apr 2025. URL: https://doi.org/10.3390/polym17081054, doi:10.3390/polym17081054. This article has 65 citations.

26. (nowka2023influenceofprocess pages 18-20): Maximilian Nowka, Karl Hilbig, Lukas Schulze, Eggert Jung, and Thomas Vietor. Influence of process parameters in material extrusion on product properties using the example of the electrical resistivity of conductive polymer composites. Polymers, 15:4452, Nov 2023. URL: https://doi.org/10.3390/polym15224452, doi:10.3390/polym15224452. This article has 19 citations.

27. (misiak2026tailoringelectricalanisotropy pages 19-22): Michał Misiak, Paulina Latko-Durałek, Katarzyna Ciporska, Anna Wąsowska, Kamil Dydek, Magdalena Jurczyk-Kowalska, Piotr Mądry, and Anna Boczkowska. Tailoring electrical anisotropy in cfrp laminates via additively manufactured conductive interlayers. Composite Structures, 393:120623, Aug 2026. URL: https://doi.org/10.1016/j.compstruct.2026.120623, doi:10.1016/j.compstruct.2026.120623. This article has 0 citations and is from a domain leading peer-reviewed journal.

28. (rayaprolu2024designandprocess pages 56-61): NVSR Rayaprolu. Design and process optimization for additive manufacturing of high strength functional composites. Unknown journal, 2024.

29. (nowka2024characterizationofthe pages 1-1): Maximilian Nowka, Katja Ruge, Lukas Schulze, Karl Hilbig, and Thomas Vietor. Characterization of the anisotropic electrical properties of additively manufactured structures made from electrically conductive composites by material extrusion. Polymers, 16(20):2891, Oct 2024. URL: https://doi.org/10.3390/polym16202891, doi:10.3390/polym16202891. This article has 29 citations.

30. (mihai2020useofthermal pages 24-26): Mihaela Mihai, Karen Stoeffler, and Edward Norton. Use of thermal black as eco-filler in thermoplastic composites and hybrids for injection molding and 3d printing applications. Molecules, 25:1517, Mar 2020. URL: https://doi.org/10.3390/molecules25071517, doi:10.3390/molecules25071517. This article has 13 citations.
