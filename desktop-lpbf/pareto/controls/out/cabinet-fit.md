# DIN-rail supplies: ventilation clearance in FT-1's cabinet (written by cabinet_fit.py)

Rule: Mean Well SDR installation manual: 5 mm left and right, 40 mm above, 20 mm below (`SDR DIN rail.pdf`, read 2026-12-12). Geometry: `fast-track/cad/ft_electrical.py` `cabinet()` and `cad/vendor/electronics/catalog.py`; a 2-D check, not a CAD run.

| Case | Above (mm) | Below (mm) | Meets the manual |
|---|---:|---:|---|
| as drawn: SDR-240-24 on rail A, ducts full width | 5.3 | 2.0 | **no** |
| as drawn: HDR-150-15 / HDR-60-5 on rail A (their manual not read here) | 23.5 | 19.0 | n/a |
| right-sized: SDR-480-24 on rail B's free end, ducts full width | -0.2 | -0.0 | **no** |
| ducts stopped short: SDR on rail A (above: the panel's top edge; below: rail B's tallest device, the G9SE-201) | 42.3 | 37.0 | yes |
| ducts stopped short: SDR-480-24 on rail B under rail A's HDR-150-15 (below: rail C's tallest device, the SSR heat sink) | 52.8 | 44.5 | yes |
| ducts stopped short: SDR-480-24 on rail B under rail A's Q1-Q4 breakers (below: rail C's tallest device, the SSR heat sink) | 45.6 | 44.5 | yes |
| ducts stopped short: SDR-480-24 on rail B under rail A's SDR-240-24 or SDR-120-24 (below: rail C's tallest device, the SSR heat sink) | 35.8 | 44.5 | **no** |

Rail B has 154 mm free at its right end; an SDR-480-24 and an SDR-120-48 with 5 mm gaps need 140 mm. The SDR-480-24's front stands 141 mm off the panel, inside the 187 mm to the door. Negative clearances mean the housing overlaps the duct's cover: the SDR-480-24 (125.2 mm tall) doesn't fit between rail B's ducts as drawn.
