# FT-1's power: F1, the heater bus, the outlets, the laser's 208 V circuit, inrush, earth leakage and fault current (issue 494)

The every-step video shows these as gaps: "F1 was sized for FT-0; T3's eight heaters draw 16.7 A" (beat 4.0043),
"a 15 A outlet or a 20 A circuit" (4.0016, 4.0084) and "Not computed: inrush coordination, earth leakage, the
available fault current" (6.0015). This note settles what the repo's data can settle and lists what only Facilities
can give. Nothing here has been reviewed by an electrician. The numbers come from
[`power_calc.py`](power_calc.py) → [`out/power.json`](out/power.json). Each one is labeled: **source** (a datasheet
or code table), **model** (another calculation in the repo) or **estimate**.

**Under the $35,000 cap ([`../budget-35k/`](../budget-35k/README.md)):** F1 (20 A), its 10 AWG lead and Q1–Q3 on
Eaton's 240 VAC FAZ-NA-L are booked now (`adds.csv` A494-1 to A494-4), and so is the laser's 208 V cord (A494-7 and
A494-8, §2a). The FAZ-NA-L is the same breaker family rated
for 240 VAC in place of 480 VAC, $11–20 less a breaker, which pays for part of F1 and the chiller's hookup. Two of
the parts first booked can't be ordered: AutomationDirect lists the C-curve FAZ-C20-1-NA-L-SP and the
FAZ-C10-1-NA-L-SP as backordered and takes no backorders for them (read 2026-12-17 10:08 UTC). So F1 is the B-curve
FAZ-B20-1-NA-L-SP, the same price and in stock, and Q4 stays bom-full's FAZ-C10-1-NA-SP ($40, in stock). A live read
through the lab Pi rig on 2026-12-18 (01:58 UTC) found the same: F1, Q1, Q2/Q3 and Q4 in stock, and the C-curve 20 A and
every 10 A FAZ-NA-L backordered to Jan 7. Room circuit C (the chiller's own 20 A circuit) is needed now, because the
chiller is in the now build; Sterling asked Facilities for it on Dec 17, with the laser's 208 V circuit A (§2a). Circuit F (the loop's pump)
waits with the loop. The first pass of this note had F1 at 25 A with a 13 A breaker a zone. That is now the
upgrade, for $87 later (§1).

## Short answer

- **F1 goes from 15 A to 20 A: an Eaton FAZ-B20-1-NA-L-SP** (booked, $29, in stock). On FT-1 the 24 V bus carries 16.7 A
  with every heater on (source: 8 × 50 W at 24 V), 111 % of FT-0's 15 A. That is only for the 10–15 min warm-up;
  held, the T3 bed takes 3.6 A (model). Eaton calibrates the FAZ at 40 °C and tabulates 19.6 A for the 20 A size at
  the cabinet's 45 °C (source). So the warm-up is 85 % of what F1 carries there, and 125 % of the held load is
  4.5 A. Feed F1 on 10 AWG, and run the zones on 12 AWG, each through its own pole of K1 and of K2: each pole then
  carries 8.3 A of its 18 A DC-1 rating (46 %) instead of 16.7 A (93 %). Both zone leads fit F1's load terminal,
  which takes two wires of 18–10 AWG (source).
- **The heater legs need a look.** bom-full's are 16 AWG (B0207, B0208), and a 20 A F1 protects 12 AWG, not 16 AWG
  (10 A, NEC 240.4(D)). The first pass's 13 A zone breakers didn't protect them either. Run the zones in 12 AWG up
  to the bed's terminal strip (PSC stock, like the cabinet's other 12 AWG), or put each zone behind a 10 A breaker.
  Two breakers cost $58 once the FAZ-C10-1-NA-L-SP is back in stock (backordered to Jan 7), or $80 with the in-stock
  FAZ-C10-1-NA-SP, more than the $71 left under the cap. The wiring run (PR 506) decides.
