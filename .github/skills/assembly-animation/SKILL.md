---
name: assembly-animation
description: >
  Make an assembly or build-progression animation in which every step can be
  seen and every motion is possible: ghost what stands between the camera and
  the part going in, mute what is already in, cut a section for steps inside
  something, pick each step's camera by a measured visibility score and move
  it smoothly, and report the visible fractions (the active part at least
  70 %, its mating features at least 90 %, while the joint is made). Carries
  over what DAL's fast-track progression videos learned: checked paths in
  assembly order, doors swung on their hinges, lines grown along their spine,
  the frame audit, the camera check, narration heard back, quiet uploads.
allowed-tools: read, search, edit, execute
---

# Assembly animation

For build and assembly videos drawn from the CAD model (the fast-track progression video of #363, PR 266's
robot-build videos). The viewer should see each part go in, see what it joins, and never see a part pass through
another. Each of those is measured on the frames, not judged by eye: the visible fractions by an ID buffer, the
paths by the frame audit, the camera by the camera check, the narration by speech recognition.

Reference implementation of the measurements: [`desktop-lpbf/fast-track/video/visibility.py`](../../../desktop-lpbf/fast-track/video/visibility.py)
(numpy and pyvista; self-test: `xvfb-run -a python desktop-lpbf/fast-track/video/visibility.py`).
The engine it fits: [`video/engine.py`](../../../desktop-lpbf/fast-track/video/engine.py),
[`scene.py`](../../../desktop-lpbf/fast-track/video/scene.py), [`v2/render2.py`](../../../desktop-lpbf/fast-track/video/v2/render2.py).

## Checklist

- [ ] Every part is drawn from the model's own meshes, the same ones the checks use.
- [ ] Parts go in in assembly order: after what they mount on, internals before the lid or door over them, a tube
      or cable after both fittings it joins.
- [ ] Every move is on a checked path, and the frame audit finds no part passing into another in any drawn frame.
- [ ] Doors and lids swing about their real hinges; lines grow along their spine. Nothing fades in place to dodge a
      path; where a fade is left, the panel says what holds the part.
- [ ] Each step: the active part and its mates in full color, installed parts muted, parts in front of the active
      part at 10-30 % opacity or as ghosted outlines, a section cut if the step happens inside something.
- [ ] Each step's camera is the best of its candidates by visibility score; when the part goes out of view the
      camera moves smoothly, not by a cut.
- [ ] Measured on the frames and reported: the active part at least 70 % visible and each mating feature at least
      90 % while the joint is made.
- [ ] A contact sheet was checked before every frame was rendered.
- [ ] The camera check passes, chapter by chapter and for the whole video.
- [ ] The narration was heard back with faster-whisper and the real slips fixed.
- [ ] Uploaded public without notifying subscribers (unlisted for a partial cut), set at upload.
- [ ] The README says which visuals were not redone after the last change.

## 1. Draw each step so it can be seen

1. **The active part and its mates in full color.** The active part is the one going in; its mates are the parts
   it joins in this step (what it sits on, bolts to, plugs into, or slides along).
2. **Installed parts muted:** their color blended about 60 % toward a light gray, edges kept but faint, so the eye
   goes to what moves.
3. **Parts between the camera and the active part at 10-30 % opacity, or as ghosted outlines** (feature edges only,
   faces hidden or at 10 % or less). Find them with `occluders(meshes, active, cam)`, which gives each one's share
   of the active part's pixels; ghost those above about 2 %. Fade them over half a second, not in one frame.
4. **A section cut for any step that happens inside something** (in a box, behind a panel, down a bore):
   `normal, origin = cut_plane(cam, through=joint_point)`, then
   `section(meshes, normal, origin, which=housings, cap=True)`. Cut only the housings, never the active part or its
   mates; draw the cut face in one flat color and say "section view" on screen.
5. **No hands or figures doing the work**: the parts move on their own (a figure standing still for scale is fine).

## 2. Choose the camera by measured visibility

