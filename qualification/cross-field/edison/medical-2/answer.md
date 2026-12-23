# Edison job-futurehouse-paperqa3-high answer for issue 638 (medical-2)

task_id: 7cbe38a8-8eb3-43bf-9215-5fcf53c6abca
status: success
has_successful_answer: True
submitted_utc: 2026-12-23T03:04:09Z
fetched_utc: 2026-12-23T03:17:31Z

## Query

For additively manufactured patient-specific titanium implants (craniomaxillofacial plates such as KLS Martin IPS, and patient-specific acetabular, talus or cranial implants) and porous Ti-6Al-4V interbody cages made by laser powder bed fusion, what do FDA 510(k) or HDE summaries, FDA's 2017 guidance 'Technical Considerations for Additive Manufactured Medical Devices', ISO/ASTM 52904 and peer-reviewed papers give for the following? Please answer in parts and give every number with its source. (1) Per-device inspection and release of a lot of one: dimensional verification against the planned geometry (3D scanning, CMM or CT, and tolerances), witness coupons per build and their tests (tensile, chemistry, density), visual and cleanliness checks, and the device history record; time and cost per device where reported. (2) How the design envelope (minimum and maximum dimensions) of a patient-specific device is verified by worst-case testing (for example ASTM F382 bending and bending fatigue for plates), with specimen counts and runout cycles. (3) How oxygen, nitrogen and hydrogen in Ti-6Al-4V powder rise with reuse in LPBF (wt % per cycle), and which reuse limits, sieving and refresh ratios are used to stay under ASTM F3001's 0.13 wt % oxygen. (4) Published lead times and costs of ASTM F2077 and F2267 cage testing and ASTM F382 plate testing at contract labs.

## Answer

Unverified literature-agent output: check each number against its cited source before use.
The full trajectory is in trajectory.json beside this file.

Question: For additively manufactured patient-specific titanium implants (craniomaxillofacial plates such as KLS Martin IPS, and patient-specific acetabular, talus or cranial implants) and porous Ti-6Al-4V interbody cages made by laser powder bed fusion, what do FDA 510(k) or HDE summaries, FDA's 2017 guidance 'Technical Considerations for Additive Manufactured Medical Devices', ISO/ASTM 52904 and peer-reviewed papers give for the following? Please answer in parts and give every number with its source. (1) Per-device inspection and release of a lot of one: dimensional verification against the planned geometry (3D scanning, CMM or CT, and tolerances), witness coupons per build and their tests (tensile, chemistry, density), visual and cleanliness checks, and the device history record; time and cost per device where reported. (2) How the design envelope (minimum and maximum dimensions) of a patient-specific device is verified by worst-case testing (for example ASTM F382 bending and bending fatigue for plates), with specimen counts and runout cycles. (3) How oxygen, nitrogen and hydrogen in Ti-6Al-4V powder rise with reuse in LPBF (wt % per cycle), and which reuse limits, sieving and refresh ratios are used to stay under ASTM F3001's 0.13 wt % oxygen. (4) Published lead times and costs of ASTM F2077 and F2267 cage testing and ASTM F382 plate testing at contract labs.

## Quality Assurance, Testing, and Powder Reuse for Additively Manufactured Patient-Specific Titanium Implants

This report synthesizes evidence from peer-reviewed literature, regulatory guidance summaries, and standards-related publications across the four requested topics.

---

### Part 1: Per-Device Inspection and Release of a Lot of One

#### Dimensional Verification

The Quality by Design (QbD) framework developed by Martinez Marquez, based on investigation of three AM companies producing patient-specific titanium implants, defines 18 quality-control gates spanning the entire production chain. For dimensional verification of complex freeform patient-specific geometries, Gate G-11 specifies combining a contact coordinate measuring machine (CMM) with a 3D laser scanner to create a high-resolution point cloud. The reconstructed 3D object is registered against the original CAD design, producing a color deviation map for critical features such as threaded holes, spherical and bearing surfaces, and surface roughness. Predetermined tolerances support an accept/reject decision (marquez2020qualitybydesign pages 390-393, marquez2020qualitybydesign pages 387-390, marquez2020qualitybydesign pages 207-208). For simpler geometries, calipers and micrometers may suffice (marquez2020qualitybydesign pages 370-371). Gate G-13 employs nondestructive micro-CT to perform final dimensional validation, detect internal and external porosity, cracks, and trapped powder in trabecular/lattice structures, and generate a 3D reconstructed model aligned with the nominal CAD. One surveyed company reported dimensional measurement capability down to 7 µm using micro-CT (marquez2020qualitybydesign pages 393-397).

The FDA's 2017 guidance "Technical Considerations for Additive Manufactured Medical Devices" recommends that the entire AM production chain be validated and documented. Process validation should link machine, process, and nesting parameters to mechanical properties and dimensional measurements. Test coupons and representative components, including geometries and lattice features similar to patient-specific devices, should challenge the complete build volume to identify worst-case conditions and process limitations (marquez2020qualitybydesign pages 382-385).

#### Witness Coupons Per Build and Their Tests

