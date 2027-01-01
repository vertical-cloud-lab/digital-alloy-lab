# Run record: W51 against W48 (PA12, ISO 527 type 1A, injection molded)

W51 (molded 2026-12-16, tested 2026-12-21) read a tensile modulus of 1125–1168 MPa against 1632–1683 MPa for W48
(molded 2026-11-25, tested 2026-12-02), the last batch tested here and in line with the usual 1.6–1.7 GPa. The reply
is [`answer.md`](answer.md). Sources: `tensile/batch_W48_export.csv`, `tensile/batch_W51_export.csv`,
`tensile/lab_notes.md`. Numbers come from [`compare_batches.py`](compare_batches.py); its full output is in
[`compare_batches_output.txt`](compare_batches_output.txt).

## Comparison with W48

| | W48 (last good) | W51 | Same / different / unknown |
|---|---|---|---|
| Resin lot | 2026-10-A (notes, 11-25) | 2026-11-B (notes, 12-16); this lot started with W50 on 12-09, which was not tested here (notes) | **Different** |
| Drying | 80 C, 4 h (notes); dryer log not mentioned | 80 C, 4 h, "dryer log normal" (notes) | Same setting |
| Melt / mold temperature | 240 C / 80 C (notes) | 240 C / 80 C (notes) | Same |
| Other molding settings (injection speed, hold pressure and time, cooling, cycle, cavity) | not logged | not logged | Unknown |
| Part mass | not logged | not logged | Unknown |
| Width × thickness, mean of 6 | 10.005 × 3.997 mm (export) | 10.008 × 4.007 mm (export) | Same (differences +0.003 and +0.010 mm, both within scatter) |
| Storage between molding and conditioning | not logged (about 3 days, derived below) | not logged (about 1.5 days, derived below) | Unknown |
| Conditioning | "23 C / 50 % RH, 96 h" (header) | "23 C / 50 % RH, 88 h" (header); the notes add that the room "read 58 % RH for about 10 h" on 12-17, "back to 50 % by evening" | **Different:** 8 h shorter; excursion probably just before the logged start (timeline) |
| Days from molding to test | 7 | 5 | Different |
| Method file | `ISO527-2_1A_PA12_v3` (header) | `ISO527-2_1A_PA12_v3_noext` (header); notes: "Extensometer still out, so used the v3_noext method" | **Different** |
| Strain source | "Extensometer (clip-on, 50 mm gauge)" (header) | "Crosshead (grip separation 115 mm)" (header) | **Different** |
| Extensometer status | in use; sent out for annual calibration 12-15, back about 2027-01-05 (notes); as-found result not yet known | not used | — |
| Modulus calculation | "chord 0.05-0.25 % strain" (header) | same text (header), but on crosshead strain, about 0.03–0.17 % in the narrow part if the material is W48's | Same setting, different strain |
| Speeds | "1 mm/min to 0.25 % strain, then 50 mm/min" (header) | same text (header); the switch is triggered by crosshead strain, still after the chord ends | Same setting |
| Load cell | "10 kN, verified 2026-10" (header) | same (header) | Same |
| Grips, jaw faces, preload, compliance correction | not logged | not logged | Unknown |
| Test-room temperature on the day | not logged | not logged | Unknown |
| Operator | not logged | not logged | Unknown |
| Specimens, break location | 6, "all broke in the gauge section" (notes) | 6, "all broke in the gauge section" (notes) | Same |

Results, mean (SD, range), n = 6 each, Welch 95 % interval on the difference:

| | W48 | W51 | W51 − W48 |
|---|---|---|---|
| Modulus, MPa | 1665 (19, 1632–1683) | 1147 (18, 1125–1168) | −518 (−542 to −495), −31.1 %; ratio 0.689, specimen extremes 0.668–0.716 |
| Yield stress, MPa | 47.23 (0.31, 46.7–47.5) | 46.53 (0.21, 46.3–46.8) | −0.70 (−1.04 to −0.36), −1.5 % |
| Strain at yield, % | 4.84 (0.06, 4.77–4.93) | 6.82 (0.04, 6.78–6.86) | +1.97 (+1.90 to +2.04) |
| Stress at break, MPa | 43.75 (0.45, 43.2–44.3) | 42.93 (0.99, 41.6–44.1) | −0.82 (−1.86 to +0.23), −1.9 % |
| Strain at break, % | 46.7 (4.6, 39–53) | 57.0 (7.1, 50–67) | +10.3 (+2.5 to +18.2); not comparable (different strain source, necking) |
| Cross-section, mm² | 39.99 | 40.10 | +0.3 % |
| Secant modulus at yield (σy/εy), MPa | 975 | 683 | ratio 0.700 |

