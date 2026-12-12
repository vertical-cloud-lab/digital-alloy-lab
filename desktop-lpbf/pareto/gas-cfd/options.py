"""options.csv for the gas area (issue 389): one row per gas layout evaluated (a nozzle and its collector, on a plate,
at a flow), in the shared format of the Pareto runs. Costs from quotes and live reads (parts below, each with its
source); CFD metrics from the three-mesh studies in out/studies/ (the fine mesh's value, with the GCI or the
three meshes' band), or, where a study is missing, from the sweep's 2D model (said so in the row).

  python options.py          # writes options.csv and out/options_table.md
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import families as F  # noqa: E402

TAX = 0.0745              # Provo sales tax, as desktop-lpbf/fast-track/lean/README.md
COLS = ["option_id", "area", "description", "vendor", "part_numbers", "qty", "cost_low_usd", "cost_exp_usd",
        "cost_high_usd", "lead_days_low", "lead_days_exp", "lead_days_high", "byu_hours", "safety_pass", "safety_notes",
        "function_metrics", "status", "source_url", "read_utc", "notes"]
SIB = "origin/claude/pareto-outsourced-parts-20261212 @ af4ababa, desktop-lpbf/pareto/outsourced-parts/options.csv"
PRINTED = "desktop-lpbf/fast-track/printed/quotes/summary.csv (Craftcloud and JLC3DP, read 2026-12-11)"

VENDOR_CSV = HERE / "vendor" / "vendor_reads.csv"


def vendor_reads():
    if not VENDOR_CSV.exists():
        return {}
    out = {}
    with VENDOR_CSV.open() as f:
        for r in csv.DictReader(f):
            out[(r["item_key"], r["part_number"])] = r
    return out


def part(vendor, pn, qty, low, exp, high, lead, status, src, read, note="", taxed=False, ship=0.0):
    """A bought or made line. lead = (low, exp, high) calendar days to BYU. taxed: the price already has tax."""
    return dict(vendor=vendor, pn=pn, qty=qty, low=low, exp=exp, high=high, lead=lead, status=status, src=src, read=read,
                note=note, taxed=taxed, ship=ship)


# ------------------------------------------------------------------------------------------------------- the hardware
def P_ref_screens():
    return [part("McMaster-Carr", "304 wire cloth 100 x 100 mesh, 0.0045 in. wire, 12 x 12 in. (MK-27e, cut by hand)", 1,
                 25.0, 35.0, 50.0, (2, 3, 5), "estimate", "desktop-lpbf/fast-track/flat/README.md (MK-27e bought)", "",
                 "price class of McMaster 304 100-mesh cloth; replaced by the live read when present", ship=10.0),
            part("McMaster-Carr", "Ø4 x 12 mm 18-8 dowel pin, m6 (MK-27f)", 1, 8.0, 10.0, 14.0, (2, 3, 5), "estimate",
                 "desktop-lpbf/fast-track/flat/README.md (MK-27f bought)", "", "a pack of pins")]


def P_peek():
    return [part("JLCCNC", "MK-27b PEEK base plate (nozzle), as drawn", 1, 13.57, 13.57, 20.36, (14, 15, 21), "quote", SIB,
                 "2026-12-11T04:35:56Z", "MP-MK-27b-jlccnc-standard"),
            part("JLCCNC", "MK-27d PEEK base plate (collector), as drawn (estimate: as MK-27b)", 1, 13.57, 13.57, 20.36,
                 (14, 15, 21), "estimate", SIB, "2026-12-11T04:35:56Z", "MK-27d was not quoted; taken as MK-27b")]



REPO_FIX2 = {"from_repo": "analysis/out/cfd/ft1t3.json fix2 (the full CAD, snappyHexMesh, 3 meshes) and "
                          "analysis/out/configurations/README.md section 3",
             "sheet_mean_3mm_repo": "2.85-2.88 m/s", "plate_share_ge_2p5_m_s_3mm_repo": "80-90 %",
             "build_area_share_ge_2p5_m_s_3mm_repo": "82-91 %", "shear_peak_build_area_repo": "0.103-0.142 Pa",
             "shear_peak_plate_repo": "0.145-0.155 Pa", "plate_share_over_0p118_Pa_repo": "0.4-0.7 %",
             "fume_caught_repo": "84-93 %", "spatter_back_on_build_AlSi10Mg_repo": "5.7-5.9 %",
             "feed_static_at_fitting_over_ports_repo": "1.97-2.19 kPa"}

HW = []

# 1. the reference, machined at Xometry (standard tier)
HW.append(dict(
    key="REF-XOMETRY", plate="T3", study="REF_T3",
    desc="Current slot nozzle and collector as drawn (MK-27a/c, fix 2: three 100-mesh 304 screens across the slot "
         "channel and a Ø4 deflector pin), CNC 6061 at Xometry's standard tier, PEEK base plates from JLCCNC; 120 x 4 "
         "slot at z 2-6 mm, 7 mm before the plate, 86 L/min",
    parts=[part("Xometry", "MK-27a nozzle body (CNC 6061, standard tier)", 1, 370.61, 370.61, 403.96, (14, 14, 16), "quote",
                SIB + " (MP-MK-27a-xometry-standard)", "2026-12-11T17:38:38Z"),
           part("Xometry", "MK-27c collector body (CNC 6061, standard tier)", 1, 421.14, 421.14, 459.04, (9, 9, 15), "quote",
                SIB + " (MP-MK-27c-xometry-standard)", "2026-12-11T17:38:38Z")] + P_peek() + P_ref_screens(),
    lpm=86, metrics_extra=REPO_FIX2,
    byu_hours=2.5, byu_note="cut and stack the three screens and two spacers (0.83 h, flat/README.md), press the pin "
    "(0.1 h), fit, seal and check (about 1.5 h, estimate)",
    family="REF"))
# 2. the reference, DMLS AlSi10Mg (Craftcloud fastest)
HW.append(dict(
    key="REF-DMLS", plate="T3", study="REF_T3",
    desc="Current slot nozzle and collector (MK-27a/c with fix 2) printed in DMLS AlSi10Mg (Craftcloud's fastest offer), "
         "faced, reamed and tapped at BYU; screens and pin as drawn; 86 L/min",
    parts=[part("Craftcloud (AIRMASTEC)", "MK-27a nozzle body, DMLS AlSi10Mg", 1, 83.61, 83.61, 91.97, (9, 11, 15), "quote",
                PRINTED + "; " + SIB + " (MP-MK-27a-print-craftcloud-alsi10mg-dmls-fastest)", "2026-12-11", taxed=False),
           part("Craftcloud (GLINK TECHNOLOGY)", "MK-27c collector body, DMLS AlSi10Mg", 1, 81.75, 81.75, 89.93, (9, 11, 15),
                "quote", PRINTED, "2026-12-11")] + P_peek() + P_ref_screens(),
    lpm=86, metrics_extra=REPO_FIX2,
    byu_hours=4.5, byu_note="face the two bases, ream the holes and tap (about 1 h a part, printed/README.md), screens "
    "and pin (0.9 h), fit and check (1.5 h, estimate)",
    family="REF"))
HW.append(dict(
    key="REF-JLCCNC", plate="T3", study="REF_T3",
    desc="Current slot nozzle and collector (MK-27a/c with fix 2), CNC 6061 at JLCCNC (quoted without the drawing's "
         "tolerance callouts); screens and pin as drawn; 86 L/min",
    parts=[part("JLCCNC", "MK-27a nozzle body (CNC 6061)", 1, 41.83, 41.83, 62.74, (14, 15, 21), "quote",
                SIB + " (MP-MK-27a-jlccnc-standard)", "2026-12-11T04:12:14Z"),
           part("JLCCNC", "MK-27c collector body (CNC 6061)", 1, 43.61, 43.61, 65.41, (14, 15, 21), "quote",
                SIB + " (MP-MK-27c-jlccnc-standard)", "2026-12-11T04:12:14Z")] + P_peek() + P_ref_screens(),
    lpm=86, metrics_extra=REPO_FIX2,
    byu_hours=3.0, byu_note="screens and pin (0.9 h), check the distributor holes and slot against the drawing (the quote "
    "has no tolerance callouts), fit and check (estimate)",
    family="REF"))


# 4. an even slot from a DMLS nozzle with a printed straightener (no hand-cut screens, no pin), DMLS collector
HW.append(dict(
    key="EVEN-DMLS", plate="T3", study="U120_T3",
    desc="DMLS AlSi10Mg slot nozzle redrawn with a printed flow straightener in place of the screens and the pin "
         "(a tapered plenum, a lattice or honeycomb strip of about 300 Pa, then a 2:1 contraction to the 120 x 4 "
         "exit), and the MK-27c collector printed; CFD of an even 120 x 4 slot at z 2-6 mm, 7 mm before the plate, "
         "86 L/min, 5 % turbulence",
    parts=[part("Craftcloud (estimate: MK-27a's fastest DMLS offer)", "redrawn T3 nozzle, DMLS AlSi10Mg", 1, 59.41, 83.61,
                120.0, (9, 11, 25), "estimate", PRINTED + " (MK-27a, same envelope)", "2026-12-11",
                "a new part needs its own quote; MK-27a's offers are the basis, +40 % at the high end for the lattice"),
           part("Craftcloud (GLINK TECHNOLOGY)", "MK-27c collector body, DMLS AlSi10Mg", 1, 59.41, 81.75, 89.93, (9, 11, 25),
                "quote", PRINTED, "2026-12-11")] + P_peek(),
    lpm=86, byu_hours=3.5, byu_note="face the bases, ream, tap (about 1 h a part), fit and check (1.5 h, estimate)",
    notes="Design work (not BYU shop time) and one bench check of the printed straightener's pressure drop and the exit's "
          "evenness, as ft1t3.md asks of the screen pack.",
    family="SLOT"))


def build_rows(studies: dict, extra_rows=()):
    rows = []
    for hw in HW:
        rows.append(row_from(hw, studies))
    rows += list(extra_rows)
    return rows


def money(parts, which):
    tot = 0.0
    for p in parts:
        v = p[which] * p["qty"]
        if not p["taxed"]:
            v *= 1 + TAX
        tot += v + (p["ship"] if which != "low" else 0.0)
    return round(tot, 2)


def fmt_metrics(st: dict | None, extra: dict | None = None) -> dict:
    out = {}
    if st:
        L = st["levels"]
        lev = "fine" if "fine" in L else ("medium" if "medium" in L else "coarse")
        m = L[lev]["metrics"]
        units = {"sheet_mean_3mm_m_s": ("sheet_mean_3mm", "m/s", 2), "sheet_min_3mm_m_s": ("sheet_min_3mm", "m/s", 2),
                 "share_plate_ge_2p5_3mm": ("plate_share_ge_2p5_m_s_3mm", "%", 1),
                 "share_build_ge_2p5_3mm": ("build_area_share_ge_2p5_m_s_3mm", "%", 1),
                 "tau_max_plate_Pa": ("shear_peak_plate", "Pa", 3), "tau_mean_plate_Pa": ("shear_mean_plate", "Pa", 3),
                 "tau_max_build_Pa": ("shear_peak_build_area", "Pa", 3),
                 "frac_plate_tau_gt_0p118": ("plate_share_over_0p118_Pa", "%", 2),
                 "fume_caught": ("fume_caught", "%", 1),
                 "spatter_back_on_build_AlSi10Mg": ("spatter_back_on_build_AlSi10Mg", "%", 1),
                 "spatter_back_on_build_316L": ("spatter_back_on_build_316L", "%", 1),
                 "p_exit_total_Pa": ("exit_total_pressure_over_box", "Pa", 0)}
        for k, (nm, u, nd) in units.items():
            if k in m:
                v = m[k] * (100 if u == "%" else 1)
                out[nm] = f"{v:.{nd}f} {u}"
        out["mesh"] = f"{lev} of 3 ({L[lev]['cells']:,} cells)" if len(L) == 3 else f"{lev} ({L[lev]['cells']:,} cells; {len(L)} of 3 meshes run)"
        g = st.get("gci", {})
        for k, nm in (("tau_max_plate_Pa", "shear_peak_plate"), ("share_plate_ge_2p5_3mm", "plate_share_ge_2p5_m_s_3mm"),
                      ("sheet_mean_3mm_m_s", "sheet_mean_3mm")):
            if k in g:
                gg = g[k]
                if gg.get("gci_fine") is not None:
                    out[nm + "_gci"] = f"{100 * gg['gci_fine']:.1f} % (p {gg['p']})"
                elif gg.get("band"):
                    sc = 100 if k.startswith("share") else 1
                    out[nm + "_3_meshes"] = f"{gg['band'][0] * sc:.3g}-{gg['band'][1] * sc:.3g} ({gg['kind']})"
    if extra:
        out.update(extra)
    return out


def row_from(hw: dict, studies: dict) -> dict:
    parts = hw["parts"]
    st = studies.get(hw["study"])
    lead = [max(p["lead"][i] for p in parts) for i in range(3)]
    lead = [v + (1 if hw.get("byu_hours", 0) > 0 else 0) for v in lead]
    status = "simulation" if (st or hw.get("metrics_extra")) else "estimate"
    if any(p["status"] == "estimate" for p in parts):
        cost_status = "with estimates"
    else:
        cost_status = "quotes"
    fm = fmt_metrics(st, hw.get("metrics_extra"))
    fm["argon"] = f"{hw.get('lpm', 'n/a')} L/min"
    if hw.get("supply_Pa") is not None:
        fm["supply_pressure_over_box"] = f"{hw['supply_Pa']:.0f} Pa"
    reads = sorted({p["read"] for p in parts if p["read"]})
    return dict(
        option_id=f"GAS-{hw['plate']}-{hw['key']}", area="gas", description=hw["desc"],
        vendor="; ".join(dict.fromkeys(p["vendor"] for p in parts)),
        part_numbers="; ".join(f"{p['pn']} x{p['qty']}" for p in parts), qty=1,
        cost_low_usd=money(parts, "low"), cost_exp_usd=money(parts, "exp"), cost_high_usd=money(parts, "high"),
        lead_days_low=lead[0], lead_days_exp=lead[1], lead_days_high=lead[2], byu_hours=hw.get("byu_hours", 0),
        safety_pass=hw.get("safety_pass", "yes"), safety_notes=hw.get("safety_notes", "argon only, no change to the box's "
                                                                   "O2 monitoring or interlocks; metal near the 200 C plate"),
        function_metrics=json.dumps(fm), status=status,
        source_url=" | ".join(dict.fromkeys(p["src"] for p in parts)), read_utc="; ".join(reads),
        notes=f"costs: {cost_status}, Provo tax 7.45 % added where not shown; BYU hours: {hw.get('byu_note', '')}. "
              f"CFD: {'study ' + hw['study'] if st else 'not yet run'}. " + hw.get("notes", ""))


def load_studies():
    out = {}
    for p in (HERE / "out" / "studies").glob("*.json"):
        out[p.stem] = json.loads(p.read_text())
    return out


def main():
    studies = load_studies()
    rows = build_rows(studies)
    with (HERE / "options.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "rows")


if __name__ == "__main__":
    main()
