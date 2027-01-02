# Particle size and shape summary (sem_psd.py 1.0)

- Fields: c3k0n5_sem-1, c3k0n5_sem-2
- Area analysed: 8.16 mm² (union of fields, overlaps counted once)
- Regions segmented: 890; counted: **725**; excluded: 144 touching the frame, 0 in a patch owned by another field, 21 below 10 px

## Size (equivalent circle diameter, µm)

| Weighting | D10 | D50 | D90 | Span |
|---|---|---|---|---|
| number | 54.7 (52.4–56.9; fields n/a) | 77.7 (75.1–79.5; fields n/a) | 115.0 (109.3–119.7; fields n/a) | 0.78 |
| volume | 70.7 (68.9–72.6; fields n/a) | 105.8 (98.6–117.9; fields n/a) | 214.6 (163.1–281.2; fields n/a) | 1.36 |

95 % intervals: particle bootstrap, then field (cluster) bootstrap.

## Shares

| Range | By number | By volume |
|---|---|---|
| 50–200 µm | 92.5 % (90.7–94.2) | 88.2 % (77.1–97.4) |
| < 20 µm | 1.2 % (0.5–1.9) | 0.0 % (0.0–0.0) |
| > 200 µm | 0.7 % (0.2–1.5) | 11.4 % (2.1–22.4) |

## Shape (ISO 9276-6), 716 particles ≥ 20 px

| Descriptor | Median | IQR | P10 | P90 |
|---|---|---|---|---|
| circularity | 0.992 | 0.969–0.998 | 0.927 | 1.000 |
| form_factor | 0.983 | 0.938–0.995 | 0.859 | 1.000 |
| aspect_ratio | 0.944 | 0.870–0.962 | 0.743 | 0.973 |
| ellipse_ratio | 0.965 | 0.902–0.979 | 0.765 | 0.989 |
| solidity | 0.983 | 0.971–0.986 | 0.950 | 0.988 |
| convexity | 0.997 | 0.991–1.000 | 0.976 | 1.000 |
| aspect_ratio_norm | 0.958 | 0.887–0.978 | 0.757 | 0.988 |
| solidity_norm | 0.996 | 0.985–0.999 | 0.964 | 1.000 |

Particles of at least 3,000 px only (n = 612): form factor median 0.986 (IQR 0.951–0.996), circularity 0.993, aspect ratio 0.948, solidity 0.984.

circularity = 2√(πA)/P (ISO 9276-6 square-root form); form_factor = 4πA/P² (often also called circularity); P = Crofton perimeter; aspect_ratio = Feret min / Feret max; ellipse_ratio = minor / major axis of the moment ellipse; solidity = A / convex-hull area; convexity = convex-hull perimeter / P; *_norm = divided by the value for an ideal digitised disc of the same size (pixelation_bias.csv).

Flags among counted particles: {'none': 586, 'irregular': 78, 'agglomerate_or_elongated': 57, 'oversize': 3, 'irregular+oversize': 1}

