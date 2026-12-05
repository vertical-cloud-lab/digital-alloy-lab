"""Highest wt% that any Aluminum Association registration allows for each element.

Reads the Aluminum Association's registration records, the free PDFs on
aluminum.org, and writes aa_registered_element_maxima.csv, which
render_periodic_table_slides.py plots as slide 0.

  Teal Sheets   wrought alloys, 2018 edition (active alloys, pp. 1-17) plus the
                addenda of 2025-09-29 (alloys registered since 2018) and
                2026-04-15 (since the 2025 edition)
  Pink Sheets   castings and ingot, 2025 edition (active alloys) plus the
                2025-01-07 addendum
  Purple Sheets powders, December 2022, Table 1 (active powders). Table 3
                (inactive powders and powder products, e.g. 7A77.60L) is not used.

Inactive-alloy tables are not used.

Rule. An element counts as an intentional addition when some registered alloy
gives it a range (min-max) or a minimum. Its tile value is the highest upper
limit among those ranges. An element that every registration limits by a maximum
only is an impurity limit: it is listed in the CSV (kind = impurity_only) with
its highest maximum, and not plotted. Combined limits (Si+Fe, Mn+Cr, Zr+Ti, ...)
are not attributed to single elements. The Pink Sheets' structure-modifier
footnote (Na, Sr, Ca, P ranges for "-N/-S/-C/-P" ingot suffixes) is not a
registration (the footnote says so) and is not used.

Typos in the source tables, and how they are read, are in TYPOS below.

The PDFs are copyrighted and are not committed: they are downloaded to a cache
directory (default /tmp/aa-registration-sheets, or the first argument). Only
the per-element maxima are written here.

Run:  python extract_aa_registered_maxima.py [cache_dir]
Needs: pdfplumber.
"""

import collections
import csv
import re
import statistics
import sys
import urllib.request
from pathlib import Path

import pdfplumber

HERE = Path(__file__).resolve().parent
OUT_CSV = HERE / "aa_registered_element_maxima.csv"

ELEMS = set("H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn".split())
NAMES = {"Cerium": "Ce", "Lanthanum": "La", "Scandium": "Sc", "Strontium": "Sr", "Calcium": "Ca", "Sodium": "Na"}
NUM = r"(?:\d+\.\d*|\.\d+|\d+)"

def group_lines(words, tol=3.0):
    lines = []
    for w in sorted(words, key=lambda w: w["top"]):
        if lines and abs(statistics.mean(x["top"] for x in lines[-1]) - w["top"]) <= tol:
            lines[-1].append(w)
        else:
            lines.append([w])
    return [(statistics.mean(x["top"] for x in ws), sorted(ws, key=lambda w: w["x0"])) for ws in lines]

def merge_adjacent(line, xmax, gap=1.0):
    out = []
    for w in line:
        if out and w["x0"] < xmax and 0 <= w["x0"] - out[-1]["x1"] <= gap and w["size"] == out[-1]["size"]:
            out[-1] = dict(out[-1], text=out[-1]["text"] + w["text"], x1=w["x1"])
        else:
            out.append(dict(w))
    return out

def join_frags(frags):
    frags = [t for _, t in sorted(frags, key=lambda f: f[0])]
    s = ""
    for t in frags:
        if s and not (s.endswith("-") or t.startswith("-")):
            s += " "
        s += t
    return s

