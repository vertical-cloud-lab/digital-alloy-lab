# Three candidate anchor parts: medical implants

Issue 579. These are the three parts proposed for the next wave (market, letter-of-intent and digital-twin campaign
work). Each one is a class of products that is already in the catalog, made by metal additive manufacturing in
volume, and reconstructed here. Numbers carry their source in brackets; numbers marked **(est.)** are our own
estimates, with the reasoning given. Prices for implants are rarely public, so the price lines are the weakest part
of each case and the first thing the market wave should firm up, from hospital purchasing data such as Orthopedic
Network News.

| | 1. Porous titanium interbody cage | 2. Porous acetabular shell | 3. Patient-specific implant |
|---|---|---|---|
| Reference products here | [Tritanium PL](stryker-tritanium-pl-cage/RECONSTRUCTION.md), [Tritanium C](stryker-tritanium-c-anterior-cervical-cage/RECONSTRUCTION.md), [4WEB ASTS](4web-anterior-spine-truss-system-asts/RECONSTRUCTION.md), 30 more cages in the catalog | [Trident II Tritanium](stryker-trident-ii-tritanium-acetabular-shell/RECONSTRUCTION.md), [Delta TT](limacorporate-delta-tt-acetabular-cup/RECONSTRUCTION.md), [Mpact 3D Metal](medacta-mpact-3d-metal-acetabular-shell/RECONSTRUCTION.md), 7 more shells | [talus spacer (HDE)](additive-orthopaedics-patient-specific-talus-spacer/RECONSTRUCTION.md), [restor3d talus (HDE)](restor3d-total-talus-replacement/RECONSTRUCTION.md), [KLS Martin IPS mandible plates](kls-martin-ips-implants-mandibular-reconstruction/RECONSTRUCTION.md), [Meticuly meshes](meticuly-patient-specific-titanium-mesh-implants/RECONSTRUCTION.md) |
| Alloy | Ti-6Al-4V (ELI) | Ti-6Al-4V ELI | CoCr (talus), Ti-6Al-4V and CP Ti (CMF) |
| US volume | about 455,500 spinal fusion stays a year [A1]; metal in 65 % of interbody procedures [A2] | 635,000 primary hips a year by 2030 [A3] | at most 8,000 patients a year for each HDE indication [A4] |
| FT-1 | whole cage at full size (T3 or D40) | 1.1 mm porous wall on a 3.8 mm dense disc, and the 36 mm polar cap, at full size | thin CMF plates and meshes on T3; the talus at about 0.5x or as sections |

## 1. Porous titanium interbody fusion cage (lumbar and cervical)

**What it is.** A spacer placed between two vertebrae after the disc is removed. It restores disc height and
lordosis and holds bone graft while the vertebrae fuse; pedicle screws or a plate usually carry most of the load.
Printed cages put a stochastic or regular titanium lattice (pores of roughly 300-700 um) at the endplates or through
the whole body, so bone grows into the implant rather than only around it. The catalog has 33 printed cage products
from at least 20 makers, almost all cleared by FDA 510(k).

**Customers.** Spine device makers (Stryker, Globus Medical and NuVasive, Medtronic, J&J DePuy Synthes, Orthofix and
SeaSpine, Alphatec, 4WEB, Camber, Centinel, Nexxt and others in the catalog) and the contract manufacturers that print
for them. The end buyers are hospitals and ambulatory surgery centers, mostly through group purchasing organizations.

**Volume and price.**
- About 455,500 US hospital stays for spinal fusion in 2018, costing $14.1 billion in total [A1].
- In 2022, metal interbody devices (titanium and trabecular metal) were used in 65 % of interbody procedures in a
  244-hospital sample, PEEK in 21 % and allograft in 13 % [A2].
- With one or two cages a level and some multilevel cases, that is **roughly 250,000-450,000 metal cages a year in
  the US (est.)**. How many of them are printed is not published. The 33 printed products cataloged here, against few
  new machined titanium launches, suggest most new titanium cages are printed (est.).
