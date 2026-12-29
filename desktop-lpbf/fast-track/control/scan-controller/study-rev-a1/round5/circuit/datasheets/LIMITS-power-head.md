# Part A: maker's limits for the parts on the board (power and head side)

Numbers copied from the makers' documents, fetched 2026-12-25. Page numbers are PDF page numbers of the
file named in each entry (for TI the printed page number is the same). "n/s" means the document gives no
value in that column. Nothing here is a judgment; where a number is from memory it says so.

PDFs were read from `/tmp/ds2/<name>/` and are not in the repo (third-party publisher files).

---

## A1. TI LM5164 (LM5164DDAR, LCSC C477928)

- Maker: Texas Instruments
- Part: LM5164, DDA package (SO PowerPAD, 8 pins); orderable LM5164DDAR
- URL: https://www.ti.com/lit/ds/symlink/lm5164.pdf
- Document: SNVSAU4D, "LM5164 100V Input, 1A Synchronous Buck DC/DC Converter With Ultra-low IQ",
  September 2018, revised February 2026 (Rev. D), 38 pages

### Pinout (p. 3, Table 4-1)

| Pin | Name | Type | Maker's description (shortened) |
|---|---|---|---|
| 1 | GND | G | Ground connection for internal circuits |
| 2 | VIN | P/I | Supply input to the high-side MOSFET and internal bias regulator |
| 3 | EN/UVLO | I | Precision enable and UVLO programming pin (see thresholds below) |
| 4 | RON | I | On-time programming pin; a resistor from this pin to GND sets the on-time |
| 5 | FB | I | Feedback input of the voltage regulation comparator |
| 6 | PGOOD | O | Open-drain power-good; pull up through 10 kΩ to 100 kΩ |
| 7 | BST | P/I | Bootstrap gate-drive supply; "Required to connect a high-quality 2.2nF 50V X7R ceramic capacitor between BST and SW" |
| 8 | SW | P | Switching node |
| EP | EP | - | "Exposed pad of the package. No internal electrical connection. Connect the EP to the GND pin and connect to a large copper plane" |

### Absolute maximum ratings (p. 4, section 5.1; TJ -40 °C to +150 °C)

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| VIN to GND | -0.3 V | | 100 V | | 4 |
| EN (EN/UVLO) to GND | -0.3 V | | 100 V | | 4 |
| FB to GND | -0.3 V | | 5.5 V | | 4 |
| RON to GND | -0.3 V | | 5.5 V | | 4 |
| External BST-to-SW capacitance | 1.5 nF | | 2.5 nF | listed inside the absolute-maximum table ("Bootstrap capacitor") | 4 |
| BST to GND | -0.3 V | | 105.5 V | | 4 |
| BST to SW | -0.3 V | | 5.5 V | | 4 |
| SW to GND | -1.5 V | | 100 V | | 4 |
| SW to GND, 20 ns transient | -3 V | | n/s | | 4 |
| PGOOD to GND | -0.3 V | | 14 V | | 4 |
| Operating junction temperature | -40 °C | | 150 °C | | 4 |
| ESD HBM / CDM | | | ±2000 V / ±500 V | JS-001 / JESD22-C101 | 4 |

### Recommended operating conditions (p. 4, section 5.3)

| Parameter | Min | Nom | Max | Conditions | Page |
|---|---|---|---|---|---|
| VIN | 6 V | | 100 V | | 4 |
| VSW | | | 100 V | | 4 |
| VEN/UVLO | | | 100 V | | 4 |
| ILOAD | | 1 A | 1.25 A | | 4 |
| FSW | | | 1000 kHz | | 4 |
| CBST (external BST to SW) | | 2.2 nF | | | 4 |
| tON programmable on-time | 50 ns | | 10000 ns | | 4 |

### Thermal (p. 5, section 5.4, DDA package)

| Parameter | Value | Page |
|---|---|---|
| RθJA | 43.4 °C/W | 5 |
| RθJC(top) | 59.5 °C/W | 5 |
| RθJB | 16.1 °C/W | 5 |
| ΨJT | 4.0 °C/W | 5 |
| ΨJB | 16.3 °C/W | 5 |
| RθJC(bot) | 3.9 °C/W | 5 |

### Electrical characteristics (pp. 5-6, section 5.5)

Header conditions, verbatim: "Typical values correspond to TJ = 25°C. Minimum and maximum limits apply over
the full –40°C to 150°C junction temperature range unless otherwise indicated. VIN = 24V and VEN/UVLO = 2V
unless otherwise stated."

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| IQ-SHUTDOWN, VIN shutdown current | | 3 µA | 15 µA | VEN = 0 V | 5 |
| IQ-SLEEP1, VIN sleep current | | 10.5 µA | 25 µA | VEN = 2.5 V, VFB = 1.5 V | 5 |
| IQ-ACTIVE, VIN active current | | 600 µA | 880 µA | VEN = 2.5 V | 5 |
| VSD-RISING, shutdown threshold | | n/s | 1.1 V | EN/UVLO rising (the 1.1 is printed in the MAX column) | 5 |
| VSD-FALLING, shutdown threshold | 0.45 V | | | EN/UVLO falling | 5 |
| VEN-RISING, enable threshold | 1.45 V | 1.5 V | 1.55 V | EN/UVLO rising | 5 |
| VEN-FALLING, enable threshold | 1.35 V | 1.4 V | 1.44 V | EN/UVLO falling | 5 |
| Enable hysteresis | | 0.1 V (1.5 - 1.4, computed from the two typ rows; no separate row) | | | 5 |
| VREF, FB regulation voltage | 1.181 V | 1.2 V | 1.218 V | VFB falling | 5 |
| tON1 | | 5000 ns | | VIN = 6 V, RRON = 75 kΩ | 5 |
| tON2 | | 1650 ns | | VIN = 6 V, RRON = 25 kΩ (Rev. C changed this from 650 ns, p. 27) | 5 |
| tON3 | | 2550 ns | | VIN = 12 V, RRON = 75 kΩ | 5 |
| tON4 | | 830 ns | | VIN = 12 V, RRON = 25 kΩ | 5 |
| VPG-UTH, FB upper threshold for PGOOD | 1.105 V | 1.14 V | 1.175 V | VFB rising | 5 |
| VPG-LTH, FB lower threshold for PGOOD | 1.055 V | 1.08 V | 1.1 V | VFB falling | 5 |
| VPG-HYS | | 60 mV | | VFB falling | 5 |
| RPG, PGOOD pulldown resistance | | 30 Ω | | VFB = 1 V (the text on p. 14 says "an internal 25Ω PGOOD switch") | 5, 14 |
| VBST-UV, gate drive UVLO | | 2.7 V | 3.4 V | VBST rising | 5 |
| RDSON-HS | | 0.725 Ω | | ISW = -100 mA | 5 |
| RDSON-LS | | 0.33 Ω | | ISW = 100 mA (p. 1 says 0.34 Ω) | 5 |
| tSS, internal soft-start time | 1.75 ms | 3 ms | 4.75 ms | | 6 |
| IPEAK1, peak current limit (high side) | 1.25 A | 1.5 A | 1.75 A | | 6 |
| IPEAK2, peak current limit (low side) | 1.25 A | 1.5 A | 1.75 A | | 6 |
| IDELTA-ILIM, min(IPEAK1, IPEAK2) minus IVALLEY | 200 mA | 300 mA | | | 6 |
| IVALLEY, valley current limit | 0.95 A | 1.2 A | 1.4 A | | 6 |
| TSD, thermal shutdown | | 175 °C | | TJ rising | 6 |
| TSD-HYS | | 10 °C | | restart at 165 °C; "non-latching protection, so the device cycles into and out of thermal shutdown if the fault persists" | 6, 14 |

### EN/UVLO behavior (pp. 3, 13-14)

- Pin table (p. 3): "If the EN/UVLO voltage is below 1.1V, the converter is in shutdown mode with all
  functions disabled. If the UVLO voltage is greater than 1.1V and below 1.5V, the converter is in standby
  mode with the internal VCC regulator operational and no switching. If the EN/UVLO voltage is above 1.5V,
  the start-up sequence begins."
- Divider equations (p. 14): VIN(on) = 1.5 V × (1 + RUV1/RUV2) (eq. 13); VIN(off) = 1.4 V × (1 + RUV1/RUV2)
  (eq. 14). "TI recommends selecting RUV1 in the range of 1 MΩ for most applications."
- "If EN/UVLO is directly connected to VIN, the regulator begins switching as soon as the internal bias
  rails are active." (p. 14)
- No EN/UVLO hysteresis current source is described; hysteresis is the fixed 1.5 V / 1.4 V pair.

### On-time and switching frequency (pp. 10, 12, 17)

| Equation | As printed | Page |
|---|---|---|
| (1) | FSW (kHz) = VOUT (V) × 2500 / RRON (kΩ) | 10 |
| (11) | tON (µs) = RRON (kΩ) / (VIN (V) × 2.5) | 12 |
| (12), (15) | RRON (kΩ) = VOUT (V) × 2500 / FSW (kHz) | 12, 17 |
| (16) | DMIN = tON(min) × FSW | 17 |
| (17) | VIN(max) = VOUT / (tON(min) × FSW) | 17 |

- "Select RRON for a minimum on-time (at maximum VIN) greater than 50ns for proper operation. In addition
  to this minimum on-time, the maximum frequency for this device is limited to 1MHz." (p. 12)
- Minimum on-time: 50 ns ("minimum controllable on-time of 50ns", p. 1; "tON(min)" 50 ns, p. 17). Stated in
  text and in Recommended Operating Conditions (min programmable on-time 50 ns); there is no min/typ/max row
  in the electrical table.
- Minimum off-time: "The minimum off-timer, set to 50ns (typical), ensures a minimum time each cycle to
  recharge the bootstrap capacitor. When the on-time is less than 300ns, the minimum off-timer is forced to
  250ns to ensure that the BST capacitor is charged in a single cycle. This is vital during wake up from
  sleep mode when the BST capacitor is most likely discharged." (p. 13)
- "The parasitic capacitance from RON to GND must not exceed 20 pF." (p. 24, layout guideline 9)
- Typical application (p. 16, Fig. 7-1): VOUT 12 V, RRON 100 kΩ gives 300 kHz, LO 68 µH, COUT 47 µF (two 22 µF),
  RFB1 453 kΩ, RFB2 49.9 kΩ, RA 453 kΩ, CA 3.3 nF, CB 56 pF, CBST 2.2 nF, CIN 2.2 µF (two in the table).

