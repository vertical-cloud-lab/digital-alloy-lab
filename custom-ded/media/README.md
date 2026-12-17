# CuDED-1: assembly and run animation

![CuDED-1 depositing the copper test wall](poster.png)

[`cuded1-assembly-run.mp4`](cuded1-assembly-run.mp4): 1920 x 1080, 30 fps, 107.5 s (3225 frames), H.264
(CRF 24), 11.4 MB. No sound and no text: there are no titles, captions, labels, numbers or logos in any frame.
It is on YouTube, unlisted as a preliminary cut: [youtu.be/fiUeDxkCFAE](https://www.youtube.com/watch?v=fiUeDxkCFAE)
(uploaded 2026-12-17).

The video shows CuDED-1, the leading design in issue 469, being built part by part from the CAD exports and then
running. CuDED-1 is an IR fiber-laser, blown-powder DED machine: an XY ball-screw table moves the bed under a coaxial
head, which moves in Z on the roof of a steel, argon-purged Class 1 enclosure. Two powder feeders sit on top, and the
laser, the controls and the chilled-water loop are in the lower bay. The run deposits the CAD's 60 x 10 x 40 mm copper
test wall at the center of the substrate.

Geometry: the CAD worker's exports, `custom-ded/cad/out/parts.json` and `out/stl/*.stl` (branch `ded/cad` at
`3917089d`, written by `custom-ded/cad/model.py`). The 82 parts in build states 1 to 7 are used as they are, in world
millimeters at the home pose, with two exceptions. The lower-bay skins mesh is split into its three pieces so they can
go in one side at a time, and the CAD's test-wall part is left out because the run grows the wall instead. That makes
83 pieces in 42 steps. The robot variant (state 8) is a separate scene and is not shown.

## Storyboard as rendered

| Time (s) | What happens | Camera |
|---|---|---|
| 0.0-0.9 | Empty floor with a soft contact shadow | Wide, front right |
| 0.9-5.6 | The frame lowers onto the floor. The back wall (argon diffusers, O2 sample port) and the right wall (exhaust port) slide in through the open front | Wide |
| 7.6-14.3 | Motion and bed: Y stage, X stage, table, insulation and standoffs, heater, substrate and clamps, power meter | Eases in on the chamber |
| 15.7-26.5 | Z stage and head: Z column, Z carriage, bellows seat collar, the head unit (nozzle, window cartridge, focusing module, collimator, QBH receiver, powder ring and hoses), bellows with its top flange, clamp block and Z arm (seen from above), plate gland and its hose to the ring (seen from low down, through the ghosted roof) | Roof |
| 29.9-35.7 | Lower bay: drip tray, cooling skid with its heat exchanger, laser shelf, fiber laser, electrical cabinet (with HEPA housing and transformer), spare fiber coil | Lower bay, front right |
| 37.0-39.3 | Exhaust elbow at the port, then the exhaust hose laid along its route down to the HEPA housing | Right side |
| 40.6-44.8 | Feeder shelf, Y mixer, two powder feeders, their outlet hoses | Front |
| 47.4-52.3 | QBH connector, the process fiber laid from the laser up to the head, the hood over the Z tower and fiber loop | Front left; the hood from high at the front right |
| 54.9-56.2 | Main powder hose, mixer to head | Roof, front right |
| 60.2-73.7 | The camera circles the machine once. Each panel goes in on the side facing it: right lower-bay skin, gas panel and O2 analyzer, back skin, left skin, left chamber wall, front plate and LED bar, door hinges and interlocks, the door (it arrives open), lower-bay doors | Circling |
| 74.1-76.6 | The door swings shut, then the front of the enclosure turns translucent (a cutaway) | Starts a slow zoom to the nozzle (74.2-85.2) |
| 77.3-84.5 | Argon purge: a faint tint rises from the chamber floor and fades. The head lowers to its 12 mm standoff | Zooming in |
| 85.3 | Laser on: a thin bright beam and a glow at the nozzle tip. Four powder jets converge at the focus, 2 mm below the surface | Close-up |
| 85.6-92.3 | Two slow layers of four tracks each. The bed rasters under the fixed head, and the melt pool glows orange | Close-up |
| 92.3-99.2 | Time-lapse: 24 full-width passes grow the wall to 40 mm, with the melt pool riding along its top | Eases back (92.5-97.0) |
| 99.3-101.5 | Laser off. The wall cools from orange to copper and the head lifts | Still |
| 100.1-107.5 | A slow orbit of the finished wall inside the machine | Orbit |