- **The outlet: build the cabinet for a 15 A plug, so it runs on either circuit.** FT-1 draws 14.0 A at its warm-up
  peak and 10.8 A held (model), counting the PC and the Zaber supply, which plug in beside the cabinet. The cabinet's
  own plug and Q1 carry 8.5 A and 5.3 A. On a 15 A circuit, the held 10.8 A is inside the 12 A continuous limit and
  the peak inside 15 A. **Plug the cabinet into one receptacle and the PC and the Zaber supply into another:** on a
  circuit with more than one receptacle, a 15 A receptacle may carry 12 A at most (NEC Table 210.21(B)(2)). Change
  Q1 from 20 A to an Eaton **FAZ-C15-2-NA-L** (booked, $59) to protect the cabinet's 14 AWG wiring. The cabinet's
  cord is now 12/3 SJOOW, cut from the laser's (A494-8), with the NEMA 5-15P, so either branch breaker protects it.
  Which CB 154 circuit carries B stays open with Facilities. The chiller needs circuit C, its own 120 V 20 A receptacle
  (up to 17.4 A at 110 V; source: TEYU), now.
- **Circuit A, the laser: 208 V single-phase on a 20 A two-pole breaker** (§2a). Facilities proposed a new 208 V
  circuit inside the enclosure on Dec 17. Sterling asked for that breaker, a lockable disconnect near the machine and
  circuit C for the chiller on the same work order (issue 455). The laser draws 7.1 A typical and about 10 A at most
  (its label says 10 A).
  Its cord is booked: 12/3 SJOOW with an L6-20P for the suggested L6-20R, so the 20 A breaker protects it (14/3 would
  not be). 208 V is 4 % over the laser's 200 V minimum: measure it at commissioning. At up to 17.4 A the chiller is
  87 % of circuit C's 20 A, so its nameplate decides whether 20 A is enough.
- **Inrush: no breaker should trip, but power up in steps and measure.** Every cabinet breaker's instantaneous
  release needs 3–34 times more I²t than the supplies' inrush delivers (estimate). The peaks behind the two C6
  breakers, though, are twice their lowest release current. So close Q1 first, then Q4, Q3 and Q2 one at a time,
  with a peak-hold clamp meter on the line. If a C6 trips, fit the D-curve FAZ-D6-1-NA-L-SP. The laser's inrush
  isn't published: measure it at first power-up.
- **Earth leakage: about 2.4 mA on circuit B (estimate).** That is under the 3.5 mA single-fault touch-current limit
  of IEC 61010-1. It is also 59 % of the 4 mA at which a GFCI may trip. The controls' UPS adds about 0.5 mA, which
  makes 2.85 mA, or 71 % ([`ups.md`](ups.md) §8). If circuit B's receptacle has a GFCI, measure
  the protective-conductor current on day 1. The laser's leakage is unknown.
- **Available fault current at the cabinet: 2.8 kA at most (estimate).** That bound takes a 22 kA panel whose
  impedance is all reactance, a 10 ft branch of 12 AWG and the 12/3 cord. The FAZ-NA-L breakers interrupt 10 kA a pole at 240 VAC (source). On the 24 V side, the supply
  limits its own current to 36.5 A at most. Facilities' panel data turns the bound into a number.

## 1. F1 and the 24 V heater bus

| Input | Value | Basis |
|---|---|---|
| Heaters on FT-1's T3 bed | 8 × 50 W at 24 V, 4 in the platen, 4 in the block, a SOLO and a D1D20 a zone | source: `parts.csv` H1, H2b, H5; README FT-1T3 |
| Bus current with every heater on | **16.7 A**, 8.3 A a zone | source (arithmetic) |
| The supply | Mean Well HRP-600-24: 27 A rated; past 105–135 % of rated power it limits its current (**28.4–36.5 A**) and recovers on its own | source: HRP-600-SPEC, read 2026-12-17 |
| K1, K2 | WEG CWBS12, 18 A DC-1 a pole, three poles | source: `control/io-list.csv` T-02, `cad/ft_electrical.py` |
| SSRs | Crydom D1D20, 20 A DC | source: `parts.csv` H2 |
| Largest protective device on a wire | 14 AWG 15 A, 12 AWG 20 A, 10 AWG 30 A | source: NEC 240.4(D) |
| The heaters' duty | every heater on for the 10–15 min warm-up; held, the T3 bed takes 86.8 W, **3.6 A** | model: `cad/out/electrical.md`; `analysis/out/fea/thermal_t3.md` (24.1 + 62.7 W at the end of the first hour) |
| The cabinet in the warm-up | 25 °C room + 20.4 K = **45.4 °C** | estimate (room) + model (`cad/out/electrical.md`, every heater on) |
| What a FAZ carries when hot | UL 489 calibration at 40 °C. Above that Eaton tabulates the load-carrying capacity: 20 A → 19.2 A at 50 °C, 15 A → 14.4 A (19.6 A and 14.7 A at 45.4 °C, interpolated) | source: AutomationDirect's FAZ-NA catalog (eatonfazna.pdf, read 2026-12-17), "Influence of Ambient Temperature" |

