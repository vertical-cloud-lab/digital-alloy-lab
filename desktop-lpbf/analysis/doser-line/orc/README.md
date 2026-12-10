# Doser line: GPU DEM on BYU's supercomputer (ORC)

The runner's DEM of the doser line (`../dem/`) is coarse-grained ×11 for the auger and the line, and real size only in
4.5 mm strips. These are the three cases it can't hold, written for DEM-Engine (Project Chrono's GPU DEM) on ORC's
L40S nodes. **None has run yet.** The runner has no GPU, and DEM-Engine has no CPU backend (powder-doser's
`sim/dem/engines/gpu_engines_on_cpu.md` tried). Run each with `--smoke` first (about 1 % of the case).

| Case | What it answers | Size |
|---|---|---|
| `strip` | Real-size AlSi10Mg in a 4 mm wide strip over the **whole 112 mm stroke**: the heap the line gives one 4 mm stretch of the cord (13.1 mg/mm at D 1.3), over a rough substrate at the layer's gap. Does the heap last to the far end, and how do packing and thickness change along x as it shrinks? | ~0.9 M particles, 2.8 s at 40 mm/s |
| `push4` | The plate-scale heap push (`../dem/heap_push.py`) at coarse-graining 4 instead of 11, on the line the runner's DEM laid at the design speed (`L3_micro_primed_profile.npz`). Is the lateral mixing (D_y) that `plate_map.py` uses independent of parcel size? | ~0.25 M parcels |
| `doser4` | The micro line tube at CG 4, pre-filled over 6 turns, spinning at 120 rpm and traversing a fixed deck at 20 mm/s (13.1 mg/mm at the CG-11 twin's steady 133 mg/rev). Mass per mm, CV and pulses at parcels 2.75× finer than the runner's. | ~0.15 M in the tube, ~0.4 M by the end |

The inputs for `doser4` (the tube's mesh in world coordinates and its CG-4 pre-fill) come from the runner's own
generator: `python ../orc/make_inputs.py` writes `../out/dem/micro_tube_world.obj` and `micro_fill_cg4.npy` (4 MB,
gitignored; `orc_doser.sh setup` runs it). `push4` reads the line profile `../dem/line_figures.py` commits,
`../out/dem/L3_micro_primed_profile.npz`.

## Running it

A comment from Sterling with the ORC handle starts a `claude-orc` session (the repo's CLAUDE.md, "BYU supercomputer").
In that session, following byu-vcl's `hpc/byu_rc/` (the pattern; its README has ORC's partitions and limits):

```bash
ssh orc 'bash -lc "git clone -q --filter=blob:none https://github.com/vertical-cloud-lab/digital-alloy-lab.git ~/digital-alloy-lab || true"'
ssh orc 'bash -lc "git -C ~/digital-alloy-lab fetch -q origin claude/issue-347-20261210-1406 && git -C ~/digital-alloy-lab checkout -q FETCH_HEAD"'
O=~/digital-alloy-lab/desktop-lpbf/analysis/doser-line/orc/orc_doser.sh
ssh orc "bash -lc \"bash $O setup\""        # conda env dal-deme with DEME[cuda12]; login node, ~10 min
ssh orc "bash -lc \"bash $O smoke\""        # three 1 % jobs on l40s:1
ssh orc "bash -lc \"bash $O status\""
ssh orc "bash -lc \"bash $O submit strip --gap-um 80 --mg-per-mm 13.1 --v 40\""
ssh orc "bash -lc \"bash $O submit push4 --profile ~/digital-alloy-lab/desktop-lpbf/analysis/doser-line/out/dem/L3_micro_primed_profile.npz --v 40\""
ssh orc "bash -lc \"bash $O submit doser4 --tube-obj ~/digital-alloy-lab/desktop-lpbf/analysis/doser-line/out/dem/micro_tube_world.obj --fill ~/digital-alloy-lab/desktop-lpbf/analysis/doser-line/out/dem/micro_fill_cg4.npy --v 20\""
ssh orc "bash -lc \"bash $O pack\""         # then: scp orc:dal_hpc/doser-line.tgz /tmp/ and unpack outside the checkout
```

Set no QOS: ORC puts a `--gpus=l40s:1` job on `m13l` with the `gpu` QOS (byu-vcl's first run, 2026-12-06). Each job
writes `meta.json` and 25–60 CSV frames (`SetOutputContent(["ABSV"])`). Results to keep go to
`../out/orc/` with a short summary. Keep ORC paths, the username and the numeric user ID out of the thread.

## What to expect and check

- **`strip`:** the solid-equivalent thickness along x should match the runner's 4.5 mm strips (`../out/spread/`) near
  the start. The question is the far end: at D 1.3 the heap should still be there at x = 112 mm with about 20 % of its
  mass. If it runs out before 112 mm at real size, the plate map's dose margin is too small.
- **`push4`:** the profile's CV against travel should fall as in `../out/dem/H*` (CG 11). If it falls faster or slower,
  scale D_y in `plate_map.py` to match.
- **`doser4`:** mg/rev and the line's CV at 1 and 5 mm bins against `L3_micro_primed` (CG 11). The runner's ×11 parcels
  put 2.5 mm of exit across ~6 parcels; at ×4 it is ~17, closer to the real powder's ~70.
- DEM-Engine's API calls here (`LoadMaterial`, `AddBCPlane`, `AddWavefrontMeshObject`, `SetFamilyPrescribedLinVel` /
  `AngVel`, `HCPSampler`, `AddClumps`, `WriteSphereFile`) follow its Python demos. If a call has moved between versions,
  the smoke run shows it in a minute.
