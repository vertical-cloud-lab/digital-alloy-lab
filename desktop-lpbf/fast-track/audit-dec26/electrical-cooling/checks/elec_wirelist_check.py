#!/usr/bin/env python3
"""Independent checks of PR 506's cabinet wire list (wiring/out/wire-list.csv, 2837a3a).

Run:  python elec_wirelist_check.py <wire-list.csv> <terminals.csv> <core-maps.csv> <out.json>

This does not import anything from the repo. It reads the three tables and checks:
  1. each wire-number node is one connected piece;
  2. each Pi header pin in the list against the 40-pin header map, and against the pins the
     stacked MCC HATs use (maker's data, cited below);
  3. each conductor's size against what its source can push through it before anything trips;
  4. conductors per terminal;
  5. which supply commons are bonded to PE, and through what size of wire.
"""
import csv, json, re, sys, collections

WIRES, TERMS, CORES, OUT = sys.argv[1:5]

# --- maker's and code data used -------------------------------------------------------------
# Raspberry Pi 40-pin header: physical pin -> BCM GPIO (Raspberry Pi documentation, "GPIO and the 40-pin header")
HDR = {3: 2, 5: 3, 7: 4, 8: 14, 10: 15, 11: 17, 12: 18, 13: 27, 15: 22, 16: 23, 18: 24, 19: 10, 21: 9,
       22: 25, 23: 11, 24: 8, 26: 7, 27: 0, 28: 1, 29: 5, 31: 6, 32: 12, 33: 13, 35: 19, 36: 16, 37: 26,
       38: 20, 40: 21}
HDR_PWR = {1: "3V3", 17: "3V3", 2: "5V", 4: "5V", 6: "GND", 9: "GND", 14: "GND", 20: "GND", 25: "GND",
           30: "GND", 34: "GND", 39: "GND"}
# Pins the MCC DAQ HATs use. Sources:
#  - MCC 128 data sheet, "Raspberry Pi GPIO pins used": GPIO 8-11 (SPI), ID_SD, ID_SC (ID EEPROM),
#    GPIO 12, 13, 26 (board address), GPIO 16, 20 (Reset, IRQ);
#  - daqhats library, lib/mcc128.c: "#define RESET_GPIO 16", "#define IRQ_GPIO 20"; mcc128_open() drives
#    GPIO 16 as an output and waits for GPIO 20 to read low;
#  - daqhats library, lib/util.c: ADDR0/1/2 = GPIO 12/13/26, and IRQ_GPIO 21 for hat_interrupt_*().
HAT_PINS = {0: "ID_SD (HAT EEPROM)", 1: "ID_SC (HAT EEPROM)", 8: "SPI0 CE0 (MCC HATs)", 9: "SPI0 MISO",
            10: "SPI0 MOSI", 11: "SPI0 SCLK", 12: "MCC address A0", 13: "MCC address A1",
            26: "MCC address A2", 16: "MCC 128 RESET (driven by the Pi at open; idle low, a high level resets)",
            20: "MCC 128 IRQ (driven by the HAT; the library waits for it to read low)"}
SOFT_PINS = {7: "SPI0 CE1: the kernel's SPI driver holds it as an output unless dtoverlay=spi0-1cs",
             14: "UART0 TXD: an output if the serial port is enabled",
             15: "UART0 RXD",
             2: "I2C1 SDA: fixed 1.8 kohm pull-up on the Pi", 3: "I2C1 SCL: fixed 1.8 kohm pull-up on the Pi",
             21: "daqhats shared interrupt pin (hat_interrupt_*; only if those calls are used)"}