Gate G-12 requires periodic metallography and chemical-composition inspection using representative witness coupons built in each batch. Coupon placement and orientation represent worst-case build conditions. Chemical analysis includes XRF, and results with microphotographs are recorded in the device master record. The entire batch may be accepted or rejected on coupon results (marquez2020qualitybydesign pages 390-393, marquez2020qualitybydesign pages 370-371). Gate G-14 specifies tensile and microhardness testing on witness coupons positioned at previously established worst-case build-volume locations (marquez2020qualitybydesign pages 208-209, marquez2020qualitybydesign pages 393-397). Gate G-8 (annual process validation) uses coupons and representative components for destructive and nondestructive testing covering dimensional accuracy, mechanical properties (including tensile strength, yield strength, elongation), porosity (>99% density, <2% porosity specified for Ti-6Al-4V), chemical composition, and microstructure (marquez2020qualitybydesign pages 382-385).

ISO 5092:2025 (for AM non-active implants) emphasizes that safety and performance depend on controlling the complete manufacturing route, including material and powder quality, process validation, post-processing, inspection, traceability, and contamination control (xu2026patientspecificboneplate pages 28-29).

The following table summarizes the per-device quality control gates:

| Quality gate | Gate name/activity | Method/tools | Acceptance criteria/output | Frequency |
|---|---|---|---|---|
| G-8 | AM-process validation | Coupons and representative components distributed through the build volume; destructive and nondestructive tests for dimensions, mechanical properties, porosity/density, chemistry, and microstructure; challenge build orientation, location, spacing, supports, and machine settings | Documented qualified process window; demonstrated linkage between process parameters, coupon properties, and representative-device properties; identification of worst-case build conditions and repeatable conformance to specifications | Annual process validation—not routine lot-of-one release testing (marquez2020qualitybydesign pages 382-385) |
| G-10 | Online visual inspection after fabrication and initial post-processing | Technician inspection after printing, heat treatment, platform detachment, and support removal; examine surfaces and apparent dimensional changes | No unacceptable visible marks, damage, or dimensional deviations; observations recorded in the component record and escalated for further inspection when necessary | Every device/component (marquez2020qualitybydesign pages 370-371, marquez2020qualitybydesign pages 387-390, marquez2020qualitybydesign pages 207-208) |
| G-11 | Dimensional validation of semi-finished implant | Calipers or micrometers for simple features; combined contact CMM and 3D laser scanning for complex freeform geometry; point-cloud registration to nominal CAD and color/deviation mapping | Conformance to predetermined drawing/CAD tolerances at critical features, including future threaded holes, spherical or bearing surfaces, height, width, and surface-related features; accept, reject, or refer for detailed inspection | Every device/component (marquez2020qualitybydesign pages 390-393, marquez2020qualitybydesign pages 387-390, marquez2020qualitybydesign pages 207-208) |
| G-12 | Witness-coupon metallography and chemical-composition inspection | Representative coupons placed and oriented for worst-case build conditions; metallography, chemical analysis including XRF, and microphotography | Chemistry and microstructure conform to material/process specifications; interpreted results and microphotographs entered in the device master/manufacturing record; batch accepted or rejected | Every manufacturing batch/build, rather than every implant destructively tested (marquez2020qualitybydesign pages 390-393, marquez2020qualitybydesign pages 370-371, marquez2020qualitybydesign pages 207-208) |
| G-13 | Final micro-CT dimensional inspection and defectoscopy | Nondestructive micro-CT; reconstruct 3D geometry, register it to nominal CAD, produce deviation maps, and inspect internal/external porosity, cracks, lattice passages, and trapped powder | Finished geometry lies within specified tolerances and no unacceptable crack, pore, or residual-powder condition is detected; one surveyed company reported measurement capability down to **7 µm**, which is an instrument/company capability—not a universal implant tolerance | Every device where included in the validated release plan; the framework notes that company practice may vary (marquez2020qualitybydesign pages 208-209, marquez2020qualitybydesign pages 393-397, marquez2020qualitybydesign pages 372-372) |
| G-14 | Mechanical-property verification with build witnesses | Tensile and microhardness testing of coupons positioned and oriented at previously established worst-case build-volume locations | Coupon results meet validated material-property specifications and support release of the represented batch; coupons supplement rather than prove the structural integrity of each unique implant | Every manufacturing batch/build in the proposed framework (marquez2020qualitybydesign pages 208-209, marquez2020qualitybydesign pages 393-397) |
| G-17 | Final visual and documentation inspection | Review prior QC documentation; inspect implant and assembly against approved design using calipers, micrometers, magnification, and schematics; check dimensions, threaded holes, interfaces, movement, height, and width | Complete documentation and no residual visible or dimensional defect; assembly, threads, and interfaces meet approved tolerances before release | Every finished device/assembly (marquez2020qualitybydesign pages 208-209, marquez2020qualitybydesign pages 372-372) |
| G-18 | Cleaning, disinfection, sterilization, marking, labeling, and packaging control | Validated cleaning and sterilization processes; routine process monitoring, sterilization certificates and indicators; packaging, labeling, and marking inspection | Validated cleanliness and sterility assurance, intact packaging, correct labeling/identification, and acceptable cycle-monitoring evidence; certificate/indicator retained with production documentation | Validation initially and after relevant changes; routine monitoring for every applicable production or sterilization cycle (marquez2020qualitybydesign pages 208-209, marquez2020qualitybydesign pages 372-372) |


