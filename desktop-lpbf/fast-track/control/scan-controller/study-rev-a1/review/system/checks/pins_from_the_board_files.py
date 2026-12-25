"""The two programs' pin numbers and item 1's connector tables, checked against the nets in the board files.

    python pins_from_the_board_files.py <PR 556's .../control> <PR 649's .../bring-up/pico/main.py> [out.json]

Item 5's pin table compares what each program does on a pin with what the board's description says is on it, and
item 1's tables give each connector pin from the same description. This script reads the same things from the
three board files instead (the ordered board's, round 2's and round 4's), which are what gets made:

1. The Pico's footprint: are its pads numbered the way the Pico's pins are (1 to 20 down one side, 21 to 40 back up
   the other, seen from above)? A mirrored footprint would put every signal on the wrong pin.
2. Which net is on each GPIO's pad, on each board.
3. PR 556's firmware: every `PIN_*` in `xy2-100/firmware/pico/main.c`, and the pins its PIO program reaches by
   counting up from SYNC, against the net on that GPIO's pad.
4. PR 649's bring-up program: every pin constant and every entry of `INPUTS` in `bring-up/pico/main.py`, the same way.
5. GPIOs that have a net on the board and that neither program names.
6. J1, J2, J3, J4 and J9: each pad's net against item 1's tables.

It reads files and writes nothing into them. A net's name is the schematic's; this check does not follow a net to the
part at its far end.
"""
import json
import pathlib
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import drop_in_board_files as bf  # noqa: E402

# The Pico's and Pico 2's pin numbers (Raspberry Pi's pinout drawing): pad -> GPIO
PAD_GPIO = {1: 0, 2: 1, 4: 2, 5: 3, 6: 4, 7: 5, 9: 6, 10: 7, 11: 8, 12: 9, 14: 10, 15: 11, 16: 12, 17: 13, 19: 14,
            20: 15, 21: 16, 22: 17, 24: 18, 25: 19, 26: 20, 27: 21, 29: 22, 31: 26, 32: 27, 34: 28}
GROUND_PADS = (3, 8, 13, 18, 23, 28, 33, 38)
# what each program's name should find on its pad
WANT_556 = {"PERMIT": "PERMIT_RB", "SERVICE": "SERVICE", "CLK": "XY_CLK", "SYNC": "XY_SYNC", "STATUS": "XY_STATUS",
            "GATE": "GATE_REQ", "HB": "WD_HB", "DAC_SCK": "DAC_SCLK", "DAC_DIN": "DAC_MOSI", "LASER_PG": "LASER_PG",
            "DAC_SYNC": "DAC_CS", "ARM": "ARM", "AUX1": "AUX1_RAW", "HOST_OK": "HOST_RB",
            "IN1": "IN1", "IN2": "IN2", "IN3": "IN3", "IN4": "IN4"}
# the XY2 state machine's `out pins` start at SYNC: SYNC, X, Y, Z, (STATUS: an input it does not drive), GATE
PIO_556 = {"SYNC + 1 (X)": (1, "XY_X"), "SYNC + 2 (Y)": (2, "XY_Y"), "SYNC + 3 (Z)": (3, "XY_Z"),
           "SYNC + 4 (not driven: STATUS)": (4, "XY_STATUS"), "SYNC + 5 (GATE)": (5, "GATE_REQ")}
WANT_649 = {"CLK": "XY_CLK", "SYNC": "XY_SYNC", "XDAT": "XY_X", "YDAT": "XY_Y", "ZDAT": "XY_Z", "GATE_REQ": "GATE_REQ",
            "WD_HB": "WD_HB", "DAC_SCLK": "DAC_SCLK", "DAC_MOSI": "DAC_MOSI", "DAC_CS": "DAC_CS", "AUX1": "AUX1_RAW",
            "PERMIT": "PERMIT_RB", "SERVICE": "SERVICE", "XY_STATUS": "XY_STATUS", "LASER_PG": "LASER_PG", "ARM": "ARM",
            "HOST_OK": "HOST_RB", "IN1": "IN1", "IN2": "IN2", "IN3": "IN3", "IN4": "IN4",
            "O2_OK": "IN1", "TRACE_SAMPLE": "IN2", "SAFETY_OK": "IN3", "HOST_BEAT": "IN4"}
