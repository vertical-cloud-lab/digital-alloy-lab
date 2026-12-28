#!/usr/bin/env python3
"""Rebuild signals.csv: every name the supervisor (ftctl) reads or drives, the part behind it, and whether that part
is on a parts list. Run from anywhere:  python3 build_signals.py

What comes from the files, and is checked on every run:
  - the names: OUT_PINS, IN_PINS, LEGACY_IN_PINS, MODBUS_DI, TC_CHANNELS, MA_CHANNELS, DI_CHANNELS in
    control/ftctl/hw/pinode.py and OUTPUTS, INPUTS, TEMPS, ANALOG in control/ftctl/hw/interfaces.py, on the base
    checkout, pr510 and pr556; the fault codes in control/ftctl/faults.py. A name in the code that the table below
    does not cover, or a table row whose name is in no branch's code, stops the script.
  - the status of every row id: bom-full/bom-full.csv (phase), budget-35k/bought.csv, budget-35k/adds.csv,
    shop/out/jan4.csv (the Jan 4 order list) on the base checkout; control/bom-rows-490.csv on pr510;
    wiring/out/bom-rows.csv on pr506; control/xy2-100/bom.csv on pr556.
What is written by hand (the TABLE below): what each name is physically, how it reaches the Pi or the Pico, which
row ids buy it, and which fault codes need it. Each was read from the file named in its `where` field.
"""
import ast
import csv
import pathlib
import re
import sys

BASE = pathlib.Path("/home/runner/work/digital-alloy-lab/digital-alloy-lab/desktop-lpbf/fast-track")
WT = {"base": BASE, "pr510": pathlib.Path("/tmp/wt/pr510/desktop-lpbf/fast-track"),
      "pr556": pathlib.Path("/tmp/wt/pr556/desktop-lpbf/fast-track"),
      "pr506": pathlib.Path("/tmp/wt/pr506/desktop-lpbf/fast-track")}
OUT = pathlib.Path(__file__).resolve().parent / "signals.csv"


