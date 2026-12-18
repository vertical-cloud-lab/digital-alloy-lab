# What each machine makes, state by state (`route.py`, recommended mix)

States in build order; 'needed by' is `../fab/out/plan.md`'s date for the state's pieces (two people, expected hours). Hours after each piece are its machine hours here (set-ups and cutting) as `route.py` moves the fab model's expected hours; vendor pieces show the bench hours left after the vendor. Order the vendor pieces on day 0: they are cut while the machines make the rest.

## S1 (needed by working day 4)

| Machine or source | Pieces | Hours |
|---|---|---:|
| DM-1 | MK-09c (1.5), MK-09g (2.3), MK-22b (2.6) | 6.4 |
| H2D | MK-18a (5.2) | 5.2 |
| OSH Cut (flat), then the bench | MK-01 (1.3), MK-09a (0.8), MK-09d (0.8), MK-09f (0.8) | 3.6 |
| SendCutSend (flat), then the bench | MK-09e (0.9), MK-18b (0.8), MK-22a (0.8) | 2.5 |

## S2 (needed by day 5.5)

| Machine or source | Pieces | Hours |
|---|---|---:|
| ST-25Y | MK-02a (1.8), MK-02b (1.8), MK-10a (1.2) | 4.8 |
| VF-4 | MK-10a (2.1), MK-10c (2.8) | 4.9 |
| DM-1 | MK-31 (1.7) | 1.7 |
| OSH Cut (flat), then the bench | MK-02c (0.8), MK-02e (0.8) | 1.5 |
| SendCutSend (flat), then the bench | MK-02d (0.9) | 0.9 |

## FT-0 (needed by day 10)

| Machine or source | Pieces | Hours |
|---|---|---:|
| ST-25Y | MK-03s (1.5), MK-04 (3.4), MK-05 (2.2), MK-06a (3.0), MK-07 (2.3), MK-19b (1.0), MK-21a (1.1) | 14.5 |
| VF-4 | MK-19b (1.3), MK-21a (1.3) | 2.7 |
| DM-1 | MK-03 (2.6) | 2.6 |
| H2D | MK-17b (0.9), MK-20a (0.1), MK-20c (1.5) | 2.5 |
| SendCutSend (flat), then the bench | MK-11a (1.8), MK-11b (1.8), MK-16 (1.5) | 5.0 |
| anodize (outside) | MK-19b, MK-21a | 0.0 |
| bought | MK-17 | 0.0 |

## FT-1 (needed by day 12)

| Machine or source | Pieces | Hours |
|---|---|---:|
| DM-1 | MK-15c (3.5) | 3.5 |
| OSH Cut (flat), then the bench | MK-08e (1.1), MK-15a (0.8) | 1.8 |
| OSH Cut, then the bench | MK-12 (0.8) | 0.8 |
| SendCutSend (flat), then the bench | MK-08c (1.4), MK-08d (1.1), MK-15b (1.1) | 3.5 |
| SendCutSend, then the bench | MK-08a (1.1), MK-08b (1.1), MK-15d (0.8) | 2.9 |

## FT-1T3 (needed by after FT-1's first coupons)

| Machine or source | Pieces | Hours |
|---|---|---:|
| ST-25Y | MK-06c (3.2), MK-06d (1.9), MK-24s (1.5), MK-29a (2.0), MK-29b (2.1), MK-29c (3.3) | 14.1 |
| DM-1 | MK-24 (3.1), MK-25 (2.6), MK-26 (1.7), MK-27a (3.3), MK-27c (3.9) | 14.7 |
| Pro 404 router | MK-27b (0.6), MK-27d (0.6) | 1.2 |
| OSH Cut (flat), then the bench | MK-28e (1.1), MK-29d (1.0) | 2.0 |
| PF wire EDM (outside) | MK-24 | 0.0 |
| SendCutSend (flat), then the bench | MK-28c (1.4), MK-28d (1.1), MK-30 (1.5) | 3.9 |
| SendCutSend, then the bench | MK-28a (1.3), MK-28b (0.8) | 2.2 |
| bench | MK-27e (0.8) | 0.8 |
| bought | MK-27f | 0.0 |

## FT-1V (needed by day 17)

| Machine or source | Pieces | Hours |
|---|---|---:|
| ST-25Y | MK-02g (1.9), MK-02h (1.7), MK-02f (3.0), MK-06b (3.0), MK-10b (1.1) | 10.6 |
| VF-4 | MK-01c (2.7), MK-10b (1.9), MK-10d (2.7), MK-13 (3.6), MK-14 (2.6), MK-21c (2.3) | 15.9 |
| DM-1 | MK-02i (0.8), MK-02j (0.8), MK-08f (2.3) | 3.9 |
| SendCutSend, then the bench | MK-12b (0.8) | 0.8 |
