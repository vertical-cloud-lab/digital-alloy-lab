"""The piston and hopper board's netlist (issue 552), with an electrical-rules check across its isolation barrier.

    python phb_netlist.py      # writes out/phb-netlist.csv and out/phb-erc.txt; exits 1 if a check fails

A draft for the layout run: every part, every pin by name and (where the package is fixed) number, and the net it
goes to. Pin tables were checked against the makers' datasheets on 2026-12-17 (see PIN_SOURCES); the layout run
still checks each against its KiCad symbol and footprint. The schematic sheets in img/ are drawn from this file by
draw_phb.py, so the drawing and the netlist can't disagree.

Domains: L is the logic domain (the Pico 2, on the Pi's ground through USB); F24, F12 and F48 are the 24 V, 12 V and
48 V field domains. A part in one domain has every pin there; a barrier part (the isolated DC-DC, the ISO1212s, the
ISO7741 and the ACS724s) names the domain of each pin. The check fails if any net touches two domains.

Revised 2026-12-17 after an independent review against the datasheets (README.md, "Review fixes"): a regulated 9-36 V
isolated supply in place of the unregulated B2405S; a 24 mA single-ended driver for the CL42T's 5 V inputs in place of
the AM26C31; series resistors and 7 V-tolerant inputs against back-powering from USB; a 1 kOhm pull-down that keeps
the watchdog armed; the DRV8876's fixed off-time mode; LED4 behind its fuse.
"""
from __future__ import annotations

import collections
import csv
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"

L, F24, F12, F48 = "L", "F24", "F12", "F48"
GROUND = {L: "GND_L", F24: "0V_24", F12: "0V_12", F48: "0V_48"}

PARTS = []  # dicts: ref, value, mpn, sheet, kind, pins [(number, name, net, domain)]


def part(ref, value, mpn, sheet, domain, pins, kind="ic"):
    """pins: (number, name, net) or (number, name, net, domain) for a barrier part's pins."""
    P = []
    for p in pins:
        num, name, net = p[0], p[1], p[2]
        dom = p[3] if len(p) > 3 else domain
        P.append((str(num) if num is not None else "", name, net, dom))
    PARTS.append(dict(ref=ref, value=value, mpn=mpn, sheet=sheet, kind=kind, pins=P))


def two(ref, value, mpn, sheet, domain, a, b, kind="r"):
    """A two-terminal part from net a (pin 1, or the anode) to net b (pin 2, or the cathode)."""
    names = {"d": ("A", "K"), "led": ("A", "K"), "tvs": ("A", "K")}.get(kind, ("1", "2"))
    part(ref, value, mpn, sheet, domain, [(1, names[0], a), (2, names[1], b)], kind=kind)


# ---------------------------------------------------------------- sheet 1: power entry and the isolated supply
S1 = "1 power"
part("J3", "24 V CTRL in", "KF2EDGR-5.08-2P", S1, F24, [(1, "1", "+24V_IN"), (2, "2", "0V_24")], kind="conn")
two("F1", "0.5 A", "0451.500MRL", S1, F24, "+24V_IN", "+24V_F", kind="f")
two("D3", "SMBJ33A", "SMBJ33A", S1, F24, "0V_24", "+24V_F", kind="tvs")
two("D1", "SS34", "SS34", S1, F24, "+24V_F", "+24V", kind="d")
two("C1", "4.7 µF 50 V", "", S1, F24, "+24V", "0V_24", kind="c")
# Mornsun's typical application puts 100 uF on the input; an electrolytic's ESR also damps a hot plug's ringing
two("C27", "100 µF 50 V electrolytic", "", S1, F24, "+24V", "0V_24", kind="c")
two("R1", "10 kΩ", "", S1, F24, "+24V", "LED24_A")
two("LED1", "green", "", S1, F24, "LED24_A", "0V_24", kind="led")
# URB2405S-6WR3: regulated, 9-36 V in (40 V max, 50 V for 1 s), 5 V +/-1.5 % at 5-100 % load, 1.6 kV; SIP-8 with
# pin 4 absent; Ctrl open = on; the NC pins are "to be isolated from circuitry"
part("U11", "URB2405S-6WR3", "URB2405S-6WR3", S1, None, [
    (1, "GND", "0V_24", F24), (2, "VIN", "+24V", F24), (3, "CTRL", "NC_U11_CTRL", F24),
    (5, "NC", "NC_U11_5", L), (6, "+VO", "+5V_ISO", L), (7, "0V", "GND_L", L), (8, "NC", "NC_U11_8", L)])
