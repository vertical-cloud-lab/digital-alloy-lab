"""FT-1 scan controller board (issue 551), rev A1 round 6: the parts, their pins' nets, and where each block goes.

This is study-rev-a1/round6's copy of round4/design.py, which is kicad/design.py (rev A, the ordered board) with
round 4's circuit changes made in place. Each of those carries a "round 4" comment and is listed in ROUND4_CHANGES at
the end (../round4/README.md says why). Round 6's own changes go in the same way: a "round 6" comment at the part,
and a line in ROUND6_CHANGES. Until one is made, the part list is round 4's, part for part.
One source for the schematic (gen_sch.py), the board edits (layout/) and the BOM/CPL (export.py). Rev A's circuit is
the one in ../../design/spec.md. Symbols and footprints are KiCad 9's stock libraries, except the few in ./lib (custom).

Board frame: KiCad mm, origin at the board's top-left corner, +x right, +y down; the field connector edge is y = 100.
"""
from __future__ import annotations

from dataclasses import dataclass, field

# round 4, item 6 (whole-machine review, S4): RESET as a fifth isolated 24 V input on J4 pin 6, in parallel with SW2,
# and J9 removed. One switch, so the board with and without it both come from this file.
# NOT KEPT in round 4, so the switch stays off. The variant needs no barrier change and passes every board check,
# but with the station's button held or stuck closed, a dip of the field 24 V of 2 ms or more clears the permit
# latch and sets it again with nobody pressing (simulated twice, independently: circuit-checks/README.md and
# adversarial/pass1/race.py). SW2 and J9 stay cleared in that case. ../ROUNDS.md says what would let it in.
RESET_INPUT = False

BOARD_W, BOARD_H = 166.0, 100.0
NOTCH = dict(cx=83.0, cy=100.2, r=6.0)          # the Hammond 1590D's front-middle screw boss (r 4.94) + 0.74 mm
HOLES = [(5.0, 5.0), (5.0, 93.0), (161.0, 93.0), (106.0, 5.0)]   # M3, plated, CHASSIS

# isolation barriers (keep-out bands, all layers): name -> (x0, y0, x1, y1)
BAR_H = 50.0          # horizontal barrier between LOGIC (above) and HEAD / LASER / FIELD (below)
BAR_HW = 1.75         # half-width of every barrier band (3.5 mm gaps)
BAR_X = dict(B1=73.0, B2=114.75, B3=142.25)    # vertical barriers: HEAD|LASER, LASER|FIELD, FIELD|LOGIC

DOMAINS = {
    # name: (ground net, region polygons as rectangles (x0, y0, x1, y1))
    "LOGIC": ("GND", [(0.0, 0.0, BOARD_W, BAR_H - BAR_HW), (BAR_X["B3"] + BAR_HW, BAR_H - BAR_HW, BOARD_W, BOARD_H)]),
    "HEAD": ("GND_H", [(0.0, BAR_H + BAR_HW, BAR_X["B1"] - BAR_HW, BOARD_H)]),
    "LASER": ("GND_L", [(BAR_X["B1"] + BAR_HW, BAR_H + BAR_HW, BAR_X["B2"] - BAR_HW, BOARD_H)]),
    "FIELD": ("0V_F", [(BAR_X["B2"] + BAR_HW, BAR_H + BAR_HW, BAR_X["B3"] - BAR_HW, BOARD_H)]),
}

# placement regions for the auto-packer (x0, y0, x1, y1): block -> region
REGIONS = {
    "ENTRY": (145.0, 52.0, 165.0, 89.0),
    "BUCK": (120.0, 29.0, 165.0, 47.5),
    "MCU": (100.0, 2.0, 166.0, 28.0),
    "WD": (40.0, 2.0, 100.0, 30.0),
    "ETH": (2.0, 9.0, 40.0, 30.0),
    "LOGIC_ISO": (2.0, 31.0, 120.0, 47.5),
    "PERMIT": (55.0, 27.0, 104.0, 44.0),
    "HEAD": (2.0, 52.5, 70.5, 86.0),
    "LASER": (75.5, 52.5, 112.5, 92.0),
    "FIELD": (117.0, 52.5, 140.0, 86.0),
}


@dataclass
class Part:
    ref: str
    value: str
    symbol: str                      # "Lib:Name" (KiCad stock) or "scan_controller:Name" (./lib)
    footprint: str                   # "Lib:Name"
    pins: dict                       # pin number (str) -> net name
    domain: str
    block: str
    lcsc: str = ""                   # JLC/LCSC part number ("" = resolve from the value, or not assembled)
    mpn: str = ""
    dnp: bool = False
    pos: tuple | None = None         # (x, y, rot) explicit, else auto-placed in its block's region
    side: str = "F"
    note: str = ""
    fields: dict = field(default_factory=dict)


PARTS: list[Part] = []

# round 4 part choices: (value, LCSC number, maker part number). Reasons and data sheet numbers:
# part-checks/REPORT.md
OPTO_GATE = ("6N137S-TA1-L", "C92651", "6N137S-TA1-L")     # Lite-On, CMH/CML 10 kV/us minimum (round 6: U21 only)
# round 6 part choice (value, LCSC number, maker part number); the data sheet numbers are in part-checks/REPORT.md
GATE_ISO = ("UCC5304DWVR", "C2878299", "UCC5304DWVR")      # TI: output low with either supply below its lockout


def add(*a, **k):
    p = Part(*a, **k)
    PARTS.append(p)
    return p


def R(ref, value, n1, n2, domain, block, size="0603", **k):
    fp = {"0603": "Resistor_SMD:R_0603_1608Metric", "0805": "Resistor_SMD:R_0805_2012Metric",
          "1206": "Resistor_SMD:R_1206_3216Metric"}[size]
    return add(ref, value, "Device:R", fp, {"1": n1, "2": n2}, domain, block, **k)


def C(ref, value, n1, n2, domain, block, size="0603", **k):
    fp = {"0603": "Capacitor_SMD:C_0603_1608Metric", "0805": "Capacitor_SMD:C_0805_2012Metric",
          "1206": "Capacitor_SMD:C_1206_3216Metric", "1210": "Capacitor_SMD:C_1210_3225Metric"}[size]
    return add(ref, value, "Device:C", fp, {"1": n1, "2": n2}, domain, block, **k)


def LED(ref, color, anode, cathode, domain, block, **k):
    lc = {"green": "C12624", "red": "C2286", "yellow": "C2287"}[color]
    return add(ref, f"LED {color}", "Device:LED", "LED_SMD:LED_0603_1608Metric", {"2": anode, "1": cathode}, domain,
               block, lcsc=lc, **k)


def TP(ref, net, domain, block, label, **k):
    return add(ref, label, "Connector:TestPoint", "TestPoint:TestPoint_Pad_D1.5mm", {"1": net}, domain, block,
               note="test point, no part", **k)


# ================================================================================================
# LOGIC: 24 V entry, buck, Pico 2, watchdogs, LEDs, headers
# ================================================================================================
add("J1", "24 V in", "Connector_Generic:Conn_01x02",
    "Connector_Phoenix_MSTB:PhoenixContact_MSTBA_2,5_2-G-5,08_1x02_P5.08mm_Horizontal",
    {"1": "+24V_IN", "2": "GND"}, "LOGIC", "ENTRY", lcsc="C441204", mpn="KF2EDGR-5.08-2P", pos=(150.5, 95.0, 0))
add("F1", "1A 63V fast", "Device:Fuse", "Fuse:Fuse_1206_3216Metric", {"1": "+24V_IN", "2": "+24V_F"}, "LOGIC",
    "ENTRY", lcsc="C151135", mpn="0466001.NRHF")
