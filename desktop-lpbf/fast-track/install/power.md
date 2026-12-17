# FT-1's power: F1, the heater bus, the outlet, inrush, earth leakage and fault current (issue 494)

The every-step video shows these as gaps: "F1 was sized for FT-0; T3's eight heaters draw 16.7 A" (beat 4.0043),
"a 15 A outlet or a 20 A circuit" (4.0016, 4.0084) and "Not computed: inrush coordination, earth leakage, the
available fault current" (6.0015). This note settles what the repo's data can settle and lists what only Facilities
can give. Nothing here has been reviewed by an electrician. The numbers come from
[`power_calc.py`](power_calc.py) → [`out/power.json`](out/power.json). Each one is labeled: **source** (a datasheet
or code table), **model** (another calculation in the repo) or **estimate**.

## Short answer

- **F1 goes from 15 A to 25 A, and the heater bus splits into two fused zones.** On FT-1 the 24 V bus carries
  16.7 A (source: 8 × 50 W at 24 V). That is 111 % of FT-0's 15 A fuse. Use an Eaton **FAZ-C25-1-NA** on 10 AWG,
  then a **FAZ-C13-1-NA** for each zone (F1a, F1b, 8.3 A each) on 14 AWG. Run each zone through its own pole of K1
  and of K2, so each pole carries 8.3 A of its 18 A DC-1 rating (46 %) instead of 16.7 A (93 %).
- **The outlet: build the cabinet for a 15 A plug, so it runs on either circuit.** FT-1 draws 14.0 A at its warm-up
  peak and 10.8 A held (model). Both fit a 15 A receptacle's limits: 15 A, and 12 A for a continuous load. Change
  Q1 from 20 A to an Eaton **FAZ-C15-2-NA** to match the 14 AWG cord and the NEMA 5-15P plug. Which CB 154 circuit
  carries B stays open with Facilities.
- **Inrush: no breaker should trip, but power up in steps and measure.** Every cabinet breaker's instantaneous
  release needs 6–34 times more I²t than the supplies' inrush delivers (estimate). The peaks behind the two C6
  breakers, though, are twice their lowest release current. So close Q1 first, then Q4, Q3 and Q2 one at a time,
  with a peak-hold clamp meter on the line. If a C6 trips, fit the D-curve FAZ-D6-1-NA. The laser's inrush isn't
  published: measure it at first power-up.
- **Earth leakage: about 2.4 mA on circuit B (estimate).** That is under the 3.5 mA single-fault touch-current limit
  of IEC 61010-1. It is also 59 % of the 4 mA at which a GFCI may trip. The controls' UPS adds about 0.5 mA, which
  makes 2.85 mA, or 71 % ([`ups.md`](ups.md) §8). If circuit B's receptacle has a GFCI, measure
  the protective-conductor current on day 1. The laser's leakage is unknown.
- **Available fault current at the cabinet: 2.2 kA at most (estimate).** That bound takes a 22 kA panel and a 10 ft
  branch of 12 AWG. The FAZ-NA breakers interrupt 10 kA (14 kA for the C 15–25 A sizes; source). On the 24 V side,
  the supply limits its own current to 36.5 A at most. Facilities' panel data turns the bound into a number.

## 1. F1 and the 24 V heater bus

| Input | Value | Basis |
|---|---|---|
| Heaters on FT-1's T3 bed | 8 × 50 W at 24 V, 4 in the platen, 4 in the block, a SOLO and a D1D20 a zone | source: `parts.csv` H1, H2b, H5; README FT-1T3 |
| Bus current with every heater on | **16.7 A**, 8.3 A a zone | source (arithmetic) |
| The supply | Mean Well HRP-600-24: 27 A rated; past 105–135 % of rated power it limits its current (**28.4–36.5 A**) and recovers on its own | source: HRP-600-SPEC, read 2026-12-17 |
| K1, K2 | WEG CWBS12, 18 A DC-1 a pole, three poles | source: `control/io-list.csv` T-02, `cad/ft_electrical.py` |
| SSRs | Crydom D1D20, 20 A DC | source: `parts.csv` H2 |
| Largest protective device on a wire | 14 AWG 15 A, 12 AWG 20 A, 10 AWG 30 A | source: NEC 240.4(D) |
| How hard to run a protective device | at most 75 % of its rating at 25 °C, and about 0.9 of that in the cabinet's 40–45 °C | estimate: makers' usual rule; the cabinet runs +20.4 K over the room with every heater on (model: `cad/out/electrical.md`) |

