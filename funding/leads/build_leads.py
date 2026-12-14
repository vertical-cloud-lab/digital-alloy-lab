"""Write funding/leads/leads.csv and the tables in funding/leads/README.md from leads.json.

    python funding/leads/build_leads.py

leads.json holds one record per lead, checked by hand against the sources it lists (issue 439).
This script only formats: it ranks each list by fit, then by how soon something can be submitted,
and rewrites the README text between the BEGIN/END markers.
"""

import csv
import json
import re
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
TODAY = date(2026, 12, 14)
HORIZON = date(2027, 6, 14)  # "the next 6 months"

LISTS = {
    "sb_only": "Small business on its own",
    "sb_univ": "Small business as prime, with a university partner",
    "outside": "Outside the two lists",
}

# Columns of leads.csv, in order.
COLUMNS = [
    "id", "list", "rank", "name", "sponsor", "type", "aggregator_url", "official_url",
    "solicitation_number", "prime", "university_rule", "university_partner", "amount", "period", "open_date",
    "close_date", "status", "next_deadline", "membership_or_registration", "lab_areas",
    "repo_match", "fit", "fit_reason", "in_437", "found_via", "sources", "confidence", "checked",
    "verified",
]

# Lower sorts first: things that can be submitted now come before forecasts and past cycles.
STATUS_ORDER = {"open": 0, "rolling": 0, "pre-release": 1, "forecast": 2, "recurring-closed": 3, "closed": 4}


def next_deadline(lead):
    """Earliest deadline on or after today, as a date: from the record's deadlines list, or else from a
    close_date that starts with an ISO date (for example a rolling BAA's end date)."""
    days = []
    for d in lead.get("deadlines", []):
        try:
            day = date.fromisoformat(d["date"][:10])
        except ValueError:
            continue
        if day >= TODAY:
            days.append(day)
    if not days and lead.get("status") in ("open", "rolling"):
        m = re.match(r"(\d{4}-\d{2}-\d{2})", str(lead.get("close_date", "")))
        if m and date.fromisoformat(m.group(1)) >= TODAY:
            days.append(date.fromisoformat(m.group(1)))
    return min(days) if days else None


def university_rule(lead):
    """One word for the brief's question: is a university partner allowed, required or excluded?"""
    text = str(lead.get("university_partner", "")).strip().lower()
    for key in ("required", "excluded", "allowed", "encouraged", "not applicable", "not stated"):
        if text.startswith(key):
            return "allowed" if key == "encouraged" else key
    if "cannot receive" in text:
        return "excluded"
    return "see university_partner"


def sort_key(lead):
    nd = next_deadline(lead)
    return (-int(lead["fit"]), STATUS_ORDER.get(lead["status"], 5), nd or date(9999, 1, 1), lead["name"])


def ranked(leads):
    out = {}
    for key in LISTS:
        members = sorted((l for l in leads if l["list"] == key), key=sort_key)
        for i, lead in enumerate(members, 1):
            lead["rank"] = i if key != "outside" else ""
        out[key] = members
    return out


def link(text, url):
    return f"[{text}]({url})" if url else text


