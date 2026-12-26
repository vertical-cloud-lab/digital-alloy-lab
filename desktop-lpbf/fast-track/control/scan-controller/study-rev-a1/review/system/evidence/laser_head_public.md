# Laser and scan head at their interfaces: what the makers' public documents say

Evidence for the system review (`../README.md`), read 2026-12-25. Research only: nothing was measured, no vendor
was contacted, and no maker's PDF was saved in the repository. Every quote is linked to where it was read. Quotes
are verbatim with line breaks and end-of-line hyphens removed; "(sic)" marks the makers' own typos.

Units in question:

- **Laser:** IPG YLR-400-SM-EOS, built 2015 in Germany, 6U water-cooled 19-inch chassis. Its panel has INTERLOCK
  and RESET (both M12), MODULATION INPUT (BNC), RS-232 and ANALOG CONTROL (DA-15) connectors
  (`fast-track/sourcing/2026-12-11-laser-and-used-parts.md`).
- **Scan head:** SCANLAB hurrySCAN 25, XY2-100 (digital) version.

## Read this first

1. **No public document found describes the EOS variant.** The guide P21-010106, which a reseller hosts under a
   file name containing `ylr_200_sm_eos`, is the generic *YLR-Series User Guide*. Its title page reads "Part
   Number: P21-010106, YLR-Series SLED 3.0", "Published: April 2015", "Revision: B". Its text never contains "EOS",
   "BNC", "D-sub", "15-pin" or "M12" (searched). Its model table (Table 2-2, p. 2-2) lists 3U, 4U and 6U chassis from
   YLR-20 to YLR-1000 and has no 6U water-cooled chassis and no -SM-EOS model. Its rear-panel figure shows Harting
   24-pin and 7-pin connectors and Ethernet. So each laser answer that cites it comes from a **generic YLR guide
   of the right year**, not from an EOS-variant guide. Its pin numbers do not carry over to the lab's unit. Its
   behavior probably does, but nothing public confirms that.
2. The same guide says the model's numbers are in a sheet that ships with the laser: "all specifications for your
   specific model are listed in the supplemental document titled SPECIFICATION YTTERBIUM FIBER LASER included with
   the product" (p. 2-10). No such sheet for the YLR-400-SM-EOS was found in public.
3. **No hurrySCAN 20, 25 or 30 manual was found in public.** The scan head answers come from SCANLAB's hurrySCAN 10
   manual (2008, same family, 10 mm aperture), the series data sheet (2014, names the hurrySCAN 25), the pin-out
   sheet for the hurrySCAN 20, 25 and 30, and SCANLAB's RTC4 and RTC5 board manuals.

## Sources

