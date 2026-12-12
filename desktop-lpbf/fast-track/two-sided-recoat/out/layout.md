# Two-sided layouts: stage travel and well block (issue 422)

Written by `layout.py`. Carriage = the carriage's center (the hopper's outlet in B and D, the cord in C and E), in mm from the plate's center, at its two ends. Block = the well block's length along x (today: T3 136, Ø40 80).

| Bed | Layout | Carriage ends | Travel | Block | Fits | Notes |
|---|---|---|---:|---:|---|---|
| t3 | one-sided (as drawn) | -64 to 76.5 | 140.5 | 136 | X-LSM150B (FT-1): yes, as mounted | as drawn |
| t3 | B: one hopper, a cord each side, a slot each side | -83.5 to 83.5 | 167 | 150 | X-LSM150B (FT-1): no (14.6 short); X-LSM200B: yes, 18.1 spare each end | slots at ±(65-70); the dose pulsed on the move |
| t3 | C: cord alone, a doser line each side, a slot each side | -73 to 73 | 146 | 152 | X-LSM150B (FT-1): only re-centered, 3.2 spare each end; X-LSM200B: yes, 28.6 spare each end | lines at ±62, slots at ±(66-71); the cord's carrier made symmetric |
| t3 | D: one hopper, a cord each side, no overflow | -76.5 to 76.5 | 153 | 163 | X-LSM150B (FT-1): no (0.6 short); X-LSM200B: yes, 25.1 spare each end | the excess rides between the cords; today's +x slot filled (a new block) |
| t3 | E: two hoppers, one cord between them, a slot each side | -93 to 93 | 186 | 176 | X-LSM150B (FT-1): no (33.6 short); X-LSM200B: yes, 8.6 spare each end | dose points at ±76, slots at ±(78-83); a second hopper and vibrator |
| d40 | one-sided (as drawn) | -31.1 to 35.5 | 66.6 | 80 | X-LSM150B (FT-1): yes, as mounted; X-LSM100B (FT-1V): yes, as mounted | as drawn |
| d40 | B: one hopper, a cord each side, a slot each side | -42.5 to 42.5 | 85 | 82 | X-LSM150B (FT-1): yes, as mounted; X-LSM100B (FT-1V): yes, as mounted | slots at ±(29-36); the dose pulsed on the move |
| d40 | D: one hopper, a cord each side, no overflow | -35.5 to 35.5 | 71 | 81 | X-LSM150B (FT-1): yes, as mounted; X-LSM100B (FT-1V): yes, as mounted | the excess rides between the cords; today's +x slot filled (a new block) |
| d40 | E: two hoppers, one cord between them, a slot each side | -47 to 47 | 94 | 98 | X-LSM150B (FT-1): yes, as mounted; X-LSM100B (FT-1V): only re-centered, 3.8 spare each end; X-LSM200B: yes, 54.6 spare each end | dose points at ±35, slots at ±(37-44); a second hopper and vibrator |
