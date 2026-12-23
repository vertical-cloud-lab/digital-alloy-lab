#!/usr/bin/env python3
"""Check the fast-track order against the circuit decision (issue 523, ping 11).

The goal 3 pick's electrical load is built from the parts in order_list.csv (each load's nameplate, with its source),
then checked against each CB 154 route that ping 1 (issue 512, PR 528) sizes in custom-ded/design/power_budget.py on
its branch: the existing two-pole circuit 1PA-3,5, a new 208 V 40 A two-pole circuit (the model's FW-NEW208), a 208 V
three-phase 30 A circuit, and the atomizer's 400Y/231 V transformer with the DED and the atomizer interlocked so they
never run together. Each route is priced from the order list's facility rows (parts read on public pages; labor at a
billing rate that is an estimate), plus what the order must add for that route.

    python circuit.py        # writes out/circuit_loads.csv, out/circuit_routes.csv and the tables in circuit.md

Continuous loads use 80 % of the breaker (NEC 210.19(A), 210.20(A)). Power factor 0.95 for the laser and the
switch-mode supplies (estimate, as ping 1's power_budget.py). Everything is an estimate until Facilities answers.
"""
from __future__ import annotations

import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
PF = 0.95
BILL = (90.0, 150.0)   # $/h, electrician billing rate (estimate; research row D28: Provo-Orem mean wage $30.35/h x 3-5)

# Loads of the goal 3 order: (order-list key, load, max W, volts it needs, source).
LOADS = [
    ("A00", "Laser: JPT YDFLC-800-L-A, 800 W air-cooled", 2800, "200-240 V single phase",
     "2.8 kW max, JPT's English page (https://en.jptoe.com/products/lasers/cw-qcw-fiber-lasers/cw-air-cooled-800-2000w); "
     "200-240 VAC on the store's table (research row A00)"),
    ("B18", "Heater: 6 x 250 W cartridges, 240 V (McMaster 35025K357)", 1500, "240 V (1,130 W at 208 V)",
     "research row B18; at 208 V a 240 V heater gives (208/240)^2 = 75 % of its power"),
    ("B04", "Motion: Mean Well LRS-350-48 (3 closed-loop NEMA 23 drives)", 398, "115/230 V by switch",
     "350 W out / 0.88 efficiency (estimate, as custom-ded/design/out/power-budget.md)"),
    ("B12", "24 V supply: Mean Well NDR-240-24 (Mesa cards, relays, valves, MFCs, O2 analyzer, pump)", 267,
     "90-264 V universal", "240 W out / 0.90 efficiency (estimate)"),
    ("A09", "Powder feeders: 2 x disc feeder", 240, "not stated (ask the seller)",
     "estimate: 2 x 120 VAC x 1 A, as ping 1's power budget takes for a feeder of this class"),
    ("B26", "Head cooler: Miller Coolmate 1S", 84, "120 V or 240 V (120 V cord supplied)",
     "120 V x 0.7 A (Miller brochure AY7-2, research row B26)"),
    ("B11", "PC: GMKtec NucBox G3 (N100)", 36, "100-240 V adapter", "estimate (adapter rating)"),
    ("C25", "Lit sign: Thorlabs LSS10", 20, "100-240 V", "estimate"),
    ("A20", "Power meter: Coherent FieldMaxII-TO", 10, "100-240 V or battery", "estimate"),
]

# Routes: (id, name, volts, phases, limit A per conductor (80 % of the breaker), source/notes).
ROUTES = [
    ("a", "1PA-3,5 as it is (two-pole 20 A at 208 V, if free)", 208, 1, 16.0,
     "ping 1's scenario (a): 20 A breaker assumed; PR 294's LPBF asks for the same circuit"),
    ("b40", "New 208 V 40 A two-pole circuit with a lockable disconnect (the model's FW-NEW208)", 208, 1, 32.0,
     "ping 1's scenario (b'); the study's pick"),
    ("b3ph", "208Y/120 V three-phase 30 A circuit (the sink backsplash twist-lock if free, or new)", 208, 3, 24.0,
     "ping 1's scenario (b''): laser on L1-L2, heater on L2-L3, the rest on L3-L1"),
    ("c40i", "Atomizer's 45 kVA transformer, 400Y/231 V, DED and atomizer interlocked never to run together", 231, 3,
     32.0, "ping 1's scenario (c'): the secondary's 40 A fuses at 125 % of a continuous load; laser on phase A, "
     "heater on B, the rest on C, each line to neutral"),
    ("c40", "Atomizer's transformer as found, both running", 231, 3, 6.4,
     "ping 1's scenario (c): 6.4 A per phase left after the atomizer's 32 A"),
]


def load_order():
    with open(os.path.join(HERE, "order_list.csv"), newline="") as f:
        return {r["key"]: r for r in csv.DictReader(f)}


def loads_by_conductor(route):
    """Worst conductor current in A for a route."""
    rid, _, volts, phases, limit, _ = route
    laser = LOADS[0][2]
    heater = LOADS[1][2]
    rest = sum(l[2] for l in LOADS[2:])
    if volts == 208:
        heater_w = heater * (208 / 240) ** 2
    else:
        heater_w = heater * (231 / 240) ** 2
    if phases == 1:
        return (laser + heater_w + rest) / (volts * PF)
    if rid == "b3ph":
        # three single-phase 208 V loads on a delta of lines: L1-L2 laser, L2-L3 heater, L3-L1 the rest;
        # worst line current is the phasor sum of its two loads at 120 degrees (estimate, balanced-PF)
        ia, ib, ic = laser / (208 * PF), heater_w / 208, rest / (208 * PF)
        pairs = [(ia, ic), (ia, ib), (ib, ic)]
        return max((x * x + y * y + x * y) ** 0.5 for x, y in pairs)
    # wye, line to neutral at 231 V: laser on A, heater on B, rest on C
    return max(laser / (231 * PF), heater_w / 231, rest / (231 * PF))