two("C2", "22 µF 16 V", "", S1, L, "+5V_ISO", "GND_L", kind="c")
two("D2", "B5819W", "B5819W", S1, L, "+5V_ISO", "VSYS", kind="d")
two("R2", "1 kΩ", "", S1, L, "+5V_ISO", "LED5_A")
two("LED2", "green", "", S1, L, "LED5_A", "GND_L", kind="led")
two("R3", "10 kΩ", "", S1, L, "+5V_ISO", "PWR_OK")
two("R4", "20 kΩ", "", S1, L, "PWR_OK", "GND_L")

part("J4", "12 V in", "KF2EDGR-5.08-2P", S1, F12, [(1, "1", "+12V_IN"), (2, "2", "0V_12")], kind="conn")
two("F3", "PTC 1.1 A", "mSMD110-33V", S1, F12, "+12V_IN", "+12V", kind="f")
two("D4", "SMBJ15A", "SMBJ15A", S1, F12, "0V_12", "+12V", kind="tvs")
two("C3", "22 µF 25 V", "", S1, F12, "+12V", "0V_12", kind="c")
part("U14", "HT7533-1", "HT7533-1", S1, F12, [(1, "GND", "0V_12"), (2, "VIN", "+12V"), (3, "VOUT", "+3V3_12")])
two("C4", "10 µF 25 V", "", S1, F12, "+12V", "0V_12", kind="c")
two("C5", "10 µF 10 V", "", S1, F12, "+3V3_12", "0V_12", kind="c")
two("R5", "4.7 kΩ", "", S1, F12, "+12V", "LED12_A")
two("LED3", "green", "", S1, F12, "LED12_A", "0V_12", kind="led")

part("J5", "48 V in (PS14S-48V37)", "KF2EDGR-5.08-2P", S1, F48, [(1, "1", "+48V_IN"), (2, "2", "0V_48")], kind="conn")
two("F2", "3 A", "0451003.MRL", S1, F48, "+48V_IN", "+48V_F2", kind="f")
two("F5", "3 A", "0451003.MRL", S1, F48, "+48V_IN", "+48V_F5", kind="f")
two("D5", "SMBJ58A", "SMBJ58A-13-F", S1, F48, "0V_48", "+48V_F2", kind="tvs")
two("D6", "SMBJ58A", "SMBJ58A-13-F", S1, F48, "0V_48", "+48V_F5", kind="tvs")
two("R6", "47 kΩ", "", S1, F48, "+48V_F2", "LED48_A")   # behind F2 and D5, so a reversed supply can't reach it
two("LED4", "green", "", S1, F48, "LED48_A", "0V_48", kind="led")
part("J6", "48 V out to the CL42T", "KF2EDGR-5.08-2P", S1, F48, [(1, "1", "+48V_CL"), (2, "2", "0V_48")], kind="conn")
part("J7", "48 V out to the recoater", "KF2EDGR-5.08-2P", S1, F48, [(1, "1", "+48V_RC"), (2, "2", "0V_48")],
     kind="conn")
for ref, ip, im, out in (("U13", "+48V_F2", "+48V_CL", "I_PISTON_RAW"), ("U15", "+48V_F5", "+48V_RC", "I_RECOATER_RAW")):
    part(ref, "ACS724LLCTR-05AB", "ACS724LLCTR-05AB-T", S1, None, [
        (1, "IP+", ip, F48), (2, "IP+", ip, F48), (3, "IP-", im, F48), (4, "IP-", im, F48),
        (5, "GND", "GND_L", L), (6, "FILTER", f"{ref}_FILTER", L), (7, "VIOUT", out, L), (8, "VCC", "+5V_ISO", L)])
