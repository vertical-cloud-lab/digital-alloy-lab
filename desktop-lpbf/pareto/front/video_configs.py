"""Decision video v3.1's six configurations (A-F), re-evaluated on the synthesis's evaluator and placed against the front.

    python video_configs.py        # after run_front.py: writes video_configs.csv and video_configs.md

The video (desktop-lpbf/fast-track/video/decision/README.md, "The six configurations") changes one thing at a time:
B changes A's parts route, C, D and E change B's laser, F changes A's machine. Here each is the knee's design with
the video's choices put in, so the difference from the knee is the video's choice and nothing else. E's new PRC
500 W laser is by quote and has no price, so it isn't evaluated.

Each configuration is named by its machine as well as its letter: FT-1 (the purge box) or FT-1V (the vacuum cube).
"""
from __future__ import annotations

import csv
import json
import pathlib

import evaluate as E
import space as S

HERE = pathlib.Path(__file__).resolve().parent
VIDEO = "desktop-lpbf/fast-track/video/decision/README.md"

# The video's choices, as levels of this space. Its made-parts routes: a = machined at BYU (byu_shop), b = the flat
# redesign cut at OSH Cut's Priority Rush with the shop machining the rest (byu_shop_rush). Its machine is FT-1 on the
# Ø40 bed then the three-bar bed (d40_then_t3), or FT-1V (the cube, Ø40 bed only).
CONFIGS = {
    "A": dict(machine="FT-1", text="used 400 W, machined at BYU",
              levels=dict(laser="L1", route="byu_shop", bed="d40_then_t3", t3_route="byu_shop", t3_gas="drawn",
                          d40_gas="na", powder="slit15", window="d100", chamber="box"),
              video=("$42,500-67,500", "Jan 12 to Feb 3")),
    "B": dict(machine="FT-1", text="used 400 W, flat parts cut at rush",
              levels=dict(laser="L1", route="byu_shop_rush", bed="d40_then_t3", t3_route="byu_shop", t3_gas="drawn",
                          d40_gas="na", powder="slit15", window="d100", chamber="box"),
              video=("$44,000-62,500", "Jan 6 to Feb 3")),
    "C": dict(machine="FT-1", text="used 200 W backup, flat parts cut at rush",
              levels=dict(laser="L1b", route="byu_shop_rush", bed="d40_then_t3", t3_route="byu_shop", t3_gas="drawn",
                          d40_gas="na", powder="slit15", window="d100", chamber="box"),
              video=("$44,000-62,500", "Jan 6 to Feb 3")),
    "D (used)": dict(machine="FT-1", text="IPG YLR-300-AC on 120 V, the used unit (the plan)",
                     levels=dict(laser="L1v2", route="byu_shop_rush", bed="d40_then_t3", t3_route="byu_shop",
                                 t3_gas="drawn", d40_gas="na", powder="slit15", window="d100", chamber="box",
                                 circuits="A"),
                     video=("$44,500-62,000", "Jan 25 to Feb 25")),
    "D (new)": dict(machine="FT-1", text="IPG YLR-300-AC on 120 V, a new one (the plan)",
                    levels=dict(laser="L1v1", route="byu_shop_rush", bed="d40_then_t3", t3_route="byu_shop",
                                t3_gas="drawn", d40_gas="na", powder="slit15", window="d100", chamber="box",
                                circuits="A"),
                    video=("$44,500-62,000 + the new laser's price", "Mar 24 to Apr 28")),
    "F": dict(machine="FT-1V", text="vacuum cube, used 400 W, machined at BYU",
              levels=dict(laser="L1", route="byu_shop", bed="d40", t3_route="na", t3_gas="na", d40_gas="drawn32",
                          powder="slit15", window="d508", chamber="cube"),
              video=("$49,000-71,500", "Jan 20 to Feb 24")),
}


PARTS_ROWS = ("Bought parts", "Freight inside listing prices", "Made parts", "BYU shop time")


def dominated_by(r, front):
    """Front points at least as good on function, expected weeks and expected price (the price the front ranks on,
    run_front.pobj), and better on one."""
    import run_front as RF
    out = []
    for f in front:
        ge = (f["function"] >= r["function"] - 1e-9 and f["weeks"][1] <= r["weeks"][1] + 1e-9
              and RF.pobj(f) <= RF.pobj(r) + 1e-9)
        gt = (f["function"] > r["function"] + 1e-9 or f["weeks"][1] < r["weeks"][1] - 1e-9
              or RF.pobj(f) < RF.pobj(r) - 1e-9)
        if ge and gt:
            out.append(f)
    return out


def _d(iso):
    import datetime as dt
    x = dt.date.fromisoformat(iso)
    return f"{x:%b} {x.day}"


def r500(x):
    return int(round(x / 500.0)) * 500


