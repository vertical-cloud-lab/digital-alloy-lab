"""Editable copies of the letters of intent: each part's letter and the template as .docx, the targets as .xlsx.

The Markdown files stay the source. This script only re-typesets them, so a drafter can hand a signer a Word file
to edit and put on their letterhead. Page 1 of each .docx is the letter (Times New Roman 11 pt, 1-inch margins, US
Letter, brackets highlighted for the signer to fill or strike). Page 2 holds the drafter's notes (who the letter fits,
the volume estimate, any variant) and must be deleted before sending. The .xlsx adds each target's first e-mail: its
draft from loi_outreach.md with the row's own opening sentence, and a tracker sheet with a status for each target.
The files go to a draft release, not to git.

    pip install python-docx openpyxl
    python market/export_loi_docs.py --out /tmp/loi_docs [--ref <commit>]

Check that each letter stays on page 1 with LibreOffice (its Liberation Serif has Times New Roman's metrics):

    soffice --headless --convert-to pdf --outdir /tmp/loi_pdf /tmp/loi_docs/*.docx
"""

import argparse
import csv
import re
import subprocess
from pathlib import Path

from docx import Document
from docx.enum.text import WD_BREAK, WD_COLOR_INDEX
from docx.shared import Inches, Pt
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "loi_template.md"
LETTERS = HERE / "loi_letters.md"
TARGETS = HERE / "loi_targets.csv"
OUTREACH = HERE / "loi_outreach.md"
REPO_URL = "https://github.com/vertical-cloud-lab/digital-alloy-lab"

LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+|[^)\s]+\.md)\)")
STYLE_RE = re.compile(r"(\*\*.+?\*\*|(?<![\w*])\*[^*\n]+?\*(?![\w*]))")
BRACKET_RE = re.compile(r"(\[[^\[\]]*\])")
HOOK_RE = re.compile(r"<!-- hook -->(.*?)<!-- /hook -->", re.DOTALL)
SHORT_LINE = 85  # source lines are hard-wrapped near 118 characters; a shorter line inside a paragraph is a real break


def split_template():
    """The template's letter block, cut into opening (to 'Dear ...'), body and closing ('This letter states' on)."""
    blocks = TEMPLATE.read_text(encoding="utf-8").split("\n---\n")
    letter, notes = blocks[1].strip("\n"), blocks[2].strip("\n")
    m_open = re.search(r"^Dear .*$", letter, flags=re.MULTILINE)
    i_close = letter.find("This letter states")
    return letter[: m_open.end()], letter[m_open.end():i_close].strip("\n"), letter[i_close:], notes


def split_letters():
    """Each part's section of loi_letters.md: title, the letter body, and the drafter's notes."""
    parts = []
    text = re.sub(r"<!--(?! ?/?VOL).*?-->\n?", "", LETTERS.read_text(encoding="utf-8"), flags=re.DOTALL)
    for sec in ("\n" + text).split("\n## ")[1:]:
        title, _, body = sec.partition("\n")
        pid = title.split(":")[0].strip()
        fits = re.search(r"\*\*Fits:\*\*.*?(?=\n\n)", body, flags=re.DOTALL)
        vol = re.search(r"<!-- VOL:.*?-->(.*?)<!-- /VOL -->", body, flags=re.DOTALL)
        variants = re.findall(r"^\*Variant.*?(?=\n\n|\Z)", body, flags=re.DOTALL | re.MULTILINE)
        letter = body
        if fits:
            letter = letter.replace(fits.group(0), "", 1)
        letter = re.sub(r"<!-- VOL:.*?<!-- /VOL -->\s*", "", letter, flags=re.DOTALL)
        for v in variants:
            letter = letter.replace(v, "", 1)
        vol_note = vol.group(1).strip() if vol else ""
        vol_note = re.sub(r"^\[Drafter's note, delete before sending:\s*", "", vol_note)
        vol_note = re.sub(r"\]$", "", vol_note)
        parts.append({"pid": pid, "title": title.strip(), "letter": letter.strip("\n"),
                      "fits": fits.group(0) if fits else "", "vol": vol_note, "variants": variants})
    return parts


def paragraphs(md):
    """Blank-line separated paragraphs, with '- ' lists split into items."""
    out = []
    for para in re.split(r"\n\s*\n", md.strip("\n")):
        lines = para.split("\n")
        if all(ln.startswith("- ") or ln.startswith("  ") for ln in lines) and lines[0].startswith("- "):
            item = []
            for ln in lines:
                if ln.startswith("- ") and item:
                    out.append(("bullet", item))
                    item = []
                item.append(ln[2:].strip() if ln.startswith("- ") else ln.strip())
            out.append(("bullet", item))
        elif para.startswith("### "):
            out.append(("heading", [para[4:].strip()]))
        else:
            out.append(("para", lines))
    return out