### Current limit and overload behavior (pp. 12-13, section 6.3.6)

- "cycle-by-cycle current limiting of the peak inductor current. The current sensed in the high-side MOSFET
  is compared every switching cycle to the current limit threshold (1.5A). To protect the converter from
  potential current runaway conditions, the LM5164 includes a foldback valley current limit feature, set at
  1.2A, that is enabled if a peak current limit is detected."
- "if the peak current in the high-side MOSFET exceeds 1.5A (typical), the present cycle is immediately
  terminated regardless of the programmed on-time (tON), the high-side MOSFET is turned off and the foldback
  valley current limit is activated. The low-side MOSFET remains on until the inductor current drops below
  this foldback valley current limit, after which the next on-pulse is initiated. This method folds back the
  switching frequency to prevent overheating and limits the average output current to less than 1.5A".
- "Current is sensed after a leading-edge blanking time following the high-side MOSFET turn-on transition.
  The propagation delay of the current limit comparator is 100ns. During high step-down conditions when the
  on-time is less than 100ns, a back-up peak current limit comparator in the low-side FET also set at 1.5A
  enables the foldback valley current limit set at 1.2A." (p. 13)
- No hiccup or latch-off is described: the overload mode is listed as "Current limit CCM with peak and
  valley current limit protection when an overcurrent condition is applied at the output" (p. 15).
- Inductor note (p. 18): "Check the inductor data sheet to make sure the saturation current of the inductor
  is well above the current limit setting of the LM5164."

### Light-load mode (pp. 11, 13, 15)

- Not forced PWM. "The synchronous rectifier operates in a diode emulation mode. Diode emulation enables
  the regulator to operate in a pulse-skipping mode during light-load conditions." (p. 13)
- "DEM operation occurs when the synchronous power MOSFET switches off as inductor valley current reaches
  zero. Here, the load current is less than half of the peak-to-peak inductor current ripple in CCM." (p. 11)
- "When this idle duration exceeds 15μs, the converter transitions into an ultra-low IQ mode, consuming
  only 10μA quiescent current from the input." (p. 11) "There is a 9µs wake-up delay from sleep to active
  states." (p. 15) "A switching pulse is set when VFB drops below 1.2V." (p. 15)

### Ripple injection (pp. 10-11 Table 6-1, p. 19 section 7.2.2.6)

- "To maintain stability, the feedback comparator requires a minimal ripple voltage that is in phase with
  the inductor current during the off-time. ... The minimum recommended ripple voltage is 20mV." (p. 10)

| Type | Equation (as printed; read from the rendered page) | Page |
|---|---|---|
| 1 | (2) RESR ≥ VOUT × 20 mV / (VFB1 × ΔIL(nom)) | 11 |
| 1 | (3) RESR ≥ VOUT / (2 × VIN × FSW × COUT) | 11 |
| 2 | (4) RESR ≥ 20 mV / ΔIL(nom) | 11 |
| 2 | (5) RESR ≥ VOUT / (2 × VIN × FSW × COUT) | 11 |
| 2 | (6) CFF ≥ 1 / (2π × FSW × (RFB1 ‖ RFB2)) | 11 |
| 3 | (7), (24) CA ≥ 10 / (FSW × (RFB1 ‖ RFB2)) | 11, 19 |
| 3 | (8), (25) RA × CA ≤ tON(@VIN-nom) × (VIN-nom − VOUT) / 20 mV | 11, 19 |
| 3 | (9), (26) CB ≥ tTR-settling / (3 × RFB1) | 11, 19 |

- Type 3 notes (p. 19): "For the feedback resistor values given in Figure 7-1, Equation 24 dictates a
  minimum CA of 742pF. In this design, a 3300 pF capacitance is chosen. This is done to keep RA within
  practical limits between 100kΩ and 1MΩ when using Equation 25."
- "The general recommendation for a Type-3 network is to calculate RA and CA to get 20mV of ripple at
  typical operating conditions, while ensuring a 12mV minimum ripple voltage on FB at minimum VIN." (p. 19)
- "the amplitude of the generated ripple impacts the output regulation as it reflects as a DC error of
  approximately half the amplitude of the generated ripple. For example, a converter circuit with Type-3
  network that generates a 40mV ripple voltage at the feedback node has approximately 10mV worse load
  regulation scaled up through the FB divider to VOUT than the same circuit that generates a 20mV ripple at
  FB." (p. 19)
- "CB calculates to 56pF based on a 75µs settling time. This value avoids excessive coupling capacitor
  discharge by the feedback resistors during sleep intervals when operating at light loads. To avoid
  capacitance fall-off with DC bias, use a C0G or NP0 dielectric capacitor for CB." (p. 19)
- Feedback divider (p. 12): RFB2 = 1.2 V × RFB1 / (VOUT − 1.2 V) (eq. 10). "TI recommends selecting RFB1 in
  the range of 100kΩ to 1MΩ ... RFB1 larger than 1MΩ is not recommended".

### Bootstrap capacitor (pp. 3, 4, 12, 13)

- "Selecting a high-quality 2.2nF 50V X7R ceramic bootstrap capacitor as specified in the Absolute Maximum
  Ratings section is required. Selecting a higher value capacitance stresses the internal VCC regulator and
  damages the device. A lower capacitance than required is not sufficient to drive the internal gate of the
  power MOSFET." (p. 12)
- Limits: 1.5 nF min, 2.5 nF max (absolute maximum table, p. 4); 2.2 nF nominal (p. 4).
- Internal VCC is nominally 5 V, with no external VCC capacitor (p. 11).

### Input capacitor and supply notes (pp. 19, 23)

- "The recommended high-frequency input capacitance is 2.2µF or higher. ... choose a voltage rating of
  twice the maximum input voltage. Additionally, some bulk capacitance is required if the LM5164 is not
  located within approximately 5cm from the input voltage source." (p. 19)
- "A 10μF electrolytic capacitor with a typical ESR of 0.5Ω provides enough damping for most input circuit
  configurations." (p. 23)
- Inductor and output capacitor equations (p. 18): ΔIL = VOUT / (FSW × LO) × (1 − VOUT/VIN) (eq. 18);
  IL(peak) = IOUT(max) + ΔIL/2 (eq. 19); COUT = ΔIL / (8 × FSW × VOUT(ripple)) (eq. 21). "choose an inductance
  such that the inductor ripple current, ΔIL, is between 30% and 50% of the rated load current at nominal
  input voltage."

---

## A2. Littelfuse 466 series fuse, 0466001.NRHF (LCSC C151135)

- Maker: Littelfuse
- Part: 0466001.NRHF = 466 series, 1206, 1.00 A (amp code "001."), NR = 8 mm tape and reel of 5000,
  HF = halogen free (part-numbering box, p. 3). Marking code "H".
- URL used: https://www.farnell.com/datasheets/2197665.pdf (Farnell-hosted copy of the maker's PDF)
- Document: "Surface Mount Fuses, Thin Film > 1206 Size > Very Fast-Acting > 466 Series", © 2015 Littelfuse,
  "Revised: 05/18/15", 3 pages.
- Not fetched: the current revision. A search result describes an Arrow-hosted copy dated 06/21/23, but that
  host did not answer from this machine, and littelfuse.com returned HTTP 403 for every URL tried. The
  numbers below are from the 2015 revision.

### Ratings for the 1.00 A item (p. 1, "Electrical Specifications by Item")

| Parameter | Min | Typ (nominal) | Max | Conditions | Page |
|---|---|---|---|---|---|
| Ampere rating | | 1.00 A | | amp code 001. | 1 |
| Max voltage rating | | | 63 V | | 1 |
| Interrupting rating | | 50 A | | "50A @63 V AC/DC" (the 0.500 A to 2.00 A group); footnote 2 "Measured at rated voltage" | 1 |
| Nominal cold resistance | | 0.075 Ω | | footnote 1: "Measured at 10% of rated current, 25ºC." | 1 |
| Nominal melting I²t | | 0.0423 A²s | | | 1 |
| Nominal voltage drop | | 79.97 mV | | | 1 |
| Nominal power dissipation | | 0.0800 W | | | 1 |
| Operating temperature | -55 °C | | 90 °C | "Consult temperature re-rating curve chart." | 3 |
| Insulation resistance after opening | 10,000 Ω ("Greater than 10,000 ohms") | | | | 3 |

Neighboring items, same table (p. 1): 0.750 A: 63 V, 0.106 Ω, 0.0276 A²s. 1.25 A: 63 V, 0.057 Ω, 0.0640 A²s.
1.50 A: 63 V, 0.046 Ω, 0.1103 A²s. 2.00 A: 63 V, 0.030 Ω, 0.2326 A²s.

### Opening times (p. 1, "Electrical Characteristics for Series", at 25 °C)

| % of ampere rating | Opening time | Page |
|---|---|---|
| 100 % | 4 hours, minimum | 1 |
| 200 % | 5 s, maximum | 1 |
| 300 % | 0.2 s, maximum | 1 |

No 250 % point is given in the table.

### Average time-current curve, 1 A (p. 2, "Average Time Current Curves")

The datasheet gives the curve as a graph only. The values below were read from the vector artwork of the
1 A curve in the PDF (curve coordinates converted with the graph's own log axes, 0.1 A to 100 A and 0.001 s
to 100 s). They are averages, not limits, and carry the reading error of a small graph. Check: the curve's
end point at 1 ms is 6.5 A, which is I²t = 0.043 A²s against the table's 0.0423 A²s.

| Current | % of rating | Average opening time (read from curve) | I²t at that point |
|---|---|---|---|
| 1.41 A | 141 % | about 100 s (top of the plotted curve) | |
| 1.5 A | 150 % | about 20 s | |
| 1.75 A | 175 % | about 0.26 s | 0.80 A²s |
| 2.0 A | 200 % | about 0.075 s | 0.30 A²s |
| 2.5 A | 250 % | about 0.029 s | 0.18 A²s |
| 3.0 A | 300 % | about 0.013 s | 0.12 A²s |
| 4.0 A | 400 % | about 0.0044 s | 0.070 A²s |
| 5.0 A | 500 % | about 0.0023 s | 0.057 A²s |
| 6.0 A | 600 % | about 0.0013 s | 0.047 A²s |
| 6.5 A | 650 % | about 0.0010 s (bottom of the plotted curve) | 0.043 A²s |

### Temperature re-rating (p. 2)

- Curve (read from the graph): 100 % at 25 °C, falling to roughly 80 % at 70 °C (the maker's own example uses
  0.80 at 70 °C) and about 70 % at 90 °C; about 118 % at -60 °C.
