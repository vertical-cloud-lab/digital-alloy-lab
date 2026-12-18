# Head optics for the back-reflection model: what the sources say (issue 514)

Research helper, 2026-12-17, 08:45-09:10 UTC. Replaces estimates in `../head.py` (`Head`) with sourced numbers
where they exist. Every number has a source tag [S#] (URL and UTC read time in the source list) or a DOI;
"estimate" marks anything inferred. No head maker publishes a full optical prescription (radii, spacings), so the
lens radii below are still derived (thin-lens, n = 1.4496), only diameters, focal lengths, thicknesses, windows,
apertures and nozzle bores are sourced.

## Short answer

The closest catalog match to the BOM's head is the **Raytools BC104** (4 kW transmissive cladding head: QBH,
collimator F75/F100, focus F200/F250/F300, 3-way, 4-way or annular nozzle, 13-16 mm working distance, CCD port,
about 5 kg) [S1]. A Nova Laser 700-series head is the other close one (collimator 100, focus 300, clear aperture 34 mm,
4-way nozzle at 16 mm, about 4.5 kg) [S14]. Change these estimates:

1. **Lens shape.** Spares for D30 Chinese heads are mostly not plano-convex singlets. WSX and Raytools BT-series
   lenses are biconvex singlets [S3] (one listing calls a WSX lens plano-convex). Raytools BM-series ones are
   two-element sets, a biconvex lens plus a diverging meniscus [S2, S4, S5, S6], and Precitec-compatible ones are
   meniscus [S3]. Add `lens="biconvex"` (R1 = -R2 ≈ 90 mm for
   f 100, ≈ 180 mm for f 200: estimate) as the default and keep plano-convex as a variant. The two-element set
   adds 2 AR faces per lens.
2. **Thicknesses.** Use `ct_col` 4.5 (a D30 f 100 fused-silica plano-convex lens is CT 4.5, ET 2.0, R 46 [S8]; a
   biconvex lens with the same 2.0 edge is CT 4.5 too: estimate). Use `ct_foc` **4.8** (D30 F200, CT 4.8,
   ET 3.55 [S7]; that pair fits plano-convex R 90 or biconvex R 180, both 1.25 mm of total sag: estimate).
3. **Add an upper cover glass** between the QBH and the collimator: **D30 × 1.5** on the BC104 [S1]
   (Φ24.9 × 1.5 on the BF320 and BM06K, which has two of them [S1, S2]). The model has none.
4. **Lower window:** `win_t` 5 → **2** (BC104 bottom cover glass **D38 × 2** [S1]; Nova 700 D35 × 2 [S14]; Precitec
   YC52 D50 × 2 [S22]). `win_ca` 26 → **34** (90 % of D38: Coherent gives cover-slide clear aperture as 90 % of
   the diameter [S10]), `drawer_d` 30 → **38** (estimate: at least the window diameter). If a welding-type drawer
   with the common Φ27.9 × 4.1 window is used instead [S1, BW210], `win_t` 4.1 and `win_ca` 25.
5. **Nozzle tip bore:** `tip_bore` 5 → **7.5** for a Chinese 4-jet copper nozzle (Greenstone GSTN-C46K "optical
   aperture Φ7.5 mm" [S15]). Run 4.4-8 as the range: 6 for Fraunhofer ILT's 3-jet nozzle [S26], 7 and 8 for
   annular nozzles [S16, S17], 4.4 for a nozzle optimized in a Chinese study [S30], 4.2 for an EHLA nozzle [S18].
6. **Stand-off:** keep 12 as the low case but make **15** nominal. Chinese 4-jet heads run 13-16 mm (BC104 [S1]),
   with 16 for 3- and 4-way nozzles and 15 for annular ones on Nova 700 [S14]. Precitec YC52 runs 12-14 [S21]. The
   4-jet powder focus sits 16-19 mm below the tip [S15, S29].
7. **Fiber:** `clad_um` 400 → **360** if Raycus follows Coherent's 50/360 µm QBH fiber [S12] (check the laser's sheet).

