# Where the parts sit and how they're tested (issue 571, thread 2 of DAL issue 568)

Rendered assemblies and test-sequence animations for the six anchor parts of
[DAL issue 568](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/568), built on
[issue 571](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/571). For each part: where it sits in its
rocket, spacecraft, engine or aircraft (an exploded still and an assembly animation that ends on the part,
highlighted), and one animation of its tests in test order, with real photos, drawings and test footage beside the
renders, narration and captions. The test order is thread 3's final matrix (see [Test order](#test-order): P1, P2 and
P3 were re-cut to it on 18 December, and P3 once more the same day, when the matrix left P3's engine tests to the
engine program).

**Videos, meshes and data** are on the draft release **"Issue 571: where the parts sit and how they're tested (draft
renders)"** on this repo's [releases page](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases) (a draft
is visible to the repo's members until someone publishes it; it then moves to
[`releases/tag/assemblies-571-draft-1`](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases/tag/assemblies-571-draft-1)):

- `six-parts-full-cut.mp4` (10:02, with `.srt` captions and chapters) and one video per part, `P1-injector.mp4` to
  `P6-horn.mp4`, each with its `.srt`;
- `assemblies-571-mesh-bundle.zip`: each assembled scene as glTF (`.glb`, one node per component with its label,
  role and fidelity grade), the animated `.blend` scenes for every assembly and test shot, and the six anchor meshes;
- `assemblies-571-stills.zip`: the labeled exploded stills and full-quality in-place frames at 1600 x 900, and the
  evidence panels;
- `assemblies-571-visibility-per-frame.zip`: the part's visible fraction for every frame of every shot;
- `SHA256SUMS`.

