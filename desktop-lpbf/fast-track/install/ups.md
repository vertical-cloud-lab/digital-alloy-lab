# A UPS for FT-1's controls (issue 494)

The every-step video's chapter 8 shows this gap at beat 8.0084: "Not designed for FT-1 yet: a UPS on the controls, and
hold and resume". The reliability study proposes the change (`../../reliability/causes.csv` row F1). The supervisor
run (PR 510) wrote ftctl's side of it: the `Ups` setting, the `ON_BATTERY` input and the `POWER_LOST` fault. This
note sizes the UPS, says what it carries and what it doesn't, and covers the wiring that ftctl's side assumes. The
numbers come from [`ups_calc.py`](ups_calc.py) → [`out/ups.json`](out/ups.json). Each is labeled **source**,
**model** or **estimate**.

## Under the cap

The UPS waits for a later budget. FT-1's hardware has a $35,000 cap with $21 left
([`../budget-35k/`](../budget-35k/README.md)), and the UPS with its cord, gland and relay cable comes to $1,193
(§11; [`bom-rows.csv`](bom-rows.csv), phase `later`). FT-1 runs without it:

- **A power cut ends the build in progress.** Everything stops at once: the laser, the heaters, the PC, the Pi, the
  24 V control and the stages. The argon valves are normally closed, so the argon stops too (`control/io-list.csv`
  P-03). The room's O₂ monitor is dark until the mains return.
- **Nothing hazardous restarts by itself when they do** (§7). The G9SE needs its SAFETY RESET, the laser its key
  and LASER START, K1 ftctl's `HEAT_EN`, and the valves the Pi's request through K4.
- **The stages lose their positions,** so they home before the next build. Move the recoater clear of the part
  first.
- **What waiting costs:** the reliability study credits the UPS, with ftctl's hold and resume (PR 510), with about
  one build saved per 250 running days (`../../reliability/causes.csv` F1). Until it is bought, expect to lose about
  that many builds to power cuts.

**A cheaper unit would do.** Any line-interactive UPS of about 1,000 W with a sine-wave output can carry the
controls. CyberPower's CP1500PFCLCD (1,500 VA, 1,000 W, sine wave) runs 10 minutes at 500 W (source: CyberPower's
product page, through a search on 2026-12-17). At the 230 W held load that should be about 25–45 minutes new, and
still over the 12 minutes ftctl needs after §2's derating (estimate, extrapolated from that one point). It was
$240 at B&H, against a $275 list (same search).

- **It has no relay output.** A relay with a 120 VAC coil on the cabinet's first cord, behind Q1, gives ftctl the
  same signal: its NC contact closes on input 8 (`ON_BATTERY`) when the mains fail, as the 5PX's relay does, with
  no change to ftctl's code ($15–30, estimate).
- **Check its transfer time against §3,** and its outlets against §4's load group, before buying.

## Short answer

