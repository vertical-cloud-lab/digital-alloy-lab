# Ten fusion reference parts to print first on FT-1

Issue 577. These are the ten reconstructions in [`catalog.md`](catalog.md) that we'd print first on FT-1
([`desktop-lpbf/fast-track/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/desktop-lpbf-fast-track/desktop-lpbf/fast-track)).
Each one is a real fusion part or mock-up that has been tested: in a high-heat-flux facility (GLADIS, HIVE), in a
plasma (Magnum-PSI, DIII-D, Alcator C-Mod), on a cooled and energized coil, or built for a qualification program. All
ten pieces fit the T3 plate at full size, so nothing is scaled. Most carry one feature near FT-1's limits: lattice
walls under 0.5 mm, a 0.8 mm double wall, slots that taper to 0.1 mm, a channel 0.5 mm under a surface.

The pieces are already cut out of the models by [`make_print_sections.py`](make_print_sections.py): each part's
`print/` folder has a preview and a JSON record of the fit, and the STEP and STL files are in the release zip (see
the [README](README.md)). The cut faces are flat and open any channels they cross, which also lets the powder out.

**Materials.** FT-1's first powder is AlSi10Mg and its second is 316L. Only #8 was made in AlSi10Mg; #5 was made in
Eurofer97, a 9Cr reduced-activation steel, and KIT also printed a 316L model with a wider double wall (1.5 mm walls,
1 mm gap). The others are tungsten, copper, CuCrZr or Ti-6Al-4V. Printed in AlSi10Mg or 316L they test the geometry
(resolution, overhangs, powder removal, distortion), not the heat-flux, thermal-shock or irradiation performance the
fusion parts were tested for. Tungsten is prone to cracking in laser powder-bed fusion, which is one reason several of
these parts were built by electron-beam melting on a hot powder bed.

**Beds** (from `refpart.py`, with a 2 mm margin at each edge): the T3 plate is 112 x 51 mm with 11 mm builds; the D40
plate is 39.8 mm across with 15 mm builds. The FT-1 thresholds used below are our estimates from the 76 um spot and
common LPBF practice, not FT-1 measurements: a wall under 0.4 mm is near the limit and under 0.2 mm is below it; a
channel under 0.8 mm is near the limit and under 0.4 mm is below it.

| # | Part | Grade | Status | Piece (full size) | Bed | What it tests |
|---|---|---|---|---|---|---|
| 1 | [IPP / Fraunhofer IGCV W-Cu lattice heat-sink mock-ups](ipp-igcv-w-cu-lattice-composite-heat-sink-mockups/RECONSTRUCTION.md) | B | 500 pulses at 20 MW/m2 in GLADIS with no loss of heat removal | [armor and graded lattice, 60 x 22 x 11 mm](ipp-igcv-w-cu-lattice-composite-heat-sink-mockups/print/armor-and-graded-lattice-11mm.png) | T3 | 4 mm castellated armor tiles over 6 mm of honeycomb whose walls step from 1.0 to 0.48 mm (the whole part goes down to 0.3 mm); built armor-down, as the lattice was printed onto its tungsten tiles |
| 2 | [KIT EBM tungsten armor mock-up II](kit-ebm-tungsten-armor-mockups/RECONSTRUCTION.md) | B | three mock-ups cycled in GLADIS; samples thermal-shocked in JUDITH 2 | [roof and fins, 57 x 26 x 11 mm](kit-ebm-tungsten-armor-mockups/print/roof-and-fins-11mm.png) | T3 | the hypervapotron channel (22 x 7 mm) with 4 mm fins at 3 mm pitch, printed roof-down so the fins grow up from the plate |
| 3 | [AMAZE / CCFE EBM copper divertor element](amaze-ccfe-ebm-copper-divertor-element/RECONSTRUCTION.md) | B | leak-tight to 1e-9 mbar l/s, pressure-tested to 40 bar, then heated to 3 MW/m2 in HIVE | [armor half, 50 x 30 x 11 mm](amaze-ccfe-ebm-copper-divertor-element/print/armor-half-11mm.png) | T3 | the armor side of the block: the 5 mm ligament over the 12 mm tube bore (opened as a half channel at the cut) and a flat 30 x 50 mm armor face |
| 4 | [TU/e - DIFFER printed tungsten liquid-metal target](tue-differ-printed-tungsten-liquid-metal-target/RECONSTRUCTION.md) | C | lithium-filled and exposed in Magnum-PSI, with ELM-like pulses | [slot-profile slab, 27.5 x 20 x 11 mm, laid on its cut face](tue-differ-printed-tungsten-liquid-metal-target/print/slot-profile-slab-11mm.png) | T3 or D40 | every layer holds the whole slot profile, from the 2-4 mm cavities to the 0.1 mm capillary gap (below the limit), so one print shows the narrowest slot FT-1 keeps open |
| 5 | [KIT SLM Eurofer97 DCLL flow-channel insert](kit-slm-dcll-flow-channel-insert/RECONSTRUCTION.md) | C | built and tested at a preliminary level | [open end of both legs, 47.6 x 28.8 x 11 mm (two pieces)](kit-slm-dcll-flow-channel-insert/print/open-end-double-wall-11mm.png) | T3 | two 0.8 mm walls with a 0.8 mm gap, rising from a 1.5 mm spacer ring: the feature KIT found at the limit of SLM, and clearing powder from a gap 0.8 mm wide and 9.5 mm deep; print it in 316L |
| 6 | [DIII-D printed tungsten lithium capillary porous structure](diii-d-am-tungsten-lithium-capillary-porous-structure/RECONSTRUCTION.md) | D | exposed at the DIII-D divertor strike point through DiMES | [half disk, 47.8 x 23.9 x 8 mm](diii-d-am-tungsten-lithium-capillary-porous-structure/print/half-disk.png) | T3 | a six-layer woodpile of 0.4 mm bars and 0.4 mm pores (near the limit), a stand-in for the unpublished lattice |
| 7 | [Woodruff Scientific printed tungsten RFA probe head](woodruff-am-plasma-diagnostic-components/RECONSTRUCTION.md) | D | run in Alcator C-Mod's edge, where the printed head overheated and melted | [ridge top, 28 x 20 x 11 mm](woodruff-am-plasma-diagnostic-components/print/ridge-top-11mm.png) | T3 or D40 | a 1.2 mm helium channel 0.5 mm under the plasma-facing ridge (the cooled variant built after the failure), 0.3 mm slits (below the limit; width estimated) and the analyzer cavities |
| 8 | [EPOS non-planar ReBCO coil winding frame](epos-alsi10mg-nonplanar-coil-winding-frame/RECONSTRUCTION.md) | D | wound and energized: 21 mT at 120 A, in liquid nitrogen and on a cryocooler | [frame arc, 44 x 18 x 11 mm](epos-alsi10mg-nonplanar-coil-winding-frame/print/frame-arc-11mm.png) | T3 | the 3.2 x 5 mm winding trench on a non-planar arc, in AlSi10Mg like the original, whose 3D scan found 0.3 mm peak deviation |
| 9 | [JT-60SA LPBF CuCrZr flat-tile heat sink (CEA)](jt60sa-lpbf-cucrzr-flat-tile-heat-sink/RECONSTRUCTION.md) | D | mock-up printed; a EUROfusion alternative for JT-60SA's tungsten divertor, assessed at IAEA FEC 2025 | [roof and fins, 98 x 47 x 11 mm](jt60sa-lpbf-cucrzr-flat-tile-heat-sink/print/roof-and-fins-11mm.png) | T3 | the roof under the armor with the fins hanging from it, printed roof-down; a long flat piece that shows distortion |
| 10 | [EU-DEMO divertor cassette wishbone (SLM Ti-6Al-4V)](demo-divertor-wishbone-slm-ti6al4v-mockup/RECONSTRUCTION.md) | C | prototype built and finished beside a milled twin | [head slice, 108 x 47 x 11 mm](demo-divertor-wishbone-slm-ti6al4v-mockup/print/head-slice-11mm.png) | T3 | the head with both 30 mm pin bores, trimmed to the middle 47 mm: hole size, roundness and spacing over 108 mm |

Also cut and ready: the [ORNL / CFS WAAM half ring](ornl-cfs-waam-vacuum-vessel-toroidal-segment/print/lip-and-arm-slab-11mm.png)
(an 11 mm slab of the 7.5 mm wall at full size, 55 x 47 x 11 mm; the original was wire-arc deposited, so this checks
the traced section rather than the process), the [Freemelt tile stand-in](freemelt-ebpbf-tungsten-components-jt60sa/print/whole-part.png)
(25 x 25 x 6 mm, whole; flatness and edges only, since the 33,000 JT-60SA parts' shapes aren't published) and the
[DiMES tungsten samples](diii-d-dimes-lpbf-tungsten-samples/print/whole-part.png) (two 6 mm top hats, flush and 10-degree
angled, whole; small-feature accuracy only).

## Why these ten

1. **IGCV W-Cu lattice.** A grade-B model of the printed heat sink with the most demanding test in the catalog: two mock-ups ran 500 pulses at 20 MW/m2 in GLADIS (the EU-DEMO divertor criterion) with no loss of heat
   removal. The lattice is a graded honeycomb with a 2.5 mm cell whose walls thin from 1.0 to 0.3 mm, printed in
   tungsten straight onto the armor tiles and then infiltrated with copper. The piece keeps the armor and the
   thickest 6 mm of the grading (walls down to 0.48 mm), so it is the cleanest thin-wall test on the list.
2. **KIT EBM tungsten mock-up II.** KIT states the hypervapotron dimensions (22 x 7 mm channel, 4 mm fins at 3 mm
   pitch, three 26 x 12 x 11.5 mm tiles), so the model is grade B. Three mock-ups were cycled in GLADIS. Built
   roof-down the fins grow straight up from the plate, so the piece tests fin height and spacing without overhangs.
3. **AMAZE copper element.** The block size, the 10 mm ID feed pipe and the armor are stated, and the element passed
   a helium leak test and a 40 bar pressure test, then was heated to 3 MW/m2 in HIVE beside machined elements. Its armor half is the simplest
   piece here: a flat face over a 5 mm ligament. That makes it a baseline for surface finish and flatness that the
   finer pieces can be compared against.
4. **TU/e - DIFFER target.** A printed tungsten capillary structure that held lithium in Magnum-PSI. The 0.1 mm
   gaps are far below FT-1's reach (the source quotes printed tolerances down to +-25 um), but the slot tapers from
   2-4 mm down to 0.1 mm,
   so a slab laid on its side shows exactly where FT-1's slots close, in one layer.
5. **KIT flow-channel insert.** KIT's paper calls the 0.8 mm double wall with a 0.8 mm gap the limit of SLM for this
   part; the Eurofer97 mock-up's walls were not yet electrically separated, while a 316L model's were. FT-1's 316L
   can repeat that check with an ohmmeter across the two walls of each leg.
6. **DIII-D capillary porous structure.** A printed tungsten lattice that held lithium at the DIII-D strike point
   when hot (at lower temperature, droplets were ejected). Its real lattice isn't published, so the woodpile is a stand-in, but at
   0.4 mm bars and pores it sits right at FT-1's estimated channel limit.
7. **Woodruff RFA head.** The one printed fusion part in the catalog with a documented failure in a machine: the
   head heated faster than a machined one, burst and caused a disruption. The cooled variant puts a helium channel
   0.5 mm under the surface, the thinnest roof over a channel on this list.
8. **EPOS winding frame.** Printed in AlSi10Mg, FT-1's own first powder, and wound with ReBCO tape that carried
   120 A. The trench size is stated and the 3D scan found 0.3 mm peak deviation, so the piece has a material match
   and a published accuracy to compare with. The coil path itself is drawn, not read off a drawing (grade D).
9. **JT-60SA CuCrZr heat sink.** The 98 x 98 mm LPBF mock-up of a finned flat-tile target that EUROfusion
   proposes for JT-60SA's tungsten divertor, designed for more than 15 MW/m2. The piece is the longest flat piece on the list, so it also shows how far FT-1 distorts a thin roof.
10. **EU-DEMO wishbone.** A Ti-6Al-4V ELI cassette support printed beside a milled twin to compare time and cost.
    The head slice checks two large bores 56 mm apart, the kind of fit a pinned in-vessel support depends on.

## How the list was chosen

[`rank_print_candidates.py`](rank_print_candidates.py) scores every reconstruction on geometry grade, test or
qualification status, FT-1 fit (whole part, scale or section), features near FT-1's limits and alloy;
[`make_print_sections.py`](make_print_sections.py) holds the cuts. The ten above are the top of that ranking with two
changes: the Freemelt tile and the DiMES samples are cut but listed below the table, because the Freemelt shape is a
placeholder and the 6 mm DiMES buttons test little beyond small-feature accuracy, and the EPOS frame, the JT-60SA heat sink and the wishbone come
ahead of the STEP cassette section and the DTT grid. The STEP section is 1.1 m long and would test nothing at
FT-1 scale, and every DTT grid dimension is estimated. The other parts are too large to say much at FT-1 scale (the
ITER first-wall beam, the W7-X heat sink, the ORNL support leg, the Type One plate) or have no shape published
beyond an envelope.
