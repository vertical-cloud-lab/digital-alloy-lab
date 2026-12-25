### `kappa = 1` (optimum 0.6937; best tested alloy, % of the optimum, mean and 90% interval)

| Planner | Source | n | $25k | $50k | $100k | Spend to reach tiered's $100k level | Spend to reach random's $100k level |
|---|---|---|---|---|---|---|---|
| Standard BO | stored (hand-written) | 20 | 48% (37–60) | 63% (54–71) | 84% (79–88) | $46.5k ($33.8k–$67.5k) | $59.0k ($42.2k–$71.8k) |
| Standard BO | 651 (hand-written, optimized search) | 20 | 44% (33–56) | 59% (49–69) | 73% (63–82) | $42.2k ($25.5k–$80.0k) | $71.8k ($42.2k–> $100k) |
| Standard BO | 651 floor removed (hand-written, optimized search, no floor) | 20 | 53% (42–62) | 65% (56–74) | 80% (70–87) | $42.2k ($21.2k–$67.7k) | $59.0k ($38.0k–$88.5k) |
| Standard BO | library (Ax defaults) | 20 | 48% (37–59) | 65% (55–74) | 82% (75–89) | $46.5k ($29.5k–$67.5k) | $50.8k ($33.8k–$80.0k) |
| pKGFN | stored (hand-written) | 20 | 62% (53–70) | 70% (64–75) | 84% (81–87) | $26.5k ($17.5k–$44.2k) | $36.5k ($18.2k–$77.2k) |
| pKGFN | 651 (hand-written, optimized search) | 20 | 64% (58–70) | 72% (67–77) | 84% (81–87) | $18.5k ($8.5k–$27.8k) | $37.8k ($21.2k–$60.8k) |
| BOFN + powder reuse | stored (hand-written) | 20 | 61% (50–70) | 74% (65–82) | 90% (86–94) | $26.2k ($16.8k–$42.8k) | $38.5k ($20.8k–$59.0k) |
| BOFN + powder reuse | 651 (hand-written, optimized search) | 20 | 59% (47–70) | 76% (67–85) | 89% (82–95) | $25.0k ($12.8k–$41.5k) | $40.0k ($23.5k–$51.5k) |
| BOFN + powder reuse | library (BoTorch) | 20 | 60% (49–70) | 77% (68–85) | 91% (85–96) | $32.0k ($17.0k–$47.2k) | $38.8k ($20.8k–$53.0k) |
| Tiered screening | stored (hand-written) | 20 | 46% (38–54) | 56% (50–62) | 63% (59–66) | $99.5k ($51.0k–> $100k) | > $100k (> $100k–> $100k) |
| Tiered screening | 651 (hand-written, optimized search) | 20 | 42% (32–51) | 49% (41–57) | 58% (51–64) | $99.8k ($38.8k–> $100k) | > $100k (> $100k–> $100k) |
| Tiered screening | 651 floor removed (hand-written, optimized search, no floor) | 20 | 48% (39–56) | 57% (52–63) | 63% (59–67) | $95.8k ($44.2k–> $100k) | > $100k ($94.5k–> $100k) |
| Tiered screening | library (BoTorch) | 20 | 47% (39–54) | 54% (48–61) | 65% (62–68) | $99.2k ($78.2k–> $100k) | > $100k ($90.8k–> $100k) |
| Random | stored (hand-written) | 20 | 52% (43–60) | 61% (54–67) | 68% (65–72) | $76.0k ($29.5k–$92.8k) | $92.8k ($59.0k–> $100k) |
| Random | 651 (hand-written, optimized search) | 20 | 52% (43–61) | 61% (54–67) | 68% (65–72) | $38.0k ($8.5k–$92.8k) | $92.8k ($59.0k–> $100k) |
| Random | library (stored code, re-run) | 20 | 52% (43–61) | 61% (55–67) | 68% (65–72) | $92.8k ($46.5k–> $100k) | $92.8k ($59.0k–> $100k) |

