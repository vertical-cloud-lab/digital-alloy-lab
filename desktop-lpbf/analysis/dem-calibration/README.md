# DEM calibration of the lab's powders at real particle size (issue 501) — in progress

Work in progress from the ORC sessions of 2026-12-17 (04:04 UTC, stopped at 04:54; resumed 08:40 UTC, stopped about
09:30 when its seat ran out; resumed 23:26 UTC).
This README will open with the answer (which contact parameters our powders need, how sure we are, and
what changes from the old DEM) once the GPU runs are in.

**For other DEM sessions (issue 502):** the parameter sets are in `params/`.

- `params/posterior_v0.json` is the **prior** (not calibrated): per powder, a point value and a range for
  each contact parameter (work of adhesion w, sliding and rolling friction, restitution, real E and nu),
  with the label and basis of each, the calibration targets we have, and first-principles estimates of the
  cohesive forces (van der Waals with roughness, capillary, electrostatic). Made by `sim/make_prior.py`.
- `params/posterior_v1.json` (calibrated) replaces it when it lands.

Folders:

- `psd/`: size classes per powder, from the measured per-particle SEM sizes of the seven atomized Al
  lots (as atomized, and the -63 µm sieve fraction), plus a commercial AlSi10Mg 20-63 µm reference
  (vendor spec -> log-normal model). Made by `sim/psd_prep.py`.
- `params/`: parameter sets (posterior files) for other DEM sessions to use.
- `sim/`: the GPU DEM driver (Chrono DEM-Engine 3.2 through pyDEME) and the ORC job scripts.
  - `dem_multi.py`: the driver. K contact-parameter sets per GPU simulation, superimposed as non-interacting
    families that start from the same particles (common random numbers). Modes `bulk` (poured and tapped packing,
    column collapse) and `spread` (one recoater pass over a plate).
  - `campaign_cal.py`: the calibration design (scrambled Sobol, 64 points in w, mu_pp, mu_pw, mu_r, e) and the
    stiffness ladder; writes one config per simulation and appends it to the task list.
  - `lane.py` + `worker.sbatch`: node-packed GPU workers. One Slurm job takes a whole 4-GPU node and runs one lane
    per GPU; all lanes on all nodes claim tasks from one append-only `tasks.txt`.
  - `dem_run.py`: the single-set driver of session 2, kept because the scaling benchmark used it.
- `runs/session2_smoke/`: logs and configs of session 2's debug, benchmark and smoke jobs (16478018, 16478313,
  16478314, 16478407, 16478408), node names removed.