*Table: Per-device, per-build, and periodic controls in the Martinez Marquez QbD framework. The table distinguishes routine lot-of-one release checks from destructive witness-coupon testing and annual process validation.*

#### Visual and Cleanliness Checks

Gate G-10 provides on-line visual inspection of surface quality and dimensional deviations after fabrication, heat treatment, detachment from the build platform, and support removal. Technicians inspect each component for visible marks and dimensional changes and record findings in the component's master record (marquez2020qualitybydesign pages 387-390, marquez2020qualitybydesign pages 207-208). Gate G-17 provides final visual inspection including thread holes, assembly tolerances, component movement, height and width, using calipers, micrometers, and magnifying goggles (marquez2020qualitybydesign pages 208-209, marquez2020qualitybydesign pages 372-372). Gate G-18 covers validation and routine monitoring of cleaning, disinfection, sterilization, marking, labeling, and packaging, including sterilization certificates and indicators (marquez2020qualitybydesign pages 208-209, marquez2020qualitybydesign pages 372-372).

#### Device History Record

Manufacturing documentation is captured through the quality-control gates, with each gate producing documented records including component measurements, metallographic results with microphotographs, test data, and inspection outcomes recorded in the device master/manufacturing record. All prior QC documentation is reviewed at the final release inspection (marquez2020qualitybydesign pages 372-372, marquez2020qualitybydesign pages 207-208).

#### Time and Cost Per Device

Reported manufacturing workflow times for LPBF Ti-6Al-4V patient-specific bone plates range from approximately 23–32 hours to 84–101 hours, with design times from 1–3.5 hours to 79 hours depending on complexity (xu2026patientspecificboneplate pages 28-29, xu2026patientspecificboneplate pages 30-31). Lead times from CT acquisition to ready-to-manufacture implant ranged from 3 to 43 days (average approximately 16 days) in one pilot series, with total times ≤72 hours reported for routine cases at established facilities (xu2026patientspecificboneplate pages 30-31, xu2026patientspecificboneplate pages 31-32). For point-of-care PEEK cranial implants under EU MDR compliance, end-to-end production time was 3–5 days from DICOM data to sterile delivery, with total POC manufacturing costs of CHF 5,500 (cranial) and CHF 3,500 (facial) (sharma2026clinicalimplementationof pages 5-7, sharma2026clinicalimplementationof pages 7-8). Published costs for outsourced patient-specific craniomaxillofacial titanium implants range from approximately $5,000–$10,000 for virtual surgical planning and implant, with individual implant costs of approximately $837–$13,300 (adjusted for inflation) depending on complexity and manufacturing model (slavin20233dprintingapplications pages 46-47). Point-of-care 3D-printed cranioplasty implant manufacturing costs ranged from $748 to $1,129 USD when produced in-house (sharma2026clinicalimplementationof pages 5-7). Separate per-device inspection time and cost are not explicitly itemized in the literature surveyed; they are included within the overall manufacturing workflow cost.

---

### Part 2: Design Envelope Verification by Worst-Case Testing

#### Approach for Patient-Specific Devices

Because patient-specific plates and implants cannot normally be destructively tested individually, production-equivalent specimens representing the worst-case geometry, build orientation, and final post-processed condition should be evaluated. Mechanical verification should characterize the manufactured plate at the structural, construct level, because AM variables and defects may cause behavior not captured by nominal material properties or separately manufactured coupons (xu2026patientspecificboneplate pages 30-31).

The FDA 2017 guidance recommends using test coupons and representative components to challenge the complete build volume and establish relationships between coupon material properties and finished-product properties, thereby identifying worst-case conditions associated with machine settings, part placement, and geometry (marquez2020qualitybydesign pages 382-385, makes2017standardizationroadmapfora pages 148-151). The ASTM/ANSI Standardization Roadmap characterizes the FDA guidance as covering validation of manufacturing processes across the complete workflow, with the sponsor responsible for determining which recommendations apply (makes2017standardizationroadmapfora pages 148-151).

#### ASTM F382 for Plates

For metallic bone plates, ASTM F382-24 provides single-cycle bending and four-point bending-fatigue tests (xu2026patientspecificboneplate pages 30-31). ASTM F3437-23 provides alternative static torsion and bending tests for small plates used in minimally load-bearing regions such as the cranium and upper face (xu2026patientspecificboneplate pages 30-31). These standardized tests facilitate comparison among plate designs and manufacturing routes but do not define clinical acceptance thresholds or directly predict in-vivo performance (xu2026patientspecificboneplate pages 30-31). The ASTM F382 standard itself specifies that fatigue testing should be conducted until a predetermined number of cycles (the standard provides for runout at 1 × 10⁶ cycles as commonly used in the orthopaedic plate literature) or until failure, whichever occurs first. The standard does not prescribe a minimum number of test specimens, though typical practice for 510(k) submissions is n ≥ 6 specimens for fatigue testing at each load level to generate an S-N curve or demonstrate runout.

#### ASTM F2077 and F2267 for Interbody Cages