#### `kappa = 1`: best tested design against the final recommended design ($100k, % of the optimum)

| Planner | Source | n | Best tested | Recommended: model's best printed design | Recommended: posterior-mean maximizer / tool's own pick |
|---|---|---|---|---|---|
| Standard BO | stored | 20 | 84% (n=20) | 84% (n=20) | 85% (n=20) |
| Standard BO | 651 | 20 | 73% (n=20) | 73% (n=20) | – |
| Standard BO | 651 floor removed | 20 | 80% (n=20) | 80% (n=20) | – |
| Standard BO | library | 20 | 82% (n=20) | – | 81% (n=20) |
| pKGFN | stored | 20 | 84% (n=20) | 86% (n=20) | 84% (n=20) |
| pKGFN | 651 | 20 | 84% (n=20) | 88% (n=20) | – |
| BOFN + powder reuse | stored | 20 | 90% (n=20) | 90% (n=20) | – |
| BOFN + powder reuse | 651 | 20 | 89% (n=20) | 89% (n=20) | – |
| BOFN + powder reuse | library | 20 | 91% (n=20) | 91% (n=20) | 91% (n=20) |
| Tiered screening | stored | 20 | 63% (n=20) | 63% (n=20) | 44% (n=20) |
| Tiered screening | 651 | 20 | 58% (n=20) | 58% (n=20) | – |
| Tiered screening | 651 floor removed | 20 | 63% (n=20) | 63% (n=20) | – |
| Tiered screening | library | 20 | 65% (n=20) | – | 65% (n=20) |
| Random | stored | 20 | 68% (n=20) | 68% (n=20) | 57% (n=20) |
| Random | 651 | 20 | 68% (n=20) | 68% (n=20) | – |
| Random | library | 20 | 68% (n=20) | 68% (n=20) | 57% (n=20) |

#### `kappa = 1`: library version minus hand-written version, matched seeds (points of the optimum; wins/losses; Wilcoxon p)

| Planner | Against | n | $25k | $50k | $100k |
|---|---|---|---|---|---|
| Standard BO | stored | 20 | -0.6 (35%/55%; p=0.5) | +1.8 (45%/55%; p=0.9) | -1.6 (65%/35%; p=0.78) |
| Standard BO | 651 | 20 | +3.4 (40%/40%; p=0.88) | +5.5 (70%/30%; p=0.2) | +9.0 (75%/25%; p=0.048) |
| Standard BO | 651 floor removed | 20 | -4.7 (40%/50%; p=0.25) | -0.0 (60%/40%; p=0.93) | +2.5 (65%/35%; p=0.26) |
| BOFN + powder reuse | stored | 20 | -0.8 (55%/45%; p=0.7) | +3.1 (75%/25%; p=0.18) | +1.1 (70%/30%; p=0.18) |
| BOFN + powder reuse | 651 | 20 | +1.4 (60%/40%; p=0.84) | +0.7 (65%/35%; p=0.47) | +1.9 (45%/55%; p=0.93) |
| Tiered screening | stored | 20 | +0.8 (30%/20%; p=0.58) | -1.8 (25%/35%; p=0.64) | +2.2 (40%/20%; p=0.14) |
| Tiered screening | 651 | 20 | +5.2 (40%/0%; p=0.012) | +4.7 (40%/20%; p=0.16) | +7.3 (40%/20%; p=0.05) |
| Tiered screening | 651 floor removed | 20 | -1.2 (25%/15%; p=1) | -3.3 (15%/30%; p=0.21) | +1.7 (35%/25%; p=0.43) |

#### `kappa = 1`: pKGFN per seed, best tested alloy (% of the optimum) at $25k / $50k / $100k, and at the spend the authors' run has reached

