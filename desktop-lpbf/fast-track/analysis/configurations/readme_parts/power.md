## 6. Power and cooling

Scripts: `power_table.py`, `power_plots.py`. Data and the full write-up: [`power/README.md`](power/README.md).
Status: `hand calculation`, with the chiller class and the typical draw as `estimate`.

**What was computed.** For each machine: the current on its own 120 V branch, at the peak and while holding
temperature. For each laser: its supply voltage, current, breaker, whether it needs a chiller and of what size, how
many circuits the room has to provide, and the typical and largest draw of machine, laser and chiller together.

**What it shows.**

- **Every machine's own branch fits one ordinary 15 A, 120 V outlet:** 12.3 A at the peak for `FT-0`, 13.0 A for
  `FT-1-d40` and `FT-1V`, 14.0 A for `FT-1T3`, and 8.0 to 10.8 A while holding. The peak is above the 12 A
  continuous limit of a 15 A circuit, but it lasts only for the warm-up.
- **The laser decides how many circuits the room needs.** The planned laser (`L1`, 200–240 V) needs three: a
  two-pole 208/240 V, 15 A circuit for the laser (8.1 A, 68 % of the limit), a 120 V circuit for its chiller, and the
  machine's outlet. An air-cooled 120 V laser (`L1v1`, `L1v2`: 300 W, 8.8 A) needs two ordinary circuits and no
  chiller.
- **Every 120 V laser up to 400 W fits a 20 A circuit of its own** (6.1 to 13.7 A against the 16 A continuous
  limit). The 500 W unit (`L1v5`, 16.7 A) needs a 30 A circuit. None can share the machine's outlet.
- **Typical draw while building is 1.2 to 2.7 kW** across all lasers on `FT-1T3`, and 2.2 kW with the planned
  laser. A chiller adds about 0.6 kW. All of it ends up as heat in the room.
- **`FT-1V`'s vacuum pump adds 9.8 A** (a 1/2 hp motor's table value), which is a circuit of its own while it runs.

![Circuits by laser](plots/power-circuits-by-laser.png)

**Limits.** These are label and table values, not measurements. The planned laser's cooling is "probably water":
the listing's photos do not show which. Two used 500 W units (`L1c`, `L1e`) are listed as 100–240 V by a
distributor while IPG's own sheet says 200–240 V from 400 W up; at 120 V they would draw 14.0 A. The room's panel
voltage and spare circuits have not been checked on site. No mesh or seed applies.
