# CuDED-1 cooling: building chilled water through a plate heat exchanger, no chiller

Issue 469, 2026-12-16. The numbers come from [`cooling.py`](cooling.py) (output: [`out/cooling-sizing.md`](out/cooling-sizing.md));
its heat-exchanger model is the desktop LPBF's (`desktop-lpbf/fast-track/cooling/cooling.py` on branch
`claude/desktop-lpbf-fast-track`, issue 411, PR 417). BYU's chilled-water figures are not public, so the building side
uses the same campus-typical assumptions as the LPBF: 5.5-10 °C supply and 0.3-1.5 bar at the tap. Nothing here has
been checked by Facilities.

## Answer first

- **Heat to water with a 1 kW water-cooled laser: about 2.5 kW while depositing, 4.25 kW design, 4.75 kW during a
  power check into the meter.** The laser cabinet is most of it (2.0 kW typical: JPT's 1 kW module draws 3.0 kW at
  most and emits 1.0 kW; 3.0 kW design, because Raycus asks for cooling equal to the laser's maximum draw). The rest
  is the QBH (Raycus asks for a 400 W circuit of its own), the head's optics, the powder nozzle that faces the melt pool,
  and a cooled plate that keeps the heater's heat out of the XY stage.
- **A 60-plate brazed-plate exchanger (Duda B3-12A size) holds the loop at 25 °C on 3.8 L/min of 7 °C building water
  at the design duty**, 2.0 L/min while depositing. If the exchanger does only half as well as the correlation says,
  it needs 9.3 L/min. The building water goes back at about 23 °C. **Approach (loop supply minus building supply):
  18 K at 7 °C**, so the exchanger is small; the limit is how much building flow the atomizer's branch can spare.
  With the draw capped at 8 L/min, 60 plates hold 25 °C up to a 14.6 °C building supply (40 plates: 12.5 °C).
- **The LPBF's 40-plate unit is too small here**: at 4.25 kW with half the heat transfer it would need 15.8 L/min of
  building water. Sixty plates cost about $40 more (estimate; BOM W01).
- **Loop: 15.3 L/min** (laser 10, QBH 0.8, head optics 2, nozzle 1.5, cooled plate 1) plus 3 L/min for the meter
  during checks, so the LPBF's 190 gph Procon is replaced by a 330 gph one (20 L/min) on a 1/3 hp 230 V motor
  (BOM W02, 300-400 W).
- **The atomizer**: a typical build takes 2.0 L/min, 13 % of the atomizer's 15 L/min, and adds 24 % of its 10 kW to the
  plant. The globe valve on the building side caps the draw, as in the LPBF design.
- **Cost: about $4,000 of parts** (BOM W01-W07, mostly the LPBF's #411 list with prices read 2026-12-12) **plus the
  Facilities tie-in**, $500-2,000 (BOM F01, estimate).

## 1. Why not a chiller

- **Power, first.** A chiller sized for a 1 kW fiber laser must move 3-4 kW. TEYU's CWFL-500BN moves 1.8 kW on
  3.9-12 A at 220-240 V (LPBF cooling README §3), so a 1 kW-laser chiller would draw roughly 1.5-2.5 kW (estimate).
  [`power_budget.py`](power_budget.py) shows that no CB 154 circuit short of a new 40 A one carries even the 1 kW
  laser and the machine; a chiller on top would need a circuit of its own.
- **Heat into the room.** A chiller rejects its load plus its compressor's work, 4-6 kW (estimate), into the
  containment enclosure, against 0.3-0.4 kW for the loop's pump.
- **The building already has the cold water.** The atomizer uses it. The LPBF study designed this tie-in (a tee
  upstream of the atomizer's valves, so the atomizer's own valves and closed loop are left alone).

## 2. Heat loads

| Load | Typical, W | Design, W | Flow, L/min | Basis |
|---|---|---|---|---|
| Laser cabinet (1 kW, water-cooled) | 2,000 | 3,000 | 10 | JPT YDFLC-1000-L2-W draws 3.0 kW at most ([JPT](https://en.jptoe.com/products/lasers/cw-qcw-fiber-lasers/cw-rack-500-6000w)); Raycus asks for cooling equal to the maximum draw and 8 L/min at 750 W ([RFL-C guide](https://lenlasers.ru/upload/iblock/044/100W_750W-CW-fiber-laser-User-Guide.pdf), table 5); 10 L/min at 1 kW is an estimate |
| QBH connector | 100 | 400 | 0.8 | Raycus: over 400 W, at least 0.5 L/min, **under 2 bar, de-ionized water** (guide p. 18) |
| Head optics (collimator, focus lens, window holder) | 50 | 150 | 2 | estimate: 0.1-0.5 % absorbed per lens; 1-3 % in a clean window, up to 10 % in a spattered one |
| Powder nozzle | 150 | 400 | 1.5 | estimate: a CuNi/NAB pool reflects 50-70 % of 1,070 nm light; the cone intercepts about half; copper absorbs 10-30 % of that; plus 50-100 W of radiation |
| Cooled plate under the heater insulation | 150 | 300 | 1 | estimate: the heater's conduction loss (48 W at 400 °C, `power_budget.py`) plus deposit heat when the heater is off |
| Power meter during checks | 0 | 1,000 | 3 | the full beam, but the nozzle and head loads fall away while it runs |

Copper alloys make the nozzle load larger than for steel: more of the light comes back off the pool. The 400 W
design figure is an estimate to check in the first week by logging the nozzle branch's temperature rise and flow
(a 1.5 L/min branch rising 3.8 K carries 400 W).

## 3. The loop

The LPBF's #411 loop is reused with four changes: a 60-plate exchanger, a 330 gph pump, a Cv 1.9-class control valve
(the B209's Cv 0.8 would need 0.66 bar at 9.3 L/min, more than a weak tap gives), and a **separate QBH branch** with
its own regulator under 2 bar and a mixed-bed DI side-stream cartridge, because Raycus asks for DI water at the QBH.

```
building supply -> strainer -> NC solenoid (24 V) -> globe valve (caps the draw) -> control valve (PID, Pt100) -> HX (building side) -> rotameter -> check valve -> building return
reservoir 5 gal (level switch) -> Procon 330 gph (bypass, relief 3 bar) -> 5 um filter -> HX (loop side) -> Pt100 (25 C) -> manifold
manifold -> flow switch 1 -> laser (10 L/min) ------------------------------> reservoir
manifold -> regulator < 2 bar -> flow switch 2 -> QBH (0.8 L/min, DI) ---------> reservoir
manifold -> flow switch 3 -> head optics (2) + nozzle (1.5) + cooled plate (1) -> reservoir
manifold -> needle valve -> power meter (3 L/min, checks only) ------------------> reservoir
```

- **Set point 25 °C**, Raycus's winter value (it asks 29 °C only when the room is over 30 °C) and inside IPG's
  21-25 °C. It is 4.9 K above the dew point of a 26 °C, 70 % RH room (Magnus formula; table in
  `out/cooling-sizing.md`). Raycus asks for ±0.5 K; the modulating valve and PID with an 18 L loop should hold that
  (to verify at commissioning).
- **Ride-through**: the 18 L loop warms 3.4 K/min at the design duty, so the high-temperature trip at +1.5 K stops
  the laser about 27 s after the building water stops. That is a safe stop that loses the build, not damage.
- **Water**: distilled water with a low-conductivity inhibitor in the main loop (the LPBF choice), DI water in the QBH
  branch. Raycus suggests about 10 % alcohol against mold in its own loop; ask the seller before filling.
- **Insulation and condensation**: the building-side lines and the exchanger sweat below the dew point; 13 mm of
  elastomeric foam and the drip tray with a leak detector, as in the LPBF design.

## 4. Interlocks from the cooling

As in the LPBF (`fast-track/cooling/README.md` §2.5), in series on a force-guided relay (K5) whose two NO contacts sit
in both channels of the laser-enable safety relay: flow switches 1-3, the reservoir's low-level switch, the PID's low
(23.5 °C) and high (26.5 °C) alarms, and the leak detector's first contact. The leak detector's second contact drops the
building-side solenoid and the pump. The controller refuses to arm when the room's dew point is within 2 K of the
loop supply (SHT45 sensor, BOM W06).

## 5. If Facilities says no

- **Air-cooled laser** (JPT YDFLC-800-L-A, 2.8 kW draw, or YDFLC-1500-L-A, 4.0 kW): only the head, QBH, nozzle and
  plate need water, about 1 kW at design, which a small recirculator (TEYU CW-5000 class, 0.75-0.89 kW, about $550:
  LPBF cooling README §3) nearly covers. The laser then puts 1.6-2.0 kW into the room (`out/power-budget.md` §4).
- **A chiller on its own circuit**: last resort, for the reasons in §1.

## 6. Questions to add to the LPBF's list for Facilities

The LPBF's `fast-track/day0/chilled-water-questions.md` covers supply temperature, spare capacity, pressure, tap point,
materials and shutdowns. For CuDED-1 add: a design draw of 4 L/min (up to 9 L/min if the exchanger underperforms) and
4-5 kW into the plant, about twice the LPBF's; whether the LPBF and CuDED-1 would share one tie-in; and whether a build
may run overnight on building water.