# item 1's tables
CONNECTORS = {
    "J1": {"1": "+24V_IN", "2": "GND"},
    "J2": {"14": "CLK_P", "1": "CLK_N", "15": "SYNC_P", "2": "SYNC_N", "16": "X_P", "3": "X_N", "17": "Y_P", "4": "Y_N",
           "18": "Z_P", "5": "Z_N", "19": "ST_P", "6": "ST_N", "0": "CHASSIS",
           **{str(n): None for n in list(range(7, 14)) + list(range(20, 26))}},
    "J3": {"1": "GATE_OUT", "2": "GND_L", "3": "AOUT", "4": "GND_L"},
    "J4": {"1": "FIN1", "2": "FIN2", "3": "FIN3", "4": "FIN4", "5": "0V_F"},
    "J9": {"1": "BTN_RC", "2": "GND"},
}


def net_of(fp, pad):
    p = fp["pads"].get(str(pad))
    n = p[0][2] if p else None
    return None if (n is None or n.startswith("unconnected-")) else n


def pico_numbering(fp):
    """Pads 1, 20, 21 and 40 in the footprint's own frame (x to the right, y down, seen from above)."""
    c = {n: fp["pads"][str(n)][0][:2] for n in (1, 20, 21, 40)}
    ok = (c[1][0] == c[20][0] and c[21][0] == c[40][0] and c[1][1] == c[40][1] and c[20][1] == c[21][1]
          and c[1][0] < c[40][0] and c[1][1] < c[20][1])
    return dict(corner_pads=c, side=fp["side"], row_spacing_mm=round(c[40][0] - c[1][0], 3),
                pads_1_to_20_down_the_left_and_21_to_40_up_the_right=bool(ok and fp["side"] == "F.Cu"))


