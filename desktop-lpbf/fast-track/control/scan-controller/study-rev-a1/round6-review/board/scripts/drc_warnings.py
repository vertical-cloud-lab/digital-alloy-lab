"""KiCad's 22 rule-check warnings on round 6, one by one, and the same list for round 4 (my own code; it only reads
the two JSON reports that kicad-cli wrote for scratch copies of the boards).

    python3 -I drc_warnings.py DRC_ROUND6.json DRC_ROUND4.json
"""
import json
import sys


def rows(path):
    d = json.load(open(path))
    out = []
    for v in d.get("violations", []):
        items = v.get("items", [])
        pos = items[0].get("pos", {}) if items else {}
        out.append((v.get("type"), v.get("severity"), round(pos.get("x", 0.0), 2), round(pos.get("y", 0.0), 2),
                    v.get("description", ""), " | ".join(i.get("description", "") for i in items)))
    return sorted(out), d


r6, d6 = rows(sys.argv[1])
r4, d4 = rows(sys.argv[2])
print(f"round 6: {len(r6)} warnings or errors, {len(d6.get('unconnected_items', []))} unconnected, {len(d6.get('schematic_parity', []))} schematic differences")
print(f"round 4: {len(r4)} warnings or errors, {len(d4.get('unconnected_items', []))} unconnected, {len(d4.get('schematic_parity', []))} schematic differences")
key6 = [(t, x, y) for t, s, x, y, _, _ in r6]
key4 = [(t, x, y) for t, s, x, y, _, _ in r4]
print("same type at the same place in both rounds:", len(set(key6) & set(key4)), "of", len(key6))
print("only in round 6:", sorted(set(key6) - set(key4)))
print("only in round 4:", sorted(set(key4) - set(key6)))
print()
for t, s, x, y, desc, items in r6:
    print(f"{s:8} {t:20} ({x:7.2f}, {y:6.2f})  {items[:150]}")
