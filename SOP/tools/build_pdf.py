"""Build the printable SOP/atomizer-sop.pdf from SOP/atomizer-sop.md.

    pip install markdown
    python SOP/tools/build_pdf.py

Needs Google Chrome or Chromium for the PDF step, and PyMuPDF (pip install pymupdf) to put page
numbers in the contents: the page is built once, the page of each heading read back, then built again.
US Letter.
"""

import os
import re
import shutil
import subprocess
import tempfile

import markdown
import pymupdf

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "atomizer-sop.md")
OUT = os.path.join(HERE, "atomizer-sop.pdf")

CSS = """
@page {
  size: Letter;
  margin: 0.5in 0.55in 0.6in 0.55in;
  @bottom-left { content: "Atomizer SOP · Rev. REVISION"; font: 8pt Lato, sans-serif; color: #555; }
  @bottom-right { content: "Page " counter(page) " of " counter(pages); font: 8pt Lato, sans-serif; color: #555; }
}
html { font: 10.5pt/1.35 Lato, "Liberation Sans", sans-serif; color: #111; }
body { margin: 0; }
h1 { font-size: 24pt; margin: 0 0 2pt; }
h1 + p { margin-top: 0; color: #333; }
h2 { font-size: 15pt; margin: 0 0 6pt; padding: 3pt 6pt; background: #1d3f8f; color: white; break-after: avoid; }
h2.newpage { break-before: page; }
h3 { font-size: 11.5pt; margin: 9pt 0 3pt; border-bottom: 1.5px solid #1d3f8f; break-after: avoid; }
p { margin: 3pt 0 5pt; }
ul { margin: 3pt 0 5pt; padding-left: 1.3em; }
ul ul { margin: 2pt 0; }
li { margin: 2pt 0; break-inside: avoid; }
ol { margin: 3pt 0 5pt; padding-left: 2.1em; }
ol > li { position: relative; padding-left: 1.45em; }
ol > li::before {
  content: ""; position: absolute; left: 0.1em; top: 0.22em; width: 0.78em; height: 0.78em;
  border: 1.3px solid #333; border-radius: 2px; background: white;
}
ol > li::marker { font-weight: 700; }
ol ol { list-style: lower-alpha; padding-left: 1.4em; }
ol ol > li { padding-left: 0.2em; }
ol ol > li::before { display: none; }
strong { font-weight: 800; }
.tag {
  display: inline-block; font: 800 7.6pt/1 Lato, sans-serif; letter-spacing: 0.04em;
  padding: 2.2pt 3.5pt 1.8pt; border-radius: 3px; vertical-align: 1px; border: 1.2px solid #111;
}
.tag.kp { background: #111; color: white; }
.tag.sc { background: white; color: #111; }
code { font: 9pt "DejaVu Sans Mono", monospace; }
table { border-collapse: collapse; width: 100%; margin: 4pt 0 8pt; font-size: 9pt; line-height: 1.25; }
th, td { border: 1px solid #999; padding: 2.2pt 4pt; text-align: left; vertical-align: top; }
th { background: #e8ecf6; }
tr { break-inside: avoid; }
figure { margin: 6pt 0 10pt; text-align: center; break-inside: avoid; }
figure img { max-width: 100%; max-height: 8.9in; }
figure.tall img { max-height: 9.25in; }
figure.half img { max-height: 4.3in; }
figcaption { font-size: 9pt; color: #333; margin-top: 2pt; }
a { color: inherit; text-decoration: none; }
section.sub { break-inside: avoid; }
table.video { width: auto; margin: 2pt 0 8pt; font-size: 10pt; line-height: 1.35; border: 2px solid #1d3f8f; }
table.video td { border: none; padding: 5pt 8pt; vertical-align: middle; }
table.video img { width: 1.15in; display: block; }
p.example { font-size: 9.5pt; border-left: 3px solid #1d3f8f; padding: 2pt 0 2pt 8pt; }
table.example { break-inside: avoid; margin-top: 2pt; }
table.example th, table.example td { padding: 1pt 4pt; }
h2#contents { margin-top: 8pt; }
.toc { columns: 2; column-gap: 0.4in; font-size: 10pt; line-height: 1.3; margin: 4pt 0 8pt; }
.toc .te { break-inside: avoid; margin: 0 0 3.5pt; }
.toc a.l2 { display: flex; align-items: baseline; font-weight: 700; }
.toc .dots { flex: 1; border-bottom: 1.3px dotted #888; margin: 0 4pt; min-width: 0.3in; }
.toc .subs { font-size: 8.6pt; color: #333; padding-left: 1.1em; line-height: 1.3; }
.toc .subs .pg { font-weight: 700; }
.mk { position: absolute; font-size: 2px; color: white; }
ol > li.test { background: #fff3c4; border: 1.6px solid #d99a00; border-radius: 4px; padding: 3pt 5pt 3pt 1.75em; margin: 5pt 0; }
ol > li.test::before { left: 0.4em; top: 0.48em; }
"""

