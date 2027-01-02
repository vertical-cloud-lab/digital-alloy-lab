"""Check every FDA number named in catalog_source.jsonl against openFDA (510(k) and PMA/HDE endpoints).

    python _research/check_fda.py        # writes _research/fda_check.json and prints mismatches

For each K-number it records openFDA's applicant, device name, decision date and product code, so the catalog's
regulatory column can be audited without opening each record. H-numbers (HDE) and P-numbers (PMA) are looked up in
the PMA endpoint.
"""
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
rows = [json.loads(l) for l in (HERE / "catalog_source.jsonl").read_text().splitlines() if l.strip()]
out_p = HERE / "_research" / "fda_check.json"
cache = json.loads(out_p.read_text()) if out_p.exists() else {}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "reference-parts-check"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode())
    except Exception as e:  # noqa: BLE001
        return {"error": type(e).__name__ + ": " + str(e)[:80]}


report = {}
for r in rows:
    text = " ".join(str(r.get(k, "")) for k in ("regulator", "certification"))
    nums = sorted(set(re.findall(r"\b([KHP]\d{6})\b", text)))
    for n in nums:
        if n not in cache:
            if n.startswith("K"):
                d = get(f"https://api.fda.gov/device/510k.json?search=k_number:{n}&limit=1")
                res = (d.get("results") or [{}])[0]
                cache[n] = {k: res.get(k) for k in ("k_number", "applicant", "device_name", "decision_date", "product_code")} if res else {"found": False, **({"error": d["error"]} if "error" in d else {})}
            elif n.startswith("H"):  # HDEs are not in openFDA's PMA endpoint: read FDA's HDE database page
                import html as _html
                url = f"https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfhde/hde.cfm?id={n}"
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (reference-parts-check)"})
                try:
                    with urllib.request.urlopen(req, timeout=30) as resp:
                        t = _html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", resp.read().decode(errors="ignore"))))
                    def fld(a, b):
                        m = re.search(re.escape(a) + r"\s+(.*?)\s+" + re.escape(b), t)
                        return m.group(1).strip() if m else None
                    cache[n] = {"hde_number": n, "trade_name": fld("Trade Name", "Classification Name"),
                                "applicant": (fld("Applicant", "HDE Number") or "").split("  ")[0][:60] or None,
                                "decision_date": fld("Decision Date", "Product Code"), "source": url}
                    if not cache[n]["trade_name"]:
                        cache[n]["found"] = False
                except Exception as e:  # noqa: BLE001
                    cache[n] = {"found": False, "error": type(e).__name__}
            else:
                d = get(f"https://api.fda.gov/device/pma.json?search=pma_number:{n}&limit=1")
                res = (d.get("results") or [{}])[0]
                cache[n] = {k: res.get(k) for k in ("pma_number", "applicant", "trade_name", "generic_name", "decision_date", "advisory_committee_description")} if res else {"found": False, **({"error": d["error"]} if "error" in d else {})}
            time.sleep(0.3)
        report.setdefault(r["slug"], {})[n] = cache[n]
out_p.write_text(json.dumps(cache, indent=1, sort_keys=True) + "\n")
(HERE / "_research" / "fda_check_by_part.json").write_text(json.dumps(report, indent=1) + "\n")
missing = [(s, n) for s, d in report.items() for n, v in d.items() if v.get("found") is False]
print(len(cache), "numbers checked;", len(missing), "not found in openFDA:")
for s, n in missing:
    print("  ", s, n, cache[n].get("error", ""))