**Confirmed:** `f_col` 100 and `f_foc` 200 [S1, S14, S20, S23]; `ca_col`/`ca_foc` 28 and `housing_d` 30 for D30
optics (Raytools heads with D30 optics list a 28 mm clear aperture [S1]); `ar_R` 0.002 (< 0.2 % per surface at
1,064-1,080 nm [S10]); fused silica [S6, S11]; the head mass of about 4 kg [S1, S14, S20]; and a copper nozzle [S15, S28].
**No source found** (keep the estimates): end cap size, nozzle tip OD, nozzle length, bore top and taper, tube
bores beyond the clear apertures, lens radii.

## Parameter table

| `Head` field | Model now | Found | Verdict |
|---|---|---|---|
| `clad_um` | 400 | 50/360 µm QBH pigtail (Coherent) [S12] | 360 (check Raycus) |
| `na_core` | 0.22 | QBH cable fiber NA 0.05-0.20 [S12]; a Raytools cutting head (BM06K) is rated NA 0.14 [S2] | keep 0.22 for the fiber |
| `ec_len`, `ec_d` | 5, 4 | "AR-coated end cap", size not given; plug front is 16.1 mm ahead of the fiber end plane (FEP), free space 18.0 mm [S12] | no source; end cap ≤ 16 mm long (estimate) |
| `holder_d` / QBH output | 8 | QBH receiver output bore Ø22.5 mm, 90° chamfer; FEP 10.5 mm above the mount face; M30 × 0.75 [S13] | add 22.5 as the receiver bore |
| QBH power handling | - | water-cooled QBH plug absorbs 0.5 kW continuous, 1.0 kW for 10 min, 2.0 kW for 10 s; mode stripper [S12] | new: damage limit for the `ferrule` and `qbh_face` bins |
| `f_col` | 100 | 100 (BW210, BF320, BC104 also 75; Nova 700; Greenstone GLAM 100/150/200; DEMARK EM360) [S1, S14, S20, S23] | confirmed |
| collimator lens | D30 PCX | D30 for ≤ 3.3 kW (Raytools BT240S, BM110, BM111; WSX NC30), D28 for ≤ 1.5 kW [S3, S4]; biconvex, biconvex + diverging meniscus, or meniscus (above) | change shape |
| `ct_col` | 5.0 | PCX D30 f 100: CT 4.5, ET 2.0, R 46 at 546 nm [S8] (so f ≈ 102 at 1,080 nm: estimate); a Chinese "D30*F100-F" row reads ET 12.25 / CT 8.40 / BFL 93.9 (columns look swapped or a meniscus) [S7] | 4.5 |
| `f_foc` | 200 | BC104 200/250/300; BW210 150-300; Kuka MWO-I 200; DMG Coax 9 head 200 [S1, S26, S32] | confirmed |
| `ct_foc` | 4.0 | D30 F200 "-D": CT 4.8, ET 3.55; F250: 3.5/2.50; F300: 4.0/3.16 [S7] | 4.8 |
| `ca_col`, `ca_foc` | 28 | head clear aperture 28 mm (BW210, BF320) [S1]; 27 mm (OptoSigma D30 mounted lens) [S9]; coated "effective diameter 85 % of OD" = 25.5 [S7]; 32 (AK090), 34 (Nova 700), 35 (BW240), 38 (EM360), 48 (BC106, D50) [S1, S14, S23] | confirmed for D30 |
| `housing_d` | 30 | only clear apertures (row above); Coherent's D25 f 100 collimator passes NA 0.069 Gaussian or 0.098 flat-top [S11] (a 19.6 mm beam: estimate) | keep 30 |
| `gap_cf` | 60 | not given; BC104 has a CCD beam splitter between collimator and focus module and a 0-20 mm focus range [S1] | keep; vary 60-100 (estimate) |
| `ar_R` | 0.002 | < 0.2 % per surface at 1,064, 1,070, 1,080 nm [S10]; lens T 99.8 % [S7]; T > 99.98 %, AR/AR 1,030-1,090 nm [S6] | confirmed (0.001 plausible) |
| glass | FS | Corning 7980 [S6]; quartz, JGS1/JGS2 [S7]; synthetic fused silica [S11] | confirmed |
| upper window | none | D30 × 1.5 (BC104), Φ24.9 × 1.5 (BF320; two in BM06K), D37 × 1.6 (BC106, BW240) [S1, S2] | add D30 × 1.5 |
| `win_t`, `win_ca` | 5, 26 | lower: D38 × 2 (BC104), "D35H2" read as D35 × 2 (Nova 700), Φ27.9 × 4.1 (BW210, AK090), Φ37 × 1.6 (BF320), Φ37 × 7 (BW240, BM06K), Φ30 × 5 (AK190TC), D50 × 2 (BC106; YC52), D55 × 1.5 (YC52 option) [S1, S2, S14, S22]; CA = 90 % of D [S10] | 2 and 34 |
| `drawer_d` | 30 | not found | 38 (estimate) |
| `standoff` | 12 | 13-16 (BC104, BC106) [S1]; 16 (3/4-way), 15 (annular) (Nova 700) [S14]; 12-14, or 24 with a special annular nozzle (YC52) [S21]; 12 (Kuka head, ILT 3-jet) [S26]; 11 (DMG Coax 9) [S32] | 15 nominal, 12-16 |
| powder focus | - | 16-18 below tip (GSTN-C46K 4-jet), 15-17 (CA12KL), 14-18 (CR12K) [S15-S17]; 19 sim / 17.7 measured, 3.7/3.6 mm wide, at 1 kW (4-way) [S29]; about 14, 4 mm wide (4-hole) [S28] | new |
| `tip_bore` | 5 | 7.5 (C46K 4-jet), 7 (CA12KL), 8 (CR12K), 4.2 (EHLA12K) [S15-S18]; 6 (ILT 3-JET-SO16-S) [S26]; 4.4 [S30] | 7.5 |
| `bore_top`, `noz_len`, `tip_od`, `top_od` | 18, 60, 16, 40 | not found (C46K weighs 1.25 kg [S15]) | keep |
| `R_noz` | 0.90 | nozzle is red ("purple") copper, water-cooled ≥ 2-2.5 L/min [S15-S17, S28]; no reflectance given | keep |
| head mass, power | 4 kg | about 3 kg (BW210 with CCD), 4.5 (BF320, Nova 700, GLAM-SL), 5 (BC104); 4 kW (BC104), 6 kW (Nova 700, YC52), 8 kW (GLAM) [S1, S14, S20, S21] | confirmed |

