# Literature queries (Edison), and where they were discounted

**Contents:** [What ran](#what-ran) · [How the queries were built](#how-the-queries-were-built) · [Submit, wait, fetch](#submit-wait-fetch) · [Redact before you commit](#redact-before-you-commit) · [Where the answer discounted Edison](#where-the-answer-discounted-edison) · [Later literature use in the same thread](#later-literature-use-in-the-same-thread)

The record used [Edison Scientific](https://edisonscientific.gitbook.io/edison-cookbook/edison-client) through
`edison-client`. Its version wasn't recorded. Any literature agent can stand in. What carries over is how the queries
were built, how they were waited on and stored, and how the answer discounted them.

Script: [`run_edison.py` at 413e717](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/413e717e0a4ba7ea37b6a42df13e95e6af6a483d/edison-trajectories/atomizer-nab-oct28-run-diagnosis/run_edison.py)
(225 lines, mostly query text). Outputs are in
[`edison-trajectories/atomizer-nab-oct28-run-diagnosis/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/413e717e0a4ba7ea37b6a42df13e95e6af6a483d/edison-trajectories/atomizer-nab-oct28-run-diagnosis).

## What ran

| Task | Edison job | Question | Submitted (UTC) |
|---|---|---|---|
| `literature_high_bn_recoat` | `LITERATURE_HIGH` (`job-futurehouse-paperqa3-high`) | Why the solidified metal left in the crucible (the skull) pulled the BN coat off, and how to recoat | 2026-10-29 02:15:55 |
| `literature_high_ultrasonics` | `LITERATURE_HIGH` | Why run B failed, from the ultrasonics side | 02:15:56 |
| `precedent_failed_runs` | `PRECEDENT` (`job-futurehouse-paperqa3-precedent`) | Published partly failed ultrasonic-atomizer runs | 02:15:57 |

The tasks went in 19 min into the session. The progress comment had the BN task finished at 02:38. All three answers
and trajectories were committed at 02:45 (commit `3b0d643`), so each took 29 min or less. Each trajectory file is 1.3
to 4.2 MB.

## How the queries were built

- **A shared context block, written from the operator's notes.** It covers how the instrument works and its control
  names, the alloy with the properties that matter, the consumables, and then "Run A" and "Run B", each with every
  setting and the result. It flags the unknowns ("whether they are gauge or absolute is unconfirmed"). It begins:
  "Context. We run an AMAZEMET rePOWDER ultrasonic atomizer: a charge is induction-melted in a crucible, argon
  over-pressure ("graining" pressure) pushes the melt through a bottom nozzle once a stopper (sealing) rod is lifted
  ...". Full text:
  [lines 51–83](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/413e717e0a4ba7ea37b6a42df13e95e6af6a483d/edison-trajectories/atomizer-nab-oct28-run-diagnosis/run_edison.py#L51-L83).
- **Then numbered, focused questions**, with the demand for evidence up front. The BN query opens: "Give numbers with
  sources (manufacturer data sheets, foundry practice, papers with DOIs) and mark any estimate."
- **The last question asks for a ranking and a plan.** The ultrasonics query's question 6 is verbatim: "Rank the
  candidate causes of run B's failure by likelihood, and give a plan for the next run: which single variable to change
  first, what to log (generator frequency and power, pressures, where the stream lands, video), a plate-position rule
  for NAB versus aluminum, and pass/fail criteria."
- **The precedent search stands alone.** It asks for reports of partly failed runs: for each one the alloy, the set-up,
  the cause the authors identified and the fix.

## Submit, wait, fetch

`python run_edison.py submit`, then `wait`, then `fetch`.
- `submit` refuses to run if `_task_ids.json` already exists, so a second call can't double-submit.
- `wait` polls every 120 s, stops after 45 min, and has to run in the foreground. In GitHub Actions, background jobs
  die when the session posts its last comment.
- `fetch` writes three files per task: `<task>.md` (the answer, with the query in a `<details>` block), `<task>.json`
  (metadata) and `<task>_trajectory.json` (the full trajectory, from `get_task(verbose=True)`). Everything passes
  through the redaction below.

## Redact before you commit

The redaction list, verbatim from
[lines 27–36](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/413e717e0a4ba7ea37b6a42df13e95e6af6a483d/edison-trajectories/atomizer-nab-oct28-run-diagnosis/run_edison.py#L27-L48).
`scrub()` (lines 39–48) applies it to every string in the answer and the trajectory:

```python
REDACTIONS = [
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "[email redacted]"),
    (re.compile(r"(?i)\b(?:tel|phone|fax)\b\.?:?\s*[\d\s().+-]{7,}\d"), "[phone redacted]"),
    (re.compile(r"\+\d[\d\s().-]{8,}\d"), "[phone redacted]"),
]
if os.environ.get("EDISON_REDACT_NAMES_FILE"):
    for name in Path(os.environ["EDISON_REDACT_NAMES_FILE"]).read_text().splitlines():
        if name.strip():
            pattern = r"(?<![^\W\d_])" + re.escape(name.strip()) + r"(?![^\W\d_])"
            REDACTIONS.append((re.compile(pattern, re.I), "[name redacted]"))
```

The names come from an untracked file. An earlier script in the same thread (Oct 27) had the name in the code, and
the Oct 28 answer pointed out that "the redaction regex in `-2129`'s `run_edison.py` spells out the AMAZEMET name it is meant to
redact" ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6460239409)).
In the committed trajectories the precedent search has 124 names and 20 e-mail addresses redacted, the ultrasonics
task 14 names, and the BN task none. Paper excerpts are where these turn up.

## Where the answer discounted Edison

Verbatim from the README:
- "The queries went in before the videos had been watched, so Edison didn't know that Oct 27 ran on turbo from the
  start or that Oct 28 failed within seconds. It treats high flow only as a way to overload the plate, and rates the
  0.19–0.23 bar pour "low–medium"."
- "Its node argument is plausible: by my estimate the flexural wavelength in a ~2 mm carbon-fibre plate at 40 kHz is
  around 2 cm. But the argument is generic, and a melt film spreads across several centimetres and crosses several
  antinodes."
- "Its numbers for the BN cure (a 400 °C burnout, then 800–900 °C under argon) are marked as estimates. Follow the data
  sheet for the BN spray we actually have."

One nuance about the first point. The context block did say Run A's melt "kept flowing only while the operator held
the turbo (1.5 bar) for most of the run". That came from the notes. What it couldn't say, because nobody had watched
the video yet, was that Run B started without the turbo and failed within 20 s.

What the answer still kept from Edison: "the moved landing point is real, and it's one more reason to go back to the
Oct 27 position". The BN recoat steps were also kept, cut down to what the lab could do.

**Order of work.** Submitting early overlaps the 20 to 30 min wait with the video work, but the query then lacks what
the video shows. The record took the early route and discounted the answer afterwards. A second, short query after
watching the video, giving the new facts, is **untested**.

## Later literature use in the same thread

- **Oct 30 BN cracking, no Edison**
  ([7m 44s](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6534367857)). The session
  worked from the spray-can photo, the SDS and vendor FAQs. It ended: "I didn't run a new Edison query or change any
  files."
- **Oct 31, "run one high effort literature search"**
  ([31m 31s](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6537866928)). One
  `LITERATURE_HIGH` task, "submitted 02:38 UTC, finished 03:02". The answer then checked Edison's key claims "against
  the excerpts it read". It caught a thickness per pass "10× too high", found by working from the can's rated
  coverage, and a product name that "doesn't appear in anything it read".