The run is illustrative rather than to time: the first layers are slowed down, the rest is a time-lapse, and the melt
pool, beam, powder jets and spatter are drawn effects with no physics behind them. Its dimensions are the CAD's (12 mm
standoff, powder focus 2 mm below the surface, 60 x 10 x 40 mm wall). Track widths and layer heights are the script's
(`deposition_schedule` in `anim.py`).

## Files

- `anim.py`: the pipeline, with commands `plan`, `stills`, `render` and `encode`. It holds the build order (`STEPS`),
  the chapter cameras, the path planner, the camera timeline, the visibility measures, the run and the renderer.
- `scene.py`: loads the CAD exports, plus the collision world (python-fcl), the ID buffer and visibility measures,
  and the camera helpers.
- `visibility.json`: the plan's report. It covers every step's path, visible fraction and mate features; the cameras
  set or chosen per step; the frame audit; overlaps at rest; the door swing check; and the parts ghosted for the run.
- `cuded1-assembly-run.mp4`, `poster.png` (1280 x 720, frame 2888 at 96.3 s) and `contact.jpg` (12 frames, at 2.3,
  10.0, 20.5, 33.2, 43.0, 49.2, 64.9, 71.6, 78.9, 88.6, 96.3 and 103.3 s). `encode` writes all three; the poster and
  the contact sheet are frames decoded from the MP4 itself.

## How to re-run

Needs Python 3.12 with pyvista 0.49, vtk 9.6, trimesh, python-fcl, numpy, Pillow and imageio-ffmpeg, and Xvfb.

```bash
export CUDED_CAD=custom-ded/cad/out          # parts.json + stl/ from custom-ded/cad/model.py
export CUDED_WORK=/tmp/video-work/run        # plan.json and video segments (not committed)
export LP_NUM_THREADS=2
xvfb-run -a python custom-ded/media/anim.py plan                     # paths, collisions, cameras, visibility.json
xvfb-run -a python custom-ded/media/anim.py stills --size 640x360 --frames 300,1500,2900 --out /tmp/look.jpg
xvfb-run -a -n 171 python custom-ded/media/anim.py render --range 0:2311 &       # two processes, 1920 x 1080
xvfb-run -a -n 181 python custom-ded/media/anim.py render --range 2311:3225; wait
python custom-ded/media/anim.py encode                               # joins the segments, CRF 24
```

Run times on the shared 4-core runner: `plan` about 1.5 min, `render` about 16 min (two processes, about 0.3 s a
frame for the assembly and 1.3 s for the run), `encode` about 1 min. Under a busy Xvfb, some GL contexts never become
current (black frames or "Render window is not current"). `scene.make_plotter` probes each new window and keeps the
first one that reads back correctly.

## How it was checked

**Collisions.** Every group's path was checked outward from its place with python-fcl: coarse 12 mm steps, then
2 mm steps, with the mover shrunk by 0.3 mm and up to 1.5 mm of penetration allowed. Pairs that already overlap at
rest in the CAD may overlap that much. The frame audit then replayed the drawn poses: 595 group-frames checked,
0 pairs too deep. The door swing, from 100 degrees open to shut, was checked every 2 degrees and is clear (the hinges
are excluded, being the pivot). The only rest overlap flagged is the door with its hinges, where one contains the
other in the CAD.

**Visibility.** The brief's targets, as in the desktop LPBF animations: the part going in is at least 70 % visible,
and its mating features are at least 90 % visible. An ID buffer (every part drawn in its own flat color at 384 x 216)
gives the moving group's visible share in every third frame of its last 25 mm and its hold. Parts covering more than
2 % of it are ghosted, drawn at 18 % opacity, and it is seen through them. Its mates' features are up to 200 points
on each mate within 2 mm of the group. *Strict* is the share of all those points seen. *Facing* is the share seen of
the points on faces turned toward the camera.

All 42 steps pass. 27 pass strictly, and 15 pass on the facing side. For those 15, the unseen feature points are on
faces turned away from the camera, which no single view can show: the back of a rail behind a panel, or the inside of
a bore around a cylinder. The facing figure leaves out a mate when fewer than 15 % of its points face the camera. That
happens for some rails behind the walls, skins and front plate, whose strict figure is 0.00. The lowest visible share
is 0.73 (the bellows seat collar). Three steps have a camera of their own, found by a
sweep because the chapter camera and its 107 variations fell short:

