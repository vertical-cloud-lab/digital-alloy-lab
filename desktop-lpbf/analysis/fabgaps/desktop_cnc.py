"""A desktop CNC mill in the lab against route_calcs.py's hybrid route (issue #344, item 3).

Sterling asked (issue #344, 2026-12-09) which parts a desktop CNC (the Makera Carvera that byu-vcl PR 318 considered, or
similar) could make in the lab, and what that saves in time and money against route_calcs.py's hybrid route, counting
fixtures and the tensile-bar plates. This script sorts every machined part and piece into what each candidate mill can
cut, prices what moves, and writes the tables that fabrication-gaps.md section 3 quotes.

Inputs (read only; nothing here writes into D7's model or its outputs):
  analysis/out/machining/hours.csv, dfm.json, setup_plan.json   the full machine at e68482d: 76 parts, 370.0 h (4th axis)
  analysis/route/route_calcs.py                                   imported for its part list, prices and hybrid route.
                                                                  Its main() is never called, so its CSVs are not rewritten
  FT-1's fab/out/hours.csv on PR 294's branch at 6b02246          76 pieces (git show; $FT1_HOURS gives a file instead)
Outputs:
  analysis/out/fabgaps/desktop_cnc.csv    every part and piece: class per machine, reason, hours, the hybrid's $ for it
  analysis/out/fabgaps/desktop_cnc.json   totals per machine and route
  analysis/out/fabgaps/desktop_cnc.md     the tables

Machines (vendor pages read 2026-12-09; prices are list prices, not quotes):
  Makera Carvera       360 x 240 x 140 mm, 200 W spindle to 15,000 rpm, 6-tool changer, enclosed, wireless probe;
                       "Ideal for aluminum, brass, copper"; steel and titanium "not advised for prolonged processing".
                       $5,799 list ($5,199 on sale).
  Makera Carvera Air   300 x 200 x 130 mm, 200 W to 13,000 rpm, manual quick tool changer, enclosed. $2,699 list ($2,199).
  Langmuir MR-1        579 x 554 x 152 mm (+51 mm "bonus Z"), 3.4 hp AC servo spindle to 8,000 rpm, ER20; cuts aluminum,
                       steel and stainless. Open gantry: the enclosure is an add-on. From $5,195.

Model (stated assumptions, not measurements):
  - A part is in reach of a machine if its material is one the maker lists without limits, it needs no lathe, it is not a
    sealing part (route_calcs.SEAL: those keep BYU's VMC and a machinist, for the 0.025 mm flatness and Ra 0.8 um that
    seals.md asks of sealing faces), and its sorted bounding box fits the travel less 10 mm a side for clamps, with
    its smallest dimension under the height limit. Parts needing a lathe first are counted separately ("with the lab's
    manual lathe").
  - Hours on the machine: CAM as hours.csv; setups as hours.csv's 3-axis setups; deburr and inspect as hours.csv. Cutting
    is re-estimated: roughing = the volume dfm.json removes / the machine's metal removal rate, finishing and holes =
    dfm.json's minutes x a slowdown. A person attends part of the cutting (tool changes, chips, the first part).
  - Money: a part made here no longer pays the hybrid's vendor price (JLCCNC, or US instant quotes) or its drawing and
    receiving hours (route_calcs: 0.5 h and 0.25 h a non-sealing part). It costs lab hours instead.
Run: /tmp/venv/bin/python desktop-lpbf/analysis/fabgaps/desktop_cnc.py
"""
from __future__ import annotations

import csv
import io
import json
import os
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]                                   # desktop-lpbf/
OUT = ROOT / "analysis" / "out" / "fabgaps"
OUTM = ROOT / "analysis" / "out" / "machining"
FT1_REF = "6b0224624a72948ff8afe2dd3e91acd4451666dc"      # PR 294's branch head, 2026-12-09 18:57 UTC
FT1_PATH = "desktop-lpbf/fast-track/fab/out/hours.csv"

sys.path.insert(0, str(ROOT / "analysis" / "route"))
os.environ.setdefault("ROUTE_TMPJSON", "/tmp/fabgaps/route.json")     # route_calcs only writes it from main(), never here
import route_calcs as rc  # noqa: E402

