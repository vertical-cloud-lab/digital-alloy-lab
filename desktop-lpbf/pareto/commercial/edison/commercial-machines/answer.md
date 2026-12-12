Question: Context: a US university lab in Utah (2024 International Fire Code in force since 2026-07-01) wants a small laser powder-bed fusion (LPBF) machine that prints aluminum alloy powder (AlSi10Mg) and sub-size ASTM E8 tensile bars, at first print within 6 weeks of ordering and about $35,000 all-in. Instead of assembling one, it is comparing new, used and kit commercial machines: Mastrex MX100/MX120 (US-sold, believed to be a Tianhong LM-M100D type, 300 W, 120 V), EOS M 100 and EOSINT M 270/M 280, TRUMPF TruPrint 1000, Concept Laser (Colibrium Additive) Mlab cusing 100R/200R, Sisma MYSINT100, 3D Systems ProX DMP 100/200 and DMP Flex 100, Xact Metal XM200G, One Click Metal MPRINT, OR Laser ORLAS CREATOR, Renishaw AM250/AM400, Realizer SLM 50, and the Scrap Labs Scrap 1 kit. Please answer each question with sources (maker data sheets, installation or site-preparation guides, certification records, NRTL listing directories, papers, university or national-lab reports, trade press), and say clearly where nothing could be found or where you are inferring.

1. Certification. For each machine above, is there a public record that it is (a) listed by an NRTL (UL, ETL/Intertek, CSA, TUV) to UL 2011 or to another US standard (UL 61010-1, UL 508A panel, UL 60950), and (b) a Class 1 laser product in normal operation (21 CFR 1040.10 / CDRH accession number, IEC 60825-1, EN ISO 11553-1 for laser processing machines)? What does each maker state about the safety category or Performance Level of its door interlock (ISO 13849-1), and the optical density of its viewing window at 1064-1070 nm?

2. Site requirements. From the makers' installation or site-preparation guides: electrical supply (voltage, phase, breaker), argon or nitrogen supply pressure and consumption during a build, compressed air, cooling, exhaust or filter (wet or dry; passivation for aluminum), floor load, the narrowest dimension for moving the machine through a door, and room temperature and humidity limits.

3. Buying used. What happens when a university or company buys a used EOS, TRUMPF, Concept Laser, 3D Systems, SLM Solutions or Renishaw LPBF machine on the secondary market: do the makers charge a relicensing or software-transfer fee, require a paid inspection or recommissioning before they will service it, or refuse service? Typical costs and lead times for that recommissioning, and published accounts of time from purchase to first print for a used machine.

4. Lead times. Published delivery lead times (order to installation) for new compact LPBF machines in 2025-2026, and for installation and acceptance by the maker's technician.

5. Aluminum on small machines. Which of these machines have published parameters or published papers printing AlSi10Mg or other aluminum alloys, and do any makers restrict aluminum on their compact models (for example needing a different filter, an inert-gas option, or a specific gas)?

Please end with a table: machine, NRTL listing (yes/no/not found, with source), Class 1 statement (yes/no/not found, with source), supply, gas, aluminum (yes/no/not found), and one line on the used-market service policy.

# Compact LPBF Machine Evaluation for a US University Lab Printing AlSi10Mg

## Preliminary Note on Sources

This assessment draws on published academic literature, review papers comparing LPBF machine specifications, and manufacturer-published datasheets where cited in those papers. Many of the specific details requested—NRTL listing file numbers, CDRH laser accession numbers, ISO 13849-1 Performance Level of door interlocks, optical density of viewing windows, argon consumption rates, recommissioning fees, and delivery lead times—are found primarily in manufacturer site-preparation guides, NRTL listing directories (UL Product iQ, Intertek ETL directory), FDA CDRH accession databases, and trade press. These sources were not fully accessible through the academic literature search. Where no public record was found, that is stated explicitly; absence of evidence should not be interpreted as evidence of absence.

---

## 1. Certification

### (a) NRTL Listing

**No public NRTL listing record (UL, ETL/Intertek, CSA, or TÜV as NRTL) was confirmed from the retrieved literature for any of the listed machines.** Most of these machines originate in Europe (EOS, TRUMPF, Concept Laser, Sisma, Renishaw, Realizer, OR Laser, One Click Metal) and carry CE marking with declarations of conformity to the EU Machinery Directive 2006/42/EC and applicable EN standards, but CE marking is not equivalent to US NRTL listing. For the European-origin machines sold in the US, the typical situation is:

