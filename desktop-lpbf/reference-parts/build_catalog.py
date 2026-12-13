"""Write catalog.csv and catalog.md from catalog_source.jsonl and the reconstructions' part.yaml files.

    python desktop-lpbf/reference-parts/build_catalog.py

catalog_source.jsonl holds one JSON object per part (fields below). Numbers in its text fields carry source tags
like [S1] that point at the row's own `sources` list, or "(est.)". Each reconstruction folder's part.yaml (written
by its build.py) names its catalog row in `catalog_id`; its FT-1 fit and fidelity grade are pulled in here.
"""
import csv
import json
import re
from collections import Counter
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
FIELDS = [
    ("part", "Part"), ("oem", "OEM / prime"), ("program", "Program / vehicle"), ("supplier", "Printed by"),
    ("system_category", "System"), ("subsystem", "Subsystem"), ("function", "Function"),
    ("connects_to", "Connects to"), ("process", "Process"), ("machine", "Machine"), ("material", "Material"),
    ("post_processing", "Heat treatment, HIP, finishing"), ("size", "Size"), ("mass", "Mass"),
    ("build_orientation", "Build orientation"), ("parts_replaced", "Parts replaced"), ("savings", "Savings"),
    ("req_temperature", "Temperature"), ("req_pressure", "Pressure"), ("req_loads", "Loads"),
    ("req_fatigue_life", "Fatigue / life"), ("req_vibration", "Vibration"), ("fluids", "Fluids"),
    ("certification", "Certification"), ("standards", "Standards / specs"), ("test_history", "Test history"),
    ("flight_history", "Flight history"), ("qual_data", "Qualification data (allowables, NDE, tensile, fatigue)"),
    ("status", "Status"), ("geometry_evidence", "Geometry evidence"), ("notes", "Notes"),
]
SYSTEM_ORDER = ["engine", "rocket", "spacecraft", "airframe", "cabin", "rotorcraft", "missile", "uav",
                "hypersonic", "ground-test"]


def process_class(p):
    p = (p or "").lower()
    for key, cls in (("binder", "binder jet"), ("cold", "cold spray"), ("friction", "friction-stir AM"),
                     ("waam", "WAAM (wire-arc DED)"), ("ebam", "EB-wire DED (EBAM)"), ("wire-eb", "EB-wire DED (EBAM)"),
                     ("plasma", "plasma-wire DED (RPD)"), ("rpd", "plasma-wire DED (RPD)"),
                     ("wire-laser", "laser-wire DED"), ("ded-powder", "powder DED"), ("ded", "DED (other)"),
                     ("ebm", "EBM (EB-PBF)"), ("lpbf", "LPBF"), ("dmls", "LPBF"), ("slm", "LPBF")):
        if key in p:
            return cls
    return "other / not stated"


def material_class(m):
    m = (m or "").lower()
    rules = (("tial", "titanium aluminide"), ("aluminide", "titanium aluminide"), ("grcop", "copper alloy"),
             ("copper", "copper alloy"), ("cucr", "copper alloy"), ("c-18150", "copper alloy"), ("c18150", "copper alloy"),
             ("scalmalloy", "aluminum alloy"), ("alsi", "aluminum alloy"), ("aluminum", "aluminum alloy"),
             ("aluminium", "aluminum alloy"), ("f357", "aluminum alloy"), ("a20x", "aluminum alloy"),
             ("ti-6", "titanium alloy"), ("titanium", "titanium alloy"), ("ti64", "titanium alloy"),
             ("cobalt", "cobalt-chrome"), ("co-cr", "cobalt-chrome"), ("cocr", "cobalt-chrome"),
             ("grx-810", "nickel superalloy"), ("grx810", "nickel superalloy"), ("in939", "nickel superalloy"),
             ("in-939", "nickel superalloy"), ("mar-m", "nickel superalloy"), ("cmsx", "nickel superalloy"),
             ("superalloy", "nickel superalloy"), ("invar", "iron-nickel (Invar)"),
             ("inconel", "nickel superalloy"), ("in718", "nickel superalloy"), ("in625", "nickel superalloy"),
             ("718", "nickel superalloy"), ("625", "nickel superalloy"), ("nickel", "nickel superalloy"),
             ("hastelloy", "nickel superalloy"), ("haynes", "nickel superalloy"), ("hr-1", "iron-nickel (NASA HR-1)"),
             ("iron-nickel", "iron-nickel (NASA HR-1)"), ("platinum", "precious metal"), ("niobium", "refractory"),
             ("c103", "refractory"), ("tungsten", "refractory"), ("tantalum", "refractory"), ("refractory", "refractory"),
             ("steel", "steel"), ("stainless", "steel"), ("maraging", "steel"), ("17-4", "steel"), ("15-5", "steel"),
             ("316", "steel"), ("347", "steel"), ("304", "steel"), ("magnesium", "magnesium alloy"),
             ("pt-rh", "precious metal"), ("rhodium", "precious metal"), ("iridium", "precious metal"))
    for key, cls in rules:
        if key in m:
            return cls
    return "not stated"