# D7 added seven parts after route_calcs' last run (2026-12-06); give them groups without editing route_calcs.py
EXTRA_GROUPS = (("port_insert", "Chamber fittings: drawer, windows, ports, feedthroughs, door hardware"),
                ("lw_window", "Monitoring mounts (added by D7)"), ("bw_window", "Monitoring mounts (added by D7)"),
                ("layer_light", "Monitoring mounts (added by D7)"), ("lp_blanking", "Monitoring mounts (added by D7)"))
_group_of = rc.group_of


def group_of(slug):
    for pref, g in EXTRA_GROUPS:
        if slug.startswith(pref):
            return g
    return _group_of(slug)


rc.group_of = group_of
rc.SHORT.setdefault("Monitoring mounts (added by D7)", "Monitoring mounts")

RATE = rc.RATE                       # $65/h, BYU PML academic rate (route_calcs)
HD = rc.HD                           # 8 h a working day

# ---------------------------------------------------------------------------------------------------------------------
# Machines. mrr: cm^3/min roughing 6061 (low-hours case, high-hours case); fin: slowdown on dfm.json's finishing and
# hole minutes; attend: share of cutting a person stays at the machine. ESTIMATES, except the envelopes and prices.
MACHINES = {
    "carvera": dict(name="Makera Carvera", travel=(360, 240), zmax=70, price=(5199, 5799), tooling=(800, 1500),
                    mats=("al6061", "mic6", "misc", "peek", "acetal"), mrr=(3.0, 1.0), fin=(2.0, 4.0), attend=(0.25, 0.4),
                    note="enclosed, 6-tool changer and probe: runs in a lab room; 200 W allows light cuts only"),
    "carvera_air": dict(name="Makera Carvera Air", travel=(300, 200), zmax=60, price=(2199, 2699), tooling=(800, 1500),
                        mats=("al6061", "mic6", "misc", "peek", "acetal"), mrr=(3.0, 1.0), fin=(2.0, 4.0),
                        attend=(0.4, 0.6), note="enclosed, manual tool changes: a person stays for every tool"),
    "mr1": dict(name="Langmuir MR-1", travel=(579, 554), zmax=120, price=(5195, 6765), tooling=(1500, 3000),
                mats=("al6061", "mic6", "misc", "peek", "acetal", "ss304", "ss316l", "steel"), mrr=(12.0, 6.0),
                fin=(1.0, 1.5), attend=(0.5, 0.7),
                note="open gantry, flood or mist coolant: needs a shop corner, not a lab bench"),
}
CLAMP = 10.0          # mm a side for clamps or a fixture plate
SETUP_PROBE_H = 0.25  # machine time per setup: probing, warm-up, tool touch-off (estimate)


def fits(bbox, m):
    a, b, c = sorted(bbox, reverse=True)
    X, Y = MACHINES[m]["travel"]
    return a <= X - 2 * CLAMP and b <= Y - 2 * CLAMP and c <= MACHINES[m]["zmax"]


