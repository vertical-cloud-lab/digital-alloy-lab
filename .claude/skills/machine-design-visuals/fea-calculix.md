# CalculiX FEA and thermal models

**Contents:** [1. The prompts](#1-the-prompts) · [2. Scripts (PR 266 head 61c286c, PR 294 head 555a01d)](#2-scripts-pr-266-head-61c286c-pr-294-head-555a01d) · [3. How the models were set up](#3-how-the-models-were-set-up) · [4. Commands, tools, machine, time](#4-commands-tools-machine-time) · [5. How the pictures were made](#5-how-the-pictures-were-made) · [6. Headline numbers (outputs at the PR heads; first run, 78afc86, in brackets)](#6-headline-numbers-outputs-at-the-pr-heads-first-run-78afc86-in-brackets) · [7. Checks that caught wrong numbers or assumptions](#7-checks-that-caught-wrong-numbers-or-assumptions) · [8. Failure modes in running it](#8-failure-modes-in-running-it) · [9. What another group needs](#9-what-another-group-needs) · [Literature check (2026-12-02)](#literature-check-2026-12-02)

How the structural FEA, the modal check and the thermal models of the desktop LPBF were made by Claude Code runs in
GitHub Actions (PR #266, and the fast-track machine in PR #294). Everything below comes from the PR comments, commits,
committed outputs and Actions logs. Short SHAs in the text are commits on the PR branches; links use full SHAs.

## 1. The prompts

- First FEA, sgbaird, 2026-11-17 21:01 UTC ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-6960904649)):
  "`@claude` needing you to run mujocu, calculix, whatever else to check for interference / actual fits, critical
  failure points, etc. [...] Also make sure that you're doing materials selection (especially for chamber components)
  that match up with materials choices across the various systems [...]"
- Heated modules, 22:13 UTC the same day ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-6962522485)):
  "`@claude` implement these thoroughly and completely, recursively checking yourself as much as needed and leveraging
  the Pi and using real published specs, parts, prices, etc.: - heated build plate [...]"
- Follow-up round, 2026-11-20 ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7030220919)):
  "Make sure things that are meant to be sealed are sealed properly. Use shigley equations, heat transfer theory and
  simulations, CalculiX, and anything else that would help catch issues and enhance performance before we buy and
  build. You can spend several hours on this and install what you'd like."
- After the memory failures, 2026-11-22 ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7074629386)):
  "Run and simulate whatever you left undone".
- Fast track, 2026-11-27 ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7213184941)):
  "quite lazy. Plan ahead so you'll use full 6 hrs, install and run what you need, etc. Run in parallel without
  running out of memory, etc."

