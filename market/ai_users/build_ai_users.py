#!/usr/bin/env python3
"""Build market/ai_users/ai_users.csv from ai_users.yaml (DAL issue 573, follow-up on AI organizations
as users of the lab's cloud facilities).

Ranks targets by likelihood x value, writes the CSV and the ranked table in README.md (between its
BEGIN/END markers), and checks everything this folder holds for what a public repo must not hold:
e-mail addresses, phone numbers and street addresses. It also checks that a named person always comes
with a link, that every row cites at least one source, and that each outreach draft (outreach.md) stays
under 170 words, with and without each target's opening sentence in place.

Usage:
    python market/ai_users/build_ai_users.py           # write ai_users.csv and the README table
    python market/ai_users/build_ai_users.py --check   # validate only; fail if the CSV or table is stale

Ranking: score = likelihood x value (1-25). Ties go to the higher value, then the higher likelihood,
then US organizations, then alphabetically.
"""

import argparse
import csv
import io
import re
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "ai_users.yaml"
OUT_CSV = HERE / "ai_users.csv"
README = HERE / "README.md"
OUTREACH = HERE / "outreach.md"

CATEGORIES = {
    "frontier-ai-lab",
    "science-platform",
    "ai-lab-startup",
    "computational-materials-ai",
    "ai-scientist",
}
REGIONS = {"us": 0, "international": 1}
FIELDS = [
    "rank",
    "score",
    "likelihood",
    "value",
    "org",
    "program",
    "category",
    "hq",
    "region",
    "advertised",
    "outside_lab_use",
    "could_run",
    "gain",
    "ask",
    "role",
    "named_speaker",
    "channel",
    "github_hint",
    "likelihood_reason",
    "value_reason",
    "email_draft",
    "email_hook",
    "sources",
    "notes",
    "id",
]
REQUIRED = [
    "id", "org", "program", "category", "hq", "region", "advertised", "outside_lab_use", "could_run",
    "gain", "ask", "role", "channel", "github_hint", "likelihood", "likelihood_reason", "value",
    "value_reason", "email_draft", "email_hook", "sources",
]

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(\+?1[\s.-]?)?\(?\b\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}\b")
URL_RE = re.compile(r"https?://\S+")
STREET_RE = re.compile(
    r"\b\d{1,6}\s+(?:[NSEW]\.?\s+)?(?:[A-Z][A-Za-z]+\s+){1,3}"
    r"(?:St|Street|Ave|Avenue|Rd|Road|Blvd|Boulevard|Dr|Drive|Ln|Lane|Way|Ct|Court|Pkwy|Parkway|Hwy|Highway"
    r"|Pl|Place|Cir|Circle|Ter|Terrace)\b"
)
BANNED_WORDS = re.compile(r"\b(halite|investor|investors|term sheet|valuation)\b", re.IGNORECASE)
BRITISH = re.compile(
    r"\b(colour|aluminium|neighbour|centre|grey|modelling|licence|optimis\w*|organis\w*|programme|"
    r"behaviour|favour\w*|analys(e|ed|ing)|catalys(e|ed|ing)|characteris\w*|utilis\w*|recognis\w*)\b",
    re.IGNORECASE,
)
DRAFT_RE = re.compile(r"^## Draft (\d+)\b.*$", re.MULTILINE)
MARK_BEGIN = "<!-- BEGIN ai_users table (build_ai_users.py writes this) -->"
MARK_END = "<!-- END ai_users table -->"
HOOK_TOKEN = "[Opening sentence]"
WORD_LIMIT = 170


def flat(text):
    return " ".join(str(text).split())


def load():
    data = yaml.safe_load(SOURCE.read_text())
    return data["targets"]


def speaker_text(row):
    sp = row.get("named_speaker")
    if not sp:
        return ""
    return f"{sp['name']} ({flat(sp['title'])}): {sp['link']}"


def rank(rows):
    def key(r):
        return (-r["likelihood"] * r["value"], -r["value"], -r["likelihood"], REGIONS[r["region"]], r["org"], r["id"])

    return sorted(rows, key=key)


def validate(rows):
    errors = []
    seen = set()
    for r in rows:
        tag = r.get("id", "?")
        for f in REQUIRED:
            if f not in r or r[f] in (None, "", []):
                errors.append(f"{tag}: missing {f}")
        if tag in seen:
            errors.append(f"{tag}: duplicate id")
        seen.add(tag)
        if r.get("category") not in CATEGORIES:
            errors.append(f"{tag}: unknown category {r.get('category')!r}")
        if r.get("region") not in REGIONS:
            errors.append(f"{tag}: unknown region {r.get('region')!r}")
        for f in ("likelihood", "value"):
            if not isinstance(r.get(f), int) or not 1 <= r[f] <= 5:
                errors.append(f"{tag}: {f} must be an integer 1-5")
        sp = r.get("named_speaker")
        if sp and not (sp.get("name") and sp.get("title") and str(sp.get("link", "")).startswith("http")):
            errors.append(f"{tag}: a named speaker needs a name, a title and a link")
        for f in ("likelihood_reason", "value_reason"):
            if len(flat(r.get(f, "")).split()) > 25:
                errors.append(f"{tag}: {f} is longer than one line (25 words)")
        for s in r.get("sources", []):
            if not str(s).startswith("http"):
                errors.append(f"{tag}: source is not a link: {s!r}")
        text = yaml.safe_dump(r, allow_unicode=True)
        prose = URL_RE.sub(" ", text)
        if EMAIL_RE.search(prose):
            errors.append(f"{tag}: contains an e-mail address")
        if PHONE_RE.search(prose):
            errors.append(f"{tag}: contains a phone number")
        if STREET_RE.search(prose):
            errors.append(f"{tag}: looks like a street address: {STREET_RE.search(prose).group(0)!r}")
        if BANNED_WORDS.search(prose):
            errors.append(f"{tag}: banned word {BANNED_WORDS.search(prose).group(0)!r}")
        if BRITISH.search(prose):
            errors.append(f"{tag}: British spelling {BRITISH.search(prose).group(0)!r}")
    return errors