def price(order, keys):
    rows = [order[k] for k in keys if k in order]
    parts = sum(float(r["ext_price_usd"] or 0) for r in rows if r["unit"] != "h")
    hours = sum(float(r["qty"]) for r in rows if r["unit"] == "h")
    return rows, parts, hours


def main():
    order = load_order()
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "circuit_loads.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["key", "load", "max_w", "volts", "source", "part_number"])
        for k, name, wmax, volts, src in LOADS:
            w.writerow([k, name, wmax, volts, src, order.get(k, {}).get("part_number", "")])
    total = sum(l[2] for l in LOADS)
    # route costs from the order list (parts) and labor hours (research D28 for the new circuit)
    b_rows, b_parts, b_hours = price(order, ["D23", "D24", "D25", "D26", "D27", "D28"])
    c_rows, c_parts, _ = price(order, ["D29", "D30"])
    c_hours = 14.0   # estimate: a double-throw switch, a fused disconnect and a 25 ft run on the secondary
    extras = {
        "b40": [("buck-boost transformer 208 -> 230 V for the laser (and the cooler on its 240 V setting)", 350.0,
                 "custom-ded/design/bom.csv C08 (estimate); needed unless the panel holds above the laser's 200 V "
                 "floor (ANSI C84.1 allows 187 V at the equipment on 208Y/120 V: ping 1's power budget)")],
        "b3ph": [("buck-boost transformer 208 -> 230 V for the laser", 350.0, "as above"),
                 ("twist-lock plug, cord and a small 3-phase panel in the machine (estimate)", 400.0, "estimate")],
        "c40i": [("IEC 60309 plug for the DED, cord, and the neutral kit for the switch (estimate)", 300.0, "estimate")],
    }
    routes = []
    for r in ROUTES:
        rid = r[0]
        amps = loads_by_conductor(r)
        fits = amps <= r[4]
        if rid == "b40":
            parts, hours, keys = b_parts, b_hours, "D23-D28"
        elif rid == "c40i":
            parts, hours, keys = c_parts, c_hours, "D29, D30 (+ wire, estimate $150)"
            parts += 150.0
        elif rid == "b3ph":
            parts, hours, keys = 300.0, 10.0, "estimate (receptacle exists if free; else a new run as b40)"
        else:
            parts, hours, keys = 0.0, 2.0, "receptacle change only (estimate)"
        ex = sum(e[1] for e in extras.get(rid, []))
        lo = parts + ex + hours * BILL[0]
        hi = parts + ex + hours * BILL[1]
        if not fits:
            lo = hi = 0.0
        routes.append(dict(route=rid, name=r[1], volts=r[2], phases=r[3], limit_a=r[4], worst_a=round(amps, 1),
                           fits="yes" if fits else "no", parts_usd=round(parts), extras_usd=round(ex), labor_h=hours,
                           cost_low=round(lo), cost_high=round(hi), order_rows=keys,
                           extras="; ".join(e[0] for e in extras.get(rid, [])), source=r[5]))
    with open(os.path.join(OUT, "circuit_routes.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(routes[0].keys()))
        w.writeheader()
        w.writerows(routes)
    md = os.path.join(HERE, "circuit.md")
    if os.path.exists(md):
        text = open(md).read()
        lt = ["| Load | Part (order-list row) | Max, W | Supply it needs | Source |", "|---|---|---|---|---|"]
        for k, name, wmax, volts, src in LOADS:
            lt.append(f"| {name.split(':')[0]} | {name.split(': ', 1)[1]} ({k}) | {wmax:,} | {volts} | {src} |")
        lt.append(f"| **Total** | | **{total:,}** | | heater at its 240 V rating |")
        rt = ["| Route | Worst conductor, A | Limit, A (80 % of the breaker) | Fits the order? | Parts | What the order "
              "must add | Labor, h | Cost, estimate |", "|---|---|---|---|---|---|---|---|"]
        for x in routes:
            rt.append(f"| {x['name']} | {x['worst_a']} | {x['limit_a']} | **{x['fits']}** | {x['order_rows'] if x['fits'] == 'yes' else ''} | "
                      f"{x['extras'] or 'nothing'} | {x['labor_h']:.0f} | "
                      + (f"${x['cost_low']:,}-{x['cost_high']:,} |" if x['fits'] == 'yes' else "doesn't fit |"))
        for name, body in (("loads", "\n".join(lt)), ("routes", "\n".join(rt))):
            a, b = f"<!-- BEGIN {name} -->", f"<!-- END {name} -->"
            if a in text:
                pre, rest = text.split(a, 1)
                _, post = rest.split(b, 1)
                text = pre + a + "\n" + body + "\n" + b + post
        open(md, "w").write(text)
    print(f"total max load {total:,} W")
    for x in routes:
        print(f"  {x['route']:<5} {x['worst_a']:>5} A of {x['limit_a']:>4} A  fits={x['fits']:<3}  "
              f"${x['cost_low']:,}-{x['cost_high']:,}")


if __name__ == "__main__":
    main()
