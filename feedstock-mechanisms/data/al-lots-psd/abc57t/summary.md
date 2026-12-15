# Particle size and shape summary (sem_psd.py 1.0)

- Fields: abc57t_sem-3, abc57t_sem-4
- Area analysed: 8.16 mm² (union of fields, overlaps counted once)
- Regions segmented: 1,139; counted: **976**; excluded: 145 touching the frame, 0 in a patch owned by another field, 18 below 10 px

## Size (equivalent circle diameter, µm)

| Weighting | D10 | D50 | D90 | Span |
|---|---|---|---|---|
| number | 48.3 (46.7–50.5; fields n/a) | 69.1 (68.1–70.4; fields n/a) | 94.8 (92.1–98.0; fields n/a) | 0.67 |
| volume | 62.2 (60.9–63.3; fields n/a) | 84.1 (81.8–86.9; fields n/a) | 131.7 (119.5–146.3; fields n/a) | 0.83 |

95 % intervals: particle bootstrap, then field (cluster) bootstrap.

## Shares

| Range | By number | By volume |
|---|---|---|
| 50–200 µm | 88.2 % (86.2–90.2) | 98.1 % (97.7–98.5) |
| < 20 µm | 0.8 % (0.3–1.4) | 0.0 % (0.0–0.0) |
| > 200 µm | 0.0 % (0.0–0.0) | 0.0 % (0.0–0.0) |

## Shape (ISO 9276-6), 968 particles ≥ 20 px

| Descriptor | Median | IQR | P10 | P90 |
|---|---|---|---|---|
| circularity | 0.988 | 0.964–0.997 | 0.925 | 1.000 |
| form_factor | 0.976 | 0.930–0.994 | 0.856 | 1.000 |
| aspect_ratio | 0.936 | 0.860–0.959 | 0.733 | 0.969 |
| ellipse_ratio | 0.964 | 0.899–0.980 | 0.740 | 0.988 |
| solidity | 0.980 | 0.967–0.985 | 0.949 | 0.987 |
| convexity | 0.997 | 0.990–1.000 | 0.978 | 1.000 |
| aspect_ratio_norm | 0.954 | 0.879–0.976 | 0.746 | 0.986 |
| solidity_norm | 0.995 | 0.982–0.999 | 0.964 | 1.000 |

Particles of at least 3,000 px only (n = 729): form factor median 0.981 (IQR 0.935–0.995), circularity 0.990, aspect ratio 0.944, solidity 0.982.

circularity = 2√(πA)/P (ISO 9276-6 square-root form); form_factor = 4πA/P² (often also called circularity); P = Crofton perimeter; aspect_ratio = Feret min / Feret max; ellipse_ratio = minor / major axis of the moment ellipse; solidity = A / convex-hull area; convexity = convex-hull perimeter / P; *_norm = divided by the value for an ideal digitised disc of the same size (pixelation_bias.csv).

Flags among counted particles: {'none': 781, 'irregular': 115, 'agglomerate_or_elongated': 80}

