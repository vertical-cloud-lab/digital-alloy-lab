# Sources for the project page

Every clip and image under `docs/static/` comes from a public video on YouTube or from a file in a
public `vertical-cloud-lab` repo at a pinned commit. [`make_media.py`](make_media.py) rebuilds all
of them:

```bash
python make_media.py fetch --proxy socks5://127.0.0.1:1080   # sources into /tmp/dal-page-src
python make_media.py build                                    # clips and stills
```

YouTube refuses datacenter IPs, so in CI `fetch` runs through an SSH SOCKS tunnel to a lab Pi. All
clips are silent H.264 (yuv420p, `+faststart`). A clip's tag or label says when it is a render, a
simulation, a synthetic benchmark or a plan; everything else is real footage.

The assets marked *from #315* were first made for
[PR #315](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/315), the other draft of this
page, and are copied from it unchanged, at `eb953b0` (`talk_remote_dose.jpg` at `7395a6b`). Their
recipes are copied into `make_media.py` as `from_315()`. The eight that come from files in lab repos
rebuilt from it byte for byte on 3 December 2026; the lathe clip and the three talk posters need
YouTube, through the tunnel, and weren't rerun. #315's own
[`SOURCES.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/eb953b0/docs/static/SOURCES.md)
has more on each.

## Clips

| File | Source | What was done |
|---|---|---|
| `videos/teaser.mp4` | Three real panels, side by side:<br>1. [`2brsz-90seg`](https://youtu.be/2brsz-90seg), 140 to 290 s: the 27 Oct 2026 charge of 630 bronze melting, through the furnace port.<br>2. [`A9JGApq1X-A`](https://youtu.be/A9JGApq1X-A), 32 to 47 s: the 10 Nov run through the chamber window.<br>3. `images/powder_sem.jpg`: lot k7m2q9 at 200&times;. | 1: stabilized with vid.stab (smoothing 60), sped up 10&times;. 2: real time. 3: a 15 s sub-pixel pan and slow zoom. Each panel 420&times;720 with a label in Lato; 10 px gaps; 0.6 s fades in and out so the loop is smooth. 1280&times;720, 15 s. The 27 Oct video's title says Cu70/Ni30, but the run log ([`runs.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8320f13/atomizer-runs/runs.csv)) records 630 bronze for 27 Oct, so the label says bronze. |
| `videos/run_heat.mp4` | [`2brsz-90seg`](https://youtu.be/2brsz-90seg), 24 to 32 s (27 Oct) | Real time, 360&times;640 cropped to 360&times;480 from y = 60, 0.4 s fades |
| `videos/run_melt.mp4` | [`EG-Gd858JFg`](https://youtu.be/EG-Gd858JFg), 2478 to 2486 s (5 Nov) | The same, cropped from y = 160 |
| `videos/run_pour.mp4` | [`2brsz-90seg`](https://youtu.be/2brsz-90seg), 497 to 505 s (27 Oct) | The same, cropped from y = 60 |
| `videos/bofn_explain.mp4` | digital-alloy-lab [`712d7ea`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/712d7ea/benchmarks/bofn-paper) `benchmarks/bofn-paper/explain/synthetic_network.gif` (#121). **Synthetic.** | 1280 px wide, 10 fps, CRF 22 |
| `videos/bofn_partial.mp4` | The same commit, `dag/bofn_dag_partial_evaluation.gif`. **Synthetic.** | 1280 px wide, 10 fps, CRF 22 |
| `videos/bofn_timelapse_full.mp4` | The same commit, `dag/bofn_dag_timelapse.mp4`. **Synthetic.** | 960 px wide, CRF 28 |
| `videos/lathe_cups.mp4` | *From #315*: [`z6rwmQW_3Vg`](https://youtu.be/z6rwmQW_3Vg), 59 to 71 s (26 Sep 2026) | Real time, cropped to a square |
| `videos/pour_viz.mp4` | *From #315*: byu-vcl [`b0f6560`](https://github.com/vertical-cloud-lab/byu-vcl/tree/b0f6560/atomizer-training/viz3d) `atomizer-training/viz3d/out/06_pour.gif`. **Render.** | GIF to H.264, 800 px wide |
| `videos/lpbf_dem.mp4` | *From #315*: digital-alloy-lab [`61c286c`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c/desktop-lpbf/powder-spreading.md) `desktop-lpbf/analysis/out/powder/dem_g100_v50_low.gif` (#266). **Simulation.** | GIF to H.264, 900 px wide |
| `videos/lpbf_cad.mp4` | [`X_4BOucR8GU`](https://youtu.be/X_4BOucR8GU), the printer's CAD build animation, version 4 (30 Nov 2026): 16 to 34 s (what arrives, machining the chamber), 100 to 142 s (the process module) and 150 to 170 s (the finished printer on its tray). **Render.** | 3.6, 7 and 5&times; speed, 0.5 s cross-fades, 14 s in all. Cropped to 16:9 between the video's chapter titles and captions (the first part from the left edge, to keep the parts' labels whole), 960&times;540, CRF 27 |

## Stills

| File | Source | What was done |
|---|---|---|
| `images/teaser.jpg`, `run_*.jpg` | Their clips at 7.5 and 3 s | Poster frames |
| `images/bofn_explain.jpg`, `bofn_partial.jpg`, `bofn_timelapse_full.jpg` | Their clips at 31, 0.5 and 171 s | Poster frames |
| `images/lpbf_cad.jpg` | Its clip at 12.4 s, the finished printer | Poster frame |
| `images/bofn_speedup.png` | digital-alloy-lab [`0719d0b`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/0719d0b/adv-mater-article/figures) `adv-mater-article/figures/figS-bofn-speedup.png`, the *Advanced Materials* article's SI figure (#120, #121; the same file as the retired draft's `fig-speedup.png`). **Synthetic.** | 1400 px wide, 96 colors |
| `images/clocked.png` | digital-alloy-lab [`6e618cc`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/6e618cc/benchmarks/bofn-clocked) `benchmarks/bofn-clocked/clocked_claim_vs_days.png` (#297). **Synthetic.** | 128 colors |
| `images/clocked_tall.png` | digital-alloy-lab [`7395a6b`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7395a6b/docs/static/images/bench_clocked_tall.png) `docs/static/images/bench_clocked_tall.png`: #315's redraw of #297's results with the panels stacked, shown on screens up to 600 px wide. **Synthetic.** | 128 colors |
| `images/onr_workflow.jpg` | digital-alloy-lab `b553306` (branch of #218) `near-term-submissions/onr-yip/onr-yip-technical-proposal-cu-ded.pdf`, Fig. 1 | Rendered at 4&times; from the line above the figure to its caption, 60 pt in from each side |
| `images/cu_prelim.jpg` | The same commit, `near-term-submissions/onr-yip/figures-cu-ded/cu_prelim.png` (#217, #218) | 1300 px wide |
| `images/cu_search_space.png` | The same commit, `figures-cu-ded/cu_search_space_periodic.png` (#214, #218) | 1300 px wide, 128 colors |
| `images/ptable_slides.jpg` | digital-alloy-lab [`8584cf5`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/8584cf5/figures/dag-thumbnails/periodic-table) (branch `consolidation-2`) `figures/dag-thumbnails/periodic-table/periodic_table_slide_{0_registered_elements_nir,1..5}.png` | Three across, 1600 px wide |
| `images/yt_*.jpg` | YouTube thumbnails: `yt_mst2026` [`YmvaeqOQAU4`](https://youtu.be/YmvaeqOQAU4), `yt_mrs2025` [`6uJP2CKMbEM`](https://youtu.be/6uJP2CKMbEM) (its third auto frame), `yt_campaign2y` [`Ty6njW-GF74`](https://youtu.be/Ty6njW-GF74) (its third auto frame, the floor-space segment), `yt_stitch2` [`Nz2Y1O3ekfg`](https://youtu.be/Nz2Y1O3ekfg), `yt_vlm_nov` [`b3kamYpyCpo`](https://youtu.be/b3kamYpyCpo), `yt_atom_auto` [`60cEq9odW8s`](https://youtu.be/60cEq9odW8s) | Posters for the click-to-play embeds, 1280 px wide |
| `images/yt_firstrun.jpg` | [`58wJ_Khwgyk`](https://youtu.be/58wJ_Khwgyk), the first run, at 1:00:50: the furnace, its control panel and the HMI | Cropped from the left to drop a phone screen, 1280 px wide. The video's own thumbnails are all close-ups of a person, so none is used |
| `images/yt_stitch1.jpg` | [`LpjXVa_TMXg`](https://youtu.be/LpjXVa_TMXg)'s default thumbnail | Cropped to the open cabinet and induction coil, leaving out the person beside them (`CROPS` in `make_media.py`) |
| `images/talk_title.jpg`, `talk_remote_dose.jpg`, `talk_vertical_lab.jpg` | *From #315*: the MRS Fall 2026 talk, [`eUNQRj4TdqA`](https://youtu.be/eUNQRj4TdqA), at 2, 935 and 1815 s (`talk_remote_dose` from #315 at `7395a6b`) | Posters |
| `images/route_network.jpg` | *From #315*: digital-alloy-lab `a68b67d` `figures/al-lpbf-network/al-lpbf-network.png` (#284) | Resized |
| `images/tensile.jpg` | *From #315*: digital-alloy-lab `9ae2c34` `preliminary-data/tensile-alsi10mg-utah/stress-strain.png` (#282, #288). **Preliminary.** | Resized |
| `images/powder_sem.jpg` | *From #315*: digital-alloy-lab `9ae2c34` `preliminary-data/sem-eds-atomized-powders/nab-c63000-k7m2q9/sem_200x.png` (#225) | Resized, with a 200 &micro;m scale bar drawn to the source's pixel size |
| `images/powder_psd.png` | *From #315*: digital-alloy-lab `9ae2c34` `preliminary-data/infographic/data/k7m2q9_particles.csv`, 5,937 particles (#225) | Cumulative size distributions by count and by volume |
| `images/lpbf_section.jpg`, `lpbf_cfd.jpg`, `lpbf_dem.jpg` | *From #315*: digital-alloy-lab `61c286c` `desktop-lpbf/` (#266). **Render** and **simulation.** | Resized; the CFD panels stacked |

## Built in the page

- **The periodic table** is drawn in the browser from data that
  [`ptable_data.py`](ptable_data.py) reads at pinned commits: the registered-alloy maxima, import
  reliance (USGS Mineral Commodity Summaries 2026), bounds and four commercial alloys from
  `8584cf5:figures/dag-thumbnails/periodic-table/`, and the copper search space from
  `52ec842:near-term-submissions/onr-yip/figures-src/make_search_space_figure.py`. Run
  `python docs/static/ptable_data.py` to rewrite the layers between the `PT_LAYERS` markers.
- **The network explorer** in *Choosing the next experiment* runs the synthetic network's
  equations (`bofn_alloy.py` lines 102 to 128 at `712d7ea`) in the browser; a check in Node found
  them equal to a NumPy port to within 1e-16. The optimum and the best score among alloys the
  screen passes, at &kappa; = 0, 0.01, ..., 1, are stored in the page;
  [`explorer_tables.py`](explorer_tables.py) recomputes them with SciPy from the same equations.
- **The spend race** in *Does choosing the step pay?* draws the benchmark's mean curves,
  [`benchmarks/bofn-paper/paper-stats/curves.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0719d0b/benchmarks/bofn-paper/paper-stats/curves.csv)
  at `0719d0b`, from the same runs as `images/bofn_speedup.png`: eight policies at &kappa; = 0,
  0.5 and 1 on a $1k grid, the means to 0.01 and the standard errors to 0.1 percentage points.
  The table of purchases per run under it is `allocation.csv` from the same folder.
  [`race_data.py`](race_data.py) rewrites them between the `RACE` markers. The four highlighted
  policies use the first four slots of a categorical palette checked for color-blind separation
  (worst adjacent pair &Delta;E 11.8); three of them are under 3:1 contrast on white, so every
  line also has a direct label, a tooltip row and a table row.
- **The FLAIME stage-gate figure** is HTML and CSS, with its stages, counts and gates taken from
  [`edison-trajectories/subfig_stagegate.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/main/edison-trajectories/subfig_stagegate.py),
  panel (a) of the proposal's framework figure. It is labelled as a plan. Two gate labels are
  reworded so that they don't contradict the script's counts: its quality gate "filters defective
  powder lots, not compositions", yet 200 compositions become 190 across it, so the page says
  "Quality gate on each powder lot"; and its "Top 3-5 → GA" is followed by 10 compositions at
  Stage 6, so the page says "Best go to Phase II; top 3 to 5 gas-atomized". The counts are the
  script's.
- **The walk-through of the ONR figure** is an SVG overlay on `images/onr_workflow.jpg`.
- **The formulas** are MathML, converted from LaTeX with `latex2mathml`; each keeps its LaTeX in
  `alttext`. They follow `bofn_alloy.py` lines 102 to 128 at `712d7ea`.

## Data in the text

- **The run table** in *Making powder* is from
  [`atomizer-runs/runs.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8320f13/atomizer-runs/runs.csv)
  at `8320f13`, which links each row to its sources.
- **Other numbers** each link to the comment, PR or file they come from.
- **References** were checked against Crossref on 2 December 2026. Two Edison literature searches
  that fed the list are in
  [`outputs/issue-313-dal-page/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/main/outputs/issue-313-dal-page),
  with the e-mail addresses in their paper excerpts removed.

## Embedded and linked videos

Videos are embedded click-to-play from `youtube-nocookie.com`, so nothing loads from YouTube until
someone presses play. Talks are on Sterling Baird's channel and the rest on the lab's. These are
**unlisted**, and should be made public or dropped before the page goes live:

- `LpjXVa_TMXg` and `Nz2Y1O3ekfg`: every recorded step of the atomizer, parts 1 and 2;
- `58wJ_Khwgyk`: the first run, start to finish;
- `t07lNjBmhRg`, `R2m-PynLxlE`, `4MyqZakpCtc` and `eNdmhnCl16s`: the four tutorials;
- `Ty6njW-GF74`: two simulated years of alloy discovery (round 5 preview);
- `60cEq9odW8s`: automating the atomizer.

Everything else the page embeds or links is public.
