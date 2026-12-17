"""Re-run every check in custom-ded/ and lint the prose (issue 469).

    python custom-ded/check_all.py            # lints plus the quick model checks
    python custom-ded/check_all.py --heavy    # also the CAD clash/reach sweep and the melt-pool models

Writes custom-ded/check_all.md. Exit status 1 if any check fails.

Lints, from the repo's CLAUDE.md:
- US spelling: flags common British spellings (review each hit: quotations and proper names may keep theirs);
- public repo: e-mail addresses and phone numbers (scripts/edison_redact.py --check);
- prices over $1,000 in prose rounded to the nearest $500 (table rows and CSVs may keep exact prices).
"""

import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PY = sys.executable

BRITISH = [
    "colour", "aluminium", "modelling", "modelled", "fibre", "centre", "grey", "metre", "litre",
    "behaviour", "neighbour", "favour", "labour", "licence", "defence", "tonne",
    "optimis(?:e|ed|es|ing|ation)", "organis(?:e|ed|es|ing|ation)", "minimis(?:e|ed|es|ing|ation)", "maximis(?:e|ed|es|ing|ation)", "recognis(?:e|ed|es|ing|ation)", "characteris(?:e|ed|es|ing|ation)", "utilis(?:e|ed|es|ing|ation)", "vapouris(?:e|ed|es|ing|ation)", "vaporis(?:e|ed|es|ing|ation)", "realis(?:e|ed|es|ing|ation)", "standardis(?:e|ed|es|ing|ation)", "summaris(?:e|ed|es|ing|ation)", "prioritis(?:e|ed|es|ing|ation)", "categoris(?:e|ed|es|ing|ation)", "analys(?:e|ed|ing)\\b",
    "sulphur", "mould", "storey", "tyre", "kerb", "manoeuvr", "artefact", "travell", "cancell", "programme\\b", "programmes\\b",
    "fuelled", "levelled", "modelled", "signalled", "focuss",
]
BRITISH_RE = re.compile(r"\b(" + "|".join(BRITISH) + r")", re.IGNORECASE)
PRICE_RE = re.compile(r"\$\s?(\d{1,3}(?:,\d{3})+|\d{4,})(?:\.\d+)?(?!\s?[kKM])")

# Checks: (name, command relative to custom-ded/, heavy?)
CHECKS = [
    ("power budget", ["design/power_budget.py"], False),
    ("CB 154 day0: outputs current, numbers in prose match the models", ["day0/check_day0.py"], False),
    ("CB 154 day0: every combination of Facilities' answers A2, A7, A9", ["day0/check_answers.py"], False),
    ("fast-track Pareto", ["fast-track/pareto.py"], False),
    ("laser hazard (ANSI Z136.1)", ["safety/laser_hazard.py"], False),
    ("library throughput", ["lab-fit/library_throughput.py"], False),
    ("route wall power", ["routes/wall_power.py"], False),
    ("CAD clash, motion and reach sweep", ["cad/checks.py"], True),
    ("CAD rack variant: clash, motion and fiber-bend sweep", ["cad/checks.py", "--variant", "rack"], True),
]


def text_files():
    for p in sorted(HERE.rglob("*")):
        if p.is_file() and p.suffix in {".md", ".csv", ".py", ".txt", ".json"} and "out/frames" not in str(p):
            if p.name.endswith("task_verbose.json") or p.stat().st_size > 2_000_000:
                continue
            yield p


def lint_spelling():
    hits = []
    for p in text_files():
        if p.name in {"check_all.py", "check_all.md"}:
            continue
        for i, line in enumerate(p.read_text(errors="ignore").splitlines(), 1):
            if "http" in line and BRITISH_RE.search(re.sub(r"\S*https?://\S+", "", line)) is None:
                continue
            # quoted identifiers (an API's status strings, for example "cancelled") are left as they are
            text = re.sub(r"\S*https?://\S+", "", line)
            if p.suffix == ".py":
                text = re.sub(r'"[a-z_]+"', "", text)
            for m in BRITISH_RE.finditer(text):
                hits.append(f"{p.relative_to(ROOT)}:{i}: '{m.group(0)}'")
    return hits


def lint_prices():
    hits = []
    for p in HERE.rglob("*.md"):
        if p.name == "check_all.md":
            continue
        for i, line in enumerate(p.read_text(errors="ignore").splitlines(), 1):
            s = line.strip()
            if s.startswith("|") or s.startswith("<!--"):
                continue  # tables may keep exact list prices with their source
            for m in PRICE_RE.finditer(line):
                v = float(m.group(1).replace(",", ""))
                if v > 1000 and v % 500:
                    hits.append(f"{p.relative_to(ROOT)}:{i}: ${m.group(1)}")
    return hits


def lint_contacts():
    redact = ROOT / "scripts" / "edison_redact.py"
    if not redact.exists():
        return ["scripts/edison_redact.py not found"]
    r = subprocess.run([PY, str(redact), "--check", str(HERE)], capture_output=True, text=True)
    return [] if r.returncode == 0 else [ln for ln in (r.stdout + r.stderr).splitlines() if ln.strip()][:20]


def run_checks(heavy):
    rows = []
    for name, cmd, is_heavy in CHECKS:
        script = HERE / cmd[0]
        if is_heavy and not heavy:
            rows.append((name, "skipped (use --heavy)", 0.0))
            continue
        if not script.exists():
            rows.append((name, "missing", 0.0))
            continue
        t0 = time.time()
        r = subprocess.run([PY, str(script), *cmd[1:]], cwd=script.parent, capture_output=True, text=True)
        status = "pass" if r.returncode == 0 else f"FAIL (exit {r.returncode}): {(r.stderr or r.stdout).strip()[-300:]}"
        rows.append((name, status, time.time() - t0))
    return rows


def main():
    heavy = "--heavy" in sys.argv
    spelling, prices, contacts = lint_spelling(), lint_prices(), lint_contacts()
    rows = run_checks(heavy)
    failed = [r for r in rows if r[1].startswith("FAIL")] or None
    out = ["# check_all results", "", f"Run {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}"
           f"{' with --heavy' if heavy else ''}.", "", "| Check | Result | Seconds |", "|---|---|---|"]
    out += [f"| {n} | {s} | {t:.1f} |" for n, s, t in rows]
    out += ["", f"## US spelling: {len(spelling)} hits to review", ""] + [f"- {h}" for h in spelling[:200]]
    out += ["", f"## Prose prices not rounded to $500: {len(prices)}", ""] + [f"- {h}" for h in prices[:200]]
    out += ["", f"## E-mail addresses or phone numbers: {len(contacts)}", ""] + [f"- {h}" for h in contacts]
    (HERE / "check_all.md").write_text("\n".join(out) + "\n")
    print("\n".join(out[:12 + len(rows)]))
    print(f"spelling hits {len(spelling)}, unrounded prose prices {len(prices)}, contact hits {len(contacts)}")
    sys.exit(1 if (failed or contacts) else 0)


if __name__ == "__main__":
    main()
