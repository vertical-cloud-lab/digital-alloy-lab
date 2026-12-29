# FT-1 laser-hazard numbers for the LSO (`lso_numbers.py`)

Inputs: 400 W CW at 1070 nm, M² 1.1, 5 mm collimated beam, f = 254 mm. Method and MPE values: PR 266's `desktop-lpbf/safety_calcs.py` §1 (ANSI Z136.1 via the NIU manual). Estimates for the request; the LSO's evaluation decides.

| Quantity | Value | Basis |
|---|---|---|
| MPE, eye, t >= 10 s | 5.0 mW/cm² | Z136.1 via the NIU manual (PR 266) |
| MPE, skin, t >= 10 s | 1.0 W/cm² | same |
| Class 1 accessible emission (MPE x 7 mm pupil) | 1.92 mW | derived |
| Focused spot (1/e² diameter), Rayleigh range | 76 µm, 3.9 mm | Gaussian, M² 1.1 |
| Peak irradiance at focus | 1.8e+07 W/cm² | same |
| NHZ, collimated 5 mm beam (head off or between collimator and head) | 15.0 km | divergence 0.30 mrad full at 1/e², 0.21 mrad at 1/e (Z136.1's definition) |
| NHZ, direct beam through the f-theta, from the focus | 229 m | 19.7 mrad full angle at 1/e², 13.9 mrad at 1/e |
| NHZ, specular off a bare Al plate (R 0.9) | 218 m | from the focus, same angles |
| NHZ, bare fiber end (collimator off) | 32 m | 140 mrad full angle at 1/e² (PR 266's figure), 99 mrad at 1/e |
| NHZ, diffuse off powder (rho 0.1) | 0.50 m | Lambertian, normal viewing |
| NHZ, diffuse off powder (rho 0.5) | 1.13 m | Lambertian, normal viewing |
| NHZ, diffuse off any surface (rho 1, the upper bound) | 1.60 m | Lambertian, normal viewing |
| Eyewear OD, direct 400 W | >= 5.3 | OD = log10(H0/MPE), 7 mm pupil |
| Eyewear OD, specular 0.9 x 400 W | >= 5.3 | OD = log10(H0/MPE), 7 mm pupil |
| Eyewear OD, 40 W (ftctl's 10 % floor; no step runs it with the box open) | >= 4.3 | OD = log10(H0/MPE), 7 mm pupil |
| Eyewear OD, 4 W (1 %) | >= 3.3 | OD = log10(H0/MPE), 7 mm pupil |
| Window or viewing-panel OD for Class 1 behind it, full 400 W | >= 5.3 | derived |
| Stop time of the safety path (a door switch or the E-stop to no beam): up to 515 ms | 206 J on a stationary spot | makers' upper bounds: safety relay 15 ms (Omron G9SE-201) + laser 500 ms (IPG's interface guide); P x t |
| The same with one of the laser's two discharge channels failed: up to 1015 ms | 406 J | relay 15 ms + laser 1000 ms (the same guide) |
| Stop time measured on this laser | ___ ms (not measured yet) | timed at the first power step in the closed box, before any open-beam work; set `T_STOP_MEASURED_MS` in `lso_numbers.py` |
| Scan controller's gate, 20 µs: not a safety function | 8 mJ | driven by firmware, so no stop-time claim rests on it |
