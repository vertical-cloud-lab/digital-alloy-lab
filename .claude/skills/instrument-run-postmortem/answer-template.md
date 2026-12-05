# Answer template

**Contents:** [0. What was done (checked list)](#0-what-was-done-checked-list) · [1. Short answer, framed as a hypothesis](#1-short-answer-framed-as-a-hypothesis) · [2. The confounders](#2-the-confounders) · [3. What it probably wasn't](#3-what-it-probably-wasnt) · [4. The operator's own words, if they agree](#4-the-operators-own-words-if-they-agree) · [5. Comparison table](#5-comparison-table) · [6. Correction to your own earlier advice](#6-correction-to-your-own-earlier-advice) · [7. Side questions the operator asked](#7-side-questions-the-operator-asked) · [8. Literature, and where you discount it](#8-literature-and-where-you-discount-it) · [9. Checklist for the next run](#9-checklist-for-the-next-run) · [10. Questions for the operator](#10-questions-for-the-operator) · [11. Files and notes](#11-files-and-notes) · [Literature check (2026-12-02)](#literature-check-2026-12-02)

This follows the structure of
[the real answer](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6485749381). Each
section is a skeleton followed by the real lines, quoted verbatim. Put the long material (full timeline, transcripts,
procedures) in a committed run record, as the record did in
[`atomizer-runs/2026-10-28/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/413e717e0a4ba7ea37b6a42df13e95e6af6a483d/atomizer-runs/2026-10-28/README.md),
and keep the comment to what the operator needs before the next run.

## 0. What was done (checked list)

Say what was read, downloaded, transcribed, timed and queried, with the key number from each step:

> - [x] Downloaded Gage's 55-min video and the public Oct 27 port video through a lab Pi, since YouTube blocks the runner. Transcribed both with Whisper large-v3-turbo, re-checked the key passages with large-v3, and read the generator and HMI displays frame by frame.
> - [x] Timed Gage's video against the room livestream: it starts at **16:07:42 MDT** (r = 0.76, against 0.18 for the runner-up), and the pour ran **16:54:45–16:58:28**

While the work runs, post interim findings in the progress comment, labelled as such. At 02:38 UTC the progress
version said "**Early findings (may change once the rest is in):**".

## 1. Short answer, framed as a hypothesis

Give one bold sentence on where the failure was, then "the clearest difference from <good run> is X". Don't write
"the cause is X".

> **Short answer: the plate never got going.** The melt flowed fine, and the crucible drained in about 3.7 min. But 20 s into the pour Gage says "for some reason it's not atomizing this time", and most of the charge ran off into the catch crucible. The clearest difference from Oct 27 is **how the pour started**.

Then two bullet groups, good run against bad run, each with a display reading and a quote. Then the expert guidance
that predicts the difference, quoted with its source ("In training: the turbo "also helps to heat up the plate more at
the very beginning" (training video 2, 19:44)").

## 2. The confounders

> Five other things changed at the same time, and each one makes starting harder, so I can't put it all on one cause:

Number them. Give each one its evidence (a quote, time, frame or estimate) and what the literature tool made of it.
In the record they were:
1. the same plate on its second use, raised;
2. almost no hold;
3. a reused nozzle;
4. graining turned down halfway;
5. amplitude raised to 100 %.

## 3. What it probably wasn't

> **The bare BN patches probably didn't cause the atomization failure.** [...] **Oxygen wasn't it either:** 11–33 ppm around the start of the pour, against 240 ppm in the middle of Oct 27's.

## 4. The operator's own words, if they agree

> Right after the pour, Gage put it this way: "maybe I should have just kept everything the same because that worked really well." I agree.

Check the quote with the slower Whisper model first ([video-pipeline.md](video-pipeline.md)).

## 5. Comparison table

One row per setting, consumable or condition, plus "First 20 s" and "Result". Use the same kinds of source for both
runs, and write "not logged" where there is none. The record's rows were:
- plate;
- nozzle;
- crucible BN;
- hold at 1300 °C;
- pour pressure;
- amplitude;
- first 20 s;
- result.

> | Pour pressure | turbo held, **1.48 bar** | graining, **0.30 bar** on display (0.23 → 0.19 in notes) |
> | First 20 s | "Woo! … That is working so good" | "For some reason it's not atomizing this time" |

## 6. Correction to your own earlier advice

If an earlier answer of yours recommended something that became one of the changes, quote it and correct it in a
section of its own:

> ### Correction to my Oct 28 advice
> My [03:54 comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6460239409) said three things:
> - holding the turbo "probably overfed the plate" and caused the flakes;
> - for run 2, raise the graining pressure and use the turbo only as a short pulse at start-up;
> - keep the plate.
>
> The Oct 27 video shows the turbo start is what got the plate wetting, so don't drop it. And "keep the plate" should have said **same type, new plate**.

## 7. Side questions the operator asked

Give each its own short section: a procedure the operator asked for (here, re-applying the BN coat), and any number
they asked you to check:

> The cylinder was at 1,500 psi at the start (video 18:58) and 1,150 psi that evening, so this run used about **350 psi**. The aluminium runs used 100–160 psi each [...] Next time, read the gauge right before and right after the run.

## 8. Literature, and where you discount it

Summarize the literature tool's ranking, then give a "Where I'd discount it" list. Open with the reason that applies
to all of it:

> I submitted the queries before I had watched the videos, so Edison didn't know about the turbo start or the immediate failure.

## 9. Checklist for the next run

> ### Before the next run
> Repeat Oct 27 exactly, then change one thing per run:
> - [ ] Use a new plate, at the Oct 27 position, and mark the stack position.
> - [ ] Use a new nozzle. Measure the old one's bore with a No. 76 (0.51 mm) and a No. 70 (0.71 mm) drill shank.
> - [ ] Strip, recoat and cure the crucible.
> - [ ] Hold 2 min after the wall reading returns to 1300 °C.
> - [ ] Start on the turbo and hold it until the plate is clearly atomizing.
> - [ ] Don't change pressure or amplitude mid-pour unless it's a planned abort.
> - [ ] Log the cylinder gauge, generator display and HMI every 30 s. Weigh the powder and the catch-crucible puck.

The full list also covers new feedstock and three questions for the vendor. Make each item one action, and include a
measurement wherever a hypothesis needs one (here, the bore of the used nozzle). Write "No. 76", not "#76", or GitHub
links it to issue 76.

## 10. Questions for the operator

Give the video time and lab time, and say what would change depending on the answer:

> - **Was the plate moved during the pour?** Between video 47:12 and 48:18 (16:54:54–16:56:00) the camera points several times at the black T-handle under the chamber, with your glove near it, and the room camera shows you bending down at 16:56:26.
> - **Was the turbo pressed at any point?** The display shows 0.30 bar at 0.8 min, but the pour drained faster than a 0.5 mm bore allows at that pressure.

Neither question was answered in the thread. Ask them in a form that takes one word to answer, and carry them into
the next run's checklist. That is **untested**.

## 11. Files and notes

List the branch and each folder with one line each. Then add notes on the method's limits and on what was left
undone:

> - Full Whisper large-v3 runs about 4× slower than real time on this runner, so it was used only on the key passages. [...]
> - I didn't take up Sterling's Oct 28 question about the DED powder plan; the session that should have answered it ran out of credits.

## Literature check (2026-12-02)

From Edison's `postmortem_methods` answer ([`edison-trajectories/skills-pr312-check/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/issue-310-20261202-0409/edison-trajectories/skills-pr312-check)) and a manual search on 2026-12-02. Every DOI below was checked against Crossref.

