"""Redact e-mail addresses and phone numbers from Edison artifacts (issue 458).

Edison's answers, references and trajectories quote contact lines printed in the papers they cite:
corresponding authors' e-mails and phone numbers, and vendors' contact addresses. This repository is
public, so those are replaced with ``[email redacted]`` and ``[phone redacted]``. Author lists,
titles, DOIs and links stay: they are citations.

In a fetch script, scrub everything before it is written::

    sys.path.insert(0, str(next(p / "scripts" for p in Path(__file__).resolve().parents
                                if (p / "scripts" / "edison_redact.py").is_file())))
    from edison_redact import scrub  # noqa: E402

    path.write_text(scrub(answer))                                    # a string
    path.write_text(json.dumps(scrub(task.model_dump(mode="json"))))  # dicts and lists, recursively

On files already saved (JSON stays valid: only the string literals that change are rewritten)::

    python scripts/edison_redact.py PATH...           # redact in place; directories are walked
    python scripts/edison_redact.py --check PATH...   # report only; exit 1 if anything would change
    python scripts/edison_redact.py --show PATH...    # also list each match, masked, for review

``--show`` masks what it lists (e-mail local parts and every digit), so a public CI log never
shows the values.
"""

import argparse
import json
import re
import sys
from pathlib import Path

EMAIL_MARK = "[email redacted]"
PHONE_MARK = "[phone redacted]"

# An e-mail address, optionally as a mailto: link, also written "name [at] host", "{a, b}@host"
# (the braces may hold text from a neighboring column, which goes too) or with a space
# around the @ (as PDF text extraction sometimes leaves it). The top-level domain must be all lower
# or all upper case (and short if upper case), so core-shell notation running into a sentence
# ("Ni@Pt.The") or a heading run into an address ("...@unlv.edu.EXPERIMENTAL") is left alone.
# A match may start right after an escaped "\n", "\r" or "\t" in text that holds JSON or a repr.
_AN = r"(?:[^\W_]|[\ue000-\uf8ff])"  # a letter or digit, or a PDF ligature glyph ("epfl" -> "ep\ue104")
_ANH = r"(?:[\w-]|[\ue000-\uf8ff])"
EMAIL = re.compile(
    r"""
    (?:(?<=\\[nrt])|(?<![\w.%+\\\-\ue000-\uf8ff]))
    (?:mailto:)?
    (?:\{[^{}@]{1,300}\}|""" + _AN + r"""(?:[\w.%+-]|[\ue000-\uf8ff])*)
    (?:\ ?@\ ?|\ ?[\[({]at[\])}]\ ?|\uff20)
    (?:""" + _AN + r"(?:" + _ANH + r"*" + _AN + r""")?\.)+
    (?:[a-z]{2,24}|[A-Z]{2,6})
    (?![\w-])
    """,
    re.X,
)

# A labeled address whose domain was lost in text extraction ("E-mail: j.doe@" at the end of a line).
EMAIL_STUB = re.compile(r"(?i)(?P<label>\b(?:e-mail|email|mail|e)\s?:\s*)(?P<addr>[\w.%+-]+@)(?=\s|$)")

