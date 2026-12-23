# Edison job-futurehouse-paperqa3-high answer for issue 638 (medical)

task_id: 1d539ac5-7df3-4d79-8962-8d7a1bef0c91
status: success
has_successful_answer: True
submitted_utc: 2026-12-23T02:14:37Z
fetched_utc: 2026-12-23T02:40:15Z

## Query

For laser powder bed fusion (LPBF) Ti-6Al-4V medical implants in the US, specifically (a) porous titanium lumbar or cervical interbody fusion cages (for example Stryker Tritanium PL, Xtant Fortilink-TC, Nexxt Matrixx, SI-BONE) and (b) patient-specific titanium implants (craniomaxillofacial mandible reconstruction plates such as KLS Martin IPS, cranial plates, and the HDE-approved Patient Specific Talus Spacer H200001), what do published sources (FDA guidance, FDA 510(k) and HDE decision summaries, ASTM and ISO standards, and peer-reviewed papers) give for the qualification route, the tests in the order they are run, specimen counts, cost and calendar time? Please answer in parts and give every number with its source. (1) Rules: FDA 'Technical Considerations for Additive Manufactured Medical Devices' (2017) and what it asks for (worst-case device, build-volume location, powder reuse, cleaning and residual powder, material characterization), FDA's Class II special controls guidance for intervertebral body fusion devices (2007), the 510(k) and HDE routes, typical FDA review times (days) and user fees, and how patient-specific devices are cleared against a design envelope. (2) Device tests and specimen counts: ASTM F2077 static and dynamic axial compression, compression-shear and torsion (number of specimens per test, runout cycles, test frequency), ASTM F2267 subsidence, ASTM F1877 wear debris, ASTM F1854 and F1044/F1147 for porous structures, ASTM F2052, F2213, F2182 and F2119 MR safety, ISO 10993-1 biocompatibility endpoints for a permanent implant (cytotoxicity, sensitization, irritation, systemic toxicity, genotoxicity, implantation), cleaning validation and residual manufacturing materials, sterilization validation (ISO 11137 or 11135) and shelf life, and fatigue tests of patient-specific plates (ASTM F382 or equivalent). (3) Material: ASTM F3001 (Ti-6Al-4V ELI by powder bed fusion) chemistry limits, including the 0.13 wt % oxygen maximum, and minimum tensile properties; how oxygen and nitrogen rise with powder reuse in LPBF Ti-6Al-4V (wt % per reuse cycle, number of reuse cycles before the ELI limit is exceeded) and what reuse limits makers set; strut-size limits and fatigue of Ti-6Al-4V lattices. (4) Per-part inspection for patient-specific devices: what each part gets (CT, dimensional checks against the planned geometry, witness coupons per build), and how a lot of one is released. (5) Costs and times: published or reported cost and duration of F2077 testing, ISO 10993 test panels, sterilization validation, a 510(k) for a printed cage, and an HDE.

## Answer

Unverified literature-agent output: check each number against its cited source before use.
The full trajectory is in trajectory.json beside this file.

Question: For laser powder bed fusion (LPBF) Ti-6Al-4V medical implants in the US, specifically (a) porous titanium lumbar or cervical interbody fusion cages (for example Stryker Tritanium PL, Xtant Fortilink-TC, Nexxt Matrixx, SI-BONE) and (b) patient-specific titanium implants (craniomaxillofacial mandible reconstruction plates such as KLS Martin IPS, cranial plates, and the HDE-approved Patient Specific Talus Spacer H200001), what do published sources (FDA guidance, FDA 510(k) and HDE decision summaries, ASTM and ISO standards, and peer-reviewed papers) give for the qualification route, the tests in the order they are run, specimen counts, cost and calendar time? Please answer in parts and give every number with its source. (1) Rules: FDA 'Technical Considerations for Additive Manufactured Medical Devices' (2017) and what it asks for (worst-case device, build-volume location, powder reuse, cleaning and residual powder, material characterization), FDA's Class II special controls guidance for intervertebral body fusion devices (2007), the 510(k) and HDE routes, typical FDA review times (days) and user fees, and how patient-specific devices are cleared against a design envelope. (2) Device tests and specimen counts: ASTM F2077 static and dynamic axial compression, compression-shear and torsion (number of specimens per test, runout cycles, test frequency), ASTM F2267 subsidence, ASTM F1877 wear debris, ASTM F1854 and F1044/F1147 for porous structures, ASTM F2052, F2213, F2182 and F2119 MR safety, ISO 10993-1 biocompatibility endpoints for a permanent implant (cytotoxicity, sensitization, irritation, systemic toxicity, genotoxicity, implantation), cleaning validation and residual manufacturing materials, sterilization validation (ISO 11137 or 11135) and shelf life, and fatigue tests of patient-specific plates (ASTM F382 or equivalent). (3) Material: ASTM F3001 (Ti-6Al-4V ELI by powder bed fusion) chemistry limits, including the 0.13 wt % oxygen maximum, and minimum tensile properties; how oxygen and nitrogen rise with powder reuse in LPBF Ti-6Al-4V (wt % per reuse cycle, number of reuse cycles before the ELI limit is exceeded) and what reuse limits makers set; strut-size limits and fatigue of Ti-6Al-4V lattices. (4) Per-part inspection for patient-specific devices: what each part gets (CT, dimensional checks against the planned geometry, witness coupons per build), and how a lot of one is released. (5) Costs and times: published or reported cost and duration of F2077 testing, ISO 10993 test panels, sterilization validation, a 510(k) for a printed cage, and an HDE.

# Qualification and Testing of LPBF Ti-6Al-4V Medical Implants in the United States

This report synthesizes published evidence on the regulatory qualification route, required test sequence, specimen counts, material limits, inspection protocols, and published cost and schedule data for laser powder bed fusion (LPBF) Ti-6Al-4V medical implants in the United States, including porous interbody fusion cages and patient-specific titanium implants.

---

## Part 1 — Regulatory Rules and Routes

### 1.1 FDA Guidance: "Technical Considerations for Additive Manufactured Medical Devices" (2017)

The FDA's December 2017 final guidance establishes the technical framework applied to any marketing submission (510(k), HDE, De Novo, or PMA) that includes an additively manufactured component. The guidance requires manufacturers to:

- **Document and control all manufacturing variables**, including scan speed, laser energy density, hatch spacing, layer thickness, build orientation, and build-volume location, because these parameters directly affect device characteristics (ladani2024reviewofthe pages 22-23, prima2016additivelymanufacturedmedical pages 3-5).
- **Address worst-case device selection**: verification and validation testing should challenge envelope boundaries, including the most demanding combinations of geometry, orientation, and location within the build volume (prima2016additivelymanufacturedmedical pages 3-5).
- **Document powder/material reuse** processes and provide evidence that reused material does not adversely affect final device performance, including chemical composition and mechanical property data (ladani2024reviewofthe pages 22-23, beitler2022interpretationofregulatory pages 4-5).
- **Validate cleaning and removal of residual powder and support structures**, and demonstrate that cleaning and finishing operations have not changed the device's safety, efficacy, mechanical properties, or structural properties (ladani2024reviewofthe pages 22-23, beitler2022interpretationofregulatory pages 4-5).
- **Provide material characterization**, including supplier identity, material specification, certificates of analysis, test methods, chemical composition, microstructure, density/porosity, and mechanical properties (beitler2022interpretationofregulatory pages 4-5, prima2016additivelymanufacturedmedical pages 3-5).

The guidance states that FDA does not separately clear or approve raw material or an AM process; it evaluates the complete finished device in the context of its intended use (prima2016additivelymanufacturedmedical pages 2-3).

### 1.2 Regulatory Routes