# Sections that start on a new page when printed. The rest follow on, so short ones don't leave pages blank
NEWPAGE = ["1. Safety", "3. Start Up", "4. Load", "5. Configure", "6. Atomizer Trial"]
# Subsections (h3) that start on a new page when printed, so a short one isn't split from its steps
NEWPAGE_SUB = []


def slug(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def contents(body, pages=None):
    """The contents box: each section with its page, and its subsections in smaller type under it."""
    heads = re.findall(r'<h([23])(?: class="[^"]*")? id="([^"]+)">(.*?)</h[23]>', body)
    out, cur = [], None
    for level, hid, title in heads:
        if hid == "contents":
            continue
        title = re.sub(r"<[^>]+>", "", title)
        pg = str(pages.get(hid, "00")) if pages else "00"
        if level == "2":
            cur = {"main": '<a class="l2" href="#%s"><span>%s</span><span class="dots"></span><span>%s</span></a>'
                   % (hid, title, pg), "subs": []}
            out.append(cur)
        elif cur is not None:
            cur["subs"].append('<a href="#%s">%s&nbsp;<span class="pg">%s</span></a>' % (hid, title, pg))
    html = []
    for e in out:
        subs = '<div class="subs">%s</div>' % " · ".join(e["subs"]) if e["subs"] else ""
        html.append('<div class="te">%s%s</div>' % (e["main"], subs))
    return '<div class="toc">%s</div>' % "".join(html)


def html_body(md_text):
    # The PDF doesn't need the link to itself
    md_text = re.sub(r" ·\s*\nPrintable copy: \[`atomizer-sop\.pdf`\]\(atomizer-sop\.pdf\)", "", md_text)
    body = markdown.markdown(md_text, extensions=["tables", "sane_lists", "toc"])
    body = body.replace("<code>KEYPAD</code>", '<span class="tag kp">KEYPAD</span>')
    body = body.replace("<code>SCREEN</code>", '<span class="tag sc">SCREEN</span>')
    # An image paragraph followed by an italic caption paragraph becomes one figure
    body = re.sub(
        r'<p><img alt="[^"]*" src="([^"]+)" ?/?></p>\s*<p><em>(.*?)</em></p>',
        lambda m: '<figure%s><img src="%s"><figcaption>%s</figcaption></figure>' % (
            ' class="tall"' if "fig3" in m.group(1) else ' class="half"' if re.search(r"fig[89]-", m.group(1)) else "",
            os.path.join(HERE, m.group(1)), m.group(2)),
        body, flags=re.S)
    for title in NEWPAGE:
        body = re.sub(r'<h2 id="([^"]+)">' + re.escape(title), r'<h2 class="newpage" id="\1">' + title, body)
    # Images in raw HTML blocks (the video box) need absolute paths too
    body = body.replace('src="img/', 'src="%s/' % os.path.join(HERE, "img"))
    # Keep each subsection (an h3 and everything up to the next heading) on one page when it fits
    body = re.sub(r'(<h3 id="[^"]+">.*?)(?=<h[23] |\Z)',
                  lambda m: ('<section>%s</section>' if "<figure" in m.group(1) else '<section class="sub">%s</section>')
                  % m.group(1), body, flags=re.S)
    for title in NEWPAGE_SUB:
        body = body.replace('<section class="sub"><h3 id="%s">' % slug(title),
                            '<section class="sub" style="break-before: page"><h3 id="%s">' % slug(title))
    # The run-log example table: tighter rows, kept on one page
    body = re.sub(r'(<p class="example">.*?</p>\s*)<table>', r'\1<table class="example">', body, flags=re.S)
    # The emphasized test steps get a box
    body = re.sub(r"<li>(\s*<p>)?<strong>TEST THE", lambda m: '<li class="test">%s<strong>TEST THE' % (m.group(1) or ""),
                  body)
    # Keep a number on the same line as its unit
    body = re.sub(r"(\d) (°C|N·m|mbar|bar|ppm|kHz|Hz|psi|g|mm|kg|%)(?=[\s.,;:)<])", "\\1\u00a0\\2", body)
    # In print the badge already sets the panel apart, so drop the colon after it
    body = re.sub(r'(<span class="tag (?:kp|sc)">\w+</span>):', r"\1", body)
    return body


def render(body, css, out, tmp):
    page = ('<!doctype html><html><head><meta charset="utf-8"><title>Atomizer SOP</title><style>%s</style></head>'
            '<body>%s</body></html>' % (css, body))
    chrome = next(c for c in ("google-chrome", "chromium", "chromium-browser") if shutil.which(c))
    path = os.path.join(tmp, "sop.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(page)
    subprocess.run([chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                    "--user-data-dir=" + os.path.join(tmp, "profile"),
                    "--print-to-pdf=" + out, "file://" + path], check=True, capture_output=True)


def with_toc(body, pages=None, markers=False):
    """Swap the Markdown contents list for the contents box; optionally tag each heading with its id."""
    body = re.sub(r'(<h2 id="contents">.*?</h2>)\s*<ul>.*?</ul>', lambda m: m.group(1) + contents(body, pages),
                  body, count=1, flags=re.S)
    if markers:
        body = re.sub(r'(<h[23] (?:class="newpage" )?id="([^"]+)">)', r'\1<span class="mk">@@\2@@</span>', body)
    return body


def main():
    with open(SRC, encoding="utf-8") as f:
        md_text = f.read()
    rev = re.search(r"Revision (\d{4}-\d{2}-\d{2})", md_text).group(1)
    css = CSS.replace("REVISION", rev)
    body = html_body(md_text)
    with tempfile.TemporaryDirectory() as tmp:
        # Pass 1: placeholder page numbers, and a marker in each heading to find its page
        probe = os.path.join(tmp, "probe.pdf")
        render(with_toc(body, markers=True), css, probe, tmp)
        pages = {}
        for i, pg in enumerate(pymupdf.open(probe)):
            for hid in re.findall(r"@@([^@\s]+)@@", pg.get_text()):
                pages.setdefault(hid, i + 1)
        # Pass 2: the real page numbers (same width as the placeholders, so nothing moves)
        render(with_toc(body, pages), css, OUT, tmp)
        # Check: the final PDF has the same page count, and each heading on the page the contents give
        final = pymupdf.open(OUT)
        assert final.page_count == pymupdf.open(probe).page_count, "page count changed between passes"
        heads = dict((hid, re.sub(r"<[^>]+>", "", t)) for hid, t in re.findall(r'<h[23](?: class="[^"]*")? id="([^"]+)">(.*?)</h[23]>', body))
        for hid, n in pages.items():
            if heads.get(hid) and heads[hid].split()[0] not in final[n - 1].get_text():
                print("check page of", hid)
        print("wrote", OUT, os.path.getsize(OUT) // 1024, "KB,", final.page_count, "pages")


if __name__ == "__main__":
    main()
