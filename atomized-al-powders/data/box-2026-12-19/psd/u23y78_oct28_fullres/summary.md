# Particle size and shape summary (sem_psd.py 1.0)

- Fields: u23y78_oct28_fullres_1, u23y78_oct28_fullres_2
- Area analysed: 10.18 mm² (union of fields, overlaps counted once)
- Regions segmented: 966; counted: **401**; excluded: 114 touching the frame, 0 in a patch owned by another field, 451 below 10 px

## Size (equivalent circle diameter, µm)

| Weighting | D10 | D50 | D90 | Span |
|---|---|---|---|---|
| number | 10.6 (10.1–11.0; fields n/a) | 29.5 (25.8–39.8; fields n/a) | 246.1 (224.4–264.6; fields n/a) | 7.98 |
| volume | 187.8 (172.5–205.2; fields n/a) | 266.3 (246.8–281.9; fields n/a) | 365.6 (303.2–387.5; fields n/a) | 0.67 |

95 % intervals: particle bootstrap, then field (cluster) bootstrap.

## Shares

| Range | By number | By volume |
|---|---|---|
| 50–200 µm | 19.8 % (16.1–24.1) | 11.7 % (7.9–17.3) |
| < 20 µm | 31.0 % (26.6–35.8) | 0.0 % (0.0–0.0) |
| > 200 µm | 19.0 % (15.0–22.8) | 88.0 % (82.4–91.9) |

## Shape (ISO 9276-6), 282 particles ≥ 20 px

| Descriptor | Median | IQR | P10 | P90 |
|---|---|---|---|---|
| circularity | 0.776 | 0.630–0.932 | 0.563 | 0.975 |
| form_factor | 0.602 | 0.397–0.869 | 0.317 | 0.951 |
| aspect_ratio | 0.670 | 0.448–0.850 | 0.303 | 0.922 |
| ellipse_ratio | 0.656 | 0.378–0.893 | 0.252 | 0.969 |
| solidity | 0.886 | 0.772–0.962 | 0.669 | 0.985 |
| convexity | 0.937 | 0.881–0.978 | 0.813 | 0.993 |
| aspect_ratio_norm | 0.684 | 0.465–0.857 | 0.313 | 0.930 |
| solidity_norm | 0.900 | 0.790–0.974 | 0.682 | 0.993 |

Particles of at least 3,000 px only (n = 130): form factor median 0.840 (IQR 0.622–0.922), circularity 0.917, aspect ratio 0.834, solidity 0.957.

circularity = 2√(πA)/P (ISO 9276-6 square-root form); form_factor = 4πA/P² (often also called circularity); P = Crofton perimeter; aspect_ratio = Feret min / Feret max; ellipse_ratio = minor / major axis of the moment ellipse; solidity = A / convex-hull area; convexity = convex-hull perimeter / P; *_norm = divided by the value for an ideal digitised disc of the same size (pixelation_bias.csv).

Flags among counted particles: {'agglomerate_or_elongated': 163, 'none': 151, 'oversize': 38, 'irregular': 23, 'irregular+oversize': 14, 'agglomerate_or_elongated+oversize': 12}

