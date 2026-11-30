# Building the desktop LPBF from stock and bought parts: the animated sequence

Written 2026-11-19 for [PR #266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266) (issue #260), in answer to
"Show an animated visualization of the full build and assembly process, starting from the raw ordered parts (and include
things like custom machining, screwing things together, etc.)".

[`cad/render_build.py`](cad/render_build.py) renders it headless from the low-profile model ([`cad/lpbf_low.py`](cad/lpbf_low.py),
with the M50 module and reservoir M) into [`cad/img/sequence/`](cad/img/sequence/):

- one GIF per chapter (the long ones split into parts of ≤ 200 frames, 720 px wide, ~9 frames/s);
- [`build.mp4`](cad/img/sequence/build.mp4): the whole run in one video (880 × 540, 3 min 24 s since 2026-11-25). Download it to play it: GitHub
  plays videos inline only when they are uploaded as comment attachments. **This version (a979f31) is on the lab's YouTube
  channel, with 11 chapters: [youtu.be/54KqThbeVOg](https://youtu.be/54KqThbeVOg)** (version 3, uploaded 2026-11-25, public,
  subscribers not notified). **The current file (b621d4f: version 3 with the MakeHuman person in the kit and tray chapters,
  every other frame the same) is [youtu.be/lZLwp2oRw0w](https://youtu.be/lZLwp2oRw0w)** (version 3.1, uploaded 2026-11-27,
  unlisted because the change is small, subscribers not notified). Earlier versions: 2f9ae4a at [youtu.be/13vLrdFv0to](https://youtu.be/13vLrdFv0to) (version 2,
  2026-11-22), and 59df6d6, re-rendered with the real fasteners, at [youtu.be/ZGwjNoBWEmw](https://youtu.be/ZGwjNoBWEmw)
  (2026-11-19);
- [`build-sheet.png`](cad/img/sequence/build-sheet.png): three key frames from each chapter.
- **Version 4 (2026-11-30, 4K, for a talk) is at [youtu.be/X_4BOucR8GU](https://youtu.be/X_4BOucR8GU),** with a 1080p copy
  in [`build-v4-1080p.mp4`](cad/img/sequence/build-v4-1080p.mp4) (19.3 MB) as an offline backup: see the next section. The
  committed `build.mp4` and the GIFs are still version 3.1 (880 × 540).

**Version 4, 2026-11-30: 4K, steady machining, faster early cuts, a natural person:
[youtu.be/X_4BOucR8GU](https://youtu.be/X_4BOucR8GU)** (public, subscribers not notified; version 3 left as it is). Re-rendered for a talk from version 3's build story on the current model, in answer to "higher resolution,
a less weird looking human, no rotation jitter in the machining steps, and speed up some of the early machining steps"
([request](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7279628182),
[reply](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7279641493)). The file is
3840 × 2160 at 18 frames/s: 2 min 54 s, 3,132 frames, 122.7 MB (H.264, CRF 14). The 4K file isn't committed, since GitHub refuses
files over 100 MB; a 1080p copy is ([`build-v4-1080p.mp4`](cad/img/sequence/build-v4-1080p.mp4), 19.3 MB, CRF 20). Contact sheet, one frame every 5 s: [`build-v4-sheet.jpg`](cad/img/sequence/build-v4-sheet.jpg).

- **What the jitter was.** All 1,840 frames of version 3 were pulled from the committed file at a979f31.
  - In the machining chapter, every operation started its own 10–14° camera swing and snapped back for the next one.
  - On the 4th axis, the camera cut between a far "index" view and a closer "cut" view, and was re-aimed at the part's
    bounding box after every cut.
  - Lathe parts spun 47° a frame, which at 9 frames/s reads as a wobble, and the cutter jumped to a new pseudo-random
    spot every frame.
  - The process and tray chapters had the same snap-back where two steps share a view, and the module's and the tray's
    closing turns ran at 10–11° a frame.
- **What changed in the renderer** (`render_build.py`, `render_machining.py`, `render_scale.py`, `render_low.py`; 7a92220
  and the commit that adds this section):
  - **Size:** `--res=3840x2160`; edge lines and 3-D labels scale with the frame height. `--stream=DIR` pipes frames
    straight into ffmpeg, one file per chapter, so a 4K chapter never sits in memory, and logs every caption with its
    first frame; the YouTube chapters are read off that log. `--concat-only` joins the chapters without re-encoding.
  - **Captions:** drawn by PIL (Liberation Sans) on soft white panels and wrapped to the frame. Version 3's VTK text ran
    off the right edge.
  - **Machining camera:** one camera per setup, set from the part as it first sits in its fixture, with a short beat on
    each new setup. The part moves only when the 4th axis indexes. Lathe parts don't spin, and the cutter follows a
    serpentine.
  - **Machining pace** (`render_machining.OP_FRAMES`): table and floor-plate operations take 4 frames (version 3: 12),
    4th-axis cuts 5 (10) and the waterjet core 8 (12). The slug lifting out, the first 4th-axis cut and every index move
    keep their pace. The module body's lathe and waterjet steps and the heater block, plate and piston head run about 2×
    faster.
  - **Smooth moves:** in stream mode ordinary shots are written twice, which keeps version 3's 9 frames/s pacing. The
    camera moves in the kit chapter, the 4th axis's index turns, the slug, the module's half turn and the tray's full
    turn are rendered at the full 18 frames/s. The two closing turns are slower (3.5 s and 8 s). Consecutive steps from
    one view continue one orbit (`orbit_cam`).
  - **The person:** MakeHuman's figure (since v3.1), posed with `pose="relaxed"`: arms closer in, palms turned in toward
    the thighs (a new `twist` about the forearm), fingers loosely curled, and toned-down eyes (`SOFT_FACE`). At 4K the rest
    pose's forward-facing palms and splayed fingers read as clawed hands, and the flat eye whites stared. In the tray
    chapter he stands 100 mm further out and 170 mm further forward, clear of the 864 mm dimension line, and the closing
    turn is aimed lower so he stays in frame, feet included.
- **Model changes since version 3 that show:** the process fiber leaves the laser's rear panel, the 12U rack frame is
  580 mm tall, the seventh inlet-plenum screw sits 8 mm along the flange, and the blade holder is 6 mm to the right.
- **How it was rendered:** four processes side by side on the runner's 4 cores (process; machining; kit and module;
  tray), 62 min wall-clock. Machining took 62 min, process 35, kit and module 24 + 14, and tray 19; the tray was then
  rendered twice more (17 and 11 min) to reframe its closing turn. Each renderer peaked at 3.1 GB and each 4K encoder at
  1.3 GB, so four at once came within 1 GB of the runner's 16 GB. The chamber's cuts again reproduce the frame and the
  floor plate to 0.000 % in volume.
- **Checked:**
  - the contact sheet;
  - one frame a second of the machining chapter: the camera holds within every setup, and the part turns only at the
    four index moves;
  - one frame every 1.5–2 s of the other chapters, the 4K captions at full size, and the closing frame.
- **Lengths:** kit 20.2 s, machining 45.6 s (version 3: 82 s), module 29.0 s, process 58.6 s, tray 20.7 s.
- **YouTube chapters:** two of version 3's eleven came out under YouTube's 10 s minimum (the frame's flat setups, 8 s; the
  floor plate, 9 s), so version 4 has nine. The flat setups share a chapter with the 4th axis, and the floor plate with
  the module body. The caption log they were read from is
  [`build-v4-captions.json`](cad/img/sequence/build-v4-captions.json).

**Re-rendered 2026-11-25 (round 6) on the merged model (a979f31),** before the upload of version 3:

- **Model changes that now show** (rounds 5 and 6; [`followup-checks.md`](followup-checks.md) §0 and §0a):
  - two SCHUNK NSE-HT mini zero-point clamps under the floor, on plates and posts, with their release valve and air line, and
    the module's arms and clamping pins; the captive M6 are gone, and a caption says the clamps' springs lock the pins when
    the air goes off;
  - the overflow jar at the slot's front end with its grip fin, the folded Z stage, the narrow front-right leg, the
    re-routed outlet hose;
  - the rod end as a 316L block with seven weld-in feedthroughs, and the gland plate's screws behind it;
  - the machining chapter's fixturing as the CAM programs were checked with ([`machining.md`](machining.md)): edge clamps,
    the 312 × 222 dummy-floor plate, the expanding clamp in the floor plate's port, the HRT210 on its riser. The chapter's cut
    check still reproduces the frame and the floor plate to 0.000 %;
  - the door hinge and latch brackets, the liners' hanger tabs, the catalogue window and cover slide, the field-stop insert,
    the refined pump, HEPA housing, transmitter and rack fronts, the VCL logo on the door and the Y on the drawer, and the
    new person.
- **Captions fixed:** the connector and thermal-cutoff steps (assembly worker), the bridge's first mode (128 Hz with the
  vendors' optics masses, was 133), and the legs (three 30 × 30 and the 18 × 36 front-right one).
- **How it was rendered:** each chapter in its own process, in parallel, with `Stage.caption` wrapped to log every caption
  change and its frame. The MP4 and the contact sheet were then built from the frame cache exactly as `main()` does, and the
  YouTube chapters were read off that log. The video is 1,840 frames (3:24 at 9 frames/s).
- **Checked by eye:** the contact sheet, and frames at the zero-point clamp step, the end of the module chapter and the finale.

**Re-rendered 2026-11-22 on the model as of c2df027,** before the YouTube upload of this version:

- **Captions.**
  - The video said "10U rack" twice and that the laser was "drawn 3U". The model had an 11U rack, and the laser is drawn as
    IPG's 4U chassis.
  - The rack caption now reads the height off the model, so it can't go stale again.
  - The laser caption reads "as quoted: 4U, air-cooled".
  - The handle caption now mentions the robot's grip block.
- **Model changes from this round that now show:**
  - the 12U rack with its 4U DIN drawer;
  - the I-section grip block on the build module's handle ([`robot-ops.md`](robot-ops.md)).
- **How the new render was checked:**
  - **Captions alone (dcf1e94):** a re-render with only the caption fixes matched the 2026-11-20 render to within
    encoding noise (median PSNR 42.3 dB against the lossless frames for both files). The only other change was
    anti-aliasing on the T-slot edges in the first machining frame.
  - **This render:** it differs from that one only where the kit layout, the handle and the rack changed, and twelve key
    frames were checked by eye.
  - **Unchanged files kept:** `2-machining-a.gif`, `2-machining-b.gif`, `2-machining-c.gif` and `3-module-a.gif` are
    as committed before, because their content didn't change.
- **Contact sheet:** its machining row came from an earlier render than the video. It now matches the video.

Nothing here has been built. The sequence is one reasonable way to make and assemble the machine, not a process plan.

**The person, redrawn again 2026-11-25.** The 2026-11-23 figure was lofted from ellipses and tubes, and it still looked wrong ("the human still looks weird"): an egg-shaped head under a cap of hair, mitten hands, ball shoulders, stilt legs. The figure is now built from [MakeHuman](https://github.com/makehumancommunity/makehuman)'s CC0 assets: its anatomical base mesh, shaped into a 25-year-old man by MakeHuman's own targets and scaled to 1.75 m barefoot, in its long-sleeved T-shirt, jeans and trainers, with its hair, eyes and eyebrows, all fitted to the body the way MakeHuman fits them, and posed with MakeHuman's skeleton and skin weights: arms hanging, elbows and fingers slightly bent, ankles 260 mm apart. It is drawn in flat colours, like the machine. [`cad/human/build_person.py`](cad/human/build_person.py) builds [`cad/human/person.npz`](cad/human/person.npz) (0.30 MB) and uses no MakeHuman code; `person()` in [`cad/render_scale.py`](cad/render_scale.py) poses it, and also takes `pose="reach"`, a trunk bend, a head bow, each arm on its own and shirt colours, for the robot-built video (before and after: [`person-before-after.png`](cad/img/sequence/person-before-after.png); poses: [`person-poses.png`](cad/img/sequence/person-poses.png)). Only the kit and tray chapters show it. A full re-render (14 min on 4 cores) changed only `1-kit.gif`, `5-tray.gif`, `build.mp4` (still 3:24, 1,840 frames) and the kit and tray rows of the contact sheet. The other chapters' GIFs differed only by palette and anti-aliasing noise (`2-machining-a.gif`, `4-process-a.gif` to `4-process-c.gif`), so they are kept as committed. The shirt is slate rather than bright blue because each GIF has one 160-colour palette, mostly greys, and a bright blue shirt broke up into blotches in it. The three YouTube videos still show the earlier figures.

## Update 2026-11-20 (evening): after a BYU machinist watched it

He made three points about the first version: the chamber block was the part he worried about most, the machining looked
like 5-axis work, and the assembly ignored space and collisions. The scale wasn't clear either. What changed in the video:

- **Scale in every chapter** ([`cad/render_scale.py`](cad/render_scale.py)). There is a 12 oz soda can (Ø66 × 122 mm) beside
  the stock, on the machine table and on the base plate, and a 300 mm steel rule beside the stock. Dimension lines in mm and
  inches go on the chamber blank, the finished frame and floor plate, the build module, the assembled chamber and the tray. A
  1.75 m person stands on the room floor beside the VLM tray, 857 mm below the tray's top, so the tray is at hip height.
- **The chamber is machined the way the shop would** ([`cad/render_machining.py`](cad/render_machining.py),
  [`cad/render_vmc.py`](cad/render_vmc.py)).
  - **Construction:** it is the through-frame plus bolted floor plate from
    [`chamber-construction.md`](chamber-construction.md), not the block.
  - **Setups:** they follow the chamber study's plan ([`setup_plan.json`](analysis/out/machining/setup_plan.json)).
    - **F-S0:** the core is waterjetted out of the 15 × 9.5 × 5.5 in. blank and lifts out as one slug.
    - **F-S1:** on the VF-4, bottom up, on riser blocks with toe clamps on the blank's end tabs.
    - **F-S2:** top up, held down on a "dummy floor" plate by the frame's own floor screws.
    - **F-S3:** all four walls in one clamping on an HRT210 rotary on a 63.5 mm riser, indexed 90° per wall.
    - **Floor plate:** setups P-S1 and P-S2.
  - **The spindle is always vertical.** Between operations the part is clamped, flipped or indexed. The first version moved
    the cutter round a fixed part, which read as 5-axis machining.
  - **The VF-4 table and its T-slots and the HRT210** are drawn to Haas's published dimensions.
  - **The cuts are the model's own:** `lpbf_low.CHAMBER_OPS` keeps each operation's removed solid, and `joints.CUTS` the
    holes. The last state matches the model's frame and floor plate to 0.000 % by volume.
- **The chamber goes together as built now:** the floor plate onto the legs, the O-ring cord into the floor plate's
  pad, the frame lowered over the pad onto two dowels, then 18 M4 screws from below.
- **Collisions during assembly** are checked in [`assembly.md`](assembly.md), not in this video. There, two UR12e arms
  assemble the machine, and every part is swept along its insertion path against what is already built. That study's order
  differs from the video's in places, and its renders are in [`analysis/out/assembly/`](analysis/out/assembly/). The
  video's flights are still straight lines from each part's explode offset, so read it as an overview, not an assembly
  plan.

![Key frames from each chapter](cad/img/sequence/build-sheet.png)

| Chapter | GIF | What it shows |
|---|---|---|
| 1. What arrives | [`1-kit.gif`](cad/img/sequence/1-kit.gif) | Every part laid out by kind, then a closer look at each kind: stock for the 37 machined parts (6061-T6 and MIC-6 plate and bar, 316 bar, tube and plate, Macor rod, 416 rod; three of them are tube cut to length), sheet for the 13 cut, bent and welded parts, and the 90 bought parts (motion, vacuum and gas, laser and optics, electronics and sensors, seals and fasteners, frames). Hoses, lines and the fiber are shown as coils |
| 2. Machining | [`2-machining-a.gif`](cad/img/sequence/2-machining-a.gif), [`-b`](cad/img/sequence/2-machining-b.gif), [`-c`](cad/img/sequence/2-machining-c.gif), [`-d`](cad/img/sequence/2-machining-d.gif) | The chamber's through-frame from a 15 × 9.5 × 5.5 in. 6061-T651 blank: the core waterjetted out as one slug, bottom-up and top-up setups on the VF-4, then the four walls on an HRT210 4th axis (door opening; Ø18 bores and through-beams; inlet slot, argon port, plenum and rail holes; KF-25 bore, vacuum and bearing-cap inserts, O₂ port). The floor plate from 1 in. plate in two setups. The M50 module body: spigot turned from 4 in. 316 bar, flange and bottom collar waterjet-cut from 1/2 in. 316 plate, cylinder bored from 2-1/4 × 1/4 in. 316 tube, stacked, TIG-welded and honed to Ø50.80 H7. Heater block, build plate and piston head turned from 2-1/4 in. 6061 bar, then drilled and milled. Then every other machined and sheet part as one batch |
| 3. Build module | [`3-module-a.gif`](cad/img/sequence/3-module-a.gif), [`-b`](cad/img/sequence/3-module-b.gif) | Heater block; 3 cartridge heaters and 3 thermocouples slide in from below (no thermal cutoff since 2026-11-23); three M3 helical inserts in the block; Macor standoff rings with the radiation shields between them; piston head; disc springs; M3 × 25 screws up through the head's slotted counterbores into the block; bore seal stretched into its groove; hollow rod and its two set screws; PTFE rim wiper; the plate dropped onto its bayonet and turned 60° to lock; the welded body; the gland plate and its face O-ring bolted to the welded collar (6 × M4) and the handle under it, with its grip block for the robot; the spigot O-ring; the whole stack lowered into the bore from the top, with the rod passing down through the gland; the rod end (a 316L block with seven weld-in feedthroughs), the striker on three flat-head screws, and the zero-point arms with their clamping pins under the flange's ears (round 6) |
| 4. Process module | [`4-process-a.gif`](cad/img/sequence/4-process-a.gif), [`-b`](cad/img/sequence/4-process-b.gif), [`-c`](cad/img/sequence/4-process-c.gif) | Base plate on four 5537T983 levelling mounts (their M8 stems thread into it); legs (2 × M6 each from below); the floor plate with its inserts and dowels, one M6 up each leg's bore, its O-ring cord, the frame over its pad onto the dowels, 18 M4 floor screws from below; under-floor plenum, funnel and the overflow jar at the slot's front end with its grip fin, and dowel pins; the two zero-point clamps on their plates and posts, with the release valve and air line (round 6); liners, LED bar, inlet plenum and ports; recoater rail on 5 × M4 × 16 at McMaster 6709K33's 60 mm pitch, carriage, ball screw, bearings and servo, blade holder and blade (2 × M3 × 8); the Z stage under the floor (4 counterbored M5 × 12); the M50 module brought in along its swap path and up into the floor port, its pins into the open zero-point clamps, which lock when the air goes off (round 6; the captive screws are gone), then the Z arm rises so its magnet takes the striker; gas knife, dose chute, lid O-ring; the lid and its 20 M5 screws in a star pattern; window flange (6 × M4 into M4 × 4 inserts), O-ring, window and ring (6 × M3); cover-slide drawer; dosing base (4 × M4 through its tabs), the reservoir sliding in on its dovetail; camera and gauges; hinge knuckles; the door brought in open and swung shut (hinge and latch screws not drawn yet); optics posts (2 × M6 each from below) and bridge (2 × M6 × 35 into each post); galvo; the f-theta lens threaded up into it; beam tube, shutter, collimator and fiber; the laser guard |
| 5. Tray | [`5-tray.gif`](cad/img/sequence/5-tray.gif) | The process module on the VLM tray; the 12U rack and its four units, each slid in (their cage-nut screws are not drawn yet); panels and operator panel; the gas module's base on its levelling mounts, pump, blower, filter housing, O₂ box and argon manifold; hoses and lines; the tray dock and umbilicals; a closing orbit |

## What comes from the model, and what is drawn for the animation

- **From the model:** every part's geometry and position, the order of the 13 assembly steps, and the motion paths the
  sequence reuses: the module's swap path, the door hinge, the reservoir dovetail and the Z arm's release.
- **The chamber's operations are exact.** The script cuts the frame and the floor plate one operation at a time from the
  solids `lpbf_low.py` records for each operation (`CHAMBER_OPS`) and the joint table's holes, and checks that the result
  matches the model's parts: the volumes agree to 0.000 %.
- **Stock sizes are named where the BOM names them:** 4 in. 316 bar (McMaster 9260K5) for the spigot, 2-1/4 × 1/4 in. 316
  tube (11119N55) for the cylinder, 5/8 in. 316 tube (11119N35) for the rod, Macor rod (8489K75), 1 in. 416 rod (89095K23) for
  the striker. The chamber frame's blank is 15 × 9.5 × 5.5 in. plate and the floor plate's 15 × 9.5 × 1 in. Every other blank is the part's bounding box plus a 3 mm allowance,
  rounded up to a standard plate thickness or bar diameter. That is a stock *size*, not a cut list or a quote.
- **Screws (updated 2026-11-19, [`fasteners.md`](fasteners.md)).** Every screw the animation drives is now a real McMaster part
  at the position the model's joint table ([`cad/joints.py`](cad/joints.py)) gives it, with its holes cut into the parts. The
  levelling-mount, door-hinge, rack-unit and gas-module screws were only illustrative and are gone until those hole patterns
  are drawn.
- **The two assembly choices this note flagged are settled** ([`fasteners.md`](fasteners.md)): the module's bottom flange is
  now a gland plate bolted to a collar welded round the tube end, and the Macor standoffs are clamped rings on a screw from the
  piston head into a helical insert in the heater block; nothing threads into Macor.
- **The rack laser** is the quoted IPG YLR-500-U3-SM-AC's 4U chassis, drawn to its published dimensions
  ([`real-parts.md`](real-parts.md)).
- **Not shown:** wiring and connectors, tube fittings other than the KF hoses, the electronics inside the rack units,
  adhesives and potting, the guard's own fasteners, deburring, cleaning and passivation, leak checks and inspection.

## Re-run

```bash
xvfb-run -a -s "-screen 0 1920x1080x24" python desktop-lpbf/cad/render_build.py            # all chapters + MP4 (~19 min on a 4-core runner)
xvfb-run -a -s "-screen 0 1920x1080x24" python desktop-lpbf/cad/render_build.py module --quick   # one chapter, few frames
```

Requirements as in [`analysis/requirements.txt`](analysis/requirements.txt), plus `ffmpeg` for the MP4.