def parse_page(page, desig_re, desig_xmax, src, max_dist=12):
    ws = page.extract_words(extra_attrs=["size"], keep_blank_chars=False)
    by_top = collections.defaultdict(list)
    for w in ws:
        if w["text"] in ELEMS:
            by_top[round(w["top"] / 3)].append(w)
    if not by_top:
        return []
    hk = max(by_top, key=lambda k: len(by_top[k]))
    hdr = sorted(by_top[hk], key=lambda w: w["x0"])
    if len(hdr) < 12:
        return []
    htop = statistics.mean(w["top"] for w in hdr)
    centers = [((w["x0"] + w["x1"]) / 2, w["text"]) for w in hdr]
    pitch = statistics.median(b[0] - a[0] for a, b in zip(centers, centers[1:]))
    bounds = []
    for i, (c, el) in enumerate(centers):
        lo = (centers[i - 1][0] + c) / 2 if i else c - pitch / 2
        hi = (c + centers[i + 1][0]) / 2 if i + 1 < len(centers) else c + pitch / 2
        bounds.append((lo, hi, el))
    each = [w for w in ws if w["text"] == "Each" and abs(w["top"] - htop) < 30]
    fns = [w for w in ws if w["text"] == "FNs" and abs(w["top"] - htop) < 30]
    x_each = min(w["x0"] for w in each) - 2 if each else page.width
    x_fns = min(w["x0"] for w in fns) - 2 if fns else x_each
    body = [w for w in ws if w["top"] > htop + 5 and not re.match(r"See|footnotes|REGISTERED|COMPOSITION", w["text"])]
    data_size = statistics.median(w["size"] for w in body) if body else 6
    big = [w for w in body if w["size"] >= 0.8 * data_size]
    sup = [w for w in body if w["size"] < 0.8 * data_size]
    lines = [(t, merge_adjacent(l, desig_xmax)) for t, l in group_lines(big)]
    lines = [(t, l) for t, l in lines if sum(w["text"] in ELEMS for w in l) < 8]  # repeated header rows
    desig_lines = []
    for t, l in lines:
        d = [w for w in l if w["x0"] < desig_xmax and re.fullmatch(desig_re, w["text"])]
        if d:
            desig_lines.append(t)
    rows = {t: dict(src=src, page=page.page_number, designation=None, cells=collections.defaultdict(list),
                    special=[], fns=[], sup=[], raw=[]) for t in desig_lines}
    for t, l in lines:
        if not desig_lines:
            break
        near = min(desig_lines, key=lambda d: abs(d - t))
        if abs(near - t) > max_dist:
            continue
        row = rows[near]
        row["raw"].append((t, " ".join(w["text"] for w in l)))
        for w in l:
            xc = (w["x0"] + w["x1"]) / 2
            if t == near and w["x0"] < desig_xmax and re.fullmatch(desig_re, w["text"]) and row["designation"] is None:
                row["designation"] = w["text"]; continue
            for lo, hi, el in bounds:
                if lo <= xc < hi:
                    row["cells"][el].append((w["top"], w["text"])); break
            else:
                if bounds[-1][1] <= xc < x_fns:
                    row["special"].append((w["top"], w["x0"], w["text"]))
                elif x_fns <= xc < x_each:
                    row["fns"].append(w["text"])
    for w in sup:
        if desig_lines:
            near = min(desig_lines, key=lambda d: abs(d - w["top"]))
            if abs(near - w["top"]) <= max_dist:
                rows[near]["sup"].append(w["text"])
    out = []
    for t in desig_lines:
        r = rows[t]
        r["cells"] = {k: join_frags(v) for k, v in r["cells"].items()}
        sp = sorted(r["special"], key=lambda f: (round(f[0]), f[1]))
        r["special"] = join_frags([(i, f[2]) for i, f in enumerate(sp)])
        r["raw"] = " || ".join(x for _, x in sorted(r["raw"]))
        out.append(r)
    return out

def parse_value(s):
    """'0.30-0.9' -> ('range', 0.30, 0.9); '0.25' -> ('max', None, 0.25); '…' -> None."""
    s = s.strip().replace("–", "-").replace(" ", "")
    s = re.sub(r"(?i)max\.?$", "", s)
    if re.fullmatch(r"[.…\-—]*", s):  # empty cell, printed as …, ...., -
        return None
    m = re.fullmatch(rf"({NUM})-({NUM})", s)
    if m:
        return ("range", float(m.group(1)), float(m.group(2)))
    m = re.fullmatch(rf"({NUM})(?i:min\.?)", s)
    if m:
        return ("min", float(m.group(1)), None)
    m = re.fullmatch(NUM, s)
    if m:
        return ("max", None, float(s))
    return ("unparsed", s)

