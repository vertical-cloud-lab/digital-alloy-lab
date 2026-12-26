#!/usr/bin/env python3
"""Print a short summary of what check_board.sh left in <work dir>/out.   check_summary.py <work dir>"""
import collections
import json
import sys

W = sys.argv[1]
d = json.load(open(f"{W}/out/drc.json"))
c = collections.Counter((v["severity"], v["type"]) for v in d.get("violations", []))
print("DRC: errors", sum(n for (s, _), n in c.items() if s == "error"),
      dict((t, n) for (s, t), n in c.items() if s == "error"),
      "| unconnected", len(d.get("unconnected_items", [])), "| parity", len(d.get("schematic_parity", [])),
      "| warnings", dict((t, n) for (s, t), n in c.items() if s != "error"))
for v in d.get("violations", []):
    if v["severity"] == "error":
        print("   ", v["type"], v["description"][:90], [(i["description"][:50], i.get("pos")) for i in v["items"]][:2])
for u in d.get("unconnected_items", [])[:20]:
    print("    unconnected:", [(i["description"][:60], i.get("pos")) for i in u["items"]])
for p in d.get("schematic_parity", [])[:20]:
    print("    parity:", p["description"][:120], [i["description"][:50] for i in p.get("items", [])][:2])
try:
    g = json.load(open(f"{W}/out/gerber_netlist.json"))
    print("Gerber netlist:", g["schematic_nets"], "nets,", g["schematic_pins"], "pins,", g["copper_groups_with_pads"],
          "copper groups | shorts", len(g["shorts"]), "| opens", len(g["opens"]), "| pins missing on the board",
          len(g["schematic_pins_missing_on_board"]), "| board net disagrees with copper",
          len(g["board_net_disagrees_with_copper"]), "| plated holes touching no copper",
          len(g["plated_holes_touching_no_copper"]))
    for k in ("shorts", "opens", "schematic_pins_missing_on_board", "board_net_disagrees_with_copper"):
        if g[k]:
            print("   ", k, json.dumps(g[k])[:900])
except Exception as e:
    print("Gerber netlist: FAILED", e, open(f"{W}/out/gerber_netlist.log").read()[-600:])
try:
    v = json.load(open(f"{W}/out/via_pad.json"))
    rows = [r for r in v["rows"] if not (r["pad"].startswith("U1.") and r["hole_to_pad"] == 0)]
    print("vias:", v["vias"], "| hole in or touching a pad (U1's locked ones apart):",
          sum(1 for r in rows if r["hole_to_pad"] <= 0), "| hole under 0.10 mm from a pad:",
          sum(1 for r in rows if r["hole_to_pad"] < 0.0999), "| under 0.15:",
          sum(1 for r in rows if r["hole_to_pad"] < 0.1499), "| under 0.20:",
          sum(1 for r in rows if r["hole_to_pad"] < 0.1999), "| closest %.3f" % min(r["hole_to_pad"] for r in rows))
except Exception as e:
    print("via distances: FAILED", e)
try:
    o = json.load(open(f"{W}/out/via_other_net.json"))["b"]
    print("vias beside another net's pad (ring within 0.30 mm):", o["via_pad_pairs"], o["by_distance"],
          "| other-net via pairs within 0.30 mm:", o["via_via_pairs"])
    b = list(json.load(open(f"{W}/out/vias_between_pads.json")).values())[0]
    near = [r for r in b if 0 <= r["ring_to_other_pad"] < 0.3]
    print("vias between a two-pad part's pads:", len(b), "| within 0.3 mm of the other pad:", len(near),
          [r["ref"] for r in near])
except Exception as e:
    print("via neighbors: FAILED", e)
try:
    t = json.load(open(f"{W}/out/jlc_table.json"))["boards"]["board"]
    bad = [k for k, r in t.items() if isinstance(r, dict) and r.get("meets_limit") is False]
    rec = [k for k, r in t.items() if isinstance(r, dict) and r.get("meets_recommended") is False]
    print("JLC's table, measured: rows under the limit:", bad or "none", "| under a recommended value:", rec or "none",
          "| vias within 0.35 mm of a pad opening (rules out 'Plugged'):", t["plugged_vias_note"]["vias_closer_than_0.35_mm_to_a_front_pad_opening"])
    k = json.load(open(f"{W}/out/jlc_drc.json"))["boards"]["board"]["by_rule"]
    cu = {n: v["count"] for n, v in k.items() if "JLC" in n and "silk" not in n.lower() and "text" not in n.lower()}
    si = {n.split(" | ")[0]: v["count"] for n, v in k.items() if "JLC" in n and ("silk" in n.lower() or "text" in n.lower())}
    print("JLC's limits by KiCad's rule engine: copper and drill hits", sum(cu.values()), cu or "", "| silkscreen hits (199 = 199 or more)", si)
except Exception as e:
    print("JLC limits: FAILED", e)
try:
    m = json.load(open(f"{W}/out/mounting_holes.json"))
    under = {h["ref"]: {k: len(v) for k, v in h["under_hardware"].items() if v} for h in m["holes"]}
    print("mounting holes: other-net tracks, pads or vias under hardware:", {k: v for k, v in under.items() if v} or "none",
          "| smallest gap to other copper", min(g["mm"] for h in m["holes"] for g in h["gap_to_other_copper"].values()), "mm")
    c = json.load(open(f"{W}/out/sharp_corners.json"))["board"]
    print("sharp track corners not covered by a via or pad:", c["sharp_corners"], c["per_layer"], "| segments on top of another:", c["segments_on_top_of_another"])
    r = json.load(open(f"{W}/out/refill_check.json"))
    print("pours: a refill changes", r["changed"], "of", r["zone_layers"], "| area before", r["area_before_mm2"], "after", r["area_after_mm2"], "mm2")
except Exception as e:
    print("mounting holes, corners, pours: FAILED", e)
try:
    print("against the reference:")
    for line in open(f"{W}/out/compare.log"):
        print("   ", line.rstrip()[:230])
except Exception:
    pass
