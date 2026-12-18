"""Write catalog.csv and catalog.md from catalog_source.jsonl and the reconstructions' part.yaml files.

    python build_catalog.py

(Copied from vertical-cloud-lab/aerospace-am-reference-parts at commit 561a5fa for the defense-land field,
digital-alloy-lab issue 575. Changes: the CSV keeps every aerospace column in the same order and appends two,
`field` and `regulator`; this field's system categories; status, material and process rules extended
for ground-vehicle wording (same output classes, plus 'bound-metal extrusion', which also covers metal paste extrusion); catalog.md text;
a warning when a reconstruction's source ids don't match its catalog row's.)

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
    ("flight_history", "Service / flight history"), ("qual_data", "Qualification data (allowables, NDE, tensile, fatigue)"),
    ("status", "Status"), ("geometry_evidence", "Geometry evidence"), ("notes", "Notes"),
]
SYSTEM_ORDER = ["ground-vehicle", "vehicle-repair", "field-fabrication", "weapon-support", "arsenal-tooling",
                "munition", "hypersonic"]
EXTRA = [("field", "Field"), ("regulator", "Regulator / approval route")]  # appended after the aerospace columns


def process_class(p):
    """Class from the process field's first statement (the part's own process), falling back to the whole field.
    Whole-word patterns, so 'threaded' or 'described' never reads as DED."""
    p = (p or "").lower()
    rules = ((r"binder", "binder jet"), (r"cold[- ]?spray|supersonic deposition", "cold spray"),
             (r"bound[- ]metal|metal fff|fused filament|markforged|metal x\b|\bbmd\b|metal paste|paste (?:deposition|extrusion)|rapidia", "bound-metal extrusion"), (r"friction", "friction-stir AM"),
             (r"\bwaam\b|wire[- ]arc|ded-wire-arc", "WAAM (wire-arc DED)"),
             (r"\bebam\b|ded-wire-eb|wire-eb|\bebf3?\b", "EB-wire DED (EBAM)"),
             (r"ded-wire-plasma|plasma|\brpd\b", "plasma-wire DED (RPD)"), (r"ded-wire-laser|wire-laser|laser[- ]wire", "laser-wire DED"),
             (r"ded-powder|powder ded|blown[- ]powder|laser solid forming|\blmd\b|laser metal deposition|laser cladding|laser sintering \(powder fed", "powder DED"),
             (r"\bded\b|directed energy", "DED (other)"), (r"\bebm\b|eb-pbf|electron[- ]beam (?:powder|melting)", "EBM (EB-PBF)"),
             (r"lpbf|l-pbf|laser powder|laser pbf|\bdmls\b|\bdmlm\b|\bslm\b|powder bed", "LPBF"))
    return _earliest(rules, (p.split(" | ")[0], p), "other / not stated")


def _earliest(rules, texts, default):
    """The class whose pattern appears first in the first text that has any match (ties go to the earlier rule)."""
    for text in texts:
        hits = [(m.start(), i, cls) for i, (key, cls) in enumerate(rules) for m in [re.search(key, text)] if m]
        if hits:
            return min(hits)[2]
    return default


def material_class(m):
    m = (m or "").lower()
    if re.match(r"\(?not stated", m):
        return "not stated"
    rules = (("titanium aluminide", "titanium aluminide"), ("tial", "titanium aluminide"), ("aluminide", "titanium aluminide"), ("grcop", "copper alloy"),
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
             ("af-96", "steel"), ("af9628", "steel"), ("4340", "steel"), ("4140", "steel"), ("armor", "steel"),
             ("tungsten heavy", "refractory"), ("6061", "aluminum alloy"), ("7075", "aluminum alloy"), ("a356", "aluminum alloy"),
             ("bronze", "copper alloy"),
             ("steel", "steel"), ("stainless", "steel"), ("maraging", "steel"), ("17-4", "steel"), ("15-5", "steel"),
             ("316", "steel"), ("347", "steel"), ("304", "steel"), ("magnesium", "magnesium alloy"),
             ("pt-rh", "precious metal"), ("rhodium", "precious metal"), ("iridium", "precious metal"))
    rules = tuple((r"(?<![a-z])" + re.escape(key), cls) for key, cls in rules)
    return _earliest(rules, (m.split(" | ")[0], m), "not stated")


def status_class(s):
    """Earliest status word in the field's first statement (so 'flown ... not planned for production' reads flown)."""
    s = (s or "").lower()
    rules = ((r"field[- ]trial|field[- ]test|demonstrat", "tested"), (r"(?<![a-z])fielded|in service|approved for", "production"),
             (r"(?<![a-z])prototype", "development"),
             (r"flight[- ]spare", "tested"), (r"flight hardware delivered|delivered", "production"),
             (r"(?<![a-z])production", "production"), (r"(?<![a-z])(?:flown|flight)", "flown"),
             (r"(?<![a-z])(?:tested|qualified)", "tested"), (r"(?<![a-z])(?:certified|in service|serial)", "production"),
             (r"(?<![a-z])development", "development"))
    return _earliest(rules, (s.split(" | ")[0], s), "not stated")


