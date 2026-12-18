"""Merge the seven field catalogs and the aerospace catalog into one cross-field table (issue 569).

    python build_cross_field.py --aero-repo /path/to/aerospace-am-reference-parts

Reads each field's `catalog.csv` with `git show <commit>:<path>` at the commits in `sources.json` (the head of each
field's final PR), so the child branches never need to be merged or checked out. The aerospace catalog is read the
same way from a local clone of vertical-cloud-lab/aerospace-am-reference-parts (read only).

Writes, next to this script:
- cross_field_catalog.csv  every row, with the aerospace columns, `field` and `regulator`, then the new columns;
- column_check.md          which columns each field renamed, added or left blank, and how they were normalized;
- duplicate_candidates.csv pairs that look like the same part in two fields, with the decision from
                           duplicates_reviewed.csv (hand-checked) applied.
"""
from __future__ import annotations

import argparse
import collections
import csv
import io
import json
import re
import subprocess
from pathlib import Path

import normalize as N

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
csv.field_size_limit(10**9)

NS = "not stated in the cited sources"
NEW_COLS = [
    "xf_id", "fields_all", "duplicate_of",
    "material_norm", "material_family", "material_families_all", "material_family_basis",
    "process_family", "status_norm", "grade", "ft1_class", "ft1_best_scale", "ft1_print_pieces",
    "ft1_full_size_pieces", "regulator_class",
    "source_repo", "source_branch", "source_commit", "source_path", "source_url",
]


def git_show(repo, commit, path):
    return subprocess.run(["git", "-C", str(repo), "show", f"{commit}:{path}"], check=True,
                          capture_output=True).stdout.decode("utf-8")


def git_names(repo, commit, path):
    out = subprocess.run(["git", "-C", str(repo), "ls-tree", "-r", "--name-only", commit, "--", path or "."],
                         check=True, capture_output=True).stdout.decode("utf-8")
    return out.splitlines()