**Watch the full cut:** [YouTube, unlisted](https://www.youtube.com/watch?v=sNtYsQkBKns) (preliminary: draft renders,
so it went up unlisted). Two earlier uploads are still up, since the lab's upload token cannot delete them:
[`pXD0CqHUCnk`](https://www.youtube.com/watch?v=pXD0CqHUCnk) has P1 to P3 in the superseded draft order, and
[`6qb_C5pOjGg`](https://www.youtube.com/watch?v=6qb_C5pOjGg) ends P3's tests with the engine test that thread 3 has
since left to the engine program.

The anchor parts' meshes come from
[aerospace-am-reference-parts](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts) at `561a5fa`
(read only). Everything around them is built in [`scripts/`](scripts/) from public dimensions, and each component
carries a fidelity grade on the catalog's scale: **A** maker's CAD, **B** dimensioned drawing or stated dimensions,
**C** photos or figures scaled from a known dimension, **D** envelope or plausible shape. These are reconstructions,
not the makers' CAD, and no partner or export-controlled data was used.

## The six shots

| ID | Anchor part (grade) | System built around it | Script |
|---|---|---|---|
| `P1-injector` | NASA 1.2K lbf LOX/GH2 shear-coax injector PC020, Inconel 625 (C) | 1.2K lbf thrust chamber: GRCop-84 channel-cooled chamber and nozzle, coolant manifolds, torch igniter, LOX and GH2 feeds, Pc transducer, thrust stand | [`p1_injector.py`](scripts/p1_injector.py) |
| `P2-tank` | SDL / Velo3D half-ESPA propellant tank, Ti-6Al-4V (C) | ESPA ring (62 in, six 15 in ports, B), ESPA-class microsatellite bus, propulsion deck, feed system, four thrusters | [`p2_tank.py`](scripts/p2_tank.py) |
| `P3-fuelnozzle` | GE LEAP fuel nozzle tip, CoCr (D; Delavan's patent tip is the print proxy) | LEAP-class annular combustor: case, liners, dome and swirler cups, 19 nozzles, manifold, first-stage turbine nozzle | [`p3_fuelnozzle.py`](scripts/p3_fuelnozzle.py) |
| `P4-pylonbracket` | Arconic A350 XWB pylon bracket, Ti-6Al-4V (C) | Wing segment, pylon primary box (spars, ribs, side panels), engine mounts, fairings, harness, Trent XWB nacelle | [`p4_pylonbracket.py`](scripts/p4_pylonbracket.py) |
| `P5-kickbracket` | F-22 cockpit kick-panel bracket, titanium (C) | Chined forward fuselage and nose, one-piece canopy (published 140 x 45 x 27 in, B), floor and bulkheads, consoles, instrument panel, ejection seat, pedals, kick panels | [`p5_kickbracket.py`](scripts/p5_kickbracket.py) |
| `P6-horn` | PolarCube 118.75 GHz corrugated feed horn, AlSi10Mg (B) | 3U CubeSat (CDS envelope, B), spinning offset reflector, receiver, calibration target, boards, UHF antennas | [`p6_horn.py`](scripts/p6_horn.py) |

No anchor was swapped for its alternate (Trident II D5 backshell, Bradford Comet bracket, GE90-94B T25 housing):
all six primary meshes were in the catalog and built cleanly.

| | |
|---|---|
| ![P1](stills/P1-injector-exploded.jpg) | ![P2](stills/P2-tank-exploded.jpg) |
| ![P3](stills/P3-fuelnozzle-exploded.jpg) | ![P4](stills/P4-pylonbracket-exploded.jpg) |
| ![P5](stills/P5-kickbracket-exploded.jpg) | ![P6](stills/P6-horn-exploded.jpg) |

Each still has an inset of the printed part alone (the parts are 4 to 30 cm across, so in a scene several meters wide
they are a few pixels) and, bottom right, the last frame of the assembly shot. Those last frames, where each
animation ends with the part highlighted and its occluders ghosted, rendered at full quality:

| | | |
|---|---|---|
| ![P1 in place](stills/P1-injector-in-place.jpg) | ![P2 in place](stills/P2-tank-in-place.jpg) | ![P3 in place](stills/P3-fuelnozzle-in-place.jpg) |
| P1: the injector at the head of the chamber | P2: the tank on the propulsion deck | P3: the tip in its swirler cup |
| ![P4 in place](stills/P4-pylonbracket-in-place.jpg) | ![P5 in place](stills/P5-kickbracket-in-place.jpg) | ![P6 in place](stills/P6-horn-in-place.jpg) |
| P4: the bracket on a pylon rib, holding a harness clamp | P5: the bracket on the floor against the left kick panel | P6: the horn on the receiver, facing the reflector |

## Fidelity

Component grades per scene (from each shot's `scene.json`; the mesh bundle's GLB nodes carry the same grade per component). The anchors keep the catalog's grade; the surroundings are mostly D, with B where a dimension is published (the ESPA ring, the 3U CubeSat envelope, the F-22 canopy).

| Part | Anchor (grade) | Components A / B / C / D | Triangles |
|---|---|---|---|
| `P1-injector` | Printed injector (IN625, anchor) (C) | 0 / 0 / 1 / 9 | 46,492 |
| `P2-tank` | Printed Ti-6Al-4V tank (anchor) (C) | 0 / 1 / 1 / 12 | 25,072 |
| `P3-fuelnozzle` | Printed CoCr fuel nozzle tip (anchor) (D) | 0 / 0 / 0 / 8 | 79,146 |
| `P4-pylonbracket` | Printed Ti-6Al-4V bracket (anchor) (C) | 0 / 0 / 1 / 8 | 7,108 |
| `P5-kickbracket` | Printed titanium kick-panel bracket (anchor) (C) | 0 / 1 / 1 / 7 | 9,072 |
| `P6-horn` | Printed AlSi10Mg feed horn (anchor) (B) | 0 / 2 / 0 / 7 | 28,740 |


## Test order

The order comes from thread 3's final matrix, `qualification/test_matrix.csv` at `0270678`, the head of
[`claude/retry-issue-572-20261217-2207`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/retry-issue-572-20261217-2207/qualification)
([PR 590](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/590), issue 572). The matrix last changed at
`155a475`, the commit that [`test_order.csv`](test_order.csv) and P3's test frames name.
[`scripts/test_order.py`](scripts/test_order.py) reads the matrix's part-level rows with a sequence number and writes
`test_order.csv`; if the matrix is missing it falls back to this thread's own order and labels every row
"provisional". Each frame of a test animation names its source.

The first cuts (17 and 18 December) followed thread 3's first draft, `0799ca6e` on PR 585, which PR 590 superseded.
This thread re-polled PR 585's branch, so it missed the final; the synthesis on
[PR 629](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/629) caught it (check C2 in its
`market/synthesis/CONSISTENCY.md`). On 18 December the three parts whose order changed, P1, P2 and P3, were
re-rendered and re-narrated, and their videos and the full cut were rebuilt around the new test sequences with
[`scripts/splice.py`](scripts/splice.py), which keeps every other second of the released cuts as it was. P4, P5 and
P6 have the same order in both matrices and were not re-cut, so their test frames still name `0799ca6e`. The final
rewords some of their rows: P4-T04's static test is "no detrimental deformation" at limit load and ultimate load
"held 3 s", where the P4 narration says "with no yield"; P6-T04, T06, T07 and T08 add detail (near 118.75 GHz;
14.1 Grms for 1 min per axis; protoflight margins; "a pattern cut").

That re-cut read the matrix at `a92010e`, the commit its request named. At the same time (19:37 UTC), thread 3 dropped
P3-T09, P3's engine tests (the 150-hour endurance run, the initial maintenance inspection test and teardown), at
`155a475`. Like P1's engine-level hot fire, they belong to the engine program: the matrix stops at the part's own tests
and the FAA's findings on them. So the re-cut P3 still ended in an engine test cell, which the synthesis flagged as
check C10. The same day P3's test sequence was rendered again without the engine scene. Its last station, the
coking rig, now closes the sequence, and its line says who runs the engine tests. P3's video and the full cut were
spliced around it as before. No other row differs between `a92010e` and `0270678`, so P1 and P2, whose frames name
`a92010e`, were not re-cut.

| Part | Stations in order (matrix row) | Changed from the draft |
|---|---|---|
| `P1-injector` | CT and first article (T03), proof at 1.2x and helium leak (T05), water cold flow (T06), hot fire of two units to 2x service life (T07), post-fire CT, flow re-check and sectioning (T08), cut-up of the pre-production article (T04), a third unit held at 1.5x MEOP, then taken to failure (T11) | T11 added |
| `P2-tank` | SDL's campaign. On SN1: CT (T03), proof at 600 psi (T04), 800 psi hold (T08), 80 cycles from 50 to 400 psi (T07), random vibration at 14.1 Grms, pressurized and 70% full of water (T06), 12 thermal cycles from -20 to 80 &deg;C (T11), leak tests (T05), CT again (T09). SN2 cycled to failure: more than 1,000 cycles (1,005) against the 80 required (T12). SN6 taken to failure at 1,875 psi, 4.7x MEOP, by a crack through the 0.125 in wall (leak before burst), then fractography (T13) | reordered; T11, T12 and T13 added; T08 is now a hold, not the burst; T09 is CT, not the cut-up |
| `P3-fuelnozzle` | CT and first article (T03), proof and leak (T04), flow number and spray pattern (T05), burst test of three tips, which hold without bursting (T11), vibration endurance (T06), combustor sector rig (T07), coking and thermal cycling (T08). The engine tests that follow belong to the engine program | T11 added; T09, the engine tests, dropped at `155a475` |
| `P4-pylonbracket` | CT and first article (T03), static to limit and ultimate (T04), fatigue to 2 to 3 lives (T05), fit check on the pylon (T06) | none (not re-cut) |
| `P5-kickbracket` | first article, CT and fit (T01), static (T02), durability (T03), trial installation and monitoring (T05) | none (not re-cut) |
| `P6-horn` | CT (T02), surface roughness (T03), return loss (T04), gain and patterns (T05), random vibration (T06), thermal vacuum (T07), post-environment RF check (T08) | none (not re-cut) |

One mesh plays every article in a sequence. Where the matrix tests a different unit, the caption and the narration
say so (P1's third unit; P2's SN2 and SN6), and P1's unit arrives whole at T11 after the cut-up.

## Visibility

`measure_visibility` in [`scripts/lib.py`](scripts/lib.py) samples points on the anchor's surface (area weighted: 900
for the assembly shots, 700 for the test sequences). For each frame it keeps the samples that face the camera and are
not hidden by the anchor itself, then counts how many are inside the frame and not hidden by any opaque object
(ghosted objects, `ghost` >= 0.5, do not count). The visible fraction is that count over the camera-facing samples.
Occluders are ghosted as they arrive or once the part is in place, sections are cut with live booleans (chamber,
combustor, test articles in the cut-up station), and the camera is planned per shot (fit to the exploded stack, then
pushed in on the part). The minimum per shot, and per test station, is in
[`visibility_summary.csv`](visibility_summary.csv):

| Part | Shot | Frames | Min visible | At frame | Mean | Frames < 0.5 | Last frame |
|---|---|---|---|---|---|---|---|
| `P1-injector` | assembly | 120 | **0.76** | 24 | 0.95 | 0 | 1.00 |
| `P1-injector` | tests | 237 | **0.73** | 166 | 0.99 | 0 | 1.00 |
| `P2-tank` | assembly | 120 | **0.42** | 62 | 0.99 | 1 | 1.00 |
| `P2-tank` | tests | 339 | **0.94** | 232 | 1.00 | 0 | 1.00 |
| `P3-fuelnozzle` | assembly | 120 | **0.37** | 53 | 0.90 | 21 | 1.00 |
| `P3-fuelnozzle` | tests | 315 | **0.64** | 203 | 0.98 | 0 | 0.98 |
| `P4-pylonbracket` | assembly | 120 | **0.35** | 61 | 0.95 | 1 | 0.96 |
| `P4-pylonbracket` | tests | 135 | **0.57** | 30 | 0.93 | 0 | 0.88 |
| `P5-kickbracket` | assembly | 120 | **0.89** | 99 | 0.98 | 0 | 0.90 |
| `P5-kickbracket` | tests | 135 | **0.62** | 30 | 0.97 | 0 | 1.00 |
| `P6-horn` | assembly | 120 | **0.86** | 46 | 1.00 | 0 | 1.00 |
| `P6-horn` | tests | 237 | **0.67** | 133 | 0.97 | 0 | 0.95 |

Where the minima come from:

- **Assembly shots.** The dips come while the surroundings fly in, before anything is ghosted, and last one to three
  frames: P1 at frame 24 (0.76), P2 at frames 60 to 62 (0.42), P3 at frame 53 (0.37) and P4 at frame 61 (0.35),
  when the bracket is still only a few pixels in a wide shot of the whole pylon. P3's tip also sits in its swirler cup
  behind the dome and liners, so from frame 66, when the combustor has closed around it, until the liners and case
  ghost at frame 86, about 42% of it is visible. Every assembly shot ends with the part at least 90% visible (last
  column).
- **Test sequences.** Every station's dwell stays at 0.75 or more; the lowest frames are travel between stations.
  P1's lowest is frame 166 (0.73), as the injector rises out of the CT cabinet behind its detector panel; P2's is
  frame 232 (0.94), leaving the leak station. P3's is frame 203 (0.64), as the tip enters the coking furnace behind
  its side wall; a few frames earlier (198 and 199, both about 0.69) it rises out of the sector rig's duct. The
  single 0.00 of P3's earlier cut, the camera's move into the engine test cell, went with that scene. The last column
  of the station table is the part's projected area as a fraction of the frame.
- **The cut-up, measured again.** The first cuts reported 0.45 for P1 and 0.21 for P2 while the saw passed through
  the part. Those numbers drew their samples from the part as the cut-up had already sectioned it: the cut-up was the
  last station, and the samples were drawn in the state the setup left the scene in. `measure_visibility` now samples
  at frame 1, with the part whole. In the re-cut, P1's cut-up measures 0.89 at the saw, and P2 has no cut-up. No
  other shot cuts its part, so the other numbers are unchanged.

<details><summary>Minimum per test station (the dwell at each station; travel between stations excluded)</summary>

| Part | Test station | Frames | Min visible | At frame | Mean | Frames < 0.5 | Min screen fraction |
|---|---|---|---|---|---|---|---|
| `P1-injector` | 1. ct (P1-T03) | 27 | **1.00** | 1 | 1.00 | 0 | 0.0445 |
| `P1-injector` | 2. proof (P1-T05) | 27 | **1.00** | 35 | 1.00 | 0 | 0.0455 |
| `P1-injector` | 3. flow (P1-T06) | 27 | **0.98** | 95 | 0.99 | 0 | 0.0427 |
| `P1-injector` | 4. hotfire (P1-T07) | 27 | **1.00** | 103 | 1.00 | 0 | 0.0091 |
| `P1-injector` | 5. ct_post (P1-T08) | 27 | **1.00** | 137 | 1.00 | 0 | 0.0489 |
| `P1-injector` | 6. cutup (P1-T04) | 27 | **0.89** | 177 | 0.98 | 0 | 0.0222 |
| `P1-injector` | 7. burst (P1-T11) | 27 | **1.00** | 205 | 1.00 | 0 | 0.0454 |
| `P2-tank` | 1. ct (P2-T03) | 27 | **1.00** | 1 | 1.00 | 0 | 0.0479 |
| `P2-tank` | 2. proof (P2-T04) | 27 | **1.00** | 35 | 1.00 | 0 | 0.0494 |
| `P2-tank` | 3. hold (P2-T08) | 27 | **1.00** | 69 | 1.00 | 0 | 0.0494 |
| `P2-tank` | 4. cycle (P2-T07) | 27 | **1.00** | 103 | 1.00 | 0 | 0.0494 |
| `P2-tank` | 5. vibe (P2-T06) | 27 | **1.00** | 137 | 1.00 | 0 | 0.0218 |
| `P2-tank` | 6. thermal (P2-T11) | 27 | **1.00** | 171 | 1.00 | 0 | 0.0388 |
| `P2-tank` | 7. leak (P2-T05) | 27 | **1.00** | 205 | 1.00 | 0 | 0.0494 |
| `P2-tank` | 8. ct_post (P2-T09) | 27 | **1.00** | 239 | 1.00 | 0 | 0.0470 |
| `P2-tank` | 9. cycle_fail (P2-T12) | 27 | **1.00** | 273 | 1.00 | 0 | 0.0494 |
| `P2-tank` | 10. burst (P2-T13) | 27 | **1.00** | 307 | 1.00 | 0 | 0.0493 |
| `P3-fuelnozzle` | 1. ct (P3-T03) | 27 | **1.00** | 1 | 1.00 | 0 | 0.0467 |
| `P3-fuelnozzle` | 2. proof (P3-T04) | 27 | **1.00** | 35 | 1.00 | 0 | 0.0480 |
| `P3-fuelnozzle` | 3. flow (P3-T05) | 27 | **0.99** | 69 | 0.99 | 0 | 0.0387 |
| `P3-fuelnozzle` | 4. burst (P3-T11) | 27 | **1.00** | 103 | 1.00 | 0 | 0.0480 |
| `P3-fuelnozzle` | 5. vibe (P3-T06) | 27 | **1.00** | 137 | 1.00 | 0 | 0.0216 |
| `P3-fuelnozzle` | 6. rig (P3-T07) | 27 | **0.91** | 197 | 0.97 | 0 | 0.0367 |
| `P3-fuelnozzle` | 7. coking (P3-T08) | 105 | **0.96** | 205 | 0.98 | 0 | 0.0379 |
| `P4-pylonbracket` | 1. ct (P4-T03) | 27 | **1.00** | 1 | 1.00 | 0 | 0.0346 |
| `P4-pylonbracket` | 2. static (P4-T04) | 27 | **0.92** | 45 | 0.96 | 0 | 0.0204 |
| `P4-pylonbracket` | 3. fatigue (P4-T05) | 27 | **0.75** | 87 | 0.91 | 0 | 0.0194 |
| `P4-pylonbracket` | 4. fit (P4-T06) | 27 | **0.79** | 110 | 0.88 | 0 | 0.0653 |
| `P5-kickbracket` | 1. ct (P5-T01) | 27 | **1.00** | 1 | 1.00 | 0 | 0.0247 |
| `P5-kickbracket` | 2. static (P5-T02) | 27 | **0.84** | 54 | 0.92 | 0 | 0.0138 |
| `P5-kickbracket` | 3. fatigue (P5-T03) | 27 | **0.92** | 76 | 0.99 | 0 | 0.0130 |
| `P5-kickbracket` | 4. fit (P5-T05) | 27 | **1.00** | 103 | 1.00 | 0 | 0.0447 |
| `P6-horn` | 1. ct (P6-T02) | 27 | **1.00** | 1 | 1.00 | 0 | 0.0304 |
| `P6-horn` | 2. rough (P6-T03) | 27 | **0.99** | 49 | 1.00 | 0 | 0.0286 |
| `P6-horn` | 3. s11 (P6-T04) | 27 | **0.94** | 69 | 0.94 | 0 | 0.0268 |
| `P6-horn` | 4. pattern (P6-T05) | 27 | **0.83** | 105 | 0.88 | 0 | 0.0399 |
| `P6-horn` | 5. vibe (P6-T06) | 27 | **0.99** | 137 | 1.00 | 0 | 0.0156 |
| `P6-horn` | 6. tvac (P6-T07) | 27 | **1.00** | 171 | 1.00 | 0 | 0.0196 |
| `P6-horn` | 7. s11_post (P6-T08) | 27 | **0.94** | 205 | 0.94 | 0 | 0.0269 |

</details>

## Evidence

[`evidence_credits.csv`](evidence_credits.csv) lists every image and clip in the cuts with what it shows, its credit,
license and source. Public-domain US government works come first (NASA, U.S. Air Force, U.S. Space Force), then
NASA/JPL-Caltech (credited, JPL image use policy) and the catalog's own reconstructions (MIT). Copyrighted pictures of
the real parts (SDL/Velo3D's tank, GE's nozzle, Airbus's pylon bracket, the NIST/CU Boulder horn paper) are linked,
not shown. Test footage is NASA's and representative, never the part itself: Marshall's printed rotating detonation
rocket engine firing (2023) for P1, the Webb telescope on Goddard's shaker for P2, and ICESat-2's ATLAS going into a
thermal vacuum chamber for P6; NASA Glenn printing GRX-810 (2023) opens the full cut.

## Narration and captions

Text in [`scripts/narration.py`](scripts/narration.py), spoken by [Piper](https://github.com/rhasspy/piper) with
the LJSpeech voice (public domain). Captions are burned in and also shipped as `.srt` files next to each video. The
test lines of P1, P2 and P3 were rewritten from the final matrix for the re-cut, with the same voice, and P3's last
line again when its engine tests left the matrix; the rest of the narration is as first released.

While a narration line runs longer than its station's clip, the re-cut test sequences (P1, P2, P3) hold on the
station's action: the flame, the spray, the rupture. P3's last station, the coking rig, instead dwells 104 frames
rather than 26, so the furnace keeps cycling through its longer line. The released P4, P5 and P6 sequences hold on
each station's last frame, where some stations have already stopped.

## Rebuild

```bash
# Blender 4.5 LTS; the reference-parts repo cloned (read only) to /tmp/aero or $AERO_PARTS
cd assemblies/scripts
blender -b -P shot.py  -- --part p1_injector --shot exploded --out /tmp/dal571/out/p1_injector/exploded
blender -b -P shot.py  -- --part p1_injector --shot assembly --out /tmp/dal571/out/p1_injector/assembly --measure
blender -b -P tests.py -- --part p1_injector --out /tmp/dal571/out/p1_injector/tests --measure
blender -b -P shot.py  -- --part p1_injector --shot export --out /tmp/dal571/bundle   # GLB of the assembled scene
python test_order.py          # test order from thread 3's matrix (default: its head, 0270678)
python compose.py stills      # labeled exploded stills
python compose.py part p1_injector && python compose.py full   # narrated, captioned videos
python summary.py             # visibility_summary.csv
```

Each re-cut rendered only the test sequences that changed (P1's, P2's and P3's against `a92010e`, then P3's against
`0270678`), and spliced them into the previous release's videos (in `$DAL571_OLD`) in place of the old ones:

```bash
blender -b -P tests.py -- --part p3_fuelnozzle --out /tmp/dal571/out/p3_fuelnozzle/tests --measure --save-blend
python compose.py segment tests:p3_fuelnozzle   # the narrated test sequence alone (and segment credits)
python splice.py part p3_fuelnozzle             # P3-fuelnozzle.mp4 and .srt: the release with the new sequence in place
python splice.py full                           # the full cut, its .srt and chapters
```

Renders: Cycles on the runner's 4-core CPU (the first cuts ran at most 3 Blender workers at once; the re-cuts ran one,
Blender 4.5.5). Stills 1600 x 900 at 32 samples; animations 960 x 540 at 6 samples with OpenImageDenoise, 12 frames
per second, upscaled to 720p in the cut.

## What an Unreal pass on BYU's supercomputer would add

Ranked by what a real-time-GI, volumetric renderer (Unreal's Lumen, Nanite and Niagara, on ORC's L40S nodes, which
have NVIDIA's Vulkan drivers) would add over these 6-sample Cycles drafts:

1. **P1 hot fire and P3 sector rig** (test stations P1-T07 and P3-T07): the flames and plumes
   are emissive cones here. Volumetric fire, exhaust and shock diamonds carry the most new information per frame.
2. **P5 cockpit end shot**: light through the gold-coated canopy onto the footwell, the displays and the kick panel
   is an interior global-illumination problem that a few Cycles samples render flat and noisy.
3. **P4 pylon**: the A350's real context (the full wing, the fuselage, an apron) at airport scale; Nanite would let
   a high-polygon aircraft carry the 113 mm bracket without decimation.
4. **P2 and P6 in orbit**: the ESPA stack and the CubeSat against Earth with sun and Earth-shine lighting.

The CT, proof, static, fatigue and fit stations gain little: they are simple fixtures. The GLBs in the mesh bundle
import into Unreal directly, with each component's grade in its node extras.

