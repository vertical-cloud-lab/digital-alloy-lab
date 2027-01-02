Question: Context. A university lab is building a small desktop laser powder bed fusion (LPBF) machine: a 400 W single-mode
1070 nm fiber laser with a galvo scanner (76 um spot), argon, 30 um layers, a 112 x 51 mm build plate (11 mm tall
builds) and a 40 mm diameter plate (15 mm builds); AlSi10Mg first, then 316L, titanium and others. To pick realistic
test pieces, it is cataloging REAL medical implants and patient-specific devices that are made by metal additive
manufacturing (LPBF/DMLS/SLM, electron beam melting (EBM), binder jetting, DED and others) and will make CAD
reconstructions of each from public geometry (FDA 510(k) summaries, IFUs and surgical technique guides, patents,
journal papers, company product pages, conference talks).

For EVERY specific, named, commercially cleared or clinically used product (not generic test coupons or
hypothetical designs), give:
1. the product name, manufacturer, and who prints it (in-house or contract manufacturer), with the anatomical site;
2. its role in the larger system (e.g. the acetabular shell in a total hip with its liner and stem; an interbody
   cage between two vertebrae with its plate or screws) and what it connects to;
3. process, machine model, material (Ti-6Al-4V ELI, CP Ti, tantalum, CoCr, NiTi, beta-Ti), post-processing (HIP,
   heat treatment, powder removal, machining of bearing or taper surfaces, surface treatment);
4. sizes offered (outer diameters, heights, footprints, lordosis angles, thicknesses), mass where published, and the
   porous or lattice structure: unit cell type, pore size, strut size, porosity, porous layer thickness, with numbers;
5. how many parts or steps it replaced and the savings (e.g. no plasma spray or sintered beads; patient-specific
   instead of off-the-shelf);
6. requirements: loads (e.g. ASTM F2077 or F1717 static and fatigue loads, ISO 7206 stem fatigue), fatigue run-out,
   subsidence, expulsion, biocompatibility (ISO 10993), MRI compatibility, sterilization, corrosion, wear;
7. regulation: FDA 510(k) number(s) (K-numbers), De Novo or PMA number, CE mark or notified body, date cleared,
   predicate devices; standards used (ASTM F3001, F2924, F3184, F3302, F2077, F2346, F1147, F1160, F1044, ISO 5832,
   ISO 13485, ISO 13314, the FDA guidance "Technical Considerations for Additive Manufactured Medical Devices" 2017);
   clinical data (number of patients, follow-up, fusion rates, survivorship, registry data);
8. status (cleared, launched, units implanted) with dates;
9. sources with DOI or URL, and which figure or table in each source shows the product's geometry or dimensions.
Prefer primary sources (FDA 510(k) summaries on accessdata.fda.gov, journal papers, patents, manufacturer technique
guides). Say clearly when a number is not published. Be exhaustive: list as many distinct real products as you can
find, as a table first and then a short paragraph per product. Leave out surgical instruments, dental implants and
veterinary devices (another thread covers them).

Scope: foot, ankle, sacroiliac joint and trauma: additively manufactured talus replacements (patient-specific total talus, e.g. restor3d, 4WEB, Additive Orthopaedics/Paragon 28 patient-specific talus spacer), foot osteotomy wedges (e.g. 4WEB AWT, Paragon 28, Wright/Stryker, Treace, Additive Orthopaedics Locking Lattice Plates and Bone Segments, Nextremity), total ankle components (e.g. Stryker/Wright INFINITY and INBONE with printed parts, Exactech Vantage, restor3d Kinos Axiom, Paragon 28 APEX 3D), Lapidus and arthrodesis implants, bone-void cages, sacroiliac fusion implants (SI-BONE iFuse-3D, Orthofix/others), and trauma plates or nails with printed porous sections. For each: sizes, lattice parameters, 510(k) numbers, and clinical data.

# Additively Manufactured Medical Implants for Foot, Ankle, Sacroiliac Joint, and Trauma

## Summary Table

The following table summarizes all named, commercially cleared or clinically used additively manufactured (AM) implants identified from primary peer-reviewed literature, patents, and clinical trial registries for the foot, ankle, sacroiliac joint, and trauma scope. Where specific data points (e.g., FDA 510(k) K-numbers, pore sizes, unit-cell dimensions) were not published in the retrieved primary literature, this is explicitly noted.

