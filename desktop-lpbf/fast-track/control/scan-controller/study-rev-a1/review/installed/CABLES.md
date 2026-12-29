# Cables, shields, grounding and connectors

Part of the [installed review](README.md). Labels: **verified** (read in a file or a maker's
document, named each time), **model**, **estimate**, **suspected**. The wiring plan is the
`claude/ft1-wiring-gas-20261217` branch (`desktop-lpbf/fast-track/wiring/`, last commit `2837a3a2`); it
is not merged, so line references to it are in [`setup/current_setup.md`](setup/current_setup.md).
Mechanical numbers come from [`fit/FIT.md`](fit/FIT.md).

## Short answer

- **The pin-outs are right at every end that can be checked.** J2 matches SCANLAB's sheet pin for pin.
  J1 and J4 match the cabinet's terminals. J3's far end can't be checked: the laser's DA-15 and BNC
  are not mapped until it arrives.
- **The documents give two different shield rules, and the box needs the second.** The wiring plan
  lands every shield at the cabinet only. The box's own design bonds the laser and status shields all
  round at the box. Bond those two, and the XY2-100 braid, at both ends.
- **As drawn, the status cable can't be fitted.** It is 11.4 mm across and the hood's gland takes
  9 mm. It carries five wires, so a thinner cable is the fix.
- **Three wires are missing from the plan:** the box's PE strap, the USB cable and the laser lead have
  no row in the wire list, no gland in the cabinet and no route.
- **One wiring slip destroys an input:** X4:30 (heartbeat, 3.3 to 5 V only) sits next to X4:31
  (+24 V).
- **No wrong plug does damage.** The three terminal plugs differ in pitch or pin count.

## 1. Each cable, as planned and as it should be

