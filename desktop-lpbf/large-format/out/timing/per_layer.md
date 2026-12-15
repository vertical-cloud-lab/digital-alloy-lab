# Time per layer (model)

Seconds per 80 um layer, averaged over the build, for IN718 at 100 mm/s spreading; in brackets, the seconds of it that are powder (spreading the lasing does not hide). From timing_model.py's builds.csv and walls_estimate.py's walls.json.

| IN718 part | layers | fixed array (lasers) | gantry, 8 heads: full bed | gantry: 0.5 / 1.5 mm lased walls | rotary bed, 8 | roaming heads, 4 |
|---|---|---|---|---|---|---|
| ring, 1 m | 3,750 | 47 s (15), 16 lasers | 68 s (4) | 79 / 88 s | 71 s (7) | 129 s (0) |
| ring, 2 m | 7,500 | 58 s (25), 36 lasers | 92 s (3) | 113 / 130 s | 98 s (10) | 177 s (0) |
| nozzle, 1 m | 12,500 | 25 s (15), 16 lasers | 24 s (7) | 31 / 37 s | 22 s (6) | 34 s (1) |
| nozzle, 2 m | 25,000 | 40 s (25), 36 lasers | 43 s (9) | 59 / 71 s | 44 s (11) | 68 s (1) |
| block, 1 m | 5,000 | 225 s (11), 8 lasers | 217 s (3) | - | - | 428 s (0) |
| block, 2 m | 10,000 | 302 s (17), 24 lasers | 859 s (3) | - | - | 1,711 s (0) |
