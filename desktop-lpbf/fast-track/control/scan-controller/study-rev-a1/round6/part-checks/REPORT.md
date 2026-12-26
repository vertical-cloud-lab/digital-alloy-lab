# Round 6: the part for U20 (finding B1)

**U20 becomes TI's UCC5304DWVR (JLCPCB C2878299), an isolated gate driver powered from `+3V3` and `+12V_L`.** It is the one part
found whose data sheet gives the output at every voltage of both supplies and with either supply missing, and whose input
ignores a logic output that is itself unspecified. Its weak point is stock: 130 at JLCPCB, 5 needed.

Everything here is read from data sheets and from JLCPCB's public part library on Dec 26, 2026. Nothing was measured.
The choice was posted on PR 653 at 04:47 UTC, before any routing.

## What the part has to do

Round 4's U20 and U21 are Lite-On 6N137S-TA1-L optocouplers on `+5V_L`. Lite-On specifies them at 2.7 to 3.6 V and at
4.5 to 5.5 V only (`../../round4/part-checks/REPORT.md`). U27, the gate driver that feeds J3, runs from `+12V_L` and
leaves its lockout at 3.7 to 4.65 V, when `+5V_L` is still 1.7 to 2.9 V (round 5's circuit review). So U27 can act on a dark optocoupler's output in bands
where nothing says what that output does (open finding No. 13 in `../../ROUNDS.md`, B1).

The replacement has to say, in its data sheet, that the laser side sees "gate off":

1. at every laser-side supply voltage from 0 V to full, rising and falling;
2. with the logic side at any voltage from 0 V to full, and with the logic side reset or unplugged;
3. with an input that is high = on, so that a dead logic side reads as off;
4. across the board's 3.5 mm barrier, at 12 V out, from a 3.3 V logic output, in a package JLCPCB assembles.

## The options

Stock and single-piece price are JLCPCB's assembly library, read between 04:11 and 05:44 UTC on Dec 26.

| | **UCC5304DWVR** (TI) | FOD3182SD (onsemi) | UCC23513BDWYR (TI) | UCC5350SBDR (TI) | ISO7710FDR (TI) |
|---|---|---|---|---|---|
| Kind | isolated gate driver | gate-drive optocoupler | gate driver with an LED-like input | isolated gate driver | digital isolator, not a gate driver |
| Laser-side supply | `+12V_L` (6 to 18 V) | `+12V_L` (10 to 30 V) | `+12V_L` (10 to 33 V) | `+12V_L` (9.5 to 33 V) | `+5V_L` only (2.25 to 5.5 V) |
| Output with that supply below lockout or missing | low, stated | low, stated | low, stated | low, stated | "undetermined" |
| Output with the logic side unpowered or ramping | low, stated: its own lockout on `+3V3` | no input supply: it follows whatever drives the LED | no input supply: the same | low, stated | low (F version), but undetermined from 1.7 to 2.25 V |
| Band it doesn't cover | none the rails rest in | U57 below 1.65 V | U57 below 1.65 V | none the rails rest in | laser side unpowered, and 1.7 to 2.25 V on either side |
| Input | high = on; rising 1.6 to 2.0 V, falling 0.8 to 1.25 V; open = low | LED on = on; sure on at 7.5 mA, sure off below 0.8 V | diode on = on; sure on at 4 mA, specified at 7 to 16 mA; off below 0.9 V | high = on; 0.55 to 0.7 of its supply; open = low | high = on; open = low |
| Delay | 28 ns typical, 40 ns max | 120 to 145 ns typical, 210 ns max | 70 ns typical, 105 ns max | 65 ns typical, 100 ns max | 11 ns typical, 17 ns max |
| Noise immunity, minimum | 100 kV/µs | 35 kV/µs | 150 kV/µs | 100 kV/µs | 85 kV/µs |
| Isolation; package creepage | 5000 Vrms; over 8.5 mm | 5000 Vrms; 8 mm | 5700 Vrms; over 8.5 mm | 3000 Vrms; 4 mm | 3000 Vrms; 4 mm |
| JLCPCB stock; price for one | 130; $3.13 (C2878299) | 1,255; $1.19 (C479708) | 16,407; $0.79 (C2869904) | 2,451; $1.80 (C2878307) | 91; $1.77 (C2865544) |
| Fits U20's place | new footprint, wider: 8.85 mm between its pad rows, 7.53 mm today | same footprint | new footprint (6 pins) | no: a narrow body, whose pads would land on the `+5V` feed along the barrier | no, same reason |

**What decides it.** Four parts state the laser side fully: UCC5304, FOD3182, UCC23513B, and UCC5350SB in a body
that doesn't fit. Only UCC5304 and UCC5350SB also have a supply and a lockout on the logic side. The other two take their
input from an LED or an LED-like diode fed by U57 (74LVC1G11), and 74LVC logic is specified from 1.65 V up. With "assume the worst where a data sheet is silent", `+3V3` between about 0.8 and 1.65 V while the laser
side is up can't be shown safe for them. That is true of round 4 as well. UCC5304 ignores its input while `+3V3` is
below 2.35 V, so U57's band never reaches the gate.

Two further points against the LED-input parts, from their own data sheets: FOD3182 is sure to be on only at 7.5 mA
and is recommended at 10 to 16 mA, and UCC23513B at 7 to 16 mA. From U57 at 3.3 V minus 5 %, through one resistor,
neither current stays inside its range over the forward voltage's spread (1.1 to 1.8 V and 1.8 to 2.4 V). TI says so
for its part: "Typically, MCUs cannot provide the required forward current. Hence use a buffer" [UCC23513 p.21].

**Not a gate driver:** ISO7710F is the option of that kind in the table. Others read for this and set aside, each for
what its data sheet says about an unpowered or low supply:

| Part | Kind | What the data sheet says | Stock; price |
|---|---|---|---|
| TI ISO7710F, ISO7721F, ISO6721F | digital isolators, default low | "When VCC2 is unpowered, a channel output is undetermined" [ISO7710 p.20]; the same sentence for the other two [ISO772x p.25, ISO672x p.28]. They run from 5.5 V at most, so they stay on `+5V_L` | 91, $1.77; 749, $2.04; 10,893, $0.74 |
| onsemi 6N136 types (6N136SDM), Broadcom 6N136, HCPL-0501 | transistor-output optocouplers | only a leakage limit with the LED dark, at full supply: "IOH Logic High Output Current IF = 0 mA, VO = VCC = 5.5 V" [ONHCPL05 p.4]. Nothing below that supply, and the output inverts | 21,861, $0.98 |
| Toshiba TLP2745, TLP2345, TLP2348, TLP2309 | logic-output optocouplers | "This product can operate in power supply voltage 4.5 V to 30 V" [TLP2745 p.1]; no statement below 4.5 V | 6,016, $0.72 |
| Analog Devices ADuM4120 | isolated gate driver | output-side supply unpowered: "High-Z" [ADUM4120 p.7] | 10, $9.19 |
| Infineon 1EDB8275F | isolated gate driver | its lockout table starts at 1.2 V: "1.2 V < VDDO < UVLOVDDO,on L" [1EDB p.7] | 429, $1.62 |
| Broadcom HCPL-3180, onsemi FOD3180 | gate-drive optocouplers | lockout given as typical values only, no table of output against supply | not read |
| Toshiba TLP250H, TLP5772 | gate-drive optocouplers | lockout limits given, but the truth table is by LED state only | not read |

## What each data sheet says

Quotations are from text taken from each PDF with `pdftotext`; the tag gives the document and the PDF page.

**UCC5304** (TI SLUSDV5B, October 2019, revised April 2020; <https://www.ti.com/lit/ds/symlink/ucc5304.pdf>).

- Front page: "both supplies have undervoltage lockout (UVLO), and active pull down protection clamps the output below
  2.1-V when unpowered or floated." [UCC5304 p.1]
- Thresholds: "VVCCI_ON UVLO Rising threshold 2.55 2.7 2.85 V", "VVCCI_OFF UVLO Falling threshold 2.35 2.5 2.65 V";
  "VVDD UVLO Rising threshold 5.0 5.5 5.9 V", "VVDD_OFF UVLO Falling threshold 4.7 5.2 5.6 V". [UCC5304 p.8]
- The laser side: "When the VDD bias voltage is lower than VVDD_ON at device start-up or lower than VVDD_OFF after
  start-up, the VDD UVLO feature holds the effected output low, regardless of the status of the IN pin." [UCC5304 p.15].
  Table 2, "VDD UVLO Feature Logic" [UCC5304 p.16], gives output L for all four rows: below the on threshold before
  start-up and below the off threshold after it, each with the input H and L.
- The logic side: "The device isn't active unless the VCCI voltage exceeds VVCCI_ON on start up. The input signal will
  not be delivered when the VCCI suply is less than VVCCI_OFF." [UCC5304 p.15]. Table 1, "VCCI UVLO Feature Logic"
  [UCC5304 p.15], gives output L for the same four rows.
- Unpowered: "When the output stages of the driver are in an unbiased or UVLO condition, the driver outputs are held low
  by an active clamp circuit that limits the voltage rise on the driver outputs" and "the output is effectively clamped
  to the threshold voltage of the lower NMOS device, typically around 1.5V, when no bias power is available."
  [UCC5304 p.15]. The limit is the table's row "Driver output (VOUT) active pull down", 1.75 V typical and 2.1 V at
  most while sinking 200 mA: "VOAPD VVDD, IOUT = 200 mA 1.75 2.1 V" [UCC5304 p.8].
- Falling supply: "when either VCCI or VDD receive a voltage less than their respective off thresholds, there is <1µs
  delay, depending on the voltage slew rate on the supply pins, before the outputs are held low." [UCC5304 p.13]
- Rising supply: "the output will not update until tVCCI+ to OUT or tVDD+ to OUT after VCCI or VDD crossing its UVLO
  rising threshold" [UCC5304 p.13]: 40 µs typical and 59 µs at most on the logic side, 22 and 35 µs on the laser side.
- Input: "VINH Input high threshold voltage 1.6 1.8 2 V VINL Input low threshold voltage 0.8 1 1.25 V" [UCC5304 p.8].
  Open: "an internal pull-down resistor forces the pin low. This resistance is typically 200 kΩ" [UCC5304 p.16].
- Isolation: "CPG External creepage (1) Shortest pin-to-pin distance across the package surface > 8.5 mm"
  [UCC5304 p.6].

**FOD3182** (onsemi FOD3182/D, rev. 2, September 2021).

- Truth table, with the columns LED, supply rising, supply falling, output: "Off 0 V to 30 V 0 V to 30 V Low",
  "On 0 V to 7.4 V 0 V to 7 V Low", "On 7.4 V to 9 V 7 V to 8.5 V Transition", "On 9 V to 30 V 8.5 V to 30 V High"
  [FOD3182 p.2]. This is the plainest laser-side statement of all the parts read.
- Input: "IFLH Threshold Input Current Low to High IO = 0 mA, VO > 5 V − 3.0 7.5 mA", "VFHL Threshold Input Voltage
  High to Low IO = 0 mA, VO < 5 V 0.8 − − V" [FOD3182 p.4].

**UCC23513B** (TI SLUSD31F, revised July 2026).

- "Table 7-2. Function Table for UCC23513 with VCC Rising": "OFF (IF< IFLH) 0V - 33V Low", "ON (IF> IFLH) 0V - UVLOR
  Low" [UCC23513 p.20]; Table 7-3 gives the same for VCC falling.
- "UVLOR Under Voltage Lockout VCC rising VCC_Rising, IF=10mA 7.8 8.5 9.2 V" [UCC23513 p.7].
- Input: "Since the input stage is an emulated diode, power supply is not needed at the input." [UCC23513 p.16];
  "IF (ON) Input Diode Forward Current (Diode "ON") 7 16 mA" [UCC23513 p.4].

**UCC5350SB** (TI SLLSER8J, revised August 2024). "When VCC is lower than VIT+ (UVLO) at device start-up or lower than
VIT–(UVLO) after start-up, the voltage-supply UVLO feature holds the effected output low, regardless of the input pins
(IN+ and IN–) as shown in Table 8-2." [UCC5350 p.29]; Table 8-3 says the same for the output side [UCC5350 p.30].
Narrow body only: "CPG External Creepage(1) Shortest pin–to-pin distance across the package surface ≥4 mm"
[UCC5350 p.8].

**ISO7710F** (TI SLLSER9E, revised December 2024). "When VCC2 is unpowered, a channel output is undetermined (2)."
and "(2) The outputs are in undetermined state when 1.7 V < VCC1, VCC2 < 2.25 V." [ISO7710 p.20]. It doesn't close
the gap, and it can't run from 12 V.

## What UCC5304's data sheet leaves, and what the board does about it

1. **"Low" at an unpowered or locked-out output means "below 2.1 V", not 0 V.** U27 (UCC27517) may read anything above
   1.0 V as high: "VIN_L Input signal low threshold 1.0 1.2" [UCC27517 p.6] (TI SLUSAY4D). TI calls its input
   thresholds "fixed and independent of the VDD supply voltage" [UCC27517 p.3]; the table's limits are tested at 12 V. So R31 (10 kΩ) and R33 (4.7 kΩ to
   `GND_L`) divide U20's output: U27's pin 3 gets 0.32 of it. A clamped output gives at most 0.67 V. An 11.0 V output
   gives 3.5 V, and U27 needs 2.4 V at most.
2. **Up to 1 µs passes before a falling `+3V3` locks the output**, and in that time U57's output is unspecified once
   `+3V3` is under 1.65 V. R12 (2.2 kΩ) and R39 (10 kΩ to `GND`), with the chip's own 200 kΩ, give U20's input 0.81 of
   U57's output: at most 1.34 V from a rail under 1.65 V, below the lowest rising threshold of 1.6 V. A real request
   gives 2.4 V or more at 3.135 V of `+3V3`, against a threshold of 2.0 V at most.
3. **Between each on threshold and the recommended minimum** (2.85 to 3.0 V of `+3V3`, 5.9 to 6.0 V of `+12V_L`) the
   part is awake but outside its recommended range. Neither rail rests there: `+12V_L` is 11.0 to 13.5 V and `+3V3` is
   3.3 V ± 5 %.

The simulations in `../circuit-checks/` take each of these at its worst.

## What happens to `ARM`

Round 4's gate needs `GATE_FINAL` and `ARM`, each through its own optocoupler, and `ARM` also releases Q1's clamp on
the 0-10 V output. Round 6 keeps both functions:

- U27 still makes the AND on the laser side. Pin 3 (IN+) takes `GATE_L`, U20's output through the divider (high = on).
  Pin 4 (IN−) takes `NARM` straight from U21 (low = armed).
- Q2 only turned `NARM` into `ARM_L` for pin 3. It is the one part removed.
- U21, R13, R32 and Q1 don't change, so the clamp works as in round 4.
- **U21's unspecified bands.** At worst U21's output conducts when it shouldn't, and `NARM` reads "armed". U27 then
  passes `GATE_L`, which is low unless requested. So U21 can't turn the gate on. It can lift the clamp, as in round 4.
- **One thing is lost.** In round 4, `+5V_L` missing with `+12V_L` up forces the gate off, because `ARM_L` is pulled up
  to `+5V_L`. In round 6 `NARM` reads "armed" in that state, so the gate follows `GATE_FINAL` alone, which still
  includes `ARM` on the logic side. `LASER_PG` is low then. Keeping it would need Q2 and an inverter after U20.
- No second channel and no hidden path: one request path (U20) and one arm path (U21), as in round 4.

## Stock and cost

| Part | JLCPCB number | Stock, 05:43 UTC | Price for one |
|---|---|---|---|
| UCC5304DWVR (U20, new) | C2878299 | 130 (LCSC shows the same 130) | $3.13 |
| 6N137S-TA1-L (U20 in round 4; U21 in both) | C92651 | 98,150 | $0.33 |
| BSS138P (Q2, removed) | C75547 | 281,439 | $0.03 |
| 10 kΩ, 4.7 kΩ, 2.2 kΩ 0603; 100 nF 0603 | C25804, C23162, C4190; C14663 | millions each | under $0.01 |

Per board, round 6 costs about **$2.78 more** in parts than round 4 at these prices: U20 +$2.80, Q2 −$0.03, and three
more small parts (R39, C81, C82) at about one cent together. That is about $14 on five boards. JLCPCB's fee per
extended part type doesn't change: BSS138P goes and UCC5304DWVR comes.

No other chip in JLCPCB's library was found for U20's new footprint with the same pinout, so if the 130 sell out,
round 6 can't be assembled as drawn and round 4 is the fallback.

## How the quotations were checked

Each data sheet was downloaded from its maker (TI, onsemi, Toshiba, Broadcom, Analog Devices, Infineon) or from
LCSC's part page and turned into text with `pdftotext`. Every quotation above was then searched for in that text,
ignoring line breaks and spacing. The PDFs are not in the repository. The first four columns of the options table and
UCC5304's and UCC27517's lines were read by the session that built round 6; the ISO, 6N136, Toshiba, ADuM and
Infineon lines by a helper, whose quotations were spot-checked.
