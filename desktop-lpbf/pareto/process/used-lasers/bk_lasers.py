"""Designs B and K of ../../byu-built/ (PR 436) with each laser found on 2026-12-15 (issue 447).

B (best under $35,000) and K (knee under $35,000) differ only in the laser, the cooling level and the frame:
B is L1v2 (the as-is YLR-300-AC from Seoul, air-cooled) with the braced gantry g4b; K is L1b (the refurbished
YLR-200-SM-EOS, water-cooled, TEYU chiller) with the gantry as drawn, g3. This swaps the laser, and for a
water-cooled laser the cooling (the TEYU CW-6000DN chiller as K has, or the building loop), and evaluates each with
byu.py's evaluator, its student-hour schedule and report.py's Monte Carlo, all unchanged.

Two lasers are added as levels here; the rest are the front's own (space.py LASERS) or byu.py's:
  L1hr  the three YLR-400-WCs from Rocklin, CA with 30-day returns: L1h's price and timing (the same model at the
        same $4,500), with the cost model's "guarantee" risk class in place of "as_is";
  L1s5  the Seoul seller's YLR-500-AC: $4,999.90 + $1,953 shipping, up to $500 import fees, sold as is; timed as that
        seller's YLR-300-AC (L1v2), air-cooled as the YLR-500-AC of Laser Resale (L1c).

The used-laser risk row is kept apart from purchases, as byu.py does; this file reports it beside them: the expected
loss (p x the price lost, or p x $400 of handling when the price is refunded) and the dead-on-arrival case.

    python bk_lasers.py      # about 2 minutes; writes bk_lasers.csv and bk_lasers.md
"""
from __future__ import annotations

import csv
import dataclasses
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
BYU_DIR = HERE.parents[1] / "byu-built"
sys.path.insert(0, str(BYU_DIR))

import byu as B  # noqa: E402  (puts ../../front on the path)
import report as RP  # noqa: E402

S, E, GLK = B.S, B.E, B.GLK
BUDGET = B.BUDGET


def _picks():
    import json
    p = json.load(open(BYU_DIR / "out" / "picks.json"))
    return {"B": p["best"]["design"], "K": p["knee"]["design"]}


def add_levels():
    B.install()
    lv = S.LEVELS["laser"]
    if "L1hr" not in lv:
        h = lv["L1h"]
        add = tuple(dict(a, item=a["item"] + " (the Rocklin, CA units, 30-day returns)") if a["id"] == "L1h" else a
                    for a in h.add)
        meta = dict(h.meta, returns="30-day returns", risk_p=S.RISK["guarantee"]["p"],
                    risk_lose_price=S.RISK["guarantee"]["lose_price"], risk_text=S.RISK["guarantee"]["text"])
        lv["L1hr"] = dataclasses.replace(h, id="L1hr", label="L1hr: YLR-400-WC, Rocklin, CA, 30-day returns", add=add,
                                         meta=meta, note="eBay 800942937465 / 461 / 474, read 2026-12-15T04:15Z")
        GLK.LASER_GATE["L1hr"] = dict(GLK.LASER_GATE["L1h"])
    if "L1s5" not in lv:
        c = lv["L1c"]
        vk = next(a["vendor"] for a in lv["L1v2"].add if a["id"] == "L1v2")      # the same Seoul seller
        price = (4999.90 + 1953.0, 4999.90 + 1953.0 + 500.0)
        add = []
        for a in c.add:
            if a["id"] == "L1c":
                a = dict(a, id="L1s5", item="500 W single-mode CW fiber laser, 1070 nm, air-cooled, 200-240 V (label): "
                         "IPG YLR-500-AC, used, sold as is (eBay, Seoul)", vendor=vk, lo=price[0], hi=price[1],
                         freight=(1953.0, 2453.0), why="the Seoul seller's YLR-500-AC, as is (comparison row)",
                         source="eBay 226548728754 via PicClick, 2026-12-15T04:13Z (label photo 04:17Z)")
                a.pop("exp", None)
            add.append(a)
        meta = dict(c.meta, returns="no returns", risk_p=S.RISK["as_is"]["p"], risk_lose_price=True,
                    risk_text=S.RISK["as_is"]["text"], price_mid=sum(price) / 2)
        lv["L1s5"] = dataclasses.replace(c, id="L1s5", label="L1s5: YLR-500-AC, Seoul, as is", add=tuple(add),
                                         meta=meta, status="quote", note="comparison row (issue 447 follow-up)")
        GLK.LASER_GATE["L1s5"] = dict(GLK.LASER_GATE["L1c"], amps=round(1800 / 208, 1))


# (label, laser, cooling for a water-cooled laser)
VARIANTS = [
    ("as picked", None, None),
    ("L1: OCO's YLR-400-SM-EOS, 30-day guarantee (chiller)", "L1", "chiller"),
    ("L1: OCO's YLR-400-SM-EOS, 30-day guarantee (building loop)", "L1", "loop"),
    ("L1d: Houston YLR-400-SM-EOS, 14-day returns (chiller)", "L1d", "chiller"),
    ("L1hr: Rocklin YLR-400-WC, 30-day returns (chiller)", "L1hr", "chiller"),
    ("L1h: Tennessee YLR-400-WC, no returns (chiller)", "L1h", "chiller"),
    ("L1v2: Seoul YLR-300-AC, as is", "L1v2", None),
    ("L1s5: Seoul YLR-500-AC, as is", "L1s5", None),
    ("L1c: Laser Resale YLR-500-AC-Y11, video, no warranty", "L1c", None),
    ("L1v9: Raycus RFL-C330-LM on 48 V (120 V), new old stock, no warranty (chiller)", "L1v9", "chiller"),
    ("L1v1: new YLR-300-AC, by quote (estimate)", "L1v1", None),
    ("L1q: new SPI QUBE AC 300, by quote (estimate)", "L1q", None),
    ("L1b: refurbished YLR-200-SM-EOS, 30-day returns (chiller)", "L1b", "chiller"),
]