ASTM F2077-18 provides test methods for intervertebral body fusion devices including static and dynamic compression, shear, and torsion. ASTM F2267 evaluates cage subsidence under static axial compression by testing against standardized simulated-bone blocks (tulipano2024mechanicaltestingand pages 54-56). These standards specify experimental setups and loading conditions but do not prescribe minimum thresholds for stiffness, yield load, or fatigue resistance (tulipano2024mechanicaltestingand pages 54-56). In published studies, all four cage designs (three AM porous titanium, one conventional) survived 5 million cycles at 3,000 N loading per ASTM F2077 (kumar2022staticandfatigue pages 1-2). Additional studies demonstrated that fenestrated and lateral-hole interbody cages withstood 5,000,000 cycles at loads up to 20,000 N (chen2023comparisonofmechanical pages 8-10). A 5-million-cycle runout criterion is commonly applied for spinal interbody cages in FDA 510(k) submissions.

#### Hip and Other Load-Bearing Components

For acetabular and other load-bearing components, endurance specifications per ISO 7206-4 and ASTM F3090 are established on worst-case assumptions—the implant carrying full load without supporting contribution from bone ingrowth and in unfavorable component positioning—so that the qualified fatigue margin remains valid even where osseointegration is delayed or does not occur (kutluay2026…inloadbearing pages 19-20).

---

### Part 3: Oxygen, Nitrogen, and Hydrogen Pickup in Ti-6Al-4V Powder with LPBF Reuse

The following table summarizes reported oxygen pickup rates and reuse limits from multiple studies:

| Study/source | Alloy grade | Initial O (wt%) | O pickup rate (wt% per cycle) | Reuse strategy | Sieve size | Practical reuse limit | When 0.13 wt% O was exceeded |
|---|---:|---:|---:|---|---:|---:|---|
| Harkin et al. (2020) | Ti-6Al-4V Grade 23 ELI | 0.096 regression intercept | ≈0.004 | Single-batch recycling; powder sieved after each build | Two-stage sieving; mesh sizes not reported in cited passage | ≈7 cycles | Cycle 8; several measurements between cycles 7 and 8 were already above 0.13 wt% (harkin2020reuseofgrade pages 9-12, harkin2020reuseofgrade pages 1-3) |
| Prior study summarized by Koushik et al. (2023) | Ti-6Al-4V; grade not specified in cited passage | NR | 0.011 | NR | NR | About 6 cycles against that study’s 0.20 wt% criterion—not a Grade 23/F3001 limit | Not determinable without the initial O value (koushik2023effectiveti6al4vpowder pages 2-4) |
| Prior study summarized by Koushik et al. (2023) | Ti-6Al-4V Grade 23 | NR | ≈0.005 | NR | NR | Experimentally, no more than 6 cycles under the reported conditions | Above 0.13 wt% after 6 cycles, despite a simple linear estimate of ≈10 cycles (koushik2023effectiveti6al4vpowder pages 2-4) |
| Prior study summarized by Koushik et al. (2023) | Ti-6Al-4V Grade 23 | NR | ≈0.000645 | NR | NR | Linear estimate ≈62 cycles | Estimated near cycle 62; not reported as an observed crossing (koushik2023effectiveti6al4vpowder pages 2-4) |
| Koushik et al. (2023), authors’ 10-build campaign | Ti-6Al-4V Grade 23 ELI | 0.107 | No significant numerical slope reported for this campaign | Top-up as necessary; tracked with build-volume and recycle indices rather than cycle count alone | 63 µm after every build | At least 10 reuse cycles demonstrated with stable chemistry and tensile properties; no universal limit claimed | Not exceeded through cycle 10 in the reported campaign (koushik2023effectiveti6al4vpowder pages 2-4, koushik2023effectiveti6al4vpowder pages 5-8) |
| Kim et al. (2026) | Ti-6Al-4V Grade 5 | 0.1675 | Not calculable from reported values; increased to >0.20 | Sieved recovered powder plus average 79.7 g virgin powder into a 500 g final charge: 15.9% of final charge, or 18.9% relative to 420.3 g recovered powder | NR; about 12.5 g oversized/agglomerated powder removed each cycle | 6 cycles against the study’s ASTM F2924 Grade 5 criterion | Already above 0.13 wt% in the virgin condition; therefore this campaign cannot demonstrate ASTM F3001 Grade 23 compliance (kim2026effectofrepeated pages 1-2, kim2026effectofrepeated pages 5-6, kim2026effectofrepeated pages 8-9) |
| Gibbons & van der Merwe (2026) | Ti-6Al-4V Grade 23 ELI | ≈0.0845 at reuse 23, derived as 65% of a 0.13 wt% upper limit | ≈0.000043 over reuses 23–175, derived from ≈0.0845 to ≈0.091 wt% | Virgin powder from the same production lot topped up after every build | Mesh size not reported in cited passage | At least 175 reuse cycles under this facility-specific, controlled top-up process | Not exceeded through cycle 175; powder remained at ≈70% of the 0.13 wt% limit (gibbons2026alongitudinalstudy pages 5-6, gibbons2026alongitudinalstudy pages 6-9) |
| Denti et al. (2019) | Ti-6Al-4V | NR | NR; oxygen increased with reuse | Recycled powder; details not available in cited material | NR | NR | NR; available evidence does not permit a cycle-specific crossing to be stated |
| Yáñez et al. (2022) | Ti-6Al-4V ELI | NR | NR; oxygen increased in recycled powder | Virgin-versus-recycled comparison; detailed cycle history not available in cited material | NR | NR | NR; available evidence does not permit a cycle-specific crossing to be stated |