- **The UPS: an Eaton 5PX1500RTG2.** It is rated 1,440 VA and 1,440 W, line-interactive, with a pure sine wave on
  battery (source: Eaton's datasheet). It is the unit the reliability study, the video and PR 510 already name. CDW
  listed it at about $1,000 and Eaton at about $1,500 (read 2026-11-22, `../../electrical-bom.csv` E9-12).
- **It carries the controls:**
  - the PC with the RTC4, and the monitor;
  - the Pi;
  - the 24 V CTRL supply: the G9SE, the SOLOs and CN708, K1–K4, both O₂ instruments, the valves, the lamps, the
    box fan and the I/O boards;
  - the Zaber stages' 48 V supply.

  With these up, a power cut doesn't lose the machine's state. The piston and the recoater keep their positions,
  so nothing has to re-home over a half-built bed. The PC and the Pi keep the layer number and the logs. The room's
  O₂ monitor and K4 keep guarding the argon. The box stays at the idle argon flow, ready for a resume.
- **It doesn't carry these:**
  - the laser (circuit A);
  - the heater supply (HRP-600-24) and the scan head's ±15 V supplies;
  - the loop's pump or the chiller;
  - the door sign (circuit D).

  Emission and heating stop at once in a power cut, as they do now.
- **Runtime.** ftctl holds for 10 minutes on battery (PR 510's `Ups.shutdown_after_s`). It then writes its state
  and shuts the PC down, about 12 minutes in all.
  - **Held load: about 230 W** (estimate). Eaton's curve gives 60 minutes at that load (source). Take off Eaton's
    −15 % band and an aged battery at 80 % and it is still 41 minutes, 3.4 times what's needed.
  - **At the power budget's maximum (660 W)** it falls to 11 minutes. So read the on-battery load off the UPS's
    screen on day 1. The 10-minute hold fits as long as that load stays under about 640 W.
- **It doesn't save a build on its own.** The laser and the heaters still stop at any cut. The UPS keeps the state;
  ftctl's hold and resume (PR 510) restarts the build afterwards. The study's model credits the pair with about one
  build saved per 250 running days.
- **The cabinet gets a second cord.**
  - The existing cord and Q1 keep the heater supply (Q4) and the head's supplies (Q2).
  - A new 14/3 cord from the UPS feeds Q3, which supplies the 24 V CTRL and the Pi's 5 V.

  Both cords plug in on circuit B. Unplugging both is the lockout, and whether that is enough is open with EHS
  (chapter 5). Mark the cabinet "Two supplies".
- **The on-battery signal comes from the UPS's own relay output.** Set it to "On battery" on the UPS's screen and
  wire it to the Pi's input module, input 8 (`ON_BATTERY`, PR 510's io-list U-01). PR 510's row names Eaton's
  Industrial Relay Card-MS, but the 5PX's built-in relay does the job. The USB link lets the PC's shutdown switch the
  UPS's outputs off once the hold ends, so the battery isn't run flat.

## 1. What it carries, and why

| Load | On the UPS? | Why |
|---|---|---|
| PC with the RTC4, monitor | yes | ftctl runs here: it holds the build, logs the cut and writes the state file. The RTC4 keeps its list and position. |
| Raspberry Pi (HDR-60-5), its I/O module and camera | yes | the supervisor's I/O: valves, O₂, the per-contact inputs, the `ON_BATTERY` input |
| 24 V CTRL (SDR-240-24) | yes | the O₂ instruments, both OX-6 and K4 (argon closes on room O₂ in hardware), the valves (the idle flow), the SOLOs (their readings), the box fan, the lamps |
| Zaber stages (PS14S-48V37) | yes | they hold position. Unpowered, they would re-home, and re-homing the piston mid-build moves the plate. |
| Photodiode and AE decoupler adapters | yes, on load group 1, shed after 60 s on battery | nothing records while the build is held |
| Laser (circuit A, 208/240 V, about 2 kW) | no | a single-phase 120 V UPS can't carry it. Losing it is what stops emission. |
| Heater supply (HRP-600-24, up to 455 W) | no | it would cut the runtime by two-thirds. The plate may cool: AlSi10Mg kept its tensile properties after pauses of 1 to 10 h (`causes.csv` F1). |
| Scan head ±15 V (2 × HDR-150-15) | no | the galvos aren't needed while the build is held. They warm up again while the plate reheats. |
| Loop pump or chiller (circuit C) | no | with the laser and heaters off, nothing needs cooling. The pump's stop opens K6 (PR 510). |
| Door sign (circuit D) | no | it is lit only while the G9SE's outputs are closed, and the laser is off anyway |

## 2. Load and runtime

| Load on the UPS (W) | Running | Budget maximum | Nameplate input | Held on battery |
|---|---:|---:|---:|---:|
| PC with the RTC4 | 150 | 360 | 345 | 100 |
| Monitor | 25 | 40 | 40 | 25 |
| 24 V CTRL (SDR-240-24) | 80 | 159 | 87 | 80 |
| Zaber stages | 20 | 70 | 288 | 15 |
| Pi, HATs, camera (HDR-60-5) | 12 | 32 | 48 | 12 |
| Photodiode, AE decoupler (group 1) | 10 | 15 | 15 | 0 (shed) |
| **Total** | **297** | **676** | **823** | **232** |
| Basis | estimate, from `control/power-budget.csv` | `power-budget.csv` max_W | model: `cad/out/electrical.md` | estimate |

| Case | Load | Runtime, typical (source: Eaton's curve) | Derated (× 0.85 × 0.80) | Need | Margin |
|---|---:|---:|---:|---:|---:|
| Held on battery | 232 W | 60 min | 41 min | 12 min | 3.4 |
| Every primary load at its running value | 297 W | 46 min | 31 min | 12 min | 2.6 |
| The power budget's maximum, group 1 shed | 661 W | 17 min | 11 min | 12 min | 0.94 |
| Every supply at its nameplate input (a bound, can't occur on battery) | 823 W | 12 min | 8 min | 12 min | 0.68 |

- **Line mode:** the nameplate sum is 823 VA, 57 % of the UPS's 1,440 VA.
- **The derating** is an estimate. It is Eaton's ±15 % band on its typical runtimes, times 0.80 for a battery at the
  end of its life, the usual point to replace VRLA (IEEE Std 1188).
- **Day 1: measure it.** The UPS's screen shows the load in watts. Read it on battery during the pull-the-plug test
  (§6). Over about 640 W, the 10-minute hold doesn't fit a worn battery, so shorten `Ups.shutdown_after_s` to 300 s.
- **A smaller UPS** (Eaton's 5PX1000RTG2) might also cover 230 W. Check its runtime curve before choosing it. The
  1500 is the one the repo, PR 510 and the video already name.

## 3. Transfer against the supplies' hold-up

The 5PX transfers to battery in 1–4 ms when the mains fail, and under 10 ms when they are disturbed (source: the
user guide, "normal mode"). The guide gives up to 25 ms in its "sensitive mode". Leave the UPS on its default
setting.

| Supply on the UPS | Hold-up at 115 VAC, full load | Over the 4 ms transfer | Basis |
|---|---:|---:|---|
| SDR-240-24 (24 V CTRL) | 20 ms | 5.0 × | source: Mean Well SDR-240-SPEC |
| HDR-60-5 (the Pi) | 12 ms | 3.0 × | source: Mean Well HDR-60-SPEC; it runs at 65 % load, so longer in practice |
| The PC's 180 W supply | 16 ms | 4.0 × | estimate: Intel's ATX guide asks 16–17 ms |
| Zaber PS14S-48V37 | not published | – | estimate: it runs at about 10 % of its 180 W, so its hold-up is long |

All of them ride through the transfer. The pull-the-plug test (§6) proves it on the real units.

## 4. Wiring

```
circuit B receptacle ─┬─ 5PX1500RTG2 (5-15P) ─┬─ primary 5-15R: PC, monitor, Zaber PS14S-48V37
                      │                       ├─ primary 5-15R: new 14/3 SJOOW cord ─ gland ─ X0 (L, N, PE) ─ Q3 (C6) ─ SDR-240-24, HDR-60-5
                      │                       └─ group 1 5-15R: photodiode and AE adapters (shed after 60 s on battery)
                      └─ existing 14/3 cord (5-15P) ─ Q1 (C15, power.md) ─ Q2 (C6) ─ 2 × HDR-150-15
                                                                          └─ Q4 (C10) ─ HRP-600-24 ─ F1 ─ heaters
5PX relay output (set to "On battery") ─ 2-core cable ─ Pi input module IN8 (ON_BATTERY), 24 V CTRL
5PX USB ─ PC (ftctl, and the shutdown that switches the UPS's outputs off at the end of the hold)
```

- **Q3 moves off Q1.** It becomes the control feed's own breaker, still the FAZ-C6-1-NA-L-SP on the line conductor.
  The plug is the disconnect. The neutral and PE land on X0, and PE bonds to the cabinet's PE bar as the first cord's
  does.
- **A second gland** for the new cord is needed in the cabinet's bottom: one of the 11 if a spare is free, otherwise
  a twelfth hole. The point-to-point wire list belongs to the wiring run (issue 488), and these are the values it
  needs.
- **A label** on the cabinet door: "Two supplies: unplug both cords before opening".
- **The relay's rating** isn't printed in the guide, so check the label on the UPS. The DI module's input draws a few
  mA at 24 V. Alternatively, the DB9's pin 8 optocoupler (48 VDC, 25 mA max; source) reports "on battery" by
  default. But its common (pin 5) is tied to the UPS's chassis, so it ties the 24 V CTRL's 0 V to PE. The relay
  output keeps the two separate.

## 5. Settings on the UPS and the PC

| Setting | Value | Why |
|---|---|---|
| Comm settings › Output signals: the relay output | On battery | its default is "battery fault" |
| In/Out settings › Load segments › Auto shutdown delay, group 1 | 60 s | sheds the photodiode and AE adapters |
| ON/OFF settings › Cold start | off | the machine shouldn't start on battery (a cold start puts the supplies' inrush on the inverter, which limits at 56 A; source) |
| ON/OFF settings › Auto restart | on (the default) | after a long cut the controls come back by themselves. Nothing hazardous restarts (§7). |
| In/Out settings › Sensitivity | the default (High) | its 1–4 ms transfer is the one checked in §3 |
| Battery test | monthly, and logged | the battery is the part that ages |
| PC BIOS: restore on AC power loss | power on | the PC boots after a long cut; ftctl starts in IDLE |
| Eaton IPP or NUT on the PC (USB) | shut the UPS's outputs off 2 min after the PC shuts down | the battery isn't run flat. A full discharge needs 48 h to recharge (source: the guide). |

## 6. A power cut, step by step (with PR 510's ftctl)

| Time | What happens | Basis |
|---|---|---|
| 0 | Mains fail. The laser, the heater supply, the head's supplies and the pump lose power. The pump's stop opens K6, and both laser loops open. | PR 510 (faults.py, POWER_LOST) |
| 1–4 ms | The UPS is on battery. The PC, the Pi, the 24 V CTRL and the stages ride through. | source: the guide; §3 |
| < 1 s | The relay closes `ON_BATTERY`. ftctl raises `POWER_LOST`: it stops the list and the stages, drops EMOFF, drops `HEAT_EN` (K1 opens), and sets the argon to the idle flow. | PR 510 |
| 60 s | Load group 1 (the adapters) switches off. | §5 |
| 0–10 min | If the mains return, ftctl stays in HOLD: a person checks the room's O₂ monitor and resumes with `python -m ftctl resume`. | PR 510; chapter 8 |
| 10 min | Still out: ftctl writes its state file, goes to SAFE_STOP and the PC shuts down. | PR 510 (`Ups.shutdown_after_s`) |
| about 14 min | The UPS switches its outputs off with about three-quarters of its charge left (estimate). | §5 |
| When the mains return | After a short cut, the controls never went down: ftctl is in HOLD, and §7's list keeps the laser, heat and argon off until a person resumes. After a long cut, the UPS restarts its outputs, the PC and the Pi boot, ftctl starts in IDLE, and the G9SE needs its SAFETY RESET because it lost power. Either way the laser needs its key and LASER START. | §7 |

**On day 1, test it by pulling the plug.** Do it with the laser off and no powder in the box. Pull the UPS's plug for
two minutes, and check the following. Then put it back.

- The PC, the Pi and the stages stay up, and the stages keep their positions.
- ftctl logs `ON_BATTERY` and `POWER_LOST`.
- The argon goes to the idle flow.
- The UPS's screen shows the load in watts. Record it (§2).

## 7. What doesn't restart on its own

The G9SE stays powered through a short cut, so its outputs stay closed. These are what keep anything hazardous from
restarting when the mains return:

- **The laser.** It needs its key and LASER START (pins 10-11) after its own power-up (IPG's 24-pin guide), and K6
  needs the pump's START (PR 510). On arrival, check that the 2015 unit does need START after a power cycle; the
  laser-interface checks in `control/README.md` §5 already list its pins.

  If it doesn't need START, ask the electrician for a mains-present relay on the first cord. Its contact would drop
  the G9SE's supply, so a cut needs a SAFETY RESET, as it does without a UPS. That changes no performance level in
  [`safety-pl.md`](safety-pl.md), because the G9SE's outputs only open.
- **The heaters.** K1 needs ftctl's `HEAT_EN`, which `POWER_LOST` drops and only a person's resume sets again. K2
  stays under the CN708's latching limit, as now.
- **The argon.** The valves need the Pi's request and K4, which the room's O₂ monitor holds. All three are on the
  UPS.

IEC 60204-1 §7.5 asks that a machine not restart by itself after a supply interruption where that could cause a
hazard. The list above is how FT-1 meets that with the UPS fitted. The electrician's review should confirm it.

## 8. Circuit B with the UPS

| Case | Without the UPS | With the UPS | With the UPS recharging (the first 3 h after a cut) | Basis |
|---|---:|---:|---:|---|
| Warm-up peak (every heater on) | 14.0 A | 14.1 A | 15.0–15.5 A | model (`cad/out/electrical.md`), plus the UPS's 2 % loss and a 100–150 W charger (estimate) |
| Heaters held | 10.8 A | 10.9 A | 11.8–12.3 A | the same |

- **Held, it stays under a 15 A receptacle's 12 A continuous limit.** The recharge doesn't count as continuous: it
  ends within 3 hours, and NEC Article 100 defines a continuous load as 3 h or more.
- **The warm-up peak while the UPS recharges** passes 15 A by up to 0.5 A, on the conservative sum that counts the
  PC's and the Zaber supply's maximum inputs. In practice those two draw about a quarter of that (the running column
  in §2). On a 15 A receptacle, wait for the UPS to show 90 % charge before starting a warm-up after a cut. A 20 A
  circuit needs no wait.
- **Earth leakage** (estimates: install/power.md §4, plus 0.5 mA for the UPS's own filter):
  - the UPS's cord carries 2.25 mA, 64 % of IEC 61010-1's 3.5 mA;
  - the cabinet's first cord carries 0.6 mA;
  - circuit B carries 2.85 mA, 71 % of a GFCI's 4 mA trip. That margin is thinner than without the UPS, so measure
    it on day 1, as power.md §4 says.

## 9. Where it goes

- **Tower mode, on its stands, off the floor.** A shelf near circuit B's receptacle, away from where powder is
  handled, with its front intake clear. It weighs 23 kg and runs at 0–40 °C (source).
- **Not on the bench.** The bench's modal and seismic checks don't count it.
- **The room's layout**, and so the exact place, waits on the person who measures CB 154.

## 10. Maintenance

| When | What | Basis |
|---|---|---|
| Day 1 | Pull-the-plug test (§6); record the load on battery | §2, §6 |
| Monthly | The UPS's battery test; read its log. Add it to the monthly checks | the guide's battery test setting |
| After any cut | Read ftctl's log and the UPS's event log. Confirm the hold, the state file and the shutdown happened. | PR 510 |
| Every 4 years at most | Replace the internal battery modules (hot-swappable) | source: the guide ("rated for a 3-5 year service life ... replace at least every 4 years"; life halves for each 10 °C over 25 °C) |

## 11. Parts

These are rows for [`bom-rows.csv`](bom-rows.csv), all `later` (see Under the cap).

| Ref | Part | Qty | Price | Basis |
|---|---|---|---|---|
| U1 | Eaton 5PX1500RTG2 UPS | 1 | $1,137.99 (CDW), $1,367.10 list | source: `../../electrical-bom.csv` E9-12, read 2026-11-22 |
| U1a | Cord, 14/3 SJOOW, 2 m, with a NEMA 5-15P | 1 | $20–35 | estimate |
| U1b | Cable gland for the cord (as the cabinet's others), and a 3-way terminal block (X0) with its end plate | 1 lot | $10–20 | estimate |
| U1c | 2-core 0.5 mm² cable, 3 m, from the UPS's relay to the input module; label "Two supplies" | 1 lot | $10–15 | estimate |

## 12. Not done here, and why

- **The cabinet's CAD and wire list.** The second cord, its gland and X0 aren't drawn. That belongs to the wiring run
  (issue 488, PR 506), and §4 gives the values.
- **io-list U-01 and ftctl's `Ups` docstring** (PR 510) name the Industrial Relay Card-MS, and point to a
  `control/README.md` §14.2 for the load and runtime. This note is that section's content. The relay card isn't
  needed (§4).
- **The 2015 laser's restart behavior** (§7). Check it on arrival.
- **The real load on battery.** Measure it on day 1 (§2).

## Sources

- Eaton 5PX1500RTG2 datasheet (rating, transfer, outlets, communication ports, weight, operating range), read
  2026-12-17: <https://assets.tripplite.com/product-pdfs/en/5px1500rtg2.pdf>
- Eaton 5PX G2 Advanced User Guide, 614-40095-00 (transfer modes, output signals and the relay, settings menus, cold
  start and auto restart, the battery-mode short-circuit limit, recharge times, battery life), a reseller's copy read
  2026-12-17: <https://inquirecontent2.ingrammicro.com/User-Manual/1070843311.pdf>
- Eaton's battery runtime table for the 5PX1500RTG2 (internal batteries), read 2026-12-17:
  <https://eg.eaton.com/ups-battery-runtime/en-us/5PX1500RTG2>
- Mean Well SDR-240, HDR-60 and HDR-150 specifications (hold-up time at 115 VAC), read 2026-12-17:
  <https://www.meanwell.com/Upload/PDF/SDR-240/SDR-240-SPEC.PDF>,
  <https://www.meanwell.com/Upload/PDF/HDR-60/HDR-60-SPEC.PDF>,
  <https://www.meanwell.com/Upload/PDF/HDR-150/HDR-150-SPEC.PDF>
- The price: [`../../electrical-bom.csv`](../../electrical-bom.csv) row E9-12 (CDW, eaton.com list, read 2026-11-22)
- What the UPS carries and what ftctl does on a cut: PR 510's `config.Ups` and the `POWER_LOST` fault
  (<https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/510>)
