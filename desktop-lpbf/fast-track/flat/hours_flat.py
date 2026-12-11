"""Shop hours with FT-1's flat parts (#260, PR 294, 2026-12-11), on PR 266's allowances as fab/hours.py applies them.

Machined: fab/out/hours.json, each piece as programmed and counted there (CAM, setups, machine, deburr; low, expected
and high). Flat: from flat/out/flat_a.json and flat_b.json, each piece by its disposition:
  flat             cut, bent, tapped, countersunk and fitted with PEM hardware by the vendor. CAM 0.5 h (the flat pattern
                   and a drawing for the vendor, fab/hours.py's allowance for a sheet part) + 0.1 h for each further
                   layer of a stack (estimate: the layers come from one model); receiving, deburr and inspection 0.25 h
                   + 0.05 h for each further piece; and the hand work the redesign leaves (reaming a dowel hole,
                   stacking and screwing layers, bonding, pressing hardware the vendor doesn't), as each piece lists it.
                   Low = expected; high takes the hand work x 1.5, as fab/hours.py's sheet parts.
  machined, simplified   fab/hours.py's formula on the setups left: CAM 0.5 h + 0.6 h a mill setup + 0.015 h a hole
                   (+1 h if also turned), 0.75 h a vise setup (1.25 h over 200 mm), 0.5 h a lathe setup; the machine
                   and lathe time scaled by the share of setups left (an estimate: no program was re-posted); deburr as
                   before; plus the hand work listed. Low and high as fab/hours.py.
  stays machined, already sheet, bought   unchanged.
FT-1 here is the machine to its first coupons on the Ø40 bed (states S1, S2, FT-0, FT-1; 40 pieces); FT-1T3 is the T3
three-bar bed's 22 pieces alone. FT-1V's pieces are not in this study and keep their hours.

    /tmp/venv/bin/python desktop-lpbf/fast-track/flat/hours_flat.py   -> out/hours_flat.json, .csv, .md
"""
from __future__ import annotations

import csv
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parent
OUT = HERE / "out"
sys.path.insert(0, str(FT / "fab"))
import tools as T  # noqa: E402

A = T.ALLOW
FT1_STATES = ("S1", "S2", "FT-0", "FT-1")
REMAKE = {"MK-03", "MK-07", "MK-02a", "MK-02g", "MK-25", "MK-29a"}      # fab/hours.py: made twice in the high case
CAM_SHEET, CAM_LAYER, DEB_FLAT, DEB_EACH = 0.5, 0.1, 0.25, 0.05


def load_flat():
    recs = {}
    for m in ("flat_a", "flat_b"):
        p = OUT / (m + ".json")
        if not p.exists():
            continue
        d = json.loads(p.read_text())
        items = d if isinstance(d, list) else (d.get("pieces") or d.get("records") or list(d.values()))
        for r in items:
            if isinstance(r, dict) and r.get("pid"):
                r["_src"] = m
                recs[r["pid"]] = r
    return recs


def _setups(v, default):
    """(mill, lathe) from {"mill": n, "lathe": n}, [m, l], "m / l", or an int (mill)"""
    if v is None:
        return default
    if isinstance(v, dict):
        return int(v.get("mill", 0) or 0), int(v.get("lathe", 0) or 0)
    if isinstance(v, (list, tuple)):
        return int(v[0] or 0), int(v[1] or 0) if len(v) > 1 else 0
    if isinstance(v, (int, float)):
        return int(v), 0
    nums = [int(x) for x in re.findall(r"\d+", str(v))]
    return (nums[0], nums[1]) if len(nums) > 1 else ((nums[0], 0) if nums else default)


def _hand_min(ops):
    tot = 0.0
    for o in ops or []:
        if isinstance(o, dict):
            tot += float(o.get("minutes", o.get("min", 0)) or 0)
        elif isinstance(o, (list, tuple)) and len(o) > 1:
            try:
                tot += float(o[1])
            except (TypeError, ValueError):
                pass
    return tot


def _layers(r):
    L = r.get("layers") or []
    return [x for x in L if isinstance(x, dict)]


def flat_hours(row, rec):
    L = _layers(rec)
    n_designs = max(1, len(L))
    n_pcs = sum(int(x.get("qty", 1) or 1) for x in L) or 1
    hand = _hand_min(rec.get("hand_ops"))
    cam = CAM_SHEET + CAM_LAYER * (n_designs - 1)
    deb = DEB_FLAT + DEB_EACH * (n_pcs - 1)
    tot = cam + deb + hand / 60.0
    hi = cam + deb + hand * 1.5 / 60.0
    return dict(cam_h=round(cam, 2), setup_h=0.0, run_h=round(hand / 60.0, 2), deburr_h=round(deb, 2),
                total_h=round(tot, 2), low_h=round(tot, 2), high_h=round(hi, 2), mill_setups=0, lathe_setups=0,
                hand_min=round(hand, 1), layers=n_designs, pieces_cut=n_pcs)


