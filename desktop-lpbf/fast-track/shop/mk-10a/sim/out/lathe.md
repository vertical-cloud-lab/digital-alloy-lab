# MK-10a lathe setups: 2D check (`lathe_check.py`)

The half-section through the axis, grid 0.05 mm. Simulation of the programs, not a record of a cut. How exact: see the script's docstring.

| Op | Program | Moves | Verdict | Collisions | Rapids into stock | Gouge, deepest (mm) | Left, thickest (mm) |
|---|---|---|---|---|---|---|---|
| L1A | `programs/L1A.nc` (O21043) | 33 | PASS | 0 | 0 | 0.000 | 0.071 |
| L1B | `programs/L1B.nc` (O21044) | 17 | PASS | 0 | 0 | 0.000 | 0.000 |
| L2 | `programs/L2.nc` (O21045) | 21 | PASS | 0 | 0 | 0.000 | 0.000 |

Least clearances (mm, move number in the op's list):

- **L1A:** bar to chuck 140.25 (move 16); bar to soft jaws 90.54 (move 28); bar to stock 2.24 (move 29); holder to chuck 144.15 (move 12); holder to soft jaws 94.15 (move 12); holder to stock 4.10 (move 9); insert to chuck 138.25 (move 16); insert to soft jaws 88.39 (move 28); turret block to chuck 182.90 (move 15); turret block to soft jaws 132.90 (move 15)
- **L1B:** bar to chuck 140.70 (move 18); bar to soft jaws 91.29 (move 18); bar to stock 2.84 (move 16); holder to chuck 143.05 (move 12); holder to soft jaws 93.05 (move 12); holder to stock 4.10 (move 9); insert to chuck 138.70 (move 18); insert to soft jaws 89.09 (move 19); turret block to chuck 181.80 (move 15); turret block to soft jaws 131.80 (move 15)
- **L2:** bar to chuck 138.70 (move 22); bar to soft jaws 89.31 (move 23); bar to stock 2.84 (move 20); holder to chuck 141.05 (move 16); holder to soft jaws 91.05 (move 16); holder to stock 4.10 (move 13); insert to chuck 136.70 (move 22); insert to soft jaws 87.10 (move 23); turret block to chuck 180.70 (move 19); turret block to soft jaws 130.70 (move 19)
