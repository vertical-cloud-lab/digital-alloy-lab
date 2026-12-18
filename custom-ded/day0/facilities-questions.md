# CB 154: what BYU Facilities must answer before the copper DED's 1 kW laser has a circuit

For [issue 512](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/512) (ping 1 of the copper DED study,
issue 469 and PR 471), 2026-12-17; Facilities' walkthrough folded in on 2026-12-18. **Nothing here has been sent;
nobody has been contacted.** The one-page message to
send is [`facilities-request.md`](facilities-request.md); this page holds every question with the reason for it and
what each answer changes. The routes, their sizing and their cost are in [`out/routes.md`](out/routes.md) (written by
[`routes.py`](routes.py)); the loads are in [`../design/out/power-budget.md`](../design/out/power-budget.md).

**Both machines, after the walkthrough.** The aluminum LPBF (FT-1, PR 294) needs circuits in the same room. BYU
Facilities (their electrical designer and an electrician) walked CB 154 on the morning of 2026-12-17
([issue 455](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/455#issuecomment-7810836166)): 208 V is the design voltage, and FT-1's laser gets a new 208 V circuit through an existing
conduit, about $1,000 and a day of work. Sterling's work order for FT-1 (Dec 17–18) asks for a 20 A two-pole breaker
on it, a lockable disconnect and a dedicated 120 V 20 A circuit for FT-1's chiller. So FT-1's circuits are settled,
these questions are CuDED-1's, and the twist-lock (question A7) picks its plan.
[`out/circuits.md`](out/circuits.md) (written by [`circuits.py`](circuits.py)) gives who gets which circuit for each
answer.

## What is known about CB 154's power

Three sources:
- **The drawing:** sheet E1.0 (2026-05-29) of Facilities work order **R4939**, "Add new containment lab", as the LPBF
  summarized it (`desktop-lpbf/fast-track/day0/cb154-facility.md` on PR 294's branch; the drawing itself is in a
  private lab repo).
- **The room as built:** seven short videos the PI filmed on 2026-12-16, read frame by frame in byu-vcl PR 441
  ([`docs/lab-tour/electrical/README.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/32cb492/docs/lab-tour/electrical/README.md),
  public, with the frames). Where the two differ, the videos win.
- **Facilities' walkthrough of 2026-12-17,** as Sterling recorded it ([issue 455](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/455#issuecomment-7810836166)): the twist-lock is 208 V;
  no 220/240 V without a transformer; a new 208 V circuit of about 30 A for FT-1's laser inside the enclosure, through
  an existing conduit, about $1,000 and a day of work, feasible before the end of the year; the receptacle picked from
  the laser's cut sheet (NEMA L6-20R suggested, in [Sterling's follow-up](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/512#issuecomment-7810837835)). It doesn't name the panel or
  the conduit for FT-1's circuit, or say whether the twist-lock is free.

| Equipment | Sheet E1.0 | As built (videos, 2026-12-16) |
|---|---|---|
| Atomizer's transformer | **30 kVA**, 480 V to 400Y/231 V, above the door | **45 kVA**: nameplate Federal Pacific T48LH40-45, 480 V delta to 400Y/231 V, 4.30 % impedance, 455 lb, taps 433–504 V. On the floor by the sealed door 154-1 |
| Its feeder | a 480 V panel "1LA", 40 A three-pole breaker, 60 A disconnect | disconnect Square D VHU362 (60 A, 600 V, not fused), hand-labeled **"1LH-2,4,6 Feeds X-former"**: panel 1LH. The panel and breaker aren't shown |
| Its secondary | 60 A disconnect fused at 40 A | Square D VH362 (60 A, 600 V), "from x former to equipment", three Bussmann FRS-R-40 (40 A, Class RK5). Both disconnects hang on the enclosure's face by door 154-2 |
| Atomizer (Amazemet rePowder, induction): 400 V three-phase, 32 A | IEC 60309 32 A 3P+N+PE receptacle | a red IEC 60309 receptacle (the 380–415 V color) on the enclosure wall, fed from the VH362. Its rating isn't legible |
| Atomizer's heat exchanger: 230 V single-phase, 10 A | **1PA-3,5**, a two-pole circuit to a Type F receptacle | **no Type F receptacle.** The heat exchanger plugs into the atomizer's own outlet (32 A plug); the box beside it has a blank cover, "not being used" |
| 120 V receptacles | NEMA 5-20 on 1PA-4, -10, -12, -14, -16, -18; GFCI on 1PA-20 | as drawn, as far as the videos show; circuit numbers aren't marked |
| (not on E1.0) | | **a Hubbell 30 A twist-lock under a plate engraved "120/208V 3Ø 5W"** in the sink backsplash. Its panel and circuit aren't shown |

Panel 1PA's system is 208Y/120 V by inference from the walkthrough (208 V at the sink; no 220/240 V without a
transformer). Not known from any source: panel 1PA's rating, load and spare spaces; the breaker on 1PA-3,5 and whether
it runs to the blank box; which panel feeds FT-1's new circuit, which conduit it will use and how full it is; panel
1LH's rating, load and spare capacity; the size of the conductors on both sides of the transformer; and what the
twist-lock is for and whether it is free.

Three things follow:
- **FT-1's 400 W laser gets a new 208 V circuit, and its chiller a new 120 V 20 A one** (the work order). IPG wants a
  breaker of 20 A or less, which the twist-lock's 30 A isn't, so the twist-lock goes to the DED if it is free, and
  1PA-3,5 is nobody's ([`out/circuits.md`](out/circuits.md)).
- **The transformer is already 45 kVA**, so running the DED and the atomizer together needs no new transformer: only
  larger fuses and a larger primary breaker, if the conductors allow, and a small panel to split the secondary (route
  (c'') below).
- **A 120/208 V three-phase 30 A receptacle already exists.** If its circuit is free, a JPT- or IPG-class 1 kW laser
  fits it with every load at its maximum (route (b'')).

## What CuDED-1 needs

From [`../design/out/power-budget.md`](../design/out/power-budget.md):

- **The laser:** a 1 kW water-cooled fiber laser draws 2.5–4.0 kW from the wall at most, by the makers' documents: JPT
  3.0 kW, IPG about 2.5 kW (an estimate), and the BOM's Raycus RFL-C1000 **4.0 kW** (its user guide, Table 5). A
  1.5 kW laser, which costs about the same (decision 3), draws 4.0–5.4 kW.
- **Everything else:** 3.0 kW at most (a 1.5 kW plate heater, motion, two powder feeders, controls, the cooling pump and
  a HEPA extractor), about 1.3 kW while depositing. The two powder feeders are 120 V devices.
- **In all:** about 6.4 kVA at most with a JPT-class laser (30.6 A at 208 V single-phase), 7.4 kVA with the Raycus.
- **A continuous load.** A build day runs four hours or more, so every circuit is loaded to 80 % of its breaker
  (NEC 210.19(A) and 210.20(A)).
- **Cooling:** building chilled water through a plate exchanger ([`../design/cooling.md`](../design/cooling.md)). If
  Facilities refuses the tie-in, a chiller of its own (TEYU CWFL-1000BNP: 3.25 kW and 15.6 A at most, 220–240 V)
  needs its own two-pole 20 A circuit, or a circuit for the whole DED on a 208 V route: 60 A with a JPT- or IPG-class
  laser, 70 A with the BOM's Raycus ([`../design/out/power-budget.md`](../design/out/power-budget.md) §7).
- **Voltage:** 208 V single-phase for the laser, the design voltage since the walkthrough. The Raycus RFL-C1000 and
  JPT ask for 220 V ±10 % (198–242 V), IPG for 200–240 V. 208 V is inside all three at its nominal value, but ANSI C84.1 allows as little as 187 V at the
  equipment on a 208Y/120 V system, so a 208 V route may need the 208 to 230 V buck-boost (BOM line C08). The
  transformer's 231 V line-to-neutral is inside every maker's range at nominal; on the same basis it can reach 243 V
  with no load, over IPG's 240 V, and dip to about 202 V with both machines running ([`out/routes.md`](out/routes.md)
  §4). A tap that lowers the secondary 2.5 % would bring the top to about 236 V but the floor with both running to
  about 197 V, under every laser's minimum, so readings at no load and under load (B2) decide the tap.

**What fits where** (strict means every load at its maximum; written by [`routes.py`](routes.py) from
[`../design/power_budget.py`](../design/power_budget.py), so it follows the facts above):

<!-- fits-table:start -->
| Route | What Facilities would do | JPT-class 1 kW | BOM's Raycus 1 kW | Raycus 1.5 kW (the highest draw) | Largest laser, strict (JPT-class / Raycus-class) |
|---|---|---|---|---|---|
| (a) 1PA-3,5 as it is, if 20 A at 208 V | nothing; FT-1's laser gets a new circuit instead (the walkthrough) | no | no | no | none / none (250 W JPT-class or 400 W IPG-class with the heater capped, A10) |
| (b'') The existing 120/208 V three-phase 30 A twist-lock, if its circuit is free | Confirm the circuit is free and dedicated, label it, and extend it in EMT from the sink into the enclosure (about 9 m) to an L21-30R at the DED; blank the sink's receptacle so the circuit serves the DED only | yes | no | no | 1,200 W / 900 W |
| (b') A new 208 V 40 A two-pole circuit (with a neutral) from panel 1PA | A 2-pole 40 A breaker in 1PA, #8 copper (two hots and a neutral) and a #10 ground in 3/4 in. EMT, about 25 m, to a lockable 60 A disconnect and a 50 A receptacle at the DED (NEMA 14-50R, or the locking CS6369, picked from the laser's cut sheet), or hardwired | yes | only with the heater capped (A10) | no | 1,050 W / 800 W |
| (b'50) A new 208 V 50 A two-pole circuit (for the BOM's Raycus) | As (b') with a 50 A breaker: #8 copper (75 C terminations; #6 on a long run, for voltage drop), the same disconnect and 50 A receptacle | yes | yes | no | 1,600 W / 1,200 W |
| (b'60) A new 208 V 60 A two-pole circuit (for a 1.5 kW laser) | As (b') with a 60 A breaker, #6 copper and a 60 A pin-and-sleeve receptacle (a 50 A one can't go on a 60 A circuit), or the DED hardwired to the disconnect | yes | yes | yes | 2,100 W / 1,600 W |
| (c'1) One receptacle, two plugs: the DED shares the atomizer's IEC 60309 receptacle | Confirm the receptacle's rating (B3: a 30 A listing on 40 A fuses doesn't meet NEC 210.21(B)(1) for either machine) and that it may serve either machine; label it; nothing installed | yes | yes | no | 1,750 W / 1,300 W |
| (c'2) A double-throw safety switch after the VH362, and a second receptacle | A 60 A 600 V three-pole double-throw switch fed from the VH362, the atomizer's feed re-terminated, and a 63 A (UL 60 A) IEC 60309 receptacle for the DED about 8 m away (it sits behind the 40 A fuses) | yes | yes | yes | 2,300 W / 1,750 W |
| (c'3) A panel on the secondary with key-interlocked breakers | A 480Y/277 V-rated panel fed from the VH362, a 3-pole breaker for each machine (30 A for the DED), a Kirk-key interlock on each, and a 32 A (UL 30 A) receptacle for the DED | yes | yes | no | 1,750 W / 1,300 W |
| (c'') Both at once on the 45 kVA: a panel on the secondary, 60 A fuses, a 60 A primary breaker | Breaker 1LH-2,4,6 raised from 40 to 60 A and the VH362's fuses from 40 to 60 A (with #6 conductors where the present ones are smaller); a 480Y/277 V-rated panel after the VH362 with a 40 A 3-pole breaker for the atomizer and a 30 A 3-pole breaker for the DED | yes | yes | no | 1,600 W / 1,200 W |
| (c) the 45 kVA as found, both running | nothing | no | no | no | none (the 40 A fuses leave 6.4 A) |
<!-- fits-table:end -->

## The questions (citing work order R4939)

Each answer has a place in the model: the key in [`../design/power_budget.py`](../design/power_budget.py)'s
`FACILITY` table to change, after which `python custom-ded/design/power_budget.py`,
`python custom-ded/day0/routes.py` and `python custom-ded/day0/circuits.py` rerun every scenario, route and plan.

### V. The walkthrough of 2026-12-17

| # | Question | Why it matters | Model key |
|---|---|---|---|
| V1 | Anything else you found on December 17 beyond what the PI noted (208 V at the sink; FT-1's new circuit): panel 1PA's directory, spare spaces, rating and present load; 1PA-3,5's breaker and where it ends; the twist-lock's panel and breaker; anything about the transformer's feeder | Answers A2, A3, A7, A9 and A11 at once, and picks one of the two plans in [`out/circuits.md`](out/circuits.md) | several |
| V2 | Is the loose MC cable end on the enclosure roof live? byu-vcl PR 441 found one with an orange wire nut and no box (inventory id `mc-end`, x 4.3 m, y 0.7 m), beside other loose MC cables with unreadable tape labels | A splice belongs in a box (NEC 300.15); while an electrician is in the room it costs minutes, and the DED's or FT-1's runs may cross that roof | none (safety, not a fact in the budget) |

### A. Panel 1PA, circuit 1PA-3,5 and the twist-lock

| # | Question | Why it matters | Model key |
|---|---|---|---|
| A1 | What is panel 1PA's system voltage? **Mostly answered on Dec 17:** 208 V at the sink's twist-lock, and 220/240 V would need a transformer, so 208Y/120 V; please confirm for 1PA itself. Still open: its bus and main rating, and what feeds it | Every 208 V route assumes 208Y/120 V at 1PA | `panel_1pa_volts` |
| A2 | Circuit 1PA-3,5: the breaker's rating and poles, the conductor size, and where it ends (the blank-covered box beside the atomizer's heat exchanger?). Is anything on it? Will FT-1's new circuit reuse its breaker or conduit? | Lower priority since the walkthrough: FT-1's laser gets a new circuit, so 1PA-3,5 picks no plan. If it is live and free, it could take the DED's own chiller (two-pole 20 A) should the chilled-water tie-in be refused | `circuit_1pa35_amps`, `circuit_1pa35_live` |
| A3 | How many spare spaces does 1PA have (a two-pole breaker needs two adjacent ones), and what is its calculated load against its rating? | Both machines need 3 to 6 new spaces (FT-1's 3 or 4 of them: its work order's 3, and one more if the rest of FT-1 needs a new circuit), depending on A7 and A9, and add up to about 41 A on 1PA's busiest phase (44 A with the BOM's Raycus on 50 A; [`out/circuits.md`](out/circuits.md) §4 and §6) | `panel_1pa_spare_spaces` |
| A4 | If 1PA can't take another 40–50 A two-pole load, which is the nearest 208Y/120 V panel that can? | Sets the length of the run, and so its cost | `RUN_M` in `routes.py` |
| A5 | The route and length from the panel to the DED's place in the containment enclosure. We estimate 15–40 m, 25 m expected | The conductor size (voltage drop under 3 %) and the labor | `RUN_M` in `routes.py` |
| A6 | Could the new circuit carry a neutral as well (120/208 V: two hots, neutral and ground, on a NEMA 14-50R or hardwired)? And what voltage does 1PA hold under load (a reading at the panel)? | The DED's two powder feeders are 120 V devices (Powder Motion Labs X3W, 120 VAC 1 A each); a neutral saves a control transformer. ANSI C84.1 allows 187 V at the equipment on a 208 V system, below every laser's floor (198–207 V), so a reading decides whether the 208 to 230 V buck-boost (BOM C08) is needed | `UTIL_208_RANGE_A` in `routes.py` |
| A7 | **The 30 A twist-lock in the sink backsplash ("120/208V 3Ø 5W"; 208 V, as Facilities confirmed on Dec 17):** which panel and breaker feed it, is the circuit dedicated, what was it installed for, and is it free? Is it GFCI-protected? Could the DED use it, extended in conduit to the DED's spot, with the sink's receptacle blanked and a standard three-pole breaker? | **It picks the DED's plan.** If it is free, a JPT- or IPG-class 1 kW laser fits it today with every load at its maximum (route (b'')), for about $1,500 ($600–3,000) with the run into the enclosure, or about $850 scaled to Facilities' figure. If Facilities plans to feed FT-1's laser from it, it isn't free. The Raycus RFL-C1000 doesn't (25.3 of 24 A on its worst line). Within 6 ft of a sink, NEC 210.8(B) asks for GFCI protection, three-phase receptacles up to 100 A included since 2017 ([IAEI](https://iaeimagazine.org/electrical-fundamentals/gfci-code-requirements-how-unsafe-workarounds-became-a-thing-of-the-past/); [IAEI on 210.8](https://iaeimagazine.org/electrical-fundamentals/ground-fault-circuit-interrupter-gfci-protection/)). A Class A GFCI trips at 6 mA and may not trip below 4 mA, which a laser's line filters can reach; at the DED, well over 6 ft from the sink, the receptacle needs none | `twistlock_amps`, `twistlock_free` |
| A8 | **FT-1's chiller** (TEYU CW-6000DN, 110 V, 7.5–17.4 A): **in FT-1's work order** as a dedicated 120 V 20 A circuit. Sized from its nameplate: 20 A, or 25–30 A with #10 copper if its minimum circuit ampacity is over 20 A (NEC 440.4(B), 440.32) | E1.0's seven 120 V 20 A circuits (1PA-4, -10, -12, -14, -16, -18, -20) are all assigned, and FT-1 moved from the chilled-water loop to a chiller of its own on Dec 17 (PR 294's `budget-35k/README.md`). For FT-1's work order, not the DED's request | `NEEDS` (L-C) in `circuits.py`; `ft1_work_order_filed` in `power_budget.py` |
| A9 | Is 1PA-12 free? E1.0 drew it (NEMA 5-20R) for a planned 120 V metal printer whose maker asked for 35 A. If the printer isn't there, may the rest of FT-1 (15.2 A at most) use it? | Saves one new circuit on FT-1's visit, about $350 scaled to Facilities' figure (in the chiller's new conduit) ([`out/circuits.md`](out/circuits.md) §4) | `circuit_1pa12_free` |
| A10 | Would you size the DED's supply with its substrate heater capped while the laser is on? A hardwired interlock (a contactor that drops cartridges while the laser is enabled) would hold the heater at its hold power, about 560 W of its 1.5 kW | NEC 670.4(A) counts resistance heating at 125 % of its full-load rating whatever else runs, so a cap counts only if you accept it as the heater's rating. Only the BOM's Raycus on a 40 A circuit depends on it (35.7 A strict, 31.2 A capped, against 32 A); the request asks for 50 A (b'50) for that laser instead, so this is a fallback | the `managed` mode in `power_budget.py` |
| A11 | **FT-1's new circuit:** which panel feeds it, and which conduit will it use (the one E1.0 drew for 1PA-3,5 to the blank box, or the twist-lock's?), what size, and how full? Could the DED's 40–50 A circuit go through it, with a short spur on to the DED? | If it can, the new 40 A circuit (b') drops from about $4,500 to about $3,500 by the model, or from about $2,000 to about $1,500 scaled, on FT-1's visit ([`out/circuits.md`](out/circuits.md) §4). Three #8 and a #10 ground on top of FT-1's circuit need a 3/4 in. EMT or larger (NEC Chapter 9), and five current-carrying conductors take 80 % (NEC 310.15(C)(1)): #8 still carries 44 A, enough for 40 A but not for 50 A, which needs #6 and a 1 in. conduit ([`out/circuits.md`](out/circuits.md) §4) | `via_ft1_conduit` and `shared_size` in `circuits.py` |

### B. Panel 1LH and the atomizer's transformer

| # | Question | Why it matters | Model key |
|---|---|---|---|
| B1 | Panel 1LH (the label on the transformer's feeder disconnect; E1.0 says 1LA): its rating, its calculated or measured load, and its spare capacity. The size of breaker 1LH-2,4,6 (40 A on E1.0) and of the conductors from it to the VHU362 disconnect and on to the transformer. Could that breaker be raised to 60 A? | Route (c'') needs the primary breaker at 60 A (a 45 kVA transformer draws 54.1 A at 480 V; with secondary protection, NEC 450.3(B) allows up to 250 % on the primary). Today's 40 A breaker holds the secondary to about 48 A in all | `xfmr_primary_breaker_amps`, `panel_1lh_spare_amps` |
| B2 | The transformer's tap setting, and the secondary's voltage at no load and with the atomizer running | The laser's input range; the nameplate shows taps from 433 to 504 V | `xfmr_secondary_volts` |
| B3 | The secondary: the conductor size from the transformer to the VH362 and on to the atomizer's receptacle, where the neutral is bonded, whether anything else is on the secondary, and the listed rating of the atomizer's IEC 60309 receptacle ("32 A" devices are usually listed at 30 A in the US, and a single receptacle on an individual branch circuit must be rated at least the circuit's rating, NEC 210.21(B)(1)). Could the VH362's fuses go to 60 A? | The 40 A fuses, not the transformer, set what the secondary gives: with the atomizer running they leave 6.4 A for a continuous load. Routes (c'1) and (c'2) keep them; route (c'') needs 60 A | `xfmr_secondary_ocpd_amps` |
| B4 | The atomizer's measured draw while melting, if anyone has logged it, and for how long it draws it. Do its heat exchanger and vacuum pump, which plug into its own outlets, run for the whole run? | The study uses the nameplate 32 A (about 22 kVA) and treats it as non-continuous: a run takes about 6 h of a day in the campaign twin (`../compare/README.md` §3), but the induction module melts for only part of it. Under NEC 100, a load is continuous if its maximum current lasts 3 h or more. The heat exchanger's 10 A (E1.0) likely runs all day: counted as continuous, it takes route (c'')'s 22.4 A for the DED down to 20.4 A on that phase. It changes only route (c'') | `atomizer_amps`, `atomizer_continuous` |

### C. A receptacle, switch or panel on the 400Y/231 V secondary (routes c'1–c'3 and c'')

| # | Question | Why it matters |
|---|---|---|
| C1 | May a second machine be fed from the transformer's secondary, and which arrangement do you prefer? **Never both at once:** (1) **one receptacle, two plugs**: the DED gets the same IEC 60309 plug as the atomizer and uses the existing receptacle; (2) **a double-throw (transfer) safety switch** after the VH362, feeding either the atomizer's receptacle or a second one; (3) **a 480Y/277 V-rated panelboard** with the atomizer's and the DED's breakers key-interlocked. **Both at once:** (4) a panelboard on the secondary with a breaker for each machine, the VH362's fuses raised to 60 A and the primary breaker to 60 A | (1) costs almost nothing but needs the DED within a cord's reach of the receptacle and a person swapping plugs; (2) and (3) leave both plugged in; (4) lets both run |
| C2 | Where could a switch or panel go? Both disconnects are on the enclosure's face by door 154-2 and the transformer is on the floor by door 154-1; what working space (NEC 110.26) is there? | The enclosure and room are small |
| C3 | For the DED's receptacle on the secondary: IEC 60309 (380–415 V, red), or hardwired? How will the 400Y/231 V system be identified apart from the building's 208Y/120 V (NEC 210.5(C)), and kept from being interchangeable with it (NEC 406.4(F))? | A 230 V laser can't be allowed to plug into the wrong system |
| C4 | Where are the lockout points (OSHA 1910.147), and will the interlock be labeled? | Both machines are serviced by students |
| C5 | The atomizer's maker recommended 45 kVA for a later plasma upgrade (400 V, 63 A, 24.5 kW, as the LPBF's
`cb154-facility.md` quotes it: 63 A reads as the supply's rating, since 24.5 kW is about 35 A at 400 V). Is that upgrade planned? | The plasma unit would use the whole transformer, so with it the DED could only run interlocked against the atomizer, or on a 208 V route |

### D. The containment enclosure

| # | Question | Why it matters |
|---|---|---|
| D1 | Is the containment enclosure an unclassified location, or a Class II (combustible dust) location under NEC 500 and 502? Its 120 V receptacles are in NEMA 12 housings | Sets what the DED's disconnect, receptacle and electrical cabinet must be |
| D2 | Can the DED's circuit enter the enclosure where the receptacle circuits do? | The route |

### E. Cost, lead time and process

| # | Question |
|---|---|
| E1 | For each route ((b''), (b'), each version of (c'), and (c'')): your cost estimate and lead time, including design, permit and inspection. Is it a revision to R4939, an addition to FT-1's work order, or a new work order? (For FT-1's laser circuit you gave about $1,000 and a day of work on Dec 17; [`out/circuits.md`](out/circuits.md) §5 scales the model to it. Did that include the lockable disconnect asked for afterward?) |
| E2 | Who designs it (Facilities' engineer or a consultant), who installs it, and who inspects it? |
| E3 | The account it is charged to, your labor rate, and any minimum charge for a work order. Does a small job like the Dec 17 one carry design hours, a permit or a contingency, or only labor and materials? |

### F. The other Facilities items for the DED (asked in the same request)

| # | Question | The DED's number |
|---|---|---|
| F1 | The clear width and height of CB 154's entrance door (door open to 90°, stops in place) and of the containment enclosure's strip-door opening | The welded frame is 850 mm deep (871 mm overall) and 1,600 mm tall without its hood; what is recorded is in [`cb154-doors.md`](cb154-doors.md) |
| F2 | The floor's rated load where the DED would stand | About 625 kg on four feet (estimate, `../cad/`), 687 kg with the rack variant |
| F3 | The chilled-water tie-in for the DED: the LPBF's chilled-water questions (`desktop-lpbf/fast-track/day0/chilled-water-questions.md` on PR 294's branch), with the DED's numbers. FT-1 has moved to a chiller of its own and put its loop on the later list, so for now only the DED asks. If the tie-in is refused, the DED's own chiller needs a circuit (A8's kind, two-pole 20 A; [`../design/out/power-budget.md`](../design/out/power-budget.md) §7) | 2.0 L/min typical, 3.8 L/min design, 4.25 kW design heat, returning at about 23 °C ([`../design/cooling.md`](../design/cooling.md)) |
| F4 | A duct from the DED's HEPA outlet to the building exhaust | Argon purge at up to 100 L/min, then 25 L/min while depositing, plus the extractor ([`../design/architecture.md`](../design/architecture.md) §6) |
| F5 | Can CB 154's HVAC take both machines' heat? | While both run: 3.9–4.6 kW with the DED on the tie-in (FT-1's chiller puts 1.9–2.5 kW into the room), 7.1–8.9 kW if the DED has a chiller too ([`out/circuits.md`](out/circuits.md) §7). The DED alone: about 1.5 kW with a water-cooled laser on the tie-in, 2.9–3.3 kW with an air-cooled one (`../design/out/power-budget.md` §4) |

## What to measure on site before ordering

Panel 1PA's directory and 1PA-3,5; which breaker feeds the twist-lock, and whether it is a GFCI; the conduit FT-1's new
circuit will use, its size and fill; the conductors at the two disconnects; the
receptacle the atomizer uses (its rating and cord reach); the wall space by the disconnects; the run from panel 1PA to
the DED's spot; the entrance door and the strip doors (F1); where the DED, its rack and the LPBF stand; and FT-1's
chiller nameplate (its minimum circuit ampacity, A8).