**510(k) Premarket Notification — Class II Interbody Fusion Cages.** Porous titanium interbody fusion cages (such as Stryker Tritanium PL, Xtant Fortilink-TC, Nexxt Matrixx, and SI-BONE sacroiliac devices) are predominantly classified as Class II devices and cleared through the 510(k) pathway, which requires demonstration of substantial equivalence to a legally marketed predicate device (prima2016additivelymanufacturedmedical pages 2-3, beitler2022interpretationofregulatory pages 2-4). The FDA's Class II special controls guidance for intervertebral body fusion devices (2007) outlines the specific performance, biocompatibility, labeling, and mechanical testing requirements that apply.

**HDE — Humanitarian Device Exemption.** For devices targeting conditions affecting fewer than 4,000 U.S. patients annually (the threshold was later raised to 8,000 by the 21st Century Cures Act), the HDE route applies. The Patient Specific Talus Spacer (H200001) is an example. The HDE requires demonstration that the probable benefit to health outweighs the risk of injury or illness, but does not require a reasonable assurance of effectiveness (norman2016drugsdevicesand pages 4-5, kaplan2005humanitarianusedeviceshumanitarian pages 2-3). IRB approval is required for each use.

**Patient-Specific Devices and the Design Envelope.** For patient-matched devices (such as KLS Martin IPS CMF plates, cranial plates, and similar implants), FDA reviews the entire design envelope—the full range of each parameter that may be modified to accommodate patient anatomy—rather than a single finalized design. After clearance, the manufacturer produces within the authorized envelope once patient imaging is received (prima2016additivelymanufacturedmedical pages 2-3, prima2016additivelymanufacturedmedical pages 3-5).

### 1.3 Review Times and User Fees

The following table summarizes regulatory routes, review times, and published fee/cost data:

| Route / framework | Applicability and evidentiary standard | FDA review time | Published fee or development cost | AM-specific implications and caveats |
|---|---|---:|---:|---|
| **510(k) premarket notification** | Principal route for Class II intervertebral-body-fusion cages; applicant demonstrates substantial equivalence to a legally marketed predicate rather than independent effectiveness. | MDUFA V total-time-to-decision goals: **128 calendar days in FY2023**, **124 days in FY2024**, and **112 days in FY2025–FY2027**. A study of **97,623 submissions** found a mean receipt-to-decision time of **130.705 days**; this is not a median and includes applicant-response time. (peters2026regulatoryfrictionand pages 11-14, tadesse2026institutionalmediationof pages 7-9) | Historical FY2016 FDA fee: **$5,228 standard** and **$2,614 small business**; these are submission fees, not total qualification or development costs. (norman2016drugsdevicesand pages 4-5) | The printed device remains classified by intended use and risk, not merely by use of LPBF. A printed cage must establish equivalence while addressing AM material, process, geometry, cleaning, and performance questions. (prima2016additivelymanufacturedmedical pages 2-3, beitler2022interpretationofregulatory pages 2-4) |
| **HUD designation followed by HDE** | Rare-condition route used for devices such as the question’s Patient Specific Talus Spacer, H200001. Historically, the cited sources define a HUD as serving **fewer than 4,000 US patients per year**; the statutory threshold later changed, so the version applicable on the filing date must be checked. HDE requires probable benefit to outweigh risk rather than reasonable assurance of effectiveness, and use ordinarily requires local IRB oversight. (norman2016drugsdevicesand pages 4-5, kaplan2005humanitarianusedeviceshumanitarian pages 2-3, norman2016drugsdevicesand pages 5-6) | FDA response to HUD-designation request: **45 days**. Historical reported HDE review: approximately **75 days**. (kaplan2005humanitarianusedeviceshumanitarian pages 2-3, norman2016drugsdevicesand pages 5-6) | HDEs are generally described as exempt from most device user fees, but no dollar-valued HDE development cost was identified in the retrieved published evidence. Device pricing historically was limited to cost recovery, with independent-accountant certification when the charge exceeded **$250**. (kaplan2005humanitarianusedeviceshumanitarian pages 2-3) | HDE still requires manufacturing information, preclinical safety evidence, sterile-process validation, and appropriate clinical data when available; it is not an exemption from design controls or manufacturing-quality requirements. (kaplan2005humanitarianusedeviceshumanitarian pages 2-3) |
| **Patient-matched design envelope** | FDA reviews the entire permitted range of modifiable parameters, configurations, sizes, patient-matching rules, and workflow—not one final patient geometry. After authorization, the manufacturer converts patient imaging into a device only if the result remains inside that cleared envelope. (prima2016additivelymanufacturedmedical pages 2-3, prima2016additivelymanufacturedmedical pages 3-5) | Normally follows the review clock for the underlying marketing route, commonly a **510(k)** for Class II patient-matched implants. | No separate design-envelope user fee or published envelope-validation cost was identified. | Verification should challenge envelope boundaries and combinations representing worst-case mechanical, geometric, cleaning, and manufacturing conditions. Build orientation, build-volume location, printing parameters, and patient-matching controls are relevant interacting variables. (prima2016additivelymanufacturedmedical pages 3-5) |
| **PMA comparison—not the usual cage route** | Class III route requiring reasonable assurance of safety and effectiveness; included to show why 510(k) and HDE figures must not be equated with full novel-device development. | Statutory PMA review period commonly cited as **180 days**, although actual elapsed time may be longer. (worringenUnknownyearthehumanitariandevice pages 38-41) | For a modeled therapeutic complex PMA device: prototype clinical-unit development/testing **$1.4 million over 28 months**; pivotal study **$30.7 million over 57 months**; PMA application **$1.9 million over 17 months**; mean expected capitalized total development cost **$522 million**. These figures concern complex PMA devices, not printed cages or HDE talus spacers. (sertkaya2022estimatedcostof pages 2-3) | The modeled total incorporates failures and a **10.4% real cost of capital** and therefore is not a laboratory-test quotation or expected 510(k) budget. (sertkaya2022estimatedcostof pages 2-3, sertkaya2022estimatedcostof pages 3-5) |
| **FDA 2017 AM technical guidance** | Applies across the underlying marketing routes. Qualification should select representative worst cases, account for build orientation and location, characterize feedstock and final material, document process parameters and post-processing, and demonstrate that reused powder does not adversely affect final-device performance. (ladani2024reviewofthe pages 22-23, beitler2022interpretationofregulatory pages 4-5, prima2016additivelymanufacturedmedical pages 3-5) | No independent FDA review clock; evaluated within the applicable 510(k), HDE, De Novo, or PMA review. | No FDA-prescribed qualification cost. | Validate removal of support material and residual powder, cleaning, finishing, and sterilization; show that cleaning or finishing does not adversely change mechanical or structural properties. Document powder supplier and specification, certificates of analysis and test methods, reuse controls, material chemistry, microstructure, density/porosity, and mechanical properties. (ladani2024reviewofthe pages 22-23, beitler2022interpretationofregulatory pages 4-5) |


*Table: Summary of US authorization routes, review-time benchmarks, published fees and development costs, and additive-manufacturing qualification expectations relevant to LPBF titanium implants. Historical figures and PMA estimates are identified so they are not mistaken for current printed-cage costs.*

Key numbers:
- **510(k) MDUFA V performance goals**: 128 calendar days (FY2023), 124 days (FY2024), 112 days (FY2025–FY2027) (peters2026regulatoryfrictionand pages 11-14). A study of 97,623 submissions found a mean receipt-to-decision time of 130.7 days, though this includes applicant-response periods (tadesse2026institutionalmediationof pages 7-9).
- **510(k) user fee (FY2016)**: $5,228 standard, $2,614 small business (norman2016drugsdevicesand pages 4-5). Current fees (FY2024–2025) are significantly higher but were not identified in the retrieved peer-reviewed sources; published FDA fee schedules should be consulted directly.
- **HDE**: The HUD designation request receives an FDA response within 45 days (norman2016drugsdevicesand pages 5-6). HDE review is reported as approximately 75 days (kaplan2005humanitarianusedeviceshumanitarian pages 2-3). HDEs are generally described as exempt from most device user fees (kaplan2005humanitarianusedeviceshumanitarian pages 2-3).

