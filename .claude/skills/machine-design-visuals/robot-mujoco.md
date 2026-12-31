# Can a robot or a person do every operation? (MuJoCo, FCL, IK, RRT-Connect)

**Contents:** [Which tool decides what](#which-tool-decides-what) · [Mechanisms in MuJoCo](#mechanisms-in-mujoco) · [The arm: reach, collisions, torques](#the-arm-reach-collisions-torques) · [Two arms, and people](#two-arms-and-people) · [Gotchas](#gotchas) · [Renders](#renders) · [In the worked example](#in-the-worked-example)

If a robot or a person must load, swap, open, empty, clean or assemble anything on the machine, check each of those
operations against the machine model before building: reach, collisions over the whole motion, joint torques and
handling forces, with the real robot, gripper, wrist camera and base. Expect the check to change the machine (grip
features, handles, latches, clamps), not only the robot program. Run it on the same CAD model as every other check.

## Which tool decides what

| Question | Tool |
|---|---|
| Do parts clash in any state or along any motion path? | The exact interference sweep on the CAD solids, never a physics engine's contact depth |
| Can the arm reach and do the job without hitting anything, within its torque and force limits? | FCL on the real meshes, closed-form IK and RRT-Connect, with every frame audited |
| How do mechanisms behave under gravity and contact (joint sweeps, actuator effort, a falling door, modules riding on a moving carrier)? | MuJoCo on convex pieces |

## Mechanisms in MuJoCo

As run with MuJoCo 4.0.1 and CoACD 1.0.14:

- Load each motion group's parts and every fixed part within 25 mm of the group's swept box, from the CAD model.
- Tessellate at 0.25 mm. Use a part's convex hull if the solid fills more than 97 % of it, else decompose it with CoACD
  (`threshold=0.03, max_convex_hull=24, resolution=1500, mcts_iterations=60, mcts_nodes=15, seed=1`). Hull fasteners
  and near-convex parts outright: cold decomposition, mostly of threaded fasteners, can take most of an hour.
- Cache the pieces as STL in a folder keyed by a hash of the part's name, bounding box and volume. Write a `done`
  marker last; otherwise a run killed mid-write leaves a half-filled folder that the next run trusts.
- Write the MJCF as a string: one static body per obstacle, one slide or hinge body per motion group, position
  actuators (kp 2e5; 2e2 for a door), a 0.5 ms time step, the `implicitfast` integrator.
- Joint sweep: 25 positions per joint. Report contacts deeper than 0.1 mm, each labeled with the exact sweep's verdict.
- Actuator effort: a quintic move per axis with contacts off.
- Door drop: actuator off, released just past its self-closing angle; read the speed when it reaches its stop.
- Transit (modules carried on a lift tray or cart): masses and centers of mass from the model, rubber feet (μ 0.5),
  the carrier's acceleration applied as g − a in 0.3 s sin² pulses. Say where the accelerations come from; the
  example's were assumed because the carrier's data could not be found.

## The arm: reach, collisions, torques

- **Models:** the arm from Universal Robots' ROS 2 description and the gripper from PickNik's `ros2_robotiq_gripper`,
  pinned by commit and checked by SHA-256. Model everything on the wrist (gripper, camera, coupling, tool changer)
  and its mass at the flange. If the arm is a renamed variant of a modeled one, say so (the example modeled a UR12e
  with the UR10e description, noting the same kinematics). `google-deepmind/mujoco_menagerie` has MJCF models of the
  UR10e and the Robotiq 2F-85; pin its commit too.
- **Planner:** closed-form IK; every IK branch, nearest first, with lookahead; a straight joint-space line, else
  RRT-Connect (1.5° edges, shortcutting, detours of at most 150 mm); Cartesian lines in 3 mm steps for approach and
  work.
- **Collisions:** FCL on the meshes, never hulls; the machine at 0.4 mm tessellation, tight fits at 0.05 mm. Skip arm
  self-pairs that touch in over 90 % of 300 random poses, and cache that allowed-collision list.
- **Audit every frame:** the gripper, tools and held part may touch the handled part and its fixtures up to 1.5 mm
  deep (sampled depth, part shrunk 0.3 mm); anything else is a collision. Check every moving part against everything.
- **Loads:** static joint torques from the link masses at their centers of mass, against the joint limits
  (330/330/150/56/56/56 N·m for a UR12e-class arm); pushes and pulls against the arm's force-mode limit; tip-over of
  the mobile base.
- **Placement:** try several base positions along the machine's opening (up to 12) and gripper rolls, keep the first
  that passes, and report which one it was.
- **Paths:** take insertion and removal paths from the CAD model, the same waypoints the interference sweep uses.

## Two arms, and people

- For assembly, sweep each part along its insertion path (FCL on 0.1 mm meshes, OpenCascade booleans to confirm),
  solve IK every 3 mm, and check both arms, their tools, wrist cameras, tool changers and the held part on every
  frame, allowing 1.5 mm at the seat. Two arms can work like two hands: one holds a part on its seal while the other
  drives the screws.
- Where neither arm can do a step, give it to a person, say why, and draw the person doing it. Plan heavy lifts by a
  two-person lift guideline rather than assuming a hoist the shop doesn't have.

## Gotchas

- **Static torque bookkeeping.** Each joint carries only what hangs outboard of it. Putting every link's mass on the
  flange overstates the wrist torques several times over. Cross-check against a second torque routine over random
  poses; the two should agree to rounding.
- **Soft contacts hide drag.** Waypoints computed from the open grasp point drift when the gripper closes, because the
  pads' center moves, and the part is dragged sideways along its path. A soft, allowed contact with the floor plate hid
  this. Plan from the pads' center after closing, and hold fixtures to the same 1.5 mm limit as everything else, so a
  dragged part shows up as deep contact with its locating pins.
- **MuJoCo contact depth is not interference** for anything with a bore: convex pieces fill it and report tens of
  millimeters of penetration. Use MuJoCo for motion and loads only.
- **Check what is on the wrist.** A planner that tests the arm and gripper but not the wrist camera or tool changer
  passes paths that drive the camera into the machine.
- **Surface checks miss containment.** A part entirely inside another has no intersecting triangles; add a
  containment test (ray parity) along each path.
- **Start with a planner and real numbers.** A first pass with straight lines, one IK branch, guessed base heights and
  force ranges from memory was undone by its own renders, which showed the wrist going through the machine.
- **Read the recorded step list, not the write-up.** A prose summary can give the steps in a different order from what
  ran; the audit covers what ran.
- `MUJOCO_GL=egl` matters only for scripts that import MuJoCo; FCL and pyvista scenes need a virtual display instead.

## Renders

- MuJoCo scenes: `mujoco.Renderer` off screen with `MUJOCO_GL=egl`, 480×360, at most 60 frames, a PIL GIF with 96
  colors at 110 ms a frame, plus a 960×720 PNG of the tightest frame.
- FCL scenes: pyvista off screen under `xvfb-run -a`, same sizes, plus a 960×720 still of the first collision frame,
  else the tightest. Current imageio reads GIF `duration` in milliseconds (`duration=120`).
- Run each scene under a memory cap with `OMP_NUM_THREADS=1`.

## In the worked example

A UR12e with a Robotiq 2F-85 gripper and a RealSense D405 camera, on a MiR250 base, passed all 14 tending jobs on one
plate size, and the module swap passed on all three sizes at the first base position: closest approach 0.5 mm, 52-55 %
of a wrist joint's torque limit, 26 s of robot time. Getting there changed the machine: a grip block and fins, cranked
plate fingers, latch cylinders, handles, and a door actuator (the self-closing door free-fell to 1.7 m/s, and no arm
path could close it). Still open: the swap needs 106 N out and 158 N in, over the arm's 100 N force mode.

**Untested:** arm dynamics (only static torques were computed), the clamps' pull-in, a toggle clamp, and GPU rendering.

Source scripts: [MuJoCo checks](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/9c67f448bb22417d2164338ed73ea13323fc3e2a/desktop-lpbf/analysis/mujoco_check.py), [robot jobs](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/feccd8f8786bae638500284f81b68262f46e35d7/desktop-lpbf/analysis/robot/ops.py), [robot cell](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/feccd8f8786bae638500284f81b68262f46e35d7/desktop-lpbf/analysis/robot/cell.py), [door](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/a3fe85ddd86c6ca45e4b83d6f9c95f330177c5ca/desktop-lpbf/analysis/robot/door_mj.py), [two-arm assembly](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/assembly/run_assembly.py)
