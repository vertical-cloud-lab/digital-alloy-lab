# Worked example: a powder dose filmed three ways, cut for a slide

Contents: [The session](#the-session) · [Sources and sync](#sources-and-sync) · [The edit](#the-edit) · [The teaser](#the-teaser-re-cut) · [The agent's own screen](#the-agents-own-screen) · [What went wrong](#what-went-wrong)

`scripts/make_slide_video.py` made this video; it holds the offsets and beats below. Clock times are local.

## The session

In a [pull-request thread](https://github.com/vertical-cloud-lab/powder-doser/pull/166) the agent was asked to dose
8 g of freshly atomized Al 4047 powder with the lab's powder doser, while a researcher followed the run on a phone.
The first pass stopped at 3.49 g on a firmware memory error, the second added 4.19 g before larger particles clogged
the tube, and after a follow-up typed on the phone the agent added a bulk-only mode and topped up to 8.001 g. The
[brief for the video](https://github.com/vertical-cloud-lab/powder-doser/pull/166#issuecomment-5976688606): 30–60 s
for a full-screen 16:9 slide; the bench footage whole for 2 s, then square, with the livestream synced beside it; the
phone's screen recording to show the interaction; a small `×N` in a corner on sped-up parts; no other text.

## Sources and sync

| Source | Its clock | Offset from |
|---|---|---|
| Balance livestream, 720 × 1280 portrait, an 8 h broadcast | Burned into the picture | The frame where it turns 14:30:00, 739.2 s into the fetched window: one frame |
| Phone camera on the bench, 1080 × 1920, the loading only | None | Motion cross-correlation with the livestream at 4 fps: r = 0.43, against 0.18 for the best lag more than 5 s away; both show the cartridge fitted at the same instant |
| Phone screen recording, 1080 × 2424 | Status bar, minutes only | The minute ticks 2:59 → 3:00 at t = 58.43 s: about 1 s, if the phone's clock and the camera's (both network-synced) agree |

## The edit

Loading: two panels, the bench camera in a square and the livestream beside it. Dosing: the screen recording fills
the frame, with the livestream as an inset. About 1.5 h went into 47.2 s (1920 × 1080, 30 fps, H.264, no audio,
18.5 MB), which rendered on CPU in under 3 min.

| Out (s) | Clock | Speed | Main panel |
|---|---|---|---|
| 0–2 | 14:25:21 | ×10 | The whole bench, pillarboxed |
| 2–8.5 | 14:25:41 | ×100 | Zoom into the square; the cartridge is filled |
| 8.5–13.5 | 14:36:31 | ×12 | The cartridge is fitted to the doser |
| 13.5–17.9 | 14:40:36 | ×20 | Last checks |
| 17.9–22.9 | 14:59:03 | ×8 | The whole phone, then the agent's checklist while the powder pours |
| 22.9–27.9 | 15:00:58 | ×4 | The whole phone, playing the livestream back to the last pour |
| 27.9–32.8 | 15:29:52 | ×30 | Typing the follow-up about the clog |
| 32.8–41.2 | 15:50:18 | ×10 | The agent's plan for a bulk-only top-up |
| 41.2–47.2 | 15:57:10 | ×5 | The dose trace in the agent's report; fade out |

The first cut showed the screen recording at its own scale in the square, and its text was too small to read on a
slide. The re-cut shows the whole phone for 1.4 s, then zooms over 1 s into a full-width 16:9 crop that fills the
frame: 1.78× the first cut's text. The inset then covered the ends of the last two or three lines in two beats, and
the agent offered to move it (`pip="tr"`) or drop it (`pip=None`).
See the [pull request](https://github.com/vertical-cloud-lab/powder-doser/pull/174), its [storyboard](https://github.com/vertical-cloud-lab/powder-doser/blob/ed26df4/docs/videos/2026-09-30-al4047-claude-dose/storyboard.jpg) and [edit list as rendered](https://github.com/vertical-cloud-lab/powder-doser/blob/ed26df4/docs/videos/2026-09-30-al4047-claude-dose/edl.json), and the dose in a conference talk [from 15:28](https://youtu.be/eUNQRj4TdqA?t=928).

## The teaser re-cut

For the project page, [a second script](https://github.com/vertical-cloud-lab/powder-doser/blob/8fc099f/docs/static/make_teaser.py)
re-cut the same recordings with the same offsets, the livestream's anchor counted from the broadcast's start (14:30:00
at 5335.5 s, not 739.2 s into the window). The livestream stays a full right-hand panel, so the dose shows; the teaser
is 1280 px wide and 28.7 s long ("81 minutes in 29 s"), with two screen beats the slide skipped: the @-mention typed
with the site's suggestions (×5) and the page where a run is canceled (×30). Its notes record a gap: the bench camera
stopped at 14:42:05 and the screen recording started at 14:59:01, so no footage shows the request, sent at 14:47:44.

## The agent's own screen

In another thread the agent recorded its virtual display while it built a part in Onshape and later sent prints from
Bambu Studio ([thread](https://github.com/vertical-cloud-lab/byu-vcl/pull/234#issuecomment-5842335279)). The CAD video
kept (about 7.5 min, real time, uncut, chapters from its captions) was the fourth take. The first lost two mirror
picks, because a pick took over a second to reach the dialog from the cloud machine; the second built the right part
but failed a volume check (0.01 mm³) tighter than the CAD program's own noise; the third went out with no pointer or
captions, since the overlay, injected as an init script, threw before the page had any elements, and its description
claimed the overlay anyway. The fourth stops as the mass-properties panel opens, because a fixed 4 s wait read an
empty field. The print videos cut the login (the account's e-mail showed) and the device page's update tab (serial
numbers), and blur people passing the printer camera; one began mid-print and says so in its description, and in
another the sped-up part ends at layer 22 of 28.

## What went wrong

| What went wrong | General fix |
|---|---|
| The phone's text was too small on a slide | The whole phone briefly, then a full-width 16:9 crop |
| The request was edited a minute after the run started, to ask for the machine's "singing" at 1× with sound; the run never saw the edit, and the video went out silent | Re-read the request before delivering; ask about sound before dropping it |
| No footage of the request itself: the bench camera stopped early and the screen recording started late | Start every recording before the request is sent, and stop it after the last reply |
| Recordings that stopped before the end: a fixed wait; a sped-up part that ends at layer 22 of 28 | Wait on state, not time; check each part's last frame against the end state |
| A take went out without its overlay, and the upload-only credential couldn't delete it | Look at a frame of the recording before publishing |
| An upload was asked for, but no upload credential was set up | Set it up before the session; say plainly that the upload didn't happen |
