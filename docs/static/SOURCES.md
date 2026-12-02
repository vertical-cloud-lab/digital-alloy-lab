# Sources for the project page

Every clip and image under `docs/static/` comes from one of three places:

- a public video on YouTube;
- a file in a public `vertical-cloud-lab` repo at a pinned commit;
- a photo attached to a comment in a public lab issue.

[`make_media.py`](make_media.py) rebuilds them all:

```bash
python make_media.py fetch --proxy socks5://127.0.0.1:1080   # sources into /tmp/dal-page-src
python make_media.py build                                    # clips and stills
python make_media.py teaser                                   # the teaser
```

YouTube refuses datacenter IPs, so in CI `fetch` runs through an SSH SOCKS tunnel to a lab Pi.
All clips are silent H.264 (yuv420p, `+faststart`). A clip's label or caption says when it is a
render, a simulation or a synthetic benchmark; everything else is real footage.

## Clips

| File | Source | What was done |
|---|---|---|
| `videos/teaser.mp4` | Four real clips, with 0.5 s crossfades and a label on each:<br>1. [`2brsz-90seg`](https://youtu.be/2brsz-90seg), 498 to 504 s: the 27 Oct 2026 run through the atomizer's port.<br>2. [`A9JGApq1X-A`](https://youtu.be/A9JGApq1X-A), 38 to 44 s: the 10 Nov 2026 run through the chamber window.<br>3. [`2brsz-90seg`](https://youtu.be/2brsz-90seg), 240 to 282 s at 7&times;: the 27 Oct charge melting, through the furnace port.<br>4. [`z6rwmQW_3Vg`](https://youtu.be/z6rwmQW_3Vg), 59 to 64.5 s: a charge cup on the lathe, 26 Sep 2026. | Each portrait phone clip is cropped to a square and set over a blurred copy of itself. 1280&times;720, 22 s. |
| `videos/runs.mp4` | Six real clips, built the same way:<br>1. [`z6rwmQW_3Vg`](https://youtu.be/z6rwmQW_3Vg), 59 to 65 s (26 Sep 2026).<br>2. [`2brsz-90seg`](https://youtu.be/2brsz-90seg), 228 to 284 s at 8&times; (27 Oct).<br>3. [`2brsz-90seg`](https://youtu.be/2brsz-90seg), 569 to 576 s (27 Oct).<br>4. [`EG-Gd858JFg`](https://youtu.be/EG-Gd858JFg), 2476 to 2506 s at 5&times; (5 Nov).<br>5. [`EG-Gd858JFg`](https://youtu.be/EG-Gd858JFg), 2612 to 2619 s (5 Nov).<br>6. [`A9JGApq1X-A`](https://youtu.be/A9JGApq1X-A), 38 to 45 s (10 Nov). | 1280&times;720, 37.5 s. The 27 Oct video's title says Cu70/Ni30, but the run log ([`runs.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8320f13/atomizer-runs/runs.csv)) records 630 bronze (C63000) for 27 Oct, so the labels say bronze. |
| `videos/lpbf_build.mp4` | [`X_4BOucR8GU`](https://youtu.be/X_4BOucR8GU), *Desktop laser powder bed fusion (LPBF) machine: CAD animation of the build, version 4* (30 Nov 2026). **Render.** | The whole 174 s at 6&times;, 1280&times;720, 29 s. |
| `videos/pour_viz.mp4` | byu-vcl [`b0f6560`](https://github.com/vertical-cloud-lab/byu-vcl/tree/b0f6560/atomizer-training/viz3d) `atomizer-training/viz3d/out/06_pour.gif`. **Render.** | GIF to H.264 at its own 10 fps, 800 px wide. |
| `videos/bofn_timelapse.mp4` | digital-alloy-lab [`712d7ea`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/712d7ea/benchmarks/bofn-paper/dag) `benchmarks/bofn-paper/dag/bofn_dag_timelapse_2.gif` (#122). **Synthetic benchmark.** | 66 to 88 s of the GIF, which shows the partial-evaluation policy, at its own 5 fps, 800 px wide. |
| `videos/lpbf_dem.mp4` | digital-alloy-lab [`61c286c`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c/desktop-lpbf/powder-spreading.md) `desktop-lpbf/analysis/out/powder/dem_g100_v50_low.gif`: one LIGGGHTS DEM recoater pass from the desktop LPBF design (PR #266, open; pinned at its head). **Simulation.** | GIF to H.264 at its own 10 fps, 900 px wide, padded to an even height. |

## Stills

| File | Source | What was done |
|---|---|---|
| `images/teaser.jpg`, `runs.jpg`, `lpbf_build.jpg` | Their clips at 3, 13 and 27.6 s | Poster frames |
| `images/pour_viz.jpg`, `bofn_timelapse.jpg` | Their clips at 20.5 and 21 s | Poster frames |
| `images/route_network.jpg` | digital-alloy-lab `a68b67d` `figures/al-lpbf-network/al-lpbf-network.png` (#284) | Resized to 2200 px |
| `images/tensile.jpg` | digital-alloy-lab `9ae2c34` `preliminary-data/tensile-alsi10mg-utah/stress-strain.png` (#282, #288). **Preliminary.** | Resized to 1080 px |
| `images/powder_sem.jpg` | digital-alloy-lab `9ae2c34` `preliminary-data/sem-eds-atomized-powders/nab-c63000-k7m2q9/sem_200x.png`: lot k7m2q9, 630 bronze atomized 27 Oct 2026, at 200× (1.150 µm per pixel) (#225) | Resized to 1200 px, with a 200 µm scale bar drawn to the source's pixel size |
| `images/powder_psd.png` | digital-alloy-lab `9ae2c34` `preliminary-data/infographic/data/k7m2q9_particles.csv`: the 5,937 particles segmented from that lot's SEM fields (#225) | Cumulative size distributions by count and by volume, using the thread's per-particle edge-bias weights, so D50 is 47 µm by count and 104 µm by volume, as in #225 |
| `images/lpbf_section.jpg` | digital-alloy-lab `61c286c` `desktop-lpbf/cad/img/low/section.png` (PR #266). **Render.** | Re-encoded at 1400 px |
| `images/lpbf_cfd.jpg` | digital-alloy-lab `61c286c` `desktop-lpbf/analysis/out/cfd/midplane_coarse_r6.png` and `midplane_fix200_r6.png` (PR #266, [`gas-flow.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c/desktop-lpbf/gas-flow.md)). **Simulation.** | Stacked. Each title is replaced by a short header, and the top panel's x axis is dropped |
| `images/lpbf_dem.jpg` | `videos/lpbf_dem.mp4` at 4.5 s | Poster frame |
| `images/talk_title.jpg`, `talk_remote_dose.jpg`, `talk_vertical_lab.jpg` | The Fall MRS 2026 talk, [`eUNQRj4TdqA`](https://youtu.be/eUNQRj4TdqA), at 2, 935 and 1815 s | Posters for the click-to-play embeds |
| `images/mst_talk.jpg` | The YouTube thumbnail of [`YmvaeqOQAU4`](https://youtu.be/YmvaeqOQAU4) | Poster for its click-to-play embed, resized to 1280 px |
| `images/bench_clocked.png`, `bench_clocked_tall.png` | digital-alloy-lab [`6e618cc`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/6e618cc/benchmarks/bofn-clocked) `benchmarks/bofn-clocked/results/e1/*.json`: the 140 campaign records of #297's first experiment (7 labs or policies, 2 CALPHAD cases, 10 seeds; PR #297, open, pinned at its head). **Synthetic benchmark.** | The curves of #297's `clocked_claim_vs_days.png`, recomputed the way its `plot.py` and `analyze.claim_at` do and redrawn with larger type: the claimed alloy's true value against days, mean of 10 seeds. The tall version stacks the two panels for phones |

## Data in the text

- **The run table** in *Making powder* is from
  [`atomizer-runs/runs.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8320f13/atomizer-runs/runs.csv)
  at `8320f13`, which links each row to its sources in #219.
- **Numbers in the text** (tensile values, yields, speed-ups, pixel errors) each link to the comment
  they come from.

## Embedded and linked videos

The talks are embedded click-to-play from `youtube-nocookie.com`, so nothing loads from YouTube until
someone presses play. Every video the page embeds or links is public:

- making powder: `A9JGApq1X-A`, `EG-Gd858JFg`, `2brsz-90seg`, `DWH1CEygsTI`, `dnPs56DPt6I`, `qYyT39D5Yzo`,
  `QXSj0j1OqL8`, `LSQmxwmlTkQ`, `z6rwmQW_3Vg`, `2wMgeI-E7zw`, `Kv9DT3Vo0GE`, `07QOPRHIEvw` and `LfEAPJNBUk8`;
- the desktop LPBF printer: `X_4BOucR8GU`, `ZGwjNoBWEmw`, `kdaj7jzdJyI` and `s2SrsYvCxkE`;
- the vertical lab: `b3kamYpyCpo`, `79FL6mTFSsI` and `sYAtdW0rxBI`;
- talks, on Sterling Baird's channel: `eUNQRj4TdqA`, `YmvaeqOQAU4` and `dIJwT7zJLyw`.

The twin's benchmark video `97BZNOI5V1w` is left out on purpose: it switched seeds partway through its replay,
so it shouldn't be used ([byu-vcl #425](https://github.com/vertical-cloud-lab/byu-vcl/issues/425)). Its earlier
rounds went with it.