| Seed | Authors' code: spend so far | Authors' code | Stored (hand-written) | 651 (optimized search) | At that spend: authors' / stored / 651 | Authors' code: recommended (best printed / posterior-mean maximizer) | Authors' code: steps C/A/L/T |
|---|---|---|---|---|---|---|---|
| 0 | $30.5k (stopped) | 39 / – / – | 69 / 75 / 87 | 79 / 79 / 79 | 39 / 74 / 79 | 39 / 50 | 28/6/8/6 |
| 1 | $4.7k (stopped) | – / – / – | 91 / 91 / 91 | 52 / 79 / 79 | 10 / 10 / 10 | 10 / 20 | 20/3/0/0 |
| 2 | $8.8k (stopped) | – / – / – | 77 / 77 / 77 | 72 / 82 / 83 | 66 / 66 / 66 | 66 / 70 | 10/4/1/1 |

### `kappa = 0.5` (optimum 0.5307; best tested alloy, % of the optimum, mean and 90% interval)

| Planner | Source | n | $25k | $50k | $100k | Spend to reach tiered's $100k level | Spend to reach random's $100k level |
|---|---|---|---|---|---|---|---|
| Standard BO | stored (hand-written) | 12 | 41% (30–51) | 51% (42–61) | 78% (72–84) | > $100k ($80.0k–> $100k) | $54.8k ($21.2k–$71.8k) |
| Standard BO | library (Ax defaults) | 12 | 33% (20–45) | 52% (39–65) | 73% (61–84) | $92.8k ($59.0k–> $100k) | $46.5k ($25.5k–$80.0k) |
| pKGFN | stored (hand-written) | 12 | 34% (23–44) | 55% (44–65) | 66% (56–74) | > $100k (> $100k–> $100k) | $50.0k ($25.2k–> $100k) |
| BOFN + powder reuse | stored (hand-written) | 8 | 46% (34–60) | 64% (48–79) | 87% (80–92) | $88.0k ($47.2k–$99.2k) | $33.2k ($11.2k–$75.5k) |
| BOFN + powder reuse | library (BoTorch) | 8 | 47% (36–60) | 79% (72–86) | 95% (92–97) | $41.5k ($38.5k–$50.2k) | $35.8k ($14.0k–$41.2k) |
| Tiered screening | stored (hand-written) | 12 | 43% (34–52) | 60% (53–67) | 78% (75–82) | $99.0k ($80.8k–> $100k) | $37.2k ($18.8k–$64.5k) |
| Tiered screening | library (BoTorch) | 12 | 36% (27–45) | 55% (46–65) | 72% (66–78) | $99.5k ($71.1k–> $100k) | $40.2k ($28.8k–$71.2k) |
| Random | library (stored code, re-run) | 12 | 43% (30–57) | 48% (35–60) | 52% (40–63) | > $100k (> $100k–> $100k) | $97.0k ($8.5k–> $100k) |

#### `kappa = 0.5`: best tested design against the final recommended design ($100k, % of the optimum)

| Planner | Source | n | Best tested | Recommended: model's best printed design | Recommended: posterior-mean maximizer / tool's own pick |
|---|---|---|---|---|---|
| Standard BO | stored | 12 | 78% (n=12) | 78% (n=12) | – |
| Standard BO | library | 12 | 73% (n=12) | – | 72% (n=12) |
| pKGFN | stored | 12 | 66% (n=12) | 67% (n=12) | – |
| BOFN + powder reuse | stored | 8 | 87% (n=8) | 87% (n=8) | – |
| BOFN + powder reuse | library | 8 | 95% (n=8) | 95% (n=8) | 95% (n=8) |
| Tiered screening | stored | 12 | 78% (n=12) | 78% (n=12) | – |
| Tiered screening | library | 12 | 72% (n=12) | – | 72% (n=12) |
| Random | library | 12 | 52% (n=12) | 52% (n=12) | 23% (n=12) |

#### `kappa = 0.5`: library version minus hand-written version, matched seeds (points of the optimum; wins/losses; Wilcoxon p)

