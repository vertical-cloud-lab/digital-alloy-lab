---
name: agent-work-case-study
description: Turns one person's work with an AI agent on GitHub (Claude Code answering @claude in issues and PRs) into a short case study, a Mermaid flowchart that GitHub renders plus a node-by-node record of what the person asked, what the agent did and committed, what they checked or tried at the bench, who they looped in, where the agent or a prompt went wrong and how it was fixed, and the result, all with verbatim quotes and links. Use for a talk figure, a lab write-up or a methods section that has to come from the record rather than from memory. Needs the gh CLI with read access to the repos and Python 3.9+.
---

# Agent-work case study, flow-chart style

The output is one Markdown page per person: a flowchart, then one entry per node with the date, who, a
verbatim quote, its link, and what the agent produced (commits, files, run log). Two finished examples:

- [`examples/gage-atomizer-postmortem.md`](examples/gage-atomizer-postmortem.md): two atomizer runs, a
  post-mortem, and the runs after it (Oct 27 – Nov 19, 2026).
- [`examples/ronnie-caliber.md`](examples/ronnie-caliber.md): from asking how EDS parameters are chosen to
  Mg measured against his own standards (Jul 16 – Nov 30, 2026).

For how to run the post-mortem itself (video, logs, literature), see
[`../instrument-run-postmortem/`](../instrument-run-postmortem/SKILL.md).

**Needs:** `gh` logged in with read access (tested with gh 2.105.0); Python 3.9+ (tested on 3.14), standard
library only. To render-check charts: Node 18+, `@mermaid-js/mermaid-cli` and a Chromium (tested with
mermaid-cli 11.17.1). Actions logs are kept 90 days by default; older ones return HTTP 410.

This is a snapshot of the record as of 2026-12-02. Where it disagrees with the current scripts or a newer
instruction, follow those and say which one you followed. **Not for** summarising one thread or PR with no arc, or
for showing that the agent caused a result: a flowchart shows sequence, not cause.

## Steps

1. **Fix the arc in one sentence before reading.** One person, a question at the start and a measured
   result at the end, or a plain statement of what is still missing. Example: from asking how EDS
   parameters are chosen to the Mg result against his own standards. Write down how the arc was chosen and
   the denominator (for example, all tagged asks in the window and how many made the page), and keep at
   least one dead end, so the page isn't a highlight reel.
2. **Pull the person's timeline.** [`scripts/timeline.py`](scripts/timeline.py) lists every issue or PR
   they opened and every comment they wrote, sorted by time, each with its URL. `--bot-replies` adds the
   agent's reply to each tagged comment (status, duration, run link, branch, headline); `--commits` adds PR
   commits.
   ```bash
   python scripts/timeline.py --login ronnie-guymon --search-repo vertical-cloud-lab/caliber \
       --thread vertical-cloud-lab/byu-vcl#110 --bot-replies --until 2026-12-01 > /tmp/ronnie.md
   python scripts/timeline.py --login gage-erickson --bot-replies --commits --since 2026-10-27 \
       --thread vertical-cloud-lab/digital-alloy-lab#219 --thread vertical-cloud-lab/digital-alloy-lab#269 > /tmp/gage.md
   ```
   Keep the output outside the repo: it holds unredacted text. Then read the whole threads around each
   event (`gh api repos/O/R/issues/N/comments --paginate`), because much of a person's work runs through
   other people's prompts. In #219 the PI asked for the post-mortem, not Gage.