1. Candidates: the chapter's fixed cameras plus `around(center, dist)` around the active part and its mates.
2. `k, rows = score_cameras(meshes, active, mates, candidates, prev=cam, features=[(active, pts, nrm)])`:
   the weighted visible fractions of the active part, its mates and the mating features, less a penalty for a big
   move from the current camera; `candidates[k]` is the best. A row is `ok` when the active part reaches 70 % and
   every feature 90 %.
3. Keep the current camera while it is still `ok`. Move only when the active part drops below 70 % (or a feature
   below 90 %) or leaves the frame, and then move smoothly: `new = candidates[k]`,
   `smooth_path(cam, new, frames_for(cam, new))`, an eased orbit sized to the camera check's speed limit. Don't come
   straight back: hold each new camera at least 5 s.
4. The camera check ([PR 266's `video_qa.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-260-20261113-2332/desktop-lpbf/cad/robotbuild/video_qa.py),
   run on the final MP4's pixels, 320 x 180 gray): at most 10 jumps a minute, at most 3 % jump frames, median steady
   run at least 4 s, at most 15 % of runs under 2 s, 95th-percentile camera speed at most 1/7 frame width a second.
   Give it each chapter's exact first frame (`--compose-json`), not whole seconds. Open every chapter on a shot held
   at least 5 s, and carry big parts slowly enough that they don't fill the picture from one frame to the next (the
   check reads that as a cut).

## 3. Measure and report visibility

- **Thresholds:** at least 70 % of the active part visible and at least 90 % of each mating feature (the bore, the
  dowel, the port, the flange face, the connector) **while the joint is made**: the frames of the step's last leg,
  when the part is within `engine.SEAT_MM` (25 mm) of its place, and the hold after it.
- **How:** an ID buffer, every part in its own flat color with lighting, anti-aliasing and smoothing off, at
  320 x 240 (the 1440 x 1080 picture's aspect; the frame's edges count, so a part half out of the picture is at most
  50 % visible). The visible fraction is the part's pixels in the full scene over its pixels drawn alone. Give a
  feature as a sub-mesh of its faces, or as points on the part (projected and tested against the depth buffer) with
  their outward normals: depth alone can't tell a face seen edge-on or from behind (it read 0.40 in the self-test,
  0.00 with normals). Measure **after** ghosting, with `see_through=` the ghosted parts, and with the section cut
  applied.
- **Pass only what is drawn at that moment**, each placed as the frame draws it (`xforms`: the engine's off + stage,
  or a 4 x 4 matrix such as `hinge()` gives), and pass the same mesh objects each time (the plotter caches them).
- **In code**, with the engine's state `st` at time t and the frame's camera `cam`:

  ```python
  import visibility as VZ                                   # desktop-lpbf/fast-track/video/visibility.py
  names = [n for n in tl.actors if st[n]["vis"]]            # what this frame draws
  meshes = [pd[n] for n in names]                           # the same PolyData objects every call
  xf = [st[n]["off"] + st[n]["stage"] for n in names]       # placed as the frame draws them
  a = names.index(active)
  ghost = [j for j, share in VZ.occluders(meshes, a, cam, xforms=xf) if share > 0.02]
  v = VZ.visibility(meshes, a, cam, xforms=xf, see_through=ghost)                       # v["fraction"] >= 0.70
  f = VZ.feature_visible_fraction(meshes, a, pts, cam, xforms=xf, see_through=ghost, normals=nrm)  # >= 0.90
  ```

  `pts` and `nrm` are points on the active part's mating feature and their outward normals, in the part's own
  frame; they move with it.
- **Report** per chapter, as JSON next to the video and a table in its README: step, active part, the lowest and the
  median visible fraction over the joint's frames, the lowest feature fraction, what was ghosted, whether a section
  was cut, pass or fail. A failing step says why, and goes under "Not done" until it is fixed.

## 4. Paths, order and motion

