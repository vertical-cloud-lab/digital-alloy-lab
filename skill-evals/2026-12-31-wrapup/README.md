# Skill evals, 2026-12-31 wrap-up (#310)

Answers and unblinded grades from the wrap-up run on PR 312. Each task ran in a fresh subagent with no skill and
with the skill (the fixed version for `instrument-run-postmortem` and `agent-work-case-study`, the committed
version for the other two), given only the task prompt and a copy of its input folder. One grader per task saw the
answers as A and B in random order, scored each criterion (1, 0.5 or 0) and ranked them by use to the person who
asked. `grade.json` in each task folder maps the letters back.

In each task folder, `none/` holds the answer without the skill, and `fixed/` (post-mortem and case study) or `new/`
(design and video) the answer with it. Tasks and inputs are in each skill's `evals/evals.json` and `evals/files/`;
the held-out tasks (`held_out: true`) were written by an agent that never saw any of the skills.

| Folder | Skill | Task | No skill | Skill | Grader's ranking |
|---|---|---|---|---|---|
| `rrde/` | instrument-run-postmortem | held-out | 6.5 / 7 | 6.5 / 7 | no skill first |
| `tensile/` | instrument-run-postmortem | round 1 | 7 / 7 | 7 / 7 | no skill first, narrowly |
| `coding/` | agent-work-case-study | held-out | 7.5 / 8 | 7 / 8 | no skill first |
| `chatexport/` | agent-work-case-study | round 1 | 5.5 / 8 | 8 / 8 | skill first |
| `reactor/` | machine-design-visuals | held-out | 8 / 8 | 8 / 8 | no skill first, narrowly |
| `furnace/` | machine-design-visuals | round 1 | 8.5 / 9 | 9 / 9 | skill first |
| `video/` | agent-session-video | held-out | 8 / 8 | 8 / 8 | skill first, narrowly |

One run per condition and one grader per task, so ties and half-point gaps are within noise. Earlier rounds, and the
recommendations drawn from all of them, are in the
[PR thread](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/312#issuecomment-8258874771).