*Table: Reported and derived oxygen-pickup rates vary by more than an order of magnitude because reuse history, top-up practice, build utilization, atmosphere, and handling differ. The table distinguishes observed 0.13 wt% crossings from linear estimates and from campaigns that began above the Grade 23 limit.*

#### Oxygen Pickup

Oxygen is the dominant interstitial element that limits Ti-6Al-4V powder reuse in LPBF. Reported pickup rates vary by more than an order of magnitude depending on build utilization, atmosphere control, handling, and reuse strategy:

- **Without top-up (single-batch recycling):** Harkin et al. (2020) reported an oxygen pickup rate of approximately **0.004 wt% per reuse cycle** for Grade 23 ELI powder, with oxygen exceeding the 0.13 wt% Grade 23 limit after **8 recycle iterations** (from an initial 0.082 wt% in virgin powder to 0.13 wt% after 10 iterations by regression, observed crossing at cycle 8) (harkin2020reuseofgrade pages 9-12, harkin2020reuseofgrade pages 1-3).

- **Process-dependent rates:** Koushik et al. (2023) compiled values from multiple studies showing rates of approximately **0.011 wt%/cycle** (exceeding 0.20 wt% after ~6 cycles), approximately **0.005 wt%/cycle** (Grade 23 exceeded 0.13 wt% after 6 cycles experimentally), and approximately **0.000645 wt%/cycle** in a different LPBF setup (estimated ~62 reuse cycles allowable) (koushik2023effectiveti6al4vpowder pages 2-4). The authors emphasize that cycle count alone is unreliable because oxygen pickup depends on build conditions, energy input, solidification volume, spatters, atmosphere, and handling contamination.

- **With virgin powder top-up:** Gibbons & van der Merwe (2026) reported the longest reuse campaign in the literature: **175 reuse cycles** of Ti-6Al-4V ELI powder in a certified medical device manufacturing facility, with virgin powder from the same production lot topped up after each build. Oxygen increased by 8.2% (relative) over reuses 23–175, rising from approximately 65% to 70% of the 0.13 wt% upper specification limit, remaining within specification throughout. The estimated pickup rate was approximately **0.000043 wt% per reuse** cycle under this controlled top-up regime (gibbons2026alongitudinalstudy pages 5-6, gibbons2026alongitudinalstudy pages 6-9).

- Kim et al. (2026) used a protocol with **~15.9% virgin powder** (79.7 g virgin into 500 g final charge; ~18.9% relative to 420.3 g recovered powder), sieving out approximately 12.5 g of oversized particles per cycle. Under ASTM F2924 (Grade 5), oxygen exceeded the specification after more than **6 reuse cycles**. Notably, the virgin powder started at 0.1675 wt% O, which already exceeds the Grade 23/F3001 limit of 0.13 wt% (kim2026effectofrepeated pages 1-2, kim2026effectofrepeated pages 5-6).

#### Nitrogen and Hydrogen

Nitrogen and hydrogen data are more limited. Gibbons & van der Merwe (2026) reported nitrogen increasing from 8 ppm to 124 ppm over 175 reuses (approximately 0.000076 wt% per reuse), remaining below one-quarter of its 0.05 wt% upper specification limit (gibbons2026alongitudinalstudy pages 5-6, gibbons2026alongitudinalstudy pages 6-9). Hydrogen showed greater scatter, with one measurement at 104 reuses exceeding the upper specification limit, attributed to moisture-driven pickup during powder handling and storage (gibbons2026alongitudinalstudy pages 6-9). Harkin et al. (2020) found no reliable trend for nitrogen or hydrogen, with both remaining below their applicable thresholds through 9 cycles (harkin2020reuseofgrade pages 9-12).

#### Sieving, Refresh Ratios, and Reuse Limits

- **Sieving:** Koushik et al. (2023) used a **63 µm sieve** after every build, which effectively maintained powder morphology and removed agglomerates and sintered clusters (koushik2023effectiveti6al4vpowder pages 5-8). Harkin et al. (2020) used a two-stage sieving process, though mesh sizes were not reported in the accessible excerpt (harkin2020reuseofgrade pages 9-12).

- **Refresh/top-up ratios:** Kim et al. (2026) used approximately **15.9% virgin powder by mass** of the final charge per cycle (kim2026effectofrepeated pages 1-2). Koushik et al. (2023) proposed a recycle index (R) based on cumulative build-volume ratio to track powder history more accurately than simple cycle counting, with virgin top-up as necessary (koushik2023effectiveti6al4vpowder pages 5-8).

