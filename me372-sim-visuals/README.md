# ME EN 372: animated simulation visuals

A click-through deck for ME EN 372 (machine design), December 4, 2026
([issue 324](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/324)). 6 animated slides go one level deeper into the
simulations behind the Digital Alloy Lab's desktop LPBF machine and the atomizer collection cup:
heat transfer, fluid dynamics, structures and vibration, and materials science.

## Presenting

Open `index.html` in a browser (Chrome or Firefox) from a local copy of this folder; the clips
load by relative path, so keep `clips/` next to it. Keys: arrows, space or click to move, **N**
toggles the speaker notes, **F** fullscreen, **R** replays the current clip. Each slide's
`<aside class="notes">` holds one line naming the course idea (Kt, modes or buckling,
boundary-condition assumptions, hand calc vs. FEA), what the clip shows, and the caveats.

Every clip is 1920×1080 H.264, 24 fps, and loops. The top 150 px of each clip is left blank for
the slide title, which the deck draws in HTML so it can be edited without re-rendering. All text
inside the clips is at least 48 px at 1080p.

## Slides

Source files are pinned to the PR head commit they were read from (PR 266 `61c286c`,
PR 281 `6d1a786`, PR 294 `555a01d`, PR 302 `05ee31b`, PR 249 `cc25b6f`, PR 312 `8c6f035`).