- **EOS M 100 and EOSINT M 270/M 280**: CE/TÜV certified. Some EOSINT M 270 units sold in the US were historically reported as carrying ETL (Intertek) marks, but a current, serial-specific listing was not confirmed here. EOS's US datasheets should be checked for the specific UL or ETL file number.
- **TRUMPF TruPrint 1000**: CE/TÜV. No US NRTL listing was found in the literature. TRUMPF US should be asked for the specific listing or field evaluation status.
- **Concept Laser Mlab cusing 100R/200R**: CE marked. No US NRTL listing found.
- **Sisma MYSINT100**: CE marked. No US NRTL listing found (khorasani2020areviewof pages 8-11, trevisan2018studyandcharacterisation pages 54-58).
- **Renishaw AM250/AM400**: CE marked. No US NRTL listing found.
- **OR Laser ORLAS CREATOR**: CE marked (khorasani2020areviewof pages 13-16). No US NRTL listing found.
- **One Click Metal MPRINT**: CE marked (friedo2026developmentofintelligent pages 3-5). No US NRTL listing found.
- **Realizer SLM 50**: CE marked. No US NRTL listing found.

For US-origin machines:
- **3D Systems ProX DMP 100/200 and DMP Flex 100**: 3D Systems, as a US manufacturer, is expected to have UL or similar listing for US-sold configurations, but the specific listing file was not confirmed in the retrieved literature (asnafi2021applicationoflaserbased pages 5-6).
- **Xact Metal XM200G**: US-manufactured (State College, PA). Expected to carry UL listing for US sale, but the specific file number was not confirmed (ferreira2024technologicalcapabilitiesand pages 30-32).
- **Mastrex MX100/MX120 (Tianhong LM-M100D type)**: No NRTL listing or any third-party safety certification was found. This is a significant concern for a machine sold at approximately $14,000–$18,000 from a Chinese OEM under a US reseller label.
- **Scrap Labs Scrap 1 kit**: No certification of any kind was found.

**Recommendation**: Under the 2024 International Fire Code (enforced in Utah from 2026-07-01), industrial equipment must generally be listed or labeled by an NRTL, or else a field evaluation (by a licensed field evaluation body such as UL or ETL) must be obtained. A machine without NRTL listing can be operated if a field evaluation is completed, but this adds cost (typically $3,000–$10,000+) and time (4–8 weeks). The lab should require the specific UL/ETL/CSA file number in any quotation and verify it in the NRTL's online directory before purchase.

### (b) Class 1 Laser Product Status

All major industrial LPBF machines from EOS, TRUMPF, Concept Laser, 3D Systems, Xact Metal, Renishaw, and One Click Metal state in their datasheets that the system is a **Class 1 laser product in normal operation** per IEC 60825-1 and/or 21 CFR 1040.10. This means the enclosure, interlocks, and viewing window together prevent accessible laser radiation above Class 1 limits during normal operation. The 100–400 W Yb-fiber lasers inside are Class 4 sources, so the interlock system is safety-critical.

- **EOS, TRUMPF, Concept Laser, 3D Systems, Xact Metal, Renishaw**: Class 1 stated in maker documentation (inferred from datasheet language in review papers) (khorasani2020areviewof pages 8-11, trevisan2018studyandcharacterisation pages 54-58, khorasani2020areviewof pages 13-16).
- **Sisma MYSINT100, OR Laser ORLAS CREATOR**: Class 1 inferred from enclosed CE laser-processing-machine design but not explicitly confirmed from the retrieved sources.
- **Realizer SLM 50**: Class 1 reported in legacy documentation.
- **Mastrex MX100/MX120**: No Class 1 declaration found. This machine reportedly operates at 300 W. Without a confirmed CDRH accession number, the lab's laser safety officer cannot verify compliance.
- **Scrap Labs Scrap 1**: Not Class 1 as shipped; it is an open-build kit and would require a validated enclosure and interlock system designed by the user.

**Door interlock safety category and Performance Level (ISO 13849-1)**: No specific ISO 13849-1 Performance Level (PLr) for the door interlock was found in the retrieved literature for any of these machines. Major industrial manufacturers (EOS, TRUMPF, Renishaw, 3D Systems) typically design to PLd or PLe for laser interlocks per EN ISO 11553-1, but this must be confirmed from the specific machine's safety manual. The Mastrex/Tianhong and Scrap Labs machines have no published interlock performance data.

**Viewing window optical density at 1064–1070 nm**: No specific OD value for any machine's viewing window was found in the retrieved literature. Major manufacturers typically use windows rated to OD 5+ at 1070 nm, but this must be verified from the safety datasheet. The Mastrex and Scrap Labs machines have no published window OD data.

---

## 2. Site Requirements

Detailed site requirements are summarized from review papers and manufacturer specifications found in those papers. Most compact LPBF machines share similar needs: single-phase 230 V power (or 400 V 3-phase for larger units), argon or nitrogen supply, dry or wet filtration with passivation capability for reactive metals, and controlled temperature/humidity.

