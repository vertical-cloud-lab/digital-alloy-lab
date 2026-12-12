# First-build ladder at 300 W: five AlSi10Mg density cubes on the Ø40 plate

Made by [`first_build.py`](../first_build.py) with the process model as in [`process_pareto.py`](../process_pareto.py) (calibrated Eagar-Tsai, King <= 22.5, Tang <= 0.45, hatch >= 50 um, 30 um layers, plate 200 C, optics as drawn 0.87). Defocus is from the f = 254.4 focus (Rayleigh range 3.9 mm); either side of focus gives the same spot. Put the focus above the powder (the plate farther from the lens): a stalled beam then reaches the deck and floor 52.7 mm down wider, at 0.86 times the irradiance the safety run screened (focus on the powder); with the focus 4 mm below the powder it would be 1.17 times.

| Cube | Spot (um) | Defocus (mm) | Power at the powder / at the laser (W) | Speed (m/s) | Hatch (um) | Pool W x D (um), D/W | King | E_v (J/mm3) | Rate (cm3/h) | Why |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---|
| A (10 mm) | 76.2 | 0.0 | 258.3 / 297.0 | 1.25 | 101 | 178 x 84, 0.47 | 22.5 | 68.1 | 13.66 | the model's in-focus set: the baseline the keyhole question is about |
| B (10 mm) | 110.0 | 4.03 | 260.9 / 300.0 | 1.25 | 104 | 185 x 81, 0.44 | 13.1 | 67.1 | 13.99 | Edison's single change: defocus to about 110 um, full power |
| C (10 mm) | 110.0 | 4.03 | 235.0 / 270.2 | 1.25 | 94 | 175 x 75, 0.43 | 11.8 | 66.4 | 12.74 | the same spot 10 % lower in power: the window's middle, not its top |
| D (5 mm) | 150.0 | 6.57 | 260.9 / 300.0 | 1.25 | 107 | 196 x 76, 0.39 | 8.2 | 65.3 | 14.38 | IPG's 2.5 mm collimator spot (152 um) made by defocus: the largest useful spot |
| E (5 mm) | 76.2 | 0.0 | 215.0 / 247.2 | 1.25 | 85 | 160 x 74, 0.46 | 18.7 | 67.1 | 11.53 | in focus at King ~19: further from keyhole, slower, a density reference |

Read the cubes' density (Archimedes, then one section each) before the bars: if B and D are as dense as A or denser, run the bars defocused.

## Model check: published dense AlSi10Mg sets on the same scales

Speeds and hatches of the published rows are Edison's values derived from the reported energy densities ([`edison/answer.md`](../edison/answer.md), table 1), so approximate; the plate temperature was not reported.

| Set | P (W) | Spot (um) | v (m/s) | Hatch (um) | Layer (um) | E_v (J/mm3) | King | Tang at 35 C / 200 C |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Zavala-Arredondo 2019 (compiled), near-full density | 195 | 100 | 0.696 | 175 | 30 | 53.4 | 15.2 | 1.66 / 1.03 |
| Zavala-Arredondo 2019 (compiled), near-full density | 175 | 150 | 1.029 | 94 | 31 | 58.4 | 6.1 | 1.13 / 0.59 |
| Zavala-Arredondo 2019 (compiled), defect-free | 250 | 200 | 0.5 | 152 | 50 | 65.8 | 8.1 | 1.08 / 0.60 |
| this run: cube A, in focus | 258 | 76 | 1.25 | 101 | 30 | 68.2 | 22.5 | 0.71 / 0.45 |
| this run: cube B, 110 um | 261 | 110 | 1.25 | 104 | 30 | 66.9 | 13.1 | 0.70 / 0.45 |

The published dense sets sit at King 6-15. The in-focus set's 22.5 is above them; the 110 um set's 13.1 is inside them. Their Tang sums on a cold plate (1.1-1.7) say this model's lack-of-fusion rule is conservative, or that the derived hatches are wide.
