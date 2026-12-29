#!/usr/bin/env python3
"""Build the two small inputs check_parts.py needs, and optionally download the data sheets to read.

    kicad-cli sch export netlist --format kicadsexpr -o sch.net scan-controller.kicad_sch
    python3 prep_inputs.py sch.net scan-controller-bom.csv <scratch dir from fetch_lib.py> out_dir [--datasheets]

sch_pins.json   every schematic pin with its net, pin name and pin type, from the netlist kicad-cli writes
bom_lines.json  per LCSC number: the references, and the maker part, maker, package and data sheet link that JLC's
                parts search and LCSC's product record give (nothing else from those records is kept)

--datasheets saves each linked PDF to <scratch>/ds/<C number>.pdf with a text copy beside it. Those files and the
vendor records stay in the scratch directory; they are never committed.
"""
import csv
import json
import subprocess
import sys
from pathlib import Path


def parse(text):
    """Tiny s-expression reader: nested lists of strings."""
    out, stack, i, n = None, [], 0, len(text)
    while i < n:
        ch = text[i]
        if ch == "(":
            new = []
            if stack:
                stack[-1].append(new)
            stack.append(new)
            i += 1
        elif ch == ")":
            done = stack.pop()
            if not stack:
                out = done
            i += 1
        elif ch == '"':
            j, buf = i + 1, []
            while text[j] != '"':
                if text[j] == "\\":
                    j += 1
                buf.append(text[j])
                j += 1
            stack[-1].append("".join(buf))
            i = j + 1
        elif ch.isspace():
            i += 1
        else:
            j = i
            while j < n and not text[j].isspace() and text[j] not in "()":
                j += 1
            stack[-1].append(text[i:j])
            i = j
    return out


def kids(node, name):
    return [c for c in node if isinstance(c, list) and c and c[0] == name]


def one(node, name, default=""):
    k = kids(node, name)
    return k[0][1] if k and len(k[0]) > 1 and isinstance(k[0][1], str) else default


def sch_pins(netlist):
    tree = parse(Path(netlist).read_text())
    comps, pins = {}, {}
    for c in kids(kids(tree, "components")[0], "comp"):
        props = {}
        for f in (kids(kids(c, "fields")[0], "field") if kids(c, "fields") else []):
            props[one(f, "name")] = f[-1] if isinstance(f[-1], str) else ""
        for p in kids(c, "property"):
            props[one(p, "name")] = one(p, "value")
        src = kids(c, "libsource")
        comps[one(c, "ref")] = {"value": one(c, "value"), "footprint": one(c, "footprint"), "lib": one(src[0], "lib") if src else "",
                                "part": one(src[0], "part") if src else "", "props": props}
    for net in kids(kids(tree, "nets")[0], "net"):
        for node in kids(net, "node"):
            pins.setdefault(one(node, "ref"), {})[one(node, "pin")] = {"net": one(net, "name"), "func": one(node, "pinfunction"),
                                                                     "type": one(node, "pintype")}
    return {"pins": pins, "comps": comps}


def load(path):
    try:
        return json.load(open(path))
    except (OSError, ValueError):
        return {}


def bom_lines(bom_csv, scratch):
    lines = {}
    for r in csv.DictReader(open(bom_csv)):
        e = lines.setdefault(r["LCSC Part #"].strip(), {"lcsc": r["LCSC Part #"].strip(), "refs": [], "value": r["Comment"], "fp": r["Footprint"]})
        e["refs"] += r["Designator"].replace(" ", "").split(",")
    for c, e in lines.items():
        j = (((load(scratch / "jlc" / f"{c}.json").get("data") or {}).get("componentPageInfo") or {}).get("list") or [])
        j = next((x for x in j if x.get("componentCode") == c), {})
        k = load(scratch / "lcsc" / f"{c}.json").get("result") or {}
        lib = load(scratch / "easyeda" / f"{c}.json").get("result") or {}
        e.update({"jlc_mpn": j.get("componentModelEn"), "jlc_brand": j.get("componentBrandEn"), "jlc_pkg": j.get("componentSpecificationEn"),
                  "jlc_ds": j.get("dataManualUrl"), "jlc_type": j.get("componentLibraryType"), "lcsc_mpn": k.get("productModel"),
                  "lcsc_brand": k.get("brandNameEn"), "lcsc_pkg": k.get("encapStandard"), "lcsc_ds": k.get("pdfUrl"),
                  "lib_pkg": (lib.get("packageDetail") or {}).get("title"),
                  "lib_mpn": (((lib.get("dataStr") or {}).get("head") or {}).get("c_para") or {}).get("Manufacturer Part")})
    return list(lines.values())


def datasheets(lines, scratch):
    import requests
    ua = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)", "Referer": "https://www.lcsc.com/"}
    (scratch / "ds").mkdir(exist_ok=True)
    for e in lines:
        if e["fp"].startswith(("R_", "C_")):
            continue  # chip resistors and ceramic capacitors: nothing to orient
        pdf = scratch / "ds" / f"{e['lcsc']}.pdf"
        if pdf.exists() and pdf.stat().st_size > 5000:
            continue
        state = "no link"
        for url in (e.get("lcsc_ds"), e.get("jlc_ds")):
            if not url:
                continue
            try:
                r = requests.get("https:" + url if url.startswith("//") else url, timeout=60, headers=ua)
            except requests.RequestException as ex:
                state = repr(ex)[:80]
                continue
            if r.status_code == 200 and r.content[:4] == b"%PDF":
                pdf.write_bytes(r.content)
                subprocess.run(["pdftotext", "-layout", str(pdf), str(pdf.with_suffix(".txt"))], check=False, capture_output=True)
                state = "saved"
                break
            state = f"http {r.status_code}, not a PDF"
        print(e["lcsc"], e["refs"][0], state)


def main():
    netlist, bom_csv, scratch, out = sys.argv[1], sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
    out.mkdir(parents=True, exist_ok=True)
    sp = sch_pins(netlist)
    json.dump(sp, open(out / "sch_pins.json", "w"), indent=0)
    lines = bom_lines(bom_csv, scratch)
    json.dump(lines, open(out / "bom_lines.json", "w"), indent=0)
    print(len(sp["pins"]), "references with pins,", len(lines), "LCSC numbers")
    if "--datasheets" in sys.argv[5:]:
        datasheets(lines, scratch)


if __name__ == "__main__":
    main()
