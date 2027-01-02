# The chamber window: Edmund #29-608 (decision 21)

**Sterling's choice (Dec 31): the window is Edmund #29-608** (`W-29608`), a Ø100 x 5 mm Corning 7980 fused silica
window, λ/10, with Edmund's YAG-BBAR coat. It is on **HOLD** on the Jan 4 list until Edmund confirms in writing that
the coat takes our beam. Edmund's page gives the coat's damage threshold only for pulses (5 J/cm² at 532 nm, 10 ns),
and nothing for a continuous beam at 1,070 nm.

## The beam at the window

The window sits on the Wiegmann lid, its lower face 170.0 mm above the powder plane (the lid's top at 168.0 mm, from the
maker's STEP, plus the window ring's 2 mm seat). The beam converges from the lens to the focus on the powder plane. At
height h its 1/e² diameter is the collimated beam's diameter times h / 254.4 mm (the f-theta's EFL), with the 1 mm cover
slide below counted at t/n. This is the same rule as `process/README.md`. [`beam_at_window.py`](beam_at_window.py)
computes it, and [`out/beam_at_window.json`](out/beam_at_window.json) holds the numbers.

At 400 W, 1,070 nm, continuous, with the model's 5.0 mm collimated beam:

| Face | Height | Beam (1/e²) | Peak | Mean over the 1/e² circle | Linear (P / 2w) |
|---|---:|---:|---:|---:|---:|
| Lower (inside the box) | 170.0 mm | 3.32 mm | **9.2 kW/cm²** | 4.6 kW/cm² | 1.2 kW/cm |
| Upper | 175.0 mm | 3.40 mm | 8.8 kW/cm² | 4.4 kW/cm² | 1.2 kW/cm |

If the collimated beam is 4.5 mm rather than 5.0, the lower face gets 11.4 kW/cm² peak (3.0 mm beam). At 5.5 mm it
gets 7.6 kW/cm². The Saginaw box put the window 18 mm lower, at 152 mm, which gave the 11.4 kW/cm² in
`process/README.md`. The Wiegmann's higher lid lowers the figure.

The beam dwells: a parked beam, or a slow scan over a small part, holds the full 400 W on one spot of the window for
seconds to minutes. A build lasts hours.

## The question for Edmund (a draft for Sterling to send)

> We would like to order #29-608 (100 mm dia., 5 mm thick, YAG-BBAR λ/10 fused silica window) as the process window of
> a laser powder bed fusion machine. The laser is a 1,070 nm fiber laser, continuous wave (not pulsed), up to 400 W,
> single mode. At the window the beam is about 3.3 mm across (1/e²), so the window sees about 9 kW/cm² peak (4.6 kW/cm²
> averaged over the 1/e² diameter), or 1.2 kW/cm linear power density. The beam may dwell on one spot for minutes, and
> a build runs for hours. The window's inner face is in argon over the melt pool, behind a cover slide. Is the YAG-BBAR
> coat rated for this? If so, what is its CW damage threshold at 1,064 to 1,070 nm, and what does it absorb at 1,070 nm?
> If not, which stock window of this size would you recommend?

This has not been sent. The list only says what it waits on.

## Stock, price and when to order

Read on Jan 1 through the lab's browser rig ([`../jan4-final/reads/jan1.csv`](../jan4-final/reads/jan1.csv)):

| Line | Edmund # | Coat | Stock | Price | Status |
|---|---|---|---|---:|---|
| `W-29608` | 29-608 | YAG-BBAR, 500 to 1,100 nm | 5 in stock | $920.00 | **HOLD**: Edmund's confirmation |
| `L020` | 29-605 | NIR I, 600 to 1,050 nm | 1 in stock (the last) | $905.00 | ONLY IF: the first fallback |
| `L227` | 29-606 | NIR II | "Contact Us", no count or date (as since Dec 28) | $905.00 | ONLY IF: only with a date by Jan 22 |

- **Order it the day Edmund confirms.** It is needed by Jan 25 for full power (S2b). **Jan 12 is the last day** that
  still lands it by then (nine working days, the builder's rule for sellers outside the next-day group).
- Edmund had 5 on Jan 1. If it sells out while we wait, the last #29-605 (`L020`) is the fallback.
- **The cap counts one window**: `W-29608`, $920, in the held total. `L020` left `cap.json`'s `only_if_in`, so neither
  fallback is counted. The uncoated #17-561 cut now saves $325 against #29-608 and is still not recommended.