def run(n_mc=20000):
    add_levels()
    picks = _picks()
    out = []
    for name, base in picks.items():
        for label, laser, cool in VARIANTS:
            d = dict(base)
            if laser is not None:
                if laser == base["laser"]:
                    continue
                d["laser"] = laser
                if cool is not None:
                    d["cooling"] = cool
            elif name == "B":
                label = "as picked (L1v2, Seoul YLR-300-AC, as is)"
            else:
                label = "as picked (L1b, YLR-200-SM-EOS, chiller)"
            o = B.evaluate(d, detail=True)
            m = RP.mc(o, n=n_mc)
            las = E.lv(d, "laser").meta
            loss = las["price_mid"] if las["risk_lose_price"] else 400.0
            p = o["purchases"]
            out.append(dict(design=name, variant=label, laser=d["laser"], cooling=d["cooling"] if las["cooling"] ==
                            "water" else "air (recirculator)", power_W=las["power_W"],
                            function=round(o["function"], 3), process=round(o["sub"]["process"], 3),
                            safety=o["safety"], safety_if_confirmed=o["safety_if_confirmed"],
                            purchases_low=round(p[0]), purchases_exp=round(p[1]), purchases_high=round(p[2]),
                            p_under_ind=round(m["independent"]["p_under"], 3),
                            p_under_half=round(m["half shared"]["p_under"], 3),
                            p90_ind=round(m["independent"]["p90"]), p90_half=round(m["half shared"]["p90"]),
                            risk_class=las["risk_text"], risk_p=las["risk_p"], loss_if_dead=round(loss),
                            expected_loss=round(las["risk_p"] * loss), exp_with_risk=round(p[1] + las["risk_p"] * loss),
                            dead_on_arrival=round(p[1] + loss),
                            facility_exp=round(o["price_facility"][1]), weeks_exp=round(o["weeks"][1], 1),
                            weeks_low=round(o["weeks"][0], 1), weeks_high=round(o["weeks"][2], 1),
                            first_print=o["date"][1], hours_exp=round(o["hours"][1])))
            print(f"{name} {label[:58]:58s} f={out[-1]['function']:.3f} ${p[1]:>9,.0f} "
                  f"P<=35k {out[-1]['p_under_ind']:.2f}/{out[-1]['p_under_half']:.2f} risk+{out[-1]['expected_loss']:>5} "
                  f"DOA ${out[-1]['dead_on_arrival']:>7,} wk {out[-1]['weeks_exp']} safe={o['safety']}", flush=True)
    return out


def money(x):
    return f"${x:,.0f}"


def write(rows):
    with open(HERE / "bk_lasers.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    lines = ["# Designs B and K with each laser (issue 447)", "",
             "Generated by `bk_lasers.py` from `../../byu-built/byu.py` (PR 436), unchanged except for the laser and, "
             "for a water-cooled laser, the cooling. Purchases exclude the used-laser risk row, as byu-built does; "
             "the risk columns add it back. P(<= $35,000) is report.py's Monte Carlo (20,000 draws): every price "
             "independent / half of each price shared.", ""]
    for name in ("B", "K"):
        lines += [f"## {name}", "",
                  "| Laser | Function | Purchases, expected (low to high) | P(<= $35,000) | With the risk's expected "
                  "loss | If it is dead on arrival | Facility, expected | Weeks, expected | Safety gate |",
                  "|---|---:|---|---|---:|---:|---:|---:|---|"]
        for r in rows:
            if r["design"] != name:
                continue
            lines.append(f"| {r['variant']} | {r['function']:.3f} | {money(r['purchases_exp'])} "
                         f"({money(r['purchases_low'])} to {money(r['purchases_high'])}) | "
                         f"{r['p_under_ind'] * 100:.0f} % / {r['p_under_half'] * 100:.0f} % | "
                         f"{money(r['exp_with_risk'])} | {money(r['dead_on_arrival'])} | {money(r['facility_exp'])} | "
                         f"{r['weeks_exp']} | {gate_word(r)} |")
        lines.append("")
    lines += ["Safety gate: `../../front/gatelink.py`'s strict check. A fail here is the gate declining to credit the fiber "
              "end as an affixed collimator, from `LASER_GATE[...]['why']`: " +
              "; ".join(f"{k}, \"{GLK.LASER_GATE[k]['why']}\"" for k in ("L1d", "L1h", "L1hr", "L1v9")) +
              ". All of them pass once the seller confirms the collimator, or (L1v9) once the lab adds and documents "
              "the interlock loop and collimator (the `safety_if_confirmed` column).", ""]
    (HERE / "bk_lasers.md").write_text("\n".join(lines))


def gate_word(r):
    if r["safety"]:
        return "pass"
    if not r["safety_if_confirmed"]:
        return "fail"
    return "fail until interlock and collimator are documented" if r["laser"] == "L1v9" else \
        "fail until the collimator is confirmed"



if __name__ == "__main__":
    write(run())
