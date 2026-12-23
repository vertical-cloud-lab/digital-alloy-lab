#!/usr/bin/env python3
"""Build market/cross-field/loi_targets.csv from loi_targets.yaml (DAL issue 639, part of issue 569).

The letter-of-intent list for the six anchor parts outside aerospace. It follows the aerospace wave's
builder (DAL issue 573, PR 626: market/build_loi_targets.py) and writes the same 28 columns, so the two
lists can be concatenated.

It ranks targets by likelihood x value, fills each row's volume from thread 1's part_volumes.csv
(DAL issue 636) when that file is given, writes the top targets per part into README.md between its
BEGIN/END markers, fills the drafter's volume notes in the three sector templates, and checks
everything this thread writes for things a public repo must not hold: e-mail addresses, phone numbers,
street addresses, a person named at a national lab, and investor talk. It also keeps each outreach
e-mail under 170 words (with every target's own opening sentence in place) and each part's letter to
one page, and checks that no letter offers a part printed on FT-1 in an alloy FT-1 doesn't print.

Usage:
    python market/cross-field/loi/build_loi_targets.py            # write the CSV, README table and templates
    python market/cross-field/loi/build_loi_targets.py --check    # validate only, write nothing
    python market/cross-field/loi/build_loi_targets.py --volumes /tmp/part_volumes.csv --volumes-ref <sha>
        # read thread 1's file from its own branch and record which commit it was

Ranking: score = likelihood x value (1-25). Ties go to the regional target (Utah, then the rest of
the Intermountain West, then national), then to the higher value, then to the higher likelihood, then
by part and name.
"""

import argparse
import csv
import io
import re
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent  # market/cross-field/loi
ROOT = HERE.parent  # market/cross-field
SOURCE = HERE / "loi_targets.yaml"
OUT_CSV = ROOT / "loi_targets.csv"
VOLUMES = ROOT / "part_volumes.csv"  # written by thread 1 (DAL issue 636) on its own branch
README = HERE / "README.md"
OUTREACH_MD = HERE / "outreach.md"
TEMPLATES = {
    "energy": HERE / "template_energy.md",
    "medical": HERE / "template_medical.md",
    "nuclear": HERE / "template_nuclear.md",
}
DOCS = ["README.md", "outreach.md", "coverage.md"] + [p.name for p in TEMPLATES.values()]

PART_IDS = [
    "E1-h2-burner",
    "I1-interbody-cage",
    "E2-cooled-vane",
    "N2-irradiation-capsule",
    "I3-patient-specific",
    "N1-debris-filter",
]
SECTOR_OF_PART = {
    "E1-h2-burner": "energy",
    "E2-cooled-vane": "energy",
    "I1-interbody-cage": "medical",
    "I3-patient-specific": "medical",
    "N1-debris-filter": "nuclear",
    "N2-irradiation-capsule": "nuclear",
}
REGIONS = {"utah": 0, "intermountain-west": 1, "national": 2}
TARGET_TYPES = {
    "plant-owner",  # utilities and power producers that run gas turbines
    "gas-turbine-oem",
    "turbine-aftermarket",  # repair, upgrade and replacement-part shops
    "hydrogen-supplier",
    "combustion-research",  # burner rigs at universities and institutes
    "alloy-powder-maker",
    "materials-test-lab",  # creep, fatigue and implant test labs
    "spine-device-maker",
    "patient-specific-device-maker",
    "medical-contract-manufacturer",
    "military-medical",  # point-of-care makers in military health
    "clinical-user",
    "fuel-vendor",
    "nuclear-utility",
    "test-reactor",  # operators of test reactors and their experiment teams
    "advanced-reactor-developer",
    "research-program",  # DOE user facilities and agency programs
    "flow-test-lab",
    "gov-lab",
    "university",
    "industry-consortium",
}
# National labs and the programs they run: role only, never a person's name (CLAUDE.md).
ROLE_ONLY_TYPES = {"gov-lab"}
CONFIDENCE = {"verified", "partly verified", "unverified", "draft"}
SECTOR_BY_TYPE = {
    "gov-lab": "government",
    "military-medical": "government",
    "research-program": "government",
    "university": "university",
    "combustion-research": "university",
    "industry-consortium": "consortium",
}
SECTORS = {"commercial", "government", "university", "consortium"}

