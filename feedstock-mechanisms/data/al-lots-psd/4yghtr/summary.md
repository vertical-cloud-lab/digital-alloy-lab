# Particle size and shape summary (sem_psd.py 1.0)

- Fields: 4yghtr_sem-1, 4yghtr_sem-2
- Area analysed: 8.11 mm² (union of fields, overlaps counted once)
- Regions segmented: 1,295; counted: **1,101**; excluded: 159 touching the frame, 0 in a patch owned by another field, 35 below 10 px

## Size (equivalent circle diameter, µm)

| Weighting | D10 | D50 | D90 | Span |
|---|---|---|---|---|
| number | 27.3 (25.9–28.7; fields n/a) | 60.4 (58.1–62.5; fields n/a) | 101.9 (97.8–105.3; fields n/a) | 1.24 |
| volume | 61.0 (59.3–62.8; fields n/a) | 97.4 (94.8–102.4; fields n/a) | 150.2 (132.7–163.9; fields n/a) | 0.92 |

95 % intervals: particle bootstrap, then field (cluster) bootstrap.

## Shares

| Range | By number | By volume |
|---|---|---|
| 50–200 µm | 64.0 % (61.1–66.6) | 95.9 % (95.2–96.6) |
| < 20 µm | 4.4 % (3.3–5.6) | 0.0 % (0.0–0.1) |
| > 200 µm | 0.0 % (0.0–0.0) | 0.0 % (0.0–0.0) |

## Shape (ISO 9276-6), 1,055 particles ≥ 20 px

| Descriptor | Median | IQR | P10 | P90 |
|---|---|---|---|---|
| circularity | 0.989 | 0.966–0.997 | 0.909 | 1.000 |
| form_factor | 0.978 | 0.932–0.995 | 0.826 | 1.000 |
| aspect_ratio | 0.933 | 0.850–0.955 | 0.756 | 0.966 |
| ellipse_ratio | 0.964 | 0.898–0.979 | 0.761 | 0.987 |
| solidity | 0.977 | 0.966–0.983 | 0.942 | 0.986 |
| convexity | 0.997 | 0.990–1.000 | 0.969 | 1.000 |
| aspect_ratio_norm | 0.955 | 0.870–0.976 | 0.772 | 0.987 |
| solidity_norm | 0.995 | 0.983–0.999 | 0.957 | 1.001 |

Particles of at least 3,000 px only (n = 552): form factor median 0.973 (IQR 0.908–0.991), circularity 0.986, aspect ratio 0.935, solidity 0.981.

circularity = 2√(πA)/P (ISO 9276-6 square-root form); form_factor = 4πA/P² (often also called circularity); P = Crofton perimeter; aspect_ratio = Feret min / Feret max; ellipse_ratio = minor / major axis of the moment ellipse; solidity = A / convex-hull area; convexity = convex-hull perimeter / P; *_norm = divided by the value for an ideal digitised disc of the same size (pixelation_bias.csv).

Flags among counted particles: {'none': 881, 'irregular': 134, 'agglomerate_or_elongated': 86}