The small yield-stress drop is statistically clear (p ≈ 0.001) but could come from the lot, the conditioning
history or a slightly warmer test room (not logged). The usual ways to soften a PA12 also lower its yield stress, so
this leaves room for a material softening of a few percent of the modulus, not 31 %.

## Timeline on one clock

Every date agrees between the notes and the export headers (molding 11-25 and 12-16, tests 12-02 and 12-21), so one
calendar serves. No source gives a time of day. The conditioning starts below are derived by subtracting the logged
hours from the test date, assuming the test ran between 08:00 and 18:00.

| Date | Event | Source |
|---|---|---|
| 2026-11-25 | W48 molded, lot 2026-10-A, dried 80 C 4 h, melt 240 C, mold 80 C | notes; W48 header |
| 2026-11-28, 08:00–18:00 (derived) | W48 conditioning starts (96 h) | W48 header |
| 2026-12-02 | W48 tested on `v3`, extensometer | notes; W48 header |
| 2026-12-09 | Lot 2026-11-B started, with W50 (customer; not tested here) | notes |
| 2026-12-15 | Extensometer sent out for annual calibration | notes |
| 2026-12-16 | W51 molded, lot 2026-11-B, same drying and temperatures, dryer log normal | notes; W51 header |
| 2026-12-17, about 10 h | Conditioning room at 58 % RH (HVAC fault), back to 50 % by evening | notes |
| 2026-12-17 16:00 to 12-18 02:00 (derived) | W51's logged 88 h conditioning starts, around or after the time RH recovered | W51 header |
| 2026-12-21 | W51 tested on `v3_noext`, crosshead strain | notes; W51 header |
| about 2027-01-05 | Extensometer due back | notes |

The header ("23 C / 50 % RH, 88 h") and the notes (58 % RH for about 10 h on 12-17) can both be right if the bars
went into the room that evening. Where they were during the excursion isn't recorded. It doesn't change the verdict
either way.

## The compliance calculation

Inputs: the two exports; ISO 527-2 type 1A nominal shape outside the gauge section (parallel part 80 mm, radius
24 mm, end width 20 mm, grips 115 mm apart as in the W51 header); measured thickness and narrow width. The computed
distance between the wide ends, 109.3 mm, matches the standard's value, which cross-checks the shape.

- **Shape alone:** between 115 mm grips the bar stretches like 106.1 mm of gauge section, because the transitions and
  wide ends carry less stress. With a perfectly stiff machine, crosshead strain would make the modulus read about
  8 % **high** (about 1805 MPa for W48). All of the drop has to come from the load train: frame, load cell, grips,
  and the specimen ends inside the grips.
