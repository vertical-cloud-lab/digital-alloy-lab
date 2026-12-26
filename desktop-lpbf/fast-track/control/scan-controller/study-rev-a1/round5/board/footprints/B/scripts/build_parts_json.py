#!/usr/bin/env python3
"""Build parts.json (helper B's per-part results) from the hand-entered facts in facts_b.py.

Usage: python3 -I build_parts_json.py <cache_dir> <ds_dir> <out parts.json> [jlc_rows.json]

For each LCSC number it takes maker / MPN / package / data sheet URL from the cached LCSC record
(lcsc_<C>.json, fetched from wmsc.lcsc.com), the sha256 of the data sheet PDF kept outside the repository
(<ds_dir>/<C>_*.pdf, the first by name), what the JLCPCB part page says (jlc_rows.json, written by
jlc_page_parse.py), and the checks, dimensions and notes entered by hand in facts_b.py after reading the
data sheet. Nothing here decides a check: it only assembles the record.

Semiconductors come from facts_b.PARTS, capacitor and resistor BOM lines from facts_b.PASSIVES.
"""
import glob
import hashlib
import importlib.util
import json
import os
import sys


def load_facts():
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location("facts_b", os.path.join(here, "facts_b.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(mod)
    return mod


def lcsc_record(cache, c):
    p = os.path.join(cache, "lcsc_%s.json" % c)
    rec = {}
    if os.path.exists(p):
        try:
            r = json.load(open(p)).get("result") or {}
        except Exception:  # noqa: BLE001
            r = {}
        rec["maker"] = r.get("brandNameEn")
        rec["mpn"] = r.get("productModel")
        rec["package"] = r.get("encapStandard")
        url = r.get("pdfUrl") or ""
        rec["datasheet_url"] = url.split("?")[0] if url else None
        rec["lcsc_description"] = r.get("productIntroEn")
    return rec


def jlc_record(rows, c):
    r = rows.get(c)
    if not r:
        return None
    return {
        "maker": r.get("brand"), "mpn": r.get("model"), "package": r.get("spec"),
        "library_type": {"base": "basic", "expand": "extended"}.get(r.get("lib"), r.get("lib")),
        "canPresaleNumber": r.get("canPresale"), "description": r.get("describe"),
    }


def main():
    sys.dont_write_bytecode = True
    cache, dsdir, out = sys.argv[1], sys.argv[2], sys.argv[3]
    rows = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else {}
    facts = load_facts()
    res = {"_meta": facts.META, "_findings": facts.FINDINGS, "_not_checked": facts.NOT_CHECKED}
    for c, f in facts.PARTS.items():
        rec = lcsc_record(cache, c)
        pdfs = sorted(glob.glob(os.path.join(dsdir, "%s_*.pdf" % c)))
        rec["datasheet_sha256"] = hashlib.sha256(open(pdfs[0], "rb").read()).hexdigest() if pdfs else None
        rec["jlc_page"] = jlc_record(rows, c)
        for k in ("body_l", "body_w", "body_h_max"):
            rec[k] = f.get(k)
        for k in ("pin1_or_polarity_check", "pinmap_check", "landpattern_check"):
            rec[k] = f.get(k, "not checked")
        for k, v in f.items():
            if k not in rec:
                rec[k] = v
        res[c] = rec
    for c, f in getattr(facts, "PASSIVES", {}).items():
        rec = lcsc_record(cache, c)
        rec["datasheet_sha256"] = None
        rec["datasheet_note"] = "not downloaded; values from the LCSC record, the JLCPCB part page and the part-number code"
        rec["jlc_page"] = jlc_record(rows, c)
        rec["body_l"] = rec["body_w"] = rec["body_h_max"] = None
        rec["pin1_or_polarity_check"] = "not applicable (no polarity)"
        rec["pinmap_check"] = "not applicable (two pads)"
        rec["landpattern_check"] = ("ok: the board footprint and JLCPCB's library package are the same size; library "
                                    "pads land within 0.12 mm of the board pads (cpl_landing_b.py)")
        rec["bom_line_check"] = f.get("check")
        for k, v in f.items():
            if k not in rec and k != "check":
                rec[k] = v
        res[c] = rec
    with open(out, "w") as fh:
        json.dump(res, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    print("wrote", out, "with", len(facts.PARTS), "semiconductor entries and", len(getattr(facts, "PASSIVES", {})), "passive lines")


if __name__ == "__main__":
    main()
