# Back reflection into the laser: model results (`return_model.py`)

1,070 nm, M² 1.1, 5 mm beam, f = 254.4 mm: spot 76 µm, z_R 3.88 mm, image-space half-angle 9.8 mrad. Openings: scan mirrors Ø25, head entrance Ø35 (Ø18 in optics_t3.py), collimator Ø10 at f_c 35.7 mm (estimates). Polished plate R 0.90 and round trip T 0.95 (fast-track's values) unless stated: **342 W comes back to the lens at 400 W**.

## C. On-axis bound: flat polished plate on the lens axis, square to it, at focus

| Laser (W) | Back at the lens, R 0.85–0.94 × T 0.91–0.95 (W) | Fast-track form, 0.90 × 0.95 (W) |
|---|---|---|
| 200 | 155–179 | 171 |
| 300 | 232–268 | 256 |
| 400 | 309–357 | 342 |
| 500 | 387–446 | 428 |

Peak irradiance of the full 342 W return: 3.5 kW/cm² on the scan mirrors (collimated, w 2.5 mm); radius 1.28 mm and 13.3 kW/cm² 130 mm above the focus, where a polished plate's return meets the cover-slide holder.

## D. Plate tilt on the lens axis (400 W, 342 W back)

| Tilt (°) | Δ at the mirrors (mm) | Core (W) | Cladding (W) | Collimator housing (W) | Head walls (W) | On the mirrors (W) |
|---|---|---|---|---|---|---|
| 0.0 | 0.0 | 342 | 0 | 0.115 | 0 | 342 |
| 0.05 | 0.4 | 331 | 10.4 | 0.178 | 0 | 342 |
| 0.1 | 0.9 | 301 | 40.1 | 0.443 | 0 | 342 |
| 0.2 | 1.8 | 206 | 133 | 3.0 | 0 | 342 |
| 0.25 | 2.2 | 155 | 179 | 7.1 | 0 | 342 |
| 0.3 | 2.7 | 110 | 217 | 15.3 | 0 | 342 |
| 0.4 | 3.6 | 45.4 | 243 | 53.6 | 0 | 342 |
| 0.5 | 4.4 | 14.6 | 199 | 129 | 0 | 342 |
| 0.75 | 6.7 | 0.283 | 25.5 | 316 | 0 | 342 |
| 1.0 | 8.9 | 0.001 | 0.236 | 341 | 0 | 341 |
| 1.5 | 13.3 | 2e-10 | 3e-09 | 82.2 | 0 | 82.2 |
| 2.0 | 17.8 | 2e-22 | 0 | 0.004 | 0 | 0.004 |
| 2.5 | 22.2 | 4e-41 | 0 | 1e-12 | 0 | 1e-12 |
| 3.0 | 26.6 | 3e-65 | 0 | 1e-27 | 0 | 1e-27 |
| 4.0 | 35.5 | 0 | 0 | 1e-73 | 0 | 1e-73 |
| 5.0 | 44.4 | 0 | 0 | 0 | 0 | 0 |

Tilt needed on the lens axis (degrees): core < 100.0 W: 0.31; core < 10.0 W: 0.53; core < 1.0 W: 0.68; core < 0.1 W: 0.80; into_collimator < 100.0 W: 0.62; into_collimator < 10.0 W: 0.81; into_collimator < 1.0 W: 0.94; into_collimator < 0.1 W: 1.03; past_entrance < 100.0 W: 1.48; past_entrance < 10.0 W: 1.67; past_entrance < 1.0 W: 1.79; past_entrance < 0.1 W: 1.89; on_mirrors < 100.0 W: 1.48; on_mirrors < 10.0 W: 1.67; on_mirrors < 1.0 W: 1.79; on_mirrors < 0.1 W: 1.89

With the Ø18 entrance of optics_t3.py: past_entrance < 10.0 W: 1.27; past_entrance < 1.0 W: 1.39; past_entrance < 0.1 W: 1.49

## E. Level plate against distance from the lens axis (400 W)

| k | r (mm) | Chief ray (°) | Δ (mm) | Core (W) | Cladding (W) | Collimator housing (W) | On the mirrors (W) |
|---|---|---|---|---|---|---|---|
| 0.58 | 0 | 0.00 | 0.0 | 342 | 0 | 0.115 | 342 |
| 0.58 | 2 | 0.26 | 2.3 | 145 | 189 | 8.5 | 342 |
| 0.58 | 3 | 0.39 | 3.5 | 49.3 | 244 | 49.1 | 342 |
| 0.58 | 5 | 0.65 | 5.8 | 1.6 | 75.2 | 265 | 342 |
| 0.58 | 8 | 1.05 | 9.3 | 4e-04 | 0.075 | 340 | 340 |
| 0.58 | 10 | 1.31 | 11.6 | 2e-07 | 1e-05 | 256 | 256 |
| 0.58 | 13 | 1.70 | 15.1 | 5e-14 | 2e-14 | 6.0 | 6.0 |
| 0.58 | 16 | 2.09 | 18.6 | 2e-25 | 0 | 2e-04 | 2e-04 |
| 0.58 | 20 | 2.61 | 23.2 | 4e-46 | 0 | 1e-15 | 1e-15 |
| 0.58 | 30 | 3.92 | 34.8 | 0 | 0 | 4e-69 | 4e-69 |
| 0.58 | 50 | 6.53 | 58.0 | 0 | 0 | 0 | 0 |
| 0.58 | 80.2 | 10.48 | 93.0 | 0 | 0 | 0 | 0 |
| 0.72 | 0 | 0.00 | 0.0 | 342 | 0 | 0.115 | 342 |
| 0.72 | 2 | 0.32 | 2.9 | 90.7 | 230 | 21.5 | 342 |
| 0.72 | 3 | 0.49 | 4.3 | 17.3 | 208 | 117 | 342 |
| 0.72 | 5 | 0.81 | 7.2 | 0.085 | 10.6 | 331 | 342 |
| 0.72 | 8 | 1.30 | 11.5 | 2e-07 | 2e-05 | 263 | 263 |
| 0.72 | 10 | 1.62 | 14.4 | 1e-12 | 4e-12 | 20.0 | 20.0 |
| 0.72 | 13 | 2.11 | 18.7 | 4e-26 | 0 | 9e-05 | 9e-05 |
| 0.72 | 16 | 2.59 | 23.0 | 3e-45 | 0 | 4e-15 | 4e-15 |
| 0.72 | 20 | 3.24 | 28.8 | 6e-79 | 0 | 8e-37 | 8e-37 |
| 0.72 | 30 | 4.86 | 43.2 | 0 | 0 | 0 | 0 |
| 0.72 | 50 | 8.11 | 72.0 | 0 | 0 | 0 | 0 |
| 0.72 | 80.2 | 13.01 | 115.5 | 0 | 0 | 0 | 0 |
| 0.86 | 0 | 0.00 | 0.0 | 342 | 0 | 0.115 | 342 |
| 0.86 | 2 | 0.39 | 3.4 | 51.5 | 244 | 46.7 | 342 |
| 0.86 | 3 | 0.58 | 5.2 | 4.8 | 132 | 205 | 342 |
| 0.86 | 5 | 0.97 | 8.6 | 0.002 | 0.499 | 341 | 342 |
| 0.86 | 8 | 1.55 | 13.8 | 2e-11 | 2e-10 | 49.8 | 49.8 |
| 0.86 | 10 | 1.94 | 17.2 | 2e-20 | 0 | 0.024 | 0.024 |
| 0.86 | 13 | 2.52 | 22.4 | 6e-42 | 0 | 4e-13 | 4e-13 |
| 0.86 | 16 | 3.10 | 27.5 | 1e-70 | 0 | 3e-31 | 3e-31 |
| 0.86 | 20 | 3.87 | 34.4 | 0 | 0 | 1e-66 | 1e-66 |
| 0.86 | 30 | 5.81 | 51.6 | 0 | 0 | 0 | 0 |
| 0.86 | 50 | 9.68 | 86.0 | 0 | 0 | 0 | 0 |
| 0.86 | 80.2 | 15.53 | 137.9 | 0 | 0 | 0 | 0 |

Nearest distance from the lens axis for each limit (mm): k 0.58: core < 1 mW: 7.7; k 0.58: into the collimator < 0.1 W: 7.9; k 0.58: on the mirrors < 1 W: 13.7; k 0.58: on the mirrors < 0.01 W: 15.1; k 0.72: core < 1 mW: 6.2; k 0.72: into the collimator < 0.1 W: 6.4; k 0.72: on the mirrors < 1 W: 11.0; k 0.72: on the mirrors < 0.01 W: 12.1; k 0.86: core < 1 mW: 5.2; k 0.86: into the collimator < 0.1 W: 5.3; k 0.86: on the mirrors < 1 W: 9.2; k 0.86: on the mirrors < 0.01 W: 10.2

If the offset lay along galvo 1 instead (k from pareto/process/out/telecentricity.md): k 0.483: mirrors < 0.01 W from 18.1 mm; at 16 mm 2.7 W on the mirrors, 3e-05 W past a Ø18 entrance; k 0.502: mirrors < 0.01 W from 17.4 mm; at 16 mm 0.648 W on the mirrors, 2e-06 W past a Ø18 entrance

## F. Tilted plates

At the T3 blanks' nearest point (16 mm from the axis):

| k | Case | Δ (mm) | Core (W) | Into the collimator (W) | On the mirrors (W) |
|---|---|---|---|---|---|
| 0.58 | level | 18.6 | 2e-25 | 2e-25 | 2e-04 |
| 0.58 | leveling error 0.1 deg toward the axis | 17.7 | 3e-22 | 3e-22 | 0.005 |
| 0.58 | leveling error 0.5 deg toward the axis | 14.1 | 5e-12 | 3e-11 | 30.7 |
| 0.58 | 3 deg head tilt about X, return pushed outward | 45.2 | 0 | 0 | 0 |
| 0.58 | 3 deg head tilt about X, the wrong way | 8.1 | 0.010 | 1.8 | 342 |
| 0.86 | level | 27.5 | 1e-70 | 1e-70 | 3e-31 |
| 0.86 | leveling error 0.1 deg toward the axis | 26.6 | 3e-65 | 3e-65 | 1e-27 |
| 0.86 | leveling error 0.5 deg toward the axis | 23.1 | 2e-45 | 2e-45 | 3e-15 |
| 0.86 | 3 deg head tilt about X, return pushed outward | 54.2 | 0 | 0 | 0 |
| 0.86 | 3 deg head tilt about X, the wrong way | 0.9 | 302 | 342 | 342 |

Focus-ladder plate tilted over the whole T3 plate (each point taken at focus; 400 W, polished):

| Tilt (°) | Normal leans | k | Retro point (x, y) from the axis (mm) | On the plate? | Max into the core (W) | Plate area > 1 W into the core | > 0.1 W into the collimator | > 1 W on the mirrors |
|---|---|---|---|---|---|---|---|---|
| 10 | normal toward the lens axis (-y) | 0.58 | (-0, 77) | no | 6e-13 | 0.0 % | 0.0 % | 0.2 % |
| 10 | normal toward the lens axis (-y) | 0.72 | (-0, 62) | **yes** | 330 | 0.9 % | 1.7 % | 4.3 % |
| 10 | normal toward the lens axis (-y) | 0.86 | (-0, 52) | **yes** | 320 | 0.7 % | 1.5 % | 4.6 % |
| 10 | normal away from the axis (+y) | 0.58 | (-0, -77) | no | 0 | 0.0 % | 0.0 % | 0.0 % |
| 10 | normal away from the axis (+y) | 0.72 | (-0, -62) | no | 0 | 0.0 % | 0.0 % | 0.0 % |
| 10 | normal away from the axis (+y) | 0.86 | (-0, -52) | no | 0 | 0.0 % | 0.0 % | 0.0 % |
| 10 | normal along +x | 0.58 | (-77, -0) | no | 4e-75 | 0.0 % | 0.0 % | 0.0 % |
| 10 | normal along +x | 0.72 | (-62, -0) | no | 5e-33 | 0.0 % | 0.0 % | 0.0 % |
| 10 | normal along +x | 0.86 | (-52, -0) | no | 5e-42 | 0.0 % | 0.0 % | 0.0 % |
| 10 | normal along -x | 0.58 | (77, -0) | no | 4e-75 | 0.0 % | 0.0 % | 0.0 % |
| 10 | normal along -x | 0.72 | (62, -0) | no | 5e-33 | 0.0 % | 0.0 % | 0.0 % |
| 10 | normal along -x | 0.86 | (52, -0) | no | 5e-42 | 0.0 % | 0.0 % | 0.0 % |
| 15 | normal toward the lens axis (-y) | 0.58 | (-0, 115) | no | 0 | 0.0 % | 0.0 % | 0.0 % |
| 15 | normal toward the lens axis (-y) | 0.72 | (-0, 93) | no | 0 | 0.0 % | 0.0 % | 0.0 % |
| 15 | normal toward the lens axis (-y) | 0.86 | (-0, 77) | no | 1e-45 | 0.0 % | 0.0 % | 0.0 % |
| 15 | normal away from the axis (+y) | 0.58 | (-0, -115) | no | 0 | 0.0 % | 0.0 % | 0.0 % |
| 15 | normal away from the axis (+y) | 0.72 | (-0, -93) | no | 0 | 0.0 % | 0.0 % | 0.0 % |
| 15 | normal away from the axis (+y) | 0.86 | (-0, -77) | no | 0 | 0.0 % | 0.0 % | 0.0 % |
| 15 | normal along +x | 0.58 | (-115, -0) | no | 0 | 0.0 % | 0.0 % | 0.0 % |
| 15 | normal along +x | 0.72 | (-93, -0) | no | 0 | 0.0 % | 0.0 % | 0.0 % |
| 15 | normal along +x | 0.86 | (-77, -0) | no | 0 | 0.0 % | 0.0 % | 0.0 % |
| 15 | normal along -x | 0.58 | (115, -0) | no | 0 | 0.0 % | 0.0 % | 0.0 % |
| 15 | normal along -x | 0.72 | (93, -0) | no | 0 | 0.0 % | 0.0 % | 0.0 % |
| 15 | normal along -x | 0.86 | (77, -0) | no | 0 | 0.0 % | 0.0 % | 0.0 % |

## G. Surface finish

Specular share of a randomly rough surface at 1,070 nm, normal incidence (Davies; Bennett and Porteus):

| Rq (µm) | 0.01 | 0.02 | 0.05 | 0.1 | 0.2 | 0.4 | 0.8 | 1.6 | 3.2 |
|---|---|---|---|---|---|---|---|---|---|
| Specular share | 0.99 | 0.95 | 0.71 | 0.25 | 0.004 | 2.6e-10 | 4.6e-39 | 4.5e-154 | 0 |

Diffuse (Lambertian) reflection from the spot, on the lens axis (the worst place):

| Surface | Laser (W) | Into the core (W) | Into the collimator (W) | On the mirrors (W) |
|---|---|---|---|---|
| bead-blasted plate, R_d 0.7 (estimate) | 300 | 0.019 | 0.077 | 0.481 |
| bead-blasted plate, R_d 0.7 (estimate) | 400 | 0.026 | 0.103 | 0.642 |
| bead-blasted plate, R_d 0.7 (estimate) | 500 | 0.032 | 0.128 | 0.802 |
| powder bed, R_d 0.5 (1 - A, A ~ 0.5) | 300 | 0.014 | 0.055 | 0.344 |
| powder bed, R_d 0.5 (1 - A, A ~ 0.5) | 400 | 0.018 | 0.073 | 0.458 |
| powder bed, R_d 0.5 (1 - A, A ~ 0.5) | 500 | 0.023 | 0.092 | 0.573 |
| black-anodized plate, R_d 0.2 (estimate) | 300 | 0.006 | 0.022 | 0.138 |
| black-anodized plate, R_d 0.2 (estimate) | 400 | 0.007 | 0.029 | 0.183 |
| black-anodized plate, R_d 0.2 (estimate) | 500 | 0.009 | 0.037 | 0.229 |

Ground or machined plate (rough by the scalar test but gently sloped; facet model, total R 0.8, 304 W back at the lens, RMS slope Rdq an estimate):

| Rdq (rad) | Where | Into the core (W) | Cladding (W) | Into the collimator (W) | On the mirrors (W) |
|---|---|---|---|---|---|
| 0.03 | on the lens axis | 4.0 | 11.9 | 15.9 | 86.6 |
| 0.03 | 16 mm off axis, k 0.58 | 1.9 | 5.8 | 7.7 | 46.4 |
| 0.03 | 16 mm off axis, k 0.86 | 0.809 | 2.5 | 3.3 | 21.8 |
| 0.03 | 40 mm off axis, k 0.72 | 0.004 | 0.012 | 0.015 | 0.186 |
| 0.05 | on the lens axis | 1.5 | 4.4 | 5.8 | 34.6 |
| 0.05 | 16 mm off axis, k 0.58 | 1.1 | 3.3 | 4.5 | 26.9 |
| 0.05 | 16 mm off axis, k 0.86 | 0.816 | 2.4 | 3.3 | 19.9 |
| 0.05 | 40 mm off axis, k 0.72 | 0.114 | 0.345 | 0.459 | 3.1 |
| 0.1 | on the lens axis | 0.367 | 1.1 | 1.5 | 9.0 |
| 0.1 | 16 mm off axis, k 0.58 | 0.343 | 1.0 | 1.4 | 8.5 |
| 0.1 | 16 mm off axis, k 0.86 | 0.317 | 0.949 | 1.3 | 7.8 |
| 0.1 | 40 mm off axis, k 0.72 | 0.193 | 0.579 | 0.773 | 4.8 |
| 0.15 | on the lens axis | 0.163 | 0.489 | 0.652 | 4.1 |
| 0.15 | 16 mm off axis, k 0.58 | 0.158 | 0.474 | 0.633 | 3.9 |
| 0.15 | 16 mm off axis, k 0.86 | 0.153 | 0.458 | 0.611 | 3.8 |
| 0.15 | 40 mm off axis, k 0.72 | 0.123 | 0.368 | 0.490 | 3.1 |
| 0.3 | on the lens axis | 0.041 | 0.122 | 0.163 | 1.0 |
| 0.3 | 16 mm off axis, k 0.58 | 0.040 | 0.121 | 0.162 | 1.0 |
| 0.3 | 16 mm off axis, k 0.86 | 0.040 | 0.120 | 0.160 | 1.0 |
| 0.3 | 40 mm off axis, k 0.72 | 0.038 | 0.114 | 0.152 | 0.948 |

## H. Curved melt pool at focus (specular, 342 W back)

| Curvature radius (mm) | Core factor on axis | Tilt tolerance × flat | Return radius at the mirrors (mm) | On axis: core / cladding / on the mirrors (W) | 16 mm off axis, k 0.58: core / cladding / on the mirrors (W) | 80 mm off axis, k 0.86: core / cladding / on the mirrors (W) |
|---|---|---|---|---|---|---|
| 0.1 | 6.6e-04 | 38.8 | 194 | 0.227 / 0.227 / 2.8 | 0.219 / 0.227 / 2.8 | 0.030 / 0.135 / 1.0 |
| 0.3 | 5.9e-03 | 13.0 | 65 | 2.0 / 2.0 / 24.6 | 1.5 / 2.0 / 21.0 | 3e-08 / 5e-04 / 0.004 |
| 1 | 6.2e-02 | 4.0 | 20 | 21.3 / 20.6 / 191 | 0.687 / 7.1 / 56.7 | 9e-82 / 1e-40 / 6e-36 |
| 3 | 3.7e-01 | 1.6 | 7 | 128 / 93.2 / 341 | 1e-07 / 0.008 / 10.7 | 0 / 0 / 0 |
| 10 | 8.7e-01 | 1.1 | 3 | 297 / 42.4 / 342 | 5e-19 / 9e-16 / 0.018 | 0 / 0 / 0 |

## I. Fiber end

R_coll / f_c = 0.14 rad: everything that passes a Ø10 collimator lands on the fiber end inside the cladding's acceptance (0.22-0.46) but, beyond delta ~ 1.5 w, outside the core mode.