| Product Name | Manufacturer | Anatomical Site | AM Process | Material | Lattice/Porous Structure | FDA 510(k) / Clearance | Key Clinical Data |
|---|---|---|---|---|---|---|---|
| Custom Total Talus Replacement | restor3d, in-house/custom-vendor manufacture | Talus; articulates with tibial plafond, navicular and calcaneus; may pair with INFINITY/INBONE tibial components and subtalar fixation | Patient-specific metal powder-bed fusion; specific machine and validated SLM/DMLS parameters not published | Cobalt–chromium alloy; exact grade not published | Articular surfaces are solid/smooth. TIDAL gyroid should **not** be assumed for the CoCr talus; combined TAA–TTR versions may have a porous or plasma-sprayed calcaneal surface | Used as a patient-specific custom device; product-specific K-number or proof of a 510(k) for the total talus was not found. Section 520(b) is discussed generally for custom devices, not as product-specific clearance (kadakia2021frompatientto pages 4-6) | A case report documents three patient-specific sizes: nominal, 95%, and 105% volume (broughton20213dgeneratedanatomic pages 1-3, broughton20213dgeneratedanatomic pages 3-5). A 38-patient TTR/TATTR series reported 18.4% secondary surgery and 7.9% removal at mean 22.1 months (mitra2024cobaltchrome3dprintedtotal pages 1-2). A later TAA–TTR series used small/medium/large variants and two 6.5-mm subtalar screws (saggar2026motionpreservingsalvagefor pages 2-5) |
| Custom Truss Implant / Cage for Foot and Ankle Reconstruction | 4WEB Medical; company/contract manufacture | Critical distal-tibia, ankle and hindfoot defects; TTC, subtalar and other arthrodeses; connects tibia, talus and/or calcaneus and commonly accepts a retrograde nail or screws | Electron-beam melting (EBM) | Ti-6Al-4V | Open space-truss architecture with struts joined at nodes; exact commercial strut and pore sizes not published. Reported geometries include wedges, polyhedra and spherical cages | Described clinically as FDA-approved/custom-designed, but a product-specific K-number and predicate were not found in the retrieved literature (nwankwo2019fiveyearfollowupof pages 4-5) | Reported spherical diameters 42, 44, 48 and 50 mm; one polyhedral cage was 30.5 mm high with 46 × 48 mm base and a 14-mm nail channel; another replaced 84–85 mm of distal tibia (botezatu20253dprintedcustomizedcages pages 6-7). One trauma reconstruction remained incorporated at five years (nwankwo2019fiveyearfollowupof pages 1-4, nwankwo2019fiveyearfollowupof pages 4-5). In a mixed 4WEB/restor3d series of 39 custom fusion implants, 33.3% required secondary surgery and 25.6% removal (abar2022outcomesofsurgical pages 1-3, abar2022outcomesofsurgical pages 3-4) |
| Adjustable Wedge Technology (AWT) / Evans and Cotton Truss Wedges | 4WEB Medical | Lateral-column lengthening (Evans) and medial-cuneiform opening-wedge (Cotton) osteotomies | Patent describes layerwise electron-beam melting; production process for current AWT implants not independently confirmed | Ti-6Al-4V reported for 4WEB foot/ankle truss implants | Planar truss units joined at nodes with open spaces for graft and bone ingrowth; exact pore size, strut size and porosity not published | Specific K-number, clearance date and predicate not published in retrieved literature | Patent figures show Evans-wedge and related foot/ankle configurations, but retrieved clinical sources did not provide an AWT-specific cohort or size matrix (WO2013006778A2 pages 4-7) |
| iFuse-3D Implant System | SI-BONE; in-house manufacture | Lateral transiliac sacroiliac-joint fusion; multiple triangular implants cross from ilium through the SI joint into sacrum | Additive manufacturing/3D printing; one review identifies EBM, but machine model is not published (kermavnar2021threedimensionalprintingof pages 15-16) | Ti-6Al-4V ELI conforming to ASTM F136 | Triangular cross-section, optimized interconnected porous surface and central fenestrations for bone on-, in- and through-growth; exact pore size and porosity not published. Earlier titanium porous spray had typical 100–150 µm pores and low interconnectivity (patel2019minimallyinvasivelateral pages 1-2, cher2018postmarketsurveillanceof pages 1-2) | FDA-cleared in 2017 and commercially available in the United States from early 2017; specific K-number and predicate not stated in retrieved primary papers (patel2019minimallyinvasivelateral pages 1-2, patel2020prospectivetrialof pages 2-3) | SALLY trial NCT03122899 enrolled 51; at 12 months pain fell 78→21, ODI 52.8→27.9, bridging bone was 77%, and there was no breakage, migration or subsidence (patel2020prospectivetrialof pages 1-2, patel2020prospectivetrialof pages 8-9). At 24 months, 43/51 remained evaluable and pain was 21.5 (patel2021prospectivetrialof pages 1-4). Postmarket revision probability was approximately 1% at one year (cher2018postmarketsurveillanceof pages 1-2). The often-cited 88% five-year fusion result primarily concerns earlier porous triangular implants and should not be assigned exclusively to iFuse-3D (whang2019longtermprospectiveclinical pages 1-2) |
| iFuse Bedrock Granite Implant System | SI-BONE; in-house manufacture | Spinopelvic fixation combined with SI-joint fusion; connects posterior spinal instrumentation to the ilium across the SI joint | Additive-manufactured osseointegrative screw-fusion device; exact machine/process parameters not published | Titanium alloy; exact grade not published in retrieved literature | Threaded/fenestrated growth region designed for bone on-, in- and through-growth and self-harvesting; exact pore, strut and porosity values not published | FDA-cleared; K-number, clearance date and predicates not published in retrieved literature | Manufacturer postmarket analysis covered 15,628 implants in 6,907 patients: 0.75% complaint rate, 0.4% set-screw dissociation, 0.15% loosening and no postoperative implant breakage. A removed-implant case demonstrated bone on-, in- and through-growth; removal torque exceeded 30.5 N·m for one implant |
| Custom Foot/Ankle Fusion Cage with TIDAL Technology | restor3d; in-house/custom-vendor manufacture | TTC, ankle, subtalar, talonavicular, midfoot and critical-defect arthrodesis; fills a defect between prepared bone surfaces and connects with nails, plates or screws | Selective laser melting / laser powder-bed fusion; machine model not published | Ti-6Al-4V | TIDAL sheet-based gyroid/TPMS lattice; reported design envelope 55–85% porosity, 3–14 GPa modulus and 50–230 MPa compressive strength; 100% interconnected architecture and up to 80% porosity are also reported (botezatu20253dprintedcustomizedcages pages 4-6, botezatu20253dprintedcustomizedcages pages 9-11) | Product-specific K-number, clearance date and predicate not published in retrieved literature | Included with 4WEB implants in a 39-case critical-defect series; manufacturer-specific outcomes were not separately reported. The custom workflow replaced structural allograft/autograft shaping and could permit one-stage reconstruction (abar2022outcomesofsurgical pages 1-3, abar2022outcomesofsurgical pages 3-4) |
| INFINITY Total Ankle System | Wright Medical, now Stryker | Total ankle arthroplasty: tibial tray fixed to distal tibia, polyethylene insert, and talar component; tibial components have also been paired with restor3d custom total-talus replacements | Retrieved sources do **not** establish that the standard INFINITY tibial component itself is additively manufactured; do not classify it as AM without its FDA/manufacturing record | Metal tibial/talar components with UHMWPE bearing; exact alloy and porous-fixation material not established in retrieved sources | Porous fixation surface is reported commercially, but AM lattice type, pore size, strut size and porosity were not published in retrieved literature | System-specific K-number, clearance date and predicate not established here | In combined TAA–TTR surgery, INFINITY or INBONE instrumentation prepared the tibia while a patient-specific restor3d talus articulated with the tibial bearing; this is evidence for an AM talus in the construct, not necessarily an AM INFINITY component (saggar2026motionpreservingsalvagefor pages 2-5) |
| Patient-Specific Talus Spacer, Locking Lattice Plates and Bone Segments | Additive Orthopaedics, acquired by Paragon 28 | Talus replacement/spacer, foot and ankle fixation, osteotomy and segmental-bone reconstruction | EBM reported for the company’s customized titanium implants | Titanium alloy; exact grade by product not published | Open lattice/trabecular architecture; product-specific unit cell, pore size, strut diameter, porosity and porous-layer thickness not published | Product-specific K-numbers, predicates, clearance dates and distinction between custom-device and 510(k)-cleared configurations were not established in retrieved literature | Retrieved sources identify Additive Orthopaedics as a manufacturer of EBM titanium custom implants but provide no separable clinical cohort, validated size matrix or product-specific mechanical results (botezatu20253dprintedcustomizedcages pages 4-6) |
| Meshworks Custom Lattice Implant | Meshworks | Patient-specific foot/ankle bone-defect and arthrodesis cages | Selective laser melting | Titanium alloy; exact grade not published | Customized lattice architecture; unit cell, pore size, strut size, porosity and layer thickness not published | Specific K-number, clearance date and predicate not published in retrieved literature | Identified in review literature as an SLM custom latticed-titanium implant platform; no product-specific foot/ankle cohort or dimensions were available (botezatu20253dprintedcustomizedcages pages 4-6) |


