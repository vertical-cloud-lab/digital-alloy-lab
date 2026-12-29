# Machining renders from posted G-code (issue 670)

`render.py` reads a part's posted programs, checks them, and renders each op as 3-D machining. It shows the
machine that runs the op, the vise or chuck, the stock, and the tool in its holder at the program's
stick-out. Material comes off as the tool cuts it. The rule for videos is in the
`machining-and-assembly-video` skill (`.claude/skills/`).

```bash
pip install numpy scipy pillow pyvista vtk cadquery-ocp      # and ffmpeg; Python 3.12
python machining/render.py machining/jobs/MK-22b/job.json --check                 # checks only (45 s)
xvfb-run -a python machining/render.py machining/jobs/MK-22b/job.json --stills 4  # a contact sheet per op
xvfb-run -a python machining/render.py machining/jobs/MK-22b/job.json --result    # every clip, then the part
```

Clips go to `/tmp/cnc_render/<part>/` (1920 × 1080, 30 fps), and checks to `jobs/<part>/out/checks.md`.

## The job file

`jobs/<part>/job.json` lists the part's STEP, the stock (a box, or `cylinder` for bar), and the ops in order.
The material carries over from op to op. For each op it gives:

- `machine`: `DM-1`, `VF-4`, `ST-25Y` or `bandsaw`;
- `program`: the posted file. Tools come from its header (`T2 = ... D12.700, STICK-OUT 45, FLUTES 32.0`), and
  `tools` overrides them;
- `rotation`: part axes to program axes, a signed permutation. Setups at other angles aren't simulated yet;
- `hold`: a vise (`vise`, `clamp` axis, gripped `faces`, `jaw_top`, `parallels_top`) or lathe jaws
  (`jaws`: `face_z`, `r_in`, `r_out`);
- `holders`: the holder per tool, from `tooling.HOLDERS`. By default an end mill gets an end-mill holder and
  anything else an ER32 collet chuck;
- `keep` (optional): the box that leaves the op, such as the blank off the bar;
- `models` (optional): makers' meshes (STL, or STEP) drawn instead of the built ones they `replace`, each with
  `path` (under `vendor-cache/`, never committed here), `replaces` (such as `["vise", "jaw"]`), `label`,
  and optional `scale` and 4 × 4 `transform` into the setup frame. The checks still use the built boxes, so make
  sure the two agree. Publish such a clip only if the maker's license allows it: `vendor-cache/` is for fit and
  fidelity checks, and its README forbids rendering or publishing its files. Haas's DM-1 model
  (`vendor-cache/haas/DM-1/`) grants no such use;
- `camera` (optional).

`features` names regions of the part, so the leftover list can say "the slot" instead of giving coordinates.

## What the checks do

The material is a voxel grid in the part's frame (0.25 mm for MK-22b). A tool is a stack along its axis: the
flutes cut; the shank, the holder, the spindle nose and a saw's collar and screw head only collide. Reported:

- **fail:** any non-cutting section in material, any rapid into material, and any section inside a jaw,
  parallel or chuck jaw;
- **warn:** under 2 mm to a fixture (3 mm to lathe jaws), and codes the reader skipped: work offsets past
  G54, cutter compensation, rotation, mirroring, polar interpolation, and a mill's A or B words;
- **reach:** X and Y travel with the vise at the table's center, and the spindle nose's height above the
  table against the machine's range;
- **leftover:** after the last op, material left on the part and part material cut away, compared with the
  STEP voxelized on the same grid. Regions thinner than `leftover_min_mm` (default 0.6 mm) are dropped.

## What is approximate

None of these are makers' CAD, and every frame says so. The sources were read on 2026-12-29. Haas offers STEP
and Parasolid models of each machine for collision checks in CAD/CAM (the DM-1's "3D Model (ZIP)"), but
neither the zip nor the site's terms allow publishing renders of them, so the clips keep these.

| What | Built from |
|---|---|
| Haas DM-1 | table 660 × 381, 3 T-slots of 16 mm at 125 mm, travel 508 × 406 × 394, nose to table 152-546 mm ([DM flyer](https://www.haascnc.com/content/dam/haascnc/assets/seriesflyers/20.01_dm_4_pager%20copy.pdf)) |
| Haas VF-4 | table 1321 × 457, 5 T-slots of 16 mm at 80 mm, travel 1270 × 508 × 635, nose to table 107-742 mm ([Haas UK](https://www.haas.co.uk/machines/vf-4/)) |
| Haas ST-25Y | 10 in. chuck, cut Ø298 × 572, Y ±51, BMT65 turret with 12 stations ([Haas UK](https://www.haas.co.uk/lathes/st-25y/)). The turret's shape is a stand-in |
| Kurt DX6 vise | jaw 6.0 × 1.735 in., 18.26 in. long, 4.36 in. base to jaw top, 7.39 in. wide ([Haas Tooling 05-0404](https://www.haastooling.com/p/05-0404)). Kurt offers free STEP files (product-config.net), which would replace this one |
| CAT40 holders | ER32 nut Ø50 ([Lyndex](https://www.lyndexnikken.com/wp-content/uploads/2026/01/02_TSC2024_ERColletChucks_WEBv4.pdf), [Haas Tooling 04-0011](https://www.haastooling.com/p/04-0011)), ½ in. end mill holder Ø31.75 nose ([04-0001](https://www.haastooling.com/p/04-0001)), flange Ø63.5. Lengths are shortened to typical gauge lengths |
| Tools | the program's diameter, stick-out and flute length. Flutes are drawn, not modeled |
| Bandsaw | no make recorded: a generic horizontal saw |

To use a maker's model, put it in `vendor-cache/` and list it in the op's `models`. Measure the shop's real
holders and stick-outs before trusting a holder finding.

## Not simulated yet

- the VF-4's rotary (A-axis indexing) and any setup that isn't axis-aligned;
- more than one work offset in a program (G54-G59, as in the four-bracket program);
- holds other than a vise or lathe jaws: soft jaws, the FX fixtures, a sheet on a board;
- radial live tools at C angles other than 0, 90, 180 and 270, the Y axis's lead grooves (drawn, not checked
  against the jaws), threads (a single pass at the minor diameter), and the boring bar's body;
- tool changes, spindle rotation and coolant (none are drawn).

## Tests

| Job | What it shows |
|---|---|
| [`jobs/MK-22b`](jobs/MK-22b/) | the bandsaw blank, PR 504's three DM-1 posts (O12221-O12223), and the slot cut with the route's slitting saw (`O12224`, written for this test). Checks: [`out/checks.md`](jobs/MK-22b/out/checks.md) |
| [`jobs/MK-04-lathe`](jobs/MK-04-lathe/) | PR 504's ST-25Y op 1 for MK-04 (O20401): facing, turning, drilling and boring on the axis, live axial and radial holes |

The test video (unlisted, rendered from this branch at `a40cddf4`) is https://youtu.be/P_K25n3zDbM, and
[`jobs/MK-22b/out/stills.jpg`](jobs/MK-22b/out/stills.jpg) has two frames from each MK-22b clip. Re-render both
after any change to a job or to the renderer.

Inputs are copies, so the test doesn't depend on the branches they came from. They are MK-22b's STEP from
`fab/out/xometry/step/MK-22b-pr364.step` on `claude/desktop-lpbf-fast-track` at `499a3a40`, and the
programs from PR 504's `shop/programs/` at `cf54bf05`. `EVERY-STEP-CLIPS.md` lists the every-step video's clips to replace.
