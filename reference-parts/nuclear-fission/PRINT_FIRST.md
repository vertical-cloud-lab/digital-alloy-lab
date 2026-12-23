# Nuclear fission reference parts to print first on FT-1

Issue 576. These are the reconstructions in [`catalog.md`](catalog.md) that we'd print first on FT-1
([`desktop-lpbf/fast-track/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/desktop-lpbf-fast-track/desktop-lpbf/fast-track)).
Each is a real nuclear part that has been in a reactor or a plant, is qualified for one, or went through
qualification or inspection testing. Its geometry comes from stated dimensions or scaled figures (grade B or C), and the piece fits
an FT-1 bed.

The pieces are cut out of the models by [`make_print_sections.py`](make_print_sections.py). Each part's `print/` folder
holds a preview `.png` and a `.json` record of the fit. The `.step` and `.stl` files are git-ignored, like every STEP
and STL in this field: they are in the release zip (see [`README.md`](README.md)) under the same paths, or you can
rebuild them with `python make_print_sections.py <slug>`. Cut faces are flat and open any channel they cross, which also
lets the powder out.

**Materials.** This field suits FT-1 better than aerospace does. About half the catalog's rows (33 of 64) are 316L,
316H or 316LSi stainless steel, far more than any other alloy, and FT-1's second powder is 316L, so most pieces below
can be printed in their own alloy family.
316H is 316 with carbon held at 0.04-0.10 % for creep strength; 316L powder stands in for it here. The exceptions are
the two bottom-nozzle pieces (Alloy 718), the Krško impeller (stainless steel, grade not stated) and the VVER-440
bottom plate (alloy not stated).

**Beds** (from `refpart.py`, with a 2 mm margin at each edge): the T3 plate is 112 x 51 mm with 11 mm builds, and the
D40 plate is 39.8 mm across with 15 mm builds. The FT-1 thresholds are our estimates from the 76 µm spot and common
LPBF practice, not FT-1 measurements. A wall under 0.4 mm is near the limit and one under 0.2 mm is below it; a
channel under 0.8 mm is near the limit and one under 0.4 mm is below it.

| # | Part | Grade | Status | Piece (full size unless noted) | Bed | What it tests |
|---|---|---|---|---|---|---|
| 1 | [ORNL LPBF 316H HFIR irradiation capsule ("rabbit")](ornl-lpbf-316h-hfir-rabbit-irradiation-capsule/RECONSTRUCTION.md) | B | irradiated in HFIR to about 1 and 2 dpa and removed intact (2024-2025) | [whole part, 64 x 11 x 11 mm](ornl-lpbf-316h-hfir-rabbit-irradiation-capsule/print/whole-part.png) | T3 | the whole in-reactor part: an 11 mm thin-walled housing built lying down (the top of the bore is an overhang) and a perforated end cap |
| 2 | [ORNL LPBF 316L pressure-limiting rabbit capsule](ornl-lpbf-316l-hfir-pressure-limiting-rabbit-capsule/RECONSTRUCTION.md) | B | accepted for HFIR insertion (2025) | [whole part, 64 x 11 x 11 mm](ornl-lpbf-316l-hfir-pressure-limiting-rabbit-capsule/print/whole-part.png) | T3 | the same housing in 316L with a printed rupture-wall end cap; the 0.16 mm rupture wall is below FT-1's resolution, so it shows where FT-1 stops |
| 3 | [Westinghouse AM debris-filtering bottom nozzle (AMBN)](westinghouse-am-bottom-nozzle-ambn-farley/RECONSTRUCTION.md) | C | lead use assemblies in Farley and a second US plant since 2024; examined in fall 2025 and reinserted | [filter strip, 8 x 3 cells, 101 x 38 x 11 mm](westinghouse-am-bottom-nozzle-ambn-farley/print/filter-strip-8x3-cells.png) | T3 | 12.6 mm cells, 1 mm debris-mesh struts bridging the open cells, and three thimble and instrument bosses with screw holes |
| 4 | [NUCOBAM / Framatome LPBF 316L debris filter](nucobam-framatome-lpbf-316l-debris-filter-demonstrator/RECONSTRUCTION.md) | C | demonstrator printed and checked; its material was irradiated in BR2 | [11 x 11-cell patch, 44 x 44 x 10 mm](nucobam-framatome-lpbf-316l-debris-filter-demonstrator/print/whole-patch.png) | T3 | 0.45 mm ribs (the drawing's callout, just above the near-limit line) in two lattice layers, and clearing powder from about 120 open cells |
| 5 | [Krško fire-pump impeller (Siemens)](siemens-am-fire-pump-impeller-krsko/RECONSTRUCTION.md) | C | installed at Krško in January 2017; Siemens calls it the first printed part in commercial operation in a nuclear plant | [whole part at 0.36x, 39 x 39 x 11 mm](siemens-am-fire-pump-impeller-krsko/print/whole-part-0.36x.png) | T3 | a closed impeller at reduced scale: six blades between two shrouds, and closed passages to clear |
| 6 | [ORNL LPBF 316H molten-salt corrosion liner capsule (for ATR)](ornl-lpbf-316h-inl-atr-molten-salt-corrosion-liner-capsule/RECONSTRUCTION.md) | C | five liners delivered to INL for machining and ATR testing (FY26) | [axial slab, 108 x 20 x 11 mm](ornl-lpbf-316h-inl-atr-molten-salt-corrosion-liner-capsule/print/axial-slab-108mm.png) | T3 | the liner and housing walls built lying down, opened by the cut |
| 7 | [EPRI / Westinghouse LPBF 316L ring flange (ASME data package)](epri-westinghouse-lpbf-316l-ring-flange-end-connection-asme-data-package/RECONSTRUCTION.md) | C | built and sectioned for EPRI's ASME Section III data package (2020) | [gasket-face coupon, 68 x 47 x 11 mm](epri-westinghouse-lpbf-316l-ring-flange-end-connection-asme-data-package/print/flange-face-coupon.png) | T3 | an octagonal ring-joint groove and a 25.4 mm bolt hole, as a code data package would measure them |
| 8 | [Westinghouse thimble-plugging device, printed rodlets](westinghouse-am-thimble-plugging-device-byron-1/RECONSTRUCTION.md) | C | in Byron 1 from March 2020 to fall 2024 (three cycles); now in post-irradiation examination | [rodlet tip, 8.5 x 8.5 x 15 mm](westinghouse-am-thimble-plugging-device-byron-1/print/rodlet-tip-15mm.png) | D40 or T3 | the reduced tip and conical point of a printed 316L rodlet, built point-up |
| 9 | [ORNL TCR LPBF 316L thin-wall burst tubes](ornl-tcr-lpbf-316l-thin-wall-fuel-clad-burst-tubes/RECONSTRUCTION.md) | B | 20 tubes burst-tested on a ramp toward 1,200 °C; they burst at about 800-1,000 °C (2019) | [15 mm ring, 9.5 mm OD](ornl-tcr-lpbf-316l-thin-wall-fuel-clad-burst-tubes/print/ring-15mm.png) | D40 or D25 | a 0.254 mm wall standing 15 mm tall, near FT-1's limit; the report's 0.381 and 0.508 mm walls are the next prints |
| 10 | [LANL/ORNL LPBF 316L seven-hole microreactor block](lanl-ornl-lpbf-316l-microreactor-seven-hole-monolith-block/RECONSTRUCTION.md) | C | electrically heated around a central sodium heat pipe at INL's SPHERE (24 h, heater set points up to 675 °C, 2022) | [cross-section slice at 0.8x, 53 x 46 x 11 mm](lanl-ornl-lpbf-316l-microreactor-seven-hole-monolith-block/print/seven-hole-slice-0.8x.png) | T3 | seven holes with thin webs between them, a heat-pipe core feature that warped in larger printed sections |
| 11 | [Westinghouse AM Alloy 718 17x17 bottom-nozzle plate (ANL NDT article)](westinghouse-am-in718-17x17-bottom-nozzle-plate-anl-ndt-article/RECONSTRUCTION.md) | C | printed by Westinghouse; imaged whole by ANL's pulsed thermal tomography (reported 2019) | [strip of the top 11 mm, 94.5 x 44.1 x 11 mm](westinghouse-am-in718-17x17-bottom-nozzle-plate-anl-ndt-article/print/gt-strip-7.5x3.5-pitch.png) | T3 | three guide-thimble features (5.4 mm bores in 11.3 mm ringed recesses) among 4.6 mm flow holes on the half-pitch grid |
| 12 | [Westinghouse AM flow plates for VVER-440 fuel (NOVA E)](westinghouse-am-flow-plates-vver-440-nova-e/RECONSTRUCTION.md) | C | in serial production since 2023 (first for a Rivne 2 reload region); more than 1,500 plates made | [bottom-plate strip, 100 x 45 x 11 mm](westinghouse-am-flow-plates-vver-440-nova-e/print/bottom-plate-strip-100x45.png) and [top-plate corner with its pin, 27.5 x 24 x 14.5 mm](westinghouse-am-flow-plates-vver-440-nova-e/print/top-plate-corner-pin.png) | T3 and D40 | the bottom plate's 5.5 mm rod holes and 5.6 mm flow holes on the 12.2 mm triangular lattice (about 1.5 mm ligaments) over 9.4 mm tubes; the top plate's 1.5 x 5 mm ribs and the one-piece 5 mm pin that replaced a welded one |
| 13 | [EPRI LPBF 316L straight pipe tee, NPS 4 (ASME data package)](epri-auburn-rolls-royce-lpbf-316l-straight-pipe-tee-asme-data-package/RECONSTRUCTION.md) | C | built by Auburn University, HIP and solution annealed, and sectioned for tensile and Charpy data for EPRI's ASME Section III data package (2020) | [crotch slab, 59 x 11 x 39 mm](epri-auburn-rolls-royce-lpbf-316l-straight-pipe-tee-asme-data-package/print/crotch-slab-11mm.png) | T3 | the 11 mm run wall turning into the 11 mm branch wall at the crotch, with the outer blend and the sharp inner corner where the bore breaks in; a code fitting's wall at full thickness |
| 14 | [KAERI laser-DED 3 in safety class 1 valve (prototype)](kaeri-ded-3in-safety-class-1-valve-prototype/RECONSTRUCTION.md) | C | body, bonnet and cage printed in 316L and tested, including pressure tests, with HIP at 1100 C studied (2021); not reported installed | [half section at 0.21x, 63 x 46 x 11 mm](kaeri-ded-3in-safety-class-1-valve-prototype/print/half-section-0.21x.png) | T3 | the whole Class 2500, NPS 3 body as the slab behind its axis plane: the S-shaped flow path, seat deck and cage inside the outline scaled from KAERI's photo (everything inside is estimated) |
| 15 | [EPRI/Lincoln Electric GMA-DED 8 in valve body](epri-lincoln-electric-gma-ded-316lsi-8-inch-valve-body/RECONSTRUCTION.md) | C | built (about 1000 lb as printed) and qualified to ASME IX with Code Case 3020 (2023) | [wall block, 46 x 71 x 11 mm](epri-lincoln-electric-gma-ded-316lsi-8-inch-valve-body/print/wall-block-46mm.png) | T3 | a full-size block across the main body's wall (68.5 mm in the model, est.), built in the valve's own build direction: LPBF 316L to set against the GMA-DED wall's tensile data |
| 16 | [EPRI LPBF 316L Class 300 gate valve body (ASME data package)](epri-ornl-lpbf-316l-class-300-gate-valve-body-asme-data-package/RECONSTRUCTION.md) | C | built at ORNL in 2018-2019 for EPRI's ASME data package; the code case was submitted in 2020 | [half section at 0.27x, 55 x 46 x 11 mm](epri-ornl-lpbf-316l-class-300-gate-valve-body-asme-data-package/print/half-section-0.27x.png) | T3 | the whole body as the slab behind its axis plane: the 2 in run bore, the bonnet bore and the gate pocket inside the stated 4 in run OD and 1/2 in neck wall |

## Why these

1. **ORNL 316H rabbit capsule.** The best-documented irradiated part in the catalog (grade B): two capsules went
   through HFIR (about 1 and 2 dpa) and came out with no deformation or breach. DOE's AMMT roadmap reports it as the
   first printed part qualified to act as a safety-critical HFIR pressure boundary (an HFIR insertion qualification,
   not an ASME one). It fits T3 whole at full size, so a print compares one-to-one with the real part.
2. **ORNL 316L pressure-limiting capsule.** The same family in FT-1's own 316L, with a printed rupture wall that sets
   the capsule's burst pressure. Grade B; its thin wall is the dimension to measure.
3. **AMBN filter strip.** Westinghouse's Alloy 718 debris-filtering bottom nozzle is the printed part with the largest
   potential volume: every fuel assembly has a bottom nozzle, and Westinghouse targets region-quantity reload readiness by 2028. The strip keeps
   the parts that matter for debris filtering (cells, mesh struts and bosses) at full size. Printed in 316L it tests
   the geometry; the 718 version waits for a nickel powder on FT-1.
4. **NUCOBAM debris filter.** A European demonstrator of the same idea in 316L, with the one stated fine dimension in
   this group (0.45 mm ribs). The patch tests FT-1's thin walls and powder removal from a dense lattice.
5. **Krško impeller.** Described by Siemens as the first printed part in commercial operation in a nuclear plant;
   installed in January 2017 (later service
   is not reported). At 0.36x it tests closed impeller passages; a later print can cut a full-size blade sector.
6. **ATR liner capsule.** Printed 316H hardware headed for molten-salt corrosion tests in ATR, with as-printed and
   machined surfaces as the test variable. The slab tests long thin walls built lying down.
7. **EPRI ring flange.** One of the LPBF 316L parts behind the ASME Section III code-case data package. The coupon
   carries a ring-joint groove and a bolt hole, the machined features whose size and finish a code part is judged
   on.
8. **Thimble-plugging device rodlet.** The first printed fuel-assembly part in a US reactor. Only the rodlets were
   printed (onto a wrought 304 plate), so the piece is a rodlet tip. It is the smallest and simplest piece here, a
   quick first 316L print.
9. **TCR burst tubes.** ORNL burst-tested twenty printed 316L cladding tubes with walls of 0.254, 0.381 and
   0.508 mm, and the walls are stated (grade B). A 15 mm ring of the thinnest is a direct test of how thin a wall
   FT-1 can stand up, against a published reference.
10. **Microreactor block.** A printed 316L monolith with a central heat-pipe hole and six heater holes, tested
   with a sodium heat pipe. The slice tests the thin webs between holes. LANL's larger printed sections (37 heat
   pipes, about 1.5 mm webs) warped out of tolerance, according to LANL report LA-UR-23-23350 as summarized in the
   [Edison advanced-reactors answer](edison/advanced-reactors/answer.md); we could not open the report itself.
11. **Alloy 718 bottom-nozzle plate.** A Westinghouse-printed Alloy 718 plate whose hole pattern matches a 17x17
   bottom nozzle, probably an early AM bottom-nozzle prototype (est.): flow holes on a half-pitch grid rather than
   the AMBN's cells and mesh. Argonne imaged the whole plate with pulsed thermal tomography, an NDE method for
   printed reactor parts (DOE AMM webinar, 2019). The hole layout is counted from Argonne's photo (grade C). The
   strip pairs with piece 3 for anchor A in [`ANCHORS.md`](ANCHORS.md): two filter-plate styles at full size.
12. **VVER-440 flow plates.** The catalog's only fuel parts in serial production: Westinghouse has printed them since
   2023 (more than 1,500 made), and they are classified safety related. The top plate combines seven pieces into one,
   so its pins are no longer welded on. Both plates are scaled from the stated 12.2 mm rod pitch (grade C). The strip
   tests the bottom plate's ligaments and tubes at full size, and the corner tests the one-piece pin. The top plate
   is 316L, FT-1's own powder; the bottom plate's alloy is not stated.
13. **EPRI pipe tee.** One of the three LPBF 316L components behind the ASME Section III data package, with the ring
   flange (piece 7) and the gate valve body (piece 16). Its stated 8-1/4 x 4-1/8 in are the run length and
   center-to-end of an NPS 4 straight tee, and the wall is scaled from EPRI's CAD view (grade C). The slab tests the
   full 11 mm wall and the crotch, where a pressure fitting is judged, in FT-1's own 316L.
14. **KAERI valve.** A Class 2500, NPS 3 valve body (globe pattern, est.) for a safety class 1 line, printed in 316L by
   laser DED with its bonnet and cage and tested, including pressure tests, with HIP at 1100 C studied (KAERI, 2021). Its outside is scaled from the
   paper's photo using the stated 300 mm length (grade C); the inside is estimated. At 0.21x the slab behind the axis
   plane shows the S-shaped flow path, the seat deck and the cage in one 11 mm print in FT-1's own 316L. It is a shape
   model, not a test of the DED walls.
15. **EPRI/Lincoln valve body.** The largest part on this list: an 8 in valve body of about 1000 lb, deposited by
   gas metal arc DED in ER316LSi wire (316L with more silicon, for arc welding) and qualified to ASME IX with Code
   Case 3020, the wire-DED route behind anchor C in [`ANCHORS.md`](ANCHORS.md). Its outside is scaled from the NRC
   slide's photo against a steel rule (grade C). FT-1 cannot print a wire-arc part, so the piece is a full-size block
   across the wall, to compare LPBF 316L with the GMA-DED wall's published room-temperature tensile data (Lincoln's
   Table 5-8: UTS 78.4-82.2 ksi and 61-70% elongation, apart from two transverse specimens).
16. **EPRI gate valve body.** The third LPBF 316L component of the ASME Section III data package, built at ORNL: a
   Class 300 gate valve body with a stated 2 in bore, 4 in run OD and 1/2 in wall, weighing 23.6 lb (grade C; the
   neck is sized to that mass). At 0.27x the slab behind the axis plane shows the run bore, the bonnet bore and the
   gate pocket in one 11 mm print. With pieces 7 and 13 it gives FT-1 all three data-package shapes in 316L.

## Not printable yet, and why

Most plant parts (valve bodies, impellers, brackets, the Russian baffle fragment, the Chinese chiller cover) are
grade D: at most an overall size of the part is public, so a print would test a guessed shape. Their reconstructions are
still useful for scale, mass and section views, and a public drawing could promote any of them to B or C.

The ranking behind this list is [`rank_print_candidates.py`](rank_print_candidates.py) (geometry grade, service
status, FT-1 fit, fine features and material).
