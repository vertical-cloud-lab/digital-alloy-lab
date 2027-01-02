# Particle size and shape summary (sem_psd.py 1.0)

- Fields: 9fxeqt_sem-1, 9fxeqt_sem-2
- Area analysed: 8.11 mm² (union of fields, overlaps counted once)
- Regions segmented: 552; counted: **424**; excluded: 84 touching the frame, 0 in a patch owned by another field, 44 below 10 px

## Size (equivalent circle diameter, µm)

| Weighting | D10 | D50 | D90 | Span |
|---|---|---|---|---|
| number | 24.8 (20.8–29.9; fields n/a) | 70.5 (65.8–76.8; fields n/a) | 159.5 (149.1–171.3; fields n/a) | 1.91 |
| volume | 99.3 (88.5–108.4; fields n/a) | 162.1 (147.8–175.2; fields n/a) | 276.4 (189.3–296.6; fields n/a) | 1.09 |

95 % intervals: particle bootstrap, then field (cluster) bootstrap.

## Shares

| Range | By number | By volume |
|---|---|---|
| 50–200 µm | 67.4 % (62.9–71.8) | 76.5 % (63.1–90.1) |
| < 20 µm | 6.6 % (4.4–9.2) | 0.0 % (0.0–0.0) |
| > 200 µm | 2.3 % (0.9–3.9) | 22.5 % (8.8–36.0) |

## Shape (ISO 9276-6), 397 particles ≥ 20 px

| Descriptor | Median | IQR | P10 | P90 |
|---|---|---|---|---|
| circularity | 0.977 | 0.929–0.995 | 0.865 | 1.000 |
| form_factor | 0.955 | 0.864–0.990 | 0.749 | 1.000 |
| aspect_ratio | 0.899 | 0.789–0.950 | 0.682 | 0.967 |
| ellipse_ratio | 0.936 | 0.805–0.978 | 0.664 | 0.987 |
| solidity | 0.973 | 0.951–0.983 | 0.931 | 0.988 |
| convexity | 0.994 | 0.976–1.000 | 0.938 | 1.000 |
| aspect_ratio_norm | 0.914 | 0.803–0.972 | 0.691 | 0.985 |
| solidity_norm | 0.989 | 0.963–0.998 | 0.942 | 1.001 |

Particles of at least 3,000 px only (n = 247): form factor median 0.921 (IQR 0.845–0.980), circularity 0.960, aspect ratio 0.874, solidity 0.973.

circularity = 2√(πA)/P (ISO 9276-6 square-root form); form_factor = 4πA/P² (often also called circularity); P = Crofton perimeter; aspect_ratio = Feret min / Feret max; ellipse_ratio = minor / major axis of the moment ellipse; solidity = A / convex-hull area; convexity = convex-hull perimeter / P; *_norm = divided by the value for an ideal digitised disc of the same size (pixelation_bias.csv).

Flags among counted particles: {'none': 282, 'irregular': 81, 'agglomerate_or_elongated': 53, 'agglomerate_or_elongated+oversize': 5, 'oversize': 2, 'irregular+oversize': 1}