| F1 | Load ÷ rating | What it carries at 45.4 °C (warm-up share) | 125 % of the held 3.6 A within the rating | Smallest wire it protects (NEC 240.4(D)) |
|---|---|---|---|---|
| 15 A (FT-0's, as drawn) | 1.11 | 14.7 A (114 %): no | yes | 14 AWG |
| **20 A (booked)** | **0.83** | **19.6 A (85 %): yes** | **yes** | **12 AWG** |
| 25 A (the upgrade's main) | 0.67 | 24.5 A (68 %): yes | yes | 10 AWG |
| 30 A | 0.56 | 29.4 A (57 %): yes | yes | 10 AWG |

The first pass used a fuse rule instead (at most 75 % of the rating at 25 °C, and 0.9 of that in the cabinet; an
estimate), which only 25 A passed. A FAZ is a breaker calibrated at 40 °C, and Eaton's own table is the better
basis. The warm-up is a short peak, not a continuous load (3 h or more), so the 80 % continuous rule applies to the
held 3.6 A.

**The design (FT-1 and FT-1V; FT-0 keeps its 15 A F1 for 4 heaters at 8.3 A):**

```
HRP-600-24 +V ── 10 AWG ── F1 (FAZ-B20-1-NA-L-SP) ─┬─ 12 AWG ── K1 pole 1 ── K2 pole 1 ── SSR1 ── platen's 4 heaters
                                                   └─ 12 AWG ── K1 pole 2 ── K2 pole 2 ── SSR2 ── block's 4 heaters
HRP-600-24 −V ── 10 AWG ── 0 V terminal ── 12 AWG returns, one a zone
```

Both zone leads go under F1's load terminal, which takes two wires of 18–10 AWG (source: the catalog; Eaton doesn't
recommend ferrules on these terminals). The upgrade, later: a 25 A main (FAZ-C25-1-NA-L-SP) with a 13 A breaker a
zone (F1a, F1b: FAZ-C13-1-NA-L-SP), $87, so that a fault in one zone leaves the other heating.

- **The breakers: why FAZ, not fuses.** The cabinet's Q1–Q4 are Eaton FAZ breakers (UL 489). Both the FAZ-NA
  (480Y/277 VAC) and the FAZ-NA-L (240 VAC) are rated **48 VDC a pole and interrupt 10 kA** (source:
  AutomationDirect's FAZ-NA spec sheet, [eatonfazna.pdf](https://cdn.automationdirect.com/static/specs/eatonfazna.pdf),
  read 2026-12-17; the live pages give 14 kA for the 15 A to 25 A sizes). The same sheet lists every single-pole
  FAZ-NA-L size at $29, and the 2-pole ones at $59, and the live pages agree (read 10:08 UTC). They are resettable,
  and they fit the DIN rail beside Q1–Q4.
- **Why a B curve for F1.** The C-curve 20 A is out of stock (above). A B curve trips on the same thermal curve; only
  its magnetic release is lower (3–5 times the rating on AC, IEC 60898-1, and higher on DC). The HRP-600-24 limits
  its output to 36.5 A, under either curve's magnetic release, so on this bus both trip thermally, as below. The
  heaters are resistive, with no inrush to ride through. The D-curve FAZ-D20-1-NA-L-SP ($29, in stock) would also
  do. PR 506 calls
  F1 a fuse on rail C; a fuse holder and a 20 A fuse rated for 32 VDC or more would do the same job.
- **The wire between the supply and F1 must carry the supply's limit.** At a fault the HRP-600-24 holds its output
  at 28–36.5 A (105–135 % of 27 A; source: Mean Well), 1.4–1.8 × F1's rating, so F1 trips thermally and may take
  minutes. Use 10 AWG with 90 °C or 105 °C insulation (UL 1015 or MTW). It is good for 40 A (source: NEC Table 310.16,
  copper, 90 °C column), or 34.8 A at the cabinet's 45 °C (× 0.87, NEC Table 310.15(B)(1)): 5 % under the supply's
  36.5 A, and only until F1 trips. Keep the supply-to-F1 leads under 0.3 m, and have the electrician's review
  (§6) confirm the gauge.
- **A short in a zone** draws the supply's limit through F1: 28–36.5 A, 1.4–1.8 × its rating. That trips F1
  thermally, but below the 200 % at which UL 489 requires a breaker of 30 A or less to trip within 2 min, so it may
  take several minutes (up to an hour at 135 %; our reading of the standard's calibration tests). F1 at 20 A is the
  protection NEC 240.4(D) asks for on 12 AWG, and the supply's limit keeps the current under 40 A meanwhile. Both
  zones go off together, which stops the build either way.
- **K1 and K2, one pole a zone.** As drawn, one pole of each carries the whole bus. At 16.7 A that is 93 % of the
  18 A DC-1 rating, and K1 opens it under load whenever the E-stop is pressed. With a pole a zone it is 46 %. The
  third pole stays spare.
- **Voltage drop** (estimate: 1 m of 10 AWG and 1.5 m of 12 AWG each way, at 75 °C): 0.14 V to F1 and 0.16 V in a
  zone, so the heaters lose 2.5 % of their power at 24 V. The PIDs make it up. Setting the HRP-600-24 to 24.3 V
  (it adjusts) would cancel it.
- **The ladder** ([`../control/diagrams/interlock-ladder.png`](../control/diagrams/interlock-ladder.png), drawn by
  `draw.py`) shows F1 at 20 A and the two zones, each on a pole of K1 and K2, and the power single-line shows circuit
  B and the heater supply as here. The cabinet's point-to-point wire list belongs to the wiring run (issue 476's
  follow-up 6, PR 506). Its first pass runs the heater bus on 12 AWG through one pole of K1 and of K2, and leaves F1's
  size to this note. Its next pass needs these values: F1 at 20 A, 10 AWG from the supply to F1, 12 AWG and a pole of
  each contactor per zone, and the heater legs (above).

## 2. The outlet: circuit B, the cord, the plug and Q1

| Load on circuit B | Current at 115 V | Basis |
|---|---|---|
| FT-1, every heater on (the warm-up, minutes) | **14.0 A** | model: `cad/out/electrical.md` (with the PC's 3.0 A and the Zaber supply's 2.5 A at their maximum input) |
| FT-1, heaters held (hours: a continuous load) | **10.8 A** | model: the same |
| Through the cabinet's plug and Q1: warm-up / held | **8.5 A / 5.3 A** | model: the same, less the PC and the Zaber supply, which plug in beside the cabinet (§3) |
| The control budget's peak | 15.2 A | estimate: `control/power-budget.csv` (the heater supply at its rated input) |
| The supplies' rated inputs, summed | 24.6 A | source: nameplates; no state draws them all at once |

| Circuit B | Held 10.8 A against the continuous limit (80 %, NEC 210.19(A), 210.20(A)) | Peak 14.0 A against the rating | What the machine needs |
|---|---|---|---|
| a 15 A circuit (5-15R) | 10.8 of 12 A: passes | 14.0 of 15 A: passes, with nothing else on the circuit | the cabinet's plug on one receptacle (8.5 A, under a 15 A receptacle's 12 A) and the PC and the Zaber supply on another (5.5 A); 12/3 SJOOW cord, 5-15P; **Q1 → FAZ-C15-2-NA-L** |
| a 20 A circuit (5-20R) | 10.8 of 16 A: passes | 14.0 of 20 A: passes | the same build works: a 5-15P fits a 5-20R |