two("C6", "100 nF", "", S1, L, "+5V_ISO", "GND_L", kind="c")
two("C7", "100 nF", "", S1, L, "+5V_ISO", "GND_L", kind="c")
# 47 nF with the internal 1.8 kOhm: about 1.9 kHz, for the stroke currents (lower noise)
two("C24", "47 nF", "", S1, L, "U13_FILTER", "GND_L", kind="c")
two("C25", "47 nF", "", S1, L, "U15_FILTER", "GND_L", kind="c")

# ---------------------------------------------------------------- sheet 2: the Pico 2 and the logic domain
S2 = "2 logic"
PICO = [
    (1, "GP0", "UART_TX"), (2, "GP1", "UART_RX"), (3, "GND", "GND_L"), (4, "GP2", "SSI_CSN"), (5, "GP3", "SSI_CLK"),
    (6, "GP4", "I2C_SDA"), (7, "GP5", "I2C_SCL"), (8, "GND", "GND_L"), (9, "GP6", "HOME"), (10, "GP7", "OT_LOW"),
    (11, "GP8", "OT_HIGH"), (12, "GP9", "IN_SPARE"), (13, "GND", "GND_L"), (14, "GP10", "STEP"), (15, "GP11", "DIR"),
    (16, "GP12", "ENA"), (17, "GP13", "PWR_OK"), (18, "GND", "GND_L"), (19, "GP14", "SSI_DO"), (20, "GP15", "OUT_EN"),
    (21, "GP16", "VIB_IN1_L"), (22, "GP17", "VIB_IN2_L"), (23, "GND", "GND_L"), (24, "GP18", "VIB_NSLEEP_L"),
    (25, "GP19", "VIB_NFAULT_L"), (26, "GP20", "ALM"), (27, "GP21", "BRK"), (28, "GND", "GND_L"), (29, "GP22", "WDI_PICO"),
    (30, "RUN", "RUN_N"), (31, "GP26_A0", "ADC0"), (32, "GP27_A1", "ADC1"), (33, "AGND", "GND_L"), (34, "GP28_A2", "ADC2"),
    (35, "ADC_VREF", "NC_ADC_VREF"), (36, "3V3_OUT", "+3V3_L"), (37, "3V3_EN", "NC_3V3_EN"), (38, "GND", "GND_L"),
    (39, "VSYS", "VSYS"), (40, "VBUS", "NC_VBUS")]
part("U1", "Pico 2 (socketed, J1/J2)", "SC1631", S2, L, PICO)
part("U10", "TPS3823-33", "TPS3823-33DBVR", S2, L,
     [(1, "~RESET", "RUN_N"), (2, "GND", "GND_L"), (3, "~MR", "+3V3_L"), (4, "WDI", "WDI"), (5, "VDD", "+3V3_L")])
two("C8", "100 nF", "", S2, L, "+3V3_L", "GND_L", kind="c")
part("JP1", "watchdog on (shunt)", "2-pin header", S2, L, [(1, "1", "WDI_PICO"), (2, "2", "WDI")], kind="conn")
# TI: a floating WDI disables the watchdog, and the RP2350's own pull-down is too weak to count; 1 kOhm to ground keeps
# it armed while GP22 is an input (reset, boot, BOOTSEL), so only pulling JP1 turns it off
two("R33", "1 kΩ", "", S2, L, "WDI_PICO", "GND_L")
# SN74ACT126 (BQA): 24 mA outputs (VOH 3.7 V minimum at 24 mA, 4.5 V supply) into the CL42T's 5 V inputs, which want
# 3.5-5 V at 7-16 mA; single-ended, with each minus pin on GND_L (the CL42T's optos are the isolation). The outputs are
# high-Z while OUT_EN is low (active-high OE, R7 pull-down). 1 kOhm in series on each data input limits what a GPIO
# can feed into the unpowered 5 V rail through the input clamps when only USB is connected.
part("U2", "SN74ACT126", "SN74ACT126BQAR", S2, L, [
    (1, "1OE", "OUT_EN"), (2, "1A", "STEP_B"), (3, "1Y", "PUL_P"), (4, "2OE", "OUT_EN"), (5, "2A", "DIR_B"),
    (6, "2Y", "DIR_P"), (7, "GND", "GND_L"), (8, "3Y", "ENA_P"), (9, "3A", "ENA_B"), (10, "3OE", "OUT_EN"),
    (11, "4Y", "NC_U2_4Y"), (12, "4A", "GND_L"), (13, "4OE", "GND_L"), (14, "VCC", "+5V_ISO"), ("", "PAD", "GND_L")])
