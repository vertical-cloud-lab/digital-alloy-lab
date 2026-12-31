# The catalog cup on byu-vcl's refined atomizer, by hand

Written by `robot/catalog/refined_check.py`. The cup is `cad_k.py`'s, unchanged, hung from the cone's sealing face at the measured 246 mm above the concrete; the machine is byu-vcl's refined model (`e80a925`) with this PR's hose loop and Audrey's stay-out zone, as `robot/scene3d.py` draws it. Distances between surface samples about 1 mm apart: read them to about ±1 mm.

## Under the cup

| | at 246 (measured) | at 240 (Gage, `fit.md`) |
|---|---:|---:|
| end cap's bottom above the concrete | 23.0 | 17.0 |
| lower clamp's band (the lowest point) | 18.1 | 12.1 |

## Closest machine part to each cup part (seated)

| Cup part | Closest | Gap | Where (x, y, z) |
|---|---|---:|---|
| P109688 adapter (KF-50 to 3 in TC) | cone_flange | 4.0 | (-26, -22, 242) |
| upper gasket (PTFE) | hoses | 28.1 | (45, -0, 133) |
| upper clamp (3 in) | hoses | 13.3 | (60, -0, 124) |
| spool 3 x 4 in | hoses | 27.9 | (46, 0, 132) |
| lower gasket (PTFE) | hoses | 44.1 | (45, 0, 31) |
| lower clamp (3 in) | hoses | 27.4 | (60, -0, 39) |
| end cap 4322K224 | hoses | 44.5 | (46, 0, 29) |

| Pair | Gap |
|---|---:|
| adapter to the couplings | 28.5 |
| upper clamp to the couplings | 24.3 |
| upper clamp to the hoses | 13.3 |
| lower clamp to the hoses | 27.4 |
| spool to the hoses | 27.9 |
| adapter to the side port | 16.4 |
| adapter to the cone's flange (the KF ring and clamp between) | 4.0 |
| upper clamp to the base frame | 145.1 |

The cone's handles hang to 89 mm above the face (Audrey, Dec 29), so nothing of the cup comes near them. The closest points on both 3 in clamps are their hinge blocks, at x 60 toward the hoses (the wing nut and the toggle's lever point left, 180°): the hinge is modeled, not measured, so check the real clamps' hinges against the 66 mm line when they arrive.

## The stay-out zone (right of 65.97, the couplings down to the floor)

| Cup part | Farthest right, x | Margin to 65.97 |
|---|---:|---:|
| P109688 adapter (KF-50 to 3 in TC) | 45.5 | 20.5 |
| upper gasket (PTFE) | 45.2 | 20.8 |
| upper clamp (3 in) | 60.0 | 6.0 |
| spool 3 x 4 in | 45.5 | 20.5 |
| lower gasket (PTFE) | 45.2 | 20.8 |
| lower clamp (3 in) | 60.0 | 6.0 |
| end cap 4322K224 | 45.5 | 20.5 |

## Taking the pot off by hand

The upper clamp off, the pot dropped 3 mm (the gasket's bead out of the adapter's groove, as `cad_k.py` does it), then slid out 300 mm; the closest gap over the slide, to each part:

| Slide | cabinet | rails | feet | couplings | cone_flange | side_port | cone | hoses | adapter | floor |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| front (-y) | 102.8 | 155.5 | 147.6 | 42.2 | 114.9 | 127.3 | 114.9 | 27.9 | 3.0 | 15.1 |
| left (-x) | 102.7 | 104.4 | 94.3 | 42.2 | 114.9 | 127.3 | 114.9 | 27.9 | 3.0 | 15.1 |

