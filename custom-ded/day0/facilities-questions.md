# CB 154: what BYU Facilities must answer before the copper DED's 1 kW laser has a circuit

For [issue 512](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/512) (ping 1 of the copper DED study,
issue 469 and PR 471), 2026-12-17. **Nothing here has been sent; nobody has been contacted.** The one-page message to
send is [`facilities-request.md`](facilities-request.md); this page holds every question with the reason for it and
what each answer changes. The routes, their sizing and their cost are in [`out/routes.md`](out/routes.md) (written by
[`routes.py`](routes.py)); the loads are in [`../design/out/power-budget.md`](../design/out/power-budget.md).

## What is known about CB 154's power

From the LPBF's summary of sheet E1.0 (2026-05-29) of Facilities work order **R4939**, "Add new containment lab"
(`desktop-lpbf/fast-track/day0/cb154-facility.md` on PR 294's branch; the drawing itself is in a private lab repo):

| Equipment | Supply | Circuit on sheet E1.0 |
|---|---|---|
| Atomizer (Amazemet rePowder, induction) | 400 V three-phase, 32 A; IEC 60309 32 A 3P+N+PE receptacle | 480 V panel → 40 A breaker → 60 A disconnect → **30 kVA transformer, 480 V to 400Y/231 V** (above the door) → 60 A disconnect **fused at 40 A** |
| Atomizer's heat exchanger | 230 V single-phase, 10 A; Type F receptacle | **1PA-3,5**, a two-pole circuit; breaker size not on the sheet |
| Planned 120 V metal printer | 120 V, NEMA 5-20 | 1PA-12 (its maker asked for a 35 A dedicated circuit) |
| Particle sizer, tensile tester, glovebox, explosion-proof vacuum, dehumidifier | 120 V, NEMA 5-20 in NEMA 12 dust-proof housings | 1PA-14, -10, -16, -4, -18 |
| Counter | 120 V GFCI | 1PA-20 |

Not on the sheet, and so not known: panel 1PA's voltage (most likely 208Y/120 V), its rating and load; the breaker on
1PA-3,5; the 480 V panel's name, rating and load; whether the transformer bought was the 30 kVA drawn or the 45 kVA
the atomizer's maker recommended for a later plasma upgrade (400 V, 63 A, 24.5 kW).

Two claims already rest on these unknowns:
- **PR 294 (the aluminum LPBF) asks for 1PA-3,5** for its 400 W laser (a 208/240 V 15 A two-pole circuit; LPBF day-0
  README §3). So the DED can't count on it, and needs one of the routes below whatever the answers are.
- **The atomizer's maker said twice that the heat exchanger plugs into the induction module**, so the Type F
  receptacle on 1PA-3,5 may be unused (LPBF `cb154-facility.md`).

## What CuDED-1 needs

From [`../design/out/power-budget.md`](../design/out/power-budget.md):

- **The laser:** a 1 kW water-cooled fiber laser draws 2.5–3.0 kW from the wall at most, by the makers' sheets (JPT
  3.0 kW; IPG about 2.5 kW, an estimate). A 1.5 kW laser, which costs about the same (decision 3), draws 4.0–5.4 kW.
- **Everything else:** 3.0 kW at most (a 1.5 kW plate heater, motion, two powder feeders, controls, the cooling pump and
  a HEPA extractor), about 1.3 kW while depositing.
- **A continuous load.** A build day runs four hours or more, so every circuit is loaded to 80 % of its breaker
  (NEC 210.19(A) and 210.20(A)).
- **Voltage:** 200–240 V single-phase for the laser. A Raycus laser asks for 230 V ±10 %, so 208 V sits at the bottom of
  its range: on a 208 V circuit it needs a small buck-boost transformer (BOM line C08). The atomizer transformer's
  231 V line-to-neutral suits every maker.

