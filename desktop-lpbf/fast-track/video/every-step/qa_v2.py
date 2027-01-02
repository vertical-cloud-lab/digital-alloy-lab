#!/usr/bin/env python3
"""Cross-chapter checks for v2 of the every-step video (issue 476), run before rendering and again before upload.

    /tmp/venv/bin/python qa_v2.py [--root <checkout>] [chapters...]

1. Narration prices: a dollar amount over $1,000 in `say` must be rounded to the nearest $500 (CLAUDE.md).
2. Contact details: no e-mail addresses or phone numbers anywhere in a storyboard (this repo is public).
3. The same quantity, the same value: for a few numbers every chapter repeats (the now total, the cap's headroom,
   the bench opening, the screw drive's stroke, the purge time, the laser circuit, the chiller), list each distinct
   value with the beats that use it, so a disagreement between chapters shows up before the render.
4. Old design in the present tense: beats that mention what v2 replaced (the RTC4's Windows PC, the bought piston
   stage, the building chilled-water loop, recirculating gas) are listed for a read; each should say it is insurance,
   later, or gone.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import es  # noqa: E402

PRICE = re.compile(r"\$\s?(\d{1,3}(?:,\d{3})+|\d{4,})(?:\.\d+)?|\b(\d{1,3}(?:,\d{3})+|\d{4,})\s+dollars\b")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"\(?\b\d{3}\)?[ .-]\d{3}[ .-]\d{4}\b")

# quantity -> regex with one group for the value (searched in say, facts and visual text)
QUANT = {
    "now total ($)": r"now[^.$]{0,40}\$\s?(3\d,\d{3})",
    "bench opening (mm)": r"(\d{3}\s?[×x]\s?\d{3})\s?mm (?:opening|cut-?out)|opening[^.]{0,30}?(\d{3}\s?[×x]\s?\d{3})",
    "screw stroke (mm)": r"(\d{2,3}) (?:mm|millimeters?) of stroke|stroke[^.]{0,20}?(\d{2,3})\s?(?:mm|millimeters?)",
    "purge time (min)": r"purge[^.]{0,60}?(\d+(?:\.\d+)?)\s?(?:min\b|minutes)",
    "laser circuit": r"(\d{3}) ?(?:V|volts?)[^.]{0,30}?(\d{2}) ?(?:A|amps?)\b[^.]{0,20}two-pole",
    "chiller": r"\b(CW-?\d{4}[A-Z]*)\b",
}
OLD = {
    "Windows PC": r"Windows PC",
    "bought piston stage": r"X-LSM150B|Zaber (?:piston|stage) (?:as|for) the piston|bought piston",
    "building chilled water": r"building(?:'s)? chilled[- ]water|chilled-water loop",
    "recirculation": r"recircul",
}


def texts(b: dict) -> list[str]:
    out = [b.get("say", ""), b.get("heading", ""), b.get("gap", "")]
    out += [f"{f.get('k', '')}: {f.get('v', '')}" for f in b.get("facts", []) or []]
    v = b.get("visual") or {}
    out += [str(v.get(k, "")) for k in ("text", "sub", "title", "caption")]
    for r in v.get("rows", []) or []:
        out.append(" ".join(str(x) for x in (r.values() if isinstance(r, dict) else r)))
    return [t for t in out if t]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("chapters", nargs="*", type=int)
    ap.add_argument("--root")
    a = ap.parse_args()
    root = Path(a.root) if a.root else HERE.parents[3]
    chs = a.chapters or list(range(0, 9))
    bad = 0
    vals: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    old: dict[str, list[str]] = defaultdict(list)
    for n in chs:
        p = root / es.REL / f"ch{n}" / "storyboard.json"
        if not p.exists():
            continue
        story = json.loads(p.read_text())
        for b in story["beats"]:
            bid = b["id"]
            for m in PRICE.finditer(b.get("say", "")):
                x = int((m.group(1) or m.group(2)).replace(",", ""))
                if x > 1000 and x % 500:
                    print(f"PRICE  {bid}: '{m.group(0)}' in narration is not rounded to the nearest $500")
                    bad += 1
            for t in texts(b):
                for m in EMAIL.finditer(t):
                    if not re.search(r"\.(png|jpg|py|json|csv|md)$", m.group(0)):
                        print(f"EMAIL  {bid}: {m.group(0)}")
                        bad += 1
                for m in PHONE.finditer(t):
                    print(f"PHONE? {bid}: {m.group(0)}")
                for q, rx in QUANT.items():
                    for m in re.finditer(rx, t, flags=re.I):
                        v = " ".join(g for g in m.groups() if g)
                        v = re.sub(r"\s", "", v).replace("x", "×")
                        if bid not in vals[q][v]:
                            vals[q][v].append(bid)
                for k, rx in OLD.items():
                    if re.search(rx, t, flags=re.I) and bid not in old[k]:
                        old[k].append(bid)
    print("\nThe same quantity across chapters (each value, then the beats that show it):")
    for q, d in vals.items():
        flag = "  <-- more than one value" if len(d) > 1 else ""
        print(f"  {q}{flag}")
        for v, ids in sorted(d.items(), key=lambda kv: -len(kv[1])):
            print(f"     {v}: {len(ids)} beats ({', '.join(ids[:8])}{' ...' if len(ids) > 8 else ''})")
    print("\nMentions of what v2 replaced (read each: insurance, later, or gone?):")
    for k, ids in old.items():
        print(f"  {k}: {len(ids)} beats ({', '.join(ids[:14])}{' ...' if len(ids) > 14 else ''})")
    print(f"\n{bad} problems")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
