# R16 result: hurrySCAN 25 speed limits at f = 254.4 mm

All numbers come from `recompute.py` (output in `out.txt`).

## Short answer (low / expected / high)

| Quantity | Low | Expected | High |
|---|---|---|---|
| Rated marking speed at 254.4 mm (datasheet 0.8 m/s at 160 mm, scaled by f) | 1.27 | 1.27 m/s | 1.27 |
| Rated positioning speed at 254.4 mm | 7.95 | 7.95 m/s | 7.95 |
| Tracking error (angular, independent of f) | | 0.50 ms | |
| Steady-state lag at 1.25 m/s (v x tracking error) | | 0.63 mm | |
| Effective linear acceleration at f = 254.4 (my estimate, see below) | 1,400 | 3,500 | 7,000 m/s^2 |
| Per-vector overhead (my assumption, see below) | 0.4 | 0.8 | 1.5 ms |
| Overhead fraction of vector time, 13 mm at 1.25 m/s (10.4 ms mark) | 3.7 % | 7.1 % | 12.6 % |
| Overhead fraction, 104 mm at 1.25 m/s (83.2 ms mark) | 0.5 % | 1.0 % | 1.8 % |
| Layer time, fully hatched 104 x 45 mm, 0.1 mm hatch, 13 mm vectors, 1.25 m/s | 38.9 s | 40.3 s | 42.8 s |
| Same at 1.0 m/s / 0.8 m/s | 48 / 60 s | 50 / 61 s | 52 / 64 s |

Verdict: 1.25 m/s is at the head's rated marking speed once scaled to 254.4 mm (1.27 m/s), with about 2 % margin. It is
feasible for long, straight hatch vectors, but it is at the edge of what SCANLAB specifies for good writing quality. Hold
it as the target, not as a certainty, and verify on the real head.

## Datasheet (question 1)

Source: SCANLAB hurry_SCAN 25 technical data page, https://www.scanlab.de/ja/print-product/609 (opened; values read
from the technical-data table):

- Aperture 25 mm. Tracking error 0.50 ms.
- Step response, full angle, settling to 1/1000 of full scale: 0.90 ms for 1 % of full scale, 3.20 ms for 10 %.
- Marking speed 0.8 m/s and positioning speed 5.0 m/s, both at f = 160 mm. "Good writing quality" is quoted at
  f = 163 mm.
- Fixed-angle step (10 mrad, 100 mrad, +-450 urad band) has headings but no times on the page.
- I could not open the current brochure PDF (the PDF fetch returned binary), so the "good writing speed" figure itself
  is not verified. The hurry_SCAN 25 is not in the 2025-26 series pages (only 20, 30, II 7, III), so this is a legacy
  datasheet. A 2003 unit may differ from the current datasheet.

Scaling: tracking error and step times are angular (time) specs, so they don't change with f. Speeds are angular rates
times f: 5.0 rad/s optical x 0.2544 m = 1.27 m/s marking, 7.95 m/s positioning. The same angular step is 1.59 times
longer in mm.

## Assumptions and how I bounded them

1. **Full-scale optical angle** is not on the page I could open. I assumed 0.70 rad total (+-0.35 rad, from the 2.8 urad /
   +-0.36 rad footnote example); bounded 0.25 to 0.72 rad. At f = 254.4, 10 % of full scale is then about 17.8 mm (6.4
   mm at the low bound). Only the acceleration estimate uses it.
2. **Acceleration** is not specified. I treated the 10 % step time (3.2 ms) as a triangular accel/decel profile, which
   ignores settling and so gives an upper bound (about 7,000 m/s^2 at f). Expected is half of that, low is one fifth. The
   1 % and 10 % times (ratio 3.6 vs 3.16 for a pure square-root law) show the 1 % step is settling-limited, so the
   expected value is plausible but unproven.