COLUMNS = [
    "rank",
    "score",
    "part_id",
    "part_rank",
    "target",
    "unit_or_program",
    "location",
    "region",
    "target_type",
    "sector",
    "relation_to_part",
    "role_to_approach",
    "outreach_email",
    "email_hook",
    "public_speaker",
    "public_speaker_source",
    "gain",
    "letter_part",
    "letter_volume",
    "letter_qualification_route",
    "letter_they_provide",
    "likelihood",
    "likelihood_reason",
    "value",
    "value_reason",
    "confidence",
    "sources",
    "notes",
]

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(\+?1[\s.-]?)?\(?\b\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}\b")
URL_RE = re.compile(r"https?://\S+")
LINK_RE = re.compile(r"https?://[^\s'\"<>)\]]+")
LINK_COUNT_RE = re.compile(r"All\s+(\d+)\s+source\s+links")
STREET_RE = re.compile(
    r"\b\d{1,6}\s+(?:[NSEW]\.?\s+)?(?:[A-Z][A-Za-z]+\s+){1,3}"
    r"(?:St|Street|Ave|Avenue|Rd|Road|Blvd|Boulevard|Dr|Drive|Ln|Lane|Way|Ct|Court|Pkwy|Parkway|Hwy|Highway"
    r"|Pl|Place|Cir|Circle|Ter|Terrace)\b"
)
BANNED_WORDS = re.compile(r"\b(halite|investor|investors|term sheet|valuation)\b", re.IGNORECASE)

VOLUME_PLACEHOLDER = (
    "[VOLUME PENDING: {part} units per year from market/cross-field/part_volumes.csv "
    "(thread 1, DAL issue 636), not yet available]"
)