| Planner | Against | n | $25k | $50k | $100k |
|---|---|---|---|---|---|
| Standard BO | stored | 12 | -7.9 (50%/50%; p=0.42) | +1.2 (50%/50%; p=0.85) | -5.0 (42%/58%; p=0.42) |
| BOFN + powder reuse | stored | 8 | +0.7 (62%/38%; p=0.95) | +15.6 (62%/38%; p=0.2) | +8.0 (75%/25%; p=0.11) |
| Tiered screening | stored | 12 | -7.1 (8%/67%; p=0.055) | -5.1 (42%/50%; p=0.46) | -6.1 (42%/50%; p=0.52) |

### `kappa = 0` (optimum 0.4848; best tested alloy, % of the optimum, mean and 90% interval)

| Planner | Source | n | $25k | $50k | $100k | Spend to reach tiered's $100k level | Spend to reach random's $100k level |
|---|---|---|---|---|---|---|---|
| Standard BO | stored (hand-written) | 12 | 20% (12–29) | 34% (24–43) | 71% (63–80) | > $100k (> $100k–> $100k) | $50.8k ($29.5k–$71.8k) |
| Standard BO | 651 (hand-written, optimized search) | 4 | 24% (8–44) | 49% (38–58) | 57% (41–73) | > $100k ($50.8k–> $100k) | $38.0k ($17.0k–$50.8k) |
| Standard BO | 651 floor removed (hand-written, optimized search, no floor) | 4 | 25% (12–35) | 50% (31–72) | 74% (59–89) | > $100k ($54.8k–> $100k) | $29.5k ($21.2k–$76.0k) |
| Standard BO | library (Ax defaults) | 12 | 12% (6–18) | 34% (24–44) | 57% (47–67) | > $100k (> $100k–> $100k) | $50.8k ($29.5k–$76.2k) |
| pKGFN | stored (hand-written) | 12 | 26% (16–37) | 36% (23–50) | 57% (46–68) | > $100k (> $100k–> $100k) | $48.5k ($14.2k–$76.2k) |
| pKGFN | 651 (hand-written, optimized search) | 8 | 14% (7–20) | 40% (26–55) | 54% (38–71) | > $100k ($58.5k–> $100k) | $49.8k ($31.5k–> $100k) |
| BOFN + powder reuse | stored (hand-written) | 8 | 47% (35–59) | 69% (56–81) | 87% (73–95) | $88.5k ($62.2k–> $100k) | $11.2k ($9.8k–$44.2k) |
| BOFN + powder reuse | 651 (hand-written, optimized search) | 4 | 47% (25–72) | 61% (45–77) | 90% (79–100) | $63.2k ($20.8k–$89.2k) | $20.8k ($4.2k–$37.2k) |
| BOFN + powder reuse | library (BoTorch) | 9 | 42% (30–54) | 75% (63–86) | 92% (85–98) | $56.5k ($40.5k–$74.5k) | $15.5k ($4.2k–$33.5k) |
| Tiered screening | stored (hand-written) | 12 | 43% (35–52) | 64% (57–71) | 85% (82–88) | $99.2k ($82.8k–> $100k) | $20.2k ($13.5k–$28.8k) |
| Tiered screening | 651 (hand-written, optimized search) | 12 | 35% (27–43) | 50% (41–60) | 64% (53–75) | $97.5k ($45.0k–> $100k) | $28.5k ($20.2k–$45.0k) |
| Tiered screening | 651 floor removed (hand-written, optimized search, no floor) | 12 | 32% (26–38) | 55% (47–62) | 76% (66–84) | $98.8k ($60.8k–> $100k) | $30.2k ($23.2k–$39.5k) |
| Tiered screening | library (BoTorch) | 12 | 34% (27–40) | 63% (54–72) | 79% (70–86) | $99.8k ($52.8k–> $100k) | $27.5k ($19.2k–$38.2k) |
| Random | 651 (hand-written, optimized search) | 20 | 20% (10–29) | 25% (16–35) | 37% (29–45) | > $100k (> $100k–> $100k) | $92.8k ($33.8k–> $100k) |
| Random | library (stored code, re-run) | 12 | 23% (11–37) | 28% (15–41) | 36% (25–46) | > $100k (> $100k–> $100k) | $88.5k ($21.2k–> $100k) |