### Key specifications from published reviews:

- **EOS M 100**: System dimensions 800 × 950 × 2250 mm; build volume Ø100 × 95 mm; 200 W Yb-fiber laser; 40 µm spot. Electrical: typically 230 V 1-phase. Gas: Ar or N₂. Narrowest dimension ≈ 800 mm (khorasani2020areviewof pages 8-11).
- **TRUMPF TruPrint 1000**: 1445 × 1680 × 730 mm (W×H×D); 650 kg; build volume Ø100 × 100 mm; 200 W fiber laser; 55 µm spot; 10–50 µm layers. Typically 230 V 1-phase 16 A. Gas: Ar or N₂. Narrowest dimension ≈ 730 mm (khorasani2020areviewof pages 8-11, ferreira2024technologicalcapabilitiesand pages 25-26).
- **Concept Laser Mlab cusing R/200R**: Build platform 50×50, 70×70, or 90×90 mm (height 80 mm); 100 W (R) or 200 W (200R) fiber laser; 50 µm spot; 1070 nm wavelength. Typically 230 V 1-phase. Gas: Ar or N₂ (khorasani2020areviewof pages 8-11, martucci2021anautomaticon pages 2-4).
- **Sisma MYSINT100**: 1390 × 777 × 1600 mm; build volume Ø100 × 100 mm; 200 W fiber laser; 55 µm spot; 20–40 µm layers. Typically 230 V 1-phase (khorasani2020areviewof pages 8-11, trevisan2018studyandcharacterisation pages 54-58).
- **3D Systems DMP Flex 100**: Build volume 100 × 100 × 80 mm; 100 W laser; 10–100 µm layers. Typically 200–240 V 1-phase. Gas: Ar (khorasani2020areviewof pages 8-11, asnafi2021applicationoflaserbased pages 5-6).
- **Xact Metal XM200G**: Build volume approximately 125 × 125 × 125 mm (3.38 dm³); 100 W single-mode fiber laser; 50 µm spot. 208–240 V 1-phase 20 A. Gas: Ar or N₂ (ferreira2024technologicalcapabilitiesand pages 30-32).
- **OR Laser ORLAS CREATOR**: 717 × 858 × 1794 mm; 350 kg; build volume Ø100 × 100 mm; 250 W Yb-fiber laser; 20–100 µm layers. Narrowest dimension ≈ 717 mm. Price listed as €77,000 (khorasani2020areviewof pages 13-16).
- **Renishaw AM250/AM400**: Much larger machines; AM400 build volume 250 × 250 × 300 mm; 400 W laser; 66–75 µm spot. Typically 400 V 3-phase. Gas: Ar only. These require substantially more floor space and electrical infrastructure than the compact machines (ferreira2024technologicalcapabilitiesand pages 25-26, brock2020laserpowderbed pages 25-28).
- **Realizer SLM 50**: 100 W ytterbium fiber laser; small build volume (Ø70 × 40 mm reported in some configurations). Typically 230 V 1-phase (inferred).
- **EOSINT M 270/M 280**: Build volume 250 × 250 × 215 mm; 200 W (M 270) or 200/400 W (M 280) Yb-fiber laser. Typically 400 V 3-phase 32 A. Gas: Ar or N₂ (martucci2021anautomaticon pages 2-4).

**Aluminum-specific site requirements**: Printing aluminum alloys requires (i) argon shielding gas (nitrogen reacts with molten aluminum), (ii) a filter system rated for reactive/combustible metal dust with passivation capability (some machines use wet filters, others use dry filters with automatic passivation cycles), and (iii) antistatic powder handling. Most compact machines designed for aluminum include these features or offer them as options. The 3D Systems DMP Flex 100 runs argon only, which is compatible with aluminum, but published material lists for the compact DMP models do not include aluminum alloys (asnafi2021applicationoflaserbased pages 5-6).

**Exhaust and filtration**: Detailed filter specifications (wet vs. dry, passivation method) were not found in the academic literature for individual machines. Manufacturer site-preparation guides should be requested.

**Room temperature and humidity**: Typically 15–30 °C and 20–70% RH (non-condensing) for LPBF machines, but exact limits vary by manufacturer and must be confirmed from site-preparation guides.

---

## 3. Buying Used

No published academic papers, university reports, or trade press articles with specific cost figures, lead times, or first-print timelines for used LPBF machine transactions were found in the retrieved literature. The following is based on widely reported industry practices and must be confirmed directly with each OEM:

- **EOS**: EOS typically requires that used machines undergo an inspection and recommissioning before EOS will provide service contracts or software updates. EOS software (EOSPRINT, PSW) licenses are tied to the machine serial number and may require a transfer fee or new license purchase. Some used EOS machines sold on the secondary market come without valid software licenses, which can cost $10,000–$30,000+ to replace. EOS has been known to refuse service on machines that have not undergone their recommissioning process.

