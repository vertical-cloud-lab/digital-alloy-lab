| Job | Runs | Core-hours, all | Core-hours, priority 1 only |
|---|---|---|---|
| `stream_mppic` | 7 | 833 | 333 |
| `o2_species` | 9 | 648 | 432 |
| `meltpool_lbf` | 4 | 1540 | 770 |
| `wall_ccx` | 3 | 360 | 120 |
| **Total** | 23 | **3381** | **1655** |

| id | job | variant | cells | core-h | tasks | wall h | priority |
|---|---|---|---|---|---|---|---|
| S01 | stream_mppic | 4jet carrier=3 shield=10 mesh=medium | 1,200,000 | 100 | 16 | 8 | 1 |
| S02 | stream_mppic | 4jet carrier=4.5 shield=10 mesh=medium | 1,200,000 | 100 | 16 | 8 | 1 |
| S03 | stream_mppic | 4jet carrier=6 shield=10 mesh=medium | 1,200,000 | 100 | 16 | 8 | 1 |
| S04 | stream_mppic | 4jet carrier=4.5 shield=15 mesh=medium | 1,200,000 | 100 | 16 | 8 | 2 |
| S05 | stream_mppic | annular carrier=4.5 shield=10 mesh=medium | 1,200,000 | 100 | 16 | 8 | 2 |
| S06 | stream_mppic | 4jet carrier=4.5 shield=10 mesh=coarse | 600,000 | 33 | 8 | 6 | 1 |
| S07 | stream_mppic | 4jet carrier=4.5 shield=10 mesh=fine | 2,400,000 | 300 | 32 | 12 | 2 |
| O01 | o2_species | 4jet open air standoff=10 carrier=3 shield=15 | 900,000 | 72 | 16 | 6 | 1 |
| O02 | o2_species | 4jet open air standoff=14 carrier=3 shield=15 | 900,000 | 72 | 16 | 6 | 1 |
| O03 | o2_species | 4jet open air standoff=14 carrier=6 shield=5 | 900,000 | 72 | 16 | 6 | 1 |
| O04 | o2_species | 4jet open air standoff=14 carrier=4.5 shield=10 | 900,000 | 72 | 16 | 6 | 1 |
| O05 | o2_species | 4jet open air standoff=18 carrier=4.5 shield=10 | 900,000 | 72 | 16 | 6 | 2 |
| O06 | o2_species | 4jet chamber 500 ppm standoff=14 carrier=4.5 shield=10 | 900,000 | 72 | 16 | 6 | 1 |
| O07 | o2_species | 4jet chamber 100 ppm standoff=14 carrier=4.5 shield=10 | 900,000 | 72 | 16 | 6 | 2 |
| O08 | o2_species | Keller Coax40S open air standoff=7 carrier=8 shield=7.5 | 900,000 | 72 | 16 | 6 | 1 |
| O09 | o2_species | 4jet open air + shroud standoff=14 carrier=4.5 shield=10 | 900,000 | 72 | 16 | 6 | 2 |
| M01 | meltpool_lbf | Cu blue 450 nm P=1000 v=10 spot=1.5 | 770,000 | 385 | 32 | 16 | 1 |
| M02 | meltpool_lbf | Cu IR 1080 nm P=2000 v=10 spot=1.5 | 770,000 | 385 | 32 | 16 | 2 |
| M03 | meltpool_lbf | NAB IR 1080 nm P=1000 v=10 spot=1.5 | 770,000 | 385 | 32 | 16 | 1 |
| M04 | meltpool_lbf | CuNi70 IR 1080 nm P=1000 v=10 spot=1.5 | 770,000 | 385 | 32 | 16 | 2 |
| W01 | wall_ccx | NAB preheat=25 clamp=free dwell=5 | 96,000 | 120 | 8 | 20 | 1 |
| W02 | wall_ccx | CuNi70 preheat=25 clamp=free dwell=5 | 96,000 | 120 | 8 | 20 | 2 |
| W03 | wall_ccx | Cu preheat=400 clamp=clamped dwell=5 | 96,000 | 120 | 8 | 20 | 2 |
