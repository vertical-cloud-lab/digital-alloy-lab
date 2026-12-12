# The fast track's decision video (PR 294)

A narrated video that compares the desktop LPBF fast track's options (the machine, the laser, how the made parts are
made, power and cooling in CB 154) on cost, dates, performance and risk. It ends with six configurations side by
side and a recommendation.

**Video:** https://youtu.be/oSsRTbREyzc (28:39, public, on the BYU Vertical Cloud Lab channel; uploaded 2026-12-12)

This is version 3.1. It supersedes [version 2](https://youtu.be/kzvd8kmrozY) (14:54), which showed its charts with no
tool, settings or references, and which recommended B: FT-1 with the used 400 W laser on 208/240 V. It also corrects
[version 3](https://youtu.be/JgtzrobaLdU) (26:55), uploaded earlier the same day; see
[Corrections in version 3.1](#corrections-in-version-31).

**Chapters**

- [0:00](https://youtu.be/oSsRTbREyzc?t=0) The decision
- [1:34](https://youtu.be/oSsRTbREyzc?t=94) The machine, stage by stage
- [4:15](https://youtu.be/oSsRTbREyzc?t=255) The laser
- [9:06](https://youtu.be/oSsRTbREyzc?t=546) Power and cooling in CB 154
- [10:20](https://youtu.be/oSsRTbREyzc?t=620) The made parts
- [12:46](https://youtu.be/oSsRTbREyzc?t=766) The schedule from a Monday order
- [14:29](https://youtu.be/oSsRTbREyzc?t=869) What the simulations show
- [21:20](https://youtu.be/oSsRTbREyzc?t=1280) What is still open, and the risks
- [22:11](https://youtu.be/oSsRTbREyzc?t=1331) Six configurations and the recommendation

## Version 3

Asked for on [PR 378](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/378#issuecomment-7648515558), with
[a follow-up](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/378#issuecomment-7648590723) on naming
each configuration's machine.

- **Every chart is explained and sourced.** Beside each chart, a panel gives the tool and its setup (software and
  version, the model and what it simplifies, mesh and its check, loads and boundary conditions, materials and their
  sources, key settings), then how to read it (axes, units, colors, the threshold it is judged against). Under it, a
  source line names the file. A yellow tag marks every value that is an estimate. `methods.py` holds the panels, each
  line commented with the file and section it comes from. Crowded panels are split into states that follow the
  narration, so no text shrinks below 34 px (24.5 pt).
- **The simulation chapter** grows from 1:46 to 6:51 (6:36 in version 3): an introduction naming the five models (the repo's own
  thermal FE code, CalculiX 2.21, OpenFOAM v2406 with simpleFoam and k-ω SST, the run's droplet tracker, and PR 355's
  LAMMPS DEM), then one slide a result, each with its setup, check and reading guide.
- **The plan is D:** FT-1 on 120 V with IPG's air-cooled 300 W YLR-300-AC and flat parts at rush
  ([`../../sourcing/2026-12-11-120v-lasers.md`](../../sourcing/2026-12-11-120v-lasers.md) section 8). Every
  configuration is named with its machine as well as its letter, and every render or result with its stage.
- **New slides:** how to read the charts; the all-in cost of a lean FT-1 from [`../../lean/`](../../lean/README.md),
  merged after version 2; and, since the Pareto study (issues 386–394) had not merged at the render, a slide saying
  it is coming.
- **Checked against the sources** before the render: see [Corrections in version 3](#corrections-in-version-3).
  Checked again after it went up, which led to version 3.1: see
  [Corrections in version 3.1](#corrections-in-version-31).
- **The description** has the chapters and a sources list: every file the video draws on, linked at a commit, and
  the papers and data sheets its inputs come from. [`out/sources.md`](out/sources.md) lists each slide's sources.
- **Contact sheet:** [`out/contact-charts.md`](out/contact-charts.md) shows a still of every chart slide's panel
  states, pulled from the finished video, with a check that each has its tool and setup, a reading guide and a
  source.

## The six configurations, as the video shows them

Each configuration is named by its machine as well as its letter (Sterling's
[follow-up](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/378#issuecomment-7648590723)). B changes A's
parts route, C, D and E change B's laser, and F changes A's machine, so a difference has one cause. Costs are low to
high, to the nearest $500 (bought parts with the monitoring set, made parts and stock, shop time at $65 an hour from
the low to the expected hours).
First coupons are for an order on Monday, Dec 14, 2026, early to late end.

| Configuration | Machine | Laser | Made parts | Cost | First coupons | cm³/h, Al / 316L | Three bars, with the dwell | Circuits, cooling | Oxygen, expected |
|---|---|---|---|---|---|---|---|---|---|
| **A** | FT-1 | used 400 W | machined at BYU | $42,500–67,500 | Jan 12 to Feb 3 | 13.7 / 9.7 | 5.6 h | 3, chiller | 100–1,000 ppm |
| **B** | FT-1 | used 400 W | flat, cut at rush | $44,000–62,500 | Jan 6 to Feb 3 | 13.7 / 9.7 | 5.6 h | 3, chiller | 100–1,000 ppm |
| **C** | FT-1 | used 200 W backup (its plate reads 230 V) | flat, cut at rush | $44,000–62,500 | Jan 6 to Feb 3 | 10.7 / 6.5 | 5.5 h | 3, chiller | 100–1,000 ppm |
| **D, the plan** | FT-1 | IPG YLR-300-AC, 300 W on 120 V | flat, cut at rush | $44,500–62,000 | Jan 25 to Feb 25 with the used unit, Mar 24 to Apr 28 with a new one (estimates) | 13.7 / 9.7 | 5.6 h | 2, no chiller | 100–1,000 ppm |
| **E** | FT-1 | new PRC 500 W | flat, cut at rush | $41,500–59,500 + the laser | by quote | 10–14 / 7–10 | 5.5–5.6 h | 3, chiller | 100–1,000 ppm |
| **F** | FT-1V, vacuum cube | used 400 W | machined at BYU | $49,000–71,500 | Jan 20 to Feb 24 (estimate) | 13.7 / 9.7 | cubes only | 4, chiller | under 100 ppm |

The rate is the build rate while scanning. "Three bars" is the time for three tensile bars in AlSi10Mg with the dwell
that holds the plate within 10 K of 200 °C. "Circuits" counts what CB 154 has to provide: the laser's circuit, the
machine's 120 V outlet, one for a chiller, and for F one more for the vacuum pump. The oxygen column is the expected
level, not a simulation result.

- **D's cost and early dates are the one used YLR-300-AC found** (L1v2: $3,000 plus $1,500 shipping from abroad,
  sold as is, power-on tested only). At $4,500 it is over the $3,500 card limit, so it waits 10 to 14 working days
  for a purchase order, then ships in an assumed 5 to 15 working days. A new one is by quote, probably 10 to 12
  weeks after the order, so its dates are an estimate too
  ([the 120 V report](../../sourcing/2026-12-11-120v-lasers.md), sections 3 and 8; `configs.py`). Either way,
  S1, S2, FT-0 and FT-1 then take 10 to 19 working days from the laser's arrival (the task network in
  [`../../cad/ft_progression.py`](../../cad/ft_progression.py); `configs.chain_after_laser()`).
- **C's 200 W backup is not a 120 V start yet.** Its type plate, in the listing's photos (read 2026-12-10), reads
  230 V, 10 A ([`../../parts.csv`](../../parts.csv) row L1b;
  [`../../cad/vendor/laser-optics/FIDELITY.md`](../../cad/vendor/laser-optics/FIDELITY.md)). IPG's older data sheet
  gives the model 110–230 V, so it runs on 120 V only if IPG confirms it. Until then C uses B's two-pole circuit,
  and its water-cooled chassis needs a chiller.
- **D's 120 V laser still needs a 20 A circuit of its own.** CB 154 has six 120 V 20 A circuits, each assigned
  to an instrument, so the laser's is one of those if Facilities frees it, or a new single-pole circuit
  ([`../../day0/cb154-facility.md`](../../day0/cb154-facility.md); section 4 of
  [the 120 V sourcing report](../../sourcing/2026-12-11-120v-lasers.md)). That is a smaller job than the two-pole
  208/240 V circuit, not no job.
- **F's dates are an estimate on A's basis:** A's dates plus the 5 to 15 working days by which FT-1V's first coupons
  follow FT-1's in `fast_track.py`'s schedule, with the cube ordered on the order day (`configs.cube_extra_wd()`).
  That matches F's cost, which is for FT-1V built instead of FT-1. In the mock order schedule
  ([`../../orders/out/stages.csv`](../../orders/out/stages.csv)) the cube is ordered only after FT-0's oxygen log,
  and first coupons in the cube then come Feb 5 to Apr 5; the chart's note gives those dates too.

**The plan: D** (the 120 V report's section 8). Build FT-0 and grow it into FT-1 on 120 V with IPG's air-cooled
300 W YLR-300-AC: at the 76 µm spot it gives all the power the process can use (the window tops out near 258 W),
with no chiller and no two-pole circuit, just a 20 A circuit of its own. Have the flat parts cut at OSH Cut's
Priority Rush, and put two people in the shop. The laser's delivery sets the date, so ask IPG on Monday to quote a
new one.

Another configuration is the better choice if:

| If | Then |
|---|---|
| circuit 1PA-3,5 is free and the used 400 W is still for sale | B: FT-1, used 400 W, first coupons from Jan 6 |
| the used 400 W is gone, and 1PA-3,5 is free | C: FT-1 with the 200 W backup: as early as B, at 78 % of the scan rate, with a chiller (its plate reads 230 V) |
| oxygen must stay under 100 ppm from the first build | F: FT-1V, the vacuum cube |
| the shop has two people and no outside budget | A: FT-1, every piece machined at BYU, about a week after B |

The full table, with what sets each date, the payment route and the main risk, is
[`out/configurations.md`](out/configurations.md). Every number the video states is in
[`out/inputs.md`](out/inputs.md) with its status and its source.

## What the numbers rest on

Nothing has been built or measured. Every number is a model result, a hand calculation, a quote or a listing.

- **The final simulations** ([`../../analysis/out/configurations/`](../../analysis/out/configurations/README.md),
  PR 377). Version 3 shows five models, each with its tool, setup, a reading guide and its source on screen
  (`methods.py` holds the panels, with the file and section each line comes from):

  | Result | Tool | Setup on screen | What the video says |
  |---|---|---|---|
  | Build time, FT-1T3 | the repo's own 3D heat-conduction code, `analysis/fea/ft_thermal.py` (Python 3.12, gmsh, SciPy; not CalculiX) | bodies from the CAD joined by contact conductances; linear tetrahedra, 3.25 mm on the three-bar plate (51,842 nodes), and 2.5 mm (78,897 nodes) changes the rise by under 0.3 %; heaters at 200 °C; one steady sweep of laser heat; three assumed inputs (estimates): 30 % of the beam absorbed (60 % high end), the plate-to-heater contact (2,000 W/m²K) and a 0.1 mm gap round the plate | holding the plate within 10 K, three bars take about 5.6 h with each of the four lasers shown, 200 W to 500 W, and 5.5 to 6.2 h across every candidate the run modeled; 11.2 h if the plate absorbs 60 % |
  | Frame, FT-1 | CalculiX 2.21 | the frame from the CAD in 12 mm tetrahedra (16, 9 and 7 mm give 48.6 to 48.7 Hz); T-slot bars as tubes with the catalog's stiffness; head and lens one 7 kg rigid body; joint stiffness from Huth's formula (an estimate); the braced cases add two diagonals and stiffen all 16 brace ends to 100 kN·m/rad and 100 kN/mm (an estimate); the feet clamped and the bench left out in every case but one (an upper bound), which stands on thick foot plates modeled as springs (an estimate) | under the 60 Hz minimum carried over from PR 266: 48.7 Hz as drawn with clamped feet, 41.5 Hz on thick foot plates, 43.1 Hz with the full head, 55.4 Hz braced on thick foot plates, 61.5 Hz only with the feet clamped |
  | Gas, FT-1 and FT-1T3 | OpenFOAM v2406, simpleFoam, k-ω SST | steady argon at room temperature over a smooth cold bed with no powder; 27 L/min on the Ø40 bed, 86 L/min on the three-bar bed; 3 or 4 snappyHexMesh meshes a case, 70,000 to 1.5 million cells, each run a set 600 or 800 iterations (650 on the three-bar bed's finest) | FT-1T3's peak shear, 0.106 to 0.142 Pa over the meshes, is not settled and reaches past 0.053 to 0.118 Pa, where powder can start to lift (Shao and Lu 2000) |
  | Spatter | the run's own droplet tracker (`gas_spatter.py`) on OpenFOAM's flow | 9,000 AlSi10Mg droplets (18,000 with 316L's), 10 to 150 µm, 1 to 10 m/s, launched at 30 to 90° (assumed sizes and speeds, an estimate); drag, gravity, buoyancy; half the path step changes a share by under 0.1 point, and the finer meshes agree within 0.6 points | the argon sheet cuts the share that falls back on the part from over half to 3 to 6 % |
  | Powder dose, FT-1 | LAMMPS DEM from PR 355, not run again | a 1 mm slice across the hopper's slot; grains six times the real size (four times within 8 %); contacts softened to 5 MPa; adhesion and friction assumed (estimates) | the Ø40 hopper drops 90 layers' worth a stroke as drawn, so it needs a narrower slot or a shutter |

  The process window and build rate come from the Eagar–Tsai melt-pool model (`process/meltpool.py`), fitted to
  15 published AlSi10Mg tracks (absorptivity 0.20), with King's keyhole criterion and Tang's lack-of-fusion
  criterion; every 316L number is an estimate.
- **The charts are redrawn** from the run's tables with this folder's chart code, because the run's own plots have
  tick, legend and note text under the video's 24 pt floor. `figs_sims.py` reads `configurations.csv`,
  `gas/convergence.csv` and `struct/README.md`; `figs_process.py` reads `process/process_by_laser.csv`.
- **Quoted or listed on 2026-12-11:** laser prices (the three sourcing reports in [`../../sourcing/`](../../sourcing/)),
  the OSH Cut, SendCutSend and JLCCNC carts ([`../../quotes/`](../../quotes/README.md)), and Xometry's final quotes
  ([`../../fab/out/xometry/tables.md`](../../fab/out/xometry/tables.md): 74 of 76 pieces priced; $17,000 when each
  piece is bought only where it arrives by its need date).
- **Still estimates** (tagged on screen): every 316L number; the share of the beam the plate absorbs (30 to 60 %);
  joint and foot stiffness in the frame model; the droplets' sizes and speeds; a new 300 W laser's lead time (10 to
  12 weeks); the chiller's price ($1,000 to $2,500); the vacuum cube's oxygen level; the PRC lasers' price, duty and
  lead time; assembly labor (at a $30/h placeholder); the approvals' turnaround (1 to 3 weeks assumed); the shop's
  hours (PR 266's allowances); D's shipping time and commissioning days; F's dates; the used 300 W's price (read from
  a search result) and its 9 A draw (a calculation from its rated input); the larger-spot laser's collimator; the
  200 W backup on 120 V (its plate reads 230 V); the CB 154 circuit's 3 to 15 working days; and Jan 18 closed.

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
/tmp/venv/bin/python describe.py sources <sha>    # out/sources.md, linked at <sha>; commit it, then:
/tmp/venv/bin/python describe.py <sha> <sha2>     # out/title.txt and out/description.txt (<sha2>: the sources.md commit)
/tmp/venv/bin/python contact.py                   # out/contact-charts-*.jpg and .md: every chart's stills from the video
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
| `methods.py` | version 3's method panels (tool and setup, then how to read it) and on-screen sources, each line commented with the file and section it comes from; the papers the inputs come from |
| `describe.py`, `final_checks.py`, `qa_report.py` | the YouTube description and `out/sources.md` (every slide's source line, linked at a commit), the checks on the finished file, and the QA table |
| `contact.py` | stills of every chart slide's panel states, pulled from the finished video, and a checklist (`out/contact-charts-*.jpg`, `out/contact-charts.md`) |

## QA

[`out/qa.md`](out/qa.md) has every number: the smallest text drawn, the narration heard back, each clip's measured
visibility per joint (need: the group 0.70 visible, each mate's mating feature 0.90), PR 266's `video_qa.py` camera
gate on the final file, its loudness, and the whole track heard back.

- **Text:** 689 strings drawn; the smallest body text is 34 px (24.5 pt) and the smallest title 46 px (33.1 pt), at 1920 x 1080. A table cell or row label that overruns its column now stops the build, as a panel that overflows already did.
- **Narration:** 88 passages, 4,473 words, each heard back by faster-whisper (median word match 0.938, lowest 0.649; the low ones are spellings such as "FT 0" and "500" for "and a half thousand"). Four new passages were reworded after whisper heard "type plate" as "tight plate" and "unit's dates" as "unit states". The whole final track heard back end to end matches the script at 0.922. Of its 22 differences of four words or more, 21 are spellings; the other is a phrase whisper inserted ("the plate is at 0.4") where one of its 30 s windows split "1.4" (heard alone, that passage matches).
- **Sound:** -16.3 LUFS integrated, true peak -0.8 dBFS; no black stretches; the end card holds 2.6 s after the last word (its own hold now, so a longer closing line can't shorten it).
- **Camera gate:** passes in every chapter (0.1 jumps a minute over the whole video, against a limit of 10; the fastest chapter's 95th-percentile camera speed is 0.009 frame widths a second against a limit of 0.143).
- **Contact sheet:** 17 chart slides, 37 stills pulled from the finished video, one per panel state; each shows its tool and setup, a reading guide and its source line ([`out/contact-charts.md`](out/contact-charts.md)).
- **Assembly clips.** The active part is at least 89.6 % visible at every one of the 16 joints (need 70 %). A mating feature was measured at 8 of them, and the 90 % need is **met at 0 of those 8** when all of a feature's points are counted, and at 2 (`ft0-1`, `ft1v-1`) when only the points facing the camera are counted. Most of the shortfall is the section cut: points on the half that is cut away count as hidden. At `t3-5` the measure finds three mates (any part within 2 mm of the hopper group): the recoater's two cables (12 % and 0 % on the facing measure) and the well block (50 %).

  | Clip | Steps, length | Active part visible at its joint (need 70 %) | Mating features visible (need 90 %) | Moving frames with parts passing through each other |
  |---|---|---|---|---|
  | FT-0 | 4, 24.3 s | 98.6 % to 100.0 % | 0 of 2 steps with a feature meet it: `ft0-1` 71 % (100 % facing); `ft0-2` 40 % (88 % facing) | 0 of 148 |
  | FT-1 | 5, 24.6 s | 95.6 % to 100.0 % | 0 of 2 steps with a feature meet it: `ft1-2` 35 % (80 % facing); `ft1-5` 75 % (75 % facing) | 0 of 148 |
  | FT-1T3 | 5, 25.5 s | 96.5 % to 100.0 % | 0 of 2 steps with a feature meet it: `t3-4` 41 % (89 % facing); `t3-5` 0 % (0 % facing) | 0 of 98 |
  | FT-1V | 2, 18.2 s | 89.6 % to 94.6 % | 0 of 2 steps with a feature meet it: `ft1v-1` 71 % (92 % facing); `ft1v-2` 57 % (86 % facing) | 0 of 98 |

- **What the clips do not show:** the hopper fades in at its place in FT-1 and FT-1T3 (no clear way in was found under the lid); FT-1's clip clamps the rod-end block before the stage comes in, where the model's order of work has the stage first; tubes, leads and cables fade in at the end of each clip.

## Corrections in version 3.1

Version 3 ([`JgtzrobaLdU`](https://youtu.be/JgtzrobaLdU), 26:55) went up on 2026-12-12 at 10:46 UTC. After the
upload, two independent read-throughs checked every on-screen statement and narration line again, about 480 in all,
against the file it cites. They found two errors and about forty smaller gaps: a value not labeled as an estimate,
or a source line that was too broad. Version 3.1 corrects them. None changes the recommendation, D.

| What version 3 said | What the sources say | What changed |
|---|---|---|
| The used 200 W backup's label was unread, and IPG's sheet gives the model 110–230 V, so C, "FT-1, 200 W on 120 V", was the fastest start on 120 V | Its type plate, in the listing's photos (read Dec 10), reads 230 V, 10 A ([`parts.csv`](../../parts.csv) row L1b, [`FIDELITY.md`](../../cad/vendor/laser-optics/FIDELITY.md)), and it is water-cooled | C is FT-1 with the 200 W backup on B's two-pole circuit with a chiller, the choice if the used 400 W is gone but 1PA-3,5 is free; the 200 W slide, the cooling table, the configuration tables, the "otherwise" table, the Monday list (ask IPG whether it takes 120 V) and their narration |
| The braced frame adds two diagonals, with stiff "new brace ends" | The braced cases stiffen all 16 brace ends to 100 kN·m/rad and 100 kN/mm, with second brackets ([`struct_cfg.py`](../../analysis/configurations/struct_cfg.py), [`ft_joints.py`](../../analysis/fea/ft_joints.py), [`struct/README.md`](../../analysis/out/configurations/struct/README.md)) | the frame slide's method panel, bar label and narration; the open-points table and its narration; the Monday list (draw g4b's brackets and foot plates) |
| A's first coupons Jan 12 to Feb 5, F's Jan 20 to Feb 26 | Jan 12 is A's early end with two people; Feb 5 is the late end with one person. With two people the late end is Feb 3 ([`data/made_parts.csv`](data/made_parts.csv), route a) | both ends with two people: A Jan 12 to Feb 3, F Jan 20 to Feb 24 |
| The plan's 300 W runs "at the same point as the 400 and the 500" | It does with no optics loss, at 86 % of its rating. If the powder absorbs a fifth less than fitted, it loses 6 to 7 % of the rate, and a 400 W loses nothing ([`configurations/README.md`](../../analysis/out/configurations/README.md) §1) | the process-window narration and the build-rate panel |
| A used Raycus laser "focuses to 103 µm" | The 103 µm spot rests on an assumed collimator (§1) | tagged as an estimate |
| The used 300 W found abroad costs $4,500 with shipping, and draws about 9 A | $4,265.70 to $4,765.70 with shipping and import fees (the fees estimated), a price read from a search result; 9 A is calculated from its rated 1,000 W input ([the 120 V report](../../sourcing/2026-12-11-120v-lasers.md) section 3) | "$4,500–5,000", with where the price comes from; the 9 A tagged as an estimate |
| The 120 V circuit's risk: "full power: no turnaround known" | The circuit is needed from S1 on, and `fast_track.py` assumes 3 to 15 working days for Facilities' work order | the risk table and the CB 154 slide |
| The thermal model has "two inputs assumed"; the swing within a layer is 4 to 21 K | Three: the absorbed share, the plate-to-heater contact and a 0.1 mm gap round the plate; on the three-bar plate the swing is 4 to 9 K ([`thermal/README.md`](../../analysis/out/configurations/thermal/README.md)) | the build-time panels and narration |
| Three bars take about 5.6 h "with each laser" | With each of the four shown; 5.5 to 6.2 h across every candidate the run modeled | the build-time title and narration |
| Gas: 650 iterations "on the finest mesh"; spatter: "the meshes agree within 0.6 points" | 650 on the three-bar bed's finest; the finer meshes agree within 0.6 points, and the coarsest Ø40 mesh differs by 1.8 ([`gas/README.md`](../../analysis/out/configurations/gas/README.md)) | the gas and spatter panels and narration |
| JLCCNC quotes the 19 machined pieces at about $1,000 | $624 to $1,084, from its slowest build to its fastest, plus $95 shipping ([`quotes/README.md`](../../quotes/README.md)) | the quotes narration |
| The parts routes' dates | Those are early ends; at the late end every route gives Feb 3. Of the $17,000 Xometry route, $9,500 is shop time for the 34 pieces still made ([`totals.json`](../../fab/out/xometry/totals.json)) | the routes chart's note and narration |
| The schedule skips the winter closure | [`flat/README.md`](../../flat/README.md) also assumes Jan 18, Martin Luther King Day, closed | the schedule chart and its narration |
| Source lines named a results folder | Each simulation slide's source line now names the tool and the section of [`configurations/README.md`](../../analysis/out/configurations/README.md), §1 to §8 | every simulation and process slide |

Two points the check could not settle are left as they were: whether the card purchases need three purchase orders or
four, and whether the schedule should also skip Presidents' Day (Feb 15, 2027), which would move only D's and F's
later dates, by a working day at most.

The renderer now also stops when a table cell or row label overruns its column, as it already did for panels. That
caught five table cells and one row label that ran into their neighbors, some from version 3 and some in this
version's new wording; all are fixed.

Version 3 stays public until someone with the channel's login sets it to unlisted or private: the upload token
cannot change a video's privacy.

## Corrections in version 3

Before version 3 went up, two independent read-throughs checked every slide and narration passage against the file
it cites. Most of what they found was in version 3's own new text and was fixed before the render. These statements
were also in version 2:

| What version 2 said | What the sources say | What changed |
|---|---|---|
| The frame clears 60 Hz with two more diagonals "only on rigid feet" | The frame model clamps the feet in place, with the bench left out, in every case but one, so its 48.7 Hz as drawn is an upper bound. On thick foot plates, modeled as springs, the frame as drawn gives 41.5 Hz ([`struct/README.md`](../../analysis/out/configurations/struct/README.md)) | the frame slide's method panel, reading guide and narration; the open-points table |
| "Three PRC makers sell new 500 W single-mode lasers, by quote only" | The sourcing run lists six PRC makers. The three shown are by quote; JPT's has a marketplace price, and a used Raycus is listed | the PRC laser slide's title and narration; the risk table |
| FT-1's 62 made pieces were "each machined in the BYU shop" | 7 were already sheet and 3 are bought ([`../../flat/README.md`](../../flat/README.md)) | "most of them" |
| "The vacuum cube costs $5,000 to $9,000 more than B" | F is FT-1V with A's laser and A's machined parts, so it compares with A: $4,000 to $6,500 more | the configuration cost chart's title and narration |
| Approvals can move first coupons "up to 4 weeks" | `fast_track.py` assumes 1 to 3 weeks for each approval, started on day 0 | the risk table |
| The LSO and EHS requests "are the critical path" | Only the laser registration is on the critical path; the two requests gate full power and the powder | the Monday list |
| FT-0 proves the used laser chain "while the sellers' return windows are still open" | The plan's used 300 W is sold as is, with no returns | FT-0's narration and title |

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