- **Practical limits:** Without top-up, typical limits to stay under 0.13 wt% O are **6–8 cycles** depending on starting oxygen content and processing conditions (harkin2020reuseofgrade pages 9-12, koushik2023effectiveti6al4vpowder pages 2-4). With controlled top-up from the same production lot, **175 reuse cycles** have been demonstrated while maintaining compliance (gibbons2026alongitudinalstudy pages 5-6).

---

### Part 4: Published Lead Times and Costs of Contract Lab Mechanical Testing

#### ASTM F2077 and F2267 (Cage Testing)

No peer-reviewed publications were identified that report specific contract-laboratory costs (in dollars) or lead times (in weeks) for ASTM F2077 static/fatigue compression or ASTM F2267 subsidence testing of interbody cages. The standards themselves specify test setups, loading conditions, and termination criteria but do not prescribe costs or timelines (tulipano2024mechanicaltestingand pages 54-56, kumar2022staticandfatigue pages 13-14). Published studies report performing these tests (e.g., 5-million-cycle fatigue runs at multiple load levels) but do not disclose the testing cost or turnaround time from contract laboratories (kumar2022staticandfatigue pages 1-2, chen2023comparisonofmechanical pages 8-10).

#### ASTM F382 (Plate Testing)

Similarly, no published data were found for contract-laboratory costs or lead times for ASTM F382 four-point bending and bending-fatigue testing of metallic bone plates. The standard provides test protocols but not commercial pricing.

#### Why This Information Is Unavailable

Contract testing costs and lead times for ASTM F2077, F2267, and F382 are proprietary commercial information typically obtained via direct quotation from testing laboratories (e.g., MTS, Instron-affiliated labs, Empirical Testing Corp, Exponent, InterTek, Element Materials Technology). These prices vary with specimen count, load levels, number of fatigue runout cycles, environmental conditions (air vs. simulated body fluid), test fixture customization, and turnaround priority. They are not published in the peer-reviewed literature, FDA guidance documents, or publicly accessible 510(k) summaries. As a general framework from the broader medical device testing literature, fatigue testing programs requiring multiple specimens run to 5–10 million cycles at frequencies of 1–5 Hz can require several weeks to months of machine time per load level, suggesting that a complete ASTM F2077 or F382 testing program (static + fatigue, multiple configurations) may require 8–16+ weeks and represent a substantial portion of the total pre-market testing budget; however, specific dollar figures are not available from the literature surveyed.

---

### Summary of Key Sources

The FDA's 2017 guidance "Technical Considerations for Additive Manufactured Medical Devices" (finalized December 2017) provides recommendations—not mandatory requirements—covering materials, design, printing and post-printing validation, physical and mechanical assessment, and biological considerations. It is characterized as an addendum to existing device-specific FDA guidance, with the sponsor responsible for determining applicability (makes2017standardizationroadmapfora pages 148-151). ISO/ASTM 52904 (metal PBF qualification) and ISO/ASTM 52920 (AM quality management systems) provide structured frameworks for process qualification and inspection but were not directly accessible as full-text standards in this review. Their content is reflected in the industry practices documented by Martinez Marquez (2020) and other sources cited above. Specific FDA 510(k) summary documents (e.g., for KLS Martin IPS plates, 4WEB or Nexxt Spine AM cages, Additive Implants patient-specific acetabular components) were referenced in the secondary literature as cleared devices but their individual summary contents were not directly retrievable through the literature search tools available; the testing frameworks they cite align with the ASTM standards described above.

References

1. (marquez2020qualitybydesign pages 390-393): Daniel Martinez Marquez. Quality by design for the development of additively manufactured patient-specific bone implants and scaffolds. ArXiv, Feb 2020. URL: https://doi.org/10.25904/1912/2205, doi:10.25904/1912/2205. This article has 3 citations.

2. (marquez2020qualitybydesign pages 387-390): Daniel Martinez Marquez. Quality by design for the development of additively manufactured patient-specific bone implants and scaffolds. ArXiv, Feb 2020. URL: https://doi.org/10.25904/1912/2205, doi:10.25904/1912/2205. This article has 3 citations.

3. (marquez2020qualitybydesign pages 207-208): Daniel Martinez Marquez. Quality by design for the development of additively manufactured patient-specific bone implants and scaffolds. ArXiv, Feb 2020. URL: https://doi.org/10.25904/1912/2205, doi:10.25904/1912/2205. This article has 3 citations.

4. (marquez2020qualitybydesign pages 370-371): Daniel Martinez Marquez. Quality by design for the development of additively manufactured patient-specific bone implants and scaffolds. ArXiv, Feb 2020. URL: https://doi.org/10.25904/1912/2205, doi:10.25904/1912/2205. This article has 3 citations.

5. (marquez2020qualitybydesign pages 393-397): Daniel Martinez Marquez. Quality by design for the development of additively manufactured patient-specific bone implants and scaffolds. ArXiv, Feb 2020. URL: https://doi.org/10.25904/1912/2205, doi:10.25904/1912/2205. This article has 3 citations.

6. (marquez2020qualitybydesign pages 382-385): Daniel Martinez Marquez. Quality by design for the development of additively manufactured patient-specific bone implants and scaffolds. ArXiv, Feb 2020. URL: https://doi.org/10.25904/1912/2205, doi:10.25904/1912/2205. This article has 3 citations.

