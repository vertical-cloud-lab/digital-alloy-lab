"""Tables for the README (issue 389): the three-mesh studies, the sweep's best points and the options.

  python report.py        # writes out/report.md and refreshes the options table in README.md (between its markers)
"""
from __future__ import annotations

import csv
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"

SHOW = [("sheet_mean_3mm_m_s", "sheet 3 mm, mean (m/s)", 1, 2), ("sheet_min_3mm_m_s", "slowest (m/s)", 1, 2),
        ("share_plate_ge_2p5_3mm", "plate ≥ 2.5 m/s (%)", 100, 1), ("tau_max_plate_Pa", "peak shear, plate (Pa)", 1, 3),
        ("tau_p99_plate_Pa", "99th pct shear (Pa)", 1, 3), ("tau_max_build_Pa", "peak shear, build area (Pa)", 1, 3),
        ("frac_plate_tau_gt_0p118", "plate over 0.118 Pa (%)", 100, 2), ("tau_max_upstream_2mm_Pa", "peak shear before the plate, from 2 mm past the exit (Pa)", 1, 3),
        ("fume_caught", "fume caught (%)", 100, 1), ("spatter_back_on_build_AlSi10Mg", "AlSi10Mg spatter back on the part (%)", 100, 2),
        ("spatter_back_on_build_316L", "316L spatter back (%)", 100, 2), ("p_exit_total_Pa", "exit total pressure (Pa)", 1, 1)]


def study_table(name: str) -> str:
    st = json.loads((OUT / "studies" / f"{name}.json").read_text())
    L = st["levels"]
    have = [l for l in ("xcoarse", "coarse", "medium", "fine") if l in L]
    hdr = "| metric | " + " | ".join(f"{l} ({L[l]['cells']:,} cells)" for l in have) + \
        " | convergence | GCI fine (Celik; Roy) | extrapolated |\n"
    hdr += "|---|" + "---|" * len(have) + "---|---|---|\n"
    rows = []
    g = st.get("gci", {})
    for k, lab, sc, nd in SHOW:
        if not all(k in L[l]["metrics"] for l in have):
            continue
        vals = [f"{L[l]['metrics'][k] * sc:.{nd}f}" for l in have]
        gg = g.get(k, {})
        kind = gg.get("kind", "")
        gci = "–"
        ext = "–"
        if gg.get("gci_fine") is not None:
            gci = f"{100 * gg['gci_fine']:.1f} %"
            if gg.get("gci_fine_roy") is not None:
                gci += f"; {100 * gg['gci_fine_roy']:.1f} %"
            if gg.get("f_ext") is not None:
                ext = f"{gg['f_ext'] * sc:.{nd}f}"
        if gg.get("p") is not None and gg.get("gci_fine") is not None:
            kind += f" (p {gg['p']:.2f})"
        rows.append(f"| {lab} | " + " | ".join(vals) + f" | {kind} | {gci} | {ext} |")
    extra = []
    for l in have:
        extra.append(f"{l}: p residual {L[l].get('p_residual_last')}, y+ max {L[l].get('yplus_floor_max')}, "
                     f"checkMesh {'OK' if L[l].get('checkMesh_ok') else 'not OK'}")
    return hdr + "\n".join(rows) + "\n\n" + "; ".join(extra) + "\n"


def sweep_table(plate="T3", n=8) -> str:
    p = OUT / f"sweep_{plate}.csv"
    if not p.exists():
        return ""
    rows = list(csv.DictReader(p.open()))[:n]
    cols = ["name", "h", "z0", "theta", "gap", "lpm", "col_z1", "col_gap", "mean_3mm", "min_3mm", "share_ge_2p5_3mm",
            "tau_max_Pa", "fume_caught", "objective"]
    s = "| " + " | ".join(cols) + " |\n|" + "---|" * len(cols) + "\n"
    for r in rows:
        s += "| " + " | ".join(r[c] for c in cols) + " |\n"
    return s


def options_table() -> str:
    rows = list(csv.DictReader((HERE / "options.csv").open()))
    s = ("| option | cost, expected (USD) | lead, expected (days) | safety | argon (L/min) | sheet 3 mm mean (m/s) | plate ≥ 2.5 m/s (%) "
         "| peak shear (Pa) | fume caught (%) | supply (kPa) |\n|---|---|---|---|---|---|---|---|---|---|\n")
    for r in rows:
        m = json.loads(r["function_metrics"])
        s += (f"| {r['option_id']} | {float(r['cost_exp_usd']):,.0f} | {r['lead_days_exp']} | {r['safety_pass']} | "
              f"{m.get('argon_L_min', '')} | {m.get('gas_sheet_speed_mean_m_s', '')} | {m.get('gas_share_at_2p5_m_s_pct', '')} | "
              f"{m.get('gas_bed_shear_max_Pa', '')} | {m.get('gas_fume_caught_pct', '')} | {m.get('supply_pressure_kPa', '')} |\n")
    return s


PLATE_ORDER = {"T3": 0, "BAR1": 1, "D40": 2, "D25": 3}