- **Two runs can't separate causes.** With one good run and one bad run, every difference is confounded with the
  outcome. Rank hypotheses; don't name a cause.
- **Build the comparison table as a change analysis** (Kepner–Tregoe "is / is not"). List everything that differed
  since the last good run, including consumable reuse, cleaning, lot, operator and order. Keep only the causes that
  explain both what failed and what didn't.
- **One factor at a time** is the right first move for getting a known-good state back when runs are expensive. It
  misses interactions, though, and with wear or reuse it is confounded with run order. Designed experiments estimate
  effects more precisely and find interactions that it misses (Czitrom 1999,
  [10.1080/00031305.1999.10474445](https://doi.org/10.1080/00031305.1999.10474445)). Once the good run repeats,
  suggest a small factorial, with the consumable's identity and use count as a factor or a block.
- **Swap parts between the good set-up and the bad one.** This is the formal version of "start from the known-good
  run". Shainin's component search swaps components one at a time, then in pairs (Steiner, MacKay and Ramberg 2008,
  [10.1080/08982110701648125](https://doi.org/10.1080/08982110701648125)); in its worked example the cause was an
  interaction between two components. Adaptive one-at-a-time also does well when the goal is to improve the process
  rather than model it, and when noise is small next to the effects (Frey et al. 2003,
  [10.1007/s00163-002-0026-9](https://doi.org/10.1007/s00163-002-0026-9)).
- **Write the predictions down before the next runs**, so that scoring them (step 9) can't bend to the outcome.
- **Ultrasonic atomization.** In the record, reusing the plate turned out to be the best-supported confounder.
  - Over-feeding the plate is documented: a fast wire feed left molten metal on the sonotrode and stopped the ultrasonic
    system (316L; Bałasz et al. 2024, [10.3390/ma17225642](https://doi.org/10.3390/ma17225642)).
  - Aluminium-bronze chips have been ultrasonically atomized into spherical powder (Müller et al. 2023,
    [10.1088/1757-899X/1296/1/012036](https://doi.org/10.1088/1757-899X/1296/1/012036)).
  - Wetting and plate condition are known to matter, but nothing peer-reviewed covers reusing a plate.

  Log plate photos and the use count before and after each run.
