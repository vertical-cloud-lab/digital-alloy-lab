# Trial results: templates and the ingest script

The CSVs in this folder are empty templates (header only). Fill them in after each session.
`ingest.py` reads them and writes `out/ingest_summary.md`. It covers:

- every fusion threshold;
- the effective absorptance `η_eff` that each threshold implies;
- `η_eff` again from each fused track's depth and width;
- whether the X2 and the MX agree;
- rows 1, 2, 3, 5 and 7 of [`../decision-map.md`](../decision-map.md) applied to the numbers.

```
python custom-ded/trials/results/ingest.py                  # the real results in this folder
python custom-ded/trials/results/ingest.py --make-example   # a synthetic trial in example/, then ingests it
```

## The templates

| File | One row per | Notes |
|---|---|---|
| `tracks.csv` | track (coarse ladder, fine ladder, 400 °C, tilted) | `fused` is `yes`, `no` or `partial`; `partial` counts as not fused. Width, height and depth are in µm, from the transverse section; depth is measured below the plate's original surface |
| `walls.csv` | one-bead wall | `fused` = every layer bonded to the one below in the section |
| `density.csv` | Archimedes reading | `mass_air_g`, `mass_water_g` and the water temperature. The reference density comes from a dense piece of the same heat, measured on the same balance (see [`../README.md`](../README.md)) |
| `hardness.csv` | HV1 indent | the height above the plate, in mm |
| `conductivity.csv` | %IACS reading | the method (eddy current or four-wire), frequency, probe and height. See the skin-depth limits in the README |
| `catchment.csv` | wall or cube | plate mass before and after, and the powder fed (feeder log or hopper weighed) |
| `gradient.csv` | gradient step | set and measured wt% Ni (EDS or XRF), with HV1 and %IACS if measured |
| `powder_log.csv` | powder jar | mass out and back, destination, O before and after: the lot's bookkeeping across trips |

## What the example shows

`example/` is synthetic. `ingest.py --make-example` draws a "true" absorptance inside the published band: 0.30 for
NAB and 0.33 for CuNi 90/10. It gives each track's threshold 3 % scatter, and each depth and width 5 %. It runs
the coarse ladders from [`../matrix.csv`](../matrix.csv), centers the fine ladder on the coarse bracket (on the
400 °C plate where the cold plate never fused), and ingests the result.

- **Absorptance recovered:** NAB 0.304, CuNi 0.338, so within 1.4 % and 2.3 % of the truth.
  `../check_trials.py` fails if either misses by more than 5 %.
- **Censoring, as the plan expects:** at these values the X2's cold-plate tracks never fuse at 1 kW, so the X2's
  absorptance comes from its 400 °C tracks and its fine ladder.
- **A borderline verdict:** NAB at 10 mm/s on a 400 °C plate lands exactly on the 1 kW cutoff. Verdicts within 5 % of
  a cutoff are marked "borderline" rather than called.

Nothing in `example/` is a measurement. Delete it or leave it, but never copy its numbers into the plan.
