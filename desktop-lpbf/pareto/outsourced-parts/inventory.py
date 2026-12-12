"""Per-piece inventory and complexity metrics for every made piece of the fast-track machine (issue 391).

For each of the 79 pieces in fab/out/pieces.json (FT-1's, the T3 bed's and the cube's), from files already on the
fast-track branch:
  - stock, finished and removed volume: pieces.json's start_volume_cm3 (the blank parts.py cuts from) and
    volume_cm3 (the finished solid), per piece;
  - setups and features: hours.csv's mill and lathe setups, pieces.json's CAM features (by kind), holes and taps;
  - machining time: FreeCAD 1.0.2 CAM's own CycleTime summed over the piece's posted setups (hours.csv freecad_min,
    from fab/cam.py, which follows PR 266's analysis/machining/freecad_cam.py), the recount of the posted G-code
    (program_min), the lathe's and the hand steps' estimates, and the fab plan's hours (fab/hours.py, PR 266's
    allowances);
  - the drawing's callouts as PR 379 entered them at Xometry (tightest tolerance band and how many features hold it,
    roughness, threads);
  - the need date for its state (common.NEED_BY).

    python desktop-lpbf/pareto/outsourced-parts/inventory.py   -> out/inventory.csv, out/inventory.json
"""
from __future__ import annotations

import collections
import json
import math
import re

from common import FAB, FT, NEED_BY, ORDER_DAY, OUT, num, read_csv, write_csv

POCKETISH = {"pocket", "groove", "opening", "adaptive", "custom_slot", "custom_gcode", "boss"}


def tol_parse(s: str):
    """'±.0005″ at 2' -> (0.0005, 2); '' -> (None, 0) (Xometry's standard ±.005″)"""
    m = re.search(r"±\s*(\d*\.\d+|\d+)", s or "")
    if not m:
        return None, 0
    n = re.search(r"at\s+(\d+)", s)
    return float(m.group(1)), int(n.group(1)) if n else 1


