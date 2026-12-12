# U-SLM125HL-DE-ocean-c1-buy-fepre

- Function score 0.900; weeks 8.4 / 15.1 / 30.3 (first print 2027-02-17 / 2027-04-06 / 2027-07-21, first build on the machine after the field evaluation); all-in $93,119 / $134,375 / $193,610
- Safety: pass

## The levels

- **family**: used SLM Solutions (Nikon SLM) SLM 125 HL (2016, 6,250 h), DE, 2016 (dealer on Machineseeker (Gueglingen, Germany)) (datasheet; origin/claude/pareto-commercial-20261212 at f57fc923: desktop-lpbf/pareto/commercial/options.csv U-SLM125HL-DE-ocean)
- **field_eval**: field evaluation booked during procurement for the week after assembly (estimate; desktop-lpbf/pareto/safety/gate.py, options.csv (claude/pareto-safety-20261212) NEED_WEEKS FIELD_EVAL_PREBOOKED 0.5/1.5/5 weeks; SAF-FIELD-EVAL $2,000/$4,000/$8,000)
- **site**: Class D extinguisher and room O2 monitor bought (S3, S4) (quote; desktop-lpbf/fast-track/parts.csv S3, S4)
- **handling**: glove bag (AtmosBag) (quote; lean/prices.csv glove_bag)
- **cylinder**: wall bracket and chain (estimate; lean README cut path)
- **pump**: sample pump for the trace analyzer (G8) (quote; desktop-lpbf/fast-track/parts.csv G8)
- **crew**: one person on each assembly day (estimate; desktop-lpbf/fast-track/lean/README.md)

## The all-in lines (low / expected / high)

| Line | Low | Expected | High | Note |
|---|---:|---:|---:|---|
| Machine all-in (commercial run: machine, freight, duty, install, software, S3, S4, electrical, tax, contingency, BYU hours) | $89,921 | $128,473 | $182,681 | origin/claude/pareto-commercial-20261212 at f57fc923: desktop-lpbf/pareto/commercial/options.csv U-SLM125HL-DE-ocean |
| Safety gate's fixes (SAF-SIGNS, SAF-O2-STROBE), with tax and shipping | $136 | $185 | $284 | desktop-lpbf/pareto/safety/options.csv (merged) |
| Safety gate's baseline items the lean FT-1 doesn't list (SAF-SAND, SAF-BOND, SAF-BAGOUT, SAF-RESP, SAF-FR), with tax and shipping | $771 | $1,180 | $1,651 | desktop-lpbf/pareto/safety/options.csv (merged) |
| Field evaluation by an approved agency (SAF-FIELD-EVAL), estimate | $2,000 | $4,000 | $8,000 | desktop-lpbf/pareto/safety/options.csv (merged); IFC 2024 319.3.2 |
| Contingency on the added rows, 10 % | $291 | $537 | $994 |  |

## BYU-side work

- Assembly, commissioning, orders and hand work: 15 / 15 / 15 h at $30/h
- BYU shop: 0.0 / 0.0 / 0.0 h at $65/h

## Function sub-scores

- coupon: 1.00 (sub-size E8 bars flat (7 FT-1T3 blanks a build; commercial run's bars.py))
- process: 1.00 (data sheet: 400 W)
- shear: 0.80 (estimate: a commercial machine's own gas, recoater and frame (not stated))
- sheet: 0.80 (estimate: a commercial machine's own gas, recoater and frame (not stated))
- fume: 0.80 (estimate: a commercial machine's own gas, recoater and frame (not stated))
- layer: 0.80 (estimate: a commercial machine's own gas, recoater and frame (not stated))
- frame: 0.90 (estimate: a commercial machine's own gas, recoater and frame (not stated))
- o2: 0.90 (maker's O2 spec: not published ppm)

Lines with vendor, status and source: [`U-SLM125HL-DE-ocean-c1-buy-fepre.csv`](U-SLM125HL-DE-ocean-c1-buy-fepre.csv)