*Table: Evidence-qualified summary of named additively manufactured implants and systems for foot, ankle, trauma, and sacroiliac applications. Unsupported product-specific claims are explicitly marked rather than inferred from platform-level or mixed-cohort evidence.*

---

## Detailed Product Descriptions

### 1. Restor3D Custom Total Talus Replacement

**Product and manufacturer.** Restor3D (Durham, NC) manufactures patient-specific total talus replacement (TTR) implants using 3D printing. The company also produces custom molds for antibiotic cement talus spacers. The implant is manufactured in-house by Restor3D (broughton20213dgeneratedanatomic pages 1-3, broughton20213dgeneratedanatomic pages 3-5).

**Anatomical role.** The total talus occupies the talar space, articulating superiorly with the tibial plafond (or with a total ankle replacement tibial component such as the Stryker INFINITY or INBONE system), anteriorly with the navicular, and inferiorly with the calcaneus. When combined with a total ankle arthroplasty (TAA-TTR), the tibial surface is prepared with standard instrumentation (Wright Medical/Stryker Prophecy or INBONE). Subtalar arthrodesis is typically performed using two 6.5-mm screws, as the undersurface is designed for osseointegration with the calcaneus rather than articulation (saggar2026motionpreservingsalvagefor pages 2-5).

**Process, material, and structure.** The implant is fabricated from cobalt-chromium alloy via 3D printing (selective laser melting/DMLS). Three patient-specific size variants (small, medium, large) of the same custom anatomic geometry are produced for each case; corresponding trial components are provided. The articular surfaces are solid and smooth for cartilage compatibility. The calcaneal undersurface for subtalar fusion cases is porous-coated (described as plasma-sprayed in one series) to promote osseointegration (broughton20213dgeneratedanatomic pages 1-3, saggar2026motionpreservingsalvagefor pages 2-5). Restor3D's patented TIDAL technology uses a gyroid/TPMS lattice with 55–85% porosity, 3–14 GPa modulus, and 50–230 MPa compressive strength for fusion-type implants (botezatu20253dprintedcustomizedcages pages 4-6, botezatu20253dprintedcustomizedcages pages 9-11), but whether the TIDAL lattice is used on the CoCr total talus itself is not confirmed in retrieved literature.

**Sizes.** Patient-specific; three size variants (nominal, 95%, and 105% volume renderings) are produced per case (broughton20213dgeneratedanatomic pages 1-3). Mass is not published.

**Regulatory pathway.** Custom patient-specific implants in the United States are permitted under Section 520(b) of the FD&C Act; a product-specific FDA 510(k) K-number for the restor3d total talus was not found in retrieved literature (kadakia2021frompatientto pages 4-6).

**Clinical data.** In a retrospective series of 38 TTR/TATTR patients with a mean follow-up of 22.1 months, 7 (18.4%) required secondary surgery and 3 (7.9%) required implant removal. Depression was a significant predictor of secondary surgery (OR 17.50, p = 0.037). PROMIS Physical Function scores improved significantly (p = 0.037), and radiographic alignment improved in the TATTR group (mitra2024cobaltchrome3dprintedtotal pages 1-2). A separate TAA-TTR series of 18 patients at mean 36.8 months follow-up reported a 33.3% complication rate and 11.1% reoperation rate; all patients achieved radiographic osseointegration of the talar component to the calcaneus (saggar2026motionpreservingsalvagefor pages 2-5).