def full_machine():
    rows = rc.read_parts()
    H = rc.hours_tables(rows)
    R, extras = rc.routes(rows, H)
    dfm = {p["slug"]: p for p in json.loads((OUTM / "dfm.json").read_text())["parts"]}
    h3 = {r["slug"]: r for r in csv.DictReader((OUTM / "hours.csv").open())}
    make = set(r["slug"] for r in rows if r["slug"].startswith(rc.MAKE))
    buy = set(r["slug"] for r in rows if r["slug"].startswith(tuple(rc.BUY)))
    out = []
    for r in rows:
        s = r["slug"]
        p, h = dfm[s], h3[s]
        route = "BYU (make)" if s in make else "catalog (buy)" if s in buy else "outside (JLCCNC or US)"
        lathe = "lathe" in r["machine"].lower() or "saw" in r["machine"].lower()
        d = dict(machine_kind="full machine", id=s[:60], part=r["part"][:70], mat=r["mat"], bbox=p["bbox_mm"],
                 route=route, seal=r["seal"], lathe=lathe, cam_h=r["cam"], setups_3axis=int(h["setups_3axis"]),
                 setup_h=float(h["setup_h_3axis"]), deburr_h=r["deburr"], run_h_vmc=r["run"], total_h_vmc=r["total"],
                 cn_usd=r["cn_usd"], us_usd=r["us_usd"],
                 eng_h=(2.0 if r["seal"] else 0.5) + (1.0 if r["seal"] else 0.25))
        d["seal"] = r["seal"] or float(h["deburr_inspect_h"]) >= 1.0
        # tube and weldment parts (cut to length) have no stock volume and no roughing in dfm.json
        removed = (p["stock_cm3"] or 0.0) * (p["removed_pct"] or 0.0) / 100.0 if p["time_min"]["rough"] else 0.0
        fin_min = p["time_min"]["finish"] + p["time_min"]["holes"]
        for m, M in MACHINES.items():
            if route == "catalog (buy)":
                cls, why = "buy", "a catalog part in the hybrid"
            elif r["seal"] or float(h["deburr_inspect_h"]) >= 1.0:     # hours.py's SEAL list (it has D7's LP blanking cap)
                cls, why = "BYU", "sealing faces: flatness 0.025 mm, Ra 0.8 um"
            elif r["mat"] not in M["mats"]:
                cls, why = "BYU", f"{r['mat']}: not a material the maker lists without limits"
            elif not fits(p["bbox_mm"], m):
                cls, why = "BYU", "larger than the travel less clamps"
            elif lathe:
                cls, why = "lathe+", "turned first: the lab's manual lathe, then this mill"
            else:
                cls, why = "yes", ""
            d[m] = cls
            d[m + "_why"] = why
            for k, tag in ((0, "lo"), (1, "hi")):
                mrr = M["mrr"][k] * (2.0 if r["mat"] in ("misc", "acetal", "peek") else 1.0)
                run = removed / mrr / 60.0 + fin_min * M["fin"][k] / 60.0
                d[f"{m}_run_h_{tag}"] = round(run, 2)
                d[f"{m}_person_h_{tag}"] = round(r["cam"] + float(h["setup_h_3axis"]) + r["deburr"] + M["attend"][k] * run, 2)
                d[f"{m}_machine_h_{tag}"] = round(run + SETUP_PROBE_H * int(h["setups_3axis"]), 2)
        out.append(d)
    return out, R, extras


def ft1_rows():
    path = os.environ.get("FT1_HOURS")
    if path:
        text = pathlib.Path(path).read_text()
    else:
        text = subprocess.run(["git", "show", f"{FT1_REF}:{FT1_PATH}"], cwd=ROOT, check=True, capture_output=True,
                              text=True).stdout
    return list(csv.DictReader(io.StringIO(text)))