two("C9", "100 nF", "", S2, L, "+5V_ISO", "GND_L", kind="c")
two("R7", "4.7 kΩ", "", S2, L, "OUT_EN", "GND_L")
two("R34", "1 kΩ", "", S2, L, "STEP", "STEP_B")
two("R35", "1 kΩ", "", S2, L, "DIR", "DIR_B")
two("R36", "1 kΩ", "", S2, L, "ENA", "ENA_B")
part("J8", "CL42T: PUL, DIR, ENA", "KF2EDGR-3.81-6P", S2, L, [
    (1, "PUL+", "PUL_P"), (2, "PUL-", "GND_L"), (3, "DIR+", "DIR_P"), (4, "DIR-", "GND_L"), (5, "ENA+", "ENA_P"),
    (6, "ENA-", "GND_L")], kind="conn")
part("J9", "CL42T: ALM, BRK, COM-", "KF2EDGR-3.81-3P", S2, L,
     [(1, "ALM", "ALM_IN"), (2, "BRK", "BRK_IN"), (3, "COM-", "GND_L")], kind="conn")
two("R8", "4.7 kΩ", "", S2, L, "+3V3_L", "ALM_IN")
two("R9", "4.7 kΩ", "", S2, L, "+3V3_L", "BRK_IN")
part("U5", "SN74LVC2G17", "SN74LVC2G17DBVR", S2, L,
     [(1, "1A", "ALM_IN"), (2, "GND", "GND_L"), (3, "2A", "BRK_IN"), (4, "2Y", "BRK"), (5, "VCC", "+3V3_L"), (6, "1Y", "ALM")])
two("C10", "100 nF", "", S2, L, "+3V3_L", "GND_L", kind="c")
# SN74AHCT126: TTL inputs rated to 7 V at any supply (no clamp to VCC), so GP2/GP3 can't back-power the 5 V rail
part("U3", "SN74AHCT126", "SN74AHCT126PWR", S2, L, [
    (1, "1OE", "+5V_ISO"), (2, "1A", "SSI_CSN"), (3, "1Y", "CSN_5V_R"), (4, "2OE", "+5V_ISO"), (5, "2A", "SSI_CLK"),
    (6, "2Y", "CLK_5V_R"), (7, "GND", "GND_L"), (8, "3Y", "NC_U3_3Y"), (9, "3A", "GND_L"), (10, "3OE", "GND_L"),
    (11, "4Y", "NC_U3_4Y"), (12, "4A", "GND_L"), (13, "4OE", "GND_L"), (14, "VCC", "+5V_ISO")])
two("C11", "100 nF", "", S2, L, "+5V_ISO", "GND_L", kind="c")
two("R37", "10 kΩ", "", S2, L, "+3V3_L", "SSI_CSN")   # CSn idles high (AS5311 deselected) while the Pico boots
two("R38", "10 kΩ", "", S2, L, "+3V3_L", "SSI_CLK")   # CLK idles high, as the AS5311 needs when CSn falls
two("R10", "33 Ω", "", S2, L, "CSN_5V_R", "CSN_5V")
two("R11", "33 Ω", "", S2, L, "CLK_5V_R", "CLK_5V")
part("U4", "SN74LVC2G17", "SN74LVC2G17DBVR", S2, L,
     [(1, "1A", "DO_5V"), (2, "GND", "GND_L"), (3, "2A", "GND_L"), (4, "2Y", "NC_U4_2Y"), (5, "VCC", "+3V3_L"),
      (6, "1Y", "SSI_DO")])
