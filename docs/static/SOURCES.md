# Sources for the project page

Every clip and image under `docs/static/` comes from a public video on YouTube or a file in a
public `vertical-cloud-lab` repo at a pinned commit. [`make_media.py`](make_media.py) rebuilds
them all:

```bash
python make_media.py fetch --proxy socks5://127.0.0.1:1080   # sources into /tmp/dal-page-src
python make_media.py build                                    # clips and stills
python make_media.py teaser                                   # the teaser
```

YouTube refuses datacenter IPs, so in CI `fetch` runs through an SSH SOCKS tunnel to a lab Pi.
All clips are silent H.264 (yuv420p, `+faststart`). Labels on a clip say when it is a render or
a simulation; everything else is real footage.

## Clips

| File | Source | What was done |
|---|---|---|
| `videos/teaser.mp4` | Four real clips, 0.5 s crossfades, a caption on each:<br>1. [`A9JGApq1X-A`](https://youtu.be/A9JGApq1X-A), 38 to 45 s. Atomizing 630 bronze, 10 Nov 2026, phone through the chamber window.<br>2. `piper_wrist_cameras_run3.mp4` (row below), 8 to 15 s.<br>3. [`E3Q9NqakqIE`](https://youtu.be/E3Q9NqakqIE), 70 to 79 s, at 1.5×.<br>4. [`M5MEyZLKfgI`](https://youtu.be/M5MEyZLKfgI), 24 to 45 s, at 3×. | The portrait atomizer clip is cropped to a 1080 px square around the plate and set over a blurred copy of itself. The tape-pick clip is cropped to drop its own captions. 1280×720, 25.5 s. |
| `videos/twin_vs_real.mp4` | robot-arms [`c0c0a16`](https://github.com/vertical-cloud-lab/robot-arms/blob/c0c0a16/docs/media/mrs-2026/README.md) `docs/media/mrs-2026/piper_wrist_cameras_run3.mp4`. Run 3 of robot-arms #54, 30 Oct 2026. Only the top-left panel is real footage. | Scaled to 1280 px wide. |
| `videos/tape_pick.mp4` | [`M5MEyZLKfgI`](https://youtu.be/M5MEyZLKfgI), *PiPER camera-guided tape pick*, test 2, run 4, 16 Oct 2026 (robot-arms #19, #20). | Recorded at 14 fps; shown at 3×, 720 px tall. |
| `videos/teleop.mp4` | [`E3Q9NqakqIE`](https://youtu.be/E3Q9NqakqIE), *Teleoperation between SO-101 Leader and PiPER*, 13 Nov 2026 (robot-arms #68, #73). | 60 to 100 s, cropped to the leader arm, the laptop and the cell (1040×600 from x=240, y=120), shown at 1.5×. |
| `videos/auger_swap.mp4` | robot-arms [`2678913`](https://github.com/vertical-cloud-lab/robot-arms/tree/2678913/end-effectors/auger-swap) `end-effectors/auger-swap/renders/alt_a_cf.gif`. **Render.** | GIF to H.264 at 15 fps, 960 px wide. |
| `videos/camera_mount_assembly.mp4` | robot-arms [`c0c0a16`](https://github.com/vertical-cloud-lab/robot-arms/tree/c0c0a16/piper-camera-mount) `piper-camera-mount/renders/assembly_steps.gif`. **Render.** | GIF to H.264 at 15 fps, 760 px wide. |

## Stills

| File | Source | What was done |
|---|---|---|
| `images/teaser.jpg` | `videos/teaser.mp4` at 3 s | Poster frame |
| `images/twin_vs_real.jpg`, `tape_pick.jpg`, `teleop.jpg`, `auger_swap.jpg`, `camera_mount_assembly.jpg` | Their clips at 10, 11, 8, 19 and 40 s | Poster frames |
| `images/robot_cell.jpg` | robot-arms `c0c0a16` `docs/media/mrs-2026/enclosure_cameras.jpg` | Resized to 1600 px |
| `images/auger_swap_twin.jpg` | robot-arms `2600668` `PiPER Sandbox Scripts/Digital Twin/docs/swap_augers_frames.jpg`. **Simulation.** | Resized to 1920 px |
| `images/apriltags.jpg` | Four panels:<br>a. robot-arms `f80fd0b` `PiPER Sandbox Scripts/Powder-Doser Workflow 1/test1-20261201/tags_seen.jpg`<br>b. `2600668` `PiPER Sandbox Scripts/AprilTags/printer_apriltags.jpg`<br>c. `2600668` `PiPER Sandbox Scripts/AprilTags/Tag Cubes/docs/cell_mpzy.jpg`<br>d. `f80fd0b` `PiPER Sandbox Scripts/Powder-Doser Workflow 1/layout.png` | Each fitted to a 960×640 cell, with labels a to d |
| `images/talk_title.jpg`, `talk_remote_dose.jpg`, `talk_vertical_lab.jpg` | The Fall MRS 2026 talk, [`eUNQRj4TdqA`](https://youtu.be/eUNQRj4TdqA), at 2, 935 and 1815 s | Posters for the click-to-play embeds |

## Embedded and linked videos

The talk is embedded click-to-play from `youtube-nocookie.com`, so nothing loads from YouTube until
someone presses play. The page links these public videos on the lab channel: `eUNQRj4TdqA`,
`E3Q9NqakqIE`, `QHEysggd8S4`, `M5MEyZLKfgI`, `X_4BOucR8GU`, `Kv9DT3Vo0GE`, `07QOPRHIEvw`,
`sYAtdW0rxBI`, `Pz7hxqfODmE` and `b3kamYpyCpo`.
