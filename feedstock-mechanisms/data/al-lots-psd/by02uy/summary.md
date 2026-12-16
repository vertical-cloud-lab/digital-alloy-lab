# Particle size and shape summary (sem_psd.py 1.0)

- Fields: by02uy_sem-1, by02uy_sem-2
- Area analysed: 5.71 mm² (union of fields, overlaps counted once)
- Regions segmented: 689; counted: **491**; excluded: 144 touching the frame, 0 in a patch owned by another field, 54 below 10 px

## Size (equivalent circle diameter, µm)

| Weighting | D10 | D50 | D90 | Span |
|---|---|---|---|---|
| number | 17.8 (14.5–19.8; fields n/a) | 84.1 (80.2–87.8; fields n/a) | 132.6 (127.3–142.6; fields n/a) | 1.36 |
| volume | 84.2 (81.0–87.6; fields n/a) | 127.0 (119.3–133.5; fields n/a) | 184.1 (166.4–223.6; fields n/a) | 0.79 |

95 % intervals: particle bootstrap, then field (cluster) bootstrap.

## Shares

| Range | By number | By volume |
|---|---|---|
| 50–200 µm | 76.3 % (72.6–80.0) | 91.5 % (82.2–99.5) |
| < 20 µm | 13.1 % (10.3–15.9) | 0.0 % (0.0–0.1) |
| > 200 µm | 0.7 % (0.0–1.7) | 8.0 % (0.0–17.3) |

## Shape (ISO 9276-6), 454 particles ≥ 20 px

| Descriptor | Median | IQR | P10 | P90 |
|---|---|---|---|---|
| circularity | 0.951 | 0.881–0.977 | 0.735 | 0.992 |
| form_factor | 0.904 | 0.776–0.954 | 0.540 | 0.984 |
| aspect_ratio | 0.858 | 0.744–0.927 | 0.578 | 0.956 |
| ellipse_ratio | 0.903 | 0.758–0.966 | 0.528 | 0.979 |
| solidity | 0.966 | 0.936–0.981 | 0.832 | 0.988 |
| convexity | 0.980 | 0.953–0.993 | 0.904 | 0.997 |
| aspect_ratio_norm | 0.868 | 0.752–0.939 | 0.584 | 0.966 |
| solidity_norm | 0.976 | 0.944–0.990 | 0.851 | 0.997 |

Particles of at least 3,000 px only (n = 385): form factor median 0.912 (IQR 0.825–0.957), circularity 0.955, aspect ratio 0.870, solidity 0.971.

circularity = 2√(πA)/P (ISO 9276-6 square-root form); form_factor = 4πA/P² (often also called circularity); P = Crofton perimeter; aspect_ratio = Feret min / Feret max; ellipse_ratio = minor / major axis of the moment ellipse; solidity = A / convex-hull area; convexity = convex-hull perimeter / P; *_norm = divided by the value for an ideal digitised disc of the same size (pixelation_bias.csv).

Flags among counted particles: {'none': 277, 'irregular': 114, 'agglomerate_or_elongated': 97, 'irregular+oversize': 2, 'oversize': 1}