def fmt_sources(srcs):
    out = []
    for s in srcs or []:
        bits = [s.get("title", ""), ", ".join(x for x in (s.get("org", ""), s.get("date", "")) if x)]
        line = f"{s.get('id')}: {bits[0]} ({bits[1]}; {s.get('kind', '')}; {s.get('license', '')}) {s.get('url', '')}"
        if s.get("shows"):
            line += f" — shows: {s['shows']}"
        out.append(line)
    return " || ".join(out)


NOT_STATED = "not stated in the cited sources"
# fields that are always shown; when the row's sources give nothing, the CSV says so and catalog.md lists them together
ALWAYS = ["supplier", "process", "machine", "material", "post_processing", "size", "mass", "build_orientation",
          "parts_replaced", "savings", "req_temperature", "req_pressure", "req_loads", "req_fatigue_life", "req_vibration",
          "fluids", "certification", "standards", "test_history", "flight_history", "qual_data"]


BLANK_LABELS = {"post_processing": "post-processing (heat treatment, HIP, finishing)", "req_fatigue_life": "fatigue life",
                "standards": "standards or specs", "qual_data": "qualification data", "supplier": "who printed it",
                "parts_replaced": "parts replaced", "build_orientation": "build orientation",
                "req_temperature": "temperature", "req_pressure": "pressure", "req_loads": "loads",
                "req_vibration": "vibration", "test_history": "test history", "flight_history": "flight history"}


def model_note(field, d):
    """For a blank size or mass: the reconstruction's own number, labeled as an estimate."""
    if not d:
        return ""
    g, m = d["fidelity"]["grade"], d.get("model") or {}
    if field == "size" and m.get("bbox_mm"):
        x, y, z = (round(float(v), 1) for v in m["bbox_mm"])
        return f"{NOT_STATED}; the grade {g} reconstruction is {x:g} x {y:g} x {z:g} mm (est.)"
    if field == "mass" and g in "ABC":
        mg = m.get("mass_g_in_original_material")
        if mg:
            return f"{NOT_STATED}; the grade {g} reconstruction weighs about {mg:,.0f} g in {d.get('material', 'its alloy')} (est.)"
    return ""


def load_recons():
    rec = {}
    for y in sorted(HERE.glob("*/part.yaml")):
        d = yaml.safe_load(y.read_text())
        rec.setdefault(d.get("catalog_id") or y.parent.name, []).append((y.parent.name, d))
    return rec


def size_note(r):
    return (r.get("size") or "").strip()


def check_source_ids(rows, recons):
    """Warn when a reconstruction's source id points at a different page than the same id in its catalog row
    (added for this field, 2026-12-18: two models had numbered their sources differently from their rows)."""
    def norm_url(u):
        u = (u or "").strip().replace("../", "")
        return u.rsplit("/", 1)[0] if u.startswith("edison/") else u  # an Edison search's files count as one source
    for r in rows:
        cat = {s.get("id"): norm_url(s.get("url")) for s in r.get("sources") or []}
        for folder, d in recons.get(r["slug"], []):
            for sid, s in (d.get("sources") or {}).items():
                if sid not in cat:
                    print(f"warning: {folder}: {sid} is not in its catalog row's sources")
                elif norm_url(s.get("url")) != cat[sid]:
                    print(f"warning: {folder}: {sid} is {s.get('url')} in part.yaml but another page in the catalog row")


