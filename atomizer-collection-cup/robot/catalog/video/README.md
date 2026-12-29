# Video: the fixed UR10e changing the catalog cup

A 103 s simulation of the UR10e, bolted down at the base the folder chose in CB 154, changing the pot of the
all-catalog cup (`robot/catalog/`), with the Dixon toggle clamp on the upper joint. It replaces the twist-collar
cup's clip ([RFvjUSDNbbk](https://www.youtube.com/watch?v=RFvjUSDNbbk)).

**On YouTube (unlisted): [cgjIHmbLaeo](https://www.youtube.com/watch?v=cgjIHmbLaeo)**, uploaded 2026-12-29 from
commit 295302d6; `out/youtube.json` keeps the description as uploaded. That description says one of the four
changes of configuration happens while the arm holds a pot; it's two, one each way (the captions on screen are
right). The upload token can't edit a description, so `upload_v.py` now has the corrected text for YouTube Studio.

This folder only draws. The cup and the support come from `robot/catalog/` (`cad_k.py`, `params_k.py`). The support
includes the bracket that holds the clamp's fixed half and the alarm thermocouple's leaf.
The clamp, its layout and the arm's path come from `clamp_ur.py` and `out/clamp_ur_path.json`, for the option that
study chose: `dixon_L2`, with the hinge at the back and the pot sliding out to the left. The machine, the arm's
kinematics and its base come from `robot/` (`cad_r.py`, `ur_reach_r.py`, `fixed_base_r.py`, `out/ur_path.json`).

## What the arm does, and what it doesn't

**It moves only along the solved path.** That covers the lever (open 0–110°, unhook 0–8 mm, swing the free half
0–95°), the pot (reach in, grip, slide 160 mm, lift 100 mm) and the carry to the stand's nest. Refit is the same
frames backward. Between the run's frames, each video frame is solved with `ur_reach_r.ik` from the frame before.
So the tool stays on the run's tool frames and the arm stays on its branch. `storyboard_v.track` checks that each
segment ends on the run's joint angles, to 0.5° (they agree to 0.01°).

**The rest is marked, not animated:**

| On screen | What | Why |
|---|---|---|
| **NOT WORKED OUT YET** (cross-fade) | the arm changes configuration 4 times: lever → pot, lift → carry, and both again on the way back | the run solved the lever, pot and carry segments on different branches (the elbow flips), and not the moves between them. Two of them happen while it holds a pot (lift → carry going out, carry → pot coming back), so they may need a regrip |
| **BY HAND** | capping the full pot: a second cap, gasket and toggle (the catalog README) | no arm path for it |
| **BY HAND** | swapping the pots in the stand | the refit runs the carry backward from the nest the full pot was set in, so the clean pot has to be there; picking it from its own nest isn't solved |
| **PROPOSED, NOT BUILT** | checking the clamp is closed | `clamp_ur.md`'s proposal: the arm's pose, its wrist force sensor feeling the snap, an inductive sensor at the front of the plate, the leak-up rate |

The reach-in's two approach frames (80 and 40 mm out) were solved by `clamp_ur.py`, but their joint angles weren't
saved, so they're re-solved here from the grip's pose. The clamp's sizes (lever, link, hinge lug) are
`clamp_ur.CLAMPS`' estimates until a bench test.

**Drawn for the video, not designed:**
- the stand's two nests: the twist-collar cell's stand plate (`ur_path.json`, 170 mm pitch) with a 3 mm ring per
  nest, open where the lower clamp's hinge lug reaches the band's bottom;
- the person's hands;
- the cap's toggle, drawn as the upper clamp closed.

Every pot in the stand is turned the same way, by the carry's yaw (`scene_v.nest_yaw`). So the clean pot waits
turned as the full one is set down, and it reaches the cone as the full one left.

## Files

| File | What |
|---|---|
| `scene_v.py` | the meshes (tessellated from the CAD, cached in `/tmp`), the Dixon clamp per state (from `clamp_ur.clamp_points`), the bracket, the pedestal, the pot stand, the ghosted room, the arm and the 2F-85 envelope |
| `storyboard_v.py` | every frame's state: the arm's joints, where the pots, clamp and cap are, the cameras and the captions |
| `render_v.py` | renders the frames (two views and a caption band, 1920 × 1080, 30 fps), encodes the MP4, and makes a contact sheet of sampled frames |
| `check_v.py` | overlap check of the frames (VTK triangle collisions): `out/check.md` |
| `upload_v.py` | the YouTube description with a timestamp for each caption; uploads unlisted |

```bash
xvfb-run -a python robot/catalog/video/render_v.py frames [a:b]   # PNG frames into /tmp/catalog_video_frames
python robot/catalog/video/render_v.py encode                      # out/catalog_cup_ur10e.mp4
python robot/catalog/video/render_v.py contact                     # out/contact_sheet.png
xvfb-run -a python robot/catalog/video/check_v.py 6                # out/check.md, every 6th frame
python robot/catalog/video/upload_v.py describe                    # the title and description
```

It needs CadQuery, PyVista, SciPy, Pillow and imageio-ffmpeg. Rendering takes about 0.4 s a frame for each process,
so split the frames over a few processes. Give each process its own display (`xvfb-run -n 101 …`, `-n 102 …`):
two `xvfb-run -a` started at the same moment can pick the same one, and the second then fails.