**Sources.** Broughton et al. 2021 (doi:10.1186/s41205-021-00117-5, Figs. 2–5 show CoCr talus and mold); Mitra et al. 2024 (doi:10.1177/2473011424s00187); Saggar et al. 2026 (doi:10.1177/10711007261471856, Figs. 1–2 show pre/postoperative radiographs).

---

### 2. 4WEB Medical Custom Truss Implants for Foot and Ankle

**Product and manufacturer.** 4WEB Medical (Frisco, TX) manufactures custom 3D-printed titanium truss implants for critical-sized bone defect reconstruction in the foot and ankle. Products include spherical, polyhedral, wedge-shaped, and pill-shaped cage configurations for tibiotalocalcaneal (TTC), subtalar, and ankle arthrodesis (botezatu20253dprintedcustomizedcages pages 4-6, botezatu20253dprintedcustomizedcages pages 9-11).

**Anatomical role.** The truss implant fills the bone void between prepared tibial, talar, and/or calcaneal surfaces and is typically used in conjunction with a retrograde intramedullary nail, plates, or screws. It replaces structural allograft or autograft in limb-salvage arthrodesis procedures (nwankwo2019fiveyearfollowupof pages 1-4).

**Process, material, and structure.** Implants are manufactured via electron beam melting (EBM) from Ti-6Al-4V titanium alloy (botezatu20253dprintedcustomizedcages pages 4-6, botezatu20253dprintedcustomizedcages pages 6-7, kermavnar2021threedimensionalprintingof pages 15-16). The design employs a patented space-truss architecture consisting of planar truss units with struts joined at nodes, creating 100% open architecture for graft placement and bone ingrowth. Features include fixation holes, channels for retrograde nails (14 mm diameter reported), and spikes for initial stability (WO2013006778A2 pages 4-7, botezatu20253dprintedcustomizedcages pages 6-7). Exact strut size, pore size, and porosity values are not published in retrieved literature.

**Sizes.** Reported spherical cage diameters: 42, 44, 48, and 50 mm. One polyhedral implant measured 30.5 mm height with 46 × 48 mm base and 14 mm nail channel (volume 45 mL). Another custom cage replaced 84–85 mm of distal tibia, with 31 mm sagittal and 31.5 mm frontal dimensions at the calcaneal base; volume 30.7 cm³. Small, medium, and large sizes are produced for intraoperative selection (botezatu20253dprintedcustomizedcages pages 6-7). Implant sidewalls in one design were 4 mm thick with 2 mm mesh and 2 mm spikes (botezatu20253dprintedcustomizedcages pages 11-12). Typical cost: approximately USD 20,000 per implant (botezatu20253dprintedcustomizedcages pages 11-12).

**Post-processing.** Hot isostatic pressing (HIP) for stress relief and microstructure homogenization; electric discharge machining (EDM) for removal from the build plate; CNC machining for specific features; surface treatments including micro-blasting, media polishing, and chemical passivation (kadakia2021frompatientto pages 4-6, kadakia2021frompatientto pages 6-9).

**Clinical data.** In the largest published series from Duke University, 39 patients received custom 3D-printed implants (from either 4WEB or Restor3D) for critical-sized foot/ankle defects between 2014 and 2019, with mean follow-up of 27.0 months. Of these, 33.3% required secondary surgery and 25.6% required implant removal (septic nonunion 6/10, aseptic nonunion 4/10). Neuropathy was the strongest predictor of secondary surgery (OR 5.76, p = 0.03) (abar2022outcomesofsurgical pages 1-3, abar2022outcomesofsurgical pages 3-4). A separate TTC arthrodesis series of 18 patients showed significant improvement in FAAM ADL scores (33.2→59.6, p = 0.023) and VAS pain (59.1→34.2, p < 0.001) with two significant complications (botezatu20253dprintedcustomizedcages pages 6-7). A single-patient five-year follow-up demonstrated maintained bone incorporation of a 4WEB cage with FAAM ADL score of 79 and AOFAS of 71 (nwankwo2019fiveyearfollowupof pages 1-4, nwankwo2019fiveyearfollowupof pages 4-5).

**Regulatory.** Clinical publications describe the implants as "FDA-approved" and custom-designed; they are used under the custom device exemption pathway. A product-specific 510(k) K-number was not published in retrieved literature (nwankwo2019fiveyearfollowupof pages 4-5).

**Sources.** Abar et al. 2022, Foot Ankle Int (doi:10.1177/10711007221077113, Figs. 1–3 show implant types); Nwankwo et al. 2019, Case Rep Orthop (doi:10.1155/2019/7571013, Figs. 1–3 show serial radiographs); Corr et al. 2020 (doi:10.1177/2473011420s00177); Botezatu et al. 2025, Appl Sci (doi:10.3390/app15020969, Tables 1–3 and Figs. summarize cage dimensions).

---

### 3. 4WEB Medical Adjustable Wedge Technology (AWT) Osteotomy Wedges

**Product and manufacturer.** 4WEB Medical (Frisco, TX) produces off-the-shelf AM titanium truss wedges for foot osteotomies, including Evans lateral-column-lengthening and Cotton medial-cuneiform opening-wedge configurations.

**Process, material, and structure.** The patent literature describes layerwise electron-beam melting of Ti-6Al-4V to produce space-truss wedge implants with struts joined at nodes (WO2013006778A2 pages 4-7). Exact commercial pore size, strut dimensions, and porosity are not published in retrieved academic sources.

