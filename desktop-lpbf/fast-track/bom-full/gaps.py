"""The every-step video's chapter 3 findings (PR 477, video/every-step/GAPS.md), answered from the BOM.

    python gaps.py      # after bom_full.py; writes gaps.md and out/gaps-summary.json

Three parts:

1. The 183 holes in our made parts that holes.py found empty. holes-resolved.csv says, group by group (a
   part and a hole diameter), what goes in each hole and where the BOM counts its screw. This script checks
   that the table covers every one of those holes exactly (same part, diameter and count as
   out/holes-geometric.csv) and that every screw it names is on a line in lines/.
2. Chapter 3's gap banners, one by one (gaps-ch3.csv): what the BOM does about each.
3. The joints still marked "snug": every screw and bolt FT-1 orders, by thread, with the joints where a
   torque matters most. Torques are a design decision; the BOM only lists what needs one.
"""
from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict

import lines as L
import model

HERE = model.HERE
OUT = model.OUT
MADE = lambda p: p.startswith("MK-") or p in ("B2", "B5", "B9", "B4", "H2c", "G10")  # noqa: E731 (as holes.py)
ORDER = ["counted, not drawn", "drawn in the same part", "screw changed in this pass", "screw added in this pass",
         "no screw: another part fills it", "no screw: gas holes", "unused on FT-1", "flag: design open"]
PN = re.compile(r"(Bolt Depot|McMaster)\s+([0-9A-Z]{3,})")


def rd(p):
    return list(csv.DictReader(open(p, newline="")))


def fnum(v, d=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


def md(rows, cols, heads):
    out = ["| " + " | ".join(heads) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(r.get(c, "")).replace("|", "/").replace("\n", " ") for c in cols) + " |")
    return "\n".join(out)


def thread(desc: str) -> str:
    d = desc.replace("×", "x")
    m = re.search(r"\bM(\d+(?:\.\d+)?)\s*x\s*(?:\d|0\.)", d) or re.search(r"\bM(\d+(?:\.\d+)?)\b", d)
    if m:
        return f"M{m.group(1)}"
    m = re.search(r"(#\d+|\d+/\d+)-(\d+)", d)
    if m:
        return f"{m.group(1)}-{m.group(2)}"
    m = re.search(r"(#\d+)\s*x\s*\d", d)
    if m:
        return f"{m.group(1)} wood screw" if "wood" in d.lower() else m.group(1)
    return "other"