add("D1", "SS210", "Diode:SS210", "Diode_SMD:D_SMA", {"2": "+24V_F", "1": "+24V"}, "LOGIC", "ENTRY", lcsc="C14996",
    note="reverse polarity")
add("D2", "SMBJ58A", "Device:D_Zener", "Diode_SMD:D_SMB", {"1": "+24V", "2": "GND"}, "LOGIC", "ENTRY",
    lcsc="C135085", mpn="SMBJ58A-13-F", note="unidirectional TVS, drawn as a Zener: pin 1 = cathode = pad 1 (band) on +24V",
    fields={"near": "D1"})
add("C1", "33uF 100V", "Device:C_Polarized", "Capacitor_SMD:CP_Elec_10x10", {"1": "+24V", "2": "GND"}, "LOGIC",
    "ENTRY", lcsc="C45162", mpn="RVT2A330M1010")
C("C2", "2.2uF 100V", "+24V", "GND", "LOGIC", "ENTRY", size="1210", lcsc="C55151", fields={"near": "D1"})
C("C3", "2.2uF 100V", "+24V", "GND", "LOGIC", "BUCK", size="1210", lcsc="C55151")
add("U1", "LM5164DDAR", "Regulator_Switching:LM5164DDA",
    "Package_SO:HSOP-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.1mm",
    {"1": "GND", "2": "+24V", "3": "BUCK_EN", "4": "BUCK_RON", "5": "BUCK_FB", "6": "", "7": "BUCK_BST",
     "8": "BUCK_SW", "9": "GND"}, "LOGIC", "BUCK", lcsc="C477928", pos=(152.0, 37.0, 0))
add("L1", "33uH", "Device:L", "Inductor_SMD:L_Sunlord_SWPA6045S", {"1": "BUCK_SW", "2": "+5V"}, "LOGIC", "BUCK",
    lcsc="C83451", mpn="SWPA6045S330MT")
C("C6", "2.2nF", "BUCK_BST", "BUCK_SW", "LOGIC", "BUCK")
R("R1", "31.6k 1%", "+5V", "BUCK_FB", "LOGIC", "BUCK")
R("R2", "10k 1%", "BUCK_FB", "GND", "LOGIC", "BUCK")
R("R3", "31.6k 1%", "GND", "BUCK_RON", "LOGIC", "BUCK",
  note="RON to GND (data sheet pin 4): F_SW = 5 V x 2500 / 31.6 kohm = 396 kHz")
R("R4", "100k 1%", "+24V", "BUCK_EN", "LOGIC", "BUCK")
R("R5", "13.7k 1%", "BUCK_EN", "GND", "LOGIC", "BUCK")
R("R6", "100k", "BUCK_SW", "BUCK_RR", "LOGIC", "BUCK", note="type-3 ripple injection (Rr)")
C("C7", "3.3nF", "BUCK_RR", "+5V", "LOGIC", "BUCK", note="type-3 ripple injection (Cr)")
C("C8", "100nF", "BUCK_RR", "BUCK_FB", "LOGIC", "BUCK", note="type-3 ripple injection (Cac)")
C("C4", "22uF", "+5V", "GND", "LOGIC", "BUCK", size="1206")
C("C5", "22uF", "+5V", "GND", "LOGIC", "BUCK", size="1206")
R("R7", "2.2k", "+5V", "LED_PWR", "LOGIC", "BUCK")
LED("D4", "green", "LED_PWR", "GND", "LOGIC", "BUCK", note="PWR")
R("R37", "0R", "GND", "CHASSIS_E", "LOGIC", "ENTRY", size="0805", note="GND to chassis at the 24 V entry (or 1M)", fields={"near": "MH3"})
C("C51", "10nF 100V", "GND", "CHASSIS_E", "LOGIC", "ENTRY", size="0805", dnp=True, note="option with R37 = 1M", fields={"near": "MH3"})
TP("TP1", "+24V", "LOGIC", "ENTRY", "24V")
TP("TP2", "+5V", "LOGIC", "BUCK", "5V")
TP("TP3", "GND", "LOGIC", "BUCK", "GND")

add("D3", "B5819W", "Device:D_Schottky", "Diode_SMD:D_SOD-123", {"2": "+5V", "1": "VSYS"}, "LOGIC", "MCU",
    lcsc="C8598")
C("C10", "10uF", "VSYS", "GND", "LOGIC", "MCU", size="0805")
pico = {"1": "PERMIT_RB", "2": "SERVICE", "3": "GND", "4": "XY_CLK", "5": "XY_SYNC", "6": "XY_X", "7": "XY_Y",
        "8": "GND", "9": "XY_Z", "10": "XY_STATUS", "11": "GATE_REQ", "12": "WD_HB", "13": "GND", "14": "DAC_SCLK",
        "15": "DAC_MOSI", "16": "LASER_PG", "17": "DAC_CS", "18": "GND", "19": "ARM", "20": "AUX1_RAW",
        "21": "ETH_MISO", "22": "ETH_CS", "23": "GND", "24": "ETH_SCK", "25": "ETH_MOSI", "26": "HOST_RB",
        "27": "ETH_RST", "28": "GND", "29": "IN1", "30": "", "31": "IN2", "32": "IN3", "33": "GND", "34": "IN4",
        "35": "", "36": "+3V3", "37": "", "38": "GND", "39": "VSYS", "40": ""}
add("A1", "Raspberry Pi Pico 2", "MCU_Module:RaspberryPi_Pico", "Module:RaspberryPi_Pico_SMD", pico, "LOGIC", "MCU",
    lcsc="C41407547", mpn="SC1631 (Pico 2)", pos=(139.2, 15.5, "usb+x"),
    note="Pico 2 W fits the same footprint; Wi-Fi unused (issue 549)")
# round 4 (gate review, finding 5): 4.7k, was 100k. Erratum RP2350-E9 needs 8.2 kohm or less to pull a pad low once
# its input buffer is on; the Pico drives 0.7 mA into each when high.
R("R8", "4.7k", "GATE_REQ", "GND", "LOGIC", "WD", note="gate request pull-down (4.7k for RP2350-E9; rev A: 100k)")
R("R9", "4.7k", "WD_HB", "GND", "LOGIC", "WD", note="heartbeat pull-down (4.7k for RP2350-E9; rev A: 100k)")

# watchdogs and gate logic (3.3 V, from the Pico's 3V3)
R("R11", "10k", "+3V3", "WD_CLR", "LOGIC", "WD")
C("C15", "100nF", "WD_CLR", "GND", "LOGIC", "WD", note="power-on clear of both one-shots")
add("U10", "74LVC1G123", "74xGxx:74LVC1G123", "Package_SO:VSSOP-8_2.3x2mm_P0.5mm",
    {"1": "GND", "2": "XY_SYNC", "3": "WD_CLR", "4": "GND", "5": "SYNC_OK", "6": "WDS_C", "7": "WDS_RC",
     "8": "+3V3"}, "LOGIC", "WD", lcsc="C77273", mpn="74LVC1G123DC,125", note="frame watchdog, tw ~30 us",
    pos=(66.0, 13.0, 0))
R("R10", "30.1k 1%", "+3V3", "WDS_RC", "LOGIC", "WD")
C("C14", "1nF C0G", "WDS_C", "WDS_RC", "LOGIC", "WD")
C("C16", "100nF", "+3V3", "GND", "LOGIC", "WD")
add("U12", "74LVC1G123", "74xGxx:74LVC1G123", "Package_SO:VSSOP-8_2.3x2mm_P0.5mm",
    {"1": "GND", "2": "WD_HB", "3": "WD_CLR", "4": "GND", "5": "HB_OK", "6": "WDH_C", "7": "WDH_RC",
     "8": "+3V3"}, "LOGIC", "WD", lcsc="C77273", mpn="74LVC1G123DC,125", note="firmware watchdog, tw ~5 ms",
    pos=(66.0, 23.0, 0))
