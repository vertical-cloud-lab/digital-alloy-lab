# Powder feed in LPBF machines: precedents for a rising dose piston (FT-1 desk research)

Compiled 2026-12-16 for the FT-1 feed decision: keep the hopper on the recoater carriage, or switch to a rising dose piston beside the build plate. Covers commercial machines, research rigs and open-source builds.

**How to read the evidence tags**
- **[F]**: the page was fetched and the quote checked against its text. For vendor, NIST and OSTI PDFs, that means text extracted from the PDF.
- **[S]**: the quote or fact was seen only in a search-engine summary, because the page was blocked or gone (403, bot check, 404 or TLS error). Treat it as unverified.
- **[V]**: vendor claim.
- **[I]**: inference by the researchers, not stated by the source.

Quotes are verbatim and at most 25 words; "..." marks a cut. Build-volume figures tagged [S] without quote marks are as given in search summaries and were not re-checked word for word. Publisher PDFs were not downloaded; papers are cited by DOI. No individual company or national-lab staff are named; national-lab papers are cited by venue and DOI. Patent inventors appear in Google Patents records but are not repeated here.

**Coverage caveat.** Three researchers worked in parallel and used up the shared web-search budget (200 searches) before every item could be searched. Machines marked "not researched" were never looked up. That is different from "not documented", which means we looked and found nothing. A follow-up pass could fill the gaps (list in section 4).

---

## 0. Key findings for FT-1

1. **A rising supply piston is the most common feed on small and mid-size machines, but far from universal.**
   - Documented on:
     - EOS M 270 and M 280: the "dispenser" platform, with the M 290 by lineage [I].
     - TRUMPF TruPrint: supply cylinders.
     - 3D Systems ProX DMP 100/200/300: a feeding piston with a compaction roller [S/F].
     - Concept Laser Mlab: "build chamber with dose chamber".
     - The Renishaw Reduced Build Volume (RBV) insert.
     - AconityONE (dosing factor 1.8) and AconityMIDI/MICRO [S/F].
     - Farsoon FS121M: "single feed cylinder" [S].
     - Sharebot MetalONE [S].
     - Xact Metal's patent embodiment.
     - NIST AMMT and the RPI research machine.
     - OpenSLS (polymer).
   - Top feed (hopper, silo or dispenser above the bed) is used by:
     - Renishaw's production machines.
     - Velo3D.
     - AddUp, with dosing hoppers and screws.
     - Eplus3D EP-M400S, which switched to a top hopper.
     - Matsuura LUMEX.
     - The Xact XM300G.
     - The two maintained open-source metal machines, DTU OpenAM-PBF and TUM reAM250, both with rotary dosers under a top reservoir.
2. **Hopper-on-the-recoater precedents (FT-1's current layout) exist.**
   - SLM Solutions' patent puts a powder storage for each travel direction on the moving applicator [F].
   - Sodick's patent describes a "material storage box" on the recoater head, filled from above [F].
   - TUM reAM250 keeps a reservoir on the recoater carrier, topped up by a rotary doser [F].
   - PSI's miniSLM and LLNL/SSRL 2022 synchrotron rigs move a small hopper or auger reservoir across the plate [F].
3. **Dose factor: 1.5-2.0x is the documented norm, with up to 2.5-3x for big exposed areas.**
   - EOS M 270 software: "Minimum charge amount: 150 %", "Maximum charge amount: 200 %", "Dosing boost amount: 300 %" [F].
   - NIST's guidance for the same machine: rise "by twice the amount of the layer thickness", and "2.25x or 2.5x" for large exposed areas [F].
   - AconityONE: "dosing factor of 1.8", so the supply platform rises 54 µm per 30 µm layer [F].
   - Concept Laser operators "typically use a high feed factor (200%)", and 100% leaves powder short [S]. Adaptive control brought it to about 137% [S].
   - One Click Metal's LAB module (78 x 53 mm plate, the closest commercial match to FT-1's 112 x 51 mm) is rated "Build Height: 90mm at 1,5 times dosing" [F, V].
4. **The supply must be much bigger than the build.**
   - The EOS M 270 dispenser is *smaller* in area than the build platform, which is one reason it needs about 2x [F].
   - Renishaw's RBV patent makes the dosing chamber *larger* in cross-section than the build chamber [F].
   - Aconity's patent says equal-volume supply and build reservoirs give a part only about half the reservoir height [F].
   - One Click Metal sizes its MPRINT supply at "250%" of build volume [V].
   - [I] For FT-1, a same-footprint dose piston at 2x needs about 2 mm of dose travel per mm of build height, plus a margin. In volume, that is about 11.4 cm³ of powder per mm of build height for the 112 x 51 mm plate and about 2.5 cm³/mm for the 40 mm round piston.
5. **Piston seals are where the trouble is, and no maker publishes its seal.**
   - Patents describe felt, braided rope, elastomer, woven nylon, graphite felt, ceramic fiber and metal-fiber seals. They report leakage ("often problems with powder leakage due to a defective seal") and fiber shedding into the powder.
   - Oversize metal rings can bind: "the activation of the piston is very sluggish".
   - DTU OpenAM uses a "Ceramic seal" on its build piston, and NIST AMMT a "spring/felt seal assembly" [F].
   - No source found PTFE or silicone piston seals, and none gave leakage rates.
6. **Refill strategies observed:**
   - By hand with the chamber open (EOS M 270, which gives no low-powder alarm).
   - Exchangeable supply cylinders filled outside the machine (TRUMPF).
   - Automatic top-up (TruPrint 3000, Renishaw silo).
   - Swapping powder modules or cartridges (Concept Laser M LINE, DMG MORI rePLUG, One Click Metal).
   - A gravity chute into a piston reservoir during the build (Aconity patent).
7. **Stated reasons for choosing a feed.**
   - EOS: "Bottom-up dosing to become independent of materials particle size distribution", against "automated, top dosing to enable a closed loop solution".
   - Aconity: powder rising from below does not fall "in a gravity-driven manner" near the optics, so there is less dust, and piston reservoirs are easy to clean at a powder change.
   - NIST's small spreading testbed rejected a rising supply platform as needing "significantly more space" and "additional motion systems and control".
   - Eplus3D says its top hopper cut "dosing time by up to 30%" [V].
   - Matsuura enlarged its hopper for "unmanned night and weekend operation" [V].
8. **Two contrasts in the brief could not be confirmed.**
   - EOS M 290 dispenser vs. M 400 top feed: no source states the M 400 feed direction.
   - Concept Laser M2 dose chamber vs. later machines: the M LINE has a separate "dose module", but no source says it changed principle.

---

## 1. Machines table

### 1a. Major commercial makers

