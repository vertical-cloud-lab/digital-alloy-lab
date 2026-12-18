# Three candidate anchor parts: medical implants

Issue 579. These are the three parts proposed for the next wave (market, letter-of-intent and digital-twin campaign
work). Each one is a class of products that is already in the catalog, made by metal additive manufacturing in
volume, and reconstructed here. Numbers carry their source in brackets; numbers marked **(est.)** are our own
estimates, with the reasoning given. Prices for implants are rarely public, so the price lines are the weakest part
of each case and the first thing the market wave should firm up, from hospital purchasing data such as Orthopedic
Network News.

| | 1. Porous titanium interbody cage | 2. Porous acetabular shell | 3. Patient-specific implant |
|---|---|---|---|
| Reference products here | [Tritanium PL](stryker-tritanium-pl-cage/RECONSTRUCTION.md), [Tritanium C](stryker-tritanium-c-anterior-cervical-cage/RECONSTRUCTION.md), [4WEB ASTS](4web-anterior-spine-truss-system-asts/RECONSTRUCTION.md), 119 more cages in the catalog | [Trident II Tritanium](stryker-trident-ii-tritanium-acetabular-shell/RECONSTRUCTION.md), [Delta TT](limacorporate-delta-tt-acetabular-cup/RECONSTRUCTION.md), [Mpact 3D Metal](medacta-mpact-3d-metal-acetabular-shell/RECONSTRUCTION.md), 20 more shells and cups | [talus spacer (HDE)](additive-orthopaedics-patient-specific-talus-spacer/RECONSTRUCTION.md), [restor3d talus (HDE)](restor3d-total-talus-replacement/RECONSTRUCTION.md), [KLS Martin IPS mandible plates](kls-martin-ips-implants-mandibular-reconstruction/RECONSTRUCTION.md), [Meticuly meshes](meticuly-patient-specific-titanium-mesh-implants/RECONSTRUCTION.md) |
| Alloy | Ti-6Al-4V (ELI) | Ti-6Al-4V ELI | CoCr (talus), Ti-6Al-4V and CP Ti (CMF) |
| US volume | about 455,500 spinal fusion stays a year [A1]; metal in 65 % of interbody procedures [A2] | 635,000 primary hips a year by 2030 [A3] | at most 8,000 patients a year for each HDE indication [A4] |
| FT-1 | whole cage at full size (T3 or D40), plus its lattice coupon | the 35.7 mm polar cap (D40) and a 10 mm wall coupon, at full size | CMF plates and meshes whole on T3; an 11 mm talus slab on T3 |

## 1. Porous titanium interbody fusion cage (lumbar and cervical)

**What it is.** A spacer placed between two vertebrae after the disc is removed. It restores disc height and
lordosis and holds bone graft while the vertebrae fuse; pedicle screws or a plate usually carry most of the load.
Printed cages put a stochastic or regular titanium lattice (pores of roughly 300-700 um) at the endplates or through
the whole body, so bone grows into the implant rather than only around it. The catalog has 122 printed interbody and
corpectomy cage products from about 90 makers; 120 of them are cleared by FDA 510(k). The other two are printed vertebral bodies from China: AK Medical's, registered
with the NMPA, and a custom C2 body implanted at Peking University Third Hospital.

**Customers.** Spine device makers (Stryker, Globus Medical and NuVasive, Medtronic, J&J DePuy Synthes, Orthofix and
SeaSpine, Alphatec, 4WEB, Camber, Centinel, Nexxt and others in the catalog) and the contract manufacturers that print
for them. The end buyers are hospitals and ambulatory surgery centers, mostly through group purchasing organizations.

**Volume and price.**
- About 455,500 US hospital stays for spinal fusion in 2018, costing $14.1 billion in total [A1].
- In 2022, metal interbody devices (titanium and trabecular metal) were used in 65 % of interbody procedures in a
  244-hospital sample, PEEK in 21 % and allograft in 13 % [A2].
- With one or two cages a level and some multilevel cases, that is **roughly 250,000-450,000 metal cages a year in
  the US (est.)**. How many of them are printed is not published. The 122 printed products cataloged here, against few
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
  as Ti-24Nb-4Zr-8Sn has been printed by LPBF but is preclinical for AM: about 50 GPa as built and after solution
  treatment, 73-76 GPa after aging or furnace cooling, against 42-55 GPa reported for the alloy made by other routes
  [A7]. So the heat treatment, not only the alloy, sets the stiffness a printed cage would get. Tantalum is radiopaque and
  osteoconductive; one printed tantalum cage is reported cleared in China, none by FDA [A8]. Either would need a new
  510(k) with full material characterization, which is the case a qualification twin helps.

**How it fits the lab.**
- *FT-1.* Whole cages print at full size: 94 of the 122 cage reconstructions fit a bed whole. These include the
  28 x 9 x 9.9 mm Tritanium PL (T3 or D40) and the 17 x 14 x 5.9 mm Tritanium C. The other 28 have full-size slabs
  or halves in their `print/` folders.