3. **Overhead per vector** (jump to the next line 0.1 mm away, direction reversal, laser on/off, mark and polygon delays)
   has no datasheet number; the RTC4 delays are user-set. I took 0.4 / 0.8 / 1.5 ms, anchored on 0.5 ms tracking error
   plus settling for a tiny hop and tens-of-microseconds laser delays. This is the weakest input. Skywriting can trade
   some of it for a lead-in/out run of a few tracking-error times (a few mm of extra travel at 1.25 m/s) but needs the
   laser-off handling to be tuned; I did not model it.
4. **Layer geometry:** a fully filled 104 x 45 mm field (46,800 mm of hatch); real parts have less. Layer times scale with
   the fill area. Recoat time excluded.
5. RTC4 / XY2-100: 16-bit positions at 100 kHz, which is about 12.5 um per update at 1.25 m/s and about 2.8 um angular
   resolution at f (from memory, unverified); not limiting.

## Question 2: what limits it

- Not the positioning speed (7.95 m/s) and not the steady scan itself: constant-velocity vectors follow the command with
  a fixed lag of v x 0.5 ms = 0.63 mm at 1.25 m/s, which the RTC mark/jump delays compensate.
- The limit is the "marking speed" rating (0.8 m/s at 160 mm, a quality-of-text-writing figure, scaled to 1.27 m/s) plus
  turnarounds: acceleration and the 0.5 ms lag decide how cleanly the ends form. Ramp distance at 1.25 m/s is 0.11 / 0.23 /
  0.56 mm (high / expected / low acceleration).
- The delay mismatch matters at the ends: 100 us of error is 0.125 mm of misplaced start or end.

## Question 3: time per vector

Overhead of 0.4 / 0.8 / 1.5 ms per vector against 10.4 ms marking time at 13 mm is 3.7 / 7.1 / 12.6 % of vector time
(about 1.6 to 5 s of a ~40 s layer, 3,600 vectors). For 104 mm vectors (83.2 ms) it is 0.5 / 1.0 / 1.8 %. So 13 mm vectors
cost 7 times the relative overhead; layer time 40.3 s vs 37.8 s (expected).

## Question 4: slower head

- Energy at vector ends: acceleration ramps shorten at lower speed (0.14 mm at 1.0 m/s, 0.09 mm at 0.8 m/s, expected
  acceleration), so end over-dosing per vector is a smaller fraction. At 1.25 m/s with the laser on through the ramps, the
  excess is about 1.7 / 3.5 / 8.6 % of a 13 mm vector's energy (high / expected / low acceleration), concentrated in the
  first 0.2 to 0.6 mm at each end.
- Line energy P/v at fixed power rises 1.25 times at 1.0 m/s and 1.56 times at 0.8 m/s. Holding P/v needs power x 0.80 or
  x 0.64 (if the laser has the turndown). Volumetric energy at fixed layer and hatch scales the same way.
- Build time (scan part): about 50 s per layer at 1.0 m/s and 61 s at 0.8 m/s versus 40 s at 1.25 m/s, so +24 % and +52 %.
  Using 104 mm vectors saves only about 2.5 s at 1.25 m/s.

## Decision thresholds

- If the real head can't hold hatch quality at 1.25 m/s (end beading, lag-related misregistration of more than about 0.1
  mm), fall back to 1.0 m/s (+24 % scan time) with power x 0.8, and a faster head is not needed unless the process window
  requires more than the 7 to 8 m/s class of speeds, which it does not.
- A faster head (current hurry_SCAN III 14 is rated 2.0 m/s at 160 mm = 3.2 m/s at 254.4, 0.18 ms tracking error, per
  https://www.scanlab.de/en/print-product/615, but it has a 14 mm aperture, a limit for spot size/power) matters if
  per-vector overhead exceeds about 1.5 ms (more than 12 % of 13 mm vectors) or 1.25 m/s fails on the old head.
- Test to run: write 13 mm lines at 0.8, 1.0, 1.25 m/s and measure the end positions and widths.
