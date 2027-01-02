# Where the parts sit and how they're tested, outside aerospace (issue 637, thread 2 of issue 569)

Rendered assemblies and test-sequence animations for the six anchor parts of
[issue 569](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/569), whose cross-field synthesis is on
[PR 630](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/630). For each part this folder has:

- where it sits in its turbine, spine, jaw or reactor core: a labeled exploded still, and an assembly animation that
  ends on the part, highlighted;
- one animation of its tests, in thread 3's test order;
- real public photos, drawings and footage beside the renders, credited;
- narration with burned-in captions;
- the part's visible fraction, measured on every frame.

It follows the aerospace wave's assemblies thread, which built the framework
([issue 571](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/571),
[PR 598](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/598)).

**Videos, meshes and data** are on the draft release **`anchors-cross-field-assemblies`** on this repo's
[releases page](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases). Repo members can see a draft;
once someone publishes it, it moves to
[`releases/tag/anchors-cross-field-assemblies`](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases/tag/anchors-cross-field-assemblies).
It holds:

- `cross-field-six-parts-full-cut.mp4` (14:49), with `.srt` captions and chapters: the intro, all six parts and the
  credits;
- one cut per part, each with its `.srt`: `E1-h2-burner.mp4` (2:46), `E2-cooled-vane.mp4` (1:54),
  `I1-interbody-cage.mp4` (2:05), `I3-patient-specific.mp4` (1:37), `N1-debris-filter.mp4` (2:34) and
  `N2-irradiation-capsule.mp4` (2:53);
- `cross-field-narration.m4a`: the full cut's voice track;
- `cross-field-mesh-bundle.zip`: each assembled scene as glTF (`.glb`, one node per component with its label, role
  and fidelity grade), the animated `.blend` scenes for every assembly and test sequence, the six anchor meshes, and
  the rebuilt vane's STEP;
- `cross-field-stills.zip`: the labeled exploded stills, the still-quality in-place frames (1600 x 900) and the
  evidence panels;
- `cross-field-visibility-per-frame.zip`: the part's visible fraction on every frame of every shot;
- `SHA256SUMS`.

The anchor meshes are the field threads' reconstructions, read only:

- energy: [PR 618](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/618);
- medical implants: [PR 600](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/600);
- nuclear fission: [PR 589](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/589).

