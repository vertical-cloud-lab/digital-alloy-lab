# Prompts from the record

**Contents:** [Summary](#summary) · [The post-mortem prompt (worked)](#the-post-mortem-prompt-worked) · [Worked, but its advice was later corrected](#worked-but-its-advice-was-later-corrected) · [Failed runs](#failed-runs) · [Short requests that worked](#short-requests-that-worked) · [Hand-off prompts](#hand-off-prompts)

Every agent request in [issue 219](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219) from the
correction before the post-mortem to the run table a month later. Prompts are verbatim; `[...]` marks a cut and
`[photo]` an image left out. Run figures are from each Actions log: the `duration_ms` and `num_turns` fields of the SDK's result, and the
workflow's tag parsing (for example `Tag: @claude:medium -> --model opus --effort medium`). Every run used `claude-opus-5-5`, at effort max unless a tag says otherwise.

## Summary

| When (UTC) | Who | Prompt (short) | Run | Result |
|---|---|---|---|---|
| Oct 28 03:54 | Sterling | Alloy correction: the charge was 630 bronze | [40629285320](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/40629285320) | Worked: 41 min, 76 turns. Its run-2 advice was corrected the next day. |
| Oct 28 17:18 | Sterling | Feedback on the DED powder plan | [40734489739](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/40734489739) | **Failed after 0 s:** out of usage credits. Never answered in the thread. |
| **Oct 29 01:56** | **Sterling** | **The post-mortem** | [40803396076](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/40803396076) | **Worked: 72 min, 239 turns** |
| Oct 30 07:05 | Sterling | `@claude:medium` yield spot-check | [41017979777](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/41017979777) | Worked: 1 min 26 s, 18 turns, effort medium |
| Oct 30 21:57 | Ronnie | Why the BN recoat cracked | [41134786861](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/41134786861) | Worked: 7 min 44 s, 37 turns, no Edison |
| Oct 31 02:35 | Sterling | "run one high effort literature search" | [41160677663](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/41160677663) | Worked: 31 min 31 s, 43 turns, one Edison task |
| Nov 2 20:24–20:42 | Ronnie | Cracks photo and recoat plan (`@claude`, then `@claude+opus` twice) | [41518934199](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/41518934199), [41521529318](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/41521529318), [41521653972](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/41521653972) | **All three failed in under 1 s** (`is_error: true`). No reason in the log. |
| Nov 11 21:49 | Sterling | Open a PR for the unanalyzed runs, without analyzing them | [43106492283](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/43106492283) | Worked: 8 min 13 s, 29 turns. Draft PR 252, never triggered as of Dec 2 |
| Nov 13 23:09 | Gage | Will a nick make the flipped plate fail? | [43524910620](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/43524910620) | Worked: 8 min 58 s, 41 turns, no Edison |
| Nov 25 21:56 | Sterling | Run table and lot provenance | [45708862501](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/45708862501) | Worked: 23 min 41 s, 66 turns. PR 286 |

## The post-mortem prompt (worked)

[Sterling, Oct 29 01:56 UTC](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6485744205):

> @claude look through all of above, including the comments from Gage, his video (use large whisper in addition to looking at many frames), and timestamped / corroborated based on the enclosure livestream. Use Edison, especially regarding the reapplication of BN. What seemed to be the difference or trouble here? Use Edison to get a sense in terms of ultrasonics. Look at **all** of the training documentation and transcripts. Look at **all** other issues and PRs here and any leftover ones from byu-vcl.

What the record shows about why it worked. These are observations, not tested variations:
- **It named every source and how to use it:** the large Whisper model plus many frames, the livestream for
  timestamps, Edison for two named topics, and **all** of the training material and threads. The session's first
  progress comment (01:57 UTC) turned each clause into a checklist item, and the final answer ticks each one.
- **It asked an open question.** "What seemed to be the difference or trouble here?" names no suspected cause, and
  the answer came back as a comparison with confounders.
- **The operator had left material for the agent.** Gage opened the video with "Alright. Claude, this is for you.
  Your time right now is 4.07." The same evening he posted
  ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6483756041)): "For
  Claude, the current PSI on the argon tank is 1150. When you do your analysis you can check the PSI in my video. I
  mentioned how much it was at the start. I believe 1500 PSI." Both were used: the first in the alignment, the second
  in the argon answer.

## Worked, but its advice was later corrected

[Sterling, Oct 28 03:54 UTC](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6460235121):

