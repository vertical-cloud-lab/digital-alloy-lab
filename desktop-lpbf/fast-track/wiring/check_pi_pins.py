#!/usr/bin/env python3
"""The Pi's pins, read three ways and compared: the wire list (out/wire-list.csv), the io-list
(../control/io-list.csv) and the program's own map (../control/ftctl/hw/pinode.py).

    python wiring/check_pi_pins.py        # writes out/pi-pins-check.md; exit 1 if anything disagrees

What it checks:
- each wire on the Pi's header (X5:n) lands on the header pin whose GPIO its row names (the 40-pin header's map);
- each output and input in pinode.py has one wire, on the GPIO pinode.py reads or drives;
- each input has a pull-up: a 10 kOhm on X5, or the Pi's own 1.8 kOhm on GPIO 2 and 3;
- no wire is on a pin the HATs own (pinode.HAT_PINS), and X5:36 and X5:38 (GPIO 16, 20) are empty;
- io-list rows P-03 and P-04 list the same names on the same GPIOs, in the same order;
- the MCC 128's and MCC 134's channels agree (wire list, io-list, pinode.py).

pinode.py is read as text (ast), so this runs without gpiozero or the HATs' library.
"""
import ast
import csv
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parent
PINODE = FT / "control" / "ftctl" / "hw" / "pinode.py"
IOLIST = FT / "control" / "io-list.csv"
WIRES = HERE / "out" / "wire-list.csv"

# The 40-pin header: physical pin -> BCM GPIO (Raspberry Pi's pinout; power and ground pins left out)
HEADER = {3: 2, 5: 3, 7: 4, 8: 14, 10: 15, 11: 17, 12: 18, 13: 27, 15: 22, 16: 23, 18: 24, 19: 10, 21: 9, 22: 25,
          23: 11, 24: 8, 26: 7, 27: 0, 28: 1, 29: 5, 31: 6, 32: 12, 33: 13, 35: 19, 36: 16, 37: 26, 38: 20, 40: 21}
PI_PULLUPS = {2, 3}                                         # the Pi's fixed 1.8 kOhm pull-ups (I2C pins)


def pinode_maps():
    want = {"OUT_PINS", "IN_PINS", "HAT_PINS", "TC_CHANNELS", "MA_CHANNELS", "DI_CHANNELS"}
    got = {}
    for node in ast.parse(PINODE.read_text()).body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id in want:
            v = node.value
            if isinstance(v, ast.Call):                     # frozenset({...})
                v = v.args[0]
            got[node.targets[0].id] = ast.literal_eval(v)
    missing = want - set(got)
    if missing:
        raise SystemExit(f"pinode.py: no {sorted(missing)}")
    return got


