# Particle size and shape summary (sem_psd.py 1.0)

- Fields: 4yghtr_dec17_1
- Area analysed: 6.09 mm² (union of fields, overlaps counted once)
- Regions segmented: 805; counted: **581**; excluded: 66 touching the frame, 0 in a patch owned by another field, 158 below 10 px

## Size (equivalent circle diameter, µm)

| Weighting | D10 | D50 | D90 | Span |
|---|---|---|---|---|
| number | 13.1 (12.2–13.8; fields n/a) | 65.1 (61.3–68.4; fields n/a) | 111.8 (107.4–117.6; fields n/a) | 1.52 |
| volume | 73.0 (69.2–77.6; fields n/a) | 114.0 (106.3–132.0; fields n/a) | 233.9 (153.3–290.5; fields n/a) | 1.41 |

95 % intervals: particle bootstrap, then field (cluster) bootstrap.

## Shares

| Range | By number | By volume |
|---|---|---|
| 50–200 µm | 61.8 % (58.0–65.6) | 83.9 % (68.0–98.5) |
| < 20 µm | 22.8 % (19.3–26.4) | 0.1 % (0.1–0.1) |
| > 200 µm | 0.6 % (0.0–1.4) | 14.9 % (0.0–31.0) |

## Shape (ISO 9276-6), 444 particles ≥ 20 px

| Descriptor | Median | IQR | P10 | P90 |
|---|---|---|---|---|
| circularity | 0.977 | 0.925–0.996 | 0.616 | 1.000 |
| form_factor | 0.955 | 0.856–0.992 | 0.380 | 1.000 |
| aspect_ratio | 0.907 | 0.753–0.953 | 0.543 | 0.965 |
| ellipse_ratio | 0.944 | 0.757–0.973 | 0.504 | 0.984 |
| solidity | 0.977 | 0.953–0.985 | 0.682 | 0.988 |
| convexity | 0.994 | 0.981–1.000 | 0.922 | 1.000 |
| aspect_ratio_norm | 0.919 | 0.764–0.969 | 0.557 | 0.982 |
| solidity_norm | 0.991 | 0.965–0.999 | 0.700 | 1.000 |

Particles of at least 3,000 px only (n = 315): form factor median 0.971 (IQR 0.904–0.994), circularity 0.985, aspect ratio 0.924, solidity 0.982.

circularity = 2√(πA)/P (ISO 9276-6 square-root form); form_factor = 4πA/P² (often also called circularity); P = Crofton perimeter; aspect_ratio = Feret min / Feret max; ellipse_ratio = minor / major axis of the moment ellipse; solidity = A / convex-hull area; convexity = convex-hull perimeter / P; *_norm = divided by the value for an ideal digitised disc of the same size (pixelation_bias.csv).

Flags among counted particles: {'none': 422, 'agglomerate_or_elongated': 103, 'irregular': 53, 'irregular+oversize': 1, 'oversize': 1, 'agglomerate_or_elongated+oversize': 1}

