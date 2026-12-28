#!/usr/bin/env python3
"""Audit check B1: what is on the scan controller's off-board pins, and do the firmware and the bring-up kit agree?

Reads the KiCad netlist the round 6 schematic exported (not design.py, and not the repo's own check_netlist.py),
pulls every pin of the Pico 2 module and of every J connector, and compares:
  - the Pico's GPIO-to-net map against the pin numbers in PR 556's firmware (main.c) and PR 649's bring-up kit;
  - round 6's connector pins against rev A's (PR 294) and round 4's, so a cable made for one fits the others.

usage: board_pins.py <round6.net> <round4.net> <revA.net> <fw main.c> <bring-up dir> <out dir>
"""
import re, sys, json, os, csv

PICO_PIN_GP = {1: 0, 2: 1, 4: 2, 5: 3, 6: 4, 7: 5, 9: 6, 10: 7, 11: 8, 12: 9, 14: 10, 15: 11, 16: 12, 17: 13, 19: 14,
               20: 15, 21: 16, 22: 17, 24: 18, 25: 19, 26: 20, 27: 21, 29: 22, 31: 26, 32: 27, 34: 28}
PICO_OTHER = {3: "GND", 8: "GND", 13: "GND", 18: "GND", 23: "GND", 28: "GND", 33: "GND", 38: "GND", 30: "RUN",
              35: "ADC_VREF", 36: "3V3(OUT)", 37: "3V3_EN", 39: "VSYS", 40: "VBUS"}


def nets_of(path):
    """ref -> {pin: net} from a KiCad s-expression netlist, with a small tokenizer (no KiCad needed)."""
    txt = open(path, encoding="utf-8").read()
    out = {}
    i = txt.find("(nets")
    for m in re.finditer(r'\(net\s+\(code\s+"?\d+"?\)\s+\(name\s+"([^"]*)"\)(.*?)(?=\(net\s+\(code|\Z)', txt[i:], re.S):
        name, body = m.group(1), m.group(2)
        for n in re.finditer(r'\(node\s+\(ref\s+"([^"]+)"\)\s+\(pin\s+"([^"]+)"\)', body):
            out.setdefault(n.group(1), {})[n.group(2)] = name.lstrip("/")
    return out