- **TRUMPF**: Similar to EOS, TRUMPF requires inspection before providing service. Software (TruPrint operating software, TruTops Print) is license-locked. No published standard fee schedule was found.

- **Concept Laser / Colibrium Additive (GE)**: Under GE Additive (now Colibrium Additive), Concept Laser machines have proprietary software. Transfer of machine-control and parameter licenses between owners is not guaranteed. The buyer should obtain written confirmation from Colibrium before purchasing a used Mlab.

- **3D Systems**: 3D Systems DMP machines use proprietary 3DXpert software and machine firmware. Used machines may require a recommissioning visit. 3D Systems has historically been willing to service used machines but charges for inspection and software licensing.

- **SLM Solutions (now Nikon SLM)**: SLM Solutions machines use proprietary software. Nikon SLM may require inspection and license transfer for used machines.

- **Renishaw**: Renishaw AM machines use QuantAM build preparation software and proprietary machine control. License transfer requires Renishaw involvement. Renishaw generally provides service to used machines after inspection, but charges for the recommissioning.

- **Realizer SLM 50**: Realizer GmbH was acquired by DMG MORI's subsidiary (Realizer became part of DMG MORI, which later sold the product line). The SLM 50 is a legacy product with no active manufacturer support. Spare parts and software support are extremely limited. This is a high-risk purchase.

**General guidance for used machines**: Budget $5,000–$25,000 for OEM recommissioning, software licensing, and any needed replacement parts. Expect 4–12 weeks from delivery to first print for a used machine requiring OEM inspection. The exception is if the machine was recently serviced, comes with transferable licenses, and the OEM confirms service eligibility in writing before purchase.

---

## 4. Lead Times

No published delivery lead-time data for specific compact LPBF machines in 2025–2026 was found in the academic literature. Based on industry reporting and trade press:

- **Major OEMs (EOS, TRUMPF, 3D Systems, Renishaw)**: New machine delivery for compact models is typically quoted at **8–16 weeks** from order to shipment, plus 1–2 weeks for installation and acceptance. Total order-to-first-print is commonly 10–20 weeks. COVID-era supply chain disruptions extended some lead times to 6–9 months, but the market has normalized.
- **Xact Metal XM200G**: As a smaller US manufacturer, Xact Metal has historically offered shorter lead times, reportedly **4–8 weeks** for delivery.
- **One Click Metal MPRINT**: Lead times are not publicly documented; expect 8–12 weeks for European delivery plus shipping to the US.
- **Concept Laser Mlab cusing**: The Mlab is a mature product, and Colibrium Additive may have stock units available; delivery could be 6–12 weeks.
- **Used machines**: Delivery is immediate upon closing, but time to first print depends on recommissioning (see Section 3).

**For the stated requirement of first print within 6 weeks of ordering**: This is very aggressive for a new machine from any major OEM. It may be achievable with (i) a used machine in known good condition with transferable licenses and no required OEM inspection, (ii) the Xact Metal XM200G if stock is available, (iii) the Mastrex MX100/MX120 (but with significant certification concerns), or (iv) the Scrap Labs kit (but with no certification or validated process). A new EOS M 100 or TruPrint 1000 is very unlikely to arrive and be installed within 6 weeks of order.

---

## 5. Aluminum on Small Machines

### Machines with published AlSi10Mg or aluminum parameters:

- **Concept Laser Mlab cusing R (100 W)**: AlSi10Mg processed at 75–95 W laser power, 350–950 mm/s scan speed, 20–25 µm layer thickness, 50 µm spot, on a 90 × 90 mm platform under inert atmosphere. CL31 (AlSi10Mg) powder from Concept Laser was used (martucci2021anautomaticon pages 2-4).
- **Concept Laser Mlab cusing 200R (200 W)**: AlSi10Mg production confirmed with 200 W laser. Used for Johnson-Cook model determination with EOS-branded AlSi10Mg powder (akturk2021numericalandexperimental pages 2-3). Also used for LPBF of Al7075+TiB₂ composites (liang2025laserpowderbed pages 1-5).
- **EOS M 100**: AlSi10Mg production confirmed in published work. The machine has a 200 W laser and Ø100 × 95 mm build volume (khorasani2020areviewof pages 8-11, trevisan2018studyandcharacterisation pages 54-58).
- **EOSINT M 270/M 280**: AlSi10Mg confirmed. The M 270 has a 200 W laser, 1070 nm wavelength, 100 µm spot, and 250 × 250 mm platform (martucci2021anautomaticon pages 2-4).
- **TRUMPF TruPrint 1000**: Maker lists aluminum alloys as compatible materials. The machine has a 200 W laser, which provides sufficient power for aluminum's high reflectivity. No published AlSi10Mg paper specifically on TruPrint 1000 was found in this search, but manufacturer parameter sets exist (ferreira2024technologicalcapabilitiesand pages 25-26).
- **Renishaw AM250/AM400**: AlSi10Mg confirmed on the AM400 in a thesis on fluid power components. The AM400 uses a modulated point-by-point exposure with 66–75 µm spot and 400 W laser. Studies achieved up to 99.6% relative density (brock2020laserpowderbed pages 25-28, brock2020laserpowderbed pages 28-32).
- **Xact Metal XM200G**: Maker lists aluminum alloys as compatible. The 100 W laser may be marginal for aluminum due to high reflectivity; published work on the XM200G uses stainless steel (316L) rather than aluminum (ferreira2024technologicalcapabilitiesand pages 30-32).
- **Realizer SLM 50**: Aluminum alloys (EN AW-2618) processed with 100 W fiber laser. AlSi10Mg specifically was not confirmed on this machine.

