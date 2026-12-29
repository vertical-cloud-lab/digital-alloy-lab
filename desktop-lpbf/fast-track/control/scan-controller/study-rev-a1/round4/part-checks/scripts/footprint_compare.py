#!/usr/bin/env python3
"""Compare JLC's library footprints (EasyEDA records) of candidate parts with the part the board has now, and with
the board's own pads.

    python3 -I footprint_compare.py <easyeda cache dir> <board_pads.json> <out.json> REF:CURRENT:NEW[,NEW...] ...
    e.g. U20:C16496:C92651  Q2:C8545:C82045,C75547,C40912  U50:C16360:C2859595  J4:C441185:C441186

<board_pads.json> comes from board_pads.py (pads of the named footprints in the footprint's own frame, KiCad mm, y down).
For each new number: the footprint name and uuid, every pad's center and size, the largest shift of a same-numbered pad
against the current part's footprint (JLC frame, about JLC's origin), and the pin names of the symbol. Parts whose pads
carry the same numbers at the same places about the same origin are placed alike by one placement row.

Then JLC's pads are laid on the board's pads: the rotation (a multiple of 90 degrees) and shift that fit the CURRENT part's
pads to the board's pads are found once, by least squares over same-numbered pads, and applied unchanged to each NEW part,
which is what keeping the placement row means. For each pad: how much of JLC's pad rectangle lies on the board's pad.
"""
import json
import math
import re
import sys
from pathlib import Path

U = 0.254  # EasyEDA units are 10 mil


def footprint(path):
    d = json.loads(Path(path).read_text())
    res = d["result"]
    pk = res["packageDetail"]
    ds = pk["dataStr"]
    ox, oy = float(ds["head"]["x"]), float(ds["head"]["y"])
    pads = {}
    for s in ds["shape"]:
        f = s.split("~")
        if f[0] == "PAD":
            # PAD~shape~x~y~w~h~layer~net~number~holeR~points~rotation~id~...
            rot = float(f[11] or 0) if len(f) > 11 else 0.0
            w, h = float(f[4]) * U, float(f[5]) * U
            if round(rot) % 180 == 90:
                w, h = h, w            # size along x and y of the footprint frame
            pads[f[8]] = {"x": (float(f[2]) - ox) * U, "y": -(float(f[3]) - oy) * U, "w": w, "h": h, "shape": f[1],
                          "rot": rot, "hole_r": float(f[9] or 0) * U}
    pins = {}
    for s in res["dataStr"]["shape"]:
        if s.startswith("P~"):
            segs = s.split("^^")
            num = segs[0].split("~")[3]
            name = ""
            for seg in segs:
                g = seg.split("~")
                if len(g) > 4 and g[0] in ("0", "1") and re.search(r"[A-Za-z]", g[4] or "") and not name:
                    name = g[4]
            pins[num] = name
    return {"title": res.get("title"), "package": pk.get("title"), "uuid": pk.get("uuid"), "pads": pads, "pins": pins}


def fit(jlc, board):
    """Rotation (0, 90, 180, 270; JLC frame y up -> board footprint frame y down) and shift that best lay the JLC pads
    on the board pads."""
    best = None
    common = [n for n in jlc if n in board]
    for rot in (0, 90, 180, 270):
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        pts = []
        for n in common:
            x, y = jlc[n]["x"], jlc[n]["y"]
            xr, yr = c * x - s * y, s * x + c * y
            pts.append((xr, -yr, board[n]["x"], board[n]["y"]))
        dx = sum(p[2] - p[0] for p in pts) / len(pts)
        dy = sum(p[3] - p[1] for p in pts) / len(pts)
        err = max(math.hypot(p[0] + dx - p[2], p[1] + dy - p[3]) for p in pts)
        if best is None or err < best[0]:
            best = (err, rot, dx, dy)
    return best