R("R38", "49.9k 1%", "+3V3", "WDH_RC", "LOGIC", "WD")
C("C52", "100nF X7R", "WDH_C", "WDH_RC", "LOGIC", "WD")
C("C53", "100nF", "+3V3", "GND", "LOGIC", "WD")
add("U11", "74LVC1G08", "74xGxx:74LVC1G08", "Package_TO_SOT_SMD:SOT-23-5",
    {"1": "SYNC_OK", "2": "HB_OK", "3": "GND", "4": "ARM", "5": "+3V3"}, "LOGIC", "WD", lcsc="C7666",
    note="ARM = SYNC_OK AND HB_OK", pos=(78.0, 18.0, 0))
C("C17", "100nF", "+3V3", "GND", "LOGIC", "WD")
add("U13", "74LVC1G08", "74xGxx:74LVC1G08", "Package_TO_SOT_SMD:SOT-23-5",
    {"1": "GATE_REQ", "2": "ARM", "3": "GND", "4": "GATE_DRV", "5": "+3V3"}, "LOGIC", "WD", lcsc="C7666",
    note="GATE_DRV = GATE_REQ AND ARM", pos=(88.0, 18.0, 0))
C("C54", "100nF", "+3V3", "GND", "LOGIC", "WD")
# round 6: R12 is in series with U20's logic input (it was the gate optocoupler's LED resistor)
R("R12", "2.2k", "GATE_FINAL", "GATE_IN", "LOGIC", "LOGIC_ISO", note="with R39: U20's input gets 0.81 of GATE_FINAL")
R("R13", "150R", "ARM", "OPTO_A_A", "LOGIC", "LOGIC_ISO", note="arm opto LED, ~10 mA")
R("R14", "1k", "ARM", "LED_ARM", "LOGIC", "WD")
LED("D6", "yellow", "LED_ARM", "GND", "LOGIC", "WD", note="ARMED")
R("R15", "1k", "GATE_FINAL", "LED_GATE", "LOGIC", "WD")
LED("D5", "red", "LED_GATE", "GND", "LOGIC", "WD", note="GATE")
R("R16", "47R", "AUX1_RAW", "AUX1", "LOGIC", "WD")
R("R17", "47R", "GATE_FINAL", "AUX2", "LOGIC", "WD")
add("J7", "AUX", "Connector_Generic:Conn_01x04", "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical",
    {"1": "AUX1", "2": "AUX2", "3": "GND", "4": "GND"}, "LOGIC", "WD", dnp=True,
    note="layer marker and LASERON copy for the recorder; not fitted")
for i, (n, lab) in enumerate([("XY_CLK", "CLK"), ("XY_SYNC", "SYNC"), ("XY_X", "X"), ("XY_Y", "Y"), ("WD_HB", "HB"),
                              ("ARM", "ARM"), ("GATE_REQ", "GREQ"), ("GATE_DRV", "GDRV"), ("+3V3", "3V3")]):
    TP(f"TP{10 + i}", n, "LOGIC", "WD", lab)

# optional Ethernet (W5500 module header) and its 3.3 V
add("U2", "AMS1117-3.3", "Regulator_Linear:AMS1117-3.3", "Package_TO_SOT_SMD:SOT-223-3_TabPin2",
    {"3": "+5V", "2": "+3V3_AUX", "1": "GND"}, "LOGIC", "ETH", lcsc="C6186", dnp=True,
    note="only with the W5500 module", pos=(30.0, 22.0, 0))
C("C12", "10uF", "+5V", "GND", "LOGIC", "ETH", size="0805", dnp=True)
C("C13", "22uF", "+3V3_AUX", "GND", "LOGIC", "ETH", size="1206", dnp=True)
add("J6", "W5500 module", "Connector_Generic:Conn_02x05_Odd_Even",
    "Connector_PinHeader_2.54mm:PinHeader_2x05_P2.54mm_Vertical",
    {"1": "+3V3_AUX", "2": "GND", "3": "ETH_SCK", "4": "ETH_MOSI", "5": "ETH_MISO", "6": "ETH_CS", "7": "",
     "8": "ETH_RST", "9": "+5V", "10": "GND"}, "LOGIC", "ETH", dnp=True, note="optional W5500 Ethernet module",
    pos=(14.0, 15.0, 0))

# status inputs: pull-ups on the logic side of the EL357Ns
for i in range(1, 5):
    R(f"R5{i}", "10k", "+3V3", f"IN{i}", "LOGIC", "LOGIC_ISO")

# ================================================================================================
# HEAD: isolated RS-422 to the hurrySCAN 25 (XY2-100)
# ================================================================================================
add("PS1", "B0505S-1WR3", "scan_controller:B05xxS-1WR3", "scan_controller:SIP-4_B05xxS-1WR3",
    {"1": "GND", "2": "+5V", "3": "GND_H", "4": "+5V_H"}, "HEAD", "LOGIC_ISO", lcsc="C512048",
    note="5 V -> 5 V isolated, 1 W, 1.5 kVDC", pos=(63.0, BAR_H, "pins_down"))
C("C18", "10uF", "+5V", "GND", "LOGIC", "LOGIC_ISO", size="0805")
C("C19", "10uF", "+5V_H", "GND_H", "HEAD", "HEAD", size="0805")
R("R18", "1k", "+5V_H", "GND_H", "HEAD", "HEAD", note="minimum load for the unregulated module")
add("U30", "AMS1117-3.3", "Regulator_Linear:AMS1117-3.3", "Package_TO_SOT_SMD:SOT-223-3_TabPin2",
    {"3": "+5V_H", "2": "+3V3_H", "1": "GND_H"}, "HEAD", "HEAD", lcsc="C6186", pos=(63.0, 61.5, 0))
C("C20", "22uF", "+3V3_H", "GND_H", "HEAD", "HEAD", size="1206")
R("R19", "1k", "+3V3_H", "LED_HEAD", "HEAD", "HEAD")
LED("D7", "green", "LED_HEAD", "GND_H", "HEAD", "HEAD", note="HEAD")
add("U31", "CA-IS3740HW", "Isolator:ADuM1400xRW", "Package_SO:SOIC-16W_7.5x10.3mm_P1.27mm",
    {"1": "+3V3", "2": "GND", "3": "XY_CLK", "4": "XY_SYNC", "5": "XY_X", "6": "XY_Y", "7": "", "8": "GND",
     "9": "GND_H", "10": "+3V3_H", "11": "H_Y", "12": "H_X", "13": "H_SYNC", "14": "H_CLK", "15": "GND_H",
     "16": "+3V3_H"}, "HEAD", "LOGIC_ISO", lcsc="C528653", pos=(34.0, BAR_H, "side1_up"),
    note="4 forward channels: same pinout as ADuM1400 / ISO7740 (CA-IS3741 is 3 + 1)")
C("C22", "100nF", "+3V3", "GND", "LOGIC", "LOGIC_ISO")
C("C23", "100nF", "+3V3_H", "GND_H", "HEAD", "HEAD")
add("U32", "CA-IS3722HS", "Isolator:ISO7721D", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
    {"1": "+3V3", "2": "XY_STATUS", "3": "XY_Z", "4": "GND", "5": "GND_H", "6": "H_Z", "7": "H_STATUS",
     "8": "+3V3_H"}, "HEAD", "LOGIC_ISO", lcsc="C428879", pos=(50.0, BAR_H, "side1_up"),
    note="same channel directions as ISO7721 (CA-IS3721 is the mirror image)")
