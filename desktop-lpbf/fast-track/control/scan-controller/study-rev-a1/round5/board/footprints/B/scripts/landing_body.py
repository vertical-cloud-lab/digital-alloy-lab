"""Where do the BODY (layer 99) and LEAD (layer 100) shapes of the JLCPCB library footprint land on the board when
the library origin is put at the CPL position with the CPL rotation? Compared with the board pads' extents.
Usage: python3 -I landing_body.py <board.json> <cpl.csv> <cache> REF..."""
import csv, json, math, os, re, sys
U = 0.254
board = json.load(open(sys.argv[1]))["parts"]
cpl = {r["Designator"]: r for r in csv.DictReader(open(sys.argv[2]))}
cache = sys.argv[3]

def pts_of(s):
    f = s.split("~")
    if f[0] == "SOLIDREGION":
        nums = [float(v) for v in re.findall(r"-?\d+\.?\d*(?:e-?\d+)?", f[3])]
        return f[1], [(nums[i], nums[i + 1]) for i in range(0, len(nums) - 1, 2)]
    return None, []

for ref in sys.argv[4:]:
    p = board[ref]; c = p["fields"]["LCSC"]; r = cpl[ref]
    j = json.load(open(os.path.join(cache, "easyeda_%s.json" % c)))
    ds = j["result"]["packageDetail"]["dataStr"]
    ox, oy = float(ds["head"]["x"]), float(ds["head"]["y"])
    th = math.radians(float(r["Rotation"])); cx = float(r["Mid X"].replace("mm", "")); cy = -float(r["Mid Y"].replace("mm", ""))
    rot = -math.radians(p["rot"])  # to express results in the board footprint's own frame
    def to_fp(ex, ey):
        x = cx + ex * math.cos(th) + ey * math.sin(th); y = cy - ex * math.sin(th) + ey * math.cos(th)
        dx, dy = x - p["x"], y - p["y"]
        # inverse of KiCad local->board: bx = lx cos + ly sin ; by = -lx sin + ly cos  (th_fp = p.rot)
        t = math.radians(p["rot"])
        lx = dx * math.cos(t) - dy * math.sin(t); ly = dx * math.sin(t) + dy * math.cos(t)
        return lx, ly
    print("== %s %s (%s) board rot %.0f, CPL rot %s; all numbers below in the board footprint's own frame, mm" % (ref, c, ds["head"].get("c_para", {}).get("package", ""), p["rot"], r["Rotation"]))
    for s in ds["shape"]:
        lay, pts = pts_of(s)
        if lay in ("99", "100") and pts:
            q = [to_fp((x - ox) * U, (y - oy) * U) for x, y in pts]
            xs = [a for a, b in q]; ys = [b for a, b in q]
            print("   lib %s x[%.2f .. %.2f] y[%.2f .. %.2f]  center (%.2f, %.2f)" % ("BODY" if lay == "99" else "lead", min(xs), max(xs), min(ys), max(ys), (min(xs)+max(xs))/2, (min(ys)+max(ys))/2))
    for pd in sorted(p["pads"], key=lambda q: q["num"]):
        print("   board pad %-2s x[%.2f .. %.2f] y[%.2f .. %.2f] (%s)" % (pd["num"], pd["lx"] - pd["sx"]/2, pd["lx"] + pd["sx"]/2, pd["ly"] - pd["sy"]/2, pd["ly"] + pd["sy"]/2, pd.get("shape")))