3. **Read the runs behind the replies.** Each agent reply links "View job". `gh run view <id> --repo O/R
   --log`, then grep for the model and effort, turns, duration and errors (recipes in
   [`reference.md`](reference.md#reading-the-run-logs)). Cite a log only if you read it. Report a missing log
   (HTTP 410) as expired, and say how far you got if the log is truncated.
4. **Sort events into node types.** One node per turn that changed the course, not one per comment.
   | Type | What counts | Mermaid shape |
   |---|---|---|
   | Ask | A tagged prompt by the person, or by someone else on their behalf (say who) | `A1["..."]` |
   | Agent did | The reply plus what it ran and committed: duration, model, commits, files | `G1[["..."]]` |
   | Bench check or try | What the person did or saw at the instrument, or a step of the agent's math they redid | `B1[/"..."/]` |
   | Loop-in | Another person: PI, student, facility staff, vendor or trainer (by role if outside the university) | `L1{{"..."}}` |
   | Dead end or correction | Agent wrong, prompt didn't trigger, run errored, wrong input; and who fixed it | `X1>"..."]` |
   | Result | A measured outcome, or what is still missing | `R1(["..."])` |

   A note addressed to the agent without the tag is not an Ask: it starts nothing (Gage's example shows this twice).
5. **Pick the quotes.** Verbatim only, in curly double quotes, with the source URL on the same line. Use
   the shortest span that carries the point, keep typos, put replaced text in `[brackets]`, and mark cuts
   with an ellipsis. Never put quote marks around a paraphrase. Log lines go in `code`, not in quotes.
   Quote the agent's own summaries as claims, and check each against the diff, the run log or a person's
   check: its comment, its commit message and its summary come from one source, so their agreement isn't
   corroboration. Write "then", not "so", between nodes unless a check ties the two.
6. **Draw the flow.** One `subgraph` per phase with `direction LR`, phases linked `P1 --> P2 --> P3` so they
   stack top to bottom. Labels are short, quoted, and contain no quote marks; write `PR 230`, not `#230`.
   Node IDs match the entries below the chart. Template in
   [`reference.md`](reference.md#mermaid-template).
7. **Strip what can't be public.** Checklist in [`reference.md`](reference.md#privacy-checklist):
   partner-staff names (replace with a bracketed role, even inside quotes), personal paths, order numbers,
   prices, hostnames, chat or share links.
8. **Check it.**
   - `python scripts/check_quotes.py examples/<page>.md` must end with `0 problem(s)`. It fetches every
     linked comment, issue body or file permalink and confirms each quote is there.
   - Render the chart (`mmdc -p pp.json -i flow.mmd -o flow.png`, see `reference.md`) or open GitHub's
     preview. Every edge must name a defined node.
   - Re-read each node against its link for dates, who, and numbers. Mark anything not run as **untested**.
   - Show the page to the person before it is used, and get their OK to be named and quoted verbatim; note
     that on the page. Public comments are not consent to republish them under a name (AoIR Internet
     Research: Ethical Guidelines 3.0). For a paper, ask the IRB whether it needs a determination. Keep any
     corrections they make next to your original reading rather than in its place.

## What made the prompts work or fail (from the two examples)

- Only a tagged comment runs the agent. Notes addressed to Claude without the tag, an issue body opened
  before the workflow existed, and an issue body without the tag all started nothing.
- Wrong inputs propagate. Five runs checked the wrong alloy because the prompt named it; a person caught it.
- Narrow asks with a stated limit (one question only, or an answer of four or five sentences) got short,
  usable replies. Open-ended asks with every source attached got the deep post-mortem (72 min, 239 turns).
- Redoing the agent's arithmetic by hand caught its mistakes, and it owned them.
- Attach the data (zipped `.msa`, CSV, PDF report). The runner could not open YouTube links; the post-mortem
  got its videos only through a proxy ([`../instrument-run-postmortem/`](../instrument-run-postmortem/SKILL.md)).
- Many failures had nothing to do with wording: out of usage credits, a model usage limit (HTTP 429), an
  install failure, a GitHub token that expired after 60 min. Read the log before rewording.
- A trigger left for one of several students to pull was never pulled.

## Provenance of this skill

Written Dec 2, 2026 from the record of vertical-cloud-lab/digital-alloy-lab, caliber and byu-vcl.
`timeline.py` was run for both examples with `--search-repo`, `--thread`, `--bot-replies`, `--commits`,
`--since` and `--until`. Its `--format tsv` and `--format json` outputs are **untested**, and so is the
PR-review-comment path on a PR that has review comments (none of these PRs had any). `check_quotes.py`
checked all 134 quotes in the two examples (0 problems) and failed a deliberately altered quote. Both charts
were rendered with mermaid-cli 11.17.1. [`evals/`](evals/) holds three task evals and ten trigger queries, five of them near
misses, in the format of Anthropic's `skill-creator`; they have **not been run**.