def setups_after(row, rec):
    """(mill setups, lathe setups, share of the lathe work left). flat_b counts lathe operations ("lathe_ops", parts.py's
    list) where fab/hours.py counts lathe setups (its LATHE_SETUPS): the setups left are fab's count scaled by the share
    of the operations left."""
    m0, l0 = row["mill_setups"], row["lathe_setups"]
    v, b = rec.get("setups_after"), rec.get("setups_before") or {}
    if isinstance(v, dict):
        lk = "lathe_ops" if "lathe_ops" in v else "lathe"
        m1 = int(v.get("mill", 0) or 0)
        la = float(v.get(lk) or 0)
        lb = float(b.get(lk, l0 if lk == "lathe" else 0) or 0)
        fl = (la / lb) if lb else 1.0
        l1 = (max(1, round(l0 * fl)) if l0 else int(la)) if la else 0
        return m1, l1, fl
    m1, l1 = _setups(v, (m0, l0))
    return m1, l1, ((l1 / l0) if l0 else 1.0)


def simplest_applies(row, rec):
    """a piece that stays machined but whose record gives a simplest version with fewer mill setups or less lathe work"""
    if not rec or not isinstance(rec.get("setups_after"), dict) or not rec.get("simplest_version"):
        return False
    m1, l1, fl = setups_after(row, rec)
    mb = int((rec.get("setups_before") or {}).get("mill", row["mill_setups"]) or 0)
    return m1 < mb or fl < 1.0


def simplified_hours(row, rec):
    m0, l0 = row["mill_setups"], row["lathe_setups"]
    m1, l1, fl = setups_after(row, rec)
    holes = int(rec.get("holes_after", row["holes"]) or 0)
    large, seal, qty = row["large"], row["seal"], row["qty"]
    fm = (m1 / m0) if m0 else 0.0
    hand = _hand_min(rec.get("hand_ops"))
    if m1:
        cam = A["cam_base"] + A["cam_per_setup"] * m1 + A["cam_per_hole"] * holes + (A["cam_lathe"] if l1 else 0.0)
    else:
        cam = 0.25 if l1 else CAM_SHEET
    setups = m1 * (A["setup_large"] if large else A["setup_vise"]) + l1 * 0.5
    run = (row["machine_min"] * fm + row["lathe_min"] * fl + row["manual_min"] + hand) / 60.0
    deb = (A["deburr_seal"] if seal else A["deburr"]) + 0.05 * (qty - 1)
    tot = cam + setups + run + deb
    low = (A["low_cam_per_part"] if (m1 or l1) else CAM_SHEET) + (m1 + l1) * A["low_setup"] + run + deb
    su_hi = m1 * (2.0 if large else 1.5) + l1 * 1.0
    run_hi = (row["freecad_min"] * fm + (row["lathe_min"] * fl + row["manual_min"] + hand) * 1.5) / 60.0
    hi = cam + (su_hi + run_hi + deb) * (2 if row["pid"] in REMAKE else 1)
    return dict(cam_h=round(cam, 2), setup_h=round(setups, 2), run_h=round(run, 2), deburr_h=round(deb, 2),
                total_h=round(tot, 2), low_h=round(low, 2), high_h=round(hi, 2), mill_setups=m1, lathe_setups=l1,
                hand_min=round(hand, 1))


