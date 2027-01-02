# Ten maritime reference parts to print first on FT-1

Issue 574. These are the ten reconstructions in [`catalog.md`](catalog.md) that we'd print first on FT-1
([`desktop-lpbf/fast-track/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/desktop-lpbf-fast-track/desktop-lpbf/fast-track)
in this repo). Each one is a real part that is installed or in service on a ship, was tested aboard one, shipped as a qualified
submarine part, or was printed aboard a ship.
Its geometry comes from a dimensioned drawing or scaled photos (grade B or C, not a guessed envelope), and its piece
fits FT-1's T3 plate at full size, except the two small aluminum parts printed aboard USS *San Diego*, which are
printed whole at 0.93x and 0.75x.

Almost every printed maritime part is far larger than FT-1's beds (most are valve bodies, pump parts and fittings of
100 to 400 mm, and the propellers and crane hooks are meters across). So, unlike the aerospace list, most pieces here
are **full-size 11 mm slabs** cut through the features that make the part hard to cast or machine: seat partitions,
drilled oil galleries, thin vanes and wall transitions. The pieces are already cut out of the models by
[`make_print_sections.py`](make_print_sections.py); each part's `print/` folder has a preview and a JSON record of the
fit, and the STEP and STL are in the release zip (see the [README](README.md#cad-files-step-and-stl)). The cut faces
are flat and open any channels they cross, which also lets the powder out.

**Materials.** FT-1's first powder is AlSi10Mg and its second is 316L. Five of the ten were printed in stainless
steel (#2, #7) or aluminum (#3, #8, #10), so FT-1 can print those pieces in the real part's alloy family. The others
are copper alloys (CuSn10 bronze, 70/30 copper-nickel) and IN625: printed in AlSi10Mg or 316L they test
the geometry (resolution, overhangs, powder removal, distortion), not the real part's strength or seawater
resistance. They are also the alloy targets in [`ANCHORS.md`](ANCHORS.md): CuNi pieces from atomizer powder (anchor 1)
and IN625 and super duplex valve bodies (anchor 2).

**Beds** (from `refpart.py`, with a 2 mm margin at each edge): the T3 plate is 112 x 51 mm with 11 mm builds; the D40
plate is 39.8 mm across with 15 mm builds. The thresholds for fine features are our estimates from the 76 um spot,
not FT-1 measurements: a wall under 0.4 mm is near the limit, and a channel under 0.8 mm is near it. None of these
pieces has a feature that small at full size; their difficulty is size (108 x 47 mm footprints at 11 mm), internal
channels and overhangs.

| # | Part | Grade | Status | Piece (full size unless noted) | Bed | What it tests |
|---|---|---|---|---|---|---|
| 1 | [Bronze cooling-water manifold for a marine diesel (MAN Truck & Bus, Replique)](man-truck-bus-replique-bronze-cooling-water-manifold/RECONSTRUCTION.md) | B | in service; 20 units made (2023) | [mounting flange slice, 47 x 96 x 11 mm](man-truck-bus-replique-bronze-cooling-water-manifold/print/flange-plate-slice.png) | T3 | both bolt lobes, the 25 mm bore and the boss root of a grade B part, so the print can be checked against the drawing's numbers |
| 2 | [Sprayer plate for a de-ballast air compressor, USS *Bataan* (LHD 5)](lhd5-dbac-sprayer-plate/RECONSTRUCTION.md) | C | installed (2023) | [horn and gallery slice, 108 x 47 x 11 mm](lhd5-dbac-sprayer-plate/print/horn-gallery-slice-108x47.png) | T3 | a 5 mm oil gallery, a 4 mm passage and 2 mm spray jets in stainless, the holes the crew had to drill aboard |
| 3 | [Sound-powered phone cap, USS *San Diego* (LPD 22)](lpd22-elemx-sound-powered-phone-cap/RECONSTRUCTION.md) | C | printed aboard (2024) | [whole part at 0.93x, 47 x 47 x 9 mm](lpd22-elemx-sound-powered-phone-cap/print/whole-part-0.93x.png) | T3 | a whole real part printed aboard ship: an 11-lobe scalloped rim, a recessed face and a boss, in an Al-Si alloy like the 4008 wire it was printed from |
| 4 | [Marotta MV286A chilled-water valve body, USS *Sampson* (DDG 102)](marotta-ddg102-mv286a-chilled-water-valve/RECONSTRUCTION.md) | C | installed (2025); the first printed parts with NSNs | [flow-axis slab, 108 x 11 x 47 mm](marotta-ddg102-mv286a-chilled-water-valve/print/flow-axis-slab-108x47.png) | T3 | both bores, the seat tube and partition, and the bowl and block walls of the IN625 body that replaced a sand-cast brass one |
| 5 | [Flushing-water pressure-reducing valve body, Seawolf-class submarine](sib-seawolf-pl30-flushing-water-prv-body/RECONSTRUCTION.md) | C | installed (2026) | [port-axes slab, 99 x 11 x 47 mm](sib-seawolf-pl30-flushing-water-prv-body/print/port-axes-slab-108x47.png) | T3 | the seat partition, the outlet port and the inclined inlet gooseneck of a CuNi body that replaced a casting nobody would make |
| 6 | [Copper-nickel deck drain, USS *Oklahoma* (SSN 802)](hii-nns-gdeb-ssn802-cuni-deck-drain/RECONSTRUCTION.md) | C | installed on a new-construction submarine | [mouth slab, 89 x 11 x 47 mm](hii-nns-gdeb-ssn802-cuni-deck-drain/print/mouth-slab-108x47.png) | T3 | the tilted lip, the funnel wall and the strainer cup with its cross and post: thin walls and overhangs |
| 7 | [Fin stabilizer seal housing, USCGC *Forward* (WMEC 911)](uscg-wmec911-fin-stabilizer-seal-housing/RECONSTRUCTION.md) | C | installed (2025) | [flange arc with two holes, 46 x 107 x 11 mm](uscg-wmec911-fin-stabilizer-seal-housing/print/flange-arc-2-holes.png) | T3 | flatness of a thin, wide ring segment and two countersunk screw holes, in 316L |
| 8 | [Oil scraper for the propeller shaft-line bearings of a French Navy frigate (AddUp)](french-navy-frigate-shaft-bearing-oil-scraper/RECONSTRUCTION.md) | C | tested aboard; AddUp is now a listed supplier | [side-profile slab, 105 x 11 x 47 mm](french-navy-frigate-shaft-bearing-oil-scraper/print/profile-slab-108x47.png) | T3 | the 2.5 mm end wall, the 3 mm web and the R 298.4 convex pad of an aluminum part that replaced a casting, in FT-1's own alloy family |
| 9 | [2-inch copper-nickel tailpiece, the first printed SUBSAFE Level I part (Fairbanks Morse Defense / Hunt Valve)](fmd-hunt-valve-subsafe-level-i-cuni-tailpiece/RECONSTRUCTION.md) | C | shipped as SUBSAFE Level I (Oct 2026), replacing a casting | [flange, land and spigot slab, 62 x 11 x 47 mm](fmd-hunt-valve-subsafe-level-i-cuni-tailpiece/print/flange-land-spigot-slab.png) | T3 | the thick stepped sections (square flange, raised land, spigot wall to the 2-inch bore) of the part that anchors the CuNi case in [`ANCHORS.md`](ANCHORS.md); the first piece to print in CuNi 70/30 from atomizer powder |
| 10 | [Low-pressure air test fitting, USS *San Diego* (LPD 22)](lpd22-elemx-low-pressure-air-test-fitting/RECONSTRUCTION.md) | C | printed aboard (2024) | [whole part at 0.75x, 12 x 11 x 36 mm](lpd22-elemx-low-pressure-air-test-fitting/print/whole-part-0.75x.png) | T3 | a whole small turned part laid on its side: nose, groove, collar and hex, with a 4.5 mm bore at this scale |

Also cut and ready: the [Vår Energi compact DBB valve's hub and bosses](valland-var-energi-pvt-compact-dbb-valve/print/hub-bosses-slab.png) (in service offshore, super duplex; drilled channels between the block and bleed ports, 108 x 11 x 47 mm), the [Okha FPSO seawater lift pump inducer's vane tip](woodside-okha-fpso-seawater-lift-pump-inducer/print/vane-tip-slice.png) (in service since May 2022, super duplex; a thin helical vane section printed flat, 50 x 21 x 11 mm), the [DDG 51 eductor's neck and chamber wall](fdrmc-ddg51-vcht-eductor/print/neck-chamber-slab.png)
(installed 2025, laser-wire DED stainless; 47 x 11 x 106 mm), the [tkMS submarine hydraulic block's gallery slab](tkms-submarine-hydraulic-block/print/gallery-slab.png)
(a 2020 demonstrator; free-form hydraulic routing, 108 x 47 x 11 mm) and the [HII 316L reducer's cone wall](hii-nns-316l-am-pipefittings/print/cone-wall-slab.png)
(vendor and part-type approval, 2023; a 6 mm wall through an S-shaped cone, 19 x 11 x 108 mm). Three small parts that
reached grade C in this run are cut too, though no source says they went aboard a ship: the
[Servogear differential-pressure tool's axial slab](wilhelmsen-servogear-differential-pressure-tool/print/axial-slab-29x51.png)
(a Wilhelmsen spare-parts use case in AlSi, FT-1's own alloy family; 11 x 28 x 50 mm), the
[Aidro HD3-AMES valve body's spool and ports slab](aidro-hd3-ames-316l-directional-valve/print/spool-ports-slab-75x46.png)
(316L, a commercial product; 74 x 11 x 45 mm, in two pieces because the cut crosses the spool bore) and the
[Kawasaki spring base's axial slab](wilhelmsen-kawasaki-diesel-engine-spring-base/print/axial-slab-36x66.png)
(Ti-6Al-4V; 35 x 11 x 65 mm). The third resume run cut three more, one for each of the lab's titanium, nickel and
aluminum lines: the [Riptide UUV tail section's end plate, hub and wall](riptide-darpa-deep-uuv-printed-titanium-tail-section/print/endplate-hub-wall-slab-86x47.png)
(printed titanium for 1,500 m, past its seal and pressure tests; 86 x 11 x 47 mm), the
[Toray IN718 pump casing's volute and vane ring](toray-in718-pump-casing-integrated-guide-vanes/print/volute-vane-slab-108x47.png)
(a development part; 108 x 11 x 47 mm, in several pieces because the cut crosses the hollow volute) and the
[HMAS *Broome* camlock's coupler wall](ran-armidale-hmas-broome-camlock-fitting/print/coupler-half-profile-108x47.png)
(cold-sprayed 6061, pressure-tested and used by the crew on a fire pump; 108 x 11 x 26 mm, to print in AlSi10Mg).
A later cut in the same run adds the [Wärtsilä engine-pump impeller's lattice zone](slm-wartsila-in718-lattice-engine-pump-impeller/print/lattice-zone-slab-70x40.png)
(IN718, run more than 500 h in a laboratory engine; 70 x 40 x 11 mm, axial struts between 1.5 mm skins, open at the
cut sides so the powder can get out). The impeller is grade D, so the slab tests the feature, not the part's size.

Later in the same run, seven more were cut from grade C parts whose features show at full size. Three are the edges of printed propellers, each an 11 mm radial slab at about 0.8 R that runs from the sharp edge into the thicker mid-chord: [JOME's 316L propeller](jome-caracol-316l-waam-propeller-dubai/print/blade-edge-0.8R-slab-100x47.png) (47 x 100 x 11 mm), [Damen's WAAMpeller](damen-ramlab-waampeller-stan-tug-1606/print/blade-edge-0.8R-slab-88x46.png) (NAB; 46 x 88 x 11 mm) and [the *Andromède* blade](naval-group-andromede-m643-waam-propeller/print/blade-edge-0.8R-slab-76x45.png) (NAB, in service since 2021; 45 x 76 x 11 mm). The other four are [Hunt Valve's wire-arc CuNi valve body](huntvalve-lincoln-cuni-submarine-valve-assembly/print/seat-partition-slab-108x47.png) through its seat partition and flow passages (108 x 11 x 47 mm, in two pieces), the [Servogear motor flange's](wilhelmsen-servogear-electric-motor-flange/print/top-skin-post-slab-94x47.png) 3 mm skin, wavy slots and corner post (AlSi, FT-1's own alloy family; 94 x 47 x 11 mm), the [MX3D keel's](mx3d-km-yachtbuilders-waam-aluminum-keel/print/bottom-skin-rib-slab-108x47.png) 8 mm skin and internal rib (wire-arc Al 5356; 108 x 11 x 46 mm) and the [Pelagus 3D standpipe's](pelagus-wallenius-wilhelmsen-tysla-return-oil-standpipe/print/leg-fin-base-slab-108x47.png) base, gusset fin and leg wall (316L; 108 x 11 x 47 mm, in two pieces). The ten grade B and C parts still without a piece are thick steel (the 350 t hook, the bollards, the Norne flange, the CVN 80 manifold, the Keppel chock, the Elgin waterbushing, the reducer and the clad shaft), the hollow 325 t hook and the Babbitt-lined bearing shell, where an 11 mm slab at full size would be mostly a plain block.

The fourth attempt of the resume run (18 December 2026) cut one more, the first on the D40 plate: the [tip of MAN Energy Solutions' and DTU's fuel injection nozzle](man-es-dtu-am-marine-engine-fuel-injection-nozzle/print/tip-curved-holes-22x14.5.png) at full size (22 mm across, 14.5 mm tall), with its sac and five curved 0.9 mm spray holes, the feature a drill cannot make and the reason the nozzle was printed (Mar-M-247, engine-tested in 2021). The holes are close to FT-1's 0.8 mm channel limit, so the piece tests whether FT-1 can print and clear curved fine channels. The nozzle is grade D (its size is our estimate), so the piece tests the feature, not the real part's dimensions.

The fifth attempt (18 December 2026) cut one more, from a part new to the catalog: an 11 mm radial slab of the [aluminum bronze junction box cover](rimpac2026-asterix-al-bronze-junction-box-cover/print/radial-slab-ear-64x24.png) that SPEE3D's cold spray unit made ashore and the crew installed on MV *Asterix* during RIMPAC 2026 (grade C, scaled from photos; 63 x 11 x 24 mm on T3). It runs from the axis out through a bolt ear, so it carries the domed top and the bowl under it, the gasket seat and the bolt hole. It ranked eighth of the 113 parts in `rank_print_candidates.py` then, and is still eighth of the 134 now.

The same run cut two more from grade B parts, whose sizes come from a standard's table or a dimensioned drawing rather than a photo. The [Saipem/Vallourec 11 in API 6A flange](saipem-vallourec-waam-11in-api6a-subsea-flange/print/bx158-groove-slab-108x46.png) slab runs from the bore out past the BX-158 ring groove (29.2 mm wide, 14.2 mm deep, 23 degree walls, from API 6A's table; 106 x 11 x 46 mm on T3), so it shows whether FT-1 holds a sealing-groove profile that is normally machined. The [Spanish Navy F86 journal bearing](spanish-navy-f86-canarias-babbitt-journal-bearing-ded/print/shell-rib-slab-66x46.png) slab crosses the bottom of the shell through one rib (2 mm lining, 24 mm shell, 40 mm rib; 66 x 46 x 11 mm on T3). The bearing ranks second in `rank_print_candidates.py` and had no piece before.

## Why these ten

[`rank_print_candidates.py`](rank_print_candidates.py) scores every reconstruction on its grade, its status
(installed, in service or approved scores highest), its FT-1 fit, its material (FT-1's AlSi10Mg and 316L score
higher) and fine features near FT-1's limits. The ten above are the top of that ranking with two changes: parts too
large for any useful full-size piece (the ferry propeller shaft, the Sch 160 reducer, the propellers and crane hooks)
were passed over for the next part with a good piece, and the two small *San Diego* parts were moved up because they
are the only whole, real shipboard parts that fit FT-1 at nearly full size. The SUBSAFE Level I tailpiece (#9) ties at 6.0 with the Okha
inducer and three other parts on the list; it was chosen over the inducer because it is the first printed part at the
submarine program's tightest tier and the flagship of anchor 1, and the inducer's vane-tip piece is still cut and listed
above. The French Navy oil scraper (#8) rose to 7.0 when its reconstruction went from D to C (AddUp's French case study
states its 127 x 110 mm size and 224 g mass), so it replaced the Vår Energi DBB valve, whose piece is also still cut.
(The script counts "shipped" and "SUBSAFE" as qualified status words since this run.) Besides the parts too large
for a useful piece, five score above the 6.0 group and are still not in the ten. The Servogear differential-pressure
tool (7.0, grade C since this run) is a spare-parts use case with no ship or installation stated, so it fails the
list's first test. The other four were added or re-ranked later and are installed or in qualification: the Spanish
Navy F86 bearing (8.0, grade B), the *Asterix* junction box cover (7.0), the DDG 51 eductor (6.5) and the Saipem
flange (6.5, a qualification article). They were not swapped in, because the four 6.0 parts kept here (#4, #5, #6,
#9) are the first prints of the anchor campaigns in [`ANCHORS.md`](ANCHORS.md); and the bearing's printed part is its
2 mm Babbitt lining, which a one-alloy FT-1 piece can only stand in for. All five pieces are cut and listed above.

**Not on the list, though small:** the grade D parts that would fit FT-1 at half scale or better (the ElemX
handwheel, brackets and hose wrench from USS *Essex*) are guessed shapes. They are useful for
print behavior and mass, not as copies of the real part, so they wait for better geometry.