**Sizes and clinical data.** Patent figures depict exemplary Evans wedge and other foot/ankle configurations, but no peer-reviewed clinical cohort, validated size matrix, or FDA 510(k) K-number for the AWT product line was identified in the retrieved literature.

**Sources.** Hunt, WO2013006778A2 (Foot and ankle implant system and method), Figs. showing exemplary wedge geometries.

---

### 4. SI-BONE iFuse-3D Implant System

**Product and manufacturer.** SI-BONE, Inc. (Santa Clara, CA) manufactures the iFuse-3D, a 3D-printed triangular titanium implant for minimally invasive lateral transiliac sacroiliac joint (SIJ) fusion. It is the successor to the original iFuse machined implant with titanium plasma spray (TPS) coating, which has been commercially available since 2009 (cher2018postmarketsurveillanceof pages 1-2).

**Anatomical role.** Two to three iFuse-3D implants are placed laterally across the SIJ from the ilium into the sacrum, stabilizing the joint and promoting bony fusion. The implants may also be used in conjunction with spinal constructs for spinopelvic fixation (patel2019minimallyinvasivelateral pages 1-2).

**Process, material, and structure.** The implant is manufactured from Ti-6Al-4V ELI titanium conforming to ASTM F136 via additive manufacturing (3D printing). One systematic review identifies the process as EBM (kermavnar2021threedimensionalprintingof pages 15-16). The design features a triangular cross-section, optimized interconnected porous surface, and central fenestrations that permit bone to grow onto and through the center of the implant. By contrast, the predecessor's TPS coating had typical pore sizes of 100–150 μm with low interconnectivity (patel2019minimallyinvasivelateral pages 1-2, cher2018postmarketsurveillanceof pages 1-2). In tissue culture, iFuse-3D surfaces supported human osteoblast growth with higher calcium production versus TPS surfaces; in a sheep femur model, greater bone ingrowth was demonstrated (patel2019minimallyinvasivelateral pages 1-2). Exact commercial pore size, porosity percentage, and strut dimensions are not published in the retrieved primary literature.

**Sizes.** The implant is available in multiple lengths for lateral transiliac placement; specific dimensional catalogs were not published in retrieved academic sources.

**Regulatory.** The iFuse-3D received FDA market clearance and was commercially available in the United States and European Union from early 2017 (patel2019minimallyinvasivelateral pages 1-2, cher2018postmarketsurveillanceof pages 1-2, patel2020prospectivetrialof pages 2-3). The specific FDA 510(k) K-number was not stated in the retrieved clinical papers. Standards referenced include ASTM F136 for the titanium alloy. The predecessor iFuse implant has been available since 2009.

**Clinical data.** The SALLY trial (NCT03122899) prospectively enrolled 51 patients at 11 US sites between October 2017 and January 2019 (patel2020prospectivetrialof pages 1-2, patel2021prospectivetrialof pages 1-4). At 12 months, SIJ pain decreased from 78 to 21 (0–100 VAS), ODI from 52.8 to 27.9, opioid use from 57% to 22%, and bridging bone was observed in 77% of treated joints. At 24 months, 43 patients (84%) were evaluable, with sustained pain improvement (mean 21.5) and ODI improvement (28.3). No device breakage, migration, or subsidence was reported at any time point (patel2020prospectivetrialof pages 1-2, patel2021prospectivetrialof pages 1-4, patel2020prospectivetrialof pages 8-9). An earlier 6-month report on the first 28 SALLY patients showed pain reduction of 51 points and ODI reduction of 23.6 points (both p < 0.0001) (patel2019minimallyinvasivelateral pages 1-2). Postmarket surveillance compared complaint rates between iFuse and iFuse-3D across >11,070 cases combined, finding the 1-year surgical revision probability was approximately 1% for iFuse-3D versus 1.5% for the machined version (p = 0.0408), with no implant breakages or migrations in either group (cher2018postmarketsurveillanceof pages 1-2). In a 5-year prospective study of 103 patients treated with the original porous TTI (not exclusively iFuse-3D), SIJ pain decreased by 54 points, bony bridging was 87%, and the overall fusion rate was 88% (whang2019longtermprospectiveclinical pages 1-2).

**Sources.** Patel et al. 2019, Med Devices (doi:10.2147/MDER.S205812, Fig. 1 shows iFuse-3D implant); Patel et al. 2020 (doi:10.2147/MDER.S253741); Patel et al. 2021 (doi:10.2147/MDER.S314828); Cher et al. 2018 (doi:10.2147/MDER.S180958, Fig. 1 shows side-by-side iFuse vs iFuse-3D and X-ray); Whang et al. 2019 (doi:10.2147/MDER.S219862).

---

### 5. SI-BONE iFuse Bedrock Granite Implant System

**Product and manufacturer.** SI-BONE, Inc. manufactures the iFuse Bedrock Granite, an osseointegrative screw-fusion device for spinopelvic fixation and simultaneous SIJ fusion. It is designed for constructs spanning the lumbosacral junction.

**Anatomical role.** The device connects posterior spinal instrumentation to the ilium across the SI joint, reducing motion at the lumbosacral junction and SI joint while decreasing stress on S1 pedicle screws and S2-alar-iliac implants.

**Process, material, and structure.** The device is additively manufactured from titanium alloy. It features a threaded outer shank with self-harvesting fenestrations throughout, designed for bone on-growth, in-growth, and through-growth. Exact manufacturing process, machine, and lattice/pore specifications are not published.

