# Laser hazard numbers for the copper DED candidates (screening)

Written by `custom-ded/safety/laser_hazard.py`. Every number is a screening estimate; the LSO's evaluation decides. Inputs and sources are in the script's header.

## 1. MPE (point source)

| Wavelength | Eye 0.25 s | Eye 10 s | Eye 30 000 s | Skin 0.25 s | Skin 10 s | Skin 30 000 s | Class 1 limit (t > 100 s) |
|---|---|---|---|---|---|---|---|
| 1070 nm | 12.73 mW/cm² (therm) | 5.06 mW/cm² (therm) | 5.00 mW/cm² (therm) | 15.56 W/cm² | 0.98 W/cm² | 1.00 W/cm² | 1.924 mW |
| 515 nm | 2.55 mW/cm² (therm) | 1.01 mW/cm² (therm) | 1.00 mW/cm² (therm) | 3.11 W/cm² | 0.20 W/cm² | 0.20 W/cm² | 0.385 mW |
| 450 nm | 2.55 mW/cm² (therm) | 1.00 mW/cm² (photo) | 0.10 mW/cm² (photo) | 3.11 W/cm² | 0.20 W/cm² | 0.20 W/cm² | 0.038 mW |

Z136.1 uses 0.25 s for unintended viewing of visible beams (the aversion response), 10 s for IR, and 30 000 s for a full day of intended viewing (the basis for a window in a Class 1 enclosure). At 450 nm the photochemical (blue-light) limit governs from 10 s on, so the long-exposure MPE is 50 times lower than at 1070 nm. Polished copper reflects 0.973 at 1070 nm, 0.588 at 515 nm, 0.538 at 450 nm (Johnson and Christy).

## 2. NHZ, eyewear OD and window OD by source and power

NHZ headline basis: 10 s for 1070 nm, 0.25 s for 450/515 nm (10 s in brackets). Ranges are over the head's beam cone (narrow-wide) for the direct and flat-specular cases, and over the convex-pool cases (5 % in 45°, 10 % in 20°, 15 % in 10°).

| Source | P | NHZ direct beam past focus | NHZ flat Cu mirror | NHZ convex pool | NHZ diffuse | Eyewear OD, beam in pupil | OD, stray at 1 m | Window OD (Class 1), pool at 0.3 m: diffuse / convex / flat mirror | Fire reach of beam (10 / 2 W/cm²) | Skin NHZ, direct beam (10 s) |
|---|---|---|---|---|---|---|---|---|---|---|
| IR fiber laser 1070 nm | 0.5 kW | 50-84 m | 49-82 m | 0.5-3.9 m | 1.5 m | 5.4 | 1.2 | 1.4 / 2.2 / 4.9 | 1.9 / 4.2 m | 3.6-6.0 m |
| IR fiber laser 1070 nm | 1 kW | 71-118 m | 70-117 m | 0.7-5.6 m | 2.1 m | 5.7 | 1.5 | 1.7 / 2.5 / 5.2 | 2.7 / 5.9 m | 5.1-8.5 m |
| IR fiber laser 1070 nm | 2 kW | 100-167 m | 99-165 m | 1.0-7.9 m | 3.0 m | 6.0 | 1.8 | 2.0 / 2.8 / 5.5 | 3.8 / 8.4 m | 7.2-12.0 m |
| Blue diode laser 450 nm | 0.2 kW | 30-56 m [48-89] | 22-41 m | 0.5-3.5 m [0.7-5.6] | 1.0 m [1.6] | 5.3 [5.7] | 1.1 [1.5] | 2.5 / 3.5 / 5.7 | 0.9 / 2.0 m | 3.4-6.4 m |
| Blue diode laser 450 nm | 0.5 kW | 47-88 m [75-141] | 35-65 m | 0.7-5.6 m [1.2-8.9] | 1.6 m [2.5] | 5.7 [6.1] | 1.5 [1.9] | 2.8 / 3.9 / 6.1 | 1.4 / 3.2 m | 5.4-10.1 m |
| Blue diode laser 450 nm | 1 kW | 67-125 m [106-199] | 49-92 m | 1.0-7.9 m [1.6-12.5] | 2.2 m [3.6] | 6.0 [6.4] | 1.8 [2.2] | 3.2 / 4.2 / 6.4 | 2.0 / 4.5 m | 7.6-14.3 m |
| Green disk/fiber laser 515 nm | 1 kW | 100-167 m [159-264] | 77-128 m | 1.0-7.9 m [1.6-12.5] | 2.5 m [4.0] | 6.0 [6.4] | 1.8 [2.2] | 2.2 / 3.2 / 5.7 | 2.7 / 5.9 m | 11.4-19.0 m |

## 3. Back reflection into the head and fiber (screening)

Polished copper returns most of an IR beam: with the surface square to the beam, the mirror image of the focused cone re-enters the head and is imaged back onto the fiber. Tilt moves the return off the acceptance cone; defocus blurs and (with tilt) displaces it on the fiber face.