- **Q1's 20 A against 14 AWG** (the video's "ask the electrician"). A 20 A main breaker doesn't protect the
  cabinet's 14 AWG wiring downstream of it (NEC 240.4(D)). Swap it for the 15 A 2-pole FAZ-C15-2-NA-L
  ($59 in AutomationDirect's catalog PDF and on its live page; booked as `adds.csv` A494-1). Q1 carries the cabinet's
  8.5 A at the warm-up peak, 57 % of 15 A, and 5.3 A held, 35 %. At the cabinet's 45 °C, Eaton's table gives a 15 A
  FAZ about 14.7 A (§1's derating), still far above the load.
- **Two receptacles, not one.** On a circuit with more than one receptacle, a 15 A receptacle may carry 12 A of
  cord-and-plug load and a 20 A one 16 A (NEC Table 210.21(B)(2)). The whole machine's 14.0 A peak on one 15 A
  receptacle would be over that, so the cabinet's plug (8.5 A) goes in one receptacle and the PC, the monitor and
  the Zaber supply (5.5 A) in another, for example the other half of the duplex.
- **t3.md's 15.2 A.** The budget's T3 note says circuit B "reaches 15.2 A of its 16 A". That is
  `control/power-budget.csv`'s estimate, with the heater supply at its rated input, against a 20 A circuit's
  continuous limit. The model's 14.0 A is for the T3 bed's 400 W of heaters on a 600 W supply, and is the figure to
  hold against a 15 A receptacle. On a 20 A circuit both pass.
- **Only build for 20 A if loads are added.** That means a 5-20P plug, Q1 back at C20 and 12 AWG inside the cabinet;
  the 12/3 cord already suits it. With the loop option's canned blower (`control/power-budget.csv` row L) the budget reaches
  16.6 A, past a 15 A plug.
- **The cord.** The cabinet's cord is now 12/3 SJOOW, cut from the same 20 ft as the laser's (A494-8, in place of
  B0357's 14/3). With two current-carrying conductors it is rated 25 A (NEC Table 400.5(A)(1), column B), so a 15 A
  or a 20 A branch breaker protects it. 14/3 (18 A) would be protected only on a 15 A circuit. Q1 sits downstream of
  the cord and protects the cabinet, not the cord. Check that B0362's 5-15P grips the 12/3's larger jacket when it
  arrives.
- **The chiller stays off circuit B.** It goes on circuit C, its own 120 V 20 A receptacle (up to 17.4 A at 110 V;
  source: TEYU), needed now. At up to 17.4 A its plug must be a 20 A one; check the plug when it arrives. The loop's
  pump (circuit F) waits with the loop.
- **Which CB 154 circuit carries B** (all six NEMA 5-20 circuits are assigned) **stays open with Facilities.** This
  note doesn't assume an answer.

## 2a. Circuit A: the laser on 208 V (Facilities' walkthrough, Dec 17)

Facilities walked CB 154 with the lab on Dec 17 (issue 455). Their findings:

- **A new 208 V single-phase circuit for the laser is feasible before the end of the year.** It would run inside the
  enclosure, through an existing conduit, for about $1,000 and a day of work (Facilities' estimate). That is Facilities'
  work, outside the hardware cap.
- **220 or 240 V would need a transformer, so 208 V is the design voltage.**
- **Sterling's request on the same work order:** a 20 A two-pole breaker, a lockable disconnect near the machine, and a
  dedicated 120 V 20 A circuit for the chiller.
- **Facilities picks the receptacle** from the laser's cut sheet; NEMA L6-20R was suggested.

The numbers are from [`power_calc.py`](power_calc.py) (`circuit_a` in [`out/power.json`](out/power.json)).

| Check | Value | Basis |
|---|---|---|
| The laser's current at 208 V | 7.1 A typical, 10.5 A at most; the label says 10 A | source: L1's label (1/N/PE 200–240 VAC, 10 A); estimate: 1.4 kW typical and 2.08 kW at most (`control/power-budget.csv` row A), power factor 0.95 |
| The breaker | 20 A two-pole: IPG asks for 20 A or less, and 125 % of the label's 10 A is 12.5 A | source: IPG's guide (`../control/README.md` §3); NEC 210.20(A) (the breaker) and 210.19(A)(1) (the conductors) |
| The branch | 12 AWG or larger | source: NEC 240.4(D) |
| The receptacle | an L6-20R. A single receptacle on a 20 A individual branch circuit must be rated 20 A, so not an L6-15R | source: NEC 210.21(B)(1) |
| The cord and plug (booked: A494-7, A494-8) | 12/3 SJOOW, about 3 m, with an L6-20P. It carries 25 A with two current-carrying conductors, so the 20 A breaker protects it; 14/3 (18 A) wouldn't be | source: NEC Table 400.5(A)(1) column B, 240.5(A); estimate: 3 m |
| Voltage at the laser | 204–207 V at 208 V with 25–100 ft of branch; 193–197 V if the service sits at the bottom of its band (197.6 V) | model (`circuit_a`); estimate: ±5 % around 208 V (ANSI C84.1 Range A as usually quoted) |
| A short at the laser's terminals | 375 A or more (a 2 kA panel, 100 ft of 12 AWG, hot), against about 200 A for a 20 A panel breaker's instantaneous trip | estimate: resistive source impedance; the breaker's trip at about 10 × its rating |
| Earth leakage | about half what the same filter leaks on 230 V line-to-neutral: each leg is 120 V to ground | estimate: two equal Y capacitors |

- **208 V is only 4 % over the laser's 200 V minimum.** At a nominal 208 V the laser sees 204–207 V (model). If the
  building runs at the bottom of its band, it sees 193–197 V, under the label. The label gives no tolerance, so:
  1. measure the receptacle at commissioning, unloaded and then with the laser at full power;
  2. if it reads under 200 V, ask IPG what the YLR-400-SM tolerates before running at full power;
  3. if that isn't enough, a small buck-boost transformer raises the supply 5–10 % (Facilities' work).
- **Wiring the cord.** The laser's terminals are L, N and PE. On 208 V the second leg lands on N, the usual US
  connection for 200–240 V equipment, and both terminals are then live, at 120 V to ground. The laser's own switch or
  fuse may open only the L side. So switch the laser off at the two-pole disconnect before opening it, never at its
  own switch alone. The disconnect is also its lockout point, with S26's padlocks.
- **If Facilities wires the laser from the disconnect instead** (a whip, no receptacle), drop A494-7. The 12/3 cut
  still makes the cabinet's cord.
- **GFCI.** NEC 2023's 210.8(B), the edition the execution plan cites, asks for GFCI on receptacles up to 250 V too,
  when the circuit is 150 V or less to ground, as 208 V is, in some places, such as within 6 ft of a sink. (The room's existing 208 V twist-lock is in
  the sink's backsplash; issue 455.) If the new receptacle falls under the rule, the laser's leakage has to stay
  under about 4 mA, where a Class A GFCI may start to trip: ask IPG for it, or measure it at first power-up (§4).
- **Circuit C, the chiller.** It is requested on the same work order: a dedicated 120 V 20 A receptacle.
  - At up to 17.4 A (TEYU), the chiller is 87 % of 20 A. That is over the 80 % a general continuous load may use
    (NEC 210.19(A)(1), 210.20(A)).
  - Compressor equipment is sized from its nameplate's minimum circuit ampacity (MCA) and maximum overcurrent
    protection (MOP) instead (NEC Article 440).
  - So Facilities should read the nameplate when the chiller arrives. If the MCA is over 20 A, the circuit needs
    25–30 A and a matching receptacle. A 17.4 A unit should also come with a 5-20P plug.

## 3. Inrush coordination

Each supply charges its input capacitor through an NTC when power comes on. The datasheets give the cold-start
peak at 115 V (source: Mean Well HRP-600, SDR-240, HDR-150 and HDR-60 SPEC sheets, read 2026-12-17). A miniature
breaker's instantaneous release (IEC 60898-1: B 3–5 ×, C 5–10 ×, D 10–20 × its rating) responds to the current
over about a half-cycle. So the comparison that matters is the pulse's I²t against the release threshold's over
8.3 ms. That is an estimate: the pulse is taken as an exponential with a 1 ms time constant. The supplies behind one
breaker switch on together, so their currents add before the I²t is taken.

| Breaker | Behind it | Inrush peak, summed | Instantaneous release | Peak ÷ lowest release | I²t: inrush / release (A²s) | Margin |
|---|---|---|---|---|---|---|
| Q2 (C6) | 2 × HDR-150-15 (±15 V for the head) | 70 A | 30–60 A | 2.33 | 2.5 / 8 | 3 |
| Q3 (C6) | SDR-240-24 (24 V control), HDR-60-5 (the Pi's 5 V) | 63 A | 30–60 A | 2.10 | 2.0 / 8 | 4 |
| Q4 (C10) | HRP-600-24 (heaters) | 35 A | 50–100 A | 0.70 | 0.6 / 21 | 34 |
| Q1 (C20, as first drawn) | all of them at once | 168 A | 100–200 A | 1.68 | 14.1 / 83 | 6 |
| Q1 (C15, booked) | all of them at once | 168 A | 75–150 A | 2.24 | 14.1 / 47 | 3 |
| panel breaker, 15 A (Facilities) | the cabinet | 168 A | 150–300 A (thermal-magnetic, 10–20 ×: estimate) | 1.12 | 14.1 / 188 | 13 |
| panel breaker, 20 A (Facilities) | the cabinet | 168 A | 200–400 A (estimate) | 0.84 | 14.1 / 333 | 24 |

What to do:

1. **Power up in steps on day 1.** Open Q2–Q4, close Q1, then close Q4, Q3 and Q2 one at a time. Hold a peak-hold
   clamp meter on the cabinet's line conductor; the video's step 6.0015 already calls for one. It costs nothing,
   and it removes the summed 168 A from Q1 and the panel breaker.
2. **If Q2 or Q3 trips on switch-on,** fit the D-curve FAZ-D6-1-NA-L-SP ($29 in the same catalog). Its release starts
   at 60 A. Its thermal trip is the C6's, so it protects the supplies' input wiring as well.
3. **The laser (circuit A).** IPG doesn't publish its inrush. Measure it on the first no-emission power-up. Compare it
   with the 20 A two-pole breaker Facilities installs (§2a): its type and its instantaneous setting are Facilities'
   data. At about 10 times its rating (estimate), it releases at about 200 A.
4. The PC and the Zaber supply plug in beside the cabinet, not through Q1. Their inrush (not published) reaches only
   the panel breaker.

## 4. Earth leakage (protective-conductor current)

| Unit | At 120 V | Basis |
|---|---|---|
| HRP-600-24 | ≤ 0.60 mA | source: < 1.2 mA at 240 VAC; halved for 120 V (estimate: a Y capacitor's current scales with its voltage) |
| SDR-240-24 | ≤ 0.50 mA | source: < 1 mA at 240 VAC; halved |
| HDR-150-15 (2), HDR-60-5 | 0 | source: Class II DIN supplies, no FG terminal (AC/L and AC/N only) |
| PC with the RTC4 | ≤ 0.75 mA | estimate: a desktop ATX supply |
| Zaber PS14S-48V37 | ≤ 0.25 mA | estimate: an external adapter with a C14 inlet |
| monitor | ≤ 0.25 mA | estimate |
| **Total on circuit B** | **≤ 2.35 mA** | |

- **Against IEC 61010-1's single-fault touch current (3.5 mA, PE open; 6.3.2):** it passes, at 67 %.
- **Against a GFCI (UL 943 Class A trips at 4–6 mA):** 59 % of the lowest trip. NEC 210.8(B) requires GFCI on
  receptacles in some non-dwelling locations, for example within 6 ft of a sink. Whether circuit B's receptacle
  has one is Facilities' data. If it does, 1.6 mA of margin is thin once filters age or humidity rises:
  - measure the protective-conductor current on day 1 with a leakage clamp (the electrician);
  - if the GFCI nuisance-trips, move the PC and its monitor (1 mA of the 2.35, estimate) to another receptacle.
- **The laser (circuit A): unknown.** Ask IPG for the YLR-400-SM's leakage current with the serial number, or measure
  it with the clamp at first power-up. On 208 V across two legs it should be about half what IPG quotes for 230 V
  line-to-neutral (§2a; estimate). Over 3.5 mA (IEC 61010-1's single-fault limit), ask the electrician what the
  earth connection needs (a warning label, a permanent connection or an industrial plug). Over 10 mA,
  IEC 60204-1 8.2.8 asks for a protective conductor of at least 10 mm² copper, or a second one. 208 V
  receptacles within 6 ft of a sink need GFCI too under NEC 2023's 210.8(B) (150 V to ground or less; §2a).

## 5. Available fault current

The current a short at the cabinet would draw depends on the panel and on the branch's length and gauge, all of
them Facilities' data. So the calculation sweeps them. The source impedance is V ÷ AFC line to neutral. For the
most current it is taken as pure reactance, which adds to the conductors' resistance as a vector; for the least, as
resistance, which adds directly. Conductor resistances come from NEC Chapter 9 Table 8: at 20 °C for the most
current, at 75 °C for the least. The machine's cord is 1 m of 12 AWG (the 12/3 SJOOW, A494-8).

| Panel AFC | Branch, one way | Most at Q1 (cold) | Least at Q1 (hot) | Q1 C15 trips instantly (≥ 150 A) |
|---|---|---|---|---|
| 2 kA | 25 ft of 12 AWG | 1,092 A | 698 A | yes |
| 2 kA | 100 ft of 14 AWG | 226 A | 171 A | yes |
| 10 kA | 10 ft of 12 AWG | 2,674 A | 1,858 A | yes |
| 10 kA | 50 ft of 12 AWG | 690 A | 538 A | yes |
| 22 kA | 10 ft of 12 AWG | **2,753 A** (the bound) | 2,067 A | yes |
| 22 kA | 100 ft of 14 AWG | 228 A | 186 A | yes |

(All 32 combinations are in [`out/power.json`](out/power.json).)

- **Interrupting duty: covered.** At most about 2.8 kA reaches Q1. The FAZ-NA-L interrupts 10 kA a pole at 240 VAC
  (source: the spec sheet).
- **Clearing a short: the least current still trips Q1 instantly** with Q1 at C15 (75–150 A), as booked. With the
  drawn C20 (100–200 A), a 100 ft branch of 14 AWG gives 171–186 A, inside the release band: that's not a sure
  instantaneous trip, though the panel's 15 A breaker would still clear it. One more reason for C15.
- **The 24 V side:** the HRP-600-24 limits to 36.5 A, so a fault there draws no more than that (source). The FAZ
  breakers' 10 kA at 48 VDC is far more than needed.
- **The cabinet's short-circuit current rating (SCCR)** under UL 508A needs every power component's rating. That is
  the electrician's review, with the panel's AFC.

## 6. What only Facilities (or the electrician) can give

| Item | Why it's needed | Where it goes |
|---|---|---|
| Which circuit carries B; 15 A or 20 A; its receptacle | the build above works on either; the continuous limit | §2 |
| Circuit C for the chiller, now: a dedicated 120 V 20 A receptacle within the chiller's cord (requested Dec 17), and the chiller's nameplate MCA and MOP when it arrives | up to 17.4 A at 110 V (TEYU), 87 % of 20 A | §2a, [`chilled-water.md`](chilled-water.md) §0.4 |
| Whether that receptacle is GFCI-protected | the 2.35 mA of leakage against a 4 mA trip | §4 |
| The panel's available fault current (NEC 110.24 label or their short-circuit study), and the branch's length and gauge | §5's sweep becomes one number | §5 |
| The branch breakers' make and type (circuit B, and circuit A's 2-pole) | their instantaneous trip, against §3's inrush | §3 |
| Circuit A (208 V, 20 A two-pole, lockable disconnect; requested Dec 17): the receptacle Facilities picks, the branch's length and gauge, whether it needs GFCI, and the voltage under load | the plug (A494-7), the voltage at the laser, the laser's inrush and leakage | §2a, §3, §4 |
| An electrician's review of the cabinet: F1, the heater legs, Q1's change, the SCCR | not done | §1, §2, §5 |

## 7. Parts this changes

These are rows for [`bom-rows.csv`](bom-rows.csv), each with its phase. The now rows are booked in
`../budget-35k/adds.csv`.

| Ref | Part | Qty | Price (each) | Phase | Basis |
|---|---|---|---|---|---|
| F1 | Eaton FAZ-B20-1-NA-L-SP (20 A, B, 1-pole, 48 VDC) | 1 | $29.00 | now (A494-3) | source: AutomationDirect's live page, read 2026-12-17 10:08 UTC, in stock (the FAZ-C20-1-NA-L-SP is backordered) |
| — | 10 AWG UL 1015 or MTW, red and black, about 1 m each (the supply to F1) | 1 lot | $15 | now (A494-4) | estimate; PSC stock if it has 10 AWG |
| Q1 | Eaton FAZ-C15-2-NA-L in place of FAZ-C20-2-NA | 1 (swap) | $59.00 | now (A494-1) | source: the same read, in stock |
| Q2, Q3 | Eaton FAZ-C6-1-NA-L-SP in place of FAZ-C6-1-NA-SP | 2 (swap) | $29.00 | now (A494-2) | source: the same read, in stock |
| Q4 | Eaton FAZ-C10-1-NA-SP, as bom-full has it (B0353) | 1 | $40.00 | now | source: the same read, in stock; its FAZ-NA-L twin ($29) is backordered |
| Q2, Q3 (only if they trip on inrush) | Eaton FAZ-D6-1-NA-L-SP | 0–2 | $29.00 | option | source: the same |
| — | Bryant L6-20P locking plug, 20 A 250 V (Fastenal 0701327), on the laser's cord | 1 | $23.76 | now (A494-7) | source: Fastenal, read through the Pi rig 2026-12-18 02:00 UTC; buy once Facilities names the receptacle |
| — | SJOOW 12/3 (Helukabel, AutomationDirect H11131203-1), 20 ft: the laser's cord and the cabinet's, in place of 20 ft of 14/3 (B0357) | 20 ft | $2.04/ft ($40.80) | now (A494-8) | source: AutomationDirect, read through the Pi rig 2026-12-18 01:58 UTC, in stock (20 ft minimum) |
| F1 upgrade | Eaton FAZ-C25-1-NA-L-SP, and FAZ-C13-1-NA-L-SP for F1a and F1b | 1 + 2 | $29.00 | later ($87) | source: the same |