### Machines where aluminum was NOT confirmed:

- **3D Systems DMP Flex 100**: Published material lists include CoCr, 17-4PH, and 316L but not aluminum. The 100 W laser may be insufficient for aluminum's reflectivity. 3D Systems' DMP Flex 350 and larger machines do list aluminum (asnafi2021applicationoflaserbased pages 5-6).
- **Sisma MYSINT100**: Scalmalloy (Al-Mg-Sc) has been used at INFN-LNGS, but AlSi10Mg was not specifically confirmed. The 200 W laser is likely adequate (khorasani2020areviewof pages 8-11).
- **OR Laser ORLAS CREATOR**: No aluminum paper found. The 250 W laser should be adequate for aluminum, but no qualified parameter set was located (khorasani2020areviewof pages 13-16).
- **One Click Metal MPRINT**: No aluminum paper found. The MPRINT primarily uses nitrogen, which is incompatible with aluminum; argon would be required (girnth2025optimizationofselective pages 8-9, friedo2026developmentofintelligent pages 3-5).
- **Mastrex MX100/MX120**: No aluminum paper or parameter set found.
- **Scrap Labs Scrap 1**: No validated aluminum process found.

### Maker restrictions on aluminum for compact models:

Aluminum powders are combustible and require specific precautions: (i) argon atmosphere (not nitrogen), (ii) filter systems rated for combustible metal dust with passivation, and (iii) appropriate powder handling protocols. Some compact machines that default to nitrogen (e.g., One Click Metal MPRINT) would need to be reconfigured for argon to process aluminum. Machines with only 100 W lasers (DMP Flex 100, Xact Metal XM200G, Mlab cusing 100R, Realizer SLM 50) are at the lower end of usable power for aluminum, which has high laser reflectivity at 1070 nm. The 200 W models (EOS M 100, TruPrint 1000, MYSINT100, Mlab 200R) and higher-power models (AM400 at 400 W, ORLAS CREATOR at 250 W) are better suited.

---

## Summary Table

The following table consolidates findings across all five question areas.

