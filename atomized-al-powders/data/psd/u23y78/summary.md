# Particle size and shape summary (sem_psd.py 1.0)

- Fields: u23y78_sem-annotated-1, u23y78_sem-annotated-2
- Area analysed: 10.08 mm² (union of fields, overlaps counted once)
- Regions segmented: 337; counted: **206**; excluded: 66 touching the frame, 0 in a patch owned by another field, 65 below 10 px

## Size (equivalent circle diameter, µm)

| Weighting | D10 | D50 | D90 | Span |
|---|---|---|---|---|
| number | 31.1 (28.8–33.4; fields n/a) | 120.0 (85.8–166.2; fields n/a) | 272.0 (254.0–298.3; fields n/a) | 2.01 |
| volume | 191.1 (172.3–204.2; fields n/a) | 268.1 (246.0–284.4; fields n/a) | 376.1 (305.8–390.8; fields n/a) | 0.69 |

95 % intervals: particle bootstrap, then field (cluster) bootstrap.

## Shares

| Range | By number | By volume |
|---|---|---|
| 50–200 µm | 35.7 % (28.9–42.4) | 12.5 % (8.1–18.1) |
| < 20 µm | 0.0 % (0.0–0.0) | 0.0 % (0.0–0.0) |
| > 200 µm | 33.9 % (27.3–40.9) | 87.3 % (81.7–91.7) |

## Shape (ISO 9276-6), 137 particles ≥ 20 px

| Descriptor | Median | IQR | P10 | P90 |
|---|---|---|---|---|
| circularity | 0.926 | 0.776–0.974 | 0.633 | 0.992 |
| form_factor | 0.857 | 0.602–0.949 | 0.401 | 0.984 |
| aspect_ratio | 0.803 | 0.653–0.911 | 0.485 | 0.951 |
| ellipse_ratio | 0.837 | 0.633–0.959 | 0.433 | 0.978 |
| solidity | 0.949 | 0.869–0.978 | 0.775 | 0.985 |
| convexity | 0.975 | 0.918–0.993 | 0.846 | 1.000 |
| aspect_ratio_norm | 0.828 | 0.667–0.925 | 0.497 | 0.968 |
| solidity_norm | 0.963 | 0.881–0.990 | 0.788 | 0.998 |

Particles of at least 3,000 px only (n = 87): form factor median 0.886 (IQR 0.752–0.964), circularity 0.941, aspect ratio 0.861, solidity 0.966.

circularity = 2√(πA)/P (ISO 9276-6 square-root form); form_factor = 4πA/P² (often also called circularity); P = Crofton perimeter; aspect_ratio = Feret min / Feret max; ellipse_ratio = minor / major axis of the moment ellipse; solidity = A / convex-hull area; convexity = convex-hull perimeter / P; *_norm = divided by the value for an ideal digitised disc of the same size (pixelation_bias.csv).

Flags among counted particles: {'none': 91, 'agglomerate_or_elongated': 39, 'oversize': 36, 'agglomerate_or_elongated+oversize': 15, 'irregular': 14, 'irregular+oversize': 11}

