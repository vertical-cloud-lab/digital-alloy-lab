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
    "kf25_tee": "not used (kept for the P&ID)", "mcm_4123K45": "FT-1V pump valve", "bellows_kf25": "FT-1V pump line, the valve to the pump (80 in.)",
    "mcm_4396K21": "FT-1V pump (floor)", "kf25_flare_adapter": "FT-1V pump intake", "kf_iso": "FT-1V gauge reducer",
    "pvg500": "FT-1V gauge", "accuglass_9CK25": "FT-1V back plate (2)", "kf25_tube_ft": "FT-1V right plate (2)",
    "kf25_nipple": "FT-1V pump line, between the left plate and the elbow (3 in.)",
    "kf25_elbow": "FT-1V pump line, turning up to the 4123K45",
    "hose_adapters": "FT-1: the RMC-104's inlet (50785K66, 79215A713); FT-0, FT-1V: the panel's inlet (7919A26)",
    "supply_hose": "FT-1: 25GX to the RMC-104 (7915A3); FT-0, FT-1V: 78595A5 to the panel's inlet",
    "cylinder_rack": "beside the bench (FT-0, FT-1V one cylinder; FT-1 two)",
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
           "- The NPS to CGA 580 header adapter: needed because the 25GX's inlet is CGA 580 and the Harris "
           "header's outlet is 1.00-11.5 NPS. Chosen (#363's integration): Harris's 9005708 union bushing, a 1/2 NPT "
           "coupling and the 9005700 valve, which keep child 3's 25GX and hose and add a shutoff at the header's "
           "outlet; still one 55 mm envelope, since Harris publishes none of their lengths (Airgas lists the "
           "bushing at 2-3/16 in.). Measuring the three on arrival lifts it: then the 25GX turns 90 deg onto the "
           "valve's side outlet and the 7915A3 is laid again.",
           "- The KF25 tube feedthroughs (FT-1V): not chosen. INFICON 211-477 (KF25 to 1/4 in. Swagelok, A 37) is "
           "the outside-only alternative; MDC and Kurt J. Lesker sell KF25 blanks with a welded tube.",
           "- The PMP-24 sample pump is listed but not drawn (an AO 3000 option inside its case).", "",
           "## Still C on the cylinder side, and why (#363)", "",
           "- The Harris 25GX regulator (`harris_25gx`), the header's valves and its 9103308 bracket (`harris_200`): "
           "Harris publishes photos and threads but no drawing or CAD, and harrisproductsgroup.com refuses us. "
           "Measuring them on arrival lifts them to B.",
           "- The Justrite 35306 stand's members (`cylinder_rack`): its envelope is the maker's (B); the panel, "
           "bracket, channel and base are scaled from the brochure's photo. Measuring it on arrival lifts it to B.",
           "- The cylinder valve (`cga580_valve`) is drawn to Sherwood's GSV58061 drawing (B); the gas supplier "
           "chooses the valve, and another maker's (Rotarex, Cavagna) can put the outlet a few mm higher or lower. "
           "A photo of the delivered cylinder settles it.", ""]
    (HERE / "FIDELITY.md").write_text("\n".join(md) + "\n")
    print("wrote FIDELITY.md:", ", ".join(f"{n.get(x, 0)} {x}" for x in ORDER))


if __name__ == "__main__":
    main()
