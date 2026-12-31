"""Print work-instruction.md as a one-page PDF (letter, portrait) with three stills from the video.

    python make_instruction.py      # writes work-instruction.pdf beside this file

Needs Chrome or Chromium on the PATH (headless print), like audit-dec26/fixes/make_sheet.py, whose Markdown
reader it reuses. It fails if the page overflows.
"""
import importlib.util
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("make_sheet", HERE.parents[1] / "audit-dec26" / "fixes" / "make_sheet.py")
ms = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ms)

STILLS = [("03-endmill-section.png", "Step 4: section at the cutter, 0.1 mm outside the end wall"),
          ("03-drill.png", "Step 5: drilling from outside, box upside down"),
          ("06-key-section.png", "Step 9: the key tilted past the roof flange (section)")]
CSS = ms.CSS.replace("size: letter landscape; margin: 6mm 7mm 5mm 7mm;", "size: letter portrait; margin: 7mm 8mm 6mm 8mm;")
CSS += """
.pics { display: flex; gap: 3mm; margin: 2pt 0 3pt 0; }
.pics figure { margin: 0; flex: 1; }
.pics img { width: 100%; border: 0.4pt solid #888; }
.pics figcaption { font-size: 7pt; }
"""


def main():
    chrome = next((p for p in ("google-chrome", "chromium", "chromium-browser") if shutil.which(p)), None)
    if not chrome:
        sys.exit("no Chrome or Chromium on the PATH")
    md = (HERE / "work-instruction.md").read_text(encoding="utf-8")
    page = ms.build_html(md, (3, 46, 19, 32), None, 8.2)
    page = page.replace(ms.CSS.replace("%(pt)s", "8.2"), CSS.replace("%(pt)s", "8.2"))
    pics = "<div class='pics'>" + "".join(
        f"<figure><img src='{(HERE / 'out' / 'stills' / f).as_uri()}'><figcaption>{c}</figcaption></figure>"
        for f, c in STILLS) + "</div>"
    i = page.index("<table>")
    page = page[:i] + pics + page[i:]
    out = HERE / "work-instruction.pdf"
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "wi.html"
        f.write_text(page, encoding="utf-8")
        subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                        "--allow-file-access-from-files", f"--user-data-dir={tmp}/profile", f"--print-to-pdf={out}",
                        f.as_uri()], check=True, capture_output=True, timeout=120)
    n = ms.pages(out)
    print(f"{out.name}: {n} page(s), {out.stat().st_size} bytes")
    if n != 1:
        sys.exit("more than one page: shorten a row")


if __name__ == "__main__":
    main()
