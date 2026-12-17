# Nuclear fission reference parts to print first on FT-1

Issue 576. These are the reconstructions in [`catalog.md`](catalog.md) that we'd print first on FT-1
([`desktop-lpbf/fast-track/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/desktop-lpbf-fast-track/desktop-lpbf/fast-track)).
Each is a real nuclear part that has been in a reactor or a plant, is qualified for one, or went through
qualification testing. Its geometry comes from stated dimensions or scaled figures (grade B or C), and the piece fits
an FT-1 bed.

The pieces are cut out of the models by [`make_print_sections.py`](make_print_sections.py). Each part's `print/` folder
holds a preview `.png` and a `.json` record of the fit. The `.step` and `.stl` files are git-ignored, like every STEP
and STL in this field: they are in the release zip (see [`README.md`](README.md)) under the same paths, or you can
rebuild them with `python make_print_sections.py <slug>`. Cut faces are flat and open any channel they cross, which also
lets the powder out.

**Materials.** This field suits FT-1 better than aerospace does. Almost every printed nuclear part so far is 316L or
316H stainless steel, and FT-1's second powder is 316L, so most pieces below can be printed in their own alloy family.
316H is 316 with carbon held at 0.04-0.10 % for creep strength; 316L powder stands in for it here. The exceptions are
the bottom nozzle (Alloy 718) and the Krško impeller (stainless steel, grade not stated).

**Beds** (from `refpart.py`, with a 2 mm margin at each edge): the T3 plate is 112 x 51 mm with 11 mm builds, and the
D40 plate is 39.8 mm across with 15 mm builds. The FT-1 thresholds are our estimates from the 76 µm spot and common
LPBF practice, not FT-1 measurements. A wall under 0.4 mm is near the limit and one under 0.2 mm is below it; a
channel under 0.8 mm is near the limit and one under 0.4 mm is below it.

| # | Part | Grade | Status | Piece (full size unless noted) | Bed | What it tests |
|---|---|---|---|---|---|---|
| 1 | [ORNL LPBF 316H HFIR irradiation capsule ("rabbit")](ornl-lpbf-316h-hfir-rabbit-irradiation-capsule/RECONSTRUCTION.md) | B | irradiated in HFIR to about 1 and 2 dpa and removed intact (2024-2025) | [whole part, 64 x 11 x 11 mm](ornl-lpbf-316h-hfir-rabbit-irradiation-capsule/print/whole-part.png) | T3 | the whole in-reactor part: an 11 mm thin-walled housing built lying down (the top of the bore is an overhang) and a perforated end cap |
| 2 | [ORNL LPBF 316L pressure-limiting rabbit capsule](ornl-lpbf-316l-hfir-pressure-limiting-rabbit-capsule/RECONSTRUCTION.md) | B | accepted for HFIR insertion (2025) | [whole part, 64 x 11 x 11 mm](ornl-lpbf-316l-hfir-pressure-limiting-rabbit-capsule/print/whole-part.png) | T3 | the same housing in 316L with a printed rupture-wall end cap: wall thickness against the drawing values |
| 3 | [Westinghouse AM debris-filtering bottom nozzle (AMBN)](westinghouse-am-bottom-nozzle-ambn-farley/RECONSTRUCTION.md) | C | lead use assemblies in Farley and a second US plant since 2024; examined in fall 2025 and reinserted | [filter strip, 8 x 3 cells, 101 x 38 x 11 mm](westinghouse-am-bottom-nozzle-ambn-farley/print/filter-strip-8x3-cells.png) | T3 | 12.6 mm cells, 1 mm debris-mesh struts bridging the open cells, and three thimble and instrument bosses with screw holes |
| 4 | [NUCOBAM / Framatome LPBF 316L debris filter](nucobam-framatome-lpbf-316l-debris-filter-demonstrator/RECONSTRUCTION.md) | C | demonstrator printed and checked; its material was irradiated in BR2 | [11 x 11-cell patch, 44 x 44 x 10 mm](nucobam-framatome-lpbf-316l-debris-filter-demonstrator/print/whole-patch.png) | T3 | 0.45 mm ribs (the drawing's callout, just above the near-limit line) in two lattice layers, and clearing powder from about 120 open cells |
| 5 | [Krško fire-pump impeller (Siemens)](siemens-am-fire-pump-impeller-krsko/RECONSTRUCTION.md) | C | in service at Krško since January 2017, the first printed part in a commercial nuclear plant | [whole part at 0.36x, 39 x 39 x 11 mm](siemens-am-fire-pump-impeller-krsko/print/whole-part-0.36x.png) | T3 | a closed impeller at reduced scale: six blades between two shrouds, and closed passages to clear |
| 6 | [ORNL LPBF 316H molten-salt corrosion liner capsule (for ATR)](ornl-lpbf-316h-inl-atr-molten-salt-corrosion-liner-capsule/RECONSTRUCTION.md) | C | five liners delivered to INL for machining and ATR testing (FY26) | [axial slab, 108 x 20 x 11 mm](ornl-lpbf-316h-inl-atr-molten-salt-corrosion-liner-capsule/print/axial-slab-108mm.png) | T3 | the liner and housing walls built lying down, opened by the cut |
| 7 | [EPRI / Westinghouse LPBF 316L ring flange (ASME data package)](epri-westinghouse-lpbf-316l-ring-flange-end-connection-asme-data-package/RECONSTRUCTION.md) | C | built and sectioned for EPRI's ASME Section III data package (2020) | [gasket-face coupon, 68 x 47 x 11 mm](epri-westinghouse-lpbf-316l-ring-flange-end-connection-asme-data-package/print/flange-face-coupon.png) | T3 | an octagonal ring-joint groove and a 25.4 mm bolt hole, as a code data package would measure them |
| 8 | [Westinghouse thimble-plugging device, printed rodlets](westinghouse-am-thimble-plugging-device-byron-1/RECONSTRUCTION.md) | C | in Byron 1 from March 2020 to fall 2024 (three cycles); now in post-irradiation examination | [rodlet tip, 8.5 x 8.5 x 15 mm](westinghouse-am-thimble-plugging-device-byron-1/print/rodlet-tip-15mm.png) | D40 or T3 | the reduced tip and conical point of a printed 316L rodlet, built point-up |

## Why these

1. **ORNL 316H rabbit capsule.** The best-documented irradiated part in the catalog (grade B): two capsules went
   through HFIR (about 1 and 2 dpa) and came out with no deformation or breach. DOE's AMMT roadmap reports it as the
   first printed part qualified to act as a safety-critical HFIR pressure boundary (an HFIR insertion qualification,
   not an ASME one). It fits T3 whole at full size, so a print compares one-to-one with the real part.
2. **ORNL 316L pressure-limiting capsule.** The same family in FT-1's own 316L, with a printed rupture wall that sets
   the capsule's burst pressure. Grade B; its thin wall is the dimension to measure.
3. **AMBN filter strip.** Westinghouse's Alloy 718 debris-filtering bottom nozzle is the highest-volume printed part
   in sight: every fuel assembly has a bottom nozzle, and Westinghouse targets region reloads in 2028. The strip keeps
   the parts that matter for debris filtering (cells, mesh struts and bosses) at full size. Printed in 316L it tests
   the geometry; the 718 version waits for a nickel powder on FT-1.
4. **NUCOBAM debris filter.** A European demonstrator of the same idea in 316L, with the one stated fine dimension in
   this group (0.45 mm ribs). The patch tests FT-1's thin walls and powder removal from a dense lattice.
5. **Krško impeller.** The first printed part in a commercial nuclear plant, and still running. At 0.36x it tests
   closed impeller passages; a later print can cut a full-size blade sector.
6. **ATR liner capsule.** Printed 316H hardware headed for molten-salt corrosion tests in ATR, with as-printed and
   machined surfaces as the test variable. The slab tests long thin walls built lying down.
7. **EPRI ring flange.** One of the LPBF 316L parts behind the ASME Section III code-case data package. The coupon
   carries a ring-joint groove and a bolt hole, the machined features whose size and finish a code part is judged
   on.
8. **Thimble-plugging device rodlet.** The first printed fuel-assembly part in a US reactor. Only the rodlets were
   printed (onto a wrought 304 plate), so the piece is a rodlet tip. It is the smallest and simplest piece here, a
   quick first 316L print.

## Not printable yet, and why

Most plant parts (valve bodies, impellers, brackets, the Russian baffle fragment, the Chinese chiller cover) are
grade D: no dimension of the part itself is public, so a print would test a guessed shape. Their reconstructions are
still useful for scale, mass and section views, and a public drawing could promote any of them to B or C.

The ranking behind this list is [`rank_print_candidates.py`](rank_print_candidates.py) (geometry grade, service
status, FT-1 fit, fine features and material).
