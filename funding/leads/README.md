# Funding leads beyond the SBIR/STTR topic pages

*Work in progress for [issue 439](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/439), started
2026-12-14. Research only: nobody is contacted, and nothing is registered for or applied to.*

This folder collects funding leads that a search of the agencies' own SBIR/STTR topic pages misses: consultants'
opportunity digests, DoD ecosystem and open-call sites, NASA and DOE programs outside SBIR, manufacturing
institutes, and Utah's state programs. It is the companion to issue 437's SBIR/STTR scan
(branch `claude/sbir-sttr-20261214`, `funding/sbir-sttr/topics.csv`).

## Small business on its own

<!-- BEGIN:sb_only -->
<!-- END:sb_only -->

## Small business as prime, with a university partner

<!-- BEGIN:sb_univ -->
<!-- END:sb_univ -->

## Outside the two lists

<!-- BEGIN:outside -->
<!-- END:outside -->

## Deadlines from now to mid-June 2027

<!-- BEGIN:deadlines -->
<!-- END:deadlines -->

## Files

| File | What it is |
|---|---|
| [`leads.csv`](leads.csv) | one row per lead |
| [`leads.json`](leads.json) | the same records, checked against their sources; `build_leads.py` writes `leads.csv` and the tables above from it |
| [`build_leads.py`](build_leads.py) | ranks the leads and rewrites `leads.csv` and the tables |
| [`edison/`](edison/) | an Edison literature search on non-SBIR programs that funded work like the lab's |
