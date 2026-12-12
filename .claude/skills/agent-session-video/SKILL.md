---
name: agent-session-video
description: Makes a short video of how one @claude request played out, for a talk slide or a project page. Two kinds are on record. One cuts a phone's screen recording of the GitHub thread (the agent's checklist filling in, the follow-up typed after a problem, the plan and the report) together with the instrument's livestream at the same wall-clock moment. The other is the agent's own recording of its virtual display while it drives a GUI such as Onshape or Bambu Studio, with a drawn pointer, captions and chapters. Covers putting every source on one clock, an edit list of time windows and speeds, legible text, privacy cuts and uploading. Needs ffmpeg, Python with numpy and Pillow, and yt-dlp; CPU only.
---

# Videos of an agent session as it happened

Two kinds of video, each made in a lab thread and used in the MRS Fall 2026 talk or a project page:

1. **The thread beside the hardware.** Someone asks `@claude` in a pull request for an 8 g powder dose and
   follows the run on a phone. The phone's screen recording of the thread is cut together with the balance
   livestream and a bench camera, so the audience sees the checklist tick over while the powder pours, the
   stall, the plain-language follow-up typed after a clog, the plan and the report. [powder-doser PR 174](https://github.com/vertical-cloud-lab/powder-doser/pull/174)
   made a 47 s, 16:9 slide version; the [talk](https://youtu.be/eUNQRj4TdqA?t=928) shows the dose at 15:28. The
   project page's 29 s teaser is a re-cut of the same sources.
2. **The agent's own screen.** The agent records the runner's virtual display while it builds a part in Onshape
   or sends a print from Bambu Studio, draws the pointer and a caption for each step, adds chapters and uploads
   the result to YouTube ([byu-vcl PR 234](https://github.com/vertical-cloud-lab/byu-vcl/pull/234#issuecomment-5842335279)).

The prompts, runs and corrections are in [`record.md`](record.md). Commands, sync methods and settings are in
[`techniques.md`](techniques.md). [`scripts/make_slide_video.py`](scripts/make_slide_video.py) is the script that
made PR 174's video.

**Needs:** ffmpeg (6.1.1 in the runs), Python 3 with numpy and Pillow, yt-dlp, and DejaVu fonts. To fetch from
YouTube on a cloud runner, you also need an SSH SOCKS tunnel through a machine on a campus or home network, plus
`pproxy` if a tool wants an HTTP proxy. The second kind also needs Xvfb, Chrome and Playwright. Everything ran
CPU-only on a 4-core GitHub runner. Rendering PR 174's 47 s video took 2 min 47 s. The whole first cut took one
67 min session, and the re-cut took 16 min.

This is a snapshot of the record as of 2026-12-03. Where it disagrees with the current scripts or a newer
instruction, follow those and say which one you followed. **Not for:** a rendered CAD or simulation animation,
which byu-vcl's `cad-renders` skill covers; a flowchart of someone's work across many sessions, which
[`../agent-work-case-study/`](../agent-work-case-study/SKILL.md) covers; or reading an instrument run's own
video for a post-mortem, which [`../instrument-run-postmortem/`](../instrument-run-postmortem/SKILL.md) covers.

## Steps: the thread beside the hardware

1. **Record the right things at the time.** You need the phone's screen recording, started *before* the
   request is posted; a livestream with a clock burned into the picture; and, if you can, a fixed camera on the
   bench. The teaser has no footage of the 14:47 request itself, because the bench camera stopped at 14:42 and
   the screen recording started at 14:59.
2. **Fetch only what the edit needs.** YouTube answered the runner with "Sign in to confirm you’re not a bot",
   so the downloads went through an SSH SOCKS tunnel (`ssh -D 1080`), with `pproxy` in front as an HTTP
   proxy. For an 8 h broadcast, yt-dlp's time-range download failed with HTTP 403. The script reads the DASH
   `sidx` index instead and fetches only the fragments in the window, 1 MiB at a time, rate-capped. That came
   to 201 MB for a 1 h 47 min window.
3. **Put every source on one wall clock.** Give each source one offset, `wall = t0 + t`. Then derive it as
   follows:
   - **Livestream:** use the frame where the burned-in clock changes. That is good to one frame.
   - **Screen recording:** use the frame where the phone's status-bar clock changes. This assumes the phone's
     clock agrees with the camera's to about a second, since both are network-synced.
   - **Bench camera:** cross-correlate its frame-to-frame motion against the livestream. Report the peak *and*
     the best value more than 5 s away (r = 0.43 against 0.18).

   Write each method next to its offset in the script.
4. **Write the edit as a list, not as a timeline in an editor.** Each entry is a wall-clock window, a playback
   speed, a layout and a crop, and both panels play the same window. To re-cut, you edit the list and render
   again. Keep the stall and the plain-language correction in, because they are the human-in-the-loop part.
5. **Make the phone's text readable.** The first cut showed the recording at its own scale in a 1080 px square,
   and the text was "too small to read". The fix was to show the whole phone, pillarboxed, for 1.4 s. Then
   zoom over 1 s into a 16:9 crop of the recording (1080 × 607.5 px) that fills the 1920 × 1080 frame, which
   is 1.78× larger. The livestream stays on as a 300 px inset, or as a full right-hand panel in the teaser, so
   the hardware never leaves the screen.
6. **Overlay as little as possible.** The request said "No text though", so the only overlay is a small `×N`
   speed in a corner, plus 0.27 s crossfades where the edit jumps forward in time.
7. **Check it before you post it.** Make a storyboard with one frame per edit entry and a contact sheet with a
   frame every 2 s, and look at both. Then post the storyboard, the beat table (output time, wall clock, speed,
   what each panel shows) and the sync method. Put the contact sheet under `<details>`.
8. **Upload it unlisted and link both ways.** Put the thread in the video's description and the video in the
   thread. Neither of PR 174's runs had a YouTube credential, so neither uploaded the video. In this repo, use
   `youtube/yt_service.py`.
9. **Re-read the request before you finish.** The 8 g request was edited 64 s after it was posted, to ask for the
   machine's "singing" at 1× with sound. The run had started 61 s earlier and never saw the edit (its log has no
   mention of it), so the video went out silent.

## Steps: the agent's own screen

1. **Start headed Chrome on a virtual display.** Use Xvfb `:99` at 1920 × 1080. Sign in *before* recording
   starts, so the login never appears in the video.
2. **Record the display.** Use `ffmpeg -f x11grab -draw_mouse 0 -framerate N -video_size 1920x1080 -i :99`,
   encoded `ultrafast`, CRF 16. Re-encode later with a title card.
3. **Draw the pointer yourself.** Playwright sends input through DevTools, so the X cursor never moves. Inject
   an overlay that draws a pointer, click ripples, key badges and a caption for each step. Make it
   `pointer-events: none`, with passive listeners only. Check it survives a full page load: run as an init
   script, it threw before the page had any elements, and take 3 went out with no pointer or captions.
4. **Turn captions into chapters.** YouTube only makes chapters when the first is at 0:00, there are at least
   three, and each is at least 10 s long.
5. **Check the result before uploading.** For example, check that the part's volume matches the CAD to 1 mm³.
   The upload-only token can't delete a bad take, so a wrong upload stays up until a person removes it.
6. **Cut or blur what shouldn't be public.** Cut the login (the account's e-mail is on screen) and the Device
   page's Update tab (serial numbers), and blur people who walk past a printer camera. Make sure the sped-up part
   reaches the end: one recording stopped at layer 22 of 28.

## Files

| File | What it is |
|---|---|
| [`record.md`](record.md) | Every prompt verbatim with its link, what each run did (time, turns, commits), the corrections, and a failure-mode table |
| [`techniques.md`](techniques.md) | Sync methods, the edit list's fields, the zoom arithmetic, the windowed download, encoding settings, previews, the screen-recording command, privacy cuts |
| [`scripts/make_slide_video.py`](scripts/make_slide_video.py) | PR 174's script at `ed26df4`. It has `download`, `render`, `storyboard`, `contact`, `upload` and `auth` subcommands. Run it to re-cut that video, or copy its `SOURCES`, `EDL` and `compose()` for a new one |

## Provenance of this skill

Written Dec 3, 2026, from powder-doser PRs 166, 174 and 215, and byu-vcl PR 234. Both of PR 174's Actions logs
are still kept, and the run times, errors and versions above come from them. The script is copied from
`ed26df4` with one change: the livestream camera's hostname is replaced in two places. The copy was not
re-run here, because its sources are on YouTube and this runner can't fetch from YouTube without the tunnel.
byu-vcl's `record_ui_build.py`, `overlay.js` and `rig.sh` are linked from [`techniques.md`](techniques.md), not
copied. [`evals/`](evals/) holds three task evals and ten trigger queries, in the format of Anthropic's
`skill-creator`; they have **not been run**.
