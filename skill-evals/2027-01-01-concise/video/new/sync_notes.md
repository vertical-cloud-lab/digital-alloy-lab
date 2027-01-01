# How the clocks were lined up

Reference clock: the MacBook's clock in EST (UTC−5 on 2026-11-19; US daylight time ended Nov 1). The Codex
session file's timestamps are UTC from that clock (18:59:02.4Z is 13:59:02.4 EST). The OBS recording shows the
same clock in the menu bar, in 12-hour format. Each source gets one offset per continuous piece, `clock = t0 + t`.
`python3 -I sync_check.py hardness_clip` recomputes everything below from your files (output at the end).

| Source | Offset | First anchor | Second, independent anchor | Uncertainty |
|---|---|---|---|---|
| Tester log (HVLink) | clock = log + 126.33 s | 17 hvlab/curl calls. Each call's start and end in the session bracket the API line it produced in the log. All 17 fit 126.05–126.60 s, from 13:59 to 14:17, so there's no drift | The `instrument_time` in each hvlab reply: reply time − instrument_time bounds the offset from above, at ≤ 126.60 s. The iPhone's own clock agrees (phone row) | ±0.28 s |
| Screen, t < 205.000 s | 13:58:40.60 + t | Menu-bar clock ticks at t = 0.4, 60.4, 120.4, 204.4 s (first frame showing each reading) | The 401 reply and the plan message appear on screen 0.10 s after their session timestamps | ±0.1 s |
| Screen, t ≥ 205.000 s | 14:01:47.40 + t | 8 menu-bar ticks, t = 205.6–1402.6 s, all agreeing | 8 Codex events (user line, run start, P09 flag, curl output, P09 message, queue insert, P09b status, summary) appear 0.10 s after their session timestamps | ±0.1 s |
| Phone | 14:07:41.02 + t | HVLink status-bar clock in the frame, which is the **tester's** clock. 5 ticks put t = 0 at tester 14:05:34.69 (spread 0.02 s); adding 126.33 s gives the Mac clock | The stage's move to P09b starts 0.02 s after its STAGE line. Motion energy against the motion the log predicts: best r = 0.77 at −0.19 s from the clock value; next best 0.64, at +26.3 s (one indent cycle). The iPhone's creation_time, 14:07:41 EST (network-set clock, whole seconds), agrees | ±0.3 s against the Mac clock, ±0.03 s against the log |

## What moved

- **The OBS pause.** The last frame before the pause (t = 204.983 s) reads 2:02:05 PM; the next (t = 205.000 s)
  reads 2:05:12 PM. Nothing from 14:02:05.6 to 14:05:12.4 (186.8 s) is in the file, so frames after the pause
  sit 186.8 s later on the clock than their position in the file suggests.
- **The tester PC clock is 2 min 6.3 s slow.** That PC isn't on the network. Its slowness shows both in the
  exported log and in the HVLink status-bar clock filmed by the phone.
- **Display lags** (real, not sync errors). Codex output appears on screen 0.10 s after its session timestamp.
  HVLink's point list redraws 0.16–0.21 s after the log line (P09 turns red +0.19 s, P09b row +0.16 s, 71.6 +0.21 s).
  The physical stage move is +0.02 s.
- **A fourth check that uses no log timestamps.** The P09b row appears on the phone at t = 159.222 s, and it is
  caused by Codex's queue-insert call (14:10:19.60–14:10:20.30). That puts phone t = 0 at or after 14:07:40.4,
  which is consistent.

## Your first idea against these offsets

| Source | First idea | Derived | Error |
|---|---|---|---|
| Screen, before the pause | 13:58:40 (file name) | 13:58:40.60 | 0.6 s |
| Screen, after the pause | 13:58:40 (file name) | 14:01:47.40 | 187.4 s (3 min 7 s) |
| Phone | 14:07:41 (creation_time) | 14:07:41.02 | 0.02 s |
| Tester log | log time = clock time | log + 126.33 s | 2 min 6 s |

An offset error of e seconds shows as e/speed on screen. The ±0.3 s between the Codex panel and the tester
(phone and log) is up to 9 frames at 1×. The log strip and the phone are both anchored on the tester clock,
so they agree to about a frame.

## Where each beat's events land (output time)

