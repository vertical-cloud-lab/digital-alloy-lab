# Plate and bar distortion during a T3 build (issue 503, audit item 3)

**Answer (model: thermo-elasto-plastic FE with layer activation in CalculiX, 1 mm elements, 1 mm lumps).**

**T3's three 104 × 13 × 11 mm AlSi10Mg bars do not curl into the recoater blade while the substrate is held down.** On
the 200 °C plate, the top of a finished lump lifts at most **14 µm** at the bar ends relative to the bar's center. That
is under half a 30 µm layer. The ends' absolute rise above nominal is at most 11 µm.

| Plate | Most curl at the bar ends during the build | Released from the platen after cooling |
|---|---|---|
| 25 °C | 19 µm | 0.88 mm bow at the plate corners; the bars curl 0.61 mm end to center |
| **200 °C** (the fast track) | **14 µm** | **0.67 mm** at the corners; the bars curl **0.47 mm** |
| 500 °C (Tier B reserve) | 2.5 µm | Curl gone (−10 µm). The 6061 plate shrinks more than the AlSi10Mg bars, so the bar ends dip 0.21 mm |

**The part bows by about half a millimeter once it comes off the platen.** At 25 and 200 °C that is from the stress the
bars lock in. So stress-relieve the build on its plate before unscrewing it or cutting the bars off. Otherwise the
bars and plate spring by about 0.5–0.9 mm (model).

**The 200 °C preheat helps, but only partly:**

- It cuts the curl during the build by about a quarter (19 to 14 µm).
- It cuts the bow after release by about a quarter (0.88 to 0.67 mm).

## What changes

| Decision (where) | Before | After (model) | Change |
|---|---|---|---|
| T3 bar ends curling into the blade: the "untested recoater-crash case" (AUDIT item 3; `pareto/bed-recoater/`) | Only stiffness bounds: 1.15–2.0 N per 30 µm of blade lift; no distortion model | ≤ 14 µm of curl at 200 °C, ≤ 19 µm at 25 °C, with the substrate held flat | The curl alone doesn't reach a layer. The blade's crash case needs a spatter ball, a humped track or a lifted plate, not curl. Keep the substrate screwed to the platen for the whole build |
| 200 °C preheat as enough (study 3.3) | Assumed | Curl 14 µm; 0.67 mm bow after release | Enough for the build; not enough to avoid stress relief before removal |
| Tier B 500 °C reserve | Kept "for distortion" | Curl 2.5 µm; release curl −10 µm, but a 0.21 mm end dip from the plate/bar expansion mismatch | Buys little for T3 bars on a 6061 plate. A 500 °C plate would want a substrate matched to the alloy's expansion |
| Removal | Not planned in the repo | 0.5–0.9 mm spring on release | Stress-relieve on the plate (for AlSi10Mg, about 2 h at about 300 °C is the usual practice, literature) before unscrewing or cutting off |

## Method

[`make_distortion.py`](make_distortion.py) writes a CalculiX case; [`post_distortion.py`](post_distortion.py) reads
the monitor nodes after every step.

- **Geometry.** T3's 112 × 51 × 6 mm 6061 substrate with the three bars (from `ft_model.T3`), as a quarter model with
  symmetry planes, in C3D8I hexahedra of 1 mm.
- **Layers.** The bars grow in 1 mm lumps of 33 layers each. Each lump is added strain-free at the solidus (563 °C) and
  cooled to the plate temperature. The rest of the part stays at the plate temperature: conduction through 11 mm of
  aluminum takes about 2 s, shorter than a layer.
- **Supports.**
  - During the build, the substrate's bottom is held in z, as on the platen with the four M3 screws.
  - At the end, the part cools to 25 °C and is released onto 3 point supports.
- **Materials.** Temperature-dependent modulus, yield and secant expansion for as-built AlSi10Mg and 6061-T6, with
  literature trends below 300–400 °C and estimates above.

**Cost (measured, `sacct`):** 0.3–0.5 h on 16 cores each: 5–8 core-hours a case. That is far less than the audit's
40–120 core-hours guess, because the lumps are coarse. The finer check (0.5 mm elements and 0.5 mm lumps, about 8× the
elements, job 16478900) is at step 34 of 47 after 14 h. It will say how much the 1 mm lumps smear the curl.

## Caveats

- **Lumped layers.** One lump stands for 33 layers, all activated at the solidus at once. Real layers add their
  shrinkage one 30 µm layer at a time with a melt pool on top. That stress state differs, and the finer run checks part
  of it.
- **A flat, held bottom during the build.** The model assumes the screws and the platen hold the plate flat. The screw
  loads weren't written out. If a screw lets go, the plate can bow during the build, and that case isn't modeled.
- **No scan-scale heat.** The heat is uniform at the plate temperature, with no melt pool and no layer-to-layer
  temperature cycle. Item 1's tracks (`../meltpool/`) cover the pool.

## Files

- `make_distortion.py` and `post_distortion.py`
- `out/{T25,T200,T500}-h1-l1/`: `results.json`, `steps.csv` (every step's curl, end rise and plate bow), `post.txt`,
  `case_meta.json` and `PROVENANCE.json`
- ORC job script: `../orc/dist.sbatch`
