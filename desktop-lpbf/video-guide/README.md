# Desktop LPBF: a guide to the videos, CAD, drawings and BOM (issue #465)

This page answers [issue #465](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/465), which was asked
while reviewing the
[desktop LPBF playlist](https://www.youtube.com/playlist?list=PLJTfUb9qpleg) for manufacturability. It covers:

- where the CAD and dimensioned drawings are, and how to measure them without editing anything;
- where the BOM and the stock sizes are;
- which part is on screen at each moment of the build video, with its drawing number and BOM line;
- what appears in the other videos;
- why the videos have no text.

**The design is not on `main`.** All of it is in [PR #266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266),
in the `desktop-lpbf/` folder on branch
[`claude/issue-260-20261113-2332`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/issue-260-20261113-2332/desktop-lpbf).
This is why it doesn't show up when you browse the repository's front page. The links below are pinned to that branch's
head on 2026-12-16, [`207e941`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/207e9418ac1a6c52731492f1e2760f404515a6a3/desktop-lpbf),
so they keep working as the branch moves. Open the branch link above for the latest state.

**Every video in the playlist shows the design as of 2026-11-30** (DAL commits `7a92220` and `61c286c`, which have the same
geometry). The design has changed since then, about 300 commits on `desktop-lpbf/`. Among the changes are the overflow bin
in place of the funnel and jar, brush powder recovery, the Ø100 × 8 mm window, zero-point clamps 44 mm lower, monitoring
ports, the tensile-bar modules (B3, M50C) and new stock sizes. Use the videos to find your way around the machine, and the
drawings at the branch head to check dimensions and manufacturability. The notes in the tables below flag where a part has
changed.

## 1. CAD and dimensions

`H` below is the branch head (`207e941`).

| What | Where | Use it for |
|---|---|---|
| **Shop drawings, all in one PDF** | [`drawings/drawing-set.pdf`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/207e9418ac1a6c52731492f1e2760f404515a6a3/desktop-lpbf/drawings/drawing-set.pdf) (12 MB) | Dimensions. First come six assembly sheets with numbered balloons, then 182 part sheets in drawing-number order (DLP-001 to DLP-182). Sheets are ANSI B, third-angle projection, in millimeters. Each sheet has ordinate dimensions, a hole and feature table, and material, finish, quantity, BOM line and mass in the title block. |
| One part per file | [`drawings/pdf/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/207e9418ac1a6c52731492f1e2760f404515a6a3/desktop-lpbf/drawings/pdf) and [`drawings/dxf/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/207e9418ac1a6c52731492f1e2760f404515a6a3/desktop-lpbf/drawings/dxf) | The DXFs are 1:1 on layers `VISIBLE`, `HIDDEN`, `DIM` and `TEXT`. To measure something the sheet doesn't dimension (a curved or sloped face), open the DXF in any 2-D viewer. |
| Which drawing is which | [`drawings/index.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/207e9418ac1a6c52731492f1e2760f404515a6a3/desktop-lpbf/drawings/index.csv) | One row per drawing: name, module, made from stock or sheet, quantity, material, finish, BOM line, mass, overall size. |
| What the assembly balloons point at | [`drawings/assembly/balloons.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/207e9418ac1a6c52731492f1e2760f404515a6a3/desktop-lpbf/drawings/assembly/balloons.csv) | Blue balloons are made parts, with their DLP number. Gray balloons are bought parts, with their BOM line and vendor part number. |
| **The whole machine in 3-D** | [`cad/out/desktop-lpbf-low.step`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/207e9418ac1a6c52731492f1e2760f404515a6a3/desktop-lpbf/cad/out/desktop-lpbf-low.step) (46 MB) | Measuring anything in 3-D. This is the M50 machine, 292 parts, exported 2026-12-06. It has the overflow bin and the door balance, but not the monitoring hardware or the brush cartridge. GitHub can't preview a file this size: use the page's download button. |
| The same STEP as the videos show it | [`cad/out/desktop-lpbf-low.step` at `7a92220`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7a922200248bf3738292032c9b099b9b22bee821/desktop-lpbf/cad/out/desktop-lpbf-low.step) (45 MB) | Matching a frame of a video exactly. The drawings didn't exist yet at that commit. |
| The model's source | [`cad/lpbf_low.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/207e9418ac1a6c52731492f1e2760f404515a6a3/desktop-lpbf/cad/lpbf_low.py), [`cad/module_params.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/207e9418ac1a6c52731492f1e2760f404515a6a3/desktop-lpbf/cad/module_params.py) | The source of truth. The model is CadQuery (Python), and every dimension is a number in this code. The STEP and the drawings are both generated from it. |

**Don't use `cad/out/desktop-lpbf.step`** (10 MB, no `-low`). It is the first design, from before the low-profile one,
last written 2026-11-17 by `cad/lpbf_model.py`. It is not the machine in the videos.

**Measuring without editing.** Download the STEP and open it in any free viewer with a measure tool, for example
eDrawings Viewer, FreeCAD, or Autodesk Viewer in a browser. You can also import it into a new Onshape document.
Onshape's measure tool reports the distance, angle or diameter between any faces or edges you select. Nothing you do
there can change the repository's model. For 2-D, open a part's DXF in the same tools, or LibreCAD.

**Read the drawings' caveats before trusting a number.** The sheets are generated from the model and **no machinist or
engineer has checked them**; every sheet says so in red. Holes are drawn at the size the model cuts them, so tapped holes
appear at their nominal diameter: take the thread or fit from the feature table. 158 hole rows on 81 sheets have no
specification yet. The general tolerance and surface finish in the title blocks are suggested defaults. The full list is
in [`drawings/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/207e9418ac1a6c52731492f1e2760f404515a6a3/desktop-lpbf/drawings/README.md#known-limits).

## 2. BOM and stock

There is one BOM for bought items, plus a few more detailed lists. Stock for the made parts is in the machining review
and the drawings rather than in the BOM.

| What | Where |
|---|---|
| **BOM, bought items** (71 lines in 16 subsystems: spec, vendor part, quantity, price range, source) | [`bom.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/207e9418ac1a6c52731492f1e2760f404515a6a3/desktop-lpbf/bom.csv), also as a table in the [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/207e9418ac1a6c52731492f1e2760f404515a6a3/desktop-lpbf/README.md) |
| The detailed lists behind some BOM lines | [`fasteners.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/207e9418ac1a6c52731492f1e2760f404515a6a3/desktop-lpbf/fasteners.csv) (every screw, insert and pin; line FX), [`mcmaster-parts.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/207e9418ac1a6c52731492f1e2760f404515a6a3/desktop-lpbf/mcmaster-parts.csv), [`vendor-parts.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/207e9418ac1a6c52731492f1e2760f404515a6a3/desktop-lpbf/vendor-parts.csv), [`optics-bom.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/207e9418ac1a6c52731492f1e2760f404515a6a3/desktop-lpbf/optics-bom.csv), [`electrical-bom.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/207e9418ac1a6c52731492f1e2760f404515a6a3/desktop-lpbf/electrical-bom.csv), [`monitoring-bom.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/207e9418ac1a6c52731492f1e2760f404515a6a3/desktop-lpbf/monitoring-bom.csv), [`seal-parts.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/207e9418ac1a6c52731492f1e2760f404515a6a3/desktop-lpbf/seal-parts.csv), [`safety-parts.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/207e9418ac1a6c52731492f1e2760f404515a6a3/desktop-lpbf/safety-parts.csv), [`tooling-bom.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/207e9418ac1a6c52731492f1e2760f404515a6a3/desktop-lpbf/tooling-bom.csv) |
| **Stock for each machined part** (76 parts: material, stock size, machine, setups, time) | [`analysis/out/machining/dfm.json`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/207e9418ac1a6c52731492f1e2760f404515a6a3/desktop-lpbf/analysis/out/machining/dfm.json), explained in [`machining.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/207e9418ac1a6c52731492f1e2760f404515a6a3/desktop-lpbf/machining.md) |
| **The two joined, one row per drawing** (new here) | [`made-parts-stock.csv`](made-parts-stock.csv) |
| The raw stock to buy | BOM lines G1 (chamber plates), B1 (316 bar, tube and plate for the build modules), F4 (MIC-6 base plates), F5 (optics bridge and posts), H1 (Macor rod, shields), R1 (reservoir sheet) |

[`made-parts-stock.csv`](made-parts-stock.csv) has all 182 drawings from `drawings/index.csv` (number, name, module,
quantity, material, finished size, mass, BOM line, finish, sheet). For the 81 drawings the machining review covers, it
also gives that review's stock size and machine. The other 101 are sheet parts (30) and parts that review doesn't size
(71), mostly the S25, L75, B3 and M50C modules' own parts, the monitoring hardware, the guard's light traps and the purge
parts. Like the review, it gives a stock **size**, not a cut list or a quote. It was joined on 2026-12-16 from `207e941`.

**The sources disagree on some blank sizes, which is worth raising in a manufacturability review.** This was already
true at the video's own commit (`7a92220`), so it isn't a change made since:

| Part | Build animation (video captions) | Machining review (`dfm.json`) | BOM |
|---|---|---|---|
| Chamber frame (DLP-030) | 12.5 × 9 × 5.5 in. 6061-T651 | 13 × 9.5 × 5.5 in. | G1: 5-1/2 in. plate cut to 9.5 × 15 in. |
| Chamber floor plate (DLP-031) | 12.5 × 9 × 1 in. | 1 in. plate, 228 × 318 mm | G1: McMaster 89155K165, 1 in. plate |
| M50 module body (DLP-042) | 4 in. bar, 1/2 in. plate, 2-1/4 × 1/4 in. tube (11119N55) | 4 in. bar, 3/4 in. plate, 2-1/2 in. tube | B1: 9260K5 bar, 11119N55 tube, plate "not fetched" |

## 3. The playlist

The playlist has 21 entries, oldest first. They are four videos, each rendered several times. "Stage 1" means a
PyVista render; "Unreal" means the same scenes and camera moves rendered again in Unreal Engine 5. Every entry is
unlisted.

| # | Video | Render | Notes |
|---|---|---|---|
| 1 | 2, installation | stage 1 | Printer on the island: wrong place, replaced by #5 |
| **2** | **1, machining and assembly** | **stage 1** | The one asked about. Timestamps in §4 |
| 3 | 4, one full cycle | stage 1 | Printer on the island, replaced by #6 |
| **4** | **1, machining and assembly** | **stage 1, labeled** | **The same frames as #2, with 51 part and subsystem labels** |
| 5 | 2, installation | stage 1 | Printer in the atomizer enclosure, the confirmed place |
| 6 | 4, one full cycle | stage 1 | Enclosure layout |
| 7 | 1, machining and assembly | Unreal | Same timing as #2 |
| **8** | **1, machining and assembly** | **Unreal, labeled** | Same labels as #4 |
| 9, 11 | 2, installation | Unreal | #11 replaces #9 (lit chamber) |
| 10, 12 | 4, one full cycle | Unreal | #12 replaces #10 |
| 13 | 3, two arms arrive | stage 1 preview | |
| 14 | 2, installation | stage 1 preview | |
| 15 | 1, machining and assembly | stage 1 preview | Same timing as #2 |
| 16 | 4a, the powder made | stage 1 preview | Video 4 was split in two |
| 17 | 1, machining and assembly | Unreal (BYU supercomputer) | Latest render of video 1; same timing as #2 |
| 18 | 2, installation | Unreal (BYU supercomputer) | Latest |
| 19 | 3, two arms arrive | Unreal (BYU supercomputer) | Latest |
| 20 | 4a, the powder made | Unreal (BYU supercomputer) | Latest |
| 21 | 4b, the print and the turnaround | Unreal (BYU supercomputer) | Latest |

The scripts and notes for all of them are in byu-vcl:
[issue #444](https://github.com/vertical-cloud-lab/byu-vcl/issues/444) (the request) and PRs
[#448](https://github.com/vertical-cloud-lab/byu-vcl/pull/448), [#449](https://github.com/vertical-cloud-lab/byu-vcl/pull/449) (the labels),
[#451](https://github.com/vertical-cloud-lab/byu-vcl/pull/451) and [#488](https://github.com/vertical-cloud-lab/byu-vcl/pull/488),
in `lpbf-videos/`.

**A captioned version of the build video also exists.** Video 1 is this repository's own build animation with its
captions turned off. With them on, every step names its part, stock, screws and process:

- version 4 at [youtu.be/X_4BOucR8GU](https://youtu.be/X_4BOucR8GU) (public), the same renderer and design as video 1;
- version 5.1 at [youtu.be/S6jE4YJtS8E](https://youtu.be/S6jE4YJtS8E) (unlisted), a fix to version 5,
  [youtu.be/O9lfApf5Cu4](https://youtu.be/O9lfApf5Cu4) (public). Version 5 is from 2026-12-06, so it is newer than any
  video in the playlist. It shows the monitoring ports, the overflow bin and the door balance, and adds two chapters.

[`build-sequence.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/207e9418ac1a6c52731492f1e2760f404515a6a3/desktop-lpbf/build-sequence.md)
describes every version.

## 4. Video 1 (playlist #2): what is on screen, and when

These times are exact for the 2:01 cut at #2. They also hold for #4 (the same frames, labeled) and for #7 and #8 (the
same camera moves, rendered in Unreal). #15 and #17 are later renders whose seven chapters have the same lengths to the
frame, so the times should hold for them too.
[`video1-steps.csv`](video1-steps.csv) lists all 160 steps with the caption each would have had, quoted as the renderer
wrote it. [`video1-captions.json`](video1-captions.json) has the same list with frame numbers. §7 says how they were
recovered.

"Drawing" is the DLP sheet at the branch head. Where a module's part is drawn on another module's sheet, the note says so
(the index's `also` column). "BOM" is the line in `bom.csv`. "—" means a bought or standard part with no drawing.

**Chapters:** 0:00 the finished machine · 0:03.6 what arrives · 0:13.5 machining the chamber · 0:35.1 machining the build
module and the other parts · 0:41.4 assembling the heated build module · 1:01.4 assembling the process module · 1:40.8
the rack and the gas module, then a closing orbit.

### The finished machine, and what arrives (0:00 to 0:13.5)

| Time | On screen | Drawing | BOM |
|---|---|---|---|
| 0:00 | The finished machine on a bench, a slow quarter turn. From left to right: the laser-and-controls rack, the process module inside its laser guard, the gas-and-vacuum module | | |
| 0:03.6 | Everything for one machine laid out on the floor in eight groups: machining stock (the gray blocks and bars), sheet, motion, vacuum and gas, laser and optics, electronics and heaters, seals and fasteners, frames | [`made-parts-stock.csv`](made-parts-stock.csv) | all |
| 0:07.5 | Close-ups of each group: stock 0:07.5 · sheet 0:08.5 · motion 0:09.3 · vacuum and gas 0:10.1 · laser and optics 0:10.9 · electronics, heaters and sensors 0:11.7 · seals and fasteners 0:12.5 · frames 0:13.3 | | stock: G1, B1, F4, F5 · motion: M1 to M5 · gas: G2 to G9 · optics: L1 to L7 · electronics: C1 to C6, H1, H2, E1 to E5 · seals and fasteners: G8, FX · frames: S9, F3 |

### Machining the chamber (0:13.5 to 0:35.1)

| Time | On screen | Drawing | BOM |
|---|---|---|---|
| 0:13.5 | Chamber frame blank: 12.5 × 9 × 5.5 in. 6061-T651, 27.4 kg, with a soda can for scale (the machining review says 13 × 9.5 × 5.5 in.: §2) | DLP-030 | G1 |
| 0:14.1 | Setup F-S0, waterjet: a start hole, then the 274 × 184 mm core cut out in one piece. At 0:15.0 the core lifts out as one slug (about 19 kg, kept as stock) | DLP-030 | G1, X1 |
| 0:15.7 | F-S1 on the Haas VF-4, bottom up, on riser blocks with edge clamps: face, lower half of the profile, door opening, rebate, floor-screw and dowel holes | DLP-030 | X1 |
| 0:17.5 | F-S2, top up, pulled down onto a 312 × 222 dummy-floor plate by the frame's own 18 floor screws: face, profile, opening, lid gland and insert holes | DLP-030 | X1 |
| 0:19.0 | F-S3 on the HRT210 rotary (4th axis): one clamping, all four walls (front, left, back, right in turn). Through 0:27.6 | DLP-030 | X1 |
| 0:27.6 | Frame done, 4.27 kg | DLP-030 | |
| 0:28.7 | Floor plate blank: 12.5 × 9 × 1 in. 6061-T651 | DLP-031 | G1 |
| 0:29.1 | P-S1, top up on parallels: face, the 4 mm pad, the outline, O-ring gland, Ø96 H7 port, slots | DLP-031 | X1 |
| 0:31.6 | P-S2, bottom up on the dummy-floor plate (two pins and an expanding clamp in the port): face to 20 mm, the rest of the profile with its U-notches, every under-floor hole | DLP-031 | X1 |
| 0:34.7 | Floor plate done, 3.01 kg | DLP-031 | |

### Machining the build module and the other parts (0:35.1 to 0:41.4)

| Time | On screen | Drawing | BOM |
|---|---|---|---|
| 0:35.1 | Stock for the M50 build module's body: 4 in. 316 bar, 1/2 in. 316 plate, 2-1/4 × 1/4 in. 316 tube (the machining review says 3/4 in. plate and 2-1/2 in. tube: §2) | DLP-042 | B1 |
| 0:35.4 | Lathe: the spigot (Ø95.8 OD, O-ring groove, Ø50.8 rough bore) | DLP-042 | B1 |
| 0:35.8 | Waterjet: the Ø100 flange with its screw tabs and dowel lugs | DLP-042 | B1 |
| 0:36.2 | Lathe: the tube bored to about Ø50.5 and turned to Ø56.8 | DLP-042 | B1 |
| 0:36.6 | Waterjet: the bottom collar ring, with six M4 holes for the gland plate | DLP-042 | B1 |
| 0:36.9 | Stacked on a mandrel, then TIG-welded and stress-relieved at 0:37.4, and the bore honed to Ø50.80 H7, Ra ≤ 0.4 µm at 0:38.1 | DLP-042 | X1 |
| 0:38.7 | Lathe: heater block 0:38.7 · build plate 0:39.0 · piston head 0:39.2 | DLP-098, DLP-047, DLP-062 | H1, B1 |
| 0:39.5 | Mill: the heater block's three cartridge bores, three thermocouple holes and bayonet socket · 0:39.8 the build plate's bayonet spigot and rim groove · 0:40.1 the piston head's seal groove, rod socket and lead pockets | DLP-098, DLP-047, DLP-062 | |
| 0:40.7 | Every other machined and sheet part as one batch: base plates, legs, lid, door, optics bridge and posts, Z and recoater parts, the window stack, dosing parts, reservoir, liners, plenums, guard | [`made-parts-stock.csv`](made-parts-stock.csv) | |

### Assembling the heated build module, M50 (0:41.4 to 1:01.4)

| Time | On screen | Drawing | BOM |
|---|---|---|---|
| 0:41.4 | Heater block (6061-T6) with its bayonet socket | DLP-098 | H1 |
| 0:42.3 | Three M3 helical inserts into the block's underside | — | FX |
| 0:42.7 | Three 50 W, 24 V cartridge heaters slide up into their bores | — | H1 |
| 0:43.5 | Three type K thermocouples (control, edge, limit) | — | H1 |
| 0:44.3 | Thermal break: three Macor standoffs of three rings each, with two polished 316 radiation shields between them | DLP-101 and DLP-102 (the M50's rings are drawn on B3's sheets), DLP-107 | H1 |
| 0:45.1 | Piston head, the cool side of the break | DLP-062 | B1 |
| 0:45.9 | A disc spring in each of the head's counterbores; at 0:46.3, M3 × 25 screws up through the head, the rings and the shields into the inserts | — | FX |
| 0:47.0 | Bore seal: aramid felt and a carbon-filled PTFE scraper, stretched into its groove | — | B2 |
| 0:47.6 | Hollow 316 piston rod, with the heater and thermocouple leads inside; two M4 set screws at 0:48.2 | DLP-049 (the M50's rod is drawn on B3's sheet) | B1 |
| 0:48.7 | PTFE rim wiper onto the plate | — | B2 |
| 0:49.1 | Build plate onto its bayonet, with graphite foil between, turned 60° to lock | DLP-047 | B1 |
| 0:50.8 | The welded and honed module body | DLP-042 | B1 |
| 0:52.0 | Gland plate with its two FKM rod glands and a face O-ring, held by six M4 × 16 screws from 0:52.6 | DLP-055 | B2, G8 |
| 0:53.5 | Handle under the gland plate, with a grip block for the robot | DLP-056 | B1 |
| 0:54.3 | FKM 2-238 O-ring into the spigot's groove | — | B2 |
| 0:55.0 | The heater stack goes down into the bore; the rod passes through the gland | | |
| 0:56.9 | Rod end: a 316L block welded to the rod, with seven weld-in feedthroughs | DLP-111 (the M50's is drawn on L75's sheet) | B1 |
| 0:57.7 | Striker disc (416), on three M3 flat-head screws | DLP-065 | B2 |
| 0:58.2 | Zero-point arms under the flange's two ears, each with a clamping pin (the arms are longer now: D8) | DLP-068 and DLP-069 (the M50's are drawn on L75's sheets) | B3 |
| 0:59.0 | The finished module turns, leaves and comes back | | |

### Assembling the process module (1:01.4 to 1:40.8)

| Time | On screen | Drawing | BOM |
|---|---|---|---|
| 1:01.4 | MIC-6 base plate on four leveling mounts | DLP-079 | F4, F3 |
| 1:02.2 | Four chamber legs (three 30 × 30, one 18 × 36 at the front right), two M6 each from below | DLP-087, DLP-088 | G1 |
| 1:03.4 | Floor plate, with its inserts and two dowels, onto the legs; one M6 up through each leg at 1:04.2 | DLP-031 | G1 |
| 1:04.8 | Floor O-ring: 3.53 mm FKM cord, spliced, pressed into the pad's gland | — | G8 |
| 1:05.4 | The chamber frame lowered onto the floor plate's pad and dowels. At 1:06.8 the chamber is 312 × 222 × 140 mm outside; at 1:07.7, 18 M4 screws go in from below | DLP-030 | G1 |
| 1:08.4 | Under the floor: the cross-flow outlet plenum, the overflow funnel and a KF-40 jar with its grip fin, and sensors (**since replaced by the overflow bin**) | DLP-093 · bin: DLP-001 to DLP-014 | G7, M4 |
| 1:09.4 | Two zero-point clamps under the floor, each on a plate and two posts, and the valve that releases them (they hang 44 mm lower now) | DLP-070, DLP-071, DLP-072, DLP-073 | B3, B4 |
| 1:10.3 | Lift-out 316L wall liners, LED bar, through-beam fibers; the inlet plenum and KF-25 ports | DLP-035 to DLP-039, DLP-092 | A1 |
| 1:11.2 | Recoater guide rail on the back wall | — | M1 |
| 1:12.4 | Recoater carriage, M12 ball screw through the side walls with its bearings, ball nut, servo | DLP-131 to DLP-135 | M1, M2 |
| 1:13.4 | Quick-swap blade holder and the HSS blade (two M3 × 8 at 1:14.0) | DLP-147 (the first build uses the brush holder, DLP-015) | M5 |
| 1:14.4 | Folded Z stage hung from the floor: actuator, 2:1 belt fold, servo, lift arm with the pot magnet; its flange's four M5 screws at 1:15.5 | DLP-136, DLP-137, DLP-138 | M3, M2 |
| 1:16.1 | The M50 module comes in under the chamber along its swap path, up into the Ø96 floor port, pins into the open clamps. At 1:19.3 the air goes off, the clamps lock, and the Z arm's magnet takes the striker | | B3 |
| 1:20.1 | Gas knife and dose chute; the lid's O-ring cord | DLP-115, DLP-142 | G8 |
| 1:20.9 | Lid (16 mm 6061) onto the O-ring; 20 M5 screws in a star pattern at 1:21.9 | DLP-032 | G1 |
| 1:22.8 | Field-stop aperture and window flange, six M4 screws | DLP-114, DLP-116 | L7 |
| 1:24.3 | O-ring, fused-silica laser window and retaining ring (Ø2 in. in the video; Ø100 × 8 mm now) | DLP-117 | L7 |
| 1:26.0 | Cover-slide drawer into the lid's front edge | DLP-034 | A2 |
| 1:26.7 | Dosing: metering base with its fluted roller and stepper, a dovetail dock on a load cell, an NFC reader | DLP-144, DLP-143 | M4, A1 |
| 1:28.3 | Powder reservoir M (97 cm³) slides in on the dovetail | DLP-162 to DLP-165 | R1 |
| 1:29.5 | Layer camera on its viewport, pressure transducer, relief valve | DLP-149, DLP-150 | M6, G7 |
| 1:30.3 | Hinge knuckles and latch keepers; at 1:30.9 the drop-down door, closed with two draw latches | DLP-033, DLP-089 to DLP-091 | G1 |
| 1:32.3 | Optics bridge posts (60 × 60 × 5 square tube) | DLP-085 | F5 |
| 1:33.6 | Optics bridge (25 mm 6061) | DLP-084 | F5 |
| 1:35.3 | Galvo scan head on the bridge | DLP-083 (riser plate) | L5 |
| 1:36.4 | f-theta lens (f = 160 mm) threads up into the galvo | DLP-086 (adapter ring) | L6 |
| 1:37.7 | Beam tube, safety shutter and beam dump, collimator, the process fiber | DLP-080 to DLP-082 | L3, L4, L1 |
| 1:38.6 | Class 1 laser guard: T-slot frame, aluminum panels, a sliding door with a laser-safe window, the guard lock | DLP-176 to DLP-182 | S9, S5, S2 |

### The rack and the gas module, then the finished machine (1:40.8 to 2:01.3)

| Time | On screen | Drawing | BOM |
|---|---|---|---|
| 1:40.8 | 12U 19 in. rack | — | S9 |
| 1:41.6 | UPS | — | D2 |
| 1:42.2 | 500 W fiber laser (IPG YLR-500-U3-SM-AC, 4U) | — | L1 |
| 1:42.8 | Scan and laser controller PC | — | C1, C2 |
| 1:43.4 | DIN-rail drawer: 24 V supply, safety relay, motion controller, Raspberry Pi 5 | — | C3 to C6, S1 |
| 1:44.0 | Vented side panels; operator panel with E-stop, key switch, emission lamp and reset | DLP-175 | S3, S4 |
| 1:44.7 | Gas-and-vacuum module: MIC-6 base on leveling mounts | DLP-078 | F4, F3 |
| 1:45.4 | Dry scroll pump, sealed blower, cyclone and HEPA housing, O2 and dew-point box, argon manifold and regulator | — | G2 to G6, G9 |
| 1:46.8 | KF-25 bellows for the gas loop and vacuum, vacuum valve, argon and O2 sample lines | — | G7 |
| 1:47.9 | A beat where the original shows the tray dock; this cut leaves the tray out, so nothing new comes in | — | D1 |
| 1:48.9 | One slow orbit round the finished machine on its bench, to the end | | |

## 5. What appears in videos 2 to 4

These videos are about the lab more than the machine. The printer appears as its three modules: the process module, the
laser-and-controls rack and the gas-and-vacuum module. The rest is lab equipment from byu-vcl's own models. The steps
below are in order, with no times, from each script's own outline (byu-vcl PR #488, `lpbf-videos/`). Use the latest
render of each (#18 to #21).

### Video 2: installing the printer in CB 154 (#18; #5, #9, #11 and #14 are earlier renders)

1. CB 154 from above: the atomizer (AMAZEMET rePowder) in its enclosure, and the empty bench opposite it.
2. The entrance door opens. The gas-and-vacuum module comes in on a lift table, through the strip-curtain doorway of the
   enclosure, and along the aisle to the bench.
3. The table rises to bench height and the module slides across. Its leveling mounts (F3) settle.
4. The process module comes in the same way, then the rack.
5. Connections, one at a time: the KF bellows, the argon line, the O2 sample line, and the process fiber from the rack.
6. The sliding guard door (DLP-182) and its rail go on across the process and gas modules.
7. Services come down the wall inside the enclosure: pump exhaust, argon, power.
8. Commissioning: a target plate goes in and the doors close. The chamber is pumped down and back-filled with argon, and
   the laser draws an 11 × 11 scan-field grid on the target.
9. Pull back: the printer, and the atomizer across the aisle.

### Video 3: two UR12e arms on MiR250s arrive (#19; #13 is the preview)

1. The room from above, then the entrance from inside.
2. Unit 1, then unit 2, drive in with their arms folded. Each unit is a MiR250 mobile base with a cabinet and three base
   cameras (a mast camera and two end cameras), a UR12e arm with a gripper and a wrist camera, and a Class D
   extinguisher on the cabinet's back.
3. A slow half orbit round unit 1: the extinguisher, the cameras. The arm unfolds and works its gripper.
4. Unit 1 looks into the enclosure through the strip curtain. Unit 2 drives round to the printer's front and reads the two
   AprilTag plates on its guard with the wrist camera (DLP-174).
5. Both park on their chargers.

### Video 4a: the powder made (#20; #16 is the preview, #3, #6, #10 and #12 are earlier joined versions)

1. The room, then the enclosure. Arm 1 drives in to the charge station.
2. The charge: four 5N aluminum cups go one by one from their rack to the multi-doser. Each is dosed with Si by weight,
   then topped up with AlSi10Mg, plugged, pressed under vacuum in the vacuum press, weighed again and set in the carrier on
   the arm's cabinet.
3. The furnace: the arm unlatches the rePowder's lid and lifts it by its knob. It pulls the safety pin, raises the
   sealing-rod lever, and lowers the four cups into the crucible with a tong. Then everything is put back and latched.
4. A cutaway: argon, induction heating, the melt, the pour onto the vibrating plate, the powder collecting in the
   container.
5. The container: its valve is shut, and a lift (invented for the video) takes it off. The arm sets a clean one on and
   carries the full one to the printer's bench.

### Video 4b: the print and the turnaround (#21)

1. Arm 1 leaves. Arm 2 comes in to the printer.
2. Arm 2 slides the guard door (DLP-182) open and takes the powder reservoir (DLP-162 to DLP-165) out on its dovetail.
3. The reservoir goes into a fill dock on the bench (an assumption: nothing like it is designed yet, BOM P2). The
   container empties into it, and the reservoir goes back in.
4. The guard door shuts and the chamber is purged with argon.
5. The print: dose, spread, laser, piston down. Two layers at their own pace, then the build runs fast.
6. Cool-down. The guard door opens, and the arm pulls the chamber door (DLP-033) down.
7. The piston lifts the plate. The arm's plate fingers turn the build plate (DLP-047) off its bayonet and set it on the
   rack on the MiR.
8. A brush sweeps the loose powder into the overflow trough. The brush is a build-plate blank with a bristle pad,
   byu-vcl's own design; DAL's design now has its own brush holder, DLP-015, and an overflow bin, DLP-001.
9. A fresh plate goes in and is locked.
10. The cover-slide drawer (DLP-034) goes out and back, and the chamber door shuts. The overflow jar is swapped for a clean
    one; the current design has the overflow bin here.
11. The guard door shuts and the arm leaves.

## 6. Why the videos have no text

The rule came from Sterling's request in
[byu-vcl issue #444](https://github.com/vertical-cloud-lab/byu-vcl/issues/444): "Don't include *any* text, let the
animated visualizations speak for themselves, and I'll add my own narration." The videos are meant to be narrated by
him, so they carry no titles, captions, labels, logos, watermarks, on-screen UI or numbers. The issue gives no other
reason. My reading is that on-screen text would compete with the voice-over, and would go stale each time the design
changed.

After seeing video 1, Sterling agreed it was missing labels: "what categories of parts are being shown at the beginning
as it pans around, heater module, and other key clips throughout". So a **labeled cut** was made: #4 (stage 1) and #8
(Unreal). The labels are a separate layer composited over the same frames, so the text-free cut stays as it is for
narration. For detail beyond those 51 labels, use the captioned build video (§3) or the step list in §4.

None of videos 2 to 4 has a labeled cut. One can be made the same way: ask on byu-vcl issue #444.

## 7. How the timeline in §4 was made

Video 1 is DAL's build renderer (`cad/render_build.py` at `7a92220`) driven by byu-vcl's
[`video1_build.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7266e47f86599f465cf1ac2e6fe4cb2af2b462e6/lpbf-videos/video1_build.py)
(PR #448, `7266e47`). That script switches every caption off and re-paces the animation for 30 frames/s.
[`video1_timeline.py`](video1_timeline.py) runs the script in its own `--count` mode, which steps through every shot
without drawing or cutting anything, and logs each caption with the frame it starts on.

The counts match the video's frame for frame. Each chapter's frame count (120, 308, 661, 202, 611, 1,165 and 645) equals
the one recorded for the rendered video (byu-vcl's stage-2 scene records on
[Hugging Face](https://huggingface.co/datasets/byu-vcl/lpbf-videos-stage2)). With the 0.4 s cross-fades they sum to the
video's 3,640 frames. The steps also line up with the labeled cut's labels, which were timed from the same captions.

Each chapter takes 2 to 8 minutes on a 4-core runner. The script's docstring gives the command.