def main():
    control = pathlib.Path(sys.argv[1])
    kit = pathlib.Path(sys.argv[2])
    out = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else None
    boards = {k: bf.footprints(bf.parse(p.read_text())) for k, p in bf.FILES.items()}
    res = dict(what="pin numbers in the two programs and item 1's connector pins against the nets in the board files; "
                    "read only, nothing built or measured",
               pico_footprint={k: pico_numbering(b["A1"]) for k, b in boards.items()})
    gp = {k: {f"GP{g}": net_of(b["A1"], pad) for pad, g in sorted(PAD_GPIO.items(), key=lambda kv: kv[1])} for k, b in boards.items()}
    res["net_on_each_gpio_round_4"] = gp["round 4"]
    res["same_on_all_three_boards"] = gp["ordered"] == gp["round 2"] == gp["round 4"]
    res["ground_pads_all_on_GND"] = {k: all(net_of(b["A1"], p) == "GND" for p in GROUND_PADS) for k, b in boards.items()}
    res["other_pico_pads_round_4"] = {name: net_of(boards["round 4"]["A1"], pad)
                                      for name, pad in (("RUN", 30), ("ADC_VREF", 35), ("3V3", 36), ("3V3_EN", 37), ("VSYS", 39), ("VBUS", 40))}
    r4 = gp["round 4"]

    # PR 556's firmware
    src = (control / "xy2-100" / "firmware" / "pico" / "main.c").read_text()
    enum = re.search(r"enum\s*\{([^}]*PIN_PERMIT[^}]*)\}", src).group(1)
    pins = {m.group(1): int(m.group(2)) for m in re.finditer(r"PIN_([A-Z0-9_]+)\s*=\s*(\d+)", enum)}
    rows = [dict(name="PIN_" + n, gpio=g, net=r4.get(f"GP{g}"), expected=WANT_556.get(n), ok=r4.get(f"GP{g}") == WANT_556.get(n))
            for n, g in pins.items()]
    for label, (k, want) in PIO_556.items():
        g = pins["SYNC"] + k
        rows.append(dict(name=label, gpio=g, net=r4.get(f"GP{g}"), expected=want, ok=r4.get(f"GP{g}") == want))
    res["pr556_firmware"] = rows
    res["pr556_firmware_all_match"] = all(r["ok"] for r in rows)

    # PR 649's bring-up program
    text = kit.read_text()
    consts = {m.group(1): int(m.group(2)) for m in re.finditer(r"^([A-Z][A-Z0-9_]*)\s*=\s*const\((\d+)\)\s*#\s*GP\d+", text, re.M)}
    block = re.search(r"^INPUTS\s*=\s*\((.*?)\)\s*$\n(?=\S)", text, re.M | re.S)
    inputs = {m.group(1): int(m.group(2)) for m in re.finditer(r'\("([A-Z0-9_]+)",\s*(\d+)\)', block.group(1))}
    rows = [dict(name=n, gpio=g, kind=kind, net=r4.get(f"GP{g}"), expected=WANT_649.get(n), ok=r4.get(f"GP{g}") == WANT_649.get(n))
            for kind, d in (("driven", consts), ("read", inputs)) for n, g in d.items()]
    res["pr649_bring_up"] = rows
    res["pr649_bring_up_all_match"] = bool(rows) and all(r["ok"] for r in rows)

    named_556 = {r["gpio"] for r in res["pr556_firmware"]}
    named_649 = {r["gpio"] for r in rows}
    res["gpios_with_a_net_that_a_program_does_not_name"] = [
        dict(gpio=int(k[2:]), net=v, pr556=int(k[2:]) in named_556, pr649=int(k[2:]) in named_649)
        for k, v in r4.items() if v and (int(k[2:]) not in named_556 or int(k[2:]) not in named_649)]
    res["gpios_with_no_net"] = [k for k, v in r4.items() if not v]

    # item 1's connector tables
    conn = {}
    for ref, want in CONNECTORS.items():
        per_board = {}
        for k, b in boards.items():
            got = {n: net_of(b[ref], n) for n in b[ref]["pads"]}
            per_board[k] = dict(pads=len(got), all_match=got == want,
                                differences={n: [want.get(n), got.get(n)] for n in sorted(set(want) | set(got)) if want.get(n) != got.get(n)})
        conn[ref] = per_board
    res["connectors_against_item_1"] = conn
    res["connectors_all_match"] = all(v["all_match"] for per in conn.values() for v in per.values())

    text = json.dumps(res, indent=1, ensure_ascii=False)
    if out:
        out.write_text(text + "\n")
    print("Pico footprint numbered as the Pico:", {k: v["pads_1_to_20_down_the_left_and_21_to_40_up_the_right"] for k, v in res["pico_footprint"].items()},
          "| row spacing", {v["row_spacing_mm"] for v in res["pico_footprint"].values()})
    print("same net on every GPIO on all three boards:", res["same_on_all_three_boards"], "| ground pads:", res["ground_pads_all_on_GND"])
    print("GPIO nets (round 4):", r4)
    print("other Pico pads:", res["other_pico_pads_round_4"])
    for key in ("pr556_firmware", "pr649_bring_up"):
        bad = [r for r in res[key] if not r["ok"]]
        print(f"{key}: {len(res[key])} names, {len(bad)} do not match", bad)
    print("named by one program or neither:", res["gpios_with_a_net_that_a_program_does_not_name"])
    print("GPIOs with no net:", res["gpios_with_no_net"])
    for ref, per in conn.items():
        print(ref, {k: (v["pads"], v["all_match"], v["differences"]) for k, v in per.items()})


if __name__ == "__main__":
    main()