two("C12", "100 nF", "", S2, L, "+3V3_L", "GND_L", kind="c")
two("R12", "10 kΩ", "", S2, L, "DO_5V", "GND_L")
part("J10", "AS5311 board (SSI)", "KF2EDGR-3.81-6P", S2, L, [
    (1, "5V", "+5V_ISO"), (2, "GND", "GND_L"), (3, "CSn", "CSN_5V"), (4, "CLK", "CLK_5V"), (5, "DO", "DO_5V"),
    (6, "SHIELD", "GND_L")], kind="conn")
for i, (raw, adc) in enumerate((("I_VIB_RAW", "ADC0"), ("I_PISTON_RAW", "ADC1"), ("I_RECOATER_RAW", "ADC2"))):
    two(f"R{13 + 2 * i}", "10 kΩ", "", S2, L, raw, adc)
    two(f"R{14 + 2 * i}", "20 kΩ", "", S2, L, adc, "GND_L")
    two(f"C{13 + i}", "10 nF", "", S2, L, adc, "GND_L", kind="c")
part("J12", "debug (hand-fit, 2.54 mm)", "1x6 pin header", S2, L, [
    (1, "3V3", "+3V3_L"), (2, "GND", "GND_L"), (3, "TX", "UART_TX"), (4, "RX", "UART_RX"), (5, "SDA", "I2C_SDA"),
    (6, "SCL", "I2C_SCL")], kind="conn")

# ---------------------------------------------------------------- sheet 3: the field I/O across the barrier
S3 = "3 field"
# HOME is normally open (DW-AS-623-M8-001); OT_LOW and OT_HIGH are normally closed (DW-AS-624-M8-001), so a cut cable
# or an unplugged J11 reads as tripped, not clear
part("J11", "prox switches (24 V; over-travel NC)", "KF2EDGR-3.81-8P", S3, F24, [
    (1, "+24V", "+24V_PROX"), (2, "0V", "0V_24"), (3, "HOME", "HOME_24"), (4, "OT_LOW", "OT_LOW_24"),
    (5, "OT_HIGH", "OT_HIGH_24"), (6, "SPARE", "SPARE_24"), (7, "+24V", "+24V_PROX"), (8, "0V", "0V_24")], kind="conn")
two("F4", "PTC 0.2 A", "mSMD020-60V", S3, F24, "+24V", "+24V_PROX", kind="f")
# ISO1212 (DBQ, TI SLLSEY7G): field input -> R_THR -> SENSE; R_SENSE from SENSE to IN sets the 2.25 mA limit; C_IN
# from SENSE to FGND; SUB unconnected; EN tied to VCC1 ("in noisy applications"). R_THR 1 kOhm is IEC 61131-2 Type 3.
ISO_IN = [("U6", "HOME_24", "OT_LOW_24", "HOME", "OT_LOW"), ("U7", "OT_HIGH_24", "SPARE_24", "OT_HIGH", "IN_SPARE")]
rn, cn = 41, 31
for k, (ref, in1, in2, out1, out2) in enumerate(ISO_IN):
    part(ref, "ISO1212", "ISO1212DBQR", S3, None, [
        (1, "GND1", "GND_L", L), (2, "VCC1", "+3V3_L", L), (3, "EN", "+3V3_L", L), (4, "OUT1", out1, L),
        (5, "OUT2", out2, L), (6, "NC", f"NC_{ref}_6", L), (7, "NC", f"NC_{ref}_7", L), (8, "GND1", "GND_L", L),
        (9, "FGND2", "0V_24", F24), (10, "IN2", f"{ref}_IN2", F24), (11, "SENSE2", f"{ref}_SENSE2", F24),
        (12, "SUB2", f"NC_{ref}_SUB2", F24), (13, "SUB1", f"NC_{ref}_SUB1", F24), (14, "FGND1", "0V_24", F24),
        (15, "IN1", f"{ref}_IN1", F24), (16, "SENSE1", f"{ref}_SENSE1", F24)])
    for ch, src in ((1, in1), (2, in2)):
        two(f"R{rn}", "1 kΩ 0.25 W", "", S3, F24, src, f"{ref}_SENSE{ch}")          # R_THR
        two(f"R{rn + 1}", "562 Ω", "", S3, F24, f"{ref}_SENSE{ch}", f"{ref}_IN{ch}")  # R_SENSE
        two(f"C{cn}", "10 nF 50 V", "", S3, F24, f"{ref}_SENSE{ch}", "0V_24", kind="c")  # C_IN
        rn, cn = rn + 2, cn + 1
    two(f"C{16 + k}", "100 nF", "", S3, L, "+3V3_L", "GND_L", kind="c")