None of these named load cases, meshes or pass criteria. The runs chose them and wrote each criterion into the result
table (fea.md's "Criterion" column), which made later re-runs comparable.

## 2. Scripts (PR 266 head `61c286c`, PR 294 head `555a01d`)

| Script | What it solves | Output |
|---|---|---|
| [`analysis/fea/fea.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/fea/fea.py) ([first version](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/78afc86b594e54a8177a8e3f6aaa491daff28cb5/desktop-lpbf/analysis/fea/fea.py)) | C3D10 cases 1-7: chamber, lid, door, recoater, Z arm, optics bridge (modes), window; 1f is the bolted floor joint by Shigley | [`out/fea/fea.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/out/fea/fea.md), `fea.json`, PNGs |
| [`analysis/fea/render_fea.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/fea/render_fea.py) | draws one result off-screen in a child process | PNG |
| [`analysis/thermal_module.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/thermal_module.py) | axisymmetric CAX8 heat transfer of the S25/M50/L75 heated modules, heat-up, cool-down | [`out/thermal/thermal.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/out/thermal/thermal.md) |
| [`analysis/thermal_laser.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/thermal_laser.py) | the same model plus a body flux for the beam's time-averaged absorbed power | `out/thermal/laser_heat.md` |
| [`analysis/hotswap/hotswap_fea.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/hotswap/hotswap_fea.py) | bayonet plate lugs at 200 °C, module flange; compression-only supports by an active-set loop | `out/hotswap/fea_hotswap.md` |
| [`analysis/seals/door_seal_fea.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/seals/door_seal_fea.py) | door as a seal carrier: Lindley cord springs, latch preload, land contact by penalty springs | `out/seals/door_seal_fea.md` |
| [`analysis/optics/thermal_lens_ccx.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/optics/thermal_lens_ccx.py) | 2° sector of the cover slide, a cross-check of a finite-volume thermal lens | `out/optics/thermal_lens_ccx.md` |
| PR 294 [`ft_struct.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d39707b8a14c54dfca2646d21931631c85/desktop-lpbf/fast-track/analysis/fea/ft_struct.py), [`ft_joints.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d39707b8a14c54dfca2646d21931631c85/desktop-lpbf/fast-track/analysis/fea/ft_joints.py), [`ft_thermal.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d39707b8a14c54dfca2646d21931631c85/desktop-lpbf/fast-track/analysis/fea/ft_thermal.py) | box door on its foam gasket (NLGEOM), cube plate, gantry modes with bolted joints as springs; thermal FE with its own solver, checked against ccx | `fast-track/analysis/out/fea/struct.md`, `thermal.md` |

PR 281 re-ran fea.py's case 6 on a bridge with a camera cut-out by importing it (`analysis/monitoring/mech/bridge_modal.py`),
so writing each case as a function paid off.

## 3. How the models were set up

- **Geometry** comes straight from the parametric CadQuery model `cad/lpbf_low.py` (`M.build()`), not from a STEP
  file: each body is written with `exportBrep` and read by `gmsh.model.occ.importShapes`. Simplifications, stated in
  the docstrings: the chamber frame and floor plate are fused with a 4 mm slab filling the 0.1 mm skirt gap, pad
  clearance and O-ring groove (case 1f checks by Shigley that the joint stays closed); the chamber's fastener holes
  are left out; the bridge's optics are `*RIGID BODY` patches with `*MASS` elements; "first layout" variants are
  rebuilt from parameters so that before and after are both solved. hotswap_fea.py reads `cad/*.py` at a pinned
  commit (`git show <REV>:...`) so the analysis is stable while others edit the model.
- **Mesh**: gmsh 4.15.2 (pip), quadratic tets with straight sides (`Mesh.SecondOrderLinear=1`), HXT 3D with the
  frontal mesher as fallback. Node order is permuted to CalculiX's C3D10 order and inverted tets are flipped.
  hmax/hmin (mm): chamber 9/1.5, lid 6/1.5, door 5/1.2, recoater and Z arm 3/0.8, bridge 10/3 (was 7), window 2/0.6.
  Nodes at the head (fea.md): chamber 138,021, chamber + lid 280,819, lid 265,140, door 39,920, recoater 300,172,
  Z arm 16,985, bridge 133,809, window 16,253. On 2026-11-17 the lid had 55,632 and the recoater 125,849
  (`fea.json` at 78afc86): the meshes grew as the model gained detail.
- **Loads and supports**: faces are picked by bounding-box and centroid filters in model coordinates. Vacuum is
  0.101325 MPa as `*DLOAD`; covered openings carry their force round their flanges; +20 mbar is the vacuum case
  reversed and scaled. Chamber on 4 fixed leg pads; recoater 10 N up + 10 N drag, and a 50 N hit; Z arm 50 N down +
  10 N side; bridge gravity (`*DLOAD GRAV`) and `*FREQUENCY` for 6 modes, feet fixed; window simply supported.
- **Materials** (`MAT` in `cad/lpbf_low.py`): 6061-T6 E 68.9 GPa, ν 0.33, yield 276, UTS 310, fatigue 96.5 MPa;
  welded-HAZ allowable 110 MPa; fused silica E 72.7 GPa, ν 0.16, modulus of rupture 52.4 MPa. PR 294's struct.md
  cites ASM/MatWeb and the Corning 7980 data sheet. The code says "Sources are in analysis/README.md"; no such file.
- **Criteria**: SF ≥ 2 on yield and Goodman ≥ 2; blade < 5 µm (1/6 of a 30 µm layer); plate tilt < 10 µm over Ø50;
  bridge f1 > 100 Hz; window SF ≥ 6. Peaks at sharp CAD corners are mesh-dependent, so the 99.5th percentile is
  given too. Since 2026-11-22 each case stores its UTC time, model commit (`+dirty` if `cad/` had edits), node
  count and solver in `fea.json`, and fea.md prints them.
- **Thermal**: thermal_module.py does not use gmsh. Each part is a rectangle in r-z, meshed as a structured CAX8 grid
  (1 mm, growing to 4 mm; 14,249 nodes for M50). Gaps and contacts are one element whose k gives the conductance
  (k = h·t). A secant on heater power holds the plate top centre at 200 °C.
- **Fast track**: ft_struct.py reuses fea.py's helpers, adds multi-material conformal meshes and NLGEOM; ft_joints.py
  joins separately meshed members by rigid patches and `SPRING2` elements. ft_thermal.py has its own P1 solver because
  "CalculiX can't carry an open-gap conductance in a heat-transfer step (its gap conductance needs mechanical contact)
  or a heater controller"; `ft_thermal.py verify` matches ccx on one block within 0.0005 K.

## 4. Commands, tools, machine, time

```bash
python -m venv /tmp/venv && /tmp/venv/bin/pip install -r desktop-lpbf/analysis/requirements.txt   # Python 3.12
sudo apt install calculix-ccx libglu1-mesa          # as low-profile.md §7 documents; not seen in a log
OMP_NUM_THREADS=2 xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/venv/bin/python desktop-lpbf/analysis/fea/fea.py [1 1b 2 3 4 5 6 7 1f]
OMP_NUM_THREADS=2 /tmp/venv/bin/python desktop-lpbf/analysis/thermal_module.py     # or: quick | sanity | plates
OMP_NUM_THREADS=1 /tmp/venv/bin/python desktop-lpbf/analysis/thermal_laser.py      # or: report | jacket
bash desktop-lpbf/analysis/rerun_all.sh fea hotswap_fea door_seal_fea thermal_module thermal_laser   # needs /tmp/capmem
```

- **CalculiX 2.21** per fea.md's title, the docstrings and low-profile.md §7. The Actions logs hold only the action
  wrapper and the final result, so neither the install nor a ccx banner is in them. On 2026-12-02, `apt-cache policy
  calculix-ccx` on an ubuntu-26.04 runner gives `2.21-1build1`. This build has "no PARDISO or PaStiX" (fea.py).
- **Python**: [`requirements.txt`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/requirements.txt)
  (pinned in 64f8aaa): cadquery 2.8.0, gmsh 4.15.2, pyvista 0.49.2, numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2.
  Use 3.12: the runner's python3 is 3.14, which cadquery 2.8 has no wheels for (`cad/robotbuild/runner/setup.sh`).
- **Machine**: GitHub-hosted `ubuntu-26.04` (log of run 44175484091), 4 cores and 15 GB (rerun_all.sh), CPU only.
- **Time**: fea.py, all cases, ~20 min (low-profile.md §7); chamber + lid two ccx steps of 12 min each; bridge
  gravity step 19 min with ITERATIVE CHOLESKY on 141,517 nodes, 13 s with SPOOLES on 63,484 (fea.md);
  thermal_module.py 24 min with 3 workers; thermal_laser.py ~11 min on one core (docstrings). The whole first FEA
  session, with CAD, interference and MuJoCo, took 88 min (`duration_ms` 5,266,637, run 44175484091's log).
- **Memory peaks** under the cap: lid and recoater 1.5 GB each (ITERATIVE CHOLESKY), bridge modes 3.5 GB (SPOOLES),
  cases 1 + 1b 2.0 GB, hotswap_fea 1.7 GB (fea.md, rerun_all.sh, fc41f62).

## 5. How the pictures were made

- pyvista `Plotter(off_screen=True, window_size=(1200, 820))` under `xvfb-run -a -s "-screen 0 1920x1080x24"`: white
  background, `turbo` colours, deformation scaled so the largest motion is ~5 % of the body diagonal, feature edges,
  a magenta sphere at the peak, `pl.screenshot` to PNG. Until 301bf3f this ran inside fea.py on the full quadratic
  volume grid. Since then fea.py saves the surface triangles (each 6-node face split in 4) and the field to an
  `.npz` and runs render_fea.py in a child process, so VTK's memory never adds to a solve.
- Thermal maps: matplotlib, `Agg` backend, no display.
- Examples: [chamber + lid at vacuum](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/fc41f62f14732f7707d9ac52bd47d3533cd501e7/desktop-lpbf/analysis/out/fea/c1b_chamber_lid_vm.png),
  [bridge mode 1](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/58ab56a450f977fa64653d8e3b03a849eda9a10e/desktop-lpbf/analysis/out/fea/c6b_bridge_mode1.png),
  [M50 thermal map](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8632da7347e84695218dab0ee7a86d619b49ccf4/desktop-lpbf/analysis/out/thermal/thermal_map_M50.png),
  [PR 294 gantry options](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/aa7fabd725a557c90ffe15c514df96e0a6e35cf7/desktop-lpbf/fast-track/analysis/out/fea/struct-joints-options.png).

## 6. Headline numbers (outputs at the PR heads; first run, 78afc86, in brackets)

| Case | Result |
|---|---|
| 1 chamber frame + floor plate, open top, full vacuum | 53.9 MPa peak (99.5 %: 22.5), yield SF 5.1, HAZ 2.0, Goodman 2.7 [one-piece body: SF 6.4] |
| 1b the same with the lid | 28.8 MPa, SF 9.6 [9.1 MPa, SF 30] |
| 2 lid | 47.3 MPa, SF 5.8; window-seat sag 67.6 µm [SF 18; 27.8 µm] |
| 3 door / 5 Z arm / 7 window | SF 38 / plate tilt 7.0 µm (limit 10) / SF 45, 1.18 MPa against Roark's 1.08 |
| 4 recoater blade, as built | 5.1 µm, **FAIL** against 5 µm [3.4 µm; first layout 17.2 µm] |
| 6 optics bridge, as built | f1 128 Hz, lens-bore sag 5.0 µm, 6.9 kg of optics [133 Hz with 4.8 kg; first layout 79 Hz, FAIL] |
| Heated modules, 200 °C plate | 45 / 73 / 98 W at build start (S25 / M50 / L75) against 100 / 150 / 250 W installed; 16 / 29 / 41 min to cool to 50 °C |
| Laser heat | a dense M50 build drives the plate to 288 °C at the end of the stroke; fix: fan or water jacket under the floor (heat.md §1) |
| Hot-swap / door seal | L75 bayonet lugs 107.1 MPa against 103 MPa at 204 °C (they yield); fixed door 23.6-25.8 % squeeze |
| PR 294 | box door as drawn does not hold its gasket at +50 mbar; gantry g4b 70.3 / 61.6 / 54.5 Hz (feet fixed / thick / bolted plates; limit 60) |

## 7. Checks that caught wrong numbers or assumptions

1. **The first layout failed twice** and was fixed in the same commit: blade 17 µm (stiffer arm and holder); bridge
   f1 79 Hz (25 mm plate on 60 mm posts) ([78afc86](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/78afc86b594e54a8177a8e3f6aaa491daff28cb5)).
2. **Thermal runs changed the hardware.** Run 1: 1-2 x 40 W heaters never reach 200 °C, and the hot plate closes a
   0.10 mm cold clearance (-36 µm on L75): now 2 / 3 / 5 x 50 W and 0.10 / 0.15 / 0.20 mm ([8be0b4f](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/8be0b4f64bc23812174d470818a38db4ea7e8a3b)).
   Run 2: S25's block at its 240 °C cutoff and a 0.03 mm spigot fit closing to -23 µm ([6ee6eb1](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/6ee6eb120e0b613bd16c4ca8b8902b1b5ee937ef)).
   sgbaird then asked "Is there a different material with a lower thermal expansion coefficient that would make sense
   to use?" ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7020589016)); a plate-material sweep on the same model answered ([d00abac](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/d00abac197a4d6a073073b579c196eb1e3a28b28)).
3. **Hand checks inside the scripts.** Window against Roark. Thermal: 1D annulus, film and radiation cases within
   0.15 %, which also pinned that ccx reports a CAX model's reaction heat for a 2° sector (×180); 2 / 1 / 0.5 mm
   meshes give 73.1 / 72.9 / 72.7 W; energy balance within 0.03 % (thermal.md). Thermal lens: ccx within 1 % of the
   finite-volume solve ([45c120b](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/45c120b828786755403b44ca94f1c53625739321)).
   PR 294: a clamped plate against Timoshenko, ratio 0.994.
4. **Full re-runs found stale committed numbers.** Z-arm tilt 7.0 µm, not 3.8: "the committed 3.8 um predated the
   seal round" ([8bd070d](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/8bd070d91048766808c913f89c24fbc796cb18bf)).
   Magnet face 6-8 °C cooler, because the rod had grown 77 → 91 mm without a thermal re-run; the same re-run fixed a
   NameError that kept thermal_laser.py from writing its JSON ([0e4b60b](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/0e4b60b84b78cfce7945e263c1bd0bc47181a858)).
   Lid SF 18 → 5.8: it had grown from 182 to 222 mm and gained a drawer slot ([301bf3f](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/301bf3f5babde28483c0ee364beeab728147206b)).
   Recoater 3.4 → 5.1 µm, now over its limit: the holder grew from 74 to 114 mm ([ff622be](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/ff622bea77df746ba8f4420eaa622c1629f80c20)).
   Bridge 134 → 128 Hz with vendor masses and the round-6 optics ([58ab56a](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/58ab56a450f977fa64653d8e3b03a849eda9a10e)).
   The run record in fea.json (section 3) came out of this.
5. **Solver and mesh changes were checked on one mesh first** (fea.md): door SPOOLES against ITERATIVE CHOLESKY
   -0.01 % in peak stress, Z arm -1.9 %; bridge hmax 7 against 10, modes +0.2 to +0.9 %; cases 1 and 1b re-run
   within 3 % ([fc41f62](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/fc41f62f14732f7707d9ac52bd47d3533cd501e7)).
6. **A machinist's review**, relayed by sgbaird ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7050992244)):
   "I'm actually the most worried about that big first part where we have to carve a whole bunch of material out."
   The chamber became a through-frame with a bolted 20 mm floor plate, and case 1 was re-run: open-top SF 6.4 → 5.1,
   lid on 30 → 9.9 (the inside had also grown from 150 to 190 mm in y), plus case 1f ([42eb638](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/42eb6386ef7cefc118e5a39404666a9861948542)).
7. **Boundary conditions that hid a failure.** With the latch patches held and no cord stiffness, the door-seal FEA
   showed 23-25 % squeeze. With force-controlled latches, cord springs and land contact, the latches prised the door
   off its seal: 15.2 % at 1.2 kN, 9.0 % at worst tolerance. Fix: hinge holds the bottom edge, 0.75 kN preload
   ([c2a9c22](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/c2a9c2223ddd7a1013a6c8bc8cf3e8e47399d5ef)).
   PR 294 likewise: the frame as drawn gave 43 / 60 / 67 Hz, not the 79 Hz of round 1's equivalent frame ([af0214c](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/af0214ce7f5e0face7aea197bab6a4746dab6171));
   once braced it gave 62 Hz with bonded joints, then 44-54 Hz (34 Hz on bolted foot plates) with bolted joints as
   springs ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7237788042)), fixed in g4b ([555a01d](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/555a01d39707b8a14c54dfca2646d21931631c85)).
