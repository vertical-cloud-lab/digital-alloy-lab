# Particle size and shape summary (sem_psd.py 1.0)

- Fields: 09pol5_sem-1, 09pol5_sem-2
- Area analysed: 10.16 mm² (union of fields, overlaps counted once)
- Regions segmented: 1,427; counted: **1,002**; excluded: 131 touching the frame, 0 in a patch owned by another field, 294 below 10 px

## Size (equivalent circle diameter, µm)

| Weighting | D10 | D50 | D90 | Span |
|---|---|---|---|---|
| number | 11.8 (11.3–12.3; fields n/a) | 54.0 (42.3–59.9; fields n/a) | 119.0 (112.5–124.2; fields n/a) | 1.99 |
| volume | 80.4 (77.1–83.6; fields n/a) | 141.2 (124.4–161.7; fields n/a) | 285.0 (221.5–310.6; fields n/a) | 1.45 |

95 % intervals: particle bootstrap, then field (cluster) bootstrap.

## Shares

| Range | By number | By volume |
|---|---|---|
| 50–200 µm | 50.2 % (47.1–53.3) | 71.5 % (59.2–86.5) |
| < 20 µm | 31.3 % (28.5–34.4) | 0.1 % (0.1–0.2) |
| > 200 µm | 1.1 % (0.5–1.8) | 27.7 % (12.5–40.1) |

## Shape (ISO 9276-6), 721 particles ≥ 20 px

| Descriptor | Median | IQR | P10 | P90 |
|---|---|---|---|---|
| circularity | 0.924 | 0.690–0.972 | 0.508 | 0.989 |
| form_factor | 0.854 | 0.477–0.945 | 0.258 | 0.977 |
| aspect_ratio | 0.822 | 0.572–0.918 | 0.336 | 0.949 |
| ellipse_ratio | 0.875 | 0.502–0.959 | 0.283 | 0.980 |
| solidity | 0.952 | 0.820–0.976 | 0.518 | 0.984 |
| convexity | 0.976 | 0.932–0.989 | 0.867 | 0.997 |
| aspect_ratio_norm | 0.835 | 0.584–0.929 | 0.347 | 0.963 |
| solidity_norm | 0.963 | 0.843–0.988 | 0.531 | 0.996 |

Particles of at least 3,000 px only (n = 478): form factor median 0.918 (IQR 0.813–0.958), circularity 0.958, aspect ratio 0.888, solidity 0.969.

circularity = 2√(πA)/P (ISO 9276-6 square-root form); form_factor = 4πA/P² (often also called circularity); P = Crofton perimeter; aspect_ratio = Feret min / Feret max; ellipse_ratio = minor / major axis of the moment ellipse; solidity = A / convex-hull area; convexity = convex-hull perimeter / P; *_norm = divided by the value for an ideal digitised disc of the same size (pixelation_bias.csv).

Flags among counted particles: {'none': 601, 'agglomerate_or_elongated': 291, 'irregular': 101, 'oversize': 4, 'irregular+oversize': 3, 'agglomerate_or_elongated+oversize': 2}