def status_class(s):
    s = (s or "").lower()
    for key in ("production", "flown", "tested", "certified", "development"):
        if key in s:
            return {"certified": "production"}.get(key, key)
    return "not stated"


def fmt_sources(srcs):
    out = []
    for s in srcs or []:
        bits = [s.get("title", ""), ", ".join(x for x in (s.get("org", ""), s.get("date", "")) if x)]
        line = f"{s.get('id')}: {bits[0]} ({bits[1]}; {s.get('kind', '')}; {s.get('license', '')}) {s.get('url', '')}"
        if s.get("shows"):
            line += f" — shows: {s['shows']}"
        out.append(line)
    return " || ".join(out)


def load_recons():
    rec = {}
    for y in sorted(HERE.glob("*/part.yaml")):
        d = yaml.safe_load(y.read_text())
        rec.setdefault(d.get("catalog_id") or y.parent.name, []).append((y.parent.name, d))
    return rec


def size_note(r):
    return (r.get("size") or "").strip()


def main():
    rows = [json.loads(l) for l in (HERE / "catalog_source.jsonl").read_text().splitlines() if l.strip()]
    recons = load_recons()
    order = {k: i for i, k in enumerate(SYSTEM_ORDER)}
    # within each system: best geometry first (grade A..D), then strongest qualification (flown, production,
    # tested, development, not stated), then maker
    g_rank = {"A": 0, "B": 1, "C": 2, "D": 3}
    s_rank = {"flown": 0, "production": 1, "tested": 2, "development": 3, "not stated": 4}

    def best_grade(r):
        rc = recons.get(r["slug"], [])
        return min((g_rank.get(d["fidelity"]["grade"], 4) for _, d in rc), default=5)

    rows.sort(key=lambda r: (order.get(r.get("system_category"), 99), best_grade(r),
                             s_rank.get(status_class(r.get("status")), 4), r.get("oem", ""), r["slug"]))
    out_rows = []
    for i, r in enumerate(rows, 1):
        rid = f"P{i:03d}"
        rc = recons.get(r["slug"], [])
        if rc:
            folder, d = rc[0]
            fit = d["ft1"]
            fit_txt = fit["verdict"]
            best = fit["beds"][fit["best_bed"]]
            scale_txt = ("full size" if fit["fits_full_size_on"] else
                         f"{fit['best_scale']:.3g}x on {fit['best_bed']} (up axis {best['up_axis']}), "
                         f"or a full-size section: {d.get('section_suggestion', 'see part.yaml')}")
            fine = "; ".join(fit["fine_features"])
            recon = ", ".join(f"{f}/" for f, _ in rc)
            grade = "/".join(dd["fidelity"]["grade"] for _, dd in rc)
        else:
            fit_txt, scale_txt, fine, recon, grade = ("not reconstructed yet; " + (size_note(r) or "size not published")), "", "", "", ""
        o = {"id": rid, "slug": r["slug"]}
        for k, _ in FIELDS:
            o[k] = r.get(k, "")
        o["process_class"] = process_class(r.get("process"))
        o["material_class"] = material_class(r.get("material"))
        o["status_class"] = status_class(r.get("status"))
        o["sources"] = fmt_sources(r.get("sources"))
        o["ft1_fit"] = fit_txt
        o["ft1_scale_or_section"] = scale_txt
        o["ft1_fine_features"] = fine
        o["reconstruction"] = recon
        o["fidelity"] = grade
        out_rows.append((o, r))
    cols = list(out_rows[0][0].keys())
    with (HERE / "catalog.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for o, _ in out_rows:
            w.writerow(o)
    # ---- markdown
    md = []
    md.append("# Aerospace parts made by metal additive manufacturing: catalog\n")
    md.append("Generated by `build_catalog.py` from `catalog_source.jsonl` and each reconstruction's `part.yaml`; "
              "the same rows are in [`catalog.csv`](catalog.csv). Issue 430.\n")
    md.append("**How to read it.** Each number in a row carries a tag such as `[S2]` pointing at that row's own "
              "source list, or is marked `(est.)`. Sources are cited by link and figure; no third-party image is "
              "committed unless it is public domain or openly licensed. FT-1's beds: the T3 plate (112 × 51 mm, "
              "11 mm builds), the Ø40 plate (15 mm builds) and the Ø25 sleeve, each used with a 2 mm margin (our "
              "estimate). Fidelity grades: **A** maker's CAD, **B** dimensioned drawing or stated dimensions, "
              "**C** figures or photos scaled from a known dimension, **D** an envelope or plausible shape.\n")
    def counts(key, title):
        c = Counter(o[key] for o, _ in out_rows)
        md.append(f"\n**By {title}:** " + ", ".join(f"{k} {v}" for k, v in c.most_common()) + "\n")
    md.append(f"\n## Counts ({len(out_rows)} parts)\n")
    counts("system_category", "system")
    counts("process_class", "process")
    counts("material_class", "material")
    counts("status_class", "status")
    md.append("\n## Index\n")
    md.append("| ID | Part | OEM / program | System | Process | Material | Status | FT-1 | Reconstruction |")
    md.append("|---|---|---|---|---|---|---|---|---|")
    def cell(x, n=90):
        x = re.sub(r"\s+", " ", str(x or "")).replace("|", "/")
        return x if len(x) <= n else x[: n - 1] + "…"
    for o, r in out_rows:
        link = f"[{o['reconstruction'].split(',')[0].strip()}]({o['reconstruction'].split(',')[0].strip()}RECONSTRUCTION.md) ({o['fidelity']})" if o["reconstruction"] else ""
        md.append(f"| [{o['id']}](#{o['id'].lower()}) | {cell(o['part'], 70)} | {cell(o['oem'], 30)} / {cell(o['program'], 40)} | "
                  f"{o['system_category']} | {o['process_class']} | {o['material_class']} | {o['status_class']} | "
                  f"{cell(o['ft1_fit'], 60)} | {link} |")
    current = None
    for o, r in out_rows:
        if o["system_category"] != current:
            current = o["system_category"]
            md.append(f"\n## {current.capitalize() if current else 'Other'}\n")
        md.append(f"\n### {o['id']}\n")
        md.append(f"**{o['part']}** — {o['oem']}, {o['program']} (`{o['slug']}`)\n")
        for k, label in FIELDS[3:]:
            v = o.get(k)
            if v and k not in ("system_category",):
                md.append(f"- **{label}:** {v}")
        md.append(f"- **FT-1:** {o['ft1_fit']}" + (f"; {o['ft1_scale_or_section']}" if o["ft1_scale_or_section"] else ""))
        if o["ft1_fine_features"]:
            md.append(f"- **Fine features:** {o['ft1_fine_features']}")
        if o["reconstruction"]:
            md.append(f"- **Reconstruction:** {o['reconstruction']} (fidelity {o['fidelity']})")
        md.append("- **Sources:**")
        for s in r.get("sources") or []:
            md.append(f"  - {s.get('id')}: [{s.get('title', '')}]({s.get('url', '')}) ({s.get('org', '')}, {s.get('date', '')}; "
                      f"{s.get('kind', '')}; {s.get('license', '')})" + (f". Shows: {s['shows']}" if s.get("shows") else ""))
    (HERE / "catalog.md").write_text("\n".join(md) + "\n")
    print(len(out_rows), "rows written")


if __name__ == "__main__":
    main()
