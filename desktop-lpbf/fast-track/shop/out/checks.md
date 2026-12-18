# Envelope and material checks (`route.py`)

198 steps on 80 pieces; **0 fail**. Envelopes and no-lists are machines.csv's. A mill step checks the piece's two largest sizes against X and Y travel and its smallest against Z less 200 mm for the holder and tool; a lathe step checks the swing (a square plate's diagonal) and length; a router, laser or printer step checks the bed or build volume. Steps off the list (saw, hand, vendors) aren't checked.

| Piece | Machine | Fits | Check |
|---|---|---|---|
| MK-01 | VF-4 | yes | 306 x 245 x 10 in 1270 x 508 x 635 |
| MK-01c | VF-4 | yes | 245 x 245 x 10 in 1270 x 508 x 635 |
| MK-02a | ST-25Y | yes | Ø120 x 8 in Ø298 x 572 |
| MK-02b | ST-25Y | yes | Ø120 x 9 in Ø298 x 572 |
| MK-02c | DM-1 | yes | 120 x 120 x 6 in 508 x 406 x 394 |
| MK-02d | DM-1 | yes | 120 x 120 x 6 in 508 x 406 x 394 |
| MK-02e | DM-1 | yes | 120 x 120 x 27 in 508 x 406 x 394 |
| MK-02g | ST-25Y | yes | Ø100 x 12 in Ø298 x 572 |
| MK-02h | ST-25Y | yes | Ø100 x 9 in Ø298 x 572 |
| MK-02i | DM-1 | yes | 70 x 70 x 6 in 508 x 406 x 394 |
| MK-02j | DM-1 | yes | 70 x 70 x 27 in 508 x 406 x 394 |
| MK-02f | ST-25Y | yes | Ø88 x 85 in Ø298 x 572 |
| MK-03 | DM-1 | yes | 80 x 80 x 40 in 508 x 406 x 394 |
| MK-03s | ST-25Y | yes | Ø8 x 13 in Ø298 x 572 |
| MK-04 | ST-25Y | yes | Ø40 x 24 in Ø298 x 572 |
| MK-05 | ST-25Y | yes | Ø40 x 6 in Ø298 x 572 |
| MK-06a | ST-25Y | yes | Ø13 x 85 in Ø298 x 572 |
| MK-06b | ST-25Y | yes | Ø13 x 98 in Ø298 x 572 |
| MK-06c | ST-25Y | yes | Ø13 x 85 in Ø298 x 572 |
| MK-06d | ST-25Y | yes | Ø13 x 85 in Ø298 x 572 |
| MK-07 | ST-25Y | yes | Ø60 x 12 in Ø298 x 572 |
| MK-08c | DM-1 | yes | 46 x 12 x 4 in 508 x 406 x 394 |
| MK-08d | DM-1 | yes | 68 x 16 x 8 in 508 x 406 x 394 |
| MK-08f | DM-1 | yes | 44 x 16 x 8 in 508 x 406 x 394 |
| MK-08e | DM-1 | yes | 67 x 40 x 40 in 508 x 406 x 394 |
| MK-09a | VF-4 | yes | 299 x 100 x 12 in 1270 x 508 x 635 |
| MK-09c | DM-1 | yes | 38 x 38 x 30 in 508 x 406 x 394 |
| MK-09d | VF-4 | yes | 359 x 95 x 12 in 1270 x 508 x 635 |
| MK-09e | DM-1 | yes | 100 x 55 x 8 in 508 x 406 x 394 |
| MK-09g | DM-1 | yes | 55 x 23 x 8 in 508 x 406 x 394 |
| MK-09f | VF-4 | yes | 299 x 120 x 10 in 1270 x 508 x 635 |
| MK-10a | ST-25Y | yes | Ø145 x 95 in Ø298 x 572 |
| MK-10a | VF-4 | yes | 109 x 95 x 95 in 1270 x 508 x 635 |
| MK-10b | ST-25Y | yes | Ø60 x 29 in Ø298 x 572 |
| MK-10b | VF-4 | yes | 60 x 60 x 29 in 1270 x 508 x 635 |
| MK-10c | VF-4 | yes | 136 x 136 x 43 in 1270 x 508 x 635 |
| MK-10d | VF-4 | yes | 136 x 136 x 43 in 1270 x 508 x 635 |
| MK-11a | DM-1 | yes | 61 x 25 x 12 in 508 x 406 x 394 |
| MK-11b | DM-1 | yes | 66 x 21 x 14 in 508 x 406 x 394 |
| MK-13 | VF-4 | yes | 302 x 302 x 15 in 1270 x 508 x 635 |
| MK-14 | VF-4 | yes | 302 x 302 x 15 in 1270 x 508 x 635 |
| MK-15a | VF-4 | yes | 297 x 180 x 10 in 1270 x 508 x 635 |
| MK-15b | DM-1 | yes | 64 x 64 x 20 in 508 x 406 x 394 |
| MK-15c | DM-1 | yes | 64 x 40 x 40 in 508 x 406 x 394 |
| MK-16 | DM-1 | yes | 50 x 22 x 10 in 508 x 406 x 394 |
| MK-17b | H2D | yes | 60 x 40 x 34 in 325 x 320 x 325 |
| MK-18a | H2D | yes | 60 x 60 x 51 in 325 x 320 x 325 |
| MK-18b | DM-1 | yes | 80 x 80 x 3 in 508 x 406 x 394 |
| MK-18b | Epilog | yes | 80 x 80 x 3 in 1016 x 711 x 337 |
| MK-19b | ST-25Y | yes | Ø50 x 25 in Ø298 x 572 |
| MK-19b | VF-4 | yes | 50 x 50 x 25 in 1270 x 508 x 635 |
| MK-21a | ST-25Y | yes | Ø66 x 30 in Ø298 x 572 |
| MK-21a | VF-4 | yes | 47 x 46 x 30 in 1270 x 508 x 635 |
| MK-20a | H2D | yes | 30 x 30 x 6 in 325 x 320 x 325 |
| MK-20c | H2D | yes | 38 x 38 x 6 in 325 x 320 x 325 |
| MK-21c | VF-4 | yes | 302 x 302 x 15 in 1270 x 508 x 635 |
| MK-22a | DM-1 | yes | 60 x 60 x 8 in 508 x 406 x 394 |
| MK-22b | DM-1 | yes | 84 x 84 x 36 in 508 x 406 x 394 |
| MK-24 | DM-1 | yes | 136 x 91 x 40 in 508 x 406 x 394 |
| MK-24s | ST-25Y | yes | Ø8 x 13 in Ø298 x 572 |
| MK-25 | DM-1 | yes | 112 x 51 x 24 in 508 x 406 x 394 |
| MK-26 | DM-1 | yes | 112 x 51 x 6 in 508 x 406 x 394 |
| MK-27a | DM-1 | yes | 135 x 36 x 12 in 508 x 406 x 394 |
| MK-27c | DM-1 | yes | 147 x 20 x 13 in 508 x 406 x 394 |
| MK-27b | Pro 404 | yes | 135 x 28 x 2 in 1524 x 1270 x 305 |
| MK-27d | Pro 404 | yes | 135 x 20 x 2 in 1524 x 1270 x 305 |
| MK-28c | DM-1 | yes | 57 x 40 x 4 in 508 x 406 x 394 |
| MK-28d | DM-1 | yes | 54 x 16 x 8 in 508 x 406 x 394 |
| MK-28e | DM-1 | yes | 127 x 40 x 40 in 508 x 406 x 394 |
| MK-29a | ST-25Y | yes | Ø78 x 44 in Ø298 x 572 |
| MK-29b | ST-25Y | yes | Ø25 x 6 in Ø298 x 572 |
| MK-29c | ST-25Y | yes | Ø25 x 24 in Ø298 x 572 |
| MK-29d | DM-1 | yes | 18 x 7 x 7 in 508 x 406 x 394 |
| MK-30 | DM-1 | yes | 61 x 22 x 10 in 508 x 406 x 394 |
| MK-31 | DM-1 | yes | 89 x 89 x 28 in 508 x 406 x 394 |