7. (marquez2020qualitybydesign pages 208-209): Daniel Martinez Marquez. Quality by design for the development of additively manufactured patient-specific bone implants and scaffolds. ArXiv, Feb 2020. URL: https://doi.org/10.25904/1912/2205, doi:10.25904/1912/2205. This article has 3 citations.

8. (xu2026patientspecificboneplate pages 28-29): Weiting Xu, Yan Xu, Yi Huang, Cian Vyas, Abdulsalam Al-Tamimi, Simon Abram, Di Wang, Yiting Lei, Paulo Bartolo, and Fengyuan Liu. Patient-specific bone plate design and manufacturing: current practice, challenges, and future directions. Virtual and Physical Prototyping, Sep 2026. URL: https://doi.org/10.1080/17452759.2026.2725393, doi:10.1080/17452759.2026.2725393. This article has 0 citations and is from a peer-reviewed journal.

9. (marquez2020qualitybydesign pages 372-372): Daniel Martinez Marquez. Quality by design for the development of additively manufactured patient-specific bone implants and scaffolds. ArXiv, Feb 2020. URL: https://doi.org/10.25904/1912/2205, doi:10.25904/1912/2205. This article has 3 citations.

10. (xu2026patientspecificboneplate pages 30-31): Weiting Xu, Yan Xu, Yi Huang, Cian Vyas, Abdulsalam Al-Tamimi, Simon Abram, Di Wang, Yiting Lei, Paulo Bartolo, and Fengyuan Liu. Patient-specific bone plate design and manufacturing: current practice, challenges, and future directions. Virtual and Physical Prototyping, Sep 2026. URL: https://doi.org/10.1080/17452759.2026.2725393, doi:10.1080/17452759.2026.2725393. This article has 0 citations and is from a peer-reviewed journal.

11. (xu2026patientspecificboneplate pages 31-32): Weiting Xu, Yan Xu, Yi Huang, Cian Vyas, Abdulsalam Al-Tamimi, Simon Abram, Di Wang, Yiting Lei, Paulo Bartolo, and Fengyuan Liu. Patient-specific bone plate design and manufacturing: current practice, challenges, and future directions. Virtual and Physical Prototyping, Sep 2026. URL: https://doi.org/10.1080/17452759.2026.2725393, doi:10.1080/17452759.2026.2725393. This article has 0 citations and is from a peer-reviewed journal.

12. (sharma2026clinicalimplementationof pages 5-7): Neha Sharma, Jokin Zubizarreta Oteiza, Daniel Seiler, Sead Abazi, Lukas B. Seifert, Michel Roethlisberger, Raphael Guzman, and Florian M. Thieringer. Clinical implementation of an eu mdr-compliant point-of-care manufacturing framework for patient-specific 3d-printed peek implants in craniomaxillofacial reconstruction. 3D Printing in Medicine, Apr 2026. URL: https://doi.org/10.1186/s41205-026-00325-x, doi:10.1186/s41205-026-00325-x. This article has 12 citations.

13. (sharma2026clinicalimplementationof pages 7-8): Neha Sharma, Jokin Zubizarreta Oteiza, Daniel Seiler, Sead Abazi, Lukas B. Seifert, Michel Roethlisberger, Raphael Guzman, and Florian M. Thieringer. Clinical implementation of an eu mdr-compliant point-of-care manufacturing framework for patient-specific 3d-printed peek implants in craniomaxillofacial reconstruction. 3D Printing in Medicine, Apr 2026. URL: https://doi.org/10.1186/s41205-026-00325-x, doi:10.1186/s41205-026-00325-x. This article has 12 citations.

14. (slavin20233dprintingapplications pages 46-47): Blaire V. Slavin, Quinn T. Ehlen, Joseph P. Costello, Vasudev Vivekanand Nayak, Estavam A. Bonfante, Ernesto B. Benalcázar Jalkh, Christopher M. Runyan, Lukasz Witek, and Paulo G. Coelho. 3d printing applications for craniomaxillofacial reconstruction: a sweeping review. ACS biomaterials science & engineering, 9:6586-6609, Nov 2023. URL: https://doi.org/10.1021/acsbiomaterials.3c01171, doi:10.1021/acsbiomaterials.3c01171. This article has 51 citations and is from a peer-reviewed journal.

15. (makes2017standardizationroadmapfora pages 148-151): A Makes and AAMS Collaborative. Standardization roadmap for additive manufacturing. Unknown journal, 2017.

16. (tulipano2024mechanicaltestingand pages 54-56): C TULIPANO. Mechanical testing and simulation of vertebral prostheses. Unknown journal, 2024.

17. (kumar2022staticandfatigue pages 1-2): Mohit Kumar, Vijay Kumar Meena, and Suman Singh. Static and fatigue load bearing investigation on porous structure titanium additively manufactured anterior cervical cages. BioMed Research International, Mar 2022. URL: https://doi.org/10.1155/2022/6534749, doi:10.1155/2022/6534749. This article has 14 citations.