- *FT-1 lattices.* The cage lattices solved to published numbers have 0.16-0.37 mm struts and 0.30-0.65 mm pores.
  That is at or below FT-1's estimated limits of 0.4 mm struts and 0.8 mm pores (see the chart in
  [`PRINT_FIRST.md`](PRINT_FIRST.md)). Five of them are on its lattice plate, the test that matters.
- *Atomizer.* Small batches of beta-titanium or Ti-Ta powder for alloy screening, if the atomizer can melt reactive
  titanium cleanly (to be confirmed).
- *Alloy work.* Directly titanium. Print the same lattice in AlSi10Mg first to set strut resolution and powder removal
  before titanium.

## 2. Porous acetabular shell (cementless hip cup)

**What it is.** The socket half of a total hip. It is pressed into the reamed acetabulum, held by bone ingrowth into
its porous outer layer (about 1-1.5 mm thick on a 3-4 mm dense wall) and optional screws, and carries the
polyethylene or ceramic liner. Printing makes the porous layer and the dense shell in one piece, in place of a
sintered-bead or plasma-sprayed coating. Printed shells have been cleared in the US since November 2010 (Exactech's
electron-beam-melted Novation Crown Cup with InteGrip, K102975; LimaCorporate's Delta TT followed in 2012, K112898).
The catalog has 23 printed shells and cups, plus five custom flanged cups for pelvic defects. The cementless tibial
baseplate is the same technology in the knee: Stryker reports more than 1 million printed Tritanium cementless knees
since 2013 [A9].

**Customers.** Large-joint makers (Stryker, Zimmer Biomet, J&J DePuy Synthes, Smith+Nephew, Enovis/LimaCorporate,
Medacta, Exactech, Link, Corin, Adler, Implantcast, Kyocera, MicroPort, Corentec, Permedica, AK Medical in the catalog) and their contract printers. The end buyers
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
- *FT-1.* A 48-58 mm shell does not fit (0.52-0.63x on D40), but two full-size pieces do.
  - The wall coupon is the porous layer on a dense disc, 10 mm across, at the cup's own thicknesses. For the
    Trident II that is the 1.12 mm Voronoi layer on a 3.8 mm dense disc.
  - The polar cap is the dome inside a 35.7 mm circle, 10.1-14.9 mm tall, with the apical hole. All 30 printed and
    custom cups and shells in the catalog have one.
  - Only Lima's Trabecular Titanium (0.44 mm struts, 0.84 mm pores) clears both of FT-1's estimated limits. The
    Trident II's 0.36 mm pores are below the pore limit, so its coupon is a hard test.
- *Atomizer.* ELI-grade titanium powder with controlled oxygen, to map how reuse and oxygen pick-up move the
  porous-layer properties.
- *Alloy work.* Titanium; the dense-wall fatigue question is the same as in the lab's structural titanium work.

## 3. Patient-specific implant (talus replacement, CMF plates and meshes)

**What it is.** An implant designed from the patient's CT and printed once. The catalog has two classes:
- Total talus replacements for collapsed or necrotic tali: the Patient Specific Talus Spacer (FDA HDE H200001, 2021)
  and the restor3d Total Talus Replacement (HDE H230003, 2023). Both are printed in cobalt-chromium; Paragon 28 later
  added a titanium version with a TiN coating.
- Cranio-maxillofacial plates and meshes: KLS Martin IPS mandible reconstruction plates (K163579), Materialise
  TRUMATCH CMF titanium implants (K173039), Meticuly meshes (K232889), Stryker Facial iD plates (K182305) and others,
  cleared as patient-matched devices within a stated design envelope. Printed cranial plates are cleared the same way:
  CG Bio's EASYMADE-TI (K252251), Cusmedi's PRIMARY (K254222), and the US Army's 3D MAC plates (K253116), whose 510(k)
  is held by the Army's own 3D Medical Applications Center.

**Customers.** CMF and foot-and-ankle device makers and the startups that print per patient (KLS Martin, Materialise,
Meticuly, restor3d, Paragon 28, Stryker, CG Bio and Cusmedi in the catalog). The buyers are hospitals, case by case.

**Volume and price.**
- An HDE device treats a condition affecting no more than 8,000 people in the US a year [A4]. Above an annual
  distribution number the sponsor may not profit [A4].
- The talus devices are small programs: about 50 patients in each post-approval study [A13]. The restor3d summary
  reports 96.3 % device survivorship [A13].
- Price: no public source gives a device price. In a single-center Canadian study (costs standardized to 2014-15), a
  cranioplasty with a custom patient-specific titanium implant cost CAD$31,956 +- 31,206 in total, against CAD$18,335
  +- 10,265 with titanium mesh shaped by hand in the operating room [A14]. The difference, about CAD$13,600 (about
  US$10,000 at 2015 exchange rates), is an upper bound on what the custom implant added, with a wide spread.
  **Est. $10,000-25,000 per patient-specific talus or CMF reconstruction implant.** Volume is low and the price per
  part is high.

**What a new alloy or faster qualification would change.** Here every part is a new geometry, so qualification is the
product.
- *Faster qualification.* Makers clear a design envelope, then must show that each part falls inside it and was built
  to the validated process. A twin that checks each new geometry against the envelope (minimum wall, lattice, mass,
  build orientation) and certifies it from in-process data would cut per-part engineering and test time, which is the
  cost that dominates at these volumes.
- *New alloy.* Moving the talus spacer from CoCr to titanium with a TiN coating took a second HDE approval in 2021 [A13].
  A faster material-change route has a concrete precedent here.

**How it fits the lab.**
- *FT-1.* CMF plates (1-3 mm thick) and meshes (0.4-0.9 mm thick) are thin, curved and patient-specific, which
  suits FT-1's T3 plate and 11 mm build height.
  - Whole on T3 at full size: the KLS Martin plate (89.6 x 29.9 x 2.5 mm), the Meticuly mesh (50 x 40 x 5.4 mm) and
    the TRUMATCH plate.
  - The talus does not fit whole (0.52x), so it prints as an 11 mm slab of its lower body (54 x 37.5 mm), also on T3.
  - The total-mandible and chest-wall cases print as full-size slabs of their middles.
- *Alloy work.* Titanium for the CMF parts. CoCr for the talus is next to the lab's nickel-superalloy processing
  (carbide-forming, high-melting, similar LPBF behavior; est.). FT-1's second powder, 316L, is an implant steel in its
  wrought form (ASTM F138), used for temporary devices such as trauma plates. So 316L CMF-style plates are the
  closest of FT-1's two powders to a real implant material, though no printed 316L implant is in the catalog.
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
| A7 | Heat treatments of Ti-24Nb-4Zr-8Sn by laser powder bed fusion, Materials 2022, [PMC9181302](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9181302/) (abstract, introduction and Table 3 read 2026-12-18: Young's moduli about 50 GPa as built and about 75 GPa after aging; 42-55 GPa for the alloy in the literature it cites) |
| A8 | Additive Manufacturing Media, [NMPA certifies Farsoon 3D printed tantalum interspinal fusion cage](https://www.additivemanufacturing.media/news/nmpa-certifies-farsoon-3d-printed-tantalum-interspinal-fusion-cage) (company claim) |
| A9 | VoxelMatters, [Stryker 3D printed over 2 million Tritanium implants since 2013](https://www.voxelmatters.com/stryker-3d-printed-over-2-million-tritanium-implants-since-2013/), 2023-05-29: "over 1 million" cementless knees, citing Stryker's 2022 Comprehensive Report; the 2 million total is the article's own estimate (read 2026-12-17) |
| A10 | AJRR 2024 annual report summary, [PMC12192333](https://pmc.ncbi.nlm.nih.gov/articles/PMC12192333/) (read 2026-12-18: "Utilization rates of cemented femoral stem fixation in elective primary THA increased in 2023 to 5.1%") |
| A11 | Voronoi, [What the same hip implant costs around the world](https://www.voronoiapp.com/healthcare/Charted-What-the-Same-Hip-Implant-Costs-Around-the-World-9211), 2026-10-14 (read 2026-12-18: US hospitals paid an average of $4,443 in 2023 for a standard cup, liner, head and stem, as reported by a self-selected group of hospitals to Orthopedic Network News) |
| A12 | ASTM F3001-14(2021), [Ti-6Al-4V ELI by powder bed fusion](https://store.astm.org/standards/f3001). The standard itself was not read; the 0.13 wt % oxygen maximum is as stated by Derimow et al., Sintered powder oxidation variation as a function of build height for titanium alloy produced by electron beam powder-bed fusion, Additive Manufacturing Letters 2021 (NIST), [doi:10.1016/j.addlet.2021.100023](https://doi.org/10.1016/j.addlet.2021.100023): "the maximum allowable oxygen is only 0.13 wt.% in material specifications (ASTM F3001-14)" |
| A13 | FDA, [restor3d Total Talus Replacement, H230003](https://www.fda.gov/medical-devices/recently-approved-devices/restor3d-total-talus-replacement-h230003); FDA HDE database [H200001](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfhde/hde.cfm?id=H200001); Paragon 28 [press release](https://www.businesswire.com/news/home/20211213005859/en), 2021-12-13 |
| A14 | Comparative cost-effectiveness of cranioplasty implants, Plastic Surgery 2020 (online 2019), [doi:10.1177/2292550319880922](https://doi.org/10.1177/2292550319880922) (abstract read through Europe PMC, 2026-12-18; 119 cranioplasties at one Canadian center, total hospital costs standardized to 2014-15). It replaces a market-report summary whose page could not be read from the runner |
