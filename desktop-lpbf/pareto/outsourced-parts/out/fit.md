# Xometry price and lead fits (fit.py)

74 pieces, 285 piece-tier prices from PR 379's quotes.

| Tier | n | Model | R² (ln price) | LOO RMSE (ln) | LOO median abs. error | Days R² | Days LOO RMSE |
|---|---:|---|---:|---:|---:|---:|---:|
| economy | 74 | design | 0.795 | 0.1298 | 7.4 % | 0.647 | 1.21 |
| economy | 74 | full | 0.812 | 0.1275 | 7.7 % | 0.774 | 1.0 |
| economy | 74 | small | 0.401 | 0.2059 | 10.4 % | 0.276 | 1.6 |
| domestic_economy | 70 | design | 0.811 | 0.2217 | 11.2 % | 0.71 | 1.3 |
| domestic_economy | 70 | full | 0.83 | 0.2206 | 10.5 % | 0.721 | 1.27 |
| domestic_economy | 70 | small | 0.57 | 0.3077 | 18.5 % | 0.197 | 1.91 |
| standard | 74 | design | 0.793 | 0.2452 | 11.5 % | 0.549 | 1.32 |
| standard | 74 | full | 0.822 | 0.2381 | 12.1 % | 0.697 | 1.12 |
| standard | 74 | small | 0.585 | 0.3256 | 19.0 % | 0.226 | 1.6 |
| expedite | 67 | design | 0.7 | 0.3326 | 19.0 % | 0.374 | 1.24 |
| expedite | 67 | full | 0.779 | 0.294 | 14.1 % | 0.38 | 1.25 |
| expedite | 67 | small | 0.512 | 0.3909 | 25.4 % | 0.115 | 1.32 |

Coefficients (ln price; intercept first):

- economy, design: const +4.640, ln_stock +0.162, ln_removed -0.093, setups +0.037, ln_cam +0.031, threads10 +0.135, tight +0.127, sheet +0.053, non_al +0.181
- economy, full: const +4.661, ln_removed -0.087, ln_stock +0.171, setups +0.048, ln_cam +0.023, ln_features -0.050, threads10 +0.171, tight +0.140, sheet +0.014, non_al +0.201
- economy, small: const +5.011, ln_removed +0.014, setups -0.021, ln_cam +0.088, tight +0.171
- domestic_economy, design: const +4.192, ln_stock +0.187, ln_removed -0.099, setups +0.147, ln_cam +0.103, threads10 +0.127, tight +0.281, sheet +0.429, non_al +0.434
- domestic_economy, full: const +4.252, ln_removed -0.072, ln_stock +0.190, setups +0.170, ln_cam +0.106, ln_features -0.129, threads10 +0.204, tight +0.326, sheet +0.363, non_al +0.427
- domestic_economy, small: const +4.909, ln_removed -0.024, setups +0.017, ln_cam +0.197, tight +0.358
- standard, design: const +4.266, ln_stock +0.180, ln_removed -0.093, setups +0.151, ln_cam +0.137, threads10 +0.085, tight +0.326, sheet +0.520, non_al +0.405
- standard, full: const +4.319, ln_removed -0.077, ln_stock +0.201, setups +0.178, ln_cam +0.117, ln_features -0.126, threads10 +0.173, tight +0.359, sheet +0.422, non_al +0.456
- standard, small: const +5.053, ln_removed -0.029, setups +0.009, ln_cam +0.213, tight +0.407
- expedite, design: const +4.396, ln_stock +0.164, ln_removed -0.079, setups +0.153, ln_cam +0.144, threads10 +0.045, tight +0.375, sheet +0.595, non_al +0.552
- expedite, full: const +4.514, ln_removed -0.094, ln_stock +0.246, setups +0.186, ln_cam +0.116, ln_features -0.232, threads10 +0.167, tight +0.425, sheet +0.322, non_al +0.609
- expedite, small: const +5.344, ln_removed -0.059, setups -0.010, ln_cam +0.211, tight +0.507