| Cable | From, to | As planned (verified in the documents) | What to change | Why |
|---|---|---|---|---|
| XY2-100 | J2 (DB-25 female) to the head's DIGITAL IN (DB-25 female) | 5 pairs 24 AWG, foil and braid, 10 ft, male solder-cup plugs in metal hoods; a molded untwisted DB-25 cable as a bench stand-in | Nothing in the cable. Bond the braid all round in both hoods. At the box, J2's flange stands 2.4 mm behind the wall (fit report, B1), so fit a conductive spacer frame between flange and wall | The braid's current must reach the box at the wall, not through the board's `CHASSIS` copper and one standoff |
| LASER | J3 to the laser's BNC (gate) and DA-15 (analog) | Not ordered; not in the wiring plan | Two pairs under one overall shield; shield bonded all round at the box's EMC gland and at the DA-15's metal hood; `GND_L` inside the shield and never clamped in the gland ([noise report](noise/NOISE.md), section 1) | Keeps a step between the two chassis off the laser barrier |
| STATUS IN | X4:27 to 30 and 32 to J4 | `scan_status`: 12 × 20 AWG shielded, 11.4 mm; shield at the cabinet's bar only, cut back at the box | A 5- or 7-core shielded cable of 9 mm or less; shield in the EMC gland at the box **and** on the cabinet's shield bar | It doesn't pass the M16 gland (4.5 to 9 mm). An unbonded shield brings its noise through the box wall |
| 24 V | X4:31, 32 to J1 | `scan_24v`: 5 × 20 AWG, 8.1 mm, unshielded, its own cabinet gland 35 mm from the status cable's | Nothing in the cable. Run it in one bundle with the status cable, the USB cable and the PE strap | The loop between them is what a nearby current couples into |
| USB | The Pico 2's micro-B to the Pi | A 2 m cable on the box's BOM; not in the wiring plan; no cabinet gland | Add it to the plan with a gland (the bottom gland the box's design suggests). Straight into the host, no hub. Tie it down within 100 mm of the box | Weakest port for static and bursts ([noise report](noise/NOISE.md), sections 3 and 4); no strain relief |
| PE strap | The box's M5 stud to the cabinet's PE | 4 mm² green and yellow, "0.5 m or less" in one document and 1 m bought in another; not in the wire list | Add it to the wire list and give it a gland. 0.5 m can't reach: the stud is about 0.37 m below the cabinet (estimate from the CAD). 1 m is fine | It is the box's safety earth and the return for discharges onto the box |

## 2. Shields: one rule for this box

The wiring plan's rule, "shield at the cabinet end only", suits millivolt analog signals, where a
shield current at 60 Hz would add hum. Nothing on this box is like that: its signals are 24 V levels
into optocouplers, RS-422 pairs and a 0 to 10 V level into the laser. What matters here is that a
cable entering a metal box brings its noise in unless its shield meets the wall where it enters
(the Dec 17 fields study says the same of its own result).

| Shield | Box end | Far end | Changes |
|---|---|---|---|
| XY2-100 braid | Metal hood, jack screws, J2 flange to the wall through the spacer frame | Metal hood on the head's connector | none in the plan; the frame is new |
| LASER overall shield | EMC gland on the hood | DA-15 metal hood | lead to be specified |
| STATUS IN shield | EMC gland on the hood | Cabinet shield bar | the wiring plan's far-end cut-back, for this one cable |
| USB shield | The Pico's connector shell, which is `GND` | The host | none possible |

Bonding both ends puts the status cable's shield in parallel with the PE strap. That is intended:
the strap's 4 mm² (4.3 mΩ for 1 m) carries most of any earth current at 60 Hz, against roughly 30 mΩ
for 2 m of braid (estimate). The laser lead's shield joins the earths of two branch circuits; that
is wanted too ([noise report](noise/NOISE.md), section 4, item 4).

**The head's earth is not decided** (verified: the wiring plan leaves the ±15 V midpoint's bond open,
and no document bonds the gantry or the head's housing to PE). As planned, the XY2-100 braid may be
the head housing's only earth path. Bond the gantry frame to PE, and decide the ±15 V midpoint after a
meter check of the head ([bench list](BENCH.md), item 12).

## 3. Grounding at the box

| Point | State | Verdict |
|---|---|---|
| Box to PE | Strap on the M5 stud; missing from the wire list | Add it |
| `GND` to the box | R37, 0 Ω, at MH3 beside J1 (verified in both board files) | Keep. It makes a second 0 V to PE bond beside the cabinet's X2:8, which the wiring plan's text forbids. Write the exception into the plan ([noise report](noise/NOISE.md), section 4) |
| `GND_H` to the box | 1 MΩ and 4.7 nF at MH2 and J2's shell (verified) | Fine |
| `GND_L` to the box | **Nothing** (verified) | Add 4.7 nF 1 kV and 1 MΩ at J3: a board change, [`fixes/installed_a1.py`](fixes/installed_a1.py). On the boards already ordered, fit the same two parts between J3 pin 2 and the hood's ground stud |
| `0V_F` | Cabinet 0 V at X4:32, the same terminal as J1's return (twin ferrule) | Fine |
| Lid to body | Six screws, bare lap joint | Fine; don't paint the joint |
| MH1 and MH4 | Plated holes with no net (the spec says all four are chassis) | Harmless; already in the machine-fit review |

## 4. Pin-outs at both ends

**J1 and J4 to the cabinet** (verified: `kicad/design.py` against the wiring plan's terminal table).

| Board pin | Net | Cabinet terminal | Signal there | Level |
|---|---|---|---|---|
| J4-1 | FIN1 | X4:27 | O₂ OK, the trace analyzer's alarm relay | 24 V when OK |
| J4-2 | FIN2 | X4:28 | TRACE_SAMPLE, the G-04 valve's coil voltage | 24 V when open |
| J4-3 | FIN3 | X4:29 | SAFETY_OK (read only) | 24 V |
| J4-4 | FIN4 | X4:30 | Host heartbeat from a USB GPIO adapter | **3.3 to 5 V only** |
| J4-5 | 0V_F | X4:32 | 0 V | |
| J1-1 | +24V_IN | X4:31 | +24 V | |
| J1-2 | GND | X4:32 | 0 V, twin ferrule with J4-5 | |

- **X4:30 next to X4:31 (suspected hazard, model).** A wire one terminal over puts 24 V on IN4: about
  48 mA through its optocoupler's LED (limit 50 mA) and 1.1 W in R44, a 470 Ω resistor rated 0.25 W
  (the Dec 23 machine-fit review has the same figures). Smallest fix, wiring: leave a spare terminal
  between them, or put an end plate there, and label X4:30 "5 V max". The board-side fix is in the
  machine-fit review.
- **IN2 reads a valve coil directly.** When the G-04 valve switches off, its coil's kick arrives on
  IN2's wire. The input survives it (4.7 kΩ, and a diode across the LEDs). Fit the flyback diode or
  suppressor plug the wiring plan already suggests at that valve, and treat it as required.
- **IN1 is a 10 A relay switching 4.4 mA** (verified: analyzer data sheet; no minimum load stated).
  Power-relay contacts can film over at such a load. The input still reads "OK" with up to about
  16 kΩ of contact resistance (model), so the risk is small. If IN1 ever flickers, a 2.2 kΩ 1 W
  resistor from X4:27 to 0 V adds 11 mA of wetting current.
- **The analyzer's relay must be set fail-safe** (verified in its manual: the factory setting is not
  fail-safe, and with DIP switch 8 on, the stored configuration overrides the switches). Otherwise a
  dead analyzer reads "O₂ OK".

**J2 to the head** (verified: `kicad/design.py` against SCANLAB's pin-out sheet for the hurrySCAN 20,
25 and 30).

| J2 pins | Board | Head's DIGITAL IN | Match |
|---|---|---|---|
| 1, 14 | CLOCK−, CLOCK+ | CLOCK−, CLOCK+ | yes |
| 2, 15 | SYNC−, SYNC+ | SYNC−, SYNC+ | yes |
| 3, 16 | CHAN1−, CHAN1+ (X) | CHAN1−, CHAN1+ | yes |
| 4, 17 | CHAN2−, CHAN2+ (Y) | CHAN2−, CHAN2+ | yes |
| 5, 18 | Z pair; driver U37 and its clamp not fitted, so open | CHAN3, "do not connect" without the z-out option | yes |
| 6, 19 | STATUS−, STATUS+ | STATUS−, STATUS+ | yes |
| 7 to 13, 20 to 25 | no connection | "do not connect" | yes |
| Shell | `CHASSIS` | not named on the sheet | can't tell |

- The cable is male to male and wired one to one. A molded DB-25 cable is safe pin for pin, because
  the board leaves every "do not connect" pin open. It is not twisted, so keep it for bench work.
- **A null-modem DB-25 cable looks the same and is wrong** (suspected). It swaps pins 2 and 3, 4 and
  5, and 6, 8 and 20. Ring out any cable that didn't come with a wiring diagram
  ([bench list](BENCH.md), item 10).

**J3 to the laser** (the board side verified; the laser side unknown).

| J3 pin | Net | Laser end, to be confirmed | Check on arrival |
|---|---|---|---|
| 1 | GATE_OUT | BNC center | Input resistance. IPG's guide gives 6 mA at 5 to 24 V; a 50 Ω input would overload R34 and the laser-side supply (machine-fit review, item 4) |
| 2 | GND_L | BNC shell | Is the shell isolated from the chassis? |
| 3 | AOUT | DA-15, analog control pin | Pin number; input resistance (the guide gives 1 mA at 10 V) |
| 4 | GND_L | DA-15, analog common | Is it isolated from the chassis and from the BNC shell? |

## 5. Wrong-plug mistakes

| Mistake | Can it be made? | What happens | Verdict |
|---|---|---|---|
| Laser plug (4-pin, 3.81 mm) into J4 (5-pin) | Yes, at either end of the header | The laser's two inputs land on status inputs: 4.7 kΩ and LEDs to `0V_F`, with no source. Nothing is driven | Harmless (model) |
| Status plug (5-pin) into J3 (4-pin) | No, it is one position too wide | | Fine |
| 24 V plug (5.08 mm) into J3 or J4 (3.81 mm), or the reverse | No, the pitch differs | | Fine |
| 24 V plug wired backwards | Yes | D1 blocks; nothing powers up | Harmless (verified in `design.py`) |
| A status input wired backwards | Yes | 24 V across 4.7 kΩ and a diode | Harmless (verified) |
| Status plug or X4 wired one position over | Yes | 24 V on IN4 through 470 Ω: the X4:30 case above | **Damage to IN4** (model) |
| DB-25 plug into the wrong DB-25 | Not on FT-1 today: the head's DIGITAL IN is the only other DB-25, and it is this cable's far end. If the RTC4 fallback is bought, its breakout adds DB-25s | | Label the cable ends |
| Laser DA-15 and head power DE-9 | Different sizes from the DB-25 | | Fine |
| Micro-USB from a charger instead of the host | Yes | The board powers up from 5 V with no host; the heartbeat permit stays off | Harmless |

Smallest fix for the lot: a label on each plug naming its connector, and the 5 V limit marked on the
status plug's pin 4. The board's silkscreen has only pin-1 marks at J3 and J4 (machine-fit review,
item 3), and the hood hides the headers, so the plugs are what a person sees.

## 6. Hot-plugging

Rules, from [noise report](noise/NOISE.md) section 6: 24 V off before J1; laser key off before J3;
head supply off before J2; USB at any time. J1's inrush uses 15 to 39 % of the fuse's melting energy
(simulated), so an accident does no harm.

## 7. Glands, hood and strain relief

All from the [fit report](fit/FIT.md), sections C and F; all are changes to the box.

| Where | What goes wrong | How sure | Smallest fix |
|---|---|---|---|
| STATUS IN gland | The 11.4 mm cable doesn't enter an M16 gland; an M20 doesn't fit beside J1's | High (gland range from the box's BOM; cable from the wiring plan) | The thinner cable of section 1 |
| J4 and J1 glands | 22 mm apart: two M16 hexes can't both be turned | Medium (hex size from memory) | Move J1's gland 5 mm |
| Hood | It can't slide back along cables clamped in EMC glands, and the terminal screws can't be reached with it on | High | A two-piece hood: a gland bracket that stays, a cover that comes off |
| Hood screws | 4.4 threads of M3 in a 2.2 mm cast wall carry every pull on three cables | High | Through screws with nuts (one of the three stays tapped) |
| USB | No strain relief at all | High | A tie mount within 100 mm |
| XY2-100 | With the flange off the wall, plug loads go into J2's solder joints | Medium | The spacer frame |

## 8. Checked and found fine

- J2 against SCANLAB's sheet, all 25 pins and the shell.
- J1 and J4 against the cabinet's terminals, and the level on each.
- Reverse polarity on J1 and on each status input.
- Every wrong-plug pairing in section 5.
- Wire gauge: 20 AWG carries the board's 0.16 A with a 10 mV drop over 2 m (model).
- The 24 V cable in its polyamide gland (8.1 mm in a 4 to 10 mm gland).

## 9. Could not check

- The laser's connectors, pins, input resistance and isolation (not here until it arrives).
- Whether the head's connector shell is bonded to its housing, and its 0 V to either (SCANLAB's
  manual was not found; the pin-out sheet is silent).
- Gland hex sizes and the laser and XY2-100 cables' diameters (catalog values from memory; Phoenix,
  LAPP and TE refused the runner).
