# Pareto study: controls and electrical from bought parts, on CB 154's 120 V circuits

Issue [#392](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/392), for PR #294. Rows: [`options.csv`](options.csv)
(`area = electrical` for circuits and supplies, `area = controls` for the rest). **First push (07:20Z); the hardware
reads, software and hours are still being worked on. This file will be rewritten as each stage lands.**

## Answer so far

1. **The YLR-300-AC fits an existing 20 A circuit by itself** (8.8 A at 120 V against 16 A continuous), but the rest
   of the machine can't share that circuit (19.8 A held, 22.8 A at warm-up). So the machine needs **two 20 A
   circuits**. The plan that passes the safety gate with the least new work
   ([`EL-CIRC-A-PC`](options.csv)): the laser, PC and monitor on **1PA-12** (12.8 A), if Facilities confirms the
   Mastrex MX120 isn't coming, and the cabinet on **one new single-pole 20 A circuit** (12.9 A by nameplate). **No
   new circuit** is possible only if 1PA-3,5 (208 V, planned for the atomizer's heat exchanger) is unused: the
   YLR-300-AC runs on 100-240 V, so it can go there at 208 V (5.1 A) after a receptacle change, with the cabinet on 1PA-12
   and the PC on the counter circuit ([`EL-CIRC-C`](options.csv)).
2. **As drawn, the cabinet's supplies are too big for one 20 A circuit by a strict nameplate sum**: 23.1 A
   (HRP-600-24, 2 x HDR-150-15, SDR-240-24, the Zaber brick, the PC), against 14.0 A at warm-up and 11.0 A held by
   load. The safety gate uses the nameplate sum: under UL 508A practice (my reading) the panel's full-load current is
   the sum of its loads' input ratings, and NEC 210.23(B)(1) limits one cord-and-plug load to 16 A. Right-sized PFC
   supplies (SDR-480-24 for the heaters, 2 x HRP-150-15, SDR-120-24, HRP-150-48) bring it to **15.9 A**, or 12.9 A
   with the PC moved to the laser's circuit ([`EL-PSU-RIGHT`](options.csv), about $500, estimate).
3. **Heater supply by plate** ([power-budget.md](out/power-budget.md)): the LRS-350-24 carries the Ø25 and Ø40 beds
   only (86 % at Ø40, and 15.3 A at warm-up by load); the HRP-600-24 and SDR-480-24 carry the T3 plate for three
   sub-size E8 bars (62 % and 83 %). The SDR-480-24 has the lowest input rating (5.0 A). A 100 x 100 mm plate (about
   750 W, scaled by area, estimate) needs an RSP-1000-24 and puts the cabinet at 19.9 A: a third circuit or a 30 A one.
   No single 24 V supply carries a 120 x 120 mm plate.
4. **Lead times decide more than prices.** The G9SE-201 now shows a 17-week manufacturer lead time at Digi-Key, though
   220 were in stock on Dec 10. The PNOZ s4 and Dold LG5924 pass the gate as drop-in safety relays. The MCC 128
   (4-20 mA HAT) shows 52 weeks at Mouser. A CLICK PLC with ZIPLink cables (about $1,500, in stock) replaces the
   Pi node's I/O. It can't replace the safety relay: a standard PLC as the interlock logic fails LAS-07.
5. **BYU hours, as drawn: about 106 h** (56-181 h, estimate) for panel, wiring and commissioning
   ([`hours.py`](hours.py)). A UL 508A panel shop cuts that to about 80 h, but costs about $6,500 and 3-6 weeks
   (estimate, no quote requested).

## Files

| File | What |
|---|---|
| [`power_budget.py`](power_budget.py) -> [`out/power-budget.md`](out/power-budget.md), `.json` | currents per circuit, heater supplies per plate, plans per laser, NFPA 70 points |
| [`reads.csv`](reads.csv) | every price and lead time read for this run, with URL, UTC time and how it was read |
| [`hours.py`](hours.py) | BYU hours per subsystem and option (all estimates; rates in its docstring) |
| [`options.py`](options.py) -> [`options.csv`](options.csv), [`out/gate-results.json`](out/gate-results.json) | the rows, each checked with the safety run's `gate.py` v1.0 |

Safety: every row that changes something the gate models is merged onto `gate.baseline()` with
`gate.with_changes()` and checked; `safety_notes` gives the failed rules or the needs it adds. The gate is the safety
run's (`claude/pareto-safety-20261212`, `desktop-lpbf/pareto/safety/gate.py`, v1.0 at f1198753). Rows marked
"not allowed (shown so the reason is on record)" fail it on purpose.
