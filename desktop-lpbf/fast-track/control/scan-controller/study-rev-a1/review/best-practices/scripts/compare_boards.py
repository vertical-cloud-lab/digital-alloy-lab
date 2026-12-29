"""Compare two dumped boards: parts, positions, pads and nets (is round 2 the same circuit and placement as rev A?)."""
import json, sys, collections
a, b = (json.load(open(p)) for p in sys.argv[1:3])
A = {f["ref"]: f for f in a["footprints"]}; B = {f["ref"]: f for f in b["footprints"]}
print("parts only in A:", sorted(set(A) - set(B)), "only in B:", sorted(set(B) - set(A)))
moved, padnet, paddiff, attr = [], [], [], []
for r in sorted(set(A) & set(B)):
    fa, fb = A[r], B[r]
    if abs(fa["x"] - fb["x"]) > 1e-4 or abs(fa["y"] - fb["y"]) > 1e-4 or abs(fa["rot"] - fb["rot"]) > 1e-4 or fa["side"] != fb["side"]:
        moved.append((r, fa["x"], fa["y"], fa["rot"], fb["x"], fb["y"], fb["rot"]))
    if (fa["dnp"], fa["no_bom"], fa["no_pos"], fa["value"], fa["fpid"]) != (fb["dnp"], fb["no_bom"], fb["no_pos"], fb["value"], fb["fpid"]):
        attr.append((r, fa["value"], fb["value"], fa["fpid"], fb["fpid"], fa["dnp"], fb["dnp"]))
    pa = collections.defaultdict(list); pb = collections.defaultdict(list)
    for p in fa["pads"]: pa[p["num"]].append(p)
    for p in fb["pads"]: pb[p["num"]].append(p)
    for n in sorted(set(pa) | set(pb)):
        for x, y in zip(pa.get(n, []), pb.get(n, [])):
            if x["net"] != y["net"]: padnet.append((r, n, x["net"], y["net"]))
            d = {k: (x[k], y[k]) for k in ("x", "y", "sx", "sy", "drill", "layers", "shape") if x[k] != y[k]}
            if d: paddiff.append((r, n, d))
        if len(pa.get(n, [])) != len(pb.get(n, [])): paddiff.append((r, n, "pad count differs"))
print("moved or turned:", moved); print("value/footprint/DNP differences:", attr); print("pad net differences:", padnet)
print("pad geometry differences:")
for x in paddiff: print("  ", x)
na = collections.Counter(p["net"] for f in a["footprints"] for p in f["pads"]); nb = collections.Counter(p["net"] for f in b["footprints"] for p in f["pads"])
print("nets:", len(na), len(nb), "net pin counts equal:", na == nb)
print("vias:", len(a["vias"]), len(b["vias"]), "tracks:", len(a["tracks"]), len(b["tracks"]))
ta = {t["text"] for t in a["drawings"] if t.get("text")}; tb = {t["text"] for t in b["drawings"] if t.get("text")}
print("text only in A:", ta - tb, "only in B:", tb - ta)
