# Mg LPBF: manual literature notes (issue #319)

Hand-checked notes made on 2026-12-02 while the four Edison tasks ran. Each line says how the
source was read:

- **full text (Pi)**: read in a browser whose traffic went out through a lab Pi over an SSH SOCKS
  tunnel, so the publisher saw BYU's network (AS6510) and BYU's subscriptions applied.
- **full text (OA)**: open access, read directly.
- **abstract**: only the abstract or an indexing record. Numbers from these are as the abstract
  gives them.

No publisher PDFs are committed. Follow the DOIs.

Access notes: Springer (link.springer.com) loaded through the tunnel. ScienceDirect answered with a
CAPTCHA ("Are you a robot?"), so Elsevier papers were not opened and were read from abstracts and
records only. mrforum.com (Materials Research Proceedings) stayed on a Cloudflare challenge page.
Neither was retried or worked around.

Authors who work for partner companies are not named here (CLAUDE.md, "This repository is public");
their papers are cited by the academic first author plus the company.

## Atomization

| Claim | Source | Read as |
|---|---|---|
| AMAZEMET's rePOWDER has atomized Mg alloys ZX00, ZX50 and ZX50 + 1 wt.% Ag (cast rods). Setup: graphite crucible (400 cm³), heated at 150 K/min to **1023 K (750 °C)**, held 2 min; chamber evacuated, then **Ar with O₂ < 40 ppm**; melt poured by differential pressure through a **1.2 mm orifice** onto a **plate sonotrode at 40 kHz**. Powder "highly spherical", most particles < 100 µm, collected under inert gas and sieved. No yield, oxygen or PSD numbers given. | Dobkowska, Zielińska et al. (Warsaw Univ. of Technology with AMAZEMET), abstract in *Mater. Tehnol.* book of abstracts, 29th ICM&T, 2024. [10.17222/mit.2024.1316](https://doi.org/10.17222/mit.2024.1316) | full text (OA), conference abstract only |
| Ultrasonic atomization of AZ61 on an ATO Lab (3D Lab, Warsaw; TIG melting of 1.6 mm wire onto a 35 kHz platform) ran at only **0.22 g/h**, mainly because the Mg oxidized. Working window: amplitude 55–60 %, TIG 110–130 A (< 100 A could not melt the oxide skin; > 140 A gave burned particles), Ar 20–25 L/min to hold O₂ < 200 ppm. Powder round, 28–92 µm, **7.5 wt.% MgO** by XRD. The wire was ground before use to strip its oxide; oxide re-formed in the arc. LPBF single tracks of this powder were continuous at 0.20–0.36 J/mm. | Jaroš, Koutný et al., *J. Mech. Sci. Technol.* 37 (2023) 5513–5519. [10.1007/s12206-023-2301-9](https://doi.org/10.1007/s12206-023-2301-9) | full text (Pi) |
| Gas-atomized AZ91E, WE43 and Elektron 21 powders were developed by ARL, Army RDECOM and Magnesium Elektron Powders. The −325 mesh fraction (D10/D50/D90 = 7/21/40 µm) was **not free-flowing**. Laser deposition trials were run inside a glove box "to address potential flammability concerns". | Tandon & Madan, *Magnesium Technology 2014*, Springer. [10.1007/978-3-319-48231-6_7](https://doi.org/10.1007/978-3-319-48231-6_7) | full text (Pi) |
| Commercial LPBF-grade Mg powders seen in the papers: AZ91D from Almamet (Germany) and Dome Metals (China); WE43 from Carpenter Additive (UK); AZ31B from TLS Technik (Germany); Luxfer MEL sells gas-atomized Elektron MAP+43 for AM. | Haas 2025; Nopová 2023; Julmi 2021; Pawlak 2025 (below); Luxfer product page | full text (OA/Pi) |

## Safety

| Claim | Source | Read as |
|---|---|---|
| Mg dust: K_St **508 bar·m/s**, P_max **17.5 bar** (class St3), adiabatic flame temperature 3340 °C. Metal powders "can burn in carbon dioxide, water vapor and even nitrogen". Fine metal dusts can have MIE < 10 mJ. | Taveau et al., *Chem. Eng. Trans.* 77 (2019). [10.3303/CET1977002](https://doi.org/10.3303/CET1977002) | full text (OA) |
| Mg explosion severity rises as particle size falls from 125 to 1 µm (P_max 7–14 bar, K_St 98–510 bar·m/s), peaking near 400 nm. Cutting O₂ to 9 % lowers P_max 2–3× and K_St 4–5×. | Mittal, *J. Loss Prev. Process Ind.* 27 (2014) 55–64. [10.1016/j.jlp.2013.11.001](https://doi.org/10.1016/j.jlp.2013.11.001) | abstract (via search index; ScienceDirect not opened) |
| An FMEA of Mg LPBF (~40 failure modes, risk-priority threshold 120) found powder ignitability the largest risk. Controls used: written checklists for every Mg job; ESD equipment and tools; a second, external O₂/moisture sensor logging ppm in the build chamber; powder handled under inert gas with the door closed; a build-volume reduction insert (to Ø170 × 110 mm, Ø90 mm printable) to cut the loose-powder inventory; a wet (water-bath) vacuum cleaner with 6–8 % cooling lubricant added to the bath and to the waste container to passivate Mg dust. O₂ during printing stayed < 700 ppm (machine limit 0.1 %). Mg-Li was dropped as too hazardous. | Haas, Tiefnig, Braun et al. (TU Graz, Mg4AM project), *BHM* 170 (2025) 132–139. [10.1007/s00501-025-01559-8](https://doi.org/10.1007/s00501-025-01559-8) | full text (Pi; OA) |
| Mg powder or Mg alloy powder ships as **UN1418, Class 4.3 (dangerous when wet), subsidiary 4.2 (self-heating)**; packing group I–III depending on product and mode. | NOAA CAMEO Chemicals UN1418; BAM dangerous-goods database | web records |
| The International Fire Code and NFPA 1 require industrial AM machines to be listed to **UL 2011** (or field-evaluated); UL 2011 pulls in NFPA 484 (combustible metals), 652, 654 and 499. NFPA 484 (2022) has an additive-manufacturing chapter. | UL Solutions, "Code requirements for industrial additive manufacturing and 3D printing equipment"; NFPA 484 (2022) table of contents | web pages; the NFPA text itself was not read |

## Printability

| Claim | Source | Read as |
|---|---|---|
| AZ91D on an SLM 280 HL: strong smoke clouded the laser window. With stock gas flow, exposure pauses (~70 % of exposure time) were needed. CFD-designed inlet nozzles (FFF-printed) cut exposure time per layer by 40 % and porosity from 2.91 % to 0.93 %. Window 78.9–142.5 J/mm³; best **99.74 %** at 128.2 J/mm³. Parts did not bond to Al build plates (even at 100 °C); AZ91 plates at 150 °C with a triple-exposed first layer fixed it. Oxide-lined pores at < 100 J/mm³. ZK60 is "highly vulnerable to hot cracking". Powder coarsened with reuse (D90 61 → 74 µm). | Haas et al. 2025 (above) | full text (Pi; OA) |
| **An AconityMIDI** (the model at Utah) printed AZ91D: 16 samples varying power and speed gave 95.21–99.56 % density by µCT; HIP of the worst samples helped little (pores coalesced rather than closed). | Grüger et al. (BTU Cottbus), *Mater. Res. Proc.* (2025). [10.21741/9781644903599-22](https://doi.org/10.21741/9781644903599-22) | abstract |
| Aconity3D has an AZ91D data sheet (2020). | listed in the references of Haas et al. 2025 | citation only, not found online |
| AZ91D on an SLM 280HL with an extra fume-suction pump, 50 µm layers, 135 °C plate: > 99 % dense; YS 181 MPa, UTS 305 MPa, A 5.2 %. Mg evaporated but composition stayed inside the ASTM AZ91D range. | Nopová et al. (Brno UT and LKR Ranshofen), *Appl. Sci.* 13 (2023) 1377. [10.3390/app13031377](https://doi.org/10.3390/app13031377) | full text (OA) |
| WE43 (Carpenter Additive powder, < 63 µm, median 9.6 µm) on an SLM 125HL: central-composite DoE (18 + 36 + 6 runs) reached **99.9 %** density at 20 µm layers, 40 °C plate. | Julmi et al. (LZH Hannover), *Materials* 14 (2021) 887. [10.3390/ma14040887](https://doi.org/10.3390/ma14040887) | full text (OA) |
| WE43 > 99 % dense at **200 W, 1100 mm/s, 0.13 mm hatch, 30 µm layers**; window 100–250 W at 32–37 J/mm³. As-built tension: YS 215 MPa, UTS 251 MPa, 2.6 % elongation. | Hyer et al. (UCF with ARL), *Addit. Manuf.* 33 (2020) 101123. [10.1016/j.addma.2020.101123](https://doi.org/10.1016/j.addma.2020.101123) | abstract (ORNL record) |
| WE43 Mg vaporization loss cut to **0.23 wt.%** (vs ~2 wt.% reported earlier) with > 99.5 % density; relative density computed with an Archimedes method corrected for the Mg loss. | Attarzadeh & Asadi (UW-Milwaukee), *J. Magnes. Alloys* (2022). [10.1016/j.jma.2022.02.011](https://doi.org/10.1016/j.jma.2022.02.011) | abstract |
| Review of LPBF of biodegradable Mg. Mg vaporizes 10⁴–10¹⁰× faster than Al (Langmuir estimate); AZ91D lost > 3 wt.% Mg in one study; raising chamber pressure by 0.3 MPa has been used to raise Mg's boiling point. Main pores are lack-of-fusion and keyhole. ZK60 and Mg-Zn-Zr alloys hot-crack; WE43 rarely does. Table 3 compiles tensile data: WE43 as-built UTS 251–313 MPa; AZ91D 296–317 MPa; ZK60 246 MPa at 15.5 % elongation; Mg-Gd-Zn-Zr (GZ151K) 428 MPa after T5. | Wu et al., *Int. J. Extrem. Manuf.* 7 (2025) 022007. [10.1088/2631-7990/ad967e](https://doi.org/10.1088/2631-7990/ad967e) | full text (OA) |
| **Bayesian optimization has already been applied to Mg LPBF.** AZ31B (TLS Technik, 40–100 µm) on a ReaLizer SLM50: 18 Latin-hypercube runs, then 10 batches of 20 with qNEHVI, trading density against build rate and hardness; a Pareto front by the 4th batch. A follow-up compares initialization strategies (DGEMO and TSEMO in AutoOED, 180 samples). | Pawlak, Tian & Matusik (Wrocław UST and MIT CSAIL), 2025 preprint; Pawlak, *Appl. Sci.* 15 (2025) 12968, [10.3390/app152412968](https://doi.org/10.3390/app152412968) | full text (OA) |
| Pure Mg: XGBoost density model, densities 89.29–99.975 %, test R² 0.835. | Šket et al. (Maribor), *Appl. Sci.* 15 (2025) 8592. [10.3390/app15158592](https://doi.org/10.3390/app15158592) | full text (OA) |

## Applications and supply

| Claim | Source | Read as |
|---|---|---|
| No U.S. primary Mg production since 2022. The only U.S. smelter's operator (Utah, Great Salt Lake brines) filed Chapter 11 in September 2025. 2025 world primary production ~1,100 kt, of which **China ~950 kt (~86 %)**. U.S. net import reliance > 75 % (2025e). A California company received $19.6 M (DPA Title III, Feb 2024) for Mg-from-brine and plans a plant in Arkansas. | USGS Mineral Commodity Summaries 2026, Magnesium Metal | full text (OA) |
| US Magnesium's case is Bankr. D. Del. 25-11696 (filed 10 Sept 2025). Reported later: liquidating plan effective July 2026, Rowley plant assets sold. | Law360; case-tracker pages | search snippets only, not verified against the docket |
| The final 2025 USGS List of Critical Minerals (Nov 2025) keeps all 50 minerals of the 2022 list (which included magnesium) and adds 10. | USGS / Federal Register 2025-19813 | search snippet |
| FDA's first bioresorbable metal implant: Bioretec **RemeOs** screw, De Novo DEN220030 (29 Mar 2023), a **Mg-0.55Zn-0.45Ca** alloy (ZX00-type, rare-earth-free), conventionally made. Syntellix's MAGNEZIX CS compression screw (WE43-type alloy) got a CE mark in 2013. No additively manufactured Mg implant with regulatory approval was found; one company announced a first clinical case of a printed Mg implant for late 2025, unconfirmed. | FDA De Novo database (DEN220030); Syntellix company pages | web records |
| Mg seat structures in aircraft cabins are assessed with the FAA's oil-burner flammability test (Fire Test Handbook Chapter 25); WE43, AZ31 and Elektron 21 were tested, and AZ31 seat parts caught fire and were hard to put out after the fuel fire was extinguished. SAE AIR6160 covers Mg in seats. | FAA Fire Safety Branch reports (TC-13/52 and others) | search snippets; FAA pages returned errors |