part("U9", "CA-IS3741HW", "CA-IS3741HW", S3, None, [
    (1, "VCC1", "+3V3_L", L), (2, "GND1", "GND_L", L), (3, "INA", "VIB_IN1_L", L), (4, "INB", "VIB_IN2_L", L),
    (5, "INC", "VIB_NSLEEP_L", L), (6, "OUTD", "VIB_NFAULT_L", L), (7, "EN1", "+3V3_L", L), (8, "GND1", "GND_L", L),
    (9, "GND2", "0V_12", F12), (10, "EN2", "+3V3_12", F12), (11, "IND", "VIB_NFAULT", F12), (12, "OUTC", "VIB_NSLEEP", F12),
    (13, "OUTB", "VIB_IN2", F12), (14, "OUTA", "VIB_IN1", F12), (15, "GND2", "0V_12", F12), (16, "VCC2", "+3V3_12", F12)])
two("C18", "100 nF", "", S3, L, "+3V3_L", "GND_L", kind="c")
two("C19", "100 nF", "", S3, F12, "+3V3_12", "0V_12", kind="c")
two("R25", "10 kΩ", "", S3, L, "+3V3_L", "VIB_IN1_L")
two("R26", "10 kΩ", "", S3, L, "+3V3_L", "VIB_IN2_L")
two("R27", "10 kΩ", "", S3, L, "+3V3_L", "VIB_NSLEEP_L")
two("R28", "10 kΩ", "", S3, F12, "+3V3_12", "VIB_NFAULT")
part("U8", "DRV8876", "DRV8876PWPR", S3, F12, [
    (1, "EN/IN1", "VIB_IN1"), (2, "PH/IN2", "VIB_IN2"), (3, "nSLEEP", "VIB_NSLEEP"), (4, "nFAULT", "VIB_NFAULT"),
    (5, "VREF", "DRV_VREF"), (6, "IPROPI", "DRV_IPROPI"), (7, "IMODE", "0V_12"), (8, "OUT1", "VIB_OUT1"),
    (9, "PGND", "0V_12"), (10, "OUT2", "VIB_M_N"), (11, "VM", "+12V"), (12, "VCP", "DRV_VCP"), (13, "CPH", "DRV_CPH"),
    (14, "CPL", "DRV_CPL"), (15, "GND", "0V_12"), (16, "PMODE", "+3V3_12"), (17, "PAD", "0V_12")])
# IMODE to ground (quad level 1): fixed off-time chopping at ITRIP with auto retry, so a held pulse keeps running at
# the limit; nFAULT flags overcurrent only, and a stall shows on U12's current instead (TI SLVSDS7B, Table 6)
part("J13", "vibrator out", "KF2EDGR-5.08-2P", S3, F12, [(1, "M+", "VIB_M_P"), (2, "M-", "VIB_M_N")], kind="conn")
two("C20", "22 nF 50 V", "", S3, F12, "DRV_CPH", "DRV_CPL", kind="c")
two("C21", "100 nF 16 V", "", S3, F12, "DRV_VCP", "+12V", kind="c")
two("C22", "100 nF 25 V", "", S3, F12, "+12V", "0V_12", kind="c")
two("R29", "2.49 kΩ", "", S3, F12, "DRV_IPROPI", "0V_12")
two("R30", "1 kΩ", "", S3, F12, "+3V3_12", "DRV_VREF")
two("R31", "10 kΩ", "", S3, F12, "DRV_VREF", "0V_12")
part("U12", "ACS724LLCTR-05AB", "ACS724LLCTR-05AB-T", S3, None, [
    (1, "IP+", "VIB_OUT1", F12), (2, "IP+", "VIB_OUT1", F12), (3, "IP-", "VIB_M_P", F12), (4, "IP-", "VIB_M_P", F12),
    (5, "GND", "GND_L", L), (6, "FILTER", "U12_FILTER", L), (7, "VIOUT", "I_VIB_RAW", L), (8, "VCC", "+5V_ISO", L)])
