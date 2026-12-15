# MuJoCo checks, the robot module swap, and the exact interference sweep

**Contents:** [1. The prompts](#1-the-prompts) · [2. How the models were set up](#2-how-the-models-were-set-up) · [3. Commands, versions, hardware, run times](#3-commands-versions-hardware-run-times) · [4. Renders](#4-renders) · [5. Headline numbers](#5-headline-numbers) · [6. What the checks caught, and the fixes](#6-what-the-checks-caught-and-the-fixes) · [7. Failure modes in running it](#7-failure-modes-in-running-it) · [8. What another group needs](#8-what-another-group-needs)

How the desktop LPBF (issue #260, PR #266) was checked for clashes, loads and robot access, taken from the record of the
Claude Code runs. The two-robot robot-build video (two UR12e on MiR250s assembling the machine) is not covered here;
see [cad-assembly.md](cad-assembly.md). Paths are under `desktop-lpbf/` on PR 266's branch,
`claude/issue-260-20261113-2332`. Short SHAs in the text are commits on that branch.

Only part of this work is MuJoCo. Know which engine decides what:

| Script | What it checks | Engine |
|---|---|---|
| `analysis/interference.py` | every part pair in 5-6 machine states, and 25-position sweeps of each motion group | manifold3d mesh booleans, confirmed by exact OpenCascade booleans; FCL gaps |
| `analysis/mujoco_check.py` | joint sweeps with contact, actuator effort, door drop, VLM-tray transit | MuJoCo on CoACD convex pieces |
| `analysis/robot/robot_ops.py` (2026-11-20, superseded) | a UR10e + Robotiq 2F-85 doing each tending job | MuJoCo, menagerie models |
| `analysis/robot/ops.py` + `cell.py` (2026-11-21 on) | a UR12e + 2F-85 + D405 on a MiR250 doing each job, the module swap included | FCL on meshes, closed-form IK, RRT-Connect, pyvista. **Not MuJoCo** |
| `analysis/robot/door_mj.py` | the chamber door's free swing, with and without a damper | MuJoCo |

## 1. The prompts

- 2026-11-17, [comment 6960904649](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-6960904649):
  "`@claude` needing you to run mujocu, calculix, whatever else to check for interference / actual fits, critical failure points, etc."
  (the rest is about layout and materials). Run 44175484091, 88 min. It produced the interference sweep and the MuJoCo checks.
- 2026-11-20, [comment 7030220919](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7030220919):
  "Run mujocu, powder spreading simulations and theories" … "Make sure you're simulating every step of every assembly, usage, maintenance, swap out, etc. type of operation."
  Its first run was shut down at 86 min; "`@claude` looks like the job quit early. Try again"
  ([comment 7041092299](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7041092299)) started the run that wrote `robot_ops.py`.
- 2026-11-20, [comment 7050992244](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7050992244):
  "For mujocu, in relation to the UR12e (assume 12e rather than 10e, but seems to mostly be a brand renaming, not necessarily a distinct unit), make sure you're aligning with what's described in byu-vcl PR 318. I'm also fine if we need a tool or attachment to make this work in terms of automation, but we need to make sure the workflow is actually going to work, regardless of how we do it."
  and "After you've made any updates, rerun the full suite of simulations and checks and such from before, and address the results."
  Run 44820172522 stopped after 29m 36s: "Out of usage credits for `opus`, and no different fallback model is configured, so there is no retry."
  Its last push was `cell.py` and `ur_arm.py` ([f4171e4](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/f4171e4dc5d4cdee48d16c936a54f535131137f8)). "`@claude` try again"
  ([comment 7051621716](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7051621716)) started run 44825064084 (262 min), which picked up from f4171e4.
- Module swap rounds 4-6. 2026-11-22, [comment 7074629386](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7074629386):
  "Run and simulate whatever you left undone" (run 44988489128: the grip block, and the swap's first pass). 2026-11-25, [comment 7148602067](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7148602067),
  answering the bot's "Are they worth the four layout moves?" about zero-point clamps:
  "I don't know what you mean by "four layout moves", but having something automation friendly sounds appealing" (run 45518785837, 248 min).

## 2. How the models were set up

**Geometry.** Every script calls `cad/lpbf_low.py`'s `build()` and works on the CadQuery solids in memory. There is no STEP
round trip, and each script runs on whatever the model is now. Masses are the part's catalogue `mass_kg`, or volume times its
material's density.

**Interference** ([`interference.py` at 86c5d15](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/86c5d15e4ee723c6ad1161c6d2f8792572e0c910/desktop-lpbf/analysis/interference.py), current [at the branch head](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/interference.py)):
- each part tessellated at a 0.05 mm chord into a manifold3d solid (convex hull if manifold3d rejects the mesh);
- per state, every pair with touching boxes intersected with manifold3d; more than 0.5 mm³ shared is re-computed with OpenCascade's exact boolean on the B-rep, and more than 0.5 mm³ there is an interference;
- designed contacts (a nut on its screw, an O-ring in its groove, a hose on its flange) are listed in `JOINTS` and reported, never dropped;
- each motion group (recoater, piston, doors, reservoir, drawer, Z stage, and the module's removal path) swept in 24 steps; FCL distance (0.2 mm tessellation) from every moving part to neighbours within 15 mm, gaps under 3 mm listed;
- `interference.py M50`, `S25 S`, `L75 L` for the three plate sizes.

The first version ([ed0fa08](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/ed0fa08211f62d1f013120a260a50fd6adaa7cd8), "not yet tuned") ran an OpenCascade boolean on every pair with
overlapping boxes, with 12 sweep steps. 14 minutes later 86c5d15 had replaced it with the mesh-first, exact-confirm scheme.

**MuJoCo checks** ([`mujoco_check.py` at 9c67f44](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/9c67f448bb22417d2164338ed73ea13323fc3e2a/desktop-lpbf/analysis/mujoco_check.py)):
- loads each motion group's parts and every fixed part within 25 mm of the group's swept box;
- tessellates each solid at 0.25 mm; uses its convex hull if the solid fills more than 97 % of it, else CoACD
  (`threshold=0.03, max_convex_hull=24, resolution=1500, mcts_iterations=60, mcts_nodes=15, seed=1`);
- caches the pieces as STL in `/tmp/mj/<md5 of name, box and volume>/`;
- writes MJCF as a string: one static body per obstacle, one slide or hinge body per group, position actuators (kp 2e5, door 2e2), 0.5 ms step, `implicitfast`;
- sweep: 25 positions per joint; contacts deeper than 0.1 mm reported, each labelled with `interference.py`'s exact verdict;
- effort: a quintic move per axis with contacts off; door drop: actuator off, released just past its self-closing angle;
- transit: the three modules (mass and centre of mass from `mass_budget.py`) on four rubber feet (μ 0.5), tray acceleration applied as g − a in 0.3 s sin² pulses. The accelerations are assumed; the VLM data repo returned 404.

**First robot study** ([`robot_ops.py` at cec02e2](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/cec02e28a1ce1b8b67d10858b88c283cda778e7d/desktop-lpbf/analysis/robot/robot_ops.py)):
UR10e and 2F-85 MJCF from google-deepmind/mujoco_menagerie at `370c43965323c0944b433b202aac5058b5f907a9`, downloaded to `/tmp`.
Machine parts as convex pieces (hull at ≥ 90 % fill and for fasteners, else CoACD), moving parts as free bodies.
Hand-written waypoints walked in 4 mm steps with damped-least-squares IK (λ 0.02, several seeds); clearance from MuJoCo contacts
with a 40 mm geom margin; the nearest pair re-measured with FCL at 0.05 mm; inverse-dynamics torques against 330/330/150/56/56/56 N·m.

**The UR12e cell** ([`ops.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/feccd8f8786bae638500284f81b68262f46e35d7/desktop-lpbf/analysis/robot/ops.py), [`cell.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/feccd8f8786bae638500284f81b68262f46e35d7/desktop-lpbf/analysis/robot/cell.py), [`ur_arm.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/feccd8f8786bae638500284f81b68262f46e35d7/desktop-lpbf/analysis/robot/ur_arm.py), [`eoat.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/feccd8f8786bae638500284f81b68262f46e35d7/desktop-lpbf/analysis/robot/eoat.py), all at feccd8f):
- **Robot:** byu-vcl PR 318's `ur_arm.py` (commit 11d4410), vendored unchanged but for the cache folder. Its "ur10e" entry is used
  as the UR12e (`cell.py`: `MODEL = "ur10e"`, commented "= UR12e: same kinematics, 12.5 kg, 1300 mm"). Nothing is rescaled. Meshes are Universal
  Robots' ROS 2 description (`81f7c9fe003c2f0e02eec5a7253f1b262ad38b61`) and PickNik's `ros2_robotiq_gripper`
  (`a74d007d8f2f06dc6a503ad21038ba869d4999a6`), SHA-256 checked, cached in `/tmp/ur_arm_cache`. Closed-form IK.
- **Gripper:** Robotiq 2F-85 (85 mm stroke, 20-235 N) with a RealSense D405 on the coupling, 1.225 kg at the flange. For the module it uses its stock pads.
- **Cell:** PR 318's MiR250 with a 480 mm cabinet (arm base 800 mm up), 131 kg ballast, arm base 240 mm in front of the VLM's front face (a Kardex Shuttle XP 500, 996 mm opening).
- **Collision:** FCL on the meshes, never hulls; machine at 0.4 mm, fits at 0.05 mm. Arm self-pairs touching in over 90 % of 300 random poses are skipped (cached in `CELL_ACM_CACHE`).
- **Planner:** every IK branch nearest first, with lookahead; straight joint line, else RRT-Connect (1.5° edges, shortcut, detours ≤ 150 mm); Cartesian lines for approach and work (3 mm steps on the module path).
- **Audit, every frame:** the gripper, tools and held part may touch the handled part and its fixtures ≤ 1.5 mm deep (sampled depth, part shrunk 0.3 mm); anything else is a collision; every moving part checked against everything ("movers").
- **Loads:** static joint torques from UR's link masses at PR 318's centres of mass, against 330/330/150/56/56/56 N·m; forces against the 100 N force mode; MiR tip-over by PR 318's `stability()`.
- **Variants:** each job tries up to 12 MiR positions along the opening and gripper rolls, and keeps the first that passes.

**The module swap** (`job_module`): release air opens the two zero-point clamps (round 6; rounds 4-5 assumed the captive M6
already out) and the Z arm drops 45 mm. The gripper comes in level from the front, closes on the grip block's 40 mm web, and
follows the model's own `MODULE_PATH`, the same path `interference.py` sweeps: down 40 mm with a 158 N load, forward 158, up 18,
forward 32, up to +4, forward 140, then lift 66 mm and out to the MiR's rack. 419 frames, 26.0 s of robot time.

## 3. Commands, versions, hardware, run times

Environment ([`requirements.txt`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/requirements.txt), Python 3.12 venv at `/tmp/venv`):
mujoco 4.0.1, coacd 1.0.14, manifold3d 3.5.5, python-fcl 0.7.0.11, trimesh 5.2.1, cadquery 2.8.0, pyvista 0.49.2.
imageio and pycollada (UR meshes) were only added on 2026-11-26 ([65234e3](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/65234e33a8dc83f0052d43c8c8a749982d76a8b3)), so earlier GIF runs used unrecorded versions.
Hardware: GitHub-hosted `ubuntu-26.04` runner, CPU only, "4 cores and 15 GB" (`rerun_all.sh` header).

Commands as documented ([`rerun_all.sh`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/rerun_all.sh), [`robot-ops.md` "Re-running"](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/robot-ops.md)):
```bash
/tmp/venv/bin/python desktop-lpbf/analysis/interference.py M50            # and "S25 S", "L75 L"
OMP_NUM_THREADS=1 /tmp/capmem 4 /tmp/venv/bin/python desktop-lpbf/analysis/mujoco_check.py
OMP_NUM_THREADS=1 MUJOCO_GL=egl /tmp/capmem 4 /tmp/venv/bin/python desktop-lpbf/analysis/robot/robot_ops.py --cad /tmp/robot-work/cad --render
cd desktop-lpbf && UR_ARM_CACHE=/tmp/robot/ur_arm_cache CELL_ACM_CACHE=/tmp/robot/cell_acm.json OMP_NUM_THREADS=1 MUJOCO_GL=egl \
  /tmp/capmem 4 xvfb-run -a python analysis/robot/ops.py --jobs overflow_jar,module_swap --modules M50,S25,L75 --render --tag _r6b
python analysis/robot/door_mj.py
```
`/tmp/capmem` is a memory-cap wrapper written inside the sessions: a `systemd-run --user --scope -p MemoryMax=...` one-liner (its text, from round 8's log, is in [tools-and-versions.md](tools-and-versions.md#memory-caps-what-kept-the-runner-alive)); round 9 committed a pass-through version. robot-ops.md
says the round-6 merged-model jobs actually ran in one long-lived Python process calling `ops.run_variant`, `ops.audit` and `ops.render`.
The Actions logs were written with `show_full_output: false`, so they hold only the prompt and the session total, not the commands.

| Run | Time | Source |
|---|---|---|
| `interference.py`, 118 / 224 / 276 parts | 31.2 s / 131.9 s / 372.9 s (1289.2 s in a later re-run of 276 parts) | `out/interference.md` at 86c5d15, 9c67f44, 4313e2d, 5b43043 |
| `mujoco_check.py`, 934 → 5693 geoms | 5.3 s (934 geoms) to 3444.3 s (5693 geoms, 107 bodies); the time includes CoACD, so the short runs had `/tmp/mj` filled already (inferred) | `out/mujoco.md` at 7d315aa, 9c67f44 |
| `robot_ops.py` | ~45 min CoACD the first time ("mostly threaded fasteners"), ~16 min once cached | its docstring |
| `ops.py`, module swap per plate size | plan 31-47 s, audit 16-20 s | [`ops_r6b.json` at 4854051](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/48540519e352134e0bfae4a55118b2b628009784/desktop-lpbf/analysis/out/robot/ops_r6b.json) |
| `ops.py`, all jobs with `--render` | ~35 min; round 6 jar + module on three sizes ~25 min | robot-ops.md |
| Sessions | 88, 139, 262, 248 min | `duration_ms` in logs 44175484091, 44747064389, 44825064084, 45518785837 |

## 4. Renders

`mujoco_check.py` renders nothing. `robot_ops.py` used `mujoco.Renderer` offscreen (`MUJOCO_GL=egl`): 480 × 360, at most 60 frames,
a PIL GIF with a 96-colour palette at 110 ms a frame, and a 960 × 720 PNG of the tightest frame
([plate_exchange.gif](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/cec02e28a1ce1b8b67d10858b88c283cda778e7d/desktop-lpbf/analysis/out/robot/plate_exchange.gif), 46 frames).
`ops.py` uses a pyvista `Plotter(off_screen=True)` under `xvfb-run`: 480 × 360, at most 60 evenly spaced frames,
`imageio.mimsave(..., duration=0.12, loop=0)`, plus a 960 × 720 still of the first collision frame, else the tightest.
Examples: [ops_module_swap_M50.gif](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/feccd8f8786bae638500284f81b68262f46e35d7/desktop-lpbf/analysis/out/robot/ops_module_swap_M50.gif)
(59 frames) and [ops_plate_drawbar_M50.gif](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/a3fe85ddd86c6ca45e4b83d6f9c95f330177c5ca/desktop-lpbf/analysis/out/robot/ops_plate_drawbar_M50.gif) (59 frames).
`ops.py` and `cell.py` never import MuJoCo, so `MUJOCO_GL=egl` in their commands has no effect.

## 5. Headline numbers

- **Interference:** 0 in every state and sweep for M50, S25 and L75 (224 parts, 5 states, 8 sweeps at [9c67f44](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/9c67f448bb22417d2164338ed73ea13323fc3e2a/desktop-lpbf/analysis/out/interference.md); 276 parts, 6 states at 4313e2d). Tightest moving gaps: the blade 0.05 mm over the module (the recipe gap), the plate and piston 0.15-0.30 mm in the bore.
- **MuJoCo** ([mujoco.md at 9c67f44](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/9c67f448bb22417d2164338ed73ea13323fc3e2a/desktop-lpbf/analysis/out/mujoco.md)): peak axis effort ≤ 5.12 N (piston) and 0.92 N·m (door); the unlatched door stays shut to 11.0°, then falls to 13.66 rad/s (1.71 m/s at its edge); on the tray nothing slides at 2 m/s² horizontal or ±3 m/s² vertical, and at 6 m/s² sideways each module loses all four foot contacts at some instant and slides up to 0.57 mm.
- **Module swap** ([ops_r6b.md](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/48540519e352134e0bfae4a55118b2b628009784/desktop-lpbf/analysis/out/robot/ops_r6b.md)): passes on M50, S25 and L75 at the first MiR position (x +300): closest 0.5 mm (module to the Z mounting flange), 52.1-54.7 % of wrist 1's torque, 3.14-3.73 kg against 12.5 kg, centre of gravity 188-189 mm inside the wheels, 26.0 s. All 14 jobs pass on M50.
- **Door** (`door_mj.py`, [a3fe85d](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/a3fe85ddd86c6ca45e4b83d6f9c95f330177c5ca/desktop-lpbf/analysis/robot/door_mj.py)): balances at 10.8°; undamped it hits its stop in 0.27 s at 1.56 m/s at the handle; with the damper (rate assumed) 2.49 s and 0.11 m/s.

## 6. What the checks caught, and the fixes

| Wrong number or assumption | Caught by | Fix |
|---|---|---|
| About 20 clashes in the first low layout: the door's hinge angle had the wrong sign and swung into the chamber; ball nut through a wall; bridge posts through the recoater motor; camera into the relief valve; lines through the blower and guard door; operator panel in the guard door's path | `interference.py` | each moved in the model; 0 since [86c5d15](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/86c5d15e4ee723c6ad1161c6d2f8792572e0c910) (list in `low-profile.md` §4.1) |
| MuJoCo penetration depths up to 42 mm (rod-seal flange) | `mujoco_check.py` sweep | convex hulls fill bores; every contact is labelled with the exact verdict, and MuJoCo never decides interference ([7d315aa](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/7d315aaa18086acbe23d307e71864b3a5bd3908e)) |
| The door, self-closing to 9.75°, free-falls to 1.7 m/s | door drop | a damper; later the door got a rotary actuator, also because no arm path could close it ([7d315aa](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/7d315aaa18086acbe23d307e71864b3a5bd3908e), [a3fe85d](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/a3fe85ddd86c6ca45e4b83d6f9c95f330177c5ca)) |
| Modules rock from 0.4-0.6 g on the tray | transit | bolt the bases to the tray ([7d315aa](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/7d315aaa18086acbe23d307e71864b3a5bd3908e)) |
| The overflow jar's cup sat inside the toggle clamp's lower lip | M50 static state | an 11 mm neck ([7db3b5d](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/7db3b5df8bf4b9bd9491f85ab16eb1155c246cca)) |
| First robot study: straight lines, one IK branch, no planner; base heights "are guesses"; the F/T range "from memory" | its own renders (the wrist passes through the chamber front), then the 2026-11-20 request to follow PR 318 | PR 318's cell, layout and audit ([f4171e4](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/f4171e4dc5d4cdee48d16c936a54f535131137f8), [a3fe85d](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/a3fe85ddd86c6ca45e4b83d6f9c95f330177c5ca)) |
| The stock 2F-85 can't reach the plate; the plate's groove is level with the sill; the door needs ~1.4 kN, the drawer 350 N (elbow 99 %); nothing to hold on the guard door; liners captive | first robot study ([robot-ops.md at cec02e2](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/cec02e28a1ce1b8b67d10858b88c283cda778e7d/desktop-lpbf/robot-ops.md)) | cranked plate fingers, latch cylinders, drawer wings, a guard handle, liner tabs (`cad/automation.py`, `eoat.py`) |
| Static torques loaded every link's mass on the flange: 228 % of a wrist limit where 21-31 % is right | not stated in the record | each joint carries only what hangs outboard; now matches `shop_checks.joint_torques()` to 0.0 N·m over 200 random poses ([64e46f4](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/64e46f4e3b103a76e08ee47aca76e5c493ef37df)) |
| The bayonet plate's lugs ran into the thermal cutoff | robot audit, all three sizes | cutoff 1 mm lower ([005d567](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/005d5678c8f839d8928d4f5b1458bf5da7a4464f)) |
| Module swap failed at every position: the camera met the door reaching under the chamber, and the last 140 mm came too close to the arm's base | robot audit | a grip block in front of the hinge knuckles, the same place on all sizes, and a 66 mm lift ([e0e1a23](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/e0e1a23b78e4bdf107b2db54d2b845fffed4bc80), [9297709](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/929770902876d03ef8401f5c60077dc7b477549e)) |
| Floor plate at 0.4 mm tessellation put the Ø96 port's chords 0.3 mm into the spigot's 0.1 mm fit | false hits in the audit | 0.05 mm for that part ([e0e1a23](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/e0e1a23b78e4bdf107b2db54d2b845fffed4bc80)) |
| L75's handle riser passed the guard's bottom rail at 1.9 mm | robot audit (1.9 mm, exact) | riser 6 mm back, 7.9 mm now (robot-ops.md, round 4) |
| Absolute waypoints from the open grasp point: closing 60 → 40.3 mm moved the pads' centre 3.6 mm, dragging the module sideways in its 40 mm drop; a floor plate treated as soft hid it in rounds 4-5 | round 6: the zero-point pins (0.2 mm clearance) read 12 mm "into" their clamps | path from the pads' centre after closing; floor plate and clamps are now 1.5 mm fixtures ([feccd8f](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/feccd8f8786bae638500284f81b68262f46e35d7)) |
| The jar's cup grasp: the coupling and the D405's clamp ring reach 3.5 mm below the top of the guard's bottom front rail | robot audit, six MiR positions | a grip fin like the module's ([a943eb5](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/a943eb5a3131bca2b1373621fb4bf9cf56ad6ad2), [feccd8f](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/feccd8f8786bae638500284f81b68262f46e35d7)) |
| The full 508 mm vacuum wand put the TCP over the arm's own base | robot job | a 200 mm wand section (robot-ops.md tools table) |
| The module needs 106 N out, 158 N in, over the 100 N force mode | force check | still open: position control with a 200 N PFL limit proposed |

## 7. Failure modes in running it

- **Runner killed.** Run 44673179904 ended at 86 min with exit code 143 and "The runner has received a shutdown signal", while OpenFOAM, the DEM, MuJoCo and CAD sweeps ran together on 4 cores and 15 GB; the next run blamed memory ([comment 7041099336](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7041099336)). Fix: one job at a time, each under a memory cap (`rerun_all.sh`: 4 GB for MuJoCo, 3 GB default) with `OMP_NUM_THREADS=1`. The retry peaked at 8.2 GB.
- **Credits ran out** after 29m 36s. The retry picked up from `f4171e4`, the stopped run's last push. Push each step.
- **Incomplete requirements.** "a fresh venv failed without them" until [65234e3](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/65234e33a8dc83f0052d43c8c8a749982d76a8b3) added pycollada, scipy, imageio and others.
- **Cold CoACD is slow:** the full MuJoCo check took 57 min at 5693 geoms, and `robot_ops.py` ~45 min the first time. Keep `/tmp/mj`; hull fasteners and near-convex parts (`ROBOT_HULL_ONLY=1`).
- **MuJoCo contact depth is not interference** for anything with a bore. Use it for motion and loads; let the exact sweep decide.
- **Found while writing this, not caught in the runs:**
  - the module-swap GIF at feccd8f stores a 0 ms frame delay (the drawbar GIF at a3fe85d stores 100 ms). Current imageio reads GIF `duration` in milliseconds, so pass `duration=120`;
  - `mujoco_check.py` reuses any non-empty `/tmp/mj/<key>` folder, so a run killed mid-write leaves a bad cache; `robot_ops.py` writes a `done` marker. Clear `/tmp/mj` after a kill;
  - robot-ops.md says the module is lifted 66 mm and then carried 140 mm out. The recorded steps (`ops_w3.json`, `ops_r6b.json`) carry it 140 mm forward at z +4 first, then lift, with a zero-length "out over the guard sill" step: `k_up` takes the path's last point, (0, −330, +4). The audit covers the path as run, so the pass stands, but read the step list, not only the prose.

## 8. What another group needs

- Python 3.12 with the pins above, plus imageio and pycollada; network access to raw.githubusercontent.com for the menagerie or UR/Robotiq meshes.
- A CPU runner is enough: 4 cores and 15 GB with one job at a time. No GPU appears anywhere in the record. Rendering needs EGL (MuJoCo's offscreen renderer) or a virtual display (pyvista); GPU rendering is **untested**.
- Your CAD as solids your script can build in-memory, with each moving group's range, a designed-joint list, and the removal paths written as waypoints both the sweep and the robot job use.
- A memory-cap wrapper: the `systemd-run` one-liner and the shared ledger [`memslot.py`](memslot.py) in [tools-and-versions.md](tools-and-versions.md#memory-caps-what-kept-the-runner-alive) are what ran; anything else is **untested** here.
- Rough times: the exact sweep 0.5-6 min for 120-280 parts; MuJoCo checks about an hour cold, minutes warm; the module swap plans in 31-47 s and audits in 16-20 s per plate size; ~35 min for all 14 jobs with renders.
- **Untested:** running these scripts outside this repo's layout, dynamics of the arm (only static torques were computed), the zero-point clamps' pull-in, and the jar's toggle clamp.
