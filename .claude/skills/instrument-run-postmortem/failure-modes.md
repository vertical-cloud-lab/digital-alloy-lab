# Failure modes and fixes

Each entry gives the symptom, its source in the record, and the fix. Status is one of: **worked** (the fix was
used in the record and worked), **gap** (the record shows the problem but no fix), or **untested** (a suggestion).

## Getting the footage

1. **YouTube refuses the runner.** The README says: "YouTube refuses CI runners ("Sign in to confirm you're not a
   bot")". Fix: open an SSH SOCKS tunnel (`ssh -N -D 127.0.0.1:1080 ...`) to a machine you can log in to on a campus
   or home network, and run `yt-dlp --proxy socks5://127.0.0.1:1080 --js-runtimes node`. Cloud IPs get blocked;
   that machine's IP doesn't. Nothing needs installing on it. **Worked.** Only do this for videos your lab owns or
   may download.
2. **Segment URLs fail.** "The googlevideo segment URLs only worked through the same proxy, and without a custom
   User-Agent." Fix: fetch the segments through the same tunnel with the headers yt-dlp reports, as
   [`scripts/dash_frags.py`](scripts/dash_frags.py) does. **Worked.**
3. **A livestream that has just ended offers only DASH.** Fix: fetch numbered 2 s fragments with `dash_frags.py`.
   Once the stream is archived it serves HLS, and [`scripts/hls_window_par.py`](scripts/hls_window_par.py) cuts a time
   window from that. **Worked.** How the fragments were joined into one file isn't recorded (**gap**).

## Transcribing

4. **Whisper `large-v3` is too slow on CPU.** The transcript header says it "ran about four times slower than real
   time on the 4-core runner". `large-v3-turbo` ran about 4× faster than real time with the machine to itself, and 2×
   or less when sharing it. Fix: run the turbo model on everything and `large-v3` only on the passages you will
   quote. **Worked.**
5. **The two models disagree on the line that matters.** The turbo model has "I don't know, but I guess maybe I
   should have." / "I just kept everything the same because that worked really well". The answer quotes "maybe I
   should have just kept everything the same because that worked really well." The comment says both versions are in
   the README, but the committed files don't label which model produced which. Fix: re-check every quoted line with
   the slower model and label each quote with its model. Labelling is a **gap** in the record.
6. **Invented lines in silence, and speech lost under machine noise.** Whisper adds "Thank you." and "Let's go." to
   silent stretches, and voice-activity detection "drops whole" the speech under pump and generator noise
   ([`transcribe.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7ec59ab1f6dfd0d860261fbe4110d0c4d497ca5c/atomizer-training/tools/transcribe.py)).
   Fix: turn VAD off and drop the invented lines by hand. **Worked.**
7. **Domain words come out wrong.** The record has "graining" as "burning", "printing" or "Grandpush", and "boron
   nitride" as "boron nitrate" or "forearm headshot". Fix: list the mis-hearings in the transcript header so readers
   can decode them (**worked**). Passing the vocabulary in Whisper's `initial_prompt` is **untested**.

## Timing and evidence

8. **The comparison video won't align.** For the Oct 27 hand-held close-up, the best peaks were "all r ≈ 0.43–0.45",
   and the top one "would end after the video was uploaded". Fix: don't force it. Mark the run untimed, as the README
   does ("So the Oct 27 pour isn't timed here."). **Worked as a check.** The cost: a month later that run's clock time
   was still unknown. Ask operators to say the time on camera at the start, as Gage did ("Your time right now is
   4.07"), and to wear the camera.
9. **The notes and the display disagree.** The notes said 0.23 bar and the display read 0.30 bar at 0.8 min. Fix:
   report both, show the frame, and ask the operator. **Worked**, though the question was never answered.
10. **The literature agent was asked before anyone watched the video.** The queries went in 19 min into the session.
    Fix: discount the answer explicitly ([edison-queries.md](edison-queries.md)). **Worked.** Sending a short follow-up
    query after watching is **untested**.
11. **Scripts that made the evidence weren't committed.** The transcription and frame-crop commands for this session
    weren't committed, and the workflow hid the tool output ("full output hidden for security"), so their exact form
    and the tool versions are lost. The lab later switched the workflow to full output (commit `7543e07`, PR 296).
    Fix: commit every script that produces evidence, with `pip freeze` or tool versions printed into its output.
    **Gap.**

## Public-repo hygiene

12. **Partner staff names in literature trajectories.** Paper excerpts carry author names and e-mail addresses. In
    the committed trajectories, 138 names and 20 e-mail addresses were redacted. An earlier script in the thread
    spelled out the name it was meant to redact. Fix: regexes for e-mails and phone numbers, plus a names file kept
    out of the repo (`EDISON_REDACT_NAMES_FILE`). **Worked.** Name partner staff by role in your own text too, even
    inside quotes.
13. **`#76` became an issue link.** The checklist said "a #76 (0.51 mm) and a #70 (0.71 mm) drill shank", and GitHub
    linked both. Sterling edited it to "No. 76" and "No. 70" at 04:59 UTC (comment edit history). Fix: never put
    `#` before a number that isn't an issue. **Worked.**

## Running the agent

14. **The session outlived its GitHub token.** The session ran 72 min. At 03:09:36 the action's own final comment
    update got "HttpError: Bad credentials", so the answer lacks the usual "Claude finished ... in ..." header. The
    commits and the agent's last edit at 03:09:10 had already landed. Fix: push early and often, and re-mint the
    token if your setup allows it (this repo later added `scripts/refresh_github_app_token.py`). **Worked**, in that
    nothing was lost.
15. **Out of usage credits.** Run 40734489739 ended in 0 s: "Out of usage credits for `opus`, and no different
    fallback model is configured, so there is no retry." Its question was never answered. Fix: post the question
    again later, or configure a fallback model. **Gap.**
16. **Runs that error in under a second, with no reason given.** Three runs on Nov 2 returned `is_error: true` after
    216 to 300 ms. The retry check said "the failure does not look like a spent allowance". Fix: none in the record.
    The thread moved to PR 220. **Gap.**

## Lab practice the post-mortem exposed

17. **Earlier answers assumed the wrong material.** They treated the charge as Cu-30Ni when it was 630 bronze, until
    Sterling's Oct 28 correction. Fix: confirm what was loaded, from the purchase record or the label, before any
    analysis. **Worked** after the correction.
18. **The agent's own advice became one of the changes.** Fix: a "Correction to my earlier advice" section that quotes
    the old advice ([answer-template.md](answer-template.md), section 6). **Worked.**
19. **Pooled sieving.** Both runs' powder was sieved together on Oct 29, so run 1's yield had to be estimated ("about
    91 % (at most 94 %)"). The lot code `k7m2q9` "now covers two runs". The fix the yield answer gave: "Sieve and weigh
    each run on its own before pooling." **Untested**: the Nov 5 and Nov 10 runs were not sieved per run in the run
    table.
20. **A visual estimate reached a manuscript.** The manuscript said "an estimated 97 % yield", Gage's same-day
    visual estimate. The sieved figure was 91 %. Fix: a quick `@claude:medium` spot-check before finalizing.
    **Worked.**
