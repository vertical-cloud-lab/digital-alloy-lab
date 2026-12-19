# Particle size and shape summary (sem_psd.py 1.0)

- Fields: 9fxeqt_dec17_1
- Area analysed: 4.47 mm² (union of fields, overlaps counted once)
- Regions segmented: 466; counted: **270**; excluded: 64 touching the frame, 0 in a patch owned by another field, 132 below 10 px

## Size (equivalent circle diameter, µm)

| Weighting | D10 | D50 | D90 | Span |
|---|---|---|---|---|
| number | 12.2 (11.1–13.4; fields n/a) | 46.4 (36.3–58.8; fields n/a) | 168.7 (156.5–178.2; fields n/a) | 3.37 |
| volume | 119.0 (101.1–128.3; fields n/a) | 169.3 (159.1–178.5; fields n/a) | 221.2 (200.3–246.1; fields n/a) | 0.60 |

95 % intervals: particle bootstrap, then field (cluster) bootstrap.

## Shares

| Range | By number | By volume |
|---|---|---|
| 50–200 µm | 43.9 % (38.2–49.6) | 73.5 % (60.0–88.3) |
| < 20 µm | 28.3 % (23.0–33.8) | 0.1 % (0.0–0.1) |
| > 200 µm | 3.5 % (1.3–6.0) | 25.7 % (10.6–39.2) |

## Shape (ISO 9276-6), 206 particles ≥ 20 px

| Descriptor | Median | IQR | P10 | P90 |
|---|---|---|---|---|
| circularity | 0.947 | 0.766–0.994 | 0.518 | 1.000 |
| form_factor | 0.897 | 0.587–0.988 | 0.268 | 1.000 |
| aspect_ratio | 0.834 | 0.625–0.935 | 0.333 | 0.964 |
| ellipse_ratio | 0.872 | 0.605–0.969 | 0.282 | 0.982 |
| solidity | 0.961 | 0.873–0.982 | 0.623 | 0.991 |
| convexity | 0.984 | 0.934–0.998 | 0.875 | 1.000 |
| aspect_ratio_norm | 0.841 | 0.633–0.960 | 0.343 | 0.978 |
| solidity_norm | 0.975 | 0.890–0.997 | 0.636 | 1.001 |

Particles of at least 3,000 px only (n = 120): form factor median 0.905 (IQR 0.769–0.971), circularity 0.951, aspect ratio 0.858, solidity 0.970.

circularity = 2√(πA)/P (ISO 9276-6 square-root form); form_factor = 4πA/P² (often also called circularity); P = Crofton perimeter; aspect_ratio = Feret min / Feret max; ellipse_ratio = minor / major axis of the moment ellipse; solidity = A / convex-hull area; convexity = convex-hull perimeter / P; *_norm = divided by the value for an ideal digitised disc of the same size (pixelation_bias.csv).

Flags among counted particles: {'none': 166, 'agglomerate_or_elongated': 74, 'irregular': 22, 'oversize': 4, 'agglomerate_or_elongated+oversize': 2, 'irregular+oversize': 2}

