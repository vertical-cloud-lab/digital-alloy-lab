# Data sheet limits: logic, gate drive, isolation and MCU parts (round 5, cold extraction)

Numbers below are copied from the makers' data sheets, fetched 2026-12-25. Nothing here is a judgment
about the board. Conventions:

- **Page** is the PDF page index. It equals the printed page number in every sheet except the Lite-On sheet
  (section 3) and the Raspberry Pi documents (section 6), where the printed number is lower by the amount stated
  there. The Semtech 1N4148W sheet has no printed page numbers.
- "-" in a min/typ/max cell means the data sheet leaves that cell empty. "n/s" means not stated anywhere in the document.
- **(graph)** marks a value read from a typical curve, not a table limit. Where the PDF holds the curve as vector
  data, the reading was taken from the curve's path coordinates (linear axes: about 1 % reading error; log-log
  axes: 5 to 15 %).
- **(reading of figure)** marks my description of a drawing; the data sheet does not say it in words.
- Text in double quotes is verbatim from the data sheet.
- PDFs were downloaded to `/tmp/ds/<part>/` only and are not in the repo.

---

## 1. Nexperia 74LVC1G123 (order code 74LVC1G123DC,125; LCSC C77273)

- **Maker:** Nexperia
- **Part number in data sheet:** 74LVC1G123DC (VSSOP8, SOT765-1, marking code Y3). The ",125" suffix is a packing
  code and does not appear in the data sheet.
- **URL:** https://assets.nexperia.com/documents/data-sheet/74LVC1G123.pdf
- **Revision:** "Rev. 8 — 14 August 2023", product data sheet, 24 pages.

### 1.1 Pinout, DC package (VSSOP8, SOT765-1), Fig. 3 and Table 3, p.3-4

| Pin | Symbol | Description (verbatim, Table 3) |
|---|---|---|
| 1 | A (active LOW, drawn with overbar) | "negative-edge triggered input" |
| 2 | B | "positive-edge triggered input" |
| 3 | CLR (active LOW, drawn with overbar) | "direct reset LOW and positive-edge triggered input" |
| 4 | GND | "ground (0 V)" |
| 5 | Q | "active HIGH output" |
| 6 | CEXT | "external capacitor connection" |
| 7 | REXT/CEXT | "external resistor and capacitor connection" |
| 8 | VCC | "supply voltage" |

Timing components (Fig. 10, p.13): REXT from VCC to pin 7; CEXT between pin 6 (CEXT) and pin 7 (REXT/CEXT).
In the logic diagram (Fig. 2, p.3) the CEXT pin is drawn tied to the internal ground symbol.

### 1.2 Function table (Table 4, p.4), complete

| CLR | A | B | Q |
|---|---|---|---|
| L | X | X | L |
| X | H | X | L [1] |
| X | X | L | L [1] |
| H | L | ↑ | one HIGH pulse |
| H | ↓ | H | one HIGH pulse |
| ↑ | L | H | one HIGH pulse |

- Legend: "H = HIGH voltage level; L = LOW voltage level; X = don't care; ↑ = LOW-to-HIGH transition;
  ↓ = HIGH-to-LOW transition; [pulse symbol] = one HIGH level output pulse."
- Footnote [1], the only footnote: "If the monostable was triggered before this condition was established, the
  pulse continues as programmed."
- There is **no row** for B ↑ and CLR ↑ at the same time, or for any two inputs changing together.

### 1.3 What CLR does (text, waveforms and logic diagram)

- General description item 2, p.1: "Alternatively an output delay can be terminated at any time by a LOW-going
  edge on input CLR, which also inhibits the triggering."
- General description item 3, p.1: "An internal connection from CLR to the input gates makes it possible to
  trigger the circuit by a HIGH-going signal at input CLR."
- **Rising edge on CLR with A LOW and B HIGH: yes, it starts a pulse.** Function table row 6 (p.4); Table 9 lists
  a separate "CLR to Q (trigger)" delay (p.8); Fig. 6 (p.11), Fig. 8 and Fig. 9 (p.12) each show Q going HIGH for a
  new full tW at the CLR rising edge while A is LOW and B is HIGH.
- Fig. 8 (p.12, "A = LOW"): a CLR rising edge while B is LOW does not start a pulse; a CLR rising edge while B is
  HIGH does.
- **Logic diagram Fig. 2, p.3 (reading of figure):**
  - CLR pin → Schmitt-trigger inverting buffer → internal node "R" (HIGH while the CLR pin is LOW) → inverter →
    internal node "R̄" (same polarity as the CLR pin).
  - A pin → Schmitt-trigger buffer with inverted output. B pin → Schmitt-trigger buffer, not inverted.
  - A 3-input NAND takes (inverted A), B and R̄. Its output is labeled "CL̄"; one inverter later the node is "CL".
    So the internal trigger clock is CL = (NOT A) AND B AND CLR. Any of the three inputs that completes the AND
    produces the LOW-to-HIGH edge on CL.
  - CL and CL̄ gate a pass transistor from VCC and a transmission gate (a clocked stage whose data input is tied to
    VCC) and clock a cross-coupled gate pair (latch). R and R̄ go to the two cross-coupled latches (reset) and to
    the gating ahead of the output. Q is driven from a NAND through three inverters.
  - REXT/CEXT pin: one P-channel transistor to VCC and one N-channel transistor to GND, each driven from a NOR
    gate, plus two threshold detectors (drawn with the Schmitt symbol) sensing the pin.
- **B and CLR tied together and rising at the same instant (A LOW): not specified.** No function table row, no
  waveform and no timing parameter covers it; Table 9 has no CLR-to-B setup, recovery or removal time. Reading of
  Fig. 2 only: the trigger is the AND of the three inputs, so a simultaneous rise gives one rising edge on CL;
  the CLR path to the NAND is drawn with two stages (Schmitt inverter, then inverter) against one stage for B, and
  the reset node R is released one stage before R̄ reaches the NAND. Gate delays are not given.

### 1.4 Limits

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| VCC, absolute maximum | -0.5 V | - | +6.5 V | | 4 |
| VI, absolute maximum | -0.5 V | - | +6.5 V | note [1]: "The input and output voltage ratings may be exceeded if the input and output current ratings are observed." | 4-5 |
| VO, absolute maximum | -0.5 V | - | VCC + 0.5 V | Active mode | 4 |
| VO, absolute maximum | -0.5 V | - | +6.5 V | "Power-down mode; VCC = 0 V" | 4 |
| IIK input clamping current | -50 mA | - | - | VI < 0 V (no positive clamp rating listed) | 4 |
| IOK output clamping current | - | - | ±50 mA | VO < 0 V or VO > VCC | 4 |
| IO output current, absolute maximum | - | - | ±50 mA | VO = 0 V to VCC | 4 |
| ICC / IGND, absolute maximum | -100 mA (IGND) | - | 100 mA (ICC) | | 4 |
| VCC, operating | 1.65 V | - | 5.5 V | | 5 |
| VI, operating | 0 V | - | 5.5 V | | 5 |
| Δt/ΔV input transition rise and fall rate | - | - | 1 ms/V | VCC = 1.65 V to 5.5 V (stated even though all inputs are Schmitt) | 5 |
| VT+ (A, B and CLR) | 1.20 V | 1.58 V | 1.90 V | VCC = 3.0 to 3.6 V; -40 to +85 °C; typ at 25 °C, 3.3 V | 7 |
| VT+ (A, B and CLR) | 1.20 V | - | 1.90 V | VCC = 3.0 to 3.6 V; -40 to +125 °C | 7 |
| VT- (A, B and CLR) | 1.08 V | 1.40 V | 1.70 V | VCC = 3.0 to 3.6 V; -40 to +85 °C | 7 |
| VT- (A, B and CLR) | 1.08 V | - | 1.72 V | VCC = 3.0 to 3.6 V; -40 to +125 °C | 7 |
| VH hysteresis (VT+ - VT-) | 40 mV | 183 mV | 319 mV | VCC = 3.0 to 3.6 V; both temperature ranges | 7 |
| VT+ / VT- / VH at VCC 4.5 to 5.5 V | 1.74 / 1.61 V / 32 mV | 2.27 / 2.07 V / 199 mV | 2.75 / 2.53 V / 363 mV | -40 to +85 °C (for a 5 V rail) | 7 |
| VOH | 2.4 V | - | - | IO = -24 mA; VCC = 3.0 V | 5-6 |
| VOH | VCC - 0.1 V | - | - | IO = -100 µA; VCC = 1.65 to 5.5 V | 5-6 |
| VOL | - | - | 0.55 V | IO = 24 mA; VCC = 3.0 V | 5-6 |
| VOL | - | - | 0.1 V | IO = 100 µA | 5-6 |
| II input leakage (A, B, CLR) | - | - | ±2 µA (85 °C); ±10 µA (125 °C) | VI = 5.5 V or GND; VCC = 0 V to 5.5 V | 5-6 |
| IOFF power-off leakage | - | - | ±2 µA (85 °C); ±10 µA (125 °C) | VI or VO = 5.5 V; VCC = 0 V | 5-6 |
| Leakage / input current at REXT/CEXT or CEXT pin | n/s | n/s | n/s | not in this data sheet (TI gives one, see 1.7) | - |
| ICC quiescent | - | 0.1 µA | 10 µA (85 °C); 20 µA (125 °C) | VI = 5.5 V or GND; IO = 0 A | 6 |
| ICC active state | - | - | 240 µA | "Active state; REXT/CEXT = 0.5VCC"; VCC = 3 V (400 µA at 4.5 V, 650 µA at 5.5 V) | 6 |
| CI input capacitance | - | 2.0 pF | - | | 6 |
| tpd A, B to Q | 1.5 ns | - | 7.6 ns (85 °C); 8.3 ns (125 °C) | VCC = 3.0 to 3.6 V; CL = 15 pF, RL = 1 MΩ | 8, 16 |
| tpd A, B to Q | 2.0 ns | - | 9.5 ns (85 °C); 10.3 ns (125 °C) | VCC = 3.0 to 3.6 V; CL = 50 pF, RL = 500 Ω | 8, 16 |
| tpd CLR to Q (reset) | 2.0 ns | - | 7.3 ns (85 °C); 8.0 ns (125 °C) | VCC = 3.0 to 3.6 V; CL = 15 pF | 8 |
| tpd CLR to Q (reset) | 1.5 ns | - | 8.4 ns (85 °C); 9.2 ns (125 °C) | VCC = 3.0 to 3.6 V; CL = 50 pF | 8 |
| tpd "CLR to Q (trigger)" | 1.7 ns | - | 8.2 ns (85 °C); 8.9 ns (125 °C) | VCC = 3.0 to 3.6 V; CL = 15 pF | 8 |
| tpd "CLR to Q (trigger)" | 2.0 ns | - | 10.1 ns (85 °C); 11.0 ns (125 °C) | VCC = 3.0 to 3.6 V; CL = 50 pF | 8 |
| tW input pulse width, "input A LOW; B HIGH" | 3.0 ns | - | - | VCC = 3.0 to 3.6 V | 9 |
| tW input pulse width, "input CLR LOW" | 3.0 ns | - | - | VCC = 3.0 to 3.6 V | 9 |
| tW output Q HIGH | - | 1.2 µs | 1.8 µs | REXT = 10 kΩ; CEXT = 100 pF; VCC = 3.0 to 3.6 V | 9 |
| tW output Q HIGH | - | 100 µs | 110 µs | REXT = 10 kΩ; CEXT = 0.01 µF; VCC = 3.0 to 3.6 V | 9 |
| tW output Q HIGH | - | 1.0 ms | 1.05 ms | REXT = 10 kΩ; CEXT = 0.1 µF; VCC = 3.0 to 3.6 V. **No minimum is given for any tW row.** | 9 |
| trtrig retrigger time (A, B) | - | 32 ns | - | CEXT = 100 pF; REXT = 1 kΩ; VCC = 3.0 to 3.6 V (20 ns at 4.5 to 5.5 V) | 10 |
| trtrig retrigger time (A, B) | - | 10 ms | - | "CEXT = 100 μF; REXT = 1 kΩ"; VCC = 3.0 to 3.6 V (8 ms at 4.5 to 5.5 V), as printed | 10 |
| Rext external resistance | 5 kΩ | - | - | VCC = 2.0 V | 10 |
| Rext external resistance | 1 kΩ | - | - | VCC ≥ 3.0 V. No maximum stated; curves are drawn up to 200 kΩ | 10, 13 |
| Cext external capacitance | - | - | - | row exists ("VCC = 5.0 V; see Fig. 11, Fig. 12 and Fig. 13") but every cell is "-". Curves are drawn from 10 pF to 1 µF | 10, 13 |
| CPD | - | 27 pF | - | VCC = 3.3 V; REXT = 1 kΩ; CEXT = 0 pF | 10 |

Test conditions for the dynamic table at VCC = 3.0 to 3.6 V (Tables 10-11, p.11 and p.16): VI = 2.7 V,
tr = tf ≤ 2.5 ns, measurement point VM = 1.5 V on input and output.

### 1.5 Pulse-width equation and K

Table 9 note [3], p.10, verbatim: "For other REXT and CEXT combinations see Fig. 11, Fig. 12 and Fig. 13.
If CEXT > 10 nF, the next formula is valid. tW = K x REXT x CEXT, where: tW = typical output pulse width in ns;
REXT = external resistor in kΩ; CEXT = external capacitor in pF; K = constant = 1; see Fig. 14 for typical "K"
factor as function of VCC."

Typical K at VCC = 3.3 V, REXT = 10 kΩ, Tamb = 25 °C (graph):

| CEXT | K from Fig. 16 (K vs CEXT), p.15 | K from Fig. 14 (K vs VCC, at 3.3 V), p.14 | tW from Fig. 12 (REXT = 10 kΩ), p.13 |
|---|---|---|---|
| 100 pF | 1.21 | not plotted | 1.27 µs |
| 1 nF | 1.06 | 1.06 (1.067 at 3.0 V, 1.056 at 3.6 V) | 10.8 µs |
| 10 nF | 1.01 | 1.01 (1.011 at 3.0 V, 1.005 at 3.6 V) | 103 µs |
| 100 nF | 1.00 (0.996) | 1.00 (0.996; 0.998 at 3.0 V, 0.994 at 3.6 V) | 1.00 ms |
| 1 µF | 0.99 (0.994) | not plotted | 9.7 ms |

Fig. 16 for the other supplies, same conditions (graph): at 1 nF K = 1.14 (1.8 V), 1.09 (2.5 V), 1.04 (5.0 V);
at 100 nF K = 1.015, 1.003, 0.989; at 1 µF K = 1.006, 0.999, 0.988.

Fig. 12, "VCC = 3.3 V; Tamb = 25 °C", typical tW for the other resistor curves (graph, log-log, about ±10 %):

| REXT | CEXT = 1 nF | CEXT = 100 nF | CEXT = 1 µF |
|---|---|---|---|
| 1 kΩ | 1.27 µs | 107 µs | 1.1 ms |
| 5 kΩ | 5.5 µs | 485 µs | 4.9 ms |
| 10 kΩ | 10.8 µs | 1.00 ms | 9.7 ms |
| 100 kΩ | 108 µs | 10.1 ms | 99 ms |
| 200 kΩ | 216 µs | 20.2 ms | 197 ms |

There is no curve or limit for K or tW versus temperature, and no tolerance other than the three typ/max rows
in Table 9 (all at REXT = 10 kΩ).

Minimum retrigger time, Fig. 15, p.14, "Tamb = 25 °C" (graph, at VCC = 3.3 V; REXT is not stated on the figure):
CEXT = 0.01 µF: about 1.0 µs; 1000 pF: about 0.13 µs; 100 pF and 10 pF: about 0.03 µs.

### 1.6 Power-up, power-down, large CEXT

- Power-up: the only statement is the feature bullet "Power-on-reset on outputs" (p.1). No VCC ramp-rate
  condition, no POR threshold and no power-up waveform are given.
- Power-down: "This device is fully specified for partial power-down applications using IOFF. The IOFF circuitry
  disables the output, preventing the damaging backflow current through the device when it is powered down." (p.1)
- **Large CEXT and power-down: nothing.** The words "diode", "damping", "discharge" (other than ESD) and
  "protection diode" do not appear. There is no clamp-current or maximum-voltage rating specific to the
  REXT/CEXT or CEXT pins; only the general IIK / IOK / VI / VO rows above.

### 1.7 TI SN74LVC1G123 for comparison

- **Maker:** Texas Instruments. **Part:** SN74LVC1G123 (DCT SSOP-8, DCU VSSOP-8, YZP DSBGA-8).
- **URL:** https://www.ti.com/lit/ds/symlink/sn74lvc1g123.pdf
- **Revision:** SCES586E, "JULY 2004 – REVISED MARCH 2024", 32 pages.

| Point | Nexperia 74LVC1G123 (Rev. 8) | TI SN74LVC1G123 (SCES586E) | TI page |
|---|---|---|---|
| Pinout (8-pin leaded) | 1 A, 2 B, 3 CLR, 4 GND, 5 Q, 6 CEXT, 7 REXT/CEXT, 8 VCC | same | 3 |
| CLR pin description | "direct reset LOW and positive-edge triggered input" | "Clear, Active Low; also can operate as rising edge sensitive input if A is held low and B is held high." | 3 |
| A / B pin description | "negative-edge" / "positive-edge triggered input" | A: "Falling edge sensitive input; requires B and CLR to be held high." B: "Rising edge sensitive input; requires A to be held low and CLR to be held high." | 3 |
| Function table | six rows above | same six rows | 13 |
| Function table footnote | "If the monostable was triggered before this condition was established, the pulse continues as programmed." | "These outputs are based on the assumption that the indicated steady-state conditions at the A and B inputs have been set up long enough to complete any pulse started before the setup." | 13 |
| Which inputs are Schmitt | "Schmitt trigger on all inputs"; VT+/VT- table says "A, B and CLR input" | "Schmitt-Trigger Circuitry on A and B Inputs" (CLR is not named) | 1, 12 |
| Input thresholds at VCC 3 to 3.6 V | VT+ 1.20 to 1.90 V, VT- 1.08 to 1.70 V, VH 40 to 319 mV | No VT+/VT-/hysteresis numbers. Given as VIH min 2 V, VIL max 0.8 V | 4 |
| Input transition rate limit | Δt/ΔV max 1 ms/V | not listed | 4-5 |
| II at A, B, CLR | ±2 µA (85 °C), ±10 µA (125 °C) | ±1 µA, VI = 5.5 V or GND, both ranges | 5 |
| II at Rext/Cext | n/s | **±0.25 µA max**, "B = GND, A = CLR = VCC", VCC 1.65 to 5.5 V; note (2) "This test is performed with the terminal in the OFF-state condition." | 5-6 |
| Ioff | ±2 µA (85 °C), ±10 µA (125 °C) | ±10 µA (A, B, Q, CLR), VI or VO = 5.5 V, VCC = 0 | 5 |
| ICC quiescent | 10 µA (85 °C), 20 µA (125 °C) | 20 µA | 5 |
| ICC active, VCC = 3 V | 240 µA max | 280 µA max | 5 |
| VOH at VCC = 3 V | 2.4 V min at -24 mA | 2.4 V min at -16 mA; 2.3 V min at -24 mA | 5 |
| VOL at VCC = 3 V | 0.55 V max at 24 mA | 0.4 V max at 16 mA; 0.55 V max at 24 mA | 5 |
| Rext | min 5 kΩ (VCC = 2.0 V), 1 kΩ (VCC ≥ 3.0 V) | same, plus note: "Rext/Cext is an I/O and must not be connected directly to GND or VCC." | 5 |
| Timing capacitor polarity | not mentioned | "The external timing capacitor must be connected between Cext and Rext/Cext (positive)" | 1, 12 |
| tpd A or B to Q, 3.3 V ± 0.3 V, CL = 15 pF, -40 to 85 °C | 1.5 / 7.6 ns | 3 / 11.5 ns | 7 |
| tpd CLR to Q, same | 2.0 / 7.3 ns | 2 / 8 ns | 7 |
| tpd "CLR trigger" to Q, same | 1.7 / 8.2 ns | 3 / 10.5 ns | 7 |
| tpd at CL = 50 pF, -40 to 125 °C (A or B; CLR; CLR trigger) | max 10.3; 9.2; 11.0 ns | max 13.2; 9.2; 12 ns | 7 |
| Minimum input pulse (CLR; A or B trigger), 3.3 V | 3.0 ns | 3 ns | 6 |
| Output pulse, 0.01 µF and 10 kΩ, 3.3 V | typ 100 µs, max 110 µs | 100 and 110 µs (printed under MIN and MAX heads at 3.3 V; the 1.8 V column puts the same pair under TYP and MAX) | 7 |
| Output pulse, 0.1 µF and 10 kΩ, 3.3 V | typ 1.0 ms, max 1.05 ms | 1 and 1.1 ms (same column caveat) | 7 |
| Other output-pulse row | 100 pF, 10 kΩ: typ 1.2 µs, max 1.8 µs | 28 pF, 2 kΩ: 170 and 200 ns at 3.3 V | 7 |
| Retrigger time, 100 pF, 1 kΩ, 3.3 V | typ 32 ns | typ **5.5 ns** (table); TI's own Figure 5-7 reads about 50 to 60 ns at 3.3 V for 100 pF and 10 pF (graph) | 6, 9 |
| Retrigger time, second row | "CEXT = 100 μF; REXT = 1 kΩ": typ 10 ms | "Cext = 100 µF", Rext = 1 kΩ: typ **1.4 µs** at 3.3 V | 6 |
| Pulse-width equation | tW = K x REXT x CEXT for CEXT > 10 nF, "K = constant = 1" | No equation in the text. Only the curve "Output Pulse Duration Constant vs Supply Voltage" | 9 |
| Typical K at 3.3 V (graph) | 1.06 (1 nF), 1.01 (10 nF), 1.00 (100 nF) | about 1.11 (1000 pF), 0.98 (0.01 µF), 0.97 (0.1 µF); Rext not stated on the figure | 9 |
| Typical tw at 3.3 V, 10 kΩ (graph, coarse) | 10.8 µs (1 nF), 1.00 ms (100 nF), 9.7 ms (1 µF) | about 11 µs, 0.96 ms, 9.3 ms | 9 |
| Power-up | "Power-on-reset on outputs" | "Glitch-Free Power-Up Reset on Outputs"; "Glitch-free power-up reset is on all outputs." | 1, 12 |
| Large CEXT / power-down / diode note | none | none (no "diode" anywhere); only the Ioff paragraph | 12 |
| VCC | 1.65 to 5.5 V | 1.65 to 5.5 V operating; "Data retention only" 1.5 V min | 4 |
| Overvoltage wording | "Inputs accept voltages up to 5.5 V" | Features: "Inputs Accept Voltages to 5.5V"; but section 8.2.1 says "Inputs and outputs are overvoltage tolerant, allowing them to go as high as 4.6 V at any valid VCC." | 1, 14 |
| Bypass | not mentioned | "a 0.1-µF decoupling capacitor from VCC to ground should be placed as close as possible to the device" | 15 |