def parse_special(s):
    """Return list of (element-or-combo, parsed value, raw)."""
    out = []
    s = s.replace("–", "-").replace("≤", " ≤ ").replace(":", " ")
    for k, v in NAMES.items():
        s = s.replace(k, v)
    s = re.sub(rf"({NUM})\s*-\s*({NUM})", r"\1-\2", s)
    s = re.sub(r"(\d)([A-Z])", r"\1 \2", s)
    toks = [t.strip(",:;") for t in s.split()]
    toks = [t for t in toks if t and t not in ("…", "...", "..")]
    elem_like = lambda t: re.fullmatch(r"[A-Z][a-z]?(\+[A-Z][a-z]?)*", t) is not None
    val_like = lambda t: re.fullmatch(rf"{NUM}(-{NUM})?", t) is not None
    i = 0
    while i < len(toks):
        t = toks[i]
        if val_like(t):
            j = i + 1
            mn = False
            if j < len(toks) and toks[j].lower() in ("min", "min."):
                mn = True; j += 1
            if j < len(toks) and elem_like(toks[j]):
                v = parse_value(t + ("min" if mn else ""))
                out.append((toks[j], v, f"{t}{' min' if mn else ''} {toks[j]}")); i = j + 1; continue
            if i > 0 and elem_like(toks[i - 1]):
                out.append((toks[i - 1], parse_value(t), f"{toks[i-1]} {t}")); i += 1; continue
            out.append((None, parse_value(t), t)); i += 1; continue
        if elem_like(t) and i + 1 < len(toks) and toks[i + 1] == "≤" and i + 2 < len(toks):
            out.append((t, parse_value(toks[i + 2]), f"{t} ≤ {toks[i+2]}")); i += 3; continue
        if elem_like(t) and i + 1 < len(toks) and val_like(toks[i + 1]):
            out.append((t, parse_value(toks[i + 1]), f"{t} {toks[i+1]}")); i += 2; continue
        i += 1
    return out


# --------------------------------------------------------------------------
# Sources: (label, url, pages (0-based) or None for "pages with Table 1",
#           designation regex, x limit of the designation column in pt)
# --------------------------------------------------------------------------
AA = "https://www.aluminum.org/sites/default/files/"
SOURCES = [
    ("Teal 2018", AA + "2021-11/TealSheet.pdf", range(8, 25),
     r"\+?\*?\d{4}[A-Z]?\d*", 45),
    ("Teal addendum 2025-09-29",
     AA + "2025-09/Addendum_to_2018_Teal_Sheets_September_29_2025.pdf", [0],
     r"\d{4}[A-Z]?", 60),
    ("Teal addendum 2026-04-15",
     AA + "2026-04/Addendum_to_2025%20Teal_Sheets_April%202026%20%282%29.pdf", [0],
     r"\d{4}[A-Z]?", 60),
    ("Pink 2025", AA + "2025-10/Pink%20Sheets%202025.pdf", range(4, 14),
     r"\+?[A-Z]?\d{3}\.\d\*?\d*", 70),
    ("Pink addendum 2025-01-07",
     AA + "2025-01/Addendum_to_2018%20PINK_Sheets_JANUARY_2025.pdf", [0],
     r"[A-Z]?\d{3}\.\d", 60),
    ("Purple 2022 Table 1", AA + "2022-12/PurpleSheets_0.pdf", None,
     r"\d[A-Z]\d{2}\.\d{2}\d?", 70),
]

# (record, designation, element) -> limit as it should read. Each is a
# misprint in the PDF; none changes an element's maximum except 7042 Sc, which
# ties the Purple Sheets' 5A53.50 Sc maximum (0.50) either way.
TYPOS = {
    ("Teal 2018", "2028B", "Cu"): "3.3-4.6",  # printed "3.3.-4.6"
    ("Teal addendum 2025-09-29", "6084", "Si"): "0.40-1.0",  # printed "0.40.1.0"
    ("Teal 2018", "7042", "Sc"): "0.18-0.50",  # printed "0.18-.050" (min > max)
    # 3A90.50 Cr is printed "0.15.-4.0": either 0.15-0.40 or 0.15-4.0. Only the
    # minimum is used, so Cr counts as an addition here but this alloy does not
    # set Cr's maximum. If it is 4.0, the Cr tile would read 4 instead of 0.6.
    ("Purple 2022 Table 1", "3A90.50", "Cr"): "0.15min",
}


