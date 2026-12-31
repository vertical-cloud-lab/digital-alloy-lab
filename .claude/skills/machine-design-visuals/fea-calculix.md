# Structural, modal and thermal FEA with gmsh and CalculiX

**Contents:** [What to do](#what-to-do-and-why) · [Setup](#setup) · [Solvers and memory](#solvers-and-memory) · [Idealizations](#idealizations-that-bias-results) · [Checks](#checks-before-trusting-a-result) · [Pictures](#pictures) · [Rules of thumb](#limits-that-are-rules-of-thumb) · [Worked example](#in-the-worked-example)

An optional recipe for stress, deflection, natural-frequency and heat-flow checks: a chamber under vacuum, a furnace
shell and its heater block, a gantry, an optics bridge, a manifold block. Run it where a handbook estimate (Roark,
Shigley, Timoshenko) lands within about a factor of two of its limit, or where the geometry defeats hand methods.
Elsewhere the handbook estimate is the check.

## What to do and why

- **Mesh the CAD solids themselves**, built from the parameter source, so a design change reaches the FEA. A copy
  exported once goes stale and nothing warns you.
- **Write one function per load case.** Each writes its criterion, result and a run record (UTC time, model commit
  with a dirty flag, node count, solver) to JSON and to a Markdown table. Another analysis can then import a case, and
  a record older than the model marks its result stale.
- **Know which way each idealization errs**, and near a limit run the less flattering one too.
- **Check a number by a second route** before a decision rests on it.

## Setup

- **Geometry:** export each body from the parametric model as BREP (CadQuery `exportBrep`) and read it with
  `gmsh.model.occ.importShapes`, with no STEP round trip. If others edit the model while you work, read it at a pinned
  commit (`git show <rev>:<path>`). Simplify on purpose and say so in the script: fill slots, gaps and grooves too
  thin to mesh; leave out fastener holes unless the failure is there (screw holes made one mesh 3.6 times larger, with
  slivers); stand in for heavy components with `*RIGID BODY` patches carrying `*MASS` elements; fuse bolted bodies
  only after a hand check (Shigley) shows the joint stays closed under the load.
- **Mesh:** gmsh 4.15.2 from pip; quadratic tets with straight sides (`Mesh.SecondOrderLinear=1`); the HXT 3D
  algorithm with the frontal one as fallback (HXT gave up on fused bodies). Permute gmsh's node order to CalculiX's
  C3D10 order and flip inverted tets. Size each body on its own: hmax/hmin of 3/0.8 mm suited small arms, 9/1.5 mm a
  chamber about 200 mm across.
- **Elements:** C3D10 for solids; CAX8 on a structured r-z grid for axisymmetric heat flow (no gmsh needed); a thin
  sector of C3D6/C3D8 for a disk; `SPRING2` for joint stiffness; `NLGEOM` for a soft gasket.
- **Loads and supports:** pick faces with bounding-box and centroid filters in model coordinates, taken from the
  parameter source so they follow the design. Pressure is a `*DLOAD` (0.101325 MPa for vacuum); a covered opening
  passes its cover's force to its flange; overpressure is the vacuum case reversed and scaled; gravity is a `GRAV`
  load; modes come from a `*FREQUENCY` step.
- **Thermal:** model a contact or a narrow gap as one element layer whose conductivity gives its conductance
  (k = h·t), and hold a set point with a secant loop on heater power. CalculiX can't carry an open-gap conductance in
  a heat-transfer step (its gap conductance needs mechanical contact) or a heater controller; a small solver of your
  own can, if you first match it to ccx on a case both can run (within 0.0005 K on one block). In an axisymmetric
  model ccx reports the reaction heat of the modeled sector: for a 2° sector, multiply by 180.
- **Materials** come from the parameter source, each with its source; welded heat-affected zones get their own
  allowable.
- **Install:** `sudo apt-get install -y calculix-ccx libglu1-mesa xvfb` (CalculiX 2.21 on Ubuntu, built with SPOOLES
  but without PARDISO or PaStiX), and a Python 3.12 venv with cadquery 2.8.0, gmsh 4.15.2, pyvista 0.49.2, numpy
  2.5.5, scipy 1.18.1 and matplotlib 3.11.2 (cadquery 2.8 has no wheels for Python 3.14). Run with
  `OMP_NUM_THREADS=2 xvfb-run -a -s "-screen 0 1920x1080x24" python fea.py <cases>`. The install as a whole is
  **untested** on a fresh machine, and no run tried PARDISO, PaStiX, a GPU or a CalculiX container.

## Solvers and memory

- The memory goes to ccx's direct solver, not to gmsh or the model (under 1 GB together). SPOOLES took more than
  4 GB on a 265,000-node lid and on a compact 115,000-node part, but 3.0 GB on a 141,500-node bridge: shape matters as
  well as node count.
- Use SPOOLES up to about 60,000 C3D10 nodes, where it fits in 4.5 GB, and `*STATIC, SOLVER=ITERATIVE CHOLESKY`
  above. Compare the two on one mesh before switching.
- `*FREQUENCY` needed SPOOLES, so coarsen the mesh for modal steps and check what that changes. Rigid patches with
  point masses make the iterative solver ill-conditioned: one gravity step took 19 min on 141,517 nodes, against 13 s
  with SPOOLES on 63,484.
- Run one process per case, and render in a child process so the plotting library's memory never adds to a solve.
  Cap each case's memory and run heavy cases one at a time; `environment.md` has the general form.
- Times on 2 threads: about 20 min for a full set of structural cases, 12 min per static step at 280,000 nodes, and
  24 min for a set of axisymmetric thermal models on 3 workers.

## Idealizations that bias results

Each shortcut errs in a known direction. Near a limit, run the less flattering version as well and report both.

| Shortcut | Errs toward | Less flattering version |
|---|---|---|
| bonded joints (shared nodes, fused bodies) | modes too high, deflection too low | members meshed apart, joined by rigid patches and `SPRING2` elements with the bolted joint's stiffness |
| a simplified "equivalent" frame | stiffer than the frame as drawn | the frame as drawn, from the CAD |
| fixed feet | modes too high | feet on their bolted plates |
| a held patch where a latch or clamp acts (displacement control) | shows the squeeze or preload you assumed | apply the latch force (force control), and give the seal cord its own stiffness as springs (Lindley's O-ring compression formula) |
| fixed supports, which can pull | hide lift-off from a seat or a seal | compression-only supports: solve, free the supports in tension, re-solve until the set stops changing (an active-set loop), or penalty springs on the contact land |
| peak stress at a sharp CAD corner | grows as the mesh is refined | report the 99.5th percentile beside the peak |
| a narrow gap between faceted bores | reads as contact | use the design gap on coaxial faces |

## Checks before trusting a result

1. **Re-run on the current model**, and compare the run record's model commit with the model's. Full re-runs found
   saved numbers that predated design changes, some of them already past their limits.
2. **Two solvers on one mesh.** SPOOLES and iterative Cholesky agreed within 2 % in peak stress.
3. **A handbook formula** for one case of each kind: a window or plate against Roark or Timoshenko; for heat, a 1D
   annulus, a film and a radiation case, and an energy balance. These are what exposed the sector factor above.
4. **A mesh refinement**, and a check of any coarsening made to save memory (coarsening a modal mesh from hmax 7 to
   10 mm moved the modes by under 1 %).
5. **A second solver** where you have one: a finite-volume solve agreed with ccx within 1 %.

## Pictures

pyvista `Plotter(off_screen=True, window_size=(1200, 820))` under `xvfb-run -a -s "-screen 0 1920x1080x24"`, with a
white background, the `turbo` colormap, deformation scaled so the largest motion is about 5 % of the body's diagonal,
feature edges, a small sphere at the peak, and `pl.screenshot` to PNG. Have the solve save the surface triangles (each
6-node face split in four) and the field to an `.npz`, and draw from that in a child process. Thermal maps: matplotlib
with the `Agg` backend. Put the criterion on the picture, as a contour level or a line at the limit.

## Limits that are rules of thumb

Give each criterion its source, and say which ones you chose yourself. "First mode above 100 Hz" for an optics mount
is a rule of thumb: no published limit for laser-scanner optics mounts was found. Optical-table practice keeps the
first mode well above 100 Hz because floor vibration is mostly 1-100 Hz, and a scanner loads its own mount with
reaction torque at its scan and hatch rates, tens to hundreds of hertz, so 100 Hz can sit inside the machine's own
excitation band. Compare the modes with every excitation the machine has (scan and motor step rates, fans, pumps).

## In the worked example

On a desktop laser powder bed fusion machine the first layout failed twice and was fixed: a recoater blade sagged
17 µm against a 5 µm limit, and an optics bridge's first mode was 79 Hz against 100 Hz. Thermal runs changed the
heaters (1-2 × 40 W never reached 200 °C) and a 0.10 mm clearance that went to −36 µm when hot. Full re-runs found a
lid safety factor of 5.8, not 18, and a blade sag of 5.1 µm, past its limit. Force-controlled latches showed the door
lifting off its seal (9-15 % squeeze, not 23-25 %), and bolted joints as springs took a gantry from 62 to 44-54 Hz.

Source scripts: [fea.py](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/fea/fea.py), [render_fea.py](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/fea/render_fea.py), [thermal_module.py](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/thermal_module.py), [hotswap_fea.py](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/hotswap/hotswap_fea.py) (compression-only supports), [door_seal_fea.py](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/seals/door_seal_fea.py) (force-controlled latches), [ft_joints.py](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d39707b8a14c54dfca2646d21931631c85/desktop-lpbf/fast-track/analysis/fea/ft_joints.py) (joints as springs), [ft_thermal.py](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d39707b8a14c54dfca2646d21931631c85/desktop-lpbf/fast-track/analysis/fea/ft_thermal.py) (own thermal solver)
