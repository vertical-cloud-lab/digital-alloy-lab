# Twelve medical, dental and device parts to print first on FT-1

Issue 580. These are the twelve reconstructions in [`catalog.md`](catalog.md) that we'd print first on FT-1
([`desktop-lpbf/fast-track/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/desktop-lpbf-fast-track/desktop-lpbf/fast-track),
PR 294), picked the same way as the aerospace catalog's
[`PRINT_FIRST.md`](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts/blob/main/PRINT_FIRST.md)
(`rank_print_candidates.py`, then by hand for spread across systems). Each is a real part: a cleared or
commercial product, a part in clinical or veterinary use, or a prototype built and tested in a published study.
All twelve have geometry from stated dimensions or scaled figures (grade B or C); the TTA cage, a serial veterinary
product and one of the field's [anchors](ANCHORS.md), was lifted from D to C on 2026-12-18 by scaling the maker's
own width-and-depth diagram. Every piece fits an FT-1 bed
at full size.

The pieces are already cut out of the models by [`make_print_sections.py`](make_print_sections.py): each part's
`print/` folder has a preview and a JSON record of the fit, and the STEP and STL are in the release zip (see the
[README](README.md)). Where a piece is a cut, the cut faces are flat and open any channels they cross, which
also lets the powder out.

**Materials.** FT-1's first powder is AlSi10Mg and its second is 316L. The Dresden ridge filter (aluminum) and the
Marburg range modulator (316L) were made in those alloys, and so were the USO jig and the bone drill (316L); the others
were CoCr (ISO 22674 dental alloys), Ti-6Al-4V, CP titanium or pure tungsten. Printed in AlSi10Mg or 316L those
others test the geometry (thin shells and margins, slots, septa, lattices, powder removal and distortion), not the
real part's strength, corrosion or biocompatibility. The two proton-beam modulators (11 and 12) are different: their
job depends only on their shape and density, so an FT-1 print in the original alloy is a working copy, and a depth-dose
scan in a proton beam would test it the way the original was tested.

**Beds** (from `refpart.py`, with a 2 mm margin at each edge): the T3 plate is 112 x 51 mm with 11 mm builds; the
D40 plate is 39.8 mm across with 15 mm builds; the D25 sleeve is 24.8 mm across with 15 mm builds. The FT-1
thresholds below are our estimates from the 76 um spot and common LPBF practice, not FT-1 measurements: a wall
under 0.4 mm is near the limit and under 0.2 mm is below it; a channel or slot under 0.8 mm is near the limit and
under 0.4 mm is below it.

| # | Part | Grade | Status | Piece (full size) | Bed | What it tests |
|---|---|---|---|---|---|---|
| 1 | [EOS CobaltChrome SP2 molar coping](eos-cocr-sp2-dmls-molar-coping/RECONSTRUCTION.md) | B | product in clinical use; this coping from an in-vitro fit study | [whole coping, 10.6 x 10.6 x 5.1 mm](eos-cocr-sp2-dmls-molar-coping/print/whole-coping.png) | D25 | a 0.5 mm shell over a 50 um cement gap, margin up; marginal gap against the study's 110 um (DMLS) and 106 um (cast) |
| 2 | [EOS SP2 three-unit bridge framework](eos-sp2-dmls-3-unit-fdp-framework/RECONSTRUCTION.md) | B | product in clinical use; frameworks from an in-vitro fit study | [whole framework, 22.6 x 9.6 x 6.4 mm](eos-sp2-dmls-3-unit-fdp-framework/print/whole-framework.png) | D40 or T3 | two 0.5 mm copings joined through a pontic by two connectors; span distortion and connector size |
| 3 | [BEGO Wirobond C+ Akers clasp](bego-wirobond-slm-akers-clasp/RECONSTRUCTION.md) | B | in-vitro retention and fatigue study | [whole clasp, 12.6 x 12.4 x 32.1 mm](bego-wirobond-slm-akers-clasp/print/whole-clasp.png) | D40, lying down | two arms tapering to a 0.8 x 1.6 mm half-round tip; the thin, flexing end of a partial denture |
| 4 | [SLM CoCr band-and-loop space maintainer](chosun-slm-cocr-band-and-loop-space-maintainer/RECONSTRUCTION.md) | B | in-vitro study (2026) | [whole appliance, 17.6 x 12.1 x 4.0 mm](chosun-slm-cocr-band-and-loop-space-maintainer/print/whole-appliance.png) | D25 | a 0.5 mm molar band with a 0.06 mm cement space and a 1.0 mm loop spanning 7 mm |
| 5 | [Sisma Mysint100 bracket crowns](sisma-mysint100-cocr-monolithic-bracket-crown/RECONSTRUCTION.md) | B | in-vitro study (2026) | [both crowns, 22.8 x 11.7 x 10.9 mm](sisma-mysint100-cocr-monolithic-bracket-crown/print/whole-pair.png) | D40 | copings with the bracket and buccal tube printed on; the 0.56 mm (0.022 in) archwire slot is near the limit |
| 6 | [TU Delft bipolar grasper jaws](tudelft-bite-steerable-bipolar-grasper-ti6al4v-tip-jaws/RECONSTRUCTION.md) | C | ex vivo tissue-tested prototype (2018) | [jaw pair, 12.0 x 5.0 x 4.6 mm](tudelft-bite-steerable-bipolar-grasper-ti6al4v-tip-jaws/print/whole-jaws.png) | D25 | 1 mm gripping teeth, the cable slot and the axle bore of a 5 mm instrument tip |
| 7 | [TVGH/ITRI ulnar-shortening jig and cutting block](tvgh-itri-uso-system-3p5mm-dcp-main-jig-cutting-blocks/RECONSTRUCTION.md) | C | sawbone-tested prototype, 5th design (2024) | [jig and block, 76.0 x 36.4 x 10.5 mm](tvgh-itri-uso-system-3p5mm-dcp-main-jig-cutting-blocks/print/whole-jig-and-block.png) | T3 | 1.2 mm saw slots between 0.6 mm septa on a 60 deg face, in 316L as the original |
| 8 | [Western University CoCr focused anti-scatter grid](western-u-cocr-focused-2d-antiscatter-grid/RECONSTRUCTION.md) | B | prototype tested on a bench CBCT (2022): septa measured at 101 +- 16 um | [corner, 20 x 20 x 10 mm](western-u-cocr-focused-2d-antiscatter-grid/print/corner-20mm.png) | D40 | 0.1 mm septa on a 1.1 mm pitch, tilted toward the focus: below FT-1's wall limit, so a test of how thin it can go |
| 9 | [Wolfmet/ICR tungsten hexagonal-hole collimator](wolfmet-icr-slm-tungsten-hexagonal-parallel-hole-collimator/RECONSTRUCTION.md) | B | prototype tested with a line source and attenuation disks (2018-2019) | [center disk, 34 mm across, 10 mm tall](wolfmet-icr-slm-tungsten-hexagonal-parallel-hole-collimator/print/center-34mm.png) | D40 | 0.2 mm septa between parallel hexagonal holes 10 mm deep, to be cleared of powder |
| 10 | [TTA RAPID porous CP-Ti cage, size 9/16](rita-leibinger-tta-rapid-cpti-porous-cage/RECONSTRUCTION.md) | C | serial veterinary product; over 10,000 dogs by 2015 (maker's claim) | [proximal 14 mm, 20.0 x 16.0 x 14.0 mm](rita-leibinger-tta-rapid-cpti-porous-cage/print/proximal-14mm.png) | D40 | the full-width cap, two rows of slotted ears, a window in the medial plate and the porous body; strut size and pore clearing (the lattice is representative) |
| 11 | [Dresden laser-sintered aluminum proton ridge filter](uptd-dresden-laser-sintered-aluminum-proton-ridge-filter/RECONSTRUCTION.md) | B | in use on UPTD's experimental proton beamline since 2016 | [two-ridge strip, 10 x 60 x 16.4 mm](uptd-dresden-laser-sintered-aluminum-proton-ridge-filter/print/two-ridge-strip.png) | T3, lying on its side | two ridges of 50 steps each (0.27 mm tall, 4.2 mm down to 0.1 mm wide) in the build plane, in aluminum as the original |
| 12 | [Marburg 316L 2D proton range modulator](marburg-thm-truprint1000-316l-2d-proton-range-modulator/RECONSTRUCTION.md) | B | prototype measured in a proton beam (2020-2021): within 4 % of Monte Carlo | [pin-field disk, 34 mm across, 9.9 mm tall](marburg-thm-truprint1000-316l-2d-proton-range-modulator/print/pin-field-34mm.png) | D40 or T3 | about 100 pyramid pins 8.9 mm tall on a 3 mm pitch, 0.49 mm flat tips and 0.54 mm grooves at the foot, in 316L as the original |

Also cut and ready: the distal 100 mm of the [Toolcraft/IFW internally cooled bone drill](toolcraft-ifw-bone-drill-internal-cooling/print/distal-100mm.png)
(100 x 6 x 6 mm lying flat on T3, 316L as the original; grade C since 2026-12-18, with its 6 mm bit stated and its
length scaled from the maker's photo). Its two 1.2 mm channels follow the helix and join behind the point in a closed
loop with no outlet near the tip, so whether the powder can be cleared out through the cut end is the test. Also the
[PoliMi lightweight trial femoral stem's distal 14 mm](polimi-binder-jet-17-4ph-lightweight-trial-femoral-stem/print/distal-14mm.png)
(14 x 18 x 18 mm on D40 or D25; grade C): the ogive tip, its three 11.5 x 4 mm powder openings and the 2 mm wall with
three 1.6 mm ribs, a binder-jet 17-4PH design that FT-1 can make in 17-4PH. And
[BAK Kohler's grasping tool head #1](bak-kohler-equine-molar-extraction-forceps-bj-tool-heads/print/whole-head.png)
(31 x 17 x 12.1 mm on D40, teeth up; grade C): a serial binder-jet 17-4PH jaw insert for equine extraction forceps,
with 13 rows of 1.1 mm pyramid teeth, the feature that was slow to machine. And 24 building blocks of
[ETH Zurich's 17-4PH continuum mechanism at 3x scale](ethz-micro-lpbf-17-4ph-compliant-continuum-mechanism/print/segment-24bb-x3.png)
(16.8 x 7.7 x 7.7 mm on its side; grade C): the original's 80 um beams are below FT-1's limits, but at 3x its 0.24 mm
beams and 0.54 mm wire holes test the same self-supporting ring design. Then the
[Sonova Phonak Virto B-Titanium shell](sonova-phonak-virto-b-titanium-shell/print/whole-shell.png) (9.7 x 7.0 x 18 mm on
D25; a 0.2 mm wall on a serial product, grade D because the outline is a mean ear canal) and a
[Philips tungsten CBCT grid piece](philips-tungsten-2d-antiscatter-grid-cbct/print/lateral-end-25mm.png) (24 x 25 x 10 mm;
0.1 mm focused septa on a 2 mm pitch, grade B).

Two parts from the second gap-fill search were cut on 2026-12-18 as well:

- the [Glasgow DMLS Ti-6Al-4V folded ultrasonic front mass](glasgow-dmls-ti64-planar-twice-folded-ultrasonic-bone-cutter/print/whole-front-mass.png)
  (26.5 x 10 x 10 mm, lying on its side on T3 or D40; grade C). Its five pillars are separated by stated 0.5 mm
  gaps, at FT-1's limit for open channels, and the paper reports that the DMLS original cracked at the gaps' curved
  surfaces, so the as-built gap surface is the thing to inspect.
- the [Endocon endoCupcut 17-4PH cup-extraction blade](endocon-weber-kp-endocupcut-17-4ph-acetabular-cup-extraction-blade/print/whole-blade.png)
  (57.5 x 8 x 23.5 mm lying on its side on T3; the long 54 mm insert). It is grade D: the alloy, the printer and the
  sizes are stated, and the maker's catalog shows its form (a pinned block carrying a hook-shaped blade curved in two
  directions), but not its section. It is a serial product printed in 17-4PH, one of FT-1's steels, so it is a quick
  check of curved thin steel against distortion.

One more 5 mm instrument part was cut on 2026-12-18: the jaw of the
[TU Delft 2-DOF laparoscopic gripper](tudelft-bite-printed-2dof-laparoscopic-gripper/print/whole-jaw.png)
(24.3 x 5.0 x 5.0 mm lying on its side on T3 or D40; grade B, drawn from the dimensioned drawing in the thesis' appendix).
Its 0.5 mm teeth, the 0.4 mm layer that carries the egg-shaped cable guide and the 0.3 mm waves of its helical gear
were all designed so that mass finishing could polish them, which makes it a test of both FT-1's small features and
the finishing step after it. The thesis printed its jaws at 20 or 60 degrees to the plate in 316L.

A radionuclide-production part was cut on 2026-12-18 too: INFN Legnaro's
[LPBF copper helix heat-sink mockup](infn-lnl-laramed-lpbf-pure-copper-helix-heat-sink-mockup/print/whole-mockup.png)
(19.35 x 18 x 6 mm lying flat on D40 or T3; grade B, every main dimension stated in a CC BY paper). Its 11 channels of
2.8 mm each hold a printed 0.5 mm cross that turns half a turn along the channel, so whether the powder clears from the
44 helical sub-channels is the test. The original is pure copper for a cyclotron target that makes medical
radionuclides; FT-1 would print the geometry in one of its alloys.

A second cyclotron-target part was cut the same day: Sir Charles Gairdner Hospital's
[SLM A357 solid target holder](scgh-perth-a357-slm-cyclotron-solid-target-holder/print/front-head-10.9mm.png)
(grade C, scaled from the CC BY paper's section drawing against the 10 mm collimator and the 15 mm target foil it
shows). The whole holder is 83 mm long, so the piece is the front 10.9 mm of its 33.6 mm head, standing on its cut face
on D40 or T3: the target pocket, eleven 0.3 mm fins with 0.55 mm passages in a slot behind the target, and the ends of
both 45 degree water channels. Where the fins sit is inferred from the paper's photo of them, but they are what the
paper found rough and partly blocked in the SLM A357 original, and FT-1 prints aluminum.

A veterinary implant was cut as well: the
[canine trochlear ridge prosthesis](nicetto-trumpf-truprint2000-ti64-canine-trochlear-ridge-prosthesis/print/whole-trp.png)
(18.5 x 11.3 x 2.0 mm lying on its side on D25; grade C, scaled from the paper's lateral view against the 0.7 mm holes
it states). Its press-fit plate is 0.5 to 1 mm thick depending on the dog's size, with 0.7 mm holes on a 1.6 mm pitch,
so three copies at 0.5, 0.75 and 1 mm would bracket FT-1's thin-wall limit on a real implant shape. The original is
Grade 5 titanium from a TruPrint 2000, implanted 60 times in 48 dogs.

Two orthodontic brackets were added on 2026-12-18 and are cut and ready as whole pieces. Both slots are stated, and
the first has a published as-printed benchmark, so either is a quick first test of FT-1's slot accuracy:

- the [FastForm DeskFab X1 premolar bracket](fastform-deskfab-x1-slm-cocr-personalized-bracket-invitro/print/whole-bracket.png)
  (grade C, 5.0 x 2.7 x 4.7 mm on any bed; the pad and body scaled from the paper's design figure against the slot).
  Its slot is 0.48 x 0.66 mm and 2.00 mm long. The study printed 36 of them in CoCr
  at 50 um layers, standing at 90 degrees with the lateral surface down, and measured the slots at 0.421 +- 0.032 mm
  high, 12 % under the design. A plate of these brackets printed the same way and measured the same way gives a direct
  comparison with that result.
- the [double-slotted lingual bracket](nguyen-slm-cocr-customized-double-slot-lingual-bracket/print/whole-bracket.png)
  (grade D, 6.0 x 3.5 x 5.0 mm on any bed). It has two 0.457 x 0.635 mm slots at right angles on a 0.4 mm curved base,
  printed near 90 degrees with no supports on the base, as the case report did.

## Every cut piece

All 28 pieces cut so far, sorted by grade, with the beds each fits at full size (read from each piece's
`print/<piece>.json` on 2026-12-18; sizes in mm as cut, full size unless noted). The STEP and STL files are in the
draft release's zip.

| Part | Grade | Piece | Size (mm) | Fits full size on | Alloy |
|---|---|---|---|---|---|
| [SLM CoCr Akers clasp with occlusal rest and holding bar, lower first...](bego-wirobond-slm-akers-clasp/RECONSTRUCTION.md) | B | [whole-clasp](bego-wirobond-slm-akers-clasp/print/whole-clasp.png) | 12.6 x 12.4 x 32.1 | D40 | CoCr |
| [SLM CoCr band-and-loop space maintainer on a maxillary first...](chosun-slm-cocr-band-and-loop-space-maintainer/RECONSTRUCTION.md) | B | [whole-appliance](chosun-slm-cocr-band-and-loop-space-maintainer/print/whole-appliance.png) | 17.6 x 12.1 x 4 | T3, D40, D25 | CoCr |
| [DMLS CoCr molar crown coping](eos-cocr-sp2-dmls-molar-coping/RECONSTRUCTION.md) | B | [whole-coping](eos-cocr-sp2-dmls-molar-coping/print/whole-coping.png) | 10.6 x 10.6 x 5.1 | T3, D40, D25 | CoCr |
| [DMLS CoCr three-unit posterior bridge framework, maxillary first...](eos-sp2-dmls-3-unit-fdp-framework/RECONSTRUCTION.md) | B | [whole-framework](eos-sp2-dmls-3-unit-fdp-framework/print/whole-framework.png) | 22.6 x 9.6 x 6.4 | T3, D40 | CoCr |
| [LPBF pure copper helix heat-sink mockup for a high-current cyclotron...](infn-lnl-laramed-lpbf-pure-copper-helix-heat-sink-mockup/RECONSTRUCTION.md) | B | [whole-mockup](infn-lnl-laramed-lpbf-pure-copper-helix-heat-sink-mockup/print/whole-mockup.png) | 19.4 x 18 x 6 | T3, D40 | pure copper |
| [Laser-melted 316L 2D range modulator for scanned proton therapy, 19...](marburg-thm-truprint1000-316l-2d-proton-range-modulator/RECONSTRUCTION.md) | B | [pin-field-34mm](marburg-thm-truprint1000-316l-2d-proton-range-modulator/print/pin-field-34mm.png) | 34 x 34 x 9.9 | T3, D40 | 316L |
| [Philips-printed focused pure-tungsten 2D anti-scatter grid R12P2 for...](philips-tungsten-2d-antiscatter-grid-cbct/RECONSTRUCTION.md) | B | [lateral-end-25mm](philips-tungsten-2d-antiscatter-grid-cbct/print/lateral-end-25mm.png) | 24 x 25 x 10 | T3, D40 | W |
| [Monolithic SLM CoCr coping with integrated bracket](sisma-mysint100-cocr-monolithic-bracket-crown/RECONSTRUCTION.md) | B | [whole-pair](sisma-mysint100-cocr-monolithic-bracket-crown/print/whole-pair.png) | 22.8 x 11.7 x 10.9 | T3, D40 | CoCr |
| [Jaw (gripper 1) of an SLM 2-DOF laparoscopic gripper with a...](tudelft-bite-printed-2dof-laparoscopic-gripper/RECONSTRUCTION.md) | B | [whole-jaw](tudelft-bite-printed-2dof-laparoscopic-gripper/print/whole-jaw.png) | 24.3 x 5 x 5 | T3, D40 | 316L stainless steel |
| [Laser-sintered aluminum ridge filter, 24 ridges x 50 steps, for the...](uptd-dresden-laser-sintered-aluminum-proton-ridge-filter/RECONSTRUCTION.md) | B | [two-ridge-strip](uptd-dresden-laser-sintered-aluminum-proton-ridge-filter/print/two-ridge-strip.png) | 10 x 60 x 16.4 | T3 | AlSi10Mg |
| [Western University focused 2D anti-scatter grid, cobalt-chrome](western-u-cocr-focused-2d-antiscatter-grid/RECONSTRUCTION.md) | B | [corner-20mm](western-u-cocr-focused-2d-antiscatter-grid/print/corner-20mm.png) | 20 x 20 x 10 | T3, D40 | CoCr |
| [SLM tungsten parallel-hole gamma-camera collimator, 1380 hexagonal holes](wolfmet-icr-slm-tungsten-hexagonal-parallel-hole-collimator/RECONSTRUCTION.md) | B | [center-34mm](wolfmet-icr-slm-tungsten-hexagonal-parallel-hole-collimator/print/center-34mm.png) | 34 x 34 x 10 | T3, D40 | W |
| [Equine molar extraction forceps, grasping tool head #1](bak-kohler-equine-molar-extraction-forceps-bj-tool-heads/RECONSTRUCTION.md) | C | [whole-head](bak-kohler-equine-molar-extraction-forceps-bj-tool-heads/print/whole-head.png) | 31 x 17 x 12.1 | D40 | 17-4PH |
| [Micro-LPBF 17-4PH compliant continuum mechanism](ethz-micro-lpbf-17-4ph-compliant-continuum-mechanism/RECONSTRUCTION.md) | C | [segment-24bb-x3](ethz-micro-lpbf-17-4ph-compliant-continuum-mechanism/print/segment-24bb-x3.png) (at 3x) | 16.8 x 7.7 x 7.7 | T3, D40, D25 | 17-4PH |
| [Personalized second-premolar bracket printed by SLM in CoCr](fastform-deskfab-x1-slm-cocr-personalized-bracket-invitro/RECONSTRUCTION.md) | C | [whole-bracket](fastform-deskfab-x1-slm-cocr-personalized-bracket-invitro/print/whole-bracket.png) | 5 x 2.7 x 4.7 | T3, D40, D25 | CoCr |
| [DMLS Ti-6Al-4V planar twice-folded front mass of a miniature...](glasgow-dmls-ti64-planar-twice-folded-ultrasonic-bone-cutter/RECONSTRUCTION.md) | C | [whole-front-mass](glasgow-dmls-ti64-planar-twice-folded-ultrasonic-bone-cutter/print/whole-front-mass.png) | 26.5 x 10 x 10 | T3, D40 | Ti-6Al-4V |
| [3D Medical equine cervical plate and cage](grosbois-3d-medical-racehorse-cervical-plate-and-cage/RECONSTRUCTION.md) | C | [screw-end-block](grosbois-3d-medical-racehorse-cervical-plate-and-cage/print/screw-end-block.png) | 18.1 x 26 x 12.6 | D40 | Ti-6Al-4V |
| [Patient-specific porous titanium radius endoprosthesis](massey-ram-great-dane-titanium-radius-implant/RECONSTRUCTION.md) | C | [porous-slice-14.4mm](massey-ram-great-dane-titanium-radius-implant/print/porous-slice-14.4mm.png) | 14.4 x 22 x 20 | D40 | Ti-6Al-4V |
| [Canine trochlear ridge prosthesis](nicetto-trumpf-truprint2000-ti64-canine-trochlear-ridge-prosthesis/RECONSTRUCTION.md) | C | [whole-trp](nicetto-trumpf-truprint2000-ti64-canine-trochlear-ridge-prosthesis/print/whole-trp.png) | 18.5 x 11.3 x 2 | T3, D40, D25 | Ti-6Al-4V |
| [Lightweight hollow trial femoral stem, 18 mm size, shorter of the...](polimi-binder-jet-17-4ph-lightweight-trial-femoral-stem/RECONSTRUCTION.md) | C | [distal-14mm](polimi-binder-jet-17-4ph-lightweight-trial-femoral-stem/print/distal-14mm.png) | 14 x 18 x 18 | D40, D25 | 17-4PH |
| [TTA RAPID cage, size 9/16](rita-leibinger-tta-rapid-cpti-porous-cage/RECONSTRUCTION.md) | C | [proximal-14mm](rita-leibinger-tta-rapid-cpti-porous-cage/print/proximal-14mm.png) | 20 x 16 x 14 | D40 | CP-Ti |
| [SLM A357 aluminum solid target holder for an IBA Cyclone 18/18 cyclotron](scgh-perth-a357-slm-cyclotron-solid-target-holder/RECONSTRUCTION.md) | C | [front-head-10.9mm](scgh-perth-a357-slm-cyclotron-solid-target-holder/print/front-head-10.9mm.png) | 10.9 x 33.6 x 33.6 | T3, D40 | A357 cast aluminum alloy |
| [Internally cooled 6 mm surgical bone drill](toolcraft-ifw-bone-drill-internal-cooling/RECONSTRUCTION.md) | C | [distal-100mm](toolcraft-ifw-bone-drill-internal-cooling/print/distal-100mm.png) | 100 x 6 x 6 | T3 | 316L |
| [Ti6Al4V tip jaws (active and return electrodes) of a 3D-printed...](tudelft-bite-steerable-bipolar-grasper-ti6al4v-tip-jaws/RECONSTRUCTION.md) | C | [whole-jaws](tudelft-bite-steerable-bipolar-grasper-ti6al4v-tip-jaws/print/whole-jaws.png) | 12 x 5 x 4.6 | T3, D40, D25 | Ti-6Al-4V |
| [3.5 mm DCP ulnar shortening osteotomy instrument set: main jig with...](tvgh-itri-uso-system-3p5mm-dcp-main-jig-cutting-blocks/RECONSTRUCTION.md) | C | [whole-jig-and-block](tvgh-itri-uso-system-3p5mm-dcp-main-jig-cutting-blocks/print/whole-jig-and-block.png) | 76 x 36.4 x 10.5 | T3 | 316L |
| [endoCupcut 17-4PH acetabular cup extraction blade insert](endocon-weber-kp-endocupcut-17-4ph-acetabular-cup-extraction-blade/RECONSTRUCTION.md) | D | [whole-blade](endocon-weber-kp-endocupcut-17-4ph-acetabular-cup-extraction-blade/print/whole-blade.png) | 57.5 x 8 x 23.5 | T3 | 17-4PH |
| [Customized double-slotted lingual bracket, upper central incisor...](nguyen-slm-cocr-customized-double-slot-lingual-bracket/RECONSTRUCTION.md) | D | [whole-bracket](nguyen-slm-cocr-customized-double-slot-lingual-bracket/print/whole-bracket.png) | 6 x 3.5 x 5 | T3, D40, D25 | CoCr |
| [Sonova Phonak Virto B-Titanium custom hearing-aid shell](sonova-phonak-virto-b-titanium-shell/RECONSTRUCTION.md) | D | [whole-shell](sonova-phonak-virto-b-titanium-shell/print/whole-shell.png) | 9.7 x 7 x 18 | T3, D40, D25 | Ti-6Al-4V ELI |

## Why these twelve

1. **EOS CobaltChrome SP2 molar coping.** The simplest real dental part and the best documented: the study
   (Ullattuthodi et al. 2017, [doi:10.4103/jips.jips_88_17](https://doi.org/10.4103/jips.jips_88_17)) states the
   turned die (10 and 8 mm diameters, 5 mm tall), the 0.5 mm coping and the 50 um cement space, so the model is
   grade B. Laser-melted CoCr copings like it are routine production in dental labs. Printed on FT-1 it gives a direct
   marginal-gap comparison against the published DMLS and cast copings (110 and 106 um).
2. **EOS SP2 three-unit bridge.** The next step up from a coping: two abutment copings and a pontic joined by
   connectors. Fit studies measure how much the span distorts, which is what thermal stress in a small machine
   would change.
3. **BEGO Wirobond C+ Akers clasp.** The clasp is the part of a partial denture that flexes every time it goes in
   and out, and the arm tapers to a 0.8 x 1.6 mm half-round tip (stated in the study, grade B). It tests a thin,
   tapering cantilever printed lying down.
4. **Band-and-loop space maintainer.** A whole orthodontic appliance at under 18 mm: a 0.5 mm band with a stated
   0.06 mm cement space and a 1.0 mm wire loop, a free-standing thin loop that must not sag.
5. **Sisma Mysint100 bracket crowns.** A coping with the orthodontic bracket and tube printed on as one piece. The
   0.022 in archwire slot (0.56 mm) is a standard dimension that a gauge pin checks, which makes it the cleanest
   slot-accuracy test in the field.
6. **TU Delft bipolar grasper jaws.** A complete instrument tip at 12 mm: printed jaws with 1 mm teeth, a cable
   slot and an axle bore, ex vivo tested in the original Ti-6Al-4V. Several fit on the D25 sleeve per build.
7. **TVGH/ITRI ulnar-shortening jig.** The one part here that was 316L originally (FT-1's second powder), and a
   piece whose function is dimensional: two 1.2 mm saw slots on a 60 deg face set the osteotomy angle and the
   amount of shortening. Slot width, slot angle and flatness after removal from the plate are the checks.
8. **Western University CoCr anti-scatter grid.** Focused 0.1 mm septa on a 1.1 mm pitch, stated in the paper
   (grade B; the printed septa measured 101 +- 16 um). This is below FT-1's estimated wall limit on purpose: it finds the thinnest wall FT-1 can hold, and
   it is the geometry that only AM can make (septa that all lean toward the X-ray focus).
9. **Wolfmet/ICR tungsten collimator.** The best-documented imaging part (grade B, 0 of 8 dimensions estimated):
   hexagonal holes 10 mm deep between 0.2 mm septa. Powder removal from deep, narrow cells is the test.
10. **TTA RAPID cage.** A serial product with a large installed base and a porous body, and the part closest to
    an anchor campaign ([ANCHORS.md](ANCHORS.md), anchor 3). The outer shape is grade C: the maker's
    width-and-depth diagram, whose arrows are in the 9/16's ratio within 1 %, is scaled by the stated depth, which
    gives a 23.9 mm tall cage with a full-width cap, a wedge body, a curved lateral face and three pairs of slotted
    ears. The lattice is still representative (the cell size is not published), so the print tests the lattice and
    shell rather than replicating the maker's cells. The whole cage is too tall for FT-1's 15 mm builds, so the
    piece is its proximal 14 mm (or the whole cage at 0.9 scale).
11. **Dresden aluminum ridge filter.** Added on 2026-12-18 from the seventh Edison search. It is the passive
    beam modulator of University Proton Therapy Dresden's double-scattering nozzle, laser sintered in aluminum by
    techno-plastic and in use since 2016 (Helmbrecht et al. 2016,
    [doi:10.1088/1748-0221/11/11/T11001](https://doi.org/10.1088/1748-0221/11/11/T11001); read in HZDR's
    [open manuscript copy](https://www.hzdr.de/publications/Publ-23691)). The paper states the 120 mm ridged area,
    the 3.0 mm base, the 13.4 mm ridges, their 5 mm width and 50 steps, and plots one ridge's step profile, which is
    digitized here (grade B). It is the only part in this field in FT-1's first powder. The whole filter is 16.4 mm
    tall, over every FT-1 bed, so the piece is a 60 mm strip of two ridges lying on its side, which puts the steps
    in the build plane. The crest narrows below FT-1's wall limit, as it must have on the original.
12. **Marburg 316L range modulator.** The 2D modulator of Simeonov et al. 2021
    ([doi:10.1016/j.zemedi.2020.06.008](https://doi.org/10.1016/j.zemedi.2020.06.008), reprinted in the open
    [thesis](https://doi.org/10.17192/z2024.0170)): 19 x 19 pyramid pins on a 3 mm pitch, scaled to 8.9 mm tall by
    316L's stopping power, built in about 7 h on a TRUMPF TruPrint 1000. The paper states every size but the
    positioning bars and plots the pin profile (grade B). The measured dose agreed with Monte Carlo to 4 %, and the
    authors put the distal-edge error down to the printer, so pin accuracy is the measured quantity. A 34 mm disk of
    the pin field fits the D40 plate; FT-1's 76 um spot is close to the 0.49 mm tips and 0.54 mm grooves.

## Not on the list, and why

- **Full-arch frameworks and expanders** (the RPD frameworks, palatal expanders, Herbst appliances, implant
  suprastructures) are mostly grade D and wider than the D40 plate; print a full-size half or a reduced copy.
- **Long instruments** (forceps, clamps and the microforceps) are longer than T3 or grade D; their tips and jaws are
  the pieces worth printing (the femoral trial stem's tip and the bone drill's fluted end are cut above).
- **Veterinary plates and endoprostheses** are patient-specific and grade D.