- Price: no free source gives a per-cage price for metal or PEEK. A purchasing-data study says their average selling
  prices did not change significantly from 2013 to 2022, while allograft fell from $3,685 to $2,004 [A2]. **Est. $2,000-
  5,000 per cage** (the allograft figure as a floor; to be confirmed).
- A single-center study of 228 patients found the same direct surgery cost with 3D printed Tritanium as with PEEK
  cages (about $29,200 each), and lower one-year indirect costs with Tritanium ($2,474 vs $3,707) [A5].

**What a new alloy or faster qualification would change.**
- *Faster qualification.* Under FDA's guidance on additively manufactured devices [A6], each line extension (a new
  footprint, height or lordosis, a new lattice) has to be argued as covered by a worst-case device and build
  orientation, with the ASTM F2077 static and fatigue tests rerun when it is not. A twin that predicts strut size,
  porosity and fatigue strength from the build position and machine record, validated on coupons, would shrink that
  matrix. That matters most to the many small spine companies, each with a dozen sizes per product.
- *New alloy.* Ti-6Al-4V is about 110 GPa; the lattice is the only lever on stiffness. A low-modulus beta alloy such
  as Ti-24Nb-4Zr-8Sn (about 42 GPa) has been printed by LPBF but is preclinical for AM [A7]. Tantalum is radiopaque and
  osteoconductive; one printed tantalum cage is reported cleared in China, none by FDA [A8]. Either would need a new
  510(k) with full material characterization, which is the case a qualification twin helps.

**How it fits the lab.**
- *FT-1.* The whole cage fits at full size: the 28 x 9 x 10 mm Tritanium PL on T3 or D40, and the 17 x 14 x 6 mm
  cervical cage. The lattice coupons (`print/lattice-coupon.stl`) put 0.25-0.45 mm struts and 0.3-0.5 mm pores right
  at the 76 um spot, which is the test that matters.
- *Atomizer.* Small batches of beta-titanium or Ti-Ta powder for alloy screening, if the atomizer can melt reactive
  titanium cleanly (to be confirmed).
- *Alloy work.* Directly titanium. Print the same lattice in AlSi10Mg first to set strut resolution and powder removal
  before titanium.

## 2. Porous acetabular shell (cementless hip cup)

**What it is.** The socket half of a total hip. It is pressed into the reamed acetabulum, held by bone ingrowth into
its porous outer layer (about 1-1.5 mm thick on a 3-4 mm dense wall) and optional screws, and carries the
polyethylene or ceramic liner. Printing makes the porous layer and the dense shell in one piece, in place of a
sintered-bead or plasma-sprayed coating. Printed shells have been cleared in the US since 2012 (LimaCorporate's
electron-beam-melted Delta TT, K112898), and the catalog has ten. The cementless tibial baseplate is the same technology in the knee: Stryker reports more than
1 million printed Tritanium cementless knees since 2013 [A9].

**Customers.** Large-joint makers (Stryker, Zimmer Biomet, J&J DePuy Synthes, Smith+Nephew, Enovis/LimaCorporate,
Medacta, Exactech, Link, Adler, Implantcast, AK Medical in the catalog) and their contract printers. The end buyers
are hospitals through group purchasing organizations.

**Volume and price.**
- US primary total hip arthroplasty is projected to grow 71 %, to 635,000 procedures a year, by 2030 [A3].
- Cemented stems were 5.1 % of elective primary hips in the US registry in 2023 [A10]. Cups are cementless even more
  often (est.), so nearly every primary hip uses a porous cup.
- The printed share of cups is not published. **Est. 100,000-250,000 printed shells a year in the US**, from the
  larger makers' printed lines.
- Price: US hospitals paid an average of $4,443 for a standard hip construct (cup, liner, head and stem) in 2023
  [A11]. **Est. $1,000-2,000 for the shell alone.**