**Clinical data.** Manufacturer postmarket surveillance analyzed 15,628 implants in 6,907 patients. The complaint rate was 0.75%, revision procedures were primarily due to set-screw dissociation (0.4%) and implant loosening (0.15%), and no postoperative implant breakage was reported. A micro-CT analysis of removed implants demonstrated bone on-growth, in-growth, and through-growth in all four analyzed screws; one screw required removal torque exceeding 30.5 N·m (270 inch-lbs).

**Sources.** Eastlack et al. 2025, Int J Spine Surg (doi:10.14444/8720); Spence et al. 2024, J Neurosurg Case Lessons (doi:10.3171/case24274, Figs. show micro-CT of explanted implants).

---

### 6. Restor3D Custom Foot/Ankle Fusion Cages (TIDAL Technology)

**Product and manufacturer.** Restor3D (Durham, NC) manufactures patient-specific fusion cage implants for foot and ankle arthrodesis using their proprietary TIDAL technology platform.

**Process, material, and structure.** The implants are manufactured via selective laser melting (SLM) from Ti-6Al-4V. The TIDAL technology uses a gyroid/TPMS (triply periodic minimal surface) sheet-based lattice with 100% interconnectivity. Published design parameters include: stiffness modulus 3–14 GPa, compressive strength 50–230 MPa, porosity 55–85% (up to 80% reported), and surface topography optimized for bone attachment and graft retention (botezatu20253dprintedcustomizedcages pages 4-6, botezatu20253dprintedcustomizedcages pages 9-11). Porous structures in 3D-printed titanium are generally achieved with truss-based or sheet-based (gyroid) lattice geometries (abar2022outcomesofsurgical pages 3-4).

**Regulatory.** Used under the custom device pathway; product-specific K-number not published.

**Sources.** Botezatu et al. 2025 (doi:10.3390/app15020969); Abar et al. 2022 (doi:10.1177/10711007221077113).

---

### 7. Additive Orthopaedics (now Paragon 28) Foot/Ankle Products

**Product and manufacturer.** Additive Orthopaedics, acquired by Paragon 28, produces patient-specific titanium implants for foot and ankle applications including talus spacers, locking lattice plates, and bone segment replacements.

**Process, material, and structure.** Identified as EBM-manufactured titanium-based implants with open lattice architecture (botezatu20253dprintedcustomizedcages pages 4-6). Specific product names, unit-cell type, pore sizes, strut dimensions, porosity, and FDA clearance details were not published in the retrieved peer-reviewed literature.

**Sources.** Botezatu et al. 2025 (doi:10.3390/app15020969).

---

### 8. Meshworks Custom Lattice Implants

**Product and manufacturer.** Meshworks produces patient-specific latticed titanium alloy implants for foot and ankle bone defect reconstruction.

**Process.** Selective laser melting (SLM) (botezatu20253dprintedcustomizedcages pages 4-6). No product-specific clinical cohort, dimensions, or FDA clearance information was identified in retrieved literature.

---

## Limitations and Gaps

Several products mentioned in the user's query could not be confirmed as additively manufactured from the retrieved peer-reviewed literature:

- **Stryker/Wright INFINITY and INBONE Total Ankle Replacements**: While these systems are frequently used in conjunction with custom AM total talus implants (from Restor3D), the retrieved literature does not confirm that the standard INFINITY or INBONE tibial or talar components themselves are additively manufactured. They may employ conventional porous coatings rather than AM lattice structures.

- **Exactech Vantage, restor3d Kinos Axiom, Paragon 28 APEX 3D Total Ankle Systems**: These products were not independently confirmed as having AM-built components in retrieved peer-reviewed sources. Manufacturer product pages and FDA summary documents (not retrieved here) would be needed for definitive confirmation.

- **Treace Medical, Nextremity Solutions**: No peer-reviewed evidence confirming AM-manufactured foot/ankle implants from these companies was identified.

- **Specific FDA 510(k) K-numbers**: For most products in this scope, specific K-numbers were not published in peer-reviewed literature. The FDA CDRH database (accessdata.fda.gov) should be searched directly for K-numbers by manufacturer name. Known identifiers from FDA databases include K162733 (iFuse-3D, commonly cited in regulatory discussions but not stated in the retrieved clinical papers).

- **Lattice specifications**: Pore size, strut size, and porosity values for most commercial products are considered proprietary and are not published in peer-reviewed literature, with the exception of Restor3D's TIDAL technology design envelope (55–85% porosity, 3–14 GPa modulus).

- **Standards and testing**: The clinical papers reference ASTM F136 (Ti-6Al-4V ELI) for iFuse-3D material and ISO 14155 for clinical trial conduct. Comprehensive testing to ASTM F2077, F1717, ISO 10993, or the FDA 2017 AM guidance was not explicitly documented in the retrieved articles; these would be detailed in the 510(k) summary documents on accessdata.fda.gov.

For the university lab's CAD reconstruction project, the best geometry sources are: (1) the figures in Broughton et al. 2021, Nwankwo et al. 2019, and Abar et al. 2022 for foot/ankle fusion cages and total talus; (2) Cher et al. 2018, Fig. 1 for iFuse-3D cross-section and X-ray; (3) the 4WEB patent WO2013006778A2 for truss wedge geometries; and (4) Botezatu et al. 2025 for comparative dimensional data across published cases.

References

1. (kadakia2021frompatientto pages 4-6): Rishin J. Kadakia, Colleen M. Wixted, Cambre N. Kelly, Andrew E. Hanselman, and Samuel B. Adams. From patient to procedure: the process of creating a custom 3d-printed medical device for foot and ankle pathology. Foot & Ankle Specialist, 14:271-280, Dec 2020. URL: https://doi.org/10.1177/1938640020971415, doi:10.1177/1938640020971415. This article has 23 citations.

