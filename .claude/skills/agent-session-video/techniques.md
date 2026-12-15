# Techniques: sync, edit list, legibility, download, recording

Contents: [Sync](#sync) · [The edit list](#the-edit-list) · [Layouts and legible text](#layouts-and-legible-text) ·
[Fetching a window of a long stream](#fetching-a-window-of-a-long-stream) · [Encoding and previews](#encoding-and-previews) ·
[Recording the agent's own screen](#recording-the-agents-own-screen) · [Privacy](#privacy)

Everything here ran in [`scripts/make_slide_video.py`](scripts/make_slide_video.py) (powder-doser PR 174, `ed26df4`)
or byu-vcl's [`onshape/record/`](https://github.com/vertical-cloud-lab/byu-vcl/tree/51127b5/ot2-overhead-camera/lid-mount/onshape/record),
unless it is marked **untested**.

## Sync

Give every source one offset to the wall clock, `wall = t0 + t`. In the script, that is `SOURCES[...]["t0"]`.
Every edit entry is then a wall-clock window, and each panel seeks to `window_start - t0` in its own file. Write
the method used for each offset as a comment next to it.

| Source | Method | Precision on record |
|---|---|---|
| Livestream with a burned-in clock | Step through frames until the clock changes (`14-30-00` at t = 739.2 s of the fetched window). It turned at .2 s past every second | One frame |
| Phone screen recording | The frame where the status-bar clock changes (2:59 → 3:00 at t = 58.43 s) | About a second, assuming the phone and the camera agree; both are network-synced. At ×4–×30 that is under a frame or two of output |
| Fixed bench camera, no clock | Cross-correlate frame-to-frame motion (90 × 160 px frames at 4 fps, so 0.25 s lag steps) against the livestream over 40 min of overlap (14:14–14:54) | One clear peak, r = 0.43. The best lag more than 5 s away scored 0.18. Both cameras see the cartridge fitted at the same instant |

Always report the runner-up with the peak. A peak with no clear runner-up gap is not a sync. The post-mortem
skill used the same check on another pair of videos (r = 0.76 against 0.18; see
[`../instrument-run-postmortem/`](../instrument-run-postmortem/SKILL.md)).

A YouTube live broadcast's archive starts at its own t = 0. A window fetched from inside it starts wherever the
first fragment does (4596.3 s here). The teaser converted the offset back to broadcast time (5335.5 s), so keep
track of which zero an offset uses.

## The edit list

The edit is an `EDL` list at the top of the script. Each entry has these fields:

| Field | Meaning |
|---|---|
| `start`, `end` | Wall-clock window, `HH:MM:SS` in the lab's time zone |
| `speed` | Playback speed. Output frames = (end − start) / speed × 30 |
| `left` | `"phone-full"`, `"phone"` (bench camera in the square) or `"screen"` (the phone's screen recording) |
| `zoom_in` | Seconds to animate from the whole frame to the crop |
| `intro` | Seconds to show the whole phone, pillarboxed, before zooming |
| `whole` | Keep the whole phone for the entire entry |
| `y0`, `y1` | Top row of the 16:9 crop in the recording; `y1` pans to another row by the end |
| `pip` | `"br"`, `"bl"`, `"tr"`, `"tl"` or `None`: where the livestream inset goes, or none |
| `fade_in` | 8-frame (0.27 s) crossfade from the previous entry, for cuts forward in time |
| `fade_out` | Seconds to fade to black at the end |

`render` writes `edl.json`, which records where each entry landed in the output (`out_start`, `out_end`). The
storyboard reads it. To re-cut, change the list and render again. Nothing is done by hand in an editor, so the
cut can be rebuilt and reviewed in a diff.

In PR 174 the beats ran 2 to 8.4 s, with the speed set so each window fits. The cartridge being filled ran at
×100 and the typed follow-up at ×30, while the plan and the report ran slowly enough (×10, ×5) to read. About
1.5 h of wall clock went into 47 s.

## Layouts and legible text

- **Two panels (loading):** the bench camera in a 1080 × 1080 square on the left, a 6 px gap, and the livestream
  on the right at 834 × 1080. The livestream is cropped to 696 × 900 below its burned-in clock (rows 0–78), so
  the clock doesn't show.
- **One panel (dosing):** the phone's 1080 × 2424 recording. First the whole phone is shown, pillarboxed, 481 px
  wide. Then a 1080 × 607.5 crop (exactly 16:9) is scaled to 1920 × 1080, which is 1.78× the size the first cut
  showed it at. The zoom eases (smoothstep) and keeps the crop fitted to the frame height throughout.
- **Inset:** the livestream at 300 px tall with a 3 px light border, 24 px from the corner. The `×N` label moves to
  the other corner when the inset is bottom right.
- **When to stay zoomed out:** a beat where the phone plays the portrait livestream stays whole, because a 16:9
  slice of it "would show nothing recognisable".
- **Speed label:** DejaVu Sans Bold 34 px, white at 200/255 alpha with a soft shadow, faded in and out over 6
  frames. It isn't drawn at 1×.

For a slide, check legibility at the size it will be shown: a 1920 px wide frame on a projector. In PR 174 the
first cut's text was "too small to read", and the fix had to be requested.

## Fetching a window of a long stream

- YouTube refuses cloud runners ("Sign in to confirm you’re not a bot"). Fetch through a machine on a campus or
  home network: `ssh -D 1080 -N <user>@<host>`. yt-dlp takes `--proxy socks5h://127.0.0.1:1080` directly. For
  tools that only speak HTTP proxies, put `pproxy -l http://127.0.0.1:8118 -r socks5://127.0.0.1:1080` in front.
  The relay machine only forwards traffic, and nothing is installed on it.
- Cap the rate (`yt-dlp -r 2M`; the script's own cap is 3 MB/s). The runs used 1.5–3 MB/s.
- **For a long broadcast, don't use yt-dlp's time ranges.** In run 1 it handed the URL to ffmpeg, which got HTTP
  403. `dash_window()` does this instead:
  1. Asks yt-dlp for the format's URL (`-g`), through the proxy.
  2. Reads the first 400 kB, then walks the boxes to find `moov` (the init segment) and `sidx` (the fragment
     index).
  3. Selects the fragments that overlap the window.
  4. Fetches them as 1 MiB `Range` requests on 4 threads, through the proxy, with retries.
  5. Writes init + fragments as a fragmented MP4 and remuxes it with `ffmpeg -c copy -movflags +faststart`.

  For a 1 h 47 min window of an 8 h broadcast, that was 201 MB of 720p.
- Keep downloads out of git (`sources/` was gitignored), and expect to fetch again on the next run, since each
  run starts on a fresh runner.

## Encoding and previews

- Frames are read with one ffmpeg process per source and entry, using `-ss <t> -t <dur>`, a filter of
  `setpts=(PTS-STARTPTS)/<speed>,fps=30`, and raw `rgb24` on stdout. They are composed in numpy and Pillow, then
  piped to one encoder: `libx264 -preset slow -crf 20 -pix_fmt yuv420p -movflags +faststart`, 30 fps, no audio.
- `np.asarray(pil_image)` is read-only. Use `np.array()` before drawing into it.
- `storyboard` saves one frame per entry, at 55 % of the way through it, labelled with output time, wall clock
  and speed. `contact` saves a frame every 2 s. Look at both before posting, and post both.
- For a web page, the teaser encoded at 1280 px wide, and a separate script made the README GIF from it.

**Untested here:** keeping the original audio for a 1× beat. PR 174 has no audio track, and the request for the
machine's sound at 1× was never acted on. If a source has an audio track, cut the same window's audio and mux it
with `-c:a aac`. Only a 1× beat keeps its pitch without `atempo`.

## Recording the agent's own screen

From byu-vcl's [`record_ui_build.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/51127b5/ot2-overhead-camera/lid-mount/onshape/record/record_ui_build.py)
and [`rig.sh`](https://github.com/vertical-cloud-lab/byu-vcl/blob/51127b5/ot2-overhead-camera/lid-mount/onshape/record/rig.sh):

```bash
Xvfb :99 -screen 0 1920x1080x24 -nolisten tcp &   # rig.sh start, which also opens Chrome with DevTools on 127.0.0.1:9222
# sign in first, then start recording (the script's defaults: 15 fps, 1920x1080):
ffmpeg -hide_banner -loglevel error -y -f x11grab -draw_mouse 0 -framerate 15 -video_size 1920x1080 -i :99 \
       -c:v libx264 -preset ultrafast -crf 16 -pix_fmt yuv420p raw.mkv
# stop by writing "q" to ffmpeg's stdin, so the file is finalised
```

Both lines are the scripts' own, with their defaults filled in.

- **The pointer.** Playwright's input goes through DevTools, so the X cursor never moves, hence `-draw_mouse 0`
  and a page overlay ([`overlay.js`](https://github.com/vertical-cloud-lab/byu-vcl/blob/51127b5/ot2-overhead-camera/lid-mount/onshape/record/overlay.js)).
  It draws a pointer, click ripples, key badges and a caption for each step. Every element is
  `pointer-events: none` and every listener is passive, so the app gets the same input either way.
- **The timeline.** The recorder notes the time of each caption. The first caption of each feature becomes a
  chapter, each at least 10 s long.
- **The final file.** A title card is made with `ffmpeg -f lavfi` and `drawtext`, and joined to the recording at
  `-preset medium -crf 21`. It is uploaded only if the result checks out; for the lid mount, that meant the volume
  within 1 mm³ of the CAD.
- **For long jobs** like a print, one recording showed Studio's setup, slice and Send at 2×, the wait as a
  timelapse of the printer camera, then Studio's Device page at the end, with a chapter for each part.

## Privacy

- Don't let a login on screen: sign in before recording, or cut that span. The Bambu login showed the account's
  e-mail, and Studio's Update tab showed serial numbers; both were cut.
- Blur people who pass a camera. A printer camera sees the room whenever the gantry is up.
- In a public repo, name relay machines and cameras generically. This copy of the script does.
- Put the link to the requesting comment in the video's description. In GitHub Actions, this repo's
  `youtube/yt_service.py` adds it.
