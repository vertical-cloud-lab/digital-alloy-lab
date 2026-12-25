#!/usr/bin/env python3
"""Does JLC's library body sit where our footprint's body is drawn, or on the other side of the pads?

    python3 body_side.py r2.json scan-controller-bom.csv scan-controller-cpl.csv <dir with EasyEDA JSON> out_dir

For parts whose pad pattern looks the same after a half turn (a row of connector pins, a SIP module), landing on the
pads cannot tell which way the body faces. JLC's library draws the body on its "component shape" layer (99). This
script places that outline from the CPL row and compares it with our footprint's F.Fab outline (the courtyard when
there is none): the offset between the two centers, how much of JLC's body our outline covers, and whether the two
bodies lie on the same side of the pads. A body on the opposite side would mean the part is turned 180 degrees
relative to our courtyard.
"""
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import landing as LD  # noqa: E402


def lib_body(path):
    d = json.load(open(path))["result"]["packageDetail"]["dataStr"]
    ox, oy = float(d["head"]["x"]), float(d["head"]["y"])
    xs, ys = [], []
    for s in d["shape"]:
        f = s.split("~")
        if f[0] != "SOLIDREGION" or f[1] != "99":
            continue
        for cmd, body in re.findall(r"([MLAZ])([^MLAZ]*)", f[3]):
            v = [float(t) for t in re.findall(r"-?\d+\.?\d*(?:e-?\d+)?", body)]
            if cmd in "ML" and len(v) >= 2:
                for i in range(0, len(v) - 1, 2):
                    xs.append((v[i] - ox) * LD.U)
                    ys.append(-(v[i + 1] - oy) * LD.U)
            elif cmd == "A" and len(v) >= 7:
                xs.append((v[5] - ox) * LD.U)
                ys.append(-(v[6] - oy) * LD.U)
    return (min(xs), min(ys), max(xs), max(ys)) if xs else None


def our_body(fp):
    for layer in ("F.Fab", "F.Courtyard"):
        xs, ys = [], []
        for g in fp["graphics"]:
            if g["layer"] != layer or g["cls"] != "PCB_SHAPE":
                continue
            if g.get("poly"):
                xs += [q[0] for q in g["poly"]]
                ys += [-q[1] for q in g["poly"]]
            elif g["shape"] == 3:
                r = ((g["end"][0] - g["start"][0]) ** 2 + (g["end"][1] - g["start"][1]) ** 2) ** 0.5
                xs += [g["start"][0] - r, g["start"][0] + r]
                ys += [-g["start"][1] - r, -g["start"][1] + r]
            else:
                xs += [g["start"][0], g["end"][0]]
                ys += [-g["start"][1], -g["end"][1]]
        if xs:
            return (min(xs), min(ys), max(xs), max(ys)), layer
    return None, ""


def main():
    board = json.load(open(sys.argv[1]))
    lib_dir, out = Path(sys.argv[4]), Path(sys.argv[5])
    out.mkdir(parents=True, exist_ok=True)
    fps = {f["ref"]: f for f in board["footprints"]}
    lcsc = {}
    for r in csv.DictReader(open(sys.argv[2])):
        for ref in r["Designator"].replace(" ", "").split(","):
            lcsc[ref] = r["LCSC Part #"].strip()
    rows = []
    for r in csv.DictReader(open(sys.argv[3])):
        ref = r["Designator"]
        x, y, deg = float(r["Mid X"].replace("mm", "")), float(r["Mid Y"].replace("mm", "")), float(r["Rotation"])
        fp = fps[ref]
        lb = lib_body(lib_dir / f"{lcsc[ref]}.json")
        ob, layer = our_body(fp)
        if not lb or not ob:
            rows.append({"ref": ref, "lcsc": lcsc[ref], "verdict": "no body outline to compare"})
            continue
        pb = LD.place_box(lb, x, y, deg)
        cu = [p for p in fp["pads"] if p["num"] and (p["drill"][0] > 0 or "F.Cu" in p["layers"])]
        px = sum(p["pos"][0] for p in cu) / len(cu)
        py = sum(-p["pos"][1] for p in cu) / len(cu)
        lc = ((pb[0] + pb[2]) / 2, (pb[1] + pb[3]) / 2)
        oc = ((ob[0] + ob[2]) / 2, (ob[1] + ob[3]) / 2)
        lv, ov = (lc[0] - px, lc[1] - py), (oc[0] - px, oc[1] - py)
        dot = lv[0] * ov[0] + lv[1] * ov[1]
        ll, ol = (lv[0] ** 2 + lv[1] ** 2) ** 0.5, (ov[0] ** 2 + ov[1] ** 2) ** 0.5
        iw, ih = min(pb[2], ob[2]) - max(pb[0], ob[0]), min(pb[3], ob[3]) - max(pb[1], ob[1])
        cover = max(iw, 0) * max(ih, 0) / ((pb[2] - pb[0]) * (pb[3] - pb[1]))
        over = max(ob[0] - pb[0], pb[2] - ob[2], ob[1] - pb[1], pb[3] - ob[3], 0)
        if ll > 0.3 and ol > 0.3:
            verdict = "same side of the pads" if dot > 0 else "OPPOSITE side of the pads"
        elif ll > 0.3 or ol > 0.3:
            verdict = "one body is centered on the pads, the other is not"
        else:
            verdict = "both centered on the pads"
        rows.append({"ref": ref, "lcsc": lcsc[ref], "our_outline": layer, "jlc_body_mm": f"{pb[2] - pb[0]:.2f} x {pb[3] - pb[1]:.2f}",
                     "our_body_mm": f"{ob[2] - ob[0]:.2f} x {ob[3] - ob[1]:.2f}", "center_offset_mm": round(((lc[0] - oc[0]) ** 2 + (lc[1] - oc[1]) ** 2) ** 0.5, 3),
                     "jlc_body_from_pads_mm": f"{lv[0]:+.2f}, {lv[1]:+.2f}", "our_body_from_pads_mm": f"{ov[0]:+.2f}, {ov[1]:+.2f}",
                     "jlc_body_covered_by_ours": round(cover, 2), "jlc_body_past_ours_mm": round(over, 2), "verdict": verdict})
    fields = ["ref", "lcsc", "our_outline", "jlc_body_mm", "our_body_mm", "center_offset_mm", "jlc_body_from_pads_mm", "our_body_from_pads_mm",
              "jlc_body_covered_by_ours", "jlc_body_past_ours_mm", "verdict"]
    with open(out / "body_side.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    import collections
    print(collections.Counter(r["verdict"] for r in rows))
    for r in rows:
        if r["verdict"].startswith("OPPOSITE") or r["verdict"].startswith("one body") or r["verdict"].startswith("no body"):
            print("  ", r)
    print("largest center offsets:")
    for r in sorted((r for r in rows if "center_offset_mm" in r), key=lambda r: -r["center_offset_mm"])[:14]:
        print("  ", r["ref"], r["center_offset_mm"], "JLC", r["jlc_body_mm"], "ours", r["our_body_mm"], "| JLC from pads", r["jlc_body_from_pads_mm"],
              "| ours", r["our_body_from_pads_mm"], "| past ours", r["jlc_body_past_ours_mm"], "|", r["verdict"])


if __name__ == "__main__":
    main()