def ft1():
    out = []
    for r in ft1_rows():
        route, stock = r["route"].lower(), r["stock"].lower()
        mat = "peek" if "peek" in stock else "al6061" if "6061" in stock or "p108171" in stock else \
            "ss304" if "304" in stock else "macor" if "macor" in stock else "other"
        run = float(r["run_h"])
        d = dict(machine_kind="FT-1", id=r["pid"], part=r["name"][:70], state=r["state"], mat=mat, route=r["route"],
                 seal=r["seal"] == "True", large=r["large"] == "True", qty=int(r["qty"]), cam_h=float(r["cam_h"]),
                 setup_h=float(r["setup_h"]), deburr_h=float(r["deburr_h"]), run_h_vmc=run,
                 total_h=float(r["total_h"]), low_h=float(r["low_h"]), high_h=float(r["high_h"]),
                 mill_setups=int(r["mill_setups"] or 0))
        for m, M in MACHINES.items():
            if route.startswith(("sheet", "buy", "hand")):
                cls, why = "n/a", "sheet, bought or hand work"
            elif "edm" in route:
                cls, why = "BYU", "wire EDM outside, and a 40 mm deep pocket"
            elif d["seal"]:
                cls, why = "BYU", "O-ring gland or sealing face"
            elif "h7" in r["name"].lower():
                cls, why = "BYU", "H7 bore (the piston's): a boring head on a rigid mill"
            elif mat not in M["mats"]:
                cls, why = "BYU", f"{mat}: not on this machine"
            elif d["large"] and m != "mr1":
                cls, why = "BYU", "plate larger than the travel"
            elif "tilted" in route or "p108171" in stock:
                cls, why = "BYU", "the cube's plates: tilted setups on a large blank"
            elif "lathe" in route:
                cls, why = "lathe+", "turned first: the lab's manual lathe, then this mill"
            else:
                cls, why = "yes", ""
            d[m], d[m + "_why"] = cls, why
            for k, tag in ((0, "lo"), (1, "hi")):
                # FT-1 has programmed cycle times only (about 4 h in all); scale them by the roughing/finishing mix of the
                # full machine's small 6061 parts: x2.5-6 on a 200 W spindle, x1-1.5 on the MR-1 (ESTIMATE)
                slow = {"carvera": (2.5, 6.0), "carvera_air": (2.5, 6.0), "mr1": (1.0, 1.5)}[m][k]
                runm = run * slow
                d[f"{m}_run_h_{tag}"] = round(runm, 2)
                d[f"{m}_person_h_{tag}"] = round(d["cam_h"] + d["setup_h"] + d["deburr_h"] + M["attend"][k] * runm, 2)
                d[f"{m}_machine_h_{tag}"] = round(runm + SETUP_PROBE_H * d["mill_setups"], 2)
        out.append(d)
    return out


def totals_full(parts, R, extras):
    """What moves from the hybrid's outside list to the desktop mill, and what that does to its cost and calendar."""
    res = {}
    base = {k: dict(label=R[k]["label"].replace("catalogue", "catalog"), labor_h=R[k]["labour_h"], outside_usd=R[k]["outside_usd"],
                    materials_usd=R[k]["materials_usd"], total_usd_labor_free=R[k]["total_usd_labour_free"],
                    total_usd_at_65=R[k]["total_usd_at_65"], ready_weeks=R[k]["ready_weeks"],
                    critical=R[k]["critical"]) for k in ("c_cn", "c_us")}
    res["hybrid_on_76_parts"] = base
    res["hybrid_counts"] = dict(make=extras["n_make"], buy=extras["n_buy"], out=extras["n_out"],
                                drawings_out_h=extras["drawings_out_h"], receive_out_h=extras["receive_out_h"])
    jlc_ship = rc.JLCCNC_SHIP * 0.75
    cn_out = extras["cn_out_usd"]
    for m in MACHINES:
        moved = [p for p in parts if p["route"].startswith("outside") and p[m] == "yes"]
        moved_l = [p for p in parts if p["route"].startswith("outside") and p[m] == "lathe+"]
        byu_yes = [p for p in parts if p["route"].startswith("BYU") and p[m] in ("yes", "lathe+")]
        cn = sum(p["cn_usd"] or 0 for p in moved)
        us = sum(p["us_usd"] or 0 for p in moved)
        ship = jlc_ship * cn / cn_out if cn_out else 0.0           # shipping falls with the share of JLCCNC $ (ESTIMATE)
        eng = sum(p["eng_h"] for p in moved)
        ph = [round(sum(p[f"{m}_person_h_{t}"] for p in moved), 1) for t in ("lo", "hi")]
        mh = [round(sum(p[f"{m}_machine_h_{t}"] for p in moved), 1) for t in ("lo", "hi")]
        vmc_h = round(sum(p["total_h_vmc"] for p in moved), 1)
        M = MACHINES[m]
        capex = [M["price"][0] + M["tooling"][0], M["price"][1] + M["tooling"][1]]
        res[m] = dict(
            name=M["name"], note=M["note"], parts_moved=len(moved), parts=[short(p["part"]) for p in moved],
            lathe_first=len(moved_l), lathe_first_parts=[short(p["part"]) for p in moved_l],
            byu_parts_it_could_take=[short(p["part"]) + (" (turned first)" if p[m] == "lathe+" else "") for p in byu_yes],
            hours_at_vmc=vmc_h, person_h=ph, machine_h=mh,
            vendor_usd_saved_jlccnc=round(cn + ship), vendor_usd_saved_us=round(us),
            eng_h_saved=round(eng, 1),
            net_labor_h=[round(ph[0] - eng, 1), round(ph[1] - eng, 1)],
            capex_usd=capex,
            # labor free (students): the machine pays back only through vendor $ saved
            payback_on_full_machine_jlccnc=round((cn + ship) / capex[0], 2),
            payback_on_full_machine_us=round(us / capex[0], 2),
            # at $65/h for lab hours (the PML rate route_calcs uses)
            net_usd_at_65_jlccnc=[round(cn + ship - (ph[0] - eng) * RATE), round(cn + ship - (ph[1] - eng) * RATE)],
            net_usd_at_65_us=[round(us - (ph[0] - eng) * RATE), round(us - (ph[1] - eng) * RATE)],
            weeks_of_one_person=[round(ph[0] / HD / 5, 1), round(ph[1] / HD / 5, 1)],
        )
    return res