# Largest current each source can hold into a fault without tripping anything, A (maker's sheets):
#  SDR-240-24: 110-150 % for 3 s, then hiccup; up to 110 % (11 A) continuously (SDR-240-SPEC, OVERLOAD)
#  HRP-600-24: constant current at 105-135 % of 648 W, no shutdown: 28.4-36.5 A (HRP-600-SPEC, OVERLOAD)
#  HDR-150-15: 105-135 % of 128.3 W at 115 VAC: 9.0-11.5 A, hiccup below 50 % of the voltage
#  HDR-60-5: 105-160 % of 32.5 W: 6.8-10.4 A, hiccup below 50 %
SRC = {"24V": dict(cont=11.0, peak=15.0, what="SDR-240-24 (G1)"),
       "HEAT": dict(cont=36.5, peak=36.5, what="HRP-600-24 (G5) behind F1 20 A B-curve"),
       "15V": dict(cont=11.5, peak=11.5, what="HDR-150-15 (G2, G3)"),
       "5V": dict(cont=10.4, peak=10.4, what="HDR-60-5 (G4)")}
# Largest overcurrent device allowed ahead of a control or power conductor in a panel, A.
# NFPA 79:2021 Table 7.2.10.4-class values / UL 508A Table 28.1 ampacities (PVC, 60-90 C wire in a panel).
MAX_OCPD = {"22 AWG": 3, "20 AWG": 5, "18 AWG": 7, "16 AWG": 10, "14 AWG": 15, "12 AWG": 20, "10 AWG": 30}

rows = list(csv.DictReader(open(WIRES)))
res = {"n_wires": len(rows), "findings": []}

# 1. connectivity of each node
g = collections.defaultdict(lambda: collections.defaultdict(set))
for r in rows:
    g[r["node"]][r["from"]].add(r["to"]); g[r["node"]][r["to"]].add(r["from"])
islands = {}
for node, adj in g.items():
    seen, comps = set(), 0
    for s in adj:
        if s in seen: continue
        comps += 1; st = [s]
        while st:
            x = st.pop()
            if x in seen: continue
            seen.add(x); st.extend(adj[x] - seen)
    if comps > 1: islands[node] = comps
res["nodes_in_more_than_one_piece"] = islands   # pieces joined by terminal bridges show up here; listed, not judged

# 2. Pi header pins
pins = []
for r in rows:
    for end in (r["from"], r["to"]):
        m = re.fullmatch(r"X5:(\d+)", end)
        if not m: continue
        p = int(m.group(1))
        mg = re.search(r"GPIO (\d+)", r["function"])
        said = int(mg.group(1)) if mg else None
        gpio = HDR.get(p)
        rec = dict(wire=r["wire"], header_pin=p, gpio=gpio, power=HDR_PWR.get(p), said_gpio=said,
                   function=r["function"][:70])
        if r["wire"].startswith("PU-") and p == 1: continue
        if gpio is not None and said is not None and said != gpio: rec["mismatch"] = True
        if gpio in HAT_PINS: rec["hat_conflict"] = HAT_PINS[gpio]
        if gpio in SOFT_PINS: rec["note"] = SOFT_PINS[gpio]
        pins.append(rec)
seen = set(); upins = []
for p in pins:
    k = (p["wire"], p["header_pin"])
    if k in seen: continue
    seen.add(k); upins.append(p)
res["pi_pins"] = upins
res["pi_pin_hat_conflicts"] = [p for p in upins if "hat_conflict" in p]
res["pi_pin_map_mismatches"] = [p for p in upins if p.get("mismatch")]
used = sorted({p["gpio"] for p in upins if p["gpio"] is not None})
res["gpio_used_by_wire_list"] = used
res["gpio_free"] = [x for x in range(2, 28) if x not in used and x not in HAT_PINS]

# 3. conductor size against its source
def source_of(r):
    n = r["node"]
    if n in ("200", "201") or re.fullmatch(r"2[1-9]\d|3\d\d|5[1-3]\d|6\d\d|8\d\d", n): return "24V"
    if n in ("205", "206") or n in ("528", "529"): return "5V"
    if n.startswith("4"): return "HEAT"
    if n.startswith("9"): return "15V"
    return None