---

## 2. TI UCC27517 (UCC27517DBVR; LCSC C99395)

- **Maker:** Texas Instruments
- **Part number:** UCC27517 in DBV (SOT-23, 5 pins); the data sheet covers UCC27516 and UCC27517.
- **URL:** https://www.ti.com/lit/ds/symlink/ucc27517.pdf
- **Revision:** SLUSAY4D, "MARCH 2012 – REVISED DECEMBER 2014", 37 pages.

### 2.1 Pinout, DBV (p.4)

| Pin | Name | Description (verbatim) |
|---|---|---|
| 1 | VDD | "Bias supply input." |
| 2 | GND | "Ground. All signals reference to this pin." |
| 3 | IN+ | "Noninverting input. When the driver is used in inverting configuration, connect IN+ to VDD in order to enable output, OUT held LOW if IN+ is unbiased or floating" |
| 4 | IN- | "Inverting input. When the driver is used in noninverting configuration, connect IN- to GND in order to enable output, OUT held LOW if IN- is unbiased or floating" |
| 5 | OUT | "Sourcing/Sinking current output of driver." |

### 2.2 Truth table (Table 3 "Device Logic Table", p.16)

| IN+ | IN- | OUT |
|---|---|---|
| L | L | L |
| L | H | L |
| H | L | H |
| H | H | L |
| x | Any | L |
| Any | x | L |

"(1) x = Floating Condition". Also p.15: "the output pin is driven into a high state only when IN+ pin is biased
high and IN- input is biased low."

### 2.3 Limits

Electrical characteristics header (p.6): "VDD = 12 V, TA = TJ = –40°C to 140°C, 1-µF capacitor from VDD to GND."
Rows are at VDD = 12 V unless the row says otherwise.

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| VDD, absolute maximum | -0.3 V | - | 20 V | | 5 |
| OUT voltage, absolute maximum | -0.3 V | - | VDD + 0.3 V | DC | 5 |
| OUT voltage, absolute maximum | -2 V | - | VDD + 0.3 V | "Repetitive pulse less than 200 ns", note (4) "Values are verified by characterization on bench." | 5 |
| IN+, IN-, absolute maximum | -0.3 V | - | 20 V | note (5): "Maximum voltage on input pins is not restricted by the voltage on the VDD pin." | 5 |
| Output continuous current IOUT_DC | - | - | 0.3 A | source/sink | 5 |
| Output pulsed current (0.5 µs) | - | - | 4 A | source/sink | 5 |
| TJ, absolute maximum | -40 °C | - | 150 °C | | 5 |
| VDD, recommended | 4.5 V | 12 V | 18 V | | 5 |
| Input voltage IN+ and IN-, recommended | 0 V | - | 18 V | | 5 |
| Operating junction temperature | -40 °C | - | 140 °C | | 5 |
| VON supply start threshold (UVLO rising) | 3.91 V | 4.20 V | 4.5 V | TA = 25 °C | 6 |
| VON supply start threshold (UVLO rising) | 3.70 V | 4.20 V | 4.65 V | TA = -40 °C to 140 °C | 6 |
| VOFF "Minimum operating voltage after supply start" (UVLO falling) | 3.45 V | 3.9 V | 4.35 V | | 6 |
| VDD_H supply voltage hysteresis | 0.2 V | 0.3 V | 0.5 V | | 6 |
| VIN_H input signal high threshold | **- (no minimum)** | 2.2 V | 2.4 V | "Output high for IN+ pin, Output low for IN- pin" | 6 |
| VIN_L input signal low threshold | 1.0 V | 1.2 V | **- (no maximum)** | "Output low for IN+ pin, Output high for IN- pin" | 6 |
| VIN_HYS input signal hysteresis | - | 1.0 V | - | typical only | 6 |
| Input threshold vs temperature (graph) | - | turn-on about 2.15 to 2.2 V; turn-off about 1.3 to 1.35 V | - | Fig. 9, VDD = 12 V, CLoad = 1.8 nF, -40 to 130 °C | 9 |
| UVLO vs temperature (graph) | - | rising about 4.2 V; falling about 3.9 V | - | Fig. 8, nearly flat from -50 to 140 °C | 9 |
| IN+ internal pull-down | - | 230 kΩ to GND | - | Fig. 20 block diagram; no tolerance given | 13 |
| IN- internal pull-up | - | 200 kΩ to VDD | - | Fig. 20 block diagram; no tolerance given | 13 |
| IDD(off) startup current | 40 µA | 100 µA | 160 µA | VDD = 3.4 V; IN+ = VDD, IN- = GND | 6 |
| IDD(off) startup current | 25 µA | 75 µA | 145 µA | VDD = 3.4 V; IN+ = IN- = GND or IN+ = IN- = VDD | 6 |
| IDD(off) startup current | 20 µA | 60 µA | 115 µA | VDD = 3.4 V; IN+ = GND, IN- = VDD | 6 |
| Operating supply current, outputs static (graph) | - | about 0.2 to 0.35 mA | - | Fig. 7, VDD = 12 V | 9 |
| ISRC/SNK source/sink peak current | - | ±4 A | - | CLOAD = 0.22 µF, FSW = 1 kHz; "Ensured by Design" | 6 |
| VDD - VOH | - | 50 mV | 90 mV | VDD = 12 V, IOUT = -10 mA | 6 |
| VDD - VOH | - | 60 mV | 130 mV | VDD = 4.5 V, IOUT = -10 mA | 6 |
| VOL | - | 5 mV | 10 mV | VDD = 12 V, IOUT = 10 mA | 6 |
| VOL | - | 6 mV | 12 mV | VDD = 4.5 V, IOUT = 10 mA | 6 |
| ROH output pullup resistance | - | 5.0 Ω | 7.5 Ω | VDD = 12 V, IOUT = -10 mA; note (2): P-channel only | 6 |
| ROH | - | 5.0 Ω | 11.0 Ω | VDD = 4.5 V, IOUT = -10 mA | 6 |
| ROL output pulldown resistance | - | 0.5 Ω | 1.0 Ω | VDD = 12 V, IOUT = 10 mA | 6 |
| ROL | - | 0.6 Ω | 1.2 Ω | VDD = 4.5 V, IOUT = 10 mA | 6 |
| tR rise time | - | 8 ns | 12 ns | VDD = 12 V, CLOAD = 1.8 nF | 7 |
| tR rise time | - | 16 ns | 22 ns | VDD = 4.5 V, CLOAD = 1.8 nF | 7 |
| tF fall time | - | 7 ns | 11 ns | VDD = 12 V and VDD = 4.5 V, CLOAD = 1.8 nF | 7 |
| tD1 IN+ to output propagation delay | 4 ns | 13 ns | 23 ns | VDD = 12 V, "5-V input pulse", CLOAD = 1.8 nF | 7 |
| tD1 IN+ to output propagation delay | 4 ns | 15 ns | 26 ns | VDD = 4.5 V, "5-V input pulse", CLOAD = 1.8 nF | 7 |
| tD2 IN- to output propagation delay | 4 ns | 13 ns | 23 ns | VDD = 12 V, CLOAD = 1.8 nF | 7 |
| tD2 IN- to output propagation delay | 4 ns | 19 ns | 30 ns | VDD = 4.5 V, CLOAD = 1.8 nF | 7 |
| Output reverse current withstand | - | - | 500 mA | "designed to withstand 500-mA reverse current without either damage to the device or logic malfunction" (text, not a table limit) | 16 |
| RθJA, SOT-23 | - | 217.6 °C/W | - | | 5 |

### 2.4 OUT versus VDD, and inputs during the VDD ramp (verbatim)

- p.1: "Outputs Held Low During VDD UVLO (Ensures Glitch-Free Operation at Power Up and Power Down)".
- p.13, 9.3.1: "Whenever the driver is in UVLO condition (for example when VDD voltage is less than VON during
  power up and when VDD voltage is less than VOFF during power down), this circuit holds all outputs LOW,
  regardless of the status of the inputs."
- p.13: "at power up, the UCC2751x driver output remains LOW until the VDD voltage reaches the UVLO threshold.
  The magnitude of the OUT signal rises with VDD until steady-state VDD is reached."
- p.13: "Note that in these devices the output turns to high-state only if IN+ pin is high and IN- pin is low
  after the UVLO threshold is reached."
- Fig. 21 and Fig. 22 (p.14) show the input already toggling while VDD ramps and OUT flat LOW until the "VDD
  Threshold" line, then following the input.
- p.21: "During system shutdown, the device operation continues until the VDD pin voltage has dropped below the
  V(OFF) threshold ... Likewise, at system startup the device does not begin operation until the VDD pin voltage
  has exceeded above the V(ON) threshold."
- **VDD = 0 V (unpowered): n/s.** The data sheet gives no output impedance, clamp or pull-down specification with
  VDD absent; the lowest VDD at which anything is specified is 3.4 V (startup current). "Holds all outputs LOW"
  is stated for the UVLO condition without a minimum VDD.
- Inputs above VDD: p.1 "Input Pin Absolute Maximum Voltage Levels Not Restricted by VDD Pin Bias Supply
  Voltage"; abs-max note (5) above. No input current or leakage figure is given other than the two resistors.
- Pull resistor current, p.14: "when the inverting input pin is pulled low additional current is drawn from VDD
  supply through the pullup resistors".
- Slow inputs, p.15: "The input stage of the driver should preferably be driven by a signal with a short rise or
  fall time. Caution must be exercised whenever the driver is used with slowly-varying input signals"; "In the
  worst case, when a slow input signal is used and PCB layout is not optimal, adding a small capacitor (1 nF)
  between input pin and ground very close to the driver device is necessary."
- Enable wording, p.15 (as printed): "When IN+ is pulled down to GND or IN- is pulled down to VDD, the output is
  disabled."
- Bypass, p.14: "A 0.1-μF ceramic capacitor should be located as close as possible to the VDD to GND pins of the
  gate driver. In addition, a larger capacitor (such as 1 μF) with relatively low ESR should be connected in
  parallel".
- Ripple near 4.5 V, p.21: "While operating at or near the 4.5 V range, ensure that the voltage ripple on the
  auxiliary power supply output is smaller than the hysteresis specification of the device, to avoid triggering
  a device shutdown."

---

## 3. Lite-On 6N137S-TA1-L (LCSC C92651)

- **Maker:** Lite-On Technology Corp. / Optoelectronics. JLCPCB's public page for C92651 lists "6N137S-TA1-L | Lite-On".
- **Part number:** 6N137S-TA1-L = 6N137-L series, "S = Surface mounting package", TA1 taping (naming rule, p.20:
  "Example : 6N137S-TA1-L"). The "-L" series is the 3.3 V / 5 V dual-supply version.