def totals_ft1(pieces):
    """FT-1: the shop hours set the date (PR 294: one person finishes FT-1's pieces on day 20.7, two on day 10.6)."""
    res = {}
    to_ft1 = [p for p in pieces if p["state"] in ("S1", "S2", "FT-0", "FT-1")]
    t3 = [p for p in pieces if p["state"] == "FT-1T3"]
    exp_ft1 = round(sum(p["total_h"] for p in to_ft1), 1)
    res["to_ft1_expected_h"] = exp_ft1
    res["to_ft1_low_high_h"] = [round(sum(p["low_h"] for p in to_ft1), 1), round(sum(p["high_h"] for p in to_ft1), 1)]
    res["ft1t3_expected_h"] = round(sum(p["total_h"] for p in t3), 1)
    for m in MACHINES:
        can = [p for p in to_ft1 if p[m] == "yes"]
        yes_t3 = [p for p in t3 if p[m] == "yes"]
        # one person in BYU's shop, one at the desktop mill in the lab. Largest piece first, each to whichever person
        # finishes it sooner (the mill person at the mill's high hours); the mill can cut 12 h a day, past the person's 8
        shop, mill, mach, yes = exp_ft1 - sum(p["total_h"] for p in can), 0.0, 0.0, []
        for p in sorted(can, key=lambda q: -q["total_h"]):
            shop_alone = shop + p["total_h"]
            if mill + p[f"{m}_person_h_hi"] <= shop_alone:
                mill += p[f"{m}_person_h_hi"]
                mach += p[f"{m}_machine_h_hi"]
                yes.append(p)
            else:
                shop = shop_alone
        h_yes = round(sum(p["total_h"] for p in yes), 1)
        day = round(max(shop / HD, mill / HD, mach / 12.0), 1)
        res[m] = dict(pieces_it_can_make=len(can), pieces=len(yes), ids=[p["id"] for p in yes],
                      can_ids=[p["id"] for p in can], shop_h_moved=h_yes, person_h_on_it=round(mill, 1),
                      machine_h_on_it=round(mach, 1), shop_person_h=round(shop, 1),
                      share_pct=round(100 * h_yes / exp_ft1, 1), finish_day_one_shop_person_plus_mill=day,
                      t3_pieces=len(yes_t3), t3_shop_h_moved=round(sum(p["total_h"] for p in yes_t3), 1))
    res["one_person_day"] = round(exp_ft1 / HD, 1)
    res["two_people_day_pr294"] = 10.6
    return res


def fmt_usd(x):
    return f"-${-x:,.0f}" if x < 0 else f"${x:,.0f}"


def short(name):
    return name.split(" (")[0].strip()


