# DEM calibration of the lab's powders at real particle size (issue 501) — in progress

Work in progress from the ORC session started 2026-12-17 04:04 UTC. This README will open with the
answer (which contact parameters our powders need, how sure we are, and what changes from the old
DEM) once the GPU runs are in.

- `psd/`: size classes per powder, from the measured per-particle SEM sizes of the seven atomized Al
  lots (as atomized, and the -63 µm sieve fraction), plus a commercial AlSi10Mg 20-63 µm reference
  (vendor spec -> log-normal model). Made by `sim/psd_prep.py`.
- `params/`: calibrated parameter sets (posterior files) for other DEM sessions to use.
- `sim/`: the GPU DEM driver (Chrono DEM-Engine 3.2 through pyDEME) and the ORC job scripts.