def lay(jlc, board, rot, dx, dy):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    rows = []
    for n, p in sorted(jlc.items()):
        if n not in board:
            rows.append({"pad": n, "note": "no such pad on the board"})
            continue
        b = board[n]
        x, y = c * p["x"] - s * p["y"], -(s * p["x"] + c * p["y"])
        w, h = (p["h"], p["w"]) if rot % 180 == 90 else (p["w"], p["h"])
        x, y = x + dx, y + dy
        ox = max(0.0, min(x + w / 2, b["x"] + b["w"] / 2) - max(x - w / 2, b["x"] - b["w"] / 2))
        oy = max(0.0, min(y + h / 2, b["y"] + b["h"] / 2) - max(y - h / 2, b["y"] - b["h"] / 2))
        rows.append({"pad": n, "jlc_center": [round(x, 3), round(y, 3)], "jlc_size": [round(w, 3), round(h, 3)],
                     "board_center": [b["x"], b["y"]], "board_size": [b["w"], b["h"]],
                     "center_offset": [round(x - b["x"], 3), round(y - b["y"], 3)],
                     "on_board_pad_x_mm": round(ox, 3), "on_board_pad_y_mm": round(oy, 3),
                     "share_of_jlc_pad_on_board_pad": round(ox * oy / (w * h), 3)})
    return rows


def main():
    cache, board_json, out_path = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    board = json.load(open(board_json))
    out = {}
    for spec in sys.argv[4:]:
        ref, cur, news = spec.split(":")
        bp = {p["num"]: {"x": p["x"], "y": p["y"],
                         "w": p["h"] if round(p["rot"] - board[ref]["rot"]) % 180 == 90 else p["w"],
                         "h": p["w"] if round(p["rot"] - board[ref]["rot"]) % 180 == 90 else p["h"]}
              for p in board[ref]["pads"]}
        fc = footprint(cache / f"{cur}.json")
        err, rot, dx, dy = fit(fc["pads"], bp)
        item = {"board_footprint": board[ref]["footprint"], "current": cur, "current_jlc_footprint": fc["package"],
                "current_uuid": fc["uuid"], "current_pins": fc["pins"],
                "fit_current_to_board": {"rotation_deg": rot, "shift_mm": [round(dx, 3), round(dy, 3)], "worst_pad_center_error_mm": round(err, 3)},
                "current_on_board": lay(fc["pads"], bp, rot, dx, dy), "candidates": {}}
        print(f"===== {ref}: now {cur} | {fc['title']} | {fc['package']} | fit to the board's pads: rot {rot}, shift ({dx:+.3f}, {dy:+.3f}), worst {err:.3f} mm")
        print("      pins:", fc["pins"])
        for new in news.split(","):
            fn = footprint(cache / f"{new}.json")
            same_numbers = sorted(fn["pads"]) == sorted(fc["pads"])
            shift = max((math.hypot(fn["pads"][n]["x"] - fc["pads"][n]["x"], fn["pads"][n]["y"] - fc["pads"][n]["y"])
                         for n in fn["pads"] if n in fc["pads"]), default=None)
            on = lay(fn["pads"], bp, rot, dx, dy)
            worst = min((r.get("share_of_jlc_pad_on_board_pad", 0) for r in on), default=0)
            item["candidates"][new] = {"title": fn["title"], "jlc_footprint": fn["package"], "uuid": fn["uuid"],
                                       "same_uuid_as_current": fn["uuid"] == fc["uuid"], "same_pad_numbers": same_numbers,
                                       "largest_pad_center_shift_vs_current_mm": None if shift is None else round(shift, 3),
                                       "pins": fn["pins"], "pads": {n: {k: (round(v, 3) if isinstance(v, float) else v) for k, v in p.items()} for n, p in sorted(fn["pads"].items())},
                                       "on_board_with_the_current_placement_row": on,
                                       "smallest_share_of_a_jlc_pad_on_its_board_pad": worst}
            print(f"  --- {new} | {fn['title']} | {fn['package']} | same uuid: {fn['uuid'] == fc['uuid']} | same pad numbers: {same_numbers} | "
                  f"largest pad shift vs {cur}: {shift:.3f} mm | smallest share of a JLC pad on its board pad: {worst:.2f}")
            print("      pins:", fn["pins"])
            for r in on:
                if "note" in r:
                    print("      pad", r["pad"], r["note"])
                else:
                    print("      pad %-2s JLC (%+.3f, %+.3f) %.2f x %.2f | board (%+.3f, %+.3f) %.2f x %.2f | offset (%+.3f, %+.3f) | on pad %.2f x %.2f mm (%.0f %%)" % (
                        r["pad"], *r["jlc_center"], *r["jlc_size"], *r["board_center"], *r["board_size"], *r["center_offset"],
                        r["on_board_pad_x_mm"], r["on_board_pad_y_mm"], 100 * r["share_of_jlc_pad_on_board_pad"]))
        out[ref] = item
    json.dump(out, open(out_path, "w"), indent=1)


if __name__ == "__main__":
    main()
