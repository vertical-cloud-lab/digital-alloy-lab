# The fast-track progression video, version 3

For [issue #363](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/363) and PR 364's integration pass.
The merged model grows S1 -> S2 -> FT-0 -> FT-1 -> FT-1T3 -> FT-1V on the bench as the boxes of the mock order
schedule ([`../../orders/`](../../orders/)) arrive, adds the doser bridge as FT-1's later purchase, and then steps to
the full machine (PR 266). Calendar, stage bars, what has been bought so far and the part going in are on screen in
every frame. It supersedes version 2.1 (https://youtu.be/id9v5olBjk0, left as it was), version 2
(https://youtu.be/HzcOsAJ6Els) and version 1 ([`../README.md`](../README.md), https://youtu.be/kdaj7jzdJyI).

**On YouTube: https://youtu.be/FVzxie8CCY8** (public, subscribers not notified; uploaded 2026-12-12 at 05:32 UTC;
1920 x 1080 at 30 fps). Its description says it supersedes id9v5olBjk0, which is left as it was.

**Video:** [`out/fast-track-progression-v3-narrated-720p.mp4`](out/fast-track-progression-v3-narrated-720p.mp4):
11:09 (668.6 s, 20,058 frames at 30 fps), 1280 x 720, H.264 (CRF 28) with AAC narration, 42.2 MB. The 1920 x 1080 file
is 145 MB, over GitHub's 100 MB limit, so it is on YouTube only (`out/.gitignore`). Chapter list:
[`out/chapters.txt`](out/chapters.txt); four frames of every chapter:
[`../../img/video-v3/contact-sheet.jpg`](../../img/video-v3/contact-sheet.jpg); one still per chapter:
[`../../img/video-v3/`](../../img/video-v3/); what went in: [`out/compose.json`](out/compose.json). The model is the
one the assembly checks ran on (model hash `c0b997bfa4a2`, [`../../cad/out/checks.md`](../../cad/out/checks.md)).

![Four frames of each chapter](../../img/video-v3/contact-sheet.jpg)

It was made with the assembly-animation skill ([`.github/skills/assembly-animation/`](../../../../.github/skills/assembly-animation/SKILL.md)).

**What changed from version 2.1:**
- **The model is #364's merged model** (model hash `c0b997bfa4a2`: a blake2b hash of every `.py` under `cad/` except
  `ft_checks.py`), with the integration's changes: MK-22b's 84 mm flange and MK-09's 83 mm top flange, the
  78595A5's female outlet and Harris's three-part argon route, Kurt J. Lesker's 80 in. bellows with the pump 270 mm
  nearer, MON8b's right-angle USB and MON10 on a shelf, FT-1V's two feedthroughs (8 + 8 of 9 pins) with the cables
  run into their plugs, the head's ±15 V plug, and the fiber's supports. The electronics are drawn from their makers'
  STEP files (`DAL_VENDOR_CAD=1`, as the assembly checks use them; version 2.1 drew them from their own models).
- **Each step is drawn to be seen** ([`direct3.py`](direct3.py), the skill's rules): the active part and its mates
  (within 2 mm) in full color, installed parts muted 60 % toward gray, parts covering more than 2 % of the active part
  ghosted to 20 % opacity, housings in front cut by a plane facing the camera, and a mate that covers the part (a
  heater in its bore) cut through the part's center. One camera serves each group of steps (up to 9 s in one shot),
  scored on the group's four worst steps against 16 candidates that frame the group's parts; it moves smoothly, on a path
  sized to the camera check's speed limit, and is held at least 5 s. The visible fractions are measured on an ID buffer and
  written per step to `out/visibility/chN.json` (below).
- **Lids and doors swing on their real hinges.** A kept box lid swings 21° about the concealed hinges' L-pins
  (along x at y 188.0, z 154.6) after the beam tube's center halves slide 53 mm sideways, before the chapter's first
  part moves and shut after its last; the planner's world holds it open meanwhile. The control cabinet's door (95°,
  its left edge) and the cube's door (100°) have hinges too.
  Chapters 2, 4, 5 and 6 swing one: chapter 2 the cabinet's door (open at 5.0 s, shut at 42.4 s), chapter 4 the
  lid (7.8 s and 43.4 s), chapter 5 the lid (8.3 s and 46.3 s), chapter 6 the lid and the cabinet's door together (6.6 s
  and 16.8 s). Chapter 3 has none: FT-0's lid is drawn differently from S2's (a different mesh), so it is swapped,
  faded out at 19.0 s and in at 41.4 s, and the cabinet's back panel changes, so neither is a kept lid or door. Chapter
  7 has none: the box goes, and the cube and its door are new in FT-1V.
- **Lines grow along their spine** (version 2.1's `lay-fix.patch`, applied): each point of a line takes the arc
  length of the nearest point of its spine, the not-yet-laid vertices collapse onto the laid corners of the triangles
  the cut crosses, and fittings and pieces under 100 mm go in whole. Lines are subdivided to 16 mm edges for this
  (the patch used 4 mm, which made FT-1V's argon supply hose 4.9 M triangles; see "How it was made").
- **The doser bridge is bought on its date** (parts.csv M5, the mock schedule's later purchase: out Fri 2027-01-22,
  in Wed Jan 27) and its box arrives in chapter 6.
- **Narration** says version 3, and passage 2 describes the swings and the section views (all ten synthesized again
  with the same voice and settings).

**The calendar and the money are the mock order schedule's** ([`../../orders/out/`](../../orders/out/)): every order
goes out from Mon 2026-12-14 (the first 35 that day), 44 boxes arrive from Dec 14 to Jan 27, and the stages start when their boxes are in and
their shop days are done. Each box shows its cost and the running total, rounded to the nearest $500, early and late.
The panel's footer says these are lead times, not real orders.

## Chapters

| Start | Chapter | Length | Frames | Shots (s) | In on paths | Out on paths | Laid | Taken up | Fade in | Fade out | Swings | Director steps | Pass | Camera moves | Section cuts | Ghosted | Active part, median | End-state problems |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0:00 | 0 Day 0: the orders go out | 43.7 s | 1311 | room 12.0, staging 31.7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - | 0 |
| 0:43 | 1 S1: optics bench | 50.0 s | 1499 | staging 7.0, optics 33.4, target 9.5 | 35 | 0 | 0 | 0 | 5 | 0 | 0 | 40 | 21 | 4 | 8 | 29 | 0.8875 | 0 |
| 1:33 | 2 S2: box closed round the beam | 53.4 s | 1602 | staging 5.0, box 39.4, box 9.0 | 19 | 7 | 8 | 0 | 27 | 1 | 2 | 64 | 25 | 5 | 39 | 56 | 0.994 | 0 |
| 2:27 | 3 FT-0: single tracks | 94.5 s | 2836 | staging 9.9, core 70.1, well 14.5 | 41 | 9 | 21 | 2 | 58 | 8 | 0 | 139 | 63 | 8 | 101 | 123 | 0.972 | 0 |
| 4:01 | 4 FT-1: purge-box LPBF on the Ø40 | 74.3 s | 2228 | staging 6.6, core 40.0, well 27.7 | 13 | 6 | 16 | 3 | 20 | 7 | 2 | 69 | 24 | 4 | 44 | 54 | 0.855 | 0 |
| 5:15 | 5 FT-1T3: the three-bar plate | 60.4 s | 1812 | staging 7.1, core 42.4, well (T3) 10.9 | 4 | 6 | 10 | 9 | 14 | 8 | 2 | 53 | 31 | 4 | 51 | 49 | 0.99 | 0 |
| 6:16 | 6 FT-1's upgrade: the doser bridge | 24.1 s | 722 | staging 5.4, well (T3) 18.7 | 4 | 2 | 1 | 0 | 4 | 2 | 4 | 18 | 1 | 2 | 5 | 7 | 0.0 | 0 |
| 6:40 | 7 FT-1V: the same cassette in a 12 in. vacuum cube, pump-purge | 200.1 s | 6002 | staging 6.2, cube 187.4, cube 6.5 | 60 | 48 | 22 | 33 | 75 | 73 | 0 | 311 | 178 | 19 | 163 | 229 | 0.969 | 0 |
| 10:00 | 8 The step to the full machine (PR 266) | 43.8 s | 1314 | full machine 7.5, drift 8.0, full machine, right 28.3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - | 0 |
| 10:44 | 9 Milestones and spend | 24.4 s | 732 | room 24.4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - | 0 |

## Visibility (the skill's rule: the active part at least 70 % visible, each mating feature at least 90 %)

| Chapter | Steps | Pass | Fail: a mating feature under 90 % only | Fail: the part out of the frame | Fail: the part hidden in the frame | Camera moves | Steps drawn in section | Steps with parts ghosted | Active part visible, median over steps |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 40 | 21 (52 %) | 6 | 12 | 1 | 4 | 8 | 29 | 0.8875 |
| 3 | 139 | 63 (45 %) | 40 | 13 | 23 | 8 | 101 | 123 | 0.972 |
| 4 | 69 | 24 (35 %) | 19 | 17 | 9 | 4 | 44 | 54 | 0.855 |
| 5 | 53 | 31 (58 %) | 20 | 0 | 2 | 4 | 51 | 49 | 0.99 |
| 6 | 18 | 1 (6 %) | 1 | 13 | 3 | 2 | 5 | 7 | 0.0 |
| 7 | 311 | 178 (57 %) | 71 | 32 | 30 | 19 | 163 | 229 | 0.969 |
| **All** | 630 | 318 (50 %) | 157 | 87 | 68 | 41 | 372 | 491 | |

318 of the 630 steps pass (50 %). Of the 312 that fail, 157 fail only on a mating feature under 90 % (the part
itself in frame and at least 70 % visible), 87 have the part out of the frame (under 70 % of it inside) and 68 have it
in frame but hidden (under 70 % visible). Chapter 6 passes 1 of its 18: 13 of its steps are out of the frame (below).
This table is a summary by chapter; every step's numbers (its part, the active part's and each feature's least visible
fraction, the share in frame, the camera, the cut and what was ghosted) are in [`out/visibility/`](out/visibility/).

## Frame audit ([`audit3.py`](audit3.py), [`out/audit.json`](out/audit.json))

| Chapter | Drawn frames | Moving parts | Pairs deeper than allowed, moving | At rest (the model's own overlaps) | Rigid (move together) |
|---|---|---|---|---|---|
| 0 | 203 | 56 | 0 | 0 | 0 |
| 1 | 1248 | 163 | 0 | 0 | 15 |
| 2 | 1093 | 118 | 1 | 13 | 6 |
| 3 | 2391 | 281 | 3 | 15 | 14 |
| 4 | 1580 | 207 | 46 | 9 | 18 |
| 5 | 1342 | 139 | 68 | 3 | 3 |
| 6 | 599 | 68 | 41 | 2 | 5 |
| 7 | 5716 | 522 | 8 | 60 | 20 |
| 8 | 262 | 120 | 0 | 0 | 35 |
| 9 | 1 | 0 | 0 | 0 | 0 |

167 pairs over 14,435 drawn frames went deeper than the audit allows while moving. The audit replays every drawn frame and checks each moving part against everything solid that is drawn (python-fcl on the drawn triangles, the mover shrunk 0.3 mm). A pair deeper than 1.5 mm is a violation, unless the model draws it overlapping at rest (a joint, allowed to that depth). By cause:

- **The box lid swings through the beam tube's center halves** (chapter 4: 41 pairs, 71.9 mm, chapter 5: 53 pairs, 71.9 mm, chapter 6: 41 pairs, 71.9 mm), for as long as the lid is open (up to 1,162 moving frames). The halves slide 53 mm sideways first, as `ft_checks.tube_removal` frees them, but they stay over the box, in the lid's swing. So the lid, its latches and its camera port ring pass through them and through the surface thermocouples that ride on them. This is a fault of the video, not of the model: the halves have to be lifted away before the lid opens.
- **The rest last 1-27 frames each**, while a line is laid past or through what it runs along (a gland, a fitting, the bench), or while a part goes in through a window (chapter 5's camera lenses):
  - chapter 2: Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body) / Dump water-line glands, 2 x M25 x 1.5 IP68 (13-18 mm)..., 7.9 mm in 20 frames
  - chapter 3: Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body) / Dump water-line glands, 2 x M25 x 1.5 IP68 (13-18 mm)..., 7.9 mm in 18 frames; Trace sample: G-04's fittings, 1/4 in. tube x 1/4 MNPT... / Trace sample line, 1/4 in. PTFE tube, CB75 tap to G-04, 7.9 mm in 2 frames; Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body) / Dump water-line glands, 2 x M25 x 1.5 IP68 (13-18 mm)..., 7.9 mm in 16 frames
  - chapter 4: Argon supply: hose to the gas panel, 1/4 in. ID, 9/16-18... / Bench top, 34.4 mm in 5 frames; Argon supply: size 300 cylinder 1, UHP argon, CGA 580... / Argon supply: hose to the gas panel, 1/4 in. ID, 9/16-18..., 26.6 mm in 27 frames; Argon supply: cylinder stand, 2 cylinders, panel on top... / Argon supply: hose to the gas panel, 1/4 in. ID, 9/16-18..., 24.2 mm in 15 frames; Argon supply: size 300 cylinder 1, UHP argon, CGA 580... / Argon supply: hose to the gas panel, 1/4 in. ID, 9/16-18..., 14.4 mm in 10 frames; 1 more, 10.9 mm and less
  - chapter 5: Camera port window's filter: Thorlabs FESH1000 short-pass... / Layer camera lens: Raspberry Pi 16 mm (SC0123) (MON1), 13.6 mm in 16 frames; Camera port window, Ø25.4 x 3 fused silica, over a 1.0... / Layer camera lens: Raspberry Pi 16 mm (SC0123) (MON1), 13.6 mm in 15 frames; Exhaust line, left: 1/2 in. x 0.035 304, back to x -170... / Exhaust bulkhead union 2, 1/2 in., back wall (Brennan..., 13.6 mm in 13 frames; Camera port window's filter: Thorlabs FESH1000 short-pass... / Layer camera lens: Computar M0814-MP2, 8 mm f/1.4 (MON1), 13.6 mm in 16 frames; 3 more, 12.8 mm and less
  - chapter 7: Argon supply: hose to the gas panel, 1/4 in. ID, 9/16-18... / Bench top, 34.4 mm in 5 frames; Argon supply: size 300 cylinder 1, UHP argon, CGA 580... / Argon supply: hose to the gas panel, 1/4 in. ID, 9/16-18..., 26.6 mm in 27 frames; Argon supply: cylinder stand, 2 cylinders, panel on top... / Argon supply: hose to the gas panel, 1/4 in. ID, 9/16-18..., 24.2 mm in 15 frames; Argon supply: size 300 cylinder 1, UHP argon, CGA 580... / Argon supply: hose to the gas panel, 1/4 in. ID, 9/16-18..., 14.4 mm in 10 frames; 4 more, 13.6 mm and less

## Camera check ([PR 266's `video_qa.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-260-20261113-2332/desktop-lpbf/cad/robotbuild/video_qa.py), [`out/video_qa.json`](out/video_qa.json))

| Chapter | Seconds | Jumps | Jumps a minute | Jump frames | Median run (s) | Runs under 2 s | Frames with camera motion | p95 camera speed (fw/s) | Result |
|---|---|---|---|---|---|---|---|---|---|
| Day 0: the orders go out | 44 | 3 | 4.1 | 0.2 % | 5.7 | 25 % | 2 % | 0.007 | pass |
| S1: optics bench | 50 | 5 | 6.0 | 0.7 % | 8.2 | 33 % | 57 % | 0.105 | pass |
| S2: box closed round the beam | 53 | 3 | 3.4 | 0.2 % | 9.0 | 0 % | 44 % | 0.084 | pass |
| FT-0: single tracks | 94 | 3 | 1.9 | 0.1 % | 14.4 | 0 % | 51 % | 0.122 | pass |
| FT-1: purge-box LPBF on the Ø40 | 74 | 5 | 4.0 | 0.2 % | 8.9 | 20 % | 41 % | 0.135 | pass |
| FT-1T3: the three-bar plate | 60 | 3 | 3.0 | 0.2 % | 10.8 | 0 % | 32 % | 0.074 | pass |
| FT-1's upgrade: the doser bridge | 24 | 4 | 10.0 | 0.6 % | 6.3 | 0 % | 66 % | 0.548 | FAIL: p95_speed_fw_s |
| FT-1V: the same cassette in a 12 in. vacuum cube, pump-purge | 200 | 6 | 1.8 | 0.1 % | 30.9 | 0 % | 62 % | 0.076 | pass |
| The step to the full machine (PR 266) | 44 | 1 | 1.4 | 0.1 % | 43.8 | 0 % | 16 % | 0.057 | pass |
| Milestones and spend | 24 | 1 | 2.5 | 0.1 % | 24.4 | 0 % | 0 % | 0.000 | pass |
| **Whole video** | 669 | 34 | 3.1 | 0.2 % | 9.5 | 11 % | 44 % | 0.097 | pass |

The whole video passes. **Chapter 6 fails the speed limit** (p95 0.548 frame widths a second against 0.143),
and not because of its camera. The camera makes one move there, from 5.4 s to 23.9 s, on a path sized to the limit.
The frames the check reads as fast (up to 3.7 frame widths a second) come at 14.9-20.0 s, while the slide carriage and
the heater supply's terminal blocks arrive, the bridge is laid, and the lid and the cabinet's door swing shut. Those
parts fill the frame, so the check's feature tracking takes their motion for the camera's (timed again on the 1080p
file: 154 of 723 frames over the limit, all from 13.1 s on).

## Narration ([`narration3.py`](narration3.py))

| Passage | Seconds | faster-whisper word match |
|---|---|---|
| 0 | 41.7 | 0.902 |
| 1 | 25.94 | 0.945 |
| 2 | 32.48 | 0.96 |
| 3 | 19.58 | 0.86 |
| 4 | 32.57 | 0.84 |
| 5 | 19.16 | 0.716 |
| 6 | 22.08 | 0.881 |
| 7 | 24.19 | 0.862 |
| 8 | 41.79 | 0.856 |
| 9 | 22.4 | 0.896 |

Kokoro (the same voice and settings as version 2.1), mixed at -16 LUFS with a peak of 0.99 and no clipping;
heard back with faster-whisper base.en ([`out/narration_check.json`](out/narration_check.json)). Most misses are numbers
written as words against digits, and names or homophones: doser/dozer, Zaber/zebra, recoater/recoder, weighed/wade,
brakes/breaks, bought/brought. The one real slip is in passage 5: "First bars" is heard as "It bars", as in version 2.1.

## Does every shot move? ([`motion_check.py`](motion_check.py), [`out/motion_check.json`](out/motion_check.json))

The 3-D picture (the left 1440 x 1080, without the panel) sampled 5 times a second in 160 x 120 gray; a sample
"changes" when its mean difference from the one before is over 0.5 gray levels.

| Chapter | Seconds | Samples that change (5 a second) | Longest still (s) |
|---|---|---|---|
| Day 0: the orders go out | 43.7 | 32 % | 18.6 |
| S1: optics bench | 50.0 | 80 % | 5.0 |
| S2: box closed round the beam | 53.4 | 81 % | 4.6 |
| FT-0: single tracks | 94.5 | 81 % | 13.6 |
| FT-1: purge-box LPBF on the Ø40 | 74.3 | 63 % | 12.8 |
| FT-1T3: the three-bar plate | 60.4 | 71 % | 10.6 |
| FT-1's upgrade: the doser bridge | 24.1 | 83 % | 2.4 |
| FT-1V: the same cassette in a 12 in. vacuum cube, pump-purge | 200.1 | 95 % | 3.2 |
| The step to the full machine (PR 266) | 43.8 | 22 % | 28.2 |
| Milestones and spend | 24.4 | 3 % | 21.0 |

Every assembly chapter changes through most of its length (63-95 % of samples). The long stills are the two cards
(Day 0's Gantt card, 18.6 s; the milestones, 21.0 s), chapter 8's final shot (28.2 s; it is static, and the drift before
it is the chapter's only camera move), and holds in chapters 3 and 4 (13.6 and 12.8 s; chapter 4's is its last 12.8 s,
on the finished well).

## How it was made

```bash
cd desktop-lpbf/fast-track/video/v3
export FT_VIDEO=/tmp/ft-video3 PYTHONHASHSEED=0      # DAL_VENDOR_CAD left at 1: the makers' electronics STEP files
python narration3.py tts                            # Kokoro passages; their lengths set each chapter's length
python motor_cable.py FT-1                          # chapter 4's motor cable at 9 hopper positions
FT_V2_EARLY_GL=1 LP_NUM_THREADS=2 python render3.py 3    # plan (cached per chapter), direct, draw; one chapter a process
FT_V2_SEQ=0 FT_V2_EARLY_GL=1 LP_NUM_THREADS=2 python render3.py 1   # chapter 1: planned forward
PRESET=veryfast THREADS=2 python compose3.py --seg 0 1 2 3 4 5 6 7 8 9   # one MP4 per chapter
python compose3.py --concat                         # joined: the MP4, chapters.txt, compose.json, stills, contact sheet
python narration3.py mix                            # each passage at its chapter's start; -16 LUFS
ffmpeg -i out/fast-track-progression-v3.mp4 -i out/narration.wav -c:v copy -c:a aac -b:a 128k -shortest out/fast-track-progression-v3-narrated.mp4
python narration3.py check                          # faster-whisper base.en back on the narration track
python video_qa.py out/fast-track-progression-v3-narrated.mp4 --compose-json out/qa_chapters.json --out out/video_qa.json
python fade_volume.py all                           # fade groups, parts and liters per chapter
python audit3.py 0 1 2 3 4 5 6 7 8 9                # the frame audit
python motion_check.py out/fast-track-progression-v3-narrated.mp4 out/qa_chapters.json out/motion_check.json
```

Each chapter ran in its own process with its own X display: three lanes on the 4-vCPU runner, each starting its own
Xvfb and waiting until `xdpyinfo` answered before any window opened (`xvfb-run -a` under load had failed to give a
display in an earlier run). `FT_V2_EARLY_GL=1` opens the render window before planning. Meshes, the decimated big
meshes and the plans are cached under `$FT_VIDEO/cache/` by the model's hash; the plans are also committed
([`out/plans/`](out/plans/)), so `render3.py N` with them in `$FT_VIDEO/cache/` skips the disassembly search.

**Two changes to the drawn meshes in this run (video code only; the model's hash is unchanged):**
- `story3._lay` subdivides a laid line to 16 mm edges (`FT_V3_LAY_EDGE`; the lay fix used 4 mm). trimesh's
  `subdivide_to_size` splits every edge of a face that has a long one, so a swept tube's long sliver triangles each
  became about 16,000: FT-1V's argon supply hose was 4.9 M of chapter 7's 14.7 M triangles, and drawing took 97 % of
  each frame (py-spy), at 0.7 frames a second. 16 mm is 16 times fewer, and the growing end stays within one
  triangle of its cut.
- `story3.meshes` decimates any part's mesh over 120k triangles to 120k (`FT_V3_TRI_CAP`; quadric, after merging
  its seams), cached per variant; the largest came out within 0.001 mm of its tessellation. The vibration motor's
  cable keeps its own mesh, since `motor_cable.py`'s frames need its vertices.

Chapter 7 then planned in 133 s from its cached plan (48 min the first time), directed in 1,027 s (1,585) and drew at
about 1.6 frames a second.

**Chapter 7 was drawn in two processes.** After the fix it still drew at 0.76 frames a second with the other lanes
running, so a second process drew it from frame 4300 (`FT_V3_RANGE=4300:99999 python render3.py 7`, into
`frames/ch7-from4300/`) while the first was stopped at frame 4306. The two read the same cached plan and directed the
same track (checked identical), and their frames were joined: 6,002 rows and 5,716 images, none missing.

**Composing:** `compose3.py` skips a folder whose name isn't a chapter number (the second draw's), and its panel takes
a swing's label as a string as well as a list (segments 4 and 5 failed on it the first time).

## Not done, or uncertain

- **Chapter 6 (the doser bridge):** 1 of 18 steps passes the visibility rule, and it fails the camera check's speed
  limit (see above). Its first camera move takes 18.5 s (5.4-23.9 s: a long path at the speed limit), so the camera
  is still on its way through every step. The second move, for the bridge laid at 15.8 s, can only start when the first
  ends, at the chapter's end. A cut to the group's camera, rather than a move of more than a few seconds, would fix
  both.
- **312 of the 630 steps fail the visibility rule** (157 only on a mating feature, 87 out of the frame, 68 hidden).
- **Close or see-through frames** on the contact sheet: in chapter 1 the hurrySCAN fills the frame and the picture is
  nearly blank; in chapter 2 the cabinet's door shows as its black gasket outline on white; in chapter 6 stacked
  ghosted surfaces blur together. These are the director's close or through-ghost cameras, and they are not fixed.
- **The contact sheet was checked after every frame was drawn, not before.** The time went to chapter 7's drawing
  speed.
- **More fades than version 2.1:** 302 groups, 623 parts and 73.5 L (version 2.1: 271, 591 and about 70 L), most in
  chapter 7 (148). There the gantry's cross-beam, the light port's ring and window, and the well block hold parts in.
- **The narration's slip:** passage 5's "First bars" is still heard as "It bars".
- **No lid swings in chapters 3 and 7** (see above).
- **Chapters 0 and 3 were drawn before two later changes and not drawn again.** They were drawn with the floor 900 mm
  below the bench top (now 914.4 mm, 36 in.) and with 4 mm lay edges (the same picture with more triangles). In
  chapter 3, the argon cylinder stand sits 14 mm into the drawn floor (its planner logged the overlap).
- **Holds that don't move:** a 13.6 s hold in chapter 3, and chapter 4's last 12.8 s, a static shot of the finished
  well. A slow orbit would fix them.
- **The lid swings through the beam tube's center halves** in chapters 4, 5, 6 (the frame audit, above). The fix is in `story3.HINGES`: lift the halves (and the thermocouples on them) up and away before the swing, and put them back after it.
