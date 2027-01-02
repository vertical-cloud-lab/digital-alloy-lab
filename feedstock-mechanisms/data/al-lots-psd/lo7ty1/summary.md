# Particle size and shape summary (sem_psd.py 1.0)

- Fields: lo7ty1_sem-1
- Area analysed: 5.08 mm² (union of fields, overlaps counted once)
- Regions segmented: 868; counted: **533**; excluded: 86 touching the frame, 0 in a patch owned by another field, 249 below 10 px

## Size (equivalent circle diameter, µm)

| Weighting | D10 | D50 | D90 | Span |
|---|---|---|---|---|
| number | 10.4 (10.0–10.9; fields n/a) | 24.0 (20.6–28.4; fields n/a) | 139.7 (126.1–150.8; fields n/a) | 5.39 |
| volume | 101.4 (91.0–108.7; fields n/a) | 159.5 (148.4–174.8; fields n/a) | 220.7 (192.6–250.7; fields n/a) | 0.75 |

95 % intervals: particle bootstrap, then field (cluster) bootstrap.

## Shares

| Range | By number | By volume |
|---|---|---|
| 50–200 µm | 33.7 % (29.7–37.5) | 79.9 % (67.0–92.2) |
| < 20 µm | 45.0 % (40.9–49.1) | 0.2 % (0.1–0.2) |
| > 200 µm | 1.3 % (0.4–2.5) | 19.0 % (6.6–32.1) |

## Shape (ISO 9276-6), 305 particles ≥ 20 px

| Descriptor | Median | IQR | P10 | P90 |
|---|---|---|---|---|
| circularity | 0.885 | 0.638–0.973 | 0.486 | 0.993 |
| form_factor | 0.784 | 0.408–0.946 | 0.236 | 0.985 |
| aspect_ratio | 0.752 | 0.480–0.900 | 0.311 | 0.960 |
| ellipse_ratio | 0.776 | 0.420–0.951 | 0.244 | 0.980 |
| solidity | 0.936 | 0.760–0.977 | 0.504 | 0.988 |
| convexity | 0.967 | 0.917–0.991 | 0.824 | 0.999 |
| aspect_ratio_norm | 0.764 | 0.494–0.911 | 0.322 | 0.971 |
| solidity_norm | 0.944 | 0.779–0.989 | 0.516 | 0.998 |

Particles of at least 3,000 px only (n = 173): form factor median 0.895 (IQR 0.784–0.973), circularity 0.946, aspect ratio 0.857, solidity 0.967.

circularity = 2√(πA)/P (ISO 9276-6 square-root form); form_factor = 4πA/P² (often also called circularity); P = Crofton perimeter; aspect_ratio = Feret min / Feret max; ellipse_ratio = minor / major axis of the moment ellipse; solidity = A / convex-hull area; convexity = convex-hull perimeter / P; *_norm = divided by the value for an ideal digitised disc of the same size (pixelation_bias.csv).

Flags among counted particles: {'none': 332, 'agglomerate_or_elongated': 142, 'irregular': 53, 'oversize': 2, 'irregular+oversize': 2, 'agglomerate_or_elongated+oversize': 2}

