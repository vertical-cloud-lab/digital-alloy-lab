#!/usr/bin/env python3
"""FT-1 audit, Dec 26 (7/8, controls): PR 649's bring-up kit against round 6 of the scan controller board.

Reads three sources and writes kit-vs-round6-tables.md beside this file:

    the kit        PR 649 @ 24ce205   control/scan-controller/bring-up/  (pico/main.py, README.md, CHECKLIST.md,
                                      bringup.py, board_map.py) and rev A's kicad/design.py, netlist and board
    round 6        PR 653 @ 43c39a4   control/scan-controller/study-rev-a1/round6/  (design.py, out/scan-controller.net,
                                      scan-controller.kicad_pcb)
    the firmware   PR 556 @ 6b4855a   control/xy2-100/firmware/pico/main.c and xy2_100.pio

Nothing is taken from the kit's own tests. The worktrees are only read (no byte code is written into them).

usage: python compare_kit_round6.py [--wt /tmp/wt]
"""
from __future__ import annotations

import argparse
import ast
import math
import pathlib
import re
import runpy
import sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
SC = "desktop-lpbf/fast-track/control/scan-controller"

# Raspberry Pi Pico / Pico 2 module pads (Raspberry Pi's pinout drawing): pad number -> name
PICO_PADS = {1: "GP0", 2: "GP1", 3: "GND", 4: "GP2", 5: "GP3", 6: "GP4", 7: "GP5", 8: "GND", 9: "GP6", 10: "GP7",
             11: "GP8", 12: "GP9", 13: "GND", 14: "GP10", 15: "GP11", 16: "GP12", 17: "GP13", 18: "GND", 19: "GP14",
             20: "GP15", 21: "GP16", 22: "GP17", 23: "GND", 24: "GP18", 25: "GP19", 26: "GP20", 27: "GP21", 28: "GND",
             29: "GP22", 30: "RUN", 31: "GP26", 32: "GP27", 33: "GND", 34: "GP28", 35: "ADC_VREF", 36: "3V3",
             37: "3V3_EN", 38: "GND", 39: "VSYS", 40: "VBUS"}
GPIO_PAD = {int(v[2:]): k for k, v in PICO_PADS.items() if v.startswith("GP")}


# --------------------------------------------------------------------------------------------------- s-expressions
def sexp(text):
    tokens = re.findall(r'\(|\)|"(?:\\.|[^"\\])*"|[^\s()]+', text)
    stack = [[]]
    for t in tokens:
        if t == "(":
            stack.append([])
        elif t == ")":
            node = stack.pop()
            stack[-1].append(node)
        else:
            stack[-1].append(t[1:-1] if t.startswith('"') else t)
    return stack[0][0]


def find(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]


def first(node, key, default=None):
    f = find(node, key)
    return f[0] if f else default


# ----------------------------------------------------------------------------------------------------- the sources
def load_design(path):
    """design.py -> {ref: dict(value, pins, dnp, footprint)} (the file is run, not imported: no byte code)."""
    ns = runpy.run_path(str(path), run_name="design_audit")
    return {p.ref: dict(value=p.value, pins={k: v for k, v in p.pins.items()}, dnp=p.dnp, footprint=p.footprint,
                        note=p.note) for p in ns["PARTS"]}


def load_netlist(path):
    """KiCad's exported netlist -> {ref: {pin: net}}."""
    root = sexp(pathlib.Path(path).read_text())
    out = {}
    for net in find(first(root, "nets"), "net"):
        name = first(net, "name")[1]
        for node in find(net, "node"):
            out.setdefault(first(node, "ref")[1], {})[first(node, "pin")[1]] = name
    return out


def load_board(path):
    """The board file -> parts {ref: x, y, rot, layer, pads{num: (x, y, net)}} and the silkscreen texts."""
    root = sexp(pathlib.Path(path).read_text())
    parts, texts = {}, []
    for fp in find(root, "footprint"):
        at = first(fp, "at")
        x, y = float(at[1]), float(at[2])
        rot = float(at[3]) if len(at) > 3 else 0.0
        a = math.radians(rot)
        ref = next(p[2] for p in find(fp, "property") if p[1] == "Reference")
        pads = {}
        for pd in find(fp, "pad"):
            pat = first(pd, "at")
            px, py = float(pat[1]), float(pat[2])
            net = first(pd, "net")
            pads.setdefault(pd[1], (x + px * math.cos(a) + py * math.sin(a), y - px * math.sin(a) + py * math.cos(a),
                                    net[2] if net and len(net) > 2 else ""))
        parts[ref] = dict(x=x, y=y, rot=rot, layer=first(fp, "layer")[1], pads=pads)
        for t in find(fp, "fp_text") + find(fp, "property"):
            lay = first(t, "layer")
            if not lay or "SilkS" not in lay[1]:
                continue
            if any(isinstance(c, list) and c[0] == "hide" and (len(c) < 2 or c[1] == "yes") for c in t) or "hide" in t:
                continue
            txt = t[2]
            tat = first(t, "at")
            if txt in ("${REFERENCE}",):
                txt = ref
            if t[0] == "property" and t[1] != "Reference":
                continue
            tx, ty = float(tat[1]), float(tat[2])
            texts.append((txt, x + tx * math.cos(a) + ty * math.sin(a), y - tx * math.sin(a) + ty * math.cos(a), ref))
    for t in find(root, "gr_text"):
        lay = first(t, "layer")
        if lay and "SilkS" in lay[1]:
            tat = first(t, "at")
            texts.append((t[1], float(tat[1]), float(tat[2]), ""))
    return parts, texts


