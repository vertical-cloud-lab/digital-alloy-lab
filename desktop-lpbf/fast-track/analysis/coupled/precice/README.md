# Bed ↔ gas through preCICE (two-way, steady)

The FT-1T3 bed (CalculiX, half model x ≥ 0) is coupled two ways to the chamber gas (OpenFOAM v2406
`buoyantSimpleFoam`, steady, k-omega SST, argon, half chamber) across the open bed top: the floor
faces with x ≤ 68 mm and |y| ≤ 32.5 mm, between the nozzle and the collector (612 fluid faces, 504
solid faces, all at z = 0). The heaters and the laser keep the one-way calibration's fixed powers, so
the solid's control-point temperatures drift by however much the coupling changes the top losses.

Toolchain: the `dal-precice:2406` image ([`Dockerfile`](Dockerfile), [`apptainer.def`](apptainer.def),
[`INSTALL.md`](INSTALL.md)): OpenFOAM v2406, preCICE 3.5.0, `ccx_preCICE` (CalculiX 2.20, adapter
2.20.2), OpenFOAM adapter 1.4.0.

## Coupling and why

| Choice | Why |
|---|---|
| **Robin-Robin**: each side sends its sink temperature and heat-transfer coefficient (`Sink-Temperature-*`, `Heat-Transfer-Coefficient-*`) | Dirichlet-Neumann with the solid reading temperature diverges: the aluminum bed's conductance (k/L, order 1e3-1e4 W/m²K) dwarfs the gas's (about 20 W/m²K). The reverse (solid reads heat flux) needs a face-flux `S2` slot on the coupled faces, and in the built cases the laser already uses that slot on 208 of them (CalculiX keeps one `S2` load per face, so the adapter would overwrite the laser). Robin-Robin uses the `*FILM` slots, as `q1_bed/bed_ccx.write_precice_solid` intends. |
| **Serial-explicit**, solid first, 5 fluid iterations per window, 200 windows (1000 fluid iterations) | The fluid is steady SIMPLE (deltaT 1, one iteration per step). Implicit coupling would checkpoint and repeat unconverged SIMPLE iterations; Robin-Robin is stable explicitly, and at steady state the one-window lag vanishes. The fluid's initial data is sent before the first window. |
| **Transient solid with every density × 0.01** (`*HEAT TRANSFER, DIRECT`, one 5 s increment per window) | Settles the bed within the run without the steady step's load ramp; only the steady answer is used. |
| **Interface films `F2NU` → `F2`** | A `...NU` film calls user subroutine `film.f`, and the stock one in `ccx_preCICE` sets h = 200 W/m²K, ignoring the values the adapter writes. Plain `F2` uses them. |
| **Field split after `createPatch`** | `createPatch -overwrite` in v2406 rewrites the mesh but not the fields, so `split_floor.py` splits every field's `floor` entry into `floor` + `bed` and checks the new face order against face centers written before and after (it stops on a mismatch). T on `bed` is `mixed`, which the adapter drives. |
| **Nearest-neighbor mapping** | The 612 fluid and 504 solid face centers lie in the same plane. The mapping is not conservative, so the two interface-heat figures below differ by 1-2.5 %. |

What the adapters exchange: the fluid sends its near-wall cell temperature and kappaEff × deltaCoeff
(about 620 W/m²K at the bed: a near-wall conductance, not the 17.9 W/m²K bulk coefficient of the
one-way model); the solid sends its near-surface temperature and k/δ. Heat into the gas per solid face
is h_fluid (T_face − T_sink,fluid).

The block-top strips (0.0325 < |y| ≤ 0.0455, x ≤ 68 mm) hold no floor faces in the xcoarse mesh
(the bed box already takes all floor faces there), so they needed no temperature of their own.
`cases/createPatchDict` still asks for a `bedstrip` patch; createPatch drops it when empty.

## Results (xcoarse gas mesh, 2026-12-12)

Whole bed, positive from the bed top into the gas. Fluid side = OpenFOAM's `wallHeatFlux` integrated
over `bed`; solid side = CalculiX's film integral over the coupled faces. One-way = `../out/q1/bed3d_oneway.json`.

| Case | Heat into gas, W: fluid / solid (one-way) | Substrate top center, °C (one-way) | Block TC, °C (one-way) | Interface T, °C: area mean / max | Outlet T, °C: area / mass-weighted | Change over last 50 windows |
|---|---|---|---|---|---|---|
| idle | 24.28 / 24.49 (24.46) | 199.51 (200.0) | 200.00 (200.0) | 199.40 / 200.26 | 59.7 / 53.0 | 0.007 W, 0.037 K |
| A = 0.45 | 26.36 / 26.97 (26.76) | 224.57 (225.69) | 199.73 (200.0) | 213.65 / 225.37 | 61.8 / 54.5 | 0.009 W, 0.040 K |
| A = 0.6 | 29.87 / 30.64 (30.55) | 253.15 (254.27) | 217.49 (217.53) | 237.74 / 254.23 | 65.4 / 57.0 | 0.009 W, 0.045 K |

