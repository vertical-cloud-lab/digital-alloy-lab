# The optimizer's laser levels at the optics' real transmission

Made by [`optimizer_levels.py`](../optimizer_levels.py) from the fast track's `configurations.csv` laser rows (power, spot). AlSi10Mg at 30 um layers, f = 254.4, the head's 1.25 m/s (simulation); 316L an estimate. Optics as drawn 0.870, with the NIR II slide 0.913. 'Check' recomputes configurations.csv's rate with all power on the powder. The margin factor is the optimizer's `_process_score` margin (head = power / 258 W), on the rating as it reads now and on the power at the powder.

| Level | Laser | Rated (W) | Spot (um) | configurations.csv rate | Check | Rate as drawn (load) | With NIR II | Defocused 110 um (King) | 316L as drawn | Margin factor: rating / powder |
|---|---|---:|---:|---:|---:|---|---:|---|---:|---|
| L1 | IPG YLR-400-SM-EOS (OCO M6860) | 400 | 76.2 | 13.65 | 13.65 | 13.65 (0.74) | 13.65 | 17.52 (17.5) | 9.67 | 1.0 / 1.0 |
| L1b | IPG YLR-200-SM-EOS (Houston) | 200 | 76.2 | 10.7 | 10.7 | 9.05 (1.00) | 9.63 | 8.88 (8.7) | 5.55 | 0.9 / 0.9 |
| L1c | IPG YLR-500-AC-Y11 (Laser Resale 7622) | 500 | 76.2 | 13.65 | 13.65 | 13.65 (0.59) | 13.65 | 20.45 (21.9) | 9.67 | 1.0 / 1.0 |
| L1d | IPG YLR-400-SM-EOS (eBay, Houston) | 400 | 76.2 | 13.65 | 13.65 | 13.65 (0.74) | 13.65 | 17.52 (17.5) | 9.67 | 1.0 / 1.0 |
| L1j | SPI redPOWER R4 400 W (Laser Resale 6252) | 400 | 76.2 | 13.65 | 13.65 | 13.65 (0.74) | 13.65 | 17.52 (17.5) | 9.67 | 1.0 / 1.0 |
| L1e | IPG YLR-500-AC (eBay, Seoul) | 500 | 76.2 | 13.65 | 13.65 | 13.65 (0.59) | 13.65 | 20.45 (21.9) | 9.67 | 1.0 / 1.0 |
| L1g | IPG YLR-500-WC (eBay, Vallejo) | 500 | 76.2 | 13.65 | 13.65 | 13.65 (0.59) | 13.65 | 20.45 (21.9) | 9.67 | 1.0 / 1.0 |
| L1f | SPI SP-400C-W redPOWER HS (Laser Resale 5974) | 400 | 76.2 | 13.65 | 13.65 | 13.65 (0.74) | 13.65 | 17.52 (17.5) | 9.67 | 1.0 / 1.0 |
| L1h | IPG YLR-400-WC (eBay, Tennessee; three units) | 400 | 76.2 | 13.65 | 13.65 | 13.65 (0.74) | 13.65 | 17.52 (17.5) | 9.67 | 1.0 / 1.0 |
| L1i | IPG YLR-400-WC-Y14 + IPG collimator, new (Maverick) | 400 | 76.2 | 13.65 | 13.65 | 13.65 (0.74) | 13.65 | 17.52 (17.5) | 9.67 | 1.0 / 1.0 |
| L1p1 | Maxphotonics Elite MFSC 500 | 500 | 62.1 | 10.09 | 10.09 | 10.09 (0.44) | 10.09 | 20.45 (21.9) | 6.63 | 1.0 / 1.0 |
| L1p8 | Raycus RFL-C500AM | 500 | 70.0 | 12.15 | 12.15 | 12.15 (0.52) | 12.15 | 20.45 (21.9) | 8.46 | 1.0 / 1.0 |
| L1p7 | Huaray YFCW500 | 500 | 70.0 | 12.15 | 12.15 | 12.15 (0.52) | 12.15 | 20.45 (21.9) | 8.46 | 1.0 / 1.0 |
| L1p2 | BWT Ventus BFL-ACW500-1 | 500 | 76.3 | 13.67 | 13.67 | 13.67 (0.59) | 13.67 | 20.45 (21.9) | 9.69 | 1.0 / 1.0 |
| L1p3 | Raycus RFL-C500 (Laser Resale 7529) | 500 | 103.4 | 19.53 | 19.53 | 19.53 (0.94) | 19.53 | 20.45 (21.9) | 13.73 | 1.0 / 1.0 |
| L1p4 | GW Laser YLLS-500-F | 500 | 89.2 | 16.57 | 16.57 | 16.57 (0.75) | 16.57 | 20.45 (21.9) | 11.98 | 1.0 / 1.0 |
| L1p5 | GW Laser YLLS-500-W | 500 | 89.0 | 16.53 | 16.53 | 16.53 (0.75) | 16.53 | 20.45 (21.9) | 11.95 | 1.0 / 1.0 |
| L1p6 | JPT YDFLC-500-L2-W (Alibaba) | 500 | 104.9 | 19.84 | 19.84 | 19.84 (0.96) | 19.84 | 20.45 (21.9) | 13.76 | 1.0 / 1.0 |
| L1v1 | IPG YLR-300-AC, new | 300 | 76.2 | 13.65 | 13.65 | 13.65 (0.99) | 13.65 | 13.99 (13.1) | 8.64 | 0.965 / 0.904 |
| L1v2 | IPG YLR-300-AC, used (eBay, abroad) | 300 | 76.2 | 13.65 | 13.65 | 13.65 (0.99) | 13.65 | 13.99 (13.1) | 8.64 | 0.965 / 0.904 |
| L1v3 | IPG YLR-200-AC, used (eBay) | 200 | 76.2 | 10.7 | 10.7 | 9.05 (1.00) | 9.63 | 8.88 (8.7) | 5.55 | 0.9 / 0.9 |
| L1v4 | SPI redPOWER QUBE AC 300 (TruFiber 300 P compact) | 300 | 77.0 | 13.84 | 13.84 | 13.78 (1.00) | 13.84 | 13.99 (13.1) | 8.65 | 0.965 / 0.904 |
| L1v6 | IPG YLM-400-AC + 48 V supply | 400 | 72.8 | 12.84 | 12.84 | 12.84 (0.69) | 12.84 | 17.52 (17.5) | 9.02 | 1.0 / 1.0 |
| L1v8 | JPT CW-300 single-mode + 48 V supply | 300 | 76.3 | 13.67 | 13.67 | 13.67 (0.99) | 13.67 | 13.99 (13.1) | 8.65 | 0.965 / 0.904 |
| L1v9 | Raycus RFL-C330-LM + 48 V supply (Laser Resale 7955) | 350 | 91.0 | 16.96 | 16.96 | 15.71 (1.00) | 16.31 | 15.86 (15.3) | 10.2 | 1.0 / 0.972 |
| L1v5 | SPI redPOWER QUBE AC 500 (TruFiber 500 P compact) | 500 | 77.0 | 13.84 | 13.84 | 13.84 (0.60) | 13.84 | 20.45 (21.9) | 9.82 | 1.0 / 1.0 |

Check: 26 of 26 levels reproduce configurations.csv's rate within 0.02 cm3/h + 0.2 %.