8. **A mesh artefact in a thermal gap** (PR 294): faceted Ø40 bores sag up to 0.06 mm between nodes, so a ray-cast
   0.1 mm gap read as contact (~1.0 W/K, 3.9 W/K on a coarse mesh, instead of 0.83). Coaxial faces now use the design
   gap ([30fd3be](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/30fd3be4a16012ae209c0cfec2d47958ddf93310)).
9. **Not caught:** `low-profile.md` §4.3 at PR 266's head still shows the 2026-11-17 table (SF 30, lid SF 18, Z arm
   3.8 µm, bridge 133 Hz). fea.md is the current one.

## 8. Failure modes in running it

1. **A runner died with many simulations at once.** Run 44673179904 (2026-11-20) stopped 86 min in: "Process
   completed with exit code 143", "The runner has received a shutdown signal" (its log). The next run wrote that it had
   "OpenFOAM, the DEM, MuJoCo and several CAD sweeps running at once on 4 cores and 15 GB, so it most likely ran out
   of memory" ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7041099336), run 44747064389). CalculiX was not named, and the record says
   "most likely" where rerun_all.sh's header says OOM. That re-run capped every simulation (peak 8.2 GB); rerun_all.sh
   ([5519ec8](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/5519ec8df85c4d9ea22beb6933173aa42075908f)) then ran each check in turn under `/tmp/capmem <GB>` ("systemd-run --scope with MemoryMax, or
   ulimit -v"), a wrapper written inside the sessions; its text is in
   [tools-and-versions.md](tools-and-versions.md#memory-caps-what-kept-the-runner-alive).
2. **SPOOLES outgrew the cap.** The fea cap went from 5 to 10 GB ([9c67f44](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/9c67f448bb22417d2164338ed73ea13323fc3e2a)) and the lid, recoater, bridge and L75
   hot-swap half still "ran out of the runner's memory at 10 GB" ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7051629464)). followup-checks.md blamed
   "meshing or rendering"; the next run measured it: gmsh and the model take < 1 GB, and "The memory goes to ccx's
   direct solver". SPOOLES passed 4.2 GB on the 265,000-node lid and 4.4 GB on a compact 115,000-node recoater, but
   needed 3.0 GB for the 141,500-node bridge: shape matters as well as size. Fix: SPOOLES only up to `FEA_DIRECT_MAX`
   nodes (150,000 in 301bf3f, 60,000 from ff622be), `*STATIC, SOLVER=ITERATIVE CHOLESKY` above, one process per
   case, rendering in a child process. All of it then fit in 4.5 GB ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7074633142)). The first run
   (2026-11-17, smaller meshes) had used ccx's default solver for every case but the chamber.
