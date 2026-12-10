"""Write FIDELITY.md: every gas, vacuum and O2 part with its grade, source and the date its source was read (#351).

    python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_fidelity.py
"""
from __future__ import annotations

import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gv_model  # noqa: E402,F401  (registers its own src() records)
import gv_parts as GP_  # noqa: E402

USED = {   # where each part is in the model
    "cylinder_300": "FT-0, FT-1 (x2), FT-1V", "cga580_valve": "on every cylinder", "harris_200": "FT-1",
    "nps_cga580_adapter": "FT-1", "harris_25gx": "FT-1", "mcm_78595A5": "FT-0, FT-1V", "dwyer_rmc104": "FT-1",
    "mcm_8077K237": "gas panel (G-01)", "mcm_7833K76": "gas panel (G-02 bypass)", "asco_8262": "G-02, G-03, G-04",
    "gas_panel": "FT-0, FT-1, FT-1V", "air_filter": "G-03's inlet", "tube_fittings": "every state with gas",
    "swagelok_more": "every state with gas", "swagelok_r_c": "FT-0, FT-1 (Ø40), box bulkhead 2's cap",
    "tubing": "every line", "cb75": "exhaust, every state with gas", "hex_nipple": "CB75 to the HEPA",
    "mcm_5169K72": "exhaust HEPA", "hepa_cradle": "under the HEPA", "ox6": "G-06 (exhaust), G-07 (room)",
    "ao3000": "trace O2 (G5)", "ptfe_sample_line": "CB75 tap to G-04", "pmp24": "not drawn (inside the AO 3000 option)",
    "kf25_stub": "FT-1V ports", "kf25_ring": "FT-1V KF joints", "kf25_clamp": "FT-1V KF joints",
    "kf25_tee": "not used (kept for the P&ID)", "mcm_4123K45": "FT-1V pump valve", "bellows_3497N23": "FT-1V",
    "mcm_4396K21": "FT-1V pump (floor)", "kf25_flare_adapter": "FT-1V pump intake", "kf_iso": "FT-1V gauge reducer",
    "pvg500": "FT-1V gauge", "accuglass_9CK25": "FT-1V back plate (2)", "kf25_tube_ft": "FT-1V right plate (2)",
    "kf25_nipple": "FT-1V pump line, between the left plate and the elbow (3 in.)",
    "kf25_elbow": "FT-1V pump line, turning up to the 4123K45",
    "hose_adapters": "gas panel inlet", "supply_hose": "cylinder to panel", "cylinder_rack": "beside the bench",
    "made_brackets": "panel, G-06, G-04, FT-1V collector", "dixon_1021612C": "not used (the HEPA sits on the CB75)",
    "dixon_barb_half": "not used", "hepa_stand": "not used (replaced by the cradle)",
}
ORDER = "A B C D made".split()


def main():
    rows = []
    for k, v in GP_.SOURCES.items():
        g = str(v.get("grade", "?"))
        rows.append((ORDER.index(g[0]) if g[0] in "ABCD" else 4, k, v, g))
    rows.sort(key=lambda r: (r[0], r[1]))
    md = ["# Gas, vacuum and atmosphere sensing: how each part was drawn (#351)", "",
          "Grades: **A** the vendor's own CAD was read and our part checked against it (gv_verify.py); **B** a "
          "dimensioned drawing or the maker's table; **C** scaled from photos, or a drawing with the rest estimated; "
          "**D** a class part (not chosen yet) or an estimate. **made** is our own design. No vendor file is in the "
          "repo: `fetch_vendor.py` gets them again (URL and sha256 of each) and `gv_verify.py` repeats the comparison.",
          "", "| Part | Grade | Used in | Source (read) | Dimensions taken | License, what's committed |",
          "|---|---|---|---|---|---|"]
    for _, k, v, g in rows:
        url = v.get("url") or ""
        src_ = ", ".join(f"[link]({u.strip()})" for u in url.split(" ; ") if u.strip()) or "-"
        pn = f"{v.get('vendor', '')}: {v.get('pn', '')}".replace("|", "/")
        dims = str(v.get("dims", "")).replace("|", "/")
        lic = str(v.get("license", "") or "-").replace("|", "/")
        md.append(f"| {pn} (`{k}`) | {g} | {USED.get(k, '-')} | {src_} ({v.get('read', '')}) | {dims} | {lic} |")
    n = {}
    for _, k, v, g in rows:
        n[g[0] if g[0] in "ABCD" else "made"] = n.get(g[0] if g[0] in "ABCD" else "made", 0) + 1
    md += ["", "Count: " + ", ".join(f"{n.get(x, 0)} {x}" for x in ORDER) + ".", ""]
    md += ["## Still D, and what would lift each", "",
           "- The CGA 580 cylinder valve (`cga580_valve`): Sherwood's and Cavagna's catalogs give the outlet and "
           "inlet threads but no body drawing. The supplier's own valve (Airgas fits several) decides it; a photo "
           "of the delivered cylinder would make it C.",
           "- The NPS to CGA 580 header adapter: needed because the 25GX's inlet is CGA 580 and the Harris "
           "header's outlet is 1.00-11.5 NPS; no part number found yet (Western Enterprises makes the class).",
           "- The KF25 tube feedthroughs (FT-1V): not chosen. INFICON 211-477 (KF25 to 1/4 in. Swagelok, A 37) is "
           "the outside-only alternative; MDC and Kurt J. Lesker sell KF25 blanks with a welded tube.",
           "- The gas-hose adapters, the supply hose, the cylinder rack and the pump's flare-to-KF25 adapter: class "
           "parts; any maker's catalog page for the chosen ones lifts them to B.",
           "- The PMP-24 sample pump is listed but not drawn (an AO 3000 option inside its case).", ""]
    (HERE / "FIDELITY.md").write_text("\n".join(md) + "\n")
    print("wrote FIDELITY.md:", ", ".join(f"{n.get(x, 0)} {x}" for x in ORDER))


if __name__ == "__main__":
    main()
