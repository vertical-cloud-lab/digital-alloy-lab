# Back reflection and stray light: the full beam-path simulation (issue 451, second study)

The scripts behind §10 of [`../README.md`](../README.md#10-second-study-december-2026-the-whole-beam-path-the-melt-pool-and-stray-light).
They go beyond the first study's [`../return_model.py`](../return_model.py) (PR 454) in four ways:

1. They trace the real beam path in 3D.
2. They model the surfaces' scatter, the melt pool and the keyhole.
3. They follow the light that doesn't go back into the fiber.
4. They search the design choices for the combination with the least returned and stray power.

Each script's docstring gives its inputs, its sources and which values are estimates.

## The modules

| File | What it is |
|---|---|
| [`beamline.py`](beamline.py) | The fast-track beam path as a 3D ray tracer, in the machine frame of `fast-track/cad/ft_model.py`. It runs from the fiber end through the collimator, the input fold, the turret, the head's entrance, the two galvo mirrors, an ideal f-theta lens (LINOS's prescription isn't public) and the T3 window stack to the plate, and back. `trace_return` bins where each returning ray ends: stack, tube, lens nose, inside the lens, inside the head (missed a mirror), entrance, turret, fold, collimator housing, fiber end. `core_score` gives the fiber core's share. |
| [`surfaces.py`](surfaces.py) | Reflection from the plate. Polished, ground, milled and blasted plates and the conduction-mode melt pool use Kirchhoff physical optics on height maps: `core_map` for the core by reciprocity, `far_field` for the rest. The keyhole is a geometric ray trace (`keyhole_rays`). `check_signs()` checks that the two phase conventions agree. |
| [`returns.py`](returns.py) | Combines the two: watts into the core (`core_watts`) and into every other bin (`bins_watts`, Monte Carlo from the far field), for each surface family, at any field point and configuration (k, offset, galvo, plate tilt and height, head tilt). |
| [`powder.py`](powder.py) | A particle-resolved ray trace of a spread AlSi10Mg layer, after Boley 2015: whether a powder bed retroreflects. Writes `../out/powder.json`. |

## The runs

| Script | What it does | Writes | Time |
|---|---|---|---|
| [`run_returns.py`](run_returns.py) | Into the fiber over the T3 field for every surface, against the offset, which galvo carries it, plate tilt and height, and head tilt. Also the tracer's checks against the first study. | `out/returns.json` | 1.5–4 min |
| [`run_pool.py`](run_pool.py) | The melt pool (40 shapes, 8 scan directions) and the keyhole (parked and moving). With `--direction`, the hatch-direction table by radius, including near the axis. | `out/pool.json`, `out/pool_direction.json` | a few min each |
| [`run_stray.py`](run_stray.py) | Where the light lands in the box (every part from the CAD), the W/cm² maps on the holder's and door's undersides, and the ghosts of the four glass faces | `out/stray.json`, `out/stray_map_*.npz` | about 30 s |
| [`run_pool_ripple.py`](run_pool_ripple.py) | How the melt pool's worst case changes when its surface ripples: short waves (Rq 0.05–0.4 µm over 15 µm) and long ones (0.5–2 µm over 60 µm, random tilts of the whole pool), with the head level and tilted 3° the right way, or with `--tilt1` tilted 1° the right way. Core over the blanks (by radius, with the worst point's standard error) and the cladding, housing and head interior over the plate's front | `out/pool_ripple.json`, `out/pool_ripple_tilt1.json` | about 25 min each on two processes |
| [`run_wedge.py`](run_wedge.py) | A wedged window: each glass face's ghost with its chief ray traced through the glass (the level and tilted rows repeat `run_stray.py`'s as a check), and the smooth pool's worst case with the window wedged 2° either way (a wedge leans every chief ray on the bed) and the head tilted 0.5°, 1° and 3° the right way and 0.5° and 1° the wrong way. The key cases are run twice: on the ripple study's basis, and on `run_design.py`'s and `run_cladding.py`'s, whose level and 3° rows they repeat. And for each wedge at k 0.58–0.86 over the blanks (`field`): the chief rays' extra lean, the window's thickness where they cross it, and the focus shift that gives | `out/wedge.json` | about 5 min on two processes; `--ghosts-only` a few seconds; `--field-only` adds `field` to an existing `wedge.json`; `--design-only` re-runs the design basis into it (a few minutes) |
| [`run_cladding.py`](run_cladding.py) | Cladding, collimator housing, head interior and Y mirror over the plate's front, for six finishes, the keyhole and the pool (any direction, the inward rule, and with the head tilted 3°) | `out/cladding.json` | about 5 min |
| [`run_sensitivity.py`](run_sensitivity.py) | How matte a blasted plate must be (RMS slope 0.025–1.2 rad), and how the estimates scale the answer | `out/sensitivity.json` | a few min |
| [`run_design.py`](run_design.py) | Ranks 200 design combinations (head tilts of 1° and 3° both ways; the 1° pools from `out/wedge.json`'s `design_basis`) by core, cladding, stray light, ghost and cost, as built and by the worse of the two tilt signs (`top_with_sign_error`). Records the changes added one at a time, the ladder-plate and head-tilt cases, each head option for the best design (`head_options`), and the pool under each tilt. | `out/design.json` | about 40 s |
| [`run_ring.py`](run_ring.py) | A return ring on the port face under the collimator: for bores of Ø10–20, how much of the melt pool's "port and collimator housing" light it takes off the collimator's face and how much still reaches it, whether it stops any light bound for the fiber end, and how much of the forward beam it clips. Its housing totals repeat `cladding.json` and `wedge.json` as a check. Needs `beamline.trace_return`'s `port_h`. | `out/ring.json` | about 5 min |
| [`run_pivot.py`](run_pivot.py) | Where a head tilt turns: about the bed, as the tracer models it, or about the head's seat (the lens flange, 347 mm up), as a shim alone does. The smooth pool's core return on `run_design.py`'s basis at 1° and 3° the right way and 1° the wrong way, both ways, and the least lean over the blanks. Its bed-pivot rows repeat `design.json` and `wedge.json` as a check | `out/pivot.json` | about 30 s |
| [`run_thermal.py`](run_thermal.py) | Part temperatures from the stray table as labeled estimates: absorbed watts, heating rates, parked steady-state upper bounds, the ghosts' focus on bare or anodized aluminum, and the box's extra heat. Uses only the standard library. | `out/thermal.json` | < 1 s |
| [`figures.py`](figures.py) | The seven figures in `../img/`. Pass names to draw only some: `core_map`, `pool_direction`, `pool_ripple`, `stray` (`stray_parts` and `stray_map`), `design` (`design_steps`) or `tilt_sweep`; add `--recompute` with `core_map` to rebuild `out/core_maps.npz`. | `img/*.png` | about 2 min |

Run them from the repository root with a Python that has numpy (and matplotlib for `figures.py`), in this order:

```bash
P=desktop-lpbf/analysis/optics/back-reflection/sim
python $P/run_returns.py && python $P/powder.py && python $P/run_pool.py && python $P/run_pool.py --direction
python $P/run_stray.py && python $P/run_cladding.py && python $P/run_sensitivity.py && python $P/run_pool_ripple.py
python $P/run_pool_ripple.py --tilt1 && python $P/run_wedge.py
python $P/run_design.py && python $P/run_ring.py && python $P/run_pivot.py && python $P/run_thermal.py && python $P/figures.py
```

`run_design.py` reads every other table; `figures.py` reads all of them. Most scripts take `--quick` for a coarse
check. The Monte Carlo parts are seeded, so a rerun with the same numpy reproduces the committed tables.

## What is real and what is estimated

- **From the CAD and the makers:**
  - the positions of every part, the lens's focal length and working distance, the mirrors' spacing and height;
  - the glass and its coatings;
  - the fast track's powder, plate and bed sizes.
- **Estimates:**
  - the mirrors' outlines, the lens's entrance aperture, and the collimator's focal length and aperture;
  - the blasted, ground and milled surfaces' statistics;
  - the melt pool's shape, and its ripple (`run_pool_ripple.py`: no measurement of a pool's surface at this scale);
  - liquid aluminum's reflectance (0.88 Drude, up to 0.96);
  - the absorptances in `run_thermal.py`.

  No 1.07 µm BRDF exists for machined or blasted aluminum, and no angular measurement of a melt pool's reflection
  ([`../edison/sim-brdf/`](../edison/sim-brdf/answer.md)). `run_sensitivity.py` shows how the answer moves with the
  estimates.
- **k**, the lens's telecentricity, is bracketed with 0.58–0.86 as in the first study. S2 measures it.