def join_lines(lines, keep_breaks):
    """Rejoin hard-wrapped source lines. With keep_breaks (the template's opening and closing), a short line ends
    in a real line break, as in the address and signature blocks."""
    text = ""
    for i, ln in enumerate(lines):
        ln = ln.strip()
        if i == 0:
            text = ln
        elif keep_breaks and len(lines[i - 1].rstrip()) < SHORT_LINE:
            text += "\n" + ln
        else:
            text += " " + ln
    return text


def add_runs(par, text, links_inline, highlight):
    """Add Markdown text to a python-docx paragraph: bold, italic, links, and brackets highlighted."""
    text = LINK_RE.sub((lambda m: f"{m.group(1)} ({m.group(2)})") if links_inline else (lambda m: m.group(1)), text)
    text = re.sub(r"`([^`]+)`", r"\1", text)  # code spans are plain text in a letter
    for tok in STYLE_RE.split(text):
        if not tok:
            continue
        bold = tok.startswith("**") and tok.endswith("**") and len(tok) > 4
        italic = not bold and tok.startswith("*") and tok.endswith("*") and len(tok) > 2
        inner = tok[2:-2] if bold else tok[1:-1] if italic else tok
        for piece in (BRACKET_RE.split(inner) if highlight else [inner]):
            if not piece:
                continue
            for k, line in enumerate(piece.split("\n")):
                if k:
                    par.add_run().add_break(WD_BREAK.LINE)
                run = par.add_run(line)
                run.bold, run.italic = bold or None, italic or None
                if highlight and BRACKET_RE.fullmatch(piece):
                    run.font.highlight_color = WD_COLOR_INDEX.YELLOW


def new_doc(title):
    doc = Document()
    props = doc.core_properties
    props.author, props.last_modified_by, props.title = "", "", title
    props.comments = "Draft for the signer to edit. Research only: nothing has been sent or agreed."
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.5), Inches(11)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Inches(1))
    for name in ("Normal", "List Bullet"):
        st = doc.styles[name]
        st.font.name, st.font.size = "Times New Roman", Pt(11)
        st.paragraph_format.space_before, st.paragraph_format.space_after = Pt(0), Pt(6)
        st.paragraph_format.line_spacing = 1.0
    return doc


def write_md(doc, md, links_inline=False, highlight=True, keep_breaks=False):
    for kind, lines in paragraphs(md):
        if kind == "heading":
            add_runs(doc.add_paragraph(), f"**{lines[0]}**", links_inline, False)
        elif kind == "bullet":
            add_runs(doc.add_paragraph(style="List Bullet"), " ".join(s.strip() for s in lines), links_inline, highlight)
        else:
            add_runs(doc.add_paragraph(), join_lines(lines, keep_breaks), links_inline, highlight)


def write_letter(doc, opening, body, closing):
    write_md(doc, opening, keep_breaks=True)
    write_md(doc, body)
    write_md(doc, closing, keep_breaks=True)


def notes_page(doc, title, blocks, footer):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    add_runs(doc.add_paragraph(), f"**{title}**", False, False)
    for md in blocks:
        if md:
            write_md(doc, md, links_inline=True, highlight=False)
    p = doc.add_paragraph()
    run = p.add_run(footer)
    run.italic, run.font.size = True, Pt(9)


def export_docx(out, ref):
    opening, body, closing, rules = split_template()
    src = f"Typeset from {REPO_URL} (market/, commit {ref}) by market/export_loi_docs.py. Research only: nothing here " \
          "has been sent or agreed, and no organization named has seen these words."
    doc = new_doc("Letter of intent: one-page template")
    write_letter(doc, opening, body, closing)
    notes_page(doc, "Notes for the drafter (delete this page before sending)", [rules], src)
    doc.save(out / "LOI_template.docx")
    written = ["LOI_template.docx"]
    for p in split_letters():
        doc = new_doc(f"Letter of intent draft: {p['title']}")
        write_letter(doc, opening, p["letter"], closing)
        vol = f"**Volume estimate for the drafter:** {p['vol']}" if p["vol"] else ""
        notes_page(doc, f"Notes for the drafter: {p['title']} (delete this page before sending)",
                   [p["fits"], vol, *p["variants"],
                    "The target's row in loi_targets.csv has its own letter_part, letter_volume, "
                    "letter_qualification_route and letter_they_provide; loi_template.md lists the solicitation "
                    "rules to check first."], src)
        name = f"LOI_{p['pid']}.docx"
        doc.save(out / name)
        written.append(name)
    return written


def outreach_drafts():
    """The e-mail drafts in loi_outreach.md, keyed by title as in the CSV's outreach_email column."""
    text = OUTREACH.read_text(encoding="utf-8")
    body = text.split("<!-- BEGIN:emails -->", 1)[1].split("<!-- END:emails -->", 1)[0]
    drafts = {}
    for block in ("\n" + body).split("\n## ")[1:]:
        title, _, mail = block.partition("\n")
        drafts[title.strip()] = mail
    return drafts


