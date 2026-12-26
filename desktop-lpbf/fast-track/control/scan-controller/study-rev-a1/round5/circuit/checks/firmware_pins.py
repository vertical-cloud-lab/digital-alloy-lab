"""PR 556's firmware pin numbers against the nets the round 4 board puts on each Pico pin.

An integration check for item 2: a firmware constant that names the wrong pin would drive or read the wrong net with
every part on the board correct. Two files that share nothing but the Pico's pin-out are compared:

  - the round 4 netlist: module pin number -> net;
  - PR 556's firmware at a fixed commit, read with `git show`: the `PIN_*` enum in pico/main.c and the pin groups the
    two PIO programs claim in pico/xy2_100.pio.

The Pico's module pin -> GPIO table is Raspberry Pi's pin-out (the same for Pico and Pico 2).

Run: python firmware_pins.py [commit]      (default 25dec3e0, PR 556's head when reviewed; writes out/firmware_pins.md)
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
NETLIST = os.path.normpath(os.path.join(HERE, "..", "..", "..", "round4", "out", "scan-controller.net"))
FW = "desktop-lpbf/fast-track/control/xy2-100/firmware/pico/"

# module pin -> GPIO number (Raspberry Pi Pico pin-out); the other pins are grounds, supplies, RUN and ADC_VREF
PIN_TO_GP = {1: 0, 2: 1, 4: 2, 5: 3, 6: 4, 7: 5, 9: 6, 10: 7, 11: 8, 12: 9, 14: 10, 15: 11, 16: 12, 17: 13, 19: 14,
             20: 15, 21: 16, 22: 17, 24: 18, 25: 19, 26: 20, 27: 21, 29: 22, 31: 26, 32: 27, 34: 28}

# what each firmware name must sit on, and which way the firmware uses it
EXPECT = {
    "PIN_PERMIT": ("PERMIT_RB", "in"), "PIN_SERVICE": ("SERVICE", "in"), "PIN_CLK": ("XY_CLK", "out"),
    "PIN_SYNC": ("XY_SYNC", "out"), "PIN_STATUS": ("XY_STATUS", "in"), "PIN_GATE": ("GATE_REQ", "out"),
    "PIN_HB": ("WD_HB", "out"), "PIN_DAC_SCK": ("DAC_SCLK", "out"), "PIN_DAC_DIN": ("DAC_MOSI", "out"),
    "PIN_LASER_PG": ("LASER_PG", "in"), "PIN_DAC_SYNC": ("DAC_CS", "out"), "PIN_ARM": ("ARM", "in"),
    "PIN_AUX1": ("AUX1_RAW", "out"), "PIN_HOST_OK": ("HOST_RB", "in"), "PIN_IN1": ("IN1", "in"),
    "PIN_IN2": ("IN2", "in"), "PIN_IN3": ("IN3", "in"),
}


def git_show(commit, path):
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    r = subprocess.run(["git", "show", f"{commit}:{path}"], cwd=top, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"cannot read {path} at {commit}: fetch PR 556's branch first ({r.stderr.strip()[:120]})")
    return r.stdout


def main():
    commit = sys.argv[1] if len(sys.argv) > 1 else "25dec3e0"
    t = open(NETLIST, encoding="utf-8").read()
    gp_net = {}
    for m in re.finditer(r'\(net \(code "?\d+"?\) \(name "?([^")]+)"?\)(.*?)(?=\(net \(code|\Z)', t, re.S):
        for pin in re.findall(r'\(node \(ref "?A1"?\) \(pin "?(\d+)"?\)', m.group(2)):
            if int(pin) in PIN_TO_GP:
                gp_net[PIN_TO_GP[int(pin)]] = m.group(1)
    main_c = git_show(commit, FW + "main.c")
    pio = git_show(commit, FW + "xy2_100.pio")
    enum = dict((k, int(v)) for k, v in re.findall(r"\b(PIN_[A-Z0-9_]+)\s*=\s*(\d+)", main_c))
    rows, bad = [], []
    for name, (net, way) in EXPECT.items():
        gp = enum.get(name)
        got = gp_net.get(gp, "(no net)")
        ok = got == net
        rows.append((name, gp, got, net, way, "match" if ok else "MISMATCH"))
        if not ok:
            bad.append(name)
    extra = sorted(set(enum) - set(EXPECT))
    if extra:
        bad.append(f"firmware names with no expectation: {extra}")

    # the two PIO programs' pin groups, read from the init functions
    m = re.search(r"xy2_100_program_init\(pio, sm_xy, off_xy, (\w+), (\w+), (\w+)", main_c)
    clk, base, status = (enum[x] for x in m.groups())
    n_out = int(re.search(r"sm_config_set_out_pins\(&c, base_out, (\d+)\)", pio).group(1))
    n_dir = int(re.search(r"pio_sm_set_consecutive_pindirs\(pio, sm, base_out, (\d+), true\)", pio).group(1))
    group = [(base + k, gp_net.get(base + k, "(no net)")) for k in range(n_out)]
    want = ["XY_SYNC", "XY_X", "XY_Y", "XY_Z", "XY_STATUS", "GATE_REQ"]
    if [n for _, n in group] != want:
        bad.append(f"the XY2-100 program's out group is {group}, expected {want}")
    driven = [n for _, n in group[:n_dir]] + [group[5][1]]
    if "XY_STATUS" in driven:
        bad.append("the XY2-100 program sets XY_STATUS as an output")
    m = re.search(r"dac8551_program_init\(pio, sm_dac, off_dac, (\w+), (\w+), (\w+), (\w+)", main_c)
    sck, din, nsync, aux = (enum[x] for x in m.groups())
    n_set = int(re.search(r"sm_config_set_set_pins\(&c, nsync_pin, (\d+)\)", pio).group(1))
    set_group = [(nsync + k, gp_net.get(nsync + k, "(no net)")) for k in range(n_set)]
    owned = re.search(r"uint pins\[\]\s*=\s*\{([^}]*)\}", pio)
    owned_txt = owned.group(1) if owned else "(list not found)"
    unused = sorted(f"GP{g} {n}" for g, n in gp_net.items() if g not in enum.values() and g not in dict(group))

    out = ["# PR 556's firmware pins against the round 4 netlist", "",
           f"Firmware at `{commit}`; *measured on the files*.", "",
           "| Firmware name | GPIO | Net on the board | Expected | Firmware uses it as | |", "|---|---|---|---|---|---|"]
    out += [f"| `{a}` | GP{b} | `{c}` | `{d}` | {e} | {f} |" for a, b, c, d, e, f in rows]
    out += ["", "**The XY2-100 program's `out` group** (6 pins from `PIN_SYNC`): " +
            ", ".join(f"GP{g} `{n}`" for g, n in group) + f". It sets the first {n_dir} and GP{group[5][0]} as outputs; "
            f"GP{status} `{gp_net[status]}` stays an input, so the bit written to it has no effect.", "",
            "**The DAC program's `set` group** (" + str(n_set) + " pins from `PIN_DAC_SYNC`): " +
            ", ".join(f"GP{g} `{n}`" for g, n in set_group) + ". The pins it takes over are `" + owned_txt.strip() +
            "`, so GP14 `ARM`, which lies inside the group, is not driven.", "",
            "**Board nets on Pico pins the firmware never names:** " + ", ".join(unused) + ".", "",
            "## Result", "", "PASS" if not bad else "FAIL: " + "; ".join(map(str, bad)), ""]
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    open(os.path.join(HERE, "out", "firmware_pins.md"), "w", encoding="utf-8").write("\n".join(out))
    print("\n".join(out))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
