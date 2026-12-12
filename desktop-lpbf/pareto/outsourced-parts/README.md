# Pareto study: every made part outsourced (issue 391, 2026-12-12)

**Status: first pass, in progress.** `options.csv` holds one row per made piece × outsourcing route from the quotes
already on `claude/desktop-lpbf-fast-track` (PR 379's Xometry quotes, the flat study's OSH Cut and SendCutSend quotes,
SendCutSend CNC, JLCCNC, Craftcloud and JLC3DP printing, the lean run's lab routes), with each piece's complexity
metrics from `out/inventory.csv`. Fits, simplified parts, fresh quotes and the interference checks follow in this
branch's later commits; this README will then lead with the answer.

- `inventory.py` → `out/inventory.csv`: stock, finished and removed volume, setups, features, FreeCAD CAM minutes,
  callouts and need date for all 79 pieces in `fast-track/fab/out/pieces.json`.
- `options.py` → `options.csv`: the shared Pareto format (`area = made_parts`).

Conventions (details in `options.py`'s docstring): lead days are calendar days from an order on Mon Dec 14 to the
first BYU working day the part is in hand; costs are the vendor's price with shipping where shown, no Utah sales tax;
order-level fees are rows of their own with `part_numbers = order`.