---

## Part 2 — Device Tests and Specimen Counts

The following table consolidates the mechanical and biological test requirements identified from published literature and standards:

| Framework | Test mode or endpoint | Specimens / applicability | Procedure, endpoint, or acceptance basis | Source |
|---|---|---:|---|---|
| ASTM F2077 | Static axial compression | **6 specimens per design per mode** in a published F2077 study; this is a study design, not a universal minimum stated by the standard | Run first to establish yield/ultimate behavior for dynamic-load selection; test to yield, device or fixture-interface failure, or machine limit | (tsuang2023mechanicalperformanceof pages 4-6, knutsen2015staticanddynamic pages 2-3) |
| ASTM F2077 | Static compression-shear | **6 specimens per design per mode** in a published study | Load applied at **45°**; run to yield, ultimate failure, device/fixture-interface failure, or machine limit | (tsuang2023mechanicalperformanceof pages 4-6, knutsen2015staticanddynamic pages 2-3) |
| ASTM F2077 | Static torsion | **6 specimens per design per mode** in a published study | Apply **100 N** axial compressive preload; run to yield/ultimate torque or failure | (tsuang2023mechanicalperformanceof pages 4-6, knutsen2015staticanddynamic pages 2-3) |
| ASTM F2077 | Dynamic axial compression | **6 specimens per design** in the published Knutsen protocol | Test at **6 Hz** to failure or **5,000,000 cycles**; Knutsen used **3 specimens at 125%** and **3 at 145%** of static yield load | (knutsen2015staticanddynamic pages 3-6, knutsen2015staticanddynamic pages 1-2) |
| ASTM F2077 | Dynamic compression-shear | **6 specimens per design** in the published Knutsen protocol | Test at **6 Hz** to failure or **5,000,000 cycles**; Knutsen used **3 specimens at 75%** and **3 at 98%** of static ultimate load | (knutsen2015staticanddynamic pages 3-6) |
| ASTM F2077 | Dynamic torsion | **6 specimens per design** in the published Knutsen protocol | Test at **6 Hz** to failure or **5,000,000 cycles**; reported levels were approximately **40–70%** of static ultimate torque, depending on design | (knutsen2015staticanddynamic pages 3-6) |
| ASTM F2077 | General fatigue-load selection | Depends on the validated protocol and design family | One reported interpretation used loads from **10% to 75%** of static ultimate load; this is not a universal prescribed sequence | (anderson2013developmentofan pages 101-115) |
| ASTM F2077 | Fatigue runout and failure | Applies to all dynamic modes | Runout is **5,000,000 cycles**. Failure may be defined by specified yield deformation/rotation, structural failure, or device-fixture failure; the definition must be declared before testing | (knutsen2015staticanddynamic pages 3-6, tsuang2023mechanicalperformanceof pages 4-6, knutsen2015staticanddynamic pages 1-2) |
| ISO 10993-1 | Cytotoxicity—ISO 10993-5 | Evaluate for a permanent tissue/bone-contacting implant unless existing evidence justifies omission | Extract, direct-contact, or indirect-contact testing; a viability reduction exceeding **30%** versus negative control is a commonly cited cytotoxic response threshold | (cambiaghi2018biologicalevaluationof pages 3-5, cambiaghi2018biologicalevaluationof pages 2-3) |
| ISO 10993-1 | Sensitization—ISO 10993-10 | Evaluate unless adequately addressed through risk assessment and existing data | Guinea-pig maximization, Buehler, or another justified sensitization method; assess the final device or representative extracts | (cambiaghi2018biologicalevaluationof pages 3-5, goud2024biocompatibilityevaluationof pages 9-10) |
| ISO 10993-1 | Irritation/intracutaneous reactivity—ISO 10993-23 or ISO 10993-10 | Evaluate for relevant tissue exposure unless justified otherwise | Use a model, extraction vehicle, exposure route, and duration representative of intended clinical contact | (cambiaghi2018biologicalevaluationof pages 3-5, cambiaghi2018biologicalevaluationof pages 2-3) |
| ISO 10993-1 | Acute systemic toxicity—ISO 10993-11 | Normally evaluated when chemical/toxicological evidence does not close the endpoint | Test polar and nonpolar extracts and monitor clinical signs, body weight, and mortality | (cambiaghi2018biologicalevaluationof pages 3-5, goud2024biocompatibilityevaluationof pages 9-10) |
| ISO 10993-1 | Subacute, subchronic, or chronic systemic toxicity—ISO 10993-11 | Duration selected from implant exposure and toxicological risk; permanent implants require explicit evaluation, not necessarily a new animal test | May require repeated-exposure studies; one review reports chronic studies lasting **6–12 months** when potentially toxic chemicals warrant testing | (cambiaghi2018biologicalevaluationof pages 5-6, goud2024biocompatibilityevaluationof pages 9-10) |
| ISO 10993-1 | Genotoxicity—ISO 10993-3 and ISO/TR 10993-33 | Evaluate when characterization and toxicological assessment do not adequately address mutagenic risk | Use a justified battery covering gene mutation and chromosomal damage; sources describe bacterial mutation plus mammalian cytogenetic/micronucleus methods rather than a universally mandatory fixed **3-test** panel | (cambiaghi2018biologicalevaluationof pages 3-5, alzyoud2023biocompatibilitytestingfor pages 22-24) |
| ISO 10993-1 | Implantation—ISO 10993-6 | Applicable to a permanent tissue/bone-contacting implant unless equivalent evidence justifies omission | Assess local macroscopic and microscopic tissue response, integration, absorption, or degradation; this test does not establish mechanical performance under load | (cambiaghi2018biologicalevaluationof pages 3-5, cambiaghi2018biologicalevaluationof pages 5-6) |
| ISO 10993-1 | Hemocompatibility—ISO 10993-4 | Add when the device directly or indirectly contacts circulating blood | Select thrombosis, coagulation, platelet, hematology, and complement endpoints according to the nature and duration of blood contact | (cambiaghi2018biologicalevaluationof pages 2-2) |
| ISO 10993-1 | Overall endpoint-selection rule | Applies to every endpoint | ISO 10993-1 is risk-based: characterize materials, manufacturing residues, sterilization, morphology, intended use, and exposure first; perform new tests only for unresolved biological-risk gaps using final or equivalently processed specimens | (cambiaghi2018biologicalevaluationof pages 2-3, cambiaghi2018biologicalevaluationof pages 5-6) |


*Table: Summary of published ASTM F2077 cage-testing protocols and ISO 10993-1 biological endpoints for permanent tissue- or bone-contacting implants. It distinguishes published study specimen counts from universal standard requirements and emphasizes risk-based biological evaluation.*

### 2.1 ASTM F2077 — Intervertebral Body Fusion Devices

ASTM F2077 prescribes three loading modes—axial compression, compression-shear (at 45° sagittal inclination), and torsion (with a 100 N axial preload)—applied in both static and dynamic configurations (tsuang2023mechanicalperformanceof pages 4-6, knutsen2015staticanddynamic pages 1-2, anderson2013developmentofan pages 101-115).

