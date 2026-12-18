"""Flag print notes that contradict the computed FT-1 fit (issue 579): a suggested scale above the best scale,
"fits full size" when nothing fits, or "too long", "too tall" or "does not fit" when the whole part fits. It reads
the "Printing it on FT-1" section of each RECONSTRUCTION.md and `ft1` in part.yaml. A heuristic: read the notes too.

Usage: python check_print_notes.py [FIELD_DIR] [slug ...]   (FIELD_DIR defaults to this file's folder)
"""
import re, sys
from pathlib import Path
import yaml

args = sys.argv[1:]
field = Path(args.pop(0)) if args and Path(args[0]).is_dir() else Path(__file__).resolve().parent
only = set(args)
checked = flagged = 0
for pd in sorted(p for p in field.iterdir() if (p / "part.yaml").exists()):
    if only and pd.name not in only:
        continue
    y = yaml.safe_load((pd / "part.yaml").read_text())
    ft = y.get("ft1") or {}
    best = float(ft.get("best_scale") or 0)
    full = ft.get("fits_full_size_on") or []
    md = (pd / "RECONSTRUCTION.md").read_text()
    m = re.search(r"## Printing it on FT-1\n(.*?)(\n## |\Z)", md, re.S)
    note = m.group(1) if m else ""
    # medlib's generated fit sentence ("The whole part ... fit ...") agrees with the fit by construction
    note = re.sub(r"The whole part (does not fit|fits) FT-1 at full size[^.]*\.(\d+x[^.]*\.)?", "", note)
    flags = []
    for pct in re.findall(r"(\d{2,3})\s?%\s*(?:scale)?", note):
        v = int(pct) / 100
        if 0.1 < v < 1.0 and v > best + 0.005 and not full:
            ctx = note[max(0, note.find(pct) - 40): note.find(pct) + 20].replace("\n", " ")
            if "porosity" not in ctx and "open" not in ctx and "dense" not in ctx:
                flags.append(f"scale {pct} % > best {best:.3f}x: ...{ctx}...")
    for sc in re.findall(r"(0\.\d+)\s?x\b", note):
        if float(sc) > best + 0.005 and not full:
            flags.append(f"scale {sc}x > best {best:.3f}x")
    low = note.lower()
    if not full and re.search(r"fits (ft-1 )?(whole |at )?full size|fits ft-1 at full size|whole .* fits", low):
        flags.append("note says it fits full size, verdict: " + str(ft.get("verdict")))
    if full and re.search(r"too (long|tall|wide|big)|does not fit|doesn't fit", low):
        flags.append("note says too big, but it fits full size on " + ", ".join(full))
    checked += 1
    if flags:
        flagged += 1
        print(f"{pd.name}: best {best:.3f}x, full on {full or 'none'}")
        for f in flags:
            print("   -", f)
print(f"{checked} print notes checked, {flagged} flagged")
