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
7. Which parts sit on each status input's net, on the RESET node and on the two laser outputs. Item 4 rests on one
   of these: IN3, the safety relay's signal, reaches the Pico and nothing else, while IN1 and IN2 also reach the
   permit's gate (U50) and IN4 the host-beat timer (U51).
8. The chip pins that four of the review's statements rest on: the STATUS pair's bias (S2), the two watchdogs'
   inputs and the two AND gates (item 3), the latch's clock and clear (S4) and the host-beat timer's input (S1).
   The pin functions are the parts' usual pinouts as I know them (74LVC1G123, 74LVC1G08, 74LVC1G02, 74LVC1G175,
   74LVC3G14, SP3485); I did not open the data sheets for this check.

It reads files and writes nothing into them. A net's name is the schematic's; apart from check 7, this does not follow a
net to the parts on it.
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


# check 7: the parts that must be on a net, and for IN3 the only parts that may be
ON_NET = {"IN1": dict(has=["A1", "U41", "U50"]), "IN2": dict(has=["A1", "U42", "U50"]),
          "IN3": dict(only=["A1", "R53", "U43"]), "IN4": dict(has=["A1", "U44", "U51"]),
          "BTN_RC": dict(has=["SW2", "J9", "U53"])}
SHOW = ("FIN1", "FIN2", "FIN3", "FIN4", "0V_F", "IN1", "IN2", "IN3", "IN4", "BTN_RC", "GATE_REQ", "ARM", "GATE_OUT", "AOUT")


# check 8: (what the review says, part, pin, the pin's function, the net it should be on)
RESTS_ON = [
    ("S2: the STATUS pair idles at 1", "R21", "1", "bias resistor", "+3V3_H"),
    ("S2: the STATUS pair idles at 1", "R21", "2", "bias resistor", "ST_P"),
    ("S2: the STATUS pair idles at 1", "R22", "1", "bias resistor", "ST_N"),
    ("S2: the STATUS pair idles at 1", "R22", "2", "bias resistor", "GND_H"),
    ("S2: the STATUS pair idles at 1", "U38", "6", "A, the + input", "ST_P"),
    ("S2: the STATUS pair idles at 1", "U38", "7", "B, the - input", "ST_N"),
    ("S2: the receiver is always on and its driver always off", "U38", "2", "/RE", "GND_H"),
    ("S2: the receiver is always on and its driver always off", "U38", "3", "DE", "GND_H"),
    ("item 3: the frame watchdog watches SYNC", "U10", "2", "B, rising edge", "XY_SYNC"),
    ("item 3: the frame watchdog watches SYNC", "U10", "5", "Q", "SYNC_OK"),
    ("item 3: the firmware watchdog watches WD_HB", "U12", "2", "B, rising edge", "WD_HB"),
    ("item 3: the firmware watchdog watches WD_HB", "U12", "5", "Q", "HB_OK"),
    ("item 3: ARM is both watchdogs", "U11", "1", "A", "SYNC_OK"),
    ("item 3: ARM is both watchdogs", "U11", "2", "B", "HB_OK"),
    ("item 3: ARM is both watchdogs", "U11", "4", "Y", "ARM"),
    ("item 3: the gate needs the request and ARM", "U13", "1", "A", "GATE_REQ"),
    ("item 3: the gate needs the request and ARM", "U13", "2", "B", "ARM"),
    ("item 3: the gate needs the request and ARM", "U13", "4", "Y", "GATE_DRV"),
    ("S4: the latch is clocked by the RESET press", "U53", "3", "Schmitt input", "BTN_RC"),
    ("S4: the latch is clocked by the RESET press", "U53", "5", "its output", "BTN"),
    ("S4: the latch is clocked by the RESET press", "U56", "1", "CLK", "BTN"),
    ("S4: the latch takes in the permits and is cleared when they drop", "U56", "3", "D", "PERMITS_OK"),
    ("S4: the latch takes in the permits and is cleared when they drop", "U56", "6", "/CLR", "PERMITS_OK"),
    ("S4: the latch takes in the permits and is cleared when they drop", "U56", "4", "Q", "PERMIT"),
    ("S1: the host-beat timer is triggered by IN4", "U51", "1", "/A, falling edge", "IN4"),
    ("S1: the host-beat timer is triggered by IN4", "U51", "5", "Q", "P2_OK"),
    ("S1 and S4: the permit is IN1 and IN2", "U50", "4", "Y of the NOR", "P1_OK"),
]


def net_members(fps):
    """net -> the pads on it, as 'part.pad', and each part's value."""
    nets, values = {}, {}
    for ref, f in fps.items():
        values[ref] = f["value"]
        for n, pads in f["pads"].items():
            for pad in pads:
                if pad[2] and not pad[2].startswith("unconnected-"):
                    nets.setdefault(pad[2], set()).add(f"{ref}.{n}")
    return {n: sorted(v) for n, v in nets.items()}, values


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

    # check 7: who is on each input's net
    members = {k: net_members(b) for k, b in boards.items()}
    nets4, values4 = members["round 4"]
    res["parts_on_each_net_round_4"] = {n: [f"{m} ({values4[m.split('.')[0]]})" for m in nets4.get(n, [])] for n in SHOW}
    rules = {}
    for k, (nets, _) in members.items():
        for n, rule in ON_NET.items():
            parts = sorted({m.split(".")[0] for m in nets.get(n, [])})
            ok = (parts == sorted(rule["only"])) if "only" in rule else all(p in parts for p in rule["has"])
            rules.setdefault(n, {})[k] = dict(parts=parts, rule=rule, ok=ok)
    res["net_rules"] = rules
    res["net_rules_all_hold"] = all(v["ok"] for per in rules.values() for v in per.values())
    res["IN3_reaches_only_the_pico_its_pull_up_and_its_optocoupler"] = {k: v["ok"] for k, v in rules["IN3"].items()}
    def changed(a, b):
        A, B = members[a][0], members[b][0]
        return {n: dict(gone=sorted(set(A.get(n, [])) - set(B.get(n, []))), new=sorted(set(B.get(n, [])) - set(A.get(n, []))))
                for n in sorted(set(A) | set(B)) if A.get(n) != B.get(n)}
    res["nets"] = {k: len(v[0]) for k, v in members.items()}
    res["nets_whose_pads_differ"] = {"ordered to round 2": changed("ordered", "round 2"), "round 2 to round 4": changed("round 2", "round 4")}

    # check 8: the chip pins the statements rest on
    rows = []
    for what, ref, pin, function, want in RESTS_ON:
        got = {k: net_of(b[ref], pin) for k, b in boards.items()}
        rows.append(dict(statement=what, part=f"{ref} ({boards['round 4'][ref]['value']})", pin=pin, pin_function=function,
                         expected_net=want, found=got, ok=all(v == want for v in got.values())))
    res["chip_pins_the_statements_rest_on"] = rows
    res["chip_pins_all_as_described"] = all(r["ok"] for r in rows)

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
    for n, v in res["parts_on_each_net_round_4"].items():
        print(f"  {n}: {', '.join(v)}")
    bad = [r for r in res["chip_pins_the_statements_rest_on"] if not r["ok"]]
    print(f"chip pins the statements rest on: {len(res['chip_pins_the_statements_rest_on'])} pins, {len(bad)} not as described", bad)
    print("net rules hold:", res["net_rules_all_hold"], "| IN3:", res["IN3_reaches_only_the_pico_its_pull_up_and_its_optocoupler"])
    print("nets:", res["nets"], "| nets whose pads differ:", {k: v for k, v in res["nets_whose_pads_differ"].items()})


if __name__ == "__main__":
    main()
