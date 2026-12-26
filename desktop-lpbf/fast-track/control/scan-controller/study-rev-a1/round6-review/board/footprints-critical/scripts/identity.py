#!/usr/bin/env python3
"""Part identity: what LCSC and JLCPCB's library say each LCSC number is, against the BOM and design.py.

Usage (run with -I, the JSON files are downloaded data):
    python3 -I identity.py <design.py> <bom.csv> <dir with Cxxxx.lcsc.json and Cxxxx.easyeda.json> <out.json>

Reads only; prints one line per BOM row and writes the same as JSON.
"""
import csv
import importlib.util
import json
import os
import sys


def load_design(path):
    spec = importlib.util.spec_from_file_location("design_r6", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["design_r6"] = mod          # dataclasses looks the module up by name
    spec.loader.exec_module(mod)
    return mod


def main():
    design_path, bom_path, jdir, out_path = sys.argv[1:5]
    design = load_design(design_path)
    by_ref = {p.ref: p for p in design.PARTS}
    rows = []
    for r in csv.DictReader(open(bom_path, newline="")):
        c = r["LCSC Part #"].strip()
        refs = [x.strip() for x in r["Designator"].split(",")]
        rec = {"lcsc": c, "refs": refs, "bom_comment": r["Comment"], "bom_footprint": r["Footprint"]}
        # design.py side
        d_lcsc = sorted({by_ref[x].lcsc for x in refs if x in by_ref})
        d_mpn = sorted({by_ref[x].mpn for x in refs if x in by_ref})
        d_val = sorted({by_ref[x].value for x in refs if x in by_ref})
        d_fp = sorted({by_ref[x].footprint for x in refs if x in by_ref})
        rec.update(design_lcsc=d_lcsc, design_mpn=d_mpn, design_value=d_val, design_footprint=d_fp,
                   refs_missing_in_design=[x for x in refs if x not in by_ref],
                   design_dnp=[x for x in refs if x in by_ref and by_ref[x].dnp])
        # LCSC
        lp = os.path.join(jdir, c + ".lcsc.json")
        res = None
        if os.path.exists(lp):
            try:
                res = json.load(open(lp)).get("result")
            except Exception as e:      # noqa: BLE001
                rec["lcsc_error"] = str(e)
        if res:
            rec.update(lcsc_brand=res.get("brandNameEn"), lcsc_mpn=res.get("productModel"),
                       lcsc_package=res.get("encapStandard"), lcsc_title=res.get("title"),
                       lcsc_intro=res.get("productIntroEn"), lcsc_pdf=res.get("pdfUrl"),
                       lcsc_stock=res.get("stockNumber"), lcsc_smt_label=res.get("smtLabel"),
                       lcsc_cycle=res.get("productCycle"), lcsc_catalog=res.get("catalogName"),
                       lcsc_params={p.get("paramNameEn"): p.get("paramValueEn") for p in (res.get("paramVOList") or [])})
        else:
            rec["lcsc_result"] = None
        # JLCPCB / EasyEDA library
        ep = os.path.join(jdir, c + ".easyeda.json")
        if os.path.exists(ep):
            try:
                er = json.load(open(ep)).get("result") or {}
                cp = (er.get("dataStr") or {}).get("head", {}).get("c_para", {})
                rec.update(jlc_title=er.get("title"), jlc_mfr=cp.get("Manufacturer"),
                           jlc_mpn=cp.get("Manufacturer Part"), jlc_package=cp.get("package"),
                           jlc_class=cp.get("JLCPCB Part Class"), jlc_smt=er.get("SMT"),
                           jlc_on_sale=er.get("jlcOnSale"),
                           jlc_fp_title=(er.get("packageDetail") or {}).get("title"),
                           jlc_fp_link=((er.get("packageDetail") or {}).get("dataStr") or {}).get("head", {}).get("c_para", {}).get("link"))
            except Exception as e:      # noqa: BLE001
                rec["easyeda_error"] = str(e)
        rec["lcsc_matches_design"] = (d_lcsc == [c])
        rows.append(rec)
        print(f"{c:10s} {','.join(refs)[:22]:22s} BOM='{r['Comment']}' | design mpn={d_mpn} | LCSC: {rec.get('lcsc_brand')} "
              f"{rec.get('lcsc_mpn')} [{rec.get('lcsc_package')}] smt={rec.get('lcsc_smt_label')} stock={rec.get('lcsc_stock')} "
              f"| JLC: {rec.get('jlc_mfr')} {rec.get('jlc_mpn')} [{rec.get('jlc_package')}] {rec.get('jlc_class')} smt={rec.get('jlc_smt')}"
              + ("" if rec["lcsc_matches_design"] else "  <-- LCSC number differs from design.py " + str(d_lcsc)))
    json.dump(rows, open(out_path, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
