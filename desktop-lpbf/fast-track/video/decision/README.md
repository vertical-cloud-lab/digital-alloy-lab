# The fast track's decision video (PR 294)

A narrated video that compares the desktop LPBF fast track's options (the machine, the laser, how the made parts are
made, power and cooling in CB 154) on cost, dates, performance and risk. It ends with six configurations side by
side and a recommendation.

**Video:** https://youtu.be/kzvd8kmrozY (14:54, public, on the BYU Vertical Cloud Lab channel; uploaded 2026-12-12)

This is version 2. It replaces the first upload (`KZq7omeYP78`, 14:35), in which six statements were wrong, two of
them in ways that matter (configuration F's dates, and what a 120 V laser needs from the room): see
[Corrections in version 2](#corrections-in-version-2).

**Chapters**

- [0:00](https://youtu.be/kzvd8kmrozY?t=0) The decision
- [0:50](https://youtu.be/kzvd8kmrozY?t=50) The machine, stage by stage
- [3:03](https://youtu.be/kzvd8kmrozY?t=183) The laser
- [5:35](https://youtu.be/kzvd8kmrozY?t=335) Power and cooling in CB 154
- [6:32](https://youtu.be/kzvd8kmrozY?t=392) The made parts
- [8:23](https://youtu.be/kzvd8kmrozY?t=503) The schedule from a Monday order
- [9:23](https://youtu.be/kzvd8kmrozY?t=563) What the simulations show
- [11:09](https://youtu.be/kzvd8kmrozY?t=669) What is still open, and the risks
- [11:49](https://youtu.be/kzvd8kmrozY?t=709) Six configurations and the recommendation

## Version 3 (in progress, 2026-12-12)

Asked for on [PR 378](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/378#issuecomment-7648515558):
version 2's simulation chapter showed its charts with no tool, settings or references. Version 3 gives every chart
and simulation result in the video its tool and setup on screen (software and version, the model, mesh and its
check, loads and boundary conditions, materials and their sources, key settings), a reading guide (axes, units,
colors, the threshold it is judged against), a reference tag, and an "estimate" label on whatever the simulations
don't cover or rests on an assumed value. It also brings the content up to date: the plan is now FT-1 on 120 V with
IPG's 300 W YLR-300-AC ([`../../sourcing/2026-12-11-120v-lasers.md`](../../sourcing/2026-12-11-120v-lasers.md)), and
each configuration is named with its machine as well as its letter. This section is replaced by the finished
version's notes when it is uploaded.

## The six configurations, as the video shows them

A is the plan as written. B changes its parts route, C, D and E change B's laser, and F changes A's machine, so a
difference has one cause. Costs are low to high, to the nearest $500 (bought parts with the monitoring set, made
parts and stock, shop time at $65 an hour). First coupons are for an order on Monday, Dec 14, 2026, early to late
end.

| Configuration | Machine | Laser | Made parts | Cost | First coupons | cm³/h, Al / 316L | Three bars, with the dwell | Circuits, cooling | Oxygen, expected |
|---|---|---|---|---|---|---|---|---|---|
| **A** As written | FT-1 | used 400 W | machined at BYU | $42,500–67,500 | Jan 12 to Feb 5 | 13.7 / 9.7 | 5.6 h | 3, chiller | 100–1,000 ppm |
| **B** Flat and rush | FT-1 | used 400 W | flat, cut at rush | $44,000–62,500 | Jan 6 to Feb 3 | 13.7 / 9.7 | 5.6 h | 3, chiller | 100–1,000 ppm |
| **C** 200 W first | FT-1 | used 200 W | flat, cut at rush | $44,000–62,500 | Jan 6 to Feb 3 | 10.7 / 6.5 | 5.5 h | 3, chiller | 100–1,000 ppm |
| **D** 300 W on 120 V | FT-1 | used 300 W | flat, cut at rush | $44,500–62,000 | Jan 19 to Feb 8 (estimate) | 13.7 / 9.7 | 5.6 h | 2, no chiller | 100–1,000 ppm |
| **E** New 500 W | FT-1 | new 500 W | flat, cut at rush | $41,500–59,500 + the laser | by quote | 10–14 / 7–10 | 5.5–5.6 h | 3, chiller | 100–1,000 ppm |
| **F** Vacuum cube | FT-1V, vacuum cube | used 400 W | machined at BYU | $49,000–71,500 | Jan 20 to Feb 26 (estimate) | 13.7 / 9.7 | cubes only | 4, chiller | under 100 ppm |

The rate is the build rate while scanning. "Three bars" is the time for three tensile bars in AlSi10Mg with the dwell
that holds the plate within 10 K of 200 °C. "Circuits" counts what CB 154 has to provide: the laser's circuit, the
machine's 120 V outlet, one for a chiller, and for F one more for the vacuum pump. The oxygen column is the expected
level, not a simulation result.

- **A 120 V laser (C, D) still needs a 20 A circuit of its own.** CB 154 has six 120 V 20 A circuits, each assigned
  to an instrument, so the laser's is one of those if Facilities frees it, or a new single-pole circuit
  ([`../../day0/cb154-facility.md`](../../day0/cb154-facility.md); section 4 of
  [the 120 V sourcing report](../../sourcing/2026-12-11-120v-lasers.md)). That is a smaller job than the two-pole
  208/240 V circuit, not no job.
- **F's dates are an estimate on A's basis:** A's dates plus the 5 to 15 working days by which FT-1V's first coupons
  follow FT-1's in `fast_track.py`'s schedule, with the cube ordered on the order day (`configs.cube_extra_wd()`).
  That matches F's cost, which is for FT-1V built instead of FT-1. In the mock order schedule
  ([`../../orders/out/stages.csv`](../../orders/out/stages.csv)) the cube is ordered only after FT-0's oxygen log,
  and first coupons in the cube then come Feb 5 to Apr 5; the chart's note gives those dates too.

**Recommendation: B.** Build FT-0 and grow it into FT-1 (the Ø40 bed first, the three-bar bed after its gas check),
have the flat parts cut at OSH Cut's Priority Rush, and put two people in the shop for the first two weeks. Buy the
planned used 400 W laser if its seller confirms it and circuit 1PA-3,5 is free. If either answer is no, switch to
**C**: the 200 W laser on 120 V, which builds three bars just as fast once the dwell is counted. Ask IPG to quote
the air-cooled YLR-300-AC as the laser to keep.

A different choice wins if:

| If | Then |
|---|---|
| circuit 1PA-3,5 is not free, or the 400 W unit is gone | C: the 200 W on 120 V |
| first coupons can wait 10 to 12 weeks for a new laser, with no chiller and no two-pole circuit | D: the air-cooled 300 W |
| a new laser with a warranty matters most | E: quote a PRC-made 500 W |
| oxygen must stay under 100 ppm from the first build | F: the vacuum cube |
| the shop has two people and no outside budget | A: machine every piece at BYU, about a week later |

The full table, with what sets each date, the payment route and the main risk, is
[`out/configurations.md`](out/configurations.md). Every number the video states is in
[`out/inputs.md`](out/inputs.md) with its status and its source.

## What the numbers rest on

Nothing has been built or measured. Every number is a model result, a hand calculation, a quote or a listing.

- **The final simulations** ([`../../analysis/out/configurations/`](../../analysis/out/configurations/README.md),
  PR 377, `f27181c4`). The video shows four findings as that run states them:
  1. The plate's cooling, not the laser, sets the build time. Holding the plate within 10 K, three bars take about
     5.6 h with any laser, the 200 W included, and up to 11.2 h if the plate absorbs 60 % of the beam.
  2. The frame is under its 60 Hz minimum: 48.7 Hz as drawn (48.6 Hz with the flat-stacked head mount), 43.1 Hz
     with everything the head carries, 55.4 Hz with two more diagonals on thick foot plates, and 61.5 Hz only with
     the feet held rigid.
  3. The three-bar bed's peak gas shear is not settled: 0.106 to 0.142 Pa over the meshes run, against 0.053 to
     0.118 Pa where loose powder can start to lift. The video says so in the slide's title and gives no error
     estimate.
  4. The Ø40 hopper drops 90 layers' worth of powder a stroke as drawn. The fix (a 1.5 mm slot or a shutter) is not
     simulated.
- **The simulation chapter's charts are redrawn** from that run's tables with this folder's chart code, because the
  run's own plots have tick, legend and note text under the video's 24 pt floor. `figs_sims.py` reads
  `configurations.csv`, `gas/convergence.csv` and `struct/README.md`.
- **Quoted or listed on 2026-12-11:** laser prices (the three sourcing reports in [`../../sourcing/`](../../sourcing/)),
  the OSH Cut, SendCutSend and JLCCNC carts ([`../../quotes/`](../../quotes/README.md)), and Xometry's final quotes
  ([`../../fab/out/xometry/tables.md`](../../fab/out/xometry/tables.md): 74 of 76 pieces priced; $17,000 when each
  piece is bought only where it arrives by its need date).
- **Still estimates:** every 316L number; the share of the beam the plate absorbs (30 to 60 %); a new 300 W laser's
  lead time (10 to 12 weeks); the chiller's price ($1,000 to $2,500); the vacuum cube's oxygen level; the PRC
  lasers' price, duty and lead time; the approvals' turnaround; D's shipping time; and F's dates.

## How it is built

Everything reads the repository's files, so a new number changes the slide, the chart and the narration together.

```bash
cd desktop-lpbf/fast-track/video/decision
/tmp/venv/bin/python data/build_data.py          # data/*.csv from parts.csv, fast_track.py, fab/, flat/, quotes/, sourcing/
/tmp/venv/bin/python configs.py                  # out/configurations*.md and .csv
xvfb-run -a /tmp/venv/bin/python anim/anim.py ft1 # one assembly clip -> /tmp/dv/anim/ft1.mp4, anim/out/ft1.json (ft0, t3, ft1v too)
/tmp/venv/bin/python narrate.py tts               # Kokoro-82M, voice af_heart: one cached WAV per passage
/tmp/venv/bin/python narrate.py check             # every passage heard back by faster-whisper
/tmp/venv/bin/python compose.py video             # /tmp/dv/out/decision.mp4, out/timeline.json, out/chapters.txt
/tmp/venv/bin/python describe.py                  # out/title.txt and out/description.txt for YouTube
/tmp/venv/bin/python final_checks.py              # out/final_checks.json: loudness, black frames, the whole track heard back
/tmp/venv/bin/python qa_report.py                 # out/qa.md
```

The camera gate is PR 266's `desktop-lpbf/cad/robotbuild/video_qa.py` (on `claude/issue-260-20261113-2332`), run as
`video_qa.py /tmp/dv/out/decision.mp4 --chapters out/chapters.txt --out out/video_qa.json`.

The video file and the narration audio are not committed. The clips' MP4s are in [`anim/out/`](anim/out/); FT-1V's
is a smaller re-encode of the one the video uses.

| File | What it does |
|---|---|
| `story.py` | the storyboard: one message a slide, stated by its title, and the narration |
| `facts.py`, `figs.py`, `figs_process.py`, `figs_sims.py`, `configs.py` | every number, chart argument and table, read from `data/` and the simulation run's tables |
| `data/build_data.py` | the configuration tables in `data/`, each row with its source and status |
| `theme.py`, `slides.py`, `charts.py` | the look: 1920 x 1080, a 180 px title band, text never under 34 px (24.5 pt; a point here is 1/72 in at 100 px to the inch), the dataviz skill's palette |
| `anim/anim.py`, `anim/clips.py` | assembly clips after `.github/skills/assembly-animation`: collision-checked paths, occluders at 20 % opacity, section cuts, one visibility-scored camera per run of steps |
| `evidence/` | the listing, quote, model and analysis pictures the slides show, cropped with no seller contact details ([`evidence/README.md`](evidence/README.md)); `flat_dxf.py` draws the flat study's 55 laser-cut layers at one scale |
| `narrate.py`, `compose.py` | narration and the final H.264 + AAC MP4 |
| `describe.py`, `final_checks.py`, `qa_report.py` | the YouTube description, the checks on the finished file, and the QA table |

## QA

[`out/qa.md`](out/qa.md) has every number: the smallest text drawn, the narration heard back, each clip's measured
visibility per joint (need: the group 0.70 visible, each mate's mating feature 0.90), PR 266's `video_qa.py` camera
gate on the final file, its loudness, and the whole track heard back.

- **Text:** 374 strings drawn; the smallest body text is 34 px (24.5 pt) and the smallest title 48 px (34.6 pt), at 1920 x 1080.
- **Narration:** 63 passages, each heard back by faster-whisper (median word match 0.95; the low ones are spellings such as "FT 0"). The whole final track heard back end to end matches the script at 0.95, and every difference of four words or more is a spelling.
- **Sound:** -16.3 LUFS integrated, true peak -0.9 dBFS.
- **Camera gate:** passes in every chapter (0.1 jumps a minute over the whole video; the fastest chapter's 95th-percentile camera speed is 0.01 frame widths a second against a limit of 0.143).
- **Assembly clips.** The active part is at least 89.6 % visible at every one of the 16 joints (need 70 %). A mating feature was measured at 8 of them, and the 90 % need is **met at 0 of those 8** when all of a feature's points are counted, and at 2 (`ft0-1`, `ft1v-1`) when only the points facing the camera are counted. Most of the shortfall is the section cut: points on the half that is cut away count as hidden. At `t3-5` the measure finds three mates (any part within 2 mm of the hopper group): the recoater's two cables (12 % and 0 % on the facing measure) and the well block (50 %).

  | Clip | Steps, length | Active part visible at its joint (need 70 %) | Mating features visible (need 90 %) | Moving frames with parts passing through each other |
  |---|---|---|---|---|
  | FT-0 | 4, 24.3 s | 98.6 % to 100.0 % | 0 of 2 steps with a feature meet it: `ft0-1` 71 % (100 % facing); `ft0-2` 40 % (88 % facing) | 0 of 148 |
  | FT-1 | 5, 24.6 s | 95.6 % to 100.0 % | 0 of 2 steps with a feature meet it: `ft1-2` 35 % (80 % facing); `ft1-5` 75 % (75 % facing) | 0 of 148 |
  | FT-1T3 | 5, 25.5 s | 96.5 % to 100.0 % | 0 of 2 steps with a feature meet it: `t3-4` 41 % (89 % facing); `t3-5` 0 % (0 % facing) | 0 of 98 |
  | FT-1V | 2, 18.2 s | 89.6 % to 94.6 % | 0 of 2 steps with a feature meet it: `ft1v-1` 71 % (92 % facing); `ft1v-2` 57 % (86 % facing) | 0 of 98 |

- **What the clips do not show:** the hopper fades in at its place in FT-1 and FT-1T3 (no clear way in was found under the lid); FT-1's clip clamps the rod-end block before the stage comes in, where the model's order of work has the stage first; tubes, leads and cables fade in at the end of each clip.

## Corrections in version 2

The first upload (`KZq7omeYP78`, 2026-12-12 03:05 UTC, 14:35) was checked against its sources after it went up.
Version 2 corrects six statements. None changes the recommendation.

| What the first upload said | What the sources say | What changed |
|---|---|---|
| Configuration F's first coupons come Feb 5 to Apr 5, "about a month later" | Those are the mock order schedule's dates, where the cube is ordered only after FT-0's oxygen log. F's cost is for FT-1V built instead of FT-1. On that basis `fast_track.py`'s schedule puts it 5 to 15 working days after A: Jan 20 to Feb 26, an estimate | the date chart, its note and narration, the table, the description |
| The 120 V lasers need "no new circuit" and "no electrical work" | A 120 V laser needs a 20 A circuit of its own, and CB 154's six are each assigned to an instrument. One must be freed, or a single-pole circuit added | the 120 V laser slide's title, the CB 154 slide, the cooling table's note, four narration passages, the Monday list |
| "Configurations A to D all come to about $44,000 to $62,500" | A is $42,500 to $67,500 | the cost chart's narration |
| "Only the vacuum cube adds $5,000 or more" | A's high end is also $5,000 over B's. The cube costs $5,000 to $9,000 more than B | the cost chart's title and narration |
| The three PRC lasers "run on 220 volts" | one states 220 V, one 230 V ± 10 %, and one states no mains | the clause is dropped from the narration |
| "B is the base, and each other one changes one thing" | F differs from B in the machine and in the parts route. It changes one thing in A | the configuration table's title and narration |

The first upload stays public until someone with the channel's login sets it to private: the upload token cannot
change a video's privacy.