The exception is the E2 vane, which this thread rebuilt to grade C (see [The E2 vane](#the-e2-vane-rebuilt-to-grade-c)).
Everything around the parts is built in [`scripts/`](scripts/) from public dimensions. Each component carries a
fidelity grade on the catalog's scale:

- **A**: the maker's CAD;
- **B**: a dimensioned drawing or stated dimensions;
- **C**: photos or figures scaled from a known dimension;
- **D**: an envelope or a plausible shape.

These are reconstructions, not the makers' CAD. No partner, export-controlled or naval-propulsion data was used.
The anatomy is a reference body, not a patient, and no patient images are used.

## The six shots

| ID | Anchor part (grade) | System built around it | Script |
|---|---|---|---|
| `E1-h2-burner` | University of Stuttgart micro-tube hydrogen injector, IN718 (B): 87 mm long, 19 micro-tubes, 342 holes of 250 um | One can of a 501F-class can-annular combustor. The injector is the center nozzle of a hydrogen burner face: 61 nozzles of 6 mm and a porous pilot ring, fed by a fuel plenum and 60 lances behind the head-end cover. Around it are the liner (basket), flow sleeve, igniter and crossfire tubes, the transition duct, and the two row-1 vanes this can feeds (E2's rebuild). The casing is ghosted. All D except the vanes | [`e1_burner.py`](scripts/e1_burner.py) |
| `E2-cooled-vane` | 501F-class row-1 turbine vane, the part PSM's GTOP7 prints in its own (proprietary) nickel superalloy (C, rebuilt here): 166 mm span, 247 mm chord | First turbine stage of a 501F-class gas turbine. The other 31 vanes are B (count and flow path from EPRI 1011622). The 16 transition-duct exits, the inner casing, the outer vane carrier, the row-1 blades and disc, the ring segments and the turbine casing are D. A camera-side sector is left open | [`e2_vane.py`](scripts/e2_vane.py) |
| `I1-interbody-cage` | Stryker Tritanium PL cage, Ti-6Al-4V (B): 9 x 28 mm, 10 mm tall, 6 degrees | Lumbar L4-L5 posterior interbody fusion. L3, L4, L5, the L3-L4 and L5-S1 discs and the sacrum come from BodyParts3D (B as anatomy). The L4-L5 disc is removed. A second PL cage (the same mesh, B) sits beside it; the four pedicle screws and two rods are D | [`i1_cage.py`](scripts/i1_cage.py) |
| `I3-patient-specific` | KLS Martin IPS mandible reconstruction plate, Ti-6Al-4V (B): 100 x 8 x 2.5 mm on a 120 degree arc, a bounding box of 89.6 x 29.9 x 2.5 mm. K163579 covers it laser sintered in Ti-6Al-4V (ASTM F136 powder) or machined in CP Ti | Mandible with a segmental defect at the angle, bridged by the plate and a two-segment fibula free flap. The mandible, lower and upper teeth and maxilla come from BodyParts3D. The resection, flap and eight 2.0 mm screws are D. The catalog's flat arc is fitted to the reference jaw's outline; a real IPS plate is designed on the patient's CT | [`i3_plate.py`](scripts/i3_plate.py) |
| `N1-debris-filter` | Westinghouse AM debris-filtering bottom nozzle (AMBN), Alloy 718 (C): 214 mm square | Lower end of a 17x17 PWR fuel assembly on the lower core plate. Grade B, sized from BEAVRS and the AP1000 DCD: 264 fuel rods with bottom end plugs, 24 guide thimbles and the instrument tube. Grade D: the thimble screws, the bottom and first mixing grids, the core plate with flow holes and alignment pins, and the neighboring nozzles (ghosted) | [`n1_nozzle.py`](scripts/n1_nozzle.py) |
| `N2-irradiation-capsule` | ORNL LPBF 316H HFIR rabbit capsule (B): 64 mm long, 11 mm OD, 0.55 mm wall | The HFIR flux trap: the capsule's specimen holder (9.15 mm OD, stated) with four bend bars, a stack of eight more rabbits in the hydraulic tube, the target basket, the inner and outer fuel elements (171 and 369 involute plates, drawn as thin plates), the control cylinder and the beryllium reflector, with a sector cut toward the camera. All D except the holder's diameter | [`n2_capsule.py`](scripts/n2_capsule.py) |

No anchor was swapped for its alternate (T3 for N1, E3 for E2). All six primary meshes were in the field releases
and built cleanly, and the E2 vane could be lifted from grade D to C from a public report. That was the one weak
anchor the request named.

| | |
|---|---|
| ![E1](stills/E1-h2-burner-exploded.jpg) | ![E2](stills/E2-cooled-vane-exploded.jpg) |
| ![I1](stills/I1-interbody-cage-exploded.jpg) | ![I3](stills/I3-patient-specific-exploded.jpg) |
| ![N1](stills/N1-debris-filter-exploded.jpg) | ![N2](stills/N2-irradiation-capsule-exploded.jpg) |

Each labeled still has two insets. Bottom left is the printed part alone: the parts are 3 to 25 cm across, so in
scenes up to 2 m wide some are only a few pixels. Bottom right is the last frame of the assembly shot. Those last
frames are where each animation ends, with the part highlighted and its occluders ghosted. Here they are at still
quality (1600 x 900, 32 samples):

| | | |
|---|---|---|
| ![E1 in place](stills/E1-h2-burner-inplace.jpg) | ![E2 in place](stills/E2-cooled-vane-inplace.jpg) | ![I1 in place](stills/I1-interbody-cage-inplace.jpg) |
| E1: the injector at the center of the burner face, in its can | E2: the vane in its stage, between the duct exits and the blades | I1: the cage in the L4-L5 disc space, between the screws and rods |
| ![I3 in place](stills/I3-patient-specific-inplace.jpg) | ![N1 in place](stills/N1-debris-filter-inplace.jpg) | ![N2 in place](stills/N2-irradiation-capsule-inplace.jpg) |
| I3: the plate across the resected angle and the fibula flap | N1: the nozzle under the rods and thimbles, on the core plate | N2: the capsule in the hydraulic tube, in the stack of rabbits |

The printed part alone, enlarged, is in `stills/<ID>-anchor.jpg`.

## The E2 vane, rebuilt to grade C

The field thread's E2 model was grade D: an envelope of 16 vanes at 520 mm, a 140 mm span and a 115 mm chord. This
thread rebuilt the 501F-class row-1 vane, the part PSM's GTOP7 upgrade prints in its own (proprietary) nickel
superalloy, in [`vane/psm-gtop7-row1-vane/`](vane/psm-gtop7-row1-vane/). Its sources are in
[`RECONSTRUCTION.md`](vane/psm-gtop7-row1-vane/RECONSTRUCTION.md):

- the flow path and the count are stated in EPRI's free public report
  [1011622](https://restservice.epri.com/publicdownload/000000000001011622/0/Product) (W501FC first-stage nozzle,
  2005): hub and tip diameters 66.61 and 79.70 in, so a 166 mm span, and 32 single-vane segments;
- the mean section is digitized from its Fig. 2-5 and scaled two independent ways, by the pitch and by Fig. 2-7's
  surface lengths, which agree within 2.7%. That gives a 247 mm chord, a 142 mm axial chord and a 57 degree stagger;
- the shrouds, rails and cavities are scaled from the report's photos by the stated span. The 48 in-wall channels
  stand in for PSM's unpublished AM cooling, which stays plausible (D);
- the alloy is PSM's own and not public. The
  [Combined Cycle Journal](https://www.ccj-online.com/ccj-65/special-closed-sessions-psm/) says "a proprietary
  nickel-based superalloy and improved coating contribute to longer life" of the vane.
  [GT2023-102648](https://doi.org/10.1115/GT2023-102648) (accepted manuscript on
  [OSTI, 1999065](https://www.osti.gov/biblio/1999065)) reports the vanes past 25,000 hours but doesn't name their
  alloy; it calls ABD-900AM "a potential candidate material to further expand AM opportunities". So the vane's mass,
  about 6.9 kg, is an estimate at 8.2 g/cm3, a typical gamma-prime superalloy.

The rebuilt vane is twice the field model's chord, too big for FT-1 even as a full-size slice. Its print suggestion
is now a full-size trailing-edge coupon: the aft 100 mm of the section and 11 mm of span, with the slots and the last
cavity. FT-1's powders are AlSi10Mg and 316L, so FT-1 prints the coupon's geometry in 316L as a check, and the
superalloy coupons come from a partner's machine, as thread 3 plans
([`qualification/cross-field/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/issue-638-20261223-0210/qualification/cross-field),
PR 642).

## Anatomy

BodyParts3D 4.0, &copy; The Database Center for Life Science, licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
([dbarchive.biosciencedbc.jp](https://dbarchive.biosciencedbc.jp/en/bodyparts3d/download.html)). It is a reference
adult body, not a patient. The I1 scene uses L3, L4, L5, the L3-L4 and L5-S1 discs and the sacrum, plus the L4-L5
disc to size the disc space before it is removed. The I3 scene uses the mandible, the lower and upper teeth and the
maxilla. [`i1_cage.py`](scripts/i1_cage.py) and [`i3_plate.py`](scripts/i3_plate.py) scale the meshes from mm, smooth
them with one subdivision level, cut them and place them. The resections, the fibula flap and the hardware are
drawn by this thread, grade D.

## Fidelity

These are the component grades per scene, from each shot's `scene.json`; the mesh bundle's GLB nodes carry the same
grade per component. The anchors keep their field thread's grade, except E2's vane, which is rebuilt. The
surroundings are mostly D, with B where a dimension or a count is published: the PWR lattice, E2's vane ring and the
BodyParts3D anatomy.

<!-- FIDELITY_TABLE -->
| Part | Anchor (grade) | Components A / B / C / D | Triangles |
|---|---|---|---|
| `E1-h2-burner` | Printed IN718 micro-tube injector (anchor) (B) | 0 / 1 / 1 / 8 | 267,604 |
| `E2-cooled-vane` | Printed row-1 vane, nickel superalloy (anchor) (C) | 0 / 1 / 1 / 6 | 616,384 |
| `I1-interbody-cage` | Printed Ti-6Al-4V PL cage (anchor) (B) | 0 / 6 / 0 / 1 | 169,184 |
| `I3-patient-specific` | Printed Ti IPS reconstruction plate (anchor) (B) | 0 / 3 / 0 / 2 | 142,157 |
| `N1-debris-filter` | Printed Alloy 718 debris-filtering bottom nozzle (anchor) (C) | 0 / 2 / 1 / 4 | 163,154 |
| `N2-irradiation-capsule` | Printed 316H rabbit capsule (anchor) (B) | 0 / 2 / 0 / 7 | 29,304 |
<!-- /FIDELITY_TABLE -->

## Test order

The order comes from thread 3's matrix, `qualification/cross-field/test_matrix.csv` on
[`claude/issue-638-20261223-0210`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/issue-638-20261223-0210/qualification/cross-field)
([PR 642](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/642), issue 638), at the commit named in
[`test_order.csv`](test_order.csv). [`scripts/test_order.py`](scripts/test_order.py) reads the matrix's part-level
rows that have a sequence number and writes `test_order.csv`, mapping each row to a station. If the matrix is
missing, it falls back to this thread's own order and labels every row "provisional"; no row here is provisional.
Every frame of a test animation names its source commit.

This thread polled the matrix every 30 minutes. The renders started at `374a6203`. At `bdcf240a`, `f063d9bb` and
`2a570c9a` the order, the rows and their stations stayed the same: only notes and wording changed, so no station was
re-rendered. The wording changes were:

- I3-T02's standard, and at `2a570c9a` its test, which is now a dimensional inspection of the envelope followed by a
  whole-plate 3D scan;
- I3-T08's test, which now ends with "production record";
- the spine labs' names in the notes.

The captions read `test_order.csv` when the cut is composed, so they name the latest commit. The narration picked up
N1-T08's debris-load limit from the owners group's 46 tests (WCAP-17057-NP), and I3-T02's new wording.

Re-read on 2026-12-23 at `845ca5a9`, thread 3's reply to the synthesis: all 46 rows, with their order, tests,
standards and stations, read the same as at `2a570c9a`. So `test_order.csv` and the cuts still name `2a570c9a`.

| Part | Stations in order: matrix row, test, what the station shows |
|---|---|
| `E1-h2-burner` | 1. T02 CT and dimensional inspection of every article (CT scanner); 2. T03 proof and helium leak test of the fuel circuit (proof and helium leak stand); 3. T04 flow calibration of each circuit (flow bench, tip down into a basin); 4. T09 cut-up of one article (saw, then a polished section); 5. T05 atmospheric combustion rig (atmospheric combustion rig, flame); 6. T06 high-pressure single-burner rig at engine pressure and preheat, hydrogen blends to 100 % (high-pressure rig: steel vessel cut open, quartz liner, flame); 7. T07 post-rig inspection (CT scanner again); 8. T08 engine validation (true-scale 501F-class engine, casing cut, push-in); 9. T10 field validation (site engine with generator, stack and borescope cart; push-in) |
| `E2-cooled-vane` | 1. T02 CT and dimensional inspection (CT scanner); 2. T03 water flow test of the cooling circuit and hot-air thermography of the channels (water flow and hot-air thermography, IR monitor); 3. T04 metallurgical cut-up of one vane (saw, then a polished section); 4. T05 coat the test vanes (plasma spray gun over a turntable); 5. T06 engine validation (true-scale 501F-class engine, casing cut, push-in); 6. T07 field validation (site engine with generator, stack and borescope cart; push-in) |
| `I1-interbody-cage` | 1. T02 CT and dimensional inspection of the test cages (CT scanner); 2. T03 static axial compression of the worst-case construct (ASTM F2077 blocks in a load frame, axial); 3. T04 static compression-shear of the worst-case construct (the same on a 45 degree fixture); 4. T05 static torsion of the worst-case construct (the same with the ram turning); 5. T06 dynamic axial compression to 5,000,000 cycles (axial cycling); 6. T07 dynamic compression-shear to 5,000,000 cycles (compression-shear cycling); 7. T08 dynamic torsion to 5,000,000 cycles (torsion cycling); 8. T09 subsidence into polyurethane foam blocks (cage pressed into foam blocks); 9. T10 expulsion (cage pushed out between foam blocks); 10. T11 impaction (inserter driving the cage in); 11. T12 wear debris assessment of the three dynamic series (digital microscope, beaker, funnel and filter with particles) |
| `I3-patient-specific` | 1. T02 dimensional inspection of the test plates against their CAD: the envelope, then a whole-plate 3D scan (structured-light scanner over a turntable); 2. T03 static four-point bending of the worst-case plate against the predicate (ASTM F382 four-point rollers); 3. T04 bending fatigue of the worst-case plate against the predicate (the same, cycling); 4. T08 per-patient release, each patient a lot of one (the plate on a printed model of the patient's jaw, with witness coupons) |
| `N1-debris-filter` | 1. T02 CT and dimensional inspection of each nozzle (CT scanner); 2. T03 dye penetrant and visual inspection; 50x microstructure of a witness section (dye penetrant under a UV lamp); 3. T04 mechanical tests of the nozzle (load frame); 4. T05 pressure drop (hydraulic flow loop); 5. T06 debris capture efficiency with standard debris sets (flow loop with debris injection); 6. T07 full-assembly flow endurance (full-assembly loop with 264 rods); 7. T08 GSI-191 in-vessel test (loop with a fiber bed on the nozzle); 8. T10 fabricate and insert lead use assemblies (true-scale PWR core; the mast lowers the assembly; push-in); 9. T11 lead use (spent-fuel pool, underwater camera circling) |
| `N2-irradiation-capsule` | 1. T02 dimensional and visual inspection of every component (digital microscope and micrometer); 2. T03 CT of housings and caps (CT scanner); 3. T04 out-of-pile burst tests of sample capsules (burst stand: the capsule ruptures); 4. T05 hydrostatic pressure test of the welded capsules for insertion (hydrostatic proof stand); 5. T06 helium leak test of each sealed capsule (proof and helium leak stand); 6. T09 first irradiation (true-scale HFIR core cut open, the capsule lowered into the flux trap; push-in); 7. T10 post-irradiation examination (hot cell: window, tongs, saw; the capsule cut open) |

One mesh plays every article in a sequence. The matrix tests several articles per row (six or more constructs per
ASTM F2077 test, sample capsules for N2's burst), and the narration says so where it matters.

The engine and reactor tests (E1-T08 and T10, E2-T06 and T07, N1-T10 and T11, N2-T09) are drawn at true scale:

- a 501F-class engine with a cut casing, and a site engine with a generator, stack and borescope cart;
- a PWR core of about 157 assemblies with the refueling mast;
- the spent-fuel pool with an underwater camera;
- HFIR's core.

The camera starts wide and pushes in on the part. The matrix leaves these runs to the engine maker, the utility or
the reactor, so the narration says whose run it is.

## Visibility

`measure_visibility` in [`scripts/lib.py`](scripts/lib.py) samples points on the anchor's surface, area weighted:
900 for the assembly shots, 700 for the test sequences. For each frame it keeps the samples that face the camera
and are not hidden by the anchor itself. It then counts how many are inside the frame and not hidden by any opaque
object. Ghosted objects (`ghost` >= 0.5), cutters and objects flagged `no_occlude` do not count. The visible
fraction is that count over the camera-facing samples.

These are the ways each shot keeps the part visible:

- occluders are ghosted as they arrive or once the part is in place;
- sections are cut with live booleans: the HFIR sector, E2's open sector, the cut-up and hot-cell stations;
- the camera is planned per shot: it is fit to the exploded stack, then pushed in on the part. For a small part in
  a big fixture, the station frames the fixture's working zone (`fit_pts`).

The minimum per shot, and per test station, is in [`visibility_summary.csv`](visibility_summary.csv). The per-frame
CSVs are in the release.

<!-- VIS_TABLE -->
| Part | Shot | Frames | Min visible | At frame | Mean | Frames < 0.5 | Last frame |
|---|---|---|---|---|---|---|---|
| `E1-h2-burner` | assembly | 120 | **0.16** | 85 | 0.81 | 23 | 1.00 |
| `E1-h2-burner` | tests | 353 | **0.00** | 232 | 0.97 | 6 | 1.00 |
| `E2-cooled-vane` | assembly | 120 | **0.14** | 66 | 0.85 | 21 | 1.00 |
| `E2-cooled-vane` | tests | 251 | **0.00** | 132 | 0.95 | 4 | 0.95 |
| `I1-interbody-cage` | assembly | 120 | **0.40** | 63 | 0.90 | 22 | 1.00 |
| `I1-interbody-cage` | tests | 373 | **0.24** | 257 | 0.83 | 55 | 1.00 |
| `I3-patient-specific` | assembly | 120 | **0.88** | 50 | 0.94 | 0 | 0.92 |
| `I3-patient-specific` | tests | 135 | **0.04** | 65 | 0.86 | 15 | 0.99 |
| `N1-debris-filter` | assembly | 120 | **0.21** | 63 | 0.81 | 14 | 1.00 |
| `N1-debris-filter` | tests | 347 | **0.00** | 237 | 0.89 | 7 | 1.00 |
| `N2-irradiation-capsule` | assembly | 120 | **0.72** | 74 | 0.95 | 0 | 0.98 |
| `N2-irradiation-capsule` | tests | 261 | **0.00** | 166 | 0.96 | 3 | 0.90 |

| Part | Test station | Frames | Min visible | At frame | Mean | Frames < 0.5 | Min screen fraction |
|---|---|---|---|---|---|---|---|
| `E1-h2-burner` | 1. ct (E1-T02) | 27 | **1.00** | 1 | 1.00 | 0 | 0.0089 |
| `E1-h2-burner` | 2. leak (E1-T03) | 27 | **1.00** | 35 | 1.00 | 0 | 0.0086 |
| `E1-h2-burner` | 3. flow (E1-T04) | 27 | **0.99** | 91 | 0.99 | 0 | 0.0131 |
| `E1-h2-burner` | 4. cutup (E1-T09) | 27 | **0.86** | 113 | 0.97 | 0 | 0.0087 |
| `E1-h2-burner` | 5. rig (E1-T05) | 27 | **1.00** | 137 | 1.00 | 0 | 0.0133 |
| `E1-h2-burner` | 6. hprig (E1-T06) | 27 | **1.00** | 171 | 1.00 | 0 | 0.0069 |
| `E1-h2-burner` | 7. ct_post (E1-T07) | 27 | **1.00** | 205 | 1.00 | 0 | 0.0089 |
| `E1-h2-burner` | 8. gtengine (E1-T08) | 51 | **1.00** | 239 | 1.00 | 0 | 0.0000 |
| `E1-h2-burner` | 9. field (E1-T10) | 51 | **1.00** | 297 | 1.00 | 0 | 0.0000 |
| `E2-cooled-vane` | 1. ct (E2-T02) | 27 | **1.00** | 1 | 1.00 | 0 | 0.0347 |
| `E2-cooled-vane` | 2. thermography (E2-T03) | 27 | **0.99** | 60 | 1.00 | 0 | 0.0374 |
| `E2-cooled-vane` | 3. cutup (E2-T04) | 27 | **0.79** | 75 | 0.96 | 0 | 0.0174 |
| `E2-cooled-vane` | 4. coat (E2-T05) | 27 | **0.99** | 123 | 1.00 | 0 | 0.0129 |
| `E2-cooled-vane` | 5. gtengine (E2-T06) | 51 | **0.83** | 137 | 0.93 | 0 | 0.0005 |
| `E2-cooled-vane` | 6. field (E2-T07) | 51 | **0.84** | 195 | 0.94 | 0 | 0.0003 |
| `I1-interbody-cage` | 1. ct (I1-T02) | 27 | **1.00** | 1 | 1.00 | 0 | 0.0235 |
| `I1-interbody-cage` | 2. spine_static (I1-T03) | 27 | **0.72** | 49 | 0.85 | 0 | 0.0469 |
| `I1-interbody-cage` | 3. spine_shear (I1-T04) | 27 | **0.34** | 89 | 0.59 | 16 | 0.0870 |
| `I1-interbody-cage` | 4. spine_torsion (I1-T05) | 27 | **0.78** | 111 | 0.97 | 0 | 0.0468 |
| `I1-interbody-cage` | 5. spine_fatigue (I1-T06) | 27 | **0.72** | 155 | 0.89 | 0 | 0.0468 |
| `I1-interbody-cage` | 6. spine_shear_fatigue (I1-T07) | 27 | **0.35** | 189 | 0.63 | 14 | 0.0870 |
| `I1-interbody-cage` | 7. spine_torsion_fatigue (I1-T08) | 27 | **0.78** | 213 | 0.97 | 0 | 0.0468 |
| `I1-interbody-cage` | 8. subsidence (I1-T09) | 27 | **0.24** | 257 | 0.61 | 13 | 0.0464 |
| `I1-interbody-cage` | 9. pushout (I1-T10) | 27 | **0.41** | 299 | 0.63 | 6 | 0.0317 |
| `I1-interbody-cage` | 10. impaction (I1-T11) | 27 | **0.31** | 330 | 0.69 | 5 | 0.0358 |
| `I1-interbody-cage` | 11. debris (I1-T12) | 27 | **1.00** | 362 | 1.00 | 0 | 0.0208 |
| `I3-patient-specific` | 1. scan (I3-T02) | 27 | **1.00** | 1 | 1.00 | 0 | 0.0070 |
| `I3-patient-specific` | 2. fourpoint (I3-T03) | 27 | **0.43** | 56 | 0.69 | 14 | 0.0625 |
| `I3-patient-specific` | 3. fourpoint_fatigue (I3-T04) | 27 | **0.50** | 87 | 0.76 | 0 | 0.0612 |
| `I3-patient-specific` | 4. release (I3-T08) | 27 | **0.99** | 113 | 0.99 | 0 | 0.1553 |
| `N1-debris-filter` | 1. ct (N1-T02) | 27 | **1.00** | 1 | 1.00 | 0 | 0.0303 |
| `N1-debris-filter` | 2. penetrant (N1-T03) | 27 | **1.00** | 35 | 1.00 | 0 | 0.0725 |
| `N1-debris-filter` | 3. static (N1-T04) | 27 | **0.82** | 91 | 0.90 | 0 | 0.0153 |
| `N1-debris-filter` | 4. flowloop (N1-T05) | 27 | **1.00** | 103 | 1.00 | 0 | 0.0229 |
| `N1-debris-filter` | 5. debrisloop (N1-T06) | 27 | **1.00** | 137 | 1.00 | 0 | 0.0228 |
| `N1-debris-filter` | 6. fullloop (N1-T07) | 27 | **0.61** | 196 | 0.66 | 0 | 0.0061 |
| `N1-debris-filter` | 7. gsi191 (N1-T08) | 27 | **1.00** | 205 | 1.00 | 0 | 0.0230 |
| `N1-debris-filter` | 8. reactor (N1-T10) | 51 | **0.60** | 241 | 0.68 | 0 | 0.0002 |
| `N1-debris-filter` | 9. pool (N1-T11) | 45 | **0.77** | 326 | 0.97 | 0 | 0.0004 |
| `N2-irradiation-capsule` | 1. metrology (N2-T02) | 27 | **0.86** | 27 | 0.94 | 0 | 0.0116 |
| `N2-irradiation-capsule` | 2. ct (N2-T03) | 27 | **1.00** | 35 | 1.00 | 0 | 0.0085 |
| `N2-irradiation-capsule` | 3. burst (N2-T04) | 27 | **0.90** | 95 | 0.98 | 0 | 0.0356 |
| `N2-irradiation-capsule` | 4. proof (N2-T05) | 27 | **0.90** | 129 | 0.97 | 0 | 0.0356 |
| `N2-irradiation-capsule` | 5. leak (N2-T06) | 27 | **0.90** | 163 | 0.97 | 0 | 0.0356 |
| `N2-irradiation-capsule` | 6. hfir (N2-T09) | 51 | **1.00** | 171 | 1.00 | 0 | 0.0000 |
| `N2-irradiation-capsule` | 7. hotcell (N2-T10) | 27 | **0.83** | 241 | 0.94 | 0 | 0.0505 |
<!-- /VIS_TABLE -->

Where the numbers dip, and why:

- **The assembly shots** dip while the surroundings fly in, before they are ghosted. That lasts 14 to 23 frames, or
  1 to 2 s, on E1, E2, I1 and N1. Every shot ends with the part at 0.92 to 1.00.
- **The test sequences' overall minimum** falls on travel frames between stations, as the part passes a fixture. The
  station table counts only each station's dwell.
- **Clamped in a fixture:** the blocks cover the part's faces, as in the real test, so they aren't ghosted:
  - I3's four-point stations (0.43 and 0.50): the rollers and the loading block;
  - I1's shear, subsidence, push-out and impaction stations (0.24 to 0.41 at the lowest, 0.59 to 0.69 on average):
    the F2077 blocks or the foam blocks. The cage's sides stay in view.
- **N1's full-assembly loop (0.61):** the 264 rods stand on the nozzle's top plate.
- **N1's reactor and pool stations:** in the first render, the fuel assembly sat on the nozzle and hid its top plate,
  which is the filter itself, so the stations read 0.20 and 0.37. The assembly above the nozzle is now ghosted at both,
  as the assembly shot ghosts the rods, and they read 0.60 and 0.77 (0.68 and 0.97 on average).
- **Screen fraction at the true-scale stations:** the engine, reactor, pool and HFIR stations start wide, where the
  part is a few pixels (at most 0.0005 of the frame) and an orange ring marks it. Then the camera pushes in.
- **N2's assembly:** in the first render the capsule sat inside an uncut hydraulic tube and was hidden for 19 frames.
  The tube now has the same camera-side cut as the rings around it, and the shot's minimum rose from 0.00 to 0.72.

## Evidence beside the renders

Each part's cut ends with an evidence panel: this thread's render of the part in place, beside public images of the
real part, its system or its tests. Every image is credited in [`evidence_credits.csv`](evidence_credits.csv) and on
the panel itself. The panels are in [`stills/`](stills/) as `<ID>-evidence.jpg`.

- **E1:** NASA Lewis's 1998 multipoint lean direct injection array (C-98-1740) and laminated injector (C-98-1739),
  public domain. They are the same many-small-jets idea before printing, not the Stuttgart part. The catalog render
  is beside them. The Stuttgart paper (E3S Web Conf. 663, 01012, CC BY 4.0) has photos of the part and its flames,
  but its site serves a bot check (DataDome) to the runner and through the lab's tunnel. This thread stopped there,
  so the paper is linked, not shown.
- **E2:** an internally cooled HPT nozzle guide vane from a V2500 (Olivier Cleynen, Wikimedia Commons, CC BY-SA
  3.0). Beside it are this thread's grade C rebuild and the field thread's earlier grade D envelope. EPRI's report is
  copyrighted (a free download), so it is linked.
- **I1, I3:** only the catalog reconstructions. Stryker's and KLS Martin's photos are copyrighted, so they are
  linked through the FDA 510(k) summaries (K152304, K163579). No openly licensed photo of either device turned up, and
  no patient images are used.
- **N1:** Westinghouse's patent US 11,120,918 B2, Figs. 1 and 4 (public domain), and the catalog render. Its AMBN
  flysheet photos are copyrighted and linked.
- **N2:** DOE's photo of ORNL's printed 316H capsule housing (energy.gov, credited), plus ORNL's HFIR core plan and
  fuel-element photo (Wikimedia Commons, public domain). Representative footage of HFIR's pool and core comes from a
  DOE video (public domain).
- **Intro:** NASA Glenn's GRX-810 time-lapse (public domain) shows how the parts are made.

No publisher PDF is committed; papers are linked by DOI.

## Narration

[`scripts/narration.py`](scripts/narration.py) holds the caption text per part: the assembly, the exploded view,
each test by thread 3's row id, and the evidence. Every number in it is from the part records, the vane rebuild or
the notes in thread 3's matrix. Its `SAY` table rewrites tokens for the voice: "CT" as letters, "ASTM F2077" as
"F twenty seventy-seven", "Ti-6Al-4V" as "titanium six four", and so on. The voice is
[Piper](https://github.com/rhasspy/piper) TTS with the LJSpeech voice (public domain), synthesized per line. The
captions are timed to it as `.srt` files and burned in. Charts on the test stations are illustrative curves; their
notes carry the sourced numbers.

**Re-voiced openings (C1 and C8 of the issue 569 synthesis, PR 645).** E2's narration now says PSM prints its vane in
its own nickel superalloy, not ABD-900AM, and I3's says the printed plate is Ti-6Al-4V. Their title cards, E2's label
and both stills' titles changed with them. [`scripts/revoice.py`](scripts/revoice.py) composed each part's opening
again (title card, assembly shot and exploded still, with their two narration lines) and spliced it into the cuts
on the release, the E2 and I3 cuts and the full cut. The rest of each cut keeps its frames, captions and voice,
shifted in time; its frames went through one more encode. The E2 assembly shot was rendered again from the scripts,
and I3's from the released `.blend`. Both match the old frames within one level in 255 on average, and E2's
re-measured visibility is the same, frame for frame.

## Candidates for an Unreal pass on BYU's supercomputer

These are draft renders: Cycles on a 4-core runner at 960 x 540 and 6 samples with denoising, so glass, ghosting
and big scenes show noise and flat light. The shots that would gain most from an Unreal pass, with real-time path
tracing, Lumen, Nanite-scale geometry and volumetrics, are:

1. **N1's reactor and pool stations (N1-T10, T11).** The reactor station is a three-loop PWR core of about 157
   assemblies, drawn as plain boxes, with the mast lowering the lead assembly into its slot. The pool station has an
   underwater camera. Nanite would let every assembly carry its 264 rods (about 41,000 in all). Real water, with
   caustics, volumetric scattering and Cherenkov blue, would replace the flat emissive glow.
2. **N2's HFIR station (N2-T09) and the N2 assembly.** The flux trap sits inside 540 involute fuel plates, the
   control cylinder and the reflector. Here the core's glow is an emissive tube, dimmed so that it would not wash out
   the capsule. A volumetric Cherenkov glow would show the core as it looks in DOE's footage in the N2 cut.
3. **E2's and E1's engine and field stations (E1-T08, T10; E2-T06, T07).** A true-scale 501F-class engine, cut open,
   pushes in on a 9 cm injector or a 25 cm vane. Lumen's global illumination inside the casing, and depth of field
   on the push-in, would make the scale legible. Here, flat light and 6 samples leave the inner casing murky.
4. **E2's assembly animation.** 32 vanes, 16 duct exits and a ghosted casing make it the most layered ghosting in the
   set, and the most noise-prone at 6 samples (its visible fraction is in the table above). Unreal's translucency
   sorting and a higher sample count would clean it up.
5. **E1's combustion rigs (E1-T05, T06).** Niagara fluid flames would replace the emissive cones.

The I1 and I3 anatomy shots gain least: they are small, close-up and already read well. Subsurface scattering on
bone would be a nicety. ORC's L40S nodes (partition `m13l`) have NVIDIA's Vulkan and EGL drivers, which a headless
Unreal Movie Render Queue on Linux needs. The mesh bundle's GLBs carry every component's label, role and grade into
an Unreal import.

## Rebuilding

The scripts run in Blender 4.5 LTS (bundled Python), plus plain Python with Pillow, NumPy, ffmpeg and Piper for the
cuts. They read the field threads' meshes from `$FIELD_MESHES` (default `/tmp/fieldmeshes/x`, the three releases
unzipped) and BodyParts3D's OBJs from `$BP3D_OBJ` (default `/tmp/bp3d/obj`).

```bash
cd assemblies/cross-field/scripts
B=blender   # 4.5 LTS
$B -b -P shot.py -- --part e1_burner --shot exploded --out OUT/e1_burner/exploded --quality still
$B -b -P shot.py -- --part e1_burner --shot assembly --out OUT/e1_burner/assembly --measure
$B -b -P shot.py -- --part e1_burner --shot assembly --frames 120 --quality still --out OUT/e1_burner/inplace
$B -b -P tests.py -- --part e1_burner --out OUT/e1_burner/tests --measure
python test_order.py          # re-read thread 3's matrix (fetch its branch first)
python compose.py stills && python compose.py evidence && python compose.py part e1_burner && python compose.py full
python summary.py && python summary.py fidelity && python bundle.py
```

A narration or label change to one part's opening doesn't need the other renders: render that part's exploded and
assembly shots again (or only the assembly frames, from its `.blend` in the mesh bundle), recompose its still with
`compose.py stills <part>` (or `compose.py retitle <part>` when only the title changes), then splice the opening into
the released cuts with `python revoice.py --old-rev <commit of the old narration> <dir of the old cuts> <cut name>
<part> ...`.

The parts are `e1_burner`, `e2_vane`, `i1_cage`, `i3_plate`, `n1_nozzle` and `n2_capsule`. A long test sequence
can be split between processes: `tests.py --frames 1:200` renders a range, and `--frames 9999:1` renders backward
from the end. Each process skips frames already on disk, so two of them started from opposite ends meet in the middle.
[`stations.py`](scripts/stations.py) holds this thread's new test stations: the engine, rig, spine, foam, plate,
loop, reactor, pool, HFIR and hot-cell stations. [`tests.py`](scripts/tests.py) holds PR 598's stations (CT,
pressure, flow, cut-up) and lays out any sequence.