- Note 1, verbatim: "Re-rating depicted in this curve is in addition to the standard re-rating of 25% for
  continuous operation." Example, verbatim: "For continuous operation at 70 degrees celsius, the fuse should
  be rerated as follows: I = (0.75)(0.80)IRAT = (0.60)IRAT".
- Feature list (p. 1): "Alloy-based element construction provides superior inrush withstand characteristics
  (I2t) over ceramic or glass-based 1206 chip fuse products".

### Pulse and inrush guidance (Littelfuse "Fuseology Design Guide")

- URL: https://info.littelfuse.com/hubfs/Fuseology%20Design%20Guide.pdf (maker's own host)
- Document: Fuseology Design Guide, © 2022 Littelfuse (PDF created 2022-11-28), 9 PDF pages of two-page
  spreads. Printed pages are given below; printed pp. 7-8 are PDF page 5, printed pp. 5-6 are PDF page 4,
  printed pp. 3-4 are PDF page 3.

"Pulse Cycle Withstand Capability" chart (printed p. 8):

| Number of pulses | Pulse I²t allowed, as % of nominal melting I²t | Page |
|---|---|---|
| 100,000 | 22 % | 8 |
| 10,000 | 29 % | 8 |
| 1,000 | 38 % | 8 |
| 100 | 48 % | 8 |
| 1 (or fewer than 100) | n/s (the chart starts at 100 pulses) | 8 |

- Chart note, verbatim: "Adequate time (10 seconds) must exist between pulse events to allow heat from the
  previous event to dissipate."
- Worked example, verbatim: "A value of 22% is shown for 100,000 occurrences of the Pulse I2t calculated in
  Step 1. ... Nom. Melt I2t = Pulse I2t/0.22".
