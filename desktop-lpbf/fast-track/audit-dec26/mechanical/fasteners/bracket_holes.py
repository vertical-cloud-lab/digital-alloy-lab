"""Do the scan head's angle brackets (MK-09c) meet the taps in the plates they hold (MK-09a, MK-09f), and do they clear
the gussets? Read from the fab pack's hole tables only.
Usage: bracket_holes.py <fab/out/pieces.json>  ->  bracket_holes.json"""
import json, sys, pathlib
p = json.load(open(sys.argv[1])); p = p.get("pieces", p)
P = {x["pid"]: x for x in (p if isinstance(p, list) else p.values())}
H = lambda pid, hid: next(h for h in P[pid]["holes"] if h["id"] == hid)
c = P["MK-09c"]
# MK-09c: part y runs along leg A (the leg on the plate) from the face that lies on the cross-beam
along = sorted(pt[1] for pt in H("MK-09c", "A")["pts"])
leg = c["bbox"][3] - c["bbox"][2]
out = dict(bracket_holes_from_the_beam_face_mm=along, bracket_leg_on_the_plate_mm=round(leg, 2))
for pid in ("MK-09a", "MK-09f"):
    L = P[pid]["bbox"][1] - P[pid]["bbox"][0]
    taps = sorted(pt[0] for pt in H(pid, "B")["pts"])
    near = [t for t in taps if t < L / 2]
    far = sorted(L - t for t in taps if t > L / 2)
    out[pid] = dict(plate_length_mm=round(L, 2), taps_from_the_near_end_mm=near, taps_from_the_far_end_mm=[round(v, 2) for v in far],
                    miss_mm=[round(a - b, 2) for a, b in zip(along, near)])
# gussets: MK-09g at world y -100.6 and -15.0, 7.94 thick; the plate's near end is at world y -135.85
g = P["MK-09g"]; t = g["bbox"][3] - g["bbox"][2]
y_end = -135.85
for yg in (-100.6, -15.0):
    lo, hi = yg - t / 2, yg + t / 2
    ov = min(hi, y_end + leg) - max(lo, y_end)
    out[f"overlap_with_the_gusset_at_y_{yg}_mm"] = round(max(ov, 0.0), 2)
json.dump(out, open(pathlib.Path(__file__).with_suffix(".json"), "w"), indent=1)
print(json.dumps(out, indent=1))
