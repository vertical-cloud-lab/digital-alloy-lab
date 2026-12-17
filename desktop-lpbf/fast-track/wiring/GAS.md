# FT-1's gas details: relief, flow cap, gauge, purge ports, decay test and the main valve (issue 488)

Chapter 4 of the every-step video (`video/every-step/GAPS.md`, ch4) shows these as missing. The numbers come from
[`gas_calc.py`](gas_calc.py), which reuses `fast_track.py`'s `gas_line()`, and are written to
[`out/gas-calc.md`](out/gas-calc.md). Every number carries a label:
- **source:** a maker's document;
- **model:** `fast_track.py` or `gas_calc.py`;
- **estimate:** this design's judgment.

The drawings are in [`drawings/`](drawings/README.md).

## The decisions in short

| Item | Decision | Basis |
|---|---|---|
| Main valve G-01 | Goes **between the flow-cap orifice and the main needle valve**, ahead of the flowmeter. At 30 psig it drops 0.67 psi there; after the meter it drops 163 mbar and skews the reading. | model (`gas_line()`) |
| Flow cap | **O'Keefe No. 81 metal orifice** (0.081 in., 303 SS, 1/4 NPT male hex nipple: `E-81-SS` in O'Keefe's part scheme), right after the regulator. 96.7 std L/min of argon at 30 psig in Provo, which is 114.6 L/min in the box. | source (O'Keefe Cat. 11 chart) + model |
| Regulator | Set to 30 psig and **locked**: a tamper cap, or the knob wired. A **40 psig line relief** follows it, so the cap can't exceed 119 std L/min (142 L/min in the box). | estimate |
| Box relief (E6) | **A dead-weight pallet relief on the door's top, set to R = 18.5 mbar.** Seat Ø32, pallet 161 g, trimmed by washers at 8.7 g/mbar. It lifts 0.62 mm at the cap. If a ~0.03 psi check valve replaces the CB75, re-trim it to 15 mbar. No catalog valve publishes its flow at these pressures. | model + estimate |
| Door-top vent | A 3/8 in. bulkhead union at the door's highest point, then a **3/8 in. tube ball valve, Cv about 1.5** (Swagelok 40G class, SS-43GS6). It drops 1.2 mbar at the 20 L/min purge. | source (Swagelok: Cv 1.5) + model |
| Purge diffuser | A **sintered 316 muffler (1/4 NPT, about 40 µm)** low on the box's left wall, fed by a **manual 3-way ball valve** that switches the meter's outlet between the T3 nozzle and the diffuser. | CFD R3.3 + estimate |
| Box pressure gauge | **Dwyer Magnehelic 2010** (0-10 in. w.c., i.e. 0-24.9 mbar, minor division 0.2 in. = 0.5 mbar, ±2% FS) on the gas panel's face. Its high port goes to a tap high on the box's back wall. PR 517's G6b transmitter tees into the same line. | source (Dwyer, Global Test Supply) |
| Decay test | Plug the exhaust and raise the box to +5.0 in. w.c. Pass: **at least 83 s to fall to +3.0 in. w.c.**, a leak of ≤ 0.1 L/min at +10 mbar (5% of the 2 L/min dwell flow). The final pass mark belongs to the commissioning run. | model + estimate |

## 1. The argon line, re-plumbed

```
cylinder/changeover -> regulator (30 psig, locked) -> 40 psig line relief (tee) -> hose (G10c)
  -> inlet adapter -> O'Keefe No. 81 orifice (flow cap) -> tee A
       tee A -> G-01 (8077K237, main, NC) -> main needle valve (Cv ~0.3-0.4, knob through the panel) -> tee B
       tee A -> low-flow needle valve (7833K76) -> G-02 (ASCO 8262G022, dwell, NC)               -> tee B
  tee B -> RMC-104 inlet (bottom) ... RMC-104 outlet (top) -> tee 3 (G-03 vent, NC) -> 3-way purge valve
       3-way: RUN  -> 3/8 in. feed -> box bulkhead -> T3 nozzle
              PURGE -> 3/8 in. tube -> box bulkhead (left wall, low) -> sintered diffuser
```