- Pulse energy formulas (printed p. 7, "Pulse Energy Model (I2t)", checked against the rendered figure;
  waveform letters are the guide's):
  A, rectangular, i = k: I²t = ip² t.
  B, ip falling linearly to ib, i = ip − kt: I²t = (1/3)(ip² + ip·ib + ib²) t.
  C, half sine, i = ip sin t: I²t = (1/2) ip² t.
  D, triangle: I²t = (1/3) ip² t.
  E, i = kt² or i = ip(1 − kt)²: I²t = (1/5) ip² t.
  F, exponential decay, i = ip e^(−kt): I²t ≅ (1/2) ip² t1 (t1 is marked on the figure's time axis).
- Nominal melting I²t definition (printed pp. 6-7): measured with a pulse short enough that melting happens
  "within a time duration of 8 milliseconds [0.008 second] or less and 1 millisecond [0.001 second] or less
  for thin-film fuses".
- Rerating (printed p. 3): "For 25 ºC ambient temperatures, it is recommended that fuses be operated at no
  more than 75 % of the nominal current rating established using the controlled test conditions." (printed
  p. 5): "Practical experience indicates fuses at room temperature should last indefinitely if operated at no
  more than 75% of nominal current rating." and "Ambient temperature effects are in addition to the normal
  rerating." Thin-film fuses use temperature curve A of that guide.
- "Application testing is recommended to establish the ability of the fuse design to withstand the pulse
  conditions." (printed p. 7)

---

## How the makers behind the LCSC numbers were identified

LCSC itself returns HTTP 403 from this machine. The public JLCPCB part page for each C-number
(`https://jlcpcb.com/partdetail/<C-number>`) names the maker and offers a datasheet download; that page and
its download were used for the parts below, next to the maker's own site where it answered. What the pages
show (2026-12-25):

| LCSC no. | Part on the JLCPCB page | Maker on the JLCPCB page |
|---|---|---|
| C477928 | LM5164DDAR | Texas Instruments |
| C151135 | 0466001.NRHF | Littelfuse |
| C14996 | SS210 | MDD (Microdiode Semiconductor) |
| C8598 | B5819W SL | Jiangsu Changjing Electronics Technology Co., Ltd. (CJ) |
| C135085 | SMBJ58A-13-F | Diodes Incorporated |
| C113957 | SMAJ12A | MDD (Microdiode Semiconductor) |
| C113958 | SMAJ15A | MDD (Microdiode Semiconductor) |
| C83451 | SWPA6045S330MT | Sunlord |
| C45162 | RVT2A330M1010 | Honor Elec |
| C512048 | B0505S-1WR3 | "rlt" (not Mornsun; see A7) |
| C7465188 | B0512S-1WR3 | EVISUN (not Mornsun; see A7) |
| C6186 | AMS1117-3.3 | Advanced Monolithic Systems |
| C347258 | 78L05 | UMW (Youtai Semiconductor Co., Ltd.) |
| C8963 | SP3485EN-L/TR | MaxLinear |
| C32677 | PSM712-LF-T7 | ProTek Devices |

---

## A3. Schottky diodes

### SS210 as LCSC C14996: MDD (Microdiode Semiconductor) SS210, SMA (DO-214AC)

- Maker: MDD (Microdiode Semiconductor); the JLCPCB page for C14996 names MDD, so MDD's sheet was used.
- Part: SS210 in the "SS22 THRU SS2200" family sheet
- URL: datasheet download on https://jlcpcb.com/partdetail/C14996 (JLCPCB-hosted copy of the maker's PDF;
  the sheet's footer gives http://www.microdiode.com)
- Document: "SS22 THRU SS2200 Surface Mount Schottky Barrier Rectifier", Rev:2024A4, 3 pages

Table values for the SS210 column (p. 1, "Ratings at 25 °C ambient temperature unless otherwise specified";
cell boundaries checked on the rendered page):

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| VRRM / VDC | | | 100 V | VRMS 70 V | 1 |
| I(AV) | | | 2.0 A | "for capacitive load current derate by 20%" | 1 |
| IFSM | | | 50 A | 8.3 ms single half sine | 1 |
| VF, maximum instantaneous forward voltage | | | 0.85 V | at 2.0 A (cell shared by SS28 and SS210) | 1 |
| IR, maximum DC reverse current | | | 0.3 mA | TA = 25 °C, at rated DC blocking voltage (cell shared by SS28 to SS2200) | 1 |
| IR, maximum DC reverse current | | | 3 mA | TA = 100 °C, at rated DC blocking voltage | 1 |
| CJ, typical junction capacitance | | 80 pF | | 1 MHz, 4.0 V reverse (cell shared by SS25 to SS2200) | 1 |
| RθJA, typical | | 80 °C/W | | "P.C.B. mounted with 2.0"x2.0" (5.0x5.0cm) copper pad areas" | 1 |
| TJ operating | -55 °C | | +150 °C | (cell shared by SS26 to SS2200) | 1 |

The JLCPCB page's own summary line says "500uA@100V 850mV@2A"; the datasheet table's 0.5 mA cell covers SS22
to SS26 and the 0.3 mA cell covers SS28 to SS2200.

No VF limit is given below 2.0 A. Typical curves (p. 2; "The curve above is for reference only."; values
read from the vector artwork of the curves, so they carry graph-reading error; the figure does not state a
temperature for Fig. 3):

| Fig. 3 "Typical Forward Characteristic", SS28/SS210 curve | Typical VF |
|---|---|
| 0.11 A (the curve starts here) | 0.50 V |
| 0.2 A | 0.54 V |
| 0.3 A | 0.57 V |
| 0.5 A | 0.63 V |
| 0.75 A | 0.68 V |
| 1.0 A | 0.72 V |
| 2.0 A | 0.83 V |

| Fig. 2 "Typical Reverse Characteristics", SS26-SS2200 curve, percent of rated VR (100 V for SS210) | TJ = 25 °C | TJ = 75 °C | TJ = 100 °C |
|---|---|---|---|
| 5 % (5 V) | 1.2 µA | 64 µA | 420 µA |
| 12 % (12 V) | 1.3 µA | 64 µA | 420 µA |
| 24 % (24 V) | 1.3 µA | 68 µA | 450 µA |
| 48 % (48 V) | 1.5 µA | 79 µA | 550 µA |
| 58 % (58 V) | 1.6 µA | 87 µA | 610 µA |
| 80 % (80 V) | 1.9 µA | 110 µA | 830 µA |
| about 100 % | 3 µA | 240 µA | 1700 µA |

Fig. 1 (p. 2): average forward current 2.0 A flat to 100 °C case temperature, falling linearly to 0 at 150 °C.

### B5819W as LCSC C8598: Jiangsu Changjing (CJ) B5819W, SOD-123, marking "SL"

- Maker: Jiangsu Changjiang Electronics Technology Co., Ltd. on the sheet (the JLCPCB page writes "Jiangsu
  Changjing Electronics Technology Co., Ltd."; www.cj-elec.com)
- Part: B5819W in the "B5817W-5819W Schottky Barrier Diode" sheet
- URL: datasheet download on https://jlcpcb.com/partdetail/C8598
- Document: "D, Mar, 2015", 4 pages

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| VRRM / VRWM / VR | | | 40 V | VRM (non-repetitive) 40 V, VR(RMS) 28 V | 1 |
| IO, average rectified output current | | | 1 A | | 1 |
| IFSM | | | 9 A | t = 8.3 ms | 1 |
| IFRM | | | 1.5 A | | 1 |
| Pd | | | 500 mW | derates linearly from 25 °C to 0 at 125 °C (p. 2) | 1, 2 |
| RθJA | | 200 °C/W | | | 1 |
| TJ | | | 125 °C | | 1 |
| V(BR) | 40 V | | | IR = 1 mA | 1 |
| IR, reverse leakage | | | 1 mA | VR = 40 V, Ta = 25 °C | 1 |
| VF | | | 0.6 V | IF = 1 A | 1 |
| VF | | | 0.9 V | IF = 3 A | 1 |
| CD | | | 120 pF | VR = 4 V, f = 1 MHz (printed in the Max column) | 1 |

Typical curves (p. 2, "Pulsed"; read by eye from the rendered graphs, so roughly ±20 %): VF about 0.31 V at
0.1 A and about 0.46 V at 1 A at Ta = 25 °C; about 0.22 V at 0.1 A and about 0.40 V at 1 A at Ta = 100 °C.
IR at Ta = 25 °C about 5 µA at 2 V, 10 µA at 15 V, 20 µA at 30 V, 35 µA at 40 V; at Ta = 75 °C about 55 µA at
2 V, 100 µA at 15 V, 160 µA at 30 V, 250 µA at 40 V; at Ta = 100 °C about 0.4 mA at 2 V, 0.9 mA at 15 V,
1.5 mA at 30 V, 2.5 mA at 40 V. Capacitance about 180 pF at 0 V, 62 pF at 4 V, 28 pF at 20 V.

---

## A4. TVS diodes

### SMBJ58A (Diodes Incorporated SMBJ58A-13-F, LCSC C135085)

- Maker: Diodes Incorporated
- Part: SMBJ58A-13-F (no "C" suffix: the unidirectional version; "-13-F" is the 3,000-piece tape and reel
  ordering code, p. 1)
- URL: https://www.diodes.com/assets/Datasheets/ds19002.pdf (maker's site; byte-identical to the JLCPCB
  download for C135085)
- Document: DS19002 Rev. 20 - 2, "SMBJ5.0(C)A - SMBJ200A, 600W Surface Mount Transient Voltage Suppressor",
  May 2017, 6 pages

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| VRWM, reverse standoff voltage | | 58.0 V | | | 3 |
| VBR, breakdown voltage | 64.40 V | | 74.60 V | IT = 1.0 mA; note 9 "VBR measured with IT current pulse = 10ms to 15ms" | 3 |
| IR, reverse leakage | | | 5.0 µA | at VRWM | 3 |
| VC, clamping voltage | | | 93.6 V | at IPP = 6.4 A (10/1000 µs waveform, Fig. 4) | 3 |
| IPP, peak pulse current | | | 6.4 A | 10/1000 µs | 3 |
| PPK, peak pulse power | | | 600 W | non-repetitive, derated above TA = 25 °C (4.8 W/°C) | 2 |
| PM(AV), steady-state power | | | 5.0 W | TL = 75 °C | 2 |
| IFSM | | | 100 A | 8.3 ms half sine, unidirectional only | 2 |
| VF, instantaneous forward voltage | | | 3.5 V | at 35 A, VBR < 100 V, unidirectional only | 2 |
| TJ | -55 °C | | +150 °C | | 2 |
| CT, total capacitance | | about 145 pF | | Fig. 2 "Typical Total Capacitance", unidirectional line read at VRWM = 58 V; "Measured at zero bias", Tj = 25 °C, f = 1.0 MHz, Vsig = 50 mV p-p (graph reading, roughly ±20 %) | 4 |
| Direction | | | | unidirectional (cathode band; marking code "NG" for the unidirectional SMBJ58A, "DG" for SMBJ58CA) | 1, 3 |

### SMAJ12A and SMAJ15A (LCSC C113957 and C113958): MDD (Microdiode Semiconductor)

- Maker: MDD (Microdiode Semiconductor), per the JLCPCB pages for both numbers
- Parts: SMAJ12A, SMAJ15A (unidirectional; the bidirectional versions are SMAJ12CA and SMAJ15CA)
- URL: datasheet download on https://jlcpcb.com/partdetail/C113957 and .../C113958 (the same file)
- Document: "SMAJ5.0(C)A THRU SMAJ440(C)A Transient Voltage Suppressor", Rev:2025A6, 5 pages

| Parameter | SMAJ12A | SMAJ15A | Conditions | Page |
|---|---|---|---|---|
| VRWM, reverse stand-off | 12.0 V | 15.0 V | | 2 |
| VBR, breakdown (min ~ max) | 13.30 ~ 14.70 V | 16.70 ~ 18.50 V | IT = 1 mA | 2 |
| VC, maximum clamping voltage | 19.9 V | 24.4 V | at IPP | 2 |
| IPP, peak pulse current | 20.1 A | 16.4 A | 10/1000 µs | 2 |
| IR, reverse leakage at VRWM | 1 µA | 1 µA | | 2 |
| Marking (unidirectional) | BE | BM | | 2 |
| Cj at V = 0 V, unidirectional | about 1.2 nF | about 0.95 nF | Fig. 4 "Typical Junction Capacitance" versus VBR, read at VBR 14.0 V and 17.6 V; TJ = 25 °C, f = 1.0 MHz, Vsig = 50 mV p-p (straight lines on a log-log graph; reading error roughly ±15 %) | 3 |
| Cj at VR, unidirectional | about 0.45 nF | about 0.33 nF | same figure, "@VR" dashed lines | 3 |

Series ratings (p. 1): PPPM minimum 400 W at 10/1000 µs; PM(AV) 3.3 W at TA = 50 °C; IFSM 40 A (8.3 ms);
TJ and TSTG -65 to +150 °C; RθJL 30 °C/W typical; RθJA 120 °C/W typical. Feature list: "Typical IR less than
1μA above 10V"; "400W peak pulse power capability at 10/1000μs waveform, Repetition rate (duty cycle): 0.01%".
"Cathode Band(for Uni-directional products only)".

---

## A11. SM712 TVS as ProTek PSM712-LF-T7 (LCSC C32677)

- Maker: ProTek Devices
- Part: PSM712 (ordering code PSM712-LF-T7), SOT-23
- URL: datasheet download on https://jlcpcb.com/partdetail/C32677 (the guessed address on
  protekdevices.com returned 404, so the maker's own current copy was not fetched)
- Document: 05094.R8, 10/12, "600 Watt TVS Array - Asymmetrical Data Line Protector", 7 pages

"Electrical characteristics per line @ 25°C" (p. 2):

| Parameter | Pin 3-1 and Pin 3-2 (7 V direction) | Pin 1-3 and Pin 2-3 (12 V direction) | Conditions | Page |
|---|---|---|---|---|
| VWM, rated stand-off voltage | 7.0 V | 12.0 V | | 2 |
| V(BR), minimum breakdown voltage | 7.5 V | 13.3 V | at 1 mA | 2 |
| VC, maximum clamping voltage | 11.0 V | 19.0 V | at IP = 1 A | 2 |
| VC, maximum clamping voltage at IPP | 17 V at 34 A | 30 V at 30 A | 8/20 µs | 2 |
| ID, maximum leakage current | 20 µA | 1 µA | at VWM | 2 |
| C, typical capacitance | 75 pF | 75 pF | at 0 V, 1 MHz | 2 |

- Note 1, verbatim: "For 7V, pin 3 is positive. For 12V, pins 1 and 2 are positive."
- PPP 600 W at tp = 8/20 µs; operating temperature -55 to 150 °C (p. 2).
- Features (p. 1): IEC 61000-4-2 "Air 15kV, Contact 8kV"; IEC 61000-4-4 "40A, 5/50ns"; IEC 61000-4-5
  "24A, 8/20µs - Level 2(Line-Ground) & Level 3 (Line-Line)".
- SPICE table (p. 4): 7 V diode BV 7.5 V, Cjo 146 pF, Rs 0.28 Ω; 12 V diode BV 13.3 V, Cjo 123 pF, Rs 0.40 Ω;
  lead inductance 0.6 nH.

---

## A5. Sunlord SWPA6045S330MT (LCSC C83451)

- Maker: Shenzhen Sunlord Electronics Co., Ltd.
- Part: SWPA6045S330MT (SWPA series, 6045 size, S = standard, 330 = 33 µH, M = ±20 %, T = tape)
- URL: datasheet download on https://jlcpcb.com/partdetail/C83451 (JLCPCB-hosted copy of Sunlord's catalog
  pages; Sunlord's own site was not tried)
- Document: "Wire Wound SMD Power Inductors - SWPA Series", footer "Revised 2025/5/8", 20 pages. The PDF is
  page images with no text layer, so every number below was read from the rendered pages.

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| Inductance | | 33 µH | | ±20 % (code M), measured "@100kHz,1V" | 13 |
| DC resistance | | 0.137 Ω | 0.178 Ω | | 13 |
| Self-resonant frequency | 7.8 MHz | | | | 13 |
| Saturation current Isat | | 1.80 A (column "Typ.") | 1.65 A (column "Max.") | "Isat: DC current at which the inductance drops approximate 30% from its value without current" | 13, 16 |
| Heat rating current Irms | | 1.60 A (column "Typ.") | 1.45 A (column "Max.") | "Irms: DC current that causes the temperature rise (ΔT=40°C) from 20°C ambient" | 13, 16 |
| Rated current | | | | "Rated current: Isat or Irms, whichever is smaller" | 16 |
| Operating temperature | -40 °C | | +125 °C | "(Including self-heating)" | 1 |
| Size (SWPA6045S) | | | | A 6.0 ±0.3 mm, B 6.0 ±0.3 mm, C 4.5 mm max | 2 |

- The table really is headed "Max." for the smaller current and "Typ." for the larger one, in both the Isat
  and Irms columns (p. 13). "All test data is referenced to 20°C ambient" (p. 16).
- Neighboring rows (p. 13, same columns: L, DCR max/typ, SRF min, Isat "Max."/"Typ.", Irms "Max."/"Typ."):
  SWPA6045S270MT 27 µH, 0.133/0.102 Ω, 9.2 MHz, 1.90/2.10 A, 1.65/1.80 A.
  SWPA6045S300MT 30 µH, 0.172/0.132 Ω, 7.8 MHz, 1.70/1.80 A, 1.50/1.60 A.
  SWPA6045S360MT 36 µH, 0.225/0.173 Ω, 7.8 MHz, 1.62/1.80 A, 1.40/1.50 A (p. 14).
- The series' "Inductance vs. DC Current" and "Temperature vs. DC Current" graphs (p. 20) show only the
  1.0 µH, 3.3 µH and 10 µH parts of the 6045S series; there is no curve for 33 µH.

---

## A6. 33 µF 100 V aluminum electrolytic RVT2A330M1010 (LCSC C45162)

- Maker: Honor Elec ("HONORCAP" on the sheet), per the JLCPCB page for C45162
- Part: RVT2A330M1010 = RVT series, 2A = 100 V, 330 = 33 µF, M = ±20 %, 1010 = 10 × 10.2 mm case (part-number
  key, p. 4)
- URL: datasheet download on https://jlcpcb.com/partdetail/C45162
- Document: "RVT Chip Type Aluminum Electrolytic Capacitors" product guide, 5 pages, no revision printed (PDF
  created 2021-12-06). Most of the PDF is outlines, so the numbers below were read from the rendered pages.

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| Category temperature range | -55 °C | | +105 °C | | 1 |
| Rated voltage | | 100 V DC | | series range 4 to 100 V DC | 1 |
| Capacitance tolerance | | | ±20 % | 120 Hz, +20 °C | 1 |
| Leakage current | | | 0.01 CV (µA) or 3 µA | "after 2 minutes"; C in µF, V in volts (0.01 × 33 × 100 = 33 µA, computed) | 1 |
| Dissipation factor tan δ | | | 0.14 | 100 V column, 20 °C, 120 Hz | 1 |
| Case size, 33 µF 100 V | | 10 × 10.2 mm | | "Standard Size" table | 2 |
| Rated ripple current, 33 µF 100 V | | | 136 mA rms | "Rated ripple current (mA, 105°C, 120Hz)" | 2 |
| Ripple-current frequency coefficient | | | | 50 Hz 0.70; 120 Hz 1.00; 300 Hz 1.17; 1 kHz 1.36; ≥10 kHz 1.50 | 2 |
| Load life | | 2000 h | | at 105 °C, "After applying rated voltage with max ripple current for 2000hrs at 105°C": capacitance change within ±30 % of initial, DF not more than 200 % of the specified value, leakage not more than the specified value | 1 |
| Shelf life | | 1000 h | | at 105 °C: capacitance within ±30 %, DF ≤ 200 %, leakage within 300 % of the specified value | 1 |
| Impedance ratio, 100 V, ≥ Φ8 | | | Z(-25 °C)/Z(+20 °C) = 2; Z(-40 °C)/Z(+20 °C) = 3 | 120 Hz | 1 |

- ESR or impedance at 100 kHz: not given anywhere in this sheet (only tan δ at 120 Hz and the low-temperature
  impedance ratio at 120 Hz).
- Computed from the sheet's own numbers, not printed in it: ripple at ≥10 kHz = 136 mA × 1.50 = 204 mA rms;
  ESR at 120 Hz implied by tan δ 0.14 max = 0.14 / (2π × 120 Hz × 33 µF) = 5.6 Ω max.
- Footnote on the size table: "all designs and specifications are for reference only and are subject to
  change without prior notice".

---

## A7. Isolated 1 W DC-DC modules B0505S-1WR3 and B0512S-1WR3 (LCSC C512048 and C7465188)

Three documents are involved, because the JLCPCB pages do not name Mornsun for either number:

- C512048 "B0505S-1WR3" is listed with maker "rlt"; its datasheet download is a Chinese sheet from Luoding
  Ruilüte Electronics Technology (罗定市瑞率特电子科技有限公司, www.rlt-otte.com).
- C7465188 "B0512S-1WR3" is listed with maker "EVISUN"; its datasheet download is a Chinese sheet from
  Xingning Yicheng Electronics Technology (兴宁市易成电子科技有限公司).
- Mornsun's own B_S-1WR3 datasheet was fetched from Mornsun's site as the reference for the part number.

Translations from the two Chinese sheets are mine; the Chinese is quoted where the wording matters.

### A7a. Mornsun B_S-1WR3 series (the maker the part number comes from)

- Maker: MORNSUN Guangzhou Science & Technology Co., Ltd.
- Parts: B0505S-1WR3, B0512S-1WR3
- URL: https://www.mornsun-power.com/public/uploads/pdf/B_S-1WR3.pdf
- Document: "B_S-1WR3 Series, 1W isolated DC-DC converter, Fixed input voltage, unregulated single output",
  version 2026.09.07-A/7, 6 pages

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| Input voltage, 05xx parts | 4.5 V | 5 V | 5.5 V | nominal (range) | 1 |
| Input surge voltage | -0.7 V | | 9 V | 5 VDC input, "1sec. max." | 2 |
| Output current, B0505S-1WR3 | 20 mA | | 200 mA | "Max./Min." 200/20 | 1 |
| Output current, B0512S-1WR3 | 9 mA | | 84 mA | "Max./Min." 84/9 | 1 |
| Full-load efficiency, B0505S-1WR3 | 78 % | 82 % | | | 1 |
| Full-load efficiency, B0512S-1WR3 | 79 % | 83 % | | | 1 |
| Capacitive load, B0505S-1WR3 | | | 2400 µF | note 3 (p. 6): "The maximum capacitive load offered were tested at input voltage range and full load" | 1, 6 |
| Capacitive load, B0512S-1WR3 | | | 560 µF | same note | 1, 6 |
| Input current, full load / no load, 5 V in, 5 V out | | 244 / 8 mA | 257 / -- mA | | 2 |
| Input current, full load / no load, 5 V in, 9/12/15 V out | | 241 / 12 mA | 254 / -- mA | | 2 |
| Reflected ripple current | | 15 mA | | "Refer to DC-DC Converter Application Notes for detailed description of reflected ripple current test method" | 2 |
| Input filter | | | | "Capacitance filter" | 2 |
| Hot plug | | | | "Unavailable" | 2 |
| Output voltage accuracy | | | | "See output regulation curves (Fig. 1)" (table below) | 2 |
| Linear (line) regulation, other than 3.3 V output | | | 1.2 | per "Input voltage change: ±1%"; unit column blank | 2 |
| Load regulation, 5 V in, 5 V out | | 10 % | 15 % | 10 % to 100 % load | 2 |
| Load regulation, 5 V in, 12 V out | | 7 % | 10 % | 10 % to 100 % load | 2 |
| Ripple and noise, other than 24 V output | | 30 mVp-p | 75 mVp-p | 20 MHz bandwidth, "parallel cable" method | 2 |
| Temperature coefficient | | ±0.02 %/°C | | full load | 2 |
| Short-circuit protection | | | | "Continuous, self-recovery" | 2 |
| Isolation test voltage | 1500 VDC | | | input-output, 1 minute, leakage 1 mA max | 3 |
| Isolation test voltage, 5 V input | 3000 VDC | | | 1 second, leakage 1 mA max | 3 |
| Insulation resistance | 1000 MΩ | | | at 500 VDC | 3 |
| Isolation capacitance | | 20 pF | | input-output, 100 kHz / 0.1 V | 3 |
| Operating temperature | -40 °C | | 105 °C | 5 V input: "Derating when operating temperature≥85℃, (see Fig. 2)" | 3 |
| Case temperature rise | | 25 °C | | Ta = 25 °C | 3 |
| Switching frequency, 5 V input | | 270 kHz | | full load, nominal input voltage | 3 |
| MTBF | 3500 k hours | | | MIL-HDBK-217F at 25 °C | 3 |

Output regulation curve, "3.3/5VDC input other output" (Fig. 1, p. 3; nominal input voltage; straight lines
read off the figure's own labels). The curve is drawn from 10 % to 100 % load only:

| Output current | Max. line | Typ. line | Min. line |
|---|---|---|---|
| 10 % of rated | +10 % | +5 % | 0 % |
| 100 % of rated | +2.5 % | -2.5 % | -7.5 % |
| below 10 % | not drawn | not drawn | not drawn |

- Temperature derating, 5 V input (Fig. 2, p. 4, read from the graph): 100 % output power from -40 °C to
  85 °C, falling to about 80 % at 105 °C.
- Efficiency versus load, B0505S-1WR3 at Vin = 5 V (graph, p. 4, read by eye): about 75 % at 10 % load, about
  83 % at 20 %, about 85 % from 30 % to 100 %.
- Recommended capacitors (Table 1, p. 5): Vin 5 VDC: Cin 4.7 µF/16 V. Vo 5 VDC: Cout 10 µF/16 V. Vo 12 VDC:
  Cout 2.2 µF/25 V. "Choosing suitable filter capacitor values is very important for a smooth operation of
  the modules, particularly to avoid start-up problems caused by capacitor values that are too high."
- EMC filter (Table 2, p. 5), 5 V input: C1/C2 4.7 µF/25 V; CY 100 pF/4 kV (3.3/5/9 V outputs) or
  1000 pF/4 kV (12/15/24 V outputs); LDM 6.8 µH; C3 as Cout in Table 1.
- Note 2 (p. 6): "If the product is not operated within the required load range, the product performance
  cannot be guaranteed to comply with all parameters in the datasheet".
- The datasheet itself does not state an output voltage for loads under 10 % or at no load.

Mornsun's application documents on light load, start-up and capacitors:

- "MORNSUN Fixed Input Voltage DC-DC Converter Application Guide 2021" (25 pages),
  https://www.mornsun-power.com/public/uploads/enfiles/mornsun_fixed_input_voltage_dc-dc_converter_application_guide_2021.pdf
  - FAQ 4.2 (pp. 23-24): "The converters can be used at no-load or light-load applications. However, under
    this condition, the conversion efficiency of the converters is relatively low and some indicators may not
    meet the requirements of datasheet. From the view of reliability, it's better to avoid these applications
    and the minimum output current of the converters should be no less than 10% of rated one. It's suggested
    to use the converters at 30-80% load or to choose the converters with lower power."
  - FAQ 4.1 (p. 23): hot-plug "will produce several times or even more of large current and voltage spikes
    ... Therefore, the converters don't support hot-plug."
  - FAQ 4.3 (p. 24), start-up failure reasons: "Reason 1: In actual application, the capacitive load exceeds
    the maximum value indicated in datasheet. Larger output capacitor requires larger starting current";
    "Reason 2: Limited to the maximum power provided by the current-sensitive power supply ... (the
    converters require a large starting power at start-up). It is recommended to select the products with
    small starting current or connect a small resistance or NTC at the input terminal"; "Reason 4: ... the
    output voltage of the fixed voltage converter will decrease as the load becomes larger".
  - Section 3.8 (p. 23): "too large capacitance or low ESR (equivalent series resistance) may cause the
    module to work unstable or bad start-up."
  - Note 1 (p. 21): "For MORNSUN's fixed input, unregulated output converters, it's recommended to connect
    conventional ceramic capacitors, not tantalum capacitor. Because the latter's ESR is very small and
    appears dummy output short when start-up, resulting in the input current impacts and damages the
    converter. Usually, inrush current of a 10uF tantalum capacitor has reached the limit of internal
    components."
  - Selection step (pp. 5-6): "It is recommended that start-up current of converter supplied by the power
    supply is 1.3 - 1.6 times to ensure normal operation of the converter".
  - FAQ 4.5 (p. 25): "The isolation voltage indicator in the datasheet is only for a one-minute test."
  - FAQ 4.6 (p. 25): "R3 series products' capacitive load has been greatly improved, such as the B0505S-1WR3
    capacitive load is up to 2400μF."
- "Fixed Input Unregulated Output Series Product General Failure Analysis" (4 pages, PDF created 2010),
  https://www.mornsun-power.com/public/uploads/migrationfile/supportfile/Fixed%20Input%20Unregulated%20Output%20Series%20Product.pdf
  - Row "Output voltage is higher than rating" (p. 1): causes "Output end is disconnected or without load",
    "The load is lower than 10% of rated load"; solution "Make sure 8% of rated load is connected to the
    output end when operating. If there is no load in the application, connect in parallel 8% of rated load
    at the output end to ensure the load of module is up to 10% minimum."
  - Row "Fails after a certain period of operation" (p. 1): cause 1 "The module operates under no load or the
    load is lower than 10% of rated load (large power margin)"; cause 2 "Too large an output external
    filtering capacitor"; solution "Capacitance is determined by the output current, according to the
    principle 1uF/100mA."
  - Row "The output voltage is lower than rating" (p. 1), cause 5: "No capacitors are connected at the two
    ends of linear regulators (78L05 etc) or connected at the wrong position."
  - This older note predates the R3 series; it gives no number for how high the output goes.

### A7b. What JLCPCB lists for C512048: "rlt" B0505S-1WR3

- Maker on the sheet: 罗定市瑞率特电子科技有限公司 (www.rlt-otte.com)
- URL: datasheet download on https://jlcpcb.com/partdetail/C512048
- Document: "B-S-1WR3 系列" DC/DC converters, "A1 版", 3 pages (PDF created 2020-04-09), Chinese only

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| Input voltage, 05xx parts | 4.5 V | 5 V | 5.5 V | "电压范围 ≤±10%" | 1, 2 |
| Output, B0505S-1WR3 | 20 mA ("最小电流") | 5 V | 200 mA ("最大电流") | | 1 |
| Efficiency, B0505S-1WR3 | | 81 % | | | 1 |
| Switching frequency | | 100 kHz | | 100 % load, nominal input | 2 |
| Short circuit | | | | "可持续短路保护" (continuous short-circuit protection); feature list "输出短路保护自恢复" (self-recovering) | 1, 2 |
| Case temperature rise | | 15 °C | 25 °C | | 2 |
| Temperature coefficient | | 0.03 %/°C | | 100 % load | 2 |
| Isolation voltage | | 1000 VDC | | 1 minute, leakage under 1 mA | 2 |
| Insulation resistance | | 1000 MΩ | | at 500 V | 2 |
| Operating temperature | -40 °C | | +85 °C | (the feature list on p. 1 says -45 °C to 85 °C) | 1, 2 |
| No-load power consumption | | 10 % of rated power | | "空载功耗 10%额定功率(典型值)" | 2 |
| Line regulation | | | ±1.2 | per 1 % input change | 2 |
| Load regulation | | ≤ ±10 % | ±15 % | 10 % to 100 % load | 2 |
| Ripple and noise | | ≤ 75 mVp-p | 100 mVp-p | 20 MHz bandwidth | 2 |
| Isolation capacitance | | n/s | | not given | |
| Maximum capacitive load | | n/s | | not given as a limit; see the capacitor table below | |

- Tolerance envelope graph ("误差包络曲线图", p. 2; 10 % to 100 % load only): upper line +10 % at 10 % load to
  +2.5 % at 100 %; "典型负载曲线" (typical) about +7.5 % at 10 % load to -2.5 % at 100 %; lower line about 0 % at
  10 % load to -7.5 % at 100 % (read from a small figure).
- Temperature graph (p. 2): flat at 100 % then falling to 0; the temperature axis has no numbers.
- Capacitor table ("容性负载值表", p. 3): input 3.3 or 5 V: 4.7 µF; output 3.3 or 5 V: 10 µF; output 9 V:
  4.7 µF; output 12 V: 2.2 µF; output 15/24 V: 1/0.47 µF.
- Note 1 (p. 3): "尽量避免空载使用,当负载的实际功耗小于模块输出额定功率的 10%或有空载现象,建议在输出端外接假负载" (avoid
  no-load use; when the real load is under 10 % of rated power, or at no load, fit a dummy load at the output;
  size it at 5 to 10 % of rated power, R = U²/(10 % × 1 W)).
- Note 2 (p. 3): "过载保护：通常工作条件下，该产品输出电路对于过载情况无保护功能" (under normal working conditions the
  output circuit has no protection against overload; the sheet suggests a resettable fuse in series with the
  input).
- Note 3 (p. 3): the output capacitor "不能过大,否则容易造成模块启动时过流或启动不良" (must not be too large, or the
  module may over-current or fail to start).
- Note 4 (p. 3): "使用钽电容会造成模块损坏" (tantalum capacitors can damage the module).
- Note 5 (p. 3): suggests a linear regulator with thermal protection in series at the input or output for
  regulation and over-voltage/over-current protection.
- Pins (p. 3): 1 -Vin, 2 +Vin, 3 0V, 4 +Vo.
- Oddity in the selection table (p. 1): the row labeled B0512S-1WR3 shows 15 V, 7 mA min, 67 mA max and the
  row labeled B0515S-1WR3 shows 12 V, 9 mA, 83 mA (the two rows look swapped for the 5 V input group).

### A7c. What JLCPCB lists for C7465188: "EVISUN" B0512S-1WR3

- Maker on the sheet: 兴宁市易成电子科技有限公司
- URL: datasheet download on https://jlcpcb.com/partdetail/C7465188
- Document: "B_S-1WR3 系列", 版本 V1.0 (file title "B_S-1WR3 系列_V1.0_20210902"), 5 pages, Chinese only

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| Input voltage, 05xx parts | 4.5 V | 5 V | 5.5 V | | 1 |
| Input surge voltage ("输入冲击电压"), 5 V input | -0.7 V | | 9 V | | 2 |
| Output current, B0512S-1WR3 | 8.4 mA (light load) | | 84 mA (full load) | "Max(满载)/Min(轻载)" 84/8.4 | 1 |
| Output current, B0505S-1WR3 | 20 mA | | 200 mA | 200/20 | 1 |
| Maximum capacitive load, B0512S-1WR3 | | | 560 µF | note 2: the external output capacitor must not exceed this, or start-up and long-term reliability suffer | 1, 2 |
| Maximum capacitive load, B0505S-1WR3 | | | 2400 µF | | 1 |
| Efficiency at full load, B0512S-1WR3 | 79 % | 83 % | | | 1 |
| Efficiency at full load, B0505S-1WR3 | 82 % | 86 % | | | 1 |
| Input current, full load / no load, 5 V input | | 240 / 6 mA | 250 / 10 mA | | 2 |
| Reflected ripple current | | 15 mA | | | 2 |
| Hot plug | | | | "不支持" (not supported) | 2 |
| Line regulation, other than 3.3 V out | | | ±1.2 % | input change ±1 % | 2 |
| Load regulation, 12 V output | | 3 % | 10 % | 10 % to 100 % load | 2 |
| Load regulation, 5 V output | | 5 % | 15 % | 10 % to 100 % load | 2 |
| Ripple and noise, other than 24 V out | | 30 mVp-p | 75 mVp-p | 20 MHz bandwidth | 2 |
| Temperature drift | | ±0.02 %/°C | | 100 % load | 2 |
| Output short-circuit protection | | | | "可持续,自恢复" (continuous, self-recovering) | 2 |
| Operating temperature | -40 °C | | +105 °C | derate at ≥ 85 °C (Fig. 2) | 3 |
| Case temperature rise | | 25 °C | | Ta = 25 °C | 3 |
| Isolation voltage | 1500 VDC | | | 1 minute, leakage under 1 mA | 3 |
| Isolation voltage | 3000 VDC | | | 1 second, leakage under 1 mA | 3 |
| Insulation resistance | 1000 MΩ | | | 500 VDC | 3 |
| Isolation capacitance | | 20 pF | | input-output, 100 kHz / 0.1 V | 3 |
| Switching frequency | | 200-340 kHz | | 100 % load, nominal input | 3 |
| No-load power | | about 10 % of rated output power | | "空载功耗约为额定输出功率的10%" | 2 |

- Tolerance envelope, "其它输出" (outputs other than 3.3 V; Fig. 1, p. 3; nominal input; drawn from 10 % to
  100 % load only): Max +10 % at 10 % load to +2.5 % at 100 %; Typ +5 % to -2.5 %; Min 0 % to -7.5 %.
- Temperature derating (Fig. 2, p. 4): axis marks -40, 0, 40, 85, 105 °C; 100 % to 85 °C.
- Recommended capacitors (Table 1, p. 4): Vin 5 V: Cin 4.7 µF/16 V; Vout 5 V: 10 µF/16 V; Vout 12 V:
  2.2 µF/25 V. "若电容太大，很可能会造成启动问题" (too large a capacitor may well cause start-up problems).
- EMC circuit (Table 2, p. 5): C1/C2 4.7 µF/25 V, CY 270 pF/2 kV, LDM 6.8 µH.
- Usage notes (p. 5): "尽量避免空载使用,当负载的实际功耗小于模块的输出额定功率的10 %或有空载现象，建议在输出端外接假负载"
  (avoid no load; below 10 % of rated power fit a dummy load of 5 to 10 % of rated power,
  R = Uo²/(Po × 10 %)); "输出端外接电容其容值不宜过大，否则容易造成模块启动时过流或启动不良" (too large an output capacitor
  causes over-current or poor start-up).
- Pins (p. 4): 1 -Vin, 2 +Vin, 3 -Vout, 4 +Vout.

---

## A8. AMS1117-3.3 (LCSC C6186)

- Maker: Advanced Monolithic Systems, Inc.
- Part: AMS1117-3.3, SOT-223 (pins 1 Ground/Adjust, 2 VOUT, 3 VIN; "TAB IS OUTPUT")
- URL: http://www.advanced-monolithic.com/pdf/ds1117.pdf (maker's site; byte-identical to the JLCPCB
  download for C6186)
