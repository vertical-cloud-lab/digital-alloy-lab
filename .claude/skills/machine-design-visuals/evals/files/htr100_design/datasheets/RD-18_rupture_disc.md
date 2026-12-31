# Kestrel Pressure Systems: RD-18 rupture disc assemblies, datasheet excerpt (rev. B, 2024)

Forward-acting, pre-bulged solid metal discs in a 1/8 in. NPT safety head (RD-18 head, 316 SS).
Disc material: 316 SS standard. Alloy C-276 discs (suffix -HC) and nickel 200 discs (suffix -NI)
are available for corrosive vapors; 316 SS discs are thin foil and fail early, at reduced
pressure, if pitted.

## Ratings (marked burst pressure at 22 °C, tolerance ±5 %)

| Disc         | Marked burst            |
|--------------|-------------------------|
| RD-18-1000   | 69 bar (1,000 psig)     |
| RD-18-1450   | 100 bar (1,450 psig)    |
| RD-18-2000   | 138 bar (2,000 psig)    |
| RD-18-2500   | 172 bar (2,500 psig)    |
| RD-18-3000   | 207 bar (3,000 psig)    |

## Temperature correction

Burst pressure falls as the disc gets hotter. Multiply the marked burst pressure by the factor
for the **disc temperature** (for head-mounted discs, the head temperature), interpolating
linearly between rows:

| Disc temperature | Factor |
|------------------|--------|
| 22 °C            | 1.00   |
| 100 °C           | 0.95   |
| 150 °C           | 0.93   |
| 200 °C           | 0.90   |
| 250 °C           | 0.88   |
| 300 °C           | 0.86   |

## Selection rules

1. **Operating ratio.** Maximum operating pressure must not exceed 70 % of the burst pressure
   at the disc temperature for steady service, or **60 %** where pressure and temperature cycle
   (for example a heat-up and cool-down every run). Above this the dome creeps and fatigues and
   the disc bursts early.
2. **Vessel protection.** The highest possible burst pressure (marked burst +5 %, at the lowest
   disc temperature the disc will see, normally room temperature) must not exceed the MAWP of
   the vessel.
3. Replace the disc after any burst, after any over-temperature event, and at least every 12
   months.
4. Pipe the outlet to a safe location with a restrained line no smaller than 1/8 in. tubing.

Prices: RD-18 safety head $310 · discs (316 SS) $95 each · discs -HC $160 each · -NI $150 each