3. **Modes and meshing.** `*FREQUENCY` needs SPOOLES here, and the iterative solver took ~20 min on the bridge's
   gravity step (rigid masses make it ill-conditioned), so the bridge mesh went from hmax 7 to 10 (checked, section 7
   item 5); PR 294's gantry modal step "needed more than the 4 GB cap" at 8 mm and ran at 10 mm. HXT gave up on fused
   bodies (frontal fallback), thin slots would not mesh (filled), and the chamber's screw holes made the mesh 3.6x
   larger with slivers (left out).
4. **Memory caps and the display.** In a later robot-video run, processes in a `systemd-run --user --scope` lost Xvfb
   after ~4.5 h ("Render window is not current"), so capmem became a pass-through (`cad/robotbuild/runner/setup.sh`).
5. **Lost work.** PR 294's round-2 first attempt ran out of credits and its workers' worktrees were deleted;
   ft_thermal.py was "recovered from the transcript of the worker that died" ([fef6c5e](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/fef6c5e8a41f2894256e3c32bba21b6a65c9e9a2)), and eight gantry runs were
   copied into the results from a run log (ft_joints.py docstring). Commit each script and result when it finishes.

## 9. What another group needs

- An x86 Linux machine or CI runner, CPU only: 4 cores and 15 GB were enough with one CalculiX case at a time. About
  20 min for the structural cases, 25 min for the module thermal set and 11 min for laser heat.