- Document: "AMS1117 1A Low Dropout Voltage Regulator", no revision printed (PDF created 2009-08-27), 8 pages

"Electrical Characteristics at IOUT = 0 mA, and TJ = +25°C unless otherwise specified." "Parameters
identified with boldface type apply over the full operating temperature range." Where a row has two lines,
the second (boldface on the rendered page) is the full-temperature line.

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| Input voltage, absolute maximum | | | 15 V | | 2 |
| Power dissipation | | | "Internally limited" | | 2 |
| Operating junction temperature | -40 °C | | 125 °C | control section and power transistor | 2 |
| Output voltage, AMS1117-3.3 | 3.251 V | 3.300 V | 3.349 V | VIN = 4.8 V, 25 °C | 2 |
| Output voltage, AMS1117-3.3 | 3.201 V | 3.300 V | 3.399 V | VIN = 4.8 V, full temperature | 2 |
| Line regulation, AMS1117-3.3 | | 0.5 mV | 10 mV | 1.5 V ≤ (VIN - VOUT) ≤ 12 V, 25 °C | 2 |
| Line regulation, AMS1117-3.3 | | 1.0 mV | 10 mV | same, full temperature | 2 |
| Load regulation, AMS1117-3.3 | | 3 mV | 15 mV | VIN = 4.75 V, 0 ≤ IOUT ≤ 0.8 A, 25 °C | 3 |
| Load regulation, AMS1117-3.3 | | 7 mV | 25 mV | same, full temperature | 3 |
| Dropout voltage (VIN - VOUT) | | 1.1 V | 1.3 V | ΔVOUT = 1 %, IOUT = 0.8 A, full temperature; note 4 "Dropout voltage is specified up to 0.8A load. For currents over 0.8A dropout will be higher" | 3 |
| Current limit | 900 mA | 1,100 mA | 1,500 mA | (VIN - VOUT) = 1.5 V, full temperature | 3 |
| Minimum load current (row for the adjustable AMS1117) | | 5 mA | 10 mA | (VIN - VOUT) = 1.5 V; note 5 below | 3 |
| Quiescent current (fixed versions) | | 5 mA | 11 mA | (VIN - VOUT) = 1.5 V, full temperature | 3 |
| Adjust pin current (adjustable version) | | 55 µA | 120 µA | IOUT = 10 mA, 1.5 V ≤ (VIN - VOUT) ≤ 12 V | 3 |
| Ripple rejection, AMS1117-3.3 | 60 dB | 72 dB | | f = 120 Hz, COUT = 22 µF tantalum, IOUT = 1 A, VIN = 4.75 V | 3 |
| Thermal regulation | | 0.008 %/W | 0.04 %/W | TA = 25 °C, 30 ms pulse | 3 |
| RMS output noise | | 0.003 % of VOUT | | TA = 25 °C, 10 Hz to 10 kHz | 3 |
| Thermal resistance junction-to-case | | | 15 °C/W | all packages | 3 |
| Thermal resistance, SOT-223 | | | φJA = 90 °C/W | "With package soldering to copper area over backside ground plane or internal power plane φJA can vary from 46°C/W to >90°C/W depending on mounting technique and the size of the copper area." | 2 |
| Thermal shutdown | | 165 °C | | "Thermal protection circuitry will shut-down the regulator should the junction temperature exceed 165°C at the sense point." | 4 |