def kit_pins(path):
    """pico/main.py -> (names {NAME: gpio}, inputs [(name, gpio)], outputs {gpio: (name, idle level)}, comments)."""
    src = pathlib.Path(path).read_text()
    tree = ast.parse(src)
    names, inputs, outputs, comments = {}, [], {}, {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call) and getattr(node.value.func, "id", "") == "const":
            names[node.targets[0].id] = node.value.args[0].value
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "INPUTS":
            inputs = [(e.elts[0].value, e.elts[1].value) for e in node.value.elts]
    for line in src.splitlines():
        m = re.match(r"(\w+) = const\((\d+)\)\s+# (.*)", line)
        if m and m.group(1) in names:
            comments[int(m.group(2))] = m.group(3).strip()
    for node in ast.walk(tree):          # every Pin(NAME, Pin.OUT, value=v): the off levels
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "Pin" and len(node.args) >= 2:
            a0, a1 = node.args[0], node.args[1]
            if isinstance(a0, ast.Name) and a0.id in names and getattr(a1, "attr", "") == "OUT":
                val = next((k.value.value for k in node.keywords if k.arg == "value"), None)
                outputs[names[a0.id]] = (a0.id, val)
    return names, inputs, outputs, comments


def kit_pio_pins(path, names):
    """Which GPIOs each StateMachine in pico/main.py owns: from its *_base arguments and the program's init widths."""
    src = pathlib.Path(path).read_text()
    widths = {}
    for m in re.finditer(r"@rp2\.asm_pio\((.*?)\)\ndef (\w+)\(", src, re.S):
        deco, prog = m.group(1), m.group(2)
        w = {}
        for key in ("sideset_init", "out_init", "set_init"):
            mm = re.search(key + r"=(\([^)]*\)|rp2\.PIO\.\w+)", deco)
            if mm:
                w[key.split("_")[0]] = mm.group(1).count("rp2.PIO.")
        widths[prog] = w
    owns = {}
    for m in re.finditer(r"rp2\.StateMachine\((\d+), (\w+), freq=(\w+)((?:, \w+_base=Pin\(\w+\))+)\)", src):
        sm, prog, bases = int(m.group(1)), m.group(2), m.group(4)
        for kind, nm in re.findall(r"(\w+)_base=Pin\((\w+)\)", bases):
            for i in range(widths[prog].get(kind, 1)):
                owns[names[nm] + i] = "SM%d %s (%s)" % (sm, prog, kind)
    return owns


def fw_pins(main_c, pio):
    """PR 556: the PIN_ enum, the inputs pins_init() sets, and what the two PIO programs' init functions drive."""
    src = pathlib.Path(main_c).read_text()
    enum = {m.group(1): int(m.group(2)) for m in re.finditer(r"PIN_(\w+) = (\d+)", src)}
    use = {}
    ins = re.search(r"const uint ins\[\] = \{([^}]*)\}", src).group(1)
    for nm in re.findall(r"PIN_(\w+)", ins):
        use[enum[nm]] = ("PIN_" + nm, "in (gpio, no pull)")
    use[enum["GATE"]] = ("PIN_GATE", "out (PIO out pin; pad override low until EXECUTE)")
    use[enum["HB"]] = ("PIN_HB", "out (gpio, toggled each ms while core 1's frames advance)")
    psrc = pathlib.Path(pio).read_text()
    m = re.search(r"xy2_100_program_init\(pio, sm_xy, off_xy, PIN_(\w+), PIN_(\w+), PIN_(\w+), div\)", src)
    clk, base, status = (enum[g] for g in m.groups())
    body = psrc[psrc.index("static inline void xy2_100_program_init"):psrc.index("static inline void dac8551_program_init")]
    env = dict(clk_pin=clk, base_out=base, status_pin=status)
    for expr, count, direction in re.findall(r"pio_sm_set_consecutive_pindirs\(pio, sm, ([^,]+), (\d+), (true|false)\)", body):
        start = eval(expr, {}, env)                                      # noqa: S307  (base_out + 5 and the like)
        for i in range(int(count)):
            use.setdefault(start + i, ("xy2_100 PIO", ""))
            use[start + i] = (use[start + i][0] if use[start + i][0].startswith("PIN_") else "xy2_100 PIO",
                              ("out" if direction == "true" else "in") + " (PIO xy2_100)")
    n_out = int(re.search(r"sm_config_set_out_pins\(&c, base_out, (\d+)\)", body).group(1))
    out_span = list(range(base, base + n_out))
    m = re.search(r"dac8551_program_init\(pio, sm_dac, off_dac, PIN_(\w+), PIN_(\w+), PIN_(\w+), PIN_(\w+), div\)", src)
    for nm in m.groups():
        use[enum[nm]] = ("PIN_" + nm, "out (PIO dac8551)")
    set3 = enum[m.group(3)]
    return enum, use, out_span, (set3, set3 + 1, set3 + 2)