def main():
    pieces = json.load(open(FAB / "out" / "pieces.json"))["pieces"]
    hours = {r["pid"]: r for r in read_csv(FAB / "out" / "hours.csv")}
    xq = {r["piece"]: r for r in read_csv(FAB / "out" / "xometry-quotes.csv")}
    cam = json.load(open(FAB / "out" / "cam.json"))["setups"]
    ops = collections.Counter()
    cut = collections.Counter()
    for s in cam:
        ops[s["pid"]] += len(s.get("ops", [])) * s.get("repeat", 1)
        cut[s["pid"]] += sum((o.get("cut_min") or 0) + (o.get("rapid_min") or 0) for o in s.get("ops", [])) * s.get(
            "repeat", 1)
    flat = {r["pid"]: r for r in read_csv(FT / "flat" / "out" / "hours_flat.csv")}
    rows = []
    for p in pieces:
        pid = p["pid"]
        h = hours.get(pid, {})
        x = xq.get(pid, {})
        feats = p.get("features") or []
        kinds = collections.Counter(f["kind"] for f in feats)
        axes = sorted({f.get("axis") for f in feats if f.get("axis")})
        vol = p.get("volume_cm3")
        stock = p.get("start_volume_cm3")      # what the mill starts from (after the lathe on a turned piece)
        b = p.get("blank") or {}
        bar = None                             # the raw bar or plate, before the lathe
        if b.get("type") == "box":
            x0, x1, y0, y1, z0, z1 = b["box"]
            bar = (x1 - x0) * (y1 - y0) * (z1 - z0) / 1000
        elif b.get("type") == "cyl":
            bar = math.pi * b["r"] ** 2 * (b["z"][1] - b["z"][0]) / 1000
        if bar and "tube" in (p.get("stock") or "").lower():
            bar = stock                        # tube stock: the cut length of tube, as parts.py's pre-form
        if bar and stock:
            stock = max(stock, bar)
        bb = p.get("bbox")
        dims = sorted([round(bb[1] - bb[0], 1), round(bb[3] - bb[2], 1), round(bb[5] - bb[4], 1)], reverse=True) \
            if bb else None
        tol_in, tol_n = tol_parse(x.get("callout_tolerance", ""))
        mill = max(int(num(h.get("mill_setups"), 0) or 0), len(p.get("setups") or []))
        lathe = int(num(h.get("lathe_setups"), 0) or 0)
        if not lathe and p.get("lathe"):
            lathe = 2                          # turned both ends (hours.py's LATHE_SETUPS leaves a few out)
        if "sine" in (p.get("route") or "") and not p.get("setups"):
            mill = 1                           # the angled bore on a sine plate, not programmed in cam.py
        need = NEED_BY.get(p["state"])
        rows.append(dict(
            pid=pid, mk=p["mk"], name=p["name"], state=p["state"], qty=p["qty"], material=p["material"],
            fab_route=p["route"], stock=p.get("stock") or "",
            stock_cm3=stock, part_cm3=vol,
            removed_cm3=round(stock - vol, 2) if (stock and vol) else None,
            removed_pct=round(100 * (stock - vol) / stock, 1) if (stock and vol) else None,
            lathe_removed_cm3=round(stock - p["start_volume_cm3"], 2) if (stock and p.get("start_volume_cm3")) else None,
            size_mm=" x ".join(str(v) for v in dims) if dims else "",
            max_dim_mm=dims[0] if dims else None,
            n_features=len(feats), n_drill_groups=kinds.get("drill", 0), n_holes=p.get("n_holes") or 0,
            n_tapped=int(num(h.get("tapped"), 0) or 0),
            n_pockets=sum(kinds.get(k, 0) for k in POCKETISH), n_bores=kinds.get("bore", 0),
            n_cbore_csk=kinds.get("cbore", 0) + kinds.get("csk", 0),
            entry_dirs=len(axes), entry_axes=" ".join(axes),
            mill_setups=mill, lathe_setups=lathe, setups=mill + lathe,
            cam_ops=ops.get(pid, 0),
            cam_min_freecad=num(h.get("freecad_min")), cam_min_recount=num(h.get("program_min")),
            cam_min_cut_rapid=round(cut.get(pid, 0), 2),
            cam_min_freecad_each=round((num(h.get("freecad_min")) or 0) / max(p["qty"], 1), 2),
            cam_min_recount_each=round((num(h.get("program_min")) or 0) / max(p["qty"], 1), 2),
            lathe_min_each=round((num(h.get("lathe_min")) or 0) / max(p["qty"], 1), 2),
            machine_min=num(h.get("machine_min")), lathe_min=num(h.get("lathe_min")),
            manual_min=num(h.get("manual_min")),
            shop_h_low=num(h.get("low_h")), shop_h_exp=num(h.get("total_h")), shop_h_high=num(h.get("high_h")),
            deburr_h=num(h.get("deburr_h")), cam_h=num(h.get("cam_h")),
            tol_in=tol_in, tol_n=tol_n, roughness_uin=num(x.get("callout_roughness_uin")),
            threads=int(num(x.get("callout_threads"), 0) or 0), seal=bool(p.get("seal")),
            n_tol_callouts=len(p.get("tol") or []),
            flat_disposition=(flat.get(pid) or {}).get("disposition", ""),
            flat_route=(flat.get(pid) or {}).get("flat_route", ""),
            flat_h_exp=num((flat.get(pid) or {}).get("flat_expected_h")),
            need_by=need.isoformat() if need else "", need_days=(need - ORDER_DAY).days if need else None,
            xometry_batch=x.get("batch", ""), step_file=x.get("step_file", ""),
            drawing=x.get("drawing", ""),
        ))
    write_csv(OUT / "inventory.csv", rows)
    json.dump(rows, open(OUT / "inventory.json", "w"), indent=1)
    mach = [r for r in rows if r["mill_setups"] or r["lathe_setups"]]
    print(f"{len(rows)} pieces, {len(mach)} with mill or lathe setups; "
          f"removed {sum(r['removed_cm3'] or 0 for r in mach):.0f} cm3 in all; "
          f"FreeCAD CAM {sum(r['cam_min_freecad'] or 0 for r in mach):.0f} min")


if __name__ == "__main__":
    main()
