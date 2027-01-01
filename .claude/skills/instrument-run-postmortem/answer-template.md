# Answer template

**Contents:** [The reply](#the-reply) · [The run record](#the-run-record) · [Notes](#notes)

Two files. The reply is what the operator reads before the next run: the verdict in its first lines, then only the
evidence that carries it, what is open, the next step and the questions. The run record holds everything that
backs it up and is linked from the reply in one line. Angle brackets are placeholders; each section has a one-line
instruction as a comment. Leave out sections that don't apply.

## The reply

````markdown
**<The verdict in one sentence, as sure as the evidence allows: "the cause is X", "almost certainly X", or the
leading candidate and its rivals>.** <The one or two numbers that carry it, with their sources.>

### Why
<!-- Only the evidence the verdict rests on, each with its number and source. -->
- <Reading, log row or derived number> (<source>, <time>) against <the good run's value from the same kind of source>.

### Still open, and what it wasn't
<!-- One line each: confounders the evidence can't exclude, then the causes people will suspect that it rules out. -->
- <Change still open>: <why it can't be excluded>; <what would split it>.
- **Not <candidate>:** <value> (<source>) against <value> in the good run.

### Next
<!-- Settled: the fix and the check that confirms it. Open: the cheapest test that splits the hypotheses. Keep safety points and the limits of the data here. -->
- [ ] <one action>
- [ ] <What to do with the results already taken (report, hold, re-test), and what would stop it happening again>
- [ ] Record from now on: <clock offsets, consumable lot and use count, the settings you had to infer>.

### Questions for <operator>
<!-- Each answerable in a word, with the source time, and what changes with each answer. -->
- **<Question>?** <The evidence that raised it> (<source time>). <What changes if yes, and if no.>

<If your own earlier advice became one of the changes: "My earlier answer said "<quote>"; it should have said <corrected advice>.">

Run record (comparison with <good run>, timeline, predictions, scripts, what I checked): `<path>`
````

## The run record

````markdown
# Run record: <bad run> against <good run>

## Comparison with <good run>
<!-- One row per setting, consumable (with its use count), condition and step; same kinds of source for both. -->
| | <Good run> | <Bad run> | Same / different / unknown |
|---|---|---|---|
| <setting, consumable or condition> | <value> (<source>) | <value> (<source>), or "not logged" | |

## Timeline on one clock
<!-- Each offset with its two anchors, then the events with source time and common-clock time. -->

## Predictions for the next run
| Hypothesis | If it's right, the next run shows | If it's wrong |
|---|---|---|

## Outside sources, and where I discount them
<!-- Literature, vendor or AI-tool answers: what was asked, when, and why each claim is kept or discounted. -->

## What I checked
<!-- What was read, computed, transcribed and timed, each with its key number; the scripts and their inputs; limits and what was left undone. -->
````

When the next runs report, add a "Scoring" section to the record: each claim and checklist item, what happened,
and supported, refuted, not tested or unanswered.

## Notes

- **Examples from the atomizer answer:** the verdict "**Short answer: the plate never got going.**"; the
  correction "And "keep the plate" should have said **same type, new plate**."; the question "**Was the turbo
  pressed at any point?** The display shows 0.30 bar at 0.8 min, but the pour drained faster than a 0.5 mm bore
  allows at that pressure."
- **Progress posted before the end:** label it "Early findings (may change once the rest is in)", and lead with
  the findings, not the list of steps.
- **Comparison:** keep only the causes that explain both what failed and what didn't.
- **Next-run design:** one change per run is the right first move for getting a known-good state back when runs
  are expensive, but it misses interactions and, with wear or reuse, is confounded with run order. Once the good
  run repeats, a small factorial over the two or three leading factors, with the consumable's identity and use
  count as a factor or a block, is the better design (Czitrom 1999, doi:10.1080/00031305.1999.10474445). Swapping
  parts between the good setup and the bad one, one at a time and then in pairs, is the formal version of starting
  from the good run (Shainin's component search; Steiner, MacKay and Ramberg 2008,
  doi:10.1080/08982110701648125). These come from the literature and are untested here, as is the predictions
  table.
- **Questions:** ask each in a form that takes one word to answer (untested), and carry unanswered ones into the
  next run's checklist.
- **Where the record lives:** save the evidence as you go, somewhere that outlives the machine you worked on:
  transcripts, cited frames, clock offsets, scripts, and literature answers. Link each from the record.
