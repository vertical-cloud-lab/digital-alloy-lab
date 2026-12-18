# CB 154: what the room provides, and what a laser would still need

CB 154 is the lab's powder room in the Clyde Building. It was renovated in 2026 under BYU Facilities work order **R4939**, "Add new containment lab", which built an enclosure inside the room to contain powders. This page summarizes the renovation's electrical sheet (E1.0, 2026-05-29) and the utility specs gathered while planning it, so that the fast track can place a machine there. The drawings, vendor documents and correspondence are kept in a private lab repo. The room's pre-renovation floor plan is public: [byu-vcl `cb154.pdf`](https://github.com/vertical-cloud-lab/byu-vcl/blob/main/cb154.pdf) and its [annotated copy](https://github.com/vertical-cloud-lab/byu-vcl/blob/main/cb154-annotated.pdf), with room 154 about **25.8 × 31.4 ft**.

## Power planned in the renovation

| Equipment | Supply | Receptacle | Circuit |
|---|---|---|---|
| Atomizer (Amazemet rePowder, induction) | 400 V 3-phase, 32 A | IEC 60309 32 A 3P+N+PE | 480 V panel → 40 A breaker → 60 A disconnect → **30 kVA transformer, 480 V to 400Y/231 V** (above the door) → 60 A disconnect fused at 40 A |
| Atomizer's heat exchanger | 230 V 1-phase, 10 A | Type F (Schuko), on a **two-pole circuit** | 1PA-3,5 |
| Planned 120 V metal printer (Mastrex MX120) | 120 V | NEMA 5-20 | 1PA-12 |
| Particle sizer, tensile tester, glovebox, explosion-proof vacuum, dehumidifier | 120 V | NEMA 5-20 (NEMA 12 dust-proof housings) | 1PA-14, -10, -16, -4, -18 |
| Counter | 120 V | GFCI | 1PA-20 |

**No 208/240 V circuit was planned for a laser or an LPBF machine.** A few things could change that:
- **The heat exchanger's circuit may be free.** The atomizer's maker said twice, before and after the sheet was issued, that the heat exchanger plugs into an outlet on the induction module. So the Type F receptacle on 1PA-3,5 may be unused. Panel 1PA's voltage (most likely 208Y/120 V, so 208 V across the two poles) and that circuit's breaker size aren't on the sheet.
- **The transformer is 30 kVA, smaller than the 45 kVA the atomizer's maker recommended** for a future plasma upgrade (400 V 63 A, 24.5 kW). The atomizer's 32 A at 400 V uses about 22 kVA. That leaves about 8 kVA, and its 400Y/231 V secondary is within a 200–240 V laser's range. But there is no panel on the secondary to take a branch from.
- **The printer's circuit conflicts with its maker.** The sheet gives it a NEMA 5-20, but its maker said it needs 120 V on a 35 A dedicated circuit. Whether it was bought isn't recorded.

## Other utilities in the room

- **Cooling water:** building chilled water runs to the atomizer's heat exchanger, which keeps the atomizer's loop separate. The atomizer needs 4–5 bar and about 15 L/min, 10 kW for the induction module. Whether there's spare capacity for a water-cooled laser or scan head is open. A closed loop off this supply, and how it compares with a chiller, is in [`../cooling/README.md`](../cooling/README.md).
- **Argon:** the atomizer takes 8 bar, up to 100 L/min while purging only (15 L/min average), on a 10 × 8 mm tube. Its exhaust is a female 3/8 in. BSP port with a brass filter; room ventilation is enough, with no exhaust hookup. Cylinder racks were part of the work order.
- **Compressed air:** an airline was added for the explosion-proof vacuum (35 CFM at 80–100 psi, 1/2 in.).
- **Enclosure air:** a 120 V dehumidifier supplies 337–391 CFM through a MERV 13 filter, about 15–18.5 air changes per hour. That implies an enclosure of about 1,300 ft³.
- **Glovebox (LC Technology, single user):** 115 V 15 A (or 220 V 8 A), plus 115 V 10 A for its feedthrough. Inert gas at 99.995 % or better at 60 psi. Pump and purge exhausts of about 8 CFM, vented to exhaust.
- **What the space already had:** high-voltage power, hot and cold water, a drain, chilled water, compressed air and exhaust, all close by but needing to be run to each machine.
- **Floor and room:** the atomizer is about 300 kg on four feet. The maker asks for a ventilated room between 10 °C and 70 % RH, and an 800–1,070 mm escape route.

## What the fast-track laser needs, against this

The fast track's laser (section 3 of [`README.md`](README.md)) asks for a dedicated **208/240 V two-pole circuit** with a lockable disconnect, IPG's breaker at 20 A or less (settled below: 208 V, 20 A). Its label reads 1/N/PE 200–240 VAC, 10 A. The rest of the machine runs on one 120 V 20 A circuit, plus a chiller circuit if the laser is water-cooled. In CB 154 that means one of these:
1. Re-use 1PA-3,5, if it's unused: change its receptacle to the laser's plug and confirm the breaker. This is a revision to R4939 by Facilities.
2. A new two-pole circuit from panel 1PA, or another panel nearby, if there's space.
3. A small panel on the transformer's 400Y/231 V secondary. Facilities would have to judge this; it's not in the drawings.

**Settled at Facilities' walkthrough (Dec 17, [issue 455](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/455)):**
a new 208 V single-phase circuit for the laser, inside the enclosure, through an existing conduit (about 30 A of
capacity, about $1,000 and a day of Facilities' work, outside the hardware cap). 220/240 V would need a
transformer, so FT-1 is designed to 208 V. Sterling asked for a 20 A two-pole breaker (IPG asks for 20 A or less), a
lockable disconnect, and a dedicated 120 V 20 A circuit for the chiller on the same work order. Facilities picks the
receptacle; a NEMA L6-20R was suggested, and the laser's cord takes the matching plug
([`../control/power-budget.csv`](../control/power-budget.csv) circuits A and C,
[`../wiring/out/bom-rows.csv`](../wiring/out/bom-rows.csv) W10).

**Questions for Facilities, citing R4939:**
- whether the Type F receptacle was installed and is unused, and 1PA's voltage and the breaker on 3,5;
- spare spaces in 1PA;
- the printer's 35 A conflict;
- spare chilled-water capacity, with the rest of [`chilled-water-questions.md`](chilled-water-questions.md).

Measure on site before ordering: the receptacle, the wall space next to it and the route to the bench.
