# Structure: gantry and head mount, by configuration (CalculiX 2.21)

Part of the configuration comparison of PR 294 (2026-12-11). Scripts: [`struct_cfg.py`](../../../configurations/struct_cfg.py) runs the cases, [`struct_report.py`](../../../configurations/struct_report.py) writes this folder and `plots/struct-*.png`, and [`columns_struct.py`](../../../configurations/columns_struct.py) picks the columns of `configurations.csv`.

## What it shows

- **Machined against flat-stacked head mount:** on the frame as drawn with bolted joints, the first natural frequency is 48.7 Hz with the machined mount and 48.6 Hz with the flat-stacked one (-0.1 Hz); on the frame with two more diagonals and stiff feet, 62.0 Hz machined and 61.9 Hz flat. The flat redesign costs no stiffness that matters.
- **PR 364's gusset fix** (two gussets cut back to clear the input stack) changes the first natural frequency by +0.11 Hz on the machined mount and +0.16 Hz on the flat one against three full triangular gussets: it costs nothing measurable. With no gussets at all the machined mount gives 48.9 Hz, so for the first mode the gussets add mass, not stiffness (stresses in the mount were not checked here).
- **Bolted joints decide whether the frame passes the 60 Hz floor:** on the frame as drawn the first natural frequency runs from 43.7 Hz (soft joints) through 48.7 Hz (middle) to 64.5 Hz (rigid joints). With bolted joints it stays under 60 Hz. Two more diagonals with stiff brace ends and thick foot plates give 62.0 Hz, over the floor. These match the repo's earlier results (struct-joints.json, before PR 364) within 0.40 Hz.
- **Gravity:** the lens drops 10.5 µm and the spot at the bed moves 9.1 µm sideways (frame as drawn, bolted, machined). Both are fixed offsets that focusing and the scan calibration remove.
- **Spot shift per laser:** each newton of pull on the fiber moves the spot 0.71 µm in the worst direction. With the pulls assumed per head-load class, light 1.4 µm (2 N), medium 3.6 µm (5 N), heavy 7.1 µm (10 N). The added collimator mass lowers the first natural frequency to 47.5 Hz (light, 0.64 kg), 46.9 Hz (medium, 1 kg), 45.2 Hz (heavy, 2 kg) on the frame as drawn and 60.6 Hz, 59.9 Hz, 57.9 Hz with two more diagonals and stiff feet (only the light class stays over 60 Hz).
- **All of the head's parts:** the numbers above carry the scan head and lens (7.14 kg), as the repo's earlier FEA did. With everything MK-09 really carries (10.37 kg, from cad/vendor/laser-optics/FIDELITY.md, section 'What the head plate carries': hurrySCAN 5.8 kg, LINOS lens 1.34 kg, the head's input stack 1.82 kg, the collimator in MK-22b 0.64 kg, the lens collar and its switch 0.53 kg, the MON4 photodiode branch 0.24 kg; center of gravity 55.9 mm toward the plate, 5.2 mm forward, 8.0 mm lower) the first natural frequency drops to 43.1 Hz on the frame as drawn and 55.4 Hz with two more diagonals and stiff feet, so neither reaches the 60 Hz minimum with the full head.
- **Which lasers' loads matter:** the heavy class (L1p1, L1p8, L1p7, L1p2, L1p3, L1p4, L1p5, L1p6, L1v8, L1v9: a QBH collimator and armored cable) gives the largest shift and the lowest frequency; the light class (L1, L1b, L1d, L1j, L1v1, L1v2, L1v3: an affixed collimator) the smallest. The fiber must be held off the head (a riser or strain relief on the frame), since its pull, not gravity, moves the spot during a build.

## Tables (written by `struct_report.py` from the finished cases)

### Modes 1 / 2 / 3 and the head under gravity, 12 mm mesh

| Configuration | Frame and joints | Modes 1 / 2 / 3, Hz | Lens sag, µm | Lens tilt, µrad | Spot shift under gravity, µm | Spot shift per N of fiber pull: along / across, µm/N |
|---|---|---|---:|---:|---:|---|
| `FT-1-machined` | g3, bolted (middle), feet fixed | 48.7 / 69.0 / 128.7 | 10.5 | 24 | 9.1 | 0.440 / 0.712 |
| `FT-1-machined` | g4b, bolted, stiff brace ends, thick foot plates | 62.0 / 70.7 / 130.5 | 7.8 | 18 | 5.0 | 0.285 / 0.401 |
| `FT-1-machined-fullgussets` | g3, bolted (middle), feet fixed | 48.6 / 68.8 / 128.7 | 10.6 | 24 | 9.2 | 0.440 / 0.712 |
| `FT-1-machined-fullgussets` | g4b, bolted, stiff brace ends, thick foot plates | 61.9 / 70.5 / 130.4 | 7.9 | 18 | 5.0 | 0.285 / 0.401 |
| `FT-1-flat` | g3, bolted (middle), feet fixed | 48.6 / 69.3 / 129.1 | 10.5 | 24 | 9.9 | 0.445 / 0.707 |
| `FT-1-flat` | g4b, bolted, stiff brace ends, thick foot plates | 61.9 / 71.0 / 130.8 | 7.8 | 18 | 4.8 | 0.288 / 0.394 |
| `FT-1-flat-fullgussets` | g3, bolted (middle), feet fixed | 48.5 / 69.0 / 129.0 | 10.6 | 25 | 10.1 | 0.445 / 0.707 |
| `FT-1-flat-fullgussets` | g4b, bolted, stiff brace ends, thick foot plates | 61.7 / 70.7 / 130.7 | 7.9 | 18 | 4.9 | 0.288 / 0.394 |

### g3 as drawn (`FT-1-machined`): the joint-stiffness range, 12 mm mesh

| Joints | Modes 1 / 2 / 3, Hz |
|---|---|
| rigid springs (the joint model's stiff end), feet fixed | 64.5 / 105.0 / 174.8 |
| single brackets, stiff end (10 kN m/rad, 50 kN/mm), feet fixed | 54.7 / 79.4 / 146.9 |
| single brackets, middle (3 kN m/rad, 20 kN/mm), feet fixed | 48.7 / 69.0 / 128.7 |
| single brackets, soft end (1 kN m/rad, 10 kN/mm), feet fixed | 43.7 / 60.7 / 112.2 |
| middle, feet on thick plates (100 kN m/rad, 100 kN/mm) | 41.5 / 63.5 / 114.3 |
| middle, feet on bolted plates (30 kN m/rad, 50 kN/mm) | 34.7 / 58.5 / 102.2 |
| g4b: middle, brace ends stiffened (100 kN m/rad, 100 kN/mm), feet fixed | 70.5 / 77.6 / 147.4 |
| g4b: middle, brace ends stiffened, feet on thick plates | 62.0 / 70.7 / 130.5 |
| g4b: middle, brace ends stiffened, feet on bolted plates | 55.0 / 65.1 / 117.6 |

### Added mass at the collimator (mode 1, Hz) and the spot shift from its weight (µm)

| Frame and joints | Payload | +0 kg | +0.5 kg | +1 kg | +2 kg |
|---|---|---:|---:|---:|---:|
| g3 bolted | 7.14 kg (the FEA's head and lens) | 48.74 Hz (0.00 µm) | 47.81 Hz (2.16 µm) | 46.89 Hz (4.32 µm) | 45.19 Hz (8.64 µm) |
| g3 bolted | 10.37 kg (vendor-true, FIDELITY.md) | 43.12 Hz (11.89 µm) | 42.42 Hz (14.05 µm) | 41.75 Hz (16.21 µm) | 40.49 Hz (20.53 µm) |
| g4b bolted thick plates | 7.14 kg (the FEA's head and lens) | 62.01 Hz (0.00 µm) | 60.94 Hz (1.40 µm) | 59.90 Hz (2.79 µm) | 57.92 Hz (5.59 µm) |
| g4b bolted thick plates | 10.37 kg (vendor-true, FIDELITY.md) | 55.43 Hz (7.54 µm) | 54.58 Hz (8.93 µm) | 53.73 Hz (10.33 µm) | 52.09 Hz (13.12 µm) |

### Fiber pull at the collimator boot's end: spot shift, µm

| Frame and joints | Direction | 5 N | 10 N | 20 N |
|---|---|---:|---:|---:|
| g3 bolted | along beam axis | 2.20 | 4.40 | 8.81 |
| g3 bolted | across x | 3.56 | 7.12 | 14.24 |
| g3 bolted | across y | 2.40 | 4.81 | 9.61 |
| g4b bolted thick plates | along beam axis | 1.43 | 2.85 | 5.70 |
| g4b bolted thick plates | across x | 1.85 | 3.69 | 7.38 |
| g4b bolted thick plates | across y | 2.01 | 4.01 | 8.03 |

### T-nut-slot joints inside the flat mount (split model)

| Model | Per T-nut-slot joint | Modes 1 / 2 / 3, Hz | Lens sag, µm | Lens tilt, µrad | Spot shift under gravity, µm |
|---|---|---|---:|---:|---:|
| g3 bolted (middle), flat MK-09 split | rigid | 49.6 / 71.2 / 130.6 | 9.4 | 20 | 7.9 |
| g3 bolted (middle), flat MK-09 split | 100 kN m/rad, 100 kN/mm | 49.6 / 71.2 / 130.6 | 9.4 | 20 | 8.0 |
| g3 bolted (middle), flat MK-09 split | 10 kN m/rad, 50 kN/mm | 49.6 / 71.2 / 130.6 | 9.5 | 20 | 8.0 |
| g3 bolted (middle), flat MK-09 split | 3 kN m/rad, 20 kN/mm | 49.6 / 71.2 / 130.6 | 9.5 | 20 | 8.0 |
| g3 bolted (middle), flat MK-09 split | 1 kN m/rad, 10 kN/mm | 49.6 / 71.2 / 130.6 | 9.5 | 20 | 8.0 |
| g4b bolted, thick plates, flat MK-09 split | rigid | 62.9 / 73.1 / 133.1 | 7.0 | 15 | 4.7 |
| g4b bolted, thick plates, flat MK-09 split | 10 kN m/rad, 50 kN/mm | 62.9 / 73.1 / 133.1 | 7.0 | 16 | 4.7 |
| g4b bolted, thick plates, flat MK-09 split | 3 kN m/rad, 20 kN/mm | 62.9 / 73.1 / 133.1 | 7.0 | 16 | 4.7 |
| g4b bolted, thick plates, flat MK-09 split | 1 kN m/rad, 10 kN/mm | 62.9 / 73.1 / 133.1 | 7.0 | 16 | 4.7 |

### Mesh convergence (g3 as drawn)

| Case | Element size, mm | Nodes | Modes 1 / 2 / 3, Hz | Lens sag, µm | Spot shift under gravity, µm | ccx time modal / static, s |
|---|---:|---:|---|---:|---:|---|
| g3 as drawn, bolted joints (middle) | 16 | 69759 | 48.63 / 68.86 / 128.10 | 10.67 | 9.39 | 16 / 75 |
| g3 as drawn, bolted joints (middle) | 12 | 97742 | 48.74 / 69.01 / 128.69 | 10.53 | 9.06 | 39 / 128 |
| g3 as drawn, bolted joints (middle) | 9 | 162269 | 49.68 / 69.66 / 128.93 | 10.18 | 9.77 | 64 / 193 |
| g3 as drawn, bolted (middle), touches under 10 nodes left out | 16 | 69759 | 48.63 / 68.86 / 128.10 | 10.67 | 9.39 | 16 / 75 |
| g3 as drawn, bolted (middle), touches under 10 nodes left out | 12 | 97742 | 48.74 / 69.01 / 128.69 | 10.53 | 9.06 | 39 / 128 |
| g3 as drawn, bolted (middle), touches under 10 nodes left out | 9 | 162269 | 48.74 / 69.23 / 128.43 | 10.55 | 9.31 | 98 / 289 |

| Case | Metric | From, mm | To, mm | Change, % |
|---|---|---:|---:|---:|
| g3 as drawn, bolted joints (middle) | f1_Hz | 16 | 12 | +0.24 |
| g3 as drawn, bolted joints (middle) | lens_sag_um | 16 | 12 | -1.32 |
| g3 as drawn, bolted joints (middle) | spot_gravity_um | 16 | 12 | -3.54 |
| g3 as drawn, bolted joints (middle) | f1_Hz | 12 | 9 | +1.92 |
| g3 as drawn, bolted joints (middle) | lens_sag_um | 12 | 9 | -3.29 |
| g3 as drawn, bolted joints (middle) | spot_gravity_um | 12 | 9 | +7.82 |
| g3 as drawn, bolted (middle), touches under 10 nodes left out | f1_Hz | 16 | 12 | +0.24 |
| g3 as drawn, bolted (middle), touches under 10 nodes left out | lens_sag_um | 16 | 12 | -1.32 |
| g3 as drawn, bolted (middle), touches under 10 nodes left out | spot_gravity_um | 16 | 12 | -3.54 |
| g3 as drawn, bolted (middle), touches under 10 nodes left out | f1_Hz | 12 | 9 | -0.01 |
| g3 as drawn, bolted (middle), touches under 10 nodes left out | lens_sag_um | 12 | 9 | +0.22 |
| g3 as drawn, bolted (middle), touches under 10 nodes left out | spot_gravity_um | 12 | 9 | +2.71 |

### The model before PR 364: the repo's numbers and this wrapper's re-run (12 mm mesh)

| Metric | Hz | Status |
|---|---:|---|
| gantry_f1_bonded | 61.91 | from repo |
| gantry_f1 | 48.76 | from repo |
| gantry_f1_g4b | 61.61 | from repo |

Written 2026-12-11 21:07 UTC; 46 cases; model commit bd13fb26.


## How the numbers are made

- **Model:** `cad/ft_model.py` of the working tree (commit bd13fb26), state FT-1, gantry `four_post_braced_front_g3` (g3), with PR 364's gusset fix on MK-09 as drawn (the two gussets over the input stack are trapezoids that stop above it). The wrapper reuses `analysis/fea/ft_joints.py` and `ft_struct.py` unchanged: every frame member, the brace pivots and the two halves of the head mount are meshed on their own with gmsh (10-node tetrahedra, C3D10, largest element h, smallest 1.5 mm), and each bolted joint is a rigid patch on each side joined by three translational and three rotational springs. The "bonded" cases fuse every member into one mesh.
- **Braces:** since #350 the model draws the side diagonals and back knee braces cut square between 80/20 14014 pivots, 40 to 60 mm short of the posts. `fix_braces` runs each such brace on along its center line into the member (54 to 68 mm), as ft_joints did before; its end joints take the brace stiffness.
- **Head:** the hurrySCAN (5.8 kg) and the LINOS f = 254 mm lens (1.34 kg), 7.14 kg, as one rigid body with its rotary inertia on both support plates (as ft_joints). The collimator, fiber and cables are not in it; the laser rows add them as a point mass at the collimator's center.
- **Jobs on each mesh:** a modal job (6 modes) and a static job with unit forces and moments on the head body (its 6 x 6 compliance at the center of mass) and one gravity step (frame weight plus the head). Any load on the head is then a product with that matrix: a fiber's pull at the collimator boot's end (z 572 mm, the collimator's axis is vertical) and the weight of a mass at the collimator's center (z 488 mm). The spot shift is the horizontal motion of the focus 297 mm under the lens, because the collimator rides on the head and the whole beam path moves with it.
- **Mount options:** `asdrawn` (machined MK-09 with the fix), `fullgussets` (three full triangles, MK-09 before PR 364), `nogussets` (a bound), `flat` (flat/README.md's stock thicknesses: flange plate and top flange 1/2 in., gussets 3/8 in., far-side plate 3/8 in., brackets from bought 1-1/2 x 1 x 3/16 in. angle, the plate's outer face 0.7 mm further -x), and `split` (the flat mount's pieces meshed apart and joined at the T-nut slots by springs of their own class).
- **Frames:** g3 as drawn, and g4b (g3 plus a low front diagonal and a back portal diagonal, struct.md's recommendation).
- **Solver:** CalculiX 2.21, SPOOLES, one core. 46 cases finished; meshes of 9, 12, 16 mm. Every reported number uses h = 12 mm: g3 bolted: 95,854 to 98,137 nodes; g4b bolted: 109,117 to 111,400 nodes (the mount option changes the count a little).

## Configurations

| Id | What it is |
|---|---|
| `FT-1-machined` | machined MK-09 as the model draws it now, with PR 364's gusset fix (the two gussets over the input stack are trapezoids that stop above it, the third is a full triangle) |
| `FT-1-machined-fullgussets` | machined MK-09 with three full triangular gussets (MK-09 before PR 364's fix) |
| `FT-1-flat` | flat-cut MK-09 at the stock thicknesses of flat/README.md, with PR 364's gusset fix carried over (the integration run chose the fix, so the flat gussets take the same trapezoid outline) |
| `FT-1-flat-fullgussets` | flat-cut MK-09 at stock thicknesses with three full triangular gussets, as flat/README.md draws it (before PR 364's fix) |
| `FT-0`, `FT-1-d40`, `FT-1T3`, `FT-1V` | carry FT-1's g3 gantry and the machined MK-09 (cad/README.md: g3 is the default in FT-0, FT-1 and FT-1V), so they repeat `FT-1-machined`'s records. FT-1V has no g4b record: g4b's back diagonal runs through its cube |
| `PR266` | a different frame; no record here |
| laser ids (`L1` ... `L1v9`) | the machined mount with the laser's head-load class from `lasers.csv` (below) |

## Joint stiffness classes

Per joint, as in struct.md round 3 (2026-11-28) and `ft_joints.SWEEP`; the single-bracket range was estimated there from Huth's bolt-flexibility formula for one 80/20 corner bracket with two M6 screws.

| Case | Rotation, kN m/rad | Translation, kN/mm | Feet | Used for |
|---|---:|---:|---|---|
| soft | 1 | 10 | fixed | low end of the single-bracket range |
| mid | 3 | 20 | fixed | the headline (struct.md treats it as realistic for g3 as drawn) |
| stiff end | 10 | 50 | fixed | high end of the range |
| rigid | rigid springs | rigid springs | fixed | the joint model's stiff end |
| bonded | one fused mesh | | fixed | upper bound |
| g4b br_thick | 3 (brace ends 100) | 20 (brace ends 100) | on 12-15 mm plates, 100 kN m/rad and 100 kN/mm | struct.md's 61.6 Hz case |
| T-nut slot (split mount) | 1 / 3 / 10 / 100 / rigid | 10 / 20 / 50 / 100 / rigid | as the frame case | the flat mount's own joints |

## Head-load classes of the lasers

| Class | Mass at the collimator, kg | Fiber pull, N | Basis |
|---|---:|---:|---|
| light | 0.64 | 2 | an affixed collimator in MK-22b: 0.64 kg (cad/vendor/laser-optics/FIDELITY.md); fiber pull 2 N (estimate: a bare fiber held on its riser, keepouts.md) |
| medium | 1 | 5 | a separate collimator module (HLC-8 or unknown) with its adapter: 1.0 kg (estimate); fiber pull 5 N (estimate) |
| heavy | 2 | 10 | a QBH collimator with its armored cable's end: 2.0 kg (estimate); fiber pull 10 N (estimate: the stiffer, heavier armored cable) |

The mode-1 frequency of a laser row is read between the modal runs at 0, 0.5, 1 and 2 kg; its spot shift from the fiber is the simulated compliance (worst direction) times the assumed pull, so it is an estimate.


## Convergence checks

- **Frame as drawn, bolted joints (middle), as found by ft_joints at each mesh size:** h = 16, 12, 9 mm, 69,759, 97,742, 162,269 nodes; mode 1 48.63, 48.74, 49.68 Hz.
  From 12 to 9 mm: mode 1 +1.92 %, lens sag under gravity -3.3 %, spot shift under gravity +7.8 %, spot shift per newton of fiber pull -6.3 %. Verdict: **not settled**.
- **Frame as drawn, bolted joints (middle), with touch joints of fewer than 10 nodes a side left out:** h = 16, 12, 9 mm, 69,759, 97,742, 162,269 nodes; mode 1 48.63, 48.74, 48.74 Hz.
  From 12 to 9 mm: mode 1 -0.01 %, lens sag under gravity +0.2 %, spot shift under gravity +2.7 %, spot shift per newton of fiber pull -1.3 %. Verdict: **settled**.

The 9 mm mesh finds a joint the coarser meshes do not: knee brace 5 / head mount, far side (support plate and brackets) (3 and 3 nodes). On the finer surface mesh, a few nodes of that front knee brace fall within ft_joints' contact tolerance of the far-side plate, and ft_joints then ties them with a full bracket spring set. That extra tie stiffens the frame, so this series mixes mesh refinement with a change of model. A second series (`CFG_JMIN=10`) leaves touches of fewer than 10 nodes a side out, so it shows the mesh effect alone. Whether the brace and the plate actually touch or nearly touch is worth a look in the CAD.


Cases run on one mesh only (h 12 mm), so with no convergence row of their own (43): `cur_g3_asdrawn_h12_mid_mc0.5`, `cur_g3_asdrawn_h12_mid_mc1`, `cur_g3_asdrawn_h12_mid_mc2`, `cur_g3_asdrawn_h12_mid_mv`, `cur_g3_asdrawn_h12_mid_mv+c0.5`, `cur_g3_asdrawn_h12_mid_mv+c1`, `cur_g3_asdrawn_h12_mid_mv+c2`, `cur_g3_asdrawn_h12_mid_plate`, `cur_g3_asdrawn_h12_mid_thick`, `cur_g3_asdrawn_h12_rigid`, `cur_g3_asdrawn_h12_soft`, `cur_g3_asdrawn_h12_stiffend`, `cur_g3_asdrawn_h9_mid_jmin10`, `cur_g3_flat-fullgussets_h12_mid`, `cur_g3_flat-split_h12_mid_tnut1e3`, `cur_g3_flat-split_h12_mid_tnut1e6`, `cur_g3_flat-split_h12_mid_tnut1e7`, `cur_g3_flat-split_h12_mid_tnut1e8`, `cur_g3_flat-split_h12_mid_tnut3e6`, `cur_g3_flat-split_h12_mid_tnutrigid`, `cur_g3_flat_h12_mid`, `cur_g3_flat_h12_rigid`, `cur_g3_flat_h12_soft`, `cur_g3_flat_h12_stiffend`, `cur_g3_fullgussets_h12_mid`, `cur_g3_nogussets_h12_mid`, `cur_g4b_asdrawn_h12_br`, `cur_g4b_asdrawn_h12_br_plate`, `cur_g4b_asdrawn_h12_br_thick`, `cur_g4b_asdrawn_h12_br_thick_mc0.5`, `cur_g4b_asdrawn_h12_br_thick_mc1`, `cur_g4b_asdrawn_h12_br_thick_mc2`, `cur_g4b_asdrawn_h12_br_thick_mv`, `cur_g4b_asdrawn_h12_br_thick_mv+c0.5`, `cur_g4b_asdrawn_h12_br_thick_mv+c1`, `cur_g4b_asdrawn_h12_br_thick_mv+c2`, `cur_g4b_flat-fullgussets_h12_br_thick`, `cur_g4b_flat-split_h12_br_thick_tnut1e6`, `cur_g4b_flat-split_h12_br_thick_tnut1e7`, `cur_g4b_flat-split_h12_br_thick_tnut3e6`, `cur_g4b_flat-split_h12_br_thick_tnutrigid`, `cur_g4b_flat_h12_br_thick`, `cur_g4b_fullgussets_h12_br_thick`.

The flat, gusset and laser cases use the same 12 mm mesh; the check is run on the machined g3 model only. gmsh does not give the same mesh twice: two meshes of the same 12 mm model had 97,742 and 97,834 nodes, and mode 1 agreed to 0.01 Hz.

## Limits

- Joint stiffness is the largest uncertainty: mode 1 spans the soft-to-rigid range above, far more than the mesh or the mount. Only a tap test on the built frame (struct.md 4c) fixes it.
- The head is a rigid body; the scan head's own housing and mirror mounts do not deform. Spot shift is a rigid-body result of the head's motion.
- The collimator masses for the medium and heavy classes and every fiber pull are estimates; the cable's own stiffness and damping are not modeled.
- The feet are fixed unless a case says otherwise; the bench under them is rigid.
- The flat mount is modeled as one bonded piece unless it is the `split` model, which brackets the T-nut-slot joints between 1 kN m/rad and rigid.
- Gravity offsets are static and removed by focusing and calibration; only the fiber pull and the modes act during a build.
- No damping, no forced response: the 60 Hz minimum is the repo's criterion, not a computed spot vibration.
- **The fully bonded model did not mesh** on the current CAD: gmsh's HXT and Delaunay meshers both stop on overlapping surface facets where the pivoted braces are run on into the posts, and the frontal fallback in ft_struct.py returns no elements. The stiff end of the range is therefore the rigid-spring case; the repo's bonded result on the model before PR 364 was 61.9 Hz (struct-joints.json), 2.7 Hz under its rigid-spring case.
