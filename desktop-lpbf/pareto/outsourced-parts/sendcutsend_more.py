"""SendCutSend's configurator for the five flat pieces only OSH Cut had priced here (issue 391, Dec 12).

MK-09g (oshcut_more.py; also at 5/16 in., the drawn thickness, which OSH Cut doesn't stock), MK-15d
(oshcut_more.py) and the cube's MK-01c, MK-08f and MK-12b (oshcut_cube.py) were
uploaded to app.sendcutsend.com, with no login, through the lab Pi rig: the same DXF and STEP files OSH Cut quoted
(out/flat/). Each was set to the material and thickness OSH Cut had (304 at .030 in. for MK-12b: SendCutSend has no
.036), with the services OSH Cut was given where SendCutSend offers them, finishing left at its default (none,
except the deburring it adds to MK-01c), and the piece's quantity. The price panel's price and "Arrives
as soon as" date were read; "Add to cart" was never pressed.

    python desktop-lpbf/pareto/outsourced-parts/sendcutsend_more.py shots <dir>   # copy the screenshots in, reduced
    python desktop-lpbf/pareto/outsourced-parts/sendcutsend_more.py               # -> out/sendcutsend_options.csv

The rows reuse each piece's OSH Cut Standard row (out/oshcut_options.csv, out/oshcut_cube_options.csv) for its
metrics, BYU hours and safety, and options.py's lead rule for SendCutSend: business days from the read (Saturday
Dec 12) to the arrival date, counted again from the Monday Dec 14 order, plus two business days at the high end.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
SD = OUT / "sendcutsend"
REC = SD / "sendcutsend_dec12.json"
REL = "desktop-lpbf/pareto/outsourced-parts/"
HIGH = 1.05            # as options.py's SendCutSend flat rows: cost_high
BYU_CSK_H = 0.05       # estimate: BYU countersinks one M3 hole on a drill press (MK-08f, which SendCutSend can't)

READS = {
    "MK-09g": dict(
        file="MK-09g-F.dxf", osh_row="MP-MK-09g-F-oshcut-flat-standard", oid="MP-MK-09g-F-sendcutsend-flat",
        material="6061 T6 Aluminum", thickness_in=".375", qty=2, units="mm (confirmed; read as 55 x 23.2 mm)",
        services=[], finishing="none (default)", price_each=4.93, subtotal=9.86, price_q1=6.41,
        breaks={"2": 4.93, "10": 3.91, "50": 2.88, "100": 2.51, "1000": 2.30}, arrives="2026-12-15",
        read_utc="2026-12-12T11:05:46Z", shot="MK-09g-F_q2.png",
        note="cut only, as at OSH Cut: BYU drills and taps the 3 M5 edge holes in each. SendCutSend also stocks "
             "5/16 in., the drawn thickness, which OSH Cut doesn't: MP-MK-09g-sendcutsend-flat-5-16in"),
    "MK-09g-5/16": dict(
        file="MK-09g-F.dxf", osh_row="MP-MK-09g-F-oshcut-flat-standard", oid="MP-MK-09g-sendcutsend-flat-5-16in",
        material="6061 T6 Aluminum", thickness_in=".313", qty=2, units="mm (confirmed; read as 55 x 23.2 mm)",
        services=[], finishing="none (default)", price_each=3.91, subtotal=7.82, price_q1=5.58,
        breaks={"2": 3.91, "10": 3.16, "50": 2.52, "100": 2.20, "1000": 2.03}, arrives="2026-12-15",
        read_utc="2026-12-12T11:20:56Z", shot="MK-09g-F_313_q2.png",
        description="MK-09g: the two trapezoid gussets laser-cut from 5/16 in. 6061-T6, the drawn thickness (7.94; "
                    "8.0 in ft_model), at SendCutSend; BYU drills and taps the 3 M5 edge holes in each on the "
                    "plate's mid-plane, as drawn",
        thickness="7.94 mm (5/16 in.), as drawn (8.0 in ft_model): the state runs as drawn apply",
        note="cut only: BYU drills and taps the 3 M5 edge holes in each, as drawn. OSH Cut stocks no 5/16 in., "
             "so its rows are 3/8 in."),
    "MK-15d": dict(
        file="MK-15d.step", osh_row="MP-MK-15d-oshcut-flat-standard", oid="MP-MK-15d-sendcutsend-flat",
        material="5052 H32 Aluminum", thickness_in=".080", qty=1, units="from the STEP (1.347 x 1.224 x 0.394 in.)",
        services=["2 bends, found in the STEP"], finishing="none (default)", price_each=15.98, subtotal=15.98,
        price_cut_only=2.21, breaks={"2": 8.70, "10": 6.16, "50": 4.45, "100": 3.95, "1000": 2.80},
        arrives="2026-12-16", read_utc="2026-12-12T11:08:16Z", shot="MK-15d_q1.png",
        note="the STEP is drawn at OSH Cut's inside radius (1.12 mm); SendCutSend bends with its own tooling, "
             "so the legs can differ by a few tenths"),
    "MK-01c": dict(
        file="MK-01c-F.dxf", osh_row="MP-MK-01c-F-oshcut-flat-standard", oid="MP-MK-01c-F-sendcutsend-flat",
        material="6061 T6 Aluminum", thickness_in=".375", qty=1, units="mm (confirmed; 245 x 245 mm)",
        services=["tapping M5 x 0.8 on the 4 x Ø4.2 holes",
                  "countersinking 90° metric, 0.236 in. major / 0.13 in. minor, on the 4 x Ø3.4 holes "
                  "(direction left at its default)"],
        finishing="deburring, SendCutSend's default for this part (already in the price at every step)",
        price_each=194.14, subtotal=194.14, price_cut_only=176.39,
        breaks={"2": 143.29, "10": 119.28, "50": 89.91, "100": 80.84, "1000": 73.63}, arrives="2026-12-16",
        read_utc="2026-12-12T11:10:52Z", shot="MK-01c-F_q1.png",
        note="the same 8 features OSH Cut was given (its countersink is 7.0 mm, SendCutSend's M3 one 6.0); "
             "BYU taps the 11 M3 (Ø2.5)"),
    "MK-08f": dict(
        file="MK-08f-F.dxf", osh_row="MP-MK-08f-F-oshcut-flat-standard", oid="MP-MK-08f-F-sendcutsend-flat",
        material="6061 T6 Aluminum", thickness_in=".250", qty=1, units="mm (confirmed; 16 x 44.21 mm)",
        services=[], finishing="not opened: the price is the one shown at the services step",
        price_each=3.45, subtotal=3.45,
        breaks={"2": 2.76, "10": 2.37, "50": 1.66, "100": 1.46, "1000": 1.36}, arrives="2026-12-15",
        read_utc="2026-12-12T11:12:38Z", shot="MK-08f-F_q1.png", shot2="MK-08f-F_services_min_size.png",
        note="every service grayed out: SendCutSend's minimum for countersinking (and the others) is 1 in. wide "
             "and 4 in. long, and the arm is 16 x 44 mm. So BYU countersinks its one M3 hole (an estimated 3 min)"),
    "MK-12b": dict(
        file="MK-12b.step", osh_row="MP-MK-12b-oshcut-flat-standard", oid="MP-MK-12b-sendcutsend-flat",
        material="Stainless Steel (304 series)", thickness_in=".030", qty=1,
        units="from the STEP (6.535 x 2.402 x 1.178 in.)", services=["2 bends, found in the STEP"],
        finishing="none (default)", price_each=25.38, subtotal=25.38, price_cut_only=11.61,
        breaks={"2": 15.40, "10": 11.53, "50": 8.37, "100": 7.62, "1000": 5.17}, arrives="2026-12-16",
        read_utc="2026-12-12T11:14:32Z", shot="MK-12b_q1.png",
        note="SendCutSend's 304 comes in .030 and .048, not the drawn .036: quoted at .030, as the flat study "
             "quoted the box's MK-12. The thinner shield still blocks stray light, and its faces move by at most the "
             "0.15 mm gauge difference, against the 1.65 mm the swept bracket clears it by (checks_swap.py c-ft1v)"),
}


def shots(src: str):
    from PIL import Image
    SD.mkdir(parents=True, exist_ok=True)
    names = sorted({r["shot"] for r in READS.values()} | {r["shot2"] for r in READS.values() if "shot2" in r})
    for n in names:
        im = Image.open(pathlib.Path(src) / n).convert("RGB")
        im = im.resize((int(im.width * 0.6), int(im.height * 0.6)), Image.LANCZOS)
        im.quantize(colors=96, method=Image.Quantize.MEDIANCUT).save(SD / n, optimize=True)
        print(n, (SD / n).stat().st_size)


def busday_add(day: dt.date, n: int) -> dt.date:
    while n > 0:
        day += dt.timedelta(days=1)
        if day.weekday() < 5 and day.isoformat() not in ("2026-12-24", "2026-12-25", "2027-01-01"):
            n -= 1
    return day


def bd_between(a: dt.date, b: dt.date) -> int:
    n, day = 0, a
    while day < b:
        day += dt.timedelta(days=1)
        if day.weekday() < 5 and day.isoformat() not in ("2026-12-24", "2026-12-25", "2027-01-01"):
            n += 1
    return n


def rows():
    order, read_day = dt.date(2026, 12, 14), dt.date(2026, 12, 12)
    osh = {}
    for f in ("oshcut_options.csv", "oshcut_cube_options.csv"):
        for r in csv.DictReader(open(OUT / f)):
            osh[r["option_id"]] = r
    rec = dict(read="2026-12-12, 11:03-11:15 UTC (MK-09g at 5/16 in.: 11:20)", site="https://app.sendcutsend.com (no login)",
               how="headed Chrome on the runner, its traffic through a lab Pi (exit network BYU's), a fresh profile "
                   "deleted afterwards; the same files OSH Cut quoted; 'Add to cart' never pressed, no field typed "
                   "but the quantity",
               parts=READS)
    SD.mkdir(parents=True, exist_ok=True)
    REC.write_text(json.dumps(rec, indent=1) + "\n")
    cols = list(next(iter(osh.values())).keys())
    out = []
    for pid, r in READS.items():
        base = osh[r["osh_row"]]
        n_bd = bd_between(read_day, dt.date.fromisoformat(r["arrives"]))
        lo = ex = (busday_add(order, n_bd) - order).days
        hi = (busday_add(order, n_bd + 2) - order).days
        fm = json.loads(base["function_metrics"])
        for k in ("dfm_manufacturable", "dfm_errors", "dfm_warnings", "osh_features"):
            fm.pop(k, None)
        need = dt.date.fromisoformat(fm["need_by"])
        fm.update(scs_material=f"{r['material']} {r['thickness_in']} in.", scs_services=r["services"] or "none",
                  arrives_as_soon_as=r["arrives"], qty_breaks_usd_each=r["breaks"], meets_need=order +
                  dt.timedelta(days=ex) <= need, fits_quoted=True)
        if "price_cut_only" in r:
            fm["cut_only_usd"] = r["price_cut_only"]
        if pid == "MK-12b":
            fm["thickness"] = "0.762 mm (.030 in.; drawn 0.91)"
        if "thickness" in r:
            fm["thickness"] = r["thickness"]
        byu = float(base["byu_hours"]) + (BYU_CSK_H if pid == "MK-08f" else 0.0)
        srcs = [f"{REL}out/sendcutsend/{r['shot']}"] + ([f"{REL}out/sendcutsend/{r['shot2']}"] if "shot2" in r else [])
        row = dict(base)
        row.update(
            option_id=r["oid"],
            description=base["description"].replace("at OSH Cut, Standard", "at SendCutSend")
                                            .replace("by OSH Cut", "by SendCutSend")
                                            .replace("0.036 in. 304 #2B", "0.030 in. 304 (SendCutSend has no 0.036)"),
            vendor="SendCutSend",
            cost_low_usd=f"{r['subtotal']:.2f}", cost_exp_usd=f"{r['subtotal']:.2f}",
            cost_high_usd=f"{r['subtotal'] * HIGH:.2f}",
            lead_days_low=lo, lead_days_exp=ex, lead_days_high=hi,
            byu_hours=f"{byu:.2f}".rstrip("0").rstrip("."),
            function_metrics=json.dumps(fm),
            source_url="https://app.sendcutsend.com (no login, nothing added to a cart); "
                       f"{REL}out/sendcutsend/sendcutsend_dec12.json; " + "; ".join(srcs) + f"; {REL}out/flat/{r['file']}",
            read_utc=r["read_utc"],
            notes=(f"configurator price at qty {r['qty']} ({r['price_each']:.2f} each); finishing: {r['finishing']}; "
                   f"'arrives as soon as' {r['arrives']} for an order on Saturday Dec 12, counted again from the "
                   f"Monday Dec 14 order ({n_bd} business days); shipping is added in the cart (free on set-sized "
                   f"carts, quotes/README.md); expedited options sit behind checkout and were not read; {r['note']}"),
        )
        if "description" in r:
            row["description"] = r["description"]
        if pid == "MK-08f":
            row["description"] = ("MK-08f-F: the cube's hopper arm laser-cut from 1/4 in. 6061-T6 at SendCutSend; "
                                  "BYU countersinks its M3 hole (SendCutSend offers no service on a part under "
                                  "1 x 4 in.) and taps 2 M3 in its end")
        out.append(row)
    with open(OUT / "sendcutsend_options.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(out)
    for r in out:
        print(r["option_id"], r["cost_exp_usd"], r["lead_days_low"], r["lead_days_exp"], r["lead_days_high"],
              r["byu_hours"])


if __name__ == "__main__":
    if sys.argv[1:2] == ["shots"]:
        shots(sys.argv[2])
    else:
        rows()