- **Checked paths.** Plan by taking the finished stage apart and reversing it (`v2/story2.py`'s `_disasm`): a group
  goes out when nothing still in place rests on it (touching within 0.6 mm and higher) and a straight or two-leg path
  is clear, checked every 25 mm and then every 2 mm with python-fcl; a grid search gets it out from under an
  overhang. Reversed, that is the order and the paths in. Planning chapters 2-7 this way took version 2.1 from 771
  fade groups to 271.
- **Assembly order:** a part goes in after what it mounts on; internals before the lid or door that closes over
  them (a lid goes on after its box is filled); a tube or cable after both fittings it joins; a part dropping onto
  another waits for it to land, and no part passes one still moving.
- **Doors and lids swing about their real hinge axes**, not fade: turn the door's vertices about the hinge (as
  `hinge(point, axis, degrees)` gives), hold it open in the planner's world while parts go in behind it, and close it
  after. A part that only fits through its opening tilted (the 306 x 245 mm deck plate through a 342.9 x 241.3 mm
  door opening) has to turn as well as move.
- **Lines grow along their spine** ([`v2/patches/lay-fix.patch`](../../../desktop-lpbf/fast-track/video/v2/patches/lay-fix.patch)):
  each vertex takes the arc length of the nearest point of the line's spine, the line is subdivided to 4 mm edges,
  and the unlaid part collapses onto the laid corners of the triangles the cut crosses. Fittings and any piece under
  100 mm go in whole. Collapsing onto the centroid of the last 4 % instead put caps up to 53 mm into the parts a hose
  ran past.
- **The frame audit** ([`v2/audit2.py`](../../../desktop-lpbf/fast-track/video/v2/audit2.py)) replays every drawn
  frame: python-fcl on the drawn triangles, the mover shrunk 0.3 mm, penetration over 26 directions, 1.5 mm allowed.
  A part drawn with other than the model's own vertices (a line being laid) counts as moving. The pass is zero moving
  pairs; the model's own overlaps at rest are listed apart.
- **The end of every chapter is the model's next state** (`verify_end`: every part within 0.6 mm of its place,
  nothing drawn twice, nothing extra).

## 5. Rendering

- **PyVista 0.49: call `pl.render()` before every `pl.screenshot()`** on a reused plotter. `screenshot()` reads the
  front buffer without rendering again, so without it a turntable comes out frozen on one picture.
- Open the render window before a long planning step (`FT_V2_EARLY_GL=1`): a display that went away while a chapter
  planned for minutes cost chapter 3 three runs.
- Render offscreen under `xvfb-run -a`, one process per chapter, at most two at a time on the 4-vCPU runner, in the
  foreground, and push each finished piece; a backgrounded render dies with the runner.
- Look at stills first (`render2.py N --stills 6`, a contact sheet) before drawing every frame.
- Draw text with PIL on the finished frame (`compose2.py`), not in the 3-D scene.

## 6. Narration and upload

- **Narration:** synthesized (`v2/narration2.py`: Kokoro-82M through kokoro-onnx, a stock voice, no clone), leveled,
  placed at each chapter's start, each chapter held until its passage ends. **Hear it back** with faster-whisper
  (`base.en`, int8, CPU; `narration2.py check`): difflib's word-match ratio per passage, and read every miss. Numbers
  and names heard as digits or near-homophones are fine; a real slip ("First bars" heard as "It bars") gets rewritten.
- **Upload** with `youtube/yt_service.py` (on `main`): a finished cut public with `notifySubscribers=False`, a
  partial one unlisted, never private. Set it at upload: the repo's upload-only token can't change privacy
  afterwards (that takes the full-control token or YouTube Studio). The description says which version it
  supersedes; earlier versions stay as they were.

## Sources

- autonomous-cnt-growth's `assembly-instructions` and `cad-and-visualization` skills,
  [autonomous-cnt-growth@1285f3f](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/tree/1285f3f/.claude/skills)
  (MIT; the material they adapt and its notices are in that folder's `NOTICE.md`): build order as a person builds,
  replay before rendering, real assembly paths, a cutaway only when the step goes inside, stills before every
  frame, no figures doing the work, PIL text, saying which visuals were not redone.
- DAL's fast-track progression video, version 2.1
  ([`desktop-lpbf/fast-track/video/v2/README.md`](../../../desktop-lpbf/fast-track/video/v2/README.md), #363): the
  disassembly planner, the frame audit, the lay fix, the hinge note, the camera check's limits, narration and the
  upload.