- **Data sheet:** "Photocoupler Product Data Sheet 6N137-L series", Spec No. DS70-2008-0035, 20 pages. Three
  revisions were read:
  - **Rev. C, effective 04/19/2016** (maker's own site):
    https://optoelectronics.liteon.com/upload/download/DS70-2008-0035/6N137-L%20series.pdf
  - **Rev. D, effective 10/17/2017** (the copy JLCPCB links from https://jlcpcb.com/partdetail/C92651)
  - **Rev. E, effective 01/04/2019** (distributor-hosted copy): https://store.comet.bg/download-file.php?id=18991
- The table below is Rev. E. Rev. D is identical except that it still lists a 15 kV/µs typical CMTI. Rev. C
  differs in the supply-current rows (see the notes under the table). Page = PDF page (printed page number + 1).

### 3.1 Pinout and truth table (p.2)

Pins (functional diagram): 1 NC, 2 ANODE, 3 CATHODE, 4 NC, 5 GND, 6 VO, 7 VE, 8 VCC.
"The output of the optical detector features an open collector Schottky clamped transistor."

| LED | ENABLE | OUT |
|---|---|---|
| ON | H | L |
| OFF | H | H |
| ON | L | H |
| OFF | L | H |
| ON | NC | L |
| OFF | NC | H |

### 3.2 Limits

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| IF average forward input current, absolute maximum | - | - | 20 mA | Ta = 25 °C. Note 2 (p.11): "The peak drive current of LED may go up to 50mA and maximum pulse width 50ns, as long as average current doesn't exceed 20mA." | 5, 11 |
| VR reverse input voltage, absolute maximum | - | - | 5 V | | 5 |
| PI input power dissipation | - | - | 40 mW | | 5 |
| VE enable input voltage, absolute maximum | - | - | Vcc + 0.5 V | | 5 |
| IE enable input current, absolute maximum | - | - | 5 mA | | 5 |
| IO output collector current, absolute maximum | - | - | 50 mA | | 5 |
| VO output collector voltage, absolute maximum | - | - | 7 V | | 5 |
| Po output collector power dissipation | - | - | 85 mW | | 5 |
| VCC supply voltage, absolute maximum | - | - | 7 V | | 5 |
| Topr / Tstg | -40 / -55 °C | - | +85 / +125 °C | | 5 |
| VCC, recommended | 2.7 V | - | 3.6 V | first range | 6 |
| VCC, recommended | 4.5 V | - | 5.5 V | second range. **Nothing is specified between 3.6 V and 4.5 V or below 2.7 V.** | 6 |
| IFL low level input current | 0 | - | 250 µA | recommended | 6 |
| IFH high level input current | 5 mA | - | 15 mA | recommended | 6 |
| VEL low level enable voltage | 0 V | - | 0.8 V | recommended | 6 |
| VEH high level enable voltage | 2 V | - | VCC | recommended | 6 |
| RL output pull-up resistor | 330 Ω | - | 4 kΩ | recommended | 6 |
| Fan out | - | - | 5 TTL loads | "at RL=1kΩ per channel" | 6 |
| TA operating | -40 °C | - | 85 °C | recommended | 6 |
| VF input forward voltage | - | 1.38 V | 1.70 V | IF = 10 mA | 7-8 |
| ΔVF/ΔT | - | -1.5 mV/°C | - | IF = 10 mA | 7-8 |
| VF typical curve (graph) | - | 1.31 V at 2 mA; 1.35 V at 5 mA; 1.38 V at 10 mA; 1.43 V at 20 mA | - | Fig. 8, TA = 25 °C | 15 |
| BVR input reverse voltage | 5.0 V | - | - | IR = 10 µA | 7-8 |
| ITH input threshold current (3.3 V) | - | 1.5 mA | 5 mA | "VE = 2V, VCC = 3.3V, VO = 0.6V, IOL (sinking) = 13mA" | 7 |
| ITH input threshold current (5 V) | - | 1.35 mA | 5 mA | "VCC = 5.5V, VO = 0.6V, IOL > 13mA" | 8 |
| ITH vs temperature (graph) | - | 3.3 V: about 1.3 mA at 25 °C, 2.0 to 2.4 mA at 85 °C. 5 V: 0.9 to 1.3 mA at 25 °C, 1.35 to 1.8 mA at 85 °C | - | Fig. 5, RL = 4 kΩ to 350 Ω (the threshold rises with lower RL and with temperature) | 14 |
| CIN input capacitance | - | 34 pF | - | f = 1 MHz, VF = 0 V | 7-8 |
| ICCH high level supply current (3.3 V) | - | 3.8 mA | 7 mA | VE = 0.5 V, VCC = 3.3 V, IF = 0 mA | 7 |
| ICCL low level supply current (3.3 V) | - | 5.8 mA | 10 mA | VE = 0.5 V, VCC = 3.3 V, IF = 10 mA | 7 |
| ICCH high level supply current (5 V) | - | 6.1 mA | 10 mA | VE = 0.5 V, VCC = 5.5 V, IF = 0 mA | 8 |
| ICCL low level supply current (5 V) | - | 8.3 mA | 13 mA | VE = 0.5 V, VCC = 5.5 V, IF = 10 mA | 8 |
| IEH high level enable current | - | -0.19 mA (3.3 V); -0.6 mA (5.5 V) | -1.6 mA | VE = 2 V | 7-8 |
| IEL low level enable current | - | -0.41 mA (3.3 V); -0.9 mA (5.5 V) | -1.6 mA | VE = 0.5 V | 7-8 |
| VEH / VEL (characteristics table) | 2 V (VEH) | - | 0.8 V (VEL) | | 7-8 |
| IOH high level output current (3.3 V) | - | 5 µA | 100 µA | VE = 2 V, VCC = 3.3 V, VO = 3.3 V, IF = 250 µA | 7 |
| IOH high level output current (5 V) | - | 0.9 µA | 100 µA | VE = 2 V, VCC = 5.5 V, VO = 5.5 V, IF = 250 µA | 8 |
| VOL low level output voltage (3.3 V) | - | 0.3 V | 0.60 V | VE = 2 V, VCC = 3.3 V, IF = 5 mA, IOL (sinking) = 13 mA | 7 |
| VOL low level output voltage (5 V) | - | 0.4 V | 0.60 V | VCC = 5.5 V, IF = 5 mA, IOL (sinking) = 13 mA | 8 |
| tPLH (3.3 V) | 25 ns | 48 ns | 90 ns | RL = 350 Ω, CL = 15 pF, IF = 7.5 mA, -40 to 85 °C, 2.7 to 3.6 V | 9 |
| tPHL (3.3 V) | 25 ns | 35 ns | 75 ns | same | 9 |
| tPLH (5 V) | 25 ns | 40 ns | 75 ns at 25 °C; 100 ns over temperature | RL = 350 Ω, CL = 15 pF, IF = 7.5 mA, 4.5 to 5.5 V | 9 |
| tPHL (5 V) | 25 ns | 32 ns | 75 ns at 25 °C; 100 ns over temperature | same | 9 |
| Pulse width distortion abs(tPLH - tPHL) | - | 13 ns (3.3 V); 8 ns (5 V) | - | RL = 350 Ω, CL = 15 pF | 9 |
| tPSK propagation delay skew | - | - | 40 ns | | 9 |
| tr / tf output (10 to 90 %) | - | 21 / 6.6 ns (3.3 V); 22 / 6.9 ns (5 V) | - | RL = 350 Ω, CL = 15 pF | 9 |
| tELH enable to output high | - | 27 ns (3.3 V); 28 ns (5 V) | - | RL = 350 Ω, CL = 15 pF, VEL = 0 V, VEH = 3 V | 9 |
| tEHL enable to output low | - | 9 ns (3.3 V); 12 ns (5 V) | - | same | 9 |
| CMH logic high common mode transient immunity | 10 kV/µs | - (Rev. E); 15 kV/µs (Rev. C, D) | - | VCC = 3.3 V and VCC = 5 V rows: VCM = 1000 V, RL = 350 Ω, IF = 0 mA, TA = 25 °C | 10 |
| CML logic low common mode transient immunity | 10 kV/µs | - (Rev. E); 15 kV/µs (Rev. C, D) | - | VCC = 3.3 V and VCC = 5 V rows: VCM = 1000 V, RL = 350 Ω, IF = 10.0 mA, TA = 25 °C | 10 |
| VISO | 5000 Vrms | - | - | RH ≤ 50 %, t = 1 min, TA = 25 °C | 11 |
| CI-O | - | 1.0 pF | - | f = 1 MHz, TA = 25 °C | 11 |

Notes, verbatim or as printed:

- Electro-optical tables are headed "at Ta = 25°C" but carry the footer "Specified over recommended temperature
  (TA = -40oC to +85oC, 2.7V ≤ VCC ≤ 3.6V), IF = 7.5mA unless otherwise specified. All typicals at TA = 25oC,
  VCC = 3.3V." (p.7; the p.8 table says the same for 4.5 to 5.5 V and typicals at 5.0 V).
- **Rev. C (the file on Lite-On's own site) prints ICCH as "3.8 / 10 uA" at 3.3 V and "6.1 / 10 uA" at 5.5 V**,
  and ICCL at 3.3 V as 5.8 / 13 mA. Rev. D and E print ICCH in mA with max 7 mA (3.3 V) and 10 mA (5.5 V), and
  ICCL max 10 mA (3.3 V).
- Propagation delay measurement points (notes 3 and 4, p.11): from "the 3.75 mA point" of the input current
  edge to "the 1.5 V point" of the output edge. Pulse generator tr = tf = 5 ns (Fig. 1, p.12).
- CMH definition (note 7): "the output will remain in a high logic state (i.e., VO > 2.0 V)". CML (note 8):
  "the output will remain in a low logic state (i.e., VO < 0.8 V)". The table tests CML at IF = 10.0 mA, while
  Fig. 3 (p.13) is labeled "SW B: IF = 7.5mA".
- Bypass capacitor: "A 0.1μF bypass Capacitor must be connected between Pin8 and Pin5" (p.2); note 1 (p.11):
  "A 0.1µF or bigger bypass capacitor for VCC is needed as shown in Fig.1".
- Enable pin: "The enable function allows the optical detector to be strobed." (p.2). The truth table gives the
  same output for ENABLE = NC as for ENABLE = H. Recommended VEH is 2 V to VCC and the absolute maximum is
  VCC + 0.5 V, so VE = VCC is inside both. No sentence says "tie to VCC" in words; Fig. 1 (p.12, the tPHL/tPLH
  test circuit) draws pin 7 connected to the supply node (reading of figure). The enable currents IEH and IEL
  are both printed with a negative sign (max -1.6 mA at VE = 2 V and at VE = 0.5 V); the sign convention is not
  defined in the document.
- **Output state versus VCC: n/s.** No power-up, power-down, undervoltage or "output undefined below x V"
  statement anywhere; the only supply information is the two recommended ranges.
- Typical output sink capability (graph, Fig. 7, p.15): IOL about 50 mA at 25 °C and about 42 mA at 85 °C for
  VCC = 3.3 V, VE = 2.0 V, VOL = 0.6 V, IF = 5 mA.

---

## 4. Nexperia BSS138P (BSS138P,215; LCSC C75547)

- **Maker:** Nexperia (JLCPCB lists "BSS138P,215 | Nexperia").
- **Part number in data sheet:** BSS138P, SOT23 (TO-236AB), marking "AN*". Pins: 1 gate, 2 source, 3 drain (p.2).
- **URL:** https://assets.nexperia.com/documents/data-sheet/BSS138P.pdf
- **Revision:** "Rev. 1 — 2 November 2010", product data sheet, 16 pages (footer © Nexperia B.V. 2017).

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| VDS, limiting value | - | - | 60 V | Tamb = 25 °C | 2 |
| VGS, limiting value | - | - | ±20 V | Tamb = 25 °C | 2 |
| ID, limiting value | - | - | 360 mA (25 °C); 230 mA (100 °C) | VGS = 10 V; drain pad 1 cm² | 2 |
| IDM peak drain current | - | - | 1.2 A | Tamb = 25 °C; single pulse; tp ≤ 10 µs | 2 |
| Ptot | - | - | 350 mW (standard footprint); 420 mW (1 cm² pad) | Tamb = 25 °C | 3 |
| Tj | - | - | 150 °C | | 3 |
| V(BR)DSS | 60 V | - | - | ID = 10 µA; VGS = 0 V | 6 |
| VGS(th) | 0.9 V | 1.2 V | 1.5 V | ID = 250 µA; VDS = VGS; Tj = 25 °C | 6 |
| IDSS | - | - | 1 µA | VDS = 60 V; VGS = 0 V; Tj = 25 °C | 6 |
| IDSS | - | - | 10 µA | VDS = 60 V; VGS = 0 V; Tj = 150 °C | 6 |
| IGSS | - | - | 100 nA | VGS = ±20 V; VDS = 0 V | 6 |
| RDSon | - | 1 Ω | 2 Ω | VGS = 5 V; ID = 50 mA; pulse test tp ≤ 300 µs, δ ≤ 0.01 | 6 |
| RDSon | - | 0.9 Ω | 1.6 Ω | VGS = 10 V; ID = 300 mA | 6 |
| gfs | - | 700 mS | - | VDS = 10 V; ID = 200 mA | 6 |
| QG(tot) / QGS / QGD | - | 0.72 / 0.14 / 0.24 nC | 0.8 nC (QG(tot)) | ID = 300 mA; VDS = 30 V; VGS = 4.5 V | 6 |
| Ciss | - | 38 pF | 50 pF | VGS = 0 V; VDS = 10 V; f = 1 MHz | 6 |
| Coss | - | 7 pF | - | same | 6 |
| Crss | - | 4 pF | - | same | 6 |
| td(on) / tr / td(off) / tf | - | 2 / 3 / 9 / 4 ns | 6 ns (td(on)); 20 ns (td(off)) | VDS = 50 V; RL = 250 Ω; VGS = 10 V; RG = 6 Ω | 6 |
| VSD source-drain voltage | 0.47 V | 0.75 V | 1.1 V | IS = 115 mA; VGS = 0 V | 6 |
| Rth(j-a) | - | 310 K/W | 370 K/W | standard footprint | 4 |

Threshold versus temperature, Fig. 12 (p.8), "ID = 0.25 mA; VDS = VGS", curves labeled maximum / typical /
minimum (graph, read from a 300 dpi render, about ±0.01 V):

| Tamb | Minimum curve | Typical curve | Maximum curve |
|---|---|---|---|
| -55 °C | 1.11 V | 1.39 V | 1.71 V |
| -40 °C | 1.08 V | 1.36 V | 1.68 V |
| 0 °C | 0.97 V | 1.25 V | 1.57 V |
| 25 °C | 0.90 V | 1.18 V | 1.50 V |
| 50 °C | 0.82 V | 1.10 V | 1.42 V |
| 85 °C | 0.71 V | 0.99 V | 1.31 V |
| 100 °C | 0.66 V | 0.94 V | 1.26 V |
| 125 °C | 0.56 V | 0.84 V | 1.16 V |
| 150 °C | 0.47 V | 0.75 V | 1.07 V |

That is about -2.7 mV/°C from -40 to 25 °C and about -3.5 mV/°C from 25 to 150 °C on all three curves. No
coefficient is printed.

Sub-threshold drain current, Fig. 7 (p.7), "Tamb = 25 °C; VDS = 5 V", curves labeled minimum / typical /
maximum (graph): VGS needed for a given ID.

| ID | Minimum curve | Typical curve | Maximum curve |
|---|---|---|---|
| 1 µA | 0.53 V | 0.83 V | 1.13 V |
| 10 µA | 0.66 V | 0.96 V | 1.26 V |
| 100 µA | 0.80 V | 1.10 V | 1.40 V |
| 250 µA | 0.86 V | 1.16 V | 1.46 V |
| 1 mA | 0.93 V | 1.23 V | 1.53 V |

The curves are straight on the log axis at about 135 to 140 mV per decade and stop at 1 µA (the bottom of the
plot); nothing below 1 µA is shown. RDSon versus VGS (Fig. 9, p.7, ID = 300 mA, typical, graph): about 1.3 Ω
at 3 V and 25 °C, turning up sharply between 2 and 2.5 V.

---

## 5. 2N7002 as LCSC C8545

- **Maker JLCPCB lists:** the public page https://jlcpcb.com/partdetail/C8545 is titled "2N7002 | Jiangsu Changjing
  Electronics Technology Co., Ltd." (JSCJ / CJ), SOT-23.
- **Data sheets read (same maker, three revisions, all distributor-hosted copies of the maker's PDF):**
  - "J,Sep,2016" (footer; header still "JIANGSU CHANGJIANG ELECTRONICS TECHNOLOGY CO., LTD", www.cj-elec.com), 5
    pages: the file JLCPCB links from the C8545 page.
  - "Rev. - 1.0" (www.jscj-elec.com), 6 pages:
    https://uploadcdn.oneyac.com/attachments/files/brand_pdf/jscj/65/CB/JSCJ-2N7002.pdf
  - "Rev. - 2.0" (www.jscj-elec.com), 5 pages:
    https://oss-ali.hnstshop.com/grw18/202409/015f245ff2be48489ec62a85c2b3b7d9.pdf
- The maker's own site was not reached; treat the revision list as incomplete.

### 5.1 JSCJ (CJ) 2N7002, "Ta = 25 °C unless otherwise specified" (p.1-2 of each revision)

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| VDS, maximum rating | - | - | 60 V | | 1 |
| VGS, maximum rating | - | - | ±20 V | | 1 |
| ID continuous | - | - | 0.115 A | | 1 |
| PD / RθJA / TJ | - | - | 0.225 W / 556 °C/W / 150 °C | | 1 |
| V(BR)DSS | 60 V | - | - | VGS = 0 V, ID = 250 µA | 2 |
| Vth(GS) gate-threshold voltage | 1 V | 1.6 V | 2.5 V | VDS = VGS, ID = 250 µA (same in all three revisions) | 2 |
| IGSS | - | - | ±80 nA | VDS = 0 V, VGS = ±20 V | 2 |
| IDSS | - | - | 80 nA | VDS = 60 V, VGS = 0 V; 25 °C only. **No high-temperature IDSS row in any revision.** | 2 |
| ID(ON) | 500 mA | - | - | VGS = 10 V, VDS = 7 V | 2 |
| RDS(on) at VGS = 5 V | - | 1.1 Ω | 7 Ω (2016 "J"); **3 Ω (Rev. 1.0 and 2.0)** | VGS = 5 V, ID = 50 mA | 2 |
| RDS(on) at VGS = 10 V | - | 0.9 Ω | 5 Ω (2016 "J"); **2.5 Ω (Rev. 1.0 and 2.0)** | VGS = 10 V, ID = 500 mA | 2 |
| VDS(on) | - | - | 3.75 V | VGS = 10 V, ID = 500 mA | 2 |
| VDS(on) | - | - | 0.375 V | VGS = 5 V, ID = 50 mA | 2 |
| gfs | 80 mS | - | - | VDS = 10 V, ID = 200 mA | 2 |
| VSD | 0.55 V | - | 1.2 V | IS = 115 mA, VGS = 0 V | 2 |
| Ciss | - | - | 50 pF | VDS = 25 V, VGS = 0 V, f = 1 MHz; footnote "*These parameters have no way to verify." | 2 |
| Coss | - | - | 25 pF | same, same footnote | 2 |
| Crss | - | - | 5 pF | same, same footnote | 2 |
| td(on) / td(off) | - | - | 20 / 40 ns | VDD = 25 V, RL = 50 Ω, ID = 500 mA, VGEN = 10 V, RG = 25 Ω; same footnote | 2 |

- No threshold-versus-temperature curve, no temperature coefficient and no leakage-versus-temperature data. The
  typical curves (p.3) are all "Ta=25℃ Pulsed".
- Typical curves, p.3 (graph, coarse): transfer characteristic leaves zero at about VGS = 2 V, about 0.05 A at
  2.3 V, 0.2 A at 2.8 V, 0.8 A at 4 V. "RDS(ON) — VGS": at ID = 50 mA about 1.1 Ω at 5 V and above, rising
  steeply below about 3.5 V (off the 6 Ω scale near 3 V); at ID = 500 mA rising steeply below about 4.5 V.
- The VDS(on) rows of the 2016 file carry hidden text "0.5" and "0.05" in the Min column (present in the PDF text
  layer, not visible on the rendered page).

### 5.2 Cross-reference: other makers' 2N7002 sheets (not the part JLCPCB lists)

| Parameter | Nexperia 2N7002, "Rev. 7 — 8 September 2011" (p.2, 5) | onsemi 2N7002L, "June, 2024 − Rev. 11" (p.1-2) |
|---|---|---|
| URL | https://assets.nexperia.com/documents/data-sheet/2N7002.pdf | https://www.onsemi.com/pdf/datasheet/2n7002l-d.pdf |
| VGS(th), 25 °C | 1 / 2 / 2.5 V (min/typ/max), ID = 0.25 mA, VDS = VGS | 1.0 / - / 2.5 V, VDS = VGS, ID = 250 µA |
| VGS(th), temperature | min 0.6 V at Tj = 150 °C; max 2.75 V at Tj = -55 °C | not given |
| IDSS, 25 °C | typ 0.01 µA, max 1 µA at VDS = 48 V | max 1.0 µA at VDS = 60 V |
| IDSS, hot | max 10 µA at Tj = 150 °C, VDS = 48 V | **max 500 µA at TJ = 125 °C**, VDS = 60 V |
| IGSS | typ 10 nA, max 100 nA at VGS = ±15 V | max ±100 nA at VGS = ±20 V |
| RDS(on) near 5 V | typ 3.8, max 5.3 Ω at VGS = 4.5 V, ID = 75 mA, 25 °C | max 7.5 Ω at VGS = 5.0 V, ID = 50 mA, 25 °C; max 13.5 Ω at 125 °C |
| RDS(on) at 10 V | typ 2.8, max 5 Ω at 500 mA, 25 °C; max 9.25 Ω at 150 °C | max 7.5 Ω at 500 mA, 25 °C; 13.5 Ω at 125 °C |
| Ciss | typ 31, max 50 pF at VDS = 10 V, f = 1 MHz | max 50 pF at VDS = 25 V |
| Coss | typ 6.8, max 30 pF | max 25 pF |
| Crss | typ 3.5, max 10 pF | max 5.0 pF |
| VGS maximum | ±30 V (VGSM ±40 V pulsed, tp ≤ 50 µs) | ±20 V continuous (±40 V non-repetitive, tp ≤ 50 µs) |

---

## 6. Raspberry Pi Pico 2 and RP2350

- **Maker:** Raspberry Pi Ltd
- **Documents read** (page = PDF page index; the printed footer number is 1 lower in both the Pico 2 and the
  RP2350 data sheet, for example RP PDF page 1336 is printed "1335"; PCN 32 prints "2" and "3" on its PDF pages
  4 and 5):
  - **P2** = "Raspberry Pi Pico 2 Datasheet", "Release 5", "Build date 03/07/2026" (3 July 2026), build version
    d4e0f1799616, 24 pages. https://datasheets.raspberrypi.com/pico/pico-2-datasheet.pdf (redirects to
    https://pip-assets.raspberrypi.com/categories/1005-raspberry-pi-pico-2/documents/RP-008299-DS-3-pico-2-datasheet.pdf)
  - **RP** = "RP2350 Datasheet", "Release 9", "Build date 19/11/2026" (19 November 2026), build version
    f6dffdf503a8, 1371 pages. https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf (redirects to
    https://pip-assets.raspberrypi.com/categories/1214-rp2350/documents/RP-008373-DS-4-rp2350-datasheet.pdf)
  - **PCN** = "PCN 32 – Products moving to RP2350 A4 silicon stepping" (Pico 2), "Release 1", 21 Jul 2025, 6 pages.
    https://pip-assets.raspberrypi.com/categories/1262-pcn/documents/RP-008978-PC-1-Pico%202%20Products%20Moving%20to%20RP2350%20A4%20Silicon%20Stepping.pdf
  - **RT** = Richtek "RT6150A/B Current Mode Buck-Boost Converter", "DS6150A/B-06 July 2018", 13 pages (the Pico 2
    regulator; read because neither Raspberry Pi document gives its ramp time or enable threshold).
    https://www.richtek.com/assets/product_file/RT6150A=RT6150B/DS6150AB-06.pdf
  - **News** = raspberrypi.com post "RP2350 A4, RP2354, and a new Hacking Challenge", 29 July 2025.
    https://www.raspberrypi.com/news/rp2350-a4-rp2354-and-a-new-hacking-challenge/ A direct download returned
    HTTP 403; it was read through a text-fetch tool that returns short excerpts only, so the quotes from it below
    are short and were not checked against a rendered page.

### 6.1 Pico 2 board: supply, regulator, 3V3 pin, RUN, ADC pins

| Parameter | Min | Typ | Max | Conditions / source text | Doc, page |
|---|---|---|---|---|---|
| VSYS | 1.8 V | - | 5.5 V | "VSYS Min 1.8 V", "VSYS Max 5.5 V"; "allowed range 1.8 V to 5.5 V". The powerchain text writes "~1.8 V to 5.5 V" | P2 p.10, 13, 16 |
| VSYS via an added diode-OR source | ~2.3 V | - | 5.5 V | "any other fixed supply in the range ~2.3 V to 5.5 V" (source feeding VSYS through a Schottky diode) | P2 p.17 |
| VBUS | - | 5 V | - | "5 V ± 10%."; reaches VSYS through Schottky D1 (PMEG6010ELR in the schematic) | P2 p.13, 16, 21 |
| Operating temperature | −20 °C | - | 85 °C | "85°C (including self-heating)"; "Recommended maximum ambient temperature of operation is 70°C." | P2 p.13 |
| 3.3 V regulator | | | | "RT6150 buck-boost SMPS"; schematic U2 = **RT6150B-33GQW**, L1 2.2 µH, C1 47 µF on VSYS, C2 47 µF on 3V3 (reading of figure) | P2 p.16, 21 |
| 3V3 pin, current for external circuits | - | - | **300 mA (recommended)** | "maximum output current will depend on RP2350 load and VSYS voltage, it is recommended to keep the load on this pin less than 300 mA" | P2 p.10 |
| 3V3_EN | | | | "connects to the on-board SMPS enable pin, and is pulled high (to VSYS) via a 100 kΩ resistor. To disable the 3.3 V (which also de-powers the RP2350), short this pin low." Schematic: R2 100 kΩ from VSYS to EN | P2 p.10, 16, 21 |
| Regulator soft-start / ramp time, enable threshold | n/s | n/s | n/s | **Not stated in the Pico 2 or RP2350 data sheet.** Richtek values in the next rows | P2, RP |
| RT6150 soft-start time tSS | - | 0.65 ms | 1 ms | "Time from when EN signal asserts to output voltage IOUT = 0mA"; table condition "VIN = VOUT = 3.6V, TA = 25°C". Text: "the output voltage will increase to its setting value within 1ms". Richtek's typical curves use COUT = 20 µF; the Pico 2 schematic has 47 µF | RT p.4, 9 |
| RT6150 EN and PS input, logic-high | 1.2 V | - | - | same table conditions | RT p.5 |
| RT6150 EN and PS input, logic-low | - | - | 0.4 V | | RT p.5 |
| RT6150 input UVLO, high level (rising) | - | 1.65 V | 1.8 V | "VINA voltage must be greater than 1.65V to enable the converter" | RT p.4, 9 |
| RT6150 input UVLO, low level (falling) | 1.4 V | 1.55 V | - | "if VINA voltage drops below 1.55V, the converter is disabled" | RT p.4, 9 |
| RT6150 absolute maximum, VOUT, VIN, EN, PS, VINA, FB | −0.3 V | - | 6 V | | RT p.4 |
| RT6150 output current | - | - | "Up to 800mA Continuous Output Current" (feature list); switch current limit min 1.6 A at VIN = 3.6 V | | RT p.1, 4 |
| RT6150 shutdown behavior | | | | "the load is disconnected from the input. This also means that the output voltage can drop below the input voltage during shutdown." | RT p.9 |
| GPIO23 / PS pin | | | | "When PS is low (the default on Pico 2) the regulator is in Pulse Frequency Modulation mode"; schematic R8 100 kΩ from PS to GND | P2 p.16, 21 |
| RUN pin (board pin 30) | | ~50 kΩ pull-up | | "RUN is the RP2350 enable pin, and has an internal (on-chip) pull-up resistor to 3.3 V of about ~50 kΩ. To reset RP2350, short this pin low." No external part on RUN in the schematic (reading of figure) | P2 p.10, 21 |
| GPIO26 to GPIO29 (ADC-capable) input voltage | - | - | IOVDD + about 0.3 V | "have an internal reverse diode to the IOVDD (3V3) rail and so the input voltage must not exceed IOVDD plus about 300 mV. Also, if the RP2350 is unpowered, applying a voltage to these GPIO pins will 'leak' through the diode into the IOVDD rail. Normal digital GPIO pins 0-25 (and also the debug pins) do not have this restriction and therefore voltage can safely be applied to these pins when RP2350 is unpowered." | P2 p.15 |
| GPIO voltage | | 3.3 V | | "GPIO is powered from the on-board 3.3 V rail and is therefore fixed at 3.3 V" | P2 p.15 |
| ADC_VREF | | | | "generated from the SMPS 3.3 V by using an R-C filter (201 Ω into 2.2 μF)"; ADC draws "about 150 μA" giving an "inherent offset of about 150 μA × 200 = ~30 mV" | P2 p.15 |
| Board-internal GPIOs | | | | GPIO29: VSYS/3 (ADC3); GPIO25: user LED (R3 470 Ω, schematic); GPIO24: VBUS sense; GPIO23: SMPS power-save pin | P2 p.9, 21 |
| Typical VBUS current | | 12.4 mA (hello_serial); 14.26 mA "USB Boot mode - peak during boot"; 0.388 mA "RUN low" | | 5 V VBUS, typical, "not guaranteed maximum values" | P2 p.14 |

The Pico 2 data sheet says nothing about silicon steppings, erratum E9, or a boot time.

### 6.2 RP2350 GPIO pads: absolute maximum and DC limits (Tables 1673, 1674, 1680, 1683)

Pin types on the QFN-60 package (RP2350A, the chip on Pico 2), RP p.1332-1335:

- GPIO0 to GPIO25, RUN, SWCLK, SWDIO: "Digital IO (FT)" / "Digital In (FT)". "Fault Tolerant Digital. These pins
  are described as Fault Tolerant, which in this case means that very little current flows into the pin whilst
  it is below 3.63 V and IOVDD is 0 V. Additionally, they will tolerate voltages up to 5.5 V, provided IOVDD is
  powered to 3.3 V."
- GPIO26_ADC0 to GPIO29_ADC3: "Digital IO / Analogue" = "**Standard Digital** and ADC input" (not FT).
- Reset state of every GPIO in Table 1674: "Pull-Down". RUN, SWCLK, SWDIO: "Pull-Up".

| Parameter | Min | Typ | Max | Conditions | Page (RP) |
|---|---|---|---|---|---|
| Absolute maximum, IOVDD | −0.5 V | - | 3.63 V | | 1336 |
| Absolute maximum, voltage at IO (Standard), VPIN | −0.5 V | - | IOVDD + 0.5 V | applies to GPIO26-29 on QFN-60 | 1336 |
| Absolute maximum, voltage at IO (FT), VPIN_FT | −0.5 V | - | 5.5 V | IOVDD = 3.3 V; comment "IOVDD must be present" | 1336 |
| same | −0.5 V | - | 4.2 V | IOVDD = 2.5 V | 1336 |
| same | −0.5 V | - | 3.63 V | IOVDD = 1.8 V | 1336 |
| same | −0.5 V | - | **3.63 V** | **IOVDD = 0 V** | 1336 |
| Absolute maximum output current per pin | n/s | n/s | n/s | no per-pin current rating in Table 1680 | 1336 |
| Pin input leakage IIN | - | - | 1 µA | (erratum E9 exceeds this on A2, see 6.4) | 1337 |
| VIH, Standard IO | 2 V | - | IOVDD + 0.3 V | IOVDD = 3.3 V | 1337 |
| VIH, FT | 2 V | - | 5.5 V | IOVDD = 3.3 V; "IOVDD must be powered to tolerate input voltages above 3.63V" | 1337 |
| VIL | −0.3 V | - | 0.8 V | IOVDD = 3.3 V | 1337 |
| VHYS | 0.2 V | - | - | IOVDD = 3.3 V, "Schmitt Trigger enabled" | 1337 |
| VOH | 2.62 V | - | IOVDD | IOVDD = 3.3 V; "IOH = 2, 4, 8 or 12mA depending on setting" | 1337 |
| VOL | 0 | - | 0.5 V | IOVDD = 3.3 V; "IOL = 2, 4, 8 or 12mA depending on setting" | 1337 |
| Pull-up resistance RPU | 32 kΩ | - | 86 kΩ | IOVDD = 3.3 V | 1338 |
| Pull-down resistance RPD | 36 kΩ | - | 113 kΩ | IOVDD = 3.3 V | 1338 |
| IIOVDD_MAX | - | - | 100 mA | "Sum of all current being sourced by GPIO pins" | 1338 |
| IIOVSS_MAX | - | - | 100 mA | "Sum of all current being sunk into GPIO pins" | 1338 |
| IOVDD operating | 1.62 V | 1.8 / 3.3 V | 3.63 V | | 1341 |
| ADC input voltage range VPIN_ADC | 0 | - | ADC_AVDD | text: "The maximum ADC input voltage is determined by the digital IO supply voltage (IOVDD), not the ADC supply voltage (ADC_AVDD)"; "Voltages greater than IOVDD will result in leakage currents through the ESD protection diodes." | 966-967, 1339 |
| ADC input impedance RIN_ADC | 100 kΩ | - | - | | 1339 |
| RUN pin | | about 50 kΩ pull-up to IOVDD | | "Global asynchronous reset pin, which has an internal (on-chip) pull-up resistor to IOVDD of about 50 kΩ. Reset when driven low, run when driven high. If no external reset is required, this pin can left floating, or be tied directly to IOVDD." No RUN threshold or minimum low time is listed separately (it is a "Digital In (FT)" pin) | 18, 1335 |

- How to read VOH/VOL (RP p.1340): "These are not hard limits, nor do they mean that they will always source (or
  sink) the selected amount of milliamps." and "The Output High Voltage (VOH) is defined as the lowest voltage the
  output pin can be when driven to a logic 1 with a particular selected drive strength; e.g., 4 mA sourced by the
  pin whilst in 4mA drive strength mode."
- Figure 154 (RP p.1341), "Typical Current vs Voltage curves of a GPIO output", "a typical part at room
  temperature", starting at 3.3 V; values read from the embedded image by pixel position (graph, about ±0.02 V):

| Load current | 2 mA setting, high / low | 4 mA setting, high / low | 8 mA setting, high / low | 12 mA setting, high / low |
|---|---|---|---|---|
| 2 mA | 3.17 V / 0.09 V | 3.21 / 0.06 | 3.24 / 0.04 | 3.25 / 0.03 |
| 4 mA | 3.04 / 0.18 | 3.12 / 0.12 | 3.19 / 0.07 | 3.21 / 0.06 |
| 8 mA | 2.76 / 0.36 | 2.94 / 0.24 | 3.09 / 0.15 | 3.12 / 0.13 |
| 12 mA | 2.42 / 0.56 | 2.74 / 0.37 | 2.97 / 0.22 | 3.03 / 0.19 |
| 16 mA | 1.98 / 0.78 | 2.52 / 0.50 | 2.86 / 0.30 | 2.93 / 0.25 |
| 20 mA | 1.14 / 1.04 | 2.27 / 0.64 | 2.73 / 0.38 | 2.83 / 0.32 |
| 24 mA | curve ends at 20 mA | 1.95 / 0.80 | 2.59 / 0.46 | 2.72 / 0.38 |

  In the same figure the dotted "Minimum VOH limit" is drawn at 2.62 V (matches the table) but the dotted
  "Maximum VOL limit" is drawn at about **0.27 V**, while Table 1683 gives VOL max **0.5 V** at IOVDD = 3.3 V
  (0.3 V at 1.8 V, 0.4 V at 2.5 V). The data sheet does not explain the difference.

### 6.3 PADS_BANK0 GPIOx register and what the bits do (RP p.706-707, 544-546, 554-555)

Register "PADS_BANK0: GPIO0", offset 0x004 (Table 885). The tables for GPIO1 to GPIO29 print the same reset values
(checked GPIO25 to GPIO29). **Reset value 0x116** (computed from the fields below: ISO 1, DRIVE 1, PDE 1,
SCHMITT 1).

| Bits | Field text (verbatim) | Reset |
|---|---|---|
| 31:9 | "Reserved" | - |
| 8 | "ISO: Pad isolation control. Remove this once the pad is configured by software." | 0x1 |
| 7 | "OD: Output disable. Has priority over output enable from peripherals" | 0x0 |
| 6 | "IE: Input enable" | 0x0 |
| 5:4 | "DRIVE: Drive strength." 0 = 2mA, 1 = 4mA, 2 = 8mA, 3 = 12mA | 0x1 (4 mA) |
| 3 | "PUE: Pull up enable" | 0x0 |
| 2 | "PDE: Pull down enable" | 0x1 |
| 1 | "SCHMITT: Enable schmitt trigger" | 0x1 |
| 0 | "SLEWFAST: Slew rate control. 1 = Fast, 0 = Slow" | 0x0 |

- **OD overrides a peripheral's output enable.** Besides the field text above, RP p.545: "You can use this register
  to disable the pad's output driver by overriding the Output Enable signal from the function controlling the
  pad."
- IO mux reset (IO_BANK0 GPIO0_CTRL, RP p.554-555): FUNCSEL reset 0x1f ("31 == NULL"); OEOVER reset 0x0 ("NORMAL
  drive output enable from peripheral signal selected by funcsel"; 2 = "DISABLE disable output", 3 = "ENABLE
  enable output"); OUTOVER reset 0x0.
- Pull resistors (RP p.544-545): "A pull-up or pull-down can be enabled, to set the output signal level when the
  output driver is disabled." Setting both PDE and PUE enables "bus keeper mode".
- Input buffer (RP p.544): "The input buffer can be disabled, to reduce current consumption when the pad is
  unused, unconnected or connected to an analogue signal."
- ISO (RP p.545-546): when ISO is set "the control signals currently presented to that pad are latched until the
  isolation is disabled. This includes the output enable state, output high/low level, and pull-up/pull-down
  resistor enable. The input signal from the pad back into the switched core domain is not isolated."
  "Non-SDK applications ported from RP2040 must clear the ISO bit before using a GPIO ... The SDK automatically
  clears the ISO bit when gpio_set_function() is called."
- Reset of the latches (RP p.546): reset by "Power-on reset", "Brownout reset", "RUN pin being asserted low",
  "SW-DP CDBGRSTREQ", "RP-AP rescue reset". "The latches reset to the reset value of the signal being isolated.
  ... Resetting the isolation latch forces the pad to assume its reset state even if it is currently isolated."
- ADC pins used as ADC inputs (RP p.966): "always disable the pin's digital functions by setting IE low and OD
  high in the pin's pad control register."

### 6.4 Erratum RP2350-E9 (RP Appendix D.5.1, p.1359-1361) and steppings (Appendix C, p.1350-1351)

- "Summary: Increased leakage current on Bank 0 GPIO when pad input is enabled". "Affects: RP2350 A2".
  "Fixed by: RP2350 A3, Documentation".
- What goes wrong (verbatim extracts):
  - "For GPIO pads 0 through 47: Increased leakage current when Bank 0 GPIO pads are configured as inputs and the
    pad is somewhere between VIL and VIH (the undefined logic region)."
  - "During this condition the pad can source current (the exact amount is dependent on the chip itself and the
    exact pad voltage, but typically around 120μA). This leakage will hold the pad at around 2.2 V as that is the
    effective source voltage of the leakage, and can only be overcome with a suitably low impedance driver / pull."
  - "The pad pull-down (if enabled) is significantly weaker than the leakage current in this state and therefore
    isn't strong enough to pull the pad voltage low."
  - "Driving / pulling the pad input low with a low impedance source of 8.2 kΩ or less will overcome the erroneous
    leakage and drive the voltage below the level where the leakage current occurs, so in this case if the pad is
    driven / pulled low it will stay low."
  - "The erroneous leakage only occurs (and continues to occur) when the pad input enable is enabled; disabling
    the input enable will reset (remove) the leakage."
  - "The pad pull-up still works."
  - Conditions listed: "1. The voltage on the pad is in the undefined logic region. 2. Input buffer is enabled in
    GPIO0.IE 3. Output buffer is disabled (e.g. selecting the NULL GPIO function) 4. Isolation is clear in
    GPIO0.ISO, or the previous were true at the point isolation was set".
  - "This doesn't affect the pull-down behaviour of the pads immediately following a PoR or RUN reset because the
    input enable field is initially clear. The pull-down resistor functions normally in this state."
  - "This issue does also affect the SWD pads ... However, both SWD pads are pull-up by default, so there is no
    ill effect." QSPI and USB pins are stated as unaffected.
- Workaround (verbatim extracts): "If pad pull-down behaviour is required, clear the pad input enable in GPIO0.IE
  ... To read the state of a pad pulled-down GPIO from software, enable the input buffer by setting GPIO0.IE
  immediately before reading, and then re-disable immediately afterwards." "Alternatively an external pull-down
  of 8.2 kΩ or less can be used." "PIO programs can't toggle pad controls and therefore external pulls may be
  required, depending on your application."
- Figure 157, "GPIO Pad leakage for IOVDD=3.3 V", "a typical chip" (graph, read from the image; negative =
  current out of the pad):

| Vpin | Schmitt trigger enabled | Input enabled, no Schmitt | Input disabled |
|---|---|---|---|
| ≤ 1.2 V | 0 | 0 | 0 |
| 1.3 V | about −115 µA | 0 | 0 |
| 1.4 V | −114 µA | about −42 µA | 0 |
| 1.5 V | −112 µA | −99 µA | 0 |
| 1.8 V | −100 µA | −96 µA | 0 |
| 2.0 V | −85 µA | −85 µA | 0 |
| 2.2 V | −22 µA | −22 µA | 0 |
| 2.4 V | about −0.5 µA | same | 0 |
| ≥ 2.5 V | 0 | 0 | 0 |

  The figure's "Received Logic Value" trace goes from 0 to 1 between 1.2 and 1.3 V with the Schmitt trigger and
  between 1.4 and 1.5 V without it. For IOVDD = 1.8 V (Figure 158) the text gives "the peak current is around
  30μA".
- Steppings (RP p.1350-1351): "A2 is the first generally available version of RP2350". A3 hardware changes
  include "Fix Appendix D.5.1. RP2350-E9 ... The pad circuit is modified to eliminate the erroneous leakage path
  through the input buffer." A4: "This stepping has no hardware changes." (bootrom changes only). A3 and A4 both
  read CHIP_ID.REVISION 0x3; they differ in the "bootrom version byte at offset 0x00000013" (0x3 or 0x4). A2 reads
  REVISION 0x2. "To determine the stepping of an unknown device, check the package markings ... Software running
  on the device can also read the CHIP_ID.REVISION register field, or call the rp2350_chip_version() SDK
  function."
- **Do Pico 2 boards ship with a fixed stepping?** Official statements found:
  - PCN 32 (PCN p.4-5), "Notification date 1st July 2025", products "Pico 2, Pico 2W, Pico2H, Pico 2WH": "Pico 2
    products ... will transition to using the new RP2350A A4 silicon stepping." Note: "Some Pico 2 products will
    be made with RP2350A A3 stepping during the transition to full production using A4." "Transition Date(s) July
    2025. There will be a transition period where both old and new units are available in the distribution
    channel." Electrical: "Errata 9 has been fixed, so any external circuitry used to work around this issue may
    need to be reviewed." Identification: "The part number printed on the top of the device will have the suffix
    A4".
  - News post (short excerpts): "Eventually all Pico 2 products will use the A4 stepping."; "approximately 30,000
    units of A3 inventory will be used to build Pico 2 and Pico 2 W products."; "We have already ceased
    production of A2, moved all production to A4"; "external resistors are no longer required to pull inputs
    low"; "keep IOVDD powered when 5V is applied to any GPIO pad, otherwise the pad will be damaged."
  - Neither source says that every Pico 2 on sale today is A3 or A4; a given board has to be checked by its chip
    marking or CHIP_ID. The Pico 2 data sheet (Release 5, July 2026) does not mention steppings.

### 6.5 Reset, RUN and time before user code runs

| Parameter | Min | Typ | Max | Conditions / text | Page (RP) |
|---|---|---|---|---|---|
| Power-on reset threshold DVDDTH.POR | 0.924 V | 0.957 V | 0.99 V | on DVDD (1.1 V core supply from the on-chip regulator) | 463 |
| tPOR.ASSERT | - | 3 µs | 10 µs | "power-on reset assertion delay" | 463 |
| Brownout tBOD.ACTIVE | - | 55 µs | 80 µs | "between por_n going high and detection becoming active" | 464, 466 |
| Core regulator input VREG_VIN / VREG_AVDD | 2.7 V / 3.135 V | 3.3 V | 5.5 V / 3.63 V | "VREG_AVDD also powers the chip's power-on reset and brownout detection blocks" | 402, 1342 |
| Time from power-up or RUN release to user code | n/s | n/s | n/s | **No figure is given.** Related statements below | - |

- RUN (RP p.453): "The chip can be reset by taking the RUN pin low. This holds the chip in reset irrespective of the
  state of the core power supply (DVDD), the power-on reset block, and brownout detection block. RUN can be used to
  extend the initial power-on reset, or can be driven from an external source to start and stop the chip as
  required. If RUN is not used, it should be tied high."
- Boot clock (RP p.513, 1351): "During boot, the ROSC runs at a nominal 11 MHz and is guaranteed to be in the range
  4.6 MHz to 19.6 MHz without randomisation"; on A3 and later the bootrom changes "increase the boot clk_sys
  frequency by a factor of 4, to approximately 48 MHz" and "reduce boot time".
- Optional double-tap delay (OTP BOOT_FLAGS1, RP p.1231): "DOUBLE_TAP: Enable entering BOOTSEL mode via double-tap
  of the RUN/RSTn pin. Adds a significant delay to boot time"; "The minimum is 50 milliseconds, and each unit of
  this field adds an additional 50 milliseconds" (up to 400 ms). OTP reset value is "undef"; whether it is
  programmed on a Pico 2 is not stated.
- Crystal start-up (RP p.508-509, Section 8.2.4): "The Pico SDK xosc_init function sets this value. The 1 ms
  default is sufficient for the Hardware design with RP2350 which runs the XOSC at 12 MHz." This wait is in SDK
  start-up code, after the bootrom has handed over.
- Supply sequencing (RP p.402): "RP2350's power supplies may be powered up or down in any order" except VREG_VIN
  and VREG_AVDD, "which should be powered up together".

---

## 7. Chipanalog CA-IS3740HW (C528653), CA-IS3741LW (C428891), CA-IS3722HS (C428879)

- **Maker:** Shanghai Chipanalog Microelectronics Co., Ltd.
- **Data sheets read (maker's site, English):**
  - "CA-IS374x High-Speed Four-Channel Digital Isolators" (CA-IS3740, CA-IS3741, CA-IS3742), "Version 1.08",
    revision date 2024/12/17, 27 pages.
    https://e.chipanalog.com/Public/Uploads/uploadfile/files/20250123/CAIS374xdatasheetVersion1.08en20241217.pdf
  - "CA-IS372x High-Speed Dual-Channel Digital Isolators" (CA-IS3720, CA-IS3721, CA-IS3722), "Version 1.08",
    revision date 2024/12/17, 25 pages.
    https://e.chipanalog.com/Public/Uploads/uploadfile/files/20250123/CAIS372xdatasheetVersion1.08en20241217.pdf
- The copies JLCPCB links from its part pages are older Chinese-language issues: CA-IS374x "Version 1.05,
  2023/09/13" (the same file for C528653 and C428891) and a combined CA-IS371x/2x sheet marked "修订版 C"
  (revision C). Per the revision histories (p.4 and p.3 of the English sheets), versions 1.05 to 1.08 changed
  certification, package-outline and tape information only. Numbers below are from the English Version 1.08.
- Ordering tables (374x p.2, 372x p.2): CA-IS3740HW = 4 inputs on side A, 0 on side B, default output **High**,
  5.0 kVRMS, output enable "Yes", SOIC16-WB. CA-IS3741LW = 3 inputs on side A, 1 on side B, default output **Low**,
  5.0 kVRMS, output enable "Yes", SOIC16-WB. CA-IS3722HS = 1 input each side, default output **High**, 3.75 kVRMS,
  output enable "N/A", SOIC8-NB.

### 7.1 Pinouts (374x p.5; 372x p.4)

| Pin | CA-IS3740 (16-pin) | CA-IS3741 (16-pin) | | Pin | CA-IS3722 (SOIC8) |
|---|---|---|---|---|---|
| 1 | VDDA | VDDA | | 1 | VDDA |
| 2 | GNDA | GNDA | | 2 | VO1 (side A output; its input VI1 is pin 7) |
| 3 | VI1 | VI1 | | 3 | VI2 (side A input; its output VO2 is pin 6) |
| 4 | VI2 | VI2 | | 4 | GNDA |
| 5 | VI3 | VI3 | | 5 | GNDB |
| 6 | VI4 | **VO4** (side A output) | | 6 | VO2 |
| 7 | **NC** | **ENA** | | 7 | VI1 |
| 8 | GNDA | GNDA | | 8 | VDDB |
| 9 | GNDB | GNDB | | | |
| 10 | **ENB** | **ENB** | | | |
| 11 | VO4 | **VI4** (side B input) | | | |
| 12 | VO3 | VO3 | | | |
| 13 | VO2 | VO2 | | | |
| 14 | VO1 | VO1 | | | |
| 15 | GNDB | GNDB | | | |
| 16 | VDDB | VDDB | | | |

- NC (CA-IS3740 pin 7): "Not internally connected. It can be left floating, tied to VDDA or tied to GNDA."
- ENA / ENB: "Output enable B. Output pin on side B is enabled when ENB is high or floating; Output pin on side B
  is open and in high-impedance state when ENB is low." (same wording for ENA and side A). Note 2: "With internal
  pull-up resistors, these pins can be connected to logic high or left floating to enable the outputs. If ENA,
  ENB are unused, it is recommended to connect these pins to a logic level, especially in the noisy environment."
  The pull-up value is not given.
- CA-IS3741 enable table (Table 9-2, p.19): ENA controls "A-side output VO4"; ENB controls "B-side outputs VO1,
  VO2, VO3". CA-IS3740: ENB controls VO1 to VO4; there is no ENA.
- CA-IS3722 in SOIC8 has no enable pin and no NC pin. (The 16-pin W package of the 372x has NC pins 2, 6, 8, 10,
  11, 15; that is not the "S" package.)

### 7.2 Default output: what H and L mean, and when the default applies

- 374x p.1: "When the input is either not powered or is open-circuit, the default output is low for devices with
  suffix L and high for devices with suffix H". The 372x p.1 has the same sentence.
- Operation mode table (374x Table 9-1, p.19; 372x Table 9-1, p.18). PU = "Powered up (VDD ≥ VDD(UVLO+))",
  PD = "Powered down (VDD ≤ VDD(UVLO-))":

| VDDI (input side) | VDDO (output side) | Input | Enable (374x only) | Output | Text |
|---|---|---|---|---|---|
| PU | PU | H | H or open | H | "Normal operation mode" |
| PU | PU | L | H or open | L | |
| PU | PU | **Open** | H or open | **Default** | "When input VIx is open, the corresponding channel output goes to its default logic state." |
| X | PU | X | L | Z | "A low level of Enable pin causes the output to be high impedance." |
| **PD** | PU | X | H or open | **Default** | "When VDDI is unpowered, a channel output assumes the logic state based on its default option." |
| X | **PD** | X | X | **Undetermined** | "If the output side VDDO is unpowered, a channel output is undetermined." |

- Notes under the table: "A strongly driven input signal can weakly power the floating VDD through an internal
  protection diode and cause undetermined output." and (as printed, the inequality signs look reversed) "The
  outputs are in undetermined state when VDD(UVLO+) < VDDI, VDDO < VDD(UVLO-)."
- **Internal pull-up or pull-down on the data inputs:** no resistor or current value is given. The only evidence
  is the "Open" row above and the input leakage limits (IIH max 20 µA, IIL min −20 µA).
- **Output when its own side's supply is below UVLO:** "Undetermined" (table row above). The data sheets do not
  say high-impedance, low or high.

### 7.3 Limits (identical in the two family sheets unless a row says otherwise)

| Parameter | Min | Typ | Max | Conditions | Page (374x / 372x) |
|---|---|---|---|---|---|
| Absolute maximum VDDA, VDDB | −0.5 V | - | 7.0 V | peak, to local ground | 6 / 6 |
| Absolute maximum voltage at VIx, VOx, ENx | −0.5 V | - | VDD_ + 0.5 V | "Maximum voltage must not be exceed 7 V." | 6 / 6 |
| Absolute maximum output current IO | −20 mA | - | 20 mA | | 6 / 6 |
| TJ / TSTG | - / −65 °C | - | 150 °C / 150 °C | | 6 / 6 |
| ESD | - | - | ±6000 V HBM, ±2000 V CDM | all pins | 6 / 6 |
| Supply voltage VDDA, VDDB | 2.375 V | 3.3 / 5.0 V | 5.5 V | recommended | 6 / 6 |
| VDD(UVLO+), rising | 1.95 V | 2.24 V | 2.375 V | each side | 6 / 6 |
| VDD(UVLO−), falling | 1.88 V | 2.10 V | 2.325 V | | 6 / 6 |
| UVLO hysteresis | 70 mV | 140 mV | 250 mV | | 6 / 6 |
| IOH (recommended) | −4 mA / −2 mA / −1 mA | - | - | VDDO = 5 V / 3.3 V / 2.5 V | 6 / 6 |
| IOL (recommended) | - | - | 4 mA / 2 mA / 1 mA | VDDO = 5 V / 3.3 V / 2.5 V | 6 / 6 |
| VIH, "Logic input High" VIT+(IN) | 2.0 V | - | - | **same 2.0 V at VDD = 5 V and 3.3 V** | 6, 10 / 6, 10 |
| VIL, "Logic input Low" VIT−(IN) | - | - | 0.8 V | | 6, 10 / 6, 10 |
| Input hysteresis | n/s | n/s | n/s | revision history: Version 1.02 "removed VI(HYS)"; the features still list Schmitt trigger inputs | 4 / 3 |
| IIH | - | - | 20 µA | "VIH = VDDA at INx or ENx" | 10 / 10 |
| IIL | −20 µA | - | - | "VIL = 0 V at INx" (ENx not listed for IIL) | 10 / 10 |
| VOH | VDDO − 0.4 V | 4.8 V | - | VDD = 5 V, IOH = −4 mA | 10 / 10 |
| VOH | VDDO − 0.4 V | 3.1 V | - | VDD = 3.3 V, IOH = −2 mA | 10 / 10 |
| VOL | - | 0.2 V | 0.4 V | IOL = 4 mA (5 V) or 2 mA (3.3 V) | 10 / 10 |
| Output impedance ZO | - | 50 Ω | - | "50 Ω ± 40%" | 10 / 10 |
| CMTI | 100 kV/µs | 150 kV/µs | - | "VI = VDDI or 0 V, VCM = 1200 V" | 10 / 10 |
| Input capacitance | - | 2 pF | - | | 10 / 10 |
| Data rate | 0 | - | 150 Mbps | | 6 / 6 |
| Minimum pulse width PWmin | - | - | 5 ns | (printed in the MAX column) | 14 / 14 |
| tPLH, tPHL | 5 ns | 12 ns | **16 ns (374x); 15 ns (372x)** | VDD = 5 V or 3.3 V, CL = 15 pF | 14 / 14 |
| Pulse width distortion | - | 0.2 ns | 4.5 ns | | 14 / 14 |
| Channel-to-channel skew tsk(o) | - | 0.4 ns | 2.5 ns | "Same-direction channels" | 14 / 14 |
| Part-to-part skew tsk(pp) | - | 2.0 ns | 4.5 ns | same supply, temperature, load | 14 / 14 |
| tr, tf | - | 2.5 ns | 4 ns | CL = 15 pF | 14 / 14 |
| tPHZ / tPLZ (374x) | - | 8 / 8 ns | 13 / 17 ns | 5 V and 3.3 V; 1 kΩ load, Fig. 8-2 | 14 / - |
| tPZH (374x) | - | 10 ns (L parts); 15 ns (H parts) | 20 ns (L); 30 ns (H) | | 14 / - |
| tPZL (374x) | - | 10 ns (L); 15 ns (H) | 25 ns (L); 30 ns (H) | | 14 / - |
| tDO, "Default Output Delay Time from Input Power Loss" | - | 8 | 12 | **unit printed "µs" in the 374x sheet and "ns" in the 372x sheet**; Fig. 8-3 / 8-2 with "Power Supply Ramp Rate = 10 mV/ns" and a 2.15 V level marked on VDDI | 14, 17 / 14, 15 |
| tSU, start-up time | - | 15 µs | 40 µs | no test figure referenced | 14 / 14 |
| Bypass | | | | "bypass VDDA and VDDB pins with 0.1μF to 1μF low-ESR ceramic capacitors" | 20 / 19 |

### 7.4 Supply current (mA, typ / max; "All Channels Switching", 50 % duty square wave, CL = 15 pF)

| Device and condition | IDDA at 5 V | IDDB at 5 V | IDDA at 3.3 V | IDDB at 3.3 V | Page |
|---|---|---|---|---|---|
| CA-IS3740, DC, inputs in the default state (VIN = VDDA for the H part), ENB high | 1.3 / 2.1 | 2.7 / 3.9 | 1.4 / 2.0 | 2.6 / 3.7 | 374x 11-12 |
| CA-IS3740, DC, inputs opposite to default (**VIN = 0 V for the H part**), ENB high | **6.4 / 9.5** | 2.7 / 4.0 | **6.2 / 9.3** | 2.6 / 3.8 | 374x 11-12 |
| CA-IS3740, 1 Mbps (500 kHz) | 3.9 / 5.8 | 4.4 / 6.1 | 3.8 / 5.7 | 3.7 / 5.1 | 374x 11-12 |
| CA-IS3740, 10 Mbps (5 MHz) | 3.9 / 5.8 | 18.7 / 24.8 | 3.8 / 5.7 | 13.2 / 17.5 | 374x 11-12 |
| CA-IS3741, DC, inputs in the default state (VIN = 0 V for the L part), enables high | 1.6 / 2.5 | 2.5 / 3.9 | 1.5 / 2.4 | 2.4 / 3.7 | 374x 11-12 |
| CA-IS3741, DC, inputs opposite to default (VIN = VDDI for the L part) | 4.2 / 6.9 | 3.5 / 5.4 | 4.1 / 6.8 | 3.3 / 5.2 | 374x 11-12 |
| CA-IS3741, 1 Mbps (500 kHz) | 3.3 / 5.2 | 4.1 / 6.2 | 3.0 / 4.9 | 3.6 / 5.4 | 374x 11-12 |
| CA-IS3741, 10 Mbps (5 MHz) | 6.9 / 9.9 | 14.0 / 19.5 | 5.5 / 8.0 | 10.0 / 13.9 | 374x 11-12 |
| CA-IS3722, DC, inputs in the default state (VIN = VDDI for the H part) | 1.6 / 3.2 | 1.6 / 3.2 | 1.2 / 1.9 | 1.2 / 1.9 | 372x 11-12 |
| CA-IS3722, DC, inputs opposite to default (VIN = 0 V for the H part) | 2.9 / 5.8 | 2.9 / 5.8 | 2.3 / 3.3 | 2.3 / 3.3 | 372x 11-12 |
| CA-IS3722, 1 Mbps (500 kHz) | 2.1 / 3.2 | 2.1 / 3.2 | 1.9 / 2.9 | 1.9 / 2.9 | 372x 11-12 |
| CA-IS3722, 10 Mbps (5 MHz) | 5.6 / 7.8 | 5.6 / 7.8 | 4.2 / 5.9 | 4.2 / 5.9 | 372x 11-12 |

No 2 Mbps row exists in either sheet. Supply-current tables assume both sides at the same voltage ("VDDA = VDDB").

---

## 8. TI DAC8551 (DAC8551IADGKR; LCSC C524800)

- **Maker:** Texas Instruments
- **URL:** https://www.ti.com/lit/ds/symlink/dac8551.pdf
- **Revision:** SLAS429E, "APRIL 2005 – REVISED JUNE 2017", 31 pages (package addendum dated 10-Nov-2025).
- **Grade:** the electrical table has two columns of limits, "DAC8551" and "DAC8551A". The data sheet does not say
  in words which orderable is which; the addendum (p.26) lists DAC8551IADGKR and DAC8551IDGKR, both marked "D81".
  The "A" rows are shown below next to the others.
- **Pinout, DGK (VSSOP-8), p.3:** 1 VDD, 2 VREF, 3 VFB, 4 VOUT, 5 SYNC (active low), 6 SCLK, 7 DIN, 8 GND.

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| Absolute maximum "Input voltage" to GND (the supply row) | −0.3 V | - | 6 V | | 4 |
| Absolute maximum digital input voltage to GND | −0.3 V | - | VDD + 0.3 V | | 4 |
| Absolute maximum output voltage to GND | −0.3 V | - | VDD + 0.3 V | no separate row for VREF | 4 |
| Supply voltage VDD | 2.7 V | - | 5.5 V | | 4, 6 |
| Reference input voltage VREF | 0 | - | VDD | | 4, 5 |
| **VIH (DIN, SCLK, SYNC)** | **0.7 × VDD** (3.5 V at VDD = 5 V) | - | - | 3 V ≤ VDD ≤ 5.5 V | 6 |
| VIH | 0.9 × VDD | - | - | 2.7 V ≤ VDD < 3 V | 6 |
| **VIL** | - | - | **0.3 × VDD** (1.5 V at VDD = 5 V) | 3 V ≤ VDD ≤ 5.5 V | 6 |
| VIL | - | - | 0.1 × VDD | 2.7 V ≤ VDD < 3 V | 6 |
| Logic input current | - | ±1 µA (printed in the TYP column) | - | | 6 |
| Logic pin capacitance | - | - | 3 pF | | 6 |
| Relative accuracy | - | - | ±12 LSB (DAC8551); ±16 LSB (DAC8551A) | line through codes 485 and 64741 at VREF = 5 V | 5 |
| Differential nonlinearity | - | - | ±1 LSB | 2.5 V ≤ VREF ≤ 5.5 V, 0 to 105 °C; or 4.2 V < VREF ≤ 5.5 V, −40 to 105 °C | 5 |
| Differential nonlinearity | - | - | ±2 LSB | 2.5 V ≤ VREF ≤ 4.2 V, −40 to 0 °C | 5 |
| Zero-code error | - | ±2 mV | ±12 mV | "Measured by line passing through codes 485 and 64741" | 5 |
| Full-scale error | - | ±0.05 % FSR | ±0.5 % FSR | same | 5 |
| Gain error | - | ±0.02 % FSR | ±0.15 % (DAC8551); ±0.2 % (DAC8551A) | same | 5 |
| Zero-code error drift | - | ±5 µV/°C | - | | 5 |
| Gain temperature coefficient | - | ±1 ppm of FSR/°C | - | | 5 |
| PSRR | - | 0.75 mV/V | - | RL = 2 kΩ, CL = 200 pF | 5 |
| Output voltage range | 0 | - | VREF | | 5 |
| Output settling time | - | 8 µs | 10 µs | "To ±0.003% FSR, 0200h to FD00h, RL = 2 kΩ, 0 pF < CL < 200 pF" | 5 |
| Output settling time | - | 12 µs | - | "RL = 2 kΩ, CL = 50 pF" as printed | 5 |
| Slew rate | - | 1.8 V/µs | - | | 5 |
| Capacitive load stability | - | 470 pF (RL = ∞); 1000 pF (RL = 2 kΩ) | - | | 5 |
| Code change glitch impulse | - | 0.1 nV-s | - | "1 LSB change around major carry" | 5 |
| Digital feedthrough | - | 0.1 nV-s | - | "50 kΩ series resistance on digital lines" | 5 |
| DC output impedance | - | 1 Ω | - | at mid-code | 5 |
| Short-circuit current | - | 50 mA (VDD = 5 V); 20 mA (VDD = 3 V) | - | | 5 |
| Power-up time from power-down mode | - | 2.5 µs (5 V); 5 µs (3 V) | - | | 5 |
| Reference current | - | 40 µA | 75 µA | VREF = VDD = 5 V | 5 |
| Reference current | - | 30 µA | 45 µA | VREF = VDD = 3.6 V | 5 |
| Reference input impedance | - | 125 kΩ | - | Fig. 46 draws VREF feeding the string through 62 kΩ and a 50 kΩ + 50 kΩ feedback pair | 5, 16 |
| Supply current IDD | - | 160 µA | 250 µA | VDD = 3.6 to 5.5 V, code 32768, no load, excludes reference current | 6 |
| SCLK cycle time t1 | 33 ns (VDD 3.6 to 5.5 V); 50 ns (2.7 to 3.6 V) | - | - | "Maximum SCLK frequency is 30 MHz at VDD = 3.6 V to 5.5 V and 20 MHz at VDD = 2.7 V to 3.6 V." | 7 |
| SCLK high t2 / low t3 | 13 ns / 13 ns (22.5 ns low at 2.7 to 3.6 V) | - | - | | 7 |
| SYNC to SCLK rising edge setup t4 | 0 ns | - | - | | 7 |
| Data setup t5 / hold t6 | 5 ns / 4.5 ns | - | - | relative to the SCLK falling edge | 7 |
| 24th SCLK falling edge to SYNC rising edge t7 | 0 ns | - | - | | 7 |
| Minimum SYNC high time t8 | 33 ns (3.6 to 5.5 V); 50 ns (2.7 to 3.6 V) | - | - | | 7 |
| 24th SCLK falling edge to SYNC falling edge t9 | 100 ns | - | - | VDD = 2.7 to 5.5 V | 7 |

- **Clock edge (p.3, 18):** "Data is clocked into the 24-bit input shift register on each falling edge of the
  serial clock input." "On the 24th falling edge of the serial clock, the last data bit is clocked in and the
  programmed function is executed".
- **Frame (p.19):** 24 bits: "The first six bits are unused bits. The next two bits (PD1 and PD0) are control
  bits ... The next 16 bits are the data bits." PD1 PD0 = 00 normal; 01 "Output typically 1 kΩ to GND"; 10
  "Output typically 100 kΩ to GND"; 11 "High-Z" (p.18).
- **SYNC rising before 24 clocks (p.19):** "if SYNC is brought HIGH before the 24th falling edge, it acts as an
  interrupt to the write sequence. The shift register is reset, and the write sequence is seen as invalid.
  Neither an update of the DAC register contents nor a change in the operating mode occurs".
- **Power-on reset (p.17):** "On power up, the DAC registers are filled with zeros and the output voltages are
  0 V; they remain that way until a valid write sequence is made to the DAC." No supply threshold or ramp
  condition is given for the reset.
- **Output stage (p.17):** "giving an output range of 0 V to VDD. It is capable of driving a load of 2 kΩ in
  parallel with 1000 pF to GND." Transfer function VO = DIN / 65536 × VREF (p.16).
- **Output swing versus load, Fig. 7 (p.8), "VDD = 5.5V, VREF = VDD − 10mV" (graph, coarse):** loaded with FFFFh
  the output holds about 5.5 V up to roughly 4 to 5 mA sourced, then falls to about 5.0 V at 8 mA and 4.6 V at
  10 mA. Loaded with 0000h it stays within about 0.1 V of ground up to 10 mA sunk. (The axis label reads
  "VOUT (mV)" with ticks 0 to 6; volts is meant.)
- Revision history, p.2 (Revision C to D, February 2017): "Changed Input HIGH voltage 5 V MIN value From: 2.4
  To:0.7 X VDD" and "Changed Input LOW voltage 5 V MAX value From: 0.8 To: 0.3 X VDD". The front page still lists
  "Relative Accuracy: 8LSB" although the table maximum became ±12 / ±16 LSB in the same revision.

---

## 9. TI REF3025 (REF3025AIDBZR; LCSC C11334)

- **Maker:** Texas Instruments
- **URL:** https://www.ti.com/lit/ds/sbvs032/sbvs032.pdf (the `symlink/ref3025.pdf` address returned 404)
- **Revision:** SBVS032K, "MARCH 2002 – REVISED DECEMBER 2025", 37 pages. The sheet covers two families: "REF30"
  (REF3025AIDBZR is in this column of the Device Comparison table, p.2) and the newer "REF30E"
  (REF3025EAIDBZR). **Only the REF30 column applies to the ordered part**; the two differ in several rows.
- **Pinout, DBZ (SOT-23-3), p.3:** 1 IN, 2 OUT, 3 GND.

| Parameter (REF30 / REF3025 unless noted) | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| Absolute maximum supply, IN to GND | - | - | 7 V (REF30xx); 6 V (REF30xxE) | | 4 |
| Absolute maximum output short-circuit current | - | - | 70 mA | "Short circuit to ground." | 4 |
| Input voltage VIN, recommended | VOUT + 0.05 V | - | 5.5 V | REF30xx; "For IL > 0mA, see respective electrical table." | 4 |
| Load current, recommended | - | - | 25 mA | REF30xx. No negative (sink) limit is given for REF30xx; the REF30xxE row is −10 to +10 mA | 4 |
| Output voltage, REF3025 | 2.495 V | 2.5 V | 2.505 V | TA = 25 °C, VIN = 5 V, ILOAD = 0 mA | 8 |
| Initial accuracy | - | - | 0.2 % | | 8 |
| Output noise | - | 28 µVPP | - | row condition printed "ƒ = 10Hz to 1kHz" | 8 |
| Output noise | - | 80 µVrms | - | 10 Hz to 10 kHz | 8 |
| Line regulation | - | 120 µV/V | 325 µV/V | VREF + 50 mV ≤ VIN ≤ 5.5 V | 8 |
| Temperature drift | - | 20 ppm/°C | 50 ppm/°C | 0 to 70 °C, box method | 9 |
| Temperature drift | - | 28 / 30 ppm/°C | 60 / 65 ppm/°C | −30 to +85 °C / −40 to +85 °C | 9 |
| Temperature drift | - | 35 ppm/°C | 75 ppm/°C | −40 to +125 °C | 9 |
| Load regulation | - | 3 | 100 | unit printed "ppm"; 0 mA < ILOAD < 25 mA, VIN = VREF + 500 mV (sourcing only) | 9 |
| Thermal hysteresis | - | 25 ppm | 100 ppm | | 9 |
| Long-term stability | - | 24 ppm (0 to 1000 h); 15 ppm (1000 to 2000 h) | - | | 9 |
| Dropout voltage VDO | - | 1 mV | 50 mV | table condition ILOAD = 0 mA | 9 |
| Short-circuit current ISC | - | 45 mA | - | | 9 |
| Turn-on settling time | - | 120 µs | - | "To 0.1% with CL = 1μF" | 9 |
| Quiescent current | - | 42 µA | 50 µA (25 °C); 59 µA (−40 to +125 °C) | | 9 |
| Stable output capacitor range | n/s | n/s | n/s | **No row for REF30.** The REF30E table has CL 0.1 µF min to 22 µF max with "ESR ... from 10mΩ to 500mΩ" and CIN min 0.1 µF | 7, 9 |

- Capacitive load, p.23: "For normal operation, the REF30 does not require a capacitor on the output. If a
  capacitive load is connected, take special care when using low equivalent series resistance (ESR) capacitors
  and high capacitance. This precaution is especially true for low-output voltage devices; therefore, for the
  REF3012 use a low-ESR capacitance of 10μF or less." Front page: "the REF30 does not require a load capacitor
  to be stable."
- Input bypass: p.23 "A supply bypass capacitor of 0.1μF is always recommended."; p.25 "Use a supply bypass
  capacitor greater than 0.47µF." (the two statements differ).
- Dropout wording: p.19 "the REF30 can be operated with a supply of only 1mV above the output voltage in an
  unloaded condition"; p.25 "can be operated with a supply of only 50mV above the output voltage". Both point
  to a "dropout voltage versus load" plot "on the front page", but the front-page plot in this revision is
  "Output Voltage vs Temperature (REF3025E)".
- Supply ramp, p.19: "Supply voltages below the specified levels can cause the REF30 to momentarily draw
  currents greater than the typical quiescent current. Use a power supply with a fast rising edge and low
  output impedance to easily prevent this issue."
- Typical curves for REF30 exist for "Maximum Load Current vs Temperature" (Fig. 6-33) and "Output Voltage vs
  Load Current" (Fig. 6-41), p.15-16; not read out here.

---

## 10. TI OPA197 (OPA197IDR; LCSC C79274)

- **Maker:** Texas Instruments
- **URL:** https://www.ti.com/lit/ds/symlink/opa197.pdf
- **Revision:** SBOS737C, "JANUARY 2016 – REVISED MARCH 2018", 56 pages.
- Two electrical tables: 6.7 "VS = ±4 V to ±18 V (VS = 8 V to 36 V)" and 6.8 "VS = ±2.25 V to ±4 V (VS = 4.5 V
  to 8 V)". Both are "at TA = 25°C, VCM = VOUT = VS / 2, and RLOAD = 10 kΩ connected to VS / 2".

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| Absolute maximum supply VS = (V+) − (V−) | - | - | 40 V single, ±20 V dual | | 5 |
| Absolute maximum input, common-mode | (V−) − 0.5 V | - | (V+) + 0.5 V | | 5 |
| Absolute maximum input, differential | - | - | (V+) − (V−) + 0.2 V | | 5 |
| Absolute maximum input current | - | - | ±10 mA | | 5 |
| Output short circuit | | | "Continuous" | "Short-circuit to ground, one amplifier per package." | 5 |
| **Supply voltage, recommended** | **4.5 V (±2.25 V)** | - | 36 V (±18 V) | | 5 |
| Operating temperature | −40 °C | - | 125 °C | | 5 |
| Input offset voltage | - | ±25 µV | ±100 µV | VS = ±18 V | 7 |
| Input offset voltage | - | ±10 µV | ±100 µV | VCM = (V+) − 1.5 V | 7 |
| Input offset voltage, low supply | - | ±5 µV | ±100 µV | VS = ±2.25 V, VCM = (V+) − 3 V | 9 |
| Input offset voltage in the transition region | | | | "(V+) – 3.5 V < VCM < (V+) – 1.5 V: See Common-Mode Voltage Range section" (no limit given) | 9 |
| Offset drift | - | ±0.5 µV/°C | ±2.5 µV/°C | VCM = (V+) − 3 V, −40 to +125 °C | 7, 9 |
| Offset drift | - | ±0.8 µV/°C | ±4.5 µV/°C | VCM = (V+) − 1.5 V | 7, 9 |
| Input bias current | - | ±5 pA | ±20 pA (25 °C); ±5 nA (−40 to +125 °C) | | 7, 9 |
| **Common-mode voltage range** | (V−) − 0.1 V | - | (V+) + 0.1 V | | 7, 9 |
| CMRR | 120 dB | 140 dB | - | VS = ±18 V, (V−) − 0.1 V < VCM < (V+) − 3 V | 7 |
| CMRR | 100 dB | 120 dB | - | VS = ±18 V, (V+) − 1.5 V < VCM < (V+) | 7 |
| CMRR, low supply | 90 dB | 110 dB | - | VS = ±2.25 V, (V−) − 0.1 V < VCM < (V+) − 3 V | 9 |
| CMRR in (V+) − 3 V < VCM < (V+) − 1.5 V | | | | "See Typical Characteristics" (no limit) | 7, 9 |
| Open-loop gain | 120 dB | 143 dB | - | VS = ±18 V, (V−) + 0.3 V < VO < (V+) − 0.3 V, RLOAD = 10 kΩ | 7 |
| Open-loop gain, low supply | 104 dB | 134 dB | - | VS = ±2.25 V, same output range, 10 kΩ | 9 |
| GBW ("Unity gain bandwidth") | - | 10 MHz | - | | 8, 10 |
| Slew rate | - | 20 V/µs | - | VS = ±18 V, G = 1, 10-V step | 8 |
| Slew rate, low supply | - | 14 V/µs | - | G = 1, 1-V step | 10 |
| Settling time to 0.01 % | - | 1.4 µs (10-V step); 0.9 µs (5-V step) | - | VS = ±18 V, G = 1 | 8 |
| Overload recovery | - | 200 ns | - | VIN × G = VS | 8 |
| **Output swing from the negative rail** | - | 5 mV | 25 mV | **No load** | 8, 10 |
| same | - | 95 mV | 125 mV | **RLOAD = 10 kΩ** (to VS / 2) | 8, 10 |
| same | - | 430 mV | 500 mV | RLOAD = 2 kΩ (to VS / 2) | 8, 10 |
| Output swing from the positive rail | - | 5 / 95 / 430 mV | 25 / 125 / 500 mV | no load / 10 kΩ / 2 kΩ; identical in both supply tables | 8, 10 |
| Short-circuit current | - | ±65 mA | - | VS = ±18 V; also ±65 mA at VS = ±2.25 V | 8, 10 |
| Capacitive load drive | | | | table: "See Typical Characteristics"; text: "directly drives up to 1 nF of pure capacitive load" in unity gain | 8, 22 |
| Open-loop output impedance | - | 375 Ω | - | f = 1 MHz, IO = 0 A | 8 |
| Quiescent current per amplifier | - | 1 mA | 1.3 mA (25 °C); 1.5 mA (−40 to +125 °C) | IO = 0 A | 8, 10 |
| Thermal protection | - | 140 °C | - | | 8, 10 |

- The swing rows are 25 °C values (table header); no over-temperature swing limit is given. The load in the
  swing rows returns to mid-supply, not to the negative rail.
- Fig. 14 (p.14), "Output Voltage Swing from Negative Power Supply vs Output Current (Maximum Supply)", VS = ±18 V
  (graph, coarse): at 25 °C about (V−) + 0.4 V at 10 mA, + 0.8 V at 20 mA, + 1.8 V at 40 mA.
- Phase reversal (p.22): "The OPAx197 family has internal phase-reversal protection." "Input signals beyond the
  rails do not cause phase reversal; instead, the output limits into the appropriate rail."
- Thermal protection (p.22): "turning off the op amp output drive for temperatures above 140°C"; "the thermal
  protection forces the output to a high-impedance state".
- Capacitive load (p.23): "improve capacitive load drive by inserting a small (10-Ω to 20-Ω) resistor, RISO, in
  series with the output". Table 3 pairs a load with RISO for 45° / 60° phase margin: 100 pF: 47.0 / 360.0 Ω;
  1000 pF: 24.0 / 100.0 Ω; 0.01 µF: 20.0 / 51.0 Ω; 0.1 µF: 6.2 / 15.8 Ω; 1 µF: 2.0 / 4.7 Ω.
- Input stage (p.24): "There is a small transition region, typically (V+) –3 V to (V+) – 1.5 V in which both
  input pairs are on ... within this region PSRR, CMRR, offset voltage, offset drift, noise and THD performance
  may be degraded".
- **Below minimum supply (p.26):** "The OPAx197 has a single functional mode and is operational when the
  power-supply voltage is greater than 4.5 V (±2.25 V)." Nothing is stated about the output state below 4.5 V
  or during supply ramp.

---

## 11. Everlight EL357N(A)(TA)-VG (LCSC C359074)

- **Maker:** Everlight Electronics (JLCPCB's public page for C359074 names Everlight and this part number).
- **Part number in data sheet:** "EL357N(X)(Y)-VG" with "X = CTR Rank (A, B, C, D, E, F or none)", "Y = Tape and
  reel option (TA, TB or none)", "V = VDE (option)", "G = Halogen free" (p.6). So this part is rank **A**
  ("EL357NA" in the CTR table), TA reel (3500 units).
- **URL:** https://www.everlighteurope.com/custom/files/datasheets/DPC-0000014.pdf (the link on the JLCPCB part page)
- **Revision:** "EL357N-G Series", "Issue No: DPC-0000014 Rev. 10", footer "Release Date : 01.SEP. 2026" with the
  overprint "Ver.:10 Release Date:09/17/2026", 14 pages.
- Pins (p.1): 1 Anode, 2 Cathode, 3 Emitter, 4 Collector. Marking (p.8): "EL / 357N / RYWWV", "R denotes CTR Rank".

### 11.1 Absolute maximum ratings ("Ta=25°C", p.2)

| Parameter | Rating | Conditions (verbatim where quoted) | Page |
|---|---|---|---|
| **Forward current IF** | **50 mA** | | 2 |
| Peak forward current IFP | 1 A | "(1us, pulse)" | 2 |
| **Reverse voltage VR** | **6 V** | see the IR note under 11.2 | 2 |
| Input power dissipation PD | 70 mW | "Derating factor (about Ta=100°C)" 2.9 "mW/C" | 2 |
| Output power dissipation PC | 150 mW | "Derating factor (above Ta = 70°C)" 3.7 mW/°C | 2 |
| Collector current IC | 50 mA | | 2 |
| Collector-emitter voltage VCEO | 80 V | | 2 |
| Emitter-collector voltage VECO | 7 V | | 2 |
| Total power dissipation PTOT | 200 mW | | 2 |
| Isolation voltage VISO | 3750 V rms | "AC for 1 minute, R.H.= 40 ~ 60% R.H."; pins 1-2 shorted, pins 3-4 shorted | 2 |
| Operating temperature | −55 to +110 °C | | 2 |
| Storage temperature | −55 to +125 °C | | 2 |
| Soldering temperature | 260 °C | "For 10 seconds" | 2 |

### 11.2 Electrical limits ("Ta=25°C unless specified otherwise", p.3)

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| Forward voltage VF | - | 1.2 V | 1.4 V | IF = 20 mA | 3 |
| Reverse current IR | - | - | 10 µA | VR = 4 V | 3 |
| Input capacitance Cin | - | 30 pF | 250 pF | V = 0, f = 1 kHz | 3 |
| Collector-emitter dark current ICEO | - | - | 100 nA | VCE = 20 V, IF = 0 mA | 3 |
| BVCEO | 80 V | - | - | IC = 0.1 mA | 3 |
| BVECO | 7 V | - | - | IE = 0.01 mA | 3 |
| CTR, EL357N (no rank) | 50 % | - | 600 % | **IF = 5 mA, VCE = 5 V** | 3 |
| **CTR, EL357NA (this part)** | **80 %** | - | **160 %** | **IF = 5 mA, VCE = 5 V** | 3 |
| CTR, other ranks | NB 130, NC 200, ND 300, NE 100, NF 150 % | - | NB 260, NC 400, ND 600, NE 200, NF 300 % | IF = 5 mA, VCE = 5 V | 3 |
| **VCE(sat)** | - | 0.1 V | 0.2 V | **IF = 20 mA, IC = 1 mA** | 3 |
| Isolation resistance RIO | 5×10^10 Ω | - | - | VIO = 500 V dc, 40 to 60 % R.H. | 3 |
| Floating capacitance CIO | - | 0.6 pF | 1.0 pF | VIO = 0, f = 1 MHz | 3 |
| **Rise time tr** | - | - | 18 µs | **VCE = 2 V, IC = 2 mA, RL = 100 Ω** | 3 |
| **Fall time tf** | - | - | 18 µs | same | 3 |

- Reverse-voltage note (p.3): "Reverse Voltage(VR) Condition is applied to IR test only The device is not designed
  for reverse operation".
- p.3: "* Typical values at Ta = 25°C". p.5: "The graphs shown in this datasheet are representing typical data
  only and do not show guaranteed values".
- Not stated anywhere: a CTR limit at any other IF, VCE or temperature; a limit on ton, toff or storage time; a
  CTR-versus-lifetime (aging) figure. The disclaimer says only "performance may vary over time" (p.14).
- Switching test circuit, Fig. 13, p.6 (reading of figure): common emitter, RL from VCC to the collector, output
  taken at the collector, emitter grounded, LED driven through RIN. The waveform marks tr and ton on the edge
  where the output falls and tf and toff on the edge where it rises, between "10%" and "90%" levels.

### 11.3 CTR versus forward current (Fig. 3, p.4, graph, vector data)

Fig. 3 is titled "Normalized Collector Current vs Forward Current" but its y-axis is labeled "Normalized Current
Transfer Ratio,CTR"; annotations "TA=25°C" and "Normalized to IF=5mA ,VCE=5V". The x-axis runs from **0.5 mA** to
100 mA and the curves stop near 50 mA. Values are relative to CTR at IF = 5 mA, VCE = 5 V (reading error about 2 %).

| IF | VCE = 10 V | VCE = 5 V | VCE = 0.4 V |
|---|---|---|---|
| 0.5 mA (left edge of the axis) | 0.28 | **0.27** | 0.245 |
| 0.7 mA | 0.37 | 0.35 | 0.32 |
| **1 mA** | 0.47 | **0.45** | 0.415 |
| 2 mA | 0.70 | 0.68 | 0.63 |
| 3 mA | 0.85 | 0.82 | 0.745 |
| 4 mA | 0.96 | 0.92 | 0.76 |
| **5 mA** | 1.04 | **1.00** | 0.73 |
| 10 mA | 1.31 | 1.215 | 0.58 |
| 20 mA | 1.54 | 1.27 | 0.43 |
| 30 mA | 1.34 | 1.06 | 0.35 |
| 50 mA (end of curves) | 0.905 | 0.74 | 0.26 |

- Peaks: VCE = 10 V: 1.54 near 20 mA; VCE = 5 V: 1.32 near 16 mA; VCE = 0.4 V: 0.76 near 4 mA.
- **0.3 mA is not on any CTR graph.** Fig. 3 starts at 0.5 mA, the Fig. 2 curves leave the bottom of the plot just
  above 1 mA, and the lowest curve in Fig. 4 is IF = 0.5 mA. Between 0.5 and 1 mA the 5 V curve has a log-log
  slope of about 0.74 (CTR roughly proportional to IF^0.74). Carrying that slope down to 0.3 mA would give about
  0.19; that number is my extrapolation, not data-sheet data.
- Cross-checks between figures: Fig. 2 ("Normalized Collector Current vs Forward Current", same normalization),
  divided by IF / 5 mA, gives 0.68 / 0.82 / 1.00 / 1.23 / 1.27 at 2 / 3 / 5 / 10 / 20 mA for VCE = 5 V, and Fig. 4 at
  25 °C gives 0.275 at 0.5 mA and 0.453 at 1 mA. All agree with the table within 3 %.
- Fig. 2 normalized collector current (IC relative to IC at 5 mA, 5 V), VCE = 10 / 5 / 0.4 V: 2 mA: 0.28 / 0.27 /
  0.25; 5 mA: 1.04 / 1.00 / 0.73; 10 mA: 2.60 / 2.45 / 1.16; 20 mA: 6.0 / 5.1 / 1.70; 50 mA: 8.9 / 7.2 / 2.6.

### 11.4 Collector current (CTR) versus temperature (Fig. 4, p.4, graph, vector data)

Fig. 4 "Normalized Collector Current vs Ambient Temperature", annotations "VCE=5V" and "Normalized to IF=5mA
,TA=25°C"; curves for IF = 0.5, 1, 5, 10 and 25 mA from −55 to +110 °C. At 25 °C the curves read 0.0275 (0.5 mA),
0.091 (1 mA), 1.00 (5 mA), 2.43 (10 mA) and 5.9 (25 mA). The table gives each curve **divided by its own 25 °C
value**, which is the change of CTR with temperature at a fixed IF (reading error about 4 %).

| TA | IF = 0.5 mA | IF = 1 mA | IF = 5 mA | IF = 10 mA | IF = 25 mA |
|---|---|---|---|---|---|
| −55 °C | 1.82 | 1.48 | 1.00 | 0.90 | 1.04 |
| −40 °C | 1.76 | 1.43 | 1.03 | 0.97 | 1.06 |
| −20 °C | 1.55 | 1.38 | 1.06 | 1.02 | 1.10 |
| 0 °C | 1.31 | 1.21 | 1.06 | 1.03 | 1.06 |
| 25 °C | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| 50 °C | 0.745 | 0.79 | 0.87 | 0.90 | 0.90 |
| 70 °C | 0.59 | 0.65 | 0.76 | 0.82 | 0.82 |
| 85 °C | 0.50 | 0.55 | 0.69 | 0.74 | 0.76 |
| 100 °C | 0.43 | 0.47 | 0.61 | 0.67 | 0.69 |
| 110 °C | 0.39 | 0.42 | 0.57 | 0.63 | 0.67 |

### 11.5 Other typical curves (p.4-5, graph)

**Fig. 1, forward voltage** (vector data, about 1 % reading error):

| IF | 110 °C | 25 °C | −55 °C |
|---|---|---|---|
| 0.1 mA | 0.78 V | 0.96 V | 1.105 V |
| 0.3 mA | 0.855 V | 1.02 V | 1.15 V |
| 0.5 mA | 0.89 V | 1.04 V | 1.17 V |
| 1 mA | 0.93 V | 1.08 V | 1.20 V |
| 2 mA | 0.98 V | 1.11 V | 1.22 V |
| 5 mA | 1.04 V | 1.16 V | 1.26 V |
| 10 mA | 1.09 V | 1.20 V | 1.30 V |
| 20 mA | 1.155 V | 1.26 V | 1.35 V |
| 50 mA | 1.28 V | 1.40 V | 1.48 V |

(The 25 °C curve reads 1.26 V at 20 mA; the table on p.3 gives typ 1.2 V, max 1.4 V at 20 mA.)

**Fig. 5 and Fig. 6, collector current versus VCE** ("TA=25°C"). The plotted sample gives IC = 11.1 mA at IF = 5 mA,
VCE = 5 V, a CTR of about 220 %, which is above the rank A window. The low-current curves are drawn in coarse
steps (0.1 to 0.25 mA).

| IF | IC at VCE = 0.2 V | 0.4 V | 1.0 V | 5 V |
|---|---|---|---|---|
| 0.5 mA | 0.2 mA | 0.2 mA | 0.3 mA | not plotted |
| 1 mA | 0.74 mA | 0.85 mA | 0.85 mA | 0.9 mA |
| 2 mA | 2.0 mA | 2.65 mA | 2.65 mA | not plotted |
| 5 mA | 5.0 mA | 8.0 mA | 10.4 mA | 11.1 mA |
| 10 mA | 7.8 mA | 12.9 mA | 19.9 mA | 27.2 mA |
| 20 mA | 10.0 mA | 18.3 mA | 27.1 mA | 43.6 mA |

**Fig. 9, VCE(sat) versus temperature** at "IF=5mA IC=1mA" (a different drive from the table's IF = 20 mA): 0.055 V
at −55 °C, 0.066 V at −20 °C, 0.076 V at 0 °C, 0.089 V at 25 °C, 0.099 V at 40 °C, 0.125 V at 80 °C, 0.146 V at
110 °C.

**Fig. 7, collector dark current versus temperature:**

| TA | VCE = 48 V | VCE = 5 V |
|---|---|---|
| 25 °C | 2 nA | 0.5 nA |
| 50 °C | 13 nA | 3.3 nA |
| 70 °C | 83 nA | 26 nA |
| 85 °C | 360 nA | 140 nA |
| 100 °C | 1.5 µA | 0.7 µA |
| 110 °C | 4.0 µA | 2.1 µA |

**Fig. 8, "Switching Time vs Load Resistance"** ("TA=25°C", "IF=16mA", "VCC=5V"; y-axis "Switching Speed(us)"; RL
from 1 to 100 kΩ). The curve labels are TON, Ts and TOFF; Fig. 13 defines ton and toff but not Ts.

| RL | TON | Ts | TOFF |
|---|---|---|---|
| 1 kΩ | 1.3 µs | 18.5 µs | 27 µs |
| 2 kΩ | 1.3 µs | 20 µs | 36 µs |
| 3.3 kΩ | 1.3 µs | 20 µs | 45 µs |
| 4.7 kΩ | 1.3 µs | 21 µs | 54 µs |
| 10 kΩ | 1.2 µs | 24 µs | 88 µs |
| 22 kΩ | 1.2 µs | 32 µs | 150 µs |
| 47 kΩ | 1.2 µs | 43 µs | 255 µs |
| 100 kΩ | 1.1 µs | 59 µs | 390 µs |

No switching curve is given for any IF other than 16 mA.

**Derating figures, and where they disagree with the ratings table:**

- Fig. 10 and Fig. 11 carry the same title, "Input Current vs Ambient Temperature". Fig. 10: 50 mA flat to 25 °C,
  then a straight line to 8 mA at 110 °C. Fig. 11: **60 mA** flat to 25 °C, then a straight line to 8 mA at 110 °C.
  The ratings table gives IF 50 mA.
- Fig. 12 "Collector Power Dissipation vs Ambient Temperature": 150 mW flat to 25 °C, then a straight line to
  24 mW at 110 °C (83 mW at 70 °C). The ratings table says 150 mW with derating "above Ta = 70°C" at 3.7 mW/°C.

---

## 12. Single-gate logic (Texas Instruments): SN74LVC1G08, SN74LVC1G02, SN74LVC1G11, SN74LVC1G175, SN74LVC3G14

JLCPCB's public part pages name **Texas Instruments** for all five LCSC numbers, so the TI data sheets are the
source here. Two Nexperia sheets are quoted at the end of 12.4 and 12.5 for comparison only.

| LCSC | Part name on the JLCPCB page | TI document | Revision line (verbatim) | Pages | URL |
|---|---|---|---|---|---|
| C7666 | SN74LVC1G08DBVR | SCES217AA | "APRIL 1999 – REVISED AUGUST 2026" | 50 | https://www.ti.com/lit/ds/symlink/sn74lvc1g08.pdf |
| C2859595 | SN74LVC1G02DBVT | SCES213Y | "APRIL 1999 – REVISED AUGUST 2026" | 49 | https://www.ti.com/lit/ds/symlink/sn74lvc1g02.pdf |
| C22046 | SN74LVC1G11DBVR | SCES487J | "SEPTEMBER 2003 – REVISED NOVEMBER 2026" | 40 | https://www.ti.com/lit/ds/symlink/sn74lvc1g11.pdf |
| C128412 | SN74LVC1G175DBVR | SCES560H | "MARCH 2004 – REVISED NOVEMBER 2026" | 41 | https://www.ti.com/lit/ds/symlink/sn74lvc1g175.pdf |
| C98856 | SN74LVC3G14DCUR | SCES367J | "AUGUST 2001 – REVISED NOVEMBER 2013" | 21 | https://www.ti.com/lit/ds/symlink/sn74lvc3g14.pdf |

Page numbers below are given in the order 1G08 / 1G02 / 1G11 / 1G175 / 3G14.

### 12.1 Pinouts and function tables

| Part and package | Pins | Function table (verbatim rows) | Page |
|---|---|---|---|
| SN74LVC1G08, DBV (SOT-23, 5) | 1 A, 2 B, 3 GND, 4 Y, 5 VCC | A B → Y: H H → H; L X → L; X L → L | 3, 11 |
| SN74LVC1G02, DBV (SOT-23, 5) | 1 A, 2 B, 3 GND, 4 Y, 5 VCC | A B → Y: L L → H; H X → L; X H → L | 3, 11 |
| SN74LVC1G11, DBV (SOT-23, 6) | 1 A, 2 GND, 3 B, 4 Y, 5 VCC, 6 C | A B C → Y: H H H → H; L X X → L; X L X → L; X X L → L | 3, 10 |
| SN74LVC1G175, DBV (SOT-23, 6) | 1 CLK, 2 GND, 3 D, 4 Q, 5 VCC, 6 CLR (active low) | see 12.5 | 3, 11 |
| SN74LVC3G14, DCU (VSSOP, 8) | 1 1A, 2 3Y, 3 2A, 4 GND, 5 2Y, 6 3A, 7 1Y, 8 VCC | A → Y: H → L; L → H | 1, 2 |

### 12.2 Limits (the five sheets give the same number unless the row says otherwise)

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| Absolute maximum VCC | −0.5 V | - | 6.5 V | | 4 / 4 / 4 / 4 / 2 |
| Absolute maximum input voltage VI | −0.5 V | - | 6.5 V | not tied to VCC | 4 / 4 / 4 / 4 / 2 |
| Absolute maximum VO, output "in the high or low state" | −0.5 V | - | VCC + 0.5 V | | 4 / 4 / 4 / 4 / 2 |
| Absolute maximum VO, "high-impedance or power-off state" | −0.5 V | - | 6.5 V | | 4 / 4 / 4 / 4 / 2 |
| Input clamp current IIK | - | - | −50 mA | "VI < 0" (no rating for VI above VCC) | 4 / 4 / 4 / 4 / 2 |
| Output clamp current IOK | - | - | −50 mA | "VO < 0" | 4 / 4 / 4 / 4 / 2 |
| **Continuous output current IO (absolute maximum)** | - | - | **±50 mA** | | 4 / 4 / 4 / 4 / 2 |
| Continuous current through VCC or GND (absolute maximum) | - | - | ±100 mA | | 4 / 4 / 4 / 4 / 2 |
| Junction temperature (absolute maximum) | - | - | 150 °C | row present in the 1G08 and 1G11 tables only | 4 / - / 4 / - / - |
| Supply voltage, operating | 1.65 V | - | 5.5 V | "Data retention only": 1.5 V min | 5 / 4 / 4 / 4 / 3 |
| **VIH** | **2 V** | - | - | **VCC = 3 V to 3.6 V** | 5 / 4 / 4 / 4 / none |
| **VIL** | - | - | **0.8 V** | **VCC = 3 V to 3.6 V** | 5 / 4 / 4 / 4 / none |
| VIH at other supplies | 0.65 × VCC; 1.7 V; 0.7 × VCC | - | - | 1.65 to 1.95 V; 2.3 to 2.7 V; 4.5 to 5.5 V | 5 / 4 / 4 / 4 / none |
| VIL at other supplies | - | - | 0.35 × VCC; 0.7 V; 0.3 × VCC | 1.65 to 1.95 V; 2.3 to 2.7 V; 4.5 to 5.5 V | 5 / 4 / 4 / 4 / none |
| Input voltage, recommended | 0 V | - | 5.5 V | any VCC | 5 / 4 / 4 / 4 / 3 |
| Output voltage, recommended | 0 V | - | VCC | | 5 / 4 / 4 / 4 / 3 |
| IOH, recommended | - | - | −16 mA and −24 mA (two rows) | VCC = 3 V | 5 / 4 / 4 / 4 / 3 |
| IOL, recommended | - | - | 16 mA and 24 mA (two rows) | VCC = 3 V | 5 / 5 / 5 / 5 / 3 |
| **Δt/Δv, "Input transition rise or fall rate"** | - | - | **10 ns/V** | **VCC = 3.3 V ± 0.3 V** | 5 / 5 / 5 / 5 / no row |
| Δt/Δv at other supplies | - | - | 20 ns/V (1.8 V, 2.5 V); at 5 V: 5 ns/V (1G08, 1G02), 10 ns/V (1G11, 1G175) | | 5 / 5 / 5 / 5 / no row |
| Operating free-air temperature | −40 °C | - | 125 °C | 1G11 "BGA package": 85 °C | 5 / 5 / 5 / 5 / 3 |
| VOH | VCC − 0.1 V | - | - | IOH = −100 µA. 1G08 prints VCC − 0.15 V in its −40 to 125 °C column | 6 / 5 / 5 / 5 / 4 |
| **VOH** | **2.4 V** | - | - | **IOH = −16 mA, VCC = 3 V** | 6 / 5 / 5 / 5 / 4 |
| **VOH** | **2.3 V** | - | - | **IOH = −24 mA, VCC = 3 V** | 6 / 5 / 5 / 5 / 4 |
| VOL | - | - | 0.1 V | IOL = 100 µA | 6 / 5 / 5 / 5 / 4 |
| **VOL** | - | - | **0.4 V** | **IOL = 16 mA, VCC = 3 V** | 6 / 5 / 5 / 5 / 4 |
| **VOL** | - | - | **0.55 V** | **IOL = 24 mA, VCC = 3 V**. SN74LVC3G14: 0.55 V in the −40 to 85 °C column, **0.75 V** in the −40 to 125 °C column | 6 / 5 / 5 / 5 / 4 |
| Input leakage II | - | - | ±5 µA (1G08, 1G02, 1G11, 3G14); ±1 µA (1G175) | VI = 5.5 V or GND, VCC = 0 to 5.5 V | 6 / 5 / 5 / 5 / 4 |
| Ioff | - | - | ±10 µA | VI or VO = 5.5 V, VCC = 0 | 6 / 5 / 5 / 5 / 4 |
| ICC | - | - | 10 µA | VI = 5.5 V or GND, IO = 0 | 6 / 5 / 5 / 5 / 4 |
| ΔICC | - | - | 500 µA | "One input at VCC – 0.6V, Other inputs at VCC or GND", VCC = 3 V to 5.5 V | 6 / 5 / 5 / 5 / 4 |
| Input capacitance Ci | - | 4 pF (1G08, 1G02); 3.5 pF (1G11); 3 pF (1G175); 4.5 pF (3G14) | - | VCC = 3.3 V | 6 / 6 / 5 / 5 / 4 |
| RθJA, DBV package | - | 357.1 °C/W (1G08, 1G02; 5 pins); 225.5 °C/W (1G11, 1G175; 6 pins) | - | values changed in the 2026 revisions | 5 / 5 / 5 / 5 / - |
| θJA, DCU package (3G14) | - | 227 °C/W | - | JESD 51-7 | 2 |
| ESD, HBM / CDM | - | - | 2000 V / 1000 V | | 4 / 4 / 4 / 4 / 1 |

- VOH and VOL at 16 mA and 24 mA are given at **VCC = 3 V only**; there is no row at 3.3 V or 3.6 V, and no row
  between 100 µA and 16 mA at 3 V.
- Typical output curve: only the SN74LVC1G11 sheet has one (Fig. 5-1, "Output Current Drive vs HIGH-level Output
  Voltage", "TA = 25°C, VCC = 3 V, VIH = 3 V, VIL = 0 V, All Outputs Switching", p.7, graph, vector data): IOH = 0 at
  VOH = 3.0 V; −8.5 mA at 2.8 V; −16.4 mA at 2.6 V; −20 mA at 2.5 V; −23.6 mA at 2.4 V; −35 mA at 2.0 V; −44.5 mA
  at 1.5 V; −49 mA at 1.0 V; −52 mA at 0 V. No low-side (VOL) curve in any of the five sheets.

**Propagation delay at VCC = 3.3 V ± 0.3 V** (input tr/tf ≤ 2.5 ns, VM = 1.5 V; the "50 pF" rows use CL = 50 pF with
RL = 500 Ω, the "15 pF" rows CL = 15 pF with RL = 1 MΩ):

| Part, path | Min | Max, −40 to 85 °C | Max, −40 to 125 °C | Load | Page |
|---|---|---|---|---|---|
| 1G08, A or B → Y | 0.8 ns | 3.6 ns | - | 15 pF | 6 |
| 1G08, A or B → Y | 1 ns | 4.5 ns | 6 ns | 50 pF | 7 |
| 1G02, A or B → Y | 0.8 ns | 3.6 ns | - | 15 pF | 6 |
| 1G02, A or B → Y | 1 ns | 4.5 ns | 5 ns | 50 pF | 6 |
| 1G11, A, B or C → Y | 1.2 ns | 4.1 ns | - | 15 pF | 6 |
| 1G11, A, B or C → Y | 1.3 ns | 4.9 ns | 6.2 ns | 50 pF | 6 |
| 1G175, CLK → Q | 1.4 ns | 4.6 ns | - | 15 pF | 6 |
| 1G175, CLK → Q | 1.6 ns | 5.7 ns | 6.7 ns | 50 pF | 6, 7 |
| 1G175, CLR → Q | 1.2 ns | 4.3 ns | - | 15 pF | 6 |
| 1G175, CLR → Q | 1.5 ns | 5.8 ns | 6.8 ns | 50 pF | 6, 7 |
| 3G14, A → Y | 2.3 ns | 5.4 ns | 5.9 ns | 50 pF | 4, 5 |

### 12.3 Overvoltage tolerance, clamp diodes, input and output rules (verbatim)

- Front page of each: "Inputs accept voltages to 5.5V".
- "The SN74LVC1G08 includes over-voltage tolerant inputs. The input pins support high-state input voltages larger
  than the supply voltage by utilizing an input protection circuit that does not include a standard positive clamp
  diode." (1G08 p.11; the same sentence with the part name changed: 1G02 p.11, 1G11 p.10, 1G175 p.11.)
- "the inputs and outputs to this device have negative clamping diodes only." (1G08 p.10, 1G02 p.10, 1G11 p.9,
  1G175 p.10.)
- The SN74LVC3G14 sheet (2013 format) has no such section. It gives "Inputs Accept Voltages to 5.5 V" (p.1), VI
  absolute maximum 6.5 V and recommended 0 to 5.5 V independent of VCC, and a clamp-current rating only for
  VI < 0 (p.2-3).
- Outputs are different: recommended VO is 0 to VCC and the absolute maximum for a driving output is VCC + 0.5 V;
  6.5 V applies only in the "high-impedance or power-off state". The application sections of three sheets
  nevertheless say "Inputs and outputs are overvoltage tolerant and can therefore go as high as 5.5V at any valid
  VCC." (1G08 p.13, 1G11 p.12, 1G175 p.13).
- Partial power down: "This device includes circuitry to disable all outputs when the supply pin is held at 0V.
  When disabled, the outputs neither source nor sink current, regardless of the input voltages." (1G08 p.10 and
  the same paragraph in 1G02, 1G11, 1G175.)
- Slow or floating inputs: "Standard CMOS inputs require that input signals transition between valid logic states
  quickly, as defined by the input transition time or rate in the Recommended Operating Conditions table. Failing
  to meet this specification results in excessive power consumption and can cause oscillations." and "Do not leave
  standard CMOS inputs floating at any time during operation. ... a 10kΩ resistor, however, is recommended and
  typically meets all requirements." (1G08 p.10; same in 1G02, 1G11, 1G175.) SN74LVC3G14 p.3: "All unused inputs
  of the device must be held at VCC or GND to ensure proper device operation."
- Output current: "the outputs of this device are capable of driving larger currents than the device can sustain
  without being damaged. Limit the output power of the device to avoid damage due to overcurrent." (1G08 p.10.)
  The application sections say "Load currents not exceeding ±50mA" (1G08 p.13, 1G11 p.12, 1G175 p.14), while the
  recommended-conditions tables stop at ±24 mA for VCC = 3 V.
- Capacitive load: "can drive a load with a total capacitance less than or equal to 50pF while still meeting all
  of the data sheet specifications. Larger capacitive loads can be applied; however, TI recommends adding a series
  resistor between the output and capacitor to prevent excessive current." (1G08 p.12; the same statement is in
  1G175 p.13.)
- Negative input voltage, absolute-maximum footnote: "The input and output negative-voltage ratings may be
  exceeded if the input and output current ratings are observed." (1G08 p.4, 1G02 p.4.) The 1G11, 1G175 and 3G14
  sheets word it "The input negative-voltage and output voltage ratings can be exceeded if the input and output
  current ratings are observed." (p.4, p.4, p.2; the 3G14 has "may be exceeded").

### 12.4 SN74LVC3G14 Schmitt-trigger thresholds (SCES367J p.4)

The −40 to 85 °C and −40 to 125 °C columns are identical for these rows. There are no typical values.

| VCC | VT+ min | VT+ max | VT− min | VT− max | ΔVT (VT+ − VT−) min | ΔVT max |
|---|---|---|---|---|---|---|
| 1.65 V | 0.7 V | 1.4 V | 0.3 V | 0.7 V | 0.3 V | 0.8 V |
| 2.3 V | 1 V | 1.7 V | 0.4 V | 1 V | 0.4 V | 0.9 V |
| **3 V** | **1.3 V** | **2.2 V** | **0.6 V** | **1.3 V** | **0.4 V** | **1.1 V** |
| 4.5 V | 1.9 V | 3.1 V | 1.1 V | 2 V | 0.6 V | 1.3 V |
| 5.5 V | 2.2 V | 3.7 V | 1.4 V | 2.5 V | 0.7 V | 1.4 V |

- No row at 3.3 V or 3.6 V; the nearest rows are 3 V and 4.5 V.
- The sheet has no VIH/VIL rows and no Δt/Δv (input edge rate) limit. Delays are specified with input
  tr/tf ≤ 2.5 ns.
- For comparison only (different maker): Nexperia 74LVC3G14, "Rev. 18 — 1 May 2024"
  (https://assets.nexperia.com/documents/data-sheet/74LVC3G14.pdf), VCC = 3.0 V, p.5-6: VT+ 1.30 / 1.76 typ / 2.20 V
  (2.40 V max over −40 to +125 °C); VT− 0.60 / 1.04 typ / 1.50 V (1.70 V); VH 0.40 / 0.73 typ / 1.20 V (1.40 V).
  Nexperia's VT− maximum is 0.2 V higher than TI's.

### 12.5 SN74LVC1G175 flip-flop timing and power-up (SCES560H)

Function table (p.11): CLR H, CLK ↑, D L → Q L; CLR H, CLK ↑, D H → Q H; CLR H, CLK "H or L", D X → Q0; CLR L, CLK X,
D X → Q L. Description (p.1): "When CLR is LOW, the Q is forced into the LOW state, regardless of the clock edge
or data on D."

Timing requirements (p.6); all are minimums except fclock:

| Parameter | VCC = 3.3 V ± 0.3 V, −40 to 85 °C | VCC = 3.3 V ± 0.3 V, −40 to 125 °C | VCC = 5 V ± 0.5 V (85 °C / 125 °C) | VCC = 2.5 V ± 0.2 V (85 °C / 125 °C) |
|---|---|---|---|---|
| fclock (maximum) | 150 MHz | 150 MHz | 175 MHz | 125 MHz |
| **tw, CLR low** | **2.8 ns** | **2.8 ns** | 2.5 ns | 3 ns |
| tw, CLK high or low | 2.8 ns | 2.8 ns | 2.5 ns | 3 ns |
| **tsu, Data before CLK↑** | **2 ns** | **2 ns** | 1.5 ns | 2.5 ns |
| **tsu, "CLR inactive" before CLK↑** (the recovery time) | **0.5 ns** | **0.7 ns** | 0.5 / 0.7 ns | 0 / 0.5 ns |
| **th, "data after CLK↑"** | **0.5 ns** | **0.7 ns** | 0.5 / 0.7 ns | 0 / 0.5 ns |

- There is no separate CLR removal (hold) time; "CLR inactive" setup before CLK↑ is the only CLR-to-clock number.
- **Power-up state: not stated.** The function table has no power-up row and no sentence says what Q is after VCC
  is applied. The only supply-related statements are the Ioff paragraph (12.3) and "Data retention only" VCC
  1.5 V min (p.4).
- For comparison only (different maker): Nexperia 74LVC1G175, "Rev. 11 — 15 August 2023"
  (https://assets.nexperia.com/documents/data-sheet/74LVC1G175.pdf), VCC = 3.0 V to 3.6 V,
  p.7-8, all minimums: tW CP 2.7 ns; tW MR LOW 2.7 ns; trec (MR to CP recovery) 1.2 ns; tsu D to CP 1.3 ns; th D to CP
  **1.2 ns**; fmax 175 MHz. Nexperia's hold and recovery times are longer than TI's.

---

## 13. Indicator LEDs (LCSC C12624, C2286, C2287) and 1N4148W (C81598)

Source for all four: the maker's sheet as hosted by JLCPCB, opened from the public part page (the file link
itself is a temporary signed URL, so the part page is cited).

### 13.1 Hubei KENTO 0603 LEDs

| LCSC | JLCPCB page title | Part page | Sheet header | Revision |
|---|---|---|---|---|
| C12624 | "KT-0603G \| Hubei KENTO Elec" | https://jlcpcb.com/partdetail/C12624 | "0603-0.6 翠绿" (green), "Specification for approval" | "A.0", issue date 2018-12-06, 11 pages |
| C2286 | "KT-0603R \| Hubei KENTO Elec" | https://jlcpcb.com/partdetail/C2286 | "(0603-0.6 红光)" (red) | "A.0", issue date 2018-12-06, 11 pages |
| C2287 | "KT-0603Y \| Hubei KENTO Elec" | https://jlcpcb.com/partdetail/C2287 | "CITAYL(0603-0.6 黄光)" (yellow) | "A.0", issue date 2018-12-06, 11 pages |

The sheets are headed with the color and package only; the names KT-0603G / R / Y appear on the JLCPCB pages, not
in the sheets. All values "Ta=25℃".

| Parameter | Green (C12624) | Red (C2286) | Yellow (C2287) | Page |
|---|---|---|---|---|
| **VF min / max and its test current** | **2.6 V / 3.1 V at IF = 5 mA** | **1.8 V / 2.4 V at IF = 20 mA** | **1.8 V / 2.4 V at IF = 10 mA** | 3 |
| VF typ | not given | not given | not given | 3 |
| VF bins | 2.6 to 3.1 V in 0.1 V steps (VM to VQ), "± 0.05V", at 5 mA | 1.8 to 2.4 V in 0.1 V steps (VE to VJ), "± 0.05V", at 20 mA | 1.8 to 2.4 V in 0.1 V steps (VE to VJ), "± 0.05V"; the bin table says "IF = 20mA" although the VF row on p.3 says "IF = 10mA" | 4 |
| Absolute maximum DC forward current IF | 30 mA | 25 mA | 25 mA | 3 |
| Absolute maximum peak current IFP | 60 mA (1/10 duty, 0.1 ms) | 60 mA | 60 mA | 3 |
| Absolute maximum reverse voltage VR | 5 V | 5 V | 5 V | 3 |
| Absolute maximum power dissipation Pd | 100 mW | 40 mW | 40 mW | 3 |
| Reverse current IR max | 5 µA at VR = 5 V | 5 µA at VR = 5 V | 5 µA at VR = 5 V | 3 |
| Luminous intensity min / max | 210 / 430 mcd at 5 mA | 145 / 300 mcd at 20 mA | 70 / 175 mcd at 20 mA | 3 |
| Dominant wavelength min / max | 513 / 528 nm at 5 mA | 615 / 630 nm at 20 mA | 584 / 594 nm at 20 mA | 3 |
| Operating temperature | −40 to +85 °C | −40 to +85 °C | −40 to +85 °C | 3 |
| ESD rating | cell left blank | cell left blank | cell left blank | 3 |

"Forward Current VS. Forward Voltag (Ta=25℃)" typical curve, p.5 (graph, read from the embedded image, about
±0.02 V). The curves start at about 1 mA:

| IF | Green | Red | Yellow |
|---|---|---|---|
| 1 mA | 2.38 V | 1.86 V | 1.87 V |
| 2 mA | 2.44 V | 1.875 V | 1.88 V |
| 5 mA | 2.64 V | 1.94 V | 1.93 V |
| 10 mA | 2.85 V | 2.00 V | 1.965 V |
| 20 mA | 3.06 V | 2.08 V | 2.01 V |
| 30 mA | 3.17 V | 2.14 V | 2.02 V |

- The green part's guaranteed VF window (2.6 to 3.1 V) is at 5 mA; there is no limit at 20 mA, only the typical
  curve above.
- "Maximum Forward Current VS. Ambient temperature", p.5 (graph): green 30 mA up to 25 °C falling to about 7 mA
  at 85 °C; red 25 mA up to 25 °C falling to about 7 mA at 85 °C.
- "Relative Intensity VS. Forward Current", p.5 (graph), relative to 20 mA = 1, at 1 / 2 / 5 / 10 mA: green
  0.13 / 0.20 / 0.41 / 0.65; red 0.07 / 0.12 / 0.28 / 0.55; yellow 0.07 / 0.12 / 0.31 / 0.59.

### 13.2 1N4148W (C81598)

- **Maker on the sheet:** "SEMTECH ELECTRONICS LTD." (JLCPCB page title: "1N4148W | ST(Semtech)"; part page
  https://jlcpcb.com/partdetail/C81598). The sheet is not from STMicroelectronics.
- **Revision:** "Dated: 20/09/2016 Rev: 05", 3 pages. Package SOD-123, marking code "W1", pin 1 cathode, pin 2 anode.

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| Peak reverse voltage VRM (absolute maximum) | - | - | 100 V | | 1 |
| Reverse voltage VR (absolute maximum) | - | - | 75 V | | 1 |
| Average rectified forward current IF(AV) (absolute maximum) | - | - | 150 mA | | 1 |
| **Non-repetitive peak forward surge current IFSM** | - | - | 0.5 A / 1 A / 4 A | t = 1 s / 1 ms / 1 µs | 1 |
| Power dissipation Ptot | - | - | 400 mW | flat to 25 °C, falling to 0 at 150 °C (graph, p.2) | 1, 2 |
| Thermal resistance junction to ambient | - | 312 °C/W | - | | 1 |
| Junction temperature | - | - | 150 °C | | 1 |
| Reverse breakdown voltage V(BR)R | 75 V | - | - | IR = 1 µA | 1 |
| **Forward voltage VF** | - | - | 0.715 V | IF = 1 mA | 1 |
| **VF** | - | - | 0.855 V | IF = 10 mA | 1 |
| VF | - | - | 1 V | IF = 50 mA | 1 |
| VF | - | - | 1.25 V | IF = 150 mA | 1 |
| **Peak reverse current IR** | - | - | 25 nA | VR = 20 V | 1 |
| IR | - | - | 1 µA | VR = 75 V | 1 |
| IR | - | - | 30 µA | VR = 25 V, TJ = 150 °C | 1 |
| IR | - | - | 50 µA | VR = 75 V, TJ = 150 °C | 1 |
| Total capacitance CT | - | - | 2 pF | VR = 0 V, f = 1 MHz | 1 |
| Reverse recovery time trr | - | - | 4 ns | IF = 10 mA, Irr = 1 mA, VR = 6 V, RL = 100 Ω | 1 |

- All limits are 25 °C values except the two 150 °C leakage rows. No typical VF is tabulated.
- "Leakage current vs. junction temperature", "VR=20V", p.2 (graph, a straight line on a log axis, read from a
  300 dpi render, about ±15 %): 7 nA at 25 °C, 30 nA at 50 °C, 0.23 µA at 85 °C, 0.56 µA at 100 °C, 2.4 µA at
  125 °C, reaching the top of the plot (10 µA) near 148 °C.
- "Forward characteristics", p.2 (graph, read from a 300 dpi render, about ±0.02 V). The y-axis decade labels are
  printed "10^3, 10^2, 10, 1, 10^-2, 10^-1" from top to bottom; the reading assumes evenly spaced decades from
  10^3 down to 10^-2 mA.

  | IF | "Tj=25 °C" curve | "Tj=100 °C" curve |
  |---|---|---|
  | 0.1 mA | 0.56 V | 0.40 V |
  | 1 mA | 0.71 V | 0.58 V |
  | 5 mA | 0.82 V | 0.71 V |
  | 10 mA | 0.87 V | 0.78 V |
  | 50 mA | 1.03 V | 0.97 V |
  | 100 mA | 1.13 V | 1.07 V |

  The 25 °C curve sits on or slightly above the table maxima (0.715 V at 1 mA, 0.855 V at 10 mA, 1 V at 50 mA), so
  it does not behave like a typical-device curve.

---

## 14. Things in these data sheets a board designer could trip over

Each item states what a data sheet says or leaves out, with its page. Details are in the section named.

1. **74LVC1G123 (section 1):** a rising edge on CLR is itself a trigger when A is LOW and B is HIGH (function
   table row 6, p.4; Fig. 8 and 9, p.12). B and CLR rising together is not covered: no function-table row (p.4)
   and no CLR-to-B setup, recovery or removal time (p.8-10).
2. **74LVC1G123:** tW = K × REXT × CEXT with K = 1 is stated only for "CEXT > 10 nF" (note [3], p.10). Typical K
   at 3.3 V and 10 kΩ is 1.06 at 1 nF and 1.21 at 100 pF (Fig. 16, p.15). No tW row has a minimum; the maximum is
   1.8 µs against 1.2 µs typical at 100 pF (p.9). Nothing is given versus temperature.
3. **74LVC1G123:** the Schmitt inputs still carry Δt/ΔV max 1 ms/V (p.5). Nexperia gives no leakage for the
   REXT/CEXT pin; TI's SN74LVC1G123 gives ±0.25 µA (TI p.5-6). Power-up is covered only by the bullet
   "Power-on-reset on outputs" (p.1).
4. **UCC27517 (section 2):** the UVLO turn-on threshold is up to 4.65 V over −40 to 140 °C, above the 4.5 V
   recommended minimum VDD (p.5-6).
5. **UCC27517:** input thresholds are one-sided and given at VDD = 12 V: VIN_H typ 2.2 V, max 2.4 V, no minimum;
   VIN_L min 1.0 V, typ 1.2 V, no maximum (p.6). OUT is "held LOW" during UVLO (p.13), but nothing is specified
   for VDD = 0 V.
6. **6N137-L (section 3):** the guaranteed LED threshold ITH max (5 mA) equals the recommended minimum drive IFH
   (5 mA) (p.6-8); delay limits are at IF = 7.5 mA, RL = 350 Ω (p.9).
7. **6N137-L:** VCC is specified in two windows only, 2.7 to 3.6 V and 4.5 to 5.5 V (p.6), and no output state
   is stated while VCC ramps. Rev. C (the file on Lite-On's own site) prints ICCH in "uA"; Rev. D and E print mA.
8. **BSS138P (section 4):** VGS(th) min 0.9 V is a 25 °C value. The minimum curve falls to 0.71 V at 85 °C and
   0.56 V at 125 °C (Fig. 12, p.8), and at 25 °C it already passes 1 µA at VGS = 0.53 V (Fig. 7, p.7). RDSon is
   guaranteed at VGS = 5 V and 10 V only (p.6).
9. **2N7002, C8545 (section 5):** threshold up to 2.5 V, and RDS(on) guaranteed at VGS = 5 V and 10 V only (p.2);
   the typical curve leaves its 6 Ω scale near VGS = 3 V (p.3). IDSS 80 nA has no hot row, and capacitance and
   switching rows are marked "These parameters have no way to verify." (p.2). RDS(on) maxima differ between
   revisions of the maker's sheet, and other makers' 2N7002 differ again (onsemi: IDSS 500 µA at 125 °C).
10. **RP2350 (section 6):** GPIO26 to GPIO29 are "Standard" pads, not fault tolerant: absolute maximum
    IOVDD + 0.5 V (RP p.1336; P2 p.15). The 5.5 V rating of the other GPIO pads needs IOVDD present; with
    IOVDD = 0 V it is 3.63 V (RP p.1336).
11. **RP2350:** erratum E9 (A2 stepping only): with the input enabled, a pad between VIL and VIH sources about
    120 µA and sits near 2.2 V; an external pull-down has to be 8.2 kΩ or less (RP p.1359-1361). PCN 32 says old
    and new Pico 2 units are both in the channel (PCN p.4-5).
12. **RP2350:** pads reset to input buffer off, pull-down on, isolation latched, function NULL (RP p.554-555,
    706). VOH min 2.62 V and VOL max 0.5 V are defined at the selected drive strength and "are not hard limits"
    (RP p.1337, 1340). No time from power-up or RUN release to user code is given.
13. **Pico 2:** 3V3_EN is pulled to VSYS, not to 3.3 V; the 3V3 pin is recommended for less than 300 mA (P2
    p.10). The regulator's soft-start (typ 0.65 ms, max 1 ms) appears only in Richtek's sheet (RT p.4).
14. **Chipanalog isolators (section 7):** with its own side's supply below UVLO an output is "Undetermined"
    (374x p.19, 372x p.18). "A strongly driven input signal can weakly power the floating VDD through an internal
    protection diode and cause undetermined output." (same pages).
15. **Chipanalog:** tDO is 8 typ / 12 max in both sheets but printed in µs for the 374x and ns for the 372x (p.14
    each). Pin 7 is NC on CA-IS3740 and ENA on CA-IS3741 (374x p.5). A CA-IS3740H with its inputs low draws 6.4
    typ / 9.5 max mA on side A, against 1.3 / 2.1 mA with inputs high (374x p.11-12).
16. **DAC8551 (section 8):** VIH min is 0.7 × VDD (3.5 V at VDD = 5 V) and VIL max 0.3 × VDD; before Revision D
    the sheet said 2.4 V and 0.8 V (p.2, 6).
17. **REF3025 (section 9):** the ordered part is in the REF30 column, which has no stable output-capacitor range
    (the 0.1 to 22 µF row is REF30E only; p.2, 7, 9). The text disagrees with itself on the input bypass (0.1 µF,
    p.23; "greater than 0.47µF", p.25) and on dropout (1 mV, p.19; 50 mV, p.25).
18. **OPA197 (section 10):** swing limits (25 / 125 / 500 mV from a rail at no load / 10 kΩ / 2 kΩ) are 25 °C
    values with the load returned to mid-supply (p.8, 10). No offset or CMRR limit is given for common-mode
    voltages between (V+) − 3.5 V and (V+) − 1.5 V (p.7, 9, 24). Minimum supply is 4.5 V (p.5, 26).
19. **EL357N(A) (section 11):** CTR 80 to 160 % is guaranteed only at IF = 5 mA, VCE = 5 V, 25 °C (p.3). The
    typical curve gives 0.45× at 1 mA and 0.27× at 0.5 mA (Fig. 3, p.4), and at 1 mA a further 0.55× at 85 °C
    (Fig. 4, p.4). 0.3 mA is off every graph.
20. **EL357N(A):** VCE(sat) max 0.2 V is at IF = 20 mA, IC = 1 mA, and tr, tf max 18 µs are at RL = 100 Ω (p.3).
    Typical TOFF at IF = 16 mA is 27 µs at 1 kΩ, 54 µs at 4.7 kΩ and 88 µs at 10 kΩ (Fig. 8, p.5). "The device is
    not designed for reverse operation" (p.3).
21. **TI single-gate logic (section 12):** SN74LVC1G08, 1G02, 1G11 and 1G175 inputs have an edge-rate limit of
    10 ns/V at 3.3 V (p.5 of each); the SN74LVC3G14 has none. VOH and VOL at 16 and 24 mA are given at VCC = 3 V
    only, and SN74LVC3G14 VOL at 24 mA is 0.75 V in the −40 to 125 °C column (3G14 p.4).
22. **SN74LVC3G14:** thresholds have no typical values and no 3.3 V row; at 3 V, VT+ is 1.3 to 2.2 V and VT− is
    0.6 to 1.3 V (p.4).
23. **SN74LVC1G175:** the power-up state of Q is not stated. TI asks for 0.5 / 0.7 ns of CLR-inactive setup and
    data hold at 3.3 V (p.6); Nexperia's 74LVC1G175 asks for 1.2 ns of each (Nexperia p.7-8).
24. **TI LVC outputs:** inputs take 5.5 V at any VCC, but a driving output is limited to VCC + 0.5 V (1G08 p.4-5),
    although the application text says outputs too can go "as high as 5.5V" (1G08 p.13).
25. **KENTO LEDs (section 13):** the green part's VF 2.6 to 3.1 V is specified at IF = 5 mA, not 20 mA (p.3);
    the typical curve reads 3.06 V at 20 mA (p.5). The yellow part's VF test current is 10 mA on p.3 and 20 mA
    in its bin table (p.4).
26. **1N4148W, C81598 (section 13):** the sheet is from SEMTECH ELECTRONICS LTD., not STMicroelectronics (p.1).
    Its "Tj=25 °C" forward curve sits on the table maxima (0.71 V at 1 mA, 0.87 V at 10 mA; p.2).

Numbers I am least sure of: every value marked (graph) is a reading of a typical curve; the Raspberry Pi news
post quotes in 6.4 came through a text-fetch tool and were not checked against a rendered page; the 2N7002
revisions are distributor-hosted copies because the maker's own site was not reached; and the 0.19 figure for
EL357N CTR at 0.3 mA in 11.3 is my extrapolation, not data-sheet data.