| F1 | Load ÷ rating | Within 0.75 × 0.9 | Smallest wire it protects (NEC 240.4(D)) |
|---|---|---|---|
| 15 A (FT-0's, as drawn) | 1.11 | no: over its rating | 14 AWG |
| 20 A | 0.83 | no | 12 AWG |
| **25 A** | **0.67** | **yes** | **10 AWG** |
| 30 A | 0.56 | yes | 10 AWG |

**The design (FT-1 and FT-1V; FT-0 keeps its 15 A F1 for 4 heaters at 8.3 A):**

```
HRP-600-24 +V ── 10 AWG ── F1 (FAZ-C25-1-NA) ── 10 AWG ── distribution block ─┬─ F1a (FAZ-C13-1-NA) ── 14 AWG ── K1 pole 1 ── K2 pole 1 ── SSR1 ── platen's 4 heaters
                                                                              └─ F1b (FAZ-C13-1-NA) ── 14 AWG ── K1 pole 2 ── K2 pole 2 ── SSR2 ── block's 4 heaters
HRP-600-24 −V ── 10 AWG ── 0 V distribution block ── 14 AWG returns, one a zone
```

- **The breakers: why FAZ, not fuses.** The cabinet's Q1–Q4 are already Eaton FAZ-NA (UL 489). The family is rated
  **48 VDC a pole and interrupts 10 kA at 48 VDC** (source: AutomationDirect's FAZ-NA spec sheet,
  [eatonfazna.pdf](https://cdn.automationdirect.com/static/specs/eatonfazna.pdf), read 2026-12-17). The same sheet
  lists the 13 A and 25 A single-pole C-curve sizes at $36–40 each (its catalog prices; check the live ones). They
  are resettable, and they fit the DIN rail beside Q1–Q4.
- **The wire between the supply and F1 must carry the supply's limit.** At a fault the HRP-600-24 holds up to
  36.5 A. F1 is a breaker at 1.46 × its rating, so it trips thermally and may take minutes. Use 10 AWG with 90 °C or
  105 °C insulation (UL 1015 or MTW): it is good for 40 A (source: NEC Table 310.16, copper, 90 °C column). Keep the
  supply-to-F1 leads under 0.3 m.
- **The zones.** A short in a zone draws up to 36.5 A through its C13, about 2.8 × its rating: a thermal trip in
  seconds (C-curve, estimate), well inside what 14 AWG takes for that long. A single fault can't take out both zones.
- **K1 and K2, one pole a zone.** As drawn, one pole of each carries the whole bus. At 16.7 A that is 93 % of the
  18 A DC-1 rating, and K1 opens it under load whenever the E-stop is pressed. With a pole a zone it is 46 %. The
  third pole stays spare.
- **Voltage drop** (estimate: 1 m of 10 AWG and 1.5 m of 14 AWG each way, at 75 °C): 0.14 V on the bus and 0.26 V
  in a zone, so the heaters lose 3.3 % of their power at 24 V. The PIDs make it up. Setting the HRP-600-24 to 24.4 V
  (it adjusts) would cancel it.
- **The ladder** ([`../control/diagrams/interlock-ladder.png`](../control/diagrams/interlock-ladder.png), drawn by
  `draw.py`) now shows the two zones, and the power single-line shows circuit B and the heater supply as here. The
  cabinet's point-to-point wire list belongs to the wiring run (issue 476's follow-up 6, PR 506). Its first pass
  runs the heater bus on 12 AWG through one pole of K1 and of K2, and leaves F1's size to this note. Its next pass
  needs these values: 10 AWG up to the zones' block, and 14 AWG and a pole of each contactor per zone.

## 2. The outlet: circuit B, the cord, the plug and Q1

| Load on circuit B | Current at 115 V | Basis |
|---|---|---|
| FT-1, every heater on (the warm-up, minutes) | **14.0 A** | model: `cad/out/electrical.md` (with the PC's 3.0 A and the Zaber supply's 2.5 A at their maximum input) |
| FT-1, heaters held (hours: a continuous load) | **10.8 A** | model: the same |
| The control budget's peak | 15.2 A | estimate: `control/power-budget.csv` (the heater supply at its rated input) |
| The supplies' rated inputs, summed | 24.6 A | source: nameplates; no state draws them all at once |

| Circuit B | Held 10.8 A against the continuous limit (80 %, NEC 210.19(A), 210.20(A)) | Peak 14.0 A against the rating | What the machine needs |
|---|---|---|---|
| a 15 A receptacle (5-15R) | 10.8 of 12 A: passes | 14.0 of 15 A: passes, with nothing else on the circuit | the cord and plug as drawn (14/3 SJOOW, 5-15P); **Q1 → FAZ-C15-2-NA** |
| a 20 A circuit (5-20R) | 10.8 of 16 A: passes | 14.0 of 20 A: passes | the same build works: a 5-15P fits a 5-20R |

- **Q1's 20 A against 14 AWG** (the video's "ask the electrician"). A 20 A main breaker doesn't protect a 15 A plug
  or 14 AWG wiring on the cabinet's line side (NEC 240.4(D)). Swap it for the 15 A 2-pole FAZ-C15-2-NA
  ($79 in AutomationDirect's catalog PDF). With FT-1 at 14.0 A peak, that is 93 % of 15 A, but only for the
  warm-up. The cabinet runs at about 40 °C, the FAZ-NA's UL calibration temperature (source: the spec sheet), and a
  UL 489 breaker carries its rating there. Held, the load is 72 %.
- **Only build for 20 A if loads are added.** That means a 12/3 SJOOW cord, a 5-20P plug, Q1 back at C20 and 12 AWG
  on the line side. With the loop option's canned blower (`control/power-budget.csv` row L) the budget reaches
  16.6 A, past a 15 A plug.
- **The cord.** 14/3 SJOOW with two current-carrying conductors is rated 18 A (NEC Table 400.5(A)(1), column B), so
  it is protected by the branch breaker either way.
- **The loop's pump and a chiller stay off circuit B.** They need their own receptacles (chapter 5's table).
- **Which CB 154 circuit carries B** (all six NEMA 5-20 circuits are assigned) **stays open with Facilities.** This
  note doesn't assume an answer.

## 3. Inrush coordination

Each supply charges its input capacitor through an NTC when power comes on. The datasheets give the cold-start
peak at 115 V (source: Mean Well HRP-600, SDR-240, HDR-150 and HDR-60 SPEC sheets, read 2026-12-17). A miniature
breaker's instantaneous release (IEC 60898-1: B 3–5 ×, C 5–10 ×, D 10–20 × its rating) responds to the current
over about a half-cycle. So the comparison that matters is the pulse's I²t against the release threshold's over
8.3 ms. That is an estimate: the pulse is taken as an exponential with a 1 ms time constant.

| Breaker | Behind it | Inrush peak, summed | Instantaneous release | Peak ÷ lowest release | I²t: inrush / release (A²s) | Margin |
|---|---|---|---|---|---|---|
| Q2 (C6) | 2 × HDR-150-15 (±15 V for the head) | 70 A | 30–60 A | 2.33 | 1.2 / 8 | 6 |
| Q3 (C6) | SDR-240-24 (24 V control), HDR-60-5 (the Pi's 5 V) | 63 A | 30–60 A | 2.10 | 1.0 / 8 | 8 |
| Q4 (C10) | HRP-600-24 (heaters) | 35 A | 50–100 A | 0.70 | 0.6 / 21 | 34 |
| Q1 (C20 as drawn) | all of them at once | 168 A | 100–200 A | 1.68 | 2.8 / 83 | 29 |
| Q1 (C15, proposed) | all of them at once | 168 A | 75–150 A | 2.24 | 2.8 / 47 | 17 |
| panel breaker, 15 A (Facilities) | the cabinet | 168 A | 150–300 A (thermal-magnetic, 10–20 ×: estimate) | 1.12 | 2.8 / 188 | 66 |
| panel breaker, 20 A (Facilities) | the cabinet | 168 A | 200–400 A (estimate) | 0.84 | 2.8 / 333 | 118 |

What to do:

1. **Power up in steps on day 1.** Open Q2–Q4, close Q1, then close Q4, Q3 and Q2 one at a time. Hold a peak-hold
   clamp meter on the cabinet's line conductor; the video's step 6.0015 already calls for one. It costs nothing,
   and it removes the summed 168 A from Q1 and the panel breaker.
2. **If Q2 or Q3 trips on switch-on,** fit the D-curve FAZ-D6-1-NA ($40 in the same catalog). Its release starts
   at 60 A. Its thermal trip is the C6's, so it protects the supplies' input wiring as well.
3. **The laser (circuit A).** IPG doesn't publish its inrush. Measure it on the first no-emission power-up. Compare it
   with the 2-pole breaker Facilities installs: its type and its instantaneous setting are Facilities' data.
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
  it with the clamp at first power-up. Over 3.5 mA (IEC 61010-1's single-fault limit), ask the electrician what the
  earth connection needs (a warning label, a permanent connection or an industrial plug). Over 10 mA,
  IEC 60204-1 8.2.8 asks for a protective conductor of at least 10 mm² copper, or a second one. 208/240 V
  receptacles within 6 ft of a sink need GFCI too under NEC 210.8(B) since 2020 (150 V to ground or less).

## 5. Available fault current

The current a short at the cabinet would draw depends on the panel and on the branch's length and gauge, all of
them Facilities' data. So the calculation sweeps them. The source impedance is taken as purely resistive, V ÷ AFC
line to neutral, which overstates the current. Conductor resistances come from NEC Chapter 9 Table 8: at 20 °C for
the most current, at 75 °C for the least. The machine's cord is 1 m of 14 AWG.

| Panel AFC | Branch, one way | Most at Q1 (cold) | Least at Q1 (hot) | Q1 C15 trips instantly (≥ 150 A) |
|---|---|---|---|---|
| 2 kA | 25 ft of 12 AWG | 758 A | 668 A | yes |
| 2 kA | 100 ft of 14 AWG | 202 A | 169 A | yes |
| 10 kA | 10 ft of 12 AWG | 1,951 A | 1,662 A | yes |
| 10 kA | 50 ft of 12 AWG | 626 A | 520 A | yes |
| 22 kA | 10 ft of 12 AWG | **2,183 A** (the bound) | 1,828 A | yes |
| 22 kA | 100 ft of 14 AWG | 223 A | 183 A | yes |

(All 32 combinations are in [`out/power.json`](out/power.json).)

- **Interrupting duty: covered.** At most about 2.2 kA reaches Q1. The FAZ-NA interrupts 10 kA a pole, and 14 kA
  for the C-curve 15–25 A sizes (source: the spec sheet).
- **Clearing a short: the least current still trips Q1 instantly** if Q1 is the proposed C15 (75–150 A). With the
  drawn C20 (100–200 A), a 100 ft branch of 14 AWG gives 169–183 A, inside the release band: that's not a sure
  instantaneous trip, though the panel's 15 A breaker would still clear it. One more reason for C15.
- **The 24 V side:** the HRP-600-24 limits to 36.5 A, so a fault there draws no more than that (source). The FAZ
  breakers' 10 kA at 48 VDC is far more than needed.
- **The cabinet's short-circuit current rating (SCCR)** under UL 508A needs every power component's rating. That is
  the electrician's review, with the panel's AFC.

## 6. What only Facilities (or the electrician) can give

| Item | Why it's needed | Where it goes |
|---|---|---|
| Which circuit carries B; 15 A or 20 A; its receptacle | the build above works on either; the continuous limit | §2 |
| Whether that receptacle is GFCI-protected | the 2.35 mA of leakage against a 4 mA trip | §4 |
| The panel's available fault current (NEC 110.24 label or their short-circuit study), and the branch's length and gauge | §5's sweep becomes one number | §5 |
| The branch breakers' make and type (circuit B, and circuit A's 2-pole) | their instantaneous trip, against §3's inrush | §3 |
| Circuit A's own data: the same three, and its receptacle | the laser's inrush and leakage, measured on day 1 | §3, §4 |
| An electrician's review of the cabinet: F1/F1a/F1b, Q1's change, the SCCR | not done | §1, §2, §5 |

## 7. Parts this changes

These are rows for [`bom-rows.csv`](bom-rows.csv). PR 473's `bom-full/` can take them in; it hasn't merged into the
base yet.

| Ref | Part | Qty | Price (each) | Basis |
|---|---|---|---|---|
| F1 | Eaton FAZ-C25-1-NA (25 A, C, 1-pole, 48 VDC) | 1 | $36.00 | source: AutomationDirect catalog PDF, read 2026-12-17 |
| F1a, F1b | Eaton FAZ-C13-1-NA (13 A, C, 1-pole, 48 VDC) | 2 | $40.00 | source: the same |
| Q1 | Eaton FAZ-C15-2-NA in place of FAZ-C20-2-NA | 1 (swap) | $79.00 | source: the same |
| Q2, Q3 (only if they trip on inrush) | Eaton FAZ-D6-1-NA | 0–2 | $40.00 | source: the same |
| — | 10 AWG UL 1015 (red, black), 2 m each; 14 AWG UL 1015, 4 m; two DIN distribution blocks | 1 lot | $40–70 | estimate |
