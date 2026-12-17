# R10: atomizer yield in 15-63 um (result)

**Source limitation.** The web tools failed in this session (WebSearch returned an API error; WebFetch got a 403), so I opened no
primary source. Every input below is **from memory, unverified**: Lang (1962) relation as given in the brief, Al-Si melt
surface tension ~0.80-0.90 N/m and density ~2350-2400 kg/m3 at 620-700 C, published ultrasonic-atomizer spreads (geometric
SD ~1.3-1.8), and the loss fractions (my own judgment, no citation). Treat this as a bounded estimate, not a verified recompute.
`recompute.py` prints every number.

## Short answer (mass fractions; d50 = k x Lang, k 1.0 / 0.75 / 0.5 for low / expected / high)

| Freq | Lang d (um) | 15-63 um low / exp / high | 20-63 um low / exp / high |
|---|---|---|---|
| 20 kHz | 96 | 0.24 / 0.37 / 0.82 | 0.23 / 0.37 / 0.82 |
| 35 kHz | 66 | 0.46 / 0.72 / 0.98 | 0.45 / 0.71 / 0.94 |
| 40 kHz | 60 | 0.52 / 0.79 / 0.98 | 0.50 / 0.77 / 0.91 |

Charge loss (skull, heel, splats, satellites/oxide): 45 / 30 / 15 % (low / expected / high). Powder in 20-63 um as a
fraction of the 300 g charge: 20 kHz 0.13 / 0.26 / 0.69; 35 kHz 0.25 / 0.50 / 0.80; 40 kHz 0.27 / 0.54 / 0.77.

**Runs per kg of 20-63 um (35 kHz):** 13.6 (low, 74 g/run) / 6.7 (expected, 149 g/run) / 4.2 (high, 239 g/run).
At 20 kHz the expected case gives ~78 g/run, so ~13 runs. At 40 kHz expected ~162 g/run, ~6 runs.

## Assumptions and bounds
- Lang: d = 0.34 (8 pi sigma / (rho f^2))^(1/3) gives 96 / 66 / 60 um at 20 / 35 / 40 kHz (sigma 0.85, rho 2380; sigma and
  rho ranges move it by under 3 um). Lang's law is for low-viscosity liquids on a film; for a melt dripped on a plate I
  assume the measured median is 0.5-1.0 x Lang (unverified; the lower end reflects reports that metal droplets come out
  smaller than Lang predicts). This k is the dominant uncertainty and I could not bound it from a measured Al PSD.
- Distribution: lognormal by mass, geometric SD 1.35-1.8 (ultrasonic atomizers are narrow compared with gas atomization;
  unverified). Fines below 20 um then matter little; the oversize tail above 63 um dominates the loss from the window.
- Losses: skull/heel in a small crucible, plus splats on the plate, satellites and oxide, 15-45 % of a 300 g charge. Judgment only.
- Frequency matters: at 20 kHz Lang's median is above 63 um, so most mass is oversize unless k is well below 1.

## Decision thresholds
- Own powder suffices for FT-1 (1 kg) if the real unit runs at 35-40 kHz and k <= ~0.75: about 6-7 runs. Plan for ~14
  runs (low case) as the budget limit.
- Buy commercial powder if a pilot run shows < ~25 % of the charge in 20-63 um (more than ~13 runs per kg), if the unit is
  20 kHz (d50 > 63 um unless k <= 0.6), or if build quality needs the oversize/fines tails inspected (sieving, flow, oxygen
  content, which are not covered here). A first 300 g pilot with sieving settles k and the loss directly; do that
  before committing days to a campaign.