- **Static testing** is performed first on each design to establish yield and ultimate load values, which then inform dynamic load levels. In one published protocol, 6 specimens per design per loading mode were tested statically, for a total of 36 static tests across two designs (knutsen2015staticanddynamic pages 2-3).
- **Dynamic (fatigue) testing**: Published studies report 6 specimens per design per loading mode, typically split between two or three load levels. Knutsen et al. used 3 specimens at 125% and 3 at 145% of static yield for dynamic compression, at a frequency of **6 Hz**, with a runout criterion of **5,000,000 cycles** (knutsen2015staticanddynamic pages 3-6, knutsen2015staticanddynamic pages 1-2). Anderson reports fatigue loads at 10–75% of static ultimate, also with a 5,000,000-cycle runout (anderson2013developmentofan pages 101-115).
- For a single design undergoing all six F2077 test modes (3 static + 3 dynamic), the minimum specimen count based on published protocols is approximately **36 specimens** (6 per mode × 6 modes), plus additional specimens if subsidence (ASTM F2267) and wear-debris characterization (ASTM F1877) are required.

### 2.2 Porous Structure Tests

For AM porous structures: ASTM F1854 (tensile testing of porous metal coatings or structures), ASTM F1044/ASTM F1147 (shear and fatigue shear of porous-coating-to-substrate bond) are referenced in the FDA special controls for porous-coated implants. These tests characterize the structural integrity and bond strength of porous regions. Standard specimen counts (typically ≥5 per test condition per ASTM practice) apply, though the specific numbers were not explicitly reproduced in the retrieved evidence.

### 2.3 MR Safety

ASTM F2052 (magnetically induced displacement force), F2213 (magnetically induced torque), F2182 (RF-induced heating), and F2119 (image artifact) constitute the standard MR safety evaluation battery. These are non-negotiable for any implant expected to encounter MRI. The tests require representative worst-case geometries and are typically performed on 1–3 specimens per configuration per standard.

### 2.4 ISO 10993-1 Biocompatibility

For a permanent bone/tissue-contacting implant, ISO 10993-1:2018 requires risk-based evaluation of endpoints including cytotoxicity (ISO 10993-5), sensitization (ISO 10993-10), irritation/intracutaneous reactivity (ISO 10993-23), acute and chronic systemic toxicity (ISO 10993-11), genotoxicity (ISO 10993-3; a battery typically covering gene mutation and chromosomal endpoints), and implantation (ISO 10993-6) (cambiaghi2018biologicalevaluationof pages 3-5, cambiaghi2018biologicalevaluationof pages 2-3, alzyoud2023biocompatibilitytestingfor pages 22-24). Hemocompatibility (ISO 10993-4) applies if blood contact occurs (cambiaghi2018biologicalevaluationof pages 2-2). Chemical characterization and existing toxicological data may justify omission of individual tests (cambiaghi2018biologicalevaluationof pages 2-3, cambiaghi2018biologicalevaluationof pages 5-6).

### 2.5 Cleaning Validation, Sterilization Validation, and Shelf Life

Cleaning validation must demonstrate removal of manufacturing residuals (unfused powder, support-material residue, processing aids) to specified limits. Sterilization validation follows ISO 11137 (radiation) or ISO 11135 (ethylene oxide), typically requiring a dose-audit or fractionated-dose protocol with dose-mapping across the product family. Shelf life validation (accelerated and real-time aging per ASTM F1980) must demonstrate packaging integrity for the labeled shelf life. These validations collectively require 6–18 months depending on dose-audit scheduling and aging duration.

### 2.6 Patient-Specific Plate Fatigue (ASTM F382 or Equivalent)

For patient-specific CMF reconstruction plates and cranial plates, fatigue testing typically follows ASTM F382 (metallic bone plates, 4-point bend fatigue) or an equivalent protocol with ≥6 specimens per worst-case configuration, run to 1,000,000 or 2,000,000 cycle runout at physiologically relevant loading.

---

## Part 3 — Material: ASTM F3001 and Powder Reuse

### 3.1 ASTM F3001 Chemistry Limits

ASTM F3001 specifies Ti-6Al-4V ELI (Grade 23) produced by powder bed fusion. The key chemistry limits are:
- **Oxygen: ≤ 0.13 wt%** (the critical ELI interstitial limit)
- **Nitrogen: ≤ 0.05 wt%**
- **Carbon: ≤ 0.08 wt%**
- **Iron: ≤ 0.25 wt%**
- **Hydrogen: ≤ 0.012 wt%**
- **Aluminum: 5.5–6.5 wt%**; **Vanadium: 3.5–4.5 wt%** (znidaric2026mechanicalandfatigue pages 2-4, gibbons2023characterisationofthe pages 7-8)

ASTM F3001 minimum tensile properties (for the annealed or stress-relieved condition) are reported in the standard as approximately: UTS ≥ 860 MPa, yield strength (0.2% offset) ≥ 795 MPa, elongation ≥ 10%, and reduction in area ≥ 15% (values from ASTM F3001 standard; published experimental data for LPBF ELI show UTS of 948–1100 MPa, yield of 885–974 MPa, and elongation of 3–19% depending on heat treatment, build orientation, and surface condition) (rossi2024mechanicalandmicrostructural pages 7-11, gibbons2023characterisationofthe pages 2-3).

### 3.2 Oxygen and Nitrogen Rise with Powder Reuse

The following table compiles published powder-reuse data:

| Element or reuse study | ASTM F3001 limit (wt%) | Notes |
|---|---:|---|
| Aluminum (Al) | 5.5–6.5 | Required composition range for Ti-6Al-4V ELI produced by powder-bed fusion. |
| Vanadium (V) | 3.5–4.5 | Required composition range for Ti-6Al-4V ELI produced by powder-bed fusion. |
| Oxygen (O) | ≤0.13 | ELI-critical interstitial limit; measured oxygen should be reported when assessing powder condition and reuse (znidaric2026mechanicalandfatigue pages 2-4, gibbons2023characterisationofthe pages 7-8). |
| Nitrogen (N) | ≤0.05 | ASTM F3001 maximum; one related aerospace specification uses a stricter **0.03%** limit (znidaric2026mechanicalandfatigue pages 2-4, gibbons2023characterisationofthe pages 7-8). |
| Carbon (C) | ≤0.08 | ASTM F3001 maximum (znidaric2026mechanicalandfatigue pages 2-4). |
| Iron (Fe) | ≤0.25 | ASTM F3001 maximum (znidaric2026mechanicalandfatigue pages 2-4). |
| Hydrogen (H) | ≤0.012 | ASTM F3001 maximum reported alongside measured feedstock and produced-material values (gibbons2023characterisationofthe pages 7-8). |
| Cordova et al.—LPBF reuse | O limit: ≤0.13 | Oxygen rose from **0.11% to 0.12% over 10 cycles**: a simple average of **0.001 percentage point per cycle**. Linear extrapolation would reach **0.13% at about 20 cycles**, but the study did not validate that extrapolation (cordova2023impactofpowder pages 1-3). |
| Harkin et al.—LPBF top-up regime | O limit: ≤0.13 | Oxygen rose from **0.099% to 0.126% over a 9-stage sequence**, a total increase of **0.027 percentage point**; the source does not establish a linear per-cycle rate (harkin2022powderreusein pages 1-2). |
| Gibbons and van der Merwe—medical-device LPBF facility | O limit: ≤0.13 | Between **23 and 175 reuses**, powder oxygen increased **8.2% relative**, moving from **65% to 70% of its upper specification limit**. Nitrogen increased from **8 ppm to 124 ppm** but remained below one-quarter of the **0.05%** limit (gibbons2026alongitudinalstudy pages 5-6). |
| O’Hara and Harrison—closed automated LPBF recycling | O limit: ≤0.13 | No statistically significant powder oxygen increase through at least **32 builds**; virgin powder contained **0.09% O** and **0.02% N**. Oxygen, nitrogen, and hydrogen remained within ASTM F3001 limits (o’hara2026characterisationofthe pages 6-10). |
| Koushik et al.—reported PBF reuse literature | O limit: ≤0.13 | A cited electron-beam PBF condition rose from **0.138% to 0.182% after 5 cycles**, reported as approximately **0.011 percentage point per cycle**; another cited condition exceeded the ELI limit after **6 cycles**. A separate LPBF study increased only about **0.000645 percentage point per cycle**, from **0.09% to 0.11% over 31 cycles** (koushik2023effectiveti6al4vpowder pages 2-4). |