- Dropout versus load: no curve in the sheet. Besides the 0.8 A row: "Operates Down to 1V Dropout" and "The
  dropout voltage of the device is guaranteed maximum 1.3V, decreasing at lower load currents." (p. 1)
- Note 5 (p. 3): "Minimum load current is defined as the minimum output current required to maintain
  regulation. When 1.5V ≤ (VIN - VOUT) ≤ 12V the device is guaranteed to regulate if the output current is
  greater than 10mA." The minimum-load row is listed for device "AMS1117" (adjustable); the fixed versions
  have the quiescent-current row instead, and their load regulation is specified from 0 A.
- Note 2 (p. 3): "Line and Load regulation are guaranteed up to the maximum power dissipation of 1.2 W for
  SOT-223, 2.2W for TO-252 and 780mW for 8-Lead SOIC. ... Guaranteed maximum power dissipation will not be
  available over the full input/output range."
- Output capacitor (p. 4, "Stability"): "The circuit design used in the AMS1117 series requires the use of
  an output capacitor as part of the device frequency compensation. The addition of 22µF solid tantalum on
  the output will ensure stability for all operating conditions." "Without bypassing the adjustment terminal
  smaller capacitors can be used with equally good results." "To further improve stability and transient
  response of these devices larger values of output capacitor can be used." No ESR range or minimum ESR is
  stated anywhere in the sheet, and ceramic capacitors are not mentioned.
