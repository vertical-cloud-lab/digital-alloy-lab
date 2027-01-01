---
name: agent-work-case-study
description: Turns the record of one person's work with an AI agent or assistant (chat exports, IDE or coding-agent logs, git history, issue threads, lab notebooks) into a short case study that opens with the story, then a Mermaid flowchart and a node-by-node record of what the person asked, what the agent did, what they checked, who else stepped in, where it went wrong and what came of it, with verbatim quotes that each point to their source and contributors credited by name. Use for a talk figure, a lab write-up or a methods section that has to come from the record rather than memory. Not for summarizing a single conversation with no arc, or for showing that the agent caused a result.
---

# Agent-work case study

A case study of agent work is only useful if a reader can trust it, and two things break that trust: a story
remembered instead of read from the record, and a highlight reel that drops the wrong turns. So fix the arc
before reading, take every node from a source you can point to, keep the dead ends, and describe sequence,
not cause. A flowchart shows what happened in what order; it doesn't show that the agent made the result happen.

The method was worked out on two arcs from one lab's GitHub threads ([example.md](example.md) is one); it
applies to any agent and any record.

## Workflow

```
- [ ] 1. The arc in one sentence, and the selection rule
- [ ] 2. The record, merged into one timeline with a pointer per event
- [ ] 3. What the agent actually did, read from diffs, outputs and logs
- [ ] 4. Nodes: one per turn that changed the course
- [ ] 5. Quotes: verbatim, pointed, claims marked as claims
- [ ] 6. The page: the story first, method notes last
- [ ] 7. Names, credit and privacy
- [ ] 8. Check every quote and node against its source
```

### 1. Fix the arc before reading

Write one sentence: who, the question at the start, and the result at the end (a measured outcome, or a plain
statement of what is still missing). Write down how you chose this arc and the denominator (for example, "one
of four refinement projects that used the assistant; the other three are not shown"); it goes in the method
notes at the end of the page. Decide now that at least one dead end stays in.

### 2. Pull the record into one timeline

List every event from every source, sorted by time, each with a pointer a reader could follow: a message id
or timestamp in a chat export, a commit hash, a notebook date and page, an issue comment URL, a log line. Put
all times in one time zone and say which. Read the surroundings of each event too: much of a person's work
runs through other people's messages, and the turn that changed the course is often someone else's. Keep raw
exports outside anything you publish; they hold unredacted text. For GitHub threads,
[scripts/timeline.py](scripts/timeline.py) builds this list ([reference.md](reference.md#sources-and-pointers)
covers other sources).

### 3. Read what the agent actually did

The agent's own summary ("I've added X", "all tests pass", "this fit is good") is a claim. Check it against
the diff, the output, the run log, or a person's later check, and say which. The agent's message, its commit
message and its summary all come from the same source, so their agreement isn't corroboration. Cite a log only
if you read it; say when a log is missing or expired.

### 4. One node per turn that changed the course

Not one per message. Types:

| Type | What counts |
|---|---|
| Ask | A request by the person, or by someone else on their behalf (say who) |
| Agent did | What the agent produced: the reply plus what it ran, changed or committed |
| Check | What the person did or saw at the instrument or in the data, or a step of the agent's work they redid |
| Loop-in | Another person: advisor, colleague, facility staff, vendor |
| Dead end or correction | The agent was wrong, an approach failed, an input was wrong; and who caught it |
| Result | A measured outcome, or what is still missing |

A note addressed to the agent that it never received starts nothing; it isn't an Ask.

### 5. Quotes

Verbatim only, with the pointer on the same line. Shortest span that carries the point; keep typos; put
replaced text in [brackets] and mark cuts with an ellipsis. Never put quote marks around a paraphrase. Write
"then", not "so", between nodes unless a check ties them.

### 6. The page: the story first

The page opens with what the person will use. First the story in two or three plain sentences: who set out to do
what, the turn that mattered, and how it ended or what is still missing. If they gave you a draft or their
memory of events, say next where the record differs, one line each with its pointer. Then one Mermaid
`flowchart` that fits on a slide (one subgraph per phase, short quoted labels with no quote marks or `#` inside,
node IDs that match the entries below), then one short entry per node (date, who, the quote and pointer, what
the agent produced), then the result and what it is not. Method notes go last and stay short: sources, selection
rule and denominator, time zone, quote conventions, what was left out. Leave out what nobody would use, and
don't cite these instructions or their scripts. Template and skeleton:
[reference.md](reference.md#mermaid-template).

### 7. Names, credit and privacy

Credit people by name: the person asking and everyone who contributed appear under the name the record gives.
Use a role only if someone asked not to be named, a rule you work under requires it (some partners do), or the
record gives no name. Remove contact details (e-mail addresses, phone numbers, handles that notify), home
directories, user names, hostnames, credentials, prices and private links, including inside quotes; if the
record holds a credential, tell its owner to change it. Leave out personal matters (health, family, reviews),
and don't publish private criticism of or by a named person. Before use, show the page to the people named so
they can correct it or ask to be left unnamed; keep their corrections beside your reading.

### 8. Check it

- Every quote against its source, mechanically: [scripts/check_quotes.py](scripts/check_quotes.py) checks
  quotes that point to GitHub URLs or local files and must end with `0 problem(s)`.
- Render the chart (mermaid-cli, or a Markdown preview); every edge must name a defined node.
- Count the nodes against the messages. Close to one node per message means you charted the conversation, not
  the turns: merge until every node changed the course.
- Re-read each node against its pointer for date, who and numbers. Mark anything you inferred as inferred.

## Reference files (optional)

| File | Use it for |
|---|---|
| [reference.md](reference.md) | Sources and pointers for chat exports, IDE agents, git and GitHub; edge cases in sorting events; Mermaid template; page skeleton; privacy checklist |
| [example.md](example.md) | One finished page: a student's instrument runs around an agent's post-mortem |
| [scripts/timeline.py](scripts/timeline.py) | GitHub only: a person's issues and comments, the agent's replies and PR commits in time order (needs `gh`; reply status and duration assume claude-code-action) |
| [scripts/check_quotes.py](scripts/check_quotes.py) | Checks each curly-quoted span against the GitHub URL or local file on its line |
