#!/usr/bin/env python3
"""One row per fitted part: does JLC's library part, placed from the CPL row, put each pin on the right pad, and does
the data sheet's pin table agree with the net on that pad?

    python3 check_parts.py r2.json bom.csv cpl.csv <EasyEDA dir> sch_pins.json bom_lines.json F_Mask.gts F_Paste.gtp out_dir

Inputs: the board dump (dump_board.py), the released BOM and CPL, JLC's library records (fetch_lib.py), pin functions
and nets from a schematic netlist exported with kicad-cli, the data sheet link of each LCSC number, and the round 2
solder mask and paste Gerbers. Checks, each independent of the others:

1. landing   JLC's library pads, placed from the CPL row, on our pads of the same number (landing.py's functions).
2. function  where JLC's library names a polarity (K/A, +/-), which of our pads its cathode or plus pad lands on.
3. pins      the data sheet's pin table (datasheet_pins.py) against the schematic symbol's pin name on that number
             and the net on that pad: ground pins on a ground net, supply pins on a supply net, no input left
             unconnected, and no net driven by two push-pull outputs.
4. silk      the board's silkscreen pin-1 or polarity mark is at pad 1 (K, +) and is not all within 0.15 mm of a pad.
5. gerber    JLC's pads, placed from the CPL row, against the pad openings flashed in the round 2 solder mask and
             paste Gerbers (positions only: these Gerbers carry no pad attributes), so the CPL is checked against
             the order files and not only against the .kicad_pcb.
"""
import collections
import csv
import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import datasheet_pins as DS  # noqa: E402
import landing as LD  # noqa: E402

GROUNDS = {"GND", "GND_H", "GND_L", "0V_F"}
# parts with no pin table: what was compared with the maker's drawing instead (details in REPORT.md)
NOTES = {
    "J1": "agrees: maker's drawing gives 5.08 mm pitch and a 1.6 mm hole",
    "J3": "agrees: maker's drawing gives 3.81 mm pitch and a 1.4 mm hole",
    "J4": "agrees: maker's drawing gives 3.81 mm pitch and a 1.4 mm hole",
    "J2": "agrees: maker's layout gives 2.77 x 2.84 mm, 1.0 mm holes, 47.04 mm between 3.2 mm mounting holes",
    "J9": "agrees: 2.54 mm pitch, 0.64 mm square pin in a 1.0 mm hole; no polarity",
    "JP1": "agrees: 2.54 mm pitch, 0.64 mm square pin in a 1.0 mm hole; no polarity",
    "JP2": "agrees: 2.54 mm pitch, 0.64 mm square pin in a 1.0 mm hole; no polarity",
    "SW2": "agrees: maker's circuit joins A-B and C-D; our pads 1,1 (top row) and 2,2 (bottom row) match",
    "L1": "agrees: maker's land pattern (two 1.7 x 5.7 mm pads, 2.8 mm apart) is the board's; no polarity",
}

# Data sheets read from somewhere other than the link in LCSC's record.
DS_URL = {
    "C41407547": "https://datasheets.raspberrypi.com/pico/pico-2-datasheet.pdf",  # LCSC links a 6-page brief
    # LCSC's link for the inductor returns a web page, not a PDF; this is a public copy of Sunlord's series sheet
    "C83451": "https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/196/SWPA6045-Series.pdf",
}


def is_supply(net):
    return net.startswith("+") or net == "VSYS"


def norm(s):
    return re.sub(r"[~{}_ ]", "", s or "").upper()


def same_name(ds_name, func):
    a, b = norm(ds_name), norm(func)
    if not b:
        return None
    if a == b:
        return True
    if re.fullmatch(r"GP\d+", a) and re.match(r"GPIO%s(ADC\d)?$" % a[2:], b):
        return True
    alts = {norm(x) for x in DS.SAME.get(ds_name.upper(), set())} | {norm(x) for x in DS.SAME.get(ds_name, set())}
    return b in alts