# Phone numbers: 7 to 15 digits in groups, with an optional +country code and "(0)" trunk prefix.
_SEP = r"(?:\ |\.|-|/|\ -\ |\ /\ |\.\ )"
_GROUPS = r"(?:" + _SEP + r"?(?:\(\d{1,5}\)|\d{1,5})){1,6}(?:\ ?(?:ext|x)\.?\ ?\d{1,5})?"
# 1) After a contact label: Tel., Telephone, Phone, Fax, Tel/Fax, Mobile, Cell, Telefon, Tél.
LABELED_PHONE = re.compile(
    r"""
    (?i:\b(?:tel(?:e(?:phone|fax|fon))?|phone|fax|facsimile|mobile|mob|cell(?:phone)?|
             t[ée]l[ée]phone|t[ée]l|tlf|whatsapp)\b\.?)
    (?:\s*(?i:no|nr|number)\b\.?)?
    (?:\s*/\s*(?i:fax|tel|phone)\b\.?)?
    (?:\s*\((?i:office|work|mobile|cell|fax|tel)\))?
    \s*[:：]?\s*
    (?P<num>(?:\+\ ?|00\ ?)?(?:\(\ ?\+?\d{1,4}\ ?\)[\ .\-]?)?\d{1,5}""" + _GROUPS + r""")
    (?!\d)
    """,
    re.X,
)
# 1b) "call +44 (0) 12 ...": only with a leading +.
CALL_PHONE = re.compile(
    r"(?i:\bcall\b(?:\s+us)?(?:\s+(?:at|on))?)\s*:?\s*(?P<num>\+\ ?\d{1,3}(?:[\ .\-]?\(\ ?\d{1,4}\ ?\))?"
    + _GROUPS + r")(?!\d)",
    re.X,
)
# 2) An international number written with a leading +, e.g. +1 801 422 1234 or +49 (0)89 289 12345.
INTL_PHONE = re.compile(
    r"(?<![\w+])(?P<num>\+\ ?\d{1,3}(?:[\ .\-]?\(\ ?\d{1,4}\ ?\))?" + _GROUPS + r")(?!\d)", re.X
)
# 2b) The same written with a 00 prefix, in parentheses: "(0049898001234)". Only there: "0091-3286/2020"
#     (an SPIE code) and "ArXiv, 2201:00..." are not phone numbers.
INTL00_PHONE = re.compile(
    r"(?<=\()(?P<num>00\ ?[1-9]\d{0,2}(?:[\ .\-]?\(\ ?\d{1,4}\ ?\))?" + _GROUPS + r")(?!\d)", re.X
)
# 3) A North American number: (801) 422-1234, 801-422-1234 or 801.422.1234, optionally after "1-".
NANP_PHONE = re.compile(
    r"(?<![\w./=+-])(?P<num>(?:1[-.\ ])?(?:\(\d{3}\)\ ?\d{3}[-.]\d{4}|\d{3}-\d{3}-\d{4}|\d{3}\.\d{3}\.\d{4}))"
    r"(?!\w|[.-]\d)",
    re.X,
)

# 4) A tel: link, or what is left of one in extracted text: "tel://18015550123", "(//1-801-555-0123)".
TEL_LINK = re.compile(r"(?i)(?:\btel:(?://)?|(?<=\()//)(?P<num>\+?\d[\d\-.]{5,}\d)(?!\d)")

# Digit runs inside links and DOIs are part of the link, not phone numbers.
_LINK = re.compile(r"(?i)\b(?:https?://|www\.|doi:\s*|10\.\d{4,9}/)[^\s<>\"'\)\]]+")


def _phone_spans(text):
    links = [m.span() for m in _LINK.finditer(text)]
    spans = []
    for rx, lo in ((LABELED_PHONE, 7), (CALL_PHONE, 5), (INTL_PHONE, 8), (INTL00_PHONE, 10), (NANP_PHONE, 10), (TEL_LINK, 7)):
        for m in rx.finditer(text):
            a, b = m.span("num")
            num = m.group("num")
            if rx is LABELED_PHONE and num.startswith("+"):
                lo = 6  # a number cut short after its label, "Phone +49 89 80"
            if not lo <= sum(c.isdigit() for c in num) <= 15:
                continue
            if any(x <= a and b <= y for x, y in links):
                continue
            # A run of decimals ("0.05 0.12 0.33") is data, not a number to call.
            if "+" not in num and "(" not in num and re.search(r"(?<!\d)\d\.\d{1,2}(?!\d)", num):
                continue
            spans.append((a, b))
    merged = []
    for a, b in sorted(spans):
        if merged and a <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(b, merged[-1][1]))
        else:
            merged.append((a, b))
    return merged


def redact_text(text, counts=None, found=None):
    """Return ``text`` with e-mail addresses and phone numbers replaced.

    ``counts`` (a dict) is incremented under "email" and "phone"; ``found`` (a list) collects
    ``(kind, match, preceding text)`` for review.
    """
    if not isinstance(text, str) or not text:
        return text

    def email_sub(m):
        if counts is not None:
            counts["email"] = counts.get("email", 0) + 1
        if found is not None:
            found.append(("email", m.group(0), text[max(0, m.start() - 40):m.start()]))
        return EMAIL_MARK

    text = EMAIL.sub(email_sub, text)

    def stub_sub(m):
        if counts is not None:
            counts["email"] = counts.get("email", 0) + 1
        if found is not None:
            found.append(("email", m.group("addr"), text[max(0, m.start("addr") - 40):m.start("addr")]))
        return m.group("label") + EMAIL_MARK

    text = EMAIL_STUB.sub(stub_sub, text)
    out, last = [], 0
    for a, b in _phone_spans(text):
        if counts is not None:
            counts["phone"] = counts.get("phone", 0) + 1
        if found is not None:
            found.append(("phone", text[a:b], text[max(0, a - 40):a]))
        out += [text[last:a], PHONE_MARK]
        last = b
    out.append(text[last:])
    return "".join(out)