- `calculix-ccx`, `libglu1-mesa` and `xvfb` from apt (xvfb was already on the ubuntu-26.04 image on 2026-12-02), a
  Python 3.12 venv with the pinned requirements, and the parametric CAD the scripts import (`cad/lpbf_low.py`,
  `cad/module_params.py`).
- Keep SPOOLES under ~60,000 C3D10 nodes in 4.5 GB, use ITERATIVE CHOLESKY above, coarsen the mesh for modal steps.
  Before trusting a result, re-run it on the current model, compare both solvers on one mesh, check one case against
  a handbook formula, and store the model commit with the result.
- **Untested:** the install and these commands on a fresh machine as a whole; no log shows them. No run used PARDISO,
  PaStiX, a GPU or a Docker image for CalculiX.

## Literature check (2026-12-02)

From Edison's `lpbf_design_checks` answer ([`edison-trajectories/skills-pr312-check/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/issue-310-20261202-0409/edison-trajectories/skills-pr312-check)) and a manual search on 2026-12-02. Every DOI below was checked against Crossref.

- **The optics bridge's 100 Hz first-mode limit is a rule of thumb.** No published limit for LPBF optics or galvo
  mounts was found. Optical-table practice puts the first mode well above 100 Hz, because floor vibration in a lab
  is mostly 1–100 Hz (Newport's example table sits near 220 Hz,
  https://www.newport.com/n/vibration-control-fundamentals). A galvo also loads its mount with reaction torque at
  scan and hatch rates of tens to hundreds of hertz, so 100 Hz may fall inside its own excitation band. Check the
  modes against the scan pattern's frequencies too.