**What fits where** (strict means every load at its maximum; the rows are recomputed in
[`../design/out/power-budget.md`](../design/out/power-budget.md) §2 from the facts on sheet E1.0, including the
transformer secondary's 40 A fuses):

| Route | What Facilities would do | 1 kW laser? | Largest laser |
|---|---|---|---|
| (a) 1PA-3,5 as it is, if 20 A at 208 V | nothing; it is PR 294's | no | 300 W, heater managed |
| **(b') a new 208 V 40 A two-pole circuit** | a 2-pole 40 A breaker in 1PA (or another 208 V panel), #8 copper in conduit to a lockable disconnect at the machine | **yes, with every load at its maximum** | about 1 kW strict, 1.35 kW heater managed |
| **(c') 400Y/231 V from the atomizer's 30 kVA transformer, the atomizer and the DED interlocked never to run together** | one of three: (1) one receptacle, two plugs; (2) a double-throw switch and a second receptacle; (3) a small 480Y/277 V-rated panel with key-interlocked breakers | **yes** | about 2.3 kW with the existing 40 A fuses |
| **(c'') a 45 kVA transformer and a panel on its secondary, both machines running** | a new transformer, a 70 A primary breaker and larger feeders, then a panel as in (c') | **yes** | about 2.4 kW |

## The questions (citing work order R4939)

Each answer has a place in the model: the key in [`../design/power_budget.py`](../design/power_budget.py)'s
`FACILITY` table to change, after which `python custom-ded/design/power_budget.py` reruns every scenario.

### A. Panel 1PA and circuit 1PA-3,5

| # | Question | Why it matters | Model key |
|---|---|---|---|
| A1 | What is panel 1PA's system voltage (208Y/120 V three-phase, four-wire?), its bus and main rating, and what feeds it? | Every 208 V scenario assumes 208Y/120 V. A 240 V panel would let a Raycus laser skip the buck-boost | `panel_1pa_volts` |
| A2 | Circuit 1PA-3,5: the breaker's rating and poles, the conductor size, whether the Type F receptacle was installed, and whether anything is plugged into it now. Its measured or calculated load? | The study's scenario (a) assumes 20 A. PR 294 has asked for this circuit for the LPBF's laser | `circuit_1pa35_amps` |
| A3 | How many spare spaces does 1PA have (a two-pole breaker needs two adjacent ones), and what is its calculated load against its rating? | Route (b') needs a 2-pole 40 A breaker; with the LPBF's 15 A two-pole circuit and a 20 A chiller circuit also asked for, 1PA may run short | `panel_1pa_spare_spaces`, `panel_1pa_spare_amps` |
| A4 | If 1PA can't take another 40 A two-pole load, which is the nearest 208Y/120 V panel that can? | Sets the length of the run, and so its cost | (cost in `routes.py`) |
| A5 | The route and length from the panel to the DED's place in the containment enclosure. We estimate 15–30 m | The conductor size (voltage drop under 3 %) and the labor | `run_length_m` in `routes.py` |

### B. The 480 V panel and the atomizer's transformer

| # | Question | Why it matters | Model key |
|---|---|---|---|
| B1 | Which 480 V panel feeds the atomizer's 40 A breaker? Its rating, its calculated or measured load, and its spare spaces and capacity | Route (c'') needs the transformer's primary breaker raised from 40 A to 70 A (a 45 kVA transformer draws 54 A at 480 V; NEC 450.3(B) allows 125 %) | `panel_480_spare_amps` |
| B2 | The transformer's nameplate: kVA, primary and secondary voltages, impedance, make and model. Sheet E1.0 draws **30 kVA**; the atomizer's maker recommended **45 kVA**. Which was installed? | If it is already 45 kVA, route (c'') is only a panel | `xfmr_kva` |
| B3 | The secondary: the conductor size from the transformer to the 60 A fused disconnect, the fuse size (40 A on the sheet), where the neutral is bonded, and whether anything else is on the secondary | The 40 A fuses, not the transformer, set what the secondary can give: the atomizer's 32 A leaves only 6 A per phase for a continuous load. Raising them to 60 A, if the conductors allow, gives about 11 A | `xfmr_secondary_ocpd_amps` |
| B4 | The atomizer's measured draw while melting, if anyone has logged it, and how long a run lasts | The study uses the nameplate 32 A (about 22 kVA) and treats a run as under three hours | `atomizer_amps`, `atomizer_continuous` |

### C. A receptacle, switch or panel on the 400Y/231 V secondary (routes c' and c'')

| # | Question | Why it matters |
|---|---|---|
| C1 | May a second machine be fed from the transformer's secondary, and which "never both at once" arrangement do you prefer? (1) **one receptacle, two plugs**: the DED gets the same IEC 60309 32 A 3P+N+PE plug as the atomizer and uses the existing receptacle; (2) **a double-throw (transfer) safety switch** after the existing fused disconnect, feeding either the atomizer's receptacle or a second one; (3) **a 480Y/277 V-rated panelboard** with the atomizer's and the DED's breakers key-interlocked | (1) costs almost nothing but needs the DED within a cord's reach of the receptacle and a person swapping plugs; (2) and (3) leave both plugged in |
| C2 | Where could a switch or panel go, given the transformer is above the door, with the working space NEC 110.26 requires in front of it? | The enclosure and room are small |
| C3 | For a 231 V or 400 V receptacle for the DED: IEC 60309 (230 V blue or 400 V red), or hardwired? How will the 400Y/231 V system be identified apart from the building's 208Y/120 V (NEC 210.5(C)), and kept from being interchangeable with it (NEC 406.4(F))? | A 230 V laser can't be allowed to plug into the wrong system |
| C4 | Where are the lockout points (OSHA 1910.147), and will the interlock be labeled? | Both machines are serviced by students |

### D. A 45 kVA transformer (route c'')

| # | Question | Why it matters |
|---|---|---|
| D1 | Is a 45 kVA transformer planned for the atomizer's plasma upgrade? The plasma unit draws 63 A at 400 V, about 44 kVA, so even on 45 kVA the DED and the plasma atomizer could not run together | Decides whether (c'') is worth it, or (c') is the same thing sooner |
| D2 | What would the swap take on the 480 V side: a 70 A primary breaker, primary conductors, a 65 A secondary (80 A protection), and the mounting above the door? | Cost |
| D3 | The lead time for a 45 kVA, 480 V delta to 400Y/231 V unit. That secondary is not a standard US rating | Schedule |

### E. The containment enclosure

| # | Question | Why it matters |
|---|---|---|
| E1 | Is the containment enclosure an unclassified location, or a Class II (combustible dust) location under NEC 500 and 502? Its 120 V receptacles are in NEMA 12 housings | Sets what the DED's disconnect, receptacle and electrical cabinet must be |
| E2 | Can the DED's circuit enter the enclosure where the receptacle circuits do? | The route |

### F. Cost, lead time and process

| # | Question |
|---|---|
| F1 | For each route ((b'), each version of (c'), and (c'')): your cost estimate and lead time, including design, permit and inspection. Is it a revision to R4939 or a new work order? |
| F2 | Who designs it (Facilities' engineer or a consultant), who installs it, and who inspects it? |
| F3 | The account it is charged to, and any minimum charge for a work order |

### G. The other Facilities items for the DED (asked in the same request)

| # | Question | The DED's number |
|---|---|---|
| G1 | The clear width and height of CB 154's door or doors (door open to 90°, stops in place) and of the containment enclosure's strip-door opening | The welded frame is 850 mm deep (871 mm overall) and 1,992–2,142 mm tall ([`cb154-doors.md`](cb154-doors.md)) |
| G2 | The floor's rated load where the DED would stand | About 625 kg on four feet (estimate, `../cad/`), 687 kg with the rack variant |
| G3 | The LPBF's chilled-water questions (`desktop-lpbf/fast-track/day0/chilled-water-questions.md` on PR 294's branch), with the DED's numbers and both machines on the same branch | 2.0 L/min typical, 3.8 L/min design, 4.25 kW design heat, returning at about 23 °C ([`../design/cooling.md`](../design/cooling.md)) |
| G4 | A duct from the DED's HEPA outlet to the building exhaust | Argon purge at up to 100 L/min, then 25 L/min while depositing, plus the extractor ([`../design/architecture.md`](../design/architecture.md) §6) |
| G5 | Can CB 154's HVAC take the DED's heat? | About 1.5 kW into the room while depositing with a water-cooled laser, 2.9–3.3 kW with an air-cooled one (`../design/out/power-budget.md` §4) |

## What to measure on site before ordering

The receptacle the atomizer uses (and its cord reach), the wall space by the transformer, the run from panel 1PA to
the DED's spot, the doors (G1), and where the DED, its rack and the LPBF stand.