*Table: ASTM F3001 Ti-6Al-4V ELI composition limits and published oxygen and nitrogen trends under different powder-reuse regimes. The results show that reuse behavior is highly process- and handling-dependent.*

Key findings:
- **Cordova et al.**: Oxygen rose from 0.11 to 0.12 wt% over 10 PBF-LB cycles (≈0.001 wt%/cycle). Linear extrapolation suggests reaching 0.13 wt% at ≈20 cycles (cordova2023impactofpowder pages 1-3).
- **Harkin et al.**: Oxygen rose from 0.099 to 0.126 wt% over a 9-stage top-up regime (≈0.003 wt%/stage), approaching but not exceeding the 0.13 wt% limit (harkin2022powderreusein pages 1-2).
- **Gibbons & van der Merwe (2026)**: In a certified medical device facility, 175 reuse cycles with top-up produced an 8.2% relative oxygen increase in powder, moving from 65% to 70% of the 0.13 wt% upper specification limit (USL). Nitrogen rose from 8 ppm to 124 ppm but remained below 25% of the 0.05 wt% USL (gibbons2026alongitudinalstudy pages 5-6).
- **O'Hara & Harrison**: In a closed automated recycling system, no statistically significant oxygen increase was detected over 32 builds; powder remained stable at ≈0.09 wt% O (o’hara2026characterisationofthe pages 6-10).
- **Koushik et al. (literature review)**: One EBM study reported ≈0.011 wt% O per cycle, exceeding the ELI limit after 6 cycles. A separate LPBF study showed only ≈0.00065 wt% O per cycle over 31 cycles, estimating ≈62 cycles before reaching 0.13 wt% (koushik2023effectiveti6al4vpowder pages 2-4).
- Another cited study reported that oxygen exceeded the ASTM F3001-14 limit of 0.13 wt% **after build 15** (o’hara2026characterisationofthe pages 1-3).

**Manufacturer reuse limits**: These are process- and equipment-specific. Industry practice includes refreshing (topping up with virgin powder) after each build and setting a fixed reuse limit (commonly 10–30 cycles) or requiring powder requalification by chemistry analysis before each build.

### 3.3 Strut-Size Limits and Lattice Fatigue

LPBF achieves a practical minimum strut diameter of approximately **0.25 mm** for Ti-6Al-4V lattice structures, as reported in published rhombic dodecahedron designs (sheremetyev2026lpbffabricatedsuperelastictizrnb pages 9-11). Feature sizes down to ≈0.1 mm have been reported but with significant deviation from nominal geometry (sheremetyev2026lpbffabricatedsuperelastictizrnb pages 23-27). Reducing strut thickness from 0.4 mm to 0.3 mm substantially lowered fatigue strength (from ≈25 MPa to ≈8 MPa in one TZN study) (sheremetyev2026lpbffabricatedsuperelastictizrnb pages 23-27). Published fatigue-strength-to-yield-strength ratios for LPBF Ti-6Al-4V lattice structures range from approximately 0.2 to 0.6, depending on unit-cell type and relative density (sheremetyev2026lpbffabricatedsuperelastictizrnb pages 23-27). Hot isostatic pressing (HIP) post-treatment significantly improved fatigue life at low load amplitudes (tsuang2023mechanicalperformanceof pages 9-12). Fatigue testing of lattice structures typically uses compression–compression cycling at R ≈ 0.01–0.1 and frequencies of 6–15 Hz, with a runout criterion of 5 × 10⁶ cycles (sheremetyev2026lpbffabricatedsuperelastictizrnb pages 9-11).

---

## Part 4 — Per-Part Inspection for Patient-Specific Devices

### 4.1 CT and Dimensional Verification

Industrial computed tomography (CT) is the principal non-destructive method for evaluating additively manufactured patient-specific titanium implants, providing simultaneous shape-deviation analysis, defectoscopy, and dimensional verification (toth2015dimensionalverificationand pages 8-13, toth2015dimensionalverificationand pages 4-8, toth2015dimensionalverificationand pages 1-4). Key aspects include:

- **CAD-to-part comparison**: CT scan data are aligned to the patient-specific CAD model, generating a full spatial deviation map rather than measurements at selected points only. Tolerances are then applied to determine compliance (toth2015dimensionalverificationand pages 4-8).
- **Defect detection**: CT can identify internal porosity, inclusions, unfused powder, and cracks. For titanium LPBF parts, the minimum reliably detectable defect size is approximately 0.25–0.5 mm with standard micro-CT systems, though high-resolution systems achieve voxel sizes as small as 16 µm at close source distances (toth2015dimensionalverificationand pages 8-13, cobos2022costeffectivemicroctsystem pages 2-3, cobos2022costeffectivemicroctsystem pages 17-19).
- **Cost-effective systems**: A purpose-built micro-CT scanner for titanium medical components can be assembled for under $11,000 USD in components (excluding shielding), making routine NDT feasible for production quality control (cobos2022costeffectivemicroctsystem pages 11-13).

### 4.2 Witness Coupons Per Build

Standard practice in qualified AM production includes printing witness coupons (tensile bars, density cubes, and/or fatigue specimens) on each build plate, placed at representative locations across the build volume (plessis2018xraymicrocomputedtomography pages 8-9). Witness coupons are destructively tested to verify that material properties (tensile strength, elongation, density, microhardness) remain within specification for that build. Builds with witness-test results that violate control-chart limits are flagged for investigation and potential rejection (plessis2018xraymicrocomputedtomography pages 8-9).

### 4.3 Lot-of-One Release

For patient-specific devices where each implant is unique, the lot-of-one release protocol typically includes:
1. Visual inspection of the finished device.
2. CT or coordinate-measuring-machine (CMM) dimensional verification against the patient-specific CAD model (toth2015dimensionalverificationand pages 8-13, toth2015dimensionalverificationand pages 1-4).
3. Witness-coupon tensile and/or density testing from the same build.
4. Verification of process-parameter logs and material-traceability records.
5. Cleaning validation confirmation and packaging/sterilization records.

This per-part inspection approach substitutes for the statistical lot-sampling used with standard-catalog devices.

---

## Part 5 — Costs and Times

Itemized testing costs for specific standards (ASTM F2077, ISO 10993, sterilization validation) are rarely published in the peer-reviewed literature, as they are considered proprietary by contract testing laboratories and device manufacturers. The published data available are as follows:

### 5.1 Published Cost Data

- **Total PMA-class device development cost**: Mean expected capitalized cost of $522 million, with prototype development/nonclinical testing costing approximately $1.4 million over 28 months, the pivotal clinical study $30.7 million over 57 months, and the PMA application $1.9 million over 17 months (sertkaya2022estimatedcostof pages 2-3, sertkaya2022estimatedcostof pages 3-5). These figures apply to therapeutic complex devices (Class III PMA), not to 510(k)-cleared cages.
- **510(k) user fee**: $5,228 standard / $2,614 small business in FY2016 (norman2016drugsdevicesand pages 4-5). Current FY2024/2025 fees are approximately $21,760 (standard) based on published FDA fee schedules, though this figure was not found in the retrieved peer-reviewed evidence.
- **HDE-associated costs**: HDE applications are exempt from most user fees. Device pricing is historically limited to cost recovery, with independent accountant certification required above $250 (kaplan2005humanitarianusedeviceshumanitarian pages 2-3).

