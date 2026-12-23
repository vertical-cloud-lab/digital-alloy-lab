# CAD assembly, build animations and the robot-build video

**Contents:** [1. The prompts, in order (all by sgbaird; times UTC, 2026)](#1-the-prompts-in-order-all-by-sgbaird-times-utc-2026) · [2. The model and the build animation (versions 1-4)](#2-the-model-and-the-build-animation-versions-1-4) · [3. The person](#3-the-person) · [4. Failures and corrections, in order](#4-failures-and-corrections-in-order) · [5. How the robot-build video is made](#5-how-the-robot-build-video-is-made) · [6. The clipping audit](#6-the-clipping-audit) · [7. PR 294's progression video](#7-pr-294s-progression-video) · [8. What another group needs](#8-what-another-group-needs)

How the desktop LPBF's part-by-part CAD assembly, its build animation (versions 1 to 4) and the two-robot
"robot-build" video were made, and how a frame audit caught clipping. From issue #260, PR #266 (branch
`claude/issue-260-20261113-2332`, head 61c286c) and PR #294: comments, commits and Actions logs. Nothing in these videos
has been built. General rendering advice is in the byu-vcl skill; this file keeps to what happened here.

## 1. The prompts, in order (all by sgbaird; times UTC, 2026)

| When | Prompt, verbatim | Link |
|---|---|---|
| 11-17 20:24 | "`@claude` intending for you to make the actual model and show assembly GIFs, check for real parts on mcmaster, etc." | [6959958395](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-6959958395) |
| 11-19 19:57 | "Show an animated visualization of the full build and assembly process, starting from the raw ordered parts (and include things like custom machining, screwing things together, etc.)." | [7020589016](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7020589016) |
| 11-19 20:56 | "`@claude` no illustrative parts. Get real parts (e.g., from mcmaster CAD, [...])" | [7021994146](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7021994146) |
| 11-19 21:48 | "`@claude` once above finishes, upload to YouTube (as public) and make sure to include the link to your comment reply in the youtube description" | [7023140784](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7023140784) |
| 11-19 23:59 | "`@claude` might be nice to add narration (and adjusting timing to match the narration). Upload new one but set to unlisted" | [#260 7025709787](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/260#issuecomment-7025709787) |
| 11-20 21:25 | Quoting a BYU machinist (named in the comment; left out here): "It used 5th axis operations we don't have [...]" and "the animation was not worried about space and collisions during its assembly demonstration." Then: "I wonder if part of it is that the size and scale aren't immediately apparent from the video (it's a relatively small chamber I think)." | [7050992244](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7050992244) |
| 11-22 05:15 | "`@claude` once above finishes, upload to YouTube as public without notifying subscribers" | [7074645507](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7074645507) |
| 11-23 22:11 | "`@claude` human looks weird. [...]" | [7115442509](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7115442509) |
| 11-25 05:10 | "`@claude` I thought I asked for two mobile manipulators to be shown carrying out all machining steps, assembly (screwing fasteners in, placing seals, tightening things), and showing where a human is absolutely necessary [...] In other words, we should see the assembly being carried out **by** two UR12e units each on a MiR250 using the full set of parts spread across a really long table. [...] You have a full 6 hrs. Be careful not to run out of memory." (It also asks for running cost, new against used, lead times and time estimates on screen.) | [7153522857](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7153522857) |
| 11-25 05:12 | "`@claude` also the human still looks weird" | [7153551935](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7153551935) |
| 11-25 20:55 | "`@claude` continue where you left off in [...] (that run ran out of usage credits at 09:14 UTC)." | [7174377560](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7174377560) |
| 11-25 21:11 | "`@claude` try again: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7174377560" | [7174724070](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7174724070) |
| 11-26 03:42 | "`@claude+fable` moonwalk, motion sickness, collisions and interference, dummy tool paths instead of real ones. [...] I'm really unimpressed by the quality of this new video in terms of mapping out the full assembly and machining workflow." and "I don't think we have a vacuum chuck lift. Probably just a two person job for that part. The thought was also that the two robots would be working in tandem with each other similar to how a human has two hands, holding something down for example." | [7181947370](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7181947370) |
| 11-26 06:47 | "`@claude` try this again https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7181955464" | [7184789771](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7184789771) |
| 11-27 07:36 | "`@claude` deal with the stuff above. Plan intelligently so that you'll take up the full 6 hours with meaningful work." | [7212631517](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7212631517) |
| 11-27 07:39 | "you should be uploading to YouTube as public without notifying if it's a major change and unlisted if it's more of a trivial or partial change unless I request otherwise" | [7212680342](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7212680342) |
| 11-27 07:42 | "I cancelled the run I started at 07:36 (45959582706). It read the job limit from this PR branch's copy of `claude.yml`, which is from Nov 13 and says 180 minutes." | [7212737569](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7212737569) |
| 11-27 17:46 | "`@claude` Round 10: fix what round 9's audit found. The aim is no real clipping in any chapter, and every step done by the robots where the hardware allows it." [a list of round 9's pairs by chapter] "Then re-audit every chapter at the same 1.5 mm threshold, classify what's left pair by pair as before, and re-render." | [7224771273](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7224771273) |
| 11-30 13:17 | "**Higher resolution:** render at 1920×1080 at least (3840×2160 if the pipeline allows), with sharp edges and text." "**A less weird-looking human:** [...]" "**No rotation jitter in the machining steps.** [...]" "**Speed up the early machining steps:** the first operations can go 2–4× faster" (items 1-4 of a list) | [7279628182](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7279628182) |

## 2. The model and the build animation (versions 1-4)

- **Model:** [`cad/lpbf_low.py`][lpbf_low] (CadQuery 2.8.0). `build(module="M50")` returns a list of `Part` dataclasses
  (`name, shape, color, step, explode, group, bom, mcm, mat, mass_kg, opacity, module, section, tags`). `STEPS` names 13
  assembly steps (tray and bases, rack, legs and Z stage, build module, chamber, recoater, lid, door, optics, gas module,
  hoses, guard, dock). `MODULE_PATH` is the module's swap path. `CHAMBER_OPS` keeps each machining operation's removed
  solid. [`cad/joints.py`][joints] places every real McMaster screw and cuts its hole (5531d13, after "no illustrative
  parts"). The first model of 11-17 (`cad/lpbf_model.py`, 120 parts, a 13-step `assembly.gif`) was replaced by this one.
- **Renderer:** [`cad/render_build.py`][render_build], using `Scene` from [`cad/render_low.py`][render_low]: pyvista 0.49.2
  off screen under `xvfb-run -a -s "-screen 0 1920x1080x24"`, three lights, SSAA, tessellation at 0.3 mm and 0.35 rad,
  feature edges at 40°. A `Stage` adds every part once; each frame only sets visibility and `user_matrix`. Parts fly in
  in straight lines from their `explode` offsets, so the docs call the video an overview, not an assembly plan.
  `machine_op()` removes one `CHAMBER_OPS` solid per operation; the end state matches the model's frame and floor plate
  to 0.000 % by volume. Chapters: kit, machining, build module, process module, tray ([`build-sequence.md`][bseq] has
  what each shows). [`cad/render_scale.py`][render_scale] adds the soda can, 300 mm rule, dimension lines and person.
- **Encoding, versions 1-3:** frames cached as PNG, then `ffmpeg -framerate 9 -c:v libx264 -pix_fmt yuv420p -crf 24
  -movflags +faststart`. One GIF per chapter (split at 200 frames, 720 px wide, one 160-colour median-cut palette,
  110 ms a frame) and a contact sheet of three frames per chapter. A full render is about 19 min on the 4-core runner.
- **Encoding, version 4** (7a92220): `--res=3840x2160 --stream=DIR` pipes raw RGB into `ffmpeg -c:v libx264 -preset
  veryfast -crf 14 -tune animation -pix_fmt yuv420p -g 36` at 18 fps, one file per chapter; ordinary shots are written
  twice to keep 9 fps pacing. `--concat-only` joins the chapters with `-c copy` and writes the caption log the YouTube
  chapters were read from. Captions became PIL panels (Liberation Sans); version 3's VTK text ran off the frame. Four
  processes ran side by side for 62 min. Each renderer peaked at 3.1 GB and each 4K encoder at 1.3 GB, within 1 GB of
  the runner's RAM.

| Version | Commit | Length, frames, size | YouTube | What changed |
|---|---|---|---|---|
| 1 | [59df6d6][v1] | 2:32, 1,368 frames at 9 fps, 880x540 | [ZGwjNoBWEmw](https://youtu.be/ZGwjNoBWEmw), public, 11-19 | first render 1c7a977 (2:26), re-rendered with real McMaster screws |
| 2 | [2f9ae4a][v2] | 3:19, 880x540 | [13vLrdFv0to](https://youtu.be/13vLrdFv0to), public, not notified, 11-22 | scale references, through-frame chamber machined on a VF-4 + HRT210 with the spindle vertical; captions corrected (dcf1e94) |
| 3 | [a979f31][v3] | 3:24, 1,840 frames | [54KqThbeVOg](https://youtu.be/54KqThbeVOg), public, not notified, 11-25 | round-6 model; the lofted person |
| 3.1 | [b621d4f][v31] | 3:24, 1,840 frames | [lZLwp2oRw0w](https://youtu.be/lZLwp2oRw0w), unlisted, 11-27 | the MakeHuman person only |
| 4 | [70f8a62][v4], [1080p copy][v4mp4] | 2:54, 3,132 frames at 18 fps, 3840x2160, 122.7 MB (not committed: over GitHub's 100 MB); the copy is 19.3 MB at CRF 20 | [X_4BOucR8GU](https://youtu.be/X_4BOucR8GU), public, not notified, 11-30 | section 4 |

**Narration was never delivered (untested).** Run [44642216392][r_narr] posted a plan: split the video by its captions,
Kokoro-82M TTS on the runner, re-time each step to its narration, check with a Whisper transcript, upload unlisted. Its
log ends at 00:39 UTC, 39 min in, with "The runner has received a shutdown signal" and exit code 143. No commit from it is
on any branch, and no later run took it up.

## 3. The person

1. 11-20 (b8fbf5e): "a cylinder with a ball on top and tubes for arms" (the bot's description in
   [7115451996](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7115451996)).
2. 11-23, after "human looks weird" (53a5897): lofted from smooth sections to ANSUR II average male heights at 1.75 m.
   Only the kit and tray chapters changed; the others re-rendered byte-identical.
3. 11-25, after "the human still looks weird" (5c5d623, b621d4f; [reply][c_mh]):
   [`cad/human/build_person.py`][build_person] reads MakeHuman's CC0 asset files itself (no AGPL code): base mesh,
   targets, skeleton and skin weights from makehuman at a8bc2d5; clothes, shoes, hair, eyes and brows from the CC0
   system-asset zip (280,737,770 bytes, sha256-pinned). It writes `person.npz` (0.30 MB; a rebuild matched byte for
   byte), and `render_scale.person()` poses it with the skeleton ([poses][poses]). The shirt is slate because bright
   blue blotched in the GIF's 160-colour palette. Its limits, as reported: slightly stiff hands, pinholes in the hair.
4. Version 4: `pose="relaxed"` and `SOFT_FACE`. At 4K "the rest pose's forward-facing palms and splayed fingers read as
   clawed hands, and the flat eye whites stared" ([`build-sequence.md`][bseq]).
5. Robot-build video: byu-vcl PR 318's `people.py` (MakeHuman base mesh, walk cycle, two-bone arm IK), vendored as
   [`cad/robotbuild/people.py`][people]; its assets are fetched at run time, sha256-pinned, never committed.

## 4. Failures and corrections, in order

- **Version 1 to 2.** The machinist: the chamber looked like 5-axis work, scale was unclear, assembly ignored collisions.
  Changed: scale references in every chapter, the chamber as a through-frame plus bolted floor plate, setups on a VF-4
  with an HRT210 4th axis, the spindle always vertical (b8fbf5e to 246e4c2). Collisions went to the two-arm study
  ([`assembly.md`][asm_md]), not this video; that study became the robot-build video.
- **Person:** steps 2-4 of section 3. Checked by eye only (a before/after image); no metric.
- **Version 3 to 4.** All 1,840 frames of version 3 were pulled from the file. The "jitter" was the camera: each
  operation began its own 10-14° swing and snapped back; the 4th axis cut between two views; lathe parts spun 47° a
  frame; the cutter jumped to a pseudo-random spot every frame. Changed: one camera per setup, the part moves only when
  the 4th axis indexes, a serpentine cutter path; table operations take 4 frames (was 12) and 4th-axis cuts 5 (was 10).
  Machining went from 82 s to 45.6 s. `video_qa.py` found the camera moving in 10-12 % of chamber-machining frames,
  against 60-98 % in version 3. Two chapters fell under YouTube's 10 s minimum, so version 4 has nine ([reply][c_v4]).
- **Round 7, the first robot-build cut.** Run [45551766385][r7a] built the data, routes, equipment models, planners and
  renderers, then ran out of credits at 09:14 UTC before composing; its frames died with the runner. The retry's first
  run ([45699582877][r7b]) errored after 2 s. [45701973182][r7c] re-rendered everything: 23 min 12 s, 53.5 MB
  ([a9cefef][r7v]; [reply][c_r7]), not uploaded. Only the planned arm paths had been checked.
- **Round 8, after "moonwalk, motion sickness, collisions and interference, dummy tool paths instead of real ones".**
  What the first attempt found on round 7's file: people glided with their legs still; the MiRs slid along their lanes,
  402 m of it in reverse; the assembly chapters cut 84 and 103 times a minute, with steady stretches of 0.2-0.4 s; the
  cutter traced an invented path; 95 steps used arm A alone and 20 arm B alone. That attempt, run [45750583417][r8a],
  ran out of credits after 33 min; its in-job retry refused because the attempt had pushed (2271f6e, 04:05:12) after
  the 03:42:02 trigger. Main's `claude.yml` was changed for this case on 11-26 (#298). The re-trigger, run
  [45770679576][r8b], changed: the chamber's eight FreeCAD 1.0.2 programs, cut in a 0.75 mm voxel simulation
  ([`gcode_sim.py`][gcode_sim]; minutes within 0.07 min of the CAM, volume within 1.2 %), the cutter drawn only on
  program lines; two people lift (30.7 kg two-person guideline); MiRs pivot, drive, pivot (6.9 m reversing); fixed
  tripods; the second arm holds a part on its seal while the first drives screws (M19, C04, F30; 19 steps use both
  arms); and the frame audit (section 6). Cut: 33 min 17 s ([670dcf8][r8v]; [reply][c_r8]). Its own checks: camera
  8.1 jumps a minute (round 7: 42.9), but planted feet still slid 0.3-1.0 m per metre walked.
- **Round 9.** Run 45959582706 was cancelled (it read a 180-minute limit); [45960315186][r9] did the work. Fixed: a
  `Gait` with a locked stance foot; the whole assembly planned in one detached process (run 12 had been split in four,
  because the agent harness stops a background job after 30 min, leaving forced cuts at F39 and F51); the planner had
  never checked the arms' wrist cameras and tool changers (arm A's camera was 50 mm into the floor plate);
  `audit_rec.py` recorded only the first 2,000 faces of re-meshed stock; `walk.py` could swap feet; `video_qa.py`
  rounded chapter starts. Cut: 40:57 ([cabbe0f][r9v]; [reply][c_r9]), on YouTube as
  [B9k2RO6CxCM](https://youtu.be/B9k2RO6CxCM). Its audit: 0 stance slip outside the assembly chapters; 17 and 175 real
  pairs left in 40 and 41, 42 in 30.
- **Round 10.** [46044443685][r10]: the first attempt ran out of credits at 21:12 UTC; a retry in the same job merged
  its work, drew the last slices and uploaded (56 min). Main cause of round 9's 73 part-in-part pairs: every held part
  was drawn on the gripper's TCP, not its own tool's (4-160 mm off). Also: grips were drawn closing from the previous
  step's opening (the 45 finger pairs); the floor plate was picked with the funnel fitted; the planner gained a
  containment test (ray parity) along paths. Two steps round 9 drew as passes now fail (F35, F39), so a person is drawn
  doing them. Cut: 40:09 on YouTube ([d9ce013][r10v]; [reply][c_r10]), on YouTube as
  [s2SrsYvCxkE](https://youtu.be/s2SrsYvCxkE). Its audit: 0 real clipping and 0 stance slip in every chapter. No later
  round re-audited.

## 5. How the robot-build video is made

- **Contract** ([`README.md`][rb_readme], [`common.py`][rb_common]): each chapter script writes 1280x720 PNG frames plus one
  `meta.jsonl` line per frame (`caption, sub, who, step, status, proc_s, add, cost, lead, labels, chapter`) to
  `/tmp/robotbuild/frames`. [`compose.py`][rb_compose] draws every panel with PIL ([`panels.py`][rb_panels]: captions,
  who is working, pass/fail badge, clocks summed from `proc_s` and `add`, cost and lead-time panels) and streams frames
  into libx264 at 12 fps, CRF 28, a bit-rate cap that keeps the file under 95 MB, yuv420p. The runner had no system
  ffmpeg, so it uses imageio-ffmpeg's binary. It also writes `chapters.txt`, `contact-sheet.jpg` and `compose.json`.
- **The cell:** [`analysis/assembly/cell2.py`][cell2] puts the bench along x, arm A docked at y = -640 mm and arm B at
  +640. `common.py` adds the 12 m x 0.9 m parts table, 860 mm high, in line with it, and the shop beside it. The UR12e
  and MiR250 meshes are byu-vcl PR 318's.
- **The steps:** [`analysis/assembly/sequence.py`][sequence] lists 123 steps: 24 M (build module), 21 C (chamber upside
  down on Fixture C), 72 F (process module), 6 T (tray). `P()` places a part, `S()` drives screws, `N()` hands a step to a
  person or the machine shop, with the reason. Fields: `do, keys, grp, phase, path, tool, actor, holder, person`.
- **The plan:** [`run_assembly.py`][run_asm] sweeps each part along its insertion path (FCL on 0.1 mm meshes,
  OpenCascade booleans to confirm), solves IK every 3 mm, checks both arms, tools, wrist camera, changer and held part
  every frame, plans approaches with RRT-Connect, and allows 1.5 mm depth at the seat (byu-vcl PR 318's limit).
  [`two_hands.py`][two_hands] picks the holds and [`seals_forces.py`][seals_forces] the seal forces behind them. Run 15
  (round 10) took 5,723 s in one process: 108 of 112 checked steps, 128 of 129 screws, 196 of 196 MiR drives clear.
- **Drawing:** [`asm_render.py`][asm_render] replays the recording in slices (`ASM_STEPS`, joined by `merge_parts.py`),
  from fixed tripods, one shot per step; a pick the planner could not plan is a card, never an animation. Shop chapters
  come from [`shop_chapters.py`][shop_ch] and [`equipment.py`][equipment].
- **Compute:** 4 cores, 15 GB RAM, 2 GB swap (`nproc` and `free -g` in the logs). No GPU: VTK renders in software,
  Mesa llvmpipe under Xvfb (comments in `common.py` and `asm_render.py`). A frame costs about 0.65 s with SSAA;
  `ROBOTBUILD_AA=fxaa` about halves it. Workers were general-purpose subagents in their own worktrees, each given a
  memory budget (round 8 log, for example "at most 2 processes at once, <= 4 GB each, <= 6 GB total"). Two earlier runs on
  the branch "died of OOM" (followup-checks.md, round 6 re-run notes), and `systemd-run --scope` caps lost the X display
  after about 4.5 h. So
  [`runner/setup.sh`][setup] builds a Python 3.12.16 venv (the runner's 3.14 has no cadquery 2.8 wheels) from
  [`requirements.txt`][reqs] plus numba, and installs `/tmp/memslot`, a first-come queue that keeps reserved memory under
  14 of 15 GB. Frames and plans die with the runner, so rounds 8, 9 and 10 each re-planned and re-rendered everything.

## 6. The clipping audit

[`audit_rec.py`][audit_rec] records each drawn frame's meshes and matrices (`ROBOTBUILD_AUDIT=1`).
[`scene_audit.py`][scene_audit] replays them. Everything that moves is checked against every visible actor at least
30 % opaque. Broad phase: bounding boxes. Narrow phase: python-fcl BVH (OBBRSS) on the drawn triangles. Depth: the
shortest translation that frees the pair, tried in 26 directions on a ladder of 1.5, 3, 6, 12, 25, 50, 100 mm, then
bisected. One mesh is first shrunk 0.3 mm, so zero-clearance fits read as touching. **A pair deeper than 1.5 mm is a
violation** unless it is on a short allowed list (a screw in its hole, a held part in its fingers, clothing layers).
Pairs that never move relative to each other are listed apart as the CAD's own overlaps. `pairs_classify.py` re-measures
each pair on the planner's 0.1 mm meshes to split real clipping from mesh artifacts. [`walk.py`][walk] measures stance-foot
slip, gliding and MiR reversing. [`video_qa.py`][video_qa] reads only the MP4's pixels: at most 10 jumps a minute, a median
steady shot of at least 4 s, at most 15 % of shots under 2 s, 95th-percentile pan at most 1/7 frame width a second.

| Chapter | Round 8 pairs (worst) | Round 9 pairs (real) | Round 10 pairs (real) |
|---|---|---|---|
| 20 receiving, 29 stock, 31 parts, 32 finishing | 13, 22, 2, 2 (up to >100 mm) | 0 | 0 |
| 30 machining the chamber | not finished: out of its 3 GB cap after 200 of 1,626 frames (69 pairs) | 42, worst 84.4 mm (42) | 0 |
| 40 build module | 221 (78.1 mm) | 29, worst 10.5 mm (17) | 9 (0) |
| 41 chamber assembly | 209 (>100 mm) in 10,325 frames | 238, worst 40.6 mm (175) in 13,640 | 74 (0) in 12,821 |
| 50 integration | 4 (the CAD's own overlaps, a 4 mm glove brush) | 0 | 0 |
| Camera, whole video (round 7: 42.9 jumps/min, 0.4 s median, fail) | 8.1 jumps/min, 5.7 s; 31 and 41 fail | 4.7, 8.0 s; all pass | 5.0, 6.5 s; all pass |

Round 10's 83 remaining pairs are 71 screws standing in a screw presenter drawn as a solid box (1-4 frames each) and 12
fingertips at most 4.7 mm on the part they hold. The presenter's nest was added to the model after the cut (aaa4f2b), not
rendered: **untested**. 27,256 of the 28,902 frames were audited; the rest are the two chart chapters. Pair tables:
[`round9_41_pairs.md`][r9pairs], [`round10_4x_pairs.md`][r10pairs]. A separate completeness audit
([`completeness.py`][completeness]) maps model parts to the BOM: 272 parts, 125 priced, 3 unpriced, 50 generic,
82 custom, 2 missing, 9 inconsistent (11-25).

## 7. PR 294's progression video

[`fast-track/video/story.py`][ft_story] scripts eight chapters as timelines: which part comes in, along which checked
path, under which fixed camera, with the calendar and running spend. `render.py` draws each chapter's 3-D frames
(1440x1080 JPEG plus per-frame metadata, under xvfb-run) and `compose.py` adds the panels and encodes, as in PR 266.
The result is [`fast-track-progression.mp4`][ft_mp4]: 5 min 51 s, 10,544 frames at 30 fps, 1920x1080, libx264 CRF 24,
9.2 MB, on YouTube as [kdaj7jzdJyI](https://youtu.be/kdaj7jzdJyI). It reuses PR 266's `video_qa.py` (all chapters pass)
and has its own frame audit (0 violations in 3,609 drawn frames).

## 8. What another group needs

- A CadQuery model whose parts carry a step, an explode offset, a BOM line and the removed solid of each machining
  operation. The animation only moves parts; it never builds geometry.
- pyvista + Xvfb on CPU. Pin [`requirements.txt`][reqs]; use Python 3.12; install ffmpeg or use imageio-ffmpeg.
- For robots: byu-vcl PR 318's UR12e/MiR250 meshes, `cell.py` checks and `people.py`; FreeCAD 1.0.2 for real programs.
- Budget memory per process (`/tmp/memslot`), push often, and expect to re-render after a lost runner or credits.
- Audit what was drawn, not what was planned: record every frame, then run `scene_audit.py` at 1.5 mm and
  `video_qa.py` on the file. Round 7 checked only the planned arm paths; `scene_audit.py` quotes byu-vcl's lesson that
  "An earlier audit that checked only the arms reported zero and was wrong."
- On YouTube: main's `yt_service.py` had no don't-notify option, so runs called `videos.insert` with
  `notifySubscribers=False`; the upload token cannot edit or delete a video, so fix captions before uploading.
- **Untested:** narration; the presenter's nest in rendered frames. **Not done:** F18's first screw, F35 and F39 by
  the robots (a person is drawn); MiR A's 1.8 m reverse in chapter 41; 16 of 78 table picks unplanned (cards).
- Logs: the fetched logs of the long runs (45770679576, 45960315186, 46044443685, 46426899499) stop 2-22 min in, so
  render wall times here come from commits and docs. 44642216392 and 45750583417 were read to their end.

[lpbf_low]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/lpbf_low.py
[joints]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/joints.py
[render_build]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/render_build.py
[render_low]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/render_low.py
[render_scale]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/render_scale.py
[bseq]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/build-sequence.md
[asm_md]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/assembly.md
[v1]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/59df6d69d3bcbcbab9ac22facd0209e92dc79686/desktop-lpbf/cad/img/sequence/build.mp4
[v2]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/2f9ae4a513747c2239bc138e293ac4c9d1b003be/desktop-lpbf/cad/img/sequence/build.mp4
[v3]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/a979f313b8743bfa2fd0386c43478f6934db0c5e/desktop-lpbf/cad/img/sequence/build.mp4
[v31]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/b621d4f62978f66651749787889c16708ff29114/desktop-lpbf/cad/img/sequence/build.mp4
[v4]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/70f8a625483f1e20d4648070d0cd8236ed608206/desktop-lpbf/cad/img/sequence/build-v4-sheet.jpg
[v4mp4]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/img/sequence/build-v4-1080p.mp4
[build_person]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/human/build_person.py
[poses]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/img/sequence/person-poses.png
[people]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/robotbuild/people.py
[r_narr]: https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/44642216392
[r7a]: https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/45551766385
[r7b]: https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/45699582877
[r7c]: https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/45701973182
[r7v]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/a9cefeff47a33fd8d2dc8ef361fe439b029c2c8b/desktop-lpbf/cad/img/robotbuild/robot-build.mp4
[r8a]: https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/45750583417
[r8b]: https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/45770679576
[r8v]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/670dcf8772cb92f732ba254083779fc76f484ce0/desktop-lpbf/cad/img/robotbuild/robot-build.mp4
[r9]: https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/45960315186
[r9v]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/cabbe0f40c430b56a76e354858d0480023c70ded/desktop-lpbf/cad/img/robotbuild/robot-build.mp4
[r10]: https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/46044443685
[r10v]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d9ce013ff7f7f3800b54ad8b04750aa9c1f78ec9/desktop-lpbf/cad/img/robotbuild/robot-build.mp4
[rb_readme]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/robotbuild/README.md
[rb_common]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/robotbuild/common.py
[rb_compose]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/robotbuild/compose.py
[rb_panels]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/robotbuild/panels.py
[cell2]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/assembly/cell2.py
[sequence]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/assembly/sequence.py
[run_asm]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/assembly/run_assembly.py
[two_hands]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/assembly/two_hands.py
[seals_forces]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/assembly/seals_forces.py
[asm_render]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/robotbuild/asm_render.py
[shop_ch]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/robotbuild/shop_chapters.py
[equipment]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/robotbuild/equipment.py
[gcode_sim]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/robotbuild/gcode_sim.py
[setup]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/robotbuild/runner/setup.sh
[reqs]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/requirements.txt
[audit_rec]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/robotbuild/audit_rec.py
[scene_audit]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/robotbuild/scene_audit.py
[walk]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/robotbuild/walk.py
[video_qa]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/robotbuild/video_qa.py
[r9pairs]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/out/videoqa/round9_41_pairs.md
[r10pairs]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/out/videoqa/round10_4x_pairs.md
[completeness]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/audit/completeness.py
[ft_story]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d39707b8a14c54dfca2646d21931631c85/desktop-lpbf/fast-track/video/story.py
[ft_mp4]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d39707b8a14c54dfca2646d21931631c85/desktop-lpbf/fast-track/video/out/fast-track-progression.mp4
[c_mh]: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7153557882
[c_r7]: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7174733745
[c_r8]: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7184800318
[c_r9]: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7212744409
[c_r10]: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7228246235
[c_v4]: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7279641493
