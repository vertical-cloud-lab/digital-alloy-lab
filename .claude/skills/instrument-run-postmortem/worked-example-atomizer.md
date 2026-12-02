# Worked example: the Oct 28, 2026 atomizer run

**Contents:** [The case](#the-case) · [The request and the session](#the-request-and-the-session) · [What the answer concluded](#what-the-answer-concluded) · [What followed](#what-followed) · [What this case teaches about the method](#what-this-case-teaches-about-the-method)

## The case

The instrument is an AMAZEMET rePOWDER ultrasonic atomizer. Inside it, a charge is melted by induction in a
BN-coated graphite crucible, argon pressure pushes the melt through a bottom nozzle onto a vibrating plate, and melt
the plate doesn't atomize runs off into a catch crucible. Gage ran 630 nickel-aluminum bronze (C63000) twice:

- **Oct 27 (lot `k7m2q9`): worked.** "Today's run of the 630 or Nickel Aluminum bronze was incredible! I estimate 97%
  yield. I had to press the turbo pressure almost the whole time to keep it going but it went the whole time!!"
  ([notes](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6457884447)). Sieving
  later put the yield at about 91 %.
- **Oct 28: failed.** "Well, today’s results were frustratingly disappointing. [...] We got some, but the majority of
  it is in the catch crucible."
  ([notes](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6483417674),
  [video](https://youtu.be/NZWmk5PqQhg)). His notes listed what he had changed. One was raising the plate, because "with
  [AMAZEMET's trainer] he was letting the aluminum roll down about a third of the plate for it to atomize". In that
  quote the trainer's name is replaced by his role.

## The request and the session

The prompt is in [prompts.md](prompts.md). Here is the session's timeline, in UTC on Oct 29. It is assembled from the
comment's edit history, the commit times on
[the branch](https://github.com/vertical-cloud-lab/digital-alloy-lab/commits/claude/issue-219-20261029-0156) and the
[Actions log](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/40803396076).

| Time | Event |
|---|---|
| 01:56:24 | Sterling posts the prompt |
| 01:57:24 | Plan posted as a checklist, one item per clause of the prompt |
| 02:15:55–57 | Three Edison tasks submitted |
| 02:16:16 | Progress: thread, issues and byu-vcl leftovers read; Gage's video downloaded through the tunnel; "Transcribe it with Whisper (running now)"; training material "(agent running)" |
| 02:25:22 | Progress: transcription "about half done"; HMI and viewport frames read; Gage's spoken "4:07" noted |
| 02:38:07 | Oct 28 transcript committed (`large-v3-turbo`) |
| 02:38:20 | Progress: "**Early findings (may change once the rest is in):**", turbo against graining pressure; `large-v3` re-check running |
| 02:42:20 | Oct 27 transcript and the five evidence frames committed |
| 02:45:07 | Edison answers and redacted trajectories committed |
| 03:07:29 | Run record committed: alignment, timeline, comparison, recoat steps, checklist |
| 03:09:10 | Final answer posted |
| 03:09:36 | Session ends: 72 min, 239 turns. The action's own comment update gets 401 |
| 04:59:27 | Sterling changes "#76"/"#70" to "No. 76"/"No. 70" in the answer |
| 05:01 | Sterling opens [PR 230](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/230) from the branch |

## What the answer concluded

[Answer](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6485749381) and
[run record](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/413e717e0a4ba7ea37b6a42df13e95e6af6a483d/atomizer-runs/2026-10-28/README.md).
- **Where it failed:** "the plate never got going". The crucible drained in about 3.7 min, but the plate wasn't
  atomizing 20 s into the pour.
- **Lead difference:** Oct 27 was poured on the turbo, at 1.48 bar on the display. Oct 28 was poured at graining
  pressure, 0.30 bar on the display, which gave a stream 3 to 4× slower out of the nozzle. This matches the trainer's
  warning that a carbon-fibre plate needs a strong first pour to heat up and wet.
- **Five confounders:**
  1. the plate on its second use, and raised;
  2. a hold of about 15 s against about 2 min;
  3. a reused nozzle, whose pour fits a bore of 0.7 to 0.9 mm;
  4. graining pressure turned down mid-pour;
  5. amplitude raised to 100 %.
- **Probably not the cause:** the bare BN patches, and oxygen.
- **The agent's own Oct 28 advice, corrected.** It had said to raise the graining pressure, pulse the turbo only, and
  keep the plate. The correction: keep the turbo start, and use the same type of plate but a new one.
- **Next run:** "Repeat Oct 27 exactly, then change one thing per run". There were two questions for Gage and three
  for AMAZEMET.

## What followed

Each claim and checklist item, scored against the next four runs and the follow-up comments. The run table on
[PR 286](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8320f13623c7961fcce12ee4d5d2033f4d8c9936/atomizer-runs/runs.csv)
collects the run settings.

| Post-mortem item | What happened next | Status |
|---|---|---|
| Lead difference: start the pour on the turbo | Nov 10, new plate: "Today's run, we didn't need to hold the turbo pump and it was doing very well." About 75 % yield by the operator's estimate. No run tested the turbo start on its own. | Not needed with a new plate; not tested alone |
| Confounder 1: the reused plate | Gage, Oct 29: the W "has been "eaten" away from the carbon fiber [...] So these plates are 1 time use most likely" ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6509252104)). On Nov 13 the second-use plate, flipped, "didn't atomize nearly at all" ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6869334131)). New plates made powder on Oct 27, Nov 5 and Nov 10; both second-use plates (Oct 28, Nov 13) failed. | Supported |
| The moved landing point | Nov 5: "I think it atomizes best at the tip than near the middle, based on my experience." ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6670680314)) | Consistent |
| Confounder 3: the reused nozzle had opened up | Nov 4: "I believe the old nozzle is slightly larger than the new one." ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6642248592)). It was not measured with the drill shanks. | Supported, not measured |
| Confounder 2: the short hold | Melt times logged: Nov 5 "1 minute", Nov 10 "2 minute", Nov 13 "5 minute". Too much else changed to separate it. | Not tested |
| BN: strip, recoat thin, cure before the run day | Oct 30: a recoat sprayed over the old coat cracked. Nov 2: stripped and recoated thinner (continued in PR 220). Nov 10: "Boron Nitride held up a lot better this run. The super thick layers like to peel, so it is important that we keep them thin." No record of the cure step. | Adopted after one failure; cure unrecorded |
| Questions for Gage: was the plate moved mid-pour, was the turbo pressed? | No reply in the thread. | Unanswered |
| "Repeat Oct 27 exactly, then change one thing per run" | Nov 4: "Next time we do a run, we'll have new plate and new nozzle. I'll keep all the parameters the same and see what results we get." Nov 5: new plate, 1 min melt; the generator shut off mid-run and the nozzle froze, a new failure. Nov 10: new plate, nozzle and sealing pin, thin BN, 2 min melt, ~75 %. Nov 13: second-use plate, O₂ sensor fault, graining changed mid-run "to salvage", failed. | Partly followed |
| Read the argon cylinder before and after | Nov 5: "the Argon tank went from 1300 to 1000 psi during this run". Nov 13: "It is about 500 psi in there now, starting at 750 psi." | Adopted |
| Log the displays every 30 s; weigh the powder and the puck | The run notes kept their one-paragraph format. The run table has Nov 5 "not weighed" and Nov 10 "not sieved or weighed". | Not adopted |
| Ask AMAZEMET three questions | No record. Gage did ask the trainer about the Nov 5 generator shutdown. | No record |

On Nov 10 Gage summed it up: "it feels like I am inputting the same variables and receiving different outputs". The
next day Sterling had a PR opened for analyzing the unanalyzed runs
([PR 252](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/252)), to be started by the students. As of
Dec 2, 2026 it had no comments. The run table keeps the post-mortem's conclusion for Oct 28: "Failed: the plate never
started atomizing. Traced from video against Oct 27." Its changes for the next run read: "New plate and nozzle every
run; return to the Oct 27 start (turbo, 2 min hold); change one thing per run; strip, recoat and cure the BN".

## What this case teaches about the method

- **The confounder list carried the result.** The item with the most later support was confounder 1, not the
  headline. Keep confounders in the short answer, and score every one of them when the next runs report.
- **An unanswered question can leave the headline untested.** "Was the turbo pressed at any point?" would have tested
  the lead difference directly. Nobody answered it, and the headline stayed untested.
- **The operator's own theory set the next runs.** Gage's Oct 29 reading of the plate ("1 time use") and his Nov 4
  nozzle check matched the first two checklist items, and those are the items the next runs followed.
- **A hand-off needs someone to pick it up.** The follow-up PR was set up for the students to trigger, and nobody had
  triggered it as of Dec 2.
