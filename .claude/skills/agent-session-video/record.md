# The record: prompts, runs and corrections

Contents: [1. The 8 g dose, slide video (powder-doser PR 174)](#1-the-8-g-dose-slide-video-powder-doser-pr-174) ·
[2. The same dose as a project-page teaser](#2-the-same-dose-as-a-project-page-teaser) ·
[3. The agent's own screen (byu-vcl PR 234)](#3-the-agents-own-screen-byu-vcl-pr-234) ·
[4. Failure modes](#4-failure-modes)

All times are UTC unless marked MDT (UTC −6, the lab's clock on 30 Sep 2026). Quotes are verbatim.

## 1. The 8 g dose, slide video (powder-doser PR 174)

**The session being filmed.** On 30 Sep 2026, Sterling asked in powder-doser PR 166 for 8 g of
freshly atomized Al 4047 (lot 9fxeqt). The request went in at 14:47:44 MDT. The first pass stopped at 3.4905 g
on a firmware `MemoryError`. The second pass added 4.1906 g before larger particles clogged the tube. A follow-up
typed on a phone led to a bulk-only top-up of 0.3199 g, for 8.0010 g in all. A phone on the bench filmed the
loading until 14:42, the phone used in the thread was screen-recorded from 14:59, and the bench livestream ran
throughout.

**The request** ([PR 166, 2026-10-04 04:48:00](https://github.com/vertical-cloud-lab/powder-doser/pull/166#issuecomment-5976688606)):

> @claude:xhigh open a new PR that downloads https://youtu.be/QXSj0j1OqL8 and edits it into a video between 30-60 seconds that speeds up certain parts (with a non-invasive X multiplier in a corner), noting that it should be cropped to approximately square for the area of interest, since this is going into a slide deck. Start out with the full view for 2 seconds (still make it square aspect ratio, i.e., lots of black to left and right) then crop into the square view. Simultaneously, download the corresponding livestream video for that and time-sync it. You'll make this full-screen on a PPT slide by putting the video from above on the left and the livestream feed on the right. I also need you to add in https://youtu.be/dXRB7c6GeDw or https://youtu.be/dXRB7c6GeDw (I don't know what of what you need, but what's needed should be in there) to show people the interaction with it and the viewing of the livestream. I want you to be judicious in painting the story and narrative for an audience. No text though. Keep your response here to max 3 sentences, but the PR description can be updated and much longer with links and images, etc. A contact sheet under `<details>` would probably be nice, too.
>
> EDIT: noting that it would be great if we capture the PID-like "singing" of the machine during the corresponding phase, at 1x with sound. I think people would appreciate that

The comment's edit history shows the `EDIT` paragraph was added at 04:49:04, 64 s after the comment was posted.

**Run 1** ([Actions run 37178038197](https://github.com/vertical-cloud-lab/powder-doser/actions/runs/37178038197),
04:48:03 – 05:55:01, 67 min). It produced commit `b8c5cbf` and opened [PR 174](https://github.com/vertical-cloud-lab/powder-doser/pull/174)
at 05:54. The [reply](https://github.com/vertical-cloud-lab/powder-doser/pull/166#issuecomment-5976691429) kept to
three sentences, as asked. From the log:
- yt-dlp got `Sign in to confirm you’re not a bot` for both phone videos. The fix was an SSH SOCKS tunnel through
  a lab Pi, with `pproxy -l http://127.0.0.1:8118 -r socks5://127.0.0.1:1080` as the HTTP front.
- `trickle: command not found`, when the run tried to cap the download rate with it. yt-dlp's `-r` and the
  script's own rate cap replaced it.
- For the livestream, `Downloading 1 time ranges: 4400.0-11100.0` ended in `HTTP error 403 Forbidden` from
  ffmpeg. The run then wrote `dash_window()`, which reads the format's `sidx` index and pulls only the
  fragments in the window.
- The harness blocked an `rm` with a glob (`Dangerous rm operation detected`).
- GitHub calls returned `Bad credentials` at 05:54:26, 66 min in. The action's GitHub token lasts 60 min.
- ffmpeg was `6.1.1-3ubuntu5`. The yt-dlp version isn't in the log.
- The log never mentions "singing" or sound, and the video has no audio track. The edit came after the run had
  started.

**The correction** ([PR 174, 2026-10-05 10:27:45](https://github.com/vertical-cloud-lab/powder-doser/pull/174#issuecomment-5992641282)):

> @claude+fable:high The text from the phone recording is too small to read. This is kind of difficult, because it's portrait orientation anyway, and the font size is just whatever it was on the phone. Perhaps a way to get around this is to show the full vertical of the phone, to indicate that it is a phone recording (you don't have to mention this, people are going to be able to see that themselves), but then zoom in and make it a landscape aspect ratio that fills the whole screen.
>
> Also, you should have uploaded to YouTube when you were done. Do that this time and include the link back for me. Unlisted is fine

**Run 2** ([Actions run 37296733975](https://github.com/vertical-cloud-lab/powder-doser/actions/runs/37296733975),
16 min 25 s, 47 turns). It produced commit `ed26df4` and this
[reply](https://github.com/vertical-cloud-lab/powder-doser/pull/174#issuecomment-5992653273).
- **The dosing half was redone.** It now shows the whole phone for 1.4 s, then zooms over 1 s into a 16:9 crop of
  the recording, 1080 × 607.5 px, that fills the frame. The reply put it as "1.78× the old text size".
- **The livestream became a 300 px inset**, bottom right. The reply noted it "covers the ends of the last two or
  three text lines in the checklist and plan beats", and offered `pip=None` or `pip="tr"`.
- **One beat kept the whole phone:** the moment the phone plays the livestream, "since the stream is portrait
  and a 16:9 slice of it would show nothing recognisable".
- **New commands:** `storyboard`, `upload` and `auth`.
- **Errors in the log.** `No module named 'numpy'` came first, because each run starts on a fresh runner. Then
  `ValueError: assignment destination is read-only`: `np.asarray` of a Pillow image is read-only, and the inset
  was pasted into it. `screen_frame()` now returns `np.array(canvas)`, which is a copy. The sources had to be
  fetched again, because `sources/` is gitignored; one of them was 305 MiB at about 0.8 MiB/s through the
  tunnel.
- **Render time:** `render` took 2 min 47 s of wall clock (8 min 45 s of CPU) for 47.2 s of output.
- **No upload.** The YouTube upload was "blocked on credentials": the repo had no YouTube token. The reply set out
  the one-time OAuth setup instead.

**The result:** a 47.2 s video, 1920 × 1080, 30 fps, H.264, no audio, 18.5 MB.
[README](https://github.com/vertical-cloud-lab/powder-doser/blob/ed26df4/docs/videos/2026-09-30-al4047-claude-dose/README.md),
[storyboard](https://github.com/vertical-cloud-lab/powder-doser/blob/ed26df4/docs/videos/2026-09-30-al4047-claude-dose/storyboard.jpg),
[edit list as rendered](https://github.com/vertical-cloud-lab/powder-doser/blob/ed26df4/docs/videos/2026-09-30-al4047-claude-dose/edl.json).
The MRS talk shows the dose [from 15:28](https://youtu.be/eUNQRj4TdqA?t=928).

PR 174's beats (out time, MDT, speed, what the left or main panel shows):

| out (s) | MDT | speed | shows |
|---|---|---|---|
| 0–2 | 14:25:21 | ×10 | the whole bench, pillarboxed |
| 2–8.5 | 14:25:41 | ×100 | zoom into the square; the cartridge is filled |
| 8.5–13.5 | 14:36:31 | ×12 | the cartridge is fitted to the doser |
| 13.5–17.9 | 14:40:36 | ×20 | last checks |
| 17.9–22.9 | 14:59:03 | ×8 | the whole phone, then Claude's checklist "Dispensing 8 g of Al 4047 (9fxeqt)" |
| 22.9–27.9 | 15:00:58 | ×4 | the whole phone, playing the livestream back to the last pour |
| 27.9–32.8 | 15:29:52 | ×30 | typing "@claude Noting there's a clog from the larger chunks…" |
| 32.8–41.2 | 15:50:18 | ×10 | Claude's plan, "Add a bulk-only mode to the firmware…" |
| 41.2–47.2 | 15:57:10 | ×5 | the dose trace in Claude's report; fade out |

## 2. The same dose as a project-page teaser

For the powder-doser project page ([PR 215](https://github.com/vertical-cloud-lab/powder-doser/pull/215),
merged as `873325b` on 24 Nov), [`make_teaser.py`](https://github.com/vertical-cloud-lab/powder-doser/blob/8fc099f/docs/static/make_teaser.py)
re-cut the same three recordings with PR 174's offsets. The changes:
- The livestream stays a full right-hand panel the whole way, "so the dose itself shows".
- It encodes at 1280 px wide.
- It runs 28.7 s, which the page captions as "81 minutes in 29 s".
- It adds two screen beats that the slide video skipped: "the @-mention of Claude typed in front of it, with
  GitHub's suggestions" (×5) and "the Actions page, where a Claude run is cancelled" (×30).

Its [`SOURCES.md`](https://github.com/vertical-cloud-lab/powder-doser/blob/8fc099f/docs/static/SOURCES.md) has
the beat table. It also records the gap: "The phone camera stopped at 14:42:05 and the screen recording started
at 14:59:01, so the teaser has no footage of the 14:47:44 request itself." Its download passed
`--proxy socks5h://127.0.0.1:1080` straight to the tunnel, with no HTTP front.
[`scripts/readme_teaser_gif.py`](https://github.com/vertical-cloud-lab/powder-doser/blob/8fc099f/scripts/readme_teaser_gif.py)
turns the teaser into the README's GIF.

## 3. The agent's own screen (byu-vcl PR 234)

**Onshape build.** Sterling posted "Youtube integration is now set up, so it should be able to do a screen
recording of what it does on the UI."
([2026-09-26 02:18](https://github.com/vertical-cloud-lab/byu-vcl/pull/234#issuecomment-5842311900)). Three
minutes later he asked:

> @claude see about doing a screen recording and putting it on YouTube

([02:21](https://github.com/vertical-cloud-lab/byu-vcl/pull/234#issuecomment-5842332856)). The
[reply](https://github.com/vertical-cloud-lab/byu-vcl/pull/234#issuecomment-5842335279) came after 59 min 22 s,
in [run 36211436865](https://github.com/vertical-cloud-lab/byu-vcl/actions/runs/36211436865). The video is
[UqWTBlqvQ0g](https://www.youtube.com/watch?v=UqWTBlqvQ0g): unlisted, about 7.5 min, real time, no cuts, with
chapters. It took four takes:

1. Take 1 lost two mirror picks, because from a runner a pick takes over a second to reach the dialog. The volume
   came out 90,299 mm³.
2. Take 2 built the right part, but failed a 0.01 mm³ tolerance that was tighter than Onshape's own noise.
3. Take 3 ([AL11cyBySeE](https://www.youtube.com/watch?v=AL11cyBySeE)) has "**no pointer or captions**", because
   `overlay.js`, run as an init script, threw before the page had any elements. Its description wrongly says the
   overlay is there. The upload-only token couldn't delete it, so the reply asked a person to.
4. Take 4 is the one kept. Its recording stops as the mass-properties panel opens, because a fixed 4 s wait read
   an empty field; the script now polls.

The recorder, overlay and rig are in
[`onshape/record/`](https://github.com/vertical-cloud-lab/byu-vcl/tree/51127b5/ot2-overhead-camera/lid-mount/onshape/record)
with a [README](https://github.com/vertical-cloud-lab/byu-vcl/blob/51127b5/ot2-overhead-camera/lid-mount/onshape/record/README.md).

**Bambu Studio prints.** The request was
([2026-09-27](https://github.com/vertical-cloud-lab/byu-vcl/pull/234#issuecomment-5852944268)):

> @claude you should have the bambu login credentials available to you now. Download bambu studio, start the print, and make a full screen recording of the process and upload it to BYU VCL youtube and include the link here, as well as the link to this github comment in the youtube video description.

Two days later, mid-print, Sterling left a standing rule
([2026-09-29 19:20](https://github.com/vertical-cloud-lab/byu-vcl/pull/234#issuecomment-5897039962)):

> Quick note to Claude for future sessions: ensure you're doing screen recordings, uploading those to YouTube, copying the link back here, and committing the bambu lab 3mf files or whatever other files are necessary to reproduce the print. If it matters, also save metadata for it.

The recordings that followed:
- **[M6w4-SVw9tg](https://www.youtube.com/watch?v=M6w4-SVw9tg)** (18:19). The note "came in mid-print, so the
  login, slicing and Send weren't recorded", and the description says so. People who walked past the printer
  are blurred. ([comment](https://github.com/vertical-cloud-lab/byu-vcl/pull/234#issuecomment-5896153934))
- **[inpbxJkVpe8](https://www.youtube.com/watch?v=inpbxJkVpe8)** (5:12). It shows setup, slice and Send at 2×,
  then the printer camera as a timelapse. The login is cut, "because the account's e-mail address was on
  screen". ([comment](https://github.com/vertical-cloud-lab/byu-vcl/pull/234#issuecomment-5959050288))
- **[nrGHKqr7TO0](https://www.youtube.com/watch?v=nrGHKqr7TO0)** (10:48). The login and the Device page's Update
  tab (serial numbers) are cut. "A gap, my mistake: the sped-up part ends at layer 22, so the last six boss
  layers (about 50 s) aren't in it." ([comment](https://github.com/vertical-cloud-lab/byu-vcl/pull/234#issuecomment-6067531078))

## 4. Failure modes

| What went wrong | Where | Fix |
|---|---|---|
| YouTube refused the runner ("Sign in to confirm you’re not a bot") | PR 174, runs 1 and 2 | SSH SOCKS tunnel through a machine on a campus network; `pproxy` as an HTTP front for tools that need one |
| yt-dlp's time-range download of an 8 h broadcast: HTTP 403 from ffmpeg | PR 174, run 1 | Read the DASH `sidx` index and fetch only the fragments in the window, through the proxy (`dash_window()`) |
| Phone text too small on a slide | PR 174, run 1 → correction | Whole phone for 1.4 s, then zoom to a 16:9 crop that fills the frame (1.78×) |
| A request edited after the run started (sound at 1×) was never seen | PR 174, run 1 | Re-read the triggering comment before finishing; ask about audio before cutting it |
| Asked to upload, but the repo had no YouTube credential | PR 174, run 2 | Set up a token first (this repo: `youtube/yt_service.py`); say plainly that the upload didn't happen |
| `ValueError: assignment destination is read-only` | PR 174, run 2 | Copy with `np.array()` before drawing into a frame from Pillow |
| Sources re-downloaded every run (gitignored) | PR 174, run 2 | Fetch only the windows needed; record the windows and offsets in the script |
| No footage of the request itself | Teaser | Start the screen recording before posting the request |
| Inset covers the last lines of text | PR 174, run 2 | Move it (`pip="tr"`) or drop it (`pip=None`) for that beat |
| `Bad credentials` from GitHub 66 min into a 67 min run | PR 174, run 1 | Push and post before minute 50 (see CLAUDE.md) |
| Overlay vanished after a full page load; no pointer or captions | byu-vcl 234, take 3 | Make the overlay survive page loads; check one frame of the recording before uploading |
| A bad take can't be deleted with an upload-only token | byu-vcl 234, take 3 | Verify before upload; a person deletes in YouTube Studio |
| Login, e-mail or serial numbers on screen; people on a printer camera | byu-vcl 234, prints | Cut those spans; blur people |
| Sped-up part ended before the print did | byu-vcl 234, deck print | Check the last frame of each sped-up part against the end state |