- the clamp block, seen from above, because its seat on the top flange hides behind the collimator;
- the plate gland, seen from low down, because its hose runs under the flange;
- the hood, seen from high up, which brings the frame rails it lands on into view.

Two other steps chose a candidate camera automatically. The full table is below and in `visibility.json`.

**Camera.** The camera never cuts, and every move has a trapezoid speed profile (eased over its first and last
quarter). Moves between chapters take 2.8 to 4.8 s, and moves to a step's own camera 2.0 to 2.8 s. The zoom into the
close-up takes 11 s, and on a zoom the focal point moves with the distance, so its shift stays the same share of the
picture. The finished MP4 was measured with
the camera gate of the desktop LPBF robot-build video (`desktop-lpbf/cad/robotbuild/video_qa.py` on PR 266's
branch). Its picture-area mask was set to the full frame, since this video has no caption bar or panels. It passes:
there are no jumps, so the video is one continuous shot of 107.5 s. The camera moves in 64 % of frames, at a mean of
0.053 and a 95th percentile of 0.137 frame widths a second, against the gate's limit of 1/7 (0.143). The gate counts
any large moving object as camera motion, so its fastest frames here include the frame lowering in the first two
seconds and the bed rastering in the close-up.

**Frame check (no text, each part in view).** The renderer never adds a text, legend, axes, scalar-bar or logo actor
(`grep` finds only `show_scalar_bar=False`), so no frame can carry text. The contact sheet (12 frames from the MP4)
and 42 frames taken from the MP4, one from the seat of every step, were viewed: there is no text in any of them,
and each part is in the picture as it goes in. The visibility table gives the measured share for each seat.

## Choices and deviations from the brief

- **Order.** The back and right walls go in right after the frame, because they cannot pass the frame rails once the
  stages and roof parts are in. The lower bay (laser, cooling skid, cabinet) goes in before the feeders, so that the
  exhaust hose and the process fiber, which run from the lower bay up to the roof, can each be laid in one move. The
  main powder hose comes after the hood: it enters the hood through its side wall to reach the head, so the hood
  could not come down over it. The panels and door go in last, as asked.
- **The long hoses and the fiber** grow along their own centerlines from one end instead of flying in.
- **The door** arrives open and swings shut when the run starts. The open-door pose is the CAD's door group rotated
  100 degrees about the hinge line.
- **Cutaway.** For the run, the door, window, glove ports, front plate, LED bar, hinges, interlocks and the
  power-meter head stay at 10 % opacity, so the build can be seen.
- **Length.** The video is 107.5 s, longer than the 60 to 90 s asked for. A first cut with faster camera moves
  ran 90 s but failed the camera gate (95th-percentile speed 0.36 frame widths a second, plus one jump), so the moves
  were slowed down to pass it.

## Visibility per step

