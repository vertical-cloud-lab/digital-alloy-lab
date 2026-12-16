Question: Context: a university lab owns an AMAZEMET rePOWDER ultrasonic atomizer (induction-melted charge in a crucible, melt fed onto a vibrating sonotrode plate in an argon-filled chamber). It wants to make small batches of powder of NEW aluminum alloy compositions (Al-Si, Al-Mg-Si, Al-Ce, Al-Zr, Al-Mn-Cr-Zr, Al-Mg-Sc-Zr, Al-Cu, Al-Zn-Mg-Cu) and test them with a 200 W single-mode fiber laser (76 um spot) as single powder layers and single- or few-layer pads, before it has a full LPBF machine.

Question: What does the published literature (papers, theses, conference papers, and the manufacturer's application notes) report for ultrasonic atomization of aluminum and aluminum alloys, especially on AMAZEMET rePOWDER units or other ultrasonic-plate atomizers? Please give, with DOIs or URLs and the exact numbers as reported:
1. Charge mass per run (g), the mass of powder collected, and yield as a percentage of the charge; what is lost (melt left in the crucible, splashes, flakes, shot, material stuck to the sonotrode or chamber), and any minimum charge.
2. Particle size distribution (D10, D50, D90) and how it was measured; the fraction in the LPBF cut (for example 15-45, 15-63 or 20-63 um); how size depends on sonotrode frequency (for example 20, 40, 60, 80 kHz), amplitude and melt flow rate; the Lang-type relation between wavelength and median size.
3. Atomization rate (g/min or kg/h) and the time for one run end to end (pump-down, purge, heating, atomizing, cooling).
4. Sphericity, satellites, internal porosity, and oxygen content of ultrasonically atomized Al powder, compared with gas-atomized powder; the effect of the argon purity or O2 level in the chamber.
5. Which sonotrode plate materials and crucible materials were used for aluminum (for example molybdenum, niobium, titanium, tungsten, graphite or carbon plates; boron nitride, alumina or graphite crucibles), and problems: wetting, dissolution or erosion of the plate by molten Al, oxide skins blocking the nozzle, Fe or Mo pickup.
6. Any LPBF, DED or laser single-track work done with ultrasonically atomized aluminum powder (for example Al-Ni-Zr-Er, AlSi10Mg, Al-Mg-Sc-Zr, Al-Cu), with the density and cracking results and the powder quantity used.
7. The smallest quantity of powder that has been used to make a useful single-layer or few-layer LPBF test (grams), and how it was spread.
Please mark clearly which numbers come from aluminum and which from other metals, and say when no aluminum data exist.

# Ultrasonic Atomization of Aluminum and Aluminum Alloys: A Literature Review

## Overview

The published literature on ultrasonic atomization (UA) of aluminum and aluminum alloys using plate-type sonotrode systems (including the AMAZEMET rePOWDER and 3DLab ATOLab+) is still relatively small but growing rapidly. The table below consolidates the principal quantitative findings across all reviewed studies.

| Reference (DOI) | Alloy | Atomizer/device | Frequency (kHz) | Charge mass (g) | Powder yield (%) | D10/D50/D90 (µm) | LPBF/DED use | Density result (%) | Key notes |
|---|---|---|---:|---:|---:|---|---|---:|---|
| Monti et al. (2023), [10.1016/j.matdes.2023.111907](https://doi.org/10.1016/j.matdes.2023.111907) (chiara2023anewalcu pages 5-6, chiara2023anewalcu pages 6-10, chiara2023anewalcu pages 10-11) | **Al:** Al-5.0Cu-3.0Ti-1.5Cr-1.3Fe | ATOLab+ (3DLab); plasma-arc melting onto vibrating platform | 35.5–36 | NR | ≈30 after sieving | 33.86 / 51.66 / 72.45; D30 42.56 | LPBF: 350 W, 800 mm/s, 85 µm hatch, 30 µm layer | 99.2 ± 0.1 | Crack-free, fine equiaxed structure; W pickup 0.21 ± 0.02 wt.% attributed to torch/platform; frequency fixed by machine |
| Medapati et al. (2026), [10.2351/7.0001913](https://doi.org/10.2351/7.0001913) (medapati2026investigationofaluminum pages 5-6, medapati2026investigationofaluminum pages 7-8, medapati2026investigationofaluminum pages 1-3) | **Al:** recycled AlSi10Mg | Two UA systems; compared with virgin (NP) and reused (AP) gas-atomized powder | NR | NR | UA-1 51.2; UA-2 84.4; yield defined as sieved <100 µm/total produced | NP 25.22/44.07/63.31; AP 28.23/47.59/81.45; UA-1 35.24/52.30/189.75; UA-2 36.17/48.66/60.55 | LPBF: 200 W machine; specimens at 180 W, 1200 mm/s, 20 µm layer, 0.11 mm hatch | All >99.3; NP and UA-2 >99.5 | UA powders smooth, spherical, minimally satellited; UA ultimate tensile strength increased 5.4–10.6% and yield strength 8.5–24.6% relative to comparison conditions |
| Yankin et al. (2025), [10.1038/s41598-025-06086-7](https://doi.org/10.1038/s41598-025-06086-7) (yankin2025effectofultrasonic pages 2-3, yankin2025effectofultrasonic pages 3-4) | **Al:** AlSi12 | ATO Lab+ US35; arc-melted wire on vibrating platform | 35 | NR | ≈75 usable below 63 µm; not total mass recovery | 38.7–44.7 / 52.3–54.7 / 66.4–72.7; laser diffraction, Mastersizer 3000, ISO 13320:2009 | No LPBF build in this study | — | Tested 140–150 A, 75–80% amplitude and −5° to +5° torch angle; predominantly spherical with relatively few satellites |
| Seisekulova et al. (2023), [10.1109/ICMAE59650.2023.10424631](https://doi.org/10.1109/ICMAE59650.2023.10424631) (seisekulova2023heattreatmenteffect pages 1-2, seisekulova2023heattreatmenteffect pages 2-3, seisekulova2023heattreatmenteffect pages 3-4) | **Al:** AlSi12 | Laboratory ultrasonic atomizer | NR | NR | NR | D10 NR / D50 53.3 / D90 NR | SLM: 200 W, 25 µm layers, Ar, no platform heating | NR | Mostly spherical powder; as-built UTS 422 MPa, falling to 343 MPa after 300 °C/2 h stress relief |
| Priyadarshi et al. (2024), [10.1016/j.addma.2024.104033](https://doi.org/10.1016/j.addma.2024.104033) (priyadarshi2024newinsightsinto pages 15-16, priyadarshi2024newinsightsinto pages 3-5, priyadarshi2024newinsightsinto pages 16-19) | **Al:** pure Al | Molten Al delivered through 0.5 mm nozzle onto carbon-fiber plate sonotrode | 60 | 250 | NR | At 60% power: 18.2/31.8/59.1; at 100%: 21.3/41.7/82.8 | Powder-production/mechanism study; no LPBF build reported | — | Melt at 800 °C under Ar; 200 mbar pressure differential; lower amplitude produced finer/narrower PSD; highly spherical, no satellites, clusters or trapped-gas pores reported |
| Jedynak et al. (2024), [10.21741/9781644903131-17](https://doi.org/10.21741/9781644903131-17) (jedynak2024processabilityofaluminummatrix pages 3-6) | **Al:** Al–SiC aluminum-matrix composite | AMAZEMET rePOWDER; induction, plasma and arc heat-source variants | 40 and 60 tested | NR | Best induction nearly 50; plasma 41; arc 15; induction 38 at 300 mbar and 26 at 500 mbar | Average particle sizes 88.2–120; D10/D50/D90 NR | No AM build reported | — | 40 kHz gave nearly twice the efficiency of 60 kHz; losses included large unatomized drops and material retained after nozzle blockage; SiC fell from 20% feed to ≈3.5% powder |
| Peres et al. (2026), [10.3390/powders5030023](https://doi.org/10.3390/powders5030023) (peres2026gasvs.ultrasonic pages 6-8, peres2026gasvs.ultrasonic pages 8-10, peres2026gasvs.ultrasonic pages 1-2, peres2026gasvs.ultrasonic pages 4-6) | **Al:** AlSi10Mg | One UA powder versus two suppliers’ GA powders | NR | NR | NR | UA D50 86; GA1 D50 50; GA2 D50 34; D10/D90 NR | Feedstock comparison for LPBF; no build reported | — | UA had fewer satellites/agglomerates; humid-conditioned moisture 77.74 ppm versus GA 386.9 and 495.7 ppm; Carney flow 8.0–8.6 s/50 g versus GA 11.8–15.2 s/50 g; apparent density 1.586 versus 1.374–1.425 g/cm³ |
| Müller et al. (2023), [10.1088/1757-899X/1296/1/012036](https://doi.org/10.1088/1757-899X/1296/1/012036) (muller2023usingultrasonicatomization pages 3-6) | **Al-containing, Cu-base:** CuAl10Ni5Fe5 aluminium bronze | AMAZEMET rePOWDER; induction remelting | 40 | NR | 77 | 45 / 96 / 179 | DED-LB: 1300 W, 750 mm/min, 11 g/min powder flow | NR | O₂ 0.0125%; 82% of particles had aspect ratio ≥0.9; unrecovered fraction mainly slag from organic/ceramic contamination |
| Choma et al. (2026), [10.3390/ma19132803](https://doi.org/10.3390/ma19132803) (choma2026designorientedcomparisonof pages 2-4, choma2026designorientedcomparisonof pages 4-6, choma2026designorientedcomparisonof pages 13-15) | **Other metal:** CuSn8 bronze | AMAZEMET rePOWDER induction module; C/C plate with Si–Mo, Si–Ti, Si–Zr, Si–Ta or Si–W coating | 40 | ≈500 per run | ≈80–90 total | Sieve fractions; target 45–150; D10/D50/D90 NR | No LPBF/DED build reported | — | One run per coating; 0.5 mm graphite nozzle, ≈1300 °C melt and ≈50 ppm residual O₂; Si–W judged best-balanced coating |
| Bałasz et al. (2023), [10.5604/01.3001.0016.3393](https://doi.org/10.5604/01.3001.0016.3393) (scientific2023comparisonofultrasonic pages 4-5, scientific2023comparisonofultrasonic pages 10-11, scientific2023comparisonofultrasonic pages 8-10) | **Not Al:** Ti6Al4V | Ultrasonic atomization versus EIGA/gas atomization | 35 | NR | NR | Average UA size 62; D10/D50/D90 NR | AM-feedstock comparison; no build result in cited data | — | UA sphericity 0.90 versus GA 0.76; internal porosity 0.27% versus 1.04%; UA O₂ 0.0039% versus GA/plasma 0.11–0.19%; no UA satellites reported |


*Table: Quantitative comparison of aluminum-focused ultrasonic-atomization studies and selected non-aluminum benchmarks. NR means not reported; yields are not always comparable because some denote total recovery and others only a sieved usable fraction.*

---

## 1. Charge Mass per Run, Powder Collected, Yield, and Losses

**Aluminum-specific data are scarce.** No study reviewed reports a complete mass balance (charge in → powder out → identified losses) specifically for aluminum alloys on the rePOWDER.

- **Pure aluminum (Al):** Priyadarshi et al. (2024) melted **250 g** of pure Al at 800 °C under argon and delivered it through a 0.5 mm nozzle at 200 mbar differential pressure onto a carbon-fiber plate sonotrode at 60 kHz. Total yield was not reported (priyadarshi2024newinsightsinto pages 3-5).
- **Al-Cu-Ti-Cr-Fe (Al alloy):** Monti et al. (2023) atomized pre-alloyed rods (40 mm diameter, 15 mm length each) on an ATOLab+ at ~35.5–36 kHz. The yield of atomized material after sieving was **approximately 30%** (chiara2023anewalcu pages 5-6). The authors note that the Cu content was difficult to control because the atomization platform itself melts and influences the final composition, and higher feed rates would cause process instabilities (chiara2023anewalcu pages 10-11).
- **AlSi10Mg (recycled):** Medapati et al. (2026) produced two batches: **UA-1 yield 51.2%** and **UA-2 yield 84.4%**, defined as the proportion of sieved powder below 100 µm relative to total produced powder. Losses were attributed to oxidation/slag formation from contaminated feedstock and to manual sieving (medapati2026investigationofaluminum pages 5-6).
- **AlSi12:** Yankin et al. (2025) report that **approximately 75%** of produced powder was usable after sieving through a 63 µm mesh, but this is a usable-fraction yield, not total mass recovery (yankin2025effectofultrasonic pages 2-3).
- **Al-SiC AMC (aluminum-matrix composite):** Jedynak et al. (2024) found yield strongly depended on the heat source: induction melting achieved the highest efficiency at **nearly 50%**, plasma reached **41%**, and arc heating only **15%**. Increasing pressure difference from 300 to 500 mbar reduced efficiency from 38% to 26%. Losses included large unatomized drops falling from the ultrasonic system without atomizing, nozzle clogging that left unprocessed material in the crucible, and segregation of SiC (jedynak2024processabilityofaluminummatrix pages 3-6).

**Non-aluminum data for comparison:**
- **CuSn8 bronze:** Choma et al. (2026) used **~500 g per run** on the AMAZEMET rePOWDER induction module at 40 kHz, achieving **~80–90% total yield** (choma2026designorientedcomparisonof pages 2-4, choma2026designorientedcomparisonof pages 13-15).
- **CuAl10Ni5Fe5 aluminium bronze:** Müller et al. (2023) achieved **77% yield** on the rePOWDER at 40 kHz; the remainder was mainly slag from organic and ceramic contamination in the recycled chips (muller2023usingultrasonicatomization pages 3-6).

**No published minimum charge mass** for the rePOWDER has been identified in the academic literature, though the AMAZEMET system is marketed for small batches of "laboratory quantity" (zach2023sphericalpowderscontrol pages 4-4).

---

## 2. Particle Size Distribution and Frequency–Size Relationships

### 2.1 PSD Data for Aluminum Alloys (measured by laser diffraction unless stated)

- **AlSi12 (35 kHz, ATO Lab+ US35):** D10 = 38.7–44.7 µm, D50 = 52.3–54.7 µm, D90 = 66.4–72.7 µm, span 0.40–0.64 (Mastersizer 3000, ISO 13320:2009) (yankin2025effectofultrasonic pages 3-4).
- **AlSi12 (laboratory atomizer):** D50 = 53.3 µm (seisekulova2023heattreatmenteffect pages 2-3).
- **Al-5Cu-3Ti-1.5Cr-1.3Fe (35.5–36 kHz, ATOLab+):** D10 = 33.86 µm, D50 = 51.66 µm, D90 = 72.45 µm (Bettersizer S3 Plus) (chiara2023anewalcu pages 5-6).
- **AlSi10Mg (recycled, UA):** UA-1: D10/D50/D90 = 35.24/52.30/189.75 µm (span 2.95); UA-2: 36.17/48.66/60.55 µm (span 0.50). For comparison, virgin gas-atomized: 25.22/44.07/63.31 µm (medapati2026investigationofaluminum pages 5-6).
- **AlSi10Mg (UA, Peres 2026):** D50 ≈ 86 µm (coarser than the two gas-atomized powders at D50 50 and 34 µm) (peres2026gasvs.ultrasonic pages 4-6).
- **Pure Al (60 kHz):** At 60% input power: Dv10/Dv50/Dv90 = 18.2/31.8/59.1 µm; at 100% power: 21.3/41.7/82.8 µm. The PSD span was 21.8 µm at 60% power and 67.6 µm at 100% power, demonstrating that lower amplitude produces finer and narrower distributions (priyadarshi2024newinsightsinto pages 16-19).

The fraction falling within typical LPBF cuts (15–45, 15–63, or 20–63 µm) is not widely reported as a mass fraction. For AlSi12 at 35 kHz, approximately 75% fell below 63 µm (yankin2025effectofultrasonic pages 2-3). For Al-SiC AMC at 40 kHz, average particle sizes of 88–120 µm were too coarse for LPBF (jedynak2024processabilityofaluminummatrix pages 3-6).

### 2.2 Frequency Effects and Lang Equation

The classical Lang equation relates median droplet diameter to the capillary wavelength: **D₅₀ = 0.34·λ**, where λ = (8πγ / ρf²)^(1/3) with γ = surface tension, ρ = density, and f = frequency. This was confirmed as a first-order approximation for ultrasonic atomization; for moderate production rates the empirical multiplier may be taken as unity (zach2023sphericalpowderscontrol pages 4-4, scientific2023comparisonofultrasonic pages 4-5).

Higher sonotrode frequency produces finer powder. Bałasz et al. (2023) report a sensitivity rule: **doubling ultrasonic frequency reduces powder size by approximately 40%** (scientific2023comparisonofultrasonic pages 4-5). For **titanium** (not aluminum), 20 kHz produced larger particles than 40 kHz (zach2023sphericalpowderscontrol pages 4-4). For **AMC aluminum composites**, a 40 kHz transducer produced nearly **twice the efficiency** of a 60 kHz transducer (jedynak2024processabilityofaluminummatrix pages 3-6). For pure aluminum at 60 kHz, Priyadarshi et al. (2024) reported that atomized droplet sizes ranged from approximately **20–30 µm** as frequency was varied from 20 to 60 kHz (priyadarshi2024newinsightsinto pages 13-15). Amplitude also matters: lower vibration amplitude produced smaller droplets and finer solidified aluminum particles (priyadarshi2024newinsightsinto pages 15-16, priyadarshi2024newinsightsinto pages 1-2).

---

## 3. Atomization Rate and Run Time

**No aluminum-specific atomization rate (g/min or kg/h)** has been reported in the retrieved literature. The CuSn8 atomization on the rePOWDER required **6–6.5 min of heating** to reach a fully fluid state at ~1300 °C before atomization commenced (choma2026designorientedcomparisonof pages 2-4). The process involved staged pressures: near-vacuum (0.006 bar) during melting, backfill to 0.2 bar Ar, atomization at 0.6 bar working pressure, and a short 1.5 bar "turbo" boost at initiation. Powders were collected after cooling below ~400 °C. Total end-to-end time (pump-down, purge, heating, atomizing, cooling) is not explicitly reported but is implied to be on the order of tens of minutes for a single run.

Bałasz et al. (2023) note that UA production rates are low and suited for laboratory-scale or limited batches rather than industrial throughput (scientific2023comparisonofultrasonic pages 4-5).

---

## 4. Sphericity, Satellites, Internal Porosity, and Oxygen Content

### 4.1 Aluminum Alloys

- **AlSi10Mg (UA):** Medapati et al. (2026) describe UA powders as highly spherical, smooth, and minimally satellited compared to gas-atomized powder (medapati2026investigationofaluminum pages 5-6). Peres et al. (2026) classified UA sphericity as "excellent" versus "good" (GA supplier 2) and "poor–moderate" (GA supplier 1), with agglomeration absent for the UA powder (peres2026gasvs.ultrasonic pages 6-8). No quantitative sphericity number was reported for aluminum UA powder.
- **Pure Al (60 kHz):** Priyadarshi et al. (2024) report the aluminum particles were **highly spherical, lacked elongated or clustered morphologies, contained no trapped gas pores, and had no satellites** (priyadarshi2024newinsightsinto pages 15-16).
- **Al-Cu-Ti-Cr-Fe:** Monti et al. (2023) describe the particle shape as "well-defined" and consistent with UA expectations (chiara2023anewalcu pages 5-6).
- **Moisture (AlSi10Mg):** UA powder absorbed **77.74 ppm** moisture after humid conditioning versus **386.9 and 495.7 ppm** for gas-atomized powders from two suppliers (peres2026gasvs.ultrasonic pages 6-8, peres2026gasvs.ultrasonic pages 1-2).

### 4.2 Non-Aluminum Comparisons (quantitative benchmarks)

- **Ti6Al4V:** UA sphericity = **0.90** vs. GA (EIGA) = **0.76**; internal porosity UA = **0.27%** vs. GA = **1.04%**; oxygen content UA = **0.0039%** vs. GA/plasma = **0.11–0.19%**; no satellites or agglomerates observed in UA powder; atomization in a pressurized argon chamber was described as producing "practically oxygen-free" powder (scientific2023comparisonofultrasonic pages 10-11, scientific2023comparisonofultrasonic pages 8-10).
- **CuAl10Ni5Fe5 (aluminium bronze):** 82% of UA particles had aspect ratio ≥ 0.9; oxygen content = **0.0125%** (muller2023usingultrasonicatomization pages 3-6).
- **CuSn8:** Atomized under ~50 ppm residual O₂ in an argon-purged chamber (choma2026designorientedcomparisonof pages 2-4).
- **TiZrNbHfTa (HEA):** Atomized under argon with <5 ppm O₂; UA sphericity 0.90–0.93; porosity 0.02–0.24% by micro-CT (dodge2026ultrasonicatomizationof pages 1-2, dodge2026ultrasonicatomizationof pages 2-4).

**No controlled study varying argon purity or chamber O₂ level for aluminum UA powder** has been published, although the general principle—that lower chamber O₂ reduces powder oxygen pickup—is established from titanium and NiTi work.

---

## 5. Sonotrode Plate and Crucible Materials

### 5.1 Sonotrode Materials

- **Carbon-fiber (CF) composite plate:** Used for molten pure aluminum at 60 kHz by Priyadarshi et al. (2024), selected for fatigue resistance at elevated temperature, durability, and wettability with liquid aluminum under ultrasound (priyadarshi2024newinsightsinto pages 2-3, priyadarshi2024newinsightsinto pages 3-5).
- **Carbon–carbon (C/C) composite plate with Si–Me coatings:** Choma et al. (2026, AMAZEMET) tested five infiltration coatings—Si:Mo (1:4), Si:Ti (1:1), Si:Zr (1:5), Si:Ta (1:1), Si:W (1:5)—on C/C sonotrodes for CuSn8 atomization (not aluminum). The uncoated C/C is weakly wettable by many alloys, chemically vulnerable, and susceptible to contact fatigue. Si:W (1:5) emerged as the most promising coating; Si:Ti was the least favorable due to greater surface modification after atomization. All coatings gave total yields of 80–90% (choma2026designorientedcomparisonof pages 1-2, choma2026designorientedcomparisonof pages 2-4, choma2026designorientedcomparisonof pages 4-6, choma2026designorientedcomparisonof pages 6-8, choma2026designorientedcomparisonof pages 13-15).
- **TZM (Mo alloy) rod sonotrode:** Ciftci et al. (2025, AMAZEMET) used a 30 mm TZM rod at 40 kHz for C103 niobium alloy atomization (ciftcli2025alloydevelopmentfrom pages 1-3).
- **Tungsten, niobium, tantalum, and ceramic sonotrodes:** Identified as possible materials in Prokic's patent (EP4000763A1). The patent notes that high-melting-temperature alloys cause high-temperature material fatigue, and that tantalum and niobium coatings protect vibrating components from liquid metals (EP4000763A1 pages 1-3).

### 5.2 Crucible Materials

- The rePOWDER induction module uses a crucible with a nozzle. Choma et al. (2026) used a **standard graphite nozzle (Ø 0.5 mm)** (choma2026designorientedcomparisonof pages 2-4). No specific identification of crucible materials (BN, alumina, graphite) for aluminum runs on the rePOWDER has been found in the retrieved literature.

### 5.3 Contamination and Aluminum-Specific Problems

- **W pickup:** Monti et al. (2023) detected **0.21 ± 0.02 wt% W** in the Al-Cu powder, attributed to the plasma torch tip and the atomization platform core (chiara2023anewalcu pages 10-11). These small quantities did not influence powder quality (sphericity, flowability, PSD) but could slightly overestimate hardness.
- **Oxide skin blocking nozzle:** Monti et al. (2023) note that aluminum feedstock is always covered with a thin passivation oxide layer of high melting temperature, which must be broken before atomization begins, requiring high energy input from the torch and high amplitude of the acoustic wave (chiara2023anewalcu pages 5-6).
- **Nozzle clogging:** Jedynak et al. (2024) report nozzle clogging leaving unprocessed material in the crucible during AMC atomization (jedynak2024processabilityofaluminummatrix pages 3-6).
- **SiC loss:** In AMC atomization, SiC particle content dropped from 20% in the feed to ~3.5% in the final powder (jedynak2024processabilityofaluminummatrix pages 3-6).
- **Cu content control difficulty:** Monti et al. (2023) note that the atomization platform melts and can alter the final Cu content (chiara2023anewalcu pages 10-11).

**No published data were found on Mo pickup, Fe pickup from sonotrodes, or erosion/dissolution rates of specific crucible materials by molten aluminum in the UA context.**

---

## 6. LPBF, DED, and Laser Single-Track Work with UA Aluminum Powder

### 6.1 Al-Cu-Ti-Cr-Fe (LPBF, Monti et al. 2023)
- **Atomizer:** ATOLab+ (3DLab), ~35.5–36 kHz
- **LPBF:** AconityMidi+, 400 W laser, 350 W used, 800 mm/s, 85 µm hatch, 30 µm layer, N₂ atmosphere
- **Result:** Mean relative density **99.2% ± 0.1%**, crack-free, fine equiaxed submicron grains, microhardness 165 ± 10 HV, nanohardness up to ~300 HV
- **Powder quantity not reported** (chiara2023anewalcu pages 5-6, chiara2023anewalcu pages 6-10, chiara2023anewalcu pages 10-11)

### 6.2 AlSi10Mg (LPBF, Medapati et al. 2026)
- **Atomizer:** Two UA systems (not specified as rePOWDER)
- **LPBF:** One Click Metal system, 200 W fiber laser, 180 W, 1200 mm/s, 20 µm layer, 0.11 mm hatch. 12 cubes (10×10×4 mm)
- **Result:** All powders >**99.3% relative density**; NP and UA-2 exceeded **99.5%**. UA showed increased UTS by **5.4–10.6%** and yield strength by **8.5–24.6%** relative to comparison conditions. Vickers hardness: UA-1 = 149.1 HV, UA-2 = 157.8 HV
- **Powder quantity not reported** (medapati2026investigationofaluminum pages 5-6, medapati2026investigationofaluminum pages 7-8, medapati2026investigationofaluminum pages 1-3)

### 6.3 AlSi12 (SLM, Seisekulova et al. 2023)
- **Atomizer:** Laboratory ultrasonic atomizer, D50 = 53.3 µm
- **SLM:** 200 W laser, 25 µm layer, argon atmosphere, no platform heating
- **Result:** As-built UTS = **422 MPa**, falling to 343 MPa after 300 °C/2 h stress relief
- **Powder quantity not reported** (seisekulova2023heattreatmenteffect pages 1-2, seisekulova2023heattreatmenteffect pages 2-3, seisekulova2023heattreatmenteffect pages 3-4)

### 6.4 CuAl10Ni5Fe5 Aluminium Bronze (DED-LB, Müller et al. 2023)
- **Atomizer:** AMAZEMET rePOWDER, 40 kHz
- **DED-LB:** 1300 W laser, 750 mm/min, 11 g/min powder flow
- **Result:** "Competitive densities" reported; higher yield and ultimate tensile strength than cast material, but increased hardness and reduced ductility (muller2023usingultrasonicatomization pages 3-6)

### 6.5 Laser Single Scan Tracks (SST)
Aversa et al. (2018) performed laser SSTs on newly modified aluminum powders (AlSi10Mg+Cu, AlSi10Mg+Ag, Al-3%Er) on an EOS M270 at 100–195 W and 300–1500 mm/s, assessing track morphology and melt-pool stability. However, those powders were described as gas-atomized, not ultrasonically atomized (aversa2018lasersinglescan pages 1-4). **No published laser SST study using ultrasonically atomized aluminum powder has been identified.**

---

## 7. Smallest Quantity of Powder for Single-Layer or Few-Layer LPBF Tests

**No study was found that explicitly reports the minimum grams of powder used for a useful single-layer or few-layer LPBF test.** The literature does establish the following context:

- Medapati et al. (2026) produced 12 cubes of 10×10×4 mm on a compact 200 W system. The volume of aluminum consumed per cube (~0.4 cm³ × 2.67 g/cm³ ≈ 1.1 g solid, plus powder-bed overhead) suggests that a few tens of grams may suffice for a small-build-area test (medapati2026investigationofaluminum pages 4-5).
- Oropeza et al. (2021) designed a modular testbed for "experimentation with smaller quantities of powder" that replicates commercial AM conditions, including precision piston-based feed and build-plate motion, but the paper does not state a minimum powder mass.
- The SST methodology (Aversa et al. 2018, Martucci et al. 2021) explicitly aims to reduce "the waste of powder of the first screening" and requires far less material than full-cube builds (aversa2018lasersinglescan pages 1-4). A single powder layer for SSTs on a standard 98 mm platform might consume on the order of 5–15 g depending on layer thickness and spreading method, but this estimate is not from a published source.

**For a lab with a 76 µm spot laser and no full LPBF machine,** a custom spreading fixture (blade or roller on a small substrate) could allow single-track and few-layer testing with as little as a few grams of sieved powder, but published validation of such small quantities is not available.

---

## Summary of Key Gaps in the Published Literature

1. **Complete mass balance for aluminum UA** (charge → collected powder → identified losses by category) has not been published.
2. **Atomization rate** (g/min) for aluminum is not reported.
3. **Crucible materials** specifically for aluminum on rePOWDER are not documented.
4. **Controlled O₂-level studies** for aluminum UA powder are absent (available only for Ti and NiTi).
5. **Laser SST with UA aluminum powder** has not been published.
6. **Minimum powder quantity** for a useful single- or few-layer LPBF test is not formally reported.
7. **Alloys Al-Ce, Al-Zr, Al-Mn-Cr-Zr, Al-Mg-Sc-Zr, and Al-Zn-Mg-Cu** have not been reported as ultrasonically atomized in the retrieved literature.

References

1. (chiara2023anewalcu pages 5-6): Chiara Monti, Matteo Turani, Konrad J.M. Papis, and Markus Bambach. A new al-cu alloy for lpbf developed via ultrasonic atomization. Materials &amp; Design, Apr 2023. URL: https://doi.org/10.1016/j.matdes.2023.111907, doi:10.1016/j.matdes.2023.111907. This article has 40 citations and is from a highest quality peer-reviewed journal.

2. (chiara2023anewalcu pages 6-10): Chiara Monti, Matteo Turani, Konrad J.M. Papis, and Markus Bambach. A new al-cu alloy for lpbf developed via ultrasonic atomization. Materials &amp; Design, Apr 2023. URL: https://doi.org/10.1016/j.matdes.2023.111907, doi:10.1016/j.matdes.2023.111907. This article has 40 citations and is from a highest quality peer-reviewed journal.

3. (chiara2023anewalcu pages 10-11): Chiara Monti, Matteo Turani, Konrad J.M. Papis, and Markus Bambach. A new al-cu alloy for lpbf developed via ultrasonic atomization. Materials &amp; Design, Apr 2023. URL: https://doi.org/10.1016/j.matdes.2023.111907, doi:10.1016/j.matdes.2023.111907. This article has 40 citations and is from a highest quality peer-reviewed journal.

4. (medapati2026investigationofaluminum pages 5-6): Mehar Prakash Reddy Medapati, Anil Ölmez, Maximilian Keller, Bastian Bossen, Dirk Herzog, and Ingomar Kelbassa. Investigation of aluminum alloy powder production using ultrasonic atomization for laser powder bed fusion: focus on powder and part characterization. Journal of Laser Applications, Dec 2026. URL: https://doi.org/10.2351/7.0001913, doi:10.2351/7.0001913. This article has 0 citations and is from a peer-reviewed journal.

5. (medapati2026investigationofaluminum pages 7-8): Mehar Prakash Reddy Medapati, Anil Ölmez, Maximilian Keller, Bastian Bossen, Dirk Herzog, and Ingomar Kelbassa. Investigation of aluminum alloy powder production using ultrasonic atomization for laser powder bed fusion: focus on powder and part characterization. Journal of Laser Applications, Dec 2026. URL: https://doi.org/10.2351/7.0001913, doi:10.2351/7.0001913. This article has 0 citations and is from a peer-reviewed journal.

6. (medapati2026investigationofaluminum pages 1-3): Mehar Prakash Reddy Medapati, Anil Ölmez, Maximilian Keller, Bastian Bossen, Dirk Herzog, and Ingomar Kelbassa. Investigation of aluminum alloy powder production using ultrasonic atomization for laser powder bed fusion: focus on powder and part characterization. Journal of Laser Applications, Dec 2026. URL: https://doi.org/10.2351/7.0001913, doi:10.2351/7.0001913. This article has 0 citations and is from a peer-reviewed journal.

7. (yankin2025effectofultrasonic pages 2-3): Andrei Yankin, Hussain Ali Murtaza, Boris Golman, Asma Perveen, and Didier Talamona. Effect of ultrasonic atomization parameters on alsi12 aluminum powder characteristics for additive manufacturing. Scientific Reports, Jul 2025. URL: https://doi.org/10.1038/s41598-025-06086-7, doi:10.1038/s41598-025-06086-7. This article has 7 citations and is from a peer-reviewed journal.

8. (yankin2025effectofultrasonic pages 3-4): Andrei Yankin, Hussain Ali Murtaza, Boris Golman, Asma Perveen, and Didier Talamona. Effect of ultrasonic atomization parameters on alsi12 aluminum powder characteristics for additive manufacturing. Scientific Reports, Jul 2025. URL: https://doi.org/10.1038/s41598-025-06086-7, doi:10.1038/s41598-025-06086-7. This article has 7 citations and is from a peer-reviewed journal.

9. (seisekulova2023heattreatmenteffect pages 1-2): Aidana Seisekulova, Hussain Ali Murtaza, Asma Perveen, and Didier Talamona. Heat treatment effect on slm printed al-si12 using ultrasonically atomized powder. 2023 14th International Conference on Mechanical and Aerospace Engineering (ICMAE), pages 64-68, Jul 2023. URL: https://doi.org/10.1109/icmae59650.2023.10424631, doi:10.1109/icmae59650.2023.10424631. This article has 0 citations.

10. (seisekulova2023heattreatmenteffect pages 2-3): Aidana Seisekulova, Hussain Ali Murtaza, Asma Perveen, and Didier Talamona. Heat treatment effect on slm printed al-si12 using ultrasonically atomized powder. 2023 14th International Conference on Mechanical and Aerospace Engineering (ICMAE), pages 64-68, Jul 2023. URL: https://doi.org/10.1109/icmae59650.2023.10424631, doi:10.1109/icmae59650.2023.10424631. This article has 0 citations.

11. (seisekulova2023heattreatmenteffect pages 3-4): Aidana Seisekulova, Hussain Ali Murtaza, Asma Perveen, and Didier Talamona. Heat treatment effect on slm printed al-si12 using ultrasonically atomized powder. 2023 14th International Conference on Mechanical and Aerospace Engineering (ICMAE), pages 64-68, Jul 2023. URL: https://doi.org/10.1109/icmae59650.2023.10424631, doi:10.1109/icmae59650.2023.10424631. This article has 0 citations.

12. (priyadarshi2024newinsightsinto pages 15-16): Abhinav Priyadarshi, Shazamin Bin Shahrani, Tomasz Choma, Lukasz Zrodowski, Ling Qin, Chu Lun Alex Leung, Samuel J. Clark, Kamel Fezzaa, Jiawei Mi, Peter D. Lee, Dmitry Eskin, and Iakovos Tzanakis. New insights into the mechanism of ultrasonic atomization for the production of metal powders in additive manufacturing. Mar 2024. URL: https://doi.org/10.1016/j.addma.2024.104033, doi:10.1016/j.addma.2024.104033. This article has 112 citations and is from a highest quality peer-reviewed journal.

13. (priyadarshi2024newinsightsinto pages 3-5): Abhinav Priyadarshi, Shazamin Bin Shahrani, Tomasz Choma, Lukasz Zrodowski, Ling Qin, Chu Lun Alex Leung, Samuel J. Clark, Kamel Fezzaa, Jiawei Mi, Peter D. Lee, Dmitry Eskin, and Iakovos Tzanakis. New insights into the mechanism of ultrasonic atomization for the production of metal powders in additive manufacturing. Mar 2024. URL: https://doi.org/10.1016/j.addma.2024.104033, doi:10.1016/j.addma.2024.104033. This article has 112 citations and is from a highest quality peer-reviewed journal.

14. (priyadarshi2024newinsightsinto pages 16-19): Abhinav Priyadarshi, Shazamin Bin Shahrani, Tomasz Choma, Lukasz Zrodowski, Ling Qin, Chu Lun Alex Leung, Samuel J. Clark, Kamel Fezzaa, Jiawei Mi, Peter D. Lee, Dmitry Eskin, and Iakovos Tzanakis. New insights into the mechanism of ultrasonic atomization for the production of metal powders in additive manufacturing. Mar 2024. URL: https://doi.org/10.1016/j.addma.2024.104033, doi:10.1016/j.addma.2024.104033. This article has 112 citations and is from a highest quality peer-reviewed journal.

15. (jedynak2024processabilityofaluminummatrix pages 3-6): A JEDYNAK, S HÄRTEL, and R PIPPIG. Processability of aluminum-matrix composite (amc) by ultrasonic powder atomization. Materials Research Proceedings, 41:156-163, May 2024. URL: https://doi.org/10.21741/9781644903131-17, doi:10.21741/9781644903131-17. This article has 2 citations.

16. (peres2026gasvs.ultrasonic pages 6-8): Lucas Salomão Peres, Piter Gargarella, Rodrigo Condotta, Luis Cesar Rodriguez Aliaga, and Gilmar Ferreira Batalha. Gas vs. ultrasonic atomized alsi10mg powders: morphology, flowability, and discharge behavior using real and in silico experiments. Jul 2026. URL: https://doi.org/10.3390/powders5030023, doi:10.3390/powders5030023. This article has 0 citations.

17. (peres2026gasvs.ultrasonic pages 8-10): Lucas Salomão Peres, Piter Gargarella, Rodrigo Condotta, Luis Cesar Rodriguez Aliaga, and Gilmar Ferreira Batalha. Gas vs. ultrasonic atomized alsi10mg powders: morphology, flowability, and discharge behavior using real and in silico experiments. Jul 2026. URL: https://doi.org/10.3390/powders5030023, doi:10.3390/powders5030023. This article has 0 citations.

18. (peres2026gasvs.ultrasonic pages 1-2): Lucas Salomão Peres, Piter Gargarella, Rodrigo Condotta, Luis Cesar Rodriguez Aliaga, and Gilmar Ferreira Batalha. Gas vs. ultrasonic atomized alsi10mg powders: morphology, flowability, and discharge behavior using real and in silico experiments. Jul 2026. URL: https://doi.org/10.3390/powders5030023, doi:10.3390/powders5030023. This article has 0 citations.

19. (peres2026gasvs.ultrasonic pages 4-6): Lucas Salomão Peres, Piter Gargarella, Rodrigo Condotta, Luis Cesar Rodriguez Aliaga, and Gilmar Ferreira Batalha. Gas vs. ultrasonic atomized alsi10mg powders: morphology, flowability, and discharge behavior using real and in silico experiments. Jul 2026. URL: https://doi.org/10.3390/powders5030023, doi:10.3390/powders5030023. This article has 0 citations.

20. (muller2023usingultrasonicatomization pages 3-6): Vinzenz Müller, Janek Maria Fasselt, Tobias Kruse, Christian Klötzer, Rafael Kleba-Ehrhardt, Tomasz Choma, Max Biegler, and Michael Rethmeier. Using ultrasonic atomization to recycle aluminium bronze chips for additive laser directed energy deposition. IOP Conference Series: Materials Science and Engineering, 1296:012036, Dec 2023. URL: https://doi.org/10.1088/1757-899x/1296/1/012036, doi:10.1088/1757-899x/1296/1/012036. This article has 9 citations.

21. (choma2026designorientedcomparisonof pages 2-4): T Choma, MJ Kruszewski, A Chądzyńska, and B Kalicki. Design-oriented comparison of si–me (me= mo, ti, zr, ta, w) infiltration coatings on c/c sonotrodes for ultrasonic atomization of cusn8: microstructure …. Unknown journal, 2026.

22. (choma2026designorientedcomparisonof pages 4-6): T Choma, MJ Kruszewski, A Chądzyńska, and B Kalicki. Design-oriented comparison of si–me (me= mo, ti, zr, ta, w) infiltration coatings on c/c sonotrodes for ultrasonic atomization of cusn8: microstructure …. Unknown journal, 2026.

23. (choma2026designorientedcomparisonof pages 13-15): T Choma, MJ Kruszewski, A Chądzyńska, and B Kalicki. Design-oriented comparison of si–me (me= mo, ti, zr, ta, w) infiltration coatings on c/c sonotrodes for ultrasonic atomization of cusn8: microstructure …. Unknown journal, 2026.

24. (scientific2023comparisonofultrasonic pages 4-5): International Scientific, B. Bałasz, M. Bielecki, W. Gulbiński, and Ł. Słoboda. Comparison of ultrasonic and other atomization methods in metal powder production. Journal of Achievements in Materials and Manufacturing Engineering, 116:11-24, Jan 2023. URL: https://doi.org/10.5604/01.3001.0016.3393, doi:10.5604/01.3001.0016.3393. This article has 44 citations.

25. (scientific2023comparisonofultrasonic pages 10-11): International Scientific, B. Bałasz, M. Bielecki, W. Gulbiński, and Ł. Słoboda. Comparison of ultrasonic and other atomization methods in metal powder production. Journal of Achievements in Materials and Manufacturing Engineering, 116:11-24, Jan 2023. URL: https://doi.org/10.5604/01.3001.0016.3393, doi:10.5604/01.3001.0016.3393. This article has 44 citations.

26. (scientific2023comparisonofultrasonic pages 8-10): International Scientific, B. Bałasz, M. Bielecki, W. Gulbiński, and Ł. Słoboda. Comparison of ultrasonic and other atomization methods in metal powder production. Journal of Achievements in Materials and Manufacturing Engineering, 116:11-24, Jan 2023. URL: https://doi.org/10.5604/01.3001.0016.3393, doi:10.5604/01.3001.0016.3393. This article has 44 citations.

27. (zach2023sphericalpowderscontrol pages 4-4): Michael Zach, Dane Brashear, Jonah Duran, Łukasz Żrodowski, Bartosz Kalicki, Tomasz Choma, Marcin Sołowiow, and Steven Adler. Spherical powders: control over the size and morphology of powders for additive manufacturing and enriched stable isotope nuclear targets. EPJ Web of Conferences, 285:03002, Jan 2023. URL: https://doi.org/10.1051/epjconf/202328503002, doi:10.1051/epjconf/202328503002. This article has 10 citations and is from a peer-reviewed journal.

28. (priyadarshi2024newinsightsinto pages 13-15): Abhinav Priyadarshi, Shazamin Bin Shahrani, Tomasz Choma, Lukasz Zrodowski, Ling Qin, Chu Lun Alex Leung, Samuel J. Clark, Kamel Fezzaa, Jiawei Mi, Peter D. Lee, Dmitry Eskin, and Iakovos Tzanakis. New insights into the mechanism of ultrasonic atomization for the production of metal powders in additive manufacturing. Mar 2024. URL: https://doi.org/10.1016/j.addma.2024.104033, doi:10.1016/j.addma.2024.104033. This article has 112 citations and is from a highest quality peer-reviewed journal.

29. (priyadarshi2024newinsightsinto pages 1-2): Abhinav Priyadarshi, Shazamin Bin Shahrani, Tomasz Choma, Lukasz Zrodowski, Ling Qin, Chu Lun Alex Leung, Samuel J. Clark, Kamel Fezzaa, Jiawei Mi, Peter D. Lee, Dmitry Eskin, and Iakovos Tzanakis. New insights into the mechanism of ultrasonic atomization for the production of metal powders in additive manufacturing. Mar 2024. URL: https://doi.org/10.1016/j.addma.2024.104033, doi:10.1016/j.addma.2024.104033. This article has 112 citations and is from a highest quality peer-reviewed journal.

30. (dodge2026ultrasonicatomizationof pages 1-2): Brendon S. Dodge, Suyash Niraula, Naiyer Shokri, Justin D. Gillham, and Thomas A. Berfield. Ultrasonic atomization of a refractory high-entropy alloy tizrnbhfta for additive manufacturing. Jul 2026. URL: https://doi.org/10.3390/powders5030025, doi:10.3390/powders5030025. This article has 4 citations.

31. (dodge2026ultrasonicatomizationof pages 2-4): Brendon S. Dodge, Suyash Niraula, Naiyer Shokri, Justin D. Gillham, and Thomas A. Berfield. Ultrasonic atomization of a refractory high-entropy alloy tizrnbhfta for additive manufacturing. Jul 2026. URL: https://doi.org/10.3390/powders5030025, doi:10.3390/powders5030025. This article has 4 citations.

32. (priyadarshi2024newinsightsinto pages 2-3): Abhinav Priyadarshi, Shazamin Bin Shahrani, Tomasz Choma, Lukasz Zrodowski, Ling Qin, Chu Lun Alex Leung, Samuel J. Clark, Kamel Fezzaa, Jiawei Mi, Peter D. Lee, Dmitry Eskin, and Iakovos Tzanakis. New insights into the mechanism of ultrasonic atomization for the production of metal powders in additive manufacturing. Mar 2024. URL: https://doi.org/10.1016/j.addma.2024.104033, doi:10.1016/j.addma.2024.104033. This article has 112 citations and is from a highest quality peer-reviewed journal.

33. (choma2026designorientedcomparisonof pages 1-2): T Choma, MJ Kruszewski, A Chądzyńska, and B Kalicki. Design-oriented comparison of si–me (me= mo, ti, zr, ta, w) infiltration coatings on c/c sonotrodes for ultrasonic atomization of cusn8: microstructure …. Unknown journal, 2026.

34. (choma2026designorientedcomparisonof pages 6-8): T Choma, MJ Kruszewski, A Chądzyńska, and B Kalicki. Design-oriented comparison of si–me (me= mo, ti, zr, ta, w) infiltration coatings on c/c sonotrodes for ultrasonic atomization of cusn8: microstructure …. Unknown journal, 2026.

35. (ciftcli2025alloydevelopmentfrom pages 1-3): Jakub Ciftcli, Tomasz Choma, Bartosz Morończyk, Bartosz Kalicki, Filip Puchalski, and Łukasz Żrodowski. Alloy development from sustainable materials – close-loop of materials using ultrasonic atomization. Journal of the Japan Society of Powder and Powder Metallurgy, 72:S729-S735, Mar 2025. URL: https://doi.org/10.2497/jjspm.15e-sis13-03, doi:10.2497/jjspm.15e-sis13-03. This article has 8 citations.

36. (EP4000763A1 pages 1-3): Miodrag Prokic. Ultrasonic metal powder atomizer. Patent (EP), 2022.

37. (aversa2018lasersinglescan pages 1-4): A Aversa, F Bosio, S Marola, and M Lorusso. Laser single scan tracks of new aluminium alloys compositions. Unknown journal, 2018.

38. (medapati2026investigationofaluminum pages 4-5): Mehar Prakash Reddy Medapati, Anil Ölmez, Maximilian Keller, Bastian Bossen, Dirk Herzog, and Ingomar Kelbassa. Investigation of aluminum alloy powder production using ultrasonic atomization for laser powder bed fusion: focus on powder and part characterization. Journal of Laser Applications, Dec 2026. URL: https://doi.org/10.2351/7.0001913, doi:10.2351/7.0001913. This article has 0 citations and is from a peer-reviewed journal.