## Notes

- **Lens orientation.** No head maker states it. Biconvex singlets make it moot. For the two-element Raytools sets,
  the order of the biconvex and diverging-meniscus elements is not published. For plano-convex lenses the
  low-aberration way is curved side toward the collimated beam [S34], which is what `head.py` does.
- **Back-reflection paths the model lacks:** the upper cover glass (2 faces close to the fiber); the BC104's
  CCD beam splitter (a 45° dichroic plate in the collimated beam, for a C/CS-mount camera) [S1]; and the 0-2 mm XY
  centering of the nozzle on the BC104 [S1], so a ±1 mm nozzle decenter is a fair sensitivity case.
- **Head-level features.** No head page read claims back-reflection protection. Options are cover-glass temperature
  monitoring, a red-light locator and CCD (BC104) [S1]; coaxial camera, protective-glass monitoring, pyrometer and OCT
  (YC52) [S21]; and a beam-splitter module with a CCD or CMOS camera (GLAM-SLV) [S20]. Bi et al. built photodiode,
  pyrometer and CCD sensors into a coaxial head (doi:10.1016/j.optlaseng.2006.01.009, doi:10.1016/j.ijmachtools.2006.05.010;
  abstracts only).
  The QBH plug itself is the dump for returned cladding light (0.5 kW continuous [S12]).
- **Reflection-driven design choices in the sources.** Fraunhofer ILT raised a nozzle's stand-off from 8 to 13 mm
  "to reduce heating caused by reflected laser radiation" (5 kW nozzle) [S24]. A Chinese 4-hole nozzle is red copper
  with two water-cooling layers against melt-pool radiation and laser reflection [S28]. Optomec's LENS patent tilts a
  fold mirror by 2°, so the reflected beam lands about 4° off axis on the water-cooled fiber holder instead of the
  fiber [S31].
