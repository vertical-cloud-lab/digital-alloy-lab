"""List each part's cut FT-1 pieces in its RECONSTRUCTION.md (run after make_print_sections.py, and after a rebuild).

    python note_print_pieces.py            (any env with Python 3)

Reads `<slug>/print/*.json` (written by make_print_sections.py; the lattice coupon is described in the lattice section
already) and writes or replaces a "## FT-1 pieces cut from this model" section at the end of `<slug>/RECONSTRUCTION.md`.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
HEAD = "## FT-1 pieces cut from this model"


def section(folder):
    rows = []
    for j in sorted((folder / "print").glob("*.json")):
        if j.stem == "lattice-coupon":
            continue
        r = json.loads(j.read_text())
        ext = " x ".join(f"{v:g}" for v in r.get("extent_mm", []))
        bed = (r.get("ft1_best_bed") or "").split(" (")[0]
        scale = "" if abs(float(r.get("scale", 1.0)) - 1.0) < 1e-9 else f" at {r['scale']:g}x"
        rows.append(f"| `print/{j.stem}.stl`{scale} ([preview](print/{j.stem}.png)) | {ext} | {bed} | {r.get('tests', '')} |")
    if not rows:
        return ""
    return "\n".join([HEAD, "",
                      "Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the "
                      "release zip, and each piece's `.json` beside its preview records the fit.", "",
                      "| Piece | Size (mm) | Bed | What it tests |", "|---|---|---|---|"] + rows) + "\n"


def main():
    n = 0
    for md in sorted(HERE.glob("*/RECONSTRUCTION.md")):
        sec = section(md.parent)
        text = md.read_text()
        text = re.sub(r"\n" + re.escape(HEAD) + r"\n.*?(?=\n## |\Z)", "\n", text, flags=re.S).rstrip("\n") + "\n"
        if sec:
            text = text + "\n" + sec
            n += 1
        md.write_text(text)
    print(f"{n} RECONSTRUCTION.md files list their cut pieces")


if __name__ == "__main__":
    main()