- Protection (p. 4): "Microsecond surge currents of 50A to 100A can be handled by the internal diode between
  the input and output pins of the device. ... If high value output capacitors are used, such as 1000µF to
  5000µF and the input pin is instantaneously shorted to ground, damage can occur."
- Thermal (p. 5): "maximum junction temperature ratings of 125°C should not be exceeded under continuous
  normal load conditions"; junction to tab 15 °C/W; "Thermal resistance from tab to ambient can be as low as
  30°C/W"; Table 1 (1/16" FR-4, 1 oz copper, tab on topside copper): 2500 mm² top and 2500 mm² back 55 °C/W;
  225 mm² top and 2500 mm² back 65 °C/W; 100 mm² top and 2500 mm² back 80 °C/W; 1000 mm² top and no back
  copper 65 °C/W.
- Short-circuit current graph (p. 6): typical curves versus input/output differential; not read here.

---

## A9. 78L05 in SOT-89 as LCSC C347258: UMW 78L05

- Maker: UMW (Youtai Semiconductor; footer "UTD Semiconductor Co., Limited", www.umw-ic.com). UMW's own
  sheet was fetched, so it is the primary source; ST's L78L is added at the end only as a sibling reference.
- Part: UMW 78L05, SOT-89 (order code "UMW 78Lxx", marking 78Lxx, SOT-89, 1000 per reel, p. 21)
- URL: datasheet download on https://jlcpcb.com/partdetail/C347258
- Document: "UMW 78Lxx Linear Integrated Circuit", Jan. 2025, 22 pages

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| Input voltage, absolute maximum | | | 35 V | "for VO=3.3 to 18V" | 2 |
| Power dissipation, SOT-89 | | | 400 mW | absolute maximum table | 2 |
| Junction temperature range (TOPR) | -20 °C | | 120 °C | | 2 |
| Output voltage | 4.8 V | 5 V | 5.2 V | TJ = 25 °C (VI = 10 V, IO = 40 mA) | 4 |
| Output voltage | 4.75 V | | 5.25 V | 7.5 V ≤ VI ≤ 20 V, IO = 1 to 40 mA | 4 |
| Output voltage | 4.75 V | | 5.25 V | 7.5 V ≤ VI ≤ VMAX, IO = 1 to 70 mA; note 2 "Power dissipation<0.75W" | 4, 12 |
| Output voltage, "78LXXA" grade (note 3) | 4.9 V | 5 V | 5.1 V | TJ = 25 °C; 4.85 to 5.15 V over the same line and load ranges | 4, 12 |
| Load regulation | | 11 mV | 60 mV | TJ = 25 °C, IO = 1 to 100 mA | 4 |
| Load regulation | | 5 mV | 30 mV | TJ = 25 °C, IO = 1 to 40 mA | 4 |
| Line regulation | | 8 mV | 150 mV | 7 V ≤ VI ≤ 20 V, TJ = 25 °C | 4 |
| Line regulation | | 6 mV | 100 mV | 8 V ≤ VI ≤ 20 V, TJ = 25 °C | 4 |
| Quiescent current | | 2 mA | 5.5 mA | | 4 |
| Quiescent current change | | | 1.5 mA | 8 V ≤ VI ≤ 20 V | 4 |
| Quiescent current change | | | 0.1 mA | 1 mA ≤ IO ≤ 40 mA | 4 |
| Output noise voltage | | 40 µV | | 10 Hz to 100 kHz | 4 |
| Temperature coefficient of VO | | 0.65 mV/°C | | IO = 5 mA | 4 |
| Ripple rejection | 40 dB | 49 dB | | 8 V ≤ VI ≤ 20 V, f = 120 Hz, TJ = 25 °C | 4 |
| Dropout voltage | | 1.7 V | | TJ = 25 °C | 4 |
| Thermal resistance junction-to-ambient | | n/s | | not given in UMW's sheet (only the 400 mW limit) | |
| Short-circuit or peak current | | n/s | | no number; features say "Short circuit current limiting" | 1 |

- Table header conditions as printed: "(VI=10V, IO=40mA, 0<TJ<25°C, C1=0.33µF, CO=0.1µF, unless otherwise
  specified) (Note 1)". The "0<TJ<25°C" is what the sheet prints.
- Input range in practice: the output-voltage rows are specified from VI = 7.5 V (7 V for line regulation) up
  to 20 V; absolute maximum 35 V.
- Note 1 (p. 12): "The Maximum steady state usable output current and input voltage are very dependent on
  the heating sinking and/or lead temperature length of the package. The date above respresent pulse test
  conditions with junction temperatures as indicated at the initiation of test."
- Capacitors (p. 13, "Typical Application"): C1 0.33 µF at the input, C0 0.1 µF at the output. "Bypass
  capacitors are recommended for optimum stability and transient response and should be located as close as
  possible to the regulators". No minimum, maximum or ESR requirement is stated.
- Features (p. 1): "Maximum output current of 100mA", "Thermal overload protection", "Short circuit current
  limiting".
- Typical graphs (p. 15, read by eye, roughly ±0.1 V and ±5 °C): Fig. 11 "78L05 Dropout Characteristics"
  (Tj = 25 °C): the output reaches 5.0 V at about Vin 6.5 V for Io = 1 mA, 6.75 V for 40 mA and 6.95 V for
  100 mA. Fig. 7 "78L05/12/24 Thermal Shutdown" (Vin = 10 V, Io = 0 mA): the output collapses at about
  TA = 110 to 115 °C. Fig. 9 "Output Characteristics" (Io = 0 mA): output flat at 5 V for Vin up to the
  30 V end of the 78L05 trace.
- Pinning (p. 1): the SOT-89 drawing labels its three leads, in order, Output, GND, Input. It prints no pin
  numbers for SOT-89 and does not label the tab. The TO-92 drawing numbers the same order 1 Output, 2 GND,
  3 Input, and the block diagram (p. 1) and typical application (p. 13) use 3 = input, 1 = output, 2 = GND.

Sibling reference, STMicroelectronics L78L (not the part on the board):

- URL: https://www.st.com/resource/en/datasheet/l78l.pdf, DS0424 Rev 30, August 2024, 41 pages
- Absolute maximum DC input voltage 30 V for VO = 3.3 to 9 V (Table 1, p. 4); operating junction 0 to 125 °C
  (C and AC grades), -40 to 125 °C (AB grade).
- Thermal data (Table 2, p. 4): SOT-89 RthJC 15 °C/W max; RthJA 55 °C/W max with the footnote "Considering
  6 cm² of copper Board heat-sink". TO-92 RthJA 200 °C/W.