under = []
for r in rows:
    s = source_of(r); size = r["size"]
    if s is None or size not in MAX_OCPD: continue
    lim = MAX_OCPD[size]
    feed = SRC[s]["cont"]
    # Downstream of F1 (20 A) the heater bus's own wires are protected by F1; the lead from the supply to F1
    # (400-1) and the two bond wires in the ground-fault loop (406-3, 201-2) see the supply's limit instead.
    if s == "HEAT" and r["wire"] not in ("400-1", "406-3"): feed = 20.0
    if r["wire"] == "201-2": feed, s = 36.5, "HEAT"
    if feed > lim:
        under.append(dict(wire=r["wire"], node=r["node"], size=size, frm=r["from"], to=r["to"],
                          source=SRC[s]["what"], source_continuous_A=feed, wire_max_ocpd_A=lim,
                          function=r["function"][:80]))
res["conductors_smaller_than_their_source_can_feed"] = under
res["count_by_source"] = dict(collections.Counter(u["source"] for u in under))

# the heater bus's ground-fault loop: + -> heater sheath -> box -> PE -> X1:9 -> 201-2 -> X2:8 ... X2:7 -> 406-3 -> G5:-V
loop = [r for r in rows if r["wire"] in ("201-2", "406-3", "400-1", "PE-1")]
res["heater_ground_fault_loop_wires"] = [dict(wire=r["wire"], frm=r["from"], to=r["to"], size=r["size"]) for r in loop]

# 4. conductors per terminal (wire list + core maps)
cnt = collections.Counter()
for r in rows:
    for end in (r["from"], r["to"]):
        if re.match(r"(X[1-5]:\d+|Q\d:\d|G\d:|K\d:|KA\d:|SSR\d:|F1:|A\d:|U\d)", end): cnt[end] += 1
for r in csv.DictReader(open(CORES)):
    vals = list(r.values())
    for v in vals:
        if v is None: continue
        for m in re.finditer(r"X[1-5]:\d+", v):
            cnt[m.group(0)] += 1; break
res["terminals_with_3_or_more_conductors"] = {k: v for k, v in sorted(cnt.items()) if v >= 3}

# 5. commons and their PE bonds
bonds = []
for r in rows:
    ends = (r["from"], r["to"])
    if any(e.startswith("X1:") for e in ends) and r["node"] in ("201", "901", "206", "406"):
        bonds.append(dict(wire=r["wire"], frm=r["from"], to=r["to"], size=r["size"]))
res["common_to_PE_bonds"] = bonds
res["pm15_midpoint_wires"] = [dict(wire=r["wire"], frm=r["from"], to=r["to"]) for r in rows if r["node"] == "901"]
res["pm15_midpoint_bonded"] = any(("X1:" in r["from"] or "X1:" in r["to"] or "X2:5" in r["to"] or "X2:8" in r["to"])
                                  for r in rows if r["node"] == "901")
json.dump(res, open(OUT, "w"), indent=1)
print("wires", len(rows))
print("HAT pin conflicts:"); [print("  ", p["wire"], "X5:%d GPIO %d" % (p["header_pin"], p["gpio"]), "|", p["function"], "|", p["hat_conflict"]) for p in res["pi_pin_hat_conflicts"]]
print("soft notes:"); [print("  ", p["wire"], "GPIO", p["gpio"], "|", p["note"]) for p in upins if "note" in p]
print("header/GPIO mismatches:", res["pi_pin_map_mismatches"])
print("GPIO free of both the wire list and the HATs:", res["gpio_free"])
print("conductors smaller than their source can feed:", len(under), res["count_by_source"])
for u in under:
    if u["source"].startswith("HRP") or u["wire"] in ("201-2",): print("  ", u)
print("heater ground-fault loop:", res["heater_ground_fault_loop_wires"])
print("commons bonded to PE:", bonds)
print("+-15 V midpoint (node 901) wires:", res["pm15_midpoint_wires"], "bonded:", res["pm15_midpoint_bonded"])
print("nodes in more than one piece (bridges not modeled):", islands)
print("terminals with >=4 conductors:", {k: v for k, v in res["terminals_with_3_or_more_conductors"].items() if v >= 4})
