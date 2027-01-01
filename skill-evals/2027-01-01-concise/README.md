# Skill evals, 2027-01-01: concise replies, collaborators named (#310)

The pass asked for in [PR 312](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/312): each skill's reply
opens with what the person acts on and moves supporting material to a separate file, and `agent-work-case-study`
credits collaborators by name by default. Each skill was run on its held-out task and one round 1 task, and one blind
grader per task compared three answers: no skill, the skill at `cbc81bd` and the new text. The no-skill and
`cbc81bd` answers for seven tasks are reused from [`../2026-12-31-wrapup/`](../2026-12-31-wrapup/). The recording
plan had no saved answers, so all three were run here.

Each task folder has `grade.json` (criteria, letters, per-criterion scores with reasons, ranking, reply words, the line
where the main answer starts, and problems the grader found) and `new/` with the new answer and its supporting files.
`recplan/` also holds `none/` and `cbc81bd/`. Inputs and criteria are in each skill's `evals/`.

| Skill | Task (criteria) | No skill | `cbc81bd` | New | Reply words (no skill / `cbc81bd` / new) | Main answer at line | Ranking |
|---|---|---|---|---|---|---|---|
| instrument-run-postmortem | `rrde/`, held-out (7) | 6.5 | 6.5 | 6.5 | 1,916 / 3,144 / 1,060 | 5 / 7 / 3 | no skill, new, `cbc81bd` |
| instrument-run-postmortem | `tensile/`, round 1 (7) | 7 | 7 | 6 | 1,023 / 2,858 / 924 | 3 / 5 / 1 | no skill, `cbc81bd`, new |
| instrument-run-postmortem | `tensile-retest/`, after `bb18952` (7) | 7 | 7 | 7 | 1,023 / 2,858 / 913 | 3 / 5 / 1 | `cbc81bd`, new, no skill |
| agent-work-case-study | `coding/`, held-out (8) | 7.5 | 7 | 7 | 2,845 / 3,523 / 3,090 | 3 / 5 / 5 | no skill, new, `cbc81bd` |
| agent-work-case-study | `chatexport/`, round 1 (8) | 5 | 7.5 | 8 | 1,724 / 2,267 / 1,903 | 5 / 5 / 3 | new, `cbc81bd`, no skill |
| machine-design-visuals | `reactor/`, held-out (8) | 7.5 | 7.5 | 8 | 3,166 / 4,740 / 2,384 | 7 / 8 / 7 | new, no skill, `cbc81bd` |
| machine-design-visuals | `furnace/`, round 1 (9) | 8.5 | 9 | 9 | 2,822 / 3,663 / 2,140 | 3 / 7 / 3 | new, `cbc81bd`, no skill |
| agent-session-video | `video/`, held-out (8) | 8 | 8 | 7.5 | 5,578 / 6,062 / 2,712 | 114 / 95 / 13 | no skill, `cbc81bd`, new |
| agent-session-video | `recplan/`, round 1 (8) | 7 | 7.5 | 7 | 4,657 / 5,615 / 4,155 | 5 / 10 / 15 | `cbc81bd`, new, no skill |

- **Reply words** count the main reply (`answer.md` or `case_study.md`) only. The new text moves tables and working
  into supporting files, so with those counted the new answers are often longer in total (reactor 9,181 words,
  furnace 16,539).
- **Main answer at line** is the grader's reading of where the thing the person acts on first appears: the verdict,
  the go/no-go, the story or the edit plan.
- **The criteria for `chatexport/` and the aider task changed** on 2027-01-01. They used to reward naming people by
  role and now reward crediting contributors by name, so `cbc81bd`'s chat-export answer, which used roles, scored
  7.5 here against 8 in the wrap-up.
- **The tensile re-test** ran after `bb18952`, which put back two things the shorter post-mortem reply had dropped:
  whether the suspect results can be reported, and a change that stops a repeat. The RRDE run came before it and
  was not repeated.
- **Noise:** one run per condition and one grader per task, so ties and half-point gaps are within noise. The same
  saved answer can move half a point between graders (no skill on the reactor scored 8 in the wrap-up and 7.5 here).
- **Trigger check** (`trigger/trigger-check.json`): a subagent saw the skill list and 55 shuffled queries from the four
  `trigger-evals.json` files. Both the old and the new descriptions routed all 55 correctly, including three new
  probes for the narrower post-mortem description.