def main() -> None:
    # ---- 1. the empty holes in made parts
    geo = defaultdict(int)
    for r in rd(OUT / "holes-geometric.csv"):
        if r["status"] == "empty" and MADE(r["pid"]):
            geo[(r["pid"], r["part"], r["dia"])] += 1
    res = rd(HERE / "holes-resolved.csv")
    tab = defaultdict(int)
    for r in res:
        tab[(r["pid"], r["part"], r["dia"])] += int(r["n"])
    errors = [f"holes.py has {n}, the table {tab.get(k, 0)}: {k}" for k, n in geo.items() if tab.get(k, 0) != n]
    errors += [f"not an empty made-part hole group in holes.py: {k}" for k in tab if k not in geo]
    vk = lambda v: "bolt" if "bolt depot" in v.lower() else ("mcmaster" if "mcmaster" in v.lower() else v.lower())  # noqa: E731
    known = {(vk(r.get("vendor", "")), r.get("part_number", "").strip())
             for r in L.read_lines() if not r["_file"].endswith("-holes.csv")}
    for r in res:
        for v, pn in PN.findall(r["bom_line"]):
            if (vk(v), pn) not in known:
                errors.append(f"{r['pid']} {r['dia']}: no line orders {v} {pn}")
    if errors:
        raise SystemExit("holes-resolved.csv doesn't match:\n  " + "\n  ".join(errors))
    by = Counter()
    for r in res:
        by[r["resolution"]] += int(r["n"])
    total = sum(by.values())

    # ---- 2. chapter 3's banners
    ch3 = rd(HERE / "gaps-ch3.csv")
    st3 = Counter(r["bom_status"] for r in ch3)

    # ---- 3. snug joints: every screw and bolt FT-1 orders
    bom = rd(HERE / "bom-full.csv")
    scr = [r for r in bom if r["category"] in ("screw",) and fnum(r["qty_FT-1"]) > 0 and r["unit"] == "each"]
    byt = defaultdict(lambda: {"rows": 0, "pieces": 0, "subs": set()})
    for r in scr:
        t = thread(r["description"])
        byt[t]["rows"] += 1
        byt[t]["pieces"] += int(fnum(r["qty_FT-1"]))
        byt[t]["subs"] |= set(s.strip() for s in r["subassembly"].split("|"))
    def tkey(t):  # noqa: E306
        m = re.match(r"M(\d+(?:\.\d+)?)", t)
        return (0, float(m.group(1))) if m else (1, t)
    trow = [{"t": t, "rows": v["rows"], "pieces": v["pieces"], "subs": ", ".join(sorted(v["subs"]))}
            for t, v in sorted(byt.items(), key=lambda kv: tkey(kv[0]))]
    n_screws = sum(v["pieces"] for v in byt.values())

    summ = {"empty_made_part_holes": total, "by_resolution": dict(by), "ch3_banners": len(ch3), "ch3_by_status": dict(st3),
            "screw_rows_FT-1": len(scr), "screws_FT-1": n_screws}
    (OUT / "gaps-summary.json").write_text(json.dumps(summ, indent=1))

    have = by["counted, not drawn"] + by["drawn in the same part"]
    P = [
        "# The every-step video's chapter 3 findings, answered from the BOM",
        "",
        "PR 477's every-step video (`../video/every-step/GAPS.md`, chapter 3, Assembly) found two kinds of gap that "
        "this BOM has to answer. It found 183 holes in our own parts with no screw in them, and joints whose torque is "
        "still \"snug\". This file takes them in turn. `gaps.py` writes it from `holes-resolved.csv` and `gaps-ch3.csv`, "
        "and checks the first against the model.",
        "",
        "## 1. The 183 empty holes in our made parts",
        "",
        f"`holes.py` reads the assembled FT-1 model and found {total} holes in made parts with nothing in them. "
        "`holes-resolved.csv` takes each group (a part and a hole diameter) back to the piece's hole table in "
        "`fab/parts.py` and says what goes in it. `gaps.py` checks that the table covers every one of the "
        f"{total} holes, and that every screw it names is ordered on a line.",
        "",
        "| what the hole needs | holes |",
        "|---|---|",
    ]
    lab = {
        "counted, not drawn": "a screw the BOM already counts from the hole table; the model doesn't draw it",
        "drawn in the same part": "a screw drawn in the same model part (holes.py doesn't match a part against its own holes)",
        "screw changed in this pass": "a screw, now longer (the rod-end block's M6 x 35 is now x 40)",
        "screw added in this pass": "a screw added in this pass (MK-22a's lower 2 counterbores)",
        "no screw: another part fills it": "no screw: a heater, thermocouple, tube, post or set screw point goes in it",
        "no screw: gas holes": "no screw: MK-27's gas distributor and baffle holes",
        "unused on FT-1": "no screw on FT-1: FT-0's lead terminal bracket taps",
        "flag: design open": "flagged: the design doesn't say yet (MK-22a's cage-rod holes)",
    }
    for k in ORDER:
        if by.get(k):
            P.append(f"| {lab[k]} | {by[k]} |")
    P += [f"| **total** | **{total}** |", "",
          f"So {have + by['screw changed in this pass'] + by['screw added in this pass']} of the {total} holes take a screw. "
          f"The BOM already counted the screws for {have + by['screw changed in this pass']} of them, from the hole "
          f"tables, even where the model draws none. This pass makes {by['screw changed in this pass'] // 2} of those "
          f"screws longer (M6 x 35 to x 40) and adds {by['screw added in this pass'] // 2} M4 screws, each with a "
          "standoff, for the other holes. Of the rest, "
          f"{by['no screw: gas holes']} are gas holes and {by['no screw: another part fills it']} hold another part. "
          f"{by['unused on FT-1']} are FT-0's taps, which FT-1 leaves empty, and {by['flag: design open']} wait on a "
          "design decision.",
          "",
          "Flags raised while resolving them:",
          "",
          "- **MK-22a's cage-rod holes (4 x Ø6.1):** nothing joins the CCM1-P01 cube to the plate (#407). Decide on "
          "short ER rods with M3 set screws from the plate's edge, or bonding; nothing is ordered for it yet.",
          "- **MK-22a's counterbores:** the BOM now orders 4 screws and 4 standoffs for the plate's 4 holes. The mirror "
          "block's pattern was drawn from listing photos, so measure the block before the plate is made.",
          "- **MK-15c's screws:** the hole table calls M6 x 35, which engages 1.6 mm of the stage platform's thread. The BOM "
          "now orders M6 x 40 (Bolt Depot 22525, 316). Change the callout, and check the platform's thread depth.",
          "- **MK-04's set screw (hole D):** an M3 x 8 in a 9 mm thread stops about 4.5 mm short of the rod. MK-25's "
          "\"thread to the socket, M3 x 12\" is the pattern to copy. Nothing is reordered until the drawing changes.",
          "- **MK-31, the dump stand,** now has a `fab/parts.py` entry and a drawing (issue 495): the M6 x 30 flat head "
          "sits in a Ø14 x 2.5 recess under the plate, so it reaches 5.0 mm into the dump's 6.5 mm deep M6 (flush, 2 mm).",
          "- **B5's plate** is missing the 2 M6 taps under its brackets' legs (the screws are counted).",
          "",
          md(res, ["pid", "part", "dia", "n", "fab_hole", "what_goes_in", "resolution", "bom_line", "note"],
             ["id", "part", "Ø mm", "holes", "hole table", "what goes in", "resolution", "BOM line", "note"]),
          "",
          "## 2. Chapter 3's gap banners, one by one",
          "",
          "| BOM status | banners |",
          "|---|---|"]
    for k, v in st3.most_common():
        P.append(f"| {k} | {v} |")
    P += ["", md(ch3, ["time", "beat", "step", "gap", "bom_status", "bom_answer"],
                 ["time", "beat", "step", "gap", "BOM status", "what the BOM does"]), ""]
    P += [
        "## 3. Joints still marked \"snug\"",
        "",
        f"No joint in FT-1 has a torque: the v4 procedure calls every one \"snug\", which is an estimate. FT-1 orders "
        f"{n_screws:,} screws and bolts on {len(scr)} rows. Setting their torques is a design decision, not a part, "
        "so the BOM doesn't set them. It lists them here, by thread, so the torque table can be written against them.",
        "",
        md(trow, ["t", "pieces", "rows", "subs"], ["thread", "screws and bolts (FT-1)", "BOM rows", "sub-assemblies"]),
        "",
        "Where a torque matters most, in order:",
        "",
        "1. **Seals.** The window stacks' flat heads (8 x M3 x 20 in the box) compress the FKM gaskets. The rod gland's "
        "M5 screws sit on bonded seals, and so do the box's 4 mounting screws (M6 x 12 on bonded sealing washers). Too "
        "little torque leaks argon. Too much cracks the fused-silica window or extrudes the gasket.",
        "2. **M2 and M3 threads in 6061.** These are the substrate screws (M2 x 8 flat heads into 3 mm threads), the T3 "
        "nozzle and collector (M2 x 16), the well blocks' M3 taps (6 mm deep) and the port rings' M3. These strip "
        "first, and the beds are taken apart often.",
        "3. **Set screws onto the piston rods** (M3 dog points into the rods' dimples), which hold the heater plates "
        "under the recoater's load.",
        "4. **The 80/20 joints** (M6 into drop-in T-nuts, M8 into end taps). They are the most numerous, so one "
        "value a size covers most of the frame.",
        "5. **The through-bolts in the maple top** (M8 x 80 on fender washers): enough to hold the frame without crushing "
        "the wood. Check them again after the first weeks.",
        "",
    ]
    (HERE / "gaps.md").write_text("\n".join(P) + "\n")
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
