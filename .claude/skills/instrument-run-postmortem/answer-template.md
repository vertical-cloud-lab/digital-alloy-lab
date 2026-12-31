# Answer template

**Contents:** [Skeleton](#skeleton) · [Examples from the worked example](#examples-from-the-worked-example) · [Notes on the sections](#notes-on-the-sections)

Keep the answer to what the operator needs before the next run, and put the long material (the full timeline,
transcripts, procedures) in a run record saved with the evidence. Each section of the skeleton has a one-line
instruction as a comment; angle brackets are placeholders. With no good run to compare against, drop the comparison
table and the "repeat" half of the checklist; the rest still applies.

## Skeleton

````markdown
### What was done
<!-- A checked list of what you read, downloaded, transcribed, timed and queried, each with its key number. -->
- [x] <step>: <what was done>, <key number or result>

### Short answer
<!-- One bold sentence on where it failed, then the clearest difference from the good run; never "the cause is X". -->
**Short answer: <where it failed, in plain words>.** <What worked and what didn't, with one reading and one quote.>
The clearest difference from <good run> is **<difference>**.
- <Good run>: <reading, with its source>; "<quote>" (<source>, <time>)
- <Bad run>: <reading, with its source>; "<quote>" (<source>, <time>)

<Guidance from the SOP, a trainer or the vendor that predicts this difference, quoted with its source.>

### What else changed
<!-- Number every confounder, each with its own evidence and what the literature made of it. -->
<N> other things changed at the same time, and each could <cause this failure>, so I can't put it all on one cause:
1. <change>: <evidence>. <What the literature says, if anything.>

### What it probably wasn't
<!-- Each ruled-out cause with its number, against the good run's value from the same kind of source. -->
**<Candidate> probably wasn't it:** <value> (<source>) in <bad run>, against <value> in <good run>.

### Comparison with <good run>
<!-- One row per setting, consumable (with its use count), condition and step; same kinds of source for both. -->
| | <Good run> | <Bad run> | Same / different / unknown |
|---|---|---|---|
| <setting, consumable or condition> | <value> (<source>) | <value> (<source>), or "not logged" | |
| First <N> s of <critical step> | "<quote or reading>" | "<quote or reading>" | |
| Result | <result> | <result> | |

### Correction to my earlier advice
<!-- Only if your own earlier advice became one of the changes: quote it, then correct it. -->
My earlier answer (<link>) said "<quote>". <What the evidence now shows.> It should have said **<corrected advice>**.

### <Side question the operator asked>
<!-- One short section per side question: the procedure or number asked for, and what to record next time. -->

### Literature, and where I'd discount it
<!-- Summarize the ranking, then the discount list, opening with the reason that applies to all of it. -->
I asked <tool> before <what you hadn't yet done>, so it didn't know <facts>.
- <claim>: <why it's discounted, or that it's kept>

### Before the next run
<!-- One action per item, a measurement wherever a hypothesis needs one, then predictions written before the run. -->
Repeat <good run> exactly, then change one thing per run:
- [ ] <one action>
- [ ] Measure <what a hypothesis needs measured>.
- [ ] Record each consumable's identity and use count, and <readings> every <interval>.

| Hypothesis | If it's right, the next run shows | If it's wrong |
|---|---|---|
| <hypothesis> | <prediction> | <observation that would refute it> |

### Questions for <operator>
<!-- Each answerable in a word, with the source time and common-clock time, and what changes with each answer. -->
- **<Question>?** <The evidence that raised it> (<source time>; <common-clock time>). <What changes if yes, and if no.>

### Files and notes
<!-- Where each piece of evidence lives, one line each; then the method's limits and what was left undone. -->
- `<folder or file>`: <what it holds>
- <limit, or something left undone>

### Scoring (added when the next runs report)
<!-- Each claim and checklist item, what happened, and supported, refuted, not tested or unanswered. -->
| Item | What happened | Status |
|---|---|---|
````

## Examples from the worked example

Three lines from the atomizer answer, with a date replaced in brackets:
- Short answer: "**Short answer: the plate never got going.** [...] The clearest difference from [the good run] is
  **how the pour started**."
- Correction: "And "keep the plate" should have said **same type, new plate**."
- Question: "**Was the turbo pressed at any point?** The display shows 0.30 bar at 0.8 min, but the pour drained
  faster than a 0.5 mm bore allows at that pressure."

## Notes on the sections

- **What was done:** if you post progress before the end, label it "Early findings (may change once the rest is in)".
- **Short answer:** if the operator reached the same conclusion, quote them, after checking the quote against the
  audio.
- **Comparison:** this is a change analysis (Kepner–Tregoe "is / is not"). List everything that differed since the
  last good run, including consumable reuse, cleaning, lot, operator and order of steps, and keep only the causes
  that explain both what failed and what didn't.
- **Before the next run:** one change per run is the right first move for getting a known-good state back when runs
  are expensive, but it misses interactions and, with wear or reuse, is confounded with run order. Once the good run
  repeats, suggest a small factorial over the two or three leading factors, with the consumable's identity and use
  count as a factor or a block (Czitrom 1999, doi:10.1080/00031305.1999.10474445). Swapping parts between the good
  setup and the bad one, one at a time and then in pairs, is the formal version of starting from the good run
  (Shainin's component search; Steiner, MacKay and Ramberg 2008, doi:10.1080/08982110701648125). Adaptive
  one-at-a-time does well when the aim is to improve the process rather than model it, and noise is small against
  the effects (Frey et al. 2003, doi:10.1007/s00163-002-0026-9). These come from the literature and are untested
  here, as is the predictions table.
- **On GitHub,** write "No. 76", not "#76", for drill sizes and the like: GitHub turns `#76` into an issue link.
- **Questions:** ask each in a form that takes one word to answer (untested), and carry unanswered ones into the
  next run's checklist.
- **Files:** save the evidence next to the answer, as you go and somewhere that outlives the machine you worked on:
  transcripts, cited frames, clock offsets and contact sheets, estimate and fetch scripts, and literature answers
  with redacted trajectories. Link each from the answer.