def gerber_flashes(path):
    """Centers of every flashed aperture (D03) in a Gerber; x right, y up, mm. KiCad plots at the board's coordinates
    with y negated, the same frame as the CPL."""
    out = []
    x = y = 0.0
    for line in open(path, encoding="utf-8", errors="replace"):
        m = re.fullmatch(r"(?:X(-?\d+))?(?:Y(-?\d+))?D0([123])\*", line.strip())
        if not m:
            continue
        if m.group(1):
            x = int(m.group(1)) / 1e6
        if m.group(2):
            y = int(m.group(2)) / 1e6
        if m.group(3) == "3":
            out.append((x, y))
    return out


def kind_of(ref, fpid, value):
    if ref.startswith("A"):
        return "module"
    if ref.startswith("PS"):
        return "DC-DC module"
    if ref.startswith("U"):
        return "IC"
    if ref.startswith("Q"):
        return "transistor"
    if ref.startswith("D"):
        if "LED" in fpid:
            return "LED"
        return "TVS array" if "SOT-23" in fpid else "diode"
    if ref == "C1":
        return "polarized capacitor"
    if ref.startswith("J") or ref.startswith("JP"):
        return "connector"
    if ref.startswith("SW"):
        return "switch"
    return "two-pad, no polarity"


def silk_check(fp, pads_all):
    """Where the footprint's silkscreen mark is: ('pad 1' | 'pad N' | 'none', fraction of the mark clear of pads)."""
    silk = [g for g in fp["graphics"] if g["layer"] == "F.Silkscreen" and g["cls"] == "PCB_SHAPE"]
    pads = [p for p in fp["pads"] if p["num"] != ""]
    if not silk or not pads:
        return "none", None

    def nearest(pt):
        return min(pads, key=lambda p: math.hypot(p["pos"][0] - pt[0], p["pos"][1] - pt[1]))["num"]

    def clear(pt):
        for b in pads_all:
            dx = max(b[0] - pt[0], 0, pt[0] - b[2])
            dy = max(b[1] - pt[1], 0, pt[1] - b[3])
            if math.hypot(dx, dy) < 0.15:
                return False
        return True

    polys = [g for g in silk if g.get("poly")]
    if polys:
        g = polys[0]
        cx = sum(q[0] for q in g["poly"]) / len(g["poly"])
        cy = sum(q[1] for q in g["poly"]) / len(g["poly"])
        pts = [(cx, cy)] + [tuple(q) for q in g["poly"]] + [((q[0] + cx) / 2, (q[1] + cy) / 2) for q in g["poly"]]
        return "pad " + nearest((cx, cy)), sum(clear(p) for p in pts) / len(pts)
    arcs = [g for g in silk if g["shape"] == 2]
    if arcs and "DIP" in fp["fpid"]:
        g = arcs[0]
        mid = ((g["start"][0] + g["end"][0]) / 2, (g["start"][1] + g["end"][1]) / 2)
        n = nearest(mid)
        last = max(pads, key=lambda p: int(p["num"]) if p["num"].isdigit() else -1)["num"]
        return ("pad 1 end (notch)" if n in ("1", last) else "pad " + n), 1.0
    if len({p["num"] for p in pads}) == 2 and fp["fpid"].split(":")[0] in ("Diode_SMD", "LED_SMD", "Capacitor_SMD"):
        p1 = [p for p in pads if p["num"] == "1"][0]["pos"]
        p2 = [p for p in pads if p["num"] == "2"][0]["pos"]
        ax = (p1[0] - p2[0], p1[1] - p2[1])
        n = math.hypot(*ax)
        ax = (ax[0] / n, ax[1] / n)
        mid = ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2)
        proj = [((q[0] - mid[0]) * ax[0] + (q[1] - mid[1]) * ax[1]) for g in silk for q in (g["start"], g["end"])]
        to1, to2 = max(proj), -min(proj)
        if to1 - to2 > 0.3:
            return "pad 1 (closed end)", 1.0
        if to2 - to1 > 0.3:
            return "pad 2 (closed end)", 1.0
        return "none", None
    short = [g for g in silk if g["shape"] == 0 and math.hypot(g["start"][0] - g["end"][0], g["start"][1] - g["end"][1]) < 0.9]
    ends = collections.Counter((round(q[0], 2), round(q[1], 2)) for g in short for q in (g["start"], g["end"]))
    tri = [q for q, n in ends.items() if n == 2]
    if len(tri) == 3:  # an arrow drawn as three lines
        c3 = (sum(q[0] for q in tri) / 3, sum(q[1] for q in tri) / 3)
        return "pad " + nearest(c3) + " (arrow)", 1.0 if clear(c3) else 0.0
    if "PinHeader" in fp["fpid"]:
        # KiCad's header footprints box every pin except pin 1, which gets an open corner
        lens = {p["num"]: sum(math.hypot(g["start"][0] - g["end"][0], g["start"][1] - g["end"][1]) for g in silk
                              if min(math.hypot(p["pos"][0] - q[0], p["pos"][1] - q[1]) for q in (g["start"], g["end"])) < 2.0
                              and max(math.hypot(p["pos"][0] - q[0], p["pos"][1] - q[1]) for q in (g["start"], g["end"])) < 2.0)
                for p in pads}
        return ("pad 1 (open corner)" if lens.get("1", 9) < lens.get("2", 0) else "unclear"), 1.0
    diag = [g for g in silk if g["shape"] == 0 and abs(g["start"][0] - g["end"][0]) > 0.3 and abs(g["start"][1] - g["end"][1]) > 0.3]
    if diag:
        g = min(diag, key=lambda g: math.hypot(g["start"][0] - g["end"][0], g["start"][1] - g["end"][1]))
        mid = ((g["start"][0] + g["end"][0]) / 2, (g["start"][1] + g["end"][1]) / 2)
        return "pad " + nearest(mid) + " (corner)", 1.0
    return "none", None