def main():
    H = json.loads((FT / "fab" / "out" / "hours.json").read_text())
    recs = load_flat()
    rows = []
    for r in H["pieces"]:
        rec = recs.get(r["pid"])
        disp = (rec or {}).get("disposition", "not in this study" if r["state"] == "FT-1V" else "no record")
        d = dict(pid=r["pid"], name=r["name"], state=r["state"], qty=r["qty"], disposition=disp,
                 machined=dict(route=r["route"], mill_setups=r["mill_setups"], lathe_setups=r["lathe_setups"],
                               cam_h=r["cam_h"], total_h=r["total_h"], low_h=r["low_h"], high_h=r["high_h"]))
        dl = disp.lower()
        if rec and dl == "flat":
            f = flat_hours(r, rec)
            route = "flat: " + ", ".join(sorted({str(x.get("vendor_first", "OSH Cut")) for x in _layers(rec)} or {"OSH Cut"}))
        elif rec and (dl.startswith("machined, simplified") or (dl == "stays machined" and simplest_applies(r, rec))):
            f = simplified_hours(r, rec)
            route = r["route"] + (" (simplified)" if dl != "stays machined" else " (simplest version)") + (
                "; blank or layers from " + ", ".join(sorted({str(x.get("vendor_first", "OSH Cut"))
                                                              for x in _layers(rec)})) if _layers(rec) else "")
        else:
            f = dict(cam_h=r["cam_h"], setup_h=r["setup_h"], run_h=r["run_h"], deburr_h=r["deburr_h"],
                     total_h=r["total_h"], low_h=r["low_h"], high_h=r["high_h"], mill_setups=r["mill_setups"],
                     lathe_setups=r["lathe_setups"])
            route = r["route"]
        d["flat"] = dict(route=route, **f)
        d["outsourced"] = bool(rec and (dl == "flat" or (dl.startswith("machined, simplified") and _layers(rec))))
        d["saved"] = {k: round(r[k] - f[k], 2) for k in ("low_h", "total_h", "high_h")}
        rows.append(d)

    def sums(states):
        s = dict(n=0, flat_n=0, machined=[0.0, 0.0, 0.0], flat=[0.0, 0.0, 0.0])
        for d in rows:
            if d["state"] in states:
                s["n"] += 1
                s["flat_n"] += d["disposition"].lower() == "flat"
                for i, k in enumerate(("low_h", "total_h", "high_h")):
                    s["machined"][i] += d["machined"][k]
                    s["flat"][i] += d["flat"][k]
        s["machined"] = [round(x, 1) for x in s["machined"]]
        s["flat"] = [round(x, 1) for x in s["flat"]]
        s["saved"] = [round(a - b, 1) for a, b in zip(s["machined"], s["flat"])]
        return s

    by_state = {st: sums((st,)) for st in FT1_STATES + ("FT-1T3",)}
    cum = {}
    for i, st in enumerate(FT1_STATES):
        cum[st] = sums(FT1_STATES[:i + 1])
    cum["FT-1T3"] = sums(FT1_STATES + ("FT-1T3",))
    disp = {}
    for d in rows:
        if d["state"] != "FT-1V":
            disp[d["disposition"]] = disp.get(d["disposition"], 0) + 1
    res = dict(method=__doc__.split("\n\n")[0], pieces=rows, by_state=by_state, cumulative=cum, dispositions=disp,
               rate_usd_h=T.RATE_USD_H)
    OUT.mkdir(exist_ok=True)
    (OUT / "hours_flat.json").write_text(json.dumps(res, indent=1))
    with open(OUT / "hours_flat.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["pid", "name", "state", "qty", "disposition", "machined_route", "flat_route", "mill_setups_before",
                    "lathe_setups_before", "mill_setups_after", "lathe_setups_after", "machined_low_h",
                    "machined_expected_h", "machined_high_h", "flat_low_h", "flat_expected_h", "flat_high_h",
                    "saved_expected_h"])
        for d in rows:
            m, f = d["machined"], d["flat"]
            w.writerow([d["pid"], d["name"], d["state"], d["qty"], d["disposition"], m["route"], f["route"],
                        m["mill_setups"], m["lathe_setups"], f["mill_setups"], f["lathe_setups"], m["low_h"],
                        m["total_h"], m["high_h"], f["low_h"], f["total_h"], f["high_h"], d["saved"]["total_h"]])
    L = ["| State | Pieces (flat) | Machined, low / expected / high h | With the flat parts, low / expected / high h | "
         "Saved, low / expected / high h |", "|---|---|---|---|---|"]
    for st in FT1_STATES + ("FT-1T3",):
        s = by_state[st]
        L.append("| %s | %d (%d) | %s | **%s** | %s |" % (st, s["n"], s["flat_n"], " / ".join("%.1f" % x for x in s["machined"]),
                                                       " / ".join("%.1f" % x for x in s["flat"]),
                                                       " / ".join("%.1f" % x for x in s["saved"])))
    for st, lab in (("FT-1", "**FT-1, cumulative (first coupons)**"), ("FT-1T3", "FT-1 + the T3 bed")):
        s = cum[st]
        L.append("| %s | %d (%d) | %s | **%s** | **%s** |" % (lab, s["n"], s["flat_n"], " / ".join("%.1f" % x for x in s["machined"]),
                                                           " / ".join("%.1f" % x for x in s["flat"]),
                                                           " / ".join("%.1f" % x for x in s["saved"])))
    L += ["", "| Piece | State | Disposition | Machined setups (mill / lathe) | Now | Machined h (exp.) | Now h (exp.) | Saved h |",
          "|---|---|---|---|---|---:|---:|---:|"]
    for d in rows:
        if d["state"] == "FT-1V":
            continue
        m, f = d["machined"], d["flat"]
        L.append("| %s | %s | %s | %d / %d | %s | %.2f | %.2f | %.2f |" % (
            d["pid"], d["state"], d["disposition"], m["mill_setups"], m["lathe_setups"],
            ("%d / %d" % (f["mill_setups"], f["lathe_setups"])) if not d["disposition"].lower() == "flat" else "cut outside",
            m["total_h"], f["total_h"], d["saved"]["total_h"]))
    (OUT / "hours_flat.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[:9]))
    print("dispositions:", disp)


if __name__ == "__main__":
    main()