def fetch(url: str, cache: Path) -> Path:
    cache.mkdir(parents=True, exist_ok=True)
    name = re.sub(r"[^A-Za-z0-9._-]+", "_", url.rsplit("/", 1)[1])
    path = cache / name
    if not path.exists():
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=120) as r:
            path.write_bytes(r.read())
    return path


def parse_all(cache: Path):
    rows = []
    for label, url, pages, desig_re, xmax in SOURCES:
        pdf = pdfplumber.open(fetch(url, cache))
        if pages is None:
            pages = [i for i, p in enumerate(pdf.pages)
                     if (p.extract_text() or "").lstrip().startswith("TABLE 1")]
        for i in pages:
            rows += parse_page(pdf.pages[i], desig_re, xmax, label)
    return rows


def limits(rows):
    """Yield (row, element, parsed value, limit as printed)."""
    for r in rows:
        for el, raw in r["cells"].items():
            raw = TYPOS.get((r["src"], r["designation"], el), raw)
            yield r, el, parse_value(raw), raw
        for el, v, raw in parse_special(r["special"]):
            if el is not None and "+" not in el:
                fix = TYPOS.get((r["src"], r["designation"], el))
                if fix:
                    v, raw = parse_value(fix), f"{el} {fix}"
                yield r, el, v, raw


def main():
    cache = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/aa-registration-sheets")
    rows = parse_all(cache)
    counts = collections.Counter(r["src"] for r in rows)
    for k, n in counts.items():
        print(f"{k}: {n} alloys")
    inten = collections.defaultdict(list)
    maxonly = collections.defaultdict(list)
    problems = []
    for r, el, v, raw in limits(rows):
        if v is None:
            continue
        if el not in ELEMS or v[0] == "unparsed":
            problems.append(f"{r['src']} {r['designation']} {el}: cannot read {raw!r}")
            continue
        if v[0] == "range":
            inten[el].append((v[2], r, raw))
        elif v[0] == "min":
            inten[el].append((float("-inf"), r, raw))
        else:
            maxonly[el].append((v[2], r, raw))
    out = []
    for el in inten:
        # On a tie, prefer a limit printed correctly over one read through TYPOS.
        best = max(inten[el], key=lambda x: (
            x[0], (x[1]["src"], x[1]["designation"], el) not in TYPOS))
        n_alloys = len({(x[1]["src"], x[1]["designation"]) for x in inten[el]})
        out.append(dict(element=el, kind="intentional", max_wt_pct=f"{best[0]:g}",
                        alloy=best[1]["designation"], record=best[1]["src"],
                        limit_as_printed=best[2], n_alloys_with_range_or_min=n_alloys))
    for el in maxonly:
        if el in inten:
            continue
        best = max(maxonly[el], key=lambda x: x[0])
        out.append(dict(element=el, kind="impurity_only", max_wt_pct=f"{best[0]:g}",
                        alloy=best[1]["designation"], record=best[1]["src"],
                        limit_as_printed=best[2], n_alloys_with_range_or_min=0))
    out.sort(key=lambda d: (d["kind"], -float(d["max_wt_pct"])))
    with open(OUT_CSV, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    n_int = sum(d["kind"] == "intentional" for d in out)
    n_imp = sum(d["kind"] == "impurity_only" for d in out)
    for d in out:
        print(f"  {d['kind']:<13} {d['element']:<3} {d['max_wt_pct']:>6}  "
              f"{d['alloy']} ({d['record']}): {d['limit_as_printed']}")
    print(f"{n_int} intentional additions (+ Al = {n_int + 1} tiles); "
          f"{n_imp} more elements appear only as max-only limits.")
    print(f"Wrote {OUT_CSV.name}")
    if problems:
        print("\nPROBLEMS:")
        for p in problems:
            print(" -", p)
        sys.exit(1)


if __name__ == "__main__":
    main()
