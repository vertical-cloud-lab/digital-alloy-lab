"""Rank reconstructions for PRINT_FIRST.md: geometry grade, qualification/clinical status, FT-1 fit, fine features
near FT-1's limits, and material. Prints the top N with the facts behind the score.

Copied from vertical-cloud-lab/aerospace-am-reference-parts@561a5fa; changes for implants (issue 579): the status
words include cleared, approved and implanted; titanium scores 0.5 (the lab's titanium work; FT-1 starts with
AlSi10Mg and 316L, so no implant alloy is a first print); a part with a lattice coupon gets +0.5, because the coupon
is the piece that tests FT-1 at the implant's own feature sizes."""
import json, re, sys
from pathlib import Path
import yaml
RP = Path(__file__).resolve().parent
rows = {json.loads(l)["slug"]: json.loads(l) for l in (RP / "catalog_source.jsonl").read_text().splitlines() if l.strip()}
out = []
for y in sorted(RP.glob("*/part.yaml")):
    d = yaml.safe_load(y.read_text())
    r = rows.get(d.get("catalog_id"), {})
    g = d["fidelity"]["grade"]
    gs = {"A": 4, "B": 3, "C": 2, "D": 0.5}[g]
    st = (r.get("status", "") or "").lower()
    ss = 3 if re.search(r"flown|flight|production|qualified|certif|in service|serial|cleared|approved|implanted", st) else 2 if "test" in st else 1
    ft = d.get("ft1", {})
    full = bool(ft.get("fits_full_size_on"))
    sc = ft.get("best_scale") or 0
    fs = 3 if full else 2 if sc >= 0.5 else 1 if sc >= 0.25 else 0
    mw = d.get("model", {}).get("min_wall_mm") or d.get("min_wall")
    mats = (d.get("material") or "").lower()
    ms = 1.0 if ("alsi" in mats or "alumin" in mats or "f357" in mats or "scalmalloy" in mats) else 0.5 if ("316" in mats or "stainless" in mats or "ti" in mats) else 0
    fine = any("near FT-1" in f or "below FT-1" in f for f in ft.get("fine_features", []) if "full size" in f)
    lat = 0.5 if d.get("lattice") else 0
    score = gs * 1.5 + ss + fs + ms + (0.5 if fine else 0) + lat
    out.append((round(score, 2), y.parent.name, g, st[:28], ft.get("verdict", "")[:60], d.get("material"), fine))
out.sort(reverse=True)
n = int(sys.argv[1]) if len(sys.argv) > 1 else 30
for o in out[:n]:
    print(" | ".join(str(x) for x in o))
