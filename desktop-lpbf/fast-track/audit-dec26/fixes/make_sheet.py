"""Print measuring-sheet.md as a one-page PDF (letter, landscape) with a blank column for the values.

    python make_sheet.py            # writes measuring-sheet.pdf beside this file, and fails if it is not one page

Needs Chrome or Chromium on the PATH (headless print). The Markdown file is the source: edit it, then run this.
"""
import html
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "measuring-sheet.md"
OUT = HERE / "measuring-sheet.pdf"

CSS = """
@page { size: letter landscape; margin: 6mm 7mm 5mm 7mm; }
body { font: 6.35pt/1.13 Arial, Helvetica, sans-serif; margin: 0; color: #000; }
h1 { font-size: 10pt; margin: 0 0 1pt 0; }
p { margin: 0 0 2pt 0; }
table { border-collapse: collapse; width: 100%; table-layout: fixed; }
th, td { border: 0.4pt solid #444; padding: 0.6pt 2pt; vertical-align: top; text-align: left; }
th { background: #ddd; }
tr.sec td { background: #eee; font-weight: bold; border-top: 0.9pt solid #000; }
code { font: 6pt "DejaVu Sans Mono", monospace; }
col.c0 { width: 3%; } col.c1 { width: 37%; } col.c2 { width: 11%; } col.c3 { width: 6%; }
col.c4 { width: 31%; } col.c5 { width: 12%; }
"""


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)  # a printed page has no links
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return s


def build_html(md):
    out, para, rows = [], [], []
    for line in md.splitlines():
        if line.startswith("# "):
            out.append(f"<h1>{inline(line[2:])}</h1>")
        elif line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if set(cells[0]) <= {"-", " "} and all(set(c) <= {"-", " ", ":"} for c in cells):
                continue
            rows.append(cells)
        elif line.strip():
            if rows:  # a paragraph after the table
                out.append(table(rows))
                rows = []
            para.append(line.strip())
            continue
        if not line.strip() or line.startswith("|") or line.startswith("# "):
            if para:
                out.append(f"<p>{inline(' '.join(para))}</p>")
                para = []
    if rows:
        out.append(table(rows))
    if para:
        out.append(f"<p>{inline(' '.join(para))}</p>")
    return f"<!doctype html><meta charset='utf-8'><style>{CSS}</style>" + "\n".join(out)


def table(rows):
    head, body = rows[0], rows[1:]
    h = ["<table>" + "".join(f"<col class='c{i}'>" for i in range(len(head) + 1))]
    h.append("<tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "<th>Measured, date, initials</th></tr>")
    for r in body:
        if not r[0] and not any(r[2:]):  # a section row
            h.append(f"<tr class='sec'><td colspan='{len(head) + 1}'>{inline(r[1]).replace('<b>', '').replace('</b>', '')}"
                     "</td></tr>")
        else:
            h.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "<td></td></tr>")
    h.append("</table>")
    return "".join(h)


def pages(pdf):
    return len(re.findall(rb"/Type\s*/Page[^s]", pdf.read_bytes()))


def main():
    chrome = next((p for p in ("google-chrome", "chromium", "chromium-browser") if shutil.which(p)), None)
    if not chrome:
        sys.exit("no Chrome or Chromium on the PATH")
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "sheet.html"
        page.write_text(build_html(SRC.read_text(encoding="utf-8")), encoding="utf-8")
        subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={tmp}/profile", f"--print-to-pdf={OUT}", page.as_uri()],
                       check=True, capture_output=True, timeout=120)
    n = pages(OUT)
    print(f"{OUT.name}: {n} page(s), {OUT.stat().st_size} bytes")
    if n != 1:
        sys.exit("the sheet no longer fits one page: shorten a row")


if __name__ == "__main__":
    main()
