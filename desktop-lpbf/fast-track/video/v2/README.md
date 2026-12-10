# The fast-track progression video, version 2

For [issue #363](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/363), items 3-6. The merged model of
this branch (PR 294 with the eight PRs merged; see the PR) grows S1 -> S2 -> FT-0 -> FT-1 -> FT-1T3 -> FT-1V on the
bench as the boxes of the mock order schedule ([`../../orders/`](../../orders/)) arrive, shows the doser line as FT-1's
planned upgrade, and then steps to the full machine (PR 266). Calendar, stage bars, what has been bought so far and
the part going in are on screen in every frame. It supersedes version 1 ([`../README.md`](../README.md),
https://youtu.be/kdaj7jzdJyI).

**On YouTube: https://youtu.be/HzcOsAJ6Els** (public, subscribers not notified; uploaded 2026-12-10). For the playlist "Desktop LPBF printer: design and build animation" it goes beside version 1 (kdaj7jzdJyI) and PR 266's robot-build videos (ZGwjNoBWEmw, 13vLrdFv0to, 54KqThbeVOg, X_4BOucR8GU, O9lfApf5Cu4; lZLwp2oRw0w is unlisted). One video, not two: the full machine's chapter is 44 s of the 10:39.

**Video:** [`out/fast-track-progression-v2-narrated.mp4`](out/fast-track-progression-v2-narrated.mp4): 10:38 (638.6 s, 19,157 frames at 30 fps), 1920 x 1080, H.264 with AAC narration, 21.8 MB. Chapter list: [`out/chapters.txt`](out/chapters.txt); four frames of every chapter: [`../../img/video-v2/contact-sheet.jpg`](../../img/video-v2/contact-sheet.jpg); one still per chapter: [`../../img/video-v2/`](../../img/video-v2/); what went in: [`out/compose.json`](out/compose.json).

**Model shown: the merged model as committed here.** `cad/ft_model.py` and its vendor libraries hash to
`b549db622d1f` (a blake2b hash of every `.py` under `cad/`), the code of commit 85ef3962 (the clash fixes) and of every
later commit on this branch, which changed outputs only. The meshes are cached under that key, so every chapter shows
the same model. Chapter 6 adds the doser of `cad/ft_doser.py` (`ft_model.build("FT-1", bed="t3", doser=True)`), and
chapter 8 adds PR 266's `desktop-lpbf/cad/lpbf_model.py` (`build(include_context=True)`, 120 parts).

**The calendar and the money are the mock order schedule's** ([`../../orders/out/`](../../orders/out/)): every order
is placed on Mon 2026-12-14 (a purchase order goes out after BYU's processing), 43 boxes arrive from Dec 14 to Jan 22 (33 on PCards, 6 on eBay, 3 on purchase orders, the
lab's own PC), and the stages start when their boxes are in and their shop days are done. Each box shows its cost and
the running total, rounded to the nearest $500, early and late. The panel's footer says these are lead times, not real
orders.

## Chapters

| Start | Chapter | Length | Fixed cameras (s) | Groups moved on checked paths (in and out) | Fade in | Fade out |
|---|---|---|---|---|---|---|
| 0:00 | 0 Day 0: the orders go out | 41.4 s | room 12.0, staging 29.4 | 0 | 0 | 0 |
| 0:41 | 1 S1: optics bench | 47.4 s | staging 4.7, optics 33.2, target 9.5 | 36 | 7 | 0 |
| 1:28 | 2 S2: box closed round the beam | 84.8 s | staging 2.7, box 73.1, box 9.0 | 51 | 46 | 5 |
| 2:53 | 3 FT-0: single tracks | 95.8 s | staging 8.3, core 72.9, well 14.5 | 69 | 140 | 11 |
| 4:29 | 4 FT-1: purge-box LPBF on the Ø40 | 107.0 s | staging 5.3, core 74.0, well 27.7 | 57 | 47 | 6 |
| 6:16 | 5 FT-1T3: the three-bar plate | 80.7 s | staging 5.7, core 64.0, well (T3) 10.9 | 12 | 46 | 35 |
| 7:36 | 6 FT-1's planned upgrade: the doser bridge | 20.5 s | well (T3) 20.5 | 1 | 9 | 9 |
| 7:57 | 7 FT-1V: the same cassette in a 12 in. vacuum cube, pump-purge | 92.8 s | staging 4.4, cube 81.9, cube 6.5 | 33 | 234 | 176 |
| 9:30 | 8 The step to the full machine (PR 266) | 43.8 s | full machine 8.0, drift 8.0, full machine, right 27.8 | 1 | 0 | 0 |
| 10:14 | 9 Milestones and spend | 24.6 s | room 24.6 | 0 | 0 | 0 |

23 shots: median 14.5 s, shortest 2.7 s. Over the video: 260 groups moved on checked paths, 84 box moves (arriving, unpacking), 529 groups faded in and 242 faded out.

## What is drawn, and what is an estimate

- **Parts come in along checked paths, or fade in and say so.** For each group of parts (a part and whatever it is
  fastened into, joined by part id and by at-rest overlap; cables on their own) the planner tries straight legs in
  from above, the front, the sides and the back at nine heights, samples each leg every 25 mm and then every 2 mm, and
  checks every sample against everything already drawn with python-fcl (the mover shrunk 0.3 mm, 1.5 mm depth limit,
  designed contacts allowed by name) before anything is drawn ([`story2.py`](story2.py)'s `plan2`, on version 1's
  [`../plan.py`](../plan.py) and [`../collide.py`](../collide.py)). A group with no clear path fades in (or out) in
  place, and the panel says "fading in (no clear path)". **Most groups did not get a path.** Over chapters 1-8, 183 groups went in and 77 came out
  along checked paths, and 84 box moves (arriving, unpacking) were checked the same way. But 180 groups faded in and
  105 faded out because the planner found no clear straight path, and 349 faded in and 137 faded out unplanned because
  their chapter's planning budget was spent (chapter 3: 115 in; chapter 7: 234 in, 137 out; the budget,
  `FT_V2_BUDGET`, was 180 s, set so the video could finish within this job). The panel names every fade and says which
  kind it is. Where the planner finds no path, the cause is mostly the order parts go in: small parts that mount on a
  bigger one are placed before it (the dump banjos before the Saginaw box), parts inside an enclosure come after its
  lid or door is closed (the box's internals, the control cabinet's supplies and relays under its wiring ducts), and
  tubes come after the fittings at both ends. Chapter 7 fades almost everything: every part inside the closed vacuum
  cube tries every approach and fails, and the budget then fades the rest.
- **The end of every chapter is the model's next state.** `verify_end` compares the drawn scene with
  `ft_model.build(state, bed)`: every part within 0.6 mm of its place (the stages' own axes free), nothing drawn twice,
  nothing extra. Chapters 1-7: 0 problems (chapter 8 sets the full machine beside FT-1V and is not compared).
- **Boxes:** one per vendor order of [`../../orders/out/boxes.csv`](../../orders/out/boxes.csv), sized a little bigger
  than the largest part it carries (capped at 520 x 520 x 420 mm), stacked by stage in a staging area right of the
  bench. Each drops in on its arrival day with its cost and the running total on the panel; a stage's boxes are lifted
  off (checked paths) before its parts go in.
- **Speeds** (labeled in the panel): parts carried at 1.5 m/s and set down at 90 mm/s (an assembly time-lapse; the
  shop days come from the schedule, not from these motions); the FT-0 tracks slowed to about 9 s; FT-1's layer in real
  time (dose 0.15 s, spread, return, scan), then the time-lapse. The pulse-and-brake dose (#355's finding, now in
  `ftctl`): the vibrator runs 0.15 s at the stroke's start and the relay brakes it.
- **Scan vectors are the process programs'** ([`../../process/README.md`](../../process/README.md)), read with
  `ftctl/scanprog.py` and timed as the RTC would mark them, as in version 1: chapter 3 draws the 25 single tracks of
  `rung2_single_tracks.npz`; chapter 4 draws layer 1 of `build_first_coupons_15mm.npz` in real time, then its coupons
  grow 500 layers of 30 um. Chapter 5's hatch on the three-bar plate (three 11 mm tensile-bar blanks) is drawn by the
  video, labeled as such: there is no process program for the T3 plate yet.
- **Chapter 6, the doser line, is a planned upgrade**, drawn see-through (opacity at most 0.6): `ft_doser.py`'s post,
  bridge and slide on the T3 deck, from #354's recommendation, with the hopper as the fallback. Its parts are not in
  the mock schedule's boxes.
- **Chapter 8, the full machine,** is PR 266's `lpbf_model.py` (120 parts) set on the floor beside FT-1V and brought
  in as one group. Parts whose jobs FT-1's purchases already do are painted orange (name matches: the laser source,
  fiber, collimator, scan head, f-theta lens, scan controller, O2 analyzer and sample line, safety relay, e-stop, key
  switch, emission lamp, door switch, stack light, layer camera, supervisor PC, chiller). Its schedule is
  `desktop-lpbf/robot-build/lead-times.md`'s: with a used laser chain about 10-11.5 weeks to an assembled machine, a new
  laser 12-15 weeks to arrive and 13-16 to assemble, 287 shop hours, outside honing 3-6 weeks, and two safety switches
  at 19-27 weeks unless swapped; the chapter dates it from FT-1V's finish. Its BOM is $70,500-154,000 (PR 266).
- **Charts** (chapter 0's Gantt chart, the panel's stage bars and chapter 9's summary): one series each, one hue
  (`#338ced`, checked against the panel color `#1f2a36` with the dataviz skill's palette validator), every bar labeled.

## Frame audit ([`audit2.py`](audit2.py), [`out/audit.json`](out/audit.json))

| Chapter | Drawn frames | Moving parts | Pairs deeper than allowed, moving | At rest (the model's own overlaps) | Rigid (move together) |
|---|---|---|---|---|---|
| 0 | 211 | 56 | 0 | 0 | 0 |
| 1 | 683 | 150 | 0 | 0 | 8 |
| 2 | 1122 | 115 | 3 | 0 | 1 |
| 3 | 1351 | 273 | 1 | 0 | 1 |
| 4 | 1493 | 148 | 5 | 2 | 6 |
| 5 | 1132 | 121 | 2 | 1 | 0 |
| 6 | 210 | 19 | 0 | 0 | 0 |
| 7 | 1285 | 462 | 0 | 0 | 0 |
| 8 | 269 | 120 | 0 | 0 | 38 |
| 9 | 1 | 0 | 0 | 0 | 0 |

- ch2: E-stop, 40 mm mushroom (3 NC), IDEC XW1E-BV403M-R [screws] / Bench top: 17.7 mm, 4 drawn frames (902-908)
- ch2: Key switch, 2 position, IDEC HW1K-2PB11 [cylinder, screws] / Key switch, 2 position, IDEC HW1K-2PB11 [blocks]: 11.6 mm, 1 drawn frames (804-804)
- ch2: RESET push button (blue), IDEC HW1B-M1F10-S [button, blocks] / RESET push button (blue), IDEC HW1B-M1F10-S [screws]: 10.1 mm, 5 drawn frames (876-886)
- ch3: Field terminals, DN-T12-A [blocks] / Field terminals, DN-T12-A [screws]: 10.9 mm, 5 drawn frames (556-564)
- ch4: Zaber X-VSR20A-E01 piston stage / X-VSR20A platform: 46.9 mm, 70 drawn frames (2938-3076)
- ch4: Vibration motor cable, Kabeltronik PURtronic Highflex 2 x 0.14 mm2, rolling loop (M3) / Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body): 24.2 mm, 115 drawn frames (2406-2644)
- ch4: Field terminals, DN-T12-A [blocks] / Field terminals, DN-T12-A [screws]: 10.1 mm, 6 drawn frames (422-432)
- ch4: Vibration motor cable, Kabeltronik PURtronic Highflex 2 x 0.14 mm2, rolling loop (M3) / Well-block heater and TC leads: 5.1 mm, 11 drawn frames (2408-2636)
- ch4: Recoater M8 data and power cable, Ø4.5 PUR (Murrelektronik 7000-08101) / Vibration motor cable, Kabeltronik PURtronic Highflex 2 x 0.14 mm2, rolling loop (M3): 3.9 mm, 8 drawn frames (2398-2666)
- ch5: X-VSR20A platform / Zaber X-VSR20A-E01 piston stage: 42.2 mm, 37 drawn frames (2214-2286)
- ch5: HRP-600-24 heater supply (24 V 27 A) [case] / HRP-600-24 heater supply (24 V 27 A) [label]: 26.6 mm, 8 drawn frames (1846-1860)

## Camera check ([PR 266's `video_qa.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-260-20261113-2332/desktop-lpbf/cad/robotbuild/video_qa.py), [`out/video_qa.json`](out/video_qa.json))

On the narrated MP4's pixels (320 x 180 grey, picture area only). Limits: at most 10 jumps a minute, at most 3 % jump frames, median steady run at least 4 s (where a chapter has more than one jump), at most 15 % of runs under 2 s (where it has six or more), 95th-percentile camera speed at most 1/7 frame width per second.

| Chapter | Seconds | Jumps | Jumps a minute | Jump frames | Median run (s) | Runs under 2 s | Frames with camera motion | p95 camera speed (fw/s) | Result |
|---|---|---|---|---|---|---|---|---|---|
| Day 0: the orders go out | 41 | 3 | 4.4 | 0.2 % | 5.7 | 25 % | 4 % | 0.014 | pass |
| S1: optics bench | 47 | 2 | 2.6 | 0.1 % | 8.7 | 0 % | 2 % | 0.009 | pass |
| S2: box closed round the beam | 85 | 2 | 1.4 | 0.1 % | 2.7 | 33 % | 0 % | 0.001 | FAIL: median_run_s |
| FT-0: single tracks | 96 | 3 | 1.9 | 0.1 % | 11.2 | 25 % | 0 % | 0.001 | pass |
| FT-1: purge-box LPBF on the Ø40 | 107 | 3 | 1.7 | 0.1 % | 16.3 | 25 % | 0 % | 0.003 | pass |
| FT-1T3: the three-bar plate | 80 | 3 | 2.2 | 0.1 % | 7.8 | 25 % | 0 % | 0.000 | pass |
| FT-1's planned upgrade: the doser bridge | 21 | 0 | 0.0 | 0.0 % | 21.0 | 0 % | 0 % | 0.000 | pass |
| FT-1V: the same cassette in a 12 in. vacuum cube, pump-purge | 93 | 2 | 1.3 | 0.1 % | 4.4 | 33 % | 0 % | 0.001 | pass |
| The step to the full machine (PR 266) | 44 | 1 | 1.4 | 0.1 % | 22.0 | 50 % | 16 % | 0.058 | pass |
| Milestones and spend | 25 | 1 | 2.4 | 0.1 % | 12.3 | 50 % | 0 % | 0.000 | pass |
| **Whole video** | 639 | 20 | 1.9 | 0.1 % | 24.5 | 5 % | 2 % | 0.003 | pass |

The whole video and nine chapters pass. **Chapter 2 fails the median-run limit** (2.7 s against 4 s): it opens on a 2.7 s staging shot (four boxes unpacked) before the box shot, and `chapters.txt` rounds each start down to whole seconds, so its window also opens on a sliver of chapter 1. The fix is a longer staging shot, or none, in `story2.py`'s `stage_chapter`. The full machine's 8 s drift is the only camera move (chapter 8: 16 % of its frames move; p95 0.058 frame widths a second, under the 1/7 limit).

## Narration ([`narration2.py`](narration2.py))

Ten passages, one a chapter, written from the same CSVs as the panel ([`out/narration.json`](out/narration.json)), spoken by Kokoro-82M (kokoro-onnx, voice `af_heart`, speed 0.96; Apache-2.0 weights; a stock voice, no clone), each leveled to -18 dB RMS and placed 1.2 s after its chapter's first frame; the track is normalized to -16 LUFS ([`out/narration_mix.json`](out/narration_mix.json)). Each chapter is held until its passage ends. Heard back with faster-whisper `base.en` (int8, CPU): the word match below is difflib's ratio between the words written and the words heard ([`out/narration_check.json`](out/narration_check.json)); the misses are numbers written out against digits, names ("Zaber" heard as "zebra", "doser" as "dozer") and the state names.

| Passage | Seconds | faster-whisper word match |
|---|---|---|
| 0 | 39.4 | 0.904 |
| 1 | 21.6 | 0.903 |
| 2 | 17.4 | 0.918 |
| 3 | 19.6 | 0.88 |
| 4 | 32.6 | 0.84 |
| 5 | 18.8 | 0.752 |
| 6 | 18.5 | 0.887 |
| 7 | 24.5 | 0.878 |
| 8 | 41.8 | 0.856 |
| 9 | 22.6 | 0.898 |

## How it was made

```bash
cd desktop-lpbf/fast-track/video/v2
export FT_VIDEO=/tmp/ft-video2 DAL_VENDOR_CAD=0
python ../../orders/mock_orders.py                 # the schedule the video reads (orders/out/)
python narration2.py tts                           # Kokoro passages; their lengths set each chapter's length
xvfb-run -a python render2.py 0 1 2 3 4 5 6 7 8 9  # plan, check and draw each chapter (frames under $FT_VIDEO)
python audit2.py                                   # the frame audit
python compose2.py --seg 0 1 2 3 4 5 6 7 8 9      # one MP4 per chapter (can run as chapters finish, in parallel)
python compose2.py --concat                        # joined: the MP4, chapters.txt, compose.json, stills, contact sheet
python narration2.py mix                           # place each passage at its chapter's start; -16 LUFS
ffmpeg -i out/fast-track-progression-v2.mp4 -i out/narration.wav -c:v copy -c:a aac -b:a 128k -shortest out/fast-track-progression-v2-narrated.mp4
python narration2.py check                         # faster-whisper base.en back on the narration track
python video_qa.py out/fast-track-progression-v2-narrated.mp4 --chapters out/chapters.txt --out out/video_qa.json
```

The engine is version 1's ([`../engine.py`](../engine.py), [`../scene.py`](../scene.py), [`../scan.py`](../scan.py),
[`../render.py`](../render.py)), unchanged; `story2.py` writes the chapters on it and `render2.py`, `audit2.py` and
`compose2.py` are version 1's with the v2 story and panel. Meshes are cached under `$FT_VIDEO/cache/` by the model's
hash (`FT_V2_ANYCACHE=1` reuses the newest cache when the code has moved on). The chapters were rendered in parallel,
in separate processes on separate X displays (`xvfb-run -n N`), with `FT_V2_EARLY_GL=1` (the render window opened before planning) and, for chapters 3 and 7, `FT_V2_BUDGET=180`; the composition used `PRESET=veryfast`. pyloudnorm warned of possible clipped samples when the narration track was brought to -16 LUFS. Planning is not bit-for-bit repeatable: Python's
string hashing changes the order some groups are tried in from run to run (set `PYTHONHASHSEED` to pin it).

## Not done, or uncertain

- **Checked paths for every part** (issue #363 item 4): see the fades above. To resume, in `story2.py`: re-queue a group
  that fails ahead of the groups placed earlier in the same run that block it (the `SWAP` code, made cheaper: it re-planned
  everything after the swap, O(n^2)); put lids, doors and wiring ducts last; route tubes along their own axis; then
  `FT_V2_BUDGET=0 xvfb-run -a python render2.py 2 3 4 5 7` and the steps above. Planning chapter 7 without a budget ran
  17 minutes without finishing.
- **The frame audit's moving pairs** (table above): the X-VSR20A's platform travels into its stage body (chapters 4 and
  5: the merged model draws the stage as a solid envelope); the vibration motor's cable moves rigidly with the hopper
  through the box wall (chapter 4: a rigid cable where the real one flexes); sub-parts of one device (the DN-T12-A
  terminals and their screws, the HRP-600-24's case and label, the IDEC key switch and RESET button) go in separately
  and pass into each other; and the E-stop's screws pass into the bench top (chapter 2). None is fixed here.
- **Not reproducible bit for bit:** planning order depends on Python's string hashing, and chapters 3 and 7 depend on
  the planning budget and the machine's speed.
- **The schedule's boxes predate two late changes:** `orders/` was run before the dump glands (E8) and the KF25 elbow
  were added, so neither is in a box (each well under $500).
- **The Hugging Face copy:** this job has no Hugging Face token. The video is on YouTube and in this folder.
