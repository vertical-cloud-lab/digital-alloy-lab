# Hours per machine and state (`route.py`)

Expected hours by the state that first needs the piece; the last columns are FT-1's path (S1 to FT-1) and every piece, low / expected / high. Machine rows are set-ups plus cutting; "hand" is bench work (taps, deburring, potting, rivets, bonding, and for a flat-vendor piece its drawing, receiving and hand work, from `../flat/out/hours_flat.csv`); "CAM" is programming at a desk, the fab model's allowance for writing it fresh (most mill programs are already posted in `../fab/gcode/`). Printer rows are unattended printer time.

## Recommended

| Machine | S1 | S2 | FT-0 | FT-1 | FT-1T3 | FT-1V | To FT-1 (S1-FT-1) | All pieces (low / expected / high) | Pieces |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ST-25Y | 0.0 | 4.9 | 14.5 | 0.0 | 14.1 | 10.6 | 19.3 | 24.6 / 44.0 / 70.3 | 21 |
| VF-4 | 0.0 | 4.9 | 2.7 | 0.0 | 0.0 | 15.9 | 7.5 | 13.6 / 23.5 / 32.2 | 10 |
| DM-1 | 6.4 | 1.7 | 2.6 | 3.5 | 14.7 | 3.9 | 14.2 | 14.2 / 32.8 / 52.7 | 14 |
| Pro 404 | 0.0 | 0.0 | 0.0 | 0.0 | 1.2 | 0.0 | 0.0 | 0.8 / 1.2 / 1.6 | 2 |
| H2D | 5.2 | 0.0 | 2.5 | 0.0 | 0.0 | 0.0 | 7.7 | 4.9 / 7.7 / 10.8 | 4 |
| hand | 7.4 | 4.6 | 11.7 | 7.3 | 14.4 | 7.2 | 31.1 | 43.3 / 52.7 / 68.8 | 55 |
| CAM | 6.5 | 10.5 | 13.8 | 5.0 | 29.0 | 25.3 | 35.8 | 44.3 / 90.1 / 140.1 | - |
| **people and machines** (not the printers) | 20.3 | 26.6 | 45.4 | 15.8 | 73.3 | 62.9 | 108.0 | 140.6 / 244.3 / 365.7 | |

Outside cutting in this mix (the BYU-built study's best quotes, low end): $938 over 30 pieces, plus MK-24's wire EDM and the anodizing in both mixes.

## All here

| Machine | S1 | S2 | FT-0 | FT-1 | FT-1T3 | FT-1V | To FT-1 (S1-FT-1) | All pieces (low / expected / high) | Pieces |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ST-25Y | 0.0 | 4.9 | 14.5 | 0.0 | 14.1 | 10.6 | 19.3 | 24.6 / 44.0 / 70.3 | 21 |
| VF-4 | 13.0 | 4.9 | 2.7 | 2.7 | 0.0 | 15.9 | 23.2 | 19.6 / 39.2 / 52.8 | 15 |
| DM-1 | 10.3 | 4.6 | 10.6 | 12.1 | 24.1 | 3.9 | 37.6 | 28.7 / 65.6 / 100.4 | 32 |
| Pro 404 | 0.0 | 0.0 | 0.0 | 0.0 | 1.2 | 0.0 | 0.0 | 0.8 / 1.2 / 1.6 | 2 |
| H2D | 5.2 | 0.0 | 2.5 | 0.0 | 0.0 | 0.0 | 7.7 | 4.9 / 7.7 / 10.8 | 4 |
| hand | 3.2 | 3.0 | 7.4 | 3.2 | 9.9 | 7.2 | 16.8 | 21.4 / 33.9 / 49.9 | 55 |
| CAM | 19.5 | 14.1 | 21.4 | 15.7 | 38.9 | 25.3 | 70.8 | 64.0 / 134.9 / 203.4 | - |
| **people and machines** (not the printers) | 46.0 | 31.4 | 56.6 | 33.7 | 88.1 | 62.9 | 167.7 | 159.0 / 318.7 / 478.4 | |

Outside cutting in this mix (the BYU-built study's best quotes, low end): $86 over 7 pieces, plus MK-24's wire EDM and the anodizing in both mixes.