two("C23", "100 nF", "", S3, L, "+5V_ISO", "GND_L", kind="c")
# 4.7 nF: about 18 kHz in the sensor; the ADC's divider and 10 nF (6.67 kOhm) then set about 2.4 kHz, which still
# shows the 1 ms pulse's rise, plateau and fall
two("C26", "4.7 nF", "", S3, L, "U12_FILTER", "GND_L", kind="c")

# Modules with their own decoupling on board (the Pico 2 has its own VSYS and 3V3 capacitors).
MODULES = {"U1"}

# Where each pin table comes from: the makers' datasheets, read 2026-12-17.
PIN_SOURCES = {
    "U1": "Raspberry Pi Pico 2 datasheet RP-008299-DS release 5; RP2350 datasheet RP-008373-DS release 9 (erratum E9)",
    "U2": "TI SN74ACT126 SLVSKG0 (BQA: pins as PW, thermal pad to GND or open)", "U3": "TI SN74AHCT126 SCLS265S",
    "U4,U5": "TI SN74LVC2G17 SCES381O",
    "U6,U7": "TI ISO1212 SLLSEY7G", "U8": "TI DRV8876 SLVSDS7B", "U9": "Chipanalog CA-IS3741HW, pin-compatible with TI ISO7741 SLLSEP4K",
    "U10": "TI TPS3823 SLVS165O (section 7.3.4: WDI)", "U11": "Mornsun URB_S-6WR3 2025.12.05-B/0",
    "U12,U13,U15": "Allegro ACS724 datasheet Rev. 25",
    "U14": "Holtek HT75xx-1 V2.81", "J8,J9": "StepperOnline CL42T V4.1 manual Rev. 4.1",
    "J10": "ams AS5311 Rev. 1.13; AS5311-TS_EK_AB adapter manual Rev. 1.2 (J1: GND, DO, CLK, CSn, 3V3, 5V, Prg)",
}


def nets():
    n = collections.defaultdict(list)
    for p in PARTS:
        for num, name, net, dom in p["pins"]:
            n[net].append((p["ref"], num, name, dom))
    return n


