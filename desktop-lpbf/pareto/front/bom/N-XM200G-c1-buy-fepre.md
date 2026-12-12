# N-XM200G-c1-buy-fepre

- Function score 0.853; weeks 12.7 / 16.9 / 28.6 (first print 2027-03-19 / 2027-04-19 / 2027-07-08, first build on the machine after the field evaluation); all-in $119,064 / $143,648 / $196,089
- Safety: pass

## The levels

- **family**: new Xact Metal XM200G (1 x 200 W), US (Xact Metal / resellers (US maker)) (datasheet; origin/claude/pareto-commercial-20261212 at 16038c8a: desktop-lpbf/pareto/commercial/options.csv N-XM200G)
- **field_eval**: field evaluation booked during procurement for the week after assembly (estimate; desktop-lpbf/pareto/safety/gate.py, options.csv (claude/pareto-safety-20261212) NEED_WEEKS FIELD_EVAL_PREBOOKED 0.5/1.5/5 weeks; SAF-FIELD-EVAL $2,000/$4,000/$8,000)
- **site**: Class D extinguisher and room O2 monitor bought (S3, S4) (quote; desktop-lpbf/fast-track/parts.csv S3, S4)
- **handling**: glove bag (AtmosBag) (quote; lean/prices.csv glove_bag)
- **cylinder**: wall bracket and chain (estimate; lean README cut path)
- **pump**: sample pump for the trace analyzer (G8) (quote; desktop-lpbf/fast-track/parts.csv G8)
- **crew**: one person on each assembly day (estimate; desktop-lpbf/fast-track/lean/README.md)

## The all-in lines (low / expected / high)

| Line | Low | Expected | High | Note |
|---|---:|---:|---:|---|
| Machine all-in (commercial run: machine, freight, duty, install, software, S3, S4, electrical, tax, contingency, BYU hours) | $114,405 | $134,401 | $169,852 | origin/claude/pareto-commercial-20261212 at 16038c8a: desktop-lpbf/pareto/commercial/options.csv N-XM200G |
| Safety gate's fixes (SAF-SIGNS, SAF-O2-STROBE), with tax and shipping | $307 | $313 | $326 | desktop-lpbf/pareto/safety/options.csv (merged) |
| Safety gate's baseline items the lean FT-1 doesn't list (SAF-SAND, SAF-BOND, SAF-BAGOUT, SAF-RESP, SAF-FR, SAF-EXHAUST-RUN), with tax and shipping | $1,429 | $2,093 | $3,526 | desktop-lpbf/pareto/safety/options.csv (merged) |
| Field evaluation by an approved agency (SAF-FIELD-EVAL), estimate | $2,500 | $6,000 | $20,000 | desktop-lpbf/pareto/safety/options.csv (merged); IFC 2024 319.3.2 |
| Contingency on the added rows, 10 % | $424 | $841 | $2,385 |  |

## BYU-side work

- Assembly, commissioning, orders and hand work: 17 / 17 / 17 h at $30/h
- BYU shop: 0.0 / 0.0 / 0.0 h at $65/h

## Function sub-scores

- coupon: 1.00 (sub-size E8 bars flat (9 FT-1T3 blanks a build; commercial run's bars.py))
- process: 0.70 (data sheet: 200 W)
- shear: 0.80 (estimate: a commercial machine's own gas, recoater and frame (not stated))
- sheet: 0.80 (estimate: a commercial machine's own gas, recoater and frame (not stated))
- fume: 0.80 (estimate: a commercial machine's own gas, recoater and frame (not stated))
- layer: 0.80 (estimate: a commercial machine's own gas, recoater and frame (not stated))
- frame: 0.90 (estimate: a commercial machine's own gas, recoater and frame (not stated))
- o2: 0.90 (maker's O2 spec: not published ppm)

Lines with vendor, status and source: [`N-XM200G-c1-buy-fepre.csv`](N-XM200G-c1-buy-fepre.csv)