| Machine | Maker | Feed method | Dose chamber vs build (sizes) | Dose factor | Seals / refill notes | Sources (URLs) |
|---|---|---|---|---|---|---|
| Mlab cusing / Mlab cusing R | Concept Laser (later GE Additive, now Colibrium Additive) | **Rising dose chamber in a drawer module**: "This includes both the build chamber with dose chamber and the storage container." [F, trade press relaying vendor] | Build "50 x 50, 70 x 70 and 90 x 90 mm", 80 mm high [F]. Dose chamber size not stated. | Not stated | "The build module can be removed into the glovebox thanks to the drawer principle." [F] | https://www.tctmagazine.com/xs-lasercusing-for-new-users/ ; https://additivemanufacturing.com/?p=12255 ("the build chamber with dosing chamber, as well as the storage container") |
| Mlab cusing 200R | Concept Laser | Not documented / not found | Not found | Not found | "All process steps take place under inert gas" [F, V] | https://additivemanufacturing.com/?p=21099 |
| M1 cusing | Concept Laser | Not documented / not found | 250 x 250 x 250 mm [S] | Not found | "semi-automated powder handling" [S] | https://www.machinery.co.uk/content/product-launches/increased-work-envelope-entry-level-additive-manufacturing-system [S] |
| M2 cusing / M2 Series 5 | Concept Laser / GE Additive | **Dosing governed by a "dose factor"** that QM Coating "controls ... automatically" [S, V]. No fetched source states outright that the M2 has a rising dose piston. That premise is consistent with Concept Laser's patent language, a "dosing element, e.g. a (vertically) moveable supported dosing table" [F, generic] [I] | Build "250x250x280 mm (WxLxH)" [F]; Series 5: 245 x 245 x 350 mm [S]. Dose chamber size not found. | "machine operators typically use a high feed factor (200%)"; "Feed factor 100% causes lack of powder behind the part"; QMcoating used about 137% [S, Concept Laser deck] | Series 5: "A new dose profile also helps to further reduce powder consumption for builds with changing geometries." [S, V] | https://ektam.gazi.edu.tr/view/page/247540 [F]; https://drc.libraries.uc.edu/server/api/core/bitstreams/f1853e12-ae19-4a10-b99e-f3920944dcbc/content [S]; https://www.ge.com/additive/sites/default/files/2018-02/1708_QM-pm_EN_update_1__lowres_einzel.pdf [S]; https://www.ge.com/additive/sites/default/files/2021-09/DMLM_M2Series5_Bro_4_US_EN_v3_3.pdf [S]; https://patents.google.com/patent/US11167352B2/en [F] |
| M LINE FACTORY / M Line | Concept Laser / Colibrium | **Separate exchangeable dose module**: "The core of the unit is three independent modules, the dose module, the build module" ... "the overflow module"; "The individual modules are moved via a tunnel system inside the machine." [F, V]. Top vs. bottom feed not stated. | Current M Line "500 x 500 x up to 400 mm (x,y,z)" [F] | Not stated | "the empty powder storage module can automatically be replaced by a new module immediately" [F, V]; sieved powder "loaded into a new powder module" [F] | https://additivemanufacturing.com/?p=21099 ; https://www.colibriumadditive.com/printers/l-pbf-printers/m-line |
| EOSINT M 270 | EOS | **Rising dispenser platform**: "the build platform drops down by the thickness of one layer, the powder dispenser bin rises by a set amount, and the recoating blade moves" [F]; excess "falls into a collector bin" [F] | "the dispenser platform has a slightly smaller area than the build platform" [F]; "It takes about 40 kg to 50 kg of stainless steel powder to fill the dispenser bin completely." [F] | Rise "by twice the amount of the layer thickness"; "2.25x or 2.5x" for large exposed areas [F]. Round-robin settings: "Minimum charge amount: 150 %"; "Maximum charge amount: 200 %"; "Dosing boost amount: 300 %" [F] | Refill by hand into the lowered dispenser [F]; "the build may need to be paused to refill the dispenser bin"; "the control software does not provide an alert if there is insufficient powder" [F] | https://nvlpubs.nist.gov/nistpubs/TechnicalNotes/NIST.TN.1801.pdf ; NISTIR 8100, doi 10.6028/NIST.IR.8100, https://www.govinfo.gov/content/pkg/GOVPUB-C13-2569e17eae80f43370fa08dccfc4928e/pdf/GOVPUB-C13-2569e17eae80f43370fa08dccfc4928e.pdf |
| EOS M 280 | EOS | Dispenser with a settable dosing factor [F]; same family as the M 270 [I] | Not stated | "The dosing factor of the second experiment was slightly larger to account for the larger D50 values." [F] | Not found | https://www.osti.gov/servlets/purl/3387954 (Massey & Saldaña, SFF 2024) |
| EOS M 290 | EOS | Dispenser [I, from the M 270/M 280 lineage]; a Czech thesis ran an M 290 "for three different parameters of dosing factor" [S] | Build 250 x 250 x 325 mm [S] | Values not retrieved | Brush, HSS, ceramic and polymer recoaters sold [S] | https://otik.zcu.cz/bitstream/11025/44424/1/BP_Kreps%20Radek_S19B0604P.pdf [S]; https://www.eos.info/metal-solutions/metal-printers/data-sheets/sds-eos-m-290 [S] |
| EOS M 100 | EOS | Not documented / not found | Round platform, 100 mm diameter [S] | Not found | "powder supply bin" [S] | https://www.metal-am.com/eos-introduces-m-100-system-eostate-meltpool-monitoring-and-new-stainless-steel-powder/ [S] |
| EOS M 300-4 | EOS | **Both, as options**: "Bottom-up dosing to become independent of materials particle size distribution" and "automated, top dosing to enable a closed loop solution." [F, V] | "It houses a build capacity of 300 x 300 x 400 mm." [F] | Not stated | "two powder dosing options for full build jobs without refilling" [F, V]. The "Replacement Dispenser Set" for "the flexible dispenser" "includes essential seals and components" [F, V] | https://3dprinting.com/news/eos-unveils-m-300-4-dmls-printer-with-specs/ ; https://www.digitalengineering247.com/article/eos-unveils-m-300-series-for-industrial-am-production ; https://store.eos.info/products/replacement-dispenser-set-for-m-300 |
| EOS M 400 / M 400-4 | EOS | Not documented / not found (no source gives the feed direction) | 400 x 400 x 400 mm [S] | Not found | M 400-4: "The vLoader 250 automatically loads the printer with metal powder", which enters "the printer's reservoir" [F]; Powder Station L feeds "before and during building cycle" [S] | https://eos.info/content/blog/perfecting-powder-handling-part-2-unparalleled-efficiency ; https://www.eos.info/_default_upload_bucket/eos_system_data_sheet_ipm_m_powder_station_l_en.pdf [S] |
| TruPrint 1000 | TRUMPF | **Supply cylinder beside the build cylinder**. TRUMPF: "the supply cylinder, build cylinder, and overflow cylinder are next to one another in one axis"; "The recoater shifts the powder from the supply cylinder to the build cylinder" [S] | Build "Ø 100 x H 100" mm; reduced build volume "Ø 50 x H 100 mm" [F] | Not stated | "The supply cylinder can be filled outside the machine during production." [F, V] | https://headland.au/static/d87e49df79ca2401f7a6403c8d0f506c/TRUMPF-TruPrint1000-flyer-EN-1-1.pdf ; https://trumpf.com/en_US/solutions/applications/additive-manufacturing/laser-metal-fusion [S] |
| TruPrint 2000 | TRUMPF | Supply cylinder (TRUMPF's general description) [S] | Square build cylinder "202 × 202 × 200 mm" [S] | Not stated | Not found | https://Www.trumpf.com/filestorage/TRUMPF_Master/Products/Machines_and_Systems/02_Brochures/TRUMPF-TruPrint2000-flyer-DE.pdf [S] |
| TruPrint 3000 | TRUMPF | "quickly interchangeable build and powder supply cylinder" [S, V] | Ø300 x 400 mm [S] | Not stated | "integrated powder storage system automatically refills the two supply cylinders" [S, V] | https://trumpf.com/en_US/products/machines-systems/additive-production-systems/truprint-3000 [S]; https://trumpf.com/en_US/products/machines-systems/additive-production-systems/truprint-periphery [S] |
| TruPrint 5000 | TRUMPF | "quickly exchangeable build and supply cylinders" [S, V] | Ø300 x 400 mm; Ø290 x 390 mm above 200 °C preheat [S] | Not stated | Powder sieved into the supply cylinder while printing [S]. TRUMPF's hot-cylinder patent uses a metal-fiber powder seal (section 2.3) [F] | https://trumpf.com/en_US/products/machines-systems/additive-production-systems/truprint-5000 [S]; https://patents.google.com/patent/US11428319B2/en [F] |
| ProX DMP 100 / 200 / 300, DMP Flex 100 | 3D Systems (Phenix Systems lineage) | **Feeding piston plus roller**: "Feeding piston This piston contains the volume of powder that will be used for sintering" [S, manual page behind a bot check]; "Roller compaction yields higher density and uniform mechanicals." [F, V] | Not found | Not found | "Sealed powder loading and recycling" [F, V]; the three "share a common architecture" [F] | https://manualshive.com/manual/3d-systems/prox-dmp-200/4590842 [S]; https://mdmf.hkust.edu.hk/files/DMP-Flex-100_brochure.pdf [F] |
| ProX DMP 320 / DMP Flex 350 / Factory 350 | 3D Systems | Not documented / not found ("Fast bidirectional material deposition" [F, V]) | "build volume of 275 x 275 x 420 mm" [F] | Not found | Removable print modules; Factory 350 has integrated powder management [F] | https://it.3dsystems.com/sites/default/files/2020-07/3d-systems-dmp-flex-factory-350-flyer-usen-2020-06-22-web.pdf |
| AM250 / AM400 | Renishaw | **Top hopper**: "External powder hopper allows additional material to be added mid-process" [F]; overflow "outside the chamber" with "isolation valves" [S] | Build "250 x 250 x 300mm" [F] | Not found | Top-up while running [F] | https://www.twi-global.com/pdfs/equipment-factsheets/1502-Renishaw-SLM.pdf ; https://engineering.purdue.edu/MMRL/equipment/renishaw-am400 |
| RenAM 500Q / 500S | Renishaw | **Top dosing silo**: "There are level sensors located in the dosing silo"; at half level it "requests more metal powder from the load hopper" [F] | 250 x 250 x 350 mm [S] | Not found | Filled by "powder sieving and pneumatic transfer processes"; "A low-level sensor ... will alert the system that there is not enough powder, pausing the build process." [F] | https://manualslib.com/manual/2522367/Renishaw-Renam-500q.html?page=100 |
| RenAM 500 Flex | Renishaw | "New powder enters through the top-mounted hopper, is used during the printing process and is then directed into overflow hoppers" [S, V] | 250 x 250 x 350 mm [S] | Not found | "gravity-fed powder system can be topped up during a build"; "dosing can be adjusted mid-build" [S, V] | https://www.renishaw.com/en/renam-500-flex--48427 [S] |
| Reduced Build Volume (RBV) insert for AM250/AM400/RenAM 500 | Renishaw | **Own build piston and dosing piston (bottom-up)** [S]; the patent puts build chamber, dosing chamber and overflow hopper in one frame [F] | "Maximum build dimensions (H × W × D) 55 mm × 78 mm × 78 mm" [S]. Patent: the dosing chamber's cross-section "is greater than" the build chamber's, "the same rectangular shape but larger" [F] | Patent: the dose is "slightly greater than that required"; a gearing ratio lets the dosing piston travel differently from the build platform [F] | Patent: seals on the platform and dosing-piston heads, material not named [F]; "as little as 0.25 litres of powder" [S, V]; datasheet lists a "powder compacting tool" [S] | https://patents.google.com/patent/US11541459B2/en [F]; https://tech-labs.com/sites/default/files/Data_Sheet-Reduced_Build_Volume-English.pdf [S] |
| SLM 125 / SLM 280 / SLM 500 (Nikon SLM) | SLM Solutions | Product pages don't say. "The patented bi-directional recoater eliminates idle time between passes." [F, V] SLM's patent: the applicator's two storages "discharge raw material powder ... onto a carrier located below the apparatus", one per travel direction, i.e. **a hopper riding on the recoater** [F]. That production machines use it is [I]. | SLM 280: 280 x 280 x 365 mm; SLM 500: 500 x 280 x 365 mm [S] | Not found | PSV "equipped with a 90l powder tank"; excess returns "from the conversion shafts back to the PSV" [F, V] | https://nikon-slm-solutions.com/addictive-additive/the-slm500-built-for-production-engineered-for-performance/ ; https://www.multistation.com/voy_content/uploads/2017/12/psv-slm-solutions.pdf ; https://patents.google.com/patent/US10046520B2/en |
| MYSINT100 | Sisma | Not documented / not found ("patented Tilting Coater" [F, V]) | Build Ø100 x 100 mm; interchangeable cylinders Ø100, 63.5 and 34.5 x 80 mm [S] | "The Dynamic Oversupply automatically calculates the exact amount of powder necessary to generate the piece" [F, V] | "due to its removable cylinders the powder recharge is fast and easy" [S, V] | https://files8.webydo.com/93/9337552/UploadedFiles/DF81A6F8-38EF-AD78-87A5-D68C209CAE5E.pdf [F]; https://www.3dnatives.com/3d-materials/en/3d-printers/sisma-mysint100/ [S] |
| FS121M | Farsoon | "a uni-directional powder feed system with single feed cylinder" [S, datasheet now 404]; a feed cylinder implies bottom-up feed [I] | Build "120×120×100 mm" [S] | Not found | "a heat-resistant silicon rubber blade" [S] | https://www.findlight.net/uploads/products/datasheet/fs121m-accessible-compact-robust-industrial-metal-3d-printer_1675026433.pdf [S] |
| FS271M | Farsoon | Not documented / not found. The successor FS273M has a "large powder supply chamber" [S]; the FS200M×2 has a "top-feed powder system" [S] | Not found | Not found | Not found | https://www.metal-am.com/farsoon-introduces-the-fs273m-metal-am-machine/ [S] |
| XM200C / XM200G | Xact Metal | Feed cylinder in Xact's patent: "The build powder is pushed by the recoater bulb 239 from the feed cylinder 107 over the build cylinder 109." [F]; no machine document confirms it [I] | Build "127 x 127 x 127 mm" [F] | Not found | "Patent-pending recoater uses a unique 'bulb' shape recoating element that spreads powder like a blade" [F, V] | https://patents.google.com/patent/US10758979B2/en ; https://cdn.goengineer.com/xact_metal_3d_printer_xm200c_technical_data.pdf |
| XM300G | Xact Metal | **Hopper dosing**: "removable build cylinder, hopper dosing mechanism, and extended-life filter" [F, trade press] | 300 x 300 x 400 mm [F] | Not found | Not found | https://3dprintingindustry.com/news/xact-metal-launches-xm200g-%C2%B5hd-printer-introduces-new-powders-and-confirms-xm300g-progress-246484/ |

### 1b. Other commercial and entry-level machines

| Machine | Maker | Feed method | Dose chamber vs build (sizes) | Dose factor | Seals / refill notes | Sources (URLs) |
|---|---|---|---|---|---|---|
| AconityONE | Aconity3D | **Rising supply platform** [F] | Not stated | "The layer thickness is 30 µm with a dosing factor of 1.8 which means the supply platform moves upward by 54 µm each layer." [F] | "Powder spreading is performed with dual carbon fiber brushes" [F] | Chen et al. 2021, Additive Manufacturing 46, 102116, doi 10.1016/j.addma.2021.102116; https://www.osti.gov/biblio/1976794 |
| AconityMIDI / MIDI+ | Aconity3D | Supply cylinder: "the powder for each layer comes from a supply cylinder that moves vertically" [S]; a "powder feeder" allows printing "from minimal powder quantities (e.g., 20 cm3)" [S] | MIDI build Ø170 x H200 mm, reducible to Ø100 and Ø55 mm [F, V] | Not found | Silicone and tool-steel recoater media [S] | https://aconity3d.com/products/aconity-midi/ [F]; https://www.metal-am.com/articles/using-the-six-sigma-method-to-optimise-metal-powder-spreading-in-pbf-lb/ [S]; https://www.amazemet.com/aconity-midi-lpbf-system-in-amazemets-rd-facility [S] |
| AconityMICRO | Aconity3D | "POWDER CYLINDER / BUILD CYLINDER Completely exchangeable for fast material change"; "POWDER DEPOSITION Bidirectional & vibrating" [F, V]. Whether the powder cylinder rises isn't stated [I] | "BUILD SPACE Ø 100 mm x H 150 mm" [F] | Not found | Exchangeable cylinders [F, V] | https://configurator.aconity3d.com/storage/documents/configurator-machines/52Q1LVGdp0lyn5fS/AconityMICRO_2022.pdf |
| AconityMINI, AconityLAB, AconityTWO | Aconity3D | Not documented / not found | MINI build Ø140 x H190 mm, reducible to Ø100 and Ø55 mm [F, V] | Not found | Reduced platform "enables material-efficient testing with minimal powder consumption" [F, V] | https://aconity3d.com/products/aconity-mini/ ; https://aconity3d.com/documents/Flyer_AconityTwo_Print.pdf |
| Aconity bottom-up conveying patent (US 11,331,849 B2, priority 2015-06-19) | Aconity GmbH | **Piston reservoir** (a floor "movable in the manner of a piston"), plus a variant refilled by gravity chute during the build [F] | Equal reservoirs are too small: the part height is "approximately to half" the cumulative powder height [F] | Implicitly at least 2x [I] | Gas-tight closure on the fill opening; **no piston-to-wall seal described** [F] | https://patents.google.com/patent/US11331849B2/en |
| MPRINT (BOLDSERIES) | One Click Metal | **Cartridges**: "POWDER SUPPLY for five supply catridges [sic]", plus overflow cartridges [F, V]. Cartridge-to-recoater path not documented | Build "150mm x 150mm x 150mm" [F, V]; "250% overfilling of the build volume at full capacity" [F, reseller] | Not stated | Cartridges up to 8 kg with NFC tags [F, V] | https://www.cadmicro.com/wp-content/uploads/OneClickMetal_Brochure_2024.pdf ; https://filament2print.com/en/metal-dmls/2684-mprint-one-click-metal-lpbf-metal-3d-printer.html |
| LAB module for MPRINT | One Click Metal | "Integrated Powder Supply"; type not stated [F, V] | "Build Plate (LxB): 78mm x 53mm"; "Build Height: 90mm at 1,5 times dosing" [F, V] | **1.5x** (the basis of the height rating) [F, V] | "Removable Overflow Funnel" [F, V] | https://www.cadmicro.com/wp-content/uploads/OneClickMetal_Brochure_2024.pdf |
| Print Sharp 150 / 250 / 300 | Prima Additive | Not documented / not found | 150: Ø150 x 160 mm; 250: 250 x 250 x 300 mm [F, V] | Not found | Not found | https://cdn.shopify.com/s/files/1/0672/7306/4714/files/Prima_Additive_eBook_Web_ENG.pdf |
| ORLAS Creator (now Coherent Creator) | OR Laser / Coherent | "rotation-led precision coater blade" and a "novel powder feed mechanism" [S]; the mechanism itself is not documented | Ø100 x 110 mm [S] | Not found | "open cartridge materials handling system" [S] | https://www.engineering.com/?p=18571 [S] |
| Gravity | Wematter | **Polymer SLS (PA11, PA12), not metal**; cartridge loading [F] | n/a | n/a | Cartridges | https://www.tctmagazine.com/wematter-ceo-office-friendly-sls-subscription-decentralising-am/ |
| Sapphire / Sapphire 1MZ | Velo3D | **Dispenser on the recoater**: "The leading component is a powder dispenser, which lays down a thick layer of powder" [S]; non-contact blade [F, V] | 400 mm build height (1MZ: 1000 mm) [F, V] | Blade gap "a multiple of the specified layer thickness" [S] | "Full-height printing without powder addition or filter changes" [F, V] | https://www.velo3d.com/sapphire ; https://velo3d.com/?p=71405 [S] |
| MetalFAB1 / G2 / 300 Flex | Additive Industries | In-machine feed not documented; external "Powder Load Tool" hopper [S] | 420 x 420 x 400 mm [S] | Not found | Reportedly refillable while printing [S] | https://www.metal-am.com/sandvik-to-provide-direct-filling-of-additive-industries-plt-metal-powder-hoppers/ [S] |
| SLM 50 / 100 / 125 / 300 | Realizer (now DMG MORI) | Product-level feed not documented. Realizer's patent US 2019/0375157 A1 has a reservoir "below the process floor" that pushes a line of powder up through a slit [F]; not confirmed in any product | SLM 50: "70 mm diameter (X/Y), 80 mm height (Z)" [F] | Not found | SLM 125: "integrated powder recovery system" [F] | https://www.ifw-dresden.de/ifw-institutes/imc/infrastructure/pbf-lb/m-device-realizer-slmr50 ; https://patents.google.com/patent/US20190375157A1/en ; https://3dprint.com/28157/realizer-metal-printer-slm125/ |
| LASERTEC 12 SLM / 30 SLM | DMG MORI | **Exchangeable rePLUG powder module** with a "large powder reservoir"; direction not documented [F, V] | LASERTEC 12: 125 x 125 x 200 mm [F, V] | Not found | "no manual refilling required in the process"; "Contamination-free change between different materials in <2 hours" [F, V] | https://us.dmgmori.com/products/machines/additive-manufacturing/powder-bed/lasertec-12-slm |
| MetalONE | Sharebot | **Feed piston beside the build piston**: "Mount the new, smaller-diameter feed and build pistons in place of the originals." [S, manual blocked] | 65 x 65 mm spreader width, reducible to 20 mm [S] | Not found | Not found | https://pdf.directindustry.com/pdf/sharebot-srl/user-manual-reducer-area-kit-metalone/173451-1130449.html [S] |
| FormUp 350 | AddUp | **Top dosing**: dosing hoppers feed screws that fill "the 'drawers' that transport the powder in front of the layering device" [F, V] | Not found | Not found | Hoppers "prevent any interruption in the powder supply" [F, V] | https://addupsolutions.com/3d-printed-parts-inside-addup-machines/ |
| EP-M400S | Eplus3D | **Top-feeding hopper** with bidirectional recoating, new in this upgrade of the EP-M400 [F, trade press] | Not found | Not found | Refill without stopping, under inert gas [F, trade press] | https://3dadept.com/eplus3d-launches-a-customizable-metal-3d-printing-machine-with-enhanced-options/ |
| EP-M150 / EP-M100T | Eplus3D | Not documented / not found | EP-M150 Ø153 x 80 or 120 mm (sources conflict) [S] | Not found | Not found | https://top3dshop.com/product/e-plus-3d-ep-m150-dental-metal-3d-printer [S] |
| LUMEX Avance-25 | Matsuura | "Hopper"; position not stated [F, V] | Hopper "12 liters to 29 liters"; 300 mm max build height [F, V] | "reduction in the amount of surplus powder (60% reduction compared to the conventional)" [F, V] | No mid-build refill for a 300 mm build [F, V] | https://www.matsuura.co.jp/english/main/wp-content/uploads/2022/10/20221025_LUMEX-Avance-25_Upgrade_PressRelease.pdf |
| OPM250L | Sodick | "Material feeder" [S]. Sodick's patent: "the recoater head 3 includes a material storage box 32", filled by powder that "fall[s] freely from the material supply device 7" [F]; i.e. **a hopper on the recoater**, not confirmed for the product [I] | Max part 250 x 250 x 250 mm [F, V] | Not found | "Max powder feed amount ... 90 kg (Maraging Steel)" [F, V] | https://sodick.com/product/opm250l/ ; https://patents.google.com/patent/US20170014905A1/en |
| S210 | BLT | Not documented / not found | — | — | — | (search only) |
| HBD-80 / 100 / 150 | HBD | Not documented / not found | HBD-80 "cylindrical 120 x 80 mm chamber" [S] | — | — | https://top3dshop.com/blog/h3d-hbd-metal-3d-printers-and-materials-overview [S] |

### 1c. Research rigs, synchrotron replicators and open-source builds

| Rig | Institution | Feed method | Dose chamber vs build (sizes) | Dose factor | Seals / refill notes | Sources (URLs) |
|---|---|---|---|---|---|---|
| Open-architecture rig (Bidare et al. 2017, Addit. Manuf. 16:177-185, doi 10.1016/j.addma.2017.06.007) | Heriot-Watt University | **Not confirmed**: only a search summary mentions a "powder hopper and spreader" [S]; every full text was blocked | Not found | Not found | Slides: "Designed for x-ray measurements" [F] | https://nottingham.ac.uk/research/groups/advanced-manufacturing-technology-research-group/documents/manufacturing-metrology-team/qcam-17/herriot-watt.pdf |
| AMMT (Additive Manufacturing Metrology Testbed) | NIST | **Separate feed bed** with a recoater arm: "the re-coater arm is able to spread powder from a feed bed area to a build bed" [F]. The feed-bed height implies a piston [I] | "Feed bed – size 150 x 150 mm"; "Feed bed – height 180 mm"; build bed 150 x 250 mm, 90 mm tall [F]. That is about 1.2x the build volume [I] | Not documented | Build plate with a "spring/felt seal assembly" [F] | https://utw10945.utweb.utexas.edu/sites/default/files/2015/2015-42-Vlasea.pdf ; https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=921551 |
| Powder Spreading Testbed (NIST AMS 100-56) | NIST | **Manual heap** (stencil or hand-turned cylinder) in front of the blade; explicitly rejected a rising supply platform [F] | Baseplate "200 mm x 100 mm" [F] | n/a | Overflow catchment [F] | https://nvlpubs.nist.gov/nistpubs/ams/NIST.AMS.100-56.pdf |
| Research SLM machine (ALSAM paper, SFF 2019) | Rensselaer Polytechnic Institute | **Rising supply piston**: "The build plate and powder supply are moved on piston-style axes, while the recoater blade is driven along linear axes" [F] | Not documented | Not documented | Chamber "repurposed from another lab" [F] | https://utw10945.utweb.utexas.edu/sites/default/files/2019/002%20An%20Open-Architecture%20Multi-Laser%20Research%20Platform.pdf |
| Two spreading testbeds cited in NIST AMS 100-56 (testbed A, testbed B) | (cited) | Testbed A: "a vertically moving feeder"; testbed B: "a powder hopper, feeder module, a recoater module" [F, secondary] | Not documented | n/a | Testbed A: "overflow bins at each end" [F] | https://nvlpubs.nist.gov/nistpubs/ams/NIST.AMS.100-56.pdf |
| LAMP replicator (Leung et al. 2018, Nat. Commun., doi 10.1038/s41467-018-03734-7) | UCL with Diamond Light Source | **Pre-placed by vibration**: powder "loaded into the cavity of the powder bed by mechanical vibrations"; no recoater [F] | Bed "20 mm in width, 3 mm in height, and 0.3 mm in thickness" [F] | n/a | Boron nitride walls [F] | https://pmc.ncbi.nlm.nih.gov/articles/PMC5893568 |
| ISOPR (In Situ and Operando Process Replicator) | UCL (imaging at ESRF ID19) | **"a vibration assisted gravity-fed powder hopper, a blade-type spreader"**; substrate "lowered by 100 µm" per layer [F] | Bed "40 mm in width, 3 mm in height, and 0.3 mm in thickness" [F] | n/a | Argon "4 L min-1" [F] | https://discovery.ucl.ac.uk/id/eprint/10099081/1/J0008_2020.%20Chen_Applied_Mat_Today_as_accepted%20200330.pdf |
| miniSLM (Addit. Manuf. 2020, 34:101194, doi 10.1016/j.addma.2020.101194) | PSI / EPFL | **Moving hopper**: "the powder reservoir is translated across the build plate using a motor-driven spindle assembly" [F] | "a 12 × 12 mm² build platform"; "Maximum build height: 8mm" [F] | Not documented | Argon purge [F] | https://www.psi.ch/de/smam/operando-xray-diffraction-and-imaging |
| APS 32-ID-B mini powder bed (Sci. Rep. 2017, 7:3602) | Argonne APS | **Single pre-placed layer** ("evenly spread out", method not stated) [F] | Base "450 µm thickness, 3 mm height" [F] | n/a | n/a | https://pmc.ncbi.nlm.nih.gov/articles/PMC5472560/ |
| APS spreading rig (Sci. Rep. 2018, 8:15079) | Argonne APS | **Wiper blade**; supply before spreading not documented [F] | Bed "1 mm and 5 mm" wide and long [F] | n/a | Graphite "Confinement walls ... attached to each side of the aluminum blade" [F] | https://pmc.ncbi.nlm.nih.gov/articles/PMC6180046/ |
| LLNL test bed for SSRL (Rev. Sci. Instrum. 2018; OSTI 1438740) | LLNL | **Manual**: "This powder layer was manually applied" [F] | Layer "60±20 µm" [F] | n/a | "spills during powder spreading" [F] | https://www.osti.gov/servlets/purl/1438740 |
| LLNL/SSRL system (Rev. Sci. Instrum. 2022, doi 10.1063/5.0080724) | LLNL and SLAC/SSRL | **Moving auger reservoir**: powder "conveyed from the reservoir via the auger and dispensed from a nozzle"; "Trailing the nozzle is a blade" [F] | Reservoir size not documented | Not documented | "Powder was not used in the examples shown here" [F] | https://www.osti.gov/servlets/purl/1880936 |
| OpenAM-PBF (CERN-OHL-P) | DTU | **Top reservoir with a rotary "Dispenser drum"** ahead of a "Soft wiper" [F, drawing labels] | "250mm x 150mm build volume" [F] | Not documented | "Ceramic seal" on the build base; "Drum and seal housing"; "Feedstock inlet" [F] | https://github.com/DTU-OpenAM/OpenAM-PBF |
| reAM250 (BSD) | TUM iwb | **Top reservoir with a 6-notch rotary doser** that refills a reservoir on the recoater carrier [F, config file] | Top reservoir 125,660 mm² x 400 mm against a 62,500 mm² platform; 17,260 mm³ per notch [F]. About 3x the build volume [I] | "Powder Overdose Factor", default 1.0; the code comment says it "MUST be larger than 1.0" [F] | Refill is automatic: software tracks the powder volume [F] | https://github.com/DavidWenzler/reAM250/blob/HEAD/AMCF/Plugins/config.xml ; https://github.com/DavidWenzler/reAM250/blob/HEAD/AMCF/Plugins/Main/mcplugin_main.cpp |
| OpenSLS (polymer; Kinstlinger et al. 2016, PLOS ONE, doi 10.1371/journal.pone.0147399) | Rice University | **Two pistons**: "the powder reservoir piston moves up to expose a layer of fresh powder" [F] | Not documented | Not documented | Overflow "re-collected in a hopper" [F] | https://pmc.ncbi.nlm.nih.gov/articles/PMC4739701 |
| Open-architecture SLM (Baker 2017, MIT S.M. thesis) | MIT | Not documented ("a novel multi-layer recoating build platform" [F]) | Not found | Not found | Not found | https://dspace.mit.edu/handle/1721.1/108983 |
| In situ XRD rig at PETRA III P07 (Uhlmann et al. 2020, doi 10.1063/1.5143766) | TU Berlin with Hereon/DESY | Not found (publisher full text not opened) | — | — | — | https://depositonce.tu-berlin.de/items/0c4ee933-fe5d-4cda-9c34-4f4b96e6629a/full |

**Classification at a glance** (machines with a documented or patent-documented method):
- **Rising supply/dose piston (bottom-up):**
  - EOS M 270, M 280 and M 290 [I].
  - EOS M 300-4 as an option.
  - TRUMPF TruPrint 1000-5000 [S].
  - 3D Systems ProX DMP 100-300 [S].
  - Concept Laser Mlab.
  - Renishaw RBV insert.
  - AconityONE, MIDI [S] and MICRO [I].
  - Farsoon FS121M [S].
  - Sharebot MetalONE [S].
  - Xact patent (XM200 [I]).
  - NIST AMMT [I] and the RPI research machine.
  - Testbed A cited by NIST; OpenSLS.
- **Top feed (hopper, silo, dispenser or rotary doser above the bed):**
  - Renishaw AM250, AM400 and RenAM 500.
  - EOS M 300-4 as an option.
  - AddUp FormUp 350.
  - Eplus3D EP-M400S.
  - Xact XM300G.
  - Velo3D, with its dispenser on the recoater.
  - DTU OpenAM-PBF; TUM reAM250 (top doser to a recoater reservoir).
- **Hopper riding on the recoater:**
  - SLM Solutions (patent).
  - Sodick (patent).
  - TUM reAM250 (carrier reservoir).
  - PSI miniSLM; LLNL/SSRL 2022 (auger).
  - UCL ISOPR, probably (gravity hopper plus blade; whether the hopper moves is not stated).
- **Cartridge or exchangeable module:** One Click Metal MPRINT; DMG MORI rePLUG; Concept Laser M LINE dose module.
- **Manual or pre-placed:** APS 2017, LLNL 2018, LAMP 2018, NIST spreading testbed.

---

## 2. Design details (quoted numbers, with URLs)

### 2.1 Dose factor: definitions, defaults and practice

- **EOS M 270 at NIST** (NIST TN 1801, 2014) [F], https://nvlpubs.nist.gov/nistpubs/TechnicalNotes/NIST.TN.1801.pdf
  - Why 1:1 isn't enough: "the dispenser platform has a slightly smaller area than the build platform", and melting shrinks the bed, so "the amount of powder required to fill the space above the exposed area is larger".
  - Default practice: "setting the dispenser platform to rise by twice the amount of the layer thickness provides more than sufficient powder".
  - Large exposed areas: "setting the dispenser platform to rise by 2.25x or 2.5x the layer thickness might be required".
  - Layout fallback when short: "if there is insufficient powder to fill the layer, the right side of the build volume is covered before the left side". So place parts toward the side where the blade starts.
- **EOS M 270 software settings** (NIST IN625 round robin, NISTIR 8100, 2016, doi 10.6028/NIST.IR.8100) [F], https://www.govinfo.gov/content/pkg/GOVPUB-C13-2569e17eae80f43370fa08dccfc4928e/pdf/GOVPUB-C13-2569e17eae80f43370fa08dccfc4928e.pdf
  - "Minimum charge amount: 150 %"; "Maximum charge amount: 200 %"; "Dosing boost amount: 300 %"; "Lower dispenser platform: 1.00 mm".
  - This is the only published EOS default set found. It answers the brief's "150-200%?" for the M 270 generation. No published M 290 default was found.
- **AconityONE** (Chen et al. 2021, doi 10.1016/j.addma.2021.102116) [F], https://www.osti.gov/biblio/1976794
  - "a dosing factor of 1.8 which means the supply platform moves upward by 54 µm each layer" (30 µm layers).
  - This fixes the operational definition: dose factor = supply-platform rise ÷ layer thickness, for equal areas.
- **EOS M 280** [F], https://www.osti.gov/servlets/purl/3387954: the dosing factor was made "slightly larger to account for the larger D50 values".
- **One Click Metal LAB module** [F, V], https://www.cadmicro.com/wp-content/uploads/OneClickMetal_Brochure_2024.pdf
  - "Build Plate (LxB): 78mm x 53mm"; "Build Height: 90mm at 1,5 times dosing".
  - [I] That implies a supply of about 0.56 L (78 x 53 x 90 mm x 1.5).
- **Concept Laser M2-era operator practice** (slide deck, 403) [S], https://drc.libraries.uc.edu/server/api/core/bitstreams/f1853e12-ae19-4a10-b99e-f3920944dcbc/content
  - "machine operators typically use a high feed factor (200%)"; "Feed factor 100% causes lack of powder behind the part".
  - Adaptive QMcoating ran at about 137% and cut powder use about 25% (summary figures).
- **Concept Laser QM Coating** [S, V]: the module "controls the dose factor of the metal powder during the build process automatically"; "the powder dose factor is increased, reduced or new coating are applied". https://www.ge.com/additive/sites/default/files/2018-02/1708_QM-pm_EN_update_1__lowres_einzel.pdf
- **Concept Laser patent US 11,167,352 B2** (priority 2018-01-31) [F], https://patents.google.com/patent/US11167352B2/en
  - "The dose factor may directly or indirectly indicate the amount of build material which is to be dosed".
  - Prior art uses "static build material dosing factors", which "do not allow for adjusting the amount of build material".
- **GE patent US 11,638,959 B2** (priority 2020-09-03) [F], https://patents.google.com/patent/US11638959B2/en
  - "high dosing of the powder produces waste in the overflow collector."
  - "low dosing can result in short feeds, part defects, and/or build crashes."
  - "overdosing is the preferred method to prevent short feeds."
  - "required powder dosing varies from layer to layer as a function of cross-sectional area."
- **Renishaw RBV patent** [F], https://patents.google.com/patent/US11541459B2/en: the dose is "slightly greater than that required"; spreading "is typically not 100% efficient".
- **TUM reAM250** [F], https://github.com/DavidWenzler/reAM250/blob/HEAD/AMCF/Plugins/config.xml
  - "Powder Overdose Factor" default 1.0; "Overdosing factor is a job parameter. MUST be larger than 1.0".
  - It scales the recoater-reservoir top-up, not a piston rise.
- **Matsuura** [F, V]: "reduction in the amount of surplus powder (60% reduction compared to the conventional)". **Sisma** [F, V]: "Dynamic Oversupply automatically calculates the exact amount of powder necessary".
- **Dose factor and powder-bed quality** (Monash, doi 10.1016/j.addma.2024.104571; abstract via search) [S]: "Higher dosing factors and increased first layer thickness improve packing density but do not eliminate segregation effects." https://research.monash.edu/en/publications/numerical-and-experimental-analysis-of-powder-bed-homogeneity-thr/
- **Beware a different definition** (Habiba & Hebert 2023, doi 10.3390/ma16072824) [F], https://pmc.ncbi.nlm.nih.gov/articles/PMC10095776/
  - In DEM work, "a dosing factor of 0.6 indicates that the powder mass used for the simulation is 60% of the mass of IN718" that would fill the volume solid.
  - That is a mass ratio, not a piston-rise ratio.

### 2.2 Dose chamber size and depth vs. the build

| Machine / source | Supply vs. build | Quote (URL) |
|---|---|---|
| EOS M 270 | Supply area smaller than build | "the dispenser platform has a slightly smaller area than the build platform" [F] (NIST TN 1801) |
| Renishaw RBV patent | Supply area larger than build, same shape | dosing-chamber cross-section "is greater than" the build chamber's; "the same rectangular shape but larger" [F] https://patents.google.com/patent/US11541459B2/en |
| Aconity patent | Equal volumes are too small | part height "corresponds approximately to half" the cumulative powder height, so a full reservoir can't make a full-height part without "it is necessary to interrupt the PBLM method" [F] https://patents.google.com/patent/US11331849B2/en |
| NIST AMMT (design) | Smaller footprint, deeper | "Feed bed – size 150 x 150 mm", "height 180 mm" vs. build bed 150 x 250 mm, 90 mm tall [F]; about 1.2x the build volume [I] https://utw10945.utweb.utexas.edu/sites/default/files/2015/2015-42-Vlasea.pdf |
| One Click Metal MPRINT | Supply volume 2.5x build | "250% overfilling of the build volume at full capacity" [F, reseller] https://filament2print.com/en/metal-dmls/2684-mprint-one-click-metal-lpbf-metal-3d-printer.html |
| TUM reAM250 | Top reservoir about 3x build | 125,660 mm² x 400 mm vs. a 62,500 mm² platform [F]; ratio [I] |
| EOS M 270 capacity | — | "It takes about 40 kg to 50 kg of stainless steel powder to fill the dispenser bin completely." [F] |
| SLM PSV | — | "equipped with a 90l powder tank" [F, V] |
| Matsuura LUMEX | — | hopper "12 liters to 29 liters" covers a 300 mm build [F, V] |

[I] **FT-1 arithmetic** (not from any source):
- The 112 x 51 mm plate is 5,712 mm². A 30 µm layer needs 171 mm³; at a dose factor of 2, 343 mm³ per layer. That is 11.4 cm³ of powder per mm of build height.
- The 40 mm round piston (1,257 mm²) at 2x needs about 2.5 cm³ per mm of build height.
- With a same-footprint dose piston, dose travel = dose factor x build height. The precedents above either deepen the supply, enlarge its area (Renishaw RBV) or refill during the build (Aconity chute, Renishaw top-up).

### 2.3 Piston seals, leakage and binding

No machine maker in this survey publishes its piston-seal material. Patents and open designs are the evidence:

- **Freemelt US 11,214,004 B2** (priority 2018-04-27) [F], https://patents.google.com/patent/US11214004B2/en
  - The usual seal is "a compressible sealing material, for example an elastomer, a textile felt or a braided rope".
  - "In such machines there are often problems with powder leakage due to a defective seal."
  - "the powder and three-dimensional object could be contaminated by debris from the degraded seal."
  - Its fix is overlapping wall structures, which "does not need a compressible sealing material".
- **Boeing US 11,897,032 B2** (priority 2020-09-14) [F], https://patents.google.com/patent/US11897032B2/en
  - "a fibrous material such as a woven nylon ring is used to form a rudimentary seal between the powder platform and a shaft".
  - "the friction of the ring rubbing against the shaft can cause the ring to shed fibers onto the powder bed".
  - "loose powder will tend to drop past the ring and below the powder platform".
  - Its fix is "a sealing device comprising a non-fibrous material that is affixed to the powder platform".
- **TRUMPF US 11,428,319 B2** (priority 2016-06-23, hot build cylinders) [F], https://patents.google.com/patent/US11428319B2/en
  - Graphite felt "at higher temperatures (>350°) in atmospheric oxygen are in addition no longer oxidation-resistant".
  - "Ceramic fibers are, however, non-resilient, which can impair the sealing action."
  - Oversize metal piston rings "must be produced in a comparatively precise manner to prevent gaps", and "the activation of the piston is very sluggish". This is the binding failure mode.
  - "the powdered material may bring about leakages in the build cylinder".
  - Its fix is a metal-fiber seal that "abuts with radial compression stress against the inner side of the base member".
- **Renishaw RBV patent** [F]: seals 207a, 211a and 214a seal the platform and dosing-piston heads against the walls; material not named.
- **DTU OpenAM-PBF** [F, drawing labels], https://github.com/DTU-OpenAM/OpenAM-PBF/blob/HEAD/misc/git/Zaxis_legend.png: "Powder bed cylinder", "Ceramic seal", "Non-captive stepper motor" (three motors). The dispenser has a "Drum and seal housing".
- **NIST AMMT** [F], https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=921551: the build plate has a "spring/felt seal assembly".
- **EOS** [F, V], https://store.eos.info/products/replacement-dispenser-set-for-m-300: a dispenser seal kit for the M 300 "flexible dispenser", "specifically required for procedures involving the powder changing process".
- **Spills in a tiny rig** (LLNL 2018) [F], https://www.osti.gov/servlets/purl/1438740: "A significant amount of powder remains on the glassy carbon windows due to spills during powder spreading".
- **Not found:** PTFE or silicone piston seals in any LPBF source, leakage rates, and piston rotation problems.

### 2.4 Filling and refilling the supply

- **By hand, chamber open (EOS M 270)** [F] (NIST TN 1801):
  - "first lowering the powder dispenser platform, and then slowly pouring the metal powder".
  - "the metal powder must be compacted by pressing down on the powder with the non-sparking tool". NIST made "a brass plate that is several mm thick, and roughly the same footprint as that of the powder bed".
  - Before sieving, "scrape several millimeters worth of powder from the top of the powder dispenser", because soot collects there.
  - The round-robin rule: "Sufficient quantities shall be loaded to achieve a complete build without the need to refill." [F, NISTIR 8100]
- **Exchangeable supply cylinder** (TruPrint 1000): "The supply cylinder can be filled outside the machine during production." [F, V]
- **Automatic top-up:**
  - TruPrint 3000 "automatically refills the two supply cylinders" [S, V].
  - RenAM 500Q silo: "powder sieving and pneumatic transfer processes ... deliver powder to the dosing silo" [F].
  - reAM250's software counts powder in the carrier reservoir and releases doser notches [F].
- **Module or cartridge swap:**
  - M LINE: "the empty powder storage module can automatically be replaced by a new module immediately" [F, V].
  - LASERTEC rePLUG: "no manual refilling required in the process" [F, V].
  - MPRINT: five supply cartridges of up to 8 kg [F, V].
- **Gravity chute into a piston reservoir** (Aconity patent) [F]: powder "conducted from the external reservoir 9 into the reservoir 5c through the conduit" "during ongoing operation ... when the process chamber 4 is closed".
- **Small-lot variants:**
  - Renishaw RBV "as little as 0.25 litres of powder" [S, V].
  - TruPrint 1000 reduced build volume "Ø 50 x H 100 mm" "when using high-priced materials" [F, V].
  - AconityMIDI "from minimal powder quantities (e.g., 20 cm3)" [S].
  - Concept Laser Mlab 50 x 50 mm envelope [F].

### 2.5 Max build height vs. supply height

- **EOS M 270:** a full dispenser usually suffices, but "the build may need to be paused to refill the dispenser bin with powder for extremely tall, large builds" [F].
- **Aconity patent:** equal reservoirs give a part only about half the reservoir height [F].
- **One Click Metal LAB:** "Build Height: 90mm at 1,5 times dosing" [F, V]. The height rating is tied to the dose factor.
- **Full height without refill:**
  - EOS M 300-4 "full build jobs without refilling" [F, V].
  - Velo3D "Full-height printing without powder addition" [F, V].
  - Matsuura's 29 L hopper for a 300 mm build [F, V].

---

## 3. Why makers chose piston vs. hopper (stated reasons)

**For a rising supply piston**
- **EOS (M 300-4 launch):** "Bottom-up dosing to become independent of materials particle size distribution" [F, V].
  - https://3dprinting.com/news/eos-unveils-m-300-4-dmls-printer-with-specs/
  - https://www.digitalengineering247.com/article/eos-unveils-m-300-series-for-industrial-am-production
- **Aconity (patent US 11,331,849 B2)** [F], https://patents.google.com/patent/US11331849B2/en
  - Powder "does not fall in a gravity-driven manner into the region of the working plane", so dust on optics and moving parts "is minimised".
  - Piston reservoirs "can be cleaned particularly easily if the powder has to be replaced".
  - The mechanism "can subsequently be modularly extended or retrofitted".
  - Drawback admitted: equal reservoirs can't finish a full-height part, so it adds a gravity chute refill.
- **Renishaw RBV:** its top-hopper maker chose a dosing piston for a small insert that is "independent from machine powder handling system with self-contained powder handling", "ideal for high value materials" [S, V].
  - https://tech-labs.com/sites/default/files/Data_Sheet-Reduced_Build_Volume-English.pdf
- **TRUMPF:** the supply cylinder is a removable part that "can be filled outside the machine during production" [F, V]. This allows setup in parallel.
- **GE patent:** overdosing a piston supply is the accepted insurance, "the preferred method to prevent short feeds", at the price of "waste in the overflow collector" [F].

**For top feeding or a hopper**
- **EOS (M 300-4):** "automated, top dosing to enable a closed loop solution." [F, V]
- **Renishaw:** the AM250 "External powder hopper allows additional material to be added mid-process" [F]; the RenAM 500Q silo is refilled automatically and pauses the build only on low level [F].
- **SLM Solutions:** "The patented bi-directional recoater eliminates idle time between passes." [F, V] Its patent gives the moving applicator a storage for each direction [F].
- **Eplus3D (EP-M400 to EP-M400S, a generation switch):** "Thanks to the integration of a top-feeding powder hopper and bi-directional powder re-coating," "one can reduce dosing time by up to 30%." [F, V via trade press] https://3dadept.com/eplus3d-launches-a-customizable-metal-3d-printing-machine-with-enhanced-options/
- **Matsuura (LUMEX upgrade):** the bigger hopper and less surplus were "To improve the machine utilization rate and ensure safe and reliable unmanned night and weekend operation" [F, V].
- **AddUp:** the dosing hoppers "prevent any interruption in the powder supply to the manufacturing chamber" [F, V].
- **NIST Powder Spreading Testbed (rejected a piston)** [F], https://nvlpubs.nist.gov/nistpubs/ams/NIST.AMS.100-56.pdf
  - "Some LPBF machines have a powder supply platform that rises allowing the recoater to collect powder into a heap before reaching the build area."
  - "Using this method in the PST would have required significantly more space"; it "would have required additional motion systems and control".
  - The admitted cost: "the heap creation method may impact some aspects of spreading, e.g., the density of the powder heap in front of the recoater".
- **Synchrotron rigs** [I, from their designs]. Beds are 0.3-1 mm-thick slabs between windows, so they use a moving hopper or auger (PSI, LLNL/SSRL 2022, ISOPR) or manual placement.
  - ISOPR "mimics a commercial L-PBF system" and "could be accommodated on the synchrotron beamline" [F].
  - LLNL wanted "multi-layer powder spreader capabilities" in a "12×12×12 in3" chamber [F].

**Makers that use or switched between both**
- **EOS:**
  - M 270 and M 280 use a dispenser [F]; the M 290 by lineage [I].
  - The M 300-4 launched with a choice of bottom-up or top dosing [F, V].
  - The brief's "M 290 dispenser vs M 400 top feed" contrast is not confirmed: no source states the M 400 feed direction.
- **Concept Laser:**
  - Mlab has a dose chamber in its drawer [F].
  - The M LINE splits dose, build and overflow into tunnel-moved modules [F, V].
  - The M2's mechanism is documented here only through its dose-factor control [S]. No source shows a change of principle.
- **Xact Metal:** the patent embodiment uses a feed cylinder [F]; the XM300G lists a "hopper dosing mechanism" [F]. No reason is given.
- **Renishaw:** top hopper or silo on production machines; dosing pistons in the RBV insert.
- **Eplus3D:** the EP-M400 became the EP-M400S with a top-feeding hopper [F].

**General framing**
- **Miao, Du, Pei & Ma** [F], https://par.nsf.gov/servlets/purl/10412073 (NSF PAR accepted manuscript of "A Literature Review on Powder Spreading in Additive Manufacturing")
  - "Two commonly used powder-bed additive manufacturing systems (i.e., piston-based system and hopper-based system)".
  - Piston-based "starts with raising the feedstock platform to provide a certain amount of powder to be spread".
  - In the hopper-based system "the powder is directly dispensed by a hopper".
- **Sinclair et al. 2021, arXiv:2105.06538** [F], https://arxiv.org/abs/2105.06538v1
  - "Commercial powder bed fusion additive manufacturing systems use recoaters for the layer-by-layer distribution of powder".
  - It proposes "a technology using simple vibration to control the powder flow". This is the closest literature to FT-1's current vibrated hopper.

---

## 4. Blocked pages and not found

### 4.1 Blocked pages (not bypassed)

| URL | Result | What we hoped to find |
|---|---|---|
| https://www.empa.ch/web/coating-competence-center/concept-laser-m2 ; https://3s17.empa.ch/web/coating-competence-center/concept-laser-m2 | 403 | M2 cusing feed and dose chamber description |
| https://3s17.empa.ch/web/coating-competence-center/sisma-mysint-100 | 403 | Sisma MYSINT100 feed method |
| https://drc.libraries.uc.edu/server/api/core/bitstreams/f1853e12-ae19-4a10-b99e-f3920944dcbc/content | 403 | Concept Laser feed-factor slides (200%, 137%) verbatim |
| https://core.ac.uk/download/479130011.pdf | 403 | Concept Laser dose-factor material |
| https://www.ge.com/additive/sites/default/files/2018-02/1708_QM-pm_EN_update_1__lowres_einzel.pdf ; https://www.ge.com/additive/sites/default/files/2021-09/DMLM_M2Series5_Bro_4_US_EN_v3_3.pdf ; https://www.ge.com/additive/additive-manufacturing/machines/dmlm-machines/mlab-cusing ; https://www.ge.com/additive/de/node/985 | 404 (GE Additive site retired) | QM Coating dose factor; M2 Series 5 dose profile; Mlab dose chamber |
| https://www.a-star.edu.sg/... (two Concept Laser M2 pages) | 404 | M2 configuration |
| https://research.csiro.au/metals/add-manufacturing/aus-innovation/lasercusing-germany | 403 | Concept Laser feed |
| https://directindustry.com/prod/ge-additive/product-198309-1976515.html | 403 | Concept Laser product text |
| https://otik.zcu.cz/bitstream/11025/44424/1/BP_Kreps%20Radek_S19B0604P.pdf | DNS failure | EOS M 290 dosing-factor values tested |
| https://www.utupub.fi/bitstreams/545dc0fd-89d9-4f73-8211-f5ed79d89eb7/download ; https://www.utupub.fi/bitstreams/884b9b9c-54c8-4006-b721-8a43983e08dc/download | 403 | Turku thesis on EOS M 290 recoating and dosing |
| https://www.research-collection.ethz.ch/server/api/core/bitstreams/899456b9-3ae2-4cf2-848f-4d2cf5e0c3e3/content | Over 10 MB | ETH thesis mentioning dosing factor and dispenser |
| https://www.metal-am.com/?p=67030 and other metal-am.com pages | 403 | EOS M 300-4 launch; AconityMIDI supply cylinder; Additive Industries PLT; Farsoon |
| https://www.additivemanufacturing.media/... ; https://www.mmsonline.com/... | 403 | EOS M 300 series; EOS IPCM; Concept Laser Mlab |
| https://www.eos.info/en/blog-articles/recoater-configurations-for-dmls ; https://www.eos.info/03_system-related-assets/system-related-contents/_pdf_system-data-sheets/eos_system_data_sheet_eos_m_400_en.pdf ; https://www.eos.info/_default_upload_bucket/eos_system_data_sheet_ipm_m_powder_station_l_en.pdf | 404 | EOS recoaters; M 400 feed; Powder Station L |
| https://www.renishaw.com/en/renam-500-flex--48427 ; https://www.renishaw.com/en/31459.aspx ; https://www.renishaw.com/media/pdf/en/174825cf06a3472d8e6b5804ec0f1a11.pdf | 403 | RenAM 500 Flex hopper; RBV piston sizes |
| https://ww.tech-labs.com/... (TLS mismatch); https://tech-labs.com/sites/default/files/Data_Sheet-Reduced_Build_Volume-English.pdf (bot check) | Blocked | RBV datasheet verbatim |
| trumpf.com product and application pages (truprint-3000, truprint-5000, truprint-periphery, laser-metal-fusion, the de_DE newsroom story); infotron.com.tr TruPrint PDFs; trumpf.com filestorage TruPrint5000 DE flyer | 404 to the fetcher | TRUMPF supply-cylinder layout, sizes, auto-refill |
| https://manualshive.com/manual/3d-systems/prox-dmp-200/4590842 | Bot check (Anubis) | ProX DMP 200 feeding piston and roller details |
| https://dozuki.umd.edu/c/ProX_200 ; https://dozuki.umd.edu/Guide/SLM+anatomy/1018 | Login | ProX 200 and SLM anatomy guides |
| https://www.slm-solutions.com/fileadmin/Content/Machines/Machine_Brochure_SLM280_2.0-rev1.pdf | TLS error | SLM 280 feed |
| https://fr.slideshare.net/inforobtec/slm-solutions-prottipos-metlicos-novas-tecnologias-aplicadas-ao-desenvolvimento-de-produtos | Page failed to load | SLM "main powder tank" to "recoater tank" |
| https://www.fabbaloo.com/blog/2019/7/10/the-slm-solutions-story ; https://www.fabbaloo.com/2019/07/velo3ds-incredible-metal-3d-printing-process | 403 | SLM "top-fed, bi-directional recoater"; Velo3D reservoir |
| https://www.th-owl.de/...20_FTRP_Schwarze_SLM_produktive_Fertigungstechnologie_Freigegeben.pdf | 404 | SLM Solutions feed (German slides) |
| https://www.findlight.net/uploads/products/datasheet/fs121m-accessible-compact-robust-industrial-metal-3d-printer_1675026433.pdf | 404 | FS121M feed cylinder verbatim |
| https://www.zenit.cz/public/media/Stroje/Zenit_Stroje_Laser_3Dprinting_Sisma_mysint_100.pdf | 404 | Sisma feed |
| https://patents.justia.com/patent/10758979 | 403 (read on Google Patents instead) | Xact patent |
| https://www.cadmicro.com/wp-content/uploads/OneClickMetal_Brochure_2024.pdf | Over 10 MB on the lead's re-check (a co-worker had fetched it) | One Click Metal LAB module figures |
| https://all3dp.com/4/at-180k-one-click-metals-new-powder-bed-fusion-eyes-industrial-3d-printing/ ; https://www.autodesk.com/design-make/articles/one-click-metal ; https://www.oneclickmetal.com/en/mprint/ | 403 / 403 / 404 | MPRINT cartridge mechanics |
| https://pdf.directindustry.com/pdf/sharebot-srl/user-manual-reducer-area-kit-metalone/173451-1130449.html | 403 | Sharebot feed and build pistons, seals |
| https://www.amazemet.com/aconity-midi-lpbf-system-in-amazemets-rd-facility ; https://www.primaadditive.com/en/technologies/powder-bed-fusion/print-sharp-150 ; https://www.additiveindustries.com/systems/metalfab | Timeout | AconityMIDI feeder; Print Sharp; MetalFAB |
| https://www.todaysmedicaldevelopments.com/product/orlas-creator-metal-additive-manufacturing-5417 | Empty | ORLAS Creator feed |
| https://core.ac.uk/download/287498028.pdf ; https://shura.shu.ac.uk/33282 ; https://researchportal.hw.ac.uk/en/publications/an-open-architecture-metal-powder-bed-fusion-system-for-in-situ-p/ ; https://www.sciencedirect.com/science/article/pii/S1359645417308170 | 403 / bot check | Heriot-Watt rig feed (Bidare 2017/2018) |
| https://sam.ensam.eu/bitstream/10985/23188/2/PIMM_RSI_2022_PEYRE.pdf ; https://orbit.dtu.dk/en/publications/considerations-on-the-construction-of-a-powder-bed-fusion-platfor/ ; https://portal.fis.tum.de/de/equipments/pbf-lbm-eigenbauanlage/ ; https://impact.ornl.gov/en/publications/an-instrument-for-in-situ-characterization-of-powder-spreading-dy/ | 403 | PIMM, DTU, TUM and ORNL rig feeds |
| https://backend.orbit.dtu.dk/ws/files/355321226/PhD_thesis_Christian_Leslie_Budden.pdf | Over 10 MB | DTU OpenAM powder module |
| https://www.psi.ch/de/pem/scientific-highlights/a-miniaturized-selective-laser-melting-device-for-operando-x-ray ; https://psi.ch/en/pem/slm ; https://infoscience.epfl.ch/record/280220/files/EPFL_TH8326.pdf | 403 / timeout / 405 | miniSLM hopper capacity |
| https://dspace.mit.edu/bitstreams/1f77d8f4-04bd-478d-95ea-b28cc90975d9/download | 405 | MIT open-architecture SLM recoater |
| https://aps.anl.gov/APS-Science-Highlight/2022-11-14/new-system-to-visualize-3-d-metal-printing-process-may-tap-its | DNS failure | Newer APS multilayer LPBF system |
| https://www.mec.ed.tum.de/en/iwb/research-and-industry/projects/additive-manufacturing/iwb-ream-250-powder-bed-fusion-machine-for-research-purposes | Timeout | reAM250 recoater description |

### 4.2 Not found (searched, nothing usable)

- **Concept Laser:**
  - A fetched primary statement that the M2 has a rising dose piston.
  - The M2 dose chamber's size.
  - The feed of the M1 and Mlab 200R.
  - Whether the M LINE dose module feeds bottom-up or from the top.
- **EOS:**
  - The M 100 feed.
  - The M 400/M 400-4 feed direction.
  - A published M 290 default dosing factor.
  - Dispenser seal material.
- **TRUMPF:** supply-cylinder dimensions, default dose factors, and the seal material in production machines (patent only).
- **3D Systems:** the ProX DMP 320 and DMP Flex/Factory 350 feed.
- **SLM Solutions:** a primary product document on the feed (patent only).
- **Others:**
  - Feed method of the Sisma MYSINT100 and Farsoon FS271M.
  - The Xact XM200C/G feed at machine level.
  - Feed method of the Prima Print Sharp.
  - The ORLAS Creator's feed mechanism.
  - Additive Industries' in-machine feed.
  - Realizer and LASERTEC feed direction.
  - Feed method of the BLT S210, HBD and Eplus3D EP-M150/M100T.
  - Feed method of the AconityMINI, LAB and TWO.
  - The Heriot-Watt rig's feed (unconfirmed).
- **Design data:**
  - PTFE or silicone piston seals.
  - Quantitative powder leakage past pistons.
  - Piston rotation problems.
  - A peer-reviewed head-to-head comparison of piston vs. hopper feed for LPBF.

### 4.3 Not researched (search budget ran out)

- **Commercial:** ZRapid, Han's Laser, Raycham, Laseradd DiMetal-100, InnoPBF, AMCM, and Coherent beyond the ORLAS Creator.
- **Synchrotron:** CHESS (Cornell), SPring-8, the newer APS multilayer apparatus, and ESRF in-house rigs other than ISOPR.
- **University rigs:** Ohio State, Penn State, Sandia, Lehigh, Sheffield, KU Leuven, Fraunhofer test rigs, U. Twente, Aalto, and LLNL before 2018.
- **Open-source:** "OpenLPBF", Open Additive PANDA/AMSPEC, and Hackaday-style metal SLM builds.