C("C24", "100nF", "+3V3", "GND", "LOGIC", "LOGIC_ISO")
C("C25", "100nF", "+3V3_H", "GND_H", "HEAD", "HEAD")
for k, (sig, pn) in enumerate([("CLK", "CLK"), ("SYNC", "SYNC"), ("X", "X"), ("Y", "Y"), ("Z", "Z")]):
    add(f"U3{3 + k}", "SP3485EN", "Interface_UART:SP3485EN", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
        {"1": "", "2": "+3V3_H", "3": "+3V3_H", "4": f"H_{sig}", "5": "GND_H", "6": f"{pn}_P", "7": f"{pn}_N",
         "8": "+3V3_H"}, "HEAD", "HEAD", lcsc="C8963", dnp=(sig == "Z"),
        note=f"RS-422 driver, {sig}" + (": DNP, DB-25 pins 5/18 are do-not-connect without the head's z option"
                                         if sig == "Z" else ""),
        pos=(62.0 - 7.0 * k, 72.0, "side1_up"))
    C(f"C{26 + k}", "100nF", "+3V3_H", "GND_H", "HEAD", "HEAD")
add("U38", "SP3485EN", "Interface_UART:SP3485EN", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
    {"1": "H_STATUS", "2": "GND_H", "3": "GND_H", "4": "GND_H", "5": "GND_H", "6": "ST_P", "7": "ST_N",
     "8": "+3V3_H"}, "HEAD", "HEAD", lcsc="C8963", note="RS-422 receiver, STATUS", pos=(27.0, 72.0, "side1_up"))
C("C31", "100nF", "+3V3_H", "GND_H", "HEAD", "HEAD")
R("R20", "120R", "ST_P", "ST_N", "HEAD", "HEAD", note="STATUS termination")
R("R21", "680R", "+3V3_H", "ST_P", "HEAD", "HEAD", note="fail-safe bias: 3.3 V x 120 / 1480 = 268 mV > 200 mV")
R("R22", "680R", "ST_N", "GND_H", "HEAD", "HEAD", note="fail-safe bias")
for k, pn in enumerate(["CLK", "SYNC", "X", "Y", "Z", "ST"]):
    add(f"D2{k}", "SM712", "Diode:SM712_SOT23", "Package_TO_SOT_SMD:SOT-23",
        {"1": f"{pn}_N", "2": f"{pn}_P", "3": "GND_H"}, "HEAD", "HEAD", lcsc="C32677", mpn="PSM712-LF-T7",
        dnp=(pn == "Z"), note="-7/+12 V TVS on the pair" + (": DNP with U37" if pn == "Z" else ""))
db = {"0": "CHASSIS", "1": "CLK_N", "14": "CLK_P", "2": "SYNC_N", "15": "SYNC_P", "3": "X_N", "16": "X_P",
      "4": "Y_N", "17": "Y_P", "5": "Z_N", "18": "Z_P", "6": "ST_N", "19": "ST_P"}
for n in list(range(7, 14)) + list(range(20, 26)):
    db[str(n)] = ""
add("J2", "DB-25 female (XY2-100)", "Connector:DB25_Socket_MountingHoles",
    "Connector_Dsub:DSUB-25_Socket_Horizontal_P2.77x2.84mm_EdgePinOffset9.90mm_Housed_MountingHolesOffset11.32mm",
    db, "HEAD", "HEAD", lcsc="C77838", mpn="DS1037-25FNAKT74-0CC", pos=(37.0, 100.0, "edge"))
R("R23", "1M", "GND_H", "CHASSIS", "HEAD", "HEAD", size="0805", note="GND_H bleed to chassis")
C("C32", "4.7nF 1kV", "GND_H", "CHASSIS", "HEAD", "HEAD", size="1206", lcsc="C9192")
TP("TP30", "+3V3_H", "HEAD", "HEAD", "3V3H")
TP("TP31", "GND_H", "HEAD", "HEAD", "GNDH")

# ================================================================================================
# LASER: isolated 0-10 V power set point and the laser gate
# ================================================================================================
add("PS2", "B0512S-1WR3", "scan_controller:B05xxS-1WR3", "scan_controller:SIP-4_B05xxS-1WR3",
    {"1": "GND", "2": "+5V", "3": "GND_L", "4": "+12V_L"}, "LASER", "LOGIC_ISO", lcsc="C7465188",
    note="5 V -> 12 V isolated, 1 W, 1.5 kVDC", pos=(110.7, BAR_H, "pins_down"))
C("C33", "10uF", "+5V", "GND", "LOGIC", "LOGIC_ISO", size="0805")
C("C34", "10uF 25V", "+12V_L", "GND_L", "LASER", "LASER", size="0805")
add("U22", "78L05", "Regulator_Linear:L78L05_SOT89", "Package_TO_SOT_SMD:SOT-89-3",
    {"3": "+12V_L", "2": "GND_L", "1": "+5V_L"}, "LASER", "LASER", lcsc="C347258", pos=(108.0, 63.0, 0))
C("C35", "1uF", "+12V_L", "GND_L", "LASER", "LASER", size="0805")
C("C36", "10uF", "+5V_L", "GND_L", "LASER", "LASER", size="0805")
R("R24", "2.2k", "+5V_L", "LED_LASER", "LASER", "LASER")
LED("D8", "green", "LED_LASER", "GND_L", "LASER", "LASER", note="LASER")
add("U23", "CA-IS3741LW", "Isolator:ADuM1401xRW", "Package_SO:SOIC-16W_7.5x10.3mm_P1.27mm",
    {"1": "+3V3", "2": "GND", "3": "DAC_SCLK", "4": "DAC_MOSI", "5": "DAC_CS", "6": "LASER_PG", "7": "+3V3",
     "8": "GND", "9": "GND_L", "10": "+5V_L", "11": "+5V_L", "12": "L_CS", "13": "L_MOSI", "14": "L_SCLK",
     "15": "GND_L", "16": "+5V_L"}, "LASER", "LOGIC_ISO", lcsc="C428891", pos=(91.0, BAR_H, "side1_up"),
    note="3 forward + 1 reverse: same pinout as ADuM1401 (CA-IS3742 is 2 + 2); VI4 tied high: LASER_PG reads 1 "
         "when the laser side is powered, 0 (L = default low) when it isn't")
C("C37", "100nF", "+3V3", "GND", "LOGIC", "LOGIC_ISO")
C("C38", "100nF", "+5V_L", "GND_L", "LASER", "LASER")
add("U24", "DAC8551IADGKR", "Analog_DAC:DAC8551IxDGK", "Package_SO:VSSOP-8_3x3mm_P0.65mm",
    {"1": "+5V_L", "2": "VREF_2V5", "3": "DAC_OUT", "4": "DAC_OUT", "5": "L_CS", "6": "L_SCLK", "7": "L_MOSI",
     "8": "GND_L"}, "LASER", "LASER", lcsc="C524800", note="16-bit, powers up at zero scale",
    pos=(92.0, 64.0, 0))
C("C39", "100nF", "+5V_L", "GND_L", "LASER", "LASER")
C("C40", "1uF", "+5V_L", "GND_L", "LASER", "LASER", size="0805")
add("U25", "REF3025", "Reference_Voltage:REF3025", "Package_TO_SOT_SMD:SOT-23",
    {"1": "+5V_L", "2": "VREF_2V5", "3": "GND_L"}, "LASER", "LASER", lcsc="C11334", mpn="REF3025AIDBZR", pos=(84.0, 64.0, 0))
C("C41", "1uF", "VREF_2V5", "GND_L", "LASER", "LASER", size="0805")
C("C42", "100nF", "+5V_L", "GND_L", "LASER", "LASER")
R("R26", "1.00k 0.1%", "DAC_OUT", "OPA_IN", "LASER", "LASER")
C("C43", "1nF C0G", "OPA_IN", "GND_L", "LASER", "LASER")
add("Q1", "2N7002", "Transistor_FET:2N7002", "Package_TO_SOT_SMD:SOT-23", {"1": "NARM", "2": "GND_L", "3": "OPA_IN"},
    "LASER", "LASER", lcsc="C8545", note="analog clamp: on unless armed")