So two-way coupling leaves the gas's take within about 2 % of one-way and lowers the substrate by
0.5-1.1 K and the block thermocouple by 0-0.3 K at fixed heater powers. All three meet the stop test
(heat < 0.05 W and both probes < 0.05 K over the last 50 windows) at the 1000-iteration limit. Wall
time 12.7-14.5 min each with a serial fluid (idle with 2 CPUs; A = 0.45 and 0.6 side by side, 1 CPU each). Files: `out/<case>/result.json`,
`out/<case>/interface.csv` (x, y, T, q per solid face, last window).

## Building and running a case

```bash
P=<repo>/desktop-lpbf/fast-track/analysis/coupled/precice
bash $P/prep_fluid.sh <run dir> <solved uncoupled gas case>     # its latest time is the start
python3 -I $P/setup_case.py <run dir> --A <0|0.3|0.45|0.6>      # 0 = idle; needs numpy (imports ../q1_bed)
# both participants in one container:
sudo -n docker run --rm --user $(id -u):$(id -g) -e HOME=/tmp --cpus=2 -v <run dir>:<run dir> -v $P:$P dal-precice:2406 \
  -c "python3 $P/run_coupled.py <run dir> fluid-openfoam solid-calculix --timeout 36000"
python3 -I $P/post_case.py <run dir> 0                          # 0: wall time from run_coupled.json
```

On ORC, [`../orc/precice_bed.sbatch`](../orc/precice_bed.sbatch) runs the same four steps with the
Apptainer image. `prep_fluid.sh` runs the OpenFOAM tools itself: directly if `topoSet` is on PATH,
else in `$PSIF` with Apptainer, else in Docker (`$PRECICE_IMAGE`, default `dal-precice:2406`).
`setup_case.py` writes a parallel fluid `run.sh` (scotch `decomposePar`, `mpirun -np N`,
`reconstructPar -latestTime`) when `--np` or `$NP` / `$SLURM_NTASKS` is above 1. Options:
`--window` (fluid iterations per window, default 5), `--max-time` (fluid iterations, 1000),
`--rho-scale` (0.01).

| File | Role |
|---|---|
| `prep_fluid.sh`, `split_floor.py` | copy the gas case (constant/, system/, latest time), split `bed` off `floor`, split the fields |
| `setup_case.py` | solid from `bed_ccx.write_precice_solid` (powers from `../out/q1/bed3d_oneway.json`) plus the edits above, probe node set, `controlDict` / `preciceDict` / `config.yml` / `precice-config.xml` from `cases/`, `run.sh` for both participants, `setup.json` |
| `run_coupled.py` | starts both participants' `run.sh`, kills the other if one fails, writes `run_coupled.json` |
| `post_case.py` | `result.json` (heat, interface T, probes, outlet T, convergence, one-way values) and `interface.csv` |
| `cases/` | templates: `precice-config.xml`, `preciceDict`, `controlDict` (its `functions` block replaces the gas case's), `topoSetDict`, `createPatchDict`, `config.yml` |

Probes: the nearest solid nodes to the substrate's top center (0, 0, −h_built) and to the block
thermocouple (60, 0, −20) mm. CalculiX applies one `FREQUENCY` to all `*NODE PRINT`s in a step, so
`solid.dat` has them every 20 windows and the 50-window change is interpolated.

## Implicit check (A = 0.6, 2026-12-12)

Restarted from the converged explicit state (gas at iteration 1500, solid initial temperatures from
its last frd) with serial-implicit, IQN-ILS on the fluid's data, max 8 iterations, relative 1e-3 on
the sink temperatures and 1e-2 on the film coefficients, initial relaxation 0.5, for 150 windows.
The OpenFOAM adapter accepts checkpointing with steady `buoyantSimpleFoam`, and every window
converged: 6, 4, then 3 iterations (windows 3-19), then 1 (windows 20-149), 191 coupling
iterations for 149 windows (initial relaxation 0.1 was slower in a 30-window test, 77 against 72).

Any (re)start of the gas case, explicit too, gives a one-window spike in the gas's take from the bed
(about 190-210 W for the half model, with continuity errors near 1 in the first iterations), which
cools the low-heat-capacity solid (densities x 0.01) by up to 50 K. The substrate probe then reads
247.92 C at window 30 (explicit continuation: 245.12 C), 252.96 C at 90 and 253.14 C at 150.

At the end the implicit run matches the converged explicit run: substrate / block 253.14 / 217.48 C
against 253.15 / 217.49 C, and heat into the gas 29.87 / 30.64 W (fluid / solid) against
29.87 / 30.64 W. Over the last 30 windows the probes rose 0.035 / 0.033 K and the heat changed by
under 0.01 W. Results are in `out/A0.6_implicit/`.

The run did not end cleanly. After window 150's solid solve, CalculiX's step end (750 s) fell
1.9e-12 s short of preCICE's max-time, so preCICE asked for the remainder, `ccx_preCICE` got a
zero-length increment, grew to 13.5 GB and was killed by the kernel. Runs with 150 s and 1000 s
steps (1000 s is the default) ended cleanly.