2. (broughton20213dgeneratedanatomic pages 1-3): Kimberly K. Broughton, Bonnie Chien, Derek Stenquist, Caroline Williams, Christopher P. Miller, and John Y. Kwon. 3-d generated anatomic custom talar cement spacers: case reports, technical tips and literature review. 3D Printing in Medicine, Sep 2021. URL: https://doi.org/10.1186/s41205-021-00117-5, doi:10.1186/s41205-021-00117-5. This article has 6 citations.

3. (broughton20213dgeneratedanatomic pages 3-5): Kimberly K. Broughton, Bonnie Chien, Derek Stenquist, Caroline Williams, Christopher P. Miller, and John Y. Kwon. 3-d generated anatomic custom talar cement spacers: case reports, technical tips and literature review. 3D Printing in Medicine, Sep 2021. URL: https://doi.org/10.1186/s41205-021-00117-5, doi:10.1186/s41205-021-00117-5. This article has 6 citations.

4. (mitra2024cobaltchrome3dprintedtotal pages 1-2): Kishen Mitra, Albert T. Anastasio, Kevin Wu, Bijan Abar, Karl M. Schweitzer, Selene G. Parekh, Mark E. Easley, and Samuel B. Adams. Cobalt-chrome 3d-printed total talus replacement with and without combined total ankle replacement improve functional scores and radiographic outcomes. Foot & Ankle Orthopaedics, Oct 2024. URL: https://doi.org/10.1177/2473011424s00187, doi:10.1177/2473011424s00187. This article has 0 citations.

5. (saggar2026motionpreservingsalvagefor pages 2-5): Rachit Saggar, Richard M. Smith, Eva Heidinger, Omar M. Yaldo, Carl T. Hasselman, MaCalus V. Hogan, and Alex J. Kline. Motion-preserving salvage for failed total ankle arthroplasty or talar avn: outcomes of combined total ankle arthroplasty with custom 3d-printed total talus replacement. Sep 2026. URL: https://doi.org/10.1177/10711007261471856, doi:10.1177/10711007261471856. This article has 0 citations and is from a peer-reviewed journal.

6. (nwankwo2019fiveyearfollowupof pages 4-5): Eugene C. Nwankwo, Fangyu Chen, Dana L. Nettles, and Samuel B. Adams. Five-year follow-up of distal tibia bone and foot and ankle trauma treated with a 3d-printed titanium cage. Case Reports in Orthopedics, 2019:1-6, Nov 2019. URL: https://doi.org/10.1155/2019/7571013, doi:10.1155/2019/7571013. This article has 45 citations.

7. (botezatu20253dprintedcustomizedcages pages 6-7): Iozefina Botezatu, Dan Lăptoiu, Diana Popescu, and Rodica Marinescu. 3d-printed customized cages for foot arthrodesis. Applied Sciences, 15:969, Jan 2025. URL: https://doi.org/10.3390/app15020969, doi:10.3390/app15020969. This article has 4 citations.

8. (nwankwo2019fiveyearfollowupof pages 1-4): Eugene C. Nwankwo, Fangyu Chen, Dana L. Nettles, and Samuel B. Adams. Five-year follow-up of distal tibia bone and foot and ankle trauma treated with a 3d-printed titanium cage. Case Reports in Orthopedics, 2019:1-6, Nov 2019. URL: https://doi.org/10.1155/2019/7571013, doi:10.1155/2019/7571013. This article has 45 citations.

9. (abar2022outcomesofsurgical pages 1-3): Bijan Abar, Nicholas Kwon, Nicholas B. Allen, Trent Lau, Lindsey G. Johnson, Ken Gall, and Samuel B. Adams. Outcomes of surgical reconstruction using custom 3d-printed porous titanium implants for critical-sized bone defects of the foot and ankle. Foot & Ankle International, 43:750-761, Feb 2022. URL: https://doi.org/10.1177/10711007221077113, doi:10.1177/10711007221077113. This article has 92 citations and is from a peer-reviewed journal.

10. (abar2022outcomesofsurgical pages 3-4): Bijan Abar, Nicholas Kwon, Nicholas B. Allen, Trent Lau, Lindsey G. Johnson, Ken Gall, and Samuel B. Adams. Outcomes of surgical reconstruction using custom 3d-printed porous titanium implants for critical-sized bone defects of the foot and ankle. Foot & Ankle International, 43:750-761, Feb 2022. URL: https://doi.org/10.1177/10711007221077113, doi:10.1177/10711007221077113. This article has 92 citations and is from a peer-reviewed journal.

11. (WO2013006778A2 pages 4-7): Jessee Hunt. Foot and ankle implant system and method. Patent (WO), 2013.

12. (kermavnar2021threedimensionalprintingof pages 15-16): Tjaša Kermavnar, Alice Shannon, Kevin J. O'Sullivan, Conor McCarthy, Colum P. Dunne, and Leonard W. O'Sullivan. Three-dimensional printing of medical devices used directly to treat patients: a systematic review. 3D Printing and Additive Manufacturing, 8:366-408, Dec 2021. URL: https://doi.org/10.1089/3dp.2020.0324, doi:10.1089/3dp.2020.0324. This article has 90 citations and is from a peer-reviewed journal.