- **Tilt.** No tilt adapter is listed for these heads. Tilting a 4-way nozzle 20° moves the powder focus from 19 to
  21 mm and widens it from 3.7 to 4.2 mm [S29]. Fraunhofer's COAX 13 nozzle allows ±90° [S25].
- **End cap.** The end cap's diameter and length are not published by Coherent, Raycus or IPG. If the quartz block
  reaches the plug front (16.1 mm from the FEP [S12]), the NA 0.22 cone is 4.9 mm wide at its exit face, which
  suggests an end cap about 6-8 mm in diameter (estimate). Test `ec_len` 5-16 and `ec_d` 4-8.
- **Literature with a full layout.** The best one found: the Kuka Reis MWO-I head at Politecnico di Milano (400 µm
  process fiber, collimator f 129, focus f 200, Fraunhofer ILT 3-JET-SO16-S nozzle). The beam leaves "by crossing
  the 6 mm diameter aperture of the powder nozzle", with the focal plane about 3 mm outside the tip and a 12 mm
  stand-off [S26]. Its jets have 70° channel inclination and 1.5 mm orifices at 4.7 mm radius; the waist is 0.77 mm,
  0.9 mm from the nozzle exit, with 83 mrad full divergence [S27]. Others give nozzle geometry only: Wang 2012 [S28],
  Zhao 2023 [S29], the review by Peng 2017 [S30], Zekovic 2007 (doi:10.1016/j.ijmachtools.2006.02.004; its 2006
  SFF version, https://utw10945.utweb.utexas.edu/Manuscripts/2006/2006-49-Zekovic.pdf read 09:00 UTC: four 0.9 mm
  jets, 4.75 mm stand-off), and Arrizubieta 2014 (doi:10.1016/j.phpro.2014.08.146, not read: blocked). Kledwig 2019 [S32] uses a
  dichroic mirror and CCD inside a DMG head (f 200, 3 mm spot, Coax 9, 11 mm). None gives the lens apertures and
  the nozzle bore together with the lens prescription.

## Sources (all read 2026-12-17, UTC)