def md_escape(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def lead_table(members):
    rows = ["| # | Lead | Type | Prime and university | Amount | Next date | Fit | In 437? |",
            "|---|---|---|---|---|---|---|---|"]
    for lead in members:
        sources = [link("official", lead["official_url"])]
        if lead.get("aggregator_url"):
            sources.append(link("write-up", lead["aggregator_url"]))
        nd = next_deadline(lead)
        when = lead.get("when_short") or (nd.isoformat() if nd else lead["status"])
        rows.append("| {rank} | **{name}** ({sources}) | {type} | {who} | {amount} | {when} | {fit} | {in437} |".format(
            rank=lead["rank"],
            name=md_escape(lead["short_name"]),
            sources=", ".join(sources),
            type=md_escape(lead["type"]),
            who=md_escape(lead["who_short"]),
            amount=md_escape(lead["amount_short"]),
            when=md_escape(when),
            fit=lead["fit"],
            in437=md_escape(lead["in_437_short"]),
        ))
    return "\n".join(rows)


def deadline_table(leads):
    items = []
    for lead in leads:
        for d in lead.get("deadlines", []):
            try:
                day = date.fromisoformat(d["date"][:10])
            except ValueError:
                continue
            if TODAY <= day <= HORIZON:
                items.append((day, d.get("time", ""), lead, d["what"], d.get("label", "")))
    items.sort(key=lambda t: (t[0], -t[2]["fit"], t[2]["short_name"]))
    rows = ["| Date | Time | Lead | What is due | Fit |", "|---|---|---|---|---|"]
    for day, time, lead, what, label in items:
        rows.append(f"| {label or day.isoformat()} | {md_escape(time)} | {link(md_escape(lead['short_name']), lead['official_url'])} "
                    f"| {md_escape(what)} | {lead['fit']} |")
    return "\n".join(rows)


def outside_list(members):
    lines = []
    for lead in members:
        lines.append(f"- **{link(md_escape(lead['short_name']), lead['official_url'])}** ({lead['type']}, fit "
                     f"{lead['fit']}): {lead['who_short']}. {lead['fit_reason'].rstrip().rstrip('.')}.")
    return "\n".join(lines)


def summary(leads, lists):
    counts = {k: len(v) for k, v in lists.items()}
    new = sum(1 for l in leads if l["in_437_short"].lower().startswith("no"))
    now = sum(1 for l in leads if l["status"] in ("open", "rolling"))
    soon = sum(1 for l in leads if (nd := next_deadline(l)) and nd <= HORIZON)
    verified = sum(1 for l in leads if l.get("verified"))
    top = sum(1 for l in leads if int(l["fit"]) >= 4)
    return (f"{len(leads)} leads: {counts['sb_only']} for a small business on its own, {counts['sb_univ']} for a small "
            f"business as prime with a university partner, and {counts['outside']} led by a university, a national lab or "
            f"an MEP center. {new} of them are not in issue 437's list; the other {len(leads) - new} overlap it in part. "
            f"{top} score 4 or 5 for fit, {now} take submissions now (open or rolling), {soon} have a date before "
            f"{HORIZON.isoformat()}, and {verified} were checked by hand on the official notice (the `verified` column).")


def replace_block(text, name, body):
    pattern = re.compile(rf"(<!-- BEGIN:{name} -->\n)(?:.*?\n)?(<!-- END:{name} -->)", re.S)
    if not pattern.search(text):
        raise SystemExit(f"README.md has no BEGIN/END markers for {name}")
    return pattern.sub(lambda m: m.group(1) + body + "\n" + m.group(2), text)


def main():
    leads = json.loads((HERE / "leads.json").read_text())
    for lead in leads:
        if lead["list"] not in LISTS:
            raise SystemExit(f"{lead['id']}: unknown list {lead['list']}")
        if lead["status"] not in STATUS_ORDER:
            raise SystemExit(f"{lead['id']}: unknown status {lead['status']}")
    lists = ranked(leads)

    with open(HERE / "leads.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
        w.writeheader()
        for key in LISTS:
            for lead in lists[key]:
                row = dict(lead)
                row["list"] = LISTS[key]
                row["university_rule"] = university_rule(lead)
                nd = next_deadline(lead)
                row["next_deadline"] = nd.isoformat() if nd else ""
                row["sources"] = " ; ".join(lead["sources"])
                row["lab_areas"] = ", ".join(str(a) for a in lead["lab_areas"])
                w.writerow(row)

    readme = HERE / "README.md"
    text = readme.read_text()
    text = replace_block(text, "sb_only", lead_table(lists["sb_only"]))
    text = replace_block(text, "sb_univ", lead_table(lists["sb_univ"]))
    text = replace_block(text, "deadlines", deadline_table(leads))
    text = replace_block(text, "outside", outside_list(lists["outside"]))
    if "<!-- BEGIN:summary -->" in text:
        text = replace_block(text, "summary", summary(leads, lists))
    readme.write_text(text)
    counts = {k: len(v) for k, v in lists.items()}
    new = sum(1 for l in leads if l["in_437_short"].lower().startswith("no"))
    print(f"{len(leads)} leads {counts}; {new} not in issue 437's list")


if __name__ == "__main__":
    main()