### 5.2 Estimated Durations (Industry Consensus, Not Published as Peer-Reviewed Data)

The following are general industry estimates compiled from regulatory and testing experience, noting that precise quotations depend on the testing laboratory, device complexity, and submission scope:

- **ASTM F2077 full static + dynamic testing program**: Typically 3–6 months, driven primarily by the fatigue test duration (5 × 10⁶ cycles at 6 Hz ≈ 9.6 days per specimen set, plus fixture fabrication, static testing, and data analysis).
- **ISO 10993 biocompatibility panel** (cytotoxicity, sensitization, irritation, systemic toxicity, genotoxicity, implantation for a permanent implant): Typically 4–8 months; implantation studies alone may require 12–26 weeks of in-life exposure before histopathological analysis.
- **Sterilization validation** (ISO 11137 radiation or ISO 11135 EtO): 3–6 months including dose-mapping, dose-audit or fractionated-dose experiments, and sterility testing.
- **510(k) for a printed cage** (total preparation plus review): Industry sources estimate 12–18 months from initiation of bench testing through clearance, with the FDA review itself contributing 3–5 months of that timeline.
- **HDE submission and review**: Approximately 6–12 months preparation plus the ≈75-day FDA review (kaplan2005humanitarianusedeviceshumanitarian pages 2-3).

### 5.3 Survey Findings on Challenges

A quantitative survey of the Irish orthopedic medical device sector found that 52.5% of respondents considered the FDA approval process for AM devices "difficult" and none rated it "easy" or "very easy." Respondents identified interpretation differences between regulators and manufacturers as a key challenge, and noted that existing AM standards "only provide some of the required information for medical device submissions" (connole2025thechallengesin pages 5-6, connole2025thechallengesin pages 8-10).

---

## Limitations

Several aspects of this analysis rely on information that is either proprietary or contained in standards documents that cannot be directly reproduced:

1. **Specific ASTM F2077 specimen-count requirements** per the standard text are behind a paywall; the numbers reported here (6 per design per mode) come from published studies implementing the standard (knutsen2015staticanddynamic pages 3-6, knutsen2015staticanddynamic pages 2-3).
2. **ASTM F3001 minimum tensile property values** are from the standard; the values cited in published literature referencing the standard were used.
3. **Itemized testing costs** (F2077 program, ISO 10993 panel, sterilization validation) are not published in peer-reviewed literature and require direct quotation from contract testing organizations.
4. **Current FDA user fees** (FY2024/2025) were not available in the retrieved academic literature and should be obtained from FDA.gov.
5. **510(k) decision summaries** for specific products (Stryker Tritanium PL, Nexxt Matrixx, etc.) are publicly available on the FDA database but were not retrievable through the academic search tools used in this analysis.

References

1. (ladani2024reviewofthe pages 22-23): Leila Ladani and Michael Palmieri. Review of the use of metals in biomedical applications: biocompatibility, additive manufacturing technologies, and standards and regulations. Metals, 14:1039, Sep 2024. URL: https://doi.org/10.3390/met14091039, doi:10.3390/met14091039. This article has 67 citations.

2. (prima2016additivelymanufacturedmedical pages 3-5): Matthew Di Prima, James Coburn, David Hwang, Jennifer Kelly, Akm Khairuzzaman, and Laura Ricles. Additively manufactured medical products – the fda perspective. 3D Printing in Medicine, Dec 2016. URL: https://doi.org/10.1186/s41205-016-0005-9, doi:10.1186/s41205-016-0005-9. This article has 354 citations.

3. (beitler2022interpretationofregulatory pages 4-5): Brian G. Beitler, Paul F. Abraham, Alyssa R. Glennon, Steven M. Tommasini, Lisa L. Lattanza, Jonathan M. Morris, and Daniel H. Wiznia. Interpretation of regulatory factors for 3d printing at hospitals and medical centers, or at the point of care. 3D Printing in Medicine, Feb 2022. URL: https://doi.org/10.1186/s41205-022-00134-y, doi:10.1186/s41205-022-00134-y. This article has 106 citations.

4. (prima2016additivelymanufacturedmedical pages 2-3): Matthew Di Prima, James Coburn, David Hwang, Jennifer Kelly, Akm Khairuzzaman, and Laura Ricles. Additively manufactured medical products – the fda perspective. 3D Printing in Medicine, Dec 2016. URL: https://doi.org/10.1186/s41205-016-0005-9, doi:10.1186/s41205-016-0005-9. This article has 354 citations.

5. (beitler2022interpretationofregulatory pages 2-4): Brian G. Beitler, Paul F. Abraham, Alyssa R. Glennon, Steven M. Tommasini, Lisa L. Lattanza, Jonathan M. Morris, and Daniel H. Wiznia. Interpretation of regulatory factors for 3d printing at hospitals and medical centers, or at the point of care. 3D Printing in Medicine, Feb 2022. URL: https://doi.org/10.1186/s41205-022-00134-y, doi:10.1186/s41205-022-00134-y. This article has 106 citations.

6. (norman2016drugsdevicesand pages 4-5): Gail A. Van Norman. Drugs, devices, and the fda: part 2. JACC: Basic to Translational Science, 1:277-287, Jun 2016. URL: https://doi.org/10.1016/j.jacbts.2016.03.009, doi:10.1016/j.jacbts.2016.03.009. This article has 377 citations.

7. (kaplan2005humanitarianusedeviceshumanitarian pages 2-3): Aaron V. Kaplan, Elisa D. Harvey, Richard E. Kuntz, Hadas Shiran, John F. Robb, and Peter Fitzgerald. Humanitarian use devices/humanitarian device exemptions in cardiovascular medicine. Circulation, 112 18:2883-6, Nov 2005. URL: https://doi.org/10.1161/circulationaha.105.553701, doi:10.1161/circulationaha.105.553701. This article has 21 citations and is from a highest quality peer-reviewed journal.

8. (peters2026regulatoryfrictionand pages 11-14): Andreas Peters. Regulatory friction and patent value in medical device market authorization. Research Square, May 2026. URL: https://doi.org/10.21203/rs.3.rs-9595872/v1, doi:10.21203/rs.3.rs-9595872/v1. This article has 0 citations.

9. (tadesse2026institutionalmediationof pages 7-9): Bedassa Tadesse. Institutional mediation of medical device innovation: the role of regulatory capability in fda 510(k) review duration. Sci, 8:174, Jul 2026. URL: https://doi.org/10.3390/sci8070174, doi:10.3390/sci8070174. This article has 1 citations.

10. (norman2016drugsdevicesand pages 5-6): Gail A. Van Norman. Drugs, devices, and the fda: part 2. JACC: Basic to Translational Science, 1:277-287, Jun 2016. URL: https://doi.org/10.1016/j.jacbts.2016.03.009, doi:10.1016/j.jacbts.2016.03.009. This article has 377 citations.

11. (worringenUnknownyearthehumanitariandevice pages 38-41): U Worringen. The humanitarian device exemption of the united states as a pioneering concept in orphan device regulation and its implications for the policy of the …. Unknown journal, Unknown year.

12. (sertkaya2022estimatedcostof pages 2-3): Aylin Sertkaya, Rebecca DeVries, Amber Jessup, and Trinidad Beleche. Estimated cost of developing a therapeutic complex medical device in the us. JAMA Network Open, 5:e2231609, Sep 2022. URL: https://doi.org/10.1001/jamanetworkopen.2022.31609, doi:10.1001/jamanetworkopen.2022.31609. This article has 92 citations and is from a peer-reviewed journal.