add("U26", "OPA197IDR", "Amplifier_Operational:OPA197xD", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
    {"1": "", "2": "OPA_FB", "3": "OPA_IN", "4": "GND_L", "5": "", "6": "OPA_OUT", "7": "+12V_L", "8": ""},
    "LASER", "LASER", lcsc="C79274", pos=(100.0, 73.0, 0))
R("R27", "30.1k 0.1%", "OPA_OUT", "OPA_FB", "LASER", "LASER")
R("R28", "10.0k 0.1%", "OPA_FB", "GND_L", "LASER", "LASER")
C("C44", "22pF C0G", "OPA_OUT", "OPA_FB", "LASER", "LASER")
C("C45", "100nF", "+12V_L", "GND_L", "LASER", "LASER")
C("C46", "1uF 25V", "+12V_L", "GND_L", "LASER", "LASER", size="0805")
R("R29", "49.9R", "OPA_OUT", "AOUT", "LASER", "LASER")
add("D10", "SMAJ12A", "Device:D_Zener", "Diode_SMD:D_SMA", {"1": "AOUT", "2": "GND_L"}, "LASER", "LASER",
    lcsc="C113957", note="unidirectional TVS: pin 1 = cathode = pad 1 (band) on AOUT")
R("R30", "100k", "AOUT", "GND_L", "LASER", "LASER")
# round 6 (finding B1): U20 is TI's UCC5304DWVR, an isolated gate driver. Its data sheet says the output is low
# whenever +3V3 or +12V_L is below its lockout, and with either one missing; a 6N137S output is not specified below
# 2.7 V or from 3.6 to 4.5 V of +5V_L. GATE_ISO_OUT is high for "gate on" (NGATE was low).
# Two dividers make the levels safe on paper too:
#   R31 (10k) and R33 (4.7k) put 0.32 of U20's output on GATE_L. TI promises only that the unpowered or locked-out
#   output is "below 2.1 V"; U27 may read anything over 1.0 V as high. 2.1 V becomes 0.67 V; 11.0 V becomes 3.5 V
#   (U27 needs 2.4 V). R31 at U20 also slows the edge on the 35 mm GATE_L track.
#   R12 (2.2k) and R39 (10k) put 0.81 of GATE_FINAL on U20's input. A 74LVC gate is not specified below 1.65 V; from
#   a rail that low the input gets 1.34 V at most, under the 1.6 V it needs to read high. At 3.135 V it gets 2.46 V
#   (it needs 2.0 V).
# C81 (on +3V3) and C82 (on +12V_L) are new, one at each supply pin of U20. C47 stays where it is on +5V_L: on the
# board it sits on the feed of U23's pin 16, 3 mm from the pin.
add("U20", GATE_ISO[0], "scan_controller:UCC5304", "Package_SO:SOIC-8_7.5x5.85mm_P1.27mm",
    {"1": "GATE_IN", "2": "+3V3", "3": "+3V3", "4": "GND", "5": "GND_L", "6": "GND_L", "7": "GATE_ISO_OUT",
     "8": "+12V_L"},
    "LASER", "LOGIC_ISO", lcsc=GATE_ISO[1], mpn=GATE_ISO[2], pos=(101.9, BAR_H, "side1_up"),
    note="gate isolator: OUT = IN, low below either lockout")
C("C81", "100nF", "+3V3", "GND", "LOGIC", "LOGIC_ISO", note="U20 input-side supply")
R("R39", "10k", "GATE_IN", "GND", "LOGIC", "LOGIC_ISO", note="with R12: U20's input gets 0.81 of GATE_FINAL")
R("R31", "10k", "GATE_L", "GATE_ISO_OUT", "LASER", "LASER", note="with R33: U27's pin 3 gets 0.32 of U20's output")
R("R33", "4.7k", "GND_L", "GATE_L", "LASER", "LASER", note="with R31: U27's pin 3 gets 0.32 of U20's output")
C("C82", "100nF", "+12V_L", "GND_L", "LASER", "LASER", note="U20 output-side supply")
C("C47", "100nF", "+5V_L", "GND_L", "LASER", "LASER", note="U23 laser-side supply (pin 16)")
# round 4 (installed review): U21 is Lite-On's 6N137S-TA1-L, whose data sheet guarantees 10 kV/us of common-mode
# immunity; Everlight's plain 6N137S(TA) (C16496, rev A) has no rated figure. Same pinout and footprint.
add("U21", OPTO_GATE[0], "Isolator:6N137", "Package_DIP:SMDIP-8_W9.53mm",
    {"1": "", "2": "OPTO_A_A", "3": "GND", "4": "", "5": "GND_L", "6": "NARM", "7": "+5V_L", "8": "+5V_L"},
    "LASER", "LOGIC_ISO", lcsc=OPTO_GATE[1], mpn=OPTO_GATE[2], pos=(80.1, BAR_H, "side1_up"), note="arm opto")
R("R32", "1k", "+5V_L", "NARM", "LASER", "LASER")
C("C48", "100nF", "+5V_L", "GND_L", "LASER", "LASER")
# round 6: Q2 (which made ARM_L from NARM for U27's pin 3) is gone, and R33, its pull-up, is now the lower half of
# GATE_L's divider. U27's pin 3 (IN+) takes GATE_L and its pin 4 (IN-) takes NARM straight from U21: the gate is on
# only with GATE_L high AND NARM low, as before.
add("U27", "UCC27517DBVR", "scan_controller:UCC27517", "Package_TO_SOT_SMD:SOT-23-5",
    {"1": "+12V_L", "2": "GND_L", "3": "GATE_L", "4": "NARM", "5": "GATE_DRV_L"}, "LASER", "LASER", lcsc="C99395",
    note="gate driver: OUT = IN+ AND NOT IN-", pos=(87.0, 78.0, 0))
C("C49", "1uF 25V", "+12V_L", "GND_L", "LASER", "LASER", size="0805")
C("C50", "100nF", "+12V_L", "GND_L", "LASER", "LASER")
R("R34", "100R", "GATE_DRV_L", "GATE_OUT", "LASER", "LASER")
add("D11", "SMAJ15A", "Device:D_Zener", "Diode_SMD:D_SMA", {"1": "GATE_OUT", "2": "GND_L"}, "LASER", "LASER",
    lcsc="C113958", note="unidirectional TVS: pin 1 = cathode = pad 1 (band) on GATE_OUT")
R("R35", "10k", "GATE_OUT", "GND_L", "LASER", "LASER")
# round 4 (installed review): a place for a capacitor across the gate output at J3, NOT fitted. 10 nF takes a 0.25 us
# upset from 11 V to 2.6 V at the laser and delays real edges by 0.8 us (simulated there); fit it only after the gate
# timing has been measured on the laser.
C("C79", "10nF 50V", "GATE_OUT", "GND_L", "LASER", "LASER", dnp=True,
  note="option, not fitted: filter for sub-microsecond upsets on GATE_OUT", fields={"near": "J3"})
R("R36", "4.7k", "GATE_DRV_L", "LED_GATE_L", "LASER", "LASER")
LED("D9", "red", "LED_GATE_L", "GND_L", "LASER", "LASER", note="GATE OUT")
add("J3", "Laser", "Connector_Generic:Conn_01x04",
    "Connector_Phoenix_MC:PhoenixContact_MC_1,5_4-G-3.81_1x04_P3.81mm_Horizontal",
    {"1": "GATE_OUT", "2": "GND_L", "3": "AOUT", "4": "GND_L"}, "LASER", "LASER", lcsc="C441184",
    mpn="KF2EDGR-3.81-4P", pos=(99.0, 95.0, 0))
