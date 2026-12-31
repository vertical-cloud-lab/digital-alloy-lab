---
name: agent-session-video
description: Edits real recordings of an agent session into one synchronized video for a talk or project page, such as a phone or desktop screen recording of the chat or thread cut together with camera footage or a livestream of the instrument it was driving, or the agent's own recording of a GUI it operated. Plans what to record so the sources can be lined up, puts every source on one reference clock with checked offsets, writes the edit as a list of clock-time windows and speeds, keeps text readable at slide size, and cuts private details. Use when combining or syncing screen recordings, camera footage, livestreams and logs from a session, or planning such a recording. Not for animating a thread without footage, rendering CAD or simulation animations, or reading footage for a post-mortem.
---

# Videos of an agent session from real recordings

A session video is convincing when the audience can see that the request, the agent's replies and the
machine's motion really happened together. Two things break that: sources that are a few seconds out of step
(a reply appears before the machine moves, or after), and time compressed without saying so. So put every
source on one clock that you can defend, keep the cut as an edit list in that clock, and show the speed
whenever it isn't real time.

The method comes from a few videos made in one lab ([example.md](example.md)); the sync checks were also used
in an instrument post-mortem. Treat the numbers in it as one example.

## Workflow

```
- [ ] 1. (Before the session, if you can) record so the sources can be synced
- [ ] 2. Inventory: each source, its clock, its frame rate, what's private in it
- [ ] 3. One reference clock; an offset per source from two independent anchors
- [ ] 4. The beats, then an edit list of clock-time windows and speeds
- [ ] 5. Layout and readable text at the size it will be shown
- [ ] 6. Privacy cuts
- [ ] 7. Render a storyboard first, check it at the sync points, then render
- [ ] 8. Re-read the request before delivering
```

### 1. Record so the sources can be synced

- Start every recording before the request is sent and stop it after the last reply; missing the request
  can't be fixed in the edit.
- Give every source a clock in the picture: the instrument PC's clock on screen, a clock overlay with seconds
  in the screen recorder, an NTP-synced phone clock shown to cameras that have none. Show one sync event to all
  cameras at the start and again at the end (a clap with a clock in view), so you can measure drift as well as
  offset.
- Log which device clocks are NTP-synced and which are set by hand. Record at a constant frame rate where the
  recorder allows it.
- Sign in before recording starts, turn notifications off, and use a browser profile without personal accounts.
- Copy raw files off the devices the same day to storage that outlives them, with checksums; never edit the
  originals. Make a short test recording first and check that it lines up.

### 2. Inventory the sources

For each file: what it shows, its own clock (burned-in, status bar, none), whether that clock is synced, frame
rate (variable or constant), duration, and anything private on screen. Don't trust file metadata times
(`creation_time` can be the start, the end or the export time) unless an anchor confirms them.

### 3. One reference clock

Pick the most trustworthy clock (an NTP-synced log, server timestamps) as the reference, and give every other
source one offset: `reference time = t0 + t` in that file. Derive each offset from an event visible in the
source and timed in the reference (a message appearing, a motor starting, a status-bar minute ticking over),
then **confirm it with a second, independent anchor** before using it. For a camera with no clock,
cross-correlate its motion against the expected motion from a log or another camera; accept the lag only if
one peak clearly beats the next-best lag several seconds away, and report both values. Over long recordings,
use a start and an end anchor and correct the drift. Write each offset, its method and its uncertainty next
to it in the edit script. Convert every time zone explicitly. (In the example, only one source had a second
check, and the log-based cross-correlation was never run there; it is the same arithmetic.)

### 4. Beats and the edit list

Choose the beats first: the request, the agent starting, the machine responding, any correction a person typed
mid-run (keep these; they show the human in the loop), and the result. Then write the edit as a list, one
entry per beat: reference-clock start and end, playback speed, layout and crop. Every panel plays the same
window, so the sources stay in step. Re-cutting means editing the list, not dragging clips. Set speeds so the
text a viewer must read stays on screen long enough, and show the speed (`×8`) whenever it isn't 1×.

### 5. Readable text

Size text for where it will be shown: for a full-screen 1080p slide, about 48 px is the smallest that reads
from the back of a room. A portrait phone recording shrunk to fit a 16:9 frame is unreadable; show the whole
phone briefly, then zoom into a 16:9 crop of the part that matters. Keep the instrument on screen (side panel
or inset) so the audience never loses the machine.

### 6. Privacy

Cut or blur sign-in pages, e-mail addresses, notifications, serial numbers, private links, and people who did
not agree to be filmed. Scrub the whole timeline for them, not just the beats you planned.

### 7. Check, then render

Render a storyboard (one frame per edit entry) and frames at each sync anchor, and look at them: does the
reply appear when the machine moves? Then a contact sheet of the full render. Report the beat table (output
time, reference time, speed, what each panel shows) and how each source was synced. Check the video before
uploading it anywhere: an upload-only credential can't delete a bad take.

### 8. Re-read the request

Requests get edited after work starts (in the example, a request for sound was added a minute after the run
began, and the video went out silent). Check the latest version before delivering.

## Reference files (optional)

| File | Use it for |
|---|---|
| [techniques.md](techniques.md) | Sync methods and their precision, edit-list fields, zoom arithmetic, ffmpeg settings, storyboards, recording a virtual display, windowed downloads of long streams |
| [example.md](example.md) | One worked video: a phone recording of a thread cut with a balance livestream and a bench camera |
| [scripts/make_slide_video.py](scripts/make_slide_video.py) | The script that made the example: sources with offsets, an edit list, and `download`, `render`, `storyboard`, `contact`, `upload` commands |
