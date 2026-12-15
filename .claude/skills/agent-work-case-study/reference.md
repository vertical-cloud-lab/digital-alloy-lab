# Reference for agent-work-case-study

**Contents:** [Reading the run logs](#reading-the-run-logs) · [Sorting events: edge cases](#sorting-events-edge-cases) · [Mermaid template](#mermaid-template) · [Privacy checklist](#privacy-checklist) · [Page skeleton](#page-skeleton) · [Literature check (2026-12-02)](#literature-check-2026-12-02)

Long material for [`SKILL.md`](SKILL.md): log recipes, edge cases for sorting nodes, the Mermaid template,
the render check, the privacy checklist and a page skeleton. Every command here was run while writing the two
examples unless marked **untested**.

## Reading the run logs

The agent here is `anthropics/claude-code-action@v1`. Each reply comment starts with a line like
`Claude finished @user's task in 8m 58s —— [View job](…/actions/runs/<id>)`, and `timeline.py
--bot-replies` pulls out that run link.

```bash
gh run view <id> --repo OWNER/REPO --log > run.log      # HTTP 410 once the 90-day retention has passed

# Model and effort. This lab's workflow prints a "Tag:" line; any setup prints claude_args.
grep -E 'Tag: @claude|claude_args:' run.log | head -3

# The result block: turns, time, and whether it failed and why
n=$(grep -n '"type": "result"' run.log | tail -1 | cut -d: -f1)
sed -n "$((n-40)),$((n+40))p" run.log | grep -E '"num_turns"|"total_cost_usd"|"duration_ms"|"is_error"|"terminal_reason"|"api_error_status"|"result":'

# Action-level errors and the workflow's own notes
grep -E '##\[error\]|Note: ' run.log | grep -v '36;1m'

# Commands the agent ran (only when the workflow logs the full JSON stream)
grep -o -E '"command": "[^"]{0,200}' run.log | head -50
```

What these turned up in the examples:

| Run | What the log said | Read as |
|---|---|---|
| digital-alloy-lab 40803396076 | `Tag: @claude -> --model opus --effort max`, 239 turns, 4,346,518 ms; then `401` on the final comment update | Long Opus run that outlived its 60-minute GitHub token |
| digital-alloy-lab 40587458547 | `Tag: @claude:medium -> --model opus --effort medium`, 9 turns, 78 s | Effort tag working as intended |
| digital-alloy-lab 40734489739 | `is_error: true`, 373 ms; `Note: Out of usage credits for opus` | No model call was made |
| digital-alloy-lab 41518934199, 41521529318, 41521653972 | `is_error: true`, 216–300 ms, `Note: (none)` | Failed before any model call; cause not logged |
| caliber 34292016810 | `Claude Code native binary not found` | Install failure; re-sending later worked |
| caliber 34641938863 | `terminal_reason: api_error`, `api_error_status: 429`, `You've reached your Fable limit.` | Usage limit on the default model |
| caliber 43966162373 | `yt-dlp` attempts, then thumbnail downloads; log stops 3.5 min into an 18-min run, inside a base64 image | Truncated log: say how far you read |
| caliber 32498103981 (Aug 21) | HTTP 410 | Expired: the cause stays unknown |

Who edited the agent's comment afterwards (GraphQL; the first call gets the node ID):

```bash
NID=$(gh api repos/OWNER/REPO/issues/comments/<comment-id> --jq .node_id)
gh api graphql -f query="query { node(id: \"$NID\") { ... on IssueComment { userContentEdits(first: 20) { nodes { editedAt editor { login } } } } } }" \
  --jq '.data.node.userContentEdits.nodes[] | "\(.editedAt) \(.editor.login)"'
```

Which model a bare tag meant at the time: read the workflow file at that date.

```bash
gh api 'repos/OWNER/REPO/commits?path=.github/workflows/claude.yml&per_page=30' --jq '.[] | "\(.sha[0:10]) \(.commit.author.date) \(.commit.message | split("\n")[0])"'
gh api "repos/OWNER/REPO/contents/.github/workflows/claude.yml?ref=<sha>" --jq .content | base64 -d | grep -n -i -E 'model|effort'
```

## Sorting events: edge cases

- **Asks made for the person.** The PI often asks on a student's behalf (the post-mortem in #219). Keep it in
  the person's flow as an Ask, and name who asked.
- **Untagged notes.** A note addressed to the agent without the tag runs nothing (Gage's argon notes in #219).
  Show it as part of the bench node, and say which later run, if any, picked it up.
- **Retries.** Collapse a failed run and its re-send into one Dead end node, and give the cause from the log.
- **Advice that came before a bench change.** If the bench change matches earlier agent advice but the
  person never said they followed it, say exactly that. Don't infer cause.
- **The agent correcting itself** is a Correction node, credited to the agent, with the quote.
- **Results.** Use the person's own numbers and words. If there is no independent check yet (for example
  no ICP, or yield estimated by eye), say so in the Result node.
- **Volume.** A count of the person's comments, tagged comments and errored replies (from `timeline.py`)
  gives scale in one line.

## Mermaid template

GitHub renders fenced `mermaid` blocks. This layout puts each phase on one row, read left to right, with
phases stacked top to bottom. (Linking the subgraphs is what stacks them; linking nodes across subgraphs
spreads them out diagonally.)

````text
```mermaid
flowchart TD
  subgraph P1["Phase 1: dates and question"]
    direction LR
    A1["Ask, who: short label"]:::ask
    G1[["Agent: what it did"]]:::agent
    B1[/"Who, bench: what they saw"/]:::bench
    L1{{"Who was looped in"}}:::loop
    X1>"What went wrong, who fixed it"]:::fix
    R1(["Result with the number"]):::result
  end
  subgraph P2["Phase 2: ..."]
    direction LR
    A2["..."]:::ask
  end
  A1 --> G1 --> B1 --> X1 --> R1
  L1 --> G1
  P1 --> P2
  classDef ask fill:#dbeafe,stroke:#1d4ed8,color:#111
  classDef agent fill:#ede9fe,stroke:#6d28d9,color:#111
  classDef bench fill:#dcfce7,stroke:#15803d,color:#111
  classDef loop fill:#fef9c3,stroke:#a16207,color:#111
  classDef fix fill:#fee2e2,stroke:#b91c1c,color:#111
  classDef result fill:#e5e7eb,stroke:#374151,color:#111
```
````

Label rules:
- Always wrap labels in `["..."]` (or the shape's quoted form) and keep them under about ten words.
- No quote marks inside labels; quotes go in the entries below the chart.
- No `#` in labels: Mermaid reads `#...;` as an entity code. Write `PR 230`. (`%` and `#` both rendered inside
  quoted labels with mermaid-cli 11.17.1, but the examples avoid them.)
- Node IDs (`A1`, `G3`, `X2`) are the same IDs as the headings of the node entries.

Render check that ran (Chromium already installed, so Puppeteer's download is skipped):

```bash
mkdir -p /tmp/mmdc && cd /tmp/mmdc
PUPPETEER_SKIP_DOWNLOAD=1 npm install @mermaid-js/mermaid-cli@11
echo '{"executablePath": "/usr/bin/chromium", "args": ["--no-sandbox"]}' > pp.json
python3 -c "import re,sys; s=open(sys.argv[1]).read(); open('flow.mmd','w').write(re.search(r'\`\`\`mermaid\n(.*?)\`\`\`', s, re.S).group(1))" /path/to/page.md
./node_modules/.bin/mmdc -p pp.json -i flow.mmd -o flow.png -w 1400
```

A syntax error makes `mmdc` exit non-zero with the line number. Look at the PNG as well: a chart can parse and
still be unreadable.

## Privacy checklist

For a public repo, check every node, quote and link for:

- [ ] Names of staff at partner companies or national labs, including trainers and vendor reps. Use their
      role, in brackets inside quotes: `[AMAZEMET's trainer]`. Students, the PI, academic collaborators and
      agency program officers may be named.
- [ ] Personal file paths and user names (`C:\Users\...`), hostnames, IPs, usernames of lab machines.
- [ ] Order numbers, purchasing-system links, quotes, prices, licence terms, per-person pay.
- [ ] Private chat or share links (WhatsApp, Slack, Box, Google Docs). Say that it was relayed from a chat instead.
- [ ] Personal e-mail addresses and phone numbers, including inside quoted text.
- [ ] `@handles` in quotes. They notify people when posted in a comment; replace with the first name in brackets.
- [ ] Third-party PDFs: link the DOI, not a copy.
- [ ] Raw `timeline.py` output and run logs stay outside the repo. Logs can contain environment variables.

## Page skeleton

```markdown
# <Name>: <the arc in one line>

**Who / Where / Volume / Agent / Quote conventions** (one short paragraph each)

## The flow
<mermaid block>

## Node by node
### <Phase>
**A1 · Ask · <date UTC> · <who>**
- “<verbatim quote>” ([comment](<url>))
**G1 · Agent did · <duration>** · <what it ran and committed, with commit and file links>
...

## What the record shows about the prompts
## The result, and what it is not
```

## Literature check (2026-12-02)

From Edison's `case_study_methods` answer ([`edison-trajectories/skills-pr312-check/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/issue-310-20261202-0409/edison-trajectories/skills-pr312-check)) and a manual search on 2026-12-02. Every DOI below was checked against Crossref.

- **Sequence is not cause.** Process tracing (Collier 2011,
  [10.1017/S1049096511001429](https://doi.org/10.1017/S1049096511001429)) separates describing a time-ordered
  sequence from inferring causes. A node list is the first of these.
- **Triangulate across kinds of evidence:** the ask, the diff, the run output and a person's check. Several texts the
  agent wrote (comment, commit message, summary) count as one source.
- **Member checking.** The person reviews the draft, and their corrections sit beside the original reading. It checks
  fairness, not truth.
- **Selection.** State the selection rule and the denominator, and include dead ends, because survivorship and picking
  successful arcs are the known biases. Mining studies of agent PRs show how to report the denominator: AIDev
  ([10.1145/3793302.3797249](https://doi.org/10.1145/3793302.3797249)), and Watanabe et al. on Claude Code PRs
  ([10.1145/3798166](https://doi.org/10.1145/3798166)).
- **Ethics.** AoIR's *Internet Research: Ethical Guidelines 3.0* (2019, https://aoir.org/reports/ethics3.pdf) treats
  publication as a decision of its own. A public post is not permission to republish it under a name. Ask for
  consent before publishing exact quotes that identify someone, and ask the IRB whether a paper needs a
  determination.