def main():
    import run_front as RF
    summ = json.loads((HERE / "summary.json").read_text())
    front_rows = list(csv.DictReader(open(HERE / "front.csv")))
    front = []
    for fr in front_rows:
        d = {v: fr[v] for v in RF.VARS}
        r = E.evaluate(d)
        r["id"] = fr["id"]
        front.append(r)
    knee = next(f for f in front if f["id"] == summ["knee"])
    rows = []
    for name, c in CONFIGS.items():
        d = dict(knee["design"])
        d.update(c["levels"])
        if d.get("circuits") is None:
            d["circuits"] = knee["design"].get("circuits", "C")
        ok, why = S.feasible(d)
        if not ok:
            rows.append(dict(config=name, machine=c["machine"], text=c["text"], feasible=f"no: {why}"))
            continue
        r = E.evaluate(d, detail=True)
        r["id"] = RF.design_id(d)
        # the video's basis: bought parts + made parts + shop time (no tax, labor, contingency, kit-era safety
        # items, cooling or field evaluation), for a like-for-like look at its cost column
        basis = [sum(row[i] for row in r["rows"] if row[0].startswith(PARTS_ROWS)) for i in (1, 2, 3)]
        dom = dominated_by(r, front)
        best = min(dom, key=lambda f: RF.pobj(f)) if dom else None
        rows.append(dict(config=name, machine=c["machine"], text=c["text"], feasible="yes", id=r["id"],
                         safety="pass" if r["safety"] else ("if confirmed" if r["safety_if_confirmed"] else "fail"),
                         function=round(r["function"], 3), weeks_low=round(r["weeks"][0], 1),
                         weeks_exp=round(r["weeks"][1], 1), weeks_high=round(r["weeks"][2], 1),
                         date_exp=r["date"][1], date_low=r["date"][0], date_high=r["date"][2],
                         parts_low=r500(basis[0]), parts_high=r500(basis[2]),
                         price_low=r500(r["price"][0]), price_exp=r500(r["price"][1]),
                         price_high=r500(r["price"][2]),
                         allin_low=r500(r["price"][0] - r["price_facility"][0]),
                         allin_exp=r500(r["price"][1] - r["price_facility"][1]),
                         allin_high=r500(r["price"][2] - r["price_facility"][2]),
                         video_cost=c["video"][0], video_first_coupons=c["video"][1],
                         on_front="yes" if not dom else "no", n_dominating=len(dom),
                         cheapest_dominating=best["id"] if best else "",
                         cheapest_dominating_price=r500(best["price"][1]) if best else "",
                         cheapest_dominating_allin=r500(best["price"][1] - best.get("price_facility", (0, 0, 0))[1])
                         if best else "",
                         cheapest_dominating_weeks=round(best["weeks"][1], 1) if best else "",
                         cheapest_dominating_function=round(best["function"], 3) if best else ""))
    with open(HERE / "video_configs.csv", "w", newline="") as fh:
        keys = sorted({k for r in rows for k in r}, key=lambda k: list(rows[0]).index(k) if k in rows[0] else 99)
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    md = ["# Decision video v3.1's configurations against the synthesis front", "",
          f"Each is the knee (`{summ['knee']}`) with the video's choices put in ([`{VIDEO}`]"
          f"(../../fast-track/video/decision/README.md)); prices to the nearest $500, weeks are working weeks from a "
          "Monday Dec 14 order. The video's own numbers predate the safety kit, the cabinet build, cooling and the "
          "field evaluation, which this evaluator includes.", "",
          "| Config | Machine | What | Safety | Function | Weeks (low / exp / high) | All-in, facility work apart (low / "
          "exp / high) | With facility work, exp. | Parts, made parts and shop (the video's basis) | Video's cost and "
          "first coupons | First coupons here (low to high) | On the front? |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if r["feasible"] != "yes":
            md.append(f"| {r['config']} | {r['machine']} | {r['text']} | {r['feasible']} | | | | | | | | |")
            continue
        dom = ("yes" if r["on_front"] == "yes" else
               f"no: {r['n_dominating']} front points beat it; the cheapest is ${r['cheapest_dominating_allin']:,} "
               f"all-in at "
               f"{r['cheapest_dominating_weeks']} weeks, function {r['cheapest_dominating_function']}")
        md.append(f"| **{r['config']}** | {r['machine']} | {r['text']} | {r['safety']} | {r['function']} | "
                  f"{r['weeks_low']} / {r['weeks_exp']} / {r['weeks_high']} | ${r['allin_low']:,} / "
                  f"${r['allin_exp']:,} / ${r['allin_high']:,} | ${r['price_exp']:,} | "
                  f"${r['parts_low']:,}-{r['parts_high']:,} | "
                  f"{r['video_cost']}; {r['video_first_coupons']} | {_d(r['date_low'])} to {_d(r['date_high'])} | "
                  f"{dom} |")
    md += ["", "E (a new PRC 500 W, by quote) has no price, so it isn't evaluated."]
    (HERE / "video_configs.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
