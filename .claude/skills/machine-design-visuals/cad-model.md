# A parametric CAD model that every check imports

**Contents:** [The model](#the-model) · [Bought parts](#bought-parts) · [Interference sweep](#interference-sweep) · [Build animations](#build-animations) · [Audit what was drawn](#audit-what-was-drawn) · [Motion from real data](#motion-from-real-data) · [Rendering](#rendering) · [In the worked example](#in-the-worked-example)

Build the machine once, as code (CadQuery 2.8 on Python 3.12 here), and have every analysis, table, picture and video
build it from that code in memory. A number copied into a separate script goes stale at the first design change.

## The model

- `build(config)` returns a list of named parts. Give each part a small dataclass with what the checks and the
  pictures need: `name, shape, color, step, explode, group, bom, mcm, mat, mass_kg, opacity, module, section, tags`
  (`mcm` is the catalog part number, `step` the assembly step, `explode` the offset it flies in from).
- Mass is the catalog mass for a bought part, else volume times its material's density. The mass budget, centers of
  mass and load cases all read these.
- Keep in the model, not in the scripts: the named assembly steps, each motion group's range, and every removal or
  insertion path as waypoints (a module's swap path, say). The interference sweep, the robot checks and the
  animation then use the same path.
- Keep each machining operation's removed solid. The animation subtracts them in order, and its end state can be
  checked against the finished part by volume.
- Analyses call `build()` and work on the solids in memory, with no STEP round trip (write STEP for people and
  vendors). A completeness audit maps every part to a BOM line and flags unpriced, generic, custom, missing and
  inconsistent ones.

## Bought parts

- No illustrative parts. Draw every screw, insert, pin, spring, lens and valve as the catalog part you would buy,
  put each fastener where it goes, and cut its hole in the parts it joins.
- Rebuild each bought part from the vendor's dimensions and check it by volume against the vendor's own CAD. The
  vendor's file can stay out of the repository if its license requires; record the volume match.
- Re-run the interference sweep whenever a stand-in is replaced by the bought part. Real parts have noses, flanges
  and cable exits that stand-ins leave out.

## Interference sweep

Mesh booleans are fast and approximate; exact B-rep booleans are slow and decide. Screen with the first, confirm
with the second, and count zero interferences as the pass. As run:

1. Tessellate each part at a 0.05 mm chord into a manifold3d solid (its convex hull if manifold3d rejects the mesh).
2. In each machine state (for example door open and shut, module docked and removed), intersect every pair whose
   bounding boxes touch. Re-compute any pair sharing more than 0.5 mm³ with OpenCascade's exact boolean on the
   B-rep; more than 0.5 mm³ there is an interference.
3. List designed contacts (a nut on its screw, an O-ring in its groove, a hose on its flange) in a `JOINTS` table and
   report them with the results; never drop them silently.
4. Sweep each motion group (recoater, piston, doors, drawer, lift stage, each removal path) through 25 positions.
   Measure the FCL distance (0.2 mm tessellation) from every moving part to its neighbors within 15 mm and list every
   gap under 3 mm, so near misses show up as well as clashes.
5. Repeat for every configuration (each plate size, each optional module).

- Keep the tessellation chord well below the tightest designed clearance: a 0.4 mm chord against a 0.1 mm fit puts
  facets inside the mating part and reports false clashes. Use a finer chord on the parts with tight fits.
- A physics engine's contact depth is not interference: its convex pieces fill bores. Let the exact sweep decide, and
  label any engine contact with the sweep's verdict.

## Build animations

- The animation only moves parts; it never builds geometry. Add every part to the scene once, then set only
  visibility and transform (`user_matrix` in pyvista) on each frame.
- Parts that fly in along straight lines from their explode offsets ignore collisions on the way in. Call such a
  video an overview, not an assembly plan; whether hands or a robot can do each step is a separate check.
- Make scale obvious: a familiar object (a soda can), a 300 mm rule, dimension lines and a person. Reviewers can't
  judge size from a render of a machine alone.
- Use one fixed camera per setup, and move the part only when the machine really indexes it. Run repetitive
  steps 2 to 4 times faster and slow down where a step is new.
- People drawn from primitives or lofted sections tend to look wrong. Build the figure from MakeHuman's CC0 asset
  files (read directly, no AGPL code, downloads pinned by sha256) and pose it with its skeleton in a relaxed pose; the
  rest pose's splayed fingers read as claws. Saturated clothing colors blotch in a GIF palette.
- Draw captions as PIL panels composited onto each frame; VTK text can run off the frame at high resolution.
- YouTube needs every chapter to be at least 10 s long; merge or pad shorter ones before uploading.

## Audit what was drawn

A planner checks the motions it planned. A video also shows moves nobody planned, parts appearing in a gripper,
people and tools; an audit that covered only the arms reported zero and was wrong. Audit the frames themselves:

- Record every drawn frame's meshes and transforms, and replay them offline.
- Check everything that moves against every visible actor at least 30 % opaque: bounding boxes first, then
  python-fcl BVH (OBBRSS) on the drawn triangles.
- Depth is the shortest translation that frees the pair: try 26 directions on a ladder of 1.5, 3, 6, 12, 25, 50 and
  100 mm, then bisect. Shrink one mesh 0.3 mm first so zero-clearance fits read as touching.
- A pair deeper than 1.5 mm is a violation unless it is on a short allowed list (a screw in its hole, a held part in
  its fingers, layers of clothing). List pairs that never move relative to each other separately: they are the CAD's
  own overlaps.
- Re-measure each remaining pair on fine (0.1 mm) meshes to split real clipping from mesh artifacts, then classify
  what is left pair by pair.
- For walking people and mobile bases, measure stance-foot slip, gliding and driving in reverse. Bases should pivot,
  drive straight, pivot.
- Check the encoded file's pixels: at most 10 camera jumps a minute, a median steady shot of at least 4 s, at most
  15 % of shots under 2 s, and a 95th-percentile pan of at most 1/7 frame width a second.
- Drawing bugs to look for: a held part drawn at the gripper's tool center point instead of that of the tool holding
  it; grips drawn closing from the previous step's opening; a recorder that stores only part of a re-meshed body.

## Motion from real data

- Where real data exists, drive the motion from it, not from made-up paths: tool paths from real CAM programs
  (FreeCAD 1.0.2 CAM), cut in a voxel stock simulation (0.75 mm voxels) that is checked against the CAM's times and
  removed volume, with the cutter drawn only along program lines; logged motion from a machine that has run. Show a
  step that could not be planned as a title card, never as an animation.

## Rendering

- pyvista `Plotter(off_screen=True)` under `xvfb-run -a -s "-screen 0 1920x1080x24"` with software OpenGL (Mesa
  llvmpipe), no GPU. Three lights, SSAA (FXAA takes about half the time), tessellation at 0.3 mm and 0.35 rad,
  feature edges at 40°. Render in a separate process from any solver, so VTK's memory never adds to a solve.
- Pipe raw RGB frames into ffmpeg's stdin (`-f rawvideo`) instead of caching PNGs. For 4K:
  `-c:v libx264 -preset veryfast -crf 14 -tune animation -pix_fmt yuv420p -g 36`; for small previews,
  `-c:v libx264 -pix_fmt yuv420p -crf 24 -movflags +faststart`. imageio-ffmpeg ships a binary if the machine has none.
- GIFs: at most about 200 frames each, 720 px wide, one median-cut palette (160 colors) for the whole GIF, 110-120 ms
  a frame. Current imageio reads `duration` in milliseconds: `imageio.mimsave(path, frames, duration=120, loop=0)`.
  `duration=0.12` stores a 0 ms delay, so check the delay in the written file.
- Make a contact sheet (a few frames per chapter) and look at it before anything is uploaded.

## In the worked example

The model grew from about 120 to 276 parts. The first low layout had about 20 clashes, one a door hinge angle with the
wrong sign, and none in any state or sweep for the three plate sizes after the fixes; the sweep took 0.5-6 min for
118-276 parts (21 min in one re-run). Re-run after the window was drawn as the bought part, the sweep found the
f-theta lens's nose 161 mm³ inside its riser. In the two-robot build video, three audit rounds took the busiest
chapter from 209 pairs, some over 100 mm deep, to no real clipping.

Source scripts: [model](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/lpbf_low.py), [interference](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/interference.py), [build render](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/render_build.py), [frame audit](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/robotbuild/scene_audit.py), [video QA](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/robotbuild/video_qa.py), [G-code simulation](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/cad/robotbuild/gcode_sim.py)