for i, (n, lab) in enumerate([("+12V_L", "12VL"), ("+5V_L", "5VL"), ("DAC_OUT", "DAC"), ("AOUT", "AOUT"),
                              ("GATE_OUT", "GATE"), ("GND_L", "GNDL")]):
    TP(f"TP{40 + i}", n, "LASER", "LASER", lab)

# ================================================================================================
# FIELD: four read-only 24 V status inputs (never in the safety chain)
# ================================================================================================
if RESET_INPUT:      # round 4, item 6: the new terminal is pin 6, beside 0V_F; IN1 to IN4 keep pins 1 to 4
    add("J4", "Status in", "Connector_Generic:Conn_01x06",
        "Connector_Phoenix_MC:PhoenixContact_MC_1,5_6-G-3.81_1x06_P3.81mm_Horizontal",
        {"1": "FIN1", "2": "FIN2", "3": "FIN3", "4": "FIN4", "5": "0V_F", "6": "FIN5"}, "FIELD", "FIELD",
        lcsc="C441186", mpn="KF2EDGR-3.81-6P", pos=(128.5, 95.0, 0))
else:
    add("J4", "Status in", "Connector_Generic:Conn_01x05",
        "Connector_Phoenix_MC:PhoenixContact_MC_1,5_5-G-3.81_1x05_P3.81mm_Horizontal",
        {"1": "FIN1", "2": "FIN2", "3": "FIN3", "4": "FIN4", "5": "0V_F"}, "FIELD", "FIELD", lcsc="C441185",
        mpn="KF2EDGR-3.81-5P", pos=(128.5, 95.0, 0))
xs = [119.5, 125.0, 130.5, 136.0]
FIELD_USE = {1: "O2 OK: the trace analyzer's alarm relay (energized below the set point), 24 V",
             2: "TRACE_SAMPLE valve coil sense (open = energized), 24 V",
             3: "SAFETY_OK from the G9SE chain (auxiliary contact), 24 V",
             4: "host heartbeat, 3.3-5 V logic toggling at 10 Hz or more (USB GPIO adapter on the Pi)"}
for i in range(1, 5):
    if i < 4:
        R(f"R4{i}", "4.7k", f"FIN{i}", f"FA{i}", "FIELD", "FIELD", size="1206")
        LED(f"D4{i}", "green", f"FA{i}", f"FL{i}", "FIELD", "FIELD", note=f"IN{i}")
        add(f"D5{i}", "1N4148W", "Diode:1N4148W", "Diode_SMD:D_SOD-123", {"1": f"FA{i}", "2": "0V_F"}, "FIELD",
            "FIELD", lcsc="C81598", note="reverse protection")
    else:   # logic-level heartbeat: no series LED (it would eat 1.8 V of a 3.3 V signal)
        R(f"R4{i}", "470R", f"FIN{i}", f"FL{i}", "FIELD", "FIELD", size="1206", note="3.3-5 V heartbeat in")
        add(f"D5{i}", "1N4148W", "Diode:1N4148W", "Diode_SMD:D_SOD-123", {"1": f"FL{i}", "2": "0V_F"}, "FIELD",
            "FIELD", lcsc="C81598", note="reverse protection")
    add(f"U4{i}", "EL357N(A)", "Isolator:LTV-357T", "Package_SO:SO-4_4.4x3.6mm_P2.54mm",
        {"1": f"FL{i}", "2": "0V_F", "3": "GND", "4": f"IN{i}"}, "FIELD", "LOGIC_ISO", lcsc="C359074",
        mpn="EL357N(A)(TA)-VG", pos=(xs[i - 1], BAR_H, "led_down"))
if RESET_INPUT:
    # round 4, item 6: PERMIT RESET from a 24 V push button at the station, built like IN1 to IN3. U45's transistor
    # pulls BTN_RC low the way SW2 does, so the latch sees one more button and nothing else changes: it still sets
    # only on the press's edge, and only while every permit is true. C80 is the one addition to the IN1 to IN3
    # circuit (whole-machine review, point e): this is the only input where a false "on" does something, and with
    # 1 uF across the two LEDs a press has to last about 1.1 ms at 24 V before BTN's edge (simulated, with the
    # fitted green LED's 3.1 V: 0.8 to 1.6 ms over 19 to 30 V).
    FIELD_USE[5] = "PERMIT RESET: a push button at the station, 24 V while pressed"
    R("R45", "4.7k", "FIN5", "FA5", "FIELD", "FIELD", size="1206")
    LED("D45", "green", "FA5", "FL5", "FIELD", "FIELD", note="PERMIT RESET")
    add("D55", "1N4148W", "Diode:1N4148W", "Diode_SMD:D_SOD-123", {"1": "FA5", "2": "0V_F"}, "FIELD", "FIELD",
        lcsc="C81598", note="reverse protection")
    C("C80", "1uF 50V X7R", "FA5", "0V_F", "FIELD", "FIELD", size="1206",
      note="filter: a press must last about 1.1 ms at 24 V before it counts (simulated)")
    add("U45", "EL357N(A)", "Isolator:LTV-357T", "Package_SO:SO-4_4.4x3.6mm_P2.54mm",
        {"1": "FL5", "2": "0V_F", "3": "GND", "4": "BTN_RC"}, "FIELD", "LOGIC_ISO", lcsc="C359074",
        mpn="EL357N(A)(TA)-VG", pos=(BAR_X["B3"], 63.0, 0), note="PERMIT RESET: in parallel with SW2")


# ================================================================================================
# GATE PERMIT (issue 550's gate-permit board, stage 1): pure logic, no code. The laser sees the gate only while
#   P1 (O2 below the trip AND the sample valve open) AND P2 (host heartbeat alive) AND P3 (gate high for less than
#   T_max) hold, and a person has pressed RESET since the last drop. The RP2350 drives only GATE_REQ into it (via
#   GATE_DRV) and reads PERMIT and HOST_OK through 1k resistors; nothing from the MCU can set the latch or T_max.
# ================================================================================================
add("U50", "74LVC1G02", "74xGxx:74LVC1G02", "Package_TO_SOT_SMD:SOT-23-5",
    {"1": "IN1", "2": "IN2", "3": "GND", "4": "P1_OK", "5": "+3V3"}, "LOGIC", "PERMIT",
    lcsc="C2859595", mpn="SN74LVC1G02DBVT",      # round 4: the DBVT reel; C16360 (DBVR) had no stock on 2026-12-25
    note="P1_OK = NOT IN1 AND NOT IN2 (both optos lit: O2 OK and valve open)", pos=(66.0, 31.0, 0))
C("C65", "100nF", "+3V3", "GND", "LOGIC", "PERMIT")
add("U51", "74LVC1G123", "74xGxx:74LVC1G123", "Package_SO:VSSOP-8_2.3x2mm_P0.5mm",
    {"1": "IN4", "2": "+3V3", "3": "WD_CLR", "4": "GND", "5": "P2_OK", "6": "HBP_C", "7": "HBP_RC", "8": "+3V3"},
    "LOGIC", "PERMIT", lcsc="C77273", mpn="74LVC1G123DC,125",
    note="P2: host heartbeat one-shot on IN4's falling edge (A), B tied high, tw ~250 ms; a line stuck high or low "
         "drops P2_OK. IN4 idles high with no host, so WD_CLR rising at power-up can't fire it (was A = GND, B = IN4: "
         "true for 250 ms after power-up, sim/spice/permit.py)", pos=(74.0, 31.0, 0))