- **Why G-01 moves ahead of the meter.** At 86 L/min, the 8077K237 (Cv 0.58, max 55 psi; source) drops
  **0.67 psi** at 30 psig, which nothing downstream notices. After the meter it drops **163 mbar** at the line's
  pressure (model, `gas_line()`). That adds to the rotameter tube's pressure, so the reading shifts (the meter's
  gas correction goes as the square root of the tube's absolute pressure, so it reads about 7% low; model). The drawn panel
  has G-01 at the meter's outlet height; [`drawings/gas-panel-plate`](drawings/README.md) re-lays it.
- **Both needle valves now sit ahead of the meter.** The meter's tube then stays near the box's pressure plus the
  feed's drop, which is what `fast_track.rmc_reading()` assumes. The RMC-104 has no valve of its own (the valved
  model is the RMC-104-SSV; parts.csv G1b).
- **The main needle valve** has to pass 72.5 std L/min from the 22.5 psig left after the orifice (model: the orifice
  runs at 75% of its choked flow, a pressure ratio of about 0.82). Choked, that takes Cv 0.19, so pick a valve with
  Cv 0.3-0.4 to work mid-stroke: Swagelok's 1-series regulating needle valve class (Cv about 0.37; estimate, check
  the catalog), panel-mounted through hole P3.
- **The 2 L/min dwell** stays on the low-flow needle valve and G-02, as in G7.
- **The meter** reads the dwell's 2 L/min as nothing: its scale starts at 17.7 L/min in the box (model). At 86 L/min
  it reads 184 SCFH of air, and 244 at the cap (model).

## 2. The flow cap: O'Keefe No. 81

`fast_track.py` sized the cap at 100 std L/min (`CAP_SLPM`, an estimate). For a sharp-edged orifice (Cd 0.61) that
is 2.59 mm. O'Keefe's metal orifices are drilled in a thick plate and flow more. Their chart (Cat. 11, (c) 2006, air
at 70 F, Type B; source) gives the flows at 30 psig below. The model converts them to argon in Provo: argon's
choked flow is 0.903 of air's in standard volume, and Provo's 30 psig is 0.949 of the chart's absolute pressure.

| No. | Ø in. (mm) | Cv (source) | air, SCFH (source) | argon at 30 psig, std L/min (model) | in the box, L/min (model) | at 40 psig, box L/min (model) |
|---|---|---|---|---|---|---|
| 79 | 0.079 (2.01) | 0.14 | 222 | 89.8 | 106.4 | 131.5 |
| **81** | **0.081 (2.06)** | **0.15** | **239** | **96.7** | **114.6** | **141.6** |
| 86 | 0.086 (2.18) | 0.17 | 265 | 107.2 | 127.0 | 157.0 |

- **No. 81** is the size nearest the 100 std L/min the model was built on, and it sits 33% over the T3's 72.5. Its
  diameter tolerance is ±0.0005 in. (source), which is ±1.2% in flow (model).
