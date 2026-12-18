# Ten energy reference parts to print first on FT-1

Issue 578. These are the ten reconstructions in [`catalog.md`](catalog.md) that we'd print first on FT-1
([`desktop-lpbf/fast-track/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/desktop-lpbf-fast-track/desktop-lpbf/fast-track)).
Each one is a real energy part that is in service, in an engine or field trial, or rig-tested. Each piece fits an
FT-1 bed at full size and carries the feature that makes its part hard to make: in-wall cooling channels, film holes,
fuel galleries in a swirler, microchannels or a thin-walled flow field.

The pieces are already cut out of the models by [`make_print_sections.py`](make_print_sections.py)
(`python make_print_sections.py <slug>` after the part's build). Each part's `print/` folder has a preview PNG and a
JSON record of the fit. The pieces' STEP and STL files are in the zip on the draft release `reference-parts-energy`
(linked from the [README](README.md)), not in git. The cut faces are flat and open any channels they cross, which
also lets the powder out.

**Grades.** Four of these models are grade B, built from dimensions stated in an open paper, thesis or report: the
UTK/ORNL bipolar plate, the Stuttgart injector, the UMD heat exchanger and the UC Davis/CMU heat exchanger, so their
pieces test the published geometry itself. Two are grade C: the Dow impeller (scaled from photos with a stated diameter) and the McGill
injectors (layout measured from the paper's dimensioned rig figure). The rest are grade D: the shape is a plausible
part of its class, sized from a stated envelope, so their pieces test whether FT-1 can make that class of feature at
that size, not the maker's exact geometry. Each part's `RECONSTRUCTION.md` says what is stated and what is guessed.

**Materials.** FT-1's first powder is AlSi10Mg and its second is 316L. Only the UTK/ORNL bipolar plate was made in
316L; the others were nickel superalloys, Alloy 718 or 625, Haynes 282 or Ti-6Al-4V. Printed in AlSi10Mg or 316L,
the pieces test the geometry (resolution, overhangs, powder removal, distortion), not the real part's strength or
temperature capability.

**Beds** (from `refpart.py`, with a 2 mm margin at each edge): the T3 plate is 112 x 51 mm with 11 mm builds; the D40
plate is 39.8 mm across with 15 mm builds. The FT-1 thresholds are our estimates from the 76 um spot and common LPBF
practice, not FT-1 measurements: a wall under 0.4 mm is near the limit and under 0.2 mm is below it; a channel under
0.8 mm is near the limit and under 0.4 mm is below it.

| # | Part | Grade | Status | Piece (full size) | Bed | What it tests |
|---|---|---|---|---|---|---|
| 1 | [UTK/ORNL LPBF 316L PEM electrolyzer bipolar plate](utk-ornl-lpbf-316l-pem-electrolyzer-bipolar-plate/RECONSTRUCTION.md) | B | cell-tested prototype (2017-2018) | [flow field, 46 x 46 x 5.4 mm](utk-ornl-lpbf-316l-pem-electrolyzer-bipolar-plate/print/flow-field-46mm.png) | T3 | the stated plate and 1 mm channels with the photographed 1.57 mm pitch and Z-type slots, in 316L, the original's alloy and FT-1's second powder; flatness of a thin plate |
| 2 | [Stuttgart micro-tube fuel injector](stuttgart-am-micro-injector-porous-pilot/RECONSTRUCTION.md) | B | rig test (2025) | [injector tip, 5.6 x 5 x 15 mm](stuttgart-am-micro-injector-porous-pilot/print/tip-15mm.png) | D40 | the paper's 19 micro-tubes (0.2 mm walls, 0.4 mm bores) with 342 holes of 250 um, printed upright as the original: below FT-1's limits, a resolution and powder-removal benchmark |
| 3 | [Siemens SGT-600/700/800 DLE burner](siemens-sgt-600-700-800-am-dle-burner/RECONSTRUCTION.md) | D | serial production; field-validated from 2017 | [swirler sector, 44.9 x 44 x 11 mm](siemens-sgt-600-700-800-am-dle-burner/print/swirler-sector-11mm.png) | T3 | the back plate's fuel gallery and the roots of two hollow swirl vanes with fuel bores: closed internal passages |
| 4 | [Siemens SGT-800 vane 1](siemens-sgt-800-am-vane-1/RECONSTRUCTION.md) | D | full-load engine validation (2023) | [airfoil slice, 66.4 x 57.8 x 11 mm](siemens-sgt-800-am-vane-1/print/airfoil-slice-11mm.png) | T3 | in-wall cooling channels just under the hot surface, the central cavity and a thin trailing edge |
| 5 | [Baker Hughes NovaLT12 stage-1 nozzle sector](baker-hughes-novalt12-am-s1n-nozzle-sector/RECONSTRUCTION.md) | D | field trial in a commercial engine (over 20,000 h by 2023) | [mid-span slice, 46 x 54.6 x 11 mm](baker-hughes-novalt12-am-s1n-nozzle-sector/print/midspan-slice-11mm.png) | T3 | hollow airfoil walls, the cooling cavity and 0.6 mm film holes (near the limit) |
| 6 | [McGill/NRC premix-micromix hydrogen injector](mcgill-nrc-premix-micromix-h2-injector-array/RECONSTRUCTION.md) | C | rig test (2024) | [exit-wall segment, 8.8 x 22.7 x 14.5 mm](mcgill-nrc-premix-micromix-h2-injector-array/print/exit-wall-14mm.png) | D40 | a hydrogen injector's micromix gallery, 0.6 mm jets and feed passage in IN625, the feature behind anchor 1 in [ANCHORS.md](ANCHORS.md); the layout is measured from the paper, the hole sizes are plausible |
| 7 | [Dow Tarragona Ti-6Al-4V vacuum pump impeller](dow-tarragona-ti64-vacuum-pump-impeller/RECONSTRUCTION.md) | C | installed (plant trial, 2022) | [rim sector, 57 x 46 x 10.5 mm](dow-tarragona-ti64-vacuum-pump-impeller/print/rim-sector-11mm.png) | T3 | the outer disc with vane roots and tips: thin standing vanes and their fillets |
| 8 | [UMD Alloy 718 manifold-microchannel heat exchanger](umd-in718-manifold-microchannel-hx/RECONSTRUCTION.md) | B | rig test (600 C) | [core slab, 66 x 47 x 10.5 mm](umd-in718-manifold-microchannel-hx/print/core-slab-11mm.png) | T3 | the dissertation's 0.165-0.18 mm fins (leaning 45 degrees on the hot side) and 0.34-0.39 mm channels under a tapered manifold, below FT-1's expected limits: a resolution and powder-removal test, open at both cut faces |
| 9 | [GE GT13E2 first-stage heat shield (Berlin-Mitte)](ge-gt13e2-amp-first-stage-stator-heat-shield/RECONSTRUCTION.md) | D | in service (June 2018) | [mid-axial slab, 20 x 103.3 x 11 mm](ge-gt13e2-amp-first-stage-stator-heat-shield/print/midaxial-slab-11mm.png) | T3 | the cooling cavity, hot wall and effusion holes of a printed hot-gas-path part |
| 10 | [UC Davis/CMU molten-salt to sCO2 primary heat exchanger](ucdavis-cmu-molten-salt-sco2-primary-hx/RECONSTRUCTION.md) | B | rig test (four printed units, 2024) | [two plates, 50 x 46 x 7.4 mm](ucdavis-cmu-molten-salt-sco2-primary-hx/print/two-plates-50x46.png) | T3 | the report's 1.2 mm pins in closed 1.8 mm sCO2 channels between 0.5 mm walls, and the 45 degree salt-side struts: about 940 pins that must clear of powder through the cut edges |

Also cut and ready: the [Sandia fractal CSP receiver tube slice](sandia-fractal-csp-receiver-prototypes/print/tube-slice-11mm.png)
(44.2 x 19.9 x 11 mm on T3, now grade C: five 11.76 mm tubes with 1 mm walls; on-sun tested by 2015) and the [Liburdi laser-DED blade tip region](liburdi-laser-ded-igt-blade-tip-repair/print/tip-region-11mm.png)
(55.6 x 35.1 x 10.5 mm on T3; squealer rim, tip cap and cooling holes of a production repair), and the [GE binder-jet
core cross-slice](ge-research-binder-jet-sco2-recuperator/print/cross-slice-11mm.png) (45.3 x 39.2 x 11 mm on T3, grade C: the stated 39.19 mm
hexagon and 0.75 mm walls around 1.8 mm channels; a binder-jet part, so LPBF is a stand-in), and the [Shell / Bonney Forge
gate valve run slab](shell-bonney-forge-gate-valve-1p5-in-class150/print/run-slab-11mm.png) (107.5 x 47 x 11 mm on T3, grade C: flange, hub, bore and
chamber wall of the CE-marked 316L body, in FT-1's second powder).

Cut on 2026-12-18 from the parts added that day (all grade D, so they test a class of feature, not the maker's
geometry):

| Part | Status | Piece (full size) | Bed | What it tests |
|---|---|---|---|---|
| [Siemens Energy HYFLEXPOWER SGT-400 hydrogen burner](siemens-energy-hyflexpower-sgt-400-am-hydrogen-burner/RECONSTRUCTION.md) | engine demonstration on 100% hydrogen (2023) | [pilot-face slab, 104 x 46 x 11 mm](siemens-energy-hyflexpower-sgt-400-am-hydrogen-burner/print/pilot-face-slab-11mm.png) | T3 | sixteen 0.8 mm radial cooling channels under the pilot face, at the edge of FT-1's estimated limit, with their feed and outlets |
| [Baker Hughes fluid analysis tool filter screen](baker-hughes-fluid-analysis-tool-filter-screen/RECONSTRUCTION.md) | in service (2016) | [whole screen, 16 x 16 x 2 mm](baker-hughes-fluid-analysis-tool-filter-screen/print/whole-screen.png) | D25, D40 or T3 | 0.30 mm openings between 0.10 mm walls, below FT-1's estimated limits: shows where walls merge or openings close |
| [Baker Hughes formation testing buffer tube](baker-hughes-formation-testing-buffer-tube/RECONSTRUCTION.md) | production (from 2016) | [coil length, 14.5 x 22 x 17 mm](baker-hughes-formation-testing-buffer-tube/print/coil-length-14mm.png) | D40 | an enclosed 2 mm helical channel that must be cleared of powder before heat treatment (the source's own warning) |
| [Siemens Energy SGT-600 HybridTech blade tip](siemens-energy-sgt-600-hybridtech-lpbf-blade-tip-repair/RECONSTRUCTION.md) | first hybrid blades with integrated cooling (2021) | [printed tip, 42.1 x 28.9 x 11 mm](siemens-energy-sgt-600-hybridtech-lpbf-blade-tip-repair/print/printed-tip-11mm.png) | T3 | a thin cooled tip cap with a 0.8 mm channel and a squealer rim; registering on a cast stub would need a fixture |
| [Halliburton hydraulic manifold (test valve)](halliburton-hydraulic-manifold-test-valve/RECONSTRUCTION.md) | development (2016) | [mid-plane slab, 84 x 46 x 11 mm](halliburton-hydraulic-manifold-test-valve/print/passage-slab-11mm.png) | T3 | curved 2.5 mm hydraulic passages that replace cross-drilled holes |
| [Equinor Troll A lifeboat diesel nozzle holder](equinor-troll-a-in718-lifeboat-diesel-nozzle/RECONSTRUCTION.md) | delivered to the platform (2020) | [axial slab, 11 x 31.5 x 85 mm](equinor-troll-a-in718-lifeboat-diesel-nozzle/print/passage-slab-11mm.png) | T3 | a 2.5 mm offset fuel passage, side inlet and spring chamber of an obsolete spare in Inconel 718 |
| [KSB / EAM Göttingen condensate pump impeller](ksb-eam-goettingen-condensate-pump-impellers/RECONSTRUCTION.md) | installed (2020) | [rim slab, 50 x 11 x 45.5 mm](ksb-eam-goettingen-condensate-pump-impellers/print/rim-slab-11mm.png) | T3 | the closed passage between hub disc and shroud of a pump impeller; the down-facing shroud is the hard part |

Cut on 2026-12-18 from parts raised to grade B that day:

| Part | Grade | Status | Piece (full size) | Bed | What it tests |
|---|---|---|---|---|---|
| [UC Davis / CMU micro-pin sCO2 receiver panel](cmu-ucdavis-micro-pin-sco2-receiver-panel/RECONSTRUCTION.md) | B | rig test (750 C, 200 bar) | [pin field, 50 x 40 x 4.1 mm](cmu-ucdavis-micro-pin-sco2-receiver-panel/print/pin-field-50x40.png) | T3 | about 500 of the thesis's 1.2 mm pins (0.96 mm gaps) between 0.5 mm plates with the back ribs: a closed 2.1 mm channel that must clear of powder through its cut edges, and a thin plate's flatness |

Cut on 2026-12-18 from parts raised to grade B or C, or added at grade C, that day:

| Part | Grade | Status | Piece (full size) | Bed | What it tests |
|---|---|---|---|---|---|
| [IMI Critical IN718 choke valve trim](imi-critical-in718-choke-valve-cage/RECONSTRUCTION.md) | C | field trial (December 2021), built to API 20S AMSL 3 | [wall slab, 23.5 x 11 x 106.5 mm](imi-critical-in718-choke-valve-cage/print/wall-slab-11mm.png) | T3 | a column of eleven 1 mm outlet holes on the stated 106 x 150 mm trim's photo-scaled barrel, the 2 mm channel and inner ports behind them (plausible), a castellation lug with its U-slot; in Inconel 718 as the original |
| [ORNL/Sandia Auto Indexer vane-motor rotor](ornl-sandia-auto-indexer-vane-motor-rotor/RECONSTRUCTION.md) | C | prototype (dynamometer tests planned, 2021) | [cell slab, 11 x 66 x 34.1 mm](ornl-sandia-auto-indexer-vane-motor-rotor/print/cell-slab-11mm.png) | T3 | the stated 3 in. rotor's vane slots (4.0 x 16.7 mm, scaled from Sandia's figure) and three internal cells sized to the stated half polar moment, cut open at both faces; maraging steel in the original |
| [Saipem/Vallourec WAAM subsea flange, 11 in. API 6A 10,000 psi](waam-subsea-flange-otc-32364/RECONSTRUCTION.md) | B | qualification (2023), DNVGL-ST-B203 AMC 3 | [groove slab, 106 x 11 x 47 mm](waam-subsea-flange-otc-32364/print/groove-slab-11mm.png) | T3 | the BX-158 ring groove (29.2 mm wide, 14.2 mm deep) and the raised-face step from API 6A's table, at full size; how a small machine holds a ring-joint groove's flat bottom and square corners, in steel as the original (A694 F65 class) |
| [Lancaster University SLM 316L PEM fuel-cell bipolar plate](lancaster-slm-316l-pemfc-bipolar-plate/RECONSTRUCTION.md) | C | laboratory prototype (2015), two-cell stack tests | [whole plate, 46 x 46 x 5 mm](lancaster-slm-316l-pemfc-bipolar-plate/print/whole-plate-46mm.png) | T3 | the stated 1 mm square serpentine and 1 mm air ribs on opposite faces of a 5 mm plate, in 316L, the original's alloy; the air grooves face the bed as 1 mm bridges |
| [Chevron/Lincoln Electric hydrogen-furnace header tee](chevron-lincoln-electric-hydrogen-furnace-pressure-components/RECONSTRUCTION.md) | C | installed (2022), API 20S AMSL 3 | [cone-wall slab, 63 x 11 x 47 mm](chevron-lincoln-electric-hydrogen-furnace-pressure-components/print/cone-wall-slab-11mm.png) | T3 | the 44 mm cone wall of the 840 lb Alloy 617 tee at full size, lying on its side: a thick nickel-alloy section to compare with the WAAM original's qualification data, not its bead structure |
| [Baker Hughes topology-optimized compressor impeller](baker-hughes-am-centrifugal-compressor-impeller/RECONSTRUCTION.md) | C | prototype (manufactured by 2020) | [rim window, 11 x 108 x 47 mm](baker-hughes-am-centrifugal-compressor-impeller/print/rim-window-11mm.png) | T3 | the 31 mm exit passage at full size: two 4 mm vanes between the hub disc and the 5 mm shroud, in IN718, the original's alloy; the shroud spans the passage as an overhang |
| [Vallourec WAAM VAM 21 cross-over](vallourec-waam-vam21-crossover-api5c5/RECONSTRUCTION.md) | C | qualification (September 2024) | [box-wall slab, 108 x 11 x 25.6 mm](vallourec-waam-vam21-crossover-api5c5/print/box-wall-slab-11mm.png) | T3 | the 9 5/8 in box wall at full size: the seal-groove stand-in and the first 57 mm of saw-tooth thread (5 mm pitch, 1.7 mm deep, estimated); checks the thread form, not the alloy or WAAM |
| [Vallourec/Weatherford WAAM VIV TTR lifting plug](vallourec-weatherford-viv-ttr-hw-lifting-plug/RECONSTRUCTION.md) | C | in service (delivered before the workover began, late 2021 to January 2022) | [pin-wall slab, 26 x 11 x 108 mm](vallourec-weatherford-viv-ttr-hw-lifting-plug/print/pin-wall-slab-11mm.png) | T3 | the 26 mm pin wall and its photo-scaled 7.9 mm-pitch thread teeth at full size; checks the thread form, not the alloy or WAAM |
| [Vallourec WAAM circulating head (DNV GL AM JIP)](vallourec-dnv-gl-jip-waam-circulating-head/RECONSTRUCTION.md) | C | demonstrator (full-scale part made to raise WAAM's technology readiness; no field use reported) | [cone-wall slab, 105 x 11 x 46 mm](vallourec-dnv-gl-jip-waam-circulating-head/print/cone-wall-slab-11mm.png) | T3 | the step from the 83 mm neck to the 190 mm body at full size: the steep outer cone, the bore step and the 20 mm body wall (bore plausible); a thick-to-thin transition, not the alloy or WAAM |
| [Vallourec WAAM hydroelectric valve sealing ring](vallourec-waam-hydro-valve-sealing-ring/RECONSTRUCTION.md) | C | example part (no installation reported) | [section slice at 0.65x, 35.5 x 11 x 44.2 mm](vallourec-waam-hydro-valve-sealing-ring/print/section-slice-0p65x.png) | T3 | the 900 mm ring's 55 x 68 mm section at 0.65x: the off-center outer groove and the chamfers; the shape, not the 13Cr-4Ni alloy or WAAM |
| [Vallourec WAAM pipeline anchor flange](vallourec-waam-pipeline-anchor-flange/RECONSTRUCTION.md) | C | example part (no installation reported) | [collar slab at 0.35x, 107.8 x 11 x 38 mm](vallourec-waam-pipeline-anchor-flange/print/collar-slab-0p35x.png) | T3 | the 470 mm collar stepping down through the conical hub to the 9.3 mm pipe wall, at 0.35x; the shape, not the X65 steel or WAAM |
| [Vallourec/TotalEnergies WAAM waterbushing](vallourec-totalenergies-waam-waterbushing/RECONSTRUCTION.md) | C | in service (field deployed February 2021) | [wall disc, 35.8 x 35.8 x 15 mm](vallourec-totalenergies-waam-waterbushing/print/wall-disc-d40.png) | D40 | a full-size disc from the body wall with the curved bore surface (bore estimated from the stated mass); a thick steel section, not WAAM |
| [ORNL/Siemens WAAM steam-turbine blade](ornl-siemens-waam-steam-turbine-blade/RECONSTRUCTION.md) | C | prototype (two blades built and machined; NDE by EPRI in 2023) | [mid-span slab at 0.75x, 23.7 x 104 x 11 mm](ornl-siemens-waam-steam-turbine-blade/print/midspan-slab-0p75x.png) | T3 | the 138 mm-chord airfoil section at 0.75x, with its thin edges, in 17-4PH, the original's alloy; the shape, not the WAAM deposit |

## Why these ten

1. **UTK/ORNL bipolar plate.** The only part here printed in 316L, FT-1's second powder, so a print compares
   directly with the published plate (2.0 A/cm2 at 1.779 V and 83.4% efficiency in the UTK/ORNL cell tests). The
   flow field is a thin plate of parallel channels: flatness, channel depth and surface roughness are the measures.
2. **Stuttgart micro-tube injector.** Its top 15 mm fits the D40 plate upright, as the original was printed: 19
   tubes with 0.2 mm walls and 0.4 mm bores carrying 342 holes of 250 um, every size stated in an open (CC BY) paper.
   It is the cleanest resolution and powder-removal test in the energy catalog. (Until 2026-12-18 this entry modeled
   a 24 mm disc with a porous pilot; the paper's printed part is this injector, and the pilot plate's size isn't
   published.)
3. **Siemens DLE burner.** The most-flown printed energy part in the catalog: serial AM burners for the SGT-600,
   700 and 800, field-validated from 2017 (Philippsthal, more than 8,000 h on the first). The swirler sector holds a
   fuel gallery and hollow vane roots with fuel bores, which test closed internal passages and powder removal.
4. **SGT-800 vane 1.** A printed, cooled first-stage vane that completed full-load engine validation in 2023 (anchor
   2 in [ANCHORS.md](ANCHORS.md)). The slice has in-wall cooling channels close to the hot surface, the feature that
   only AM can make and the reason the vane was printed.
5. **NovaLT12 nozzle sector.** Baker Hughes' stage-1 nozzle in a gamma-prime alloy (NP110), with more than
   20,000 h of field trial by 2023. The slice tests hollow airfoil walls and 0.6 mm film holes, near FT-1's limit.
6. **McGill/NRC hydrogen injector.** One of five premix-micromix hydrogen injectors, each printed on its own in IN625
   (rig-tested in 2024). Hydrogen burner tips are anchor 1: this segment of the exit wall checks the small fuel
   passages that set the flame (a gallery in a 3.9 mm wall feeding 0.6 mm jets). The paper gives the layout but not the
   hole sizes, so those are plausible.
7. **Dow vacuum pump impeller.** A printed Ti-6Al-4V impeller installed at Dow's Tarragona site (grade C, scaled
   from photos). The rim sector tests thin standing vanes on a disc, the shape of most printed pump spares.
8. **UMD manifold-microchannel heat exchanger.** A compact heat exchanger core in Alloy 718 with the dissertation's
   0.34-0.39 mm channels and 0.17 mm fins under manifold feeds; the slab is open at both cut faces, so powder removal
   can be checked.
9. **GE GT13E2 heat shield.** One of the first printed hot-gas-path parts in a commercially operated heavy-duty
   turbine (Vattenfall's Berlin-Mitte plant, in service since June 2018). The slab has the cooling cavity and
   effusion holes.
10. **UC Davis/CMU primary heat exchanger.** A Haynes 282 molten-salt to sCO2 exchanger for CSP, four printed units
    of five plate pairs, pressure tested to 200 bar at 720 C. Every core dimension is stated in the project's DOE report:
    the piece holds 1.2 mm pins in 1.8 mm channels between 0.5 mm walls, the geometry of most compact heat exchangers
    in the catalog. (Until 2026-12-18 this entry was listed as NREL/CMU with a plausible core.)
