# The largest LPBF parts ever made

Answer for [issue #442](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/442) (2026-12-14). It feeds
[issue #441](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/441)'s question "is LPBF too slow for large
parts?". Every number below has a source link, is computed from `parts.csv` (marked "computed"), or is marked "estimate".

## Short answer

- **By size:** the largest one-piece LPBF part found is a **2.8 m 316L casing that Eplus3D printed "in a single build"
  on its EP-M3050** (100 lasers, 3050 x 3050 x 1200 mm bed), shown in March 2026
  ([ManufacturingTomorrow, 2026-04-20](https://www.manufacturingtomorrow.com/news/2026/04/20/eplus3d-breaks-the-3-meter-barrier-with-up-to-256-lasers-ep-m3050-redefines-large-format-metal-additive-manufacturing/27421/);
  [TCT, 2026-03-18](https://www.tctmagazine.com/eplus3d-teases-new-metal-additive-manufacturing-system-with-256-lasers/)).
  Next come Eplus3D's 1,940 mm diameter aerospace expansion section (EP-M2050, 36 lasers, 2024) and BLT's 1,350 mm
  titanium compressor case with 2 mm walls (BLT-S1500, 26 lasers, 2023). All three are makers' show parts. None has
  a published customer, mass or build time.
- **By height:** the **1.5 m tall hypersonic precooler** that Farsoon printed for LEAP 71 on an FS811M-U-8 (2025;
  [TCT, 2025-11-12](https://tctmagazine.com/additive-manufacturing-3d-printing-news/leap-71-farsoon-unveil-1-5-metre-hypersonic-precooler-concept/)).
  Next come LEAP 71's 1.3 m thruster (Eplus3D, 2024), AMCM's 1.2 m copper combustion chamber (photo caption only,
  if the 1,200 mm is its height) and Eplus3D's 1.1 m IN718 rocket compartment (2022).
- **By mass:** the **174 kg Inconel shrouded impeller** that SLM Solutions built for Sintavia on an NXG XII 600 "in
  under a week" (2022; [SLM Solutions, 2022-03-02](https://nikon-slm-solutions.com/newsroom/sintavia-places-an-industry-advancing-order-of-two-nxg-xii-600s-from-slm-solutions/)).
  Additive Industries' "180 kg" series part
  ([3DPrint.com, 2019-08-29](https://3dprint.com/252632/aerospace-company-purchases-6-more-metalfab1-from-additive-industries/))
  may be a full build plate rather than one part. Hochschule Mittweida's LPBF-XXL research machine has melted 450 kg in one 190 h
  build ([LHM slides, 2026-11-27](https://www.laser.hs-mittweida.de/fileadmin/LHM/Dokumente/englisch/LPBF-XXL_at_LHM.pdf)),
  but it uses one 8 kW laser and 0.5-2 mm layers, which is a different regime from conventional LPBF.
- **By build time:** at least 480 h (estimate from "twenty-some days") for a nozzle extension close to 1 m, printed
  by Falcontech in China (2026;
  [Securities Times, 2026-07-10](https://www.stcn.com/article/detail/4010216.html)). Next: 400 h for a 4.2 kg BLT
  aluminum bracket ([BLT](https://www.xa-blt.com/en/aerospace/)), and 354 h without a stop for LEAP 71's 43.5 kg
  thruster
  ([3D Printing Industry, 2024-11-19](https://3dprintingindustry.com/news/worlds-largest-single-piece-3d-printed-rocket-thruster-by-leap-71-and-eplus3d-at-formnext-2024-234491/)).
  Then 336 h for NASA's GRCop-84 chamber ([NTRS, 2017](https://ntrs.nasa.gov/citations/20170008950)) and 289 h
  for the 1 m HBD and LEAP 71 aerospike
  ([VoxelMatters, 2026-03-12](https://www.voxelmatters.com/leap-71-and-hbd-show-off-giant-3d-printed-aerospike-rocket-engine-with-200-kn-of-thrust/)).
- **Record claims:** there are many, and **none has been independently measured or certified as a record**. Every size above is the maker's or
  the customer's own statement, sometimes backed by trade-show photos. The only large part in peer-reviewed
  literature is the IN718 turbine center frame that GE printed on its ATLAS machine for the EU MOnACO project, and the
  paper says only that it is "nearly one meter in diameter"
  ([AIAA SciTech 2024](https://doi.org/10.2514/6.2024-1994)).
- **Joined parts go further:** Saab and Divergent's 4.5 m fuselage is 26 LPBF parts joined and bonded by robots
  ([Aerospace Testing International, 2025-12-15](https://www.aerospacetestinginternational.com/news/saab-and-divergent-3d-print-large-fuselage.html)).
  AVIC reports a 3D-printed load-bearing fuselage component longer than 5 m. It describes "segmented component
  printing and additive fusion joining" for large parts, but names neither the process nor the alloy
  ([Global Times, 2026-11-14](https://www.globaltimes.cn/page/202611/1374287.shtml)).

## Top 10 by largest dimension (one-piece LPBF)

| # | Part | Maker, machine (lasers) | Material | Year | Size, mm | Mass, build time | Verified? | Source |
|---|---|---|---|---|---|---|---|---|
| 1 | Casing (show part) | Eplus3D, EP-M3050 (100) | 316L | 2026 | 2,800 (axis not stated) | not published | maker, show photos | [MT](https://www.manufacturingtomorrow.com/news/2026/04/20/eplus3d-breaks-the-3-meter-barrier-with-up-to-256-lasers-ep-m3050-redefines-large-format-metal-additive-manufacturing/27421/), [TCT](https://www.tctmagazine.com/eplus3d-teases-new-metal-additive-manufacturing-system-with-256-lasers/) |
| 2 | Aerospace expansion section (show part) | Eplus3D, EP-M2050 (36) | not stated | 2024 | Ø1,940 x 240 | not published | maker | [Shifair](https://www.shifair.com/informationDetails/255331.html), [3DPrint](https://3dprint.com/309405/laser-wars-eplus3d-unveils-metal-3d-printer-with-up-to-64-lasers/) |
| 3 | Hypersonic precooler for LEAP 71 | Farsoon, FS811M-U-8 (8, from the model name) | not stated | 2025 | 1,500 tall | not published | maker and customer | [TCT](https://tctmagazine.com/additive-manufacturing-3d-printing-news/leap-71-farsoon-unveil-1-5-metre-hypersonic-precooler-concept/) |
| 4 | Intermediate compressor case, 2 mm wall | BLT, BLT-S1500 (26) | titanium alloy | 2023 | Ø1,350 x 205 | not published | maker | [TCT](https://www.tctmagazine.com/blt-goes-big-additive-manufacturing-at-tct-asia-2023/) |
| 5 | 200 kN rocket thruster for LEAP 71 | Eplus3D, EP-M650-1600 (6 x 500 W), 60 µm layers | AlSi10Mg | 2024 | 1,300 tall | 43.5 kg, 354 h, no post-processing | maker and customer | [3DPI](https://3dprintingindustry.com/news/worlds-largest-single-piece-3d-printed-rocket-thruster-by-leap-71-and-eplus3d-at-formnext-2024-234491/), [TCT](https://www.tctmagazine.com/leap-71-presents-two-large-scale-single-piece-rocket-engines-computational-engineering/) |
| 5= | Array panel | BLT, BLT-S1000 (8 to 12) | aluminum alloy | not stated | 1,125 x 1,300 x 20 | 3.5 kg, 50 h | maker | [BLT](https://www.xa-blt.com/en/product/blt-s1000/?category=8) |
| 7 | Copper combustion chamber | AMCM, M 8K (8) | copper alloy | not stated | 1,200 | not published | photo caption only | [AMCM](https://amcm.com/) |
| 8 | Rocket compartment (show part) | Eplus3D, EP-M1250 (9) | IN718 | 2022 | 630 x 630 x 1,100 | not published | maker | [TCT](https://www.tctmagazine.com/eplus-3d-launches-nine-laser-metal-3d-printer/) |
| 9 | Nozzle expansion section (show part) | Eplus3D, EP-M1250 (9) | stainless steel | 2022 | Ø1,050 x 160 | about 160 h | maker | [3DPI](https://3dprintingindustry.com/news/new-nine-laser-eplus3d-ep-m1250-3d-printer-to-debut-at-formnext-2022-216512/) |
| 10 | Rocket stabilizer fin | Farsoon, FS812M-U (up to 10) | TA15 titanium | 2026 | 750 x 195 x 1,035 | not published | maker | [Farsoon](https://www.farsoon-gl.com/products/fs811m/) |

Pages without a date were read on 2026-12-14. Just below the top 10, at about 1 m, are five more parts:

- GE's ATLAS turbine center frame: IN718, 60 µm layers, with stress relief and HIP proven on a 90° section. It is the
  only one in a peer-reviewed paper.
- HBD and LEAP 71's XRA-2E5 aerospike: IN718, on an HBD 800 with 10 lasers, 289 h.
- Falcontech's nozzle extension: at least 480 h (estimate).
- AMCM's 1 m aluminum part, from a photo caption.
- Agnikul's Inconel engine, about 1 m long, a maker claim.

`parts.csv` ranks 38 one-piece parts. For each one it gives the lasers, layer thickness, post-processing, whether the
part is one piece or joined, and the source and its date, where these were published.

## Record claims and whether they hold

None of these claims has been measured or certified by an independent party. The last column says what backs
each one. Sources are in `parts.csv` (`record_claim`, `verification`).

| Claim | Who, year | What backs it |
|---|---|---|
| "world's largest single piece 3D printed rocket thruster" (1.3 m) | LEAP 71 and Eplus3D, 2024 | maker and customer; the part was shown at Formnext |
| "one of the tallest metal powder bed fusion parts ever" (1.5 m precooler) | LEAP 71 and Farsoon, 2025 | maker and customer |
| "the largest 3D printed aerospike engine built to date" (1 m) | LEAP 71 and HBD, 2026 | maker and customer; it overtakes AMCM and Hyperganic's 800 mm "world's largest" aerospike (2022) |
| "the largest 3D printed chamber of its kind" (Launcher, 2019); "the largest copper-alloy combustion chamber" (AMCM, 2020) (850 mm) | Launcher and AMCM | maker and customer; since overtaken by larger chambers |
| "the world's largest single-piece Inconel 3D printed rocket engine" (about 1 m) | Agnikul, 2025 | maker only |
| "the first-ever metal 3D-printed TCF casing", "one of the largest-ever metal 3D-printed aerospace parts" | GE, 2022 | a peer-reviewed paper (AIAA 2024), which gives the size only as "nearly one meter" |
| "one of the most challenging builds ever created using the LPBF process" (174 kg) | SLM Solutions for Sintavia, 2022 | maker and customer; no dimensions published |
| "likely the largest, most complex powder bed fusion part ever produced in series production" (180 kg) | Additive Industries, 2019 | maker only; the 180 kg may be a whole build plate |
| "the largest single-piece, non-welded powder bed laser components in the world" | Mears Machine, 2025 | no part or size named; the release's "1mm ... to 2m ... in diameter" is the company's general manufacturing range, not a part |
| "the largest complex part of titanium alloy formed by selective laser melting" (more than 21 kg) | Kunming University of Science and Technology, 2021 | the university's own claim; not a world record, since Safran's 805 mm titanium fitting (April 2021) is larger |
| "amongst the largest ever laser powder bed fusion structures to undergo powered flight" (4.5 m) | Divergent and Saab, 2025 | maker and customer; joined from 26 parts |

## Maker by maker

The issue named these makers. The largest part each has shown, with sources in `parts.csv` unless linked here:

- **Nikon SLM, NXG XII 600 (600 x 600 x 600 mm) and 600E (600 x 600 x 1500 mm), 12 lasers:**
  - the 174 kg impeller for Sintavia, built in under a week (2022);
  - Porsche's 590 mm e-drive housing, in 21 h (2021);
  - LEAP 71's 600 mm injector head, in 96 h or less on the 600E (2025).

  ArianeGroup plans PBF parts "over 1m³" with Nikon SLM, and none has been shown yet
  ([3D Printing Industry, 2025-06-24](https://3dprintingindustry.com/news/arianegroup-to-build-large-propulsion-system-parts-with-metal-am-241130/)).
- **Colibrium (Concept Laser):** the X Line 2000R (800 x 400 x 500 mm, 2 lasers) makes Thales Alenia Space's 466 mm
  satellite brackets in series (2019). No large M Line part was found.
- **BLT:** the 1,350 mm titanium case (BLT-S1500, 2023), the 1.3 m array panel (BLT-S1000), and an 800 mm, 27 kg
  engine part built in 175 h (BLT-S800).
- **Farsoon:** the 1.5 m precooler (FS811M-U-8, 2025), the 1,035 mm TA15 fin (FS812M-U) and Deep Blue Aerospace's
  780 mm combustion chamber, built in 96.5 h (2024).
- **Eplus3D:** the 2.8 m casing (EP-M3050, 2026), the 1,940 mm section (EP-M2050, 2024) and LEAP 71's 1.3 m thruster
  (EP-M650-1600, 2024).
- **Velo3D, Sapphire XC 1MZ (600 mm diameter x 1000 mm, 8 x 1 kW,
  [3D Printing Industry, 2022-06-17](https://3dprintingindustry.com/news/velo3d-launches-sapphire-xc-1mz-largest-3d-printer-yet-technical-specifications-and-pricing-210973/)):**
  no named XC 1MZ part was found. Velo3D and Lockheed Martin's 751 mm IN718 ramjet was printed in one support-free
  piece on a Sapphire 1MZ in eight days
  ([3DPrint.com, 2023-09-07](https://3dprint.com/303146/3d-printed-ramjet-created-by-lockheed-martin-and-velo3d/);
  [LIFT case study, 2024](https://lift.technology/wp-content/uploads/2025/08/Ramjet-Case-Study-Advancing-Supersonic-Technologies-The-Velo3D-and-Lockheed-Martin-Collaboration.pdf)).
  Mears Machine runs four Sapphire XC printers. It claims "the largest single-piece, non-welded powder bed laser
  components in the world" but names no part or size (2025).
- **AddUp:** the FormUp 350 Evolution is 350 x 350 x 1000 mm with up to 4 x 500 W, and the FormUp 750 is "coming
  soon" ([AddUp](https://addupsolutions.com/machines/pbf/formup-350-evolution/)). No part with a size was found.
- **Adira:** a tiled laser melting concept for large parts
  ([TCT, 2016-11-30](https://www.tctmagazine.com/adira-combines-both-laser-based-additive-manufacturing-techn/)).
  No part with a size was found.
- **GE, Project ATLAS:** the 1 m IN718 turbine center frame (MOnACO, 2022). Its design consolidates over 150 parts
  into one, and it is about 30 % lighter
  ([GE Aerospace, 2022-12-13](https://www.geaerospace.com/news/articles/manufacturing-product/turn-larger-lighter-additive-parts)).
  GE also printed a combustor liner sized for the LEAP on the ATLAS beta (2017), but published no data for it.
- **AMCM**, not on the issue's list, also belongs here: the 1.2 m copper chamber (M 8K) and a 1 m aluminum part
  (M 4K). It also made Launcher's E-2 copper-alloy chamber, 850 mm (or "one metre") tall, which took about ten days
  on one 1 kW laser and was then heat-treated and HIPed
  ([Metal AM, 2020-12-15](https://www.metal-am.com/articles/metal-additive-manufacturing-and-the-new-space-race-the-inside-track-with-launcher-and-amcm/)).

## How build time scales

![Build time against melted volume](build-time-vs-volume.png)

- **The fit:** 19 LPBF builds have a stated build time and a stated volume, or a volume from mass and density. Over
  them, **build time ≈ 1.13 h x V^0.60**, where V is the melted volume per build in cm³ (computed; `fit.json`).
  R² = 0.69, the 95 % interval on the exponent is 0.39-0.80, and points scatter about 2x around the line. Time grows
  more slowly than volume, so the average rate rises with size: about 6 cm³/h at 100 cm³ and about 36 cm³/h at
  10,000 cm³ (computed). That mostly reflects big parts going onto big multi-laser machines. It is not a law of the
  process.
- **Builds over 1 L ran at a median of 26 cm³/h** (range 4-126, n = 7, computed). The three heaviest:
  - BLT's 27 kg engine part: 19 cm³/h, or 0.15 kg/h.
  - LEAP 71's thruster: 46 cm³/h, or 7.7 per laser and 0.12 kg/h.
  - The Sintavia impeller: at least 126 cm³/h, or 10.5 per laser and 1.0 kg/h.

  These volumes come from mass and density, so they are estimates.
- **Per laser, real builds ran at a median of 5.6 cm³/h** (range 1.4-10.7, n = 10, computed). Makers quote
  25-100 cm³/h per laser as an "up to" figure:
  - Renishaw RenAM 500Q: 150 cm³/h on 4 lasers ([data sheet](https://www.renishaw.com/media/pdf/en/af0f3a26f6cf407daa6865947339ab93.pdf)).
  - NXG XII 600: 1,000 cm³/h on 12 ([SLM Solutions, 2022](https://nikon-slm-solutions.com/newsroom/sintavia-places-an-industry-advancing-order-of-two-nxg-xii-600s-from-slm-solutions/)).
  - Velo3D Sapphire XC: 800 cm³/h on 8 ([Velo3D](https://www.velo3d.com/sapphire-xc)).
  - BLT-S1500: 900 cm³/h on 26 ([BLT deck, © 2023](https://cdn.goengineer.com/blt-presentation-1c.pdf)).

  Colibrium's own X Line 2000R data sheets give 29-68 % of the theoretical rate once recoating is counted
  ([IN718, 2024-11-14](https://www.colibriumadditive.com/sites/default/files/Xline_Ni718_1kW_CMDS_20241114_RevD.pdf);
  [AlSi10Mg, 2024-11-12](https://colibriumadditive.com/sites/default/files/Xline_AlSi10MG_1kW_CMDS_20241112_RevA.pdf)).
- **Adding lasers gives less than a proportional gain.** Four lasers built the same 262 cm³ IN625 plate 2.74 times
  faster than one did (19 h against 52 h), not 4 times, because recoating time does not shrink
  ([Wong et al. 2019](https://doi.org/10.1007/s00170-019-04417-3)).
- **Recoating sets a floor that grows with height.** It takes about 9 s per layer on a 250 mm Renishaw bed
  (TEMPUS removes "up to nine seconds of build time from every layer";
  [Renishaw brochure](https://www.renishaw.com/media/pdf/en/96341de974c64706b0b6700b7c138e0a.pdf))
  and 12 s on a Prima Print Sharp 250 ([PoliTo thesis, 2025](https://webthesis.biblio.polito.it/35024/1/tesi.pdf)).
  At about 10 s per layer on a 1.5 m bed (estimate, at the usual 150 mm/s;
  [Chalmers, 2022](https://research.chalmers.se/publication/534021/file/534021_Fulltext.pdf)), a 1.5 m tall build
  has 25,000 layers at 60 µm. That is about 70 h of recoating alone, or 140 h at 30 µm (estimate). For LEAP 71's
  thruster it would be about 17 % of the 354 h (estimate).
- **A usable model:** T = V / BR + (H / t) x T_recoat, as in the PoliTo thesis and
  [Rickenbacher et al. 2013](https://doi.org/10.1108/13552541311312201). Here V is part volume, BR the build rate,
  H the build height, t the layer thickness and T_recoat the recoat time per layer.

## What limits size today

1. **The machine envelope, now easing.** In 2024 the MOnACO paper still called machines for parts "above 500 mm in one
   dimension" scarce ([AIAA, 2024](https://doi.org/10.2514/6.2024-1994)). Since 2023, Chinese makers have built
   1.5-3 m beds: the BLT-S1500 is 1500 x 1500 x 1200 mm, the EP-M2050 2058 x 2058 x 1100 and the EP-M3050
   3050 x 3050 x 1200 (sources in `parts.csv`). GE's T901 front frame is printed in two pieces because it is taller
   than the qualified printer's Z travel
   ([US Army, 2021-07-16](https://www.army.mil/article/248519/additive_manufacturing_and_the_u_s_armys_improved_turbine_engine)).
2. **Residual stress, cracking and distortion.** Fraunhofer ILT found that H11, H13 and M300 tool steels crack and
   distort above about 20,000 cm³. It switched to L-40 on a 200 °C plate
   ([ILT, 2025-09-10](https://www.ilt.fraunhofer.de/en/press/press-releases/2025/9-10-am-die-casting-tool.html)).
   Residual stresses in SLM are "very large" and grow with part height
   ([Mercelis and Kruth, 2006](https://doi.org/10.1108/13552540610707013)). Large flight-type parts are
   stress-relieved and often HIPed: GE's frame and Launcher's chamber were, while LEAP 71's demonstration thruster got
   no post-processing. So furnace and HIP-vessel size cap part size too. Those sizes were not checked here.
3. **Build time, and the risk of losing a multi-week build.** Meter-scale parts take 10-20 days and 17,000-25,000
   layers at 60 µm (estimate). LEAP 71, Eplus3D and HBD all stress that their builds ran uninterrupted. AMCM: the "worst
   case would be a job interruption right before the end of the build, after several days of manufacturing", and "a
   job interruption due to powder short feed would ruin the entire build job"
   ([Metal AM, 2020](https://www.metal-am.com/articles/metal-additive-manufacturing-and-the-new-space-race-the-inside-track-with-launcher-and-amcm/)).
   NIST notes that
   "builds of 200 h to 300 h are frequent in industry and builds lasting longer than 400 hours are not uncommon",
   and it needed two filter changes in about 270 h of use on a single-laser EOS M270
   ([NIST TN 1801, 2013](https://nvlpubs.nist.gov/nistpubs/TechnicalNotes/NIST.TN.1801.pdf)).
4. **Gas flow and spatter over a big bed.** Fraunhofer: "the challenge is to realize a homogeneous shielding gas flow
   over the entire powder bed"
   ([futureAM, 2020-11-11](https://www.futuream.fraunhofer.de/en/news_and_media/video-lpbf-scalable-machine-concept.html)).
   AMCM says that builds of a meter and more struggle "particularly in maintaining consistent gas flow and part
   quality"
   ([AMCM, 2026-03-09](https://amcm.com/news/2026-03-09-amcm-m-8k-enables-ultra-large-lpbf-with-eight-lasers-airsword-technology-and-dynamic-scan-fields)).
   The AMRC found that multi-laser builds make more spatter, and that weaker gas flow caused lack of fusion and
   shorter fatigue life ([Metals, 2025](https://eprints.whiterose.ac.uk/id/eprint/230301/1/metals-15-00807.pdf)).
5. **Powder.** AMCM's M 8K "moves up to four tons of powder along the Z-axis" (AMCM, 2026-03-09). At 55 % packing, a
   1.5 x 1.5 x 1.2 m bed holds about 6.6 t of Ti-6Al-4V, 12 t of IN718 or 4 t of AlSi10Mg (estimate). Penn State's
   cost model puts the powder for one 172 mm tall build on a 250 mm EOS M280 at 61 kg of Ti-6Al-4V
   ([Barclift et al., 2016](https://utw10945.utweb.utexas.edu/sites/default/files/2016/162-Barclift.pdf)).
6. **Inert gas.** BLT quotes 10-15 L/min of argon for its 1-1.5 m machines, against 0-2 L/min for small ones
   ([BLT deck, © 2023](https://cdn.goengineer.com/blt-presentation-1c.pdf)). Colibrium's X Line uses 17-34 L/min
   ([brochure](https://www.colibriumadditive.com/sites/default/files/41222_DMLM_X%20Line_Bro_A4_EN_v1.pdf)).
   At 15 L/min, a 354 h build uses about 320 m³ of argon (estimate). That is a running cost rather than a hard limit.

My judgment of how these rank: the envelope and the gas flow decide whether a part fits and builds well. Stress and
cracking decide which alloys work at size. Time, powder and gas decide the cost.

## Compared with DED and wire-arc parts

| Part | Process | Size | Mass | Time | Average rate | Source |
|---|---|---|---|---|---|---|
| MX3D bridge, Amsterdam | WAAM, two printed parts | 12.2 m | 4,500 kg of stainless steel | about 6 months, calendar time | not computed | [Dezeen, 2021](https://www.dezeen.com/2021/07/19/mx3d-3d-printed-bridge-stainless-steel-amsterdam/), [Univ. Twente, 2021](https://www.utwente.nl/en/about-us/news-events-ceremonies/news/2021/7/1125464/world-premiere-queen-maxima-opens-first-3d-printed-steel-bridge) |
| Aluminum spar, Cranfield | WAAM | 6 m | 300 kg | not stated | | [TCT, 2016](https://www.tctmagazine.com/cranfield-university-believe-they-have-3d-printed-the-bigges/) |
| Soo Locks arrestor arm, Lincoln Electric | WAAM, 2 sections welded | 12 ft (3.7 m) | about 2,700 kg (6,000 lb) | fabricated in 12 weeks | | [ORNL, 2026](https://www.ornl.gov/news/metal-manufacturing-innovation-inside-mdf-and-lincoln-electrics-partnership), [3DPrint.com, 2026](https://3dprint.com/324351/when-castings-take-18-months-how-3d-printing-helped-fix-the-soo-locks/) |
| C919 wing spar flange, NPU | laser DED | 3.07 m | 196 kg | 5 days | 1.6 kg/h (computed) | [Huanqiu, 2019](https://m.huanqiu.com/article/9CaKrnKhf7P), [3DPI, 2013](https://3dprintingindustry.com/news/going-large-on-3d-printed-aerospace-parts-4791/) |
| RS-25 full-scale nozzle liner, NASA RAMPT (DM3D) | laser DED | 2.82 m tall, Ø2.41 m | not stated | not stated | | [NASA AMUG slides, 2023](https://ntrs.nasa.gov/api/citations/20230003675/downloads/AMUG%20-%20Rocket%20Engine%20Successes%20and%20Failures_March%202023.pdf) |
| Excavator arm, ORNL | WAAM | over 7 ft (2.1 m) | 181 kg (400 lb) | 5 days | 1.5 kg/h (computed) | [OSTI, 2017](https://www.osti.gov/servlets/purl/1412050) |
| 65 %-scale RS-25 nozzle with channels | laser DED | Ø1.52 x 1.78 m | not stated | 90 days of deposition | under 16 cm³/h for the channel walls | [NASA AMUG slides, 2023](https://ntrs.nasa.gov/api/citations/20230003675/downloads/AMUG%20-%20Rocket%20Engine%20Successes%20and%20Failures_March%202023.pdf), [NTRS, 2021](https://ntrs.nasa.gov/api/citations/20210018424/downloads/AIAA_Process-Dev-Hotfire_NASA%20HR-1_2021.pdf) |
| Panama chock, AML3D | WAAM | not stated | 1,450 kg | 280 h | 5.2 kg/h (computed) | [InDaily, 2021](https://www.indailysa.com.au/news/business/2021/09/16/worlds-largest-3d-printed-deck-fitting-declared-shipshape) |

`comparators.csv` has 16 rows. They include RAMLAB's 1,350 mm, 400 kg WAAMpeller prototype, Lockheed Martin's
1.16 m electron-beam titanium tank domes and Naval Group's 300 kg hollow blade, printed in under 100 h. They also
include Naval Group's 2.5 m propeller of five 200 kg blades and Titomic's 130 kg cold-spray barrel segment, sprayed
in about 34 h.

- **Rate by mass:** large LPBF builds ran at 0.12-1.0 kg/h. The LPBF-XXL ran at 2.4-5.2 kg/h. Large WAAM and laser
  DED parts ran at 1.5-5.2 kg/h, averaged over the whole build (all computed from the table and `parts.csv`). So
  DED and WAAM build big solid parts about 1.5-40 times faster by mass. They have no powder bed, so they already reach
  3-12 m and several tonnes.
- **The catch is resolution.** LPBF parts carry 2 mm walls, lattices and internal channels. DED and WAAM parts are
  near-net at the millimeter scale and need machining. For thin-walled nozzles with cooling channels, laser DED was
  not faster: NASA's 40 in nozzle took 30 days to fabricate
  ([NASA, 2020](https://www.nasa.gov/centers/marshall/news/releases/2020/future-rocket-engines-may-include-large-scale-3d-printing.html)),
  and its 65 % RS-25 nozzle took 90 days of deposition (NASA AMUG slides, 2023).

## What this means for issue 441 ("is LPBF too slow for large parts?")

- A one-piece part about a meter across with 10-20 L of solid metal takes 1-3 weeks on today's best LPBF machines.
  LEAP 71's 16 L thruster took 354 h on 6 lasers, and the fit gives 280-420 h for 10-20 L (computed).
- More lasers help less than the nameplate suggests. Real builds deliver about 5-10 cm³/h per laser (median 5.6)
  against "up to" figures of 25-100. Recoating adds 3-6 days at 1.5 m of height (estimate).
- **So LPBF is not too slow for meter-scale parts of tens of kilograms that need thin walls or channels.** Those
  builds already finish in 1-3 weeks. **It is too slow, and needs too much powder, for solid parts of hundreds of
  kilograms.** There WAAM and DED are 1.5-40 times faster by mass. LPBF-XXL's thick layers close the gap by giving up
  resolution.

## Method and caveats

- **Sources:**
  - Web sweeps on 2026-12-14 of makers', customers' and agencies' pages and the trade press.
  - The [aerospace-am-reference-parts](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts) catalog.
  - Three Edison tasks in `edison/`: the literature on records, on scaling and limits, and a precedent search for a
    1.5 m part.

  Each row in `parts.csv` and `comparators.csv` gives a source link and date. Derived values are explained in the
  `estimates` column.
- **Second check:** these were re-read on their pages on 2026-12-14:
  - the top-10 rows;
  - the Sintavia, GE, Falcontech and LPBF-XXL figures;
  - every other part named in this README, except the Saab and Divergent fuselage, whose page blocks both the runner
    and the Pi tunnel;
  - the sources behind the scaling, limits and comparison sections.

  That check corrected several figures and some wording, and dropped two numbers it could not find in their
  sources (the mass and time of NASA's full-scale liner). Three Metal AM pages block the runner, so they were read
  through the lab Pi tunnel. The other rows in `parts.csv` and `comparators.csv` rest on the quotes the sweep agents
  recorded.
- **Volumes from mass** use nominal alloy densities, so the rates count part volume only, without supports.
- **Sizes may be overall lengths, diameters or heights.** Makers rarely say which axis a quoted size is, so
  `dims_mm` keeps their wording.
- **Coverage stopped early.** This run's web-search budget ran out at about 21:03 UTC. After that, only pages already
  found were read. Not covered:
  - large parts from Velo3D's customers and on Colibrium's M Line, AddUp, Adira and Seurat machines;
  - parts made on HBD's and ZRapid's largest machines and on Farsoon's FS1521M;
  - Chinese state-owned aerospace makers (CASC) and LandSpace;
  - academic records beyond those listed.

  The AIAA page for the MOnACO paper blocks the runner. It was read through Edison's trajectory and GE's and the
  partners' pages.

## Files

| File | What it is |
|---|---|
| `parts.csv` | 66 LPBF rows (a blank cell means the source doesn't give the value): the size leaders, build-time and rate points, long builds, record claims, joined parts and LPBF-XXL builds. `rank_size` ranks one-piece LPBF parts by largest dimension. In `fit_use`, `yes` means the row is in the fit and `macro` means LPBF-XXL, which is plotted but not fitted. |
| `comparators.csv` | 16 DED, wire-arc and cold-spray parts of similar size |
| `fit_and_plot.py` | the fit and the plot: `python desktop-lpbf/large-format/largest-lpbf-parts/fit_and_plot.py` |
| `fit.json` | fit coefficients, rates and the points used |
| `build-time-vs-volume.png` | the plot |
| `edison/` | the three Edison tasks with their full results (`answer.md`, `references.txt`, artifacts, trajectory) |