def main():
    r6p, r4p, rap, fw, bring, outdir = sys.argv[1:7]
    os.makedirs(outdir, exist_ok=True)
    r6, r4, ra = nets_of(r6p), nets_of(r4p), nets_of(rap)
    rep = []
    pico_ref = next(r for r, p in r6.items() if len(p) >= 38 and r.startswith("A"))
    gp_net = {gp: r6[pico_ref].get(str(pin), "(no net)") for pin, gp in PICO_PIN_GP.items()}

    # firmware pins: the enum in main.c
    src = open(fw, encoding="utf-8").read()
    fw_pins = {m.group(1): int(m.group(2)) for m in re.finditer(r'\b(PIN_[A-Z0-9_]+)\s*=\s*(\d+)', src)}
    # which net each firmware name must land on (by the name alone; fixed here, not read from the repo)
    want = {"PIN_PERMIT": "PERMIT_RB", "PIN_SERVICE": "SERVICE", "PIN_CLK": "XY_CLK", "PIN_SYNC": "XY_SYNC",
            "PIN_STATUS": "XY_STATUS", "PIN_GATE": "GATE_REQ", "PIN_HB": "WD_HB", "PIN_DAC_SCK": "DAC_SCLK",
            "PIN_DAC_DIN": "DAC_MOSI", "PIN_LASER_PG": "LASER_PG", "PIN_DAC_SYNC": "DAC_CS", "PIN_ARM": "ARM",
            "PIN_AUX1": "AUX1_RAW", "PIN_HOST_OK": "HOST_RB", "PIN_IN1": "IN1", "PIN_IN2": "IN2", "PIN_IN3": "IN3",
            "PIN_IN4": "IN4"}
    rows = []
    for name, gp in sorted(fw_pins.items(), key=lambda kv: kv[1]):
        net = gp_net.get(gp, "(not a GPIO pin)")
        exp = want.get(name)
        rows.append(dict(source="PR 556 firmware main.c", name=name, gp=gp, board_net_round6=net, expected_net=exp or "",
                         ok="" if exp is None else ("yes" if exp == net else "NO")))
    # the PIO's consecutive pins: SYNC, X, Y, Z, STATUS, GATE must be GP3..GP8 in that order
    seq = [gp_net[g] for g in range(3, 9)]
    rows.append(dict(source="PR 556 xy2_100.pio (base_out = SYNC, next five)", name="GP3..GP8", gp="3-8",
                     board_net_round6=" ".join(seq), expected_net="XY_SYNC XY_X XY_Y XY_Z XY_STATUS GATE_REQ",
                     ok="yes" if seq == ["XY_SYNC", "XY_X", "XY_Y", "XY_Z", "XY_STATUS", "GATE_REQ"] else "NO"))
    # the bring-up kit: every Pin(n...) with a nearby name
    for root, _, files in os.walk(bring):
        for f in files:
            if not f.endswith(".py"):
                continue
            s = open(os.path.join(root, f), encoding="utf-8", errors="replace").read()
            for m in re.finditer(r'^\s*([A-Z][A-Z0-9_]*)\s*=\s*(?:machine\.)?Pin\(\s*(\d+)', s, re.M):
                rows.append(dict(source=f"PR 649 bring-up {f}", name=m.group(1), gp=int(m.group(2)),
                                 board_net_round6=gp_net.get(int(m.group(2)), "(not a GPIO pin)"), expected_net="", ok=""))
            for m in re.finditer(r'"?([A-Za-z][A-Za-z0-9_]*)"?\s*[:=]\s*(\d{1,2})\s*,?\s*#\s*GP(\d+)', s):
                rows.append(dict(source=f"PR 649 bring-up {f}", name=m.group(1), gp=int(m.group(2)),
                                 board_net_round6=gp_net.get(int(m.group(2)), "(not a GPIO pin)"), expected_net="", ok=""))
    with open(os.path.join(outdir, "pico-pins.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    bad = [r for r in rows if r["ok"] == "NO"]
    rep.append(f"Pico GPIO map, round 6 netlist ({pico_ref}): " + ", ".join(f"GP{g}={n}" for g, n in sorted(gp_net.items())))
    rep.append(f"firmware pins checked: {sum(1 for r in rows if r['ok'])}; mismatches: {len(bad)}")
    for r in bad:
        rep.append(f"  MISMATCH {r}")

    # connectors: round 6 against round 4 and rev A
    crow = []
    for ref in sorted({r for r in list(r6) + list(r4) + list(ra) if re.fullmatch(r'J\d+|JP\d+|SW\d+', r)},
                      key=lambda s: (re.sub(r'\d', '', s), int(re.sub(r'\D', '', s)))):
        pins = sorted(set(r6.get(ref, {})) | set(r4.get(ref, {})) | set(ra.get(ref, {})),
                      key=lambda p: (not p.isdigit(), int(p) if p.isdigit() else 0, p))
        for p in pins:
            a, b, c = ra.get(ref, {}).get(p, "-"), r4.get(ref, {}).get(p, "-"), r6.get(ref, {}).get(p, "-")
            crow.append(dict(ref=ref, pin=p, rev_a=a, round4=b, round6=c, same="yes" if a == b == c else "NO"))
    with open(os.path.join(outdir, "connector-pins.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(crow[0].keys())); w.writeheader(); w.writerows(crow)
    diff = [r for r in crow if r["same"] == "NO"]
    rep.append(f"connector pins compared (rev A, round 4, round 6): {len(crow)}; differing: {len(diff)}")
    for r in diff:
        rep.append(f"  DIFF {r}")
    for ref in ("J1", "J2", "J3", "J4", "J9"):
        rep.append(f"{ref} round 6: " + ", ".join(f"{p}={n}" for p, n in sorted(
            r6.get(ref, {}).items(), key=lambda kv: (not kv[0].isdigit(), int(kv[0]) if kv[0].isdigit() else 0))))
    open(os.path.join(outdir, "board-pins.txt"), "w").write("\n".join(rep) + "\n")
    print("\n".join(rep))


if __name__ == "__main__":
    main()