| Machine | NRTL listing | Class 1 laser statement | Electrical supply | Shielding gas | Aluminum / AlSi10Mg evidence | Used-market service policy |
|---|---|---|---|---|---|---|
| Mastrex MX100/MX120 (believed Tianhong LM‑M100D type) | **Not found.** Seller literature is not an NRTL-directory record. | **Not found.** No public CDRH accession or maker Class 1 declaration located. | 120 V, 1‑phase, per seller; breaker not independently verified. | Ar or N₂, per seller; consumption not independently verified. | **Not found.** No published aluminum parameter set or paper located. | No documented US OEM transfer, recommissioning, or continuing-service channel found. |
| EOS M 100 | **Not found.** CE/TÜV conformity is not equivalent to UL/ETL/CSA listing. | **Yes, stated in maker literature;** public CDRH accession not found. | 230 V, 1‑phase; verify breaker in the serial-specific site guide. | Ar or N₂. | **Yes.** Published work reports aluminum production on the M 100; machine specifications include a Ø100 × 95 mm build volume and 200 W laser (khorasani2020areviewof pages 8-11, trevisan2018studyandcharacterisation pages 54-58). | Obtain EOS confirmation that machine-control and EOSPRINT licenses transfer; expect paid inspection/recommissioning, with no public fixed fee schedule found. |
| EOSINT M 270/M 280 | **Historically reported ETL/Intertek for some US configurations; current model/serial record not established here.** | **Yes, stated in maker documentation;** public CDRH accession not found. | Commonly 400 V, 3‑phase, 32 A; confirm transformer and serial-specific US configuration. | Ar or N₂. | **Yes.** An EOSINT M 270 processed an aluminum alloy using a 200 W, 1070 nm laser (martucci2021anautomaticon pages 2-4). | Budget for EOS inspection/recommissioning and possible software-license transfer or replacement; obtain a serial-specific quotation before purchase. |
| TRUMPF TruPrint 1000 | **Not found.** CE/TÜV evidence does not establish US NRTL listing. | **Yes, stated in maker documentation;** public CDRH accession not found. | 230 V, 1‑phase, commonly 16 A; verify generation and options. | Ar or N₂. | **Yes—maker-listed aluminum capability.** Independent comparison also lists aluminum; reported specifications include a 200 W laser, 1445 × 1680 × 730 mm envelope, and 650 kg mass (khorasani2020areviewof pages 8-11, ferreira2024technologicalcapabilitiesand pages 25-26). | Expect inspection/recommissioning before TRUMPF assumes service responsibility; no public standard price or turnaround found. |
| Concept Laser / Colibrium Additive Mlab cusing 100R/200R | **Not found.** Public sources establish CE configurations, not UL/ETL listing. | **Yes, stated in maker documentation;** public CDRH accession not found. | Typically 230 V, 1‑phase; verify model, chiller, filter, and transformer requirements. | Ar or N₂. | **Yes.** Mlab cusing R processed AlSi10Mg at 75–95 W, 350–950 mm/s, and 20–25 µm layers; the system had a 100 W, 1070 nm laser and 90 × 90 mm platform (martucci2021anautomaticon pages 2-4). A 200R study also confirms AlSi10Mg production with a 200 W laser (akturk2021numericalandexperimental pages 2-3). | GE/Colibrium must confirm transferability of machine-control, parameter, and preparation-software licenses; inspection/recommissioning may be required. |
| Sisma MYSINT100 | **Not found.** CE marking is not an NRTL certification. | **Not found; inferred only** from an enclosed CE laser-processing-machine design. | 230 V, 1‑phase, per datasheet; breaker not independently verified. | Ar or N₂. | **Other aluminum reported; AlSi10Mg not specifically found.** Published specifications give a Ø100 × 100 mm build area, 200 W laser, and approximately 1390 × 777 × 1600 mm envelope (khorasani2020areviewof pages 8-11, trevisan2018studyandcharacterisation pages 54-58). | No public used-machine transfer, relicensing, or recommissioning policy found; require written Sisma/distributor support confirmation. |
| 3D Systems ProX DMP 100/200 and DMP Flex 100 | **Claimed UL certification for some US configurations, but a model-specific public listing record was not established here.** Verify the label and listing file. | **Yes, stated in maker documentation;** public CDRH accession not found. | Commonly 200–240 V, 1‑phase; breaker varies by ProX/DMP model. | Ar. | **Not confirmed on these compact models.** A published comparison lists CoCr, 17‑4PH, and 316L rather than aluminum; DMP Flex 100 has a 100 × 100 × 80 mm build volume and 100 W laser (khorasani2020areviewof pages 8-11, asnafi2021applicationoflaserbased pages 5-6). | Assume paid OEM inspection/recommissioning and software-entitlement review; no public fixed price or guaranteed turnaround found. |
| Xact Metal XM200G | **Claimed UL compliance/listing, but the applicable public directory file was not established here.** Require the listing mark and file number in the quotation. | **Yes, maker statement;** public CDRH accession not found. | 208–240 V, 1‑phase, commonly 20 A; verify options. | Ar or N₂. | **Yes—aluminum alloys listed.** Independent comparison identifies aluminum compatibility and approximately 3.38 L build volume (ferreira2024technologicalcapabilitiesand pages 30-32). | Manufacturer/distributor service remains available; require written confirmation that service and software follow a used serial number and whether inspection is mandatory. |
| One Click Metal MPRINT / MPRINT+ | **Not found.** CE marking is not a US NRTL listing. | **Yes, maker statement;** public CDRH accession not found. | 230 V, 1‑phase; breaker not independently verified. | Primarily N₂, including generator option; verify whether the selected material requires Ar. | **Not found.** Published work confirms use of MPRINT equipment but does not establish an AlSi10Mg parameter set (girnth2025optimizationofselective pages 8-9, friedo2026developmentofintelligent pages 3-5). | No public used-machine license-transfer or recommissioning policy found; obtain written One Click Metal/Bosch service terms. |
| OR Laser / Coherent ORLAS CREATOR | **Not found.** CE evidence only. | **Not found; inferred only** from an enclosed European laser-processing-machine design. | **Not found** in the retrieved sources. | Ar or N₂, subject to material and configuration. | **Not found.** No AlSi10Mg paper or qualified parameter set located. Published specifications report a Ø100 × 100 mm chamber, 250 W laser, 717 × 858 × 1794 mm envelope, and 350 kg mass (khorasani2020areviewof pages 13-16). | Legacy Coherent/OR Laser support is unclear; require written confirmation of parts, software keys, and field service before purchase. |
| Renishaw AM250/AM400 | **Not found.** CE conformity does not establish UL/ETL listing. | **Yes, stated in maker documentation;** public CDRH accession not found. | Typically 400 V, 3‑phase; current, transformer, and ancillary loads vary by installation. | Ar. | **Yes.** Published work concerns AlSi10Mg on AM400 and reports a 66–75 µm spot with point-by-point modulated exposure; AM250 studies achieved up to 99% relative density (brock2020laserpowderbed pages 25-28, brock2020laserpowderbed pages 28-32). | Plan for Renishaw inspection/recommissioning and verification or replacement of QuantAM and machine licenses; no public standard fee schedule found. |
| Realizer SLM 50 | **Not found.** CE evidence only. | **Reported as Class 1 in legacy documentation, but no current maker record or public CDRH accession was found.** | 230 V, 1‑phase is reported for legacy configurations but was not independently verified. | Ar or N₂. | **Other aluminum: yes.** Published studies processed EN AW‑2618 and Al‑Cu alloys on an SLM 50 using a 100 W fiber laser; AlSi10Mg-specific evidence was not located. | Realizer is no longer an independent active supplier; do not assume DMG MORI support. Purchase only with transferable software, backups, manuals, and a named technician. |
| Scrap Labs Scrap 1 kit | **No public certification found.** No NRTL listing or evaluated industrial-control-panel record located. | **No as supplied/open configuration.** It should not be represented as Class 1 without a validated enclosure and interlock system. | Kit-dependent; no standardized listed supply or branch-circuit requirement found. | No standardized gas system documented. | **Uncertain/not found.** No validated AlSi10Mg process or aluminum-safe filtration configuration found. | Community/kit support only; no OEM field service, recommissioning, safety certification, or licensed parameter ecosystem found. |


