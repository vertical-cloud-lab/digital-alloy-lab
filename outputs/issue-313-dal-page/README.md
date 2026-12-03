# Outputs for the project page (#313)

Files behind the project page in [`docs/`](../../docs/) (PR #316). The page itself loads nothing from this folder.

- **`edison-alloys-powder-lpbf/` and `edison-bofn-benchmarking-vertical-lab/`**: the two Edison Scientific literature searches (`LITERATURE` jobs, submitted on 2 Dec 2026) run for this page. Each folder holds the task ID and the query (`_task_id.json`), the answer (`answer.md`) and the full task record (`task_verbose.json`), with e-mail addresses removed.
- **`edison-sdl-citations/`**: the third search, on the self-driving-lab literature, run on 2 Dec 2026 for [#315](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/315), the other draft of this page, which was closed in favor of #316. The page's reference list includes #315's, so two of its papers (Boiko et al. 2023 and Darvish et al. 2025) were found by this search alone. The files are copied unchanged from #315's branch at `7395a6b` (`outputs/issue-313-project-page/edison-sdl-citations/`): the task ID and the query (`_task_id.json`), the answer (`answer.md`), its summary table (`artifact-00.md`) and the full task record (`task.json`). #315's run removed e-mail addresses and replaced the names of AMAZEMET staff among the papers' authors with `[AMAZEMET staff]`. The query still describes the robot-arm page #313 first asked for.

Each reference on the page was checked against its DOI or link before it went in.

- **`screenshots/desktop/`** (1280 px wide, 13 sections) **and `screenshots/phone/`** (390 px, 7 sections): the screenshots in the PR body. Sections taller than 2,600 px are cut at 2,400 px. `docs/static/SOURCES.md` lists where every image and clip on the page comes from.