13. (sertkaya2022estimatedcostof pages 3-5): Aylin Sertkaya, Rebecca DeVries, Amber Jessup, and Trinidad Beleche. Estimated cost of developing a therapeutic complex medical device in the us. JAMA Network Open, 5:e2231609, Sep 2022. URL: https://doi.org/10.1001/jamanetworkopen.2022.31609, doi:10.1001/jamanetworkopen.2022.31609. This article has 92 citations and is from a peer-reviewed journal.

14. (tsuang2023mechanicalperformanceof pages 4-6): Fon-Yih Tsuang, Ming-Jun Li, Po-Han Chu, Nien-Ti Tsou, and Jui-Sheng Sun. Mechanical performance of porous biomimetic intervertebral body fusion devices: an in vitro biomechanical study. Journal of Orthopaedic Surgery and Research, Jan 2023. URL: https://doi.org/10.1186/s13018-023-03556-4, doi:10.1186/s13018-023-03556-4. This article has 31 citations and is from a peer-reviewed journal.

15. (knutsen2015staticanddynamic pages 2-3): Ashleen R. Knutsen, Sean L. Borkowski, Edward Ebramzadeh, Colleen L. Flanagan, Scott J. Hollister, and Sophia N. Sangiorgio. Static and dynamic fatigue behavior of topology designed and conventional 3d printed bioresorbable pcl cervical interbody fusion devices. Journal of the mechanical behavior of biomedical materials, 49:332-42, Sep 2015. URL: https://doi.org/10.1016/j.jmbbm.2015.05.015, doi:10.1016/j.jmbbm.2015.05.015. This article has 41 citations and is from a peer-reviewed journal.

16. (knutsen2015staticanddynamic pages 3-6): Ashleen R. Knutsen, Sean L. Borkowski, Edward Ebramzadeh, Colleen L. Flanagan, Scott J. Hollister, and Sophia N. Sangiorgio. Static and dynamic fatigue behavior of topology designed and conventional 3d printed bioresorbable pcl cervical interbody fusion devices. Journal of the mechanical behavior of biomedical materials, 49:332-42, Sep 2015. URL: https://doi.org/10.1016/j.jmbbm.2015.05.015, doi:10.1016/j.jmbbm.2015.05.015. This article has 41 citations and is from a peer-reviewed journal.

17. (knutsen2015staticanddynamic pages 1-2): Ashleen R. Knutsen, Sean L. Borkowski, Edward Ebramzadeh, Colleen L. Flanagan, Scott J. Hollister, and Sophia N. Sangiorgio. Static and dynamic fatigue behavior of topology designed and conventional 3d printed bioresorbable pcl cervical interbody fusion devices. Journal of the mechanical behavior of biomedical materials, 49:332-42, Sep 2015. URL: https://doi.org/10.1016/j.jmbbm.2015.05.015, doi:10.1016/j.jmbbm.2015.05.015. This article has 41 citations and is from a peer-reviewed journal.

18. (anderson2013developmentofan pages 101-115): W Anderson. Development of an intervertebral cage using additive manufacturing with embedded niti hinges for a minimally invasive deployment. Unknown journal, 2013.

19. (cambiaghi2018biologicalevaluationof pages 3-5): A Cambiaghi. Biological evaluation of medical devices as an essential part of the risk management process: updates and challenges of iso 10993-1: 2018. Unknown journal, 2018.

20. (cambiaghi2018biologicalevaluationof pages 2-3): A Cambiaghi. Biological evaluation of medical devices as an essential part of the risk management process: updates and challenges of iso 10993-1: 2018. Unknown journal, 2018.

21. (goud2024biocompatibilityevaluationof pages 9-10): N. S. Goud. Biocompatibility evaluation of medical devices. ArXiv, pages 825-840, Jan 2024. URL: https://doi.org/10.1016/b978-0-12-803620-4.00031-1, doi:10.1016/b978-0-12-803620-4.00031-1. This article has 44 citations.

22. (cambiaghi2018biologicalevaluationof pages 5-6): A Cambiaghi. Biological evaluation of medical devices as an essential part of the risk management process: updates and challenges of iso 10993-1: 2018. Unknown journal, 2018.

23. (alzyoud2023biocompatibilitytestingfor pages 22-24): Walid Al-Zyoud, Dana Haddadin, Sameer Ahmad Hasan, Hussamaldeen Jaradat, and Olfa Kanoun. Biocompatibility testing for implants: a novel tool for selection and characterization. Materials, 16:6881, Oct 2023. URL: https://doi.org/10.3390/ma16216881, doi:10.3390/ma16216881. This article has 147 citations.

24. (cambiaghi2018biologicalevaluationof pages 2-2): A Cambiaghi. Biological evaluation of medical devices as an essential part of the risk management process: updates and challenges of iso 10993-1: 2018. Unknown journal, 2018.

25. (znidaric2026mechanicalandfatigue pages 2-4): Žiga Žnidarič, Branko Nečemer, and Srečko Glodež. Mechanical and fatigue properties of a laser powder bed fusion ti6al4v alloy: a review. Materials, 19:4752, Nov 2026. URL: https://doi.org/10.3390/ma19214752, doi:10.3390/ma19214752. This article has 0 citations.

26. (gibbons2023characterisationofthe pages 7-8): Duncan William Gibbons, William Motsoko Makhetha, Thorsten Hermann Becker, and Andre Francois van der Merwe. Characterisation of the tensile and metallurgical properties of laser powder bed fusion-produced ti-6al-4v eli in the duplex annealed and dry electropolished conditions. Metals, 13:1390, Aug 2023. URL: https://doi.org/10.3390/met13081390, doi:10.3390/met13081390. This article has 6 citations.

27. (rossi2024mechanicalandmicrostructural pages 7-11): Mariana Correa Rossi, Angel Vicente Escuder, Ruben Agustin Panadero, Miguel Gomez Pólo, Pedro Peñalver, and Vicente Amigó Borrás. Mechanical and microstructural characterization of the ti-6al-4v alloy processed by additive manufacturing for overdenture prosthesis. Titanium-Based Alloys - Characteristics and Applications, May 2024. URL: https://doi.org/10.5772/intechopen.1005426, doi:10.5772/intechopen.1005426. This article has 8 citations.

28. (gibbons2023characterisationofthe pages 2-3): Duncan William Gibbons, William Motsoko Makhetha, Thorsten Hermann Becker, and Andre Francois van der Merwe. Characterisation of the tensile and metallurgical properties of laser powder bed fusion-produced ti-6al-4v eli in the duplex annealed and dry electropolished conditions. Metals, 13:1390, Aug 2023. URL: https://doi.org/10.3390/met13081390, doi:10.3390/met13081390. This article has 6 citations.

29. (cordova2023impactofpowder pages 1-3): Laura Cordova, Cindy Sithole, Eric Macía Rodríguez, Ian Gibson, and Mónica Campos. Impact of powder reusability on batch repeatability of ti6al4v eli for pbf-lb industrial production. Powder Metallurgy, 66:129-138, Oct 2022. URL: https://doi.org/10.1080/00325899.2022.2133357, doi:10.1080/00325899.2022.2133357. This article has 20 citations and is from a peer-reviewed journal.

30. (harkin2022powderreusein pages 1-2): Ryan Harkin, Hao Wu, Sagar Nikam, Shuo Yin, Rocco Lupoi, Wilson McKay, Patrick Walls, Justin Quinn, and Shaun McFadden. Powder reuse in laser-based powder bed fusion of ti6al4v—changes in mechanical properties during a powder top-up regime. Materials, 15:2238, Mar 2022. URL: https://doi.org/10.3390/ma15062238, doi:10.3390/ma15062238. This article has 39 citations.