def erc():
    """Returns (problems, notes)."""
    bad, notes = [], []
    N = nets()
    for net, pins in sorted(N.items()):
        doms = sorted({d for *_, d in pins})
        if len(doms) > 1:
            bad.append(f"ISOLATION: net {net} touches {', '.join(doms)}: " + ", ".join(f"{r}.{nm}" for r, _, nm, _ in pins))
        if net.startswith("NC_"):
            if len(pins) > 1:
                bad.append(f"NC net {net} has {len(pins)} pins")
            continue
        if len(pins) < 2:
            bad.append(f"SINGLE: net {net} has one pin ({pins[0][0]}.{pins[0][2]})")
    for dom, g in GROUND.items():
        if g in N and any(d != dom for *_, d in N[g]):
            bad.append(f"GROUND: {g} reaches another domain")
    # each grounded part's ground pin is its domain's ground
    for p in PARTS:
        for num, name, net, dom in p["pins"]:
            if name in ("GND", "GND1", "GND2", "FGND1", "FGND2", "PGND", "AGND", "0V") and net != GROUND[dom]:
                bad.append(f"GROUND PIN: {p['ref']}.{name} on {net}, not {GROUND[dom]}")
    # enables: an external pull-down of 4.7 kOhm or less on OUT_EN (RP2350 erratum E9)
    pd = [p for p in PARTS if p["kind"] == "r" and {x[2] for x in p["pins"]} == {"OUT_EN", "GND_L"}]
    ok = any(float(p["value"].split()[0]) <= 8.2 for p in pd if "kΩ" in p["value"])
    (notes if ok else bad).append(f"OUT_EN pull-down: {', '.join(p['ref'] + ' ' + p['value'] for p in pd) or 'none'}"
                                  + (" (8.2 kOhm or less, for the RP2350's erratum E9)" if ok else " MISSING or too weak"))
    # the vibrator's inputs default to brake: pull-ups on IN1 and IN2 at the logic side
    for net in ("VIB_IN1_L", "VIB_IN2_L", "VIB_NSLEEP_L"):
        pu = [p["ref"] for p in PARTS if p["kind"] == "r" and {x[2] for x in p["pins"]} == {net, "+3V3_L"}]
        (notes if pu else bad).append(f"{net} pull-up: {', '.join(pu) or 'MISSING'}")
    # the watchdog stays armed while GP22 is an input: 1 kOhm or less from WDI_PICO to GND_L (TI SLVS165O, 7.3.4)
    wd = [p for p in PARTS if p["kind"] == "r" and {x[2] for x in p["pins"]} == {"WDI_PICO", "GND_L"}
          and "kΩ" in p["value"] and float(p["value"].split()[0]) <= 1.0]
    (notes if wd else bad).append(f"WDI pull-down: {', '.join(p['ref'] + ' ' + p['value'] for p in wd) or 'MISSING'}"
                                  + " (1 kOhm or less, so a floating GP22 doesn't disable the watchdog)")
    # every IC's supply pin has a capacitor to its ground in the same domain
    caps = {frozenset(x[2] for x in p["pins"]) for p in PARTS if p["kind"] == "c"}
    for p in PARTS:
        if p["kind"] != "ic" or p["ref"] in MODULES:
            continue
        for num, name, net, dom in p["pins"]:
            if name in ("VCC", "VCC1", "VCC2", "VDD", "VM", "VIN", "VSYS"):
                if frozenset((net, GROUND[dom])) not in caps:
                    bad.append(f"DECOUPLING: {p['ref']}.{name} ({net}) has no capacitor to {GROUND[dom]}")
    return bad, notes


def write():
    OUT.mkdir(exist_ok=True)
    with open(OUT / "phb-netlist.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["ref", "value", "mpn", "sheet", "pin", "pin_name", "net", "domain"])
        for p in PARTS:
            for num, name, net, dom in p["pins"]:
                w.writerow([p["ref"], p["value"], p["mpn"], p["sheet"], num, name, net, dom])
    bad, notes = erc()
    N = nets()
    real = [n for n in N if not n.startswith("NC_")]
    lines = [f"piston and hopper board netlist: {len(PARTS)} parts, {sum(len(p['pins']) for p in PARTS)} pins, "
             f"{len(real)} nets ({len(N) - len(real)} pins left unconnected on purpose)", ""]
    for dom in (L, F24, F12, F48):
        dn = sorted(n for n in real if all(d == dom for *_, d in N[n]))
        lines.append(f"{dom}: {len(dn)} nets")
    lines += ["", "checks:"] + [f"  ok: {x}" for x in notes] + [f"  FAIL: {x}" for x in bad]
    lines.append("")
    lines.append("result: " + ("PASS: no net crosses the isolation barrier, every net has two or more pins"
                               if not bad else f"FAIL ({len(bad)})"))
    (OUT / "phb-erc.txt").write_text("\n".join(lines) + "\n")
    return bad, "\n".join(lines)


def readme(txt):
    """Puts the check's summary in README.md's phb-erc block."""
    path = HERE / "README.md"
    s = path.read_text()
    a, b = "<!-- BEGIN phb-erc -->", "<!-- END phb-erc -->"
    if a in s and b in s:
        pre, rest = s.split(a, 1)
        post = rest.split(b, 1)[1]
        path.write_text(f"{pre}{a}\n```text\n{txt}\n```\n{b}{post}")


if __name__ == "__main__":
    bad, txt = write()
    print(txt)
    readme(txt)
    sys.exit(1 if bad else 0)