| Event | Source time | Clip time |
|---|---|---|
| ERROR P09 FAILED in the strip | log 14:07:34.70 → 14:09:41.03 | 20.03 s |
| P09 row turns red on the phone | phone 120.202 s | 20.22 s |
| Codex shows the P09 flag | screen 480.6 s | 27.00 s |
| QUEUE P09b inserted in the strip | log 14:08:13.75 → 14:10:20.08 | 39.08 s |
| P09b row appears on the phone | phone 159.222 s | 39.24 s |
| Codex shows the queue-insert output | screen 513.0 s | 39.40 s |
| STAGE P09b move in the strip / on the phone | log 14:08:27.40 / phone 172.730 s | 45.53 s / 45.55 s |
| MEASURE P09b 71.6 in the strip / on the phone | log 14:08:55.80 / phone 201.318 s | 73.93 s / 74.14 s |
| Codex: "P09b measured cleanly: 71.6" | screen 562.6 s | 78.30 s |

## Output of sync_check.py

```
1. Tester clock. Each hvlab/curl call [start, end] on the reference clock against the
   API line it caused in the tester log; the offset ref - tester lies in [lo, hi].
   13:59:30.10-31.00  python -m hvlab status                       | log 13:57:24.10 request without token rejected (401) f -> [ 126.00,  126.90]
   14:05:21.40-22.10  python -m hvlab status                       | log 14:03:15.40 token accepted for client (hvlab/0.4.2 -> [ 126.00,  126.70]
   14:05:38.90-40.10  python -m hvlab run start --plan plan.json   | log 14:03:33.00 POST /api/v1/runs (plan FSW-6061-07_ro -> [ 125.90,  127.10]
   14:06:31.20-31.80  python -m hvlab run status R-1119-03         | log 14:04:25.15 GET /api/v1/runs/R-1119-03             -> [ 126.05,  126.65]
   14:07:16.50-17.10  python -m hvlab run status R-1119-03         | log 14:05:10.45 GET /api/v1/runs/R-1119-03             -> [ 126.05,  126.65]
   14:08:02.00-02.60  python -m hvlab run status R-1119-03         | log 14:05:55.95 GET /api/v1/runs/R-1119-03             -> [ 126.05,  126.65]
   14:08:47.40-48.00  python -m hvlab run status R-1119-03         | log 14:06:41.35 GET /api/v1/runs/R-1119-03             -> [ 126.05,  126.65]
   14:09:47.30-47.90  python -m hvlab run status R-1119-03         | log 14:07:41.25 GET /api/v1/runs/R-1119-03             -> [ 126.05,  126.65]
   14:09:53.10-53.90  curl -sv -H "Authorization: Bearer $(cat ~/. | log 14:07:47.10 GET /api/v1/runs/R-1119-03/points/P09/ -> [ 126.00,  126.80]
   14:10:19.60-20.30  python -m hvlab queue insert R-1119-03 --aft | log 14:08:13.70 POST /api/v1/runs/R-1119-03/queue (P09 -> [ 125.90,  126.60]
   14:11:05.60-06.20  python -m hvlab run status R-1119-03         | log 14:08:59.55 GET /api/v1/runs/R-1119-03             -> [ 126.05,  126.65]
   14:12:20.00-20.60  python -m hvlab run status R-1119-03         | log 14:10:13.95 GET /api/v1/runs/R-1119-03             -> [ 126.05,  126.65]
   14:13:35.10-35.70  python -m hvlab run status R-1119-03         | log 14:11:29.05 GET /api/v1/runs/R-1119-03             -> [ 126.05,  126.65]
   14:14:50.30-50.90  python -m hvlab run status R-1119-03         | log 14:12:44.25 GET /api/v1/runs/R-1119-03             -> [ 126.05,  126.65]
   14:16:05.20-05.80  python -m hvlab run status R-1119-03         | log 14:13:59.15 GET /api/v1/runs/R-1119-03             -> [ 126.05,  126.65]
   14:17:20.40-21.00  python -m hvlab run status R-1119-03         | log 14:15:14.35 GET /api/v1/runs/R-1119-03             -> [ 126.05,  126.65]
   14:17:27.00-28.10  python -m hvlab run results R-1119-03 --csv  | log 14:15:21.10 GET /api/v1/runs/R-1119-03/results     -> [ 125.90,  127.00]
   intersection of all calls: [126.05, 126.60] s -> ref = tester + 126.33 s (+/- 0.28)
   second anchor, instrument_time (tester clock, whole s) in each hvlab reply; reply
   time - instrument_time is an upper bound on the offset: 127.1, 127.1, 126.8, 127.1, 126.6, 127.0, 126.9, 127.3, 127.2, 126.6, 126.7, 126.9, 126.8, 127.0  -> offset <= 126.60

2. Screen recording (OBS). Menu-bar clock, first frame showing each reading:
   t =    0.400   1:58:41 PM  ->  ref at t=0: 13:58:40.60
   t =   60.400   1:59:41 PM  ->  ref at t=0: 13:58:40.60
   t =  120.400   2:00:41 PM  ->  ref at t=0: 13:58:40.60
   t =  204.400   2:02:05 PM  ->  ref at t=0: 13:58:40.60
   t =  205.600   2:05:13 PM  ->  ref at t=0: 14:01:47.40
   t =  300.600   2:06:48 PM  ->  ref at t=0: 14:01:47.40
   t =  400.600   2:08:28 PM  ->  ref at t=0: 14:01:47.40
   t =  480.600   2:09:48 PM  ->  ref at t=0: 14:01:47.40
   t =  560.600   2:11:08 PM  ->  ref at t=0: 14:01:47.40
   t =  700.600   2:13:28 PM  ->  ref at t=0: 14:01:47.40
   t = 1000.600   2:18:28 PM  ->  ref at t=0: 14:01:47.40
   t = 1402.600   2:25:10 PM  ->  ref at t=0: 14:01:47.40
   piece A (t < 205.000): ref = 13:58:40.60 + t   (4 reads)
   piece B (t >= 205.000): ref = 14:01:47.40 + t   (8 reads)
   OBS pause: 14:02:05.60 to 14:05:12.40 (186.8 s not recorded)
   second anchor, Codex events on screen vs their session timestamps:
   t =   50.500 401            screen says 13:59:31.10, session 13:59:31.00: lag +0.10 s
   t =  152.200 plan message (25 screen says 14:01:12.80, session 14:01:12.70: lag +0.10 s
   t =  208.600 user line      screen says 14:05:16.00, session 14:05:15.90: lag +0.10 s
   t =  232.800 run start      screen says 14:05:40.20, session 14:05:40.10: lag +0.10 s
   t =  480.600 flags          screen says 14:09:48.00, session 14:09:47.90: lag +0.10 s
   t =  486.600 curl -sv       screen says 14:09:54.00, session 14:09:53.90: lag +0.10 s
   t =  510.500 message 'P09   screen says 14:10:17.90, session 14:10:17.80: lag +0.10 s
   t =  513.000 queue insert   screen says 14:10:20.40, session 14:10:20.30: lag +0.10 s
   t =  558.900 last P09b      screen says 14:11:06.30, session 14:11:06.20: lag +0.10 s
   t = 1012.900 final summary  screen says 14:18:40.30, session 14:18:40.20: lag +0.10 s

3. Phone (IMG_4472.MOV). HVLink status-bar clock (the TESTER's clock) ticks:
   t =    5.316  14:05:40  ->  tester clock at t=0: 14:05:34.68
   t =   65.300  14:06:40  ->  tester clock at t=0: 14:05:34.70
   t =  125.318  14:07:40  ->  tester clock at t=0: 14:05:34.68
   t =  185.302  14:08:40  ->  tester clock at t=0: 14:05:34.70
   t =  245.319  14:09:40  ->  tester clock at t=0: 14:05:34.68
   tester clock at phone t=0: 14:05:34.69 (spread 0.019 s, no drift over 245 s)
   second anchor, events on the phone vs the log line that caused them:
   t =  120.202 P09 row turns red    log 14:07:34.70: appears +0.19 s after the log line
   t =  159.222 new row P09b         log 14:08:13.75: appears +0.16 s after the log line
   t =  172.730 long diagonal move   log 14:08:27.40: appears +0.02 s after the log line
   t =  201.318 P09b shows 71.6      log 14:08:55.80: appears +0.21 s after the log line
   phone t=0 on the reference clock: 14:05:34.69 + 126.33 = 14:07:41.01
   third anchor, the iPhone's own creation_time: 2026-11-19T19:07:41Z = 14:07:41 EST
   fourth anchor, P09b row on the phone at t = 159.222 is caused by the agent's queue call [14:10:19.60, 14:10:20.30]: phone t0 >= 14:07:40.38

4. Phone motion vs the log (no clock used):
   best lag: phone t=0 at tester 14:05:34.50, r = 0.767
   best lag at least 5 s away: tester 14:06:00.80 (+26.3 s), r = 0.639
   vs the status-bar clock: -0.19 s
```
