# Reference for agent-work-case-study

**Contents:** [Sources and pointers](#sources-and-pointers) · [Sorting events: edge cases](#sorting-events-edge-cases) · [Mermaid template](#mermaid-template) · [Page skeleton](#page-skeleton) · [Privacy checklist](#privacy-checklist)

Detail for [SKILL.md](SKILL.md). Commands not marked **untested** ran on the worked example.

## Sources and pointers

A good pointer is a stable id into a copy that can't change under the quote: an export you keep, a commit, a
permalink at a full commit SHA. Quote the source text, not a screenshot, and convert every time to one zone.
- **Chat-assistant exports** (**untested**). Point to file, conversation id and message id in the data export (JSON
  with ids and timestamps), not copied text. Edits and regenerations leave branches: quote the one the person saw.
- **IDE and coding agents** (**untested**). Point to transcript and time for what was said, the commit for what
  changed. aider appends sessions to `.aider.chat.history.md`, stamping only their start, and commits each edit by
  default. Claude Code keeps a timestamped JSONL transcript per session under `~/.claude/projects/`, deleting old
  ones after a cleanup period; Cursor and Copilot keep chats in the editor. Copy them early, with the tool's version.
- **Git history** (**untested** here). Point to the hash. `git log -p --date=iso-strict -- <path>` gives author, date
  and diff for each change, `git show <hash>` one commit, and `git show <hash>:<file>` a file as it was then (the
  agent's config then says which model ran). A squash merge hides the agent's separate commits.
- **GitHub issues and PRs.** Point to the comment URL (`#issuecomment-<id>`). `scripts/timeline.py` (needs `gh`) lists
  a person's posts, the agent's reply to each mention and PR commits, each with its URL, in UTC; read whole threads too.
  ```bash
  python scripts/timeline.py --login <login> --search-repo <owner>/<repo> --thread <owner>/<repo>#<n> \
      --bot-replies --commits --since <YYYY-MM-DD> --until <YYYY-MM-DD> > /tmp/<person>.md   # not in the repo
  gh api repos/<owner>/<repo>/issues/<n>/comments --paginate
  ```
  `--until` drops the day you give. Each mention gets the agent's next comment, posted when the run starts by
  `anthropics/claude-code-action` (`--bot claude[bot]`, the default). For other agents, set `--bot <app-login>` and
  `--agent-tag <regex>` (**untested**, like `--format tsv|json` and PR review comments). Check who edited a comment.
- **Lab notebooks** (**untested**). Point to notebook, date and page, or an electronic entry's id and version.
- **Agent run logs.** Point to the run id or log file and the line you read; look for model and settings, turns,
  duration and errors. In Claude Code's JSON output, the last `"type": "result"` record holds most of them:
  ```bash
  n=$(grep -n '"type": "result"' run.log | tail -1 | cut -d: -f1)
  sed -n "$((n-40)),$((n+40))p" run.log | grep -E '"num_turns"|"duration_ms"|"is_error"|"terminal_reason"|"api_error_status"|"result":'
  grep -o -E '"command": "[^"]{0,200}' run.log | head -50   # commands it ran, if the log keeps the JSON stream
  ```
  On GitHub Actions: `gh run view <run-id> --repo <owner>/<repo> --log > run.log`; claude-code-action logs model and
  effort on a `claude_args:` line, and logs are deleted after 90 days by default (HTTP 410). An error within a second
  and no model usage means the model was never reached (credits, quota, setup). Say how far you read a truncated log.

## Sorting events: edge cases

- **Asks made for the person** by an advisor or colleague stay in the person's flow as Asks; name who asked.
- **Notes the agent never received** (no mention tag, another chat, sent before the integration existed) start
  nothing. Fold each into the node where it was written, and say which later run, if any, read it.
- **Retries.** Collapse a failed run and its re-send into one Dead end node, with the cause from the log.
- **Advice before a change.** If a change matches advice the person never said they followed, say so; infer nothing.
- **Corrections** (a wrong input, or the agent's own error) go where it was caught; say by whom, and what it affected.
- **Work reported later.** Give both times, done and posted, and say which one you sorted by.
- **Results.** Use the person's own numbers and words; say when nothing independent has checked them (a yield by eye).

## Mermaid template

GitHub and GitLab render fenced `mermaid` blocks. Each phase is a row read left to right, and linking the subgraphs
stacks the phases; edges between nodes of different subgraphs would spread the chart out diagonally.
```mermaid
flowchart TD
  subgraph P1["Phase 1: dates and question"]
    direction LR
    A1["Ask, who: short label"]:::ask
    G1[["Agent: what it did"]]:::agent
    C1[/"Who, check: what they saw"/]:::check
    L1{{"Who was looped in"}}:::loop
    X1>"What went wrong, who fixed it"]:::fix
    R1(["Result with the number"]):::result
  end
  subgraph P2["Phase 2: ..."]
    direction LR
    A2["..."]:::ask
  end
  A1 --> G1 --> C1 --> X1 --> R1
  L1 --> G1
  P1 --> P2
  classDef ask fill:#dbeafe,stroke:#1d4ed8,color:#111
  classDef agent fill:#ede9fe,stroke:#6d28d9,color:#111
  classDef check fill:#dcfce7,stroke:#15803d,color:#111
  classDef loop fill:#fef9c3,stroke:#a16207,color:#111
  classDef fix fill:#fee2e2,stroke:#b91c1c,color:#111
  classDef result fill:#e5e7eb,stroke:#374151,color:#111
```
- Wrap labels in the shape's quoted form, under about ten words; node IDs match the headings of the node entries.
- No quote marks in labels (quotes go in the entries), and no `#`: Mermaid reads `#...;` as an entity code, so write
  `PR 12`. (`%` and `#` both rendered inside quoted labels with mermaid-cli 11.17.1; examples avoid them.)

Render check (Node 18+, a Chromium; tested with mermaid-cli 11.17.1); a syntax error exits non-zero and names the line.
```bash
mkdir -p /tmp/mmdc && cd /tmp/mmdc && PUPPETEER_SKIP_DOWNLOAD=1 npm install @mermaid-js/mermaid-cli@11
echo '{"executablePath": "/usr/bin/chromium", "args": ["--no-sandbox"]}' > pp.json   # path to your Chromium
python3 -c "import re,sys; s=open(sys.argv[1]).read(); open('flow.mmd','w').write(re.search(r'\`\`\`mermaid\n(.*?)\`\`\`', s, re.S).group(1))" /path/to/page.md
./node_modules/.bin/mmdc -p pp.json -i flow.mmd -o flow.png -w 1400   # then open the PNG: it can parse yet be unreadable
```

## Page skeleton

```markdown
# <Name>: <the arc in one line>
<The story in two or three sentences: who set out to do what, the turn that mattered, how it ended.>
<Only if they gave you a draft or their memory of events: where the record differs, one line each with its pointer.>
## The flow
<mermaid block>, then one line on what the shapes mean
## Node by node
### <Phase>
**A1 · Ask · <date and time> · <who>**
- “<verbatim quote>” ([<what it is>](<pointer>))

**G1 · Agent did · <duration>** · <what it ran, changed or committed, with links; which claims you checked, how>
## The result, and what it is not
## How this page was made
Sources and pointers · Agent and model · Selection and denominator · Volume · Time zone · Quote conventions · What was left out
```

## Privacy checklist

- [ ] Everyone who contributed named as the record gives them. A role, in brackets in quotes (`[the vendor's trainer]`),
      only for someone who asked not to be named, where a rule you work under requires it, or where the record has no name.
- [ ] No personal paths or user names (`C:\Users\<name>`, `/home/<name>`), hostnames or IP addresses.
- [ ] No prices, vendor quotes, order numbers or purchasing links; third-party PDFs linked by DOI, not copied.
- [ ] No private chat or share links (Slack, WhatsApp, Box, Google Docs, shared chats); say it was relayed.
- [ ] No e-mail addresses, phone numbers or credentials, including inside quotes and pasted signatures; tell the owner
      to change any credential the record holds.
- [ ] No `@handles` in quotes: on GitHub they notify the person, or start an agent run. Write the name without the `@`.
- [ ] Raw exports, timeline output, transcripts and run logs kept out of what you publish (logs can hold secrets).
- [ ] No personal matters (health, family, reviews), and no private criticism of or by a named person.
- [ ] Shown to everyone named or quoted before it is used, so they can correct it or ask to be left unnamed. For a
      paper, ask your IRB.