**What a new alloy or faster qualification would change.**
- *Faster qualification.* The critical properties are the porous layer's thickness, porosity and bond to the dense
  wall, and the fatigue strength of the dense wall under the screw holes. All of these vary with build position and
  powder state. ASTM F3001 caps oxygen in Ti-6Al-4V ELI at 0.13 wt % [A12]. FDA asks makers to describe and monitor
  powder reuse but sets no numeric limit [A6], so every plant has its own validated reuse scheme. A twin that ties
  powder chemistry and build position to the porous-layer properties would let a maker qualify a new machine, plant
  or powder lot faster.
- *New alloy.* A lower-modulus titanium or a tantalum shell targets stress shielding of the acetabular bone. A
  printed tantalum hip is in a 40-patient clinical study in China (catalog row
  `am-tantalum-hip-joint-prosthesis-dalian-2024`).

**How it fits the lab.**
- *FT-1.* A 54-58 mm shell does not fit (0.52-0.56x on D40), but two full-size pieces do. The wall coupon is the
  1.1 mm stochastic layer on a 3.8 mm dense disc, at the cup's own thicknesses. The polar cap is the dome inside a
  35.8 mm circle, 15 mm tall, with the apical hole.
- *Atomizer.* ELI-grade titanium powder with controlled oxygen, to map how reuse and oxygen pick-up move the
  porous-layer properties.
- *Alloy work.* Titanium; the dense-wall fatigue question is the same as in the lab's structural titanium work.

## 3. Patient-specific implant (talus replacement, CMF plates and meshes)

**What it is.** An implant designed from the patient's CT and printed once. The catalog has two classes:
- Total talus replacements for collapsed or necrotic tali: the Patient Specific Talus Spacer (FDA HDE H200001, 2021)
  and the restor3d Total Talus Replacement (HDE H230003, 2023). Both are printed in cobalt-chromium; Paragon 28 later
  added a titanium version with a TiN coating.
- Cranio-maxillofacial plates and meshes: KLS Martin IPS mandible reconstruction plates (K163579), Materialise
  TRUMATCH CMF titanium implants (K173039), Meticuly meshes (K232889) and others, cleared as patient-matched devices
  within a stated design envelope.

**Customers.** CMF and foot-and-ankle device makers and the startups that print per patient (KLS Martin, Materialise,
Meticuly, restor3d, Paragon 28 in the catalog). The buyers are hospitals, case by case.

**Volume and price.**
- An HDE device treats a condition affecting no more than 8,000 people in the US a year [A4]. Above an annual
  distribution number the sponsor may not profit [A4].
- The talus devices are small programs: about 50 patients in each post-approval study [A13]. The restor3d summary
  reports 96.3 % device survivorship [A13].
- Price: patient-specific cranial implants are estimated at $10,000-20,000 or more per case, from a market-report
  summary that is not verified [A14]. **Est. $10,000-25,000 per patient-specific talus or CMF reconstruction
  implant.** Volume is low and the price per part is high.

**What a new alloy or faster qualification would change.** Here every part is a new geometry, so qualification is the
product.
- *Faster qualification.* Makers clear a design envelope, then must show that each part falls inside it and was built
  to the validated process. A twin that checks each new geometry against the envelope (minimum wall, lattice, mass,
  build orientation) and certifies it from in-process data would cut per-part engineering and test time, which is the
  cost that dominates at these volumes.
- *New alloy.* Moving the talus spacer from CoCr to titanium with a TiN coating took a second HDE approval in 2021 [A13].
  A faster material-change route has a concrete precedent here.

**How it fits the lab.**
- *FT-1.* CMF plates (1-3 mm thick) and meshes (0.4-0.9 mm thick) are thin, curved and patient-specific, which is
  FT-1's T3 plate and 11 mm build height. The talus reconstruction prints at about 0.5x, or as full-size sections.
- *Alloy work.* Titanium for the CMF parts. CoCr for the talus is next to the lab's nickel-superalloy processing
  (carbide-forming, high-melting, similar LPBF behavior; est.).
