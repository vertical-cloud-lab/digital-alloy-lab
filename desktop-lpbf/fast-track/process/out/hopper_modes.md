# MK-08's modes and parked pulse, rim 35 against rim 60 (issue 492)

Made by [`hopper_modes.py`](../hopper_modes.py) with `analysis/powder/deposit/motor_mujoco.py`'s 3D model (powder-deposit.md section 3). All numbers are model output; the taller walls' 22.5 g of sheet and rivets is an estimate from the flat pattern.

## The first two modes (Hz), motor locked

| Hopper | Steel and fittings (g) | Powder, full (g) | fill 1 | fill 0.75 | fill 0.5 | fill 0.25 | fill 0 |
|---|---|---|---|---|---|---|---|
| d40 (motor_mujoco as is) | 45 | 42.0 | 204 / 395 | 215 / 412 | 228 / 436 | 246 / 472 | 268 / 529 |
| d40, rim 35 (as drawn) | 45 | 30.5 | 217 / 422 | 226 / 436 | 238 / 457 | 251 / 486 | 268 / 529 |
| d40, rim 60 (issue 492) | 68 | 59.2 | 172 / 358 | 182 / 375 | 193 / 396 | 208 / 427 | 227 / 472 |

The QFF-130 runs at 159-170 Hz at 12 V (powder-deposit.md section 3).

## The parked pulse: 0.11 s at 12 V, then the brake (slit, middle)

| Hopper | Fill | Motor at the brake (Hz) | Peak / rms vertical (g) | Peak / rms along the stroke (g) | Vertical swing, peak to peak (µm) | Under 1 g after the brake (s) |
|---|---|---|---|---|---|---|
| d40 (motor_mujoco as is) | 1 | 164 | 22.1 / 6.8 | 9.1 / 2.0 | 286 | 0.239 |
| d40 (motor_mujoco as is) | 0.5 | 164 | 23.0 / 6.9 | 6.7 / 2.0 | 244 | 0.238 |
| d40 (motor_mujoco as is) | 0 | 164 | 47.8 / 12.0 | 10.7 / 2.1 | 307 | 0.240 |
| d40, rim 35 (as drawn) | 1 | 164 | 21.3 / 6.6 | 9.7 / 2.1 | 260 | 0.239 |
| d40, rim 35 (as drawn) | 0.5 | 164 | 26.2 / 7.5 | 6.9 / 2.0 | 236 | 0.240 |
| d40, rim 35 (as drawn) | 0 | 164 | 47.8 / 12.0 | 10.7 / 2.1 | 307 | 0.240 |
| d40, rim 60 (issue 492) | 1 | 162 | 29.4 / 9.2 | 12.4 / 2.7 | 442 | 0.239 |
| d40, rim 60 (issue 492) | 0.5 | 163 | 22.9 / 7.2 | 8.6 / 2.3 | 315 | 0.240 |
| d40, rim 60 (issue 492) | 0 | 164 | 22.6 / 6.9 | 12.6 / 2.9 | 244 | 0.240 |

## Steady running at 12 V (slit, middle)

| Hopper | Fill | Motor (Hz) | Γ vertical | Γ along |
|---|---|---|---|---|
| d40 (motor_mujoco as is) | 1 | 169 | 18.8 | 1.4 |
| d40 (motor_mujoco as is) | 0.5 | 169 | 15.5 | 1.5 |
| d40 (motor_mujoco as is) | 0 | 170 | 13.1 | 1.1 |
| d40, rim 35 (as drawn) | 1 | 169 | 16.8 | 1.4 |
| d40, rim 35 (as drawn) | 0.5 | 170 | 14.7 | 1.5 |
| d40, rim 35 (as drawn) | 0 | 170 | 13.1 | 1.1 |
| d40, rim 60 (issue 492) | 1 | 166 | 29.0 | 2.4 |
| d40, rim 60 (issue 492) | 0.5 | 168 | 21.0 | 1.5 |
| d40, rim 60 (issue 492) | 0 | 169 | 15.5 | 1.6 |