def readme_table() -> str:
    """The options, plate by plate, lowest peak shear first: the README's summary (fine mesh, or the finest run)."""
    rows = list(csv.DictReader((HERE / "options.csv").open()))

    def key(r):
        m = json.loads(r["function_metrics"])
        t = m.get("gas_bed_shear_max_Pa")
        return (PLATE_ORDER.get(m.get("plate"), 9), t if isinstance(t, (int, float)) else 9.0, float(r["cost_exp_usd"]))

    s = ("| option | plate | expected cost (USD) | expected lead (days) | argon (L/min) | peak shear, plate / bars (Pa) "
         "| plate at ≥ 2.5 m/s, 3 mm up (%) | fume caught (%) | AlSi10Mg spatter back on the build area (%) | supply (kPa) "
         "| safety |\n|---|---|---|---|---|---|---|---|---|---|---|\n")
    for r in sorted(rows, key=key):
        m = json.loads(r["function_metrics"])
        t, b = m.get("gas_bed_shear_max_Pa"), m.get("gas_build_shear_max_Pa")
        tb = "running" if t is None else (f"{t:.3f} / {b:.3f}" if isinstance(b, (int, float)) else f"{t:.3f}")
        f = lambda k, nd: (f"{m[k]:.{nd}f}" if isinstance(m.get(k), (int, float)) else "")
        s += (f"| `{r['option_id']}` | {m.get('plate', '')} | {float(r['cost_exp_usd']):,.0f} | {r['lead_days_exp']} | "
              f"{m.get('argon_L_min', '')} | {tb} | {f('gas_share_at_2p5_m_s_pct', 0)} | {f('gas_fume_caught_pct', 1)} | "
              f"{f('spatter_back_on_build_AlSi10Mg_pct', 1)} | {f('supply_pressure_kPa', 1)} | {r['safety_pass']} |\n")
    return s


def _conv(g: dict) -> str:
    if not g:
        return ""
    k = g.get("kind", "")
    if k == "flat":
        return "flat"
    if g.get("gci_fine") is not None:
        roy = 100 * g["gci_fine_roy"] if g.get("gci_fine_roy") is not None else None
        r = "" if roy is None else (f"; {roy:.1f} % Roy" if roy < 10 else f"; {roy:.0f} % Roy")
        return f"GCI {100 * g['gci_fine']:.1f} %{r}"
    return {"oscillatory": "oscillates", "monotone, not converging": "not converging",
            "monotone, no order found": "monotone, no order", "flat": "flat"}.get(k, k)


def mesh_table() -> str:
    """Every study's three meshes: the cells, and the plate's peak shear, the share at 2.5 m/s and the fume caught on
    each, with the convergence class (GCI where the series converges)."""
    s = ("| study | meshes | cells (thousands) | peak shear on the plate (Pa) | | plate at ≥ 2.5 m/s (%) | | fume caught (%) | |\n"
         "|---|---|---|---|---|---|---|---|---|\n")
    for p in sorted((OUT / "studies").glob("*.json")):
        st = json.loads(p.read_text())
        L = st["levels"]
        have = [l for l in ("xcoarse", "coarse", "medium", "fine") if l in L]
        if not have:
            continue
        g = st.get("gci", {})
        def vals(k, sc, nd):
            return " / ".join(f"{L[l]['metrics'][k] * sc:.{nd}f}" if L[l]["metrics"].get(k) is not None else "–"
                              for l in have)
        s += (f"| [`{st['name']}`](out/studies/{p.name}) | {' / '.join(have)} | "
              f"{' / '.join(str(round(L[l]['cells'] / 1000)) for l in have)} | "
              f"{vals('tau_max_plate_Pa', 1, 3)} | {_conv(g.get('tau_max_plate_Pa', {}))} | "
              f"{vals('share_plate_ge_2p5_3mm', 100, 0)} | {_conv(g.get('share_plate_ge_2p5_3mm', {}))} | "
              f"{vals('fume_caught', 100, 1)} | {_conv(g.get('fume_caught', {}))} |\n")
    return s


def _splice(txt: str, tag: str, body: str) -> str:
    a, b = f"<!-- {tag} -->", f"<!-- /{tag} -->"
    if a in txt and b in txt:
        head, rest = txt.split(a, 1)
        _, tail = rest.split(b, 1)
        return head + a + "\n" + body + b + tail
    return txt


def refresh_readme():
    p = HERE / "README.md"
    txt = p.read_text()
    txt = _splice(txt, "options-table", readme_table())
    txt = _splice(txt, "mesh-table", mesh_table())
    p.write_text(txt)


def main():
    refresh_readme()
    parts = ["# Tables (generated by report.py)\n"]
    parts.append("## Options\n\n" + options_table())
    for p in sorted((OUT / "studies").glob("*.json")):
        parts.append(f"## Study {p.stem}\n\n" + study_table(p.stem))
    parts.append("## Sweep, T3, best points (2D)\n\n" + sweep_table())
    (OUT / "report.md").write_text("\n".join(parts))
    print(OUT / "report.md")


if __name__ == "__main__":
    main()