R("R60", "249k 1%", "+3V3", "HBP_RC", "LOGIC", "PERMIT")
C("C60", "1uF 50V X7R", "HBP_C", "HBP_RC", "LOGIC", "PERMIT", size="1206")
C("C66", "100nF", "+3V3", "GND", "LOGIC", "PERMIT")
add("U52", "74LVC1G123", "74xGxx:74LVC1G123", "Package_SO:VSSOP-8_2.3x2mm_P0.5mm",
    {"1": "GND", "2": "GATE_DRV", "3": "GATE_DRV", "4": "GND", "5": "DWELL_WIN", "6": "DW_C", "7": "DW_RC",
     "8": "+3V3"}, "LOGIC", "PERMIT", lcsc="C77273", mpn="74LVC1G123DC,125",
    note="P3: dwell window, starts on the gate's rising edge, cleared when it falls; T_max ~100 ms, ~430 ms with JP2",
    pos=(84.0, 31.0, 0))
R("R61", "100k 1%", "+3V3", "DW_RC", "LOGIC", "PERMIT")
C("C61", "1uF 50V X7R", "DW_C", "DW_RC", "LOGIC", "PERMIT", size="1206")
C("C62", "3.3uF 50V X7R", "DW_C", "DW_JP", "LOGIC", "PERMIT", size="1206", note="in with JP2: T_max ~430 ms (T3)")
add("JP2", "T_MAX 430 ms", "Connector_Generic:Conn_01x02", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
    {"1": "DW_JP", "2": "DW_RC"}, "LOGIC", "PERMIT", note="open: 100 ms (Ø40 bed); shunt: 430 ms (T3 bars)")
C("C67", "100nF", "+3V3", "GND", "LOGIC", "PERMIT")
add("U53", "74LVC3G14", "74xGxx:74LVC3G14", "Package_SO:VSSOP-8_2.3x2mm_P0.5mm",
    {"1": "DWELL_WIN", "7": "NDWELL", "3": "BTN_RC", "5": "BTN", "6": "FAULT_F", "2": "NFAULT", "4": "GND",
     "8": "+3V3"}, "LOGIC", "PERMIT", note="Schmitt inverters: dwell window, RESET button, filtered dwell fault",
    pos=(92.0, 31.0, 0))
C("C68", "100nF", "+3V3", "GND", "LOGIC", "PERMIT")
add("U54", "74LVC1G08", "74xGxx:74LVC1G08", "Package_TO_SOT_SMD:SOT-23-5",
    {"1": "GATE_DRV", "2": "NDWELL", "3": "GND", "4": "FAULT_RAW", "5": "+3V3"}, "LOGIC", "PERMIT", lcsc="C7666",
    note="dwell fault: the gate is still high after the window ran out", pos=(88.0, 38.5, 0))
C("C69", "100nF", "+3V3", "GND", "LOGIC", "PERMIT")
R("R62", "1k", "FAULT_RAW", "FAULT_F", "LOGIC", "PERMIT", note="1 us filter: ignores the ns race at each gate edge")
C("C63", "1nF C0G", "FAULT_F", "GND", "LOGIC", "PERMIT")
add("U55", "74LVC1G11", "74xGxx:74LVC1G11", "Package_TO_SOT_SMD:SOT-23-6",
    {"1": "P1_OK", "2": "GND", "3": "P2_OK", "4": "PERMITS_OK", "5": "+3V3", "6": "NFAULT"}, "LOGIC", "PERMIT",
    note="PERMITS_OK = P1 AND P2 AND no dwell fault; low clears the latch", pos=(70.0, 38.5, 0))
C("C70", "100nF", "+3V3", "GND", "LOGIC", "PERMIT")
add("U56", "74LVC1G175", "74xGxx:74LVC1G175", "Package_TO_SOT_SMD:SOT-23-6",
    {"1": "BTN", "2": "GND", "3": "PERMITS_OK", "4": "PERMIT", "5": "+3V3", "6": "PERMITS_OK"}, "LOGIC", "PERMIT",
    note="the latch: set only by RESET with every permit true, cleared at once when one drops", pos=(78.0, 38.5, 0))
C("C71", "100nF", "+3V3", "GND", "LOGIC", "PERMIT")
add("U57", "74LVC1G11", "74xGxx:74LVC1G11", "Package_TO_SOT_SMD:SOT-23-6",
    {"1": "GATE_DRV", "2": "GND", "3": "DWELL_WIN", "4": "GATE_FINAL", "5": "+3V3", "6": "PERMIT"}, "LOGIC",
    "PERMIT", note="GATE_FINAL = GATE_DRV AND DWELL_WIN AND PERMIT: the last decision before the gate opto",
    pos=(96.0, 38.5, 0))
C("C72", "100nF", "+3V3", "GND", "LOGIC", "PERMIT")
R("R63", "10k", "+3V3", "BTN_RC", "LOGIC", "PERMIT")
C("C64", "100nF", "BTN_RC", "GND", "LOGIC", "PERMIT", note="debounce")
add("SW2", "RESET", "Switch:SW_Push", "Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A", {"1": "BTN_RC", "2": "GND"},
    "LOGIC", "PERMIT", lcsc="C318884", mpn="TS-1187A-B-A-B", note="permit reset (on the board)", pos=(60.0, 35.0, 0))
if not RESET_INPUT:      # round 4, item 6 removes J9: the station's button comes in on J4 pin 6 instead
    add("J9", "RESET (panel)", "Connector_Generic:Conn_01x02",
        "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", {"1": "BTN_RC", "2": "GND"}, "LOGIC", "PERMIT",
        note="to a panel push button on the box, in parallel with SW2")
R("R64", "1k", "PERMIT", "PERMIT_RB", "LOGIC", "PERMIT", note="read-back only (GP0)")
R("R65", "1k", "P2_OK", "HOST_RB", "LOGIC", "PERMIT", note="read-back only (GP20)")
R("R66", "10k", "+3V3", "SERVICE", "LOGIC", "PERMIT")
add("JP1", "SERVICE", "Connector_Generic:Conn_01x02", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
    {"1": "SERVICE", "2": "GND"}, "LOGIC", "PERMIT",
    note="shunt = service mode (FW-8: the firmware's limits block can be rewritten only with it fitted)")
R("R67", "1k", "P1_OK", "LED_P1", "LOGIC", "PERMIT")
LED("D60", "green", "LED_P1", "GND", "LOGIC", "PERMIT", note="O2 + VALVE OK")
R("R68", "1k", "P2_OK", "LED_P2", "LOGIC", "PERMIT")
LED("D61", "green", "LED_P2", "GND", "LOGIC", "PERMIT", note="HOST OK")
R("R69", "1k", "PERMIT", "LED_PERMIT", "LOGIC", "PERMIT")
LED("D62", "green", "LED_PERMIT", "GND", "LOGIC", "PERMIT", note="PERMIT")
for i, (n, lab) in enumerate([("GATE_FINAL", "GOUT"), ("PERMIT", "PRMT"), ("DWELL_WIN", "DWL"), ("P2_OK", "HOST")]):
    TP(f"TP{19 + i}", n, "LOGIC", "PERMIT", lab)

# mounting holes: all four touch the box through metal standoffs. Two carry a chassis tie: MH2 by the DB-25 (CHASSIS,
# with the DB-25 shell and GND_H's 1M || 4.7nF) and MH3 by the 24 V entry (CHASSIS_E, with GND's 0R). The box joins
# them, so the board never runs a chassis track across an isolation barrier. MH1 and MH4 carry no net.
HOLE_NETS = {1: "", 2: "CHASSIS", 3: "CHASSIS_E", 4: ""}
for i, (x, y) in enumerate(HOLES, start=1):
    add(f"MH{i}", "M3", "Mechanical:MountingHole_Pad", "MountingHole:MountingHole_3.2mm_M3_Pad_Via",
        {"1": HOLE_NETS[i]}, "CHASSIS", "MECH", note="M3, to the box through a metal standoff", pos=(x, y, 0))