- L78L05AB/AC (Table 13, p. 10; VI = 10 V, IO = 40 mA, CI = 0.33 µF, CO = 0.1 µF): VO 4.8/5/5.2 V at 25 °C;
  4.75 to 5.25 V for IO = 1 to 40 mA with VI = 7 to 20 V, and for IO = 1 to 70 mA with VI = 10 V; line
  regulation 150 mV max (VI = 7.3 to 20 V) and 100 mV max (8 to 20 V); load regulation 60 mV max (1 to
  100 mA) and 30 mV max (1 to 40 mA); quiescent current 6 mA max at 25 °C and 5.5 mA max at 125 °C; supply
  voltage rejection 41 dB min, 49 dB typ; dropout voltage 2 V typ (no max).
- L78L05C (Table 4, p. 5): VO 4.6/5/5.4 V at 25 °C, 4.5 to 5.5 V over line and load; dropout voltage 2 V typ.
- Features and description (p. 1): "No external components are required"; "employ internal current limiting
  and thermal shutdown". No thermal-shutdown temperature or short-circuit current is given as a table row;
  the sheet has typical graphs only ("Figure 6. L78L05/12/24 thermal shutdown", p. 15, and "Figure 12. L78L
  short-circuit output current", p. 16), which were not read.

---

## A10. MaxLinear (Sipex/Exar) SP3485EN (LCSC C8963: SP3485EN-L/TR)

- Maker: MaxLinear (formerly Exar, formerly Sipex)
- Part: SP3485EN-L/TR, 8-pin NSOIC, -40 °C to 85 °C (ordering table, p. 9)
- URL: https://www.maxlinear.com/ds/sp3485.pdf (maker's site)
- Document: "SP3485 3.3V Low Power Half-Duplex RS-485 Transceiver with 10Mbps Data Rate", Rev. 2.0.2,
  August 5, 2021, 9 pages
- The JLCPCB download for C8963 is the older Exar issue (SP3485_100_061912, Rev. 1.0.0, June 2012). Where it
  differs it is noted, because parts in stock may have been characterized to either.

Pins (p. 4): 1 RO, 2 RE (active low), 3 DE (active high), 4 DI, 5 GND, 6 A (non-inverting driver output /
receiver input), 7 B (inverting), 8 VCC.

Absolute maximum ratings (p. 2):

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| VCC | | | 6.0 V | | 2 |
| Input voltages, logic | -0.3 V | | 6.0 V | | 2 |
| Input voltages, drivers | -0.3 V | | 6.0 V | | 2 |
| Input voltages, receivers (A, B) | -15 V | | +15 V | printed "±15V"; no statement about VCC = 0 in this section | 2 |
| Outputs, drivers (A, B) | -15 V | | +15 V | printed "±15V" | 2 |
| Outputs, receivers | -0.3 V | | 6.0 V | | 2 |
| Receiver output current | | | ±60 mA | added in Rev. 2.0.2 | 2, 9 |
| Maximum junction temperature | | | 125 °C | | 2 |
| Power dissipation | | | 600 mW | "derate 6.90mW/°C above 70°C" | 2 |
| θJA, 8-pin NSOIC | | 128.4 °C/W | | | 2 |
| ESD, HBM | | | ±2 kV | | 2 |

Electrical characteristics ("Unless otherwise noted: TAMB = TMIN to TMAX and VCC = 3.3V ±5%", pp. 2-3).
Figure 1's load is two resistors R in series across A-B, so R = 50 Ω is a 100 Ω differential load and
R = 27 Ω is 54 Ω:

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| Supply voltage | 3.135 V | 3.3 V | 3.465 V | the "VCC = 3.3V ±5%" test condition; no separate operating-range row | 2 |
| Differential output voltage, unloaded | | | VCC | R = ∞ | 2 |
| Differential output voltage, RS-422 load | 2 V | | VCC | R = 50 Ω (100 Ω across A-B) | 2 |
| Differential output voltage, RS-485 load | 1.5 V | | VCC | R = 27 Ω (54 Ω across A-B) | 2 |
| Change in magnitude of VOD for complementary states | | | 0.2 V | R = 27 Ω or 50 Ω | 2 |
| Driver common-mode output voltage | | | 3 V | R = 27 Ω or 50 Ω | 2 |
| Logic input high (DE, DI, RE) | 2.0 V | | | | 2 |
| Logic input low (DE, DI, RE) | | | 0.8 V | | 2 |
| Logic input current | | | ±10 µA | | 2 |
| Driver short-circuit current, VOUT = HIGH | | | ±250 mA | -7 V ≤ VO ≤ +12 V | 2 |
| Driver short-circuit current, VOUT = LOW | | | ±250 mA | -7 V ≤ VO ≤ +12 V | 2 |
| Maximum data rate (driver) | 10 Mbps | | | RE = VCC, DE = VCC | 2 |
| Driver input to output, tPLH | | 17 ns | 60 ns | Figs. 2 and 9 (RL 54 Ω, CL 15 pF shown in Fig. 2). Rev. 1.0.0: 20 / 40 / 60 ns | 2 |
| Driver input to output, tPHL | | 17 ns | 60 ns | Rev. 1.0.0: 20 / 40 / 60 ns | 2 |
| Differential driver skew, abs(tDO1 - tDO2) | | 2 ns | 10 ns | | 2 |
| Driver rise or fall time | | 5 ns | 20 ns | 10 % to 90 % | 2 |
| Driver enable to output high / low | | 35 / 30 ns | 120 ns | | 2 |
| Driver disable from low / high | | 20 ns | 120 ns | | 2 |
| Driver enable from shutdown | | | 250 ns | CL = 50 pF, RL = 500 Ω | 2 |
| Time to shutdown | 50 ns | 200 ns | 600 ns | RE high and DE low together | 2 |
| Receiver differential input threshold | -0.2 V | | +0.2 V | -7 V ≤ VCM ≤ 12 V | 3 |
| Receiver input hysteresis | | 20 mV | | VCM = 0 V | 3 |
| Receiver output high | VCC - 0.4 V | | | VID = 200 mV, -1.5 mA | 3 |
| Receiver output low | | | 0.4 V | VID = -200 mV, 2.5 mA | 3 |
| Receiver three-state output current | | | ±1 µA | 0 V ≤ VO ≤ VCC, RE = VCC | 3 |
| Receiver input resistance | 12 kΩ | | | -7 V ≤ VCM ≤ 12 V (Rev. 1.0.0 adds typ 15 kΩ) | 3 |
| Input current (A, B), VIN = 12 V | | | 1.0 mA | "DE = 0V, VCC = 0V or 3.6V" | 3 |
| Input current (A, B), VIN = -7 V | | | -0.8 mA | "DE = 0V, VCC = 0V or 3.6V" | 3 |
| Maximum data rate (receiver) | 10 Mbps | | | RE = 0 V, DE = 0 V | 3 |
| Receiver input to output, tPLH | | 40 ns | 100 ns | Rev. 1.0.0: 40 / 70 / 100 ns | 3 |
| Receiver input to output, tPLH | | | 70 ns | TAMB = 25 °C, VCC = 3.3 V | 3 |
| Receiver input to output, tPHL | | 35 ns | 100 ns | Rev. 1.0.0: 40 / 70 / 100 ns | 3 |
| Receiver input to output, tPHL | | | 70 ns | TAMB = 25 °C, VCC = 3.3 V | 3 |
| Differential receiver skew, abs(tRPHL - tRPLH) | | 4 ns | | | 3 |
| Receiver enable / disable times | | 10 ns | 60 ns | | 3 |
| Receiver enable from shutdown | | | 1800 ns | CL = 15 pF, RL = 1 kΩ | 3 |
| Supply current, no load, driver enabled | | 425 µA | 2000 µA | RE, DI = 0 V or VCC; DE = VCC (Rev. 1.0.0: typ 1000 µA) | 3 |
| Supply current, no load, driver disabled | | 300 µA | 1500 µA | RE = 0 V, DE = 0 V (Rev. 1.0.0: typ 800 µA) | 3 |
| Shutdown supply current | | 50 nA | | "In shutdown, the devices typically draw only 50nA" | 7 |

- A/B with VCC = 0: the only statement is the input-current row above, which is specified for "VCC = 0V or
  3.6V" at VIN = +12 V and -7 V. The ±15 V absolute maximum carries no VCC condition.
- Driver (p. 7): "The typical voltage output swing with no load will be 0 volts to 3.3 Volts. With a load of
  54Ω across the differential outputs, the drivers can maintain greater than 1.5V voltage levels." "The
  250mA ISC maximum limit on the driver output allows the SP3485 to withstand an infinite short circuit over
  the -7.0V to 12V common mode range without catastrophic damage to the IC."
- Receiver fail-safe (p. 7): "The receiver is equipped with a fail-safe feature that guarantees the receiver
  output will be in a HIGH state when the input is left unconnected."
- Receive truth table as printed in Rev. 2.0.2 (p. 7): RE = 0, DE = X: VA - VB "-50mV" gives RO = 1;
  "-200mV" gives RO = 0; "Open/Shorted" gives RO = 1 (RE and DE shown as X); RE = 1, DE = 1: High-Z;
  RE = 1, DE = 0: Shutdown. The rows carry no ≥ or ≤ signs. The DC table two pages earlier still gives the
  threshold as -0.2 V min, +0.2 V max, so the table and the truth table do not say the same thing about a
  shorted or idle (0 V differential) bus. Rev. 1.0.0's truth table reads "+0.2V" gives 1, "-0.2V" gives 0,
  "Inputs Open" gives 1, with no "Shorted" entry.
- Thermal shutdown: not mentioned anywhere in either revision (no thermal-protection feature, limit or
  description; only the 125 °C maximum junction temperature and the short-circuit current limit).
- Shutdown (p. 3 note 1, p. 7): "the part is guaranteed not to enter shutdown if RE is high and DE is low
  for less than 50ns. If the inputs are in this state for at least 600ns, the parts are guaranteed to enter
  shutdown." "the receiver and driver times increase significantly when coming out of shutdown."
- Test generator for the timing figures (p. 5): "PRR = 250kHz, 50% duty cycle, tR < 6.0ns, ZO = 50Ω".
- Revision history (p. 9): Rev. 2.0.0 (06/27/16) "Update timing specifications ... Update typical supply
  current information ... Update transmit and receive truth tables on page 7. Update Receiver section";
  Rev. 2.0.1 (09/06/17) "Remove GND from Differential Output Voltage min ... Added maximum junction
  temperature, package power dissipation and ESD rating"; Rev. 2.0.2 (08/05/21) removed the receiver "Short
  circuit current" row (Rev. 1.0.0 had 7 mA min, 60 mA max for 0 V ≤ VCM ≤ VCC).