| Source | P | Surface | Tilt | Defocus | Into head (optics, nozzle, ferrule) | Onto fiber core |
|---|---|---|---|---|---|---|
| IR fiber laser 1070 nm | 1 kW | flat | 0° | 0 mm | 973 W | 973 W |
| IR fiber laser 1070 nm | 1 kW | flat | 0° | 3 mm | 973 W | 809 W |
| IR fiber laser 1070 nm | 1 kW | flat | 1° | 3 mm | 295 W | 225 W |
| IR fiber laser 1070 nm | 1 kW | flat | 3° | 3 mm | 0 W | 0 W |
| IR fiber laser 1070 nm | 1 kW | flat | 5° | 3 mm | 0 W | 0 W |
| IR fiber laser 1070 nm | 1 kW | pool | 0° | 0 mm | 4 W | 4 W |
| IR fiber laser 1070 nm | 1 kW | pool | 0° | 3 mm | 4 W | 3 W |
| IR fiber laser 1070 nm | 1 kW | pool | 1° | 3 mm | 4 W | 2 W |
| IR fiber laser 1070 nm | 1 kW | pool | 3° | 3 mm | 4 W | 1 W |
| IR fiber laser 1070 nm | 1 kW | pool | 5° | 3 mm | 2 W | 0 W |
| IR fiber laser 1070 nm | 1 kW | diffuse | 0° | 0 mm | 1 W | n/a |
| IR fiber laser 1070 nm | 1 kW | pool, wide head | 0° | 0 mm | 12 W | 9 W |
| | | | tilt that clears the head for a flat mirror: 1.7° (narrow) - 2.9° (wide) | | | |
| Blue diode laser 450 nm | 0.5 kW | flat | 0° | 0 mm | 269 W | 269 W |
| Blue diode laser 450 nm | 0.5 kW | flat | 0° | 3 mm | 269 W | 244 W |
| Blue diode laser 450 nm | 0.5 kW | flat | 1° | 3 mm | 125 W | 108 W |
| Blue diode laser 450 nm | 0.5 kW | flat | 3° | 3 mm | 0 W | 0 W |
| Blue diode laser 450 nm | 0.5 kW | flat | 5° | 3 mm | 0 W | 0 W |
| Blue diode laser 450 nm | 0.5 kW | pool | 0° | 0 mm | 4 W | 4 W |
| Blue diode laser 450 nm | 0.5 kW | pool | 0° | 3 mm | 4 W | 3 W |
| Blue diode laser 450 nm | 0.5 kW | pool | 1° | 3 mm | 4 W | 3 W |
| Blue diode laser 450 nm | 0.5 kW | pool | 3° | 3 mm | 4 W | 2 W |
| Blue diode laser 450 nm | 0.5 kW | pool | 5° | 3 mm | 2 W | 0 W |
| Blue diode laser 450 nm | 0.5 kW | diffuse | 0° | 0 mm | 0 W | n/a |
| Blue diode laser 450 nm | 0.5 kW | pool, wide head | 0° | 0 mm | 14 W | 11 W |
| | | | tilt that clears the head for a flat mirror: 2.3° (narrow) - 4.3° (wide) | | | |
| Green disk/fiber laser 515 nm | 1 kW | flat | 0° | 0 mm | 588 W | 588 W |
| Green disk/fiber laser 515 nm | 1 kW | flat | 0° | 3 mm | 588 W | 325 W |
| Green disk/fiber laser 515 nm | 1 kW | flat | 1° | 3 mm | 178 W | 91 W |
| Green disk/fiber laser 515 nm | 1 kW | flat | 3° | 3 mm | 0 W | 0 W |
| Green disk/fiber laser 515 nm | 1 kW | flat | 5° | 3 mm | 0 W | 0 W |
| Green disk/fiber laser 515 nm | 1 kW | pool | 0° | 0 mm | 4 W | 3 W |
| Green disk/fiber laser 515 nm | 1 kW | pool | 0° | 3 mm | 4 W | 1 W |
| Green disk/fiber laser 515 nm | 1 kW | pool | 1° | 3 mm | 4 W | 1 W |
| Green disk/fiber laser 515 nm | 1 kW | pool | 3° | 3 mm | 4 W | 0 W |
| Green disk/fiber laser 515 nm | 1 kW | pool | 5° | 3 mm | 2 W | 0 W |
| Green disk/fiber laser 515 nm | 1 kW | diffuse | 0° | 0 mm | 0 W | n/a |
| Green disk/fiber laser 515 nm | 1 kW | pool, wide head | 0° | 0 mm | 12 W | 5 W |
| | | | tilt that clears the head for a flat mirror: 1.7° (narrow) - 2.9° (wide) | | | |

Reading: a bare polished Cu substrate square to an IR beam can send nearly all of the power back to the fiber; a 3-5° tilt (or a rough, oxidized or grit-blasted start surface) removes the mirror return, and what is left is the convex pool's few percent. Fiber lasers need that kept below their rated back-reflection level; ask the vendor for core and cladding limits.