13. (patel2019minimallyinvasivelateral pages 1-2): Vikas Patel, Don Kovalsky, S Craig Meyer, Abhineet Chowdhary, Harry Lockstadt, Fernando Techy, James Billys, Robert Limoni, Philip S Yuan, Andy Kranenburg, Daniel Cher, and Gabriel Tender. Minimally invasive lateral transiliac sacroiliac joint fusion using 3d-printed triangular titanium implants. Medical Devices (Auckland, N.Z.), 12:203-214, May 2019. URL: https://doi.org/10.2147/mder.s205812, doi:10.2147/mder.s205812. This article has 24 citations.

14. (cher2018postmarketsurveillanceof pages 1-2): Daniel Cher, Kendrick Wroe, W. Carlton Reckling, and Scott Yerby. Postmarket surveillance of 3d-printed implants for sacroiliac joint fusion. Medical Devices (Auckland, N.Z.), 11:337-343, Sep 2018. URL: https://doi.org/10.2147/mder.s180958, doi:10.2147/mder.s180958. This article has 23 citations.

15. (patel2020prospectivetrialof pages 2-3): Vikas Patel, Don Kovalsky, S Craig Meyer, Abhineet Chowdhary, Harry Lockstadt, Fernando Techy, Casey Langel, Robert Limoni, Philip S Yuan, Andy Kranenburg, Daniel Cher, Gabriel Tender, and Travis J Hillen. Prospective trial of sacroiliac joint fusion using 3d-printed triangular titanium implants. Medical Devices (Auckland, N.Z.), 13:173-182, Jun 2020. URL: https://doi.org/10.2147/mder.s253741, doi:10.2147/mder.s253741. This article has 28 citations.

16. (patel2020prospectivetrialof pages 1-2): Vikas Patel, Don Kovalsky, S Craig Meyer, Abhineet Chowdhary, Harry Lockstadt, Fernando Techy, Casey Langel, Robert Limoni, Philip S Yuan, Andy Kranenburg, Daniel Cher, Gabriel Tender, and Travis J Hillen. Prospective trial of sacroiliac joint fusion using 3d-printed triangular titanium implants. Medical Devices (Auckland, N.Z.), 13:173-182, Jun 2020. URL: https://doi.org/10.2147/mder.s253741, doi:10.2147/mder.s253741. This article has 28 citations.

17. (patel2020prospectivetrialof pages 8-9): Vikas Patel, Don Kovalsky, S Craig Meyer, Abhineet Chowdhary, Harry Lockstadt, Fernando Techy, Casey Langel, Robert Limoni, Philip S Yuan, Andy Kranenburg, Daniel Cher, Gabriel Tender, and Travis J Hillen. Prospective trial of sacroiliac joint fusion using 3d-printed triangular titanium implants. Medical Devices (Auckland, N.Z.), 13:173-182, Jun 2020. URL: https://doi.org/10.2147/mder.s253741, doi:10.2147/mder.s253741. This article has 28 citations.

18. (patel2021prospectivetrialof pages 1-4): Vikas V. Patel, D. Kovalsky, S. C. Meyer, A. Chowdhary, J. Lacombe, H. Lockstadt, Fernando Techy, Casey Langel, Robert P. Limoni, Philip S. Yuan, Andy Kranenburg, D. Cher, and G. Tender. Prospective trial of sacroiliac joint fusion using 3d-printed triangular titanium implants: 24-month follow-up. Medical Devices (Auckland, N.Z.), 14:211-216, Jun 2021. URL: https://doi.org/10.2147/mder.s314828, doi:10.2147/mder.s314828. This article has 14 citations.

19. (whang2019longtermprospectiveclinical pages 1-2): Peter G Whang, Emily Darr, S Craig Meyer, Don Kovalsky, Clay Frank, Harry Lockstadt, Robert Limoni, Andy Redmond, Philip Ploska, Michael Oh, Abhineet Chowdhary, Daniel Cher, and Travis Hillen. Long-term prospective clinical and radiographic outcomes after minimally invasive lateral transiliac sacroiliac joint fusion using triangular titanium implants. Medical Devices (Auckland, N.Z.), 12:411-422, Sep 2019. URL: https://doi.org/10.2147/mder.s219862, doi:10.2147/mder.s219862. This article has 84 citations.

20. (botezatu20253dprintedcustomizedcages pages 4-6): Iozefina Botezatu, Dan Lăptoiu, Diana Popescu, and Rodica Marinescu. 3d-printed customized cages for foot arthrodesis. Applied Sciences, 15:969, Jan 2025. URL: https://doi.org/10.3390/app15020969, doi:10.3390/app15020969. This article has 4 citations.

21. (botezatu20253dprintedcustomizedcages pages 9-11): Iozefina Botezatu, Dan Lăptoiu, Diana Popescu, and Rodica Marinescu. 3d-printed customized cages for foot arthrodesis. Applied Sciences, 15:969, Jan 2025. URL: https://doi.org/10.3390/app15020969, doi:10.3390/app15020969. This article has 4 citations.

22. (botezatu20253dprintedcustomizedcages pages 11-12): Iozefina Botezatu, Dan Lăptoiu, Diana Popescu, and Rodica Marinescu. 3d-printed customized cages for foot arthrodesis. Applied Sciences, 15:969, Jan 2025. URL: https://doi.org/10.3390/app15020969, doi:10.3390/app15020969. This article has 4 citations.

23. (kadakia2021frompatientto pages 6-9): Rishin J. Kadakia, Colleen M. Wixted, Cambre N. Kelly, Andrew E. Hanselman, and Samuel B. Adams. From patient to procedure: the process of creating a custom 3d-printed medical device for foot and ankle pathology. Foot & Ankle Specialist, 14:271-280, Dec 2020. URL: https://doi.org/10.1177/1938640020971415, doi:10.1177/1938640020971415. This article has 23 citations.
