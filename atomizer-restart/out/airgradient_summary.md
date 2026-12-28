# Room air in the atomizer enclosure, Nov 17 to Dec 28 2026 (`airgradient_check.py`)

Archive: `vertical-cloud-lab/byu-vcl@8b5e4f6e0b62feb09cf7bd4571009b616a0a0691, data/airgradient/CB-154`. Window from Nov 17 00:00 MST to the last reading.

| | 5-minute buckets: min / median / max | 1-minute readings (from Nov 18 04:43 UTC): min / median / max |
|---|---|---|
| Relative humidity (%) | 13.0 / 21.0 / 34.0 | 13.0 / 21.0 / 35.0 |
| Temperature (°C) | 24.2 / 25.1 / 27.6 | 24.0 / 25.1 / 27.7 |
| Dew point (°C, calculated) | -5.7 / 1.2 / 7.8 | -5.7 / 1.2 / 8.0 |

- 95 % of the 5-minute dew points are at or below 4.7 °C. The peak (7.8 °C, RH 34 %) is at 2026-11-19T22:55:00+00:00 (Nov 19, about 16:00 MST), a 10-minute blip with a 1.5 °C dip in temperature. RH was 30 % or more for 3.5 h in all.
- Dropouts: the 5-minute record has 0 gaps; the longest gap in the 1-minute record is 13.1 min.
- Fine dust: median PM2.5 0.1 µg/m³ (optical sensor; it doesn't see lint or fibers).
- Daily temperature swing: median 1.2 °C from Oct 1 to Nov 13, 0.7 °C from Nov 21 (no atomizer runs since Nov 13).

WiFi signal steps (12 dB or more):

| UTC | MST | dBm | T (°C) | RH (%) | CO2 (ppm) |
|---|---|---|---|---|---|
| 2026-11-21T12:06 | Sat Nov 21 05:06 | -54 → -80 | 25.5 | 22 | 428 |
| 2026-11-23T21:19 | Mon Nov 23 14:19 | -85 → -55 | 25.4 | 20 | 523 |
| 2026-12-11T06:07 | Thu Dec 10 23:07 | -54 → -81 | 25.4 | 22 | 507 |
| 2026-12-11T22:34 | Fri Dec 11 15:34 | -83 → -54 | 25.2 | 20 | 507 |
| 2026-12-23T08:55 | Wed Dec 23 01:55 | -60 → -77 | 25.0 | 16 | 413 |
| 2026-12-23T09:00 | Wed Dec 23 02:00 | -77 → -62 | 24.6 | 16 | 413 |

Monthly medians of the daily means (the monitor was in the room until Sep 29, then in the enclosure):

| Month | Days | RH (%) | Dew point (°C) |
|---|---|---|---|
| 2026-02 | 24 | 25 | 0.4 |
| 2026-03 | 31 | 26 | 1.1 |
| 2026-04 | 30 | 26 | 1.2 |
| 2026-05 | 31 | 26 | 1.8 |
| 2026-06 | 30 | 31 | 4.5 |
| 2026-07 | 31 | 48 | 10.9 |
| 2026-08 | 11 | 37 | 7.2 |
| 2026-09 | 16 | 42 | 9.0 |
| 2026-10 | 31 | 25 | 5.6 |
| 2026-11 | 30 | 23 | 3.6 |
| 2026-12 | 27 | 19 | -0.2 |