def main():
    P = pinode_maps()
    wires = list(csv.DictReader(open(WIRES, newline="")))
    io = {r["id"]: r for r in csv.DictReader(open(IOLIST, newline=""))}
    bad, rows = [], []

    # ---- the wire list's header pins
    on_pin, pullups = {}, set()
    for w in wires:
        ends = [e for e in (w["from"], w["to"]) if re.fullmatch(r"X5:\d+", e)]
        if not ends:
            continue
        m = re.search(r"GPIO (\d+)[ (]+([A-Z0-9_]+)", w["function"])
        if w["wire"].startswith("PU-"):
            pin = int(w["from"].split(":")[1])
            if not m or HEADER.get(pin) != int(m.group(1)):
                bad.append(f"{w['wire']}: pull-up on X5:{pin}, which is GPIO {HEADER.get(pin)}, but its row says "
                           f"{m.group(0) if m else w['function']}")
            if w["to"] != "X5:1":
                bad.append(f"{w['wire']}: the pull-up's far end is {w['to']}, not X5:1 (3.3 V)")
            pullups.add(HEADER.get(pin))
            continue
        if not m:
            continue                                        # ground and supply pins
        pin = int(ends[0].split(":")[1])
        gpio, name = int(m.group(1)), m.group(2)
        if HEADER.get(pin) != gpio:
            bad.append(f"{w['wire']}: on X5:{pin}, which is GPIO {HEADER.get(pin)}, but its row says GPIO {gpio}")
        if name in on_pin:
            bad.append(f"{name}: two wires ({on_pin[name][2]} and {w['wire']})")
        on_pin[name] = (pin, gpio, w["wire"])

    # ---- against pinode.py
    for kind, pins in (("out", P["OUT_PINS"]), ("in", P["IN_PINS"])):
        for name, gpio in pins.items():
            w = on_pin.get(name)
            if w is None:
                bad.append(f"{name}: pinode.py has it on GPIO {gpio}; the wire list has no wire for it")
                rows.append((name, kind, gpio, "-", "-", "-", "no wire"))
                continue
            ok = w[1] == gpio
            if not ok:
                bad.append(f"{name}: pinode.py GPIO {gpio}, the wire list GPIO {w[1]} ({w[2]}, X5:{w[0]})")
            pu = ""
            if kind == "in":
                pu = "10 kOhm on X5" if gpio in pullups else ("the Pi's 1.8 kOhm" if gpio in PI_PULLUPS else "NONE")
                if pu == "NONE":
                    bad.append(f"{name}: an input on GPIO {gpio} with no pull-up")
            if gpio in P["HAT_PINS"]:
                bad.append(f"{name}: GPIO {gpio} belongs to a HAT")
            rows.append((name, kind, gpio, f"X5:{w[0]}", w[2], pu, "same" if ok else "DIFFERS"))
    for name, (pin, gpio, wire) in on_pin.items():
        if name not in P["OUT_PINS"] and name not in P["IN_PINS"]:
            bad.append(f"{wire}: {name} on X5:{pin} (GPIO {gpio}) is not in pinode.py")
    used = {int(e.split(":")[1]) for w in wires for e in (w["from"], w["to"]) if re.fullmatch(r"X5:\d+", e)}
    for pin in sorted(used):
        if HEADER.get(pin) in P["HAT_PINS"]:
            bad.append(f"X5:{pin} (GPIO {HEADER[pin]}) carries a wire, and a HAT owns it")
    for pin in (36, 38):
        if pin in used:
            bad.append(f"X5:{pin} (GPIO {HEADER[pin]}, the MCC 128's reset or interrupt) is not empty")

    # ---- the io-list's two rows
    for rid, pins in (("P-03", P["OUT_PINS"]), ("P-04", P["IN_PINS"])):
        r = io[rid]
        gp = [int(x) for x in re.findall(r"\d+", r["connector / pin"].split("(")[0])]
        col = r["to"] if rid == "P-03" else r["from"]
        names = [x.strip() for x in col.split(",")]
        if list(zip(names, gp)) != list(pins.items()):
            bad.append(f"io-list {rid}: {list(zip(names, gp))} against pinode.py {list(pins.items())}")
    m = re.search(r"GPIO (\d+)", io["P-06"]["from"])
    if not m or int(m.group(1)) != P["OUT_PINS"]["LEDS"]:
        bad.append(f"io-list P-06: {io['P-06']['from']} against pinode.py LEDS {P['OUT_PINS']['LEDS']}")

    # ---- the HATs' channels
    ch_rows = []
    wl128 = {int(re.search(r"CH(\d)", w["to"]).group(1)): w for w in wires
             if re.fullmatch(r"A2:MCC128 CH\d", w["to"]) and not w["wire"].startswith("R-")}
    io128 = {}
    for r in io.values():
        m = re.search(r"MCC 128 ch (\d)", r["connector / pin"])
        if m:
            io128[int(m.group(1))] = r["id"]
    names128 = {v[0]: k for k, v in P["MA_CHANNELS"].items()}
    names128.update({v: k for k, v in P["DI_CHANNELS"].items()})
    expect_io = {0: "G-05", 1: "G-06", 2: "G-07", 3: "G-11", 4: "G-12", 5: "G-13"}
    for ch in range(8):
        pn, il, wl = names128.get(ch, "spare"), io128.get(ch, "-"), wl128.get(ch)
        note = ""
        if ch in expect_io and il != expect_io[ch]:
            bad.append(f"MCC 128 ch {ch}: the io-list has {il}, expected {expect_io[ch]}")
        if pn in ("o2_ppm", "o2_pct", "room_o2_pct") and wl is None:
            bad.append(f"MCC 128 ch {ch} ({pn}): no wire in the wire list")
        if wl is not None and "SIGN_LIT" in wl["function"]:
            note = "the optional lit sign: pinode.py reads it only once \"SIGN_LIT\": 6 is added to DI_CHANNELS"
            if pn != "spare":
                bad.append(f"MCC 128 ch {ch}: the wire list puts SIGN_LIT on it, and pinode.py reads {pn} there")
        elif wl is None and pn != "spare":
            note = "an option (issue 426): not wired in this list"
        ch_rows.append(("MCC 128", ch, pn, il, wl["wire"] if wl else "-", note))
    tc = {v: k for k, v in P["TC_CHANNELS"].items()}
    words = {"window": "window", "beam_tube": "beam tube", "box_air": "box air", "stage": "stage"}
    for ch in range(4):
        ws = [w for w in wires if w["to"] in (f"A2:MCC134 CH{ch}H", f"A2:MCC134 CH{ch}L")]
        if len(ws) != 2:
            bad.append(f"MCC 134 ch {ch}: {len(ws)} legs in the wire list, not 2")
        if ws and words[tc[ch]] not in ws[0]["function"]:
            bad.append(f"MCC 134 ch {ch}: pinode.py reads {tc[ch]}; the wire list says {ws[0]['function']}")
        if not re.search(rf"{words[tc[ch]]}[a-z ]*\((?:ch )?{ch}\)", io["P-02"]["signal"]):
            bad.append(f"MCC 134 ch {ch}: pinode.py reads {tc[ch]}; io-list P-02 says {io['P-02']['signal']}")
        ch_rows.append(("MCC 134", ch, tc[ch], "P-02", ", ".join(w["wire"] for w in ws), ""))

    out = ["# The Pi's pins: wire list, io-list and `pinode.py` compared", "",
           "Written by [`../check_pi_pins.py`](../check_pi_pins.py) from [`wire-list.csv`](wire-list.csv), "
           "[`../../control/io-list.csv`](../../control/io-list.csv) and "
           "[`../../control/ftctl/hw/pinode.py`](../../control/ftctl/hw/pinode.py).", "",
           f"**Result: {'all three agree' if not bad else str(len(bad)) + ' difference(s)'}.**", "",
           "| Signal | Kind | GPIO in `pinode.py` | Header pin in the wire list | Wire | Pull-up | Wire list against "
           "`pinode.py` |", "|---|---|---:|---|---|---|---|"]
    out += [f"| {n} | {k} | {g} | {p} | {w} | {pu} | {s} |" for n, k, g, p, w, pu, s in rows]
    out += ["", "io-list rows P-03 (outputs) and P-04 (inputs) list the same names on the same GPIOs in the same "
            "order, and P-06 names the LEDs' GPIO." if not any(b.startswith("io-list") for b in bad) else
            "io-list rows P-03, P-04 or P-06 differ (below).", "",
            f"Pins the HATs own (no wire on any): GPIO {', '.join(str(p) for p in sorted(P['HAT_PINS']))}. "
            "X5:36 and X5:38 (GPIO 16 and 20, the MCC 128's reset and interrupt) are empty.", "",
            "| HAT | Channel | `pinode.py` | io-list row | Wire | Note |", "|---|---:|---|---|---|---|"]
    out += [f"| {h} | {c} | {pn} | {il} | {w} | {note} |" for h, c, pn, il, w, note in ch_rows]
    if bad:
        out += ["", "## Differences", ""] + [f"- {b}" for b in bad]
    (HERE / "out" / "pi-pins-check.md").write_text("\n".join(out) + "\n")
    print(f"{len(rows)} signals, {len(ch_rows)} HAT channels, {len(bad)} difference(s)")
    for b in bad:
        print("  -", b)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