def blank(v):
    v = str(v if v is not None else "").strip()
    return not v or v.lower() == NS or v.lower().startswith(NS) or v.lower() in ("not stated", "none stated")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--aero-repo", required=True, help="local clone of aerospace-am-reference-parts")
    args = ap.parse_args()
    src = json.loads((HERE / "sources.json").read_text())["fields"]

    aero_cols = None
    rows, headers = [], {}
    for s in src:
        repo = Path(args.aero_repo) if s["field"] == "aerospace" else REPO
        text = git_show(repo, s["commit"], s["path"] + "catalog.csv")
        rdr = csv.DictReader(io.StringIO(text))
        headers[s["field"]] = rdr.fieldnames
        if s["field"] == "aerospace":
            aero_cols = rdr.fieldnames
        # print pieces per part, from the tree (names only: no file contents are fetched)
        pieces = collections.defaultdict(list)
        for name in git_names(repo, s["commit"], s["path"]):
            m = re.match(re.escape(s["path"]) + r"([^/]+)/print/([^/]+)\.json$", name)
            if m:
                pieces[m.group(1)].append(m.group(2))
        for r in rdr:
            r = dict(r)
            r["field"] = s["field"]
            r.setdefault("regulator", "")
            names, fam, fams, how = N.materials(r)
            slug = r["slug"]
            cls, scale, npieces, nfull = N.ft1(r, pieces.get(slug, []))
            part_path = s["path"] + slug + "/"
            r.update({
                "xf_id": f"{s['prefix']}-{r['id']}",
                "fields_all": s["field"],
                "duplicate_of": "",
                "material_norm": "; ".join(names),
                "material_family": fam,
                "material_families_all": "; ".join(sorted(set(fams + ([fam] if fam != "not stated" else []))
                                                          , key=N.FAMILIES.index)),
                "material_family_basis": how,
                "process_family": N.process_family(r),
                "status_norm": N.status_norm(r),
                "grade": N.grade(r),
                "ft1_class": cls,
                "ft1_best_scale": "" if scale is None else f"{min(scale, 1.0):.3g}",
                "ft1_print_pieces": npieces,
                "ft1_full_size_pieces": nfull,
                "regulator_class": N.regulator_class(r, s["field"]),
                "source_repo": s["repo"],
                "source_branch": s["branch"],
                "source_commit": s["commit"],
                "source_path": part_path,
                "source_url": f"https://github.com/{s['repo']}/tree/{s['commit']}/{part_path}",
            })
            rows.append(r)

    out_cols = aero_cols + ["field", "regulator"] + NEW_COLS
    by_xf = {r["xf_id"]: r for r in rows}

    # ---- duplicates: candidates by shared source URL or similar slug, decisions from the reviewed file -------
    cands = find_duplicate_candidates(rows)
    reviewed = {}
    rv = HERE / "duplicates_reviewed.csv"
    if rv.exists():
        for d in csv.DictReader(rv.open(newline="")):
            reviewed[(d["a"], d["b"])] = d
    dropped = set()
    with (HERE / "duplicate_candidates.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["a", "b", "field_a", "field_b", "slug_a", "slug_b", "shared_urls", "slug_similarity",
                    "decision", "kept", "reason"])
        for a, b, shared, sim in cands:
            d = reviewed.get((a, b)) or reviewed.get((b, a)) or {}
            dec = d.get("decision", "unreviewed")
            kept = ""
            if dec == "same part":
                ka, kb = by_xf[a], by_xf[b]
                keep, drop = (ka, kb) if keep_first(ka, kb) else (kb, ka)
                kept = keep["xf_id"]
                keep["fields_all"] = "; ".join(sorted({*keep["fields_all"].split("; "), drop["field"]}))
                keep["duplicate_of"] = "; ".join(x for x in (keep["duplicate_of"], drop["xf_id"]) if x)
                dropped.add(drop["xf_id"])
            w.writerow([a, b, by_xf[a]["field"], by_xf[b]["field"], by_xf[a]["slug"], by_xf[b]["slug"],
                        shared, f"{sim:.2f}", dec, kept, d.get("reason", "")])

    merged = [r for r in rows if r["xf_id"] not in dropped]
    with (HERE / "cross_field_catalog.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=out_cols, extrasaction="ignore")
        w.writeheader()
        for r in merged:
            w.writerow({c: r.get(c, "") for c in out_cols})

    write_column_check(src, headers, aero_cols, rows)
    print(f"{len(rows)} rows read, {len(dropped)} merged as duplicates, {len(merged)} written; "
          f"{len(cands)} duplicate candidates, {sum(1 for c in cands if (c[0], c[1]) not in reviewed and (c[1], c[0]) not in reviewed)} unreviewed")


GRADE_RANK = {"A": 4, "B": 3, "C": 2, "D": 1, "not reconstructed": 0}


def keep_first(a, b):
    """Keep the better-documented row: higher grade, then more filled columns, then the older (aerospace first)."""
    ka = (GRADE_RANK[a["grade"]], sum(not blank(v) for v in a.values()))
    kb = (GRADE_RANK[b["grade"]], sum(not blank(v) for v in b.values()))
    return ka >= kb


_GENERIC = set("am 3d printed printing lpbf slm dmls ebm ded waam metal additive manufactured manufacturing part parts "
               "component components the of and for a an with in on at by to cold spray laser wire arc powder bed "
               "repair prototype demonstrator".split())
_URL = re.compile(r"https?://[^\s\]\)\"'|,;]+")


def _tokens(slug):
    return {t for t in slug.split("-") if t not in _GENERIC and len(t) > 1}


def find_duplicate_candidates(rows):
    urls = {}
    for r in rows:
        us = {u.rstrip(".").lower().replace("www.", "").rstrip("/") for u in _URL.findall(r.get("sources", ""))}
        urls[r["xf_id"]] = {u for u in us if not re.search(r"doi\.org/10\.\d+/?$", u)}
    out = []
    for i, a in enumerate(rows):
        ta = _tokens(a["slug"])
        for b in rows[i + 1:]:
            if a["field"] == b["field"]:
                continue
            tb = _tokens(b["slug"])
            sim = len(ta & tb) / max(1, len(ta | tb))
            shared = urls[a["xf_id"]] & urls[b["xf_id"]]
            if sim >= 0.5 or (shared and sim >= 0.2) or len(shared) >= 2:
                out.append((a["xf_id"], b["xf_id"], " ".join(sorted(shared))[:300], sim))
    return out


def write_column_check(src, headers, aero_cols, rows):
    fields = [s["field"] for s in src]
    lines = ["# Column check across the eight catalogs", "",
             "Generated by `build_cross_field.py`. Every field catalog was compared with the aerospace catalog's 42 "
             "columns (`vertical-cloud-lab/aerospace-am-reference-parts`, commit "
             f"`{src[0]['commit'][:7]}`).", ""]
    lines += ["## Columns renamed, added or dropped", "",
              "| Field | Rows | Columns | Same 42 in the same order | Added | Renamed or dropped |",
              "|---|---:|---:|---|---|---|"]
    for f in fields:
        h = headers[f]
        n = sum(1 for r in rows if r["field"] == f)
        added = [c for c in h if c not in aero_cols]
        missing = [c for c in aero_cols if c not in h]
        same = [c for c in h if c in aero_cols] == aero_cols
        lines.append(f"| {f} | {n} | {len(h)} | {'yes' if same else 'no'} | "
                     f"{', '.join('`'+c+'`' for c in added) or 'none'} | {', '.join('`'+c+'`' for c in missing) or 'none'} |")
    lines += ["", "No field renamed or dropped a column. Each of the seven appended the two requested columns, "
              "`field` and `regulator`, after `fidelity`. The aerospace catalog has neither; in the merged table its "
              "`field` is `aerospace` and its `regulator` is left blank (its `regulator_class` is derived from its "
              "`certification` and `standards` text and says so).", ""]
    lines += ["## Columns kept by name whose meaning shifts by field", "",
              "No CSV column was renamed, but six fields relabel some aerospace columns in their `catalog.md` "
              "(from each field's `build_catalog.py` and README). The merged table keeps the aerospace names and "
              "reads them with one meaning each, given in the last column.", "",
              "| Column | Field use | One meaning in the merged table |", "|---|---|---|",
              "| `flight_history` | maritime: service history at sea; defense-land: service or flight history; "
              "nuclear-fission: in-reactor or service history; fusion: in-device history; energy: field or engine "
              "operating history (hours, starts); medical-implants and medical-instruments: clinical or service "
              "history | service history in the part's own setting |",
              "| `system_category` | medical-implants: anatomical site (hip, spine, cmf ...); fusion: device system "
              "(divertor, first-wall, blanket, magnet ...); other fields: their own system lists | the system the "
              "part belongs to, in the field's own vocabulary (read it together with `field`) |",
              "| `certification` | fusion: certification or qualification route; medical-implants: the regulatory "
              "record in words; energy: the qualification route in words | how the part was accepted, in words |",
              "| `req_temperature` | medical: body temperature, sterilization or porcelain firing | the temperature "
              "the part must survive |",
              "| `req_pressure` | medical-instruments: autoclave pressure | the pressure the part must survive |",
              "| `fluids` | fusion: coolant and environment (vacuum, plasma, tritium, liquid metal); medical: body "
              "fluids and sterilants | what the part is wetted by or exposed to |",
              "| `req_vibration` | fusion: vibration or transients (ELMs, disruptions) | dynamic loads |",
              "| `status_class` | maritime and nuclear add `in service`, maritime `approved`, fusion `in device` and "
              "`delivered`, medical-instruments `clinical`; aerospace uses `flown` | normalized in `status_norm` |",
              ""]
    # blank share per column per field
    lines += ["## Share of rows left blank, by column", "",
              "Blank means empty, `not stated in the cited sources` or `none stated`. Columns at 90 % or more "
              "blank in a field are in bold.", "",
              "| Column | " + " | ".join(fields) + " |", "|---|" + "---:|" * len(fields)]
    for c in aero_cols + ["field", "regulator"]:
        cells = []
        for f in fields:
            fr = [r for r in rows if r["field"] == f]
            if c == "regulator" and f == "aerospace":
                cells.append("absent")
                continue
            p = 100 * sum(blank(r.get(c, "")) for r in fr) / len(fr)
            cells.append(f"**{p:.0f} %**" if p >= 90 else f"{p:.0f} %")
        lines.append(f"| `{c}` | " + " | ".join(cells) + " |")
    lines += [""]
    # vocabulary differences in the class columns
    lines += ["## Class columns whose vocabulary differs by field", ""]
    for c, norm_col in (("status_class", "status_norm"), ("process_class", "process_family"),
                        ("material_class", "material_family"), ("fidelity", "grade")):
        lines += [f"**`{c}`** (normalized into `{norm_col}`):", ""]
        for f in fields:
            cnt = collections.Counter(r.get(c, "") or "(blank)" for r in rows if r["field"] == f)
            lines.append(f"- {f}: " + ", ".join(f"{k} ({v})" for k, v in cnt.most_common()))
        lines += [""]
    (HERE / "column_check.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