| Key | Document | Model and year it covers | Where read |
|---|---|---|---|
| IPG-2015 | IPG Photonics, *YLR-Series User Guide*, P21-010106, Rev. B, DCO 956 | generic YLR series ("SLED 3.0"), April 2015 | [reseller copy](https://www.artisantg.com/info/ipg_photonics_ylr_200_sm_eos_manual_2026310131237.pdf); a 188-page copy with the same 2015 copyright is on [manualslib](https://www.manualslib.com/manual/1808216/Ipg-Photonics-Ylr-Series.html) |
| IPG-2012 | IPG Photonics, *YLR-Series User Guide*, P21-010078, Rev. A, DCO 524 | generic YLR series, February 2012 | [docshare copy](http://docshare04.docshare.tips/files/25907/259076862.pdf); also [manualslib](https://www.manualslib.com/manual/1315720/Ipg-Ylr-Series.html) |
| IPG-200AC-2009 | IPG Laser GmbH, *User's Guide, Ytterbium Fiber Laser, Model YLR-200-AC*, Rev. Date 08-12-2009 | one German-built, air-cooled 200 W model, 2009 | [manualslib](https://www.manualslib.com/manual/2430464/Ipg-Ylr-200-Ac.html) |
| IPG-6000-2005 | IPG Laser GmbH, *YLR-6000 User Guide*, Rev. Date 12-06-2005 | German-built 6 kW multi-module laser, 2005 (a different class; context only) | [university wiki copy](https://wiki.ptw.hv.se/images/0/00/MANUAL_YLR-6000_SN_6070550_Permanova.pdf) |
| IPG-SM-2007 | IPG Photonics brochure *Single Mode Fiber Lasers* | YLR-50, -100, -200, YLR-500-SM, YLR-1000-SM; PDF dated 2007 | [distributor copy](https://www.laser-concierge.com/productsearch/welding/IPG/img/YLR_SM/IPG_YLR_SM.pdf) |
| IPG-SM-2012 | IPG Photonics data sheet *YLR-SM Fiber Laser, 2012 Series* | YLR-100, -300, -500 (AC and WC), YLR-1000-Y12; 01/12 | [distributor copy](http://download.rockweld.cz/IPG-Laser/PROSPEKT/YLR_SM_Series_IPG.pdf) |
| HS10-2008 | SCANLAB, *Installation and Operation, hurrySCAN 10* (digital, 1064 nm), Rev. 2.6 e | hurrySCAN 10 with XY2-100, December 2008. **Not the 25** | [manualslib](https://www.manualslib.com/manual/2601211/Scanlab-Hurryscan-10.html) |
| HS-DS-2014 | SCANLAB data sheet *hurrySCAN III, hurrySCAN II, hurrySCAN* | the series, including hurrySCAN 20, 25 and 30; 12/2014 | [SCANLAB](https://www.scanlab.de/sites/default/files/2020-08/06_hurrySCAN_scan%20head%20series.pdf); read from a [distributor copy](https://photonics.laser2000.co.uk/wp-content/uploads/2021/08/06_hurrySCAN_scan-head-series.pdf) |
| HS-2026 | SCANLAB brochure *hurrySCAN* and product pages | hurrySCAN II 7, hurrySCAN 20 and 30; 11/2026 (the 25 is no longer listed) | [brochure](https://www.scanlab.de/sites/default/files/2026-11/SCANLAB-hurrySCAN-EN.pdf), [hurrySCAN 20 page](https://www.scanlab.de/en/products/scan-systems/hurryscan/standard-series/hurryscan-20), [hurrySCAN 30 page](https://scanlab.de/en/products/scan-systems/hurryscan/standard-series/hurryscan-30) |
| HS-PIN-2021 | SCANLAB, *hurrySCAN 20, 25, 30: Standard Connector Positions and Pin-Outs* | hurrySCAN 20, 25, 30; copyright 2021 | [SCANLAB](https://www.scanlab.de/sites/default/files/2020-10/pin-out-hurrySCAN-20-30mm.pdf) |
| RTC4-2006 | SCANLAB, *RTC 4 PC Interface Board: Installation and Operation*, Doc. Rev. 1.3 e | RTC4 board, July 2006 | [manualslib](https://www.manualslib.com/manual/1581336/Scanlab-Rtc-4.html) |
| RTC5-2014 | SCANLAB, *RTC 5 PC Interface Board: Installation and Operation*, Doc. Rev. 1.9 e | RTC5 boards, September 2014 | [manualslib](https://www.manualslib.com/manual/2909604/Scanlab-Rtc-5-Pc-Interface-Board.html) |
| SMC-2022 | Novanta (Cambridge Technology), *ScanMaster Controller: User Manual*, document 1040-0011, Appendix F "XY2-100 Protocol Interface" | **another maker's** XY2-100 controller; revision history runs to April 2022 | [Novanta](https://novantaphotonics.com/wp-content/uploads/2022/04/SMC-Hardware-Reference-Manual.pdf) |

How they were read. The IPG-2015, IPG-2012, IPG-6000-2005, IPG-SM, HS-DS-2014, HS-2026, HS-PIN-2021 and SMC-2022
quotes were taken from the PDFs' text in a temporary folder outside the repository. The IPG-200AC-2009, HS10-2008,
RTC4-2006 and RTC5-2014 quotes were read page by page from manualslib's page text, which scrambles tables. Those
were taken as short fragments, and the ones the answers rest on were checked in a second pass. The one place where
a pairing is reconstructed from the order of fragments (the RTC4 bit table) is flagged. manualslib page links use
`?page=N`, which matches the page number printed in each manual's footer.

Status words used below, as asked: **quoted**, **inferred from the quote**, **not found**.

---

## Laser (IPG YLR series)

For L1 to L8, "generic 2015 guide" means IPG-2015. None of it is EOS-variant text (see "Read this first").

### L1. Control modes: EMOD/DMOD, EEC/DEC, EGM/DGM, ELE/DLE

**Answer.** EMOD/DMOD switch "the modulation mode" on and off, EEC/DEC the analog current control input, EGM/DGM an
internal pulse generator gated by the modulation input, and ELE/DLE hardware (pin) control of emission. All eight are
refused while emission is on with `ERR: Emission is ON!`; an unknown string gets `BCMD`. The only power-up default
stated is Hardware Emission Control Enabled. Whether settings survive a power cycle is not stated.

**Source class.** Generic 2015 guide; the 2012 guide and the 2009 German YLR-200-AC guide have the same commands.

**Quotes.**

- "DMOD Disable Modulation — Disables the modulation mode." Response: "“DMOD” or “ERR: Emission is ON!”" — IPG-2015,
  p. 3-3, Table 3-3 ([link](https://www.artisantg.com/info/ipg_photonics_ylr_200_sm_eos_manual_2026310131237.pdf)).
  The EMOD, EEC, DEC, EGM, DGM, ELE and DLE rows give the same refusal.
- "EEC Enable External Control — Enables the analog current control input." — IPG-2015, p. 3-3, Table 3-3.
- "EGM Enable Gate Mode — Enables internal pulse generator gated by signal applied to modulation input." — IPG-2015,
  p. 3-3, Table 3-3.
- "ELE Enable Hardware Emission Control — Enables hardware emission control." — IPG-2015, p. 3-3, Table 3-3.
- "If a CR terminated string is received, but a valid command is not found, a response of "BCMD" is sent." —
  IPG-2015, p. 3-2.
- "Sent: “SDC 34.2” Response: “ERR: External control enabled” (The setpoint is unchanged.)" — IPG-2015, p. 3-7,
  Table 3-3. So a serial power setpoint is refused while analog control is enabled.
- "Default Setting: To set “Hardware Emission Control Enabled” send the command "ELE" via RS-232 interface or
  select it in setting menu using Touch Screen display." — IPG-2015, p. 2-29, Table 2-9, footnote a.
- "To use this pin, external emission control must be enabled (ELE command)." (pin 18, Emission Enable) — IPG-2015,
  p. 2-20, Table 2-6, footnote d.
- "Default Setting: To set “External Aiming Beam Control Enabled” send the command “EEABC” via RS-232 interface" —
  IPG-2012, p. 33, Table 6 footnote
  ([link](http://docshare04.docshare.tips/files/25907/259076862.pdf)).
- "NOTE: If External Control is selected the Modulation will be automatically enabled." — IPG-200AC-2009, p. 23,
  front-panel menu ([link](https://www.manualslib.com/manual/2430464/Ipg-Ylr-200-Ac.html?page=23)). This is the
  only German-built YLR guide found. Neither generic guide repeats the note.
- "Default setting. To set "Hardware Emission Control Enabled" send the command "ELE" via RS-232 interface." —
  IPG-200AC-2009, p. 19, footnote
  ([link](https://www.manualslib.com/manual/2430464/Ipg-Ylr-200-Ac.html?page=19)).

**Status.** What each command does, the refusal reply, `BCMD`, the SDC refusal, the hardware-emission default:
quoted. Power-up state of the modulation, analog and gate modes: not found. Kept across a power cycle: not found.
Reply to EMON when hardware emission control is enabled: not found (the EMON row lists only "EMON").

**Applies to the lab's unit.** Likely for the serial commands (the 2009 German guide and both generic guides agree),
unknown for defaults.

**Repository.** `ftctl/hw/ylr_ac.py` takes 'ERR: Emission is on' from a third-party mock; the maker's string is
`ERR: Emission is ON!`. Its 'ERR: Keyswitch in remote' reply to EMON/EMOFF is in neither guide. The 2012 guide,
which `ftctl/hw/ipg.py` cites, lists no "Emission is ON" replies at all. `ipg.py`'s `configure()` (EEC, EMOD, DGM,
DLE, ABF) agrees with the guides and has to run with emission off.

### L2. Modulation input: disabled, enabled, open, levels and speed

**Answer.** The guide defines the mode with modulation and gate disabled as one where output is set by command
alone, and says that in modulation mode emission "is turned on/off" by the modulation signal. So with modulation
disabled the laser should emit continuously whatever the input does, and with it enabled a low or absent signal
should mean no light, but neither is said in those words. The input is an isolated pair, 5 to 24 VDC, sinking
6 mA, 20 µs typical response. Open-input behavior, pull-down, threshold, minimum pulse and rise or fall time are
not stated. A maximum frequency appears only in brochures for other models: 50 kHz, or 5 kHz for the larger
single-mode units.

**Source class.** Generic 2015 guide for the behavior and levels; IPG brochures (2007, 2012) for frequency.

**Quotes.**

- "Standalone Mode (Modulation and Gate control disabled)" then "The value of pump LD current (controls output
  power) is controlled by: Sending a RS-232 command, or Sending an Ethernet command" — IPG-2015, p. 2-32.
- "Laser emission is turned on/off by the user-generated “Modulation” signal applied to pins 15-16 of External
  Interface Connector." — IPG-2015, p. 2-32, "Modulation Mode".
- "Continuous Mode (Pulse mode is disabled) laser generates CW emission (except for Gate mode)." — IPG-2015, p. 2-32.
- Pin 15 row: "Modulation + | Digital Input | 5 to 24 VDC | 6 mA (sink) | 20 µs | 5 -24 VDC Input." Pin 16:
  "Modulation - | Return | Return for signal on pin 15." — IPG-2015, p. 2-19, Table 2-6.
- "Two differential modulation signals on pins 15 and 16 are also isolated." — IPG-2015, p. 2-26.
- "Modulation mode must be enabled and can be used in either Local or Remote Control modes of operation. Review the
  product specification for allowable modulation settings specific to your product." — IPG-2015, p. 2-21, Table 2-7.
- "Also, the modulation signal is not intended to be used for functional safety or as a safety device." — IPG-2015,
  p. 2-21, Table 2-7.
- Figure 2-12, "YLR-Series Timing" (IPG-2015, p. 2-25; a drawing, read from the image): the Modulation and P_out
  traces are both marked OFF until modulation pulses start, at least 1 ms after Emission Enable, and P_out then
  follows the modulation pulses.
- Figure 2-13 (IPG-2015, p. 2-27; a drawing): pin 15 is fed by a "Function Generator, Amplitude 5V-24V" with pin 16
  as "Generator Return".
- Pin 15 signal level "CMOS to 24 VDC" — IPG-2012, p. 30, Table 4
  ([link](http://docshare04.docshare.tips/files/25907/259076862.pdf)).
- "Pump current switching on and off is performed by means of modulation signal applied to corresponding pins of
  the External Interface Connector" — IPG-200AC-2009, p. 19
  ([link](https://www.manualslib.com/manual/2430464/Ipg-Ylr-200-Ac.html?page=19)).
- "Max. Modulation Frequency, kHz": 50 for YLR-100, -300 and -500 (AC and WC), 5 for YLR-1000-Y12 — IPG-SM-2012,
  p. 2, table row ([link](http://download.rockweld.cz/IPG-Laser/PROSPEKT/YLR_SM_Series_IPG.pdf)).
- "Direct Modulation | kHz | 0-50 | 0-50 | 0-50 | 0-5 | 0-5" for YLR-50, YLR-100, YLR-200, YLR-500-SM, YLR-1000-SM.
  The YLR-500-SM there is "6RU 19”", water-cooled — IPG-SM-2007, specification table
  ([link](https://www.laser-concierge.com/productsearch/welding/IPG/img/YLR_SM/IPG_YLR_SM.pdf)).

**Status.** Mode definitions, levels, drive, 20 µs: quoted. "Modulation disabled means continuous emission
regardless of the input": inferred from the quote. "Modulation enabled and input low or open means no output":
inferred from the quote (the figure, and a current-sinking isolated input that gets no current when open).
Internal pull-down or pull-up, threshold, minimum pulse width, rise and fall time: not found. Maximum frequency:
quoted for other models only; not found for the YLR-400-SM-EOS.

**Applies to the lab's unit.** Mode behavior likely. Levels unknown: the lab's unit takes modulation on a BNC, which
no document found describes. Bandwidth unknown: the 2007 brochure's 6U water-cooled single-mode unit is the nearest
match to the lab's chassis, and it is listed at 0-5 kHz, not 50 kHz.

**Repository.** `control/README.md` §5 and `scan-controller/design/spec.md` give "5-24 V CMOS, 6 mA sink, 20 µs,
≤ 50 kHz", and the README calls 50 kHz "the guide's". Neither guide gives a modulation frequency: the 50 kHz is
from IPG brochures for US-built units up to 500 W. "CMOS" is the 2012 guide's word; the 2015 guide says "5 to
24 VDC". `ylr_ac.py`'s rule "modulation enabled and gate low gives zero output" matches the inference above and
is not a quoted statement.

### L3. Analog power input

**Answer.** In the generic guides the input is 1-10 VDC for 10-100 % of setpoint (pump current), sinks 1 mA
(about 10 kΩ if resistive), and responds in 20 µs typical (2015) or 100 µs (2012); output "is proportional" to the
voltage. The lowest settable current is model data read with RNC (the example is 10.0 %); the serial setpoint also
accepts 0. What the laser does at 0 V, between 0 and 1 V, or with the input open is not stated. IPG recommends
holding the pin at 0 V whenever emission, the supply or mains is off.

**Source class.** Generic 2015 guide, with the 2012 guide and two German guides for comparison.

**Quotes.**

- Pin 12 row: "Analog Input to Control Current | Analog Input | 1-10 VDC | 1 mA (sink) | 20 µs | Analog Input 1-10
  VDC = 10 – 100% Setpoint" — IPG-2015, p. 2-19, Table 2-6. Pin 14: "Isolated Analog Com | Return for signals on
  pins 12, 13."
- Same row with "100 µs" — IPG-2012, p. 30, Table 4.
- "The output power is proportional to the analog voltage being supplied to the device." — IPG-2015, p. 2-21,
  Table 2-7.
- "IPG recommends the integrator sets the voltage on this pin to zero volts when the emission, laser power supply,
  or the laser main power (VAC) is OFF." — IPG-2015, p. 2-21, Table 2-7.
- "IPG also recommends the integrator use a analog voltage source capable of supplying a clean/stable signal."
  (sic) — IPG-2015, p. 2-21, Table 2-7.
- "The value of pump LD current value is controlled by the voltage applied between pins 12 and 14 of the External
  Interface Connector" (sic) — IPG-2015, p. 2-32, "External (Analog) Power Control".
- "RNC Read Minimum Current Setpoint — Reads the minimum current setpoint that can be set in the laser." Example:
  "“RNC: 10.0” (Indicates that the minimum setpoint is 10.0 %)" — IPG-2015, p. 3-5, Table 3-3.
- "The setpoint must be below 100% and above the minimum current setpoint." and "The current can also be set to
  0." — IPG-2015, p. 3-7, SDC row.
- "The laser diodes remain inactive until a separate Laser Enable signal transitions high and an output power
  level set to a non-zero value." — IPG-2015, p. 2-18.
- "The signal is active when the emission is turned ON and remains active even if the laser output is set at
  “zero” and no actual laser emission is present." (Emission ON output) — IPG-2015, p. 2-22, Table 2-7.
- Figure 2-13 (IPG-2015, p. 2-27; a drawing): pin 12 is fed by a "DAC 1VDC-10VDC".
- "Analog Input 1-10 VDC: 1 V – 10 % of max. current; 10 V – max. current." — IPG-200AC-2009, p. 17
  ([link](https://www.manualslib.com/manual/2430464/Ipg-Ylr-200-Ac.html?page=17)). The page text does not show
  clearly which pin the row belongs to.
- A different scaling on a different class of German-built IPG laser: "0V - 10 V corresponds to 0 % - 100% Pump
  Current" and "Response Time ≤ 50 µs" — IPG-6000-2005, p. 18; "The laser starts emission after the pump current
  exceeds approximately 7%." — IPG-6000-2005, p. 44
  ([link](https://wiki.ptw.hv.se/images/0/00/MANUAL_YLR-6000_SN_6070550_Permanova.pdf)).

**Status.** Range, scaling, drive current, response time, RNC and the SDC limits: quoted. Input impedance of about
10 kΩ: inferred from the quote (1 mA at 10 V; the guide gives a current, not a resistance). Output at 0 V, below
1 V, or with the input open: not found. Minimum voltage that gives light: not found (only the serial minimum, read
with RNC).

**Applies to the lab's unit.** Scaling likely (three YLR guides agree) but worth measuring, because the kW-class
German guide uses 0-10 V for 0-100 %. Connector and pin-out (DA-15) unknown.

**Repository.** `control/README.md` §5 and `design/spec.md` say "1 mA, 100 µs": that is the 2012 figure, and the
2015 guide says 20 µs (`review/installed/sources/FACTS.md` already has 20 µs). `ylr_ac.py` assumes a command below
the RNC minimum gives zero output; the guide says that only of the serial setpoint's accepted range.

### L4. STA status bits

**Answer.** STA returns a 32-bit word. In the 2015 guide: bit 2 emission on, bit 4 analog power control enabled,
bit 11 power supply off, bit 12 modulation enabled, bit 16 gate mode enabled, bit 18 hardware emission control
enabled, bit 21 keyswitch in REM, bit 3 high back reflection, bit 30 fiber interlock. No bit is named for the
external (door) interlock loops; bit 11, power supply off, is the indirect sign.

**Source class.** Generic 2015 guide (table quoted in full); differences from the 2012 guide listed after it.

**Quotes.** "Read device status — The status is reported as a bit-encoded 32-bit word. Undefined bits or bits
defined as “Reserved” can be in any state and should be ignored." — IPG-2015, p. 3-8. Example on the same page:
"4100 = 0x1004, so bits 2 and 12 are set. This means that emission is on and modulation is enabled."

Table 3-4, "Bit Meanings", IPG-2015, pp. 3-9 to 3-11
([link](https://www.artisantg.com/info/ipg_photonics_ylr_200_sm_eos_manual_2026310131237.pdf)):

| Bit | 0 = | 1 = | Guide's footnote |
|---|---|---|---|
| 0 | "Normal Operation" | "Command Buffer Overload" | |
| 1 | "Normal Operation" | "Overheat" | |
| 2 | "Emission Off" | "Emission On" | |
| 3 | "Back Reflection OK" | "High Back Reflection Level" | |
| 4 | "Analog Power Control Disabled" | "Analog Power Control Enabled" | |
| 5 | "Normal Operation" | "Pulse Too Long" | QCW models only |
| 6, 7 | "Reserved" | | |
| 8 | "Aiming Beam OFF" | "Aiming Beam ON" | |
| 9 | "Normal Operation" | "Pulse too Short" | |
| 10 | "CW Mode" | "Pulsed Mode" | QCW models only |
| 11 | "Power Supply ON" | "Power Supply OFF" | |
| 12 | "Modulation Disabled" | "Modulation Enabled" | |
| 13, 14 | "Reserved" | | |
| 15 | "Emission is out of the 3 second start-up state." | "Emission is in the 3 second start-up state." "(in ON position of the Keyswitch only)" | touch-screen models only |
| 16 | "Gate Mode Disabled" | "Gate Mode Enabled" | |
| 17 | "Normal Operation" | "High Pulse Energy" | QCW models only |
| 18 | "Hardware Emission Control Disabled" | "Hardware Emission Control Enabled" | |
| 19 | "Normal Operation" | "Power Supply Failure" | |
| 20 | "Front Panel Display is Unlocked" | "Front Panel Display is Locked" | touch-screen models only |
| 21 | "Keyswitch is in ON position" | "Keyswitch is in REM position" | touch-screen models only |
| 22 | "Waveform Pulse Mode OFF" | "Waveform Pulse Mode ON" | pulse-shaping option only |
| 23 | "Normal Operation" | "Duty Cycle Too High" | QCW models only |
| 24 | "Normal Operation" | "Low Temperature" | |
| 25 | "Normal Operation" | "Power Supply Alarm" | |
| 26, 28 | "Reserved" | | |
| 27 | "Hardware Aiming Beam Control Disabled" | "Hardware Aiming Beam Control Enabled" | |
| 29 | "Normal Operation" | "Critical Error" | |
| 30 | "Fiber Interlock OK" | "Fiber Interlock Active" | |
| 31 | "Normal Operation" | "High Average Power" | QCW models only |

Differences in the 2012 guide (IPG-2012, pp. 48-49): bit 0 "Reserved"; bit 2 "Emission On or starting"; bit 4
"External Control Mode Enabled"; bit 5 "Reserved"; bit 6 "Module Disconnected"; bit 25 "Power Supply Failure 2";
bit 30 "Optical Interlock active"; bit 31 "Average Power too High". The 2015 troubleshooting table still names
"Module Disconnected (Bit 6)" (p. 5-2), although its bit table marks bit 6 reserved.

On the interlock: "No power supply. Bit 11." "This means that the internal power supply is switched off." "Make
sure that EMERGENCY button on laser front panel is released" and that "the safety interlock channels of the
External Interface Connector are in appropriate state." — IPG-200AC-2009, p. 25
([link](https://www.manualslib.com/manual/2430464/Ipg-Ylr-200-Ac.html?page=25)).

**Status.** The table: quoted. "No STA bit for the external interlock loops; bit 11 is the indirect sign": inferred
from the quote (the 2009 guide's bit 11 text). Whether the EOS firmware uses the 2012 or the 2015 meanings: not
found.

**Applies to the lab's unit.** Likely for bits 1 to 4, 11, 12, 16, 18, 19, 24, 29 and 30, which keep their meaning
from 2009 to 2015. Unknown for bits 0, 6, 15, 20, 21, 25 and 31, which changed or depend on the front panel.

**Repository.** `ftctl/hw/ipg.py`'s `STA_BITS` is the 2012 list. Against the 2015 guide: bit 0 is not listed, bit 6
is reserved, bit 25 is an "alarm", bit 31 is QCW-only, and bit 15 applies with the keyswitch in ON only.
`ylr_ac.py`'s simulator shows an open interlock as bit 11, which matches the 2009 German guide.

### L5. Interlock and keyswitch

**Answer.** The generic guides describe two loops (pins 1-4 and 2-3) for potential-free contacts rated above 1 A at
24 VDC. Opening them removes power from the diodes and switches the internal main supply off, in under 500 ms
typical for CW units (up to 1000 ms with one discharge channel failed, 2012). The laser does not restart when the
loops close: both pairs must have opened and closed again, then the Start contact must be operated, then emission
enabled. The keyswitch has three positions: remote, off, local.

**Source class.** Generic 2015 guide, with the 2012 guide for two numbers.

**Quotes.**

- "YLR lasers include an Interlock Safety Circuit that uses a dual-channel system with monitored output and manual
  reset." — IPG-2015, p. 2-18.
- "When you open the Interlock, the safety circuit opens and power to the laser diodes is removed." — IPG-2015,
  p. 2-18.
- "Close the dual channel interlock (on 24-pin connector: pin1 is connected with pin4 and pin2 is connected with
  pin3). Otherwise, the internal main power supply is switched off and the emission cannot be turned on." —
  IPG-2015, p. 2-18.
- "Once any of the pairs of the mentioned above contacts is opened, you cannot switch the lasers power supply on
  until the second pair is opened and then both pairs are closed." — IPG-2015, p. 2-18.
- "If you close the interlock (the Emergency Stop button is also released) and a fault is not detected, press the
  Start button to connect the remote start contacts, which enables the main power supply." — IPG-2015, p. 2-18.
- "When you open the interlock or a fault is detected, the laser diodes are disconnected from the main power
  supply. The Power Supply Active signal enters a low state." — IPG-2015, p. 2-18.
- "A detected fault is latched and circuits open the monitored manual reset loop, thus preventing the laser from
  being restarted until the fault is addressed." — IPG-2015, p. 2-18.
- "If the remote Start button is shorted (this is the equivalent of holding in the Start button), the circuit does
  not reset when the interlocks are closed until the safety circuit processes both channels open and then closed"
  — IPG-2015, p. 2-18.
- "Start of restart cannot occur after activation of a safeguard until safeguard is re-established and separate
  deliberate action occurs." (sic) — IPG-2015, p. 1-4.
- "If the laser is emitting and a stop is initiated by a safeguard, the stored energy for the laser is discharged."
  — IPG-2015, p. 1-4. Same page: "The safety functions are implemented exclusively in hardware".
- Pins 1-4: "Contact Closure", "< 500 ms CW", "<1.2 s QCW", "Emergency Shutdown according to ISO 13849-1 Cat.3 PL
  d." Footnote a: "Connection of potential free contacts only. External contact closure must be rated to > 1A /24
  VDC." — IPG-2015, pp. 2-19 and 2-20, Table 2-6.
- "If the connections between pins 1-4 or 2-3 are breeched by a door interlock or other means, laser emission is
  prevented." (sic) — IPG-2015, p. 2-21, Table 2-7.
- "Interlock response time (500 ms and 1.2s QCW models) must be additionally considered to ensure the safe state
  of the device." — IPG-2015, p. 2-23, Table 2-8, footnote b.
- "If one of the two discharging channels fails (single fault condition) the interlock response time will be
  increased to ≤1000 ms." — IPG-2012, p. 30, Table 4, footnote 3.
- "absolute maxim frequency of safety interlock operations 50 cycles/min" (sic) — IPG-2012, p. 29.
- Interlock row: "The 24VDC signal will be isolated from the laser system." — IPG-2012, p. 30, Table 4.
- Figure 2-12 (IPG-2015, p. 2-25; a drawing): PS_ACTIVE falls 0.5 s after E-STOP is pressed; Start may be pressed
  again 1 s or more after E-STOP is released; Emission Enable may rise 800 ms or more after Start is released.
- Keyswitch: "Left position — Chassis Powered On, Remote Control Mode", "Central position — Chassis powered Off",
  "Right position — Chassis Powered On, Local Control Mode" — IPG-2015, p. 2-4, Table 2-3.
- "You cannot switch between ON and REM without moving position into OFF and then waiting a few seconds." —
  IPG-2015, p. 2-24.
- Front-panel E-stop: "Temporarily suspends power to the laser module. When active, the main DC power supply is
  disabled." — IPG-2015, p. 2-4, Table 2-3.

**Status.** Two loops, contact rating, what opening does, the 500 ms figure, no restart without both pairs cycling
and a new Start: quoted. That emission must also be enabled again after the restart: inferred from the quote
("separate deliberate action", and diodes inactive until Laser Enable). How the M12 INTERLOCK and RESET connectors
on the EOS unit are wired, their voltage and current, and whether RESET stands in for the Start contact: not found.

**Applies to the lab's unit.** The two-channel, manual-reset behavior is likely: the unit has separate INTERLOCK
and RESET connectors, which fits "monitored output and manual reset". Pin-out, levels and timing are unknown.

**Repository.** `control/README.md` §5 and `ftctl/interlock.py` agree with the guides. The README's "< 500 ms" is
the typical CW figure; the 2012 guide allows up to 1000 ms after a single fault.

### L6. Emission start-up

**Answer.** The guides give no delay from EMON to light in remote operation. The "3 second start-up state" is a
status bit that applies "in ON position of the Keyswitch only", that is, in local mode on models with a touch
screen. Nothing is said about sending EMON while the modulation input is already high.

**Source class.** Generic 2015 guide.

**Quotes.**

- Bit 15: "Emission is in the 3 second start-up state." "(in ON position of the Keyswitch only)", footnote "Lasers
  with Touch-Screen Display only" — IPG-2015, pp. 3-9 to 3-11, Table 3-4.
- Emission indicator, "Local Control Mode: The indicator blinks for a short period after emission is enabled and
  before laser radiation is emitted." "Remote Control Mode: The indicator is lit once emission is enabled." —
  IPG-2015, p. 2-4, Table 2-3.
- "EMON Start Emission – Starts emission." Response: "EMON" — IPG-2015, p. 3-3, Table 3-3.
- Pin 18: "Emission Enable | Digital Input | 5 to 24 VDC | 6 mA (sink) | 120ms | Positive edge activates emission
  in Remote Control Mode." — IPG-2015, p. 2-20, Table 2-6.
- "Press the Emission Button and you are asked to confirm the emission startup process by pressing OK." (touch
  screen) — IPG-2015, p. 2-39, Table 2-12.
- Figure 2-12 (IPG-2015, p. 2-25; a drawing): Emission Enable 800 ms or more after Start is released; analog
  control and modulation 1 ms or more after Emission Enable.
- ROP returns "“Off” if the emission is off, or “Low” if the power is below the reliable measurement threshold of
  the laser." — IPG-2015, p. 3-6, Table 3-3.

**Status.** The bit 15 text, the indicator text, the 120 ms and the figure's times: quoted. A 3 s delay in remote
mode: not found. Behavior at EMON with the gate already high: not found. From the timing figure, the maker's
intended order is emission enable first and modulation at least 1 ms later: inferred from the quote.

**Applies to the lab's unit.** Unknown.

**Repository.** `ylr_ac.py` models `STARTUP_S = 3.0` from bit 15 for every mode. The guide limits bit 15 to the
keyswitch's ON (local) position.

### L7. Back reflection and other trips

**Answer.** High back reflection switches emission off and latches STA bit 3 until RERR (or the panel reset). The
threshold is "pre-installed" and not given. Overheat, low temperature, module and supply faults switch the supply
and emission off; a fiber-interlock fault switches the main supply off. No document found says anything about a
beam held on one spot.

**Source class.** Generic 2015 guide; the 2009 German guide says the same for back reflection.

**Quotes.**

- "High Back Reflection (Bit 3) Result: Laser emission is switched off. Cause: The back reflected power exceeded
  the pre-installed maximal applicable level." — IPG-2015, p. 5-3, Table 5-1.
- "Check if the focus position is correctly adjusted and that there are no surfaces, which can lead to the high
  level of back reflection. Reset the error using RS-232 (“RERR” command) or touch-screen display on the front
  panel." — IPG-2015, p. 5-3, Table 5-1.
- "Optical Interlock (Bit 30) Result: The internal main power supply is automatically switched off." — IPG-2015,
  p. 5-1, Table 5-1.
- "Overheat (Bit 1) Result: The power supply and laser emission is switched off." — IPG-2015, p. 5-2, Table 5-1.
- "Critical Error (Bit 29)": "Neither reset command (“RERR”) nor restart of the device clears this error." —
  IPG-2015, p. 5-3, Table 5-1.
- Pin 19: "Error/Ready | Digital Output | 24 VDC | 100 mA (source) | 120 ms | Low indicates a laser error." Pin 21:
  "Positive edge resets all resettable errors." — IPG-2015, p. 2-20, Table 2-6.
- "If the the back reflected light is expected, provide the optical output termination with sufficient cooling."
  (sic) — IPG-200AC-2009, p. 24 ([link](https://www.manualslib.com/manual/2430464/Ipg-Ylr-200-Ac.html?page=24)).
- Overheat numbers for that one model: "exceeds 50° C, the laser emission will be turned off" and "decreased down
  to 47° C, you can switch on the laser emission again" — IPG-200AC-2009, p. 26.

**Status.** The trips and their resets: quoted. Back-reflection threshold and response time: not found. Any limit or
warning about a stationary beam: not found. That a back-reflection trip pulls Error/Ready low: inferred from the
quote (it is an error, and the pin goes low on "a laser error").

**Applies to the lab's unit.** Likely for the bit 3 behavior. The threshold is unknown, and an EOS-specific setting
is possible.

**Repository.** `control/README.md` line 76 says back reflection "also pulls the laser's Error/Ready output low".
The guide does not say that in one sentence; see the inference above.

### L8. The EOS variant's connectors, and isolation from chassis

**Answer.** Nothing public was found for the EOS variant's BNC modulation input, DA-15 analog control connector or
M12 interlock and reset connectors. The generic guide says its RS-232, analog, modulation and control groups are
isolated, and that external circuits are PELV. It does not say whether any common is tied to chassis.

**Source class.** Generic 2015 guide only. No EOS-variant document.

**Quotes.**

- "There are two connectors on the rear panel of chassis: 7-pin and 24-pin." — IPG-2015, p. 2-26.
- "There is an isolated RS-232 interface (signals on pins 5 and 6 are referenced to return on pin 7). Two isolated
  analog signals on pins 12 and 13 are referenced to analog return on pin 14." — IPG-2015, p. 2-26.
- "Two differential modulation signals on pins 15 and 16 are also isolated. The control and diagnostic signals on
  pins 17-19 and pins 21-24 are referenced to return on pin 20 and are isolated." — IPG-2015, p. 2-26.
- "Except for Mains connection, the external connections between this product and other external devices are PELV
  (Protected Extra Low Voltage) as defined by IEC 61140." — IPG-2015, p. 2-17.
- "Connector housing is EMC rated and is the intended connection point for the shielding of the customer's
  cabling." — IPG-2015, p. 2-20, Table 2-6 note.
- "the wiring and/or cabling must have an overall shield to ensure proper functionality." Also: "The minimum wire
  gage is 18AWG at 15 meters (30 meters maximum regardless of gauge)." — IPG-2015, p. 2-17.

**Status.** Isolation between the signal groups on the generic 24-pin interface: quoted. Whether any common is
bonded to chassis or earth: not found. Everything about the BNC, DA-15 and M12 connectors (pin-out, levels,
whether the BNC shell is chassis): not found.

Two near misses, so nobody mistakes them for the answer:

- IPG's 2025 *Laser Field Bus Interface* user guide has a DB15 analog table, but that connector is on IPG's field
  bus box, not on a laser
  ([IPG](https://stipgpkenticoprod.blob.core.windows.net/ipgpsoftware/YLR/YLR%20Laser%20Fieldbus%20Interface/Documents/DOCOXUGMPLEN0005_Rev_C.pdf)).
- A search snippet for a 2010 IPG manual of the YLR-10-1064-LP (a 10 W unit) reads "TTL input applied through this
  BNC may be used to modulate the laser", but the university-hosted file now returns "404 Not Found", so it could
  not be read.

**Applies to the lab's unit.** Unknown.

**Repository.** `review/installed/sources/FACTS.md` §13 already records "DB-25, DA-15 and BNC inputs: not found in
this guide" and "Whether any common is tied to chassis or PE inside the laser: not stated". Both stand.
`review/2026-12-23/machine-fit/REPORT.md` calls P21-010106 the "YLR-200-SM, EOS" guide; it is the generic guide.

---

## Scan head (SCANLAB hurrySCAN)

### H1. The XY2-100 status word

**Answer.** SCANLAB's RTC4 manual gives a 16-bit word, 1 = OK: bit 15 power status, 14 temperature status, 13
reserved, 12 position acknowledge Y, 11 position acknowledge X, 10 reserved, 9 always 0, 8 always 1, and bits 7-0
a copy of bits 15-8. The RTC5 manual gives the same byte with bits 2 and 5 as "1 (reserved)", so a healthy head
reads 0xFD in each byte. SCANLAB's public documents do not give the wire framing; Novanta's manual does, and it
swaps the X and Y acknowledge bits. With no head, an RTC5 returns 0 after a reset, the last value after an unplug,
and 0xFD ("everything OK") when only SCANLAB's XY2-100 converter is attached. The RTC4 manual does not say.

**Source class.** SCANLAB board manuals of 2006 and 2014 (any XY2-100 head, not hurrySCAN 25 in particular);
Novanta for the frame.

**Quotes.**

- "returns the scan head status signals according to the XY2-100 or XY2-100-O protocol" — RTC4-2006, p. 82,
  `get_head_status` ([link](https://www.manualslib.com/manual/1581336/Scanlab-Rtc-4.html?page=82)).
- Result, same page: "Status signal word (unsigned 16-bit value):" with labels "Bit #15 (MSB)", #14, #13, #12, #11,
  #10, #9, #8, "Bits #7...#0" and, in the same order, "Power Status, 1 = OK", "Temperature Status, 1 = OK",
  "reserved", "Position Acknowledge Y, 1 = OK", "Position Acknowledge X, 1 = OK", "reserved", "0", "1", "identical
  to Bits #15...#8". **The page text is scrambled, so the pairing is by order.** The same page's comment "common
  signal at bit#3,4,11,12" and the RTC5 table below both agree with it.
- "returns the XY2-100 status word from the specified scan head connector." — RTC5-2014, p. 266, `get_head_status`
  ([link](https://www.manualslib.com/manual/2909604/Scanlab-Rtc-5-Pc-Interface-Board.html?page=266)).
- Result, same page: Bit #0 (LSB) "1"; Bit #1 "0"; Bit #2 "1 (reserved)"; Bit #3 "Position Acknowledge of X axis,
  1 = OK"; Bit #4 "Position Acknowledge of Y axis, 1 = OK"; Bit #5 "1 (reserved)"; Bit #6 "Temperature Status,
  1 = OK"; Bit #7 "Power Status, 1 = OK"; Bits #8...#15 "bit assignments as with Byte #0"; Bits #16...#31 "0".
- "Independently of the scan system's current state, bits#0 and 8 are returned via get_head_status as 1, while
  bits#1 and 9 are returned as 0." — RTC5-2014, p. 266.
- "The Power Status and Temperature Status signals deliver combined status information of both axes." — RTC5-2014,
  p. 266.
- "If no scan system is currently connected, then the status of the most recently connected system will be
  returned." — RTC5-2014, p. 266.
- "If a scan system is still not connected after a reset (power-on or load_program_file) or if (for Head = 2) the
  "second scan head control" option has not been enabled, then get_head_status returns the value 0." — RTC5-2014,
  p. 266.
- "If only the XY2-100 converter is connected, then get_head_status returns a 0xFD byte ("everything OK")." The
  next fragments say that `get_startstop_info` "can be used for distinguishing between" "everything OK" and "no
  scan system". — RTC5-2014, p. 266.
- "after a reset or power-up of the scan system, it can take around 5 seconds for data to be returned" — RTC5-2014,
  p. 266. In the page text this sits in a list about iDRIVE (digital-servo) heads, so it may not cover a
  hurrySCAN.
- "Scan systems without SL2-100 interface return a 16-bit status word." — RTC5-2014, p. 127
  ([link](https://www.manualslib.com/manual/2909604/Scanlab-Rtc-5-Pc-Interface-Board.html?page=127)).
- "The STATUS channel receives XY2-100 standard compliant status signals returned by the scan system." — RTC4-2006,
  p. 54 ([link](https://www.manualslib.com/manual/1581336/Scanlab-Rtc-4.html?page=54)).
- "The scan head generates a status signal to be returned to the controller." and "Every 10 µs, three 20-bit words
  (3 control bits, 16 data bits, 1 parity bit) are transmitted serially as differential signals." — HS10-2008, p. 7
  ([link](https://www.manualslib.com/manual/2601211/Scanlab-Hurryscan-10.html?page=7)).
- "The Status Data is a 20-bit serial data stream consisting of a 3-bit control code, one 16-bit status word, and
  a parity bit (even parity)." — SMC-2022, p. 90, Appendix F
  ([link](https://novantaphotonics.com/wp-content/uploads/2022/04/SMC-Hardware-Reference-Manual.pdf)).
- "Status Data Formats", 2-axis column: C2 "0", C1 "1", C0 "1"; S15 "Power Status"; S14 "Temperature Status"; S13
  "In-field"; S12 "X Position Acknowledge"; S11 "Y Position Acknowledge"; S10 "1"; S9 "0"; S8 "1"; S7 to S0 the
  same again; Par "x (no parity)" — SMC-2022, pp. 90-91.

**Status.** Bit meanings and positions in the 16-bit word: quoted (RTC5 cleanly; RTC4 by order of fragments). An
all-OK head reading 0xFD per byte, 0xFDFD as a word: inferred from the quote for the RTC4 word, quoted for the RTC5
byte. Frame layout on the wire (control code 0-1-1, word sent MSB first, parity slot not valid): quoted from
Novanta only; not found in SCANLAB's documents. What an RTC4 reads with no head, or with the head unpowered: not
found. What the head's STATUS driver does when unpowered: not found.

**Applies to the lab's unit.** Likely: the RTC4 manual of 2006 describes the status word of every XY2-100 head of
that period, and Novanta's independent table agrees on all but the X and Y order. Not confirmed for a 2003
hurrySCAN 25.

**Repository.** `xy2-100/prior-work.md` §2 (firmware branch) reads RTC4 p. 82 the same way and calls it "a reading,
to confirm on the bench"; the RTC5 table now supports it. `ftctl/hw/rtc5.py` (bits 3, 4, 6, 7) matches RTC5 p. 266.
`review/best-practices/sources/D-galvo-laser.jsonl` carries Novanta's order (S12 = X, S11 = Y); SCANLAB's is
bit 12 = Y, bit 11 = X, so only a bench test can settle which bit follows which axis. `xy2-100/PROTOCOL.md`'s
rule that a frame of all ones or all zeros is never "head OK" fits the fixed 0 and 1 bits. One caution: with only
its converter attached and no head, SCANLAB's own board reports 0xFD, "everything OK". So the six status bits alone
cannot tell a missing head from a healthy one, and the fixed bits have to be read from the received frame, not
assumed. Why the converter path reads OK is not stated; an idle-high STATUS input would do it (inferred from the
quote).

### H2. Mirror behavior on faults

**Answer.** (a) Command stream stops, (b) parity or frame errors: SCANLAB's public documents say nothing; they only
warn that a head powered without an active controller may send the beam in "an arbitrary direction". (c) Supply
trouble sets PowerOK to 0 and the laser "must be turned off immediately"; what the mirrors do, the voltage
threshold and the timing are not given. (d) Overheating is two-stage: TempOK goes to 0 first; at a higher
temperature PowerOK goes to 0, the output stage is switched off, the position is "stationary and no longer under
programmatic control", and the drive restarts by itself on cooling.

**Source class.** hurrySCAN 10 manual (2008), not a hurrySCAN 25 manual; RTC5 manual; Novanta for (b).

**Quotes.**

- (a) "Power for the scan head must be applied only when the control (PC, RTC" ... "and control software) are
  active." and "Otherwise there is the risk that the laser beam might be deflected in an arbitrary direction." —
  HS10-2008, p. 28 ([link](https://www.manualslib.com/manual/2601211/Scanlab-Hurryscan-10.html?page=28)).
- (a) "Always turn on the scan system after the PC and control software and turn it off prior to the PC" ...
  "Otherwise arbitrary scan movements of the scan system could occur." — RTC5-2014, p. 58
  ([link](https://www.manualslib.com/manual/2909604/Scanlab-Rtc-5-Pc-Interface-Board.html?page=58)).
- (b) Another maker's receiver, not SCANLAB's: "Improper control codes, parity error, or a missing sync on the
  21st clock cycle will cause the position data word for the affected channel to be discarded." — SMC-2022, p. 89.
- (c) "PWROK = 0 signifies a problem in the power supply or a protective action by the electronics." — HS10-2008,
  p. 9 ([link](https://www.manualslib.com/manual/2601211/Scanlab-Hurryscan-10.html?page=9)).
- (c) "Upon power-up, the PWROK signal is initially 0." It switches to 1 "After a few seconds (when the electronic
  components have reached a stable operating state)". — HS10-2008, p. 9.
- (c) "If, upon powering up, the PWROK signal doesn't switch to 1 within several seconds or if the signal switches
  from 1 to 0 during operation, then the laser must be turned off immediately." — HS10-2008, p. 9.
- (c) "Under some circumstances the system could deflect the laser beam in an unintended direction, which may
  cause health hazards and severe equipment damage." — HS10-2008, p. 9.
- (c) "Switching of the PWROK status signal from 1 to 0 during operation can be caused, for example, by a
  defective power supply" — HS10-2008, p. 9.
- (d) "the hurrySCAN 10 provides a two-stage temperature control mechanism." — HS10-2008, p. 11
  ([link](https://www.manualslib.com/manual/2601211/Scanlab-Hurryscan-10.html?page=11)).
- (d) "If the scanner temperature rises above a certain value or drops below a minimum value, then the TempOK
  signal switches to 0." — HS10-2008, p. 11.
- (d) "In this case, system operation does not need to be stopped immediately, but large drift or other
  side-effects may occur." — HS10-2008, p. 9.
- (d) At "a second, still higher critical value": "the PowerOK status signal switches from 1 to 0," and "the
  scanner's output stage is turned off to prevent damage to the scanner." — HS10-2008, p. 11.
- (d) "In this situation, the scanner's position is stationary and no longer under programmatic control." —
  HS10-2008, p. 11.
- (d) "If the scanner's temperature drops again below the power-down threshold, the scanner's drive stage is
  automatically restarted and the scan head will resume normal operation." — HS10-2008, p. 11.
- (d) "If the PowerOK signal switches to 0, laser power must be switched off immediately." "Otherwise, health
  hazards and severe equipment damage can occur due to uncontrolled laser radiation." — HS10-2008, p. 11.
- "The application program must repeatedly check the TempOK signal during operation." — HS10-2008, p. 11.

**Status.** (a) Hold, park or run to a stop when clock or sync stops: not found. (b) What the head does with a bad
frame: not found for SCANLAB (quoted for Novanta's own receiver only). (c) PowerOK meaning and the instruction to
switch the laser off: quoted; mirror motion with a rail lost, the undervoltage threshold, and how fast PowerOK
changes: not found. (d) Both stages, the stationary position and the automatic restart: quoted; temperatures and
timing: not found. That a powered head with no valid stream is not guaranteed to hold position: inferred from the
quote (the "arbitrary direction" warnings).

**Applies to the lab's unit.** Likely for (c) and (d): same product family and same three status signals as the
data sheet lists for the 25. Unknown for (a) and (b).

**Repository.** `control/README.md` §5 has the board read PowerOK and TempOK before any beam, which is what the
manual asks. Note the manual's automatic restart after an over-temperature shutdown: PowerOK returns to 1 by
itself, with the mirrors back under command.

### H3. PosAck

**Answer.** PosAck = 1 means the difference between commanded and actual position is under 0.5 % of the maximum
image field (hurrySCAN 10 manual). The documents do not say how it behaves during jumps, or give any timing. By
that definition it reads 0 whenever the following error exceeds 0.5 %, which a large jump will do.

**Source class.** hurrySCAN 10 manual (2008); RTC manuals for how a controller may use it.

**Quotes.**

- "PosAck = 1 signifies that the difference between the set value and the real position is less than 0.5% of the
  maximum adjustable image field size" — HS10-2008, p. 10
  ([link](https://www.manualslib.com/manual/2601211/Scanlab-Hurryscan-10.html?page=10)).
- "The PosAck signal normally switches to 1 within a few seconds after power-up." — HS10-2008, p. 10.
- An RTC5 can be set to watch "PowerOK, TempOK and/or PosAck status signals of heads A and/or B and axes X and/or
  Y." If one goes to 0, "output of the laser control signals" ... "will be automatically interrupted and will only
  be continued if all selected status signals are simultaneously 1" — RTC5-2014, p. 130
  ([link](https://www.manualslib.com/manual/2909604/Scanlab-Rtc-5-Pc-Interface-Board.html?page=130)). So SCANLAB's
  own board lets the laser signal come back by itself once the bits return to 1.
- For digital-servo (iDRIVE) heads only: "the scan system to set the threshold value to 0.28% of the full position
  range" — RTC5-2014, p. 160.
- For intelliSCAN heads only, a stop event: "Position Acknowledge time out (set position not reached for long
  time)" — RTC4-2006, p. 78.

**Status.** The 0.5 % definition: quoted (hurrySCAN 10). False during jumps: inferred from the quote. Filter time,
delay, hysteresis: not found. Whether a hurrySCAN 25 uses the same 0.5 %: not found.

**Applies to the lab's unit.** Likely in kind, unknown in number.

### H4. Supply

**Answer.** The series data sheet gives ±(15 + 1.5) V DC, at most 6 A for the hurrySCAN 20 to 30. The hurrySCAN 10
manual adds: a balanced source, ripple at most 10 mV peak to peak, a supply with soft start, both supply and
controller grounded with at most ±5 V between their grounds, and power off before unplugging either cable.
Sequencing of the two rails and behavior with one rail missing are not mentioned.

**Source class.** Data sheet that names the hurrySCAN 25 (2014); pin-out sheet for the 20, 25 and 30; hurrySCAN 10
manual (2008) for the rest.

**Quotes.**

- "Power requirements ±(15 +1.5) V DC, max. 3 A (max. 6 A for hurrySCAN 20-30)" — HS-DS-2014, p. 4
  ([link](https://www.scanlab.de/sites/default/files/2020-08/06_hurrySCAN_scan%20head%20series.pdf)).
- POWER IN, "9-pin male D-SUB connector": "– 15 V" on pins 1, 2, 6; "GND" on 3, 7, 8; "+15 V" on 4, 5, 9 —
  HS-PIN-2021, p. 1
  ([link](https://www.scanlab.de/sites/default/files/2020-10/pin-out-hurrySCAN-20-30mm.pdf)).
- "For power, the scan head requires a balanced source of ±(15+1.5) V with a maximum current of 3 A per pole."
  (hurrySCAN 10) — HS10-2008, p. 23
  ([link](https://www.manualslib.com/manual/2601211/Scanlab-Hurryscan-10.html?page=23)).
- "The residual ripple of the power source should not exceed 10 mV" (peak to peak) — HS10-2008, p. 23.
- "Only use a power supply with soft start." — HS10-2008, p. 23.
- "There should be no more than ±5 V potential difference between the grounds of the power source and the control
  computer." "Both the power source and the control computer should be grounded." — HS10-2008, p. 23.
- "Connect each pole of the power source" ... "to all three corresponding pins of the scan head power connector" —
  HS10-2008, p. 24. Same page: power cable shielded, "at least 1.5 mm² per pole and a length not exceeding
  6 meters".
- "Turn off the power supply before disconnecting the power or the data cable." — HS10-2008, p. 24.
- "Before first-time operation, check the polarities of the power supply connections for the scan head." —
  HS10-2008, p. 28.
- "The mains insulation must be able to withstand a test voltage of 2 kV AC" with covered connectors, "4 kV AC" if
  they can be reached from outside — HS10-2008, p. 15.

**Status.** Voltage, current, pins, ripple, soft start, grounding: quoted. Reading "±(15 + 1.5) V" as 15 V to
16.5 V on each rail: inferred from the quote (the notation is not explained). Rail sequencing, one rail missing,
reverse polarity, fusing, inrush: not found.

**Applies to the lab's unit.** Voltage, current and pins: confirmed for the hurrySCAN 25 as a model by the data
sheet and pin-out sheet, which are newer than the lab's head, so check the pins by continuity first. The rest
likely.

**Repository.** `control/make_tables.py` row H-01 has "+/-(15 + 1.5) V DC, max 6 A per rail" and the same pins:
agrees. Its note "switch both rails together" is the lab's own rule; no SCANLAB text for or against it was found.

### H5. The STATUS pair on the DB-25

**Answer.** STATUS is on pins 19 (+) and 6 (−) of the 25-pin DIGITAL IN connector. No SCANLAB document found says
whether the head drives the pair when the clock is absent, or asks for termination or fail-safe biasing at the
controller. The cable rules are six twisted pairs, braided shield bonded to metal shells at both ends, a ferrite
at the controller end, and 10 m or less.

**Source class.** Pin-out sheet for the 20, 25 and 30; RTC4 and hurrySCAN 10 manuals; Novanta for signal levels.

**Quotes.**

- DIGITAL IN, "25-pin female D-SUB connector": "CLOCK –" 1, "CLOCK+" 14, "SYNC –" 2, "SYNC+" 15, "CHAN1 –" 3,
  "CHAN1+" 16, "CHAN2 –" 4, "CHAN2+" 17, "STATUS –" 6, "STATUS+" 19; pins 7-13 and 20-25 "DO NOT CONNECT" —
  HS-PIN-2021, p. 1.
- CHAN3 (pins 5, 18): "Only with optional z-out connector, otherwise: DO NOT CONNECT." — HS-PIN-2021, p. 1.
- "The cable consists of six twisted cable pairs for the following six channels: SYNC±, CHAN1±," and the rest —
  RTC4-2006, p. 55 ([link](https://www.manualslib.com/manual/1581336/Scanlab-Rtc-4.html?page=55)).
- "The data cable must have coaxial copper braided shielding." "The data cable should not be longer than 10 m."
  "The cable length must not exceed 20 m." — RTC4-2006, p. 55, and HS10-2008, p. 24.
- "The D-SUB connectors must have fully shielded metal housings." "The data cable's controller end must be fitted
  with a ferrit ring" (sic) — RTC4-2006, p. 55, and HS10-2008, p. 24.
- For cables over 10 m "the signal timing should be adjusted to ensure correct communication between the scan head
  and the RTC" (`set_piso_control`) — RTC4-2006, p. 55.
- Another maker: "Signaling is differential 3.3-5V TIA/EIA-422-B. Sync and data are sampled on the falling edge of
  the clock and must observe a 50ns setup and 50ns hold." — SMC-2022, p. 88.
- Another maker: "The SMC latches the Status received from the Scan Head on the falling edge of the 2MHz CLK." —
  SMC-2022, p. 90.

**Status.** Pins and cable rules: quoted. STATUS driven or not without a clock: not found. Termination or biasing
required at the controller: not found. Electrical standard: quoted from Novanta (TIA/EIA-422-B); SCANLAB's
documents say only "differential signals". That status bits come back in step with the controller's clock, so no
clock means no status frames: inferred from the quote (Novanta's latch-on-clock statement and SCANLAB's cable-delay
adjustment).

**Applies to the lab's unit.** Pins confirmed for the model by the current pin-out sheet; the rest unknown.

**Repository.** `xy2-100/README.md` (firmware branch) says STATUS is "sampled on the rising edge", and
`PROTOCOL.md` samples it 100 ns after each rising CLK edge. Novanta's controller latches it on the falling edge.
SCANLAB's documents do not state the edge, and they adjust it for cable length, so the sampling point needs the
bench check `PROTOCOL.md` §6 already lists.

### H6. Limits for a beam parked at power

**Answer.** No public limit for the hurrySCAN 25's mirrors was found, and no SCANLAB text found mentions a
stationary beam. For the hurrySCAN 10 the manual gives 150 W average and 500 W/cm² continuous on the mirrors, and
says those values cover the mirrors only, not the objective. SCANLAB's current pages give 2000 W for the
hurrySCAN 20 and 5000 W for the 30, at 1064 nm with air cooling. The manual does warn about the laser being on
before the head is powered.

**Source class.** hurrySCAN 10 manual (2008); SCANLAB's product pages for the 20 and 30 (2026).

**Quotes.**

- "The maximum allowed average laser power is 150 W." (hurrySCAN 10) — HS10-2008, p. 26
  ([link](https://www.manualslib.com/manual/2601211/Scanlab-Hurryscan-10.html?page=26)).
- "The laser power density applied to the mirrors must not exceed the value of 500 W/cm²" (continuous wave,
  hurrySCAN 10) — HS10-2008, p. 26.
- "The values specified for the maximum laser power rating and the laser damage threshold only apply to the scan
  mirrors. They do not apply to the scan objective or other components." — HS10-2008, p. 26.
- "Also be aware that additional optical components in the optical beam path can focus a part of the laser beam
  onto the mirror and thereby dramatically lower the effective damage threshold." — HS10-2008, p. 26.
- "Contamination on or damage to the optical surfaces of the objective or protective window can further increase
  residual reflectivity, which further increases the danger of mirror damage from back reflections." — HS10-2008,
  p. 27.
- "In continuous operation, SCANLAB therefore recommends only applying suitably reduced energy densities." —
  HS10-2008, p. 27.
- "Always turn on the PC controller and the scan head's power supply first before turning on the laser."
  "Otherwise the laser beam might be reflected in an arbitrary direction." — HS10-2008, p. 13.
- "The scan head has no shutter and there is no device to decrease the laser output power." — HS10-2008, p. 13.
- "To avoid scan system damage, make sure the maximum allowed scan angle is never exceeded." (vignetting inside the
  head) — HS10-2008, p. 8.
- hurrySCAN 20: "2000 W @ 1064 nm" "with air cooling" "(standard systems, 100% duty cycle)"; hurrySCAN 30:
  "5000 W@ 1064 nm" with the same conditions — HS-2026, product pages
  ([20](https://www.scanlab.de/en/products/scan-systems/hurryscan/standard-series/hurryscan-20),
  [30](https://scanlab.de/en/products/scan-systems/hurryscan/standard-series/hurryscan-30)).

**Status.** hurrySCAN 10 limits and warnings: quoted. hurrySCAN 20 and 30 power figures: quoted (current products
and coatings). Maximum power and power density for a hurrySCAN 25, and for the lab's mirrors and coating: not
found. Any statement on a stationary beam or dwell time: not found. Objective limits: not found (the manual
excludes the objective from its figures).

**Applies to the lab's unit.** Unknown. The limit depends on the mirror coating and wavelength of the lab's own
head ("The mirror coatings are designed for a laser wavelength of 1064 nm", HS10-2008, p. 26, is about that unit),
which only its label or SCANLAB can give.

### H7. Cooling

**Answer.** The 2014 data sheet says water and air cooling are standard on the hurrySCAN 20, 25 and 30: water for
the entrance aperture, electronics and galvanometers, air for the mirrors, typically 5 l/min of water and 20 l/min
of air. It does not say at what laser power they become necessary. Over-temperature does show in the status word:
TempOK first, then PowerOK when the drive is shut off (H2).

**Source class.** Data sheet that names the hurrySCAN 25 (2014); hurrySCAN 10 manual for the status behavior.

**Quotes.**

- "The hurrySCAN 20, 25 and 30 scan heads provide water-cooling connections for the entrance aperture, electronics
  and galvanometer scanners, along with air-cooling of the deflection mirrors." — HS-DS-2014, p. 2.
- "This ensures constant working conditions and excellent long-term stability, thus guaranteeing reliable operation
  even in high-laser-power applications." — HS-DS-2014, p. 2.
- "Water and air cooling (10 mm apertures and higher; standard for hurrySCAN 20, 25 and 30)" — HS-DS-2014, p. 3,
  options.
- "Typical air requirements" "clean, filtered air 20 l/min at ∆p < 2 bar"; "Typical water requirements" "5 l/min
  at ∆p < 0.1 bar, p < 4 bar" — HS-DS-2014, p. 4.
- "Operating temperature 25 °C ± 10 °C" — HS-DS-2014, p. 4.
- Drift is specified "at constant ambient temperature and load, without water cooling; achievable even under
  varying load when equipped with temperature-controlled water cooling" — HS-DS-2014, p. 4, footnote 3.
- "The TEMPOK signal always switches from 0 to 1 when the operating temperature has been reached (which might take
  a few minutes)." — HS10-2008, p. 9.
- "The PWROK status signal also switches from 1 to 0, if the galvanometer scanner's temperature exceeds a critical
  value" — HS10-2008, p. 9.

**Status.** Cooling fitted as standard, flows and pressures, operating temperature: quoted. Cooling required at
400 W: not found. Over-temperature reported by TempOK and then PowerOK: quoted (hurrySCAN 10). Note TempOK is also
0 while the head is still warming up: quoted. Water temperature, water quality, dew point: not found.

**Applies to the lab's unit.** Cooling ports and typical flows: confirmed for the model by the data sheet.
Status behavior: likely.

---

## Applies to the lab's exact units: confirmed / likely / unknown

**Confirmed** (a maker's document names the model; none names the lab's serial or build year):

- hurrySCAN 25: supply ±(15 + 1.5) V DC, at most 6 A; XY2-100 as a standard interface; "3 status signals per
  axis"; water and air cooling as standard with typical flows; operating temperature 25 °C ± 10 °C (2014 data
  sheet).
- hurrySCAN 20, 25, 30: DIGITAL IN and POWER IN pin-outs (2021 pin-out sheet; the lab's head is older, so check by
  continuity).
- YLR-400-SM-EOS: nothing.

**Likely** (a document for a sibling product or a generic guide of the right period):

- Laser serial commands, the `ERR: Emission is ON!` refusal and `BCMD`; STA bits 1 to 4, 11, 12, 16, 18, 19, 24,
  29, 30.
- Laser emission following the modulation input once modulation mode is enabled.
- Laser analog scaling 1-10 V for 10-100 % (measure it: a German kW-class guide uses 0-10 V for 0-100 %).
- Laser interlock: two channels, supply off on opening, no restart without cycling both and a new start.
- Back reflection trip: emission off, latched, cleared by RERR.
- Scan head status word layout (power, temperature, PosAck X and Y, fixed 0 and 1, byte repeated).
- Scan head PowerOK, TempOK and PosAck meanings, the two-stage thermal shutdown with automatic restart, the
  supply's soft-start, ripple and grounding rules, and the cable rules.

**Unknown** (no public source, or sources disagree):

- Every pin of the laser's BNC, DA-15 and M12 connectors; their levels, thresholds and isolation; whether the BNC
  shell or any common is tied to chassis.
- The laser's modulation bandwidth, rise and fall time and minimum pulse (brochures give 50 kHz for small units
  and 5 kHz for the nearest single-mode chassis).
- The laser's power-up mode defaults, whether mode settings persist, and whether EOS firmware changes the command
  set or the STA bits.
- Laser output with the analog input at 0 V, below 1 V or open; output with the modulation input open.
- Delay from emission enable to light in remote mode; behavior at EMON with the gate already high.
- Back-reflection threshold and response time.
- Which status bit follows which axis (SCANLAB and Novanta swap X and Y).
- What the head's mirrors do when the clock or sync stops, on bad frames, or when a rail is lost.
- Maximum laser power and power density for the hurrySCAN 25's mirrors and the objective.

## Could not find

- Any manual, specification sheet or pin-out for the YLR-400-SM-EOS or any other -EOS laser. A model-specific IPG
  specification sheet for a different YLR on a university server carries a confidentiality notice, so it was not
  used (as in `review/installed/sources/FACTS.md`).
- Any hurrySCAN 20, 25 or 30 manual. A hurrySCAN 20 manual (Rev. 2.6 e, 2013) appears in a search index on a
  document-sharing site that timed out twice; it was not read.
- SCANLAB's own description of the XY2-100 frame on the wire (control code, bit order, parity of the status
  frame), and of the head's response to a missing clock or sync, parity errors or a lost supply rail.
- PowerOK's undervoltage threshold, the two temperature thresholds, and the timing of all three status signals.
- Rail sequencing, one-rail-missing behavior, fusing and inrush for the head's supply.
- Whether the head drives STATUS without a clock, and any termination or biasing requirement.
- A limit or warning for a stationary beam, from either maker.
- For the laser: input impedance as a resistance, logic threshold, pull-down, minimum pulse width, rise and fall
  time, behavior below 1 V, persistence of settings, remote-mode start-up delay.

Sites that refused or failed, none of which was worked around: manuals.online (403), manualshive (bot wall),
manualzz (403), doczz (429), SCANLAB's hurrySCAN 25 product page (403; the 25 is absent from the 11/2026
brochure), the university-hosted YLR-10-1064-LP manual (404), IPG's current product pages (they redirect to a
category page with no specifications).
