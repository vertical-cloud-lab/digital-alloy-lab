"""Print the two one-page sheets as PDFs (letter, landscape): the measuring sheet, with a blank column for the
values, and the decisions page.

    python make_sheet.py            # writes measuring-sheet.pdf and decisions.pdf beside this file
    python make_sheet.py decisions  # one of them

It fails if a sheet is not one page. Needs Chrome or Chromium on the PATH (headless print). The Markdown files are
the source: edit one, then run this.
"""
import html
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
# name: (column widths in %, the heading of a blank last column or None, font size in pt)
SHEETS = {"measuring-sheet": ((3, 37, 11, 6, 31, 12), "Measured, date, initials", 6.35),
          "decisions": ((2.5, 17.5, 37, 31, 12), None, 6.6)}

CSS = """
@page { size: letter landscape; margin: 6mm 7mm 5mm 7mm; }
body { font: %(pt)spt/1.13 Arial, Helvetica, sans-serif; margin: 0; color: #000; }
h1 { font-size: 10pt; margin: 0 0 1pt 0; }
p { margin: 0 0 2pt 0; }
table { border-collapse: collapse; width: 100%; table-layout: fixed; }
th, td { border: 0.4pt solid #444; padding: 0.6pt 2pt; vertical-align: top; text-align: left; }
th { background: #ddd; }
tr.sec td { background: #eee; font-weight: bold; border-top: 0.9pt solid #000; }
code { font: 6pt "DejaVu Sans Mono", monospace; }
"""


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)  # a printed page has no links
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return s


def build_html(md, widths, blank, pt):
    out, para, rows = [], [], []
    table = lambda r: make_table(r, widths, blank)                   # noqa: E731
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
    return f"<!doctype html><meta charset='utf-8'><style>{CSS.replace('%(pt)s', str(pt))}</style>" + "\n".join(out)


def make_table(rows, widths, blank):
    head, body = rows[0], rows[1:]
    n = len(head) + (1 if blank else 0)
    assert n == len(widths), (n, widths)
    h = ["<table>" + "".join(f"<col style='width:{w}%'>" for w in widths)]
    h.append("<tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + (f"<th>{blank}</th>" if blank else "") + "</tr>")
    for r in body:
        if not r[0] and not any(r[2:]):  # a section row
            h.append(f"<tr class='sec'><td colspan='{n}'>{inline(r[1]).replace('<b>', '').replace('</b>', '')}"
                     "</td></tr>")
        else:
            h.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + ("<td></td>" if blank else "") + "</tr>")
    h.append("</table>")
    return "".join(h)


def pages(pdf):
    return len(re.findall(rb"/Type\s*/Page[^s]", pdf.read_bytes()))


def main():
    chrome = next((p for p in ("google-chrome", "chromium", "chromium-browser") if shutil.which(p)), None)
    if not chrome:
        sys.exit("no Chrome or Chromium on the PATH")
    names = sys.argv[1:] or list(SHEETS)
    bad = []
    for name in names:
        widths, blank, pt = SHEETS[name]
        out = HERE / f"{name}.pdf"
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "sheet.html"
            page.write_text(build_html((HERE / f"{name}.md").read_text(encoding="utf-8"), widths, blank, pt),
                            encoding="utf-8")
            subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                            f"--user-data-dir={tmp}/profile", f"--print-to-pdf={out}", page.as_uri()],
                           check=True, capture_output=True, timeout=120)
        n = pages(out)
        print(f"{out.name}: {n} page(s), {out.stat().st_size} bytes")
        if n != 1:
            bad.append(name)
    if bad:
        sys.exit(f"no longer one page: {', '.join(bad)}: shorten a row")


if __name__ == "__main__":
    main()
