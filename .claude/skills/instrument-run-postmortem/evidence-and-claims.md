# Tying each claim to evidence

In the record, every statement in the answer
([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6485749381)) and the run
record
([README at 413e717](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/413e717e0a4ba7ea37b6a42df13e95e6af6a483d/atomizer-runs/2026-10-28/README.md))
rests on one of the kinds of evidence below. The examples are verbatim from those two files.

## Kinds of evidence, with real examples

| Claim about | Evidence used | Example from the record |
|---|---|---|
| What the operator saw or said | A quote, with the video time and the lab time | "For some reason it's not atomizing this time" (video 47:26, about 20 s into the pour). The timeline row: `47:26 \| 16:55:08` |
| Instrument state | A display reading, the time into the step, and a cropped frame | "the induction generator reads **1.48 bar** in the crucible at 2.6 and 3.5 min into the pour" (`frames/oct27-generator-1.48bar-2.6min-grain.jpg`) |
| Settings as logged | The operator's notes, linked, with any disagreement with the display spelled out | "The display reads **0.30 bar** at 0.8 min into the pour. Gage's notes say 0.23 bar, then 0.19, and the turbo is never mentioned." |
| What the expert taught | A quote from the training video, with its number and timestamp | "It's gathering. It's not atomizing. The plate cannot heat up … I just poured more" (video 2, 20:29) |
| What the vendor wrote | A quote from the message, with its date. Don't link private chats. | "in his Oct 13 WhatsApp message: carbon-fibre plates "require high initial flow to heat up"" |
| A derived number | A small script with its inputs stated, an error band, and a range | "Treat the absolute numbers as ±30–50 %; the comparisons between runs are the point." ([`estimates.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/413e717e0a4ba7ea37b6a42df13e95e6af6a483d/atomizer-runs/2026-10-28/estimates.md)) |
| Where the operator was | Lab time from the room camera | "the room camera shows you bending down at 16:56:26" |
| Literature | The answer file with DOIs, plus a "where I'd discount it" note | The closest precedent the literature tool found: 316L runs stopped when metal built up on the sonotrode because the feed outran atomization ([doi:10.3390/ma17225642](https://doi.org/10.3390/ma17225642)). Paraphrased here, and cited by DOI only, because the paper's authors may be partner staff. |
| Something absent | Say that it is absent | "Oct 27 \| not logged" (the argon cylinder row of the comparison table) |

## Habits that made it work

1. **Two clocks on every timeline row.** Each row gives the video time, which links into the video, and the lab time
   (the video time plus the offset found from the room camera). The transcript, the timeline and the questions all
   use both, so a reader can check any line in one click.
2. **Contradictions become questions, not conclusions.** The measured pour was too fast for the nominal bore at the
   logged pressure. The answer didn't pick an explanation. It put both into the text and into a question:
   - "So either the bore opened up, or the turbo was used without being mentioned."
   - "**Was the turbo pressed at any point?** The display shows 0.30 bar at 0.8 min, but the pour drained faster than
     a 0.5 mm bore allows at that pressure."

   Five days later Gage reported that "the old nozzle is slightly larger than the new one"
   ([Nov 4](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6642248592)).
3. **A lead difference plus confounders, never a single cause.** "Five other things changed at the same time, and
   each one makes starting harder, so I can't put it all on one cause." Each confounder gets its own evidence, and
   what the literature tool ranked.
4. **Rule things out with numbers.** "**Oxygen wasn't it either:** 11–33 ppm around the start of the pour, against
   240 ppm in the middle of Oct 27's."
5. **Use the operator's own words where they fit.** "Right after the pour, Gage put it this way: "maybe I should have
   just kept everything the same because that worked really well." I agree." Re-check any quote like this with the
   slower model: the faster model's version of this line reads differently ([video-pipeline.md](video-pipeline.md)).
6. **Ranges for anything derived.** "It fits a bore of 0.7–0.9 mm, while the same calculation puts Oct 27's nozzle at
   0.47 mm." The script prints each scenario, so the reader sees which inputs drive the result.
7. **Hold the good run to the same standard.** Fill the comparison table for both runs from the same kinds of
   sources, and write "not logged" where the good run has a gap.
8. **Say what could not be established.** "So the Oct 27 pour isn't timed here." And "the video doesn't show which"
   (of the things Gage "messed with").
9. **Name frames after the reading.** For example `oct28-generator-0.30bar-0.8min-grain.jpg`. The figure and the
   claim then share a name, and a reviewer can open the frame and check the number.

## Evidence table to fill in before writing

Fill this in while you work, then write the answer from it. The record didn't keep a separate table; the
comparison table and timeline played that role.

| # | Claim | Bad run: evidence (link, time) | Good run: evidence | Kind (quote, display, notes, training, estimate, literature, room camera) | Confidence, and what would change it |
|---|---|---|---|---|---|
| 1 | Pour started at graining pressure, not on the turbo | display 0.30 bar at 0.8 min (frame); notes say 0.23 bar; no turbo in the narration | display 1.48 bar at 2.6 and 3.5 min; "I'm holding my finger on the turbo pressure" (08:36) | display, quote | Medium. The operator could confirm whether the turbo was pressed. |
| 2 | ... | | | | |

## Where the evidence came from in the record

- Gage's run notes and photos, and his argon note "For Claude, the current PSI on the argon tank is 1150"
  ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6483756041)).
- Two operator videos, the room livestream and the display frames ([video-pipeline.md](video-pipeline.md)).
- The training transcripts and SOP (PR 173, PR 178) and the earlier run write-ups (PR 176, PR 182). The answer says it
  read "every other issue and PR here, and the byu-vcl leftovers (#191–#203)". The progress comment shows a sub-agent
  reading the training material while the transcription ran ("agent running", 02:16 UTC).
- Three Edison tasks ([edison-queries.md](edison-queries.md)).
- A back-of-envelope script for head, capillary threshold, flow, drain time and the bore that fits each observed pour
  ([`estimates.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/413e717e0a4ba7ea37b6a42df13e95e6af6a483d/atomizer-runs/2026-10-28/estimates.py)).
  Write the equivalent for your instrument. The aim is to compare runs, not to predict absolute values.
