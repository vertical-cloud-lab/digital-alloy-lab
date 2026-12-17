# CuDED-1 CAD fidelity 1 of 6: the laser and the fiber (issue 515)

Work in progress (started 2026-12-17 03:58 UTC). This file collects the sources, the derived models and the
check results for the laser chassis, the armored output fiber with its bend restrictor, and the roof feedthrough.
The derived models live in [`laser_fiber.py`](laser_fiber.py) once they are written; vendor files are never
committed (URL and sha256 only).

## First source read: Raycus' RFL-C100 to C1000 user guide

[Raycus user guide for the RFL-C100 to C1000 CW lasers](https://RuStan.ru/sites/default/files/instructions/user-guide-raycus-rfl-c1000-1.pdf)
(43 pages, created 2019-10-15, read 2026-12-17, sha256
`67d3cc2d352b8a1486aaea0321dc3340f344c6da30a654874e83fcc263367ad0`). What it changes:

- **The working bend radius of the output cable is 300 mm, not 200.** Section 3.4, item 9: "The minimum bending
  radius of the output fiber cable of the laser should not be less than 20 cm under the non-working conditions,
  and the minimum bending radius should not be less than 30 cm when the laser is working." The model's 150 mm
  (baseline) and 200 mm (rack variant) bends and its 232 mm rolling loop all fail that.
- **The fiber leaves the rear panel, not the front.** Figure 3 (b) and figure 11: the output cable's gland is on
  the rear panel, 56 mm from the body's side and 215 mm above the bottom of the feet, next to the water, AC and
  signal connectors. The front panel carries only the LEDs, the key switch, START and the emergency stop.
- **The box is a 5U, 19-inch rack chassis.** Body 451 W x 222 H x 652 D mm; the front panel is 485 mm wide with
  rack-ear slots 146 mm apart (the EIA positions 38.1 and 184.15 mm above the bottom of a 5U space); 237 mm tall
  on its 15 mm feet; 748 mm deep with the front and rear handles (figure 3; table 5 gives 485 x 237 x 763 with
  handles). Under 50 kg.
- **QBH plug:** 192.3 mm long including its ribbed strain relief, nose Ø12.8 and shank Ø17, Ø28.9 seating
  flange, Ø21 body, and a block with two ports marked IN and OUT that spans 44.4 mm. Cable OD 10.5 +-0.3 mm
  (figure 6).
- **Delivery cable** 20 m on the 1 kW model (15 m on the single-mode ones), table 5.
- **Cooling:** at least 3,000 W, 8 L/min, at most 7 bar, 12 mm OD pipe, 25 +-1 C (29 +-0.5 C in summer),
  table 6. Power 220 V +-10 %, 4,000 W at most (tables 3 and 5).
- **Interlock and remote key** on the rear SERVICE DB9 (pins 6-7 interlock, pins 1-2 remote key), section 4.4.1.