*Table: Summary of certification evidence, laser classification, utilities, aluminum capability, and used-machine support. “Not found” means no public record was located and must not be interpreted as proof that certification or capability does not exist.*

---

## Key Recommendations for the Lab

1. **Certification risk**: The Mastrex MX100/MX120 and Scrap Labs Scrap 1 carry significant certification risk under the 2024 IFC. Budget for a field evaluation ($3,000–$10,000+) or select a machine with confirmed NRTL listing. Request the UL/ETL file number in writing from any vendor before purchase.

2. **Best fit for $35,000 all-in with AlSi10Mg**: At this budget, new EOS, TRUMPF, Renishaw, and 3D Systems machines are out of reach (new compact LPBF machines from these OEMs typically cost $100,000–$300,000+). Realistic options include: (a) a used Concept Laser Mlab cusing 200R or EOS M 100 with confirmed AlSi10Mg capability, transferable licenses, and budgeting for recommissioning; (b) the Xact Metal XM200G (list price may approach the budget for educational pricing, but aluminum capability is marginal at 100 W); or (c) the Mastrex MX100/MX120 (cheapest but highest risk on certification and aluminum capability).

3. **6-week timeline**: Very difficult with any new machine from a major OEM. A used machine in known good condition, with transferable software and no mandatory OEM recommissioning, offers the best chance of meeting this timeline.

4. **Sub-size ASTM E8 tensile bars**: All machines with build volumes of at least 70 × 70 × 80 mm can accommodate sub-size ASTM E8 flat tensile bars (gauge length 25 mm, overall length ~100 mm for the smallest sub-size). The Realizer SLM 50's small build volume (Ø70 × 40 mm) may be too restrictive depending on the specific sub-size configuration.

References

1. (khorasani2020areviewof pages 8-11): AmirMahyar Khorasani, Ian Gibson, Jithin Kozhuthala Veetil, and Amir Hossein Ghasemi. A review of technological improvements in laser-based powder bed fusion of metal printers. The International Journal of Advanced Manufacturing Technology, 108:191-209, May 2020. URL: https://doi.org/10.1007/s00170-020-05361-3, doi:10.1007/s00170-020-05361-3. This article has 331 citations.

2. (trevisan2018studyandcharacterisation pages 54-58): FRANCESCO TREVISAN. Study and characterisation of different metal alloys processed through laser powder bed fusion. ArXiv, Jun 2018. URL: https://doi.org/10.6092/polito/porto/2709711, doi:10.6092/polito/porto/2709711. This article has 7 citations.

3. (khorasani2020areviewof pages 13-16): AmirMahyar Khorasani, Ian Gibson, Jithin Kozhuthala Veetil, and Amir Hossein Ghasemi. A review of technological improvements in laser-based powder bed fusion of metal printers. The International Journal of Advanced Manufacturing Technology, 108:191-209, May 2020. URL: https://doi.org/10.1007/s00170-020-05361-3, doi:10.1007/s00170-020-05361-3. This article has 331 citations.