def write(parts, ftp, T, F):
    OUT.mkdir(parents=True, exist_ok=True)
    keys = ["machine_kind", "id", "part", "mat", "route", "seal"] + [k for m in MACHINES for k in (m, m + "_why")] + \
        ["cam_h", "setup_h", "deburr_h", "run_h_vmc"] + \
        [f"{m}_{q}_{t}" for m in MACHINES for q in ("run_h", "person_h", "machine_h") for t in ("lo", "hi")] + \
        ["total_h_vmc", "total_h", "low_h", "high_h", "state", "cn_usd", "us_usd", "eng_h"]
    with (OUT / "desktop_cnc.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
        w.writeheader()
        for r in parts + ftp:
            w.writerow(r)
    (OUT / "desktop_cnc.json").write_text(json.dumps(dict(full_machine=T, ft1=F), indent=1) + "\n")

    L = ["# A desktop CNC mill in the lab: what it could make, and what that saves", "",
         "Written by [`analysis/fabgaps/desktop_cnc.py`](../../fabgaps/desktop_cnc.py) for issue #344 (item 3). Inputs: "
         "D7's `hours.csv`, `dfm.json` and `setup_plan.json` at e68482d (76 parts), `route_calcs.py` imported for its "
         "prices and hybrid route (not re-run: its CSVs are untouched), and FT-1's `fab/out/hours.csv` on PR 294's branch "
         "at 6b02246. Machine data are the makers' pages read 2026-12-09. Hours on a desktop mill are ESTIMATES: nobody has "
         "cut these parts on one.", "",
         "## The hybrid route on today's 76 parts (route_calcs re-evaluated in memory)", "",
         "| Route | Lab hours | Outside $ | $ with labor free | Ready (weeks) | Critical path |", "|---|---|---|---|---|---|"]
    for k, v in T["hybrid_on_76_parts"].items():
        L.append(f"| {v['label']} | {v['labor_h']} | {fmt_usd(v['outside_usd'])} | {fmt_usd(v['total_usd_labor_free'])} | "
                 f"{v['ready_weeks'][0]}–{v['ready_weeks'][1]} | {v['critical']} |")
    hc = T["hybrid_counts"]
    L += ["", f"The hybrid makes {hc['make']} parts at BYU, buys {hc['buy']} as catalog parts and sends {hc['out']} out "
          f"({hc['drawings_out_h']:.1f} h of drawings and {hc['receive_out_h']:.1f} h of receiving for them).", "",
          "## Full machine: what each mill could take off the outside list", "",
          "| | Carvera | Carvera Air | Langmuir MR-1 |", "|---|---|---|---|"]
    ms = list(MACHINES)

    def row(label, fn):
        L.append(f"| {label} | " + " | ".join(fn(T[m]) for m in ms) + " |")
    row("Parts it can make that the hybrid sends out", lambda t: str(t["parts_moved"]))
    row("... and more after turning on the lab's manual lathe", lambda t: str(t["lathe_first"]))
    row("Their hours on BYU's VMC (hours.csv)", lambda t: f"{t['hours_at_vmc']} h")
    row("Lab person-hours on the desktop mill", lambda t: f"{t['person_h'][0]}–{t['person_h'][1]} h")
    row("Machine hours (cutting, probing)", lambda t: f"{t['machine_h'][0]}–{t['machine_h'][1]} h")
    row("Drawing and receiving hours no longer needed", lambda t: f"{t['eng_h_saved']} h")
    row("Vendor $ saved: JLCCNC (with its share of shipping)", lambda t: fmt_usd(t["vendor_usd_saved_jlccnc"]))
    row("Vendor $ saved: US instant quotes", lambda t: fmt_usd(t["vendor_usd_saved_us"]))
    row("Machine + tooling", lambda t: f"{fmt_usd(t['capex_usd'][0])}–{fmt_usd(t['capex_usd'][1])}")
    row("Net $ on this machine's parts at $65/h, vs JLCCNC", lambda t: f"{fmt_usd(t['net_usd_at_65_jlccnc'][1])} to "
        f"{fmt_usd(t['net_usd_at_65_jlccnc'][0])}")
    row("Net $ at $65/h, vs US quotes", lambda t: f"{fmt_usd(t['net_usd_at_65_us'][1])} to {fmt_usd(t['net_usd_at_65_us'][0])}")
    row("One person's weeks at 8 h a day", lambda t: f"{t['weeks_of_one_person'][0]}–{t['weeks_of_one_person'][1]}")
    row("Where it goes", lambda t: t["note"])
    L += ["", "Net $ is the vendor money saved less the extra lab hours at $65/h (before buying the machine). With student "
          "labor free the vendor $ saved is the whole saving; the machine and tooling are a separate, one-time cost.", ""]
    for m in ms:
        t = T[m]
        L.append(f"- **{t['name']}** makes: " + "; ".join(t["parts"]) + ".")
        if t["lathe_first_parts"]:
            L.append("  - After turning on the lab's manual lathe: " + "; ".join(t["lathe_first_parts"]) + ".")
        if t["byu_parts_it_could_take"]:
            L.append("  - Of the parts the hybrid makes at BYU, it could also cut: " + "; ".join(t["byu_parts_it_could_take"]) +
                     ". They stay at BYU in this comparison: they are the module parts that change in thermal testing.")
    L += ["", "## FT-1: the shop hours set the date", "",
          f"FT-1's pieces to FT-1 (S1, S2, FT-0, FT-1) are {F['to_ft1_expected_h']} h expected "
          f"({F['to_ft1_low_high_h'][0]}–{F['to_ft1_low_high_h'][1]} h). PR 294's shop calendar: one person finishes them "
          f"on working day {F['one_person_day']}, two people on day {F['two_people_day_pr294']}. Here one person stays in "
          "BYU's shop and a second runs the desktop mill in the lab (high hours on the mill, expected hours in the shop):", "",
          "| | Carvera | Carvera Air | Langmuir MR-1 |", "|---|---|---|---|"]

    def frow(label, fn):
        L.append(f"| {label} | " + " | ".join(fn(F[m]) for m in ms) + " |")
    frow("FT-1 pieces it can make (to FT-1)", lambda t: f"{t['pieces_it_can_make']}")
    frow("... given to it to balance the two people", lambda t: f"{t['pieces']}")
    frow("Their shop hours (expected)", lambda t: f"{t['shop_h_moved']} h ({t['share_pct']} %)")
    frow("Person-hours on the mill (high)", lambda t: f"{t['person_h_on_it']} h")
    frow("Person-hours left in BYU's shop (expected)", lambda t: f"{t['shop_person_h']} h")
    frow("Machine hours (high)", lambda t: f"{t['machine_h_on_it']} h")
    frow("FT-1's pieces done on working day", lambda t: f"{t['finish_day_one_shop_person_plus_mill']}")
    frow("FT-1T3 pieces it can make (later)", lambda t: f"{t['t3_pieces']} ({t['t3_shop_h_moved']} h)")
    L += ["", "The mill has to be delivered, set up and learned before FT-1's shop days start: the Carvera ships in "
          "7 business days (byu-vcl #424), then 1-2 weeks to set up and learn (ESTIMATE). FT-1 was chosen on "
          "2026-12-09 (decisions.md item 1), so a mill ordered with its day-0 orders cuts from about working day "
          "12-17 and misses most of FT-1's own pieces; it is in time for FT-1T3's, which are made while FT-1 is "
          "commissioned.", ""]
    for m in ms:
        L.append(f"- {MACHINES[m]['name']} can make " + ", ".join(F[m]["can_ids"]) + "; given " + ", ".join(F[m]["ids"]))
    (OUT / "desktop_cnc.md").write_text("\n".join(L) + "\n")


def main():
    parts, R, extras = full_machine()
    ftp = ft1()
    T = totals_full(parts, R, extras)
    F = totals_ft1(ftp)
    write(parts, ftp, T, F)
    print(json.dumps(dict(full={m: {k: T[m][k] for k in ("parts_moved", "lathe_first", "hours_at_vmc", "person_h",
                                                       "machine_h", "vendor_usd_saved_jlccnc", "vendor_usd_saved_us",
                                                       "eng_h_saved", "net_usd_at_65_jlccnc", "net_usd_at_65_us")}
                               for m in MACHINES},
                          hybrid=T["hybrid_on_76_parts"], counts=T["hybrid_counts"],
                          ft1={k: v for k, v in F.items()}), indent=1))


if __name__ == "__main__":
    main()
