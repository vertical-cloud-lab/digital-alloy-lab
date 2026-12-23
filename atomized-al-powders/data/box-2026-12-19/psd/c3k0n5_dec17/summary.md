# Particle size and shape summary (sem_psd.py 1.0)

- Fields: c3k0n5_dec17_1
- Area analysed: 4.47 mm² (union of fields, overlaps counted once)
- Regions segmented: 810; counted: **544**; excluded: 51 touching the frame, 0 in a patch owned by another field, 215 below 10 px

## Size (equivalent circle diameter, µm)

| Weighting | D10 | D50 | D90 | Span |
|---|---|---|---|---|
| number | 10.3 (9.9–11.0; fields n/a) | 23.7 (21.6–26.1; fields n/a) | 95.4 (88.1–101.0; fields n/a) | 3.59 |
| volume | 72.5 (68.8–78.5; fields n/a) | 119.6 (99.8–154.7; fields n/a) | 257.0 (148.6–272.6; fields n/a) | 1.54 |

95 % intervals: particle bootstrap, then field (cluster) bootstrap.

## Shares

| Range | By number | By volume |
|---|---|---|
| 50–200 µm | 30.2 % (26.6–34.4) | 76.4 % (55.7–96.8) |
| < 20 µm | 41.8 % (37.6–46.0) | 0.3 % (0.2–0.5) |
| > 200 µm | 0.5 % (0.0–1.1) | 20.7 % (0.0–41.9) |

## Shape (ISO 9276-6), 352 particles ≥ 20 px

| Descriptor | Median | IQR | P10 | P90 |
|---|---|---|---|---|
| circularity | 0.698 | 0.502–0.984 | 0.417 | 0.998 |
| form_factor | 0.487 | 0.252–0.967 | 0.174 | 0.996 |
| aspect_ratio | 0.628 | 0.363–0.930 | 0.278 | 0.963 |
| ellipse_ratio | 0.567 | 0.313–0.953 | 0.229 | 0.982 |
| solidity | 0.819 | 0.482–0.982 | 0.329 | 0.988 |
| convexity | 0.971 | 0.907–0.994 | 0.822 | 1.000 |
| aspect_ratio_norm | 0.644 | 0.377–0.942 | 0.292 | 0.973 |
| solidity_norm | 0.835 | 0.495–0.993 | 0.336 | 0.999 |

Particles of at least 3,000 px only (n = 157): form factor median 0.971 (IQR 0.905–0.993), circularity 0.985, aspect ratio 0.934, solidity 0.984.

circularity = 2√(πA)/P (ISO 9276-6 square-root form); form_factor = 4πA/P² (often also called circularity); P = Crofton perimeter; aspect_ratio = Feret min / Feret max; ellipse_ratio = minor / major axis of the moment ellipse; solidity = A / convex-hull area; convexity = convex-hull perimeter / P; *_norm = divided by the value for an ideal digitised disc of the same size (pixelation_bias.csv).

Flags among counted particles: {'none': 304, 'agglomerate_or_elongated': 214, 'irregular': 24, 'oversize': 2}