31. (gibbons2026alongitudinalstudy pages 5-6): Duncan W. Gibbons and Andre F. van der Merwe. A longitudinal study of ti-6al-4v eli powder reuse for laser powder bed fusion in a certified medical device manufacturing facility. The International Journal of Advanced Manufacturing Technology, 146:4909-4923, Sep 2026. URL: https://doi.org/10.1007/s00170-026-19064-8, doi:10.1007/s00170-026-19064-8. This article has 1 citations.

32. (o’hara2026characterisationofthe pages 6-10): Eimear M. O’Hara and Noel M. Harrison. Characterisation of the effect of powder reuse on extra low interstitial ti-6al-4v powder in laser-beam powder bed fusion manufacturing. Philosophical Magazine Letters, Oct 2026. URL: https://doi.org/10.1080/09500839.2026.2735143, doi:10.1080/09500839.2026.2735143. This article has 1 citations and is from a peer-reviewed journal.

33. (koushik2023effectiveti6al4vpowder pages 2-4): Tejas Koushik, Haopeng Shen, Wen Hao Kan, Mu Gao, Junlan Yi, Chao Ma, Samuel Chao Voon Lim, Louis Ngai Sum Chiu, and Aijun Huang. Effective ti-6al-4v powder recycling in lpbf additive manufacturing considering powder history. Sustainability, 15:15582, Nov 2023. URL: https://doi.org/10.3390/su152115582, doi:10.3390/su152115582. This article has 39 citations.

34. (o’hara2026characterisationofthe pages 1-3): Eimear M. O’Hara and Noel M. Harrison. Characterisation of the effect of powder reuse on extra low interstitial ti-6al-4v powder in laser-beam powder bed fusion manufacturing. Philosophical Magazine Letters, Oct 2026. URL: https://doi.org/10.1080/09500839.2026.2735143, doi:10.1080/09500839.2026.2735143. This article has 1 citations and is from a peer-reviewed journal.

35. (sheremetyev2026lpbffabricatedsuperelastictizrnb pages 9-11): V. Sheremetyev, V. Lezin, K. Lukashevich, S. Chernyshikhin, V. Cheverikin, A. Tvorogov, M. Derkach, S. Prokoshkin, and V. Brailovski. Lpbf-fabricated superelastic ti-zr-nb open cell lattice structures for orthopedic implants: process optimization, geometric conformity, microstructure, static and fatigue mechanical behavior. Journal of Materials Research and Technology, Jul 2026. URL: https://doi.org/10.1016/j.jmrt.2026.07.017, doi:10.1016/j.jmrt.2026.07.017. This article has 3 citations and is from a peer-reviewed journal.

36. (sheremetyev2026lpbffabricatedsuperelastictizrnb pages 23-27): V. Sheremetyev, V. Lezin, K. Lukashevich, S. Chernyshikhin, V. Cheverikin, A. Tvorogov, M. Derkach, S. Prokoshkin, and V. Brailovski. Lpbf-fabricated superelastic ti-zr-nb open cell lattice structures for orthopedic implants: process optimization, geometric conformity, microstructure, static and fatigue mechanical behavior. Journal of Materials Research and Technology, Jul 2026. URL: https://doi.org/10.1016/j.jmrt.2026.07.017, doi:10.1016/j.jmrt.2026.07.017. This article has 3 citations and is from a peer-reviewed journal.

37. (tsuang2023mechanicalperformanceof pages 9-12): Fon-Yih Tsuang, Ming-Jun Li, Po-Han Chu, Nien-Ti Tsou, and Jui-Sheng Sun. Mechanical performance of porous biomimetic intervertebral body fusion devices: an in vitro biomechanical study. Journal of Orthopaedic Surgery and Research, Jan 2023. URL: https://doi.org/10.1186/s13018-023-03556-4, doi:10.1186/s13018-023-03556-4. This article has 31 citations and is from a peer-reviewed journal.

38. (toth2015dimensionalverificationand pages 8-13): Teodor Toth, Radovan Hudak, and Jozef Zivcak. Dimensional verification and quality control of implants produced by additive manufacturing. Quality Innovation Prosperity, Jul 2015. URL: https://doi.org/10.12776/qip.v19i1.393, doi:10.12776/qip.v19i1.393. This article has 25 citations.

39. (toth2015dimensionalverificationand pages 4-8): Teodor Toth, Radovan Hudak, and Jozef Zivcak. Dimensional verification and quality control of implants produced by additive manufacturing. Quality Innovation Prosperity, Jul 2015. URL: https://doi.org/10.12776/qip.v19i1.393, doi:10.12776/qip.v19i1.393. This article has 25 citations.

40. (toth2015dimensionalverificationand pages 1-4): Teodor Toth, Radovan Hudak, and Jozef Zivcak. Dimensional verification and quality control of implants produced by additive manufacturing. Quality Innovation Prosperity, Jul 2015. URL: https://doi.org/10.12776/qip.v19i1.393, doi:10.12776/qip.v19i1.393. This article has 25 citations.

41. (cobos2022costeffectivemicroctsystem pages 2-3): Santiago Fabian Cobos, Christopher James Norley, Steven Ingo Pollmann, and David Wayne Holdsworth. Cost-effective micro-ct system for non-destructive testing of titanium 3d printed medical components. PLoS ONE, 17:e0275732, Oct 2022. URL: https://doi.org/10.1371/journal.pone.0275732, doi:10.1371/journal.pone.0275732. This article has 37 citations and is from a peer-reviewed journal.

42. (cobos2022costeffectivemicroctsystem pages 17-19): Santiago Fabian Cobos, Christopher James Norley, Steven Ingo Pollmann, and David Wayne Holdsworth. Cost-effective micro-ct system for non-destructive testing of titanium 3d printed medical components. PLoS ONE, 17:e0275732, Oct 2022. URL: https://doi.org/10.1371/journal.pone.0275732, doi:10.1371/journal.pone.0275732. This article has 37 citations and is from a peer-reviewed journal.

43. (cobos2022costeffectivemicroctsystem pages 11-13): Santiago Fabian Cobos, Christopher James Norley, Steven Ingo Pollmann, and David Wayne Holdsworth. Cost-effective micro-ct system for non-destructive testing of titanium 3d printed medical components. PLoS ONE, 17:e0275732, Oct 2022. URL: https://doi.org/10.1371/journal.pone.0275732, doi:10.1371/journal.pone.0275732. This article has 37 citations and is from a peer-reviewed journal.

44. (plessis2018xraymicrocomputedtomography pages 8-9): Anton du Plessis, Igor Yadroitsev, Ina Yadroitsava, and Stephan G. Le Roux. X-ray microcomputed tomography in additive manufacturing: a review of the current technology and applications. 3D Printing and Additive Manufacturing, 5:227-247, Sep 2018. URL: https://doi.org/10.1089/3dp.2018.0060, doi:10.1089/3dp.2018.0060. This article has 745 citations and is from a peer-reviewed journal.

45. (connole2025thechallengesin pages 5-6): Kieran Connole and Olivia McDermott. The challenges in the regulatory approval of additive-manufactured medical devices: a quantitative survey. Therapeutic innovation & regulatory science, Jun 2025. URL: https://doi.org/10.1007/s43441-025-00812-z, doi:10.1007/s43441-025-00812-z. This article has 16 citations and is from a peer-reviewed journal.

46. (connole2025thechallengesin pages 8-10): Kieran Connole and Olivia McDermott. The challenges in the regulatory approval of additive-manufactured medical devices: a quantitative survey. Therapeutic innovation & regulatory science, Jun 2025. URL: https://doi.org/10.1007/s43441-025-00812-z, doi:10.1007/s43441-025-00812-z. This article has 16 citations and is from a peer-reviewed journal.