def main():
    rows = [json.loads(l) for l in (HERE / "catalog_source.jsonl").read_text().splitlines() if l.strip()]
    recons = load_recons()
    check_source_ids(rows, recons)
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
        elif r.get("not_reconstructed"):  # catalog-only rows (weapons rule, or no specific part named)
            fit_txt, scale_txt, fine, recon, grade = "not reconstructed: " + r["not_reconstructed"], "", "", "", ""
        else:
            fit_txt, scale_txt, fine, recon, grade = ("not reconstructed yet; " + (size_note(r) or "size not published")), "", "", "", ""
        o = {"id": rid, "slug": r["slug"]}
        blanks = []
        for k, _ in FIELDS:
            o[k] = (r.get(k) or "").strip()
            if not o[k] and k in ALWAYS:
                o[k] = model_note(k, rc[0][1] if rc else None) or NOT_STATED
                if o[k] == NOT_STATED:
                    blanks.append(k)
        o_blanks = blanks
        o["process_class"] = process_class(r.get("process"))
        o["material_class"] = material_class(r.get("material"))
        o["status_class"] = status_class(r.get("status"))
        o["sources"] = fmt_sources(r.get("sources"))
        o["ft1_fit"] = fit_txt
        o["ft1_scale_or_section"] = scale_txt
        o["ft1_fine_features"] = fine
        o["reconstruction"] = recon
        o["fidelity"] = grade
        for k, _ in EXTRA:
            o[k] = (r.get(k) or "").strip()
        out_rows.append((o, r, o_blanks))
    cols = list(out_rows[0][0].keys())
    with (HERE / "catalog.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for o, _, _ in out_rows:
            w.writerow(o)
    # ---- markdown
    md = []
    md.append("# Defense, land and munitions parts made by metal additive manufacturing: catalog\n")
    md.append("Generated by `build_catalog.py` from `catalog_source.jsonl` and each reconstruction's `part.yaml`; "
              "the same rows are in [`catalog.csv`](catalog.csv), whose columns are the aerospace catalog's "
              "([aerospace-am-reference-parts](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts)) "
              "plus `field` and `regulator`. Issue 575 (parent issue 569).\n")
    md.append("**How to read it.** Each number in a row carries a tag such as `[S2]` pointing at that row's own "
              "source list, or is marked `(est.)`; a few say in words where they come from (a press report, a search "
              "summary) when the page itself could not be read. Sources are cited by link and figure; no third-party image is "
              "committed unless it is public domain or openly licensed. Munitions and weapons are cataloged from public "
              "sources, but only support and sustainment parts are reconstructed. FT-1's beds: the T3 plate (112 × 51 mm, "
              "11 mm builds), the Ø40 plate (15 mm builds) and the Ø25 sleeve, each used with a 2 mm margin (our "
              "estimate). Fidelity grades: **A** maker's CAD, **B** dimensioned drawing or stated dimensions, "
              "**C** figures or photos scaled from a known dimension, **D** an envelope or plausible shape. Fields the "
              "row's sources don't give are listed under *Not stated in the cited sources* (in the CSV the cell says "
              "so); where the size or mass is missing, the reconstruction's own value is given instead, marked "
              "(est.) with the model's grade.\n")
    def counts(key, title):
        c = Counter(o[key] for o, _, _ in out_rows)
        md.append(f"\n**By {title}:** " + ", ".join(f"{k} {v}" for k, v in c.most_common()) + "\n")
    md.append(f"\n## Counts ({len(out_rows)} parts)\n")
    counts("system_category", "system")
    counts("process_class", "process")
    counts("material_class", "material")
    counts("status_class", "status")
    built = [o for o, _, _ in out_rows if o["reconstruction"]]
    gc = Counter(o["fidelity"].split("/")[0] for o in built)
    nr = [r for o, r, _ in out_rows if not o["reconstruction"] and r.get("not_reconstructed")]
    weap = [r for r in nr if re.search(r"weapon|munition|warhead|missile|muzzle|propulsion|ramjet|flight test vehicle|"
                                       r"gun mount|launcher", r["not_reconstructed"], re.I)]
    todo = [o for o, r, _ in out_rows if not o["reconstruction"] and not r.get("not_reconstructed")]
    md.append(f"\n**Reconstructions:** {len(built)} built (" + ", ".join(f"{g} {gc.get(g, 0)}" for g in "ABCD") +
              f"); {len(nr)} catalog-only, {len(weap)} of them under the weapons rule and {len(nr) - len(weap)} because "
              "the sources name no specific part or give it no size, photo or material (the FT-1 column gives each "
              "reason)" + (f"; {len(todo)} not yet reconstructed" if todo else "") + ".\n")
    md.append("\n(Status classes use the aerospace catalog's words so the catalogs merge: *production* covers fielded "
              "and approved parts, *tested* covers field trials and demonstrations on a real vehicle, *flown* is used "
              "only for flight tests.)\n")
    md.append("\n## Index\n")
    md.append("| ID | Part | OEM / program | System | Process | Material | Status | FT-1 | Reconstruction |")
    md.append("|---|---|---|---|---|---|---|---|---|")
    def cell(x, n=90):
        x = re.sub(r"\s+", " ", str(x or "")).replace("|", "/")
        return x if len(x) <= n else x[: n - 1] + "…"
    for o, r, _ in out_rows:
        link = f"[{o['reconstruction'].split(',')[0].strip()}]({o['reconstruction'].split(',')[0].strip()}RECONSTRUCTION.md) ({o['fidelity']})" if o["reconstruction"] else ""
        md.append(f"| [{o['id']}](#{o['id'].lower()}) | {cell(o['part'], 70)} | {cell(o['oem'], 30)} / {cell(o['program'], 40)} | "
                  f"{o['system_category']} | {o['process_class']} | {o['material_class']} | {o['status_class']} | "
                  f"{cell(o['ft1_fit'], 60)} | {link} |")
    current = None
    labels = dict(FIELDS)
    for o, r, blanks in out_rows:
        if o["system_category"] != current:
            current = o["system_category"]
            md.append(f"\n## {current.capitalize() if current else 'Other'}\n")
        md.append(f"\n### {o['id']}\n")
        md.append(f"**{o['part']}** — {o['oem']}, {o['program']} (`{o['slug']}`)\n")
        if o.get("regulator"):
            md.append(f"- **Regulator / approval route:** {o['regulator']}")
        for k, label in FIELDS[3:]:
            v = o.get(k)
            if v and k not in ("system_category",) and k not in blanks:
                md.append(f"- **{label}:** {v}")
        if blanks:
            md.append("- **Not stated in the cited sources:** " + "; ".join(BLANK_LABELS.get(k, labels[k].lower()) for k in blanks))
        md.append(f"- **FT-1:** {o['ft1_fit']}" + (f"; {o['ft1_scale_or_section']}" if o["ft1_scale_or_section"] else ""))
        if o["ft1_fine_features"]:
            md.append(f"- **Fine features:** {o['ft1_fine_features']}")
        if o["reconstruction"]:
            md.append(f"- **Reconstruction:** {o['reconstruction']} (fidelity {o['fidelity']})")
        md.append("- **Sources:**")
        for s in r.get("sources") or []:
            ttl = f"[{s.get('title', '')}]({s['url']})" if s.get("url") else s.get("title", "")
            md.append(f"  - {s.get('id')}: {ttl} ({s.get('org', '')}, {s.get('date', '')}; "
                      f"{s.get('kind', '')}; {s.get('license', '')})" + (f". Shows: {s['shows']}" if s.get("shows") else ""))
    (HERE / "catalog.md").write_text("\n".join(md) + "\n")
    print(len(out_rows), "rows written")


if __name__ == "__main__":
    main()
