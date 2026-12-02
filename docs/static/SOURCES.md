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
| `videos/teaser.mp4` | Four real clips, with 0.5 s crossfades and a caption on each:<br>1. [`A9JGApq1X-A`](https://youtu.be/A9JGApq1X-A), 38 to 45 s: atomizing 630 bronze on 10 Nov 2026, filmed on a phone through the chamber window.<br>2. `piper_wrist_cameras_run3.mp4` (next row), 8 to 15 s.<br>3. [`E3Q9NqakqIE`](https://youtu.be/E3Q9NqakqIE), 70 to 79 s, at 1.5×.<br>4. [`M5MEyZLKfgI`](https://youtu.be/M5MEyZLKfgI), 24 to 45 s, at 3×. | The portrait atomizer clip is cropped to a 1080 px square around the plate and set over a blurred copy of itself. The tape-pick clip is cropped to drop its own captions. 1280×720, 25.5 s. |
| `videos/twin_vs_real.mp4` | robot-arms [`c0c0a16`](https://github.com/vertical-cloud-lab/robot-arms/blob/c0c0a16/docs/media/mrs-2026/README.md) `docs/media/mrs-2026/piper_wrist_cameras_run3.mp4`: run 3 of robot-arms #54, 30 Oct 2026. Only the top-left panel is real footage. | Scaled to 1280 px wide. |
| `videos/tape_pick.mp4` | [`M5MEyZLKfgI`](https://youtu.be/M5MEyZLKfgI), *PiPER camera-guided tape pick*: test 2, run 4, 16 Oct 2026 (robot-arms #19, #20). | Recorded at 14 fps. Shown at 3×, 720 px tall. |
| `videos/teleop.mp4` | [`E3Q9NqakqIE`](https://youtu.be/E3Q9NqakqIE), *Teleoperation between SO-101 Leader and PiPER*, 13 Nov 2026 (robot-arms #68, #73). | 60 to 100 s, shown at 1.5×. Cropped to the leader arm, the laptop and the cell (1040×600 from x=240, y=120). |
| `videos/atomize.mp4` | [`A9JGApq1X-A`](https://youtu.be/A9JGApq1X-A), 630 bronze in the rePOWDER on 10 Nov 2026, filmed on a phone through the chamber window. | 36 to 52 s, real time. The portrait clip is scaled to 1080 px wide, cropped to a square from y=285 and shown at 640 px. |
| `videos/lathe_cups.mp4` | [`z6rwmQW_3Vg`](https://youtu.be/z6rwmQW_3Vg), turning aluminum charge cups on the lathe, 26 Sep 2026. | 59 to 71 s, real time. The portrait clip is cropped to a square from y=160 and shown at 640 px. |
| `videos/pour_viz.mp4` | byu-vcl [`b0f6560`](https://github.com/vertical-cloud-lab/byu-vcl/tree/b0f6560/atomizer-training/viz3d) `atomizer-training/viz3d/out/06_pour.gif`. **Render.** | GIF to H.264 at its own 10 fps, 800 px wide. |
| `videos/bofn_timelapse.mp4` | digital-alloy-lab [`712d7ea`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/712d7ea/benchmarks/bofn-paper/dag) `benchmarks/bofn-paper/dag/bofn_dag_timelapse_2.gif` (#122). **Synthetic benchmark.** | 66 to 88 s of the GIF, which shows the partial-evaluation policy, at its own 5 fps, 800 px wide. |
| `videos/swap_strategies.mp4` | robot-arms [`2678913`](https://github.com/vertical-cloud-lab/robot-arms/tree/2678913/end-effectors/auger-swap) `end-effectors/auger-swap/renders/`: `s1.gif`, `s2.gif`, `alt_a.gif` and `alt_b.gif`, the four strategies generated in robot-arms #42. **Renders.** | A 2×2 grid of 640×416 cells, cut at 20.5 s, where the shortest ends. Each GIF carries its own title. |
| `videos/auger_swap.mp4` | robot-arms [`2678913`](https://github.com/vertical-cloud-lab/robot-arms/tree/2678913/end-effectors/auger-swap) `end-effectors/auger-swap/renders/alt_a_cf.gif`. **Render.** | GIF to H.264 at 15 fps, 960 px wide. |
| `videos/camera_mount_assembly.mp4` | robot-arms [`c0c0a16`](https://github.com/vertical-cloud-lab/robot-arms/tree/c0c0a16/piper-camera-mount) `piper-camera-mount/renders/assembly_steps.gif`. **Render.** | GIF to H.264 at 15 fps, 760 px wide. |
| `videos/lpbf_dem.mp4` | digital-alloy-lab [`61c286c`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c/desktop-lpbf/powder-spreading.md) `desktop-lpbf/analysis/out/powder/dem_g100_v50_low.gif`: one LIGGGHTS DEM recoater pass from the desktop LPBF design (PR #266, open; pinned at its head). **Simulation.** | GIF to H.264 at its own 10 fps, 900 px wide, padded to an even height. |
| `videos/cell_build.mp4` | Five dated photos of the PiPER cell going up:<br>1. 1 Oct 2026, attached to robot-arms [#2](https://github.com/vertical-cloud-lab/robot-arms/issues/2).<br>2. 7 Oct 2026, also on #2.<br>3. 22 Oct 2026, attached to robot-arms [#38](https://github.com/vertical-cloud-lab/robot-arms/issues/38).<br>4. A second 22 Oct photo on #38.<br>5. The front camera's still from the 30 Oct camera check, robot-arms `e1e21dd` `docs/issue-24/camera-check-2026-10-30/` (robot-arms #24). Its file name names a lab device, so `make_media.py` fetches it by blob SHA. | Each photo is fitted to 1280×720 over a blurred copy of itself and captioned. 2.6 s per photo with 0.6 s crossfades, 10.6 s. No video of the build exists. |

## Stills

| File | Source | What was done |
|---|---|---|
| `images/teaser.jpg` | `videos/teaser.mp4` at 3 s | Poster frame |
| `images/twin_vs_real.jpg`, `tape_pick.jpg`, `teleop.jpg`, `auger_swap.jpg`, `camera_mount_assembly.jpg` | Their clips at 10, 11, 8, 19 and 40 s | Poster frames |
| `images/atomize.jpg`, `lathe_cups.jpg`, `pour_viz.jpg`, `bofn_timelapse.jpg`, `swap_strategies.jpg`, `cell_build.jpg` | Their clips at 6, 4, 20.5, 21, 9 and 0.5 s | Poster frames |
| `images/robot_cell.jpg` | robot-arms `c0c0a16` `docs/media/mrs-2026/enclosure_cameras.jpg`: a composite of two stills from the 30 Oct 2026 camera check (robot-arms #40) | Resized to 1600 px |
| `images/mount_photos.jpg` | Two photos of the printed wrist-camera mount on the gripper, attached to robot-arms [#54](https://github.com/vertical-cloud-lab/robot-arms/pull/54), 30 Oct 2026 | Set side by side at 900 px tall |
| `images/auger_swap_twin.jpg` | robot-arms `2600668` `PiPER Sandbox Scripts/Digital Twin/docs/swap_augers_frames.jpg`. **Simulation.** | Resized to 1920 px |
| `images/apriltags.jpg` | Four panels:<br>a. robot-arms `f80fd0b` `PiPER Sandbox Scripts/Powder-Doser Workflow 1/test1-20261201/tags_seen.jpg`<br>b. `2600668` `PiPER Sandbox Scripts/AprilTags/printer_apriltags.jpg`<br>c. `2600668` `PiPER Sandbox Scripts/AprilTags/Tag Cubes/docs/cell_mpzy.jpg`<br>d. `f80fd0b` `PiPER Sandbox Scripts/Powder-Doser Workflow 1/layout.png` | Each fitted to a 960×640 cell and labelled a to d |
| `images/arm_accuracy.jpg` | robot-arms `e258e11` `docs/issue-19/test1-2026-10-16-shelf-to-start/test1_figure.png`: tape-pick test 1, 16 Oct 2026 (robot-arms #20) | Resized to 1375 px |
| `images/route_network.jpg` | digital-alloy-lab `a68b67d` `figures/al-lpbf-network/al-lpbf-network.png` (#284) | Resized to 2200 px |
| `images/tensile.jpg` | digital-alloy-lab `9ae2c34` `preliminary-data/tensile-alsi10mg-utah/stress-strain.png` (#282, #288). **Preliminary.** | Resized to 1080 px |
| `images/powder_sem.jpg` | digital-alloy-lab `9ae2c34` `preliminary-data/sem-eds-atomized-powders/nab-c63000-k7m2q9/sem_200x.png`: lot k7m2q9, 630 bronze atomized 27 Oct 2026, at 200× (1.150 µm per pixel) (#225) | Resized to 1200 px, with a 200 µm scale bar drawn to the source's pixel size |
| `images/powder_psd.png` | digital-alloy-lab `9ae2c34` `preliminary-data/infographic/data/k7m2q9_particles.csv`: the 5,937 particles segmented from that lot's SEM fields (#225) | Cumulative size distributions by count and by volume, using the thread's per-particle edge-bias weights, so D50 is 47 µm by count and 104 µm by volume, as in #225 |
| `images/lpbf_section.jpg` | digital-alloy-lab `61c286c` `desktop-lpbf/cad/img/low/section.png` (PR #266). **Render.** | Re-encoded at 1400 px |
| `images/lpbf_cfd.jpg` | digital-alloy-lab `61c286c` `desktop-lpbf/analysis/out/cfd/midplane_coarse_r6.png` and `midplane_fix200_r6.png` (PR #266, [`gas-flow.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c/desktop-lpbf/gas-flow.md)). **Simulation.** | Stacked. Each title is replaced by a short header, and the top panel's x axis is dropped |
| `images/lpbf_dem.jpg` | `videos/lpbf_dem.mp4` at 4.5 s | Poster frame |
| `images/talk_title.jpg`, `talk_remote_dose.jpg`, `talk_vertical_lab.jpg` | The Fall MRS 2026 talk, [`eUNQRj4TdqA`](https://youtu.be/eUNQRj4TdqA), at 2, 935 and 1815 s | Posters for the click-to-play embeds |

## Data in the text

- **The run table** in *Making powder* is from
  [`atomizer-runs/runs.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8320f13/atomizer-runs/runs.csv)
  at `8320f13`, which links each row to its sources in #219.
- **Numbers in the text** (tensile values, yields, speed-ups, pixel errors) each link to the comment
  they come from.

## Embedded and linked videos

The talk is embedded click-to-play from `youtube-nocookie.com`, so nothing loads from YouTube until
someone presses play. The page also links these public videos:

- the robot arm: `E3Q9NqakqIE`, `QHEysggd8S4`, `iP7FLfve1CI`, `M5MEyZLKfgI` and `sYAtdW0rxBI`;
- making powder: `A9JGApq1X-A`, `z6rwmQW_3Vg`, `2wMgeI-E7zw`, `Kv9DT3Vo0GE` and `07QOPRHIEvw`;
- talks, twins and designs: `eUNQRj4TdqA`, `Pz7hxqfODmE`, `7DjfEBGe4Jw`, `b3kamYpyCpo`,
  `s2SrsYvCxkE` and `X_4BOucR8GU`.