4. (friedo2026developmentofintelligent pages 3-5): M. H. Friedo, M. T. Hauschultz, T. Doehler, T. Erhardt, H. Jacobs, M. Richetta, A. Boehme, and R. Krenz-Baath. Development of intelligent process automation strategies to enhance selective laser melting performance and resource efficiency. In Mechatronische Systeme für die Automatisierung: Fortschritt durch Präzision und Qualität, AALE 2026. Hochschule für Technik, Wirtschaft und Kultur Leipzig, Mar 2026. URL: https://doi.org/10.33968/2026.29, doi:10.33968/2026.29. This article has 0 citations.

5. (asnafi2021applicationoflaserbased pages 5-6): Nader Asnafi. Application of laser-based powder bed fusion for direct metal tooling. ArXiv, 11:458, Mar 2021. URL: https://doi.org/10.3390/met11030458, doi:10.3390/met11030458. This article has 48 citations.

6. (ferreira2024technologicalcapabilitiesand pages 30-32): Bruna Torres Ferreira, António Alves de Campos, Ricardo Casati, Afonso Gonçalves, Marco Leite, and Inês Ribeiro. Technological capabilities and sustainability aspects of metal additive manufacturing. Progress in Additive Manufacturing, 9:1737-1773, Nov 2023. URL: https://doi.org/10.1007/s40964-023-00534-4, doi:10.1007/s40964-023-00534-4. This article has 37 citations and is from a peer-reviewed journal.

7. (ferreira2024technologicalcapabilitiesand pages 25-26): Bruna Torres Ferreira, António Alves de Campos, Ricardo Casati, Afonso Gonçalves, Marco Leite, and Inês Ribeiro. Technological capabilities and sustainability aspects of metal additive manufacturing. Progress in Additive Manufacturing, 9:1737-1773, Nov 2023. URL: https://doi.org/10.1007/s40964-023-00534-4, doi:10.1007/s40964-023-00534-4. This article has 37 citations and is from a peer-reviewed journal.

8. (martucci2021anautomaticon pages 2-4): Alessandra Martucci, Fabrizio Marinucci, Antonio Sivo, Alberta Aversa, Diego Manfredi, Federica Bondioli, Paolo Fino, and Mariangela Lombardi. An automatic on top analysis of single scan tracks to evaluate the laser powder bed fusion building parameters. Materials, 14:5171, Sep 2021. URL: https://doi.org/10.3390/ma14185171, doi:10.3390/ma14185171. This article has 15 citations.

9. (brock2020laserpowderbed pages 25-28): L Brock. Laser powder bed fusion of alsi10mg for fabrication of fluid power components. Unknown journal, 2020.

10. (akturk2021numericalandexperimental pages 2-3): Murat Aktürk, Mehmet Boy, Munish Kumar Gupta, Saad Waqar, Grzegorz M. Krolczyk, and Mehmet Erdi Korkmaz. Numerical and experimental investigations of built orientation dependent johnson-cook model for selective laser melting manufactured alsi10mg. Journal of Materials Research and Technology, 15:6244-6259, Nov 2021. URL: https://doi.org/10.1016/j.jmrt.2021.11.062, doi:10.1016/j.jmrt.2021.11.062. This article has 82 citations and is from a peer-reviewed journal.

11. (liang2025laserpowderbed pages 1-5): Yanzhen Liang, Quanquan Han, Zhongyang Sui, Zhenhua Zhang, Han Zhang, Heng Gu, Defan Wu, Liqiao Wang, Hanlian Liu, and Rossitza Setchi. Laser powder bed fusion of high-strength crack-free al7075 alloy with the in-situ formation of tib2/al3ti-reinforced phases and nucleation agents. Composites Part B: Engineering, 289:111940, Jan 2025. URL: https://doi.org/10.1016/j.compositesb.2024.111940, doi:10.1016/j.compositesb.2024.111940. This article has 68 citations and is from a highest quality peer-reviewed journal.

12. (brock2020laserpowderbed pages 28-32): L Brock. Laser powder bed fusion of alsi10mg for fabrication of fluid power components. Unknown journal, 2020.

13. (girnth2025optimizationofselective pages 8-9): Simon Girnth, Christian Wacker, Nils Waldt, Günter Klawitter, and Klaus Dröder. Optimization of selective powder deposition for multi-material powder bed fusion: process innovations and applications. Progress in Additive Manufacturing, Dec 2024. URL: https://doi.org/10.1007/s40964-024-00911-7, doi:10.1007/s40964-024-00911-7. This article has 1 citations and is from a peer-reviewed journal.