| Step | In at (s) | Parts | Path | Visible, min / median | Mate features, strict / facing | Result |
|---|---:|---:|---|---|---|---|
| frame | 0.9 | 5 | straight down from above | 1.00 / 1.00 | no mates | pass |
| back wall | 3.7 | 3 | straight in from the front | 0.79 / 0.79 | 0.00 / 1.00 | pass, facing side |
| right wall | 4.6 | 2 | straight in from the front | 0.95 / 0.95 | 0.00 / 1.00 | pass, facing side |
| Y stage | 7.6 | 3 | straight in from the front | 1.00 / 1.00 | 1.00 / 1.00 | pass |
| X stage | 8.5 | 3 | in from the front 40 mm above its place, then down | 1.00 / 1.00 | 1.00 / 1.00 | pass |
| table | 9.5 | 1 | in from the front 40 mm above its place, then down | 0.98 / 0.99 | 0.99 / 0.99 | pass |
| insulation | 10.5 | 2 | in from the front 40 mm above its place, then down | 1.00 / 1.00 | 1.00 / 1.00 | pass |
| heater | 11.4 | 3 | in from the front 40 mm above its place, then down | 1.00 / 1.00 | 1.00 / 1.00 | pass |
| substrate | 12.4 | 2 | in from the front 40 mm above its place, then down | 1.00 / 1.00 | 1.00 / 1.00 | pass |
| power meter | 13.4 | 2 | in from the front 40 mm above its place, then down | 1.00 / 1.00 | 1.00 / 1.00 | pass |
| Z tower | 15.7 | 3 | straight down from above | 1.00 / 1.00 | 1.00 / 1.00 | pass |
| Z carriage | 16.7 | 1 | straight down from above | 1.00 / 1.00 | 1.00 / 1.00 | pass |
| collar | 18.8 | 2 | straight down from above | 0.73 / 0.73 | 0.56 / 1.00 | pass, facing side |
| head | 19.8 | 8 | straight down from above | 1.00 / 1.00 | no mates | pass |
| bellows | 21.2 | 2 | straight down from above | 0.95 / 0.95 | 0.50 / 0.96 | pass, facing side |
| clamp | 23.3 | 2 | straight down from above | 0.96 / 0.96 | 0.47 / 0.95 | pass, facing side |
| gland | 25.5 | 3 | straight down from above | 0.88 / 0.91 | 0.46 / 1.00 | pass, facing side |
| drip tray | 29.9 | 1 | straight in from the back | 1.00 / 1.00 | no mates | pass |
| cooling skid | 30.8 | 2 | straight in from the back | 1.00 / 1.00 | 1.00 / 1.00 | pass |
| laser shelf | 31.8 | 1 | straight in from the back | 1.00 / 1.00 | 1.00 / 1.00 | pass |
| laser | 32.8 | 1 | straight in from the back | 1.00 / 1.00 | 1.00 / 1.00 | pass |
| cabinet | 33.7 | 3 | straight in from the front | 1.00 / 1.00 | no mates | pass |
| coil | 34.7 | 1 | straight in from the left | 1.00 / 1.00 | no mates | pass |
| exhaust elbow | 37.0 | 1 | straight in from the front | 1.00 / 1.00 | 1.00 / 1.00 | pass |
| exhaust hose | 38.0 | 1 | laid in place along its spine | 0.97 / 0.97 | 0.35 / 1.00 | pass, facing side |
| shelf | 40.6 | 1 | straight in from the right | 1.00 / 1.00 | 1.00 / 1.00 | pass |
| mixer | 41.6 | 1 | down 40 mm to the left of its place, then slid in | 1.00 / 1.00 | no mates | pass |
| feeders | 42.6 | 2 | straight down from above | 1.00 / 1.00 | 1.00 / 1.00 | pass |
| outlet hoses | 43.5 | 2 | laid in place along its spine | 0.94 / 0.94 | 0.45 / 1.00 | pass, facing side |
| QBH | 47.4 | 1 | straight down from above | 1.00 / 1.00 | 1.00 / 1.00 | pass |
| fiber | 48.3 | 1 | laid in place along its spine | 1.00 / 1.00 | 1.00 / 1.00 | pass |
| hood | 51.4 | 1 | straight down from above | 1.00 / 1.00 | 1.00 / 1.00 | pass |
| main hose | 54.9 | 1 | laid in place along its spine | 0.97 / 0.97 | 0.00 / 1.00 | pass, facing side |
| right skin | 61.0 | 1 | straight in from the right | 1.00 / 1.00 | 0.11 / 1.00 | pass, facing side |
| gas | 61.9 | 2 | straight in from the right | 0.99 / 1.00 | 1.00 / 1.00 | pass |
| back skin | 64.4 | 1 | straight in from the back | 1.00 / 1.00 | 0.11 / 1.00 | pass, facing side |
| left skin | 67.2 | 1 | straight in from the left | 1.00 / 1.00 | 0.22 / 1.00 | pass, facing side |
| left wall | 68.2 | 1 | straight in from the front | 0.95 / 0.96 | 0.00 / 1.00 | pass, facing side |
| front plate | 69.2 | 2 | straight in from the front | 0.90 / 0.92 | 0.00 / 1.00 | pass, facing side |
| door hardware | 70.2 | 2 | straight in from the front | 1.00 / 1.00 | 0.99 / 1.00 | pass |
| door | 71.1 | 4 | straight in from the front | 1.00 / 1.00 | 0.00 / 1.00 | pass, facing side |
| lower doors | 72.1 | 1 | straight in from the front | 1.00 / 1.00 | no mates | pass |
