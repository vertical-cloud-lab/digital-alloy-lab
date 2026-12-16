| Job | Runs | Core-hours, all | Core-hours, priority 1 only |
|---|---|---|---|
| `stream_dpm` | 9 | 1007 | 318 |
| `o2_species` | 9 | 621 | 423 |
| `meltpool_lbf` | 4 | 576 | 288 |
| `wall_ccx` | 4 | 190 | 30 |
| **Total** | 26 | **2394** | **1059** |

| id | job | variant | cells | core-h | tasks | wall h | priority |
|---|---|---|---|---|---|---|---|
| S01 | stream_dpm | 4jet carrier=3 shield=10 mesh=medium | 1,146,880 | 96 | 16 | 8 | 1 |
| S02 | stream_dpm | 4jet carrier=4.5 shield=10 mesh=medium | 1,146,880 | 96 | 16 | 8 | 1 |
| S03 | stream_dpm | 4jet carrier=6 shield=10 mesh=medium | 1,146,880 | 96 | 16 | 8 | 1 |
| S04 | stream_dpm | 4jet carrier=4.5 shield=15 mesh=medium | 1,146,880 | 96 | 16 | 8 | 2 |
| S05 | stream_dpm | annular carrier=4.5 shield=10 mesh=medium | 1,146,880 | 96 | 16 | 8 | 2 |
| S06 | stream_dpm | 4jet carrier=4.5 shield=10 mesh=coarse | 480,200 | 30 | 8 | 5 | 1 |
| S07 | stream_dpm | 4jet carrier=4.5 shield=10 mesh=fine | 2,440,692 | 305 | 32 | 13 | 2 |
| S08 | stream_dpm | 4jet carrier=4.5 standoff=12 mesh=medium | 1,146,880 | 96 | 16 | 8 | 2 |
| S09 | stream_dpm | 4jet carrier=4.5 standoff=16 mesh=medium | 1,146,880 | 96 | 16 | 8 | 2 |
| O01 | o2_species | 4jet open air standoff=10 carrier=3 shield=15 | 538,240 | 43 | 16 | 4 | 1 |
| O02 | o2_species | 4jet open air standoff=14 carrier=3 shield=15 | 753,536 | 60 | 16 | 5 | 1 |
| O03 | o2_species | 4jet open air standoff=14 carrier=6 shield=5 | 753,536 | 60 | 16 | 5 | 1 |
| O04 | o2_species | 4jet open air standoff=14 carrier=4.5 shield=10 | 753,536 | 60 | 16 | 5 | 1 |
| O05 | o2_species | 4jet open air standoff=18 carrier=4.5 shield=10 | 968,832 | 78 | 16 | 6 | 2 |
| O06 | o2_species | 4jet chamber 500 ppm standoff=14 carrier=4.5 shield=10 | 753,536 | 60 | 16 | 5 | 1 |
| O07 | o2_species | 4jet chamber 100 ppm standoff=14 carrier=4.5 shield=10 | 753,536 | 60 | 16 | 5 | 2 |
| O08 | o2_species | Keller Coax40S open air standoff=7 carrier=8 shield=7.5 | 1,747,480 | 140 | 16 | 12 | 1 |
| O09 | o2_species | 4jet open air + shroud standoff=14 carrier=4.5 shield=10 | 753,536 | 60 | 16 | 5 | 2 |
| M01 | meltpool_lbf | Cu blue 450 nm P=1000 v=10 spot=1.5 | 359,120 | 144 | 32 | 6 | 1 |
| M02 | meltpool_lbf | Cu IR 1080 nm P=2000 v=10 spot=1.5 | 359,120 | 144 | 32 | 6 | 2 |
| M03 | meltpool_lbf | NAB IR 1080 nm P=1000 v=10 spot=1.5 | 359,120 | 144 | 32 | 6 | 1 |
| M04 | meltpool_lbf | CuNi70 IR 1080 nm P=1000 v=10 spot=1.5 | 359,120 | 144 | 32 | 6 | 2 |
| W01 | wall_ccx | NAB preheat=25 clamp=free mesh=base | 20,772 | 30 | 8 | 5 | 1 |
| W02 | wall_ccx | CuNi70 preheat=25 clamp=free mesh=base | 20,772 | 30 | 8 | 5 | 2 |
| W03 | wall_ccx | Cu preheat=400 clamp=clamped mesh=base | 20,772 | 30 | 8 | 5 | 2 |
| W04 | wall_ccx | NAB preheat=25 clamp=free mesh=fine | 53,000 | 100 | 8 | 17 | 2 |