def main():
    board = json.load(open(sys.argv[1]))
    bom = {}
    for r in csv.DictReader(open(sys.argv[2], newline="")):
        for ref in r["Designator"].split(","):
            bom[ref.strip()] = r
    cpl = {r["Designator"]: r for r in csv.DictReader(open(sys.argv[3], newline=""))}
    lib_dir = Path(sys.argv[4])
    sch = json.load(open(sys.argv[5]))
    urls = {e["lcsc"]: (e.get("lcsc_ds") or e.get("jlc_ds") or "") for e in json.load(open(sys.argv[6]))}
    mpn = {e["lcsc"]: (e.get("jlc_mpn") or e.get("lcsc_mpn") or "", e.get("jlc_brand") or "") for e in json.load(open(sys.argv[6]))}
    mask = gerber_flashes(sys.argv[7])
    paste = gerber_flashes(sys.argv[8])
    out_dir = Path(sys.argv[9])
    fps = {f["ref"]: f for f in board["footprints"]}
    pads_all = [(p["bbox"][0], p["bbox"][1], p["bbox"][2], p["bbox"][3]) for f in board["footprints"] for p in f["pads"]
                if "F.Cu" in p["layers"] or "*.Cu" in p["layers"] or p["drill"][0] > 0]

    # which nets have more than one push-pull output on them (data sheet kinds)
    drivers = collections.defaultdict(list)
    for ref, b in bom.items():
        t = DS.PINS.get(b["LCSC Part #"])
        if not t:
            continue
        for num, (name, kind) in t["pins"].items():
            net = sch["pins"].get(ref, {}).get(num, {}).get("net", "")
            if kind == "out" and net and not net.startswith("unconnected"):
                drivers[net].append(f"{ref}.{num}({name})")
    conflicts = {n: d for n, d in drivers.items() if len(d) > 1}

    rows = []
    for ref in sorted(cpl, key=lambda s: (re.match(r"[A-Z]+", s).group(), int(re.search(r"\d+", s).group()))):
        r, b, fp = cpl[ref], bom[ref], fps[ref]
        x, y, deg = float(r["Mid X"].replace("mm", "")), float(r["Mid Y"].replace("mm", "")), float(r["Rotation"])
        lcsc = b["LCSC Part #"]
        lib = LD.lib_part(lib_dir / f"{lcsc}.json")
        ours = [{"num": p["num"], "x": p["pos"][0], "y": -p["pos"][1], "net": p["net"], "drill": p["drill"][0],
                 "box": (p["bbox"][0], -p["bbox"][3], p["bbox"][2], -p["bbox"][1])} for p in fp["pads"]
                if p["num"] != "" or p["drill"][0] > 0]
        res = LD.land(lib, ours, x, y, deg)
        anyn = LD.land(lib, ours, x, y, deg, by_number=False)
        kind = kind_of(ref, fp["fpid"], b["Comment"])
        row = {"ref": ref, "value": b["Comment"], "lcsc": lcsc, "maker_part": mpn[lcsc][0], "maker": mpn[lcsc][1],
               "kicad_footprint": fp["fpid"].split(":")[-1], "jlc_package": lib["package"], "class": kind,
               "board_rot": int(fp["rot"] % 360), "cpl_rot": int(deg), "cpl_minus_board": int((deg - fp["rot"]) % 360)}
        nums_equal = {p["num"] for p in lib["pads"]} == {o["num"] for o in ours if o["num"] != ""}
        cov = min(q["cover"] for q in res)
        cov_any = min(q["cover"] for q in anyn)
        th = [q for q in res if q.get("lib_hole", 0) > 0 and q["off"] is not None]
        offs = [q["off"] for q in res if q["off"] is not None]
        row["least_cover_by_number"] = round(cov, 2)
        row["least_cover_any_number"] = round(cov_any, 2)
        row["worst_center_offset_mm"] = round(max(offs), 3) if offs else ""
        if th:
            row["tht_hole_offset_mm"] = round(max(q["off"] for q in th), 3)
            row["jlc_hole_mm"] = "/".join(sorted({"%.2f" % q["lib_hole"] for q in th}))
            row["our_hole_mm"] = "/".join(sorted({"%.2f" % q["our_hole"] for q in th}))
        # where JLC's pad 1 lands (any number), and JLC's cathode / plus pad if its symbol names one
        p1 = [q for q in anyn if q["num"] == "1"]
        row["jlc_pin1_lands_on"] = f'{p1[0]["our_num"]} ({p1[0]["our_net"]})' if p1 and p1[0]["off"] is not None else ""
        pol = {n: nm for n, nm in lib["sym"].items() if nm.upper() in ("K", "C", "-", "A", "+")}
        if len(lib["pads"]) == 2 and len(pol) == 2:
            kn = [n for n, nm in pol.items() if nm.upper() in ("K", "C", "-")]
            if kn:
                q = [q for q in anyn if q["num"] == kn[0]][0]
                row["jlc_cathode_or_minus_lands_on"] = f'{q["our_num"]} ({q["our_net"]})'
        # landing verdict
        if th and row["tht_hole_offset_mm"] <= 0.15:
            landing = "lands (holes)"
        elif cov >= 0.5:
            landing = "lands"
        elif cov_any >= 0.5:
            landing = "lands; JLC numbers its pads differently"
        else:
            landing = "DOES NOT LAND"
        row["landing"] = landing
        # the order files' own openings: every JLC pad should sit on a mask opening, SMD pads also on a paste aperture
        wm = wp = 0.0
        for q, p in zip(anyn, lib["pads"]):
            wm = max(wm, min(math.hypot(g[0] - q["at"][0], g[1] - q["at"][1]) for g in mask))
            if p["hole_d"] == 0 and not (ref == "A1" and p["num"] in ("41", "42", "43")):
                wp = max(wp, min(math.hypot(g[0] - q["at"][0], g[1] - q["at"][1]) for g in paste))
        row["gerber_mask_opening_offset_mm"] = round(wm, 3)
        row["gerber_paste_aperture_offset_mm"] = round(wp, 3)
        # data sheet pins
        t = DS.PINS.get(lcsc)
        sp = sch["pins"].get(ref, {})
        if t:
            notes, detail = [], []
            for num, (name, k) in sorted(t["pins"].items(), key=lambda kv: int(kv[0])):
                s = sp.get(num)
                if s is None:
                    notes.append(f"pin {num} ({name}) not on the board")
                    continue
                net, func = s["net"], s["func"]
                detail.append(f"{num} {name}={net}")
                nm = same_name(name, func)
                if nm is False:
                    notes.append(f"pin {num}: data sheet {name}, symbol {func}")
                if k == "gnd" and net not in GROUNDS:
                    notes.append(f"pin {num} {name} on {net}")
                if k == "pwr" and not is_supply(net):
                    notes.append(f"pin {num} {name} on {net}")
                if k == "in" and net.startswith("unconnected"):
                    notes.append(f"input pin {num} {name} unconnected")
                if k == "out" and net in conflicts:
                    notes.append(f"output pin {num} {name} shares {net} with {conflicts[net]}")
            row["datasheet_pins"] = "; ".join(detail) if len(detail) <= 16 else "; ".join(detail[:16]) + "; ..."
            row["datasheet_check"] = "agrees" if not notes else "CHECK: " + "; ".join(notes)
            row["datasheet_where"] = t["where"]
        else:
            row["datasheet_check"] = NOTES.get(ref) or ("no pin table needed" if kind == "two-pad, no polarity" else "see report")
        # silkscreen mark
        mark, clear = silk_check(fp, pads_all)
        row["silk_mark_at"] = mark
        row["silk_mark_clear_fraction"] = "" if clear is None else round(clear, 2)
        row["datasheet_url"] = DS_URL.get(lcsc) or urls.get(lcsc, "")
        rows.append(row)
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "parts_check.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    json.dump({"rows": rows, "output_conflicts": conflicts}, open(out_dir / "parts_check.json", "w"), indent=1)
    c = collections.Counter
    print(len(rows), "parts")
    print("landing:", dict(c(r["landing"] for r in rows)))
    print("data sheet:", dict(c(r["datasheet_check"].split(":")[0] for r in rows)))
    print("worst JLC pad to Gerber mask opening center: %.3f mm (%s); to paste aperture center: %.3f mm (%s)" % (
        max(r["gerber_mask_opening_offset_mm"] for r in rows), max(rows, key=lambda r: r["gerber_mask_opening_offset_mm"])["ref"],
        max(r["gerber_paste_aperture_offset_mm"] for r in rows), max(rows, key=lambda r: r["gerber_paste_aperture_offset_mm"])["ref"]))
    for r in rows:
        if r["gerber_mask_opening_offset_mm"] > 0.3 or r["gerber_paste_aperture_offset_mm"] > 0.3:
            print("   gerber offsets", r["ref"], r["gerber_mask_opening_offset_mm"], r["gerber_paste_aperture_offset_mm"])
    print("silk mark by class:", dict(c((r["class"], r["silk_mark_at"]) for r in rows)))
    print("output conflicts:", conflicts)
    for r in rows:
        if r["datasheet_check"].startswith("CHECK"):
            print("  ", r["ref"], r["datasheet_check"])
    for r in rows:
        if r["class"] not in ("two-pad, no polarity",) and (r["silk_mark_clear_fraction"] != "" and r["silk_mark_clear_fraction"] < 0.5):
            print("   silk mark mostly within 0.15 mm of a pad:", r["ref"], r["silk_mark_at"], r["silk_mark_clear_fraction"])
    for r in rows:
        if "jlc_cathode_or_minus_lands_on" in r:
            print("   cathode/minus:", r["ref"], r["value"], "->", r["jlc_cathode_or_minus_lands_on"], "| JLC pad 1 ->", r["jlc_pin1_lands_on"])


if __name__ == "__main__":
    main()
