# Ten fusion reference parts to print first on FT-1

Issue 577. These are the ten reconstructions in [`catalog.md`](catalog.md) that we'd print first on FT-1
([`desktop-lpbf/fast-track/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/desktop-lpbf-fast-track/desktop-lpbf/fast-track)).
Each one is a real fusion part or mock-up that has been tested: in a high-heat-flux facility (GLADIS, HADES, HIVE),
with plasma (Magnum-PSI, the Kh-50 plasma accelerator, DIII-D), in a helium flow loop, or on a cooled and energized
coil. Nine of the ten pieces fit the T3 plate at full size and the tenth fits the D40 plate, so nothing is scaled. Most
carry one feature near FT-1's limits: lattice walls and struts of 0.5 mm or less, a 0.8 mm double wall, slots that
taper to 0.1 mm, a 1.74 mm slot between curved ridges, ribs that grow as overhangs.

The pieces are already cut out of the models by [`make_print_sections.py`](make_print_sections.py): each part's
`print/` folder has a preview and a JSON record of the fit, and the STEP and STL files are in the release zip (see
the [README](README.md)). The cut faces are flat and open any channels they cross, which also lets the powder out.
Pieces are cut for 34 of the 38 parts; the other 24 are in the second table below.

**Materials.** FT-1's first powder is AlSi10Mg and its second is 316L. Only #10 was made in AlSi10Mg. #3 was made
the way FT-1 would make it, in 316L by laser powder-bed fusion; #9 was made the same way in Eurofer97, a 9Cr
reduced-activation steel, and KIT also printed a 316L model with a wider double wall (1.5 mm walls, 1 mm gap). The
others are tungsten, copper, CuCrZr or GRCop-84. Printed in AlSi10Mg or 316L they test the geometry (resolution,
overhangs, powder removal, distortion), not the heat-flux, thermal-shock or irradiation performance the fusion parts
were tested for. Tungsten is prone to cracking in laser powder-bed fusion, which is one reason several of these parts
were built by electron-beam melting on a hot powder bed.

**Beds** (from `refpart.py`, with a 2 mm margin at each edge): the T3 plate is 112 x 51 mm with 11 mm builds; the D40
plate is 39.8 mm across with 15 mm builds. The FT-1 thresholds used below are our estimates from the 76 um spot and
common LPBF practice, not FT-1 measurements: a wall under 0.4 mm is near the limit and under 0.2 mm is below it; a
channel under 0.8 mm is near the limit and under 0.4 mm is below it.

| # | Part | Grade | Status | Piece (full size) | Bed | What it tests |
|---|---|---|---|---|---|---|
| 1 | [IPP / Fraunhofer IGCV W-Cu lattice heat-sink mock-ups](ipp-igcv-w-cu-lattice-composite-heat-sink-mockups/RECONSTRUCTION.md) | B | 500 pulses at 20 MW/m2 in GLADIS with no loss of heat removal | [armor and graded lattice, 60 x 22 x 11 mm](ipp-igcv-w-cu-lattice-composite-heat-sink-mockups/print/armor-and-graded-lattice-11mm.png) | T3 | 4 mm castellated armor tiles over 6 mm of honeycomb whose walls step from 1.0 to 0.48 mm (the whole part goes down to 0.3 mm); built armor-down, as the lattice was printed onto its tungsten tiles |
| 2 | [JT-60SA LPBF CuCrZr chevron hypervapotron (CEA)](jt60sa-lpbf-cucrzr-flat-tile-heat-sink/RECONSTRUCTION.md) | B | 100 cycles each at 10 and 15 MW/m2 in HADES, then 25 MW/m2 in the other flow direction | [heated wall and chevrons, 100 x 32 x 11 mm](jt60sa-lpbf-cucrzr-flat-tile-heat-sink/print/heated-wall-and-chevrons-11mm.png) | T3 | the middle 100 mm of the heated side: the wall under the armor, 3 mm chevron fins with round-rooted grooves and the 1.5 mm side slots, heated face down as CEA built it; the longest flat piece on the list, so it also shows distortion |
| 3 | [ORNL LPBF 316L helium-cooled ribbed channel](ornl-lpbf-316l-helium-ribbed-channel-test-sections/RECONSTRUCTION.md) | B | hydrotested to 6 MPa, then run in ORNL's helium loop at 4 MPa | [ribbed ring, 31.6 x 31.6 x 14.5 mm](ornl-lpbf-316l-helium-ribbed-channel-test-sections/print/ribbed-ring-14p5mm.png) | D40 | the 26.3 mm bore with five 1.9 x 3.0 mm helical ribs and the 1.6 mm probe trough, axis vertical so the ribs grow as overhangs, as in the real build; same process and alloy as FT-1's 316L |
| 4 | [DIII-D GRCop-84 reflectometer horn antennas](diii-d-grcop84-reflectometer-horn-antennas/RECONSTRUCTION.md) | B | measuring scrape-off-layer density in DIII-D since 2022 | [center slab, 41.5 x 23.6 x 11 mm, laid on its cut face](diii-d-grcop84-reflectometer-horn-antennas/print/center-slab-11mm.png) | T3 | both exponential ridges, the 1.74 mm slot between them and the horn's flare, all in every layer |
| 5 | [KIT EBM tungsten armor mock-up II](kit-ebm-tungsten-armor-mockups/RECONSTRUCTION.md) | B | three mock-ups cycled in GLADIS; samples thermal-shocked in JUDITH 2 | [roof and fins, 57 x 26 x 11 mm](kit-ebm-tungsten-armor-mockups/print/roof-and-fins-11mm.png) | T3 | the hypervapotron channel (22 x 7 mm) with 4 mm fins at 3 mm pitch, printed roof-down so the fins grow up from the plate |
| 6 | [AMAZE / CCFE EBM copper divertor element](amaze-ccfe-ebm-copper-divertor-element/RECONSTRUCTION.md) | B | leak-tight to 1e-9 mbar l/s, pressure-tested to 40 bar, then heated to 3 MW/m2 in HIVE | [armor half, 50 x 30 x 11 mm](amaze-ccfe-ebm-copper-divertor-element/print/armor-half-11mm.png) | T3 | the armor side of the block: the 5 mm ligament over the 12 mm tube bore (opened as a half channel at the cut) and a flat 30 x 50 mm armor face |
| 7 | [EU-DEMO LPBF tungsten lattice armor target](eu-demo-lpbf-tungsten-lattice-limiter-targets/RECONSTRUCTION.md) | C | LPBF W and W-6Ta targets hit with 0.25 ms plasma pulses of 1.8 to 3 MJ/m2 in the Kh-50 accelerator | [whole part, 11.3 x 11.3 x 10 mm](eu-demo-lpbf-tungsten-lattice-limiter-targets/print/whole-part.png) | T3 or D40 | the whole target: 0.5 mm struts and 0.4 mm pores (a simple cubic stand-in at the paper's strut size) over a 2 mm solid base |
| 8 | [TU/e - DIFFER printed tungsten liquid-metal target](tue-differ-printed-tungsten-liquid-metal-target/RECONSTRUCTION.md) | C | lithium-filled and exposed in Magnum-PSI, with ELM-like pulses | [slot-profile slab, 27.5 x 20 x 11 mm, laid on its cut face](tue-differ-printed-tungsten-liquid-metal-target/print/slot-profile-slab-11mm.png) | T3 or D40 | every layer holds the whole slot profile, from the 2-4 mm cavities to the 0.1 mm capillary gap (below the limit), so one print shows the narrowest slot FT-1 keeps open |
| 9 | [KIT SLM Eurofer97 DCLL flow-channel insert](kit-slm-dcll-flow-channel-insert/RECONSTRUCTION.md) | C | built and tested at a preliminary level | [open end of both legs, 47.6 x 28.8 x 11 mm (two pieces)](kit-slm-dcll-flow-channel-insert/print/open-end-double-wall-11mm.png) | T3 | two 0.8 mm walls with a 0.8 mm gap, rising from a 1.5 mm spacer ring: the feature KIT found at the limit of SLM, and clearing powder from a gap 0.8 mm wide and 9.5 mm deep; print it in 316L |
| 10 | [EPOS non-planar ReBCO coil winding frame](epos-alsi10mg-nonplanar-coil-winding-frame/RECONSTRUCTION.md) | D | wound and energized: 21 mT at 120 A, in liquid nitrogen and on a cryocooler | [frame arc, 44 x 18 x 11 mm](epos-alsi10mg-nonplanar-coil-winding-frame/print/frame-arc-11mm.png) | T3 | the 3.2 x 5 mm winding trench on a non-planar arc, in AlSi10Mg like the original, whose 3D scan found 0.3 mm peak deviation |

## Also cut and ready

The other 24 pieces, in the order [`rank_print_candidates.py`](rank_print_candidates.py) ranks their parts. Four parts have no piece: the First Light amplifier, the W7-X manometer tube, the STEP cassette section and the ORNL / CFS support leg, whose print notes say a piece would not test anything useful.

| Part | Grade | Piece | Bed | What it tests |
|---|---|---|---|---|
| [ASDEX Upgrade liquid-tin module (SLM tungsten)](aug-slm-tungsten-liquid-tin-module/RECONSTRUCTION.md) | B | [porous-top-11mm, 40 x 16 x 11 mm](aug-slm-tungsten-liquid-tin-module/print/porous-top-11mm.png) | T3 | the top 11 mm of the 40 x 16 mm block: the plasma face (the 1.5 mm porous layer in the real part, solid here), the bulk and the heater bore opened at the end face; print it face-up, as the module was built |
| [DTT ECRH mirror (LPBF CuCrZr, spiral channel)](dtt-ecrh-lpbf-cucrzr-spiral-cooled-mirror/RECONSTRUCTION.md) | B | [center-slab, 100 x 45 x 8 mm](dtt-ecrh-lpbf-cucrzr-spiral-cooled-mirror/print/center-slab.png) | T3 | a 100 x 45 mm slab of the 7.5 mm mirror plate across the center, full size: the spiral's half-circular 7 mm channel crossings 1.5 mm under the face and the central inlet; print it face down |
| [DIII-D HFS LHCD launcher module (LPBF GRCop-84)](diii-d-hfs-lhcd-grcop84-launcher-module/RECONSTRUCTION.md) | C | [two-rows-grill-11mm, 97.1 x 36 x 11 mm](diii-d-hfs-lhcd-grcop84-launcher-module/print/two-rows-grill-11mm.png) | T3 | two of the four poloidal rows, 11 mm deep from the grill face: twelve 5 x 47.56 mm apertures with 0.5 mm walls and two-wall septa; print it grill-face down |
| [Freemelt E-PBF tungsten parts for JT-60SA (stand-in)](freemelt-ebpbf-tungsten-components-jt60sa/RECONSTRUCTION.md) | D | [whole-part, 25 x 25 x 6 mm](freemelt-ebpbf-tungsten-components-jt60sa/print/whole-part.png) | T3 or D40 | the whole stand-in tile at full size: flatness and edge quality only, since the real JT-60SA part geometry isn't published |
| [DIII-D LLAMA printed Inconel septum and shutter](diii-d-llama-am-inconel-septum-and-shutter/RECONSTRUCTION.md) | C | [loop-slab-11mm, 100 x 44 x 11 mm](diii-d-llama-am-inconel-septum-and-shutter/print/loop-slab-11mm.png) | T3 | a 100 mm slab of the septum's middle, full size: both 6 mm water-loop legs and the 4 mm rod channel inside 12 mm of metal, cut open at both ends so the powder can come out |
| [DIII-D DiMES LPBF W-10Ta samples](diii-d-dimes-lpbf-w10ta-samples/RECONSTRUCTION.md) | D | [whole-part, 20 x 8 x 3 mm](diii-d-dimes-lpbf-w10ta-samples/print/whole-part.png) | T3 or D40 | both 6 mm W-10Ta sample buttons (flush and 10-degree angled) at full size: small-feature accuracy only |
| [DIII-D DiMES LPBF tungsten samples](diii-d-dimes-lpbf-tungsten-samples/RECONSTRUCTION.md) | D | [whole-part, 20 x 8 x 3 mm](diii-d-dimes-lpbf-tungsten-samples/print/whole-part.png) | T3 or D40 | both 6 mm top-hat samples (flush and 10-degree angled) at full size: small-feature accuracy only |
| [DIII-D DiMES EB-PBF tungsten samples](diii-d-dimes-ebpbf-tungsten-samples/RECONSTRUCTION.md) | D | [whole-part, 20 x 8 x 3 mm](diii-d-dimes-ebpbf-tungsten-samples/print/whole-part.png) | T3 or D40 | both 6 mm sample buttons (flush and 10-degree angled) at full size: small-feature accuracy only |
| [PANTA SLM copper helical waveguide antenna](panta-slm-copper-helical-waveguide-antenna/RECONSTRUCTION.md) | B | [boss-cap-9p5mm, 42.7 x 36.1 x 9 mm](panta-slm-copper-helical-waveguide-antenna/print/boss-cap-9p5mm.png) | T3 | the outer cap of the three-turn coil with the three 18 mm aperture bosses and their radiating slots; print it cap-down |
| [DIII-D printed tungsten lithium capillary porous structure](diii-d-am-tungsten-lithium-capillary-porous-structure/RECONSTRUCTION.md) | D | [half-disk, 47.8 x 23.9 x 8 mm](diii-d-am-tungsten-lithium-capillary-porous-structure/print/half-disk.png) | T3 | half of the stand-in cup with its six-layer woodpile (0.4 mm bars and pores, at FT-1's near-limit flags) |
| [DTT NBI acceleration grid (printed CuCrZr)](dtt-nbi-am-acceleration-grid/RECONSTRUCTION.md) | D | [top-edge-strip-11mm, 105 x 11 x 8 mm](dtt-nbi-am-acceleration-grid/print/top-edge-strip-11mm.png) | T3 | the top 11 mm of the stand-in grid, upright as the original was printed: the tube stubs and the starts of the channels through the 8 mm plate |
| [Woodruff Scientific printed tungsten RFA probe head](woodruff-am-plasma-diagnostic-components/RECONSTRUCTION.md) | D | [ridge-top-11mm, 28 x 20 x 11 mm](woodruff-am-plasma-diagnostic-components/print/ridge-top-11mm.png) | T3 or D40 | the top 11 mm of the stand-in head: ridge, both slits, the analyzer cavities and the cooling channel 0.5 mm under the ridge |
| [KIT SLM Eurofer97 stiffening plate and flow distributor](kit-slm-eurofer-stiffening-plate-flow-distributor/RECONSTRUCTION.md) | C | [inlet-corner-11mm, 62 x 46 x 11 mm](kit-slm-eurofer-stiffening-plate-flow-distributor/print/inlet-corner-11mm.png) | T3 | the inlet corner of the manifold band at stub height: the three 8.5 mm stubs, the manifold behind them and the start of the parallel channels, all opened at the cut faces |
| [W7-X LPBF CuCrZr heat sink (146 mm small-scale)](w7x-lpbf-cucrzr-target-module-heat-sink/RECONSTRUCTION.md) | C | [skin-and-channels-11mm, 100 x 47 x 10.5 mm](w7x-lpbf-cucrzr-target-module-heat-sink/print/skin-and-channels-11mm.png) | T3 | the top 11 mm of the 146 x 57 x 26 mm heat sink, full size: eleven 3 mm channels at 5 mm pitch under a 2 mm skin, opened at both cut ends so the powder can come out; print it face up, channels horizontal |
| [ORNL / CFS WAAM vacuum-vessel half ring](ornl-cfs-waam-vacuum-vessel-toroidal-segment/RECONSTRUCTION.md) | C | [lip-and-arm-slab-11mm, 54.9 x 47.3 x 11 mm](ornl-cfs-waam-vacuum-vessel-toroidal-segment/print/lip-and-arm-slab-11mm.png) | T3 | an 11 mm slab of the half ring at 90 degrees: the end lip and the top of the 7.5 mm diagonal arm, full size; print it lying on the cut face |
| [KSTAR / PPPL printed 316 ECH fixed mirror](kstar-pppl-am-316-steady-state-ech-fixed-mirror/RECONSTRUCTION.md) | C | [face-and-channels-11mm, 100 x 47 x 11 mm](kstar-pppl-am-316-steady-state-ech-fixed-mirror/print/face-and-channels-11mm.png) | T3 | the face side of the printed block, full size: six 8 mm channels under a 2.4 mm web, opened at both cut ends; print it face down, in 316L like the original |
| [KAERI DED aluminum-bronze divertor mock-up](kaeri-ded-al-bronze-divertor-cooling-mockups/RECONSTRUCTION.md) | D | [heated-side-11mm, 100 x 40 x 11 mm](kaeri-ded-al-bronze-divertor-cooling-mockups/print/heated-side-11mm.png) | T3 | the heated side of the block at full size: the 98 x 35 mm face over both 6 mm bores, opened at the cut ends |
| [DIII-D E-PBF tungsten divertor tiles](diii-d-ebpbf-tungsten-divertor-tiles/RECONSTRUCTION.md) | D | [corner-coupon-11mm, 40.3 x 40.2 x 10.8 mm](diii-d-ebpbf-tungsten-divertor-tiles/print/corner-coupon-11mm.png) | T3 | a 40 x 40 x 11 mm corner of the plasma-facing side with its chamfered edges, full size: edge quality on a dense block (tungsten itself needs a heated EB-PBF bed; FT-1 prints a steel or aluminum surrogate) |
| [EU-DEMO divertor cassette wishbone (SLM Ti-6Al-4V)](demo-divertor-wishbone-slm-ti6al4v-mockup/RECONSTRUCTION.md) | C | [head-slice-11mm, 108 x 47 x 11 mm](demo-divertor-wishbone-slm-ti6al4v-mockup/print/head-slice-11mm.png) | T3 | the head with both 30 mm pin bores, full size, trimmed to the middle 47 mm of its depth |
| [KIT HCPB first wall (cold spray and SLM ribs)](kit-hcpb-first-wall-cold-spray-slm-ribs/RECONSTRUCTION.md) | D | [rib-and-pin-cell, 25 x 20 x 8 mm](kit-hcpb-first-wall-cold-spray-slm-ribs/print/rib-and-pin-cell.png) | T3 or D40 | one channel's rib-and-pin cell at full size: the V rib on its 2 mm pin with a 0.1 mm clearance to the heated wall, far below FT-1's resolution, so it shows where the gap fuses |
| [EPOS steel and titanium coil frames (LPBF)](epos-lpbf-steel-titanium-coil-frames/RECONSTRUCTION.md) | D | [frame-arc-11mm, 50 x 22.6 x 11 mm](epos-lpbf-steel-titanium-coil-frames/print/frame-arc-11mm.png) | T3 | a 50 mm arc of the steel/titanium frame with its trench, full size, in 316L (one of the original alloys) |
| [DIII-D helicon printed Inconel stripline (stand-in)](diii-d-helicon-am-inconel-stripline-inner-conductor/RECONSTRUCTION.md) | D | [split-11mm, 105 x 47 x 11 mm](diii-d-helicon-am-inconel-stripline-inner-conductor/print/split-11mm.png) | T3 | the split of the stand-in conductor with the top of the quarter-wave stub, flat; thin flat conductors only |
| [Type One Energy printed coil support plates](type-one-hts-stellarator-coil-printed-radial-plates/RECONSTRUCTION.md) | D | [ring-slab-11mm, 80 x 25.1 x 11 mm](type-one-hts-stellarator-coil-printed-radial-plates/print/ring-slab-11mm.png) | T3 | an 11 mm slab across the lower plate's ring at the middle of the straight side: both cable grooves, the 3.5 mm land between them and one of the twelve M6 holes (drawn as the 5 mm tap drill), full size (the plate is wire DED 316L; FT-1 would print it by LPBF) |
| [ITER first-wall beam mock-ups (SLM and EBM 316L(N))](iter-first-wall-beam-slm-ebm-316ln-mockups/RECONSTRUCTION.md) | D | [seat-and-branch-slice, 50 x 45 x 11 mm](iter-first-wall-beam-slm-ebm-316ln-mockups/print/seat-and-branch-slice.png) | T3 | an 11 mm slice through one finger seat, its 10 mm branch and the top of the 30 mm manifold, full size, laid on its cut face: vertical channel quality in 316L, FT-1's second powder |

## Why these ten

1. **IGCV W-Cu lattice.** A grade-B model of the printed heat sink with the most demanding test in the catalog: two mock-ups ran 500 pulses at 20 MW/m2 in GLADIS (the EU-DEMO divertor criterion) with no loss of heat
   removal. The lattice is a graded honeycomb with a 2.5 mm cell whose walls thin from 1.0 to 0.3 mm, printed in
   tungsten straight onto the armor tiles and then infiltrated with copper. The piece keeps the armor and the
   thickest 6 mm of the grading (walls down to 0.48 mm), so it is the cleanest thin-wall test on the list.
2. **JT-60SA chevron hypervapotron.** CEA printed two 260 mm CuCrZr hypervapotron heat sinks, one with chevron fins
   and one with diagonal fins, and tested both bare in HADES at 7 m/s and 20 bar (fig. 7 of the CC BY paper). The
   chevron took 100 cycles at 10 MW/m2 and 100 at 15 MW/m2. It overheated locally at 20 MW/m2 with the water flowing
   one way, but reached 25 MW/m2 with it flowing the other way. The paper's drawing gives the section, so the model is grade B. Its
   100 mm of heated wall with fins is the longest flat piece on the list, so it also shows how far FT-1 distorts a
   thin wall.
3. **ORNL helium-cooled ribbed channel.** Of the catalog's parts made in FT-1's own process and second alloy, LPBF
   316L, this one has the most measured data. ORNL hydrotested the tubes to 6 MPa and ran the rifled one in its helium loop at 4 MPa,
   and a spare smooth tube from the same build measured 9.0-9.6 um Rrms (61 um equivalent sand-grain roughness).
   Measuring FT-1's ring the same way gives the lab a direct comparison with a published build. The helical ribs are
   overhangs, so the piece also tests unsupported downskins.
4. **DIII-D GRCop-84 horns.** MIT PSFC's pair of printed GRCop-84 horn antennas has measured the scrape-off-layer
   density on DIII-D's high-field side since 2022, and a taller pair was installed for 2024. Table A.1 of the open
   paper gives the dimensions, so the model is grade B. Laid on its cut face, every layer of the slab holds both
   exponential ridges and the 1.74 mm slot between them, so one print shows how well FT-1 holds a curved gap.
5. **KIT EBM tungsten mock-up II.** KIT states the hypervapotron dimensions (22 x 7 mm channel, 4 mm fins at 3 mm
   pitch, three 26 x 12 x 11.5 mm tiles), so the model is grade B. Three mock-ups were cycled in GLADIS. Built
   roof-down the fins grow straight up from the plate, so the piece tests fin height and spacing without overhangs.
6. **AMAZE copper element.** The block size, the 10 mm ID feed pipe and the armor are stated, and the element passed
   a helium leak test and a 40 bar pressure test, then was heated to 3 MW/m2 in HIVE beside machined elements. Its armor half is the simplest
   piece here: a flat face over a 5 mm ligament. That makes it a baseline for surface finish and flatness that the
   finer pieces can be compared against.
7. **EU-DEMO lattice armor target.** Printed lattice armor tested bare with plasma: LPBF tungsten and W-6Ta
   targets, meant for a sacrificial limiter, took 0.25 ms pulses of 1.8 to 3 MJ/m2 in KIPT's Kh-50 plasma accelerator, beside rolled tungsten
   from a DEMO monoblock. The whole 11 mm target fits on FT-1. Its lattice is a stand-in at the paper's strut
   size (0.5 mm), and the 0.4 mm pores sit at FT-1's estimated limit.
8. **TU/e - DIFFER target.** A printed tungsten capillary structure that held lithium in Magnum-PSI. The 0.1 mm
   gaps are far below FT-1's reach (the source quotes printed tolerances down to +-25 um), but the slot tapers from
   2-4 mm down to 0.1 mm,
   so a slab laid on its side shows exactly where FT-1's slots close, in one layer.
9. **KIT flow-channel insert.** KIT's paper calls the 0.8 mm double wall with a 0.8 mm gap the limit of SLM for this
   part; the Eurofer97 mock-up's walls were not yet electrically separated, while a 316L model's were. FT-1's 316L
   can repeat that check with an ohmmeter across the two walls of each leg.
10. **EPOS winding frame.** Printed in AlSi10Mg, FT-1's own first powder, and wound with ReBCO tape that carried
   120 A. The trench size is stated and the 3D scan found 0.3 mm peak deviation, so the piece has a material match
   and a published accuracy to compare with. The coil path itself is drawn, not read off a drawing (grade D).

## How the list was chosen

[`rank_print_candidates.py`](rank_print_candidates.py) scores every reconstruction on geometry grade, test or
qualification status, FT-1 fit (whole part, scale or section), features near FT-1's limits and alloy;
[`make_print_sections.py`](make_print_sections.py) holds the cuts. The ten above are the top of that ranking with
two changes. The ASDEX Upgrade liquid-tin module and the DTT ECRH mirror rank in the top ten but are listed first in
the second table. The tin module's piece is a plain block, because its 1.5 mm porous layer isn't modeled, and the
mirror's piece, a channel under a flat face, tests the same thing as the W7-X heat sink's. The KIT insert and the
EPOS frame take their places: the insert because KIT also printed it in 316L, FT-1's second powder, and the frame
because it is the one part made in AlSi10Mg.

The list was redrawn on 2026-12-18. The JT-60SA row now uses CEA's published chevron design (grade B, was a D
envelope), and the ORNL tube, the DIII-D horns and the EU-DEMO lattice target replace the DIII-D capillary structure,
the Woodruff probe head and the EU-DEMO wishbone, which stay cut and listed in the second table. The DTT grid ranks
low because every grid dimension is estimated.
