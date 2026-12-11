# Ship cutaway render

`ship.png` is the destroyer in the poster's top-left panel: a 3D render of a generic US Navy
surface combatant (Arleigh Burke-like in layout, not any specific ship), cut open amidships to
show its copper-nickel seawater piping, with its nickel-aluminum bronze propellers at the stern.

- `render_ship.py` builds the whole scene in code and renders it.
- `ship.png`: 2600 x 1400 px, RGBA, transparent background.
- `ship_anchors.json`: pixel positions in `ship.png` (origin top-left; boxes are
  `[x0, y0, x1, y1]`) for leader lines: `propeller` (starboard hub center), `propeller_port`,
  `pipes` (a point on the fire main, the long pipe across the cutaway), `pipes_box` (the
  cutaway window), `hull_box` (the whole ship), `waterline_y` (the design waterline, inside the
  black boot-top band, at mid-length) and `waterline_ends`. The script computes them by
  projecting 3D points through the render camera
  (`bpy_extras.object_utils.world_to_camera_view`).

## Rerun

Blender 4.2.23 LTS, the official Linux x64 build from
<https://download.blender.org/release/Blender4.2/>, run headless:

```bash
blender -b -P render_ship.py -- --out .                                 # final: ship.png + ship_anchors.json
blender -b -P render_ship.py -- --out /tmp/draft --res 25 --samples 24   # quick draft
```

Other flags: `--lines 0` turns the outlines off, and `--save-blend file.blend` saves the scene.
The final render took about 2 min 45 s on a 4-core CPU.

## Render settings

Cycles on the CPU, 160 samples with adaptive sampling (threshold 0.01) and the OpenImageDenoise
denoiser, AgX view transform at +0.35 exposure, film transparent (no ground, so no contact
shadows). Light comes from a gray gradient world, a key sun from aft and above on the starboard
side, a rim sun from forward on the port side, a large soft area light behind the camera for
highlights on the metals, a small light on the stern gear and one inside the cutaway.
Freestyle draws 2 px outlines at 55% opacity so the shapes hold up when printed small.

## Liberties taken for legibility

- The propellers are drawn about 1.5 times the size of a real destroyer's (7.8 m across against
  about 5.2 m), and the shafts angle 4 degrees outboard, so the starboard propeller faces the
  camera a little more.
- The pipes are drawn far thicker than real ones: the fire main is about 1.4 m across here,
  against roughly 0.2 m on a real ship.
- The cutaway's end walls are angled along the camera's line of sight, so neither wall hides the
  pipes.
- The machinery is a simplified diagram of a seawater system: a sea chest with a grating on the
  hull bottom, a strainer, a pump, the fire main running fore and aft, two heat exchangers fed
  from it, and a discharge line.

## Sources and licenses

Everything in the image is built by `render_ship.py`: the hull lines, superstructure, piping,
propellers, materials and lighting. No downloaded models, textures or HDRIs are used. Blender
(GPL) is only the tool, and its license puts no terms on the images it renders.
