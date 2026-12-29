"""Do the made pieces' hole tables meet each other? For the pieces whose drawing frame is the machine's own
("part (x, y) = world (x, y)" in fab/out/pieces.json), every hole along z is put in one list; a hole whose nearest hole in
another piece is between 0.3 and 8 mm away is printed as a near miss (a mate is within 0.3 mm).
Usage: mates.py <fab/out/pieces.json> [bed]  ->  mates.json   (bed: d40 pieces MK-03, MK-11*, MK-16; t3 pieces MK-24..MK-30)"""
import json, math, sys, pathlib
p = json.load(open(sys.argv[1])); p = p.get("pieces", p)
L = p if isinstance(p, list) else list(p.values())
D40 = {"MK-03", "MK-11a", "MK-11b", "MK-16", "MK-04", "MK-05"}
T3 = {"MK-24", "MK-25", "MK-26", "MK-27a", "MK-27b", "MK-27c", "MK-27d", "MK-29a", "MK-29b", "MK-29c", "MK-30"}
SKIP = {"MK-01c", "MK-13", "MK-14", "MK-12b"}            # the cube variant (FT-1V)
out = {}
for bed, mine, other in (("d40", D40, T3), ("t3", T3, D40)):
    H = []
    for x in L:
        pos = x.get("pos") or ""
        if x["pid"] in SKIP or x["pid"] in other or not pos.startswith("part (x, y) = world"):
            continue
        for h in x.get("holes", []):
            if (h.get("axis") or "")[-1:] != "z":
                continue
            for pt in h["pts"]:
                H.append((x["pid"], h["id"], h["size"], h["kind"], round(pt[0], 3), round(pt[1], 3), h["callout"][:70]))
    near, mated, alone, pairs = [], 0, 0, {}
    for a in H:
        best = None
        for b in H:
            if b[0] == a[0]:
                continue
            d = math.hypot(a[4] - b[4], a[5] - b[5])
            if best is None or d < best[0]:
                best = (d, b)
        if best is None or best[0] > 8.0:
            alone += 1
        elif best[0] <= 0.3:
            mated += 1
            k = " <-> ".join(sorted([a[0] + " " + a[1] + " (" + a[2] + " " + a[3] + ")", best[1][0] + " " + best[1][1] + " (" + best[1][2] + " " + best[1][3] + ")"]))
            pairs[k] = pairs.get(k, 0) + 1
        else:
            near.append(dict(piece=a[0], hole=a[1], size=a[2], kind=a[3], at=[a[4], a[5]], what=a[6],
                             nearest_piece=best[1][0], nearest_hole=best[1][1], nearest_size=best[1][2], nearest_at=[best[1][4], best[1][5]],
                             off_mm=round(best[0], 2)))
    out[bed] = dict(pieces=sorted({h[0] for h in H}), holes=len(H), mated=mated, no_neighbor_within_8_mm=alone,
                    mated_pairs={k: v // 2 if v % 2 == 0 else v for k, v in sorted(pairs.items())}, near_misses=near)
json.dump(out, open(pathlib.Path(__file__).with_suffix(".json"), "w"), indent=1)
for bed, r in out.items():
    print(bed, r["pieces"]); print("  holes", r["holes"], "mated", r["mated"], "alone", r["no_neighbor_within_8_mm"], "near misses", len(r["near_misses"]))
    for k, v in r["mated_pairs"].items():
        print("    mated", v, k)
    for n in r["near_misses"]:
        print("   ", n["piece"], n["hole"], n["size"], n["kind"], n["at"], "<->", n["nearest_piece"], n["nearest_hole"], n["nearest_size"], n["nearest_at"], "off", n["off_mm"], "|", n["what"][:60])
