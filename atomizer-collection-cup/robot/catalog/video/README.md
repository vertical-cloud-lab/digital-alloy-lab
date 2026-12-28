# Video: the fixed UR10e changing the catalog cup (work in progress)

A 1–2 minute simulation of the UR10e, bolted down at the base the folder chose in CB 154, changing the pot of the
all-catalog cup (`robot/catalog/`). It replaces the twist-collar cup's clip.

This folder only draws. The cup, the support and their fit come from `robot/catalog/` (`cad_k.py`, `params_k.py`,
`out/fit.md`); the machine, the arm's kinematics and its base from `robot/` (`cad_r.py`, `ur_reach_r.py`,
`fixed_base_r.py`, `out/ur_path.json`). The arm moves only along a path that has been solved there. A step no
solved path covers is drawn with the arm parked and a badge saying so: **BY HAND** or **NOT WORKED OUT YET**.

| File | What |
|---|---|
| `scene_v.py` | the meshes (tessellated from the CAD, cached in `/tmp`), the pedestal, the pot stand and the arm |
| `storyboard_v.py` | every frame's state: the arm's joints, where the pots, clamp and cap are, the cameras and the captions |
| `render_v.py` | renders the frames (two views and a caption band, 1920 × 1080, 30 fps), encodes the MP4, and makes a contact sheet of sampled frames |

```bash
xvfb-run -a python robot/catalog/video/render_v.py frames       # PNG frames into /tmp/catalog_video_frames
python robot/catalog/video/render_v.py encode                   # out/catalog_cup_ur10e.mp4
python robot/catalog/video/render_v.py contact                  # out/contact_sheet.png
```