def drafts():
    """Return {draft number: body text} from outreach.md (from the Subject line to the next heading)."""
    text = OUTREACH.read_text()
    out = {}
    matches = list(DRAFT_RE.finditer(text))
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[m.end():end]
        body = body.split("\n## ")[0]
        out[int(m.group(1))] = body
    return out


def words(text):
    text = re.sub(r"^>\s?", "", text, flags=re.MULTILINE)
    text = re.sub(r"\*\*|`", "", text)
    return len([w for w in text.split() if re.search(r"\w", w)])


def mail_body(body):
    """The e-mail itself: the quoted block (lines starting with '>')."""
    return "\n".join(line for line in body.splitlines() if line.startswith(">"))


def check_outreach(rows):
    errors = []
    ds = drafts()
    if not ds:
        return ["outreach.md: no drafts found"]
    for n, body in ds.items():
        mail = mail_body(body)
        if HOOK_TOKEN not in mail:
            errors.append(f"draft {n}: has no {HOOK_TOKEN} slot")
        base = words(mail.replace(HOOK_TOKEN, ""))
        if base >= WORD_LIMIT:
            errors.append(f"draft {n}: {base} words without a hook (limit {WORD_LIMIT})")
    for r in rows:
        n = r["email_draft"]
        if n not in ds:
            errors.append(f"{r['id']}: email_draft {n} is not in outreach.md")
            continue
        mail = mail_body(ds[n]).replace(HOOK_TOKEN, flat(r["email_hook"]))
        w = words(mail)
        if w >= WORD_LIMIT:
            errors.append(f"{r['id']}: draft {n} with its hook is {w} words (limit {WORD_LIMIT})")
    return errors


def check_docs():
    errors = []
    for path in (README, OUTREACH):
        if not path.exists():
            continue
        text = path.read_text()
        prose = URL_RE.sub(" ", text)
        for label, pattern in (("an e-mail address", EMAIL_RE), ("a phone number", PHONE_RE),
                               ("a street address", STREET_RE), ("a banned word", BANNED_WORDS),
                               ("a British spelling", BRITISH)):
            m = pattern.search(prose)
            if m:
                errors.append(f"{path.name}: contains {label}: {m.group(0)!r}")
    return errors


def to_csv(rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=FIELDS, lineterminator="\n")
    w.writeheader()
    for i, r in enumerate(rank(rows), 1):
        out = {f: flat(r.get(f, "")) for f in FIELDS}
        out.update(
            rank=i,
            score=r["likelihood"] * r["value"],
            named_speaker=speaker_text(r),
            sources=" ".join(r["sources"]),
        )
        w.writerow(out)
    return buf.getvalue()


def table(rows):
    lines = [
        "| # | Organization | Program | Score (L x V) | Ask | Role to approach |",
        "|---|---|---|---|---|---|",
    ]
    for i, r in enumerate(rank(rows), 1):
        lines.append(
            f"| {i} | {r['org']} | {flat(r['program'])} | {r['likelihood'] * r['value']} "
            f"({r['likelihood']} x {r['value']}) | {flat(r['ask'])} | {flat(r['role'])} |"
        )
    return "\n".join(lines)


def readme_with_table(rows):
    text = README.read_text()
    if MARK_BEGIN not in text or MARK_END not in text:
        raise SystemExit("README.md has no table markers")
    head, rest = text.split(MARK_BEGIN, 1)
    _, tail = rest.split(MARK_END, 1)
    return f"{head}{MARK_BEGIN}\n{table(rows)}\n{MARK_END}{tail}"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="validate only and fail if outputs are stale")
    args = ap.parse_args()

    rows = load()
    errors = validate(rows) + check_outreach(rows) + check_docs()
    if errors:
        print("\n".join(errors))
        sys.exit(1)

    new_csv = to_csv(rows)
    new_readme = readme_with_table(rows)
    if args.check:
        stale = []
        if not OUT_CSV.exists() or OUT_CSV.read_text() != new_csv:
            stale.append("ai_users.csv")
        if README.read_text() != new_readme:
            stale.append("README.md table")
        if stale:
            print("stale: " + ", ".join(stale) + " (run build_ai_users.py)")
            sys.exit(1)
        print(f"ok: {len(rows)} targets, outputs current")
        return

    OUT_CSV.write_text(new_csv)
    README.write_text(new_readme)
    print(f"wrote {OUT_CSV.name} ({len(rows)} targets) and the README table")


if __name__ == "__main__":
    main()
