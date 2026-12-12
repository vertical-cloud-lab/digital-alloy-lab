# Power and cooling for each configuration

Made by [`power_table.py`](../../../configurations/power_table.py) and
[`power_plots.py`](../../../configurations/power_plots.py) on 2026-12-11. Nothing here is simulated: the numbers are
sums of rated inputs and of estimates already in the repo, so each record in `results.json` is marked
`hand calculation`, `estimate` or `from repo`. Per-laser rows are in [`power_by_laser.csv`](power_by_laser.csv), and
per-machine rows in [`power_by_machine.csv`](power_by_machine.csv).

## What it shows

- **The planned 400 W laser asks the room for three circuits.** They are a two-pole 208/240 V, 15 A circuit for the
  laser, a 120 V circuit for the rest of the machine, and a 120 V circuit for a chiller, because the unit looks
  water-cooled. CB 154's electrical sheet planned no two-pole circuit for a laser
  ([`day0/cb154-facility.md`](../../../../day0/cb154-facility.md)).
- **An air-cooled laser that takes 120 V needs two ordinary circuits and no chiller.** The IPG YLR-300-AC draws
  8.8 A at 120 V, 55 % of what a 20 A circuit carries continuously. Every 120 V candidate up to 400 W fits a 20 A
  circuit of its own (6.1 to 13.7 A). The 500 W SPI unit draws 16.7 A and needs a 30 A circuit.
- **No laser can share the machine's own circuit.** That branch peaks at 14.0 A in warm-up with the three-bar bed
  (13.0 A with the Ø40 bed, 12.3 A for FT-0), which leaves 2 A of a 20 A circuit's 16 A.
- **The machine's own branch fits an ordinary 15 A outlet in every state:** at most 14.0 A in warm-up and 10.8 A
  with the heaters held, against 15 A and 12 A. This holds with the HRP-600-24 heater supply, whose power factor is
  0.99. `control/power-budget.csv`'s older sum for the same branch is 15.2 A, which would ask for a 20 A circuit.
- **Every 208/240 V candidate fits the two-pole 15 A breaker.** The largest draws 10.1 A at 208 V, 84 % of the 12 A
  that breaker carries continuously. The planned laser's label reads 10 A.
- **FT-1V's vacuum pump needs another outlet.** A 1/2 hp rotary-vane pump draws about 9.8 A. With the machine's
  13.0 A in warm-up that is 22.8 A, over a 15 or 20 A branch, and 20.3 A with the heaters held.
- **While building, every option draws 1.2 to 2.7 kW.** A chiller adds about 0.6 kW. Nearly all of it ends as heat
  in the room. PR 266's full machine draws about 1.5 kW on its single 30 A feed.

![](../plots/power-circuits-by-laser.png)

![](../plots/power-120v-laser-current.png)

![](../plots/power-typical-draw-by-laser.png)

## The machines, with the planned laser

| Machine | Its own 120 V branch, warm-up / held | Fits a 15 A outlet | Heater supply | Circuits | Typical input | All rated inputs at once |
|---|---|---|---|---|---|---|
| FT-0 | 12.3 / 8.0 A | yes | LRS-350-24 | 3 | 2.1 kW | 3.9 kVA |
| FT-1, Ø40 bed | 13.0 / 10.5 A | yes | HRP-600-24 | 3 | 2.1 kW | 4.0 kVA |
| FT-1T3 | 14.0 / 10.8 A | yes | HRP-600-24 | 3 | 2.2 kW | 4.1 kVA |
| FT-1V | 13.0 / 10.5 A | yes | HRP-600-24 | 4 (the pump's outlet) | 2.1 kW | 5.1 kVA |
| PR 266's machine | one 208Y/120 V 30 A feed, 17.7 A on the fuller leg at worst | n/a | LRS-350-24 | 1 | 1.5 kW | 3.2 kW at worst |

## How the numbers are made

- **The machine's own branch** is `cad/ft_electrical.py`'s `power_budget()` for each state, which the script imports.
  It adds every supply's input at 115 VAC with its power factor, and takes the PC and the Zaber supply at their
  nameplate maximum. "Warm-up" has every heater on, and "held" has the heaters at the load the thermal FE gives.
- **Laser current** is the rated input over the voltage and a power factor of 0.95, as in the laser table. The
  208/240 V units are worked at 208 V, the low end of a 208Y/120 V panel. At 240 V the current is 13 % lower.
- **Breakers** follow the 80 % rule for a continuous load: 12 A on 15 A, 16 A on 20 A, 24 A on 30 A.
- **Chiller duty** is the laser's rated input minus its rated output. The 1.4 kW class in
  `control/power-budget.csv` (0.57 to 0.79 kW, 6.7 A at most at 110 V) covers every candidate except the two
  500 W water-cooled units with 2.0 kW inputs (L1g, L1p3), which need the 1.8 kW class at full output.
- **Typical input** adds the machine's typical watts (`control/power-budget.csv`, with the heaters at their held
  load), the laser with its beam on at its best AlSi10Mg point (150 W idle plus the rest in proportion to the beam's
  power), and the chiller's 0.57 kW. It is an estimate.

## Limits

- No laser's inrush current is published, and the HRP-600-24's is 35 A at 115 V. Breaker curves aren't checked here.
- **FT-0's branch is overstated.** The electrical model counts six heater cartridges for FT-0, and `parts.csv` gives
  FT-0 the plate's two. With two, its warm-up peak would be about 8.7 A.
- **The pump's current is a table value** (NEC Table 430.248 for a 1/2 hp, 115 V motor). Its nameplate isn't in the
  repo.
- **The 1.8 kW chiller's draw wasn't read** (`parts.csv` L10p1).
- **Two 500 W air-cooled IPG units (L1c, L1e) are listed as 100–240 V by a distributor,** but IPG's own sheet gives
  200–240 V from 400 W up. They are counted as 208/240 V here. On 120 V they would draw 14.0 A, which fits a 20 A
  circuit.
- Whether the room's panel is 208 or 240 V, and whether circuit 1PA-3,5 is free, has to be checked on site.
- PR 266's row is from the copy of its power budget on this branch, which may be older than PR 266's own branch.
