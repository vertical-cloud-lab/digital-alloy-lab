# Open-PR refresh brief (issue 560, resume run of Dec 17-18)

You are refreshing the `open_prs` information of the FT-1 assumptions register,
`desktop-lpbf/fast-track/assumptions-audit/assumptions.csv`, in the checkout at
`/home/runner/work/digital-alloy-lab/digital-alloy-lab` (branch `claude/assumptions-audit-20261217`, which already contains
`claude/desktop-lpbf-fast-track` up to PRs 554 and 555). The register was extracted around 09:30 UTC on Dec 17. Several
open PRs stacked on the fast-track branch have moved since then. For each PR you are given, find every number in it
that changes, settles or contradicts a register row's value, and report which value is current.

## How to read a PR (read-only)

- Don't check out branches in this working tree, and don't modify it. Read PR files with
  `git fetch -q origin <headRefName>` then `git show FETCH_HEAD:<path>` or `git diff <merge-base>..FETCH_HEAD -- <path>`,
  or `GH_TOKEN=$DEFAULT_WORKFLOW_TOKEN gh pr view <n> --json headRefName,headRefOid,state,title,body,updatedAt` and
  `GH_TOKEN=$DEFAULT_WORKFLOW_TOKEN gh pr diff <n>`. Use `$DEFAULT_WORKFLOW_TOKEN` for every `gh` call (never print it).
  Read the latest PR comments too (`gh pr view <n> --comments`, last few) for results that are posted but not committed.
- Record the PR's head commit (first 7 characters) and the UTC time you read it.
- A PR that is still running (an ORC campaign mid-flight) counts: give its latest committed value and say it may change.

## What to write

One CSV file, at the path named in your prompt, written with Python's `csv` module, header exactly:

`row_id,pr,pr_head,read_utc,value_on_pr,where_on_pr,status,current_value,note`

- `row_id`: the register row (e.g. `POW-24`), or `NEW` for a load-bearing number the register lacks (put a short noun
  phrase for it at the start of `note`).
- `value_on_pr`: the PR's number, with units. `where_on_pr`: `path:line` on the PR's head.
- `status`: `final` (the PR's analysis of that number is done), `running` (a campaign is still producing it), or
  `proposed` (a design change not yet accepted).
- `current_value`: the value the design should use today and why in a few words: the base branch's value while the PR
  is open and not final, or the PR's value if its result is final and supersedes the base (say "PR's, once merged").
- `note`: one or two sentences: what changed, and whether it moves a decision.

Then reply with a summary of 200 words or less: which register rows change, and the three most consequential.

Rules: this repository is public; write no personal details (no per-person pay, no staff names at partner companies or
labs) and no secrets. Use US spelling. Don't use the shell `sleep`. Don't commit or push. Finish within 35 minutes.
