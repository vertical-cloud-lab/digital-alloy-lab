"""Second look at finding C1: J1 wired the wrong way round, with the board installed in FT-1.

The first look was arithmetic on design.py (first_pass.py). This one goes a different way:

  A. Topology from the BOARD FILE (round4/scan-controller.kicad_pcb, own parser), not from design.py: which copper
     net each pad of J1, F1, D1, R37, MH3 and the Pico's ground pins is on, and so whether a path from J1 pin 2 to the
     chassis hole and to the USB connector's ground exists with no diode or fuse in it.
  B. The fault loop element by element, with each resistance from wire tables or the part's kind, and a time-stepped
     model of a supply with an output capacitor and a current limit feeding it: peak current, the charge the
     capacitor dumps, the steady current, and the power in R37 and in the USB ground before and after R37 opens.

Machine facts are PR 506's (make_wiring.py, README 3.8): the supply is a 10 A DIN-rail unit, its 0 V is bonded to PE
at X2:8, the Pi's ground is tied to that 0 V (wire 206), and the feed to J1 is 1.41 m of 20 AWG with no DC fuse. The
box is strapped to PE (scan-controller README). The supply's output capacitance and limit are ESTIMATES and are
swept; nothing here depends on their exact value.

Run: python j1_reversed.py     (writes out/j1_reversed.json; exit code 1 if the topology differs from what C1 says)
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.normpath(os.path.join(HERE, "..", "..", "..", "round4", "scan-controller.kicad_pcb"))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)


def sexp(text):
    out, stack, i, n = [], [], 0, len(text)
    cur = out
    while i < n:
        ch = text[i]
        if ch == "(":
            new = []
            cur.append(new)
            stack.append(cur)
            cur = new
            i += 1
        elif ch == ")":
            cur = stack.pop()
            i += 1
        elif ch == '"':
            j = i + 1
            buf = []
            while text[j] != '"':
                if text[j] == "\\":
                    j += 1
                buf.append(text[j])
                j += 1
            cur.append("".join(buf))
            i = j + 1
        elif ch.isspace():
            i += 1
        else:
            j = i
            while j < n and not text[j].isspace() and text[j] not in "()":
                j += 1
            cur.append(text[i:j])
            i = j
    return out[0]


def kids(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]


def kid(node, key):
    k = kids(node, key)
    return k[0] if k else None


board = sexp(open(PCB).read())
pads = {}
for fp in kids(board, "footprint"):
    ref = [p[2] for p in kids(fp, "property") if p[1] == "Reference"][0]
    for pad in kids(fp, "pad"):
        net = kid(pad, "net")
        pads.setdefault(ref, {}).setdefault(pad[1], set()).add(net[2] if net else "")

# ---------------------------------------------------------------- A. topology, from the copper
def net(ref, pin):
    s = pads[ref][pin]
    assert len(s) == 1, (ref, pin, s)
    return next(iter(s))


topo = dict(
    J1_pin1=net("J1", "1"), J1_pin2=net("J1", "2"),
    F1=[net("F1", "1"), net("F1", "2")], D1=[net("D1", "1"), net("D1", "2")],
    R37=[net("R37", "1"), net("R37", "2")],
    MH3=sorted({n for s in pads["MH3"].values() for n in s}),
    pico_ground_pins=sorted({net("A1", p) for p in ("3", "8", "13", "18", "23", "28", "33", "38")}),
)
checks = {
    "J1 pin 2 is the board's GND": topo["J1_pin2"] == "GND",
    "J1 pin 1 goes to F1 and nowhere else first": topo["J1_pin1"] in topo["F1"] and topo["J1_pin1"] != "GND",
    "D1 follows F1 (same net on one pad each)": bool(set(topo["F1"]) & set(topo["D1"])),
    "R37 joins GND to the chassis net": set(topo["R37"]) == {"GND", "CHASSIS_E"},
    "MH3 is on the chassis net": topo["MH3"] == ["CHASSIS_E"],
    "every Pico ground pin is the board's GND": topo["pico_ground_pins"] == ["GND"],
}
# what else is on the chassis net and on J1's + net: nothing that could limit the current
on_chassis = sorted(r for r, ps in pads.items() if any("CHASSIS_E" in s for s in ps.values()))
on_j1_plus = sorted(r for r, ps in pads.items() if any(topo["J1_pin1"] in s for s in ps.values()))
print("A. topology from the board file")
for k, v in topo.items():
    print(f"   {k}: {v}")
for k, v in checks.items():
    print(f"   {'ok ' if v else 'NO '} {k}")
print("   parts on the chassis net:", on_chassis, "| parts on J1's + net:", on_j1_plus)

# ---------------------------------------------------------------- B. the loop
AWG20, AWG18, AWG28 = 0.0333, 0.0210, 0.213          # ohm per meter, copper at 20 C (wire tables)
loop_common = dict(
    feed_core_1p41m_20awg=1.41 * AWG20,              # the + core, now on J1 pin 2
    cabinet_wiring_x2_to_x4_18awg_2m=2.0 * AWG18,    # estimate of the +24 V run inside the cabinet
    j1_terminal_and_board_copper=0.005,              # estimate
)
path_r37 = dict(
    r37_0805_jumper=0.020,                           # a thick-film 0 ohm jumper is 50 mohm at most; 20 mohm typical (estimate)
    standoff_box_stud=0.005,                         # estimate
    pe_strap_1m_4mm2=0.0043,                         # 4 mm2 copper, 1 m
    cabinet_pe_bar_to_x2_8=0.010,                    # estimate
)
path_usb = dict(
    pico_ground_to_usb_shell=0.010,                  # estimate
    usb_cable_ground_1p5m=1.0 / (1.0 / (1.5 * AWG28) + 1.0 / (1.5 * 0.04)),   # 28 AWG ground wire beside a braid of about 40 mohm/m (estimate)
    pi_ground_wire_206_18awg_1m=1.0 * AWG18,
)
r_common = sum(loop_common.values())
r_a, r_b = sum(path_r37.values()), sum(path_usb.values())
r_par = r_a * r_b / (r_a + r_b)


def transient(r_loop, c_out, i_lim, v=24.0, esr=0.015, t_end=20e-3, dt=1e-6):
    """A supply that holds v up to i_lim, with c_out across its output, into r_loop from t = 0 (a live plug-in)."""
    vc, t, peak, q, i2t = v, 0.0, 0.0, 0.0, 0.0
    while t < t_end:
        i = vc / (r_loop + esr)
        i_supply = min(i_lim, max(0.0, (v - vc) / 0.02 + (i if vc >= v else 0.0)))
        vc += (i_supply - i) * dt / c_out
        vc = min(vc, v)
        peak = max(peak, i)
        i2t += i * i * dt
        t += dt
    return dict(peak_A=round(peak, 1), i2t_first_20ms_A2s=round(i2t, 2), v_at_20ms=round(vc, 2),
                steady_A=round(min(i_lim, v / r_loop), 1))


rows = []
for c_out in (1000e-6, 3000e-6):
    for i_lim in (11.0, 15.0):
        both = transient(r_common + r_par, c_out, i_lim)
        usb_only = transient(r_common + r_b, c_out, i_lim)
        share_r37 = r_b / (r_a + r_b)
        i_r37 = both["steady_A"] * share_r37
        rows.append(dict(c_out_uF=c_out * 1e6, i_lim_A=i_lim, with_r37=both, share_in_r37=round(share_r37, 3),
                         r37_steady_A=round(i_r37, 1), r37_steady_W=round(i_r37 ** 2 * path_r37["r37_0805_jumper"], 2),
                         r37_i2t_20ms=round(both["i2t_first_20ms_A2s"] * share_r37 ** 2, 2),
                         usb_steady_A_with_r37=round(both["steady_A"] * (1 - share_r37), 1),
                         after_r37_opens=usb_only,
                         usb_ground_W_after=round(usb_only["steady_A"] ** 2 * path_usb["usb_cable_ground_1p5m"], 1)))
print("\nB. the loop: common %.3f ohm, through R37 %.3f ohm, through USB %.3f ohm" % (r_common, r_a, r_b))
for r in rows:
    print(f"   C {r['c_out_uF']:.0f} uF, limit {r['i_lim_A']:.0f} A: peak {r['with_r37']['peak_A']} A, steady {r['with_r37']['steady_A']} A; "
          f"R37 carries {100*r['share_in_r37']:.0f} % = {r['r37_steady_A']} A ({r['r37_steady_W']} W in an 0805), "
          f"I2t in 20 ms {r['r37_i2t_20ms']} A2s; USB ground {r['usb_steady_A_with_r37']} A. "
          f"After R37 opens: {r['after_r37_opens']['steady_A']} A in the USB ground ({r['usb_ground_W_after']} W in the cable)")

ok = all(checks.values())
json.dump(dict(topology=topo, checks=checks, parts_on_chassis_net=on_chassis, parts_on_j1_plus_net=on_j1_plus,
               loop=dict(common=loop_common, through_r37=path_r37, through_usb=path_usb,
                         r_common=r_common, r_r37=r_a, r_usb=r_b),
               cases=rows, ratings=dict(r37_jumper_rated_A=2.0, usb_micro_b_contact_rated_A=1.8,
                                        note="typical ratings: a 0805 jumper 2 A; a micro-B ground contact 1.8 A")),
          open(os.path.join(OUT, "j1_reversed.json"), "w"), indent=1)
print("\ntopology as C1 says:", ok)
sys.exit(0 if ok else 1)
