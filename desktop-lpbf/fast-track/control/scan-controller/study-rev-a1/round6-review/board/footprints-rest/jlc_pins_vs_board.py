#!/usr/bin/env python3
"""Round 6 fresh board review, "the rest of the semiconductors": for each part in the list, where the JLCPCB/EasyEDA
library footprint's pads land on the board with the CPL row's position and rotation, which board pad (and net) each
one meets, and what the library SYMBOL calls that pin. Reads only cached, untrusted JSON (run with python3 -I).

usage: python3 -I jlc_pins_vs_board.py <board dump json> <cpl csv> <easyeda dir> <out json>
"""
import csv
import json
import math
import sys

REFS = ("D1 D2 D3 D10 D11 D20 D21 D22 D23 D25 D51 D52 D53 D54 D4 D7 D8 D41 D42 D43 D60 D61 D62 D5 D9 D6 Q1 U22 U30 "
        "U25 U24 U26 U27 U33 U34 U35 U36 U38 U10 U12 U51 U52 U11 U13 U54 U50 U53 U55 U57 U56").split()
MIL10 = 0.254


def symbol_pins(rec):
    """pin number -> pin name, from the library symbol"""
    out = {}
    for s in rec["result"]["dataStr"]["shape"]:
        if not s.startswith("P~"):
            continue
        seg = s.split("^^")
        name = seg[3].split("~")[4]
        num = seg[4].split("~")[4]
        out[num] = name
    return out


def lib_pads(rec):
    ds = rec["result"]["packageDetail"]["dataStr"]
    ox, oy = float(ds["head"]["x"]), float(ds["head"]["y"])
    pads = []
    for s in ds["shape"]:
        if not s.startswith("PAD~"):
            continue
        f = s.split("~")
        pads.append(dict(num=f[8], shape=f[1], dx=(float(f[2]) - ox) * MIL10, dy=(float(f[3]) - oy) * MIL10,
                         w=float(f[4]) * MIL10, h=float(f[5]) * MIL10, rot=float(f[11] or 0)))
    return pads, rec["result"]["packageDetail"]["title"]


def main(dump, cpl, eda_dir, out):
    board = {f["ref"]: f for f in json.load(open(dump))["footprints"]}
    rows = {r["Designator"]: r for r in csv.DictReader(open(cpl))}
    res = {}
    for ref in REFS:
        f = board[ref]
        c = f["props"]["LCSC"]
        rec = json.load(open(f"{eda_dir}/{c}.easyeda.json"))
        names = symbol_pins(rec)
        pads, title = lib_pads(rec)
        row = rows[ref]
        mx, my = float(row["Mid X"].replace("mm", "")), -float(row["Mid Y"].replace("mm", ""))
        th = math.radians(float(row["Rotation"]))
        lands = []
        for p in pads:
            x = mx + p["dx"] * math.cos(th) + p["dy"] * math.sin(th)
            y = my - p["dx"] * math.sin(th) + p["dy"] * math.cos(th)
            near = min(f["pads"], key=lambda b: math.hypot(b["x"] - x, b["y"] - y))
            lands.append(dict(lib_pad=p["num"], lib_name=names.get(p["num"], "?"), x=round(x, 3), y=round(y, 3),
                              lib_w=round(p["w"], 3), lib_h=round(p["h"], 3),
                              board_pad=near["num"], board_net=near["net"],
                              miss=round(math.hypot(near["x"] - x, near["y"] - y), 3)))
        res[ref] = dict(lcsc=c, lib_title=rec["result"]["title"], lib_package=title, cpl=[mx, my, float(row["Rotation"])],
                        board_at=[f["x"], f["y"], f["rot"]], lands=lands)
    json.dump(res, open(out, "w"), indent=1)
    for ref, r in res.items():
        print(f"{ref:4s} {r['lcsc']:9s} {r['lib_title'][:28]:28s} {r['lib_package'][:40]:40s} cpl rot {r['cpl'][2]:.0f} board rot {r['board_at'][2]:.0f}")
        for l in r["lands"]:
            flag = "" if l["lib_pad"] == l["board_pad"] else "   <-- library pad number differs from board pad number"
            print(f"      lib pad {l['lib_pad']:>2s} ({l['lib_name']:10s}) -> ({l['x']:8.3f},{l['y']:7.3f}) board pad {l['board_pad']:>2s} "
                  f"net {l['board_net']:28s} miss {l['miss']:.3f}{flag}")


if __name__ == "__main__":
    main(*sys.argv[1:5])