def load_source():
    with open(SOURCE, encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    return data["parts"], data["targets"]


def _n(v):
    try:
        return f"{int(round(float(v))):,}"
    except (TypeError, ValueError):
        return (v or "").strip()


def _span(row):
    lo, mid, hi = (_n(row.get(k)) for k in ("units_low", "units_mid", "units_high"))
    return f"{lo}-{hi} (mid {mid})" if lo and hi else mid


def load_volumes(path=VOLUMES, ref=""):
    """Return {part_id: one-line volume statement} from thread 1's part_volumes.csv, if present.

    Thread 1's file (DAL issue 636) has the aerospace wave's layout (issue 570): several rows per part,
    one per customer type, plus one "total" row. This uses each part's total row, its exact-part rows
    that are not a subset of another row, and its rows that count printed parts (the printed share), in
    file order. Any other layout falls back to joining every column that looks like a volume.
    """
    path = Path(path)
    if not path.exists():
        return {}
    with open(path, encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        return {}
    tag = f"thread 1's part_volumes.csv{' @' + ref if ref else ''}, DAL issue 636; estimates"
    out = {}
    if {"part_id", "role", "scope", "units_mid", "unit_counted"} <= set(rows[0]):
        for pid in PART_IDS:
            mine = [r for r in rows if r["part_id"].strip() == pid]
            bits = []
            for r in mine:
                role, scope, counted = r["role"].strip(), r["scope"].strip(), r["unit_counted"].strip()
                if role == "total":
                    label = (r.get("counted_short") or "").strip() or counted
                    bits.insert(0, f"Per year, {label}: {_span(r)}")
                elif (scope.startswith("exact part") and "subset" not in role) or counted.lower().startswith("printed"):
                    bits.append(f"{r.get('customer_type', '').strip()}, {counted}: {_span(r)}")
            if bits:
                out[pid] = "; ".join(bits) + f" [{tag}]"
        return out
    id_col = next((c for c in ("part_id", "id", "part") if c in rows[0]), None)
    if id_col is None:
        return {}
    wanted = [
        c
        for c in rows[0]
        if any(k in c.lower() for k in ("unit", "volume", "per_year", "annual", "quantity", "demand"))
        and "source" not in c.lower()
    ]
    for row in rows:
        pid = (row.get(id_col) or "").strip()
        if pid not in PART_IDS:
            continue
        bits = [f"{c}: {row[c].strip()}" for c in wanted if (row.get(c) or "").strip()]
        if bits:
            out.setdefault(pid, []).append("; ".join(bits))
    return {k: " | ".join(v) + f" [{tag}]" for k, v in out.items()}


OUTREACH = {
    "1": "1. Gas-turbine and burner makers",
    "2": "2. Plant owners and hydrogen projects",
    "3": "3. Hot-section makers, upgraders and alloy makers",
    "4": "4. Spine device makers",
    "5": "5. Patient-specific implant makers",
    "6": "6. Fuel vendors and nuclear utilities",
    "7": "7. Test reactors, user facilities and reactor developers",
    "8": "8. Test and research partners",
    "9": "9. The part's own makers",
    "10": "10. Consortia and research programs",
}
PART_EMAIL = {
    "E1-h2-burner": "1",
    "E2-cooled-vane": "3",
    "I1-interbody-cage": "4",
    "I3-patient-specific": "5",
    "N1-debris-filter": "6",
    "N2-irradiation-capsule": "7",
}


def outreach_for(target):
    """Which draft in outreach.md fits this row: by part and type, and whether it made the anchor part."""
    kind = target["target_type"]
    if target.get("outreach"):  # an explicit choice in the YAML wins
        return OUTREACH[str(target["outreach"])]
    if target.get("originator"):
        return OUTREACH["9"]
    if kind in ("materials-test-lab", "flow-test-lab"):
        return OUTREACH["8"]
    if kind in ("industry-consortium",):
        return OUTREACH["10"]
    if kind in ("plant-owner", "hydrogen-supplier"):
        return OUTREACH["2"]
    return OUTREACH[PART_EMAIL[target["part_id"]]]


def row_for(target, parts, volumes):
    pid = target["part_id"]
    part = parts[pid]
    volume = volumes.get(pid) or VOLUME_PLACEHOLDER.format(part=pid)
    hint = (target.get("letter_volume_hint") or "").strip()
    if hint:
        volume = f"{volume}. Target-specific: {hint}"
    row = {
        "part_id": pid,
        "target": target["target"],
        "unit_or_program": target.get("unit_or_program", ""),
        "location": target.get("location", ""),
        "region": target["region"],
        "target_type": target["target_type"],
        "sector": target.get("sector") or SECTOR_BY_TYPE.get(target["target_type"], "commercial"),
        "relation_to_part": target["relation_to_part"],
        "role_to_approach": target["role_to_approach"],
        "outreach_email": outreach_for(target),
        "email_hook": target.get("email_hook", "") or "",
        "_short": (target.get("short_name") or target["target"]).strip(),
        "_national_lab": bool(target.get("national_lab")),
        "public_speaker": target.get("public_speaker", "") or "",
        "public_speaker_source": target.get("public_speaker_source", "") or "",
        "gain": target["gain"],
        "letter_part": target.get("letter_part") or part["letter_part"],
        "letter_volume": volume,
        "letter_qualification_route": target.get("letter_qualification_route") or part["qualification_route"],
        "letter_they_provide": target.get("letter_they_provide") or part["they_provide"],
        "likelihood": int(target["likelihood"]),
        "likelihood_reason": target["likelihood_reason"],
        "value": int(target["value"]),
        "value_reason": target["value_reason"],
        "confidence": target.get("confidence", "draft"),
        "sources": " | ".join(target.get("sources") or []),
        "notes": target.get("notes", "") or "",
    }
    row["score"] = row["likelihood"] * row["value"]
    return {k: (" ".join(v.split()) if isinstance(v, str) else v) for k, v in row.items()}


def rank(rows):
    rows.sort(
        key=lambda r: (
            -r["score"],
            REGIONS[r["region"]],
            -r["value"],
            -r["likelihood"],
            PART_IDS.index(r["part_id"]),
            r["target"].lower(),
        )
    )
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    per_part = {}
    for r in rows:
        per_part[r["part_id"]] = per_part.get(r["part_id"], 0) + 1
        r["part_rank"] = per_part[r["part_id"]]
    return rows


HOOK_MAX_WORDS = 32

# FT-1 prints AlSi10Mg and 316L only (the issue 569 synthesis, check C6, PR 645). For every part but N2 (316L, and
# 316H from the lab's atomizer), the alloy part comes from a partner's machine, so letter text that names FT-1 must
# say 316L: FT-1 prints those parts only as 316L geometry checks.
FT1_ALLOY_PARTS = {"N2-irradiation-capsule"}


def ft1_error(pid, text):
    """An error if `text`, for part `pid`, names FT-1 without saying 316L, else None."""
    if pid not in FT1_ALLOY_PARTS and "FT-1" in text and "316L" not in text:
        return "names FT-1 without saying 316L (FT-1 prints AlSi10Mg and 316L only)"
    return None


MIN_TARGETS = 5


def validate(rows, parts, draft=False):
    errors = []
    for pid in PART_IDS:
        if pid not in parts:
            errors.append(f"part {pid} missing from 'parts'")
        n = sum(r["part_id"] == pid for r in rows)
        if n < MIN_TARGETS:
            msg = f"{pid}: {n} targets (need at least {MIN_TARGETS})"
            if draft:
                print("warning (draft): " + msg, file=sys.stderr)
            else:
                errors.append(msg)
        if not any(r["part_id"] == pid and r["region"] != "national" for r in rows):
            errors.append(f"{pid}: no target in Utah or the Intermountain West")
    seen = set()
    for r in rows:
        tag = f"{r['part_id']} / {r['target']} / {r['unit_or_program']}"
        key = (r["part_id"], r["target"], r["unit_or_program"])
        if key in seen:
            errors.append(f"{tag}: duplicate row")
        seen.add(key)
        if r["part_id"] not in PART_IDS:
            errors.append(f"{tag}: unknown part_id")
        if r["region"] not in REGIONS:
            errors.append(f"{tag}: bad region {r['region']!r}")
        if r["target_type"] not in TARGET_TYPES:
            errors.append(f"{tag}: bad target_type {r['target_type']!r}")
        if r["sector"] not in SECTORS:
            errors.append(f"{tag}: bad sector {r['sector']!r}")
        if r["confidence"] not in CONFIDENCE:
            errors.append(f"{tag}: bad confidence {r['confidence']!r}")
        for k in ("likelihood", "value"):
            if not 1 <= r[k] <= 5:
                errors.append(f"{tag}: {k} {r[k]} outside 1-5")
            if not r[f"{k}_reason"].strip():
                errors.append(f"{tag}: {k}_reason empty")
        for k in ("relation_to_part", "role_to_approach", "gain", "letter_part", "letter_they_provide"):
            if not str(r[k]).strip():
                errors.append(f"{tag}: {k} empty")
        for k in ("letter_part", "letter_they_provide"):
            if ft1_error(r["part_id"], r[k]):
                errors.append(f"{tag}: {k} {ft1_error(r['part_id'], r[k])}")
        if not r["sources"].strip():
            errors.append(f"{tag}: no sources")
        hook = r["email_hook"].strip()
        if not hook:
            errors.append(f"{tag}: email_hook empty")
        elif "[" in hook or "]" in hook:
            errors.append(f"{tag}: email_hook still has a bracket to fill")
        elif _words(hook) > HOOK_MAX_WORDS:
            errors.append(f"{tag}: email_hook has {_words(hook)} words (limit {HOOK_MAX_WORDS})")
        if r["public_speaker"] and not r["public_speaker_source"].startswith("http"):
            errors.append(f"{tag}: public_speaker without a source link")
        if r["public_speaker"] and (r["target_type"] in ROLE_ONLY_TYPES or r["_national_lab"]):
            errors.append(f"{tag}: a person is named at a national lab (role only, per CLAUDE.md)")
        text = " ".join(str(v) for k, v in r.items() if not k.startswith("_"))
        if EMAIL_RE.search(text):
            errors.append(f"{tag}: looks like an e-mail address")
        if PHONE_RE.search(text):
            errors.append(f"{tag}: looks like a phone number")
        prose = URL_RE.sub(" ", text)  # URLs can hold words like 'investors' in a path
        if STREET_RE.search(prose):
            errors.append(f"{tag}: looks like a street address: {STREET_RE.search(prose).group(0)!r}")
        if BANNED_WORDS.search(prose):
            errors.append(f"{tag}: mentions {BANNED_WORDS.search(prose).group(0)!r}")
    return errors


HOOK_RE = re.compile(r"<!-- hook -->(.*?)<!-- /hook -->", re.DOTALL)


def _words(text):
    """Words as the limits count them: HTML comments and the bold Subject label left out."""
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL).replace("**Subject:**", "")
    return len(re.findall(r"[A-Za-z0-9][\w'.,/-]*", text))


def check_outreach(limit=170):
    """Each outreach e-mail (subject line through sign-off) must stay under `limit` words."""
    if not OUTREACH_MD.exists():
        return [], {}, {}
    text = OUTREACH_MD.read_text(encoding="utf-8")
    begin, end = "<!-- BEGIN:emails -->", "<!-- END:emails -->"
    if begin not in text or end not in text:
        return [f"{OUTREACH_MD.name}: missing the BEGIN/END:emails markers"], {}, {}
    body = text.split(begin, 1)[1].split(end, 1)[0]
    errors, counts, mails = [], {}, {}
    for block in ("\n" + body).split("\n## ")[1:]:
        title, _, mail = block.partition("\n")
        words = _words(mail)
        counts[title.strip()] = words
        mails[title.strip()] = mail
        if len(HOOK_RE.findall(mail)) != 1:
            errors.append(f"{OUTREACH_MD.name}: '{title.strip()}' needs exactly one <!-- hook --> sentence")
        if words >= limit:
            errors.append(f"{OUTREACH_MD.name}: '{title.strip()}' has {words} words (limit {limit})")
        if EMAIL_RE.search(mail) or PHONE_RE.search(mail):
            errors.append(f"{OUTREACH_MD.name}: '{title.strip()}' holds an e-mail address or phone number")
    missing = sorted(set(OUTREACH.values()) - set(counts))
    if counts and missing:
        errors.append(f"{OUTREACH_MD.name}: no draft for {', '.join(missing)}")
    return errors, counts, mails


def check_hooks(rows, mails, limit=170):
    """Each target's e-mail, with its own hook in place of the draft's, must also stay under `limit` words."""
    errors, longest = [], {}
    for r in rows:
        mail = mails.get(r["outreach_email"])
        if mail is None or not r["email_hook"].strip():
            continue
        words = _words(HOOK_RE.sub(lambda m: r["email_hook"], mail))
        key = r["outreach_email"].split(".")[0]
        longest[key] = max(longest.get(key, 0), words)
        if words >= limit:
            errors.append(f"{r['part_id']} / {r['target']}: e-mail with its hook has {words} words (limit {limit})")
    return errors, longest


LETTER_MAX_WORDS = 400
PART_BLOCK_RE = re.compile(r"<!-- PART:([\w-]+) -->(.*?)<!-- /PART -->", re.DOTALL)
VOL_RE = re.compile(r"<!-- VOL:([\w-]+) -->.*?<!-- /VOL -->", re.DOTALL)
LABEL_RE = re.compile(r"^\*For `[\w-]+`.*?\*$", re.MULTILINE)


def letter_for(template_text, pid):
    """One part's letter from a sector template: the block between the first two '---' lines, with the other
    part's paragraphs, the drafter's volume note and the part labels taken out."""
    blocks = template_text.split("\n---\n")
    if len(blocks) < 3:
        return None
    letter = blocks[1]
    letter = PART_BLOCK_RE.sub(lambda m: m.group(2) if m.group(1) == pid else "", letter)
    letter = VOL_RE.sub("", letter)
    letter = LABEL_RE.sub("", letter)
    return letter


def check_templates(limit=LETTER_MAX_WORDS):
    """Each part's letter in its sector template must fit on one page: at most `limit` words."""
    errors, counts = [], {}
    for sector, path in TEMPLATES.items():
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        pids = [p for p in PART_IDS if SECTOR_OF_PART[p] == sector]
        blocks = dict(PART_BLOCK_RE.findall(text))
        found = set(blocks)
        for pid, block in blocks.items():
            if ft1_error(pid, block):
                errors.append(f"{path.name}: the {pid} paragraphs {ft1_error(pid, block)}")
        for pid in pids:
            if pid not in found:
                errors.append(f"{path.name}: no <!-- PART:{pid} --> block")
                continue
            letter = letter_for(text, pid)
            if letter is None:
                errors.append(f"{path.name}: the letter must sit between two '---' lines")
                continue
            counts[pid] = _words(letter)
            if counts[pid] > limit:
                errors.append(f"{path.name}: the {pid} letter has {counts[pid]} words (limit {limit}, about a page)")
    return errors, counts


def check_docs():
    """The README, templates, e-mails and coverage list must hold no e-mail address, phone number, street address
    or investor talk."""
    errors = []
    for name in DOCS:
        path = HERE / name
        if not path.exists():
            continue
        text = URL_RE.sub(" ", path.read_text(encoding="utf-8"))
        for label, pattern in (("an e-mail address", EMAIL_RE), ("a phone number", PHONE_RE),
                               ("a street address", STREET_RE), ("investor talk", BANNED_WORDS)):
            m = pattern.search(text)
            if m:
                errors.append(f"{name}: looks like {label}: {m.group(0)!r}")
    return errors


def link_count_error():
    """The README's "All N source links were checked" must match the distinct links in the YAML."""
    n = len(set(LINK_RE.findall(SOURCE.read_text(encoding="utf-8"))))
    m = LINK_COUNT_RE.search(README.read_text(encoding="utf-8")) if README.exists() else None
    if m and int(m.group(1)) != n:
        return (f"{README.name} says {m.group(1)} source links but {SOURCE.name} has {n} distinct links: "
                "check the new ones, then update the count")
    return None


STATES = {"utah": "UT", "colorado": "CO", "arizona": "AZ", "new mexico": "NM", "idaho": "ID", "nevada": "NV",
          "montana": "MT", "wyoming": "WY", "california": "CA", "washington": "WA", "texas": "TX",
          "florida": "FL", "ohio": "OH", "new york": "NY", "pennsylvania": "PA", "virginia": "VA",
          "tennessee": "TN", "alabama": "AL", "georgia": "GA", "north carolina": "NC", "south carolina": "SC",
          "massachusetts": "MA", "maryland": "MD", "michigan": "MI", "new jersey": "NJ", "indiana": "IN",
          "minnesota": "MN", "illinois": "IL", "missouri": "MO", "district of columbia": "DC"}


def _place(row):
    """Short place for the README: the first location's state."""
    loc = row["location"].split(";")[0].split("(")[0].strip()
    for name, code in STATES.items():
        if loc.lower().endswith(name) or loc.lower().endswith(", " + code.lower()):
            return code
    m = re.search(r",\s*([A-Z]{2})\b", loc)
    return m.group(1) if m else loc


def readme_table(rows, vol_note):
    """One row per part: its five best targets with their scores, then the best three in the region."""
    lines = ["| Part | 1 | 2 | 3 | 4 | 5 |", "|---|---|---|---|---|---|"]
    for pid in PART_IDS:
        sub = [r for r in rows if r["part_id"] == pid]
        cells = [f"{r['_short']}, {_place(r)} ({r['score']})" for r in sub[:5]]
        cells += [""] * (5 - len(cells))
        lines.append(f"| `{pid}` ({len(sub)}) | " + " | ".join(cells) + " |")
    n_named = sum(bool(r["public_speaker"]) for r in rows)
    n_regional = sum(r["region"] != "national" for r in rows)
    n_utah = sum(r["region"] == "utah" for r in rows)
    n_commercial = sum(r["sector"] == "commercial" for r in rows)
    n_orgs = len({r["target"] for r in rows})
    n_own_volume = sum("Target-specific:" in r["letter_volume"] for r in rows)
    lines.insert(
        0,
        f"{len(rows)} targets at {n_orgs} organizations, {n_commercial} of the rows at companies; {n_regional} in "
        f"Utah or the Intermountain West ({n_utah} in Utah); {n_named} with a named public speaker; {n_own_volume} "
        f"with a volume figure of their own; volumes {vol_note}. Score in brackets is likelihood x value; the CSV "
        "has every row, with roles and reasons.\n",
    )
    lines += [
        "",
        "Regional only (Utah and the Intermountain West), best three per part:",
        "",
        "| Part | 1 | 2 | 3 |",
        "|---|---|---|---|",
    ]
    for pid in PART_IDS:
        sub = [r for r in rows if r["part_id"] == pid and r["region"] != "national"]
        cells = [f"{r['_short']}, {_place(r)} ({r['score']})" for r in sub[:3]]
        cells += [""] * (3 - len(cells))
        lines.append(f"| `{pid}` | " + " | ".join(cells) + " |")
    return "\n".join(lines).rstrip() + "\n"


def readme_text(table):
    """The README with its BEGIN/END block replaced by `table`, or None if it has no such block."""
    if not README.exists():
        return None
    text = README.read_text(encoding="utf-8")
    begin, end = "<!-- BEGIN:top -->", "<!-- END:top -->"
    if begin not in text or end not in text:
        return None
    pre, rest = text.split(begin, 1)
    _, post = rest.split(end, 1)
    return f"{pre}{begin}\n{table}{end}{post}"


def template_text(path, volumes):
    """A sector template with each <!-- VOL:part --> ... <!-- /VOL --> span filled with a drafter's note."""
    if not path.exists():
        return None
    text = path.read_text(encoding="utf-8")
    for pid in PART_IDS:
        if pid in volumes:
            note = (
                f"[Drafter's note, delete before sending: {volumes[pid]}. Size the signer's own need against "
                "this and the target's own figure, if any, in the CSV's `letter_volume` column.]"
            )
        else:
            note = "[Drafter's note: " + VOLUME_PLACEHOLDER.format(part=pid).strip("[]") + "]"
        text = re.sub(
            rf"(<!-- VOL:{re.escape(pid)} -->).*?(<!-- /VOL -->)",
            lambda m: m.group(1) + note + m.group(2),
            text,
            flags=re.DOTALL,
        )
    return text


def csv_text(rows):
    """The CSV exactly as written to disk (csv's default CRLF line ends, as in the aerospace file)."""
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf, fieldnames=COLUMNS, extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def stale_outputs(rows, volumes, table):
    """Names of the written files that differ from what this build would write."""
    stale = []
    on_disk = None
    if OUT_CSV.exists():
        with open(OUT_CSV, encoding="utf-8", newline="") as fh:
            on_disk = fh.read()
    if on_disk != csv_text(rows):
        stale.append(OUT_CSV.name)
    pairs = [(README, readme_text(table))] + [(p, template_text(p, volumes)) for p in TEMPLATES.values()]
    for path, text in pairs:
        if text is not None and path.read_text(encoding="utf-8") != text:
            stale.append(path.name)
    return stale


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="validate only, write nothing")
    ap.add_argument("--volumes", default=str(VOLUMES), help="thread 1's part_volumes.csv (default: market/cross-field/)")
    ap.add_argument("--volumes-ref", default="", help="commit the volumes file came from, for the record")
    ap.add_argument("--draft", action="store_true", help="warn instead of failing when a part has too few targets")
    args = ap.parse_args()

    parts, targets = load_source()
    volumes = load_volumes(args.volumes, args.volumes_ref)
    if volumes:
        ref = f" at commit {args.volumes_ref}" if args.volumes_ref else ""
        vol_note = f"from thread 1's `part_volumes.csv`{ref} (estimates)"
    else:
        vol_note = "placeholders until thread 1's `part_volumes.csv` lands"
    rows = rank([row_for(t, parts, volumes) for t in targets])
    errors = validate(rows, parts, draft=args.draft)
    mail_errors, mail_counts, mails = check_outreach()
    hook_errors, hook_longest = check_hooks(rows, mails)
    letter_errors, letter_counts = check_templates()
    errors += mail_errors + hook_errors + letter_errors + check_docs()
    if mail_counts:
        print("outreach words: " + ", ".join(f"{k.split('.')[0]}: {v}" for k, v in mail_counts.items()))
    if hook_longest:
        print("longest with a target's hook: " + ", ".join(f"{k}: {v}" for k, v in sorted(hook_longest.items(), key=lambda kv: int(kv[0]))))
    if letter_counts:
        print(f"letter words (one page, limit {LETTER_MAX_WORDS}): "
              + ", ".join(f"{k.split('-')[0]}: {v}" for k, v in letter_counts.items()))
    if errors:
        print("\n".join(errors), file=sys.stderr)
        sys.exit(1)
    counts = {pid: sum(r["part_id"] == pid for r in rows) for pid in PART_IDS}
    print(f"{len(rows)} targets: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    print(f"volumes: {'from part_volumes.csv' if volumes else 'placeholders'}")
    table = readme_table(rows, vol_note)
    link_error = link_count_error()
    if link_error:
        print(link_error, file=sys.stderr)
    if args.check:
        if link_error:
            sys.exit(1)
        stale = stale_outputs(rows, volumes, table)
        if stale:
            print("out of date, rerun without --check (with the same --volumes): " + ", ".join(stale), file=sys.stderr)
            sys.exit(1)
        print("CSV, README table and templates are up to date")
        return
    with open(OUT_CSV, "w", encoding="utf-8", newline="") as fh:
        fh.write(csv_text(rows))
    print(f"wrote {OUT_CSV.relative_to(ROOT.parent.parent)}")
    for path in TEMPLATES.values():
        text = template_text(path, volumes)
        if text is not None:
            path.write_text(text, encoding="utf-8")
            print(f"updated {path.relative_to(ROOT.parent.parent)}")
    text = readme_text(table)
    if text is not None:
        README.write_text(text, encoding="utf-8")
        print(f"updated {README.relative_to(ROOT.parent.parent)}")


if __name__ == "__main__":
    main()