def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def literal(path, name):
    """The value of a module-level NAME = <literal> in a Python file (None if absent)."""
    tree = ast.parse(pathlib.Path(path).read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
            try:
                return ast.literal_eval(node.value)
            except ValueError:
                return None
    return None


def lineno(path, pattern):
    for i, line in enumerate(pathlib.Path(path).read_text().splitlines(), start=1):
        if re.search(pattern, line):
            return i
    return None


# ---------------------------------------------------------------- names in the code, per branch
CODE = {}
for br in ("base", "pr510", "pr556"):
    pin = WT[br] / "control/ftctl/hw/pinode.py"
    itf = WT[br] / "control/ftctl/hw/interfaces.py"
    d = {k: literal(pin, k) for k in ("OUT_PINS", "IN_PINS", "LEGACY_IN_PINS", "MODBUS_DI", "TC_CHANNELS",
                                      "MA_CHANNELS", "DI_CHANNELS")}
    d.update({k: literal(itf, k) for k in ("OUTPUTS", "INPUTS", "TEMPS", "ANALOG")})
    d["FAULTS"] = re.findall(r"^    ([A-Z][A-Z0-9_]+) = \"", (WT[br] / "control/ftctl/faults.py").read_text(), re.M)
    CODE[br] = d


def branches(name, kind):
    out = []
    for br, d in CODE.items():
        pools = {"output": [d["OUTPUTS"], d["OUT_PINS"]],
                 "input": [d["INPUTS"], d["IN_PINS"], d["LEGACY_IN_PINS"], d["MODBUS_DI"], d["DI_CHANNELS"]],
                 "thermocouple": [d["TEMPS"], d["TC_CHANNELS"]], "analog": [d["ANALOG"], d["MA_CHANNELS"]],
                 "fault": [d["FAULTS"]]}.get(kind, [])
        if any(p and name in p for p in pools):
            out.append(br)
    return out


def route(name):
    """Pin or channel per branch, read from pinode.py."""
    parts = []
    for br, d in CODE.items():
        bits = []
        for key, label in (("OUT_PINS", "GPIO"), ("IN_PINS", "GPIO"), ("LEGACY_IN_PINS", "GPIO (pinode --no-di)"),
                           ("MODBUS_DI", "RS-485 input module addr 3, discrete input"), ("TC_CHANNELS", "MCC 134 ch"),
                           ("DI_CHANNELS", "MCC 128 ch (24 V through a 33k/10k divider)")):
            if d[key] and name in d[key]:
                bits.append(f"{label} {d[key][name]}")
        if d["MA_CHANNELS"] and name in d["MA_CHANNELS"]:
            bits.append(f"MCC 128 ch {d['MA_CHANNELS'][name][0]} (4-20 mA on a 250 ohm shunt)")
        if bits:
            parts.append(f"{br}: " + ", ".join(bits))
    # the same on every branch: say it once
    uniq = {p.split(": ", 1)[1] for p in parts}
    if len(uniq) == 1 and len(parts) == len(CODE):
        return "all three: " + uniq.pop()
    return "; ".join(parts)


# ---------------------------------------------------------------- the parts lists
BOM = {r["bom_id"]: r for r in rows(BASE / "bom-full/bom-full.csv")}
BOUGHT = rows(BASE / "budget-35k/bought.csv")
ADDS = {r["add_id"]: r for r in rows(BASE / "budget-35k/adds.csv")}
JAN4 = rows(BASE / "shop/out/jan4.csv")                       # file line = index + 2
R490 = {r["id"]: r for r in rows(WT["pr510"] / "control/bom-rows-490.csv")}
W506 = {r["w_id"]: r for r in rows(WT["pr506"] / "wiring/out/bom-rows.csv")}
X556 = {r["id"]: r for r in rows(WT["pr556"] / "control/xy2-100/bom.csv")}
PRIO = {"D": "DROP", "C1": "conditional (only if the Dec 18 order failed, or optional)", "C3": "conditional/alternative",
        "C4": "alternative", "S": "service"}


def jan4_lines(token):
    hits = []
    for i, r in enumerate(JAN4, start=2):
        if re.search(r"(^|[ (])" + re.escape(token) + r"([ )]|$)", r["row"]):
            hits.append((i, r["priority"]))
    return hits


def bought(token):
    for r in BOUGHT:
        if token in r["covers"].split() or token == r["row"]:
            return r["status"]
    return None


def status(ids):
    """One status per row id, in the brief's words: bought / on the Jan 4 list / later / qty 0 / on no list."""
    out, worst = [], []
    for tok in ids:
        if tok == "NONE":
            out.append("on no list")
            worst.append("none")
        elif tok.startswith("J4:"):
            n = int(tok[3:])
            r = JAN4[n - 2]
            lab = PRIO.get(r["priority"], "to buy")
            out.append(f"Jan 4 list line {n} ({r['row']}; {lab})")
            worst.append("now" if lab == "to buy" else "conditional")
        elif tok in BOM:
            r = BOM[tok]
            b = bought(tok)
            j = jan4_lines(tok)
            s = f"{tok}: bom-full phase '{r['phase']}', qty {r['qty_FT-1']}"
            if b:
                s += f"; bought.csv: {b}"
            if j:
                s += "; Jan 4 list line " + ", ".join(f"{n} ({PRIO.get(p, 'to buy')})" for n, p in j)
            elif r["phase"] == "now" and not b:
                s += "; not on the Jan 4 list"
            out.append(s)
            if b == "bought":
                worst.append("bought")
            elif r["qty_FT-1"] in ("0", "0.0", ""):
                worst.append("qty0")
            elif r["phase"] == "later":
                worst.append("later")
            elif j and any(PRIO.get(p, "to buy") == "to buy" for _, p in j):
                worst.append("now")
            elif b:
                worst.append("pending")
            elif j:
                worst.append("conditional")
            else:
                worst.append("now-not-jan4")
        elif tok in ADDS:
            r = ADDS[tok]
            b = bought(tok)
            j = jan4_lines(tok)
            s = f"{tok}: adds.csv group '{r['group']}'"
            if b:
                s += f"; bought.csv: {b}"
            if j:
                s += "; Jan 4 list line " + ", ".join(f"{n} ({PRIO.get(p, 'to buy')})" for n, p in j)
            out.append(s)
            worst.append("bought" if b == "bought" else ("pending" if b else ("now" if j else "now-not-jan4")))
        elif tok in R490:
            r = R490[tok]
            s = f"{tok}: pr510 bom-rows-490.csv phase '{r['phase']}', qty {r['qty']}; already in: {r['already_in']}"
            out.append(s)
            if r["qty"] == "0":
                worst.append("qty0")
            elif r["phase"] == "later":
                worst.append("later")
            else:
                worst.append("branch-only")           # 'now' on pr510, but not on the base branch's Jan 4 list
        elif tok in W506:
            r = W506[tok]
            # A pr506 row counts as "on a PR branch's list only" even when the same part number is on the Jan 4 list,
            # because every such match found (Dec 28) buys the part for another use: line 25 buys 20 ft of W02's
            # 12-core cable for the scan head's +-15 V, not the 30 ft of status cable. The match is printed.
            pn = r["part_number"].split(" ")[0]
            same = [(i, j["row"]) for i, j in enumerate(JAN4, start=2) if pn and pn in j["part_number"]]
            out.append(f"{tok}: pr506 wiring bom-rows phase '{r['phase']}'; not on the base Jan 4 list" +
                       ("".join(f" (the same part number is on line {i} for {row})" for i, row in same)))
            worst.append("later" if r["phase"] == "later" else "branch-only")
        elif tok in X556:
            r = X556[tok]
            out.append(f"{tok}: pr556 xy2-100/bom.csv route '{r['route']}'; not in budget-35k or on the Jan 4 list")
            worst.append("branch-only")
        else:
            raise SystemExit(f"unknown row id {tok!r}")
    order = ["none", "branch-only", "now-not-jan4", "qty0", "later", "conditional", "pending", "now", "bought"]
    w = min(worst, key=order.index) if worst else ""
    words = {"none": "NOT ON ANY LIST", "branch-only": "ON A PR BRANCH'S LIST ONLY (not on the Jan 4 list)",
             "now-not-jan4": "phase 'now' but no line on the Jan 4 list", "qty0": "listed at quantity 0",
             "later": "LATER list", "conditional": "Jan 4 list, conditional line only",
             "pending": "ordered Dec 18, not yet confirmed or re-order pending", "now": "on the Jan 4 list",
             "bought": "bought"}
    return words.get(w, ""), " | ".join(out)


# ---------------------------------------------------------------- the table (by hand, from the files named)
# (name, kind, what it is physically, extra route text, [row ids of the device], [row ids of its cable or interface],
#  fault codes that need it, where it was read, note)
OPTO = "24 V -> Pi pin through an opto input board (active low, gpiozero pull_up=True)"
MOS = "Pi pin -> Weidmuller MOS module -> PLC-RSC relay"
T = [
 # ---- outputs
 ("ARGON", "output", "argon main valve G-01 (NC, 24 VDC), fed through K4's contact", MOS, ["B0264"], ["B0398", "B0397", "W03"], "", "io-list G-01; pinode OUT_PINS", ""),
 ("ARGON_LOW", "output", "argon low-flow valve G-02 and its needle valve", MOS, ["B0261", "B0263"], ["B0398", "B0397", "W03"], "", "io-list G-02", ""),
 ("VENT", "output", "vent valve G-03", MOS, ["B0261"], ["B0398", "B0397", "W03"], "", "io-list G-03", ""),
 ("TRACE_SAMPLE", "output", "trace-cell isolation valve G-04; its coil voltage is also the scan board's IN2", MOS, ["B0261"], ["B0398", "B0397", "W03"], "O2_HIGH (cell never rose)", "io-list G-04; pr506 wiring README 3.8", ""),
 ("VIBRATOR", "output", "hopper vibration motor, 12 V through a 24-12 V converter; changeover relay brakes it", MOS, ["B0228", "B0391"], ["B0398", "B0397", "B0210"], "", "io-list G-09", ""),
 ("HEAT_EN", "output", "K1 heater contactor coil (through the E-stop's NC3)", MOS, ["B0396"], ["B0398", "B0397"], "", "io-list T-07", ""),
 ("LEDS", "output", "raking lights' trigger (lights deferred, MON2)", MOS, ["B0398"], ["B0397"], "", "io-list P-06", "GPIO 4 is one of the pins the Pi pulls up at reset: this relay can pull in during boot (pi-ports.md)"),
 ("BEACON", "output", "stack light, green SAFE TO OPEN tier", MOS, ["B0431"], ["B0398", "B0397", "B0424"], "", "io-list S-15", ""),
 ("BLOWER", "output", "loop blower relay (loop option, parts.csv G11: quantity 0); needs a ninth MOS module, eight are listed", MOS, ["NONE"], ["B0398"], "GAS_FLOW_LOST (loop only)", "io-list G-10", "GPIO 6 is pulled up at reset; not fitted, so nothing to do now"),
 # ---- digital inputs on Pi pins
 ("SAFETY_OK", "input", "G9SE-201 status output X1 (PNP, 24 V, 100 mA)", OPTO, ["B0430"], ["W28", "B0369"], "INTERLOCK_OPEN", "io-list S-07", "UART TXD pin: keep the serial port off (pi-ports.md)"),
 ("LASER_PS_ACTIVE", "input", "laser's 'power supply active' 24 V output (pin 23 of the generic 24-pin YLR connector; the EOS unit's connector is unread)", OPTO, ["B0073"], ["W28", "B0369", "W02"], "LASER_FAULT (supply dropped while armed)", "io-list L-11", "UART RXD pin"),
 ("LASER_EMISSION", "input", "laser's 'emission on' 24 V output (pin 24, generic)", OPTO, ["B0073"], ["W28", "B0369", "W02"], "(logged only)", "io-list L-12", "GPIO 16 IS THE MCC 128'S RESET LINE (finding F1; pi-ports.md section 5.1)"),
 ("LASER_READY", "input", "laser's Error/Ready 24 V output (pin 19, generic)", OPTO, ["B0073"], ["W28", "B0369", "W02"], "LASER_FAULT, BACK_REFLECTION", "io-list L-10", ""),
 ("LIMIT_OK", "input", "K2 contactor's auxiliary NO (the CN708 limit controller holds K2 in)", OPTO, ["B0396", "B0366"], ["W28", "B0369"], "LIMIT_TRIPPED", "io-list T-08", "GPIO 20 IS THE MCC 128'S IRQ LINE (finding F1; pi-ports.md section 5.1)"),
 ("ROOM_O2_OK", "input", "K4 closed = room O2 monitor's alarm relay healthy (pr506 feeds the opto from K4's one contact)", OPTO, ["B0502", "B0397"], ["W28", "B0369", "W02"], "ROOM_O2_LOW", "io-list G-08; pr506 wire 230-3", ""),
 ("WATER_OK", "input", "cooling flow switch (and the chiller's alarm, pr506's string). L11 was moved to the dump's tap line on the Jan 4 list; A40 is the laser loop's switch", OPTO, ["B0332", "A40"], ["W28", "B0369", "B0423"], "COOLING_FAULT", "io-list H-03; shop/out/jan4.csv line 210", "GPIO 2 has a fixed 1.8 kohm pull-up: the opto must sink 1.8 mA"),
 ("LID_CLOSED", "input", "lid switch D4NS-2CF, its NO contact", OPTO, ["B0433"], ["W28", "B0369", "W01"], "(used by the interlock check and the open prompt)", "io-list S-09", "GPIO 3 has a fixed 1.8 kohm pull-up"),
 ("K1_ON", "input", "K1 contactor's auxiliary NO", OPTO, ["B0396"], ["W28", "B0369"], "(logged only)", "io-list T-07", "GPIO 7 is SPI0 CE1: needs dtoverlay=spi0-1cs"),
 ("SIGN_LIT", "input", "lit door sign's interlock jack (option, parts.csv S7 and S8: quantity 0)", OPTO, ["NONE"], ["W28"], "DOOR_SIGN_DARK (only with Config.door_sign)", "io-list S-17", "not fitted: GPIO 5 is free in practice"),
 ("LOOP_FLOW_OK", "input", "loop flow switch (loop option, parts.csv G11h: quantity 0)", "", ["NONE"], ["B0367"], "GAS_FLOW_LOST (loop only)", "io-list G-11", ""),
 ("BOX_P_OK", "input", "box pressure switch (loop option, parts.csv G11h: quantity 0)", "", ["NONE"], ["B0367"], "GAS_FLOW_LOST (loop only)", "io-list G-12", ""),
 # ---- pr510's monitor inputs on the RS-485 input module
 ("ESTOP_OK", "input", "E-stop's fourth contact block", "", ["R490-07"], ["R490-06"], "(names the open contact)", "pr510 io-list S-18", "now_set(): contacts.monitored = False"),
 ("TUBE_CLOSED", "input", "beam-tube switch's NO", "", ["R490-09"], ["R490-06"], "(names the open contact)", "pr510 io-list S-20", ""),
 ("KEY_ON", "input", "key switch's fourth block", "", ["R490-08"], ["R490-06"], "(names the open contact)", "pr510 io-list S-21", ""),
 ("K6_RELEASED", "input", "K6 cooling-string relay's NC (chilled-water loop)", "", ["R490-12"], ["R490-06"], "COOLING_FAULT diagnosis", "pr510 io-list W-01", ""),
 ("PUMP_ON", "input", "loop pump contactor K7's auxiliary", "", ["R490-13"], ["R490-06"], "COOLING_FAULT diagnosis", "pr510 io-list W-02", ""),
 ("ON_BATTERY", "input", "UPS on battery: NUT over USB (pr510 default) or a relay contact on input 8 (pr500 wires the 5PX's built-in relay)", "", ["R490-04"], ["R490-06"], "POWER_LOST", "pr510 io-list U-01; pr500 install/bom-rows.csv row 22", "the two branches disagree on the path (pi-ports.md section 7, row 4)"),
 ("LOW_BATTERY", "input", "UPS low-battery flag (NUT only)", "", ["R490-04"], [], "POWER_LOST", "pr510 hw/nut.py", ""),
 ("UPS_OK", "input", "UPS answering (NUT), else the input module answering", "", ["R490-04"], [], "(warning UPS_LINK)", "pr510 pinode.get", ""),
 ("DI_OK", "input", "the RS-485 input module answers", "", ["R490-06"], [], "(warning DI_LINK)", "pr510 pinode.get", ""),
 # ---- thermocouples on the MCC 134
 ("window", "thermocouple", "window-ring patch thermocouple, type K", "", ["B0492", "B0444"], ["B0368", "B0445", "B0498"], "WINDOW_HOT, TC_OPEN", "io-list P-02; parts.csv MON6, C7", "TC_OPEN is raised for NaN on every branch: no flag turns it off"),
 ("beam_tube", "thermocouple", "beam-tube patch thermocouple, type K", "", ["B0492", "B0444"], ["B0368", "B0445", "B0498"], "STRAY_BEAM, TC_OPEN", "io-list P-02; parts.csv MON6, C7", ""),
 ("box_air", "thermocouple", "box-air probe and its bulkhead union", "", ["B0491", "B0448"], ["B0368", "W37"], "BOX_AIR_HOT, TC_OPEN, purge and dwell holds", "io-list P-02; parts.csv MON6", ""),
 ("stage", "thermocouple", "'stage body' thermocouple: no part is named anywhere", "", ["NONE"], ["B0368", "W37"], "TC_OPEN", "io-list P-02 names the channel only", ""),
 # ---- analog on the MCC 128
 ("o2_ppm", "analog", "Alpha Omega Series 3000 trace O2 analyzer, 4-20 mA = 0-10,000 ppm", "", ["B0452"], ["B0367", "W02", "NONE"], "O2_HIGH, O2_TIMEOUT", "io-list G-05", "the 250 ohm 0.1 % shunt is on no list (the NONE here)"),
 ("o2_pct", "analog", "percent O2 transmitter on the exhaust (second Macurco OX-6), 4-20 mA = 0-25 %", "", ["B0493"], ["B0367", "W35", "NONE"], "O2_HIGH (signal lost), O2_TIMEOUT (vent to 19.5 %), opens the trace valve below 1.5 %", "io-list G-06; budget-35k/decisions.csv G6", "NaN raises O2_HIGH on every branch: no flag turns it off"),
 ("room_o2_pct", "analog", "room O2 monitor Macurco OX-6, 4-20 mA = 0-25 %", "", ["B0502"], ["B0367", "W02", "NONE"], "ROOM_O2_LOW", "io-list G-07", "shunt on no list"),
 ("h2o_fp_C", "analog", "dew-point transmitter (loop option, parts.csv G11l: quantity 0)", "", ["NONE"], ["B0367"], "(warning H2O_HIGH)", "io-list G-13", ""),
 ("room_C", "analog", "SHT45 room temperature, I2C1 on GPIO 2 and 3", "pr510: I2C address 0x44 (hw/sht45.py)", ["R490-10"], ["R490-11"], "DEW_POINT", "pr510 io-list W-03", "now_set(): cooling.room_sensor = False"),
 ("room_rh_pct", "analog", "SHT45 room humidity", "pr510: I2C address 0x44", ["R490-10"], ["R490-11"], "DEW_POINT", "pr510 io-list W-03", ""),
 ("loop_supply_C", "analog", "chilled-water loop SOLO's PV", "pr510: Modbus address 4 on the SOLOs' RS-485 bus", ["B0328"], [], "DEW_POINT margin", "pr510 io-list W-04", "loop is later"),
 # ---- devices on serial or USB (names from config.py, hw/*.py)
 ("plate_C (zone 'plate')", "serial", "SOLO SL4848-VR-D PID, Modbus address 1, on TC-P", "USB-RS485 adapter on a Pi USB port (pinode --rs485 /dev/ttyUSB0)", ["B0365", "B0201"], ["B0361"], "TC_OPEN, PLATE_OVERTEMP, HEAT_TIMEOUT, DWELL_TIMEOUT", "pinode.SoloPid; io-list T-04", "B0201's probe is 'not chosen'"),
 ("block_C (zone 'block')", "serial", "SOLO SL4848-VR-D PID, Modbus address 2, on TC-B", "the same RS-485 bus", ["B0365", "B0202"], ["B0361"], "TC_OPEN, PLATE_OVERTEMP, HEAT_TIMEOUT", "pinode.SoloPid; io-list T-04", ""),
 ("laser (Laser.serial_port)", "serial", "IPG YLR-400-SM-EOS RS-232, 57,600 8N1", "USB-RS232 adapter on a Pi USB port; config.py default 'COM3' is a Windows name", ["B0073"], ["J4:205", "W09"], "LASER_FAULT, BACK_REFLECTION (STA word), EMON/EMOFF", "hw/ipg.py; io-list L-07", ""),
 ("recoater (zaber.open_chain)", "usb", "Zaber X-LSM150A, used, built-in controller, ASCII over RS-232", "Zaber X-USBDC cable on a Pi USB port", ["A17", "B0179"], ["A70", "B0212", "J4:400", "J4:373"], "STAGE_FAULT, STROKE_LOAD (drift on re-home)", "hw/zaber.py; pr510 io-list M-28", "JB1 (line 373) has no part numbers yet"),
 ("piston (stepdir.StepDirAxis)", "usb", "pr510: Teensy 4.1 running firmware/steppiston, step/dir to a CL42T closed-loop driver; base: Zaber X-VSR20A on the same chain", "Teensy micro-USB on a Pi USB port (config.py default /dev/ttyACM0)", ["A11", "A09", "A12", "A16"], ["A13", "A14", "R490-01", "R490-02", "R490-03", "NONE"], "STAGE_FAULT, STROKE_LOAD", "pr510 hw/stepdir.py; io-list M-20 to M-27", "the buffer, dividers and perfboard are on pr510's list only; the Teensy's USB cable is on no list"),
 ("scan (Xy2Scan)", "usb", "pr556: the scan controller board's Pico 2 (budget add A30) driving the hurrySCAN 25 and the laser's gate and 0-10 V; base: RTC4 card in a PC (later)", "USB CDC on a Pi USB port (xy2.py default /dev/ttyACM0, the same default as the piston)", ["A30", "B0072"], ["A31", "J4:23", "J4:26", "J4:27", "J4:261", "J4:262", "J4:263"], "SCANNER_FAULT, RTC_ERROR, INTERLOCK_OPEN (board's own stop)", "pr556 hw/xy2.py:863,933", "the board-to-Pi USB cable is in the enclosure's list, which is row A31 (control/scan-controller/enclosure/out/enclosure_bom.csv line 17); line 263 (the lead to the laser) is held until the laser is unboxed"),
 ("host beat (HostBeat)", "usb", "pr556: a spare Pico making 50 Hz on the scan board's IN4", "USB CDC on a Pi USB port, opened by serial number", ["X01"], ["NONE"], "RTC_ERROR at start; the board cuts a list without it", "pr556 hw/beat.py; xy2-100/host-beat/README.md", "the Pico is on pr556's bench list only; its USB lead and the pair to J4 are on no list"),
 ("IN1 o2_ok (FL_O2_OK)", "input", "scan board IN1: the trace analyzer's alarm relay contact", "24 V contact -> J4 IN1 (pr506 X4:27)", ["B0452"], ["W02", "J4:262"], "board permit (no gate without it)", "pr556 hw/xy2.py:98-99; pr506 README 3.8", "whether the used analyzer has the relay option is unread"),
 ("IN2 valve_open (FL_VALVE_OPEN)", "input", "scan board IN2: G-04's coil voltage", "24 V -> J4 IN2 (pr506 X4:28)", ["B0261"], ["W02", "J4:262"], "board permit", "pr506 README 3.8", ""),
 ("IN3 safety_ok (FL_SAFETY_OK)", "input", "scan board IN3: G9SE-201 X1", "24 V -> J4 IN3 (pr506 X4:29)", ["B0430"], ["W02", "J4:262"], "board interlock stop", "pr506 README 3.8", ""),
 ("IN4 host_ok (FL_HOST_OK)", "input", "scan board IN4: the beat Pico's GP15, 3.3 V", "pr506 wire 851 from '(USB GPIO adapter, issue 549)' to X4:30", ["X01"], ["NONE"], "board permit P2", "pr506 wire-list.csv line 184; pr556 host-beat README", ""),
 ("ups (NutUps)", "usb", "pr510: UPS USB HID read by NUT on the Pi", "USB", ["R490-04"], [], "POWER_LOST", "pr510 hw/nut.py", "later"),
 ("recorder (PicoScope)", "usb", "pr510: PicoScope 4824A, USB 3.0, bus powered", "USB 3 port on the Pi, and a 1 TB USB SSD (R490-17)", ["B0451"], ["B0441", "R490-17"], "(none)", "pr510 hw/picoscope.py", "later"),
 ("camera (PiCamera)", "usb", "pr510: Raspberry Pi HQ camera on the Pi 5's CSI port (not USB)", "CAM0, 22-pin to 15-pin cable", ["B0443", "B0463"], ["B0442"], "SPREAD_CHECK", "pr510 pinode.PiCamera", "later; now_set(): camera = False"),
]

# ---------------------------------------------------------------- faults: what each needs (pr510 supervisor.py line)
SUP = WT["pr510"] / "control/ftctl/supervisor.py"
F = [
 ("INTERLOCK_OPEN", "SAFETY_OK; LASER_PS_ACTIVE", r"if not s\[\"SAFETY_OK\"\]"),
 ("LASER_FAULT", "LASER_READY; LASER_PS_ACTIVE; laser (Laser.serial_port)", r"laser power supply dropped"),
 ("BACK_REFLECTION", "laser (Laser.serial_port); LASER_READY", r"Code\.BACK_REFLECTION, f\"laser STA"),
 ("SCANNER_FAULT", "scan (Xy2Scan)", r"Code\.SCANNER_FAULT, f\"scan head status \{hs\}\", t\)"),
 ("COOLING_FAULT", "WATER_OK", r"if not s\[\"WATER_OK\"\]"),
 ("DOOR_SIGN_DARK", "SIGN_LIT; SAFETY_OK", r"the lit door sign went dark"),
 ("RTC_ERROR", "scan (Xy2Scan); host beat (HostBeat)", r"Code\.RTC_ERROR, f\"RTC5 get_last_error"),
 ("O2_HIGH", "o2_ppm; o2_pct; TRACE_SAMPLE", r"\(\"o2_pct\", Code\.O2_HIGH\)"),
 ("O2_TIMEOUT", "o2_ppm; o2_pct", r"vent did not reach 19\.5 % O2"),
 ("ROOM_O2_LOW", "ROOM_O2_OK; room_o2_pct", r"if not s\[\"ROOM_O2_OK\"\]"),
 ("STAGE_FAULT", "recoater (zaber.open_chain); piston (stepdir.StepDirAxis)", r"Code\.STAGE_FAULT, f\"\{ax\.name\}: \{what\}\""),
 ("TC_OPEN", "plate_C (zone 'plate'); block_C (zone 'block'); window; beam_tube; box_air; stage", r"for k in \(\"plate_C\", \"block_C\", \"window\""),
 ("PLATE_OVERTEMP", "plate_C (zone 'plate'); block_C (zone 'block')", r"if hot > th\.soft_limit_C"),
 ("LIMIT_TRIPPED", "LIMIT_OK", r"not s\[\"LIMIT_OK\"\]"),
 ("HEAT_TIMEOUT", "plate_C (zone 'plate'); block_C (zone 'block')", r"Code\.HEAT_TIMEOUT"),
 ("DWELL_TIMEOUT", "plate_C (zone 'plate')", r"Code\.DWELL_TIMEOUT"),
 ("WINDOW_HOT", "window", r"s\[\"window\"\] > th\.window_fault_C"),
 ("STRAY_BEAM", "beam_tube", r"s\[\"beam_tube\"\] > th\.beam_tube_fault_C"),
 ("BOX_AIR_HOT", "box_air", r"s\[\"box_air\"\] > th\.box_air_fault_C"),
 ("IO_LINK_LOST", "(the Pi node's TCP link: on one Pi, 127.0.0.1)", r"Code\.IO_LINK_LOST, f\"Pi I/O node"),
 ("OPERATOR_STOP", "(keyboard: the operator's console, on no list)", r"abort requested"),
 ("INTERNAL_ERROR", "(none)", r"Code\.INTERNAL_ERROR"),
 ("ENVELOPE", "(none: a check of the recipe)", r"Code\.ENVELOPE"),
 ("FIELD_LIMIT", "(none: a check of the recipe)", r"Code\.FIELD_LIMIT"),
 ("BR_RULE", "(none: a check of the recipe)", r"Code\.BR_RULE"),
 ("GAS_FLOW_LOST", "LOOP_FLOW_OK; BOX_P_OK; BLOWER", r"Code\.GAS_FLOW_LOST"),
 ("DEW_POINT", "room_C; room_rh_pct; loop_supply_C", r"Code\.DEW_POINT"),
 ("STROKE_LOAD", "recoater (zaber.open_chain); piston (stepdir.StepDirAxis)", r"Code\.STROKE_LOAD"),
 ("SPREAD_CHECK", "camera (PiCamera)", r"Code\.SPREAD_CHECK"),
 ("POWER_LOST", "ON_BATTERY; LOW_BATTERY", r"Code\.POWER_LOST"),
 ("HOLD_TIMEOUT", "(none: a timer)", r"Code\.HOLD_TIMEOUT"),
 ("OPERATOR_HOLD", "(keyboard: the operator's console, on no list)", r"Code\.OPERATOR_HOLD"),
]


def main():
    # ---- the cross-check: every name in the code is in the table, and the other way round
    in_table = {t[0] for t in T}
    missing = []
    for br, d in CODE.items():
        for key in ("OUT_PINS", "IN_PINS", "LEGACY_IN_PINS", "MODBUS_DI", "TC_CHANNELS", "MA_CHANNELS", "DI_CHANNELS",
                    "OUTPUTS", "INPUTS", "TEMPS", "ANALOG"):
            for name in (d[key] or ()):
                if name not in in_table:
                    missing.append(f"{br} {key} {name}")
    if missing:
        raise SystemExit("names in the code that the table does not cover: " + ", ".join(sorted(set(missing))))
    fault_codes = {f[0] for f in F}
    for br, d in CODE.items():
        gone = set(d["FAULTS"]) - fault_codes
        if gone:
            raise SystemExit(f"{br}: fault codes not in the table: {sorted(gone)}")
    by_name = {}
    out = []
    for name, kind, what, extra, dev, cab, faults, where, note in T:
        brs = branches(name, kind) if kind in ("output", "input", "thermocouple", "analog") else []
        if kind in ("output", "input", "thermocouple", "analog") and not brs and not name.startswith("IN"):
            raise SystemExit(f"table row {name!r} is in no branch's code")
        r = route(name)
        dev_word, dev_detail = status(dev)
        cab_word, cab_detail = status(cab) if cab else ("", "")
        by_name[name] = (dev_word, cab_word)
        out.append(dict(name_in_code=name, kind=kind, in_code_on=", ".join(brs) if brs else "(see where_read)",
                        what_it_is=what, reaches_pi_or_pico="; ".join(x for x in (r, extra) if x),
                        device_rows=" ".join(dev), device_status=dev_word, device_status_detail=dev_detail,
                        cable_or_interface_rows=" ".join(cab), cable_or_interface_status=cab_word,
                        cable_or_interface_detail=cab_detail, faults_that_need_it=faults, where_read=where, note=note))
    for code, needs, pat in F:
        ln = lineno(SUP, pat)
        words = []
        for n in needs.split("; "):
            if n in by_name:
                d, c = by_name[n]
                words.append(f"{n}: device {d or '-'}; interface {c or '-'}")
        brs = branches(code, "fault")
        out.append(dict(name_in_code=code, kind="fault", in_code_on=", ".join(brs), what_it_is="fault code (faults.py)",
                        reaches_pi_or_pico=needs, device_rows="", device_status="; ".join(sorted({w.split('device ')[1].split(';')[0] for w in words})) if words else "needs no sensor",
                        device_status_detail=" | ".join(words), cable_or_interface_rows="", cable_or_interface_status="",
                        cable_or_interface_detail="", faults_that_need_it="",
                        where_read=f"pr510 control/ftctl/supervisor.py:{ln}" if ln else "pr510 control/ftctl/supervisor.py (pattern not found)",
                        note=""))
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    print(f"wrote {OUT} ({len(out)} rows: {len(T)} signals and devices, {len(F)} fault codes)")
    for r in out:
        if r["kind"] != "fault":
            print(f"{r['name_in_code'][:34]:34s} | {r['device_status'][:52]:52s} | {r['cable_or_interface_status']}")
    print()
    for r in out:
        if r["kind"] == "fault":
            print(f"{r['name_in_code']:16s} {r['where_read'].split(':')[-1]:>5s} | {r['device_status']}")


if __name__ == "__main__":
    sys.exit(main())