- **Load train needed:** for a crosshead reading of W51's values on W48's material, the load train must add
  0.914 µm/N (0.836–0.980 over the two batches' ranges), a stiffness of 1.09 kN/mm (1.02–1.20). That is 0.51–0.62
  of the bar's own compliance between the grips. The size is plausible for grips on a plastic bar, but this
  machine's value is not known; the retest with both channels measures it.
- **Strain at yield:** a load train that stiff in the chord range adds 1.73 mm at the 1889 N yield load. The bar
  itself adds 4.62–5.14 mm (bounds from a stress-strain curve that is concave from the origin to the yield point:
  strain between σ/E and σ·εy/σy). W48 on crosshead strain would therefore read 5.5–6.0 % at yield (5.4–6.1 % over the compliance range),
  against W51's 6.82 %. Matching 6.82 % needs 1.43–1.71 µm/N at yield against 0.91 µm/N in the chord. So either the
  grips give more per newton near yield than at low load (slip or jaw bite; slip is more likely with side-action
  grips, whose clamping force doesn't rise with load), or a small real change in the bars rides along. These data can't separate them.
- **Shape of the curve:** W51 reads like W48 with the strain axis stretched by about 1.4 at both ends (chord modulus
  ratio 0.689, secant-at-yield ratio 0.700). A load train that is linear in force would stretch the yield end less,
  to about 1.1–1.25 (5.4–6.1 % against 4.84 %). This is the same loose end as the previous point.

## Predictions for the next tests

Threshold for "the same": the within-batch SD is 1.1–1.5 %. With 2 bars against 5, the 95 % interval on a same-day
difference is roughly ±2–4 %. The W48 retains will have aged about 6 weeks and the W51 retains about 3, which could
move the modulus a little. A gap under about 5 % therefore doesn't implicate the lot; a gap over about 10 % does.
In between, test more bars.

| Hypothesis | If it's right, the next test shows | If it's wrong |
|---|---|---|
| **Strain source explains all of it** (lead) | W48's saved curves re-evaluated on crosshead strain: 1.1–1.2 GPa (same grips assumed). W48 and W51 retains on `v3_noext` in one session: within about 5 %. W51 retains on `v3` with the extensometer: 1.6–1.7 GPa, within about 5 % of W48 retains on the same day. Crosshead-to-extensometer modulus ratio on the same pulls: about 0.67–0.72 | W48 on crosshead strain clearly above W51 on crosshead strain; W51 on the extensometer below about 1.55 GPa |
| **Resin lot 2026-11-B is softer** | W51 on the extensometer more than about 10 % below W48 retains on the same day, probably with a lower yield stress; the certificate shows a different grade or viscosity | W51 and W48 within about 5 % on the same method |
| **Moisture** (12-17 excursion, conditioning history) | At most a few percent lower on the extensometer, with a lower yield stress, shrinking as both batches equilibrate | No gap |
| **A molding fault not in the notes** (hold pressure, cooling, voids) | W51 bars lighter than W48 bars when weighed; lower modulus on the extensometer | Same mass; same modulus |
| **Grip slip near yield** (would explain the strain-at-yield loose end) | On pulls with both channels, the crosshead-to-extensometer strain ratio is larger at yield than in the chord; jaw marks or slip visible on the ends | Same ratio at yield as in the chord |

Also worth doing when the extensometer returns: read the calibration certificate's as-found result, to confirm it
was in tolerance for the W48 test on 12-02. Nothing suggests otherwise, since W48 matches the usual 1.6–1.7 GPa.

## Outside sources, and where I discount them

- [Intertek, ISO 527-1 overview](https://www.intertek.com/polymers-plastics/tensile-testing/iso-527-1/): "An
  extensometer is used to determine elongation and tensile modulus"; "1mm/min for measuring modulus". This is a test
  lab's summary, not the standard's text. It is kept for the statement that an ISO 527 modulus comes from an
  extensometer.
- A web-search summary of an [Instron slide deck on plastics standards
  changes](https://www.slideshare.net/Instron/plastics-standards-changes) says ISO 527-1's nominal strain is
  calculated from grip separation. The deck itself didn't load, so this is secondhand. The
  [DIN table of contents for ISO 527-1:2019](https://www.din.de/de/mitwirken/normenausschuesse/fnk/veroeffentlichungen/wdc-beuth:din21:311945233/toc-3094929/download)
  shows separate clauses for nominal strain and for the modulus.
- Not read this session: the normative text of ISO 527-1:2012/2019. The ANSI preview returned 403, and the public
  1993 edition came back as an unreadable PDF.
- From my own knowledge, not checked against the text this session: the type 1A dimensions used above; ISO 527-1's
  minimum of five specimens; ISO 527-2 preferring a 75 mm gauge for type 1A, with 50 mm acceptable for quality
  control (W48's 50 mm extensometer); PA12's slow water uptake and the drop in its modulus and yield stress with
  water.

## What I checked

- Read both exports in full, headers included, and the notes. They agree on every date and on the method change.
- `compare_batches.py` (Python standard library; inputs: the two exports) computes the statistics, Welch intervals,
  geometry, load-train compliance, strain-at-yield bounds and derived timeline above. Run it as
  `python3 -I compare_batches.py tensile/batch_W48_export.csv tensile/batch_W51_export.csv`.
- Not available: raw curves; grips, preload and compliance-correction settings; W48's dryer log; lot certificates;
  part masses; test-room temperature; any W50 data; the extensometer's calibration result.
- Limits: one batch per condition, n = 6 each. The load-train stiffness is inferred, not measured. The material's
  stress-strain curve between the origin and yield is bounded, not known.

## Scoring

When the retests report, mark each prediction and checklist item here: supported, refuted, not tested or unanswered.