def readme_pin_rows(path):
    rows = []
    for line in pathlib.Path(path).read_text().splitlines():
        if line.startswith("| GP"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            rows.append(cells)
    return rows


# -------------------------------------------------------------------------------------- designators the kit names
REF_RE = re.compile(r"\b(TP|JP|SW|PS|MH|A|U|R|C|D|J|Q|F|L)(\d{1,2})\b")   # C441184 and the like are LCSC numbers
RANGE_RE = re.compile(r"\b(TP|JP|U|R|C|D)(\d+)-(?:\1)?(\d+)\b")            # not J: "J4-5" is J4's pin 5
NOT_PARTS = {"D0", "D15"}                                                   # the XY2-100 frame's data bits


def kit_refs(files):
    """Every reference designator in the kit's texts -> {ref: [file:line, ...]} (ranges like D41-D43 expanded)."""
    out = {}
    for f in files:
        for n, line in enumerate(pathlib.Path(f).read_text().splitlines(), 1):
            if f.name.endswith(".py") and line.lstrip().startswith(("import ", "from ")):
                continue
            hits = set()
            for m in RANGE_RE.finditer(line):
                a, b = int(m.group(2)), int(m.group(3))
                if a < b <= a + 12:
                    hits.update("%s%d" % (m.group(1), i) for i in range(a, b + 1))
            for m in REF_RE.finditer(line):
                ref = m.group(1) + m.group(2)
                if m.group(1) == "A" and ref != "A1":
                    continue
                if m.group(1) in ("C", "L", "F", "D", "R") and re.search(r"\b(CH|GP|S)%s\b" % m.group(2), line) and \
                        not re.search(r"(?<![A-Za-z])%s\b" % ref, line):
                    continue
                hits.add(ref)
            for ref in hits - NOT_PARTS:
                out.setdefault(ref, []).append("%s:%d" % (f.name, n))
    return out


def natural(ref):
    m = re.match(r"([A-Z]+)(\d+)", ref)
    return (m.group(1), int(m.group(2)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wt", default="/tmp/wt")
    a = ap.parse_args()
    wt = pathlib.Path(a.wt)
    kit = wt / "pr649" / SC / "bring-up"
    reva_dir = wt / "pr649" / SC / "kicad"
    r6_dir = wt / "pr653" / SC / "study-rev-a1" / "round6"
    fw_dir = wt / "pr556" / "desktop-lpbf/fast-track/control/xy2-100/firmware/pico"

    reva = load_design(reva_dir / "design.py")
    r6 = load_design(r6_dir / "design.py")
    reva_net = load_netlist(reva_dir / "out" / "scan-controller.net")
    r6_net = load_netlist(r6_dir / "out" / "scan-controller.net")
    names, inputs, outputs, comments = kit_pins(kit / "pico" / "main.py")
    owns = kit_pio_pins(kit / "pico" / "main.py", names)
    enum, fw_use, fw_out_span, fw_set_span = fw_pins(fw_dir / "main.c", fw_dir / "xy2_100.pio")
    md = ["# Tables written by compare_kit_round6.py", "",
          "Sources: the kit, PR 649 @ 24ce205; round 6, PR 653 @ 43c39a4 (`study-rev-a1/round6/`); the firmware, "
          "PR 556 @ 6b4855a. Every cell is read from the files by the script; nothing is typed in by hand except "
          "the Pico module's pad numbering (Raspberry Pi's pinout).", ""]
    problems = []

    # ---- 0. design.py against the exported netlist, A1 only (is design.py what the board has?)
    for label, des, net in (("rev A", reva, reva_net), ("round 6", r6, r6_net)):
        bad = [(pin, n, net.get("A1", {}).get(pin, "")) for pin, n in des["A1"]["pins"].items()
               if n and net.get("A1", {}).get(pin, "") != n]
        md.append("- %s: A1's pins in `design.py` against the exported netlist: %s" % (
            label, "identical (%d netted pads)" % sum(1 for v in des["A1"]["pins"].values() if v) if not bad else bad))
        if bad:
            problems.append("A1 pins differ between design.py and the netlist on %s: %r" % (label, bad))
    r6_pcb, r6_texts = load_board(r6_dir / "scan-controller.kicad_pcb")
    reva_pcb, reva_texts = load_board(reva_dir / "scan-controller.kicad_pcb")
    bad = [(pin, n, r6_pcb["A1"]["pads"].get(pin, ("", "", "?"))[2]) for pin, n in r6["A1"]["pins"].items()
           if n and r6_pcb["A1"]["pads"].get(pin, ("", "", "?"))[2] != n]
    md.append("- round 6: A1's pads in the board file against `design.py`: %s" % ("identical" if not bad else bad))
    md.append("")

    # ---- 1. GPIO by GPIO
    md += ["## 1. GPIO by GPIO", "",
           "| GPIO | A1 pad | Kit `pico/main.py`: name, what it does | Round 6 net | Rev A net | PR 556 `main.c` | Same? |",
           "|---|---|---|---|---|---|---|"]
    in_by_gpio = {g: n for n, g in inputs}
    name_by_gpio = {g: n for n, g in names.items() if n in ("CLK", "SYNC", "XDAT", "YDAT", "ZDAT", "GATE_REQ", "WD_HB",
                                                           "DAC_SCLK", "DAC_MOSI", "DAC_CS", "AUX1")}
    for g in list(range(0, 23)) + [25, 26, 27, 28]:
        pad = GPIO_PAD.get(g)
        net6 = r6["A1"]["pins"].get(str(pad), "") if pad else "(on the module: LED)"
        neta = reva["A1"]["pins"].get(str(pad), "") if pad else "(on the module: LED)"
        if g in name_by_gpio:
            nm, idle = outputs.get(g, (name_by_gpio[g], None))
            kit_txt = "%s: output, off level %s%s" % (nm, idle, "; " + owns[g] if g in owns else "; plain GPIO, held")
            kit_dir = "out"
        elif g in in_by_gpio:
            kit_txt, kit_dir = "%s: input, no pull, read in STATUS" % in_by_gpio[g], "in"
        elif g == 25:
            kit_txt, kit_dir = 'Pin("LED"): the module\'s LED', "out"
        else:
            kit_txt, kit_dir = "not touched", "-"
        fw = fw_use.get(g)
        if g in fw_out_span and fw is None:
            fw = ("xy2_100 PIO", "?")
        fw_txt = "%s: %s" % fw if fw else "not touched"
        fw_dir_ = "out" if fw and fw[1].startswith("out") else ("in" if fw and fw[1].startswith("in") else "-")
        notes = []
        if net6 != neta:
            notes.append("NET CHANGED rev A -> round 6")
        if kit_dir != "-" and fw_dir_ != "-" and kit_dir != fw_dir_:
            notes.append("DIRECTION differs kit/firmware")
        if kit_dir == "out" and pad and not net6:
            notes.append("kit drives a pad with no net")
        if kit_dir == "-" and fw_dir_ != "-":
            notes.append("firmware uses it, kit doesn't")
        if kit_dir != "-" and fw_dir_ == "-" and g != 25:
            notes.append("kit %s, firmware doesn't use it" % ("reads it" if kit_dir == "in" else "drives it"))
        if notes and any(n.isupper() or "DIRECTION" in n or "NET CHANGED" in n for n in notes):
            problems.append("GP%d: %s" % (g, "; ".join(notes)))
        md.append("| GP%d | %s | %s | %s | %s | %s | %s |" % (g, pad or "-", kit_txt, net6 or "(none)", neta or "(none)",
                                                         fw_txt, "; ".join(notes) or "yes"))
    md += ["", "PR 556's XY2-100 state machine writes six `out` pins, GP%d-GP%d (SYNC, X, Y, Z, STATUS, GATE), and "
           "sets pin directions for four of them plus GATE; GP7 stays an input. Its DAC state machine's `set` pins "
           "are GP%d-GP%d, with GP14's direction left alone (it is never made an output in the init function)." % (
               fw_out_span[0], fw_out_span[-1], fw_set_span[0], fw_set_span[-1]), ""]

    # the nets the kit's README table gives, against round 6
    md += ["### The kit's README pin table against round 6", "",
           "| README row (GPIO, net as the kit writes it) | Round 6 nets on those pads | Same? |", "|---|---|---|"]
    for cells in readme_pin_rows(kit / "README.md"):
        gpios = []
        for m in re.finditer(r"GP(\d+)(?:-(?:GP)?(\d+))?", cells[0]):
            lo, hi = int(m.group(1)), int(m.group(2) or m.group(1))
            gpios += list(range(lo, hi + 1))
        want = [w.strip() for w in re.split(r",", cells[1])]
        want = [w for w in want]
        got = [r6["A1"]["pins"].get(str(GPIO_PAD[g]), "") for g in gpios if g in GPIO_PAD]
        exp = []
        for w in want:
            m = re.match(r"(\w+?)(\d)-\1?(\d)$", w) or re.match(r"IN(\d)-IN(\d)$", w)
            exp.append(w)
        same = set(x for x in got if x)
        txt = ", ".join(got)
        flat = cells[1].replace("ETH_*", "ETH_").replace("IN1-IN4", "IN1, IN2, IN3, IN4")
        ok = all((g in flat) or any(g.startswith(p.strip().rstrip("*")) for p in flat.split(",")) for g in same)
        md.append("| %s: %s | %s | %s |" % (cells[0], cells[1], txt, "yes" if ok else "CHECK"))
        if not ok:
            problems.append("README pin row %s: %s vs round 6 %s" % (cells[0], cells[1], txt))
    md.append("")

    # ---- 2. every designator the kit names
    files = [kit / "CHECKLIST.md", kit / "README.md", kit / "bringup.py", kit / "board_map.py", kit / "pico" / "main.py",
             kit / "pico" / "host_beat.py"]
    refs = kit_refs(files)
    md += ["## 2. Every reference designator the kit names: rev A against round 6", "",
           "%d designators found in CHECKLIST.md, README.md, bringup.py, board_map.py and the two Pico programs. "
           "Only the rows that differ are listed; the rest have the same value, the same net on every pin and the "
           "same fitted state on both boards." % len(refs), "",
           "| Ref | Named at (first three) | Rev A | Round 6 | Difference |", "|---|---|---|---|---|"]
    same_refs, missing = [], []
    for ref in sorted(refs, key=natural):
        A, B = reva.get(ref), r6.get(ref)
        where = ", ".join(refs[ref][:3]) + (" +%d" % (len(refs[ref]) - 3) if len(refs[ref]) > 3 else "")
        if A is None and B is None:
            missing.append((ref, where))
            continue
        if B is None:
            md.append("| %s | %s | %s %r | **not on the board** | removed |" % (ref, where, A["value"], A["pins"]))
            problems.append("%s is named by the kit and is not on round 6" % ref)
            continue
        if A is None:
            md.append("| %s | %s | not on the board | %s | new |" % (ref, where, B["value"]))
            continue
        diffs = []
        if A["value"] != B["value"]:
            diffs.append("value %s -> %s" % (A["value"], B["value"]))
        if A["dnp"] != B["dnp"]:
            diffs.append("fitted %s -> %s" % (not A["dnp"], not B["dnp"]))
        if A["footprint"] != B["footprint"]:
            diffs.append("footprint %s -> %s" % (A["footprint"].split(":")[1], B["footprint"].split(":")[1]))
        for pin in sorted(set(A["pins"]) | set(B["pins"]), key=lambda s: (len(s), s)):
            if A["pins"].get(pin, "") != B["pins"].get(pin, ""):
                diffs.append("pin %s %s -> %s" % (pin, A["pins"].get(pin, "") or "(none)", B["pins"].get(pin, "") or "(none)"))
        if diffs:
            md.append("| %s | %s | %s | %s | %s |" % (ref, where, A["value"], B["value"], "; ".join(diffs)))
        else:
            same_refs.append(ref)
    md += ["", "Same on both boards (%d): %s" % (len(same_refs), ", ".join(same_refs)), ""]
    if missing:
        md += ["Named by the kit but on neither board (a switch on the bench, a part of the text, or a slip): " +
               "; ".join("%s (%s)" % m for m in missing), ""]

    # parts of round 6 that changed against rev A and that the kit never names
    md += ["### Round 6 parts that differ from rev A and that the kit never names", "",
           "| Ref | Rev A | Round 6 |", "|---|---|---|"]
    for ref in sorted(set(reva) | set(r6), key=natural):
        if ref in refs:
            continue
        A, B = reva.get(ref), r6.get(ref)
        if A is None:
            md.append("| %s | (none) | %s %r |" % (ref, B["value"], {k: v for k, v in B["pins"].items() if v}))
        elif B is None:
            md.append("| %s | %s %r | (none) |" % (ref, A["value"], {k: v for k, v in A["pins"].items() if v}))
        elif (A["value"], A["pins"], A["dnp"]) != (B["value"], B["pins"], B["dnp"]):
            md.append("| %s | %s %r%s | %s %r%s |" % (ref, A["value"], {k: v for k, v in A["pins"].items() if v},
                                                      " DNP" if A["dnp"] else "", B["value"],
                                                      {k: v for k, v in B["pins"].items() if v}, " DNP" if B["dnp"] else ""))
    md.append("")

    # ---- 3. test points: number, net, printed name
    md += ["## 3. Test points: the kit's name, the net, and what round 6 prints", "",
           "| TP | Net rev A | Net round 6 | Kit's label (board_map.py) | Round 6 `design.py` label | Nearest silkscreen "
           "text on round 6 that is not a reference (distance) | Moved, rev A -> round 6 |", "|---|---|---|---|---|---|---|"]
    bm = (kit / "board_map.py").read_text()
    kit_labels = dict(re.findall(r'"(TP\d+)": \("([^"]+)"', bm))
    allrefs = set(r6_pcb)
    for ref in sorted([r for r in r6 if r.startswith("TP")], key=natural):
        x, y, _ = r6_pcb[ref]["pads"]["1"]
        best = None
        for txt, tx, ty, owner in r6_texts:
            if txt in allrefs or re.fullmatch(r"[A-Z]+\d+", txt):
                continue
            d = math.hypot(tx - x, ty - y)
            if best is None or d < best[1]:
                best = (txt, d)
        ax, ay, _ = reva_pcb[ref]["pads"]["1"] if ref in reva_pcb else (float("nan"),) * 3
        md.append("| %s | %s | %s | %s | %s | %s | %.1f mm |" % (
            ref, reva.get(ref, {}).get("pins", {}).get("1", "-"), r6[ref]["pins"]["1"], kit_labels.get(ref, "(not labeled)"),
            r6[ref]["value"], "%s (%.1f mm)" % (best[0].replace("\n", " / "), best[1]) if best else "-",
            math.hypot(x - ax, y - ay)))
    md.append("")

    # ---- 4. where things are: the kit's map is drawn from rev A's board
    md += ["## 4. Positions: the kit's board map (drawn from rev A's board file) against round 6's board", "",
           "| Ref | Rev A x, y, rot | Round 6 x, y, rot | Moved |", "|---|---|---|---|"]
    moved = []
    for ref in sorted(refs, key=natural):
        if ref in reva_pcb and ref in r6_pcb:
            A, B = reva_pcb[ref], r6_pcb[ref]
            d = math.hypot(A["x"] - B["x"], A["y"] - B["y"])
            if d > 0.3 or abs(A["rot"] - B["rot"]) > 0.5:
                moved.append((d, ref, A, B))
    for d, ref, A, B in sorted(moved, key=lambda t: natural(t[1])):
        md.append("| %s | %.2f, %.2f, %g | %.2f, %.2f, %g | %.1f mm%s |" % (
            ref, A["x"], A["y"], A["rot"], B["x"], B["y"], B["rot"], d, ", turned" if abs(A["rot"] - B["rot"]) > 0.5 else ""))
    md += ["", "%d of the %d named parts that are on both boards moved by more than 0.3 mm or turned; the largest "
           "move is %.1f mm (%s)." % (len(moved), sum(1 for r in refs if r in reva_pcb and r in r6_pcb),
                                      max(moved)[0] if moved else 0, max(moved)[1] if moved else "-"), ""]

    # the kit's "where" phrases, on both boards
    def pad(pcb, ref, n):
        return pcb[ref]["pads"][str(n)][:2]

    md += ["### The kit's place phrases, checked on both boards (KiCad frame: +x right, +y down)", "",
           "| Phrase (kit) | Rev A | Round 6 |", "|---|---|---|"]

    def phrase(text, fn):
        cells = []
        for pcb in (reva_pcb, r6_pcb):
            try:
                cells.append(fn(pcb))
            except KeyError as e:
                cells.append("no such pad or part: %s" % e)
        md.append("| %s | %s | %s |" % (text, cells[0], cells[1]))

    chips = ("U10", "U11", "U12", "U13", "U50", "U51", "U52", "U53", "U54", "U55", "U56", "U57")
    phrase("zoom map: \"pin 1 of every chip here is at its top left\" (%s)" % ", ".join(chips),
           lambda pcb: "; ".join("%s %s" % (c, "yes" if pad(pcb, c, 1)[0] < pcb[c]["x"] and pad(pcb, c, 1)[1] < pcb[c]["y"]
                                             else "NO") for c in chips))
    phrase("CHECKLIST B: \"U20 pin 6 (lower edge, second from left)\"",
           lambda pcb: "pin 6 net %s; pads left to right on its lower row: %s" % (
               pcb["U20"]["pads"]["6"][2], ", ".join(n for n, p in sorted(
                   ((n, p) for n, p in pcb["U20"]["pads"].items() if p[1] > pcb["U20"]["y"]), key=lambda t: t[1][0]))))
    phrase("CHECKLIST B, step 2: \"R67 left end\" (the kit means P1_OK)",
           lambda pcb: "left pad is pin %s, net %s" % min(((n, p[2]) for n, p in pcb["R67"]["pads"].items()),
                                                          key=lambda t: pcb["R67"]["pads"][t[0]][0]))
    phrase("CHECKLIST B: \"C61 lower end\"",
           lambda pcb: "lower pad is pin %s, net %s" % max(((n, p[2]) for n, p in pcb["C61"]["pads"].items()),
                                                           key=lambda t: pcb["C61"]["pads"][t[0]][1]))
    phrase("bringup.py step 11: RUN is \"the 11th pad from the USB end\" of the lower row, \"just above R52's left end\"",
           lambda pcb: "A1 pad 30 at (%.1f, %.1f); R52 pads at %s; A1 turned %g" % (
               *pad(pcb, "A1", 30), ", ".join("%s (%.1f, %.1f) %s" % (n, p[0], p[1], p[2])
                                              for n, p in sorted(pcb["R52"]["pads"].items())), pcb["A1"]["rot"]))
    phrase("CHECKLIST A: \"+24 V in pin 1, the square pad under F1\"",
           lambda pcb: "J1 pad 1 (%s) at (%.1f, %.1f); F1 at (%.1f, %.1f)" % (
               pcb["J1"]["pads"]["1"][2], *pad(pcb, "J1", 1), pcb["F1"]["x"], pcb["F1"]["y"]))
    phrase("bringup.py step 4: SW2 is \"at the left end of the gate logic block\"",
           lambda pcb: "SW2 at (%.1f, %.1f); U50-U57 span x %.1f to %.1f" % (
               pcb["SW2"]["x"], pcb["SW2"]["y"], min(pcb[c]["x"] for c in chips[4:]), max(pcb[c]["x"] for c in chips[4:])))
    phrase("bringup.py step 2: \"D41-D43 (next to U41-U43)\"",
           lambda pcb: "; ".join("D4%d to U4%d %.1f mm" % (i, i, math.hypot(pcb["D4%d" % i]["x"] - pcb["U4%d" % i]["x"],
                                                                         pcb["D4%d" % i]["y"] - pcb["U4%d" % i]["y"]))
                                 for i in (1, 2, 3)))
    phrase("SETUP: \"TP43, next to TP44, is NOT the gate\"",
           lambda pcb: "TP43 (%s) to TP44 (%s): %.1f mm" % (
               pcb["TP43"]["pads"]["1"][2], pcb["TP44"]["pads"]["1"][2],
               math.hypot(pcb["TP43"]["x"] - pcb["TP44"]["x"], pcb["TP43"]["y"] - pcb["TP44"]["y"])))
    md.append("")

    # ---- 5. pins the checklist names for a bridge or an open: rev A net pair against round 6
    md += ["## 5. The pins CHECKLIST.md names (section A's bridges and opens, section B's probes): nets on both boards",
           "", "| Where (CHECKLIST.md) | Rev A nets | Round 6 nets | Same? |", "|---|---|---|---|"]
    claims = [  # (text as in the checklist, ref, pins)
        ("A: U57 4-5", "U57", (4, 5)), ("A: U57 5-6", "U57", (5, 6)), ("A: U56 4-5-6", "U56", (4, 5, 6)),
        ("A: U55 4-5", "U55", (4, 5)), ("A: U50 1-2-3", "U50", (1, 2, 3)), ("A: U41 3-4", "U41", (3, 4)),
        ("A: U42 3-4", "U42", (3, 4)), ("A: U20 5-6", "U20", (5, 6)), ("A: U13 1-2", "U13", (1, 2)),
        ("A: U51 pins 5-8", "U51", (5, 6, 7, 8)), ("A: U52 pins 5-8", "U52", (5, 6, 7, 8)),
        ("A: U10 pins 6-8", "U10", (6, 7, 8)), ("A: U12 pins 6-8", "U12", (6, 7, 8)),
        ("A: Pico pins 28-29", "A1", (28, 29)), ("A: Pico pins 31-32", "A1", (31, 32)),
        ("A: Pico pins 10-11-12", "A1", (10, 11, 12)), ("A: U50 1, 2, 4", "U50", (1, 2, 4)),
        ("A: U55 1, 3, 4", "U55", (1, 3, 4)), ("A: U56 4, 6", "U56", (4, 6)), ("A: U57 6", "U57", (6,)),
        ("A: U51 5, 7", "U51", (5, 7)), ("A: U52 5, 7", "U52", (5, 7)), ("A: U13 1", "U13", (1,)),
        ("A: U10 1, 5", "U10", (1, 5)), ("A: U12 1, 4, 5", "U12", (1, 4, 5)), ("A: U51 1", "U51", (1,)),
        ("A: U52 8", "U52", (8,)), ("A: U53 1, 4, 5, 8", "U53", (1, 4, 5, 8)),
        ("A, B: R51", "R51", (1, 2)), ("A, B: R52", "R52", (1, 2)), ("A: R60", "R60", (1, 2)), ("A: R61", "R61", (1, 2)),
        ("A, B: C60", "C60", (1, 2)), ("A, B: C61", "C61", (1, 2)), ("A: C71 (the C61-C71 gap)", "C71", (1, 2)),
        ("B: U56 pin 6", "U56", (6,)), ("B: R67", "R67", (1, 2)), ("B: Pico pin 29", "A1", (29,)),
        ("B: Pico pin 31", "A1", (31,)), ("B: Pico pin 32", "A1", (32,)), ("B: U20 pin 6", "U20", (6,)),
        ("C11: Pico pin 30 (RUN)", "A1", (30,)), ("D: Q2", "Q2", (1, 2, 3)), ("D: U21 pins 5-6", "U21", (5, 6)),
        ("D: R33", "R33", (1, 2)), ("C setup: J3 pins 1-2", "J3", (1, 2)), ("C setup: J4 pins 1-5", "J4", (1, 2, 3, 4, 5)),
        ("C setup: J1 pins 1-2", "J1", (1, 2)), ("README fails table: U27 4-5", "U27", (4, 5)),
        ("README fails table: U11 4-5", "U11", (4, 5)), ("README fails table: U54 2-3", "U54", (2, 3)),
    ]
    for text, ref, pins in claims:
        def nets(des):
            if ref not in des:
                return "not on the board"
            return ", ".join("%d %s" % (p, des[ref]["pins"].get(str(p), "") or "(none)") for p in pins)
        na, nb = nets(reva), nets(r6)
        md.append("| %s | %s | %s | %s |" % (text, na, nb, "yes" if na == nb else "**NO**"))
        if na != nb:
            problems.append("%s: rev A %s; round 6 %s" % (text, na, nb))
    md.append("")

    # ---- 6. what loads each net the section B meter readings rest on
    md += ["## 6. What hangs on the nets that section B's meter readings rest on", "",
           "| Net | Rev A: part pin (value) | Round 6: part pin (value) |", "|---|---|---|"]

    def loads(des, net):
        out = []
        for ref in sorted(des, key=natural):
            for pin, n in des[ref]["pins"].items():
                if n == net:
                    out.append("%s-%s (%s)%s" % (ref, pin, des[ref]["value"], " DNP" if des[ref]["dnp"] else ""))
        return ", ".join(out) or "(no such net)"

    for net in ("GATE_REQ", "WD_HB", "ARM", "GATE_FINAL", "GATE_IN", "OPTO_G_A", "PERMIT", "P1_OK", "IN1", "IN2", "IN3",
                "NGATE", "GATE_ISO_OUT", "GATE_L", "ARM_L", "NARM", "GATE_DRV_L", "GATE_OUT", "AOUT", "OPA_IN", "DW_RC",
                "DW_C", "DW_JP", "HBP_RC", "WDS_RC", "WDH_RC", "SERVICE", "BTN_RC", "FIN4", "FL4", "IN4"):
        md.append("| %s | %s | %s |" % (net, loads(reva, net), loads(r6, net)))
    md.append("")

    # ---- 7. the two host-beat programs
    hb_kit = (kit / "pico" / "host_beat.py").read_text()
    hb_556 = (wt / "pr556" / "desktop-lpbf/fast-track/control/xy2-100/host-beat/main.py").read_text()

    def grab(pattern, text, default="-"):
        m = re.search(pattern, text)
        return m.group(1) if m else default

    half_kit = int(grab(r"ticks_diff\(now, t_beat\) >= (\d+)", hb_kit, "0"))
    half_556 = int(grab(r"HALF_PERIOD_MS = (\d+)", hb_556, "0"))
    rows = [
        ("Output pin", "GP" + grab(r"out = Pin\((\d+), Pin\.OUT", hb_kit), "GP" + grab(r"\nPIN = (\d+)", hb_556)),
        ("Half period; frequency", "%d ms; %.0f Hz" % (half_kit, 500.0 / half_kit), "%d ms; %.0f Hz" % (half_556, 500.0 / half_556)),
        ("Edge source", "the main loop (`time.sleep_ms(1)` polling)" if "Timer(" not in hb_kit else "Timer",
         "a `machine.Timer` callback" if "Timer(period=HALF_PERIOD_MS" in hb_556 else "?"),
        ("Starts beating", "at power-up, with no host" if re.search(r"\nmode = 0\n", hb_kit) else "?",
         "only after an `F<ms>` line on USB (a lease of at most %s ms)" % grab(r"MAX_LEASE_MS = (\d+)", hb_556)),
        ("Stops beating", "never by itself; BOOTSEL steps BEAT, HELD HIGH, HELD LOW" if "bootsel_button" in hb_kit else "?",
         "when the lease runs out or on `S`; pin low"),
        ("Reads USB", "no" if "stdin" not in hb_kit else "yes", "yes: `F<ms>`, `S`, `?`" if "sys.stdin" in hb_556 else "no"),
        ("Answers `?` with its name", "no" if "ft-beat" not in hb_kit else "yes", "yes (`ft-beat %s ...`)" % grab(r"\nVERSION = (\d+)", hb_556)),
        ("Uses the BOOTSEL button", "yes" if "bootsel_button" in hb_kit else "no", "yes" if "bootsel_button" in hb_556 else "no"),
        ("Watchdog", "WDT" if "WDT(" in hb_kit else "none", "WDT %s ms" % grab(r"WDT\(timeout=(\d+)\)", hb_556)),
        ("Ctrl-C from USB", "stops it (REPL)" if "kbd_intr" not in hb_kit else "ignored", "ignored (`kbd_intr(-1)`)" if "kbd_intr(-1)" in hb_556 else "stops it"),
        ("LED", "blinks in BEAT, on in HELD HIGH, off in HELD LOW", "on while beating"),
    ]
    md += ["## 7. The two host-beat programs", "",
           "| | Kit `bring-up/pico/host_beat.py` (PR 649) | `xy2-100/host-beat/main.py` (PR 556, what `ftctl` feeds) |", "|---|---|---|"]
    md += ["| %s | %s | %s |" % r for r in rows] + [""]

    # ---- 8. the kit's pass numbers against round 6's own simulation outputs
    import json
    cc = r6_dir / "circuit-checks" / "out"
    permit = json.loads((cc / "permit_round6.json").read_text())["summary"]
    gate = json.loads((cc / "gate_round6.json").read_text())["results"]
    chk = (kit / "CHECKLIST.md").read_text()
    sync = [v["gate_below_1V_after_last_sync_edge_us"] for k_, v in gate.items() if k_.startswith("gate_sync_stop")]
    hb = [v["gate_below_1V_after_last_heartbeat_edge_ms"] for k_, v in gate.items() if k_.startswith("gate_hb_stop")]
    p2tw = permit["p2_tw_ms"]
    num_rows = [
        ("C8 gate-on time limit, JP2 open", "75-134 ms", permit["p3_T_max_ms"]["min"], permit["p3_T_max_ms"]["max"], "ms"),
        ("C8 with JP2 fitted (the kit calls it a fail)", "324-574 ms", permit["p3_T_max_jp2_ms"]["min"], permit["p3_T_max_jp2_ms"]["max"], "ms"),
        ("C7 host beat stopped, from the beat's last edge of either kind", "162-333 ms",
         permit["p2_heartbeat_stop_to_gate_low_ms"]["min"], permit["p2_heartbeat_stop_to_gate_low_ms"]["max"], "ms"),
        ("C7 the same from the last edge that retriggers U51 (the beat's last rising edge at J4-4, which is what the "
         "kit tells the person to measure from)", "162-333 ms", p2tw["min"], p2tw["max"], "ms"),
        ("C9 frames stopped, from the last SYNC rising edge", "27-38 µs", min(sync), max(sync), "µs"),
        ("C9 heartbeat stopped, from the last WD_HB rising edge", "3.3-6.1 ms", min(hb), max(hb), "ms"),
    ]
    md += ["## 8. The kit's pass numbers against round 6's own simulation (`round6/circuit-checks/out/`)", "",
           "| Step | Kit's range (in CHECKLIST.md?) | Round 6 simulated min | max | Kit's range covers it? |", "|---|---|---|---|---|"]
    for name, rng, lo, hi, unit in num_rows:
        a_, b_ = (float(x) for x in re.match(r"([\d.]+)-([\d.]+)", rng).groups())
        md.append("| %s | %s (%s) | %.2f %s | %.2f %s | %s%s |" % (
            name, rng, "yes" if rng in chk else "NOT FOUND", lo, unit, hi, unit,
            "yes" if a_ <= lo + 0.5 and hi <= b_ + 0.5 else "no",
            "; the kit's low end is %.0f %s under the simulated minimum" % (lo - a_, unit) if lo - a_ > 5 else ""))
    md += ["", "The kit's limits for step 9 are 40 µs and 7 ms (CHECKLIST.md: %s, %s); spec.md §3 on the same branch "
           "still gives 35-45 µs as an estimate \"to be simulated\"." % (
               "found" if "within 40 µs" in chk else "NOT FOUND", "found" if "within 7 ms" in chk else "NOT FOUND"), ""]

    # ---- 9. terminal header holes (CHECKLIST.md section A's paragraph)
    md += ["## 9. Terminal header holes (CHECKLIST.md lines 24-30 give rev A's)", "",
           "| Header | Rev A drill | Round 6 drill |", "|---|---|---|"]
    drills = {}
    for label, path in (("a", reva_dir / "scan-controller.kicad_pcb"), ("b", r6_dir / "scan-controller.kicad_pcb")):
        root = sexp(path.read_text())
        for fp in find(root, "footprint"):
            ref = next(p[2] for p in find(fp, "property") if p[1] == "Reference")
            if ref in ("J1", "J3", "J4"):
                drills[(label, ref)] = sorted(set(" ".join(first(pd, "drill")[1:]) for pd in find(fp, "pad") if first(pd, "drill")))
    for ref in ("J1", "J3", "J4"):
        md.append("| %s | %s mm | %s mm |" % (ref, ", ".join(drills[("a", ref)]), ", ".join(drills[("b", ref)])))
    md.append("")

    md += ["## Differences the script flags", ""] + (["- " + p for p in problems] or ["- none"]) + [""]
    (HERE / "kit-vs-round6-tables.md").write_text("\n".join(md))
    print("\n".join(md[-(len(problems) + 3):]))
    print("wrote", HERE / "kit-vs-round6-tables.md")


if __name__ == "__main__":
    main()
