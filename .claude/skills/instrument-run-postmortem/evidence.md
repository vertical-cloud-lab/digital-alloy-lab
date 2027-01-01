# Evidence: what counts, and habits that make the answer checkable

Every statement in the answer should point to something a reader can open and check in one step. Fill in the table
at the end while you work, then write the answer from the table rather than from memory.

## Kinds of evidence

| Kind | Record with it |
|---|---|
| Log row | The file, the row's timestamp on that file's own clock and on the common clock, the column and the value. Keep the export with its header (units, sensor, method file) |
| Display reading or camera frame | The reading or what is seen, the time into the step, and a cropped photo or frame named after the reading |
| Quote | The exact words, who said them (outside staff by role), the source and the time in it: video time plus common-clock time, or a message with its date. Quote a private chat; don't link it |
| Notes | The operator's notes, linked or saved, with any disagreement with a log or display spelled out ("the display reads X; the notes say Y") |
| Derived number | A small script with its inputs stated, an error band and a range. Keep the script with the evidence |
| Literature | The source by DOI, plus a note on where you discount it and why |
| Something absent | Written as absent ("not logged", "not established"), never left blank or filled in from memory |

## Habits that make it checkable

1. **Two clocks on every timeline row.** Give each row the source's own time (the video time, which can link into
   the video, or the instrument's timestamp) and the common-clock time (source time plus the offset you found). Use
   both in the transcript, the timeline and the questions, so a reader can check any line against its source.
2. **Contradictions become questions, not conclusions.** When two pieces of evidence disagree, or a number doesn't
   fit what was logged, put both in the text and ask the operator rather than choosing one.
   *Atomizer example:* at the pressure on the display, the failed pour drained faster than its nominal 0.5 mm nozzle
   allows; a short flow script fit it to a 0.7–0.9 mm bore. The answer wrote "So either the bore opened up, or the
   turbo was used without being mentioned" and asked "Was the turbo pressed at any point?" The operator later
   reported that the old nozzle was slightly larger than the new one.
3. **A lead difference plus confounders, unless the evidence settles it.** With one good run and one bad one,
   every difference is confounded with the outcome. Name the clearest difference, then every other change, each
   with its own evidence, and rank them. Call one the cause only when it explains the result by itself, in size as
   well as direction, and the evidence rules out the rest; then say so plainly.
4. **Rule things out with numbers,** against the good run's value from the same kind of source.
   *Atomizer example:* "Oxygen wasn't it either: 11–33 ppm around the start of the pour, against 240 ppm in the
   middle of [the good run's]."
5. **Ranges for anything derived.** Give the range and the inputs behind each end, and have the script print each
   scenario so the reader sees which inputs drive the result. Lean on comparisons between runs, not absolute values.
6. **Hold the good run to the same standard.** Fill both columns of the comparison from the same kinds of sources,
   and write "not logged" where the good run has a gap.
7. **Say what couldn't be established,** in a sentence of its own (a video that couldn't be timed, a setting the
   footage doesn't show), so nobody fills the gap from memory later.
8. **Name evidence files after their reading:** `<run>-<display>-<reading>-<time into step>.jpg`. The claim and the
   figure then share a name, and a reviewer can open the frame and check the number.

## Evidence table to fill in before writing

The worked example kept no separate table (its comparison table and timeline did the job), so this form is untested.

```markdown
| # | Claim | Bad run: evidence (source, both times) | Good run: same kind of evidence | Kind | Confidence, and what would change it |
|---|---|---|---|---|---|
| 1 | <claim> | <log row, frame, quote or estimate> | <same kind of source, or "not logged"> | <log, display, quote, notes, estimate, literature, absent> | <low, medium or high>; <the observation or answer that would change it> |
```

Source scripts: [`estimates.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/413e717e0a4ba7ea37b6a42df13e95e6af6a483d/atomizer-runs/2026-10-28/estimates.py) (the atomizer's flow and drain-time estimates)
