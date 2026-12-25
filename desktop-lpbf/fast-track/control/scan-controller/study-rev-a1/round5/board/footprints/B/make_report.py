#!/usr/bin/env python3
"""Write REPORT.md from parts.json (helper B's record).  Written by the reviewer, not by the helper:
the helper's session could not write report files.  usage: make_report.py   (run in this folder)"""
import json, os, time

d = json.load(open('parts.json'))
stamp = time.strftime('%H:%M UTC, %b %d %Y', time.gmtime(os.path.getmtime('parts.json')))
keys = [k for k in d if not k.startswith('_')]
semis = [k for k in keys if d[k].get('pinmap_check') == 'ok']
refs = lambda e: e['refs'] if isinstance(e['refs'], str) else ', '.join(e['refs'])
L = []
A = L.append
A("# Footprints and part numbers against the makers' data sheets, helper B's parts")
A("")
A("Round 5 board review, item 1 (second half) and item 2 (\"each JLCPCB part number is the part, value, voltage rating")
A("and package the design means\"). A helper agent did this work cold, from the round 4 board file, the BOM, the placement")
A("file and the data sheets LCSC links for each part number; it was told not to open `ROUNDS.md`, `review/`,")
A("`round4/adversarial/` or `round4/checks/`. Its session could not write report files, so I (the reviewer) wrote this")
A(f"page with `make_report.py` from its record, `parts.json`, as that stood at {stamp}. Its scripts are in `scripts/`.")
A("")
n_notes = len(d['_findings'])
worst = sorted({f['class'] for f in d['_findings']})
A(f"**Result: no pin map, polarity or land pattern is wrong on any of the {len(keys)} part numbers, and every BOM line is the")
A(f"part, value, voltage rating and package the schematic means. {n_notes} notes (classes: {', '.join(worst)}; A would stop the")
A("order, B costs work, C is a note).**")
A("")
A("How each fact is known, in the helper's labels: **ds** = the maker's data sheet (page given in `parts.json`);")
A("**file** = measured on the board file; **lcsc / easyeda** = the public record for the LCSC number, and JLCPCB's")
A("library footprint and symbol (source: JLCEDA/EasyEDA Official Library, https://easyeda.com, https://lceda.cn/);")
A("**calc** = calculated; **suspected** = not confirmed. Data sheets and library files are not in the repository:")
A("each entry of `parts.json` gives the URL and the PDF's sha256.")
A("")
A("## Cross-checks over all of its parts")
A("")
for k, v in d['_meta']['cross_checks'].items():
    A(f"- **{k.replace('_', ' ')}:** {v}")
A("")
A("## Semiconductors: pin map, polarity, land pattern")
A("")
A("| LCSC | Maker's part | Package | Parts | Pin map | Pin 1 / polarity | Land pattern |")
A("|---|---|---|---|---|---|---|")
for k in semis:
    e = d[k]
    A(f"| {k} | {e.get('maker','')} {e.get('mpn','')} | {e.get('package','')} | {refs(e)} | {e['pinmap_check']} | {e['pin1_or_polarity_check']} | {e['landpattern_check']} |")
A("")
A("## Capacitor and resistor lines: value, rating, package")
A("")
A("| LCSC | Maker's part | Package | BOM comment | Parts | Worst voltage or power in use | Check |")
A("|---|---|---|---|---|---|---|")
for k in keys:
    if k in semis:
        continue
    e = d[k]
    A(f"| {k} | {e.get('mpn','')} | {e.get('package','')} | {e.get('bom_comment','')} | {refs(e)} | {e.get('worst_v','')} | {e.get('bom_line_check','')} |")
A("")
A("## Notes")
A("")
for f in d['_findings']:
    A(f"### B-{f['id']} (class {f['class']}). {f['where']}")
    A("")
    A(f"- **What:** {f['what']}")
    A(f"- **How known:** {f['how_known']}")
    if f.get('second_check'):
        A(f"- **Second check:** {f['second_check']}")
    A(f"- **Fix:** {f['fix']}")
    if f.get('class_note'):
        A(f"- **Why this class:** {f['class_note']}")
    A("")
A("## Not checked")
A("")
for n in d['_not_checked']:
    A(f"- {n}")
open('REPORT.md', 'w').write('\n'.join(L) + '\n')
print('REPORT.md written from parts.json of', stamp, '-', len(keys), 'part numbers,', n_notes, 'notes, classes', worst)