def scrub(obj, counts=None, found=None):
    """Redact every string in ``obj`` (a string, or dicts, lists and tuples of them) and return it."""
    if isinstance(obj, str):
        return redact_text(obj, counts, found)
    if isinstance(obj, (list, tuple)):
        return type(obj)(scrub(v, counts, found) for v in obj)
    if isinstance(obj, dict):
        return {k: scrub(v, counts, found) for k, v in obj.items()}
    return obj


_JSON_STRING = re.compile(r'"[^"\\]*(?:\\.[^"\\]*)*"', re.S)


def redact_json_text(raw, counts=None, found=None):
    """Redact the string values in JSON (or JSON Lines) text, leaving every other byte as it was."""

    def sub(m):
        literal = m.group(0)
        value = json.loads(literal)
        new = redact_text(value, counts, found)
        return literal if new == value else json.dumps(new, ensure_ascii=literal.isascii())

    return _JSON_STRING.sub(sub, raw)


JSON_SUFFIXES = {".json", ".jsonl", ".ipynb"}
TEXT_SUFFIXES = JSON_SUFFIXES | {".md", ".txt", ".bib", ".csv", ".tsv", ".html", ".htm", ".tex",
                                 ".yaml", ".yml", ".xml", ".rst", ""}


def redact_file(path, write=True, found=None):
    """Redact one file in place. Returns ``{"email": n, "phone": m}``, empty if nothing matched."""
    path = Path(path)
    raw = path.read_text(encoding="utf-8")
    counts = {}
    if path.suffix.lower() in JSON_SUFFIXES:
        new = redact_json_text(raw, counts, found)
        if new != raw and path.suffix.lower() != ".jsonl":
            try:
                json.loads(raw)
            except ValueError:
                pass  # was not valid JSON to begin with
            else:
                json.loads(new)  # raises if the redaction broke it
    else:
        new = redact_text(raw, counts, found)
    if write and new != raw:
        path.write_text(new, encoding="utf-8")
    return counts


def _mask(kind, s):
    """Hide the value of a match for review output: e-mail local parts and every digit."""
    if kind == "email":
        local, _, domain = re.split(r"( ?@ ?| ?[\[({]at[\])}] ?|\uff20)", s, maxsplit=1)
        s = f"{local[:1]}***@{domain}"
    return re.sub(r"\d", "#", s)


def iter_files(paths):
    for p in map(Path, paths):
        if p.is_dir():
            yield from sorted(f for f in p.rglob("*")
                              if f.is_file() and f.suffix.lower() in TEXT_SUFFIXES and ".git" not in f.parts)
        elif p.is_file():
            yield p


def main(argv=None):
    ap = argparse.ArgumentParser(description="Redact e-mail addresses and phone numbers in Edison artifacts.")
    ap.add_argument("paths", nargs="+", help="files or directories")
    ap.add_argument("--check", action="store_true", help="report only; exit 1 if anything would change")
    ap.add_argument("--show", action="store_true", help="list each match, masked, with the text before it")
    args = ap.parse_args(argv)
    files = emails = phones = 0
    for f in iter_files(args.paths):
        found = [] if args.show else None
        try:
            counts = redact_file(f, write=not args.check, found=found)
        except UnicodeDecodeError:
            continue
        if not counts:
            continue
        files += 1
        emails += counts.get("email", 0)
        phones += counts.get("phone", 0)
        print(f"{f}: {counts.get('email', 0)} e-mail, {counts.get('phone', 0)} phone")
        for kind, s, before in found or []:
            before = re.sub(r"\d", "#", EMAIL.sub("<email>", before)).replace("\n", " ")
            print(f"    {kind:5} {_mask(kind, s)!r:44} after ...{before[-32:]!r}")
    verb = "would redact" if args.check else "redacted"
    print(f"{verb} {emails} e-mail and {phones} phone matches in {files} files")
    return 1 if args.check and files else 0


if __name__ == "__main__":
    sys.exit(main())