- **Where it goes:** right after the regulator, ahead of everything else. It stays choked while its outlet is under
  56.9 kPa gauge (model: argon's critical ratio 0.487). A wide-open needle valve, the feed and the box together stay
  far under that, so the cap holds for any setting downstream.
- **Part:** the E type (1/4 NPT male hex nipple) in 303 SS: `E-81-SS` in O'Keefe's part scheme. That number is
  inferred from the scheme, not quoted, so check it with O'Keefe or a distributor when ordering.
- **The cap only holds at the regulator's pressure.** The choked flow scales with the absolute pressure upstream:
  119 std L/min at 40 psig, 154 at G-01's 55 psi limit (model). The 25GX regulator turns to 145 psig, so:
  - **lock its knob at 30 psig**, with a tamper cap or the knob wired;
  - **fit a 40 psig line relief after it**: a brass 1/4 NPT ASME pop-safety valve preset to 40 psig, for inert
    gas (class part, not chosen; estimate $30-60).

  A failed-open regulator seat is beyond this. A 1/4 in. pop-safety valve passes on the order of the 25GX's seat
  (about 950 std L/min at Cv 0.042 from 2000 psig, model), so the line relief also covers a regulator failure in
  order of magnitude. That calculation, and the performance level, belong to the remaining-gaps run for
  installation, power and safety.
- **PR 517's changeover (G2c)** brings its own line regulator, 0-125 psig. The same lock and line relief apply to
  it.

## 3. The box relief (E6): a dead-weight pallet on the door's top

**The window.** The relief must stay shut while lasing with a loaded HEPA (with `RELIEF_MARGIN_MBAR` 2 mbar over that
pressure) and pass the cap under +20 mbar (`RELIEF_MAX_MBAR`; the door's corners lift at +22: analysis/out/fea/
struct.md). The model's exhaust budget gives (mbar over the room):

| Exhaust (fast_track.py `EXH_VARIANTS`) | Lasing | Loaded HEPA | Relief from | Window |
|---|---|---|---|---|
| as drawn, CB75 check valve | 19.6 | 21.2 | 23.2 | none |
| bigger bores, CB75 (G3b's note) | 14.9 | 16.5 | 18.5 | **18.5-20** |
| bigger bores, ~0.03 psi check valve | 8.5 | 10.0 | 12.0 | 12-20 |

**Why a pallet and not a catalog valve.** None of these publishes a flow at the set point:
- **Morrison Bros 748A, 4 oz:** set at 17.2 mbar (source: 4 oz/in²), but it's 2 in. NPT with metal seats, and its
  vacuum pallet opens at about -4.3 mbar and would let air in.
- **Labconco's glovebox oil bubbler:** ±5 or ±6 in. w.c. (12.5-14.9 mbar; its manual gives both), under the 18.5
  floor.
- **Generant's CV ".15" class:** its crack band spans 6.9-27.6 mbar.
- **Elesa SFV breather:** 10 mbar.

A pallet held down by its own weight sets its lift pressure by weight over area. There is no spring to drift, so
the set point is as accurate as a balance. Its lift is small at the cap, so it needs little overpressure to pass the
cap:

| Set R, mbar | Seat Ø | Pallet mass | Lift at the cap (114.6 L/min) | Lift at 40 psig (141.6 L/min) | Trim |
|---|---|---|---|---|---|
| **18.5 (CB75, bigger bores)** | **32 mm** | **161.3 g** | **0.62 mm** | **0.76 mm** | **8.7 g/mbar** |
| 18.5 | 40 mm | 249.1 g | 0.49 mm | 0.61 mm | 13.5 g/mbar |
| 15.0 (~0.03 psi check valve) | 32 mm | 130.8 g | 0.68 mm | 0.85 mm | 8.7 g/mbar |

(Model. The force acts on the land's mean diameter. The curtain is treated as an orifice with Cd 0.6, argon at
1.40 kg/m³.)

**The design** (estimate; [`drawings/relief-body`, `relief-pallet`](drawings/README.md)):
- **Body:** turned 6061. A Ø60 × 5 flange sits on a 1.5 mm FKM gasket on the door's top. An M36 × 1.5 spigot goes
  through a Ø36.5 hole and takes a thin nut from inside. The bore is Ø32, with a 1 mm wide raised land around it.
- **Pallet:** 304. A Ø40 disc with a Ø6 stem guided up through a cage (the cap). A 1.5 mm silicone disc (40A) is
  bonded under it. Stainless washers on the stem trim the mass to **161 g for R = 18.5 mbar**.
- **Cap:** guides the stem, stops the lift at 3 mm (about 5× the lift needed), and keeps dirt off. It has side
  windows so the discharge goes sideways, away from the operator's face.
- **Where:** on the door's top, 50 mm from the back edge and 60 mm from the left (estimate). That is clear of the
  window ring (Ø120 at the center) and the beam-tube bracket. Check it against the CAD before cutting.
- **The door is the top.** A blocked exhaust makes the box rise 52 mbar/s at 86 L/min (model), so the relief has to
  be passive and on the box itself. The door is the only horizontal face a weight-loaded pallet can sit on, and its
  dish is where the box's last air collects. The relief and the vent both ride on the door: no hose crosses the
  hinge.
- **Leaks:** at +16 mbar the pallet's net seating force is about 0.2 N (model), so its seat may weep a little. Any
  weep runs outward, from the box to the room, and takes no air in. When the box goes under the room (cool-down),
  the pallet seals harder.

**Setting and proving it (bench, before fitting):**
1. Weigh the pallet with its stem, disc and washers. Trim to the table's mass ±1 g (±0.1 mbar).
2. On the box, cap the exhaust at the HEPA outlet. Close the vent and the 3-way valve's PURGE side.
3. Raise the flow on the main needle valve to the full cap: open it wide. The O'Keefe orifice limits it.
4. Read the Magnehelic. **Pass: the box levels off under +20 mbar (8.0 in. w.c.).** It should lift at
   18.5 ± 0.5 mbar (7.4 in. w.c.) and level off within about 1 mbar over that (estimate).
5. Take the cap off the exhaust. Run 86 L/min and check the gauge shows the model's lasing pressure ±3 mbar.

**If the HEPA loads faster than the model says**, the box approaches R while lasing. PR 517 changes the element
at a rise of R - 2 mbar - p₀ (their gas-monitoring README §3.3), with R = 18.5: change at a +1.5 mbar rise. A
0.03 psi check valve in place of the CB75 drops R to 15 and the change point to +7.5 mbar. To do that, take washers
off the pallet: 3.5 × 8.7 = 30 g.

## 4. The door-top vent

The CFD (analysis/out/cfd/results.md R3.3) puts the purge vent at the door's highest point. A wall vent leaves 1.23 L
(5%) of air in the door's dish, holding a third of the box's O₂ at 3 min.

- **Parts (estimate, Swagelok class):**
  - a 3/8 in. tube bulkhead union through the door's top (SS-600-61 class), with a 14.6 mm panel hole (source:
    Brennan's N2700-LN-06-06 drill size; check the Swagelok part's own);
  - then a 3/8 in. tube ball valve (SS-43GS6: 40G series, Cv 1.5; source, Swagelok's page);
  - then a 50 mm tube stub to the side;
  - brass (Brennan N2700-LN-06-06-B) and a brass ball valve are fine at these pressures.
- **Drop:** 1.22 mbar at the 20 L/min purge (model). Open, the vent would pass a T3's 86 L/min at 23 mbar. It is
  shut for every build. It is a purge port, not a relief.
- **Where:** on the door's top, 50 mm from the back edge and 60 mm from the right (estimate). That is diagonally
  across from the diffuser, as in the CFD.
- **The analyzer** samples the vent line (parts.csv G9). Its tee goes between the ball valve and the stub. This run
  doesn't move G-04.

## 5. The purge diffuser

- **The CFD's case:** 20 L/min of argon through a 40 × 40 mm diffuser low on the left wall, nozzle off. The box
  average reaches 1000 / 100 ppm in 3.1 / ≈ 4.9 min (R3.3).
- **The part:** a sintered 316 stainless muffler, 1/4 NPT, about 40 µm. Topring 86.112 (snippets: 316 body, 40 µm),
  or McMaster 8360T12 class (snippet: 316, 1/4 NPT); not price-checked.
  - It screws into a 3/8 in. tube × 1/4 FNPT adapter on the inside of a 3/8 in. bulkhead union low on the left wall.
    Its axis points along the wall, so the gas leaves sideways and slowly.
  - At 20 L/min its outside (about 11 cm², estimate) passes the gas at about 0.3 m/s. The CFD's 40 × 40 mm face runs
    at 0.21 m/s.
  - These mufflers pass tens of SCFM at 90-100 psi (sources disagree: 66-87 SCFM). At 20 L/min their drop is
    negligible (estimate).
- **The 3-way valve:** a manual 3/8 in. tube 3-way ball valve (Swagelok 40G three-way class, SS-43GXS6; Cv about
  0.9, estimate) on the meter's outlet, after G-03's tee. RUN feeds the T3 nozzle, PURGE feeds the diffuser.
  - Left on PURGE, it starves the nozzle. The written procedure checks it before ARM.
  - The supervisor run decides whether to add a limit switch on its handle (none drawn here).
  - Its drop at 86 L/min, about 50 mbar (model, Cv 0.9 at about 1 bar), sits downstream of the meter. It adds to the
    feed's own 10.6 kPa and shifts the meter's reading by under 3% (model).

## 6. The box pressure gauge

- **Dwyer Magnehelic 2010:**
  - range 0-10 in. w.c. (0-24.9 mbar), which covers the relief's 18.5 and the door's 22;
  - minor division 0.20 in. (0.5 mbar), accuracy ±2% of full scale (±0.5 mbar);
  - 1/8 NPT high and low taps, duplicated on the side and the back;
  - surface mounting with three #6-32 screws on a 4-1/8 in. circle, or flush in a 4-9/16 in. hole;
  - $79-92 (source: Global Test Supply, Instrumart, 2026-12-17).
- **Where:** on the gas panel's face, right of the RMC-104 (drawing: holes G1-G4). The operator then sees the box's
  pressure while turning the main needle valve.
- **The line:**
  - a 1/4 in. tube bulkhead (SS-400-61 class) high on the box's back wall, clear of the T3 jet and the exhaust
    collector (position estimate);
  - 1/4 in. OD tube to the panel;
  - a tee: one branch to the gauge's high port (back), the other to PR 517's G6b transmitter (Dwyer
    MSX-W24-IN-LCD);
  - both low ports open to the room.

  A 0.4 mbar restrictor (a capillary or a 0.010 in. orifice; estimate) in the gauge's branch would damp the needle
  during the purge's swings. It's optional.
- **Not the door:** the door opens on hinges, and a gauge line across the hinge would kink. The tap stays on a fixed
  wall.

## 7. The box pressure-decay test

**What it shows:** how fast the box leaks with the feed shut and every port capped.

**Why the pass mark is what it is:** the box must hold its +2 to +7 mbar dwell pressure on 2 L/min. So the pass mark
puts the leak at **≤ 0.1 L/min at +10 mbar**, 5% of the dwell flow (estimate). With 23.5 L of gas (model), the times
for that pressure to fall are (model, leak flow ∝ √Δp):

| Leak at +10 mbar, L/min | +12 → +8 mbar, s | +12 → +6 mbar, s | **+5.0 → +3.0 in. w.c., s** |
|---|---|---|---|
| 0.02 | 331 | 528 | 414 |
| 0.05 | 132 | 211 | 166 |
| **0.1 (pass mark)** | **66** | **106** | **83** |
| 0.2 | 33 | 53 | 41 |
| 0.5 | 13 | 21 | 17 |

**Temperature matters:** 1 K moves the box's pressure 2.87 mbar (model). Run the test cold: heaters off for an hour,
the door shut 10 min before, no draft.

**Procedure** (the commissioning run sets the final pass mark):
1. **Seal the box.** Door shut and latched, both toggle clamps on.
   - Exhaust: unscrew the HEPA housing's outlet fitting and fit a pipe plug. Hang a red tag on the panel: **EXHAUST
     PLUGGED**.
   - Door-top vent shut, 3-way valve on RUN.
   - G-01, G-02 and G-03 shut (de-energized), G-04 shut.
2. **Raise the box.** Turn the low-flow branch on (G-02, 2 L/min). The box rises about 1.2 mbar/s (model). At
   +5.5 in. w.c., turn G-02 off.
3. **Wait 30 s,** then time the needle from **5.0** down to **3.0 in. w.c.**
4. **Repeat three times.** Record the times and the room temperature.
5. **Pass:** the shortest time is **≥ 83 s**.
   - If it fails, find the leak at +5 in. w.c. with a leak-detector fluid (Snoop class) on: the door gasket, the
     bulkheads, the relief's seat, the glands of the box's back wall, and the window ring's O-rings.
   - The relief's seat is part of the box as it runs: don't tape it.
6. **Unplug the exhaust and take the tag off.** Run 86 L/min and check the box sits at the model's lasing pressure
   ±3 mbar. A plugged exhaust is the blocked-exhaust case: the relief would hold the box near 18.5 mbar.

## 8. What this leaves open

- **O'Keefe's part number:** `E-81-SS` is inferred from their part scheme. Check it with O'Keefe.
- **The main needle valve:** its make and Cv (0.3-0.4 wanted) aren't chosen. The 1-series figure is an estimate.
- **The relief's accumulation:** the 1 mbar from lift to level is a judgment. Measure it (§3, step 4).
- **The 40 psig line relief:** not chosen.
- **The 3-way valve's handle switch:** the supervisor run's call.
- **The box tap's place** on the back wall: check it against the CAD's back-wall glands and the exhaust branch.
- **PR 517** owns the transmitters, the HEPA change point and the changeover. This run owns the gauge, its tap and
  the relief.
