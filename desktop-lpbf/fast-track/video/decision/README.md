# The fast track's decision video (PR 294)

A narrated video that compares the desktop LPBF fast track's options (the machine, the laser, how the made parts are
made, power and cooling in CB 154) on cost, dates, performance and risk, and ends with six configurations side by
side and a recommendation.

**Video:** VIDEO_LINK

**Chapters**

CHAPTERS

## The six configurations, as the video shows them

B is the base, and each other configuration changes one thing, so a difference has one cause. Costs are low to
high, to the nearest $500 (bought parts with the monitoring set, made parts and stock, shop time at $65 an hour);
first coupons are for an order on Monday, Dec 14, 2026, early to late end. Recommendation: **B**, with C as the
fallback if the planned laser is gone or the 208/240 V circuit will be late.

CONFIG_TABLE

The full table, with circuit, cooling, oxygen, what one build makes and the main risk, is
[`out/configurations.md`](out/configurations.md). Every number the video states is in
[`out/inputs.md`](out/inputs.md) with its status (simulated, quoted, listed, computed or estimate) and its source.

## What is final and what is still an estimate

- **From the simulation run's partial results** ([`../../analysis/out/configurations/`](../../analysis/out/configurations/),
  `SIMS PARTIAL READY`, `bd13fb26`): the process window and build rate per laser (Eagar–Tsai; AlSi10Mg calibrated on
  15 published tracks, 316L an estimate), and the gas and powder numbers that run collected from simulations already
  in the repository. That run stopped at 17:45 UTC and its retry was refused, so `SIMS FINAL READY` never came: its
  structure, per-laser thermal, power-and-cooling and new CFD cases did not run, and the video shows none of them.
- **Quoted or listed on 2026-12-11:** laser prices (the three sourcing reports), the OSH Cut, SendCutSend and JLCCNC
  carts (`quotes/`), and Xometry's quotes (issue 367's run, merged up to `7b97505e`; that run was still re-quoting 25
  pieces when the video was rendered).
- **Estimates, marked on screen:** ESTIMATES

## How it is built

Everything reads the repository's files, so a new number changes the slide, the chart and the narration together.

```bash
cd desktop-lpbf/fast-track/video/decision
/tmp/venv/bin/python data/build_data.py          # data/*.csv from parts.csv, fast_track.py, fab/, flat/, quotes/, sourcing/
xvfb-run -a /tmp/venv/bin/python anim/anim.py ft1 # one assembly clip -> /tmp/dv/anim/ft1.mp4, anim/out/ft1.json (ft0, t3, ft1v too)
/tmp/venv/bin/python narrate.py tts               # Kokoro-82M, voice af_heart: one cached WAV per passage
/tmp/venv/bin/python narrate.py check             # every passage heard back by faster-whisper
/tmp/venv/bin/python compose.py video             # /tmp/dv/out/decision.mp4, out/timeline.json, out/chapters.txt
/tmp/venv/bin/python describe.py                  # out/title.txt and out/description.txt for YouTube
/tmp/venv/bin/python qa_report.py                 # out/qa.md
```

| File | What it does |
|---|---|
| `story.py` | the storyboard: one message a slide, stated by its title, and the narration |
| `facts.py`, `figs.py`, `figs_process.py`, `figs_sims.py`, `configs.py` | every number, chart argument and table, read from `data/` and the simulation run's tables |
| `data/build_data.py` | the configuration tables in `data/`, each row with its source and status |
| `theme.py`, `slides.py`, `charts.py` | the look: 1920 x 1080, a 180 px title band, text never under 33 px (24 pt), the dataviz skill's palette |
| `anim/anim.py`, `anim/clips.py` | assembly clips after `.github/skills/assembly-animation`: collision-checked paths, occluders at 20 % opacity, section cuts, one visibility-scored camera per run of steps |
| `evidence/` | the listing, quote, model and analysis pictures the slides show, cropped with no seller contact details ([`evidence/README.md`](evidence/README.md)); `flat_dxf.py` draws the flat study's 55 laser-cut layers at one scale |
| `narrate.py`, `compose.py` | narration and the final H.264 + AAC MP4 |
| `describe.py`, `qa_report.py` | the YouTube description, and the QA table |

## QA

[`out/qa.md`](out/qa.md): the smallest text drawn, the narration heard back, each clip's measured visibility per
joint (need: the group 0.70 visible, each mate's mating feature 0.90), and PR 266's `video_qa.py` camera gate on the
final file. QA_SUMMARY