#### `kappa = 0`: best tested design against the final recommended design ($100k, % of the optimum)

| Planner | Source | n | Best tested | Recommended: model's best printed design | Recommended: posterior-mean maximizer / tool's own pick |
|---|---|---|---|---|---|
| Standard BO | stored | 12 | 71% (n=12) | 71% (n=12) | – |
| Standard BO | 651 | 4 | 57% (n=4) | 57% (n=4) | – |
| Standard BO | 651 floor removed | 4 | 74% (n=4) | 74% (n=4) | – |
| Standard BO | library | 12 | 57% (n=12) | – | 53% (n=12) |
| pKGFN | stored | 12 | 57% (n=12) | 57% (n=12) | – |
| pKGFN | 651 | 8 | 54% (n=8) | 56% (n=8) | – |
| BOFN + powder reuse | stored | 8 | 87% (n=8) | 87% (n=8) | – |
| BOFN + powder reuse | 651 | 4 | 90% (n=4) | 90% (n=4) | – |
| BOFN + powder reuse | library | 9 | 92% (n=9) | 92% (n=9) | 90% (n=9) |
| Tiered screening | stored | 12 | 85% (n=12) | 85% (n=12) | – |
| Tiered screening | 651 | 12 | 64% (n=12) | 64% (n=12) | – |
| Tiered screening | 651 floor removed | 12 | 76% (n=12) | 76% (n=12) | – |
| Tiered screening | library | 12 | 79% (n=12) | – | 78% (n=12) |
| Random | 651 | 20 | 37% (n=20) | 37% (n=20) | – |
| Random | library | 12 | 36% (n=12) | 36% (n=12) | 20% (n=12) |

#### `kappa = 0`: library version minus hand-written version, matched seeds (points of the optimum; wins/losses; Wilcoxon p)

| Planner | Against | n | $25k | $50k | $100k |
|---|---|---|---|---|---|
| Standard BO | stored | 12 | -7.3 (25%/50%; p=0.25) | -0.4 (50%/50%; p=0.91) | -14.3 (8%/92%; p=0.021) |
| Standard BO | 651 | 4 | -13.1 (0%/75%; p=0.25) | -21.1 (25%/75%; p=0.25) | +11.6 (75%/25%; p=0.38) |
| Standard BO | 651 floor removed | 4 | -14.3 (0%/50%; p=0.5) | -22.9 (25%/75%; p=0.25) | -4.9 (50%/50%; p=0.62) |
| BOFN + powder reuse | stored | 8 | -4.8 (50%/50%; p=0.84) | +5.6 (75%/25%; p=0.46) | +4.9 (75%/25%; p=0.55) |
| BOFN + powder reuse | 651 | 4 | +2.2 (75%/25%; p=0.88) | +28.9 (100%/0%; p=0.12) | +6.7 (50%/50%; p=0.62) |
| Tiered screening | stored | 12 | -9.6 (42%/50%; p=0.21) | -0.4 (58%/42%; p=0.85) | -6.6 (42%/58%; p=0.38) |
| Tiered screening | 651 | 12 | -1.0 (25%/58%; p=0.62) | +13.4 (75%/17%; p=0.12) | +14.7 (50%/42%; p=0.17) |
| Tiered screening | 651 floor removed | 12 | +1.2 (25%/33%; p=0.94) | +8.6 (67%/17%; p=0.084) | +2.8 (42%/50%; p=0.9) |

