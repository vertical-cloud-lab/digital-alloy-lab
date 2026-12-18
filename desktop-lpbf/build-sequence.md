# Building the desktop LPBF from stock and bought parts: the animated sequence

Written 2026-11-19 for [PR #266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266) (issue #260), in answer to
"Show an animated visualization of the full build and assembly process, starting from the raw ordered parts (and include
things like custom machining, screwing things together, etc.)".

[`cad/render_build.py`](cad/render_build.py) renders it headless from the low-profile model ([`cad/lpbf_low.py`](cad/lpbf_low.py),
with the M50 module and reservoir M) into [`cad/img/sequence/`](cad/img/sequence/):

- one GIF per chapter (the long ones split into parts of ≤ 200 frames, 720 px wide, 9 frames/s; since version 5 cut
  from the 4K chapter files with ffmpeg's palettegen and paletteuse);
- [`build.mp4`](cad/img/sequence/build.mp4): **version 5.1** (2026-12-06: version 5 with chapter 1's labels and stock caption
  fixed; the next two sections), the whole run in one video at 1920 × 1080 (4 min 10 s, 27.1 MB), a copy of the 4K render. Download it to play it: GitHub plays videos inline only
  when they are uploaded as comment attachments. **The 4K render is on the lab's YouTube channel at
  [youtu.be/O9lfApf5Cu4](https://youtu.be/O9lfApf5Cu4)** (version 5, uploaded 2026-12-06, public, subscribers not
  notified, 11 chapters); version 5.1 is at [youtu.be/S6jE4YJtS8E](https://youtu.be/S6jE4YJtS8E) (the same day, unlisted: a fix to
  chapter 1). Earlier versions, with their privacy as read on 2026-12-06:
  version 4 (2026-11-30, 4K, for a talk, public) at [youtu.be/X_4BOucR8GU](https://youtu.be/X_4BOucR8GU), with a 1080p copy in
  [`build-v4-1080p.mp4`](cad/img/sequence/build-v4-1080p.mp4) (19.3 MB) as an offline backup; version 3.1 (b621d4f: version
  3 with the MakeHuman person in the kit and tray chapters, 880 × 540) at [youtu.be/lZLwp2oRw0w](https://youtu.be/lZLwp2oRw0w)
  (2026-11-27, unlisted); version 3 (a979f31, 11 chapters) at [youtu.be/54KqThbeVOg](https://youtu.be/54KqThbeVOg)
  (2026-11-25, public); 2f9ae4a at [youtu.be/13vLrdFv0to](https://youtu.be/13vLrdFv0to) (version 2, 2026-11-22, public), and
  59df6d6, re-rendered with the real fasteners, at [youtu.be/ZGwjNoBWEmw](https://youtu.be/ZGwjNoBWEmw) (version 1, 2026-11-19, public);
- [`build-sheet.png`](cad/img/sequence/build-sheet.png): three key frames from each chapter (version 5.1).

**Version 5.1, 2026-12-06: chapter 1's labels and stock caption fixed: [youtu.be/S6jE4YJtS8E](https://youtu.be/S6jE4YJtS8E)**
(unlisted, as a partial change, subscribers not notified; version 5 stays public). In version 5's overview of what arrives, "Frames" sat on "Seals
and fasteners", "Laser and optics" ran into the electronics label, and the rack units at the front of the electronics zone
hid part of both. [`render_build.py`](cad/render_build.py) now places each zone's label from a table (`KIT_LABEL_AT`):

- the vacuum and gas label goes behind its zone;
- "Laser and optics" takes two lines that end before the rack, and the electronics label sits a line lower, below it;
- the stock label starts past the steel rule's "0 10 cm", and the motion, frame and seal labels stand clear of their parts;
- the rows of zones are 760 mm apart (260 before), and the frames come before the seals.

The stock caption now lists every stock material: 6061-T6 and MIC-6 plate and bar; 316L bar, tube and plate; 17-4 PH, 303
and 416 bar; Macor and acetal rod. Only the kit chapter was rendered again (6.6 min at 4K); the other chapter files are
version 5's, joined with `--concat-only` and made into the committed files with `--post`. The chapter times are
unchanged. The labels were placed from 1080p stills of the overview before the 4K render. The committed `build.mp4` (27.1 MB,
CRF 21), `1-kit.gif`, `build-sheet.png`, `build-v5-sheet.jpg` and `build-v5-captions.json` are now 5.1's; the other 13 GIFs
came out byte for byte the same.

**Version 5, 2026-12-06: the monitoring hardware, the overflow bin, the door balance, and two new chapters (between
alloys; the powder step, proposed): [youtu.be/O9lfApf5Cu4](https://youtu.be/O9lfApf5Cu4)** (public, subscribers not
notified; versions 1 to 4 left as they are). Rendered at 4K from the same build story as version 4, on the model as of e4f2088
(the bin's 2.6 mm groove) built with the monitoring hardware, in answer to
[the request for a version 5](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7453471265)
([reply](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7453477419)). The 4K file
is 3840 × 2160 at 18 frames/s: 4 min 10 s, 4,508 frames, 177.8 MB (H.264, CRF 14). It isn't committed, since GitHub
refuses files over 100 MB; the committed [`build.mp4`](cad/img/sequence/build.mp4) was its 1920 × 1080 copy (27.2 MB, CRF
21) until version 5.1, and the chapter GIFs are cut from the 4K chapter files. Contact sheet, one frame every 5 s:
[`build-v5-sheet.jpg`](cad/img/sequence/build-v5-sheet.jpg); caption log:
[`build-v5-captions.json`](cad/img/sequence/build-v5-captions.json). Like every version, it is a design study: nothing in
it has been built.

- **What it shows that version 4 didn't:**
  - **The monitoring hardware** (`lpbf_low.build(monitoring=True)`, [`monitoring/mechanics.md`](monitoring/mechanics.md)).
    The frame is machined with its two ports: at A90 the left wall's Ø31 viewport bore and window seat, then its four
    clamp-ring holes and the SAE-4 purge port; at A180 the back wall's obround light window and seat, then five M4 holes.
    The cuts come from the same solids `monitoring_parts.py` cuts into the model
    ([`analysis/monitoring/fab/frame_features.py`](analysis/monitoring/fab/frame_features.py)), and the chapter's check
    still reproduces the frame and the floor plate to 0.000 % in volume. The process chapter then fits the left wall's
    cover slide, clip and purge channel on the liner, its viewport window and clamp ring, the purge tube with its fitting,
    stop bracket, lever and needle valve, the back wall's window and 850 nm LED, the lid camera in its boss (its Raspberry
    Pi goes on with PB2, once the bridge is there), the coaxial cage on the bridge, the side high-speed camera on its
    bracket and G-10 break, the guard's light traps, filter, fans and hood, and the guard's cable bulkhead. The module
    chapter adds the AE path (waveguide, cartridge, spring, PICO sensor, feedthrough) and the tray chapter the digitizer
    and sync box in the 4U drawer, drawn see-through while they go in. These captions start "Monitoring", except the left
    wall's viewport and purge tube, which follow its cover slide.
  - **The overflow bin** ([`powder-recovery.md`](powder-recovery.md) section 8) in place of version 4's funnel, KF-40
    port, jar and toggle clamp: the four cam brackets and their 8 screws into the floor's inserts, the front support and
    the bin-present sensor on the front-right leg, the two cam shafts sliding in with their lobes and cranks turned out,
    the bin sliding in over them, and the cranks' half turn that lifts it 3 mm onto its O-ring. The floor plate's
    machining names the bracket inserts' holes. No caption in chapters 1 to 6 names the old funnel, KF-40 port, jar or
    toggle clamp.
  - **The door balance** ([`decisions.md`](decisions.md) item 11): the springs under their covers, the right housing with
    the friction facings and the door drive's bracket and spring seat go on before the door, and the door's caption says
    what holds it.
  - **Chapter 6, between alloys** (operation U4, [`robot-ops.md`](robot-ops.md), [`operations.md`](operations.md)
    M3.6–M3.8), with the lid, optics, bridge posts and guard left out of the view: the door opened part way and left
    there, the blade cartridge out and the alloy's brush cartridge in along the cartridge job's path, one stroke with the
    door shut sweeping a drawn layer of powder into the slot, each crank turned a half turn (the right one first; the
    robot's steps in U4, the robot not drawn) and the bin sliding out over the shafts, the purge lever turned (its knob 29
    mm to the right) drawing the tube 10 mm out of the liner, and the left liner leaving along the liner job's path. The
    brush cartridge's parts come from a second `build(brush=True)`.
  - **Chapter 7, the powder step** ([`modules.md`](modules.md) section 3.1, [`decisions.md`](decisions.md) item 17, still
    open, so the title says "proposed"): a glovebox with its airlock, drawn with boxes and cylinders, and the step list in
    order: the atomizer's capped tri-clamp pot through the airlock and emptied onto the pan, sieving, the oversize and
    fines jars, the reservoir (the model's reservoir M) filled through a funnel on the balance, the tag written, the
    transfer can out through the airlock, and the way back: the capped bin in and emptied through the same stack. The
    MakeHuman person stands beside the box for scale, as in the kit chapter; no one is drawn reaching into the gloves.
  - **No part appears only in the closing show.** The finale now lists any part that was never brought in; on version 4's
    code 54 were (O-rings, feedthrough parts, the lid camera's window, the f-theta shims, the Z and recoater sensors, PB2,
    the calibration head and others). Each now goes on with its neighbors, and the list is empty.
- **Captions:** US spelling throughout (gray, leveling, fibers, armored, aluminum); "TIG" stays upper case in the kit's
  zone captions.
- **How it was rendered:** four processes, each through the run's shared two-slot queue for heavy jobs (at most two 4K
  renders at once on the 4-core runner, beside other jobs): kit and module (9 + 5 min), machining (45 min), process and
  tray (25 + 11 min), between alloys and powder (19 + 25 min), then process and tray again (25 + 9 min) after the frame
  check below; 07:52 to 09:41 UTC. Two renders died at start-up with "bad X server connection" (the virtual display was
  gone by the first frame, after the model build) and were restarted on a new display. Each renderer held about 3
  GB. `--concat-only` joined the seven chapter files in 2 s, and `--post` made the committed files in 2.6 min: the 1080p
  copy, the 14 GIFs (palettegen and paletteuse on the 4K chapter files, 160 colors, 9 frames/s, at most 200 frames each),
  `build-sheet.png` (three frames a chapter) and the contact sheet. At 4K the chamber's cuts again reproduce the frame and
  the floor plate to 0.000 % in volume.
- **Checked:**
  - the contact sheet;
  - a frame from the end of every caption in the process, tray and between-alloys chapters, at 4K. This found two faults,
    fixed before the two chapters were rendered again: the lid camera's Raspberry Pi hung in the air over the lid until
    the optics bridge went on (the model stands it on the bridge), and the digitizer and sync box went into the DIN-rail
    drawer out of sight. The Pi now goes on with PB2, and the drawer is drawn see-through while they go in;
  - the machining chapter's four new operations and the floor plate's bracket holes, the module's AE step and its closing
    frame, and one frame of each GIF;
  - the finale's own check: no part appears only in the closing show;
  - every caption in the log for UK spellings (none);
  - every YouTube chapter at least 10 s (the shortest is 16.8 s).
- **Lengths:** kit 20.2 s, machining 47.8 s (version 4: 45.6 s), module 30.1 s (29.0), process 82.1 s (58.6), tray 21.6 s
  (20.7), between alloys 21.1 s, powder 27.6 s: 4 min 10 s in all (2 min 54 s).
- **YouTube chapters** (each at least 10 s), read off the caption log:

```text
0:00 What arrives
0:20 Machining the chamber frame: waterjet, flat setups, 4th axis
0:44 Machining: floor plate, module body and the other parts
1:08 Assembly: the heated build module
1:38 Process module: base, chamber, overflow bin
2:02 Process module: liners, monitoring ports, recoater, Z stage, module in
2:19 Process module: lid, windows, dosing, lid camera, door
2:40 Process module: optics bridge, scan head, coaxial cage, side camera, guard
3:00 Rack, digitizer, gas module, hoses and the tray dock
3:21 Between alloys: brush pass, overflow bin out, purge lever, left liner
3:42 Powder: from the atomizer's pot to a reservoir and back (proposed)
```

- **Not done:**
  - **No narration.** [`decisions.md`](decisions.md) item 21, still open, recommends adding it in version 5. The open
    decisions are Sterling's, so this version has captions only.
  - **The kit chapter's labels and stock caption** were left as they were in version 5. They are fixed in version 5.1
    (above).
  - **The robot isn't drawn** in chapter 6: the cartridges, cranks and bin move on their own, and the captions say who
    turns the cranks, the lever and the liner.
  - **Chapter 7's glovebox, airlock, sieve stack, jars, balance, funnel and can** are boxes and cylinders sized from
    [`modules.md`](modules.md) section 3.1, not designed parts (BOM lines P1 and P2).
  - **As in version 4,** the rack units' cage-nut screws and the units' own screws on the gas base are not drawn.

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
| 1. What arrives | [`1-kit.gif`](cad/img/sequence/1-kit.gif) | Every part laid out by kind, then a closer look at each kind: stock for the 80 machined parts (6061-T6 and MIC-6 plate and bar; 316L bar, tube and plate; 17-4 PH, 303 and 416 bar; Macor and acetal rod), sheet for the 30 cut, bent and welded parts, the 206 bought parts (motion, vacuum and gas, laser and optics, electronics, heaters, sensors and cameras, seals, frames) and the 49 McMaster fastener lines. Since version 5 this includes the monitoring hardware and the brush cartridge. Hoses, lines and the fiber are shown as coils |
| 2. Machining | [`2-machining-a.gif`](cad/img/sequence/2-machining-a.gif), [`-b`](cad/img/sequence/2-machining-b.gif), [`-c`](cad/img/sequence/2-machining-c.gif) | The chamber's through-frame from a 12.5 × 9 × 5.5 in. 6061-T651 blank: the core waterjetted out as one slug, bottom-up and top-up setups on the VF-4, then the four walls on an HRT210 4th axis (door opening; Ø18 bores and through-beams; inlet slot, argon port, plenum and rail holes; KF-25 bore, vacuum and bearing-cap inserts, O₂ port; since version 5 the left wall's monitoring port and the back wall's light window). The floor plate from 1 in. plate in two setups (since version 5 with the overflow bin's bracket insert holes). The M50 module body: spigot turned from 4 in. 316 bar, flange and bottom collar waterjet-cut from 1/2 in. 316 plate, cylinder bored from 2-1/4 × 1/4 in. 316 tube, stacked, TIG-welded and honed to Ø50.80 H7. Heater block, build plate and piston head turned from 2-1/4 in. 6061 bar, then drilled and milled. Then every other machined and sheet part as one batch |
| 3. Build module | [`3-module-a.gif`](cad/img/sequence/3-module-a.gif), [`-b`](cad/img/sequence/3-module-b.gif) | Heater block; 3 cartridge heaters and 3 thermocouples slide in from below (no thermal cutoff since 2026-11-23); three M3 helical inserts in the block; Macor standoff rings with the radiation shields between them; piston head; disc springs; M3 × 25 screws up through the head's slotted counterbores into the block; bore seal stretched into its groove; hollow rod and its two set screws; PTFE rim wiper; the plate dropped onto its bayonet and turned 60° to lock; the welded body; the gland plate and its face O-ring bolted to the welded collar (6 × M4) and the handle under it, with its grip block for the robot; the spigot O-ring; the whole stack lowered into the bore from the top, with the rod passing down through the gland; the rod end (a 316L block with seven weld-in feedthroughs), the striker on three flat-head screws, and the zero-point arms with their clamping pins under the flange's ears (round 6); since version 5 the monitoring AE path (waveguide up the rod, spring-loaded cartridge with the PICO sensor, feedthrough) |
| 4. Process module | [`4-process-a.gif`](cad/img/sequence/4-process-a.gif), [`-b`](cad/img/sequence/4-process-b.gif), [`-c`](cad/img/sequence/4-process-c.gif), [`-d`](cad/img/sequence/4-process-d.gif) | Base plate on four 5537T983 leveling mounts (their M8 stems thread into it); legs (2 × M6 each from below); the floor plate with its inserts and dowels, one M6 up each leg's bore, its O-ring cord, the frame over its pad onto the dowels, 18 M4 floor screws from below; the outlet plenum, dowel pins and the module-present sensor; the overflow bin (version 5): four cam brackets on 8 × M4 into the floor's inserts, the right shaft's front support and the bin-present sensor on the front-right leg, the two cam shafts with their lobes and cranks slid in, the bin in over them and the cranks' half turn that clamps it; the AE preamplifier; the two zero-point clamps on their plates and posts, with the release valve and air line; liners, LED bar, inlet plenum and ports, then the monitoring parts on the left wall (cover slide, clip and purge channel; viewport window and clamp ring; the purge tube with its fitting, stop bracket, lever and needle valve) and on the back wall (light window and the 850 nm LED); recoater rail on 5 × M4 × 16, carriage, ball screw, feedthrough, bearings, sensors and servo, blade holder and blade (2 × M3 × 8); the Z stage under the floor (4 counterbored M5 × 12) with its sensors; the M50 module brought in along its swap path and up into the floor port, its pins into the open zero-point clamps, which lock when the air goes off, then the Z arm rises so its magnet takes the striker; gas knife, dose chute, lid O-ring; the lid and its 20 M5 screws in a star pattern; window flange (6 × M4), O-ring, window and ring (6 × M3); cover-slide drawer and its latches; dosing base (4 × M4), the reservoir sliding in on its dovetail; camera and gauges, then the monitoring lid camera in its boss; hinge knuckles and latch strikes, the door balance (springs, covers, the right housing and friction facings, the door drive's bracket and spring seat), the door brought in open and swung shut; optics posts and bridge; galvo on its riser plate, PB2 and the lid camera's Raspberry Pi on the bridge, the f-theta lens threaded up into the galvo, the calibration power head on the plate; beam tube, shutter, collimator, fiber, the coaxial dichroic and fold mirror, then the monitoring coaxial cage and the side high-speed camera; the laser guard; the guard's light traps, filter, fans and camera hood, and its cable bulkhead |
| 5. Tray | [`5-tray.gif`](cad/img/sequence/5-tray.gif) | The process module on the VLM tray; the 12U rack and its four units, each slid in (their cage-nut screws are not drawn yet), and the monitoring digitizer and sync box in the 4U drawer (drawn see-through while they go in); panels and operator panel; the gas module's base on its leveling mounts, pump, blower, filter housing, O₂ box and argon manifold; hoses and lines; the tray dock and umbilicals; a closing orbit |
| 6. Between alloys | [`6-alloys.gif`](cad/img/sequence/6-alloys.gif) | Version 5. With the lid, optics, bridge posts and guard left out of the view: the door opened part way stays where it is left, then opens fully; the blade cartridge out along the cartridge job's path and the alloy's brush cartridge in; the door shut and one stroke sweeping a drawn layer of powder into the overflow slot; each crank a half turn (the right one first), the lobes and the bin dropping 3 mm, the bin sliding out over the shafts; the door opened again, the purge lever turned (its knob 29 mm to the right) drawing the tube 10 mm out of the liner; the left liner out along the liner job's path |
| 7. Powder (proposed) | [`7-powder-a.gif`](cad/img/sequence/7-powder-a.gif), [`-b`](cad/img/sequence/7-powder-b.gif) | Version 5. [`modules.md`](modules.md) section 3.1 in a glovebox drawn with boxes and cylinders, a person beside it for scale: the atomizer's capped 3 in. tri-clamp pot through the airlock and emptied onto the alloy's pan; sieving (scalp No. 60, 63 µm, the lower cut, pan); the oversize and fines jars; the model's reservoir M on the stand on the balance, filled through the alloy's funnel to 80 % (41 / 104 / 251 g for S / M / L); the surplus jar and the tag; the transfer can out through the airlock; the way back: the capped bin in and emptied through the same stack. Captioned as proposed: decision 17 is open |

## Narration script

Written 2026-12-09 for [`decisions.md`](decisions.md) item 21; recorded and rendered in a later run, once, on the model this
run left. It was timed against version 5's caption log ([`build-v5-captions.json`](cad/img/sequence/build-v5-captions.json):
4,508 frames at 18 frames/s, 250.4 s, 11 chapters), and describes the machine after the 2026-12-09 changes: the layer
camera's light outside the chamber behind a window low in the back wall; the three monitoring ports cut with the chamber
(the left-wall viewport with its purge tube and lever, the back-wall light window, and the steep lid port under a blank);
the upper gas slot fed by a riser through a throttling valve, and a blower sized for 240 L/min; and the robot powder station.
The cam brackets' plain-hole screws and S25's handle before its rod need no sentence.

- **Pace:** about 145 words a minute (2.4 a second). 433 words in 11 paragraphs, about 3 min of speech over 4 min 10 s of video.
- **One paragraph per chapter,** each written to about 75 % of its ceiling (the chapter's length × 2.4 words). Leave 1–2 s
  at each chapter start, and finish before the next one starts. Where captions change fast (the machining operations, the
  rack units, the lid's screws), the pictures run under silence.
- **Cues in square brackets are timing marks, not narration.** Strip them before recording. Each names the caption a
  sentence starts on, with its version 5 time; the re-render moves the times, so re-time each cue from the new caption log
  and check that every chapter still has about 20 % to spare.
- **The captions say what is on screen; the narration says why.** It does not read them out.
- **Chapter 1 carries the honesty line.** Keep it whole.
- **Pronunciation:** BYU "B-Y-U"; EHS "E-H-S"; Claude "clawed"; Macor "MAY-kor"; coaxial "co-AX-ee-ul"; atomizer
  "AT-uh-my-zer". Numbers are written as they are spoken.

| # | Chapter (version 5's YouTube title) | Window in the caption log | Length | Ceiling | Words | Speech | Spoken, at version 5's times |
|---|---|---|---|---|---|---|---|
| 1 | What arrives | 0:00.00–0:20.22 | 20.2 s | 48 | 39 | 16.1 s | 0:01.5–0:17.6 |
| 2 | Machining the chamber frame | 0:20.22–0:44.33 | 24.1 s | 57 | 43 | 17.8 s | 0:23.7–0:41.5 |
| 3 | Machining: floor plate, module body, other parts | 0:44.33–1:08.00 | 23.7 s | 56 | 37 | 15.3 s | 0:45.7–1:06.2 |
| 4 | Assembly: the heated build module | 1:08.00–1:38.11 | 30.1 s | 72 | 42 | 17.4 s | 1:09.6–1:36.9 |
| 5 | Process module: base, chamber, overflow bin | 1:38.11–2:02.89 | 24.8 s | 59 | 45 | 18.6 s | 1:39.6–2:01.2 |
| 6 | Process module: liners, ports, recoater, Z, module in | 2:02.89–2:19.67 | 16.8 s | 40 | 31 | 12.8 s | 2:04.1–2:16.9 |
| 7 | Process module: lid, windows, dosing, lid port, door | 2:19.67–2:40.89 | 21.2 s | 50 | 34 | 14.1 s | 2:24.6–2:38.7 |
| 8 | Process module: optics, coaxial cage, guard | 2:40.89–3:00.22 | 19.3 s | 46 | 34 | 14.1 s | 2:42.9–2:59.3 |
| 9 | Rack, digitizer, gas module, hoses, tray dock | 3:00.22–3:21.78 | 21.6 s | 51 | 35 | 14.5 s | 3:05.6–3:20.1 |
| 10 | Between alloys | 3:21.78–3:42.89 | 21.1 s | 50 | 39 | 16.1 s | 3:23.3–3:41.9 |
| 11 | Powder: the atomizer's pot to a reservoir and back | 3:42.89–4:10.44 | 27.6 s | 66 | 54 | 22.3 s | 3:44.4–4:06.7 |

### The script

#### 1. What arrives (0:00-0:20, 20.2 s, 48 words max)

This metal printer is a design study: nothing in it has been built, quoted by a shop, or reviewed by BYU's Laser Safety
Officer or EHS. The model and animation were made with Claude Code, at the lab's direction.

*39 words, about 16 s. B-Y-U and E-H-S take longer than single words: start no later than 0:01.5.*

#### 2. Machining the chamber frame: waterjet, flat setups, 4th axis (0:20-0:44, 24.1 s, 57 words max)

[cue: "F-S1, VF-4, bottom up" (v5 0:23.7); the waterjet and the slug run silent] The spindle stays vertical: the part is
flipped, or turned on a rotary table, so no five-axis machine is needed. All four walls are cut in one clamping. Cutting the
monitoring ports now costs minutes; adding them later would mean a new setup.

*43 words, about 18 s. "All four walls" comes as the left-wall port is cut (v5 0:31.8), and the last sentence lands on the back-wall window (v5 0:36.6).*

#### 3. Machining: floor plate, module body and the other parts (0:44-1:08, 23.7 s, 56 words max)

[cue: 1 s before "FP-04: module port" (v5 0:45.7)] The floor plate's round port takes all three sizes of build
module. [cue: 1 s before "Stack on a fixture" (v5 0:55.9)] The module body is welded first and honed afterward, so the
build plate keeps a gap of zero point one five millimeters to the wall.

*37 words, about 15 s.*

#### 4. Assembly: the heated build module (1:08-1:38, 30.1 s, 72 words max)

[cue: "3 x 50 W, 24 V cartridge heaters" (v5 1:09.6)] Three cartridge heaters warm the build plate from below. Macor rings
and polished shields keep the piston under them cool. [cue: 0.5 s after "The heater stack goes into the bore" (v5 1:27.8)]
A waveguide up the hollow rod lets a sensor listen for cracking. The other two sizes are built in the same order.

*42 words, about 17 s. The middle of the chapter (seal, rod, plate, gland, handle) runs silent.*

#### 5. Process module: base, chamber, overflow bin (1:38-2:02, 24.8 s, 59 words max)

Laser powder-bed fusion happens in the process module: a blade spreads a thin layer of powder, the laser melts the part's
slice, and the plate steps down. [cue: "On the front-right leg" (v5 1:53.8)] Excess powder falls into the overflow bin. A half
turn of each crank seals it to the floor.

*45 words, about 19 s. "Seals it to the floor" should land on the cranks' half turn (v5 1:59.1).*

#### 6. Process module: liners, monitoring ports, recoater, Z stage, module in (2:02-2:19, 16.8 s, 40 words max)

[cue: 3 s before the back-wall light window's caption (v5 "Monitoring, back wall", 2:07.1), so v5 2:04.1] The layer
camera's light stays outside the chamber. It shines in through a small window low in the back wall, at a grazing angle, so
every recoater streak casts a shadow.

*31 words, about 13 s. The shortest chapter: don't start later than the cue.*

#### 7. Process module: lid, windows, dosing, lid camera, door (2:19-2:40, 21.2 s, 50 words max)

[cue: "Field stop and window flange" (v5 2:24.6); the lid's screws run silent] A cover slide shields the laser window from
condensate. An upper gas slot sweeps argon along the ceiling to keep the slide clean. A steep lid port stays blanked until
its camera is bought.

*34 words, about 14 s. The last sentence should land on the lid port (v5 2:36.0).*

#### 8. Process module: optics bridge, scan head, coaxial cage, side camera, guard (2:40-3:00, 19.3 s, 46 words max)

[cue: 4 s before "2-axis galvo scan head" (v5 2:42.9)] The scan head steers the beam; the lens focuses it. [cue: 3 s
before "Monitoring, on the bridge: the coaxial cage" (v5 2:49.4)] The coaxial cage watches the melt pool through the scan
head. Like every sensor here, it records and flags; it never adjusts the laser.

*34 words, about 14 s. The second part ends about 0.9 s before chapter 9: don't start it late.*

#### 9. Rack, digitizer, gas module, hoses and the tray dock (3:00-3:21, 21.6 s, 51 words max)

[cue: 1.5 s before "Gas and vacuum module" (v5 3:05.6); the rack units run silent] The pump empties the chamber; argon
refills it. The blower is sized for two hundred forty liters a minute. Most of it crosses the plate; a riser through a
throttling valve feeds the upper slot.

*35 words, about 15 s. It runs into the closing orbit; the last second or so of the orbit stays silent.*

#### 10. Between alloys: brush pass, overflow bin out, purge lever, left liner (3:21-3:42, 21.1 s, 50 words max)

Each alloy has its own brush cartridge, to keep one alloy out of the next. [cue: 1.5 s before "The robot turns each crank"
(v5 3:31.6); the brush stroke runs silent] The robot lowers the bin and slides it out. [cue: straight on, no later than v5
3:36.5] A lever pulls the side window's purge tube clear, so the liner can come out.

*39 words, about 16 s. The whole paragraph ends about 1 s before chapter 11.*

#### 11. Powder: from the atomizer's pot to a reservoir and back (3:42-4:10, 27.6 s, 66 words max)

Robots, not people, move the powder. In an argon glovebox, a small arm opens the atomizer's pot and sieves the powder at
sixty-three microns. Each lot is tested, its fines included, then reservoirs are filled by weight and logged. A mobile robot
loads the box, carries reservoirs to the printer, and brings the bin back.

*54 words, about 22 s. Checked against [`modules.md`](modules.md) §3.1 as written on 2026-12-09. The station is not drawn yet,
so the re-rendered chapter has to show it (or this paragraph waits for a chapter that does).*

### Captions that the re-render must change

Frames and times are version 5's (18 frames/s; the last frame of each range included). Machining captions are quoted after
their setup's "|".

| Frames | Time | Caption in version 5 | Why |
|---|---|---|---|
| 668–677 | 0:37.11–0:37.67 | "5 tapped M4 holes for the window's clamp frame and the LED bracket" | **Check.** In version 5 the bracket carried the 850 nm side-camera LED. After change 1 the back-wall window carries the layer camera's light, whose type isn't chosen yet; name what the holes now hold. The machining chapter also gains the upper slot (change 3), so the captions after it move |
| 2012–2047 | 1:51.78–1:53.78 | "Two counterbored M4 x 12 316 screws up through each bracket into M4 x 6 helical inserts in the floor" | Change 4: long M4 screws through plain Ø4.5 holes, heads on the bracket's foot; no counterbore, and not M4 × 12 |
| 2212–2235 | 2:02.89–2:04.22 | "Lift-out 316L wall liners, LED bar, through-beam fibers; inlet plenum and KF-25 ports welded on" | Change 1: the LED bar under the lid is gone. If the upper slot's plenum goes on in this step, "inlet plenum" becomes two |
| 2288–2307 | 2:07.11–2:08.22 | "Monitoring, back wall: a fused-silica light window in a clamp frame, and an 850 nm LED with an asphere and a heat sink on a bracket above it" | Change 1: the window now lights the bed for the layer camera, from outside at 8–13°. The 850 nm LED is step 7's side-camera light (T5, not bought under decision 16) |
| 2808–2827 | 2:36.00–2:37.11 | "Monitoring, on the lid: a camera looking down at the plate through its own fused-silica window and cover slide in a boss on the lid, its filters on a G-10 ring" | Change 2: the steep lid port is closed by a blank until its camera is bought |
| 3024–3039 | 2:48.00–2:48.89 | "PB2, the process module's electronics box on the bridge (Pi 5, NFC and load-cell boards, sensor amplifier, M12 junction), with a 40 mm vent fan; the lid camera's own Raspberry Pi 5 beside it" | Change 2: no lid camera, so no lid camera's Raspberry Pi, if the render draws the blank |
| 3128–3151 | 2:53.78–2:55.11 | "Monitoring: the side high-speed camera (Chronos 2.1-HD) on a 6061 bracket with a fixed 13° wedge, over a G-10 thermal break, looking in through the left-wall viewport" | **Only if the render drops T5.** Not in the change list, but decision 16 leaves the side camera (step 7) unbought |
| 3180–3203 | 2:56.67–2:58.00 | "Monitoring, on the guard: chevron light traps over its air inlet and exhaust, a foam filter, two exhaust fans in a plenum, and a hood with a fan over the side camera" | As above: the hood goes with the side camera |
| 3384–3415 | 3:08.00–3:09.78 | "Dry scroll pump, sealed blower, cyclone + HEPA housing, O2 / dew-point box, argon manifold and regulator" | Incomplete rather than wrong: change 3 sizes the blower for 240 L/min |
| 3416–3443 | 3:09.78–3:11.34 | "KF-25 bellows for the gas loop and vacuum, vacuum valve, 1/4 in. argon and 1/8 in. O2 sample lines" | Incomplete rather than wrong: the upper slot's feed is not here but on the back wall, a riser from the inlet plenum through a throttling valve, placed with the plenums (assembly steps F14–F15e) |
| 3868–3903 | 3:34.89–3:36.89 | "By its grip block the bin slides out to the front over the two shafts, to be capped for the glovebox (chapter 7); the brush cartridge goes back to the alloy's kit" | Change 6: the bin is capped and the mobile robot carries it to the powder station |
| 4012–4507 | 3:42.89–4:10.44 | Every caption of chapter 11 (version 5's chapter 7: a person at a glovebox, the hand procedure's twelve steps) | Change 6: the station of [`modules.md`](modules.md) §3.1 (an argon glovebox with a UR3e inside, a robot-operated antechamber, the MiR250 and UR12e outside; no transfer can; the bin's powder dried in the heated antechamber). It has to be drawn before this chapter can be rendered again |

### Before recording

1. **Which monitoring hardware the render draws.** Version 5 used `build(monitoring=True)`, which draws step 7's hardware
   (the lid-port camera and its Raspberry Pi, the side high-speed camera with its bracket and hood, and the 850 nm back-wall
   LED). Since 2026-12-09 the default model draws the ports, their windows and purge, the lid port's blank and the white
   layer light. The script follows the default model and never names the side camera. If the render keeps the lid camera,
   chapter 7's last sentence becomes "A steep lid port takes a second camera, bought later."
2. **Chapter 11 needs the station drawn** ([`modules.md`](modules.md) §3.1 has no CAD cell yet). If the re-render still shows
   version 5's glovebox and person, don't record its paragraph as written.
3. **Tight spots** at version 5's times: chapter 1 (the honesty line, about 2.5 s to spare), the ends of chapters 4 and 5
   (about 1.2 and 1.6 s), and chapter 6, the shortest (16.8 s).

## What comes from the model, and what is drawn for the animation

- **From the model:** every part's geometry and position, the order of the 13 assembly steps, and the motion paths the
  sequence reuses: the module's swap path, the door hinge, the reservoir dovetail and the Z arm's release.
- **The chamber's operations are exact.** The script cuts the frame and the floor plate one operation at a time from the
  solids `lpbf_low.py` records for each operation (`CHAMBER_OPS`) and the joint table's holes, and checks that the result
  matches the model's parts: the volumes agree to 0.000 %.
- **Stock sizes are named where the BOM names them:** 4 in. 316 bar (McMaster 9260K5) for the spigot, 2-1/4 × 1/4 in. 316
  tube (11119N55) for the cylinder, 5/8 in. 316 tube (11119N35) for the rod, Macor rod (8489K75), 1 in. 416 rod (89095K23) for
  the striker. The chamber frame's blank is 12.5 × 9 × 5.5 in. plate and the floor plate's 12.5 × 9 × 1 in. Every other blank is the part's bounding box plus a 3 mm allowance,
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
# version 5 at 4K (3840 x 2160, 18 frames/s), two processes side by side, then join and make the committed files
xvfb-run -a -s "-screen 0 3840x2160x24" python desktop-lpbf/cad/render_build.py machining kit module --res=3840x2160 --stream=/tmp/v5
xvfb-run -a -s "-screen 0 3840x2160x24" python desktop-lpbf/cad/render_build.py process tray alloys powder --res=3840x2160 --stream=/tmp/v5
python desktop-lpbf/cad/render_build.py --stream=/tmp/v5 --concat-only    # /tmp/v5/build.mp4 (4K) and build.json
python desktop-lpbf/cad/render_build.py --stream=/tmp/v5 --post           # build.mp4 at 1080p, the GIFs, build-sheet.png, build-v5-sheet.jpg
```

Requirements as in [`analysis/requirements.txt`](analysis/requirements.txt), plus `ffmpeg` for the MP4.