def first_email(mail, hook):
    """A draft as plain text, with the target's own opening sentence in place of the bracketed one."""
    paras = [p.split("\n") for p in re.split(r"\n\s*\n", mail.strip()) if p.strip()]
    text = "\n\n".join(join_lines(p, keep_breaks=True) for p in paras)
    text = HOOK_RE.sub(lambda m: hook.strip() or m.group(1), text)
    return re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL).replace("**", "").strip()


STATUSES = ("not contacted", "e-mailed", "call held", "letter drafted", "letter signed", "declined", "no reply")


def add_tracker(wb, rows):
    """A sheet to run the outreach from: each target's rank, part, role and draft, then blank columns to fill in."""
    head = rows[0]
    keep = ["rank", "part_id", "target", "role_to_approach", "outreach_email"]
    blank = ["status", "last_contact", "next_step", "notes"]
    ws = wb.create_sheet("tracker")
    ws.append(keep + blank)
    for r in rows[1:]:
        ws.append([int(r[head.index("rank")])] + [r[head.index(k)] for k in keep[1:]] + [STATUSES[0], None, None, None])
    widths = {"rank": 6, "part_id": 15, "target": 30, "role_to_approach": 50, "outreach_email": 24, "status": 15,
              "last_contact": 13, "next_step": 36, "notes": 48}
    for j, name in enumerate(keep + blank, start=1):
        col = get_column_letter(j)
        ws.column_dimensions[col].width = widths[name]
        ws[f"{col}1"].font = Font(bold=True)
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    status = get_column_letter(len(keep) + 1)
    dv = DataValidation(type="list", formula1='"' + ",".join(STATUSES) + '"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"{status}2:{status}{len(rows)}")
    ws.freeze_panes = "D2"
    ws.auto_filter.ref = ws.dimensions


def export_xlsx(out, ref):
    rows = list(csv.reader(TARGETS.open(encoding="utf-8")))
    drafts, head = outreach_drafts(), rows[0]
    i_mail, i_hook = head.index("outreach_email"), head.index("email_hook")
    for k, r in enumerate(rows):
        r.insert(i_hook + 1, "first_email" if k == 0 else first_email(drafts[r[i_mail]], r[i_hook]))
    wb = Workbook()
    wb.properties.creator, wb.properties.title = "", "Letter-of-intent targets (DAL issue 573)"
    ws = wb.active
    ws.title = "targets"
    widths = {"rank": 6, "score": 6, "part_id": 15, "part_rank": 6, "target": 28, "likelihood": 6, "value": 6,
              "region": 12, "sector": 10, "confidence": 10, "outreach_email": 22, "location": 18, "first_email": 80}
    for r in rows:
        ws.append([int(c) if c.isdigit() else c for c in r])
    for j, name in enumerate(rows[0], start=1):
        col = get_column_letter(j)
        ws.column_dimensions[col].width = widths.get(name, 60 if name in ("notes", "sources", "relation_to_part",
                                                                          "letter_volume") else 36)
        ws[f"{col}1"].font = Font(bold=True)
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "F2"
    ws.auto_filter.ref = ws.dimensions
    add_tracker(wb, rows)
    about = wb.create_sheet("about")
    for line in [
        "Letter-of-intent targets for the six anchor parts (DAL issue 573, thread 4 of issue 568).",
        f"Copied from market/loi_targets.csv at commit {ref} ({REPO_URL}); the CSV and loi_targets.yaml are the source.",
        "Ranked by likelihood x value (1-5 each); ties go to the regional target, then the higher value.",
        "Research only: nobody was contacted, and nothing was sent or signed. No contact details by design.",
        "outreach_email names the draft in loi_outreach.md; email_hook replaces its bracketed sentence about the reader.",
        "first_email is that draft with the row's email_hook in place; fill or strike its remaining brackets.",
        "tracker has one row per target for the outreach itself; its status column has a list to pick from.",
        "A filled-in copy holds contacts and replies: keep it in the proposal's private folder, never in the repo or a release.",
    ]:
        about.append([line])
    about.column_dimensions["A"].width = 120
    wb.save(out / "loi_targets.xlsx")
    return ["loi_targets.xlsx"]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=Path("/tmp/loi_docs"))
    ap.add_argument("--ref", help="commit the files are built from (default: HEAD)")
    args = ap.parse_args()
    ref = args.ref or subprocess.run(["git", "-C", str(HERE), "rev-parse", "--short=7", "HEAD"],
                                     capture_output=True, text=True).stdout.strip()
    args.out.mkdir(parents=True, exist_ok=True)
    for name in export_docx(args.out, ref) + export_xlsx(args.out, ref):
        print(args.out / name)


if __name__ == "__main__":
    main()
