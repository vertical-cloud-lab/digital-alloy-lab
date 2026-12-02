# Outputs for the project page (#313)

Files behind the project page in [`docs/`](../../docs/) (PR #316). The page itself loads nothing from this folder.

- **`edison-alloys-powder-lpbf/` and `edison-bofn-benchmarking-vertical-lab/`**: the two Edison Scientific literature searches (`LITERATURE` jobs, submitted on 2 Dec 2026) that the page's reference list grew from. Each folder holds the task ID and the query (`_task_id.json`), the answer (`answer.md`) and the full task record (`task_verbose.json`), with e-mail addresses removed. Each reference on the page was then checked against its DOI or link before it went in.
- **`screenshots/desktop/`** (1280 px wide, 13 sections) **and `screenshots/phone/`** (390 px, 7 sections): the screenshots in the PR body. Sections taller than 2,600 px are cut at 2,400 px. `docs/static/SOURCES.md` lists where every image and clip on the page comes from.