> @claude noting that for all of this, we were using nickel aluminum bronze (NAB), also called [630 Bronze](https://www.mcmaster.com/8203K41-8203K412/), which has a composition of approx: 82% copper, 10% aluminum, 5% nickel, and 3% iron according to https://www.nationalbronze.com/C63000_Nickel_Aluminum_Bronze.php ; There was some confusion since I was considering ordering multiple copper alloys, and ended up only buying the NAB. [...]

The earlier answers in the thread, Edison checks included, had assumed Cu-30Ni. This run re-checked everything for 630 bronze,
working from the operator's notes and photos, without the video. It recommended raising the graining pressure, using
the turbo only as a short pulse at start-up, and keeping the plate. The Oct 28 run raised the graining pressure and
kept the plate, and it failed. The post-mortem then corrected that advice in a section of its own
([answer-template.md](answer-template.md), section 6).

## Failed runs

- **Out of credits.** [Sterling, Oct 28 17:18 UTC](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6475748437)
  asked for feedback on making 2.5 kg of powder for two DED sessions. It begins "@claude @gage-erickson You know,
  let's shoot for getting enough for a DED run up at the U and one at Mines." The bot replied: "Out of usage credits
  for `opus`, and no different fallback model is configured, so there is no retry." Nothing re-asked it, and the
  post-mortem noted: "I didn't take up Sterling's Oct 28 question about the DED powder plan; the session that should
  have answered it ran out of credits." A failed run's question does not carry over, so post it again.
- **Errors in under a second.** [Ronnie, Nov 2 20:24 UTC](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6587612508)
  wrote "@claude The old coat was not stripped, and the cracks looked like this: [photo] I'll scrape out the old BN,
  then recoat it thinner with 2 passes, 5 minutes between passes, [...]". He tried again as `@claude+opus`
  ([20:42](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6587968741)). Each of
  the three runs returned `is_error: true` after 216 to 300 ms, with one turn, and the workflow's retry
  check concluded "the failure does not look like a spent allowance". The reason isn't in the logs, because tool
  output was hidden at the time. Ronnie moved the discussion to PR 220.

## Short requests that worked

- [Sterling, Oct 30](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6517039657):
  "@claude:medium spot-check the yield (finalizing the number in the manuscript)". In 1.5 min it rechecked Gage's
  sieve weights against the scale photo, found three typos, and found that the manuscript still said "an estimated 97
  % yield". It proposed 91 % "defined as the share of the 1,080 g charge recovered as powder < 250 µm".
- [Ronnie, Oct 30](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6534362042):
  "@claude when I tried recoating the graphite crucible with the boron nitride spray, I left it to dry in a fume hood,
  and when I came back it was cracked.&nbsp; The first time I coated it there was no cracking.&nbsp; Here's the spray
  [photo] Find what you can about why cracking may occur.&nbsp; Be concise in responding." (The original's double
  spaces are kept as `&nbsp; `.) The answer identified the spray from the
  photo, found its SDS, and asked four questions, including "Did you strip the old coat or spray over it?" The answer
  was no.
- [Sterling, Oct 31](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6537863770):
  "@claude run one high effort literature search". It ran one Edison `LITERATURE_HIGH` task on the same question, and
  then discounted parts of the result ([edison-queries.md](edison-queries.md)).
- [Gage, Nov 13](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6867213656):
  "@claude our carbon fiber, tungsten dipped ultrasonic plate from the previous run is currently installed upside down
  so that it has a fresh tungsten face for atomizing. Near the top on the edge of the plate is a Nick of sorts [...]
  Will this make the plate fail during our automation run?" The answer said "**Probably not.**" for the nick, gave
  five checks, and warned that "the W wears through where the stream lands within seconds". The run that followed
  made "barely any powder" ([Nov 14](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6869334131)).

## Hand-off prompts

- [Sterling, Nov 11](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6807863335):
  "@claude create a new PR that's focused on analyzing the most recent run (and any other runs that haven't been
  analyzed yet). Don't actually do the analysis. Just create the PR. I'd rather Gage, Ronnie, or Audrey trigger that.
  Max 100 char sentence final reply here." This was prompted by Gage's Nov 10 note: "it feels like I am inputting the
  same variables and receiving different outputs. Once the video is uploaded we should have Claude review the
  different Bronze Runs and make predictions about what isn't being accounted for". The result was draft
  [PR 252](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/252). Its body lists the runs, five questions,
  a "Before starting it" checklist (video link, sieve weights per run, argon readings, the generator's alarm history,
  SEM images) and an example trigger: "`@claude analyze the Nov 10 and Nov 5 runs as this PR describes. Video:
  <link>`". As of Dec 2, 2026 nobody had commented on it.
- [Sterling, Nov 25](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-7175732365):
  "@claude Two things for the atomizer runs, in one small PR against main. 1. The run table. [...] 2. Trace one real
  powder lot from start to finish as a provenance record [...] Mark every step that has no record yet." This produced
  [PR 286](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/286): a 10-row run table and a provenance page
  listing every step with no record.