- *Atomizer.* Small custom lots for per-patient alloys are not needed. The atomizer's role is powder-lot qualification
  data.

## Sources

| Id | Source |
|---|---|
| A1 | AHRQ HCUP, [Costs for spine fusions, 2018](https://hcup-us.ahrq.gov/reports/infographics/281_spinal-fusions.jsp) (455,500 stays, $14.1 billion; read 2026-12-17) |
| A2 | Trends in spinal implant utilization and pricing, J Craniovertebral Junction & Spine 2025, [doi:10.4103/jcvjs.jcvjs_115_24](https://doi.org/10.4103/jcvjs.jcvjs_115_24) (244 hospitals, 2022 shares; ASP trends; read 2026-12-17) |
| A3 | Sloan, Premkumar, Sheth, Projected volume of primary total joint arthroplasty in the U.S., 2014 to 2030, JBJS 2018, [doi:10.2106/JBJS.17.01617](https://doi.org/10.2106/JBJS.17.01617) (abstract read via Europe PMC) |
| A4 | FDA, [Humanitarian device exemption](https://www.fda.gov/medical-devices/premarket-submissions-selecting-and-preparing-correct-submission) (8,000-patient cap from the 21st Century Cures Act; profit limit above the annual distribution number) |
| A5 | Clinical and cost-effectiveness of lumbar interbody fusion using Tritanium posterolateral cage vs PEEK, Spine Surg Relat Res 2022, [doi:10.22603/ssrr.2021-0252](https://doi.org/10.22603/ssrr.2021-0252) (228 patients; read 2026-12-17) |
| A6 | FDA, [Technical considerations for additive manufactured medical devices](https://www.fda.gov/media/97633/download), guidance, 2017-12-05 |
| A7 | Heat treatments of Ti-24Nb-4Zr-8Sn by laser powder bed fusion, Materials 2022, [PMC9181302](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9181302/) (search summary; not read in full) |
| A8 | Additive Manufacturing Media, [NMPA certifies Farsoon 3D printed tantalum interspinal fusion cage](https://www.additivemanufacturing.media/news/nmpa-certifies-farsoon-3d-printed-tantalum-interspinal-fusion-cage) (company claim) |
| A9 | VoxelMatters, [Stryker 3D printed over 2 million Tritanium implants since 2013](https://www.voxelmatters.com/stryker-3d-printed-over-2-million-tritanium-implants-since-2013/), 2023-05-29: "over 1 million" cementless knees, citing Stryker's 2022 Comprehensive Report; the 2 million total is the article's own estimate (read 2026-12-17) |
| A10 | AJRR 2024 annual report summary, [PMC12192333](https://pmc.ncbi.nlm.nih.gov/articles/PMC12192333/) (cemented stems 5.1 % of elective primary hips in 2023; search-pass reading) |
| A11 | Voronoi, [What the same hip implant costs around the world](https://www.voronoiapp.com/healthcare/Charted-What-the-Same-Hip-Implant-Costs-Around-the-World-9211), citing Orthopedic Network News, 2023 average $4,443 (search-pass reading) |
| A12 | ASTM F3001-14(2021), [Ti-6Al-4V ELI by powder bed fusion](https://store.astm.org/standards/f3001) (0.13 wt % oxygen maximum as commonly cited; the standard itself was not read) |
| A13 | FDA, [restor3d Total Talus Replacement, H230003](https://www.fda.gov/medical-devices/recently-approved-devices/restor3d-total-talus-replacement-h230003); FDA HDE database [H200001](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfhde/hde.cfm?id=H200001); Paragon 28 [press release](https://www.businesswire.com/news/home/20211213005859/en), 2021-12-13 |
| A14 | Mordor Intelligence, [Craniomaxillofacial implants market](https://www.mordorintelligence.com/industry-reports/craniomaxillofacial-implants-market) (market-report summary, not verified) |
