# Does the order agree with the circuit decision?

For [issue 523](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/523) (ping 11), 2026-12-17. This is a
check of the fast-track order ([`order.md`](order.md), the goal 3 pick) against the circuit it plugs into, using the
CB 154 power study (ping 1: [issue 512](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/512),
[PR 528](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/528), branch `claude/custom-ded-cb154-power`).
[`circuit.py`](circuit.py) builds the load from the ordered parts and writes the tables between the markers.

**Status: an estimate. Facilities has not been asked yet** (ping 1's requests are drafts for Sterling to send), so
the circuit is still an open question. Both routes that fit are priced below.

## The answer

(written at the end of the run, after reading ping 1's issue and PR once more)

## The load, from the parts in the order

<!-- BEGIN loads -->
| Load | Part (order-list row) | Max, W | Supply it needs | Source |
|---|---|---|---|---|
| Laser | JPT YDFLC-800-L-A, 800 W air-cooled (A00) | 2,800 | 200-240 V single phase | 2.8 kW max, JPT's English page (https://en.jptoe.com/products/lasers/cw-qcw-fiber-lasers/cw-air-cooled-800-2000w); 200-240 VAC on the store's table (research row A00) |
| Heater | 6 x 250 W cartridges, 240 V (McMaster 35025K357) (B18) | 1,500 | 240 V (1,130 W at 208 V) | research row B18; at 208 V a 240 V heater gives (208/240)^2 = 75 % of its power |
| Motion | Mean Well LRS-350-48 (3 closed-loop NEMA 23 drives) (B04) | 398 | 115/230 V by switch | 350 W out / 0.88 efficiency (estimate, as custom-ded/design/out/power-budget.md) |
| 24 V supply | Mean Well NDR-240-24 (Mesa cards, relays, valves, MFCs, O2 analyzer, pump) (B12) | 267 | 90-264 V universal | 240 W out / 0.90 efficiency (estimate) |
| Powder feeders | 2 x disc feeder (A09) | 240 | not stated (ask the seller) | estimate: 2 x 120 VAC x 1 A, as ping 1's power budget takes for a feeder of this class |
| Head cooler | Miller Coolmate 1S (B26) | 84 | 120 V or 240 V (120 V cord supplied) | 120 V x 0.7 A (Miller brochure AY7-2, research row B26) |
| PC | GMKtec NucBox G3 (N100) (B11) | 36 | 100-240 V adapter | estimate (adapter rating) |
| Lit sign | Thorlabs LSS10 (C25) | 20 | 100-240 V | estimate |
| Power meter | Coherent FieldMaxII-TO (A20) | 10 | 100-240 V or battery | estimate |
| **Total** | | **5,355** | | heater at its 240 V rating |
<!-- END loads -->

Ping 1's power budget takes 2,990 W for everything but the laser, against 2,555 W here. The difference is the
cooling: CuDED-1 has a chilled-water loop with a 400 W pump and a 250 W HEPA extractor, while the goal 3 pick has a
torch cooler (84 W) and a passive HEPA vent on the box, with the powder vacuum running on compressed air (research
row C42).

## The routes

<!-- BEGIN routes -->
| Route | Worst conductor, A | Limit, A (80 % of the breaker) | Fits the order? | Parts | What the order must add | Labor, h | Cost, estimate |
|---|---|---|---|---|---|---|---|
| 1PA-3,5 as it is (two-pole 20 A at 208 V, if free) | 25.2 | 16.0 | **no** |  | nothing | 2 | doesn't fit |
| New 208 V 40 A two-pole circuit with a lockable disconnect (the model's FW-NEW208) | 25.2 | 32.0 | **yes** | D23-D28 | buck-boost transformer 208 -> 230 V for the laser (and the cooler on its 240 V setting) | 12 | $1,947-2,667 |
| 208Y/120 V three-phase 30 A circuit (the sink backsplash twist-lock if free, or new) | 17.5 | 24.0 | **yes** | estimate (receptacle exists if free; else a new run as b40) | buck-boost transformer 208 -> 230 V for the laser; twist-lock plug, cord and a small 3-phase panel in the machine (estimate) | 10 | $1,950-2,550 |
| Atomizer's 45 kVA transformer, 400Y/231 V, DED and atomizer interlocked never to run together | 12.8 | 32.0 | **yes** | D29, D30 (+ wire, estimate $150) | IEC 60309 plug for the DED, cord, and the neutral kit for the switch (estimate) | 14 | $3,437-4,277 |
| Atomizer's transformer as found, both running | 12.8 | 6.4 | **no** |  | nothing | 2 | doesn't fit |
<!-- END routes -->

Costs are the order list's facility rows (parts at the prices read on 2026-12-17) plus labor at $90-150 an hour, an
estimate built from the Provo-Orem electricians' mean wage of $30.35 an hour (BLS, research row D28) times 3-5 for a
contractor's billing. BYU Facilities' internal rates are not public; their estimate replaces these (ping 1's Facilities
question F1).