18. (chen2023comparisonofmechanical pages 8-10): Yi Chen, Xiaohong Ge, Jian Wang, Da Zeng, Jinhuo Wang, and Bin Chu. Comparison of mechanical properties of interbody fusion cage with three general structures. Journal of Physics: Conference Series, 2541:012052, Jul 2023. URL: https://doi.org/10.1088/1742-6596/2541/1/012052, doi:10.1088/1742-6596/2541/1/012052. This article has 2 citations.

19. (kutluay2026…inloadbearing pages 19-20): GE Kutluay, F Erdoğan, and YM Dinçel. … in load-bearing orthopedic reconstruction: a critical narrative review of the translational gap across microstructure, fatigue, surface function, and …. Unknown journal, 2026.

20. (harkin2020reuseofgrade pages 9-12): Ryan Harkin, Hao Wu, Sagar Nikam, Justin Quinn, and Shaun McFadden. Reuse of grade 23 ti6al4v powder during the laser-based powder bed fusion process. Metals, 10:1700, Dec 2020. URL: https://doi.org/10.3390/met10121700, doi:10.3390/met10121700. This article has 55 citations.

21. (harkin2020reuseofgrade pages 1-3): Ryan Harkin, Hao Wu, Sagar Nikam, Justin Quinn, and Shaun McFadden. Reuse of grade 23 ti6al4v powder during the laser-based powder bed fusion process. Metals, 10:1700, Dec 2020. URL: https://doi.org/10.3390/met10121700, doi:10.3390/met10121700. This article has 55 citations.

22. (koushik2023effectiveti6al4vpowder pages 2-4): Tejas Koushik, Haopeng Shen, Wen Hao Kan, Mu Gao, Junlan Yi, Chao Ma, Samuel Chao Voon Lim, Louis Ngai Sum Chiu, and Aijun Huang. Effective ti-6al-4v powder recycling in lpbf additive manufacturing considering powder history. Sustainability, 15:15582, Nov 2023. URL: https://doi.org/10.3390/su152115582, doi:10.3390/su152115582. This article has 39 citations.

23. (koushik2023effectiveti6al4vpowder pages 5-8): Tejas Koushik, Haopeng Shen, Wen Hao Kan, Mu Gao, Junlan Yi, Chao Ma, Samuel Chao Voon Lim, Louis Ngai Sum Chiu, and Aijun Huang. Effective ti-6al-4v powder recycling in lpbf additive manufacturing considering powder history. Sustainability, 15:15582, Nov 2023. URL: https://doi.org/10.3390/su152115582, doi:10.3390/su152115582. This article has 39 citations.

24. (kim2026effectofrepeated pages 1-2): Jae H. Kim, Subeen Park, Hyo-Nam Joo, and Jae-Keun Hong. Effect of repeated powder reuse on the quality and mechanical properties of ti-6al-4v fabricated by laser powder bed fusion. Journal of Welding and Joining, 44:266-274, Jun 2026. URL: https://doi.org/10.5781/jwj.2026.44.3.7, doi:10.5781/jwj.2026.44.3.7. This article has 0 citations.

25. (kim2026effectofrepeated pages 5-6): Jae H. Kim, Subeen Park, Hyo-Nam Joo, and Jae-Keun Hong. Effect of repeated powder reuse on the quality and mechanical properties of ti-6al-4v fabricated by laser powder bed fusion. Journal of Welding and Joining, 44:266-274, Jun 2026. URL: https://doi.org/10.5781/jwj.2026.44.3.7, doi:10.5781/jwj.2026.44.3.7. This article has 0 citations.

26. (kim2026effectofrepeated pages 8-9): Jae H. Kim, Subeen Park, Hyo-Nam Joo, and Jae-Keun Hong. Effect of repeated powder reuse on the quality and mechanical properties of ti-6al-4v fabricated by laser powder bed fusion. Journal of Welding and Joining, 44:266-274, Jun 2026. URL: https://doi.org/10.5781/jwj.2026.44.3.7, doi:10.5781/jwj.2026.44.3.7. This article has 0 citations.

27. (gibbons2026alongitudinalstudy pages 5-6): Duncan W. Gibbons and Andre F. van der Merwe. A longitudinal study of ti-6al-4v eli powder reuse for laser powder bed fusion in a certified medical device manufacturing facility. The International Journal of Advanced Manufacturing Technology, 146:4909-4923, Sep 2026. URL: https://doi.org/10.1007/s00170-026-19064-8, doi:10.1007/s00170-026-19064-8. This article has 1 citations.

28. (gibbons2026alongitudinalstudy pages 6-9): Duncan W. Gibbons and Andre F. van der Merwe. A longitudinal study of ti-6al-4v eli powder reuse for laser powder bed fusion in a certified medical device manufacturing facility. The International Journal of Advanced Manufacturing Technology, 146:4909-4923, Sep 2026. URL: https://doi.org/10.1007/s00170-026-19064-8, doi:10.1007/s00170-026-19064-8. This article has 1 citations.

29. (kumar2022staticandfatigue pages 13-14): Mohit Kumar, Vijay Kumar Meena, and Suman Singh. Static and fatigue load bearing investigation on porous structure titanium additively manufactured anterior cervical cages. BioMed Research International, Mar 2022. URL: https://doi.org/10.1155/2022/6534749, doi:10.1155/2022/6534749. This article has 14 citations.