# ------------------------------------------------------------------------------------------------
# LCSC numbers for the lines above that carry none: (value, footprint name) -> LCSC. These are rev A's picks
# (kicad/jlc_parts.py PICKS, as ordered on 2026-12-18), written here so the BOM needs no other file.
# ------------------------------------------------------------------------------------------------
PICKS = {
    ("10k", "R_0603_1608Metric"): "C25804", ("10k 1%", "R_0603_1608Metric"): "C25804",
    ("100k", "R_0603_1608Metric"): "C25803", ("100k 1%", "R_0603_1608Metric"): "C25803",
    ("1k", "R_0603_1608Metric"): "C21190", ("2.2k", "R_0603_1608Metric"): "C4190",
    ("4.7k", "R_0603_1608Metric"): "C23162", ("680R", "R_0603_1608Metric"): "C23228",
    ("49.9k 1%", "R_0603_1608Metric"): "C23184", ("150R", "R_0603_1608Metric"): "C22808",
    ("120R", "R_0603_1608Metric"): "C22787", ("100R", "R_0603_1608Metric"): "C22775",
    ("47R", "R_0603_1608Metric"): "C23182", ("49.9R", "R_0603_1608Metric"): "C23185",
    ("31.6k 1%", "R_0603_1608Metric"): "C25967", ("13.7k 1%", "R_0603_1608Metric"): "C2930064",
    ("30.1k 1%", "R_0603_1608Metric"): "C137745", ("249k 1%", "R_0603_1608Metric"): "C2933177",
    ("1.00k 0.1%", "R_0603_1608Metric"): "C110776", ("30.1k 0.1%", "R_0603_1608Metric"): "C705764",
    ("10.0k 0.1%", "R_0603_1608Metric"): "C95204",
    ("0R", "R_0805_2012Metric"): "C17477", ("1M", "R_0805_2012Metric"): "C17514",
    ("4.7k", "R_1206_3216Metric"): "C17936", ("470R", "R_1206_3216Metric"): "C114945",
    ("100nF", "C_0603_1608Metric"): "C14663", ("100nF X7R", "C_0603_1608Metric"): "C14663",
    ("2.2nF", "C_0603_1608Metric"): "C1604", ("3.3nF", "C_0603_1608Metric"): "C1613",
    ("22pF C0G", "C_0603_1608Metric"): "C1653", ("1nF C0G", "C_0603_1608Metric"): "C106246",
    ("10uF", "C_0805_2012Metric"): "C15850", ("10uF 25V", "C_0805_2012Metric"): "C15850",
    ("1uF", "C_0805_2012Metric"): "C28323", ("1uF 25V", "C_0805_2012Metric"): "C28323",
    ("22uF", "C_1206_3216Metric"): "C12891", ("1uF 50V X7R", "C_1206_3216Metric"): "C1848",
    ("3.3uF 50V X7R", "C_1206_3216Metric"): "C342695",
    ("74LVC3G14", "VSSOP-8_2.3x2mm_P0.5mm"): "C98856", ("74LVC1G11", "SOT-23-6"): "C22046",
    ("74LVC1G175", "SOT-23-6"): "C128412",
}
PICKS_BY_FOOTPRINT = {"PinHeader_1x02_P2.54mm_Vertical": "C492401"}
NO_LCSC = []
for _p in PARTS:
    if _p.lcsc or _p.dnp or _p.ref.startswith(("TP", "MH")):
        continue
    _fp = _p.footprint.split(":", 1)[1]
    _p.lcsc = PICKS.get((_p.value, _fp)) or PICKS_BY_FOOTPRINT.get(_fp, "")
    if not _p.lcsc:
        NO_LCSC.append(_p.ref)

# what round 4 changes in the circuit against rev A (kicad/design.py); README.md has the reasons and the checks
ROUND4_CHANGES = {
    "U50": "LCSC number C16360 -> C2859595 (same TI chip, SN74LVC1G02DBVT reel)",
    "U20": "Everlight 6N137S(TA) C16496 -> Lite-On 6N137S-TA1-L C92651",
    "U21": "Everlight 6N137S(TA) C16496 -> Lite-On 6N137S-TA1-L C92651",
    "Q2": "2N7002 C8545 -> Nexperia BSS138P C75547 (threshold 0.9 to 1.5 V; the 2N7002 is 1.0 to 2.5 V)",
    "R8": "100k -> 4.7k",
    "R9": "100k -> 4.7k",
    "C79": "new, not fitted: 10 nF footprint across GATE_OUT at J3",
}
if RESET_INPUT:
    ROUND4_CHANGES.update({
        "J4": "5-pin header C441185 -> 6-pin C441186; pin 6 is the new PERMIT RESET input (FIN5)",
        "R45": "new: 4.7k 1206, PERMIT RESET input", "D45": "new: green LED, PERMIT RESET input",
        "D55": "new: 1N4148W, PERMIT RESET input", "C80": "new: 1 uF 50 V 1206 across the PERMIT RESET input's LEDs",
        "U45": "new: EL357N across barrier B3, collector on BTN_RC in parallel with SW2",
        "J9": "removed (the header for a panel button in parallel with SW2)",
    })

# what round 6 changes in the circuit against round 4 (../round4/design.py): ref -> what changed. Empty until the
# change is made; layout/build_round6.py's edits and gen_sch.py's "Laser gate" group follow the same list.
ROUND6_CHANGES = {
    "U20": "Lite-On 6N137S-TA1-L C92651 (SMDIP-8) -> TI UCC5304DWVR C2878299 (wide SOIC-8): isolated gate driver on "
           "+3V3 and +12V_L, output high = gate on",
    "R12": "150R -> 2.2k, same place; was U20's LED resistor, now the upper half of the divider at U20's input (net "
           "OPTO_G_A renamed GATE_IN)",
    "R39": "new: 10k from GATE_IN to GND, the lower half of that divider",
    "R31": "1k -> 10k, same place; was U20's pull-up to +5V_L, now from U20's output (GATE_ISO_OUT) to GATE_L",
    "R33": "10k -> 4.7k, same place; was Q2's pull-up to +5V_L, now from GATE_L to GND_L",
    "C81": "new: 100 nF on +3V3 at U20's pins 2 and 3",
    "C82": "new: 100 nF on +12V_L at U20's pin 8",
    "Q2": "removed (BSS138P)",
    "U27": "same part and place; pin 3 (IN+) from ARM_L to GATE_L, pin 4 (IN-) from NGATE to NARM",
}

# net classes
POWER_NETS = {"+24V_IN", "+24V_F", "+24V", "+5V", "VSYS", "+3V3", "+3V3_AUX", "+5V_H", "+3V3_H", "+12V_L", "+5V_L",
              "BUCK_SW", "GND", "GND_H", "GND_L", "0V_F", "CHASSIS", "CHASSIS_E"}
PAIRS = [("CLK_P", "CLK_N"), ("SYNC_P", "SYNC_N"), ("X_P", "X_N"), ("Y_P", "Y_N"), ("Z_P", "Z_N"), ("ST_P", "ST_N")]


def nets():
    out = {}
    for p in PARTS:
        for pin, n in p.pins.items():
            if n:
                out.setdefault(n, []).append((p.ref, pin))
    return out


def domain_of_net():
    dom = {}
    for p in PARTS:
        for pin, n in p.pins.items():
            if n:
                dom.setdefault(n, set()).add(p.domain)
    return dom


if __name__ == "__main__":
    N = nets()
    print(len(PARTS), "parts,", len(N), "nets")
    single = [n for n, v in N.items() if len(v) < 2]
    print("single-pin nets:", single)
