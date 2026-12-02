"""Write the periodic-table layers into docs/index.html.

The interactive periodic table in the page's "Which elements" section draws
from the same data as the lab's periodic-table slides and the ONR YIP
search-space figure. This script reads those files at pinned commits and
rewrites the block between the PT_LAYERS markers in index.html:

    python docs/static/ptable_data.py          # from the repo root

Sources (all in this repo):
  consolidation-2 @ 8584cf5  figures/dag-thumbnails/periodic-table/
      aa_registered_element_maxima.csv  highest wt% in Aluminum Association
                                        registrations (intentional additions)
      element_import_reliance.csv       2025 U.S. net import reliance,
                                        USGS Mineral Commodity Summaries 2026
      alloy_element_bounds.csv          FLAIME per-element bounds (issue 71)
      render_periodic_table_slides.py   the four reference-alloy compositions
  onr-yip-figs-oct27-integrate @ 52ec842
      near-term-submissions/onr-yip/figures-src/make_search_space_figure.py
                                        copper search space (ONR YIP)
"""
import csv
import io
import json
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[2]
PT = "8584cf5:figures/dag-thumbnails/periodic-table/"
CU = "52ec842:near-term-submissions/onr-yip/figures-src/make_search_space_figure.py"


def show(spec):
    return subprocess.check_output(["git", "-C", str(ROOT), "show", spec], text=True)


def rows(name):
    return list(csv.DictReader(io.StringIO(show(PT + name))))


def num(x):
    x = float(x)
    return int(x) if x == int(x) else x


# 1. Elements registered in Aluminum Association alloys (intentional additions only).
aa = {r["element"]: num(r["max_wt_pct"]) for r in rows("aa_registered_element_maxima.csv")
      if r["kind"] == "intentional"}

# 2. Net import reliance. Show the reported text's bound sign; E = net exporter.
nir, nir_txt, nir80 = {}, {}, set()
for r in rows("element_import_reliance.csv"):
    el, used, how = r["element"], r["nir_used_pct"], r["how_used"]
    if not used:
        continue
    nir[el] = num(used)
    if "net exporter" in how:
        nir_txt[el] = "E"
    elif "lower bound" in how:
        nir_txt[el] = ">" + str(num(used))
    elif "upper bound" in how:
        nir_txt[el] = "<" + str(num(used))
    if r["ge_80"] == "True":
        nir80.add(el)

# 3. Reference alloys: nominal wt% from the slide script's ALLOYS list.
src = show(PT + "render_periodic_table_slides.py")
alloys = []
for m in re.finditer(r'name="([^"]+)",\s*nominal=(\{[^}]*\})', src):
    alloys.append((m.group(1), json.loads(m.group(2).replace("'", '"'))))

# 4. FLAIME search space: recommended upper bounds; Al is the balance (>= 85 wt%).
bounds = {r["Element"]: num(r["Recommended upper bound (wt%)"])
          for r in rows("alloy_element_bounds.csv") if r["Element"] != "Al"}
in_refs = sorted({el for _, comp in alloys for el in comp})

# 5. Copper search space from the ONR YIP figure script.
cu_src = show(CU)
cu_upper = json.loads(re.search(r"^UPPER = (\{.*\})", cu_src, re.M).group(1).replace("'", '"'))
cu_year2 = sorted(re.findall(r'"(\w+)"', re.search(r"^YEAR2 = (\{.*\})", cu_src, re.M).group(1)))
cu_crit = sorted(set(cu_upper) - {"Fe"})

layers = [
    dict(key="registered", tab="In aluminum alloys", title="Highest wt% registered",
         scale="blue", max=12, plus=True, balance="Al", values=aa, red=sorted(nir80 & set(aa)),
         legend_red="≥ 80% U.S. net import reliance (USGS MCS 2026)",
         caption="Every element registered as an intentional addition in an active aluminum alloy, "
                 "shaded by the highest wt% any registration allows (Aluminum Association Teal Sheets 2018 "
                 "and addenda, Pink 2025, Purple 2022). Red outline: the United States imports at least 80% "
                 "of what it uses (USGS Mineral Commodity Summaries 2026)."),
    dict(key="imports", tab="U.S. import reliance", title="2025 U.S. net import reliance (%)",
         scale="red", max=100, balance=None, values=nir, text=nir_txt, red=sorted(nir80),
         legend_red="≥ 80%",
         caption="The same elements, shaded by 2025 U.S. net import reliance from the USGS Mineral "
                 "Commodity Summaries 2026. E: net exporter. A > or < sign means USGS gives only a bound, "
                 "and the bound is what is shaded. No USGS figure for oxygen or calcium metal."),
]
for name, comp in alloys:
    layers.append(dict(key="alloy-" + re.sub(r"\W", "", name).lower(), tab=name,
                       title=f"{name}: nominal wt%", scale="blue", max=12, balance="Al",
                       values=comp, alloy=True,
                       caption=f"{name}, shaded by its nominal composition (intentional additions only; "
                               "midpoints where only a range is registered). Aluminum is the balance."))
layers.append(dict(key="search", tab="Our search space", title="Maximum wt% searched",
                   scale="blue", max=12, balance="Al", balance_text="≥85", values=bounds,
                   orange=in_refs, dashed=["Zr"],
                   note=dict(el="Zr", text="7A77.60L: 1.65 wt% above this maximum"),
                   legend_orange="In AlSi10Mg, Scalmalloy, Al-HS1 or 7A77.60L",
                   caption="The aluminum search space: 15 alloying elements, each searched from 0 wt% up to the "
                           "value on its tile, with aluminum the balance at no less than 85 wt% (bounds from an "
                           "Edison literature review, #71). The four reference alloys sit inside these bounds, "
                           "except for the zirconium in 7A77.60L."))
layers.append(dict(key="copper", tab="Copper (ONR YIP)", title="Upper bound (wt%), log scale",
                   scale="log", min=0.3, max=30, balance="Cu", values=cu_upper, red=cu_crit,
                   dashed=cu_year2, legend_red="2025 U.S. critical mineral",
                   legend_dashed="Added from Year 2",
                   caption="The copper search space from the ONR Young Investigator proposal: Cu-Ni and "
                           "nickel-aluminum bronze for naval seawater service, with copper the balance. "
                           "Red outline: searched from the start and on the 2025 U.S. critical minerals list, as "
                           "copper itself is. Dashed: elements added from the second year."))

block = "const PT_LAYERS = " + json.dumps(layers, ensure_ascii=False, indent=1) + ";"
html_path = ROOT / "docs" / "index.html"
html = html_path.read_text(encoding="utf-8")
new, n = re.subn(r"(/\* PT_LAYERS:BEGIN \*/\n).*?(\n\s*/\* PT_LAYERS:END \*/)",
                 lambda m: m.group(1) + block + m.group(2), html, flags=re.S)
if n != 1:
    raise SystemExit("PT_LAYERS markers not found in docs/index.html")
html_path.write_text(new, encoding="utf-8")
print(f"wrote {len(layers)} layers:", ", ".join(l["tab"] for l in layers))