| # | Topic | Title | Clip | Source (PR, commit) | Script | Course idea |
|---|---|---|---|---|---|---|
| 3 | Heat transfer | Rosenthal hand calc gives a melt pool 10–20 % smaller | [`ht_meltpool.mp4`](clips/ht_meltpool.mp4) | `desktop-lpbf/analysis/out/monitoring/melt/analytic.json` (PR 281, [`6d1a786`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/6d1a786/desktop-lpbf/analysis/out/monitoring/melt/analytic.json))<br>`desktop-lpbf/analysis/out/monitoring/melt/fv_cases.jsonl` (PR 281, [`6d1a786`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/6d1a786/desktop-lpbf/analysis/out/monitoring/melt/fv_cases.jsonl))<br>`desktop-lpbf/analysis/out/monitoring/melt/fv_summary.md` (PR 281, [`6d1a786`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/6d1a786/desktop-lpbf/analysis/out/monitoring/melt/fv_summary.md))<br>`desktop-lpbf/analysis/monitoring/melt/analytic.py` (PR 281, [`6d1a786`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/6d1a786/desktop-lpbf/analysis/monitoring/melt/analytic.py))<br>`desktop-lpbf/analysis/monitoring/melt/props.py` (PR 281, [`6d1a786`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/6d1a786/desktop-lpbf/analysis/monitoring/melt/props.py)) | [`ht_meltpool.py`](src/ht_meltpool.py) | hand calc vs. FEA: the closed-form Rosenthal point source and a 3-D finite-volume (fv3d) conduction solve size the same melt pool; the hand calc lands within 10–20 % and errs small. |
| 5 | Fluid dynamics | Argon jet sweeps the plate; recirculation stays above | [`cfd_crossflow.mp4`](clips/cfd_crossflow.mp4) | `desktop-lpbf/analysis/out/cfd/midplane_fix200_r6.png` (PR 294, [`555a01d`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d/desktop-lpbf/analysis/out/cfd/midplane_fix200_r6.png))<br>`desktop-lpbf/analysis/out/cfd/cfd_r6.json` (PR 294, [`555a01d`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d/desktop-lpbf/analysis/out/cfd/cfd_r6.json))<br>`desktop-lpbf/analysis/out/cfd/cfd_summary.md` (PR 294, [`555a01d`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d/desktop-lpbf/analysis/out/cfd/cfd_summary.md)) | [`cfd_crossflow.py`](src/cfd_crossflow.py) | boundary-condition assumptions: the flow pattern is set by the inlet flow rate, slot screens and outlet position chosen as boundary conditions, so the design is tuned by changing BCs, not the solver. |
| 6 | Fluid dynamics | Only the 140 L/min screened jet stays below pickup | [`cfd_shear.mp4`](clips/cfd_shear.mp4) | `desktop-lpbf/analysis/out/cfd/cfd_r6.json` (PR 294, [`555a01d`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d/desktop-lpbf/analysis/out/cfd/cfd_r6.json))<br>`desktop-lpbf/analysis/out/cfd/cfd_summary.md` (PR 294, [`555a01d`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d/desktop-lpbf/analysis/out/cfd/cfd_summary.md))<br>`desktop-lpbf/gas-flow.md` (PR 294, [`555a01d`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d/desktop-lpbf/gas-flow.md)) | [`cfd_shear.py`](src/cfd_shear.py) | hand calc vs. FEA: a closed-form allowable (the Shao & Lu entrainment threshold for loose powder) is checked against the simulated load (CFD wall shear on the plate), the same demand-vs-capacity check as stress vs. strength. |
| 8 | Structures and vibration | Bolted joints drop the gantry's first mode below 60 Hz | [`st_gantry_modes.mp4`](clips/st_gantry_modes.mp4) | `desktop-lpbf/fast-track/analysis/out/fea/struct-joints.json` (PR 294, [`555a01d`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d/desktop-lpbf/fast-track/analysis/out/fea/struct-joints.json))<br>`desktop-lpbf/fast-track/analysis/out/fea/struct.md` (PR 294, [`555a01d`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d/desktop-lpbf/fast-track/analysis/out/fea/struct.md))<br>`desktop-lpbf/fast-track/analysis/fea/ft_joints.py` (PR 294, [`555a01d`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d/desktop-lpbf/fast-track/analysis/fea/ft_joints.py)) | [`st_gantry_modes.py`](src/st_gantry_modes.py) | modes and boundary-condition assumptions: modelling the same frame's joints as bonded or as bolted springs moves its first natural frequency by up to 30 %. |
| 10 | Materials science | A narrow power window between unfused powder and keyholes | [`mat_process_map.mp4`](clips/mat_process_map.mp4) | `arroyave-orchid-tools/keyhole-alternatives/cfd/amalgamation-map-classes.csv` (PR 249, [`cc25b6f`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/cc25b6f/arroyave-orchid-tools/keyhole-alternatives/cfd/amalgamation-map-classes.csv))<br>`arroyave-orchid-tools/keyhole-alternatives/am-module-keyhole-boundary-normalized.csv` (PR 249, [`cc25b6f`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/cc25b6f/arroyave-orchid-tools/keyhole-alternatives/am-module-keyhole-boundary-normalized.csv))<br>`arroyave-orchid-tools/keyhole-alternatives/README.md` (PR 249, [`cc25b6f`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/cc25b6f/arroyave-orchid-tools/keyhole-alternatives/README.md)) | [`mat_process_map.py`](src/mat_process_map.py) | boundary-condition/input assumptions. One input (laser power, at a fixed 0.9 m/s) moves the same AlSi10Mg part from porous to dense to keyholed, and where the lines sit depends on the absorptivity the model assumes. |
| 12 | Optics | A dirty cover slide pulls the focus off the plate | [`ox_thermal_lens.mp4`](clips/ox_thermal_lens.mp4) | `desktop-lpbf/analysis/out/optics/thermal_lens.json` (PR 294, [`555a01d`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d/desktop-lpbf/analysis/out/optics/thermal_lens.json))<br>`desktop-lpbf/analysis/out/optics/beam_path.md` (PR 294, [`555a01d`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d/desktop-lpbf/analysis/out/optics/beam_path.md)) | [`ox_thermal_lens.py`](src/ox_thermal_lens.py) | boundary-condition assumptions. The slide's rim was modelled both held at ambient and insulated; the lens power changes by less than 0.1 % (0.2888 vs 0.2886 1/m for the light film), so the conclusion doesn't hinge on that BC. |

Slide 1 is the cover, and each topic opens with a section slide.

## Rebuilding

```bash
pip install matplotlib numpy scipy imageio-ffmpeg
python me372-sim-visuals/src/<clip script>.py      # writes clips/<name>.mp4
python me372-sim-visuals/src/build_deck.py         # rewrites index.html and this README
```

`src/me372style.py` holds the shared frame size, fonts (35 pt minimum = 48.6 px at dpi 100),
colours, the reserved title band and the H.264 writer. The scripts read source data from
worktrees of the PR branches; see the `SRC` paths at the top of each script.