| # | Source | Read |
|---|---|---|
| S1 | Raytools catalog "Welding, Cladding, Hardening", 2022-08 (distributor copy): BC104 PDF p. 39-40, BC106 p. 41-42, BW210 p. 19, BF320 p. 6, BW240 p. 21, AK090 p. 4, AK190TC p. 31-32: https://luna.co.in/wp-content/uploads/2022/09/Raytools-Welding-Cladding-Hardening.pdf | 08:49-09:00 |
| S2 | Raytools BM06K user manual (2022-08-18), technical data and accessories: https://cdn.shopify.com/s/files/1/2222/7859/files/User_Manual-BM06K-20220818.pdf | 08:53 |
| S3 | Wewinlaser lens list (Raytools "PO/CX" and bi-convex; WSX bi-convex; Precitec meniscus): https://wewinlaser.com/product/collimating-lenses/ | 08:48 |
| S4 | Yupec, Raytools compound biconvex/meniscus sets: https://www.yupeclaser.eu/product/raytools-laser-focusing-collimating-lens-compound-biconvex-meniscus-lens-set/ | 08:48 |
| S5 | Martlaser D30 2-piece set (1 convex-convex + 1 meniscus): https://martlaser.com/product/2pcs-set-fiber-laser-collimator-focus-lens-d30-f75-f100-f125-f150-f200-for-raytools-wsx-bodor-laser-head-bt240s-ect/ | 08:48 |
| S6 | Xinyishun Optics (Corning 7980, AR/AR 1,030-1,090 nm): https://xinyishunoptics.en.made-in-china.com/product/WFTaVxGEvcUs/China-Raytools-Precitec-Wsx-D30-D37-D38-1mm-FL100-125-150-200mm1064nm-Fiber-Laser-Focusing-Lens-Laser-Collimating-Lens.html | 08:55 |
| S7 | Worthing lens tables (ET, CT, BFL): https://worthing.en.made-in-china.com/product/cwSGfDnkhItj/China-Enhanced-Precision-Optical-Lens-for-Wsx-Fiber-Laser-Focus-Collimation.html | 08:47 |
| S8 | OptoSigma SLSQ-30-100P: https://www.optosigma.com/eu_en/fused-silica-plano-convex-lenses-uncoated.html | 08:56 |
| S9 | OptoSigma HFTLSQ-30-150PF3 (multi-element, CA 27 mm): https://www.optosigma.com/eu_en/optics/lenses/laser-focusing-lenses/30mm-fiber-laser-focusing-lens-mounted-ar-coated-1064nm-150mm-fl.html | 08:56 |
| S10 | Coherent 1 µm cover slides: https://www.coherent.com/optics/laser-optics/1-micron-optics/cover-slides | 08:55 |
| S11 | Coherent collimating units 1,030-1,090 nm: https://www.coherent.com/content/dam/coherent/site/en/resources/datasheet/components-and-accessories/collimating-units-1030-1090nm-ds.pdf | 08:54 |
| S12 | Coherent QBH fiber optic cable 1,030-1,090 nm (specs p. 2, drawing p. 3, part numbers p. 5): https://www.coherent.com/resources/datasheet/components-and-accessories/qbh-fiber-optic-cable-1030-1090nm-ds.pdf | 08:53 |
| S13 | Coherent QBH fiber cable receivers (drawing p. 3): https://www.coherent.com/resources/datasheet/components-and-accessories/fiber-cable-receivers-ds.pdf | 08:54 |
| S14 | Nova Laser cladding heads (700 series): https://www.novalasersystem.com/index.php?c=show&id=5196 | 08:49 |
| S15 | Greenstone GSTN-C46K 4-jet nozzle: https://www.greenstone-tech.com/machinery-equipment/high-power-1-6kw-coaxial-4-jet-laser-cladding-nozzle-for-large-spot-ded-applications/ | 08:51 |
| S16 | Greenstone GSTN-CA12KL: https://www.greenstone-tech.com/machinery-equipment/water-cooled-coaxial-annular-powder-feeding-nozzle-for-high-power-laser-cladding/ | 08:52 |
| S17 | Greenstone GSTN-CR12K: https://www.greenstone-tech.com/machinery-equipment/high-power-1-12kw-coaxial-annular-laser-cladding-nozzle-for-precision-thin-wall-ded-applications/ | 08:52 |
| S18 | Greenstone GSTN-EHLA12K: https://www.greenstone-tech.com/?p=7713 | 08:59 |
| S19 | Greenstone internal-bore head (windows 35 × 2, 35 × 4, 10 × 1.6): https://www.greenstone-tech.com/machinery-equipment/gst-100mm-internal-bore-laser-cladding-head/ | 08:47 |
| S20 | Greenstone GLAM straight heads: https://www.greenstone-tech.com/machinery-equipment/straight-laser-cladding-head/ | 08:52 |
| S21 | Precitec YC52: https://www.precitec.com/laser-welding/products/processing-heads/yc52 | 08:58 |
| S22 | Precitec shop, cladding-head spares (OG Y D50 d2, P0251-1070-00001): https://shop.precitec.com/en/SHOP/Products-by-cutting-welding-head/Cladding-head | 09:00 |
| S23 | DEMARK EC+Ophit EM360: https://www.demarkchina.cn/laser-cleaning-machine/laser-surface-treat/ec-ophit-laser-cladding-head.html | 08:57 |
| S24 | Fraunhofer ILT annual report 2012, p. 92: https://www.ilt.fraunhofer.de/content/dam/ilt/en/documents/annual_reports/ar12/JB12_S92.pdf | 08:50 |
| S25 | Fraunhofer CMW COAX 13: https://www.cmw.fraunhofer.org/en/expertise/LaserTechnologies1/products/coax_13.html | 08:50 |
| S26 | Donadello et al., Opt. Lasers Eng. 112 (2019) 136, doi:10.1016/j.optlaseng.2018.09.012 (preprint https://arxiv.org/abs/1808.10205) | 08:58 |
| S27 | Donadello et al., Opt. Lasers Eng. 149 (2022) 106817, doi:10.1016/j.optlaseng.2021.106817 (preprint https://arxiv.org/abs/2103.12103) | 08:58 |
| S28 | Wang et al., Chinese J. Lasers 39(4) 0403003 (2012), doi:10.3788/CJL201239.0403003 | 08:52 |
| S29 | Zhao et al., Laser Optoelectron. Prog. 60(13) 1314003 (2023), doi:10.3788/LOP230785 | 08:52 |
| S30 | Peng et al. (review), Laser Optoelectron. Prog. 54 080004 (2017), doi:10.3788/LOP54.080004 | 08:59 |
| S31 | US 6,391,251 (Optomec), reflected beam imaged on the water-cooled fiber holder (search excerpt): https://patents.google.com/patent/US6391251 | 08:56 |
| S32 | Kledwig et al., Materials 12 (2019) 308, doi:10.3390/ma12020308 | 08:59 |
| S33 | Crossref records for the Bi et al. DOIs above: https://api.crossref.org/works | 08:57 |
| S34 | COMSOL model 131441, plano-convex lens orientation (search excerpt): https://www.comsol.com/model/plano-convex-lens-orientation-131441 | 09:01 |

## Blocked or unread pages (for a person to read)

| URL | Result | Expected there |
|---|---|---|
| https://pdf.directindustry.com/pdf/american-laser-enterprises-llc/cladding-head-200-80-qbh-fiber/70390-464075.html | 403 | ALE QBH cladding head: 38.1 mm lenses, f 200; window and nozzle specs |
| https://www.ebay.com/itm/397183166339 | 403 | Raytools D30 biconvex and meniscus lenses: thicknesses |
| https://americanphotonics.com/products/120a60021a-fused-silica-d30-f100-collimation-lens-assembly-replacement-part-for-raytools-bt240-fiber-machine | 403 | Raytools BT240 D30 F100 collimator: element shapes and thicknesses |
| https://alleriastore.com/products/raytools-bc04k-bc06k-laser-cladding-head | 429 | Raytools BC04K/BC06K: about 4 kg, collimator 100, focus 250/300, D37 × 5 window (search excerpt only) |
| https://laserstar.en.alibaba.com/product/1600078659892-815875946/D30mm_FL100_FL125_fiber_collimating_focus_lens_for_laser_welding_cutting_machine.html | not tried (Alibaba) | D30 F100/F125 JGS1 lens: CT, ET, AR spec |
| https://op.d1.mks.com/en/p/633214-117 and https://op.s2.mks.com/a/high-performance-optics | 403 | Ophir fiber-laser PCX lens 25.4 mm f 100 (CT, ET, R per face); Ophir 1 µm coating specs |
| https://www.newport.com/p/633411-117 | 404 | Ophir 37 × 9 mm protective window: reflectance per face |
| https://www.edmundoptics.com/p/300mm-dia-x-300mm-fl-1064nm-v-coat-plano-convex-lens/51397/ (and the f 100-250 siblings) | 403 | 30 mm 1,064 nm V-coat PCX lenses: CT, ET, R, Rabs |
| https://manuals.online/raytools/industrial-equipment/bw210-series/user-manual/x7gp | 403 | Raytools BW210 manual: lens and cover-glass spares |
| https://www.sciencedirect.com/science/article/pii/S1875389214003010 | 403 | Arrizubieta 2014 (open access): nozzle beam outlet diameter |
| https://patents.google.com/patent/US9052467B2/en | 503 | Optoskand QBH connector patent: quartz body size |
| https://tore.tuhh.de/bitstreams/1d985388-4d4b-4ff7-b529-8f34233730b6/download | HTML, no PDF | Ocylok 2014 (doi:10.1016/j.phpro.2014.08.167): ILT coaxial monitoring optics |
| Greenstone C46K "Download product files", and https://www.greenstone-tech.com/machinery-equipment/high-power-coaxial-4-point-powder-feeding-laser-cladding-nozzle-large-spot-long-standoff-modular-tip/ (404) | download behind a form | 4-jet nozzle drawing: tip OD, length, bore taper |
| Precitec YC52 data sheet (linked from S21) | consent form | YC52 focal lengths, window, nozzle drawing |
