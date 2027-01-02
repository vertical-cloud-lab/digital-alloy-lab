# Particle size and shape summary (sem_psd.py 1.0)

- Fields: u23y78_dec17_1
- Area analysed: 4.47 mm² (union of fields, overlaps counted once)
- Regions segmented: 612; counted: **235**; excluded: 59 touching the frame, 0 in a patch owned by another field, 318 below 10 px

## Size (equivalent circle diameter, µm)

| Weighting | D10 | D50 | D90 | Span |
|---|---|---|---|---|
| number | 9.5 (9.1–10.2; fields n/a) | 18.8 (16.2–23.3; fields n/a) | 201.6 (168.0–236.7; fields n/a) | 10.23 |
| volume | 169.8 (162.3–200.8; fields n/a) | 254.0 (221.3–309.2; fields n/a) | 396.3 (265.2–404.9; fields n/a) | 0.89 |

95 % intervals: particle bootstrap, then field (cluster) bootstrap.

## Shares

| Range | By number | By volume |
|---|---|---|
| 50–200 µm | 18.9 % (14.4–24.0) | 17.0 % (8.6–31.6) |
| < 20 µm | 51.9 % (45.9–58.3) | 0.1 % (0.0–0.1) |
| > 200 µm | 10.4 % (6.0–14.8) | 82.6 % (67.8–91.1) |

## Shape (ISO 9276-6), 121 particles ≥ 20 px

| Descriptor | Median | IQR | P10 | P90 |
|---|---|---|---|---|
| circularity | 0.761 | 0.606–0.946 | 0.546 | 0.993 |
| form_factor | 0.580 | 0.367–0.895 | 0.298 | 0.985 |
| aspect_ratio | 0.631 | 0.366–0.841 | 0.275 | 0.961 |
| ellipse_ratio | 0.621 | 0.306–0.854 | 0.227 | 0.972 |
| solidity | 0.884 | 0.787–0.964 | 0.679 | 0.992 |
| convexity | 0.944 | 0.892–0.985 | 0.815 | 0.997 |
| aspect_ratio_norm | 0.640 | 0.379–0.851 | 0.284 | 0.968 |
| solidity_norm | 0.902 | 0.798–0.977 | 0.693 | 0.999 |

Particles of at least 3,000 px only (n = 60): form factor median 0.850 (IQR 0.653–0.968), circularity 0.922, aspect ratio 0.796, solidity 0.960.

circularity = 2√(πA)/P (ISO 9276-6 square-root form); form_factor = 4πA/P² (often also called circularity); P = Crofton perimeter; aspect_ratio = Feret min / Feret max; ellipse_ratio = minor / major axis of the moment ellipse; solidity = A / convex-hull area; convexity = convex-hull perimeter / P; *_norm = divided by the value for an ideal digitised disc of the same size (pixelation_bias.csv).

Flags among counted particles: {'none': 129, 'agglomerate_or_elongated': 74, 'irregular': 12, 'oversize': 12, 'agglomerate_or_elongated+oversize': 4, 'irregular+oversize': 4}

