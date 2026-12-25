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
