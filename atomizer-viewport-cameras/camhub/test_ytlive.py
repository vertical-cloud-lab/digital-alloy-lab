#!/usr/bin/env python3
"""Tests for ytlive.py and ytstream.py's broadcast handling, off the Pi: a fake YouTube and a fake Lambda on
127.0.0.1, so the real HTTP fetches, page parsing and decisions all run. No camera, no ffmpeg, no face models.

    python3 test_ytlive.py           # ytlive.py alone needs only the standard library
                                     # the ytstream.py cases also need numpy, OpenCV and requests

The pages are cut down from what YouTube served the panel Pi on 25 December 2026 for an unlisted live broadcast,
an unlisted one that had ended, a video ID that doesn't exist, and what it served a GitHub runner (a bot check).
"""
import gzip
import json
import os
import sys
import tempfile
import threading
import time
import types
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ytlive  # noqa: E402

LIVE_ID, ENDED_ID, WAITING_ID, OTHER_ID = "LiveLiveLiv", "UXyH7QXzEOk", "WaitWaitWai", "OtherOther1"


def player(video_id, kind):
    """A player response of the given kind, as on YouTube's watch page."""
    mf = {"playerMicroformatRenderer": {"isUnlisted": True}}
    if kind == "live":
        mf["playerMicroformatRenderer"]["liveBroadcastDetails"] = {
            "isLiveNow": True, "startTimestamp": "2026-12-24T01:43:48+00:00"}
        return {"playabilityStatus": {"status": "OK", "liveStreamability": {}}, "microformat": mf,
                "videoDetails": {"videoId": video_id, "isLive": True, "isLiveContent": True, "lengthSeconds": "0"}}
    if kind == "ended":
        mf["playerMicroformatRenderer"]["liveBroadcastDetails"] = {
            "isLiveNow": False, "startTimestamp": "2026-12-23T00:00:22+00:00",
            "endTimestamp": "2026-12-23T08:22:19+00:00"}
        return {"playabilityStatus": {"status": "OK"}, "microformat": mf,
                "videoDetails": {"videoId": video_id, "isLiveContent": True, "lengthSeconds": "30095"}}
    if kind == "waiting":
        mf["playerMicroformatRenderer"]["liveBroadcastDetails"] = {
            "isLiveNow": False, "startTimestamp": "2026-12-25T08:00:00+00:00"}
        return {"playabilityStatus": {"status": "LIVE_STREAM_OFFLINE",
                                      "reason": "This live event will begin in a few moments."},
                "microformat": mf, "videoDetails": {"videoId": video_id, "isUpcoming": True, "isLiveContent": True}}
    if kind == "bot":  # what a GitHub runner gets
        return {"playabilityStatus": {"status": "LOGIN_REQUIRED", "reason": "Sign in to confirm you’re not a bot"}}
    if kind == "gone":  # a video ID that doesn't exist
        return {"playabilityStatus": {"status": "ERROR", "reason": "This video is unavailable"}}
    if kind == "private":
        return {"playabilityStatus": {"status": "LOGIN_REQUIRED", "reason": "This video is private"}}
    if kind == "vod":  # an ordinary video: not a broadcast at all
        return {"playabilityStatus": {"status": "OK"}, "microformat": mf,
                "videoDetails": {"videoId": video_id, "isLiveContent": False, "lengthSeconds": "60"}}
    raise ValueError(kind)


def page(pr):
    return ("<!DOCTYPE html><html><body><script>var ytInitialPlayerResponse = " + json.dumps(pr)
            + ';var meta = document.createElement("meta");</script></body></html>')


class Fake:
    """YouTube (GET /watch, /oembed) and the Lambda (POST /lambda) in one local server. `pages` maps a video ID to
    what its watch page does; `lambda_mode` is "ok", "refuse" or "error"."""

    def __init__(self):
        self.pages, self.oembed = {}, {}
        self.lambda_mode, self.calls, self.made = "ok", [], 0
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def reply(self, code, body=b"", headers=()):
                self.send_response(code)
                for k, v in headers:
                    self.send_header(k, v)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                try:
                    self.wfile.write(body)
                except BrokenPipeError:  # the client gave up waiting (the timeout test)
                    pass

            def do_GET(self):
                u = urlparse(self.path)
                q = parse_qs(u.query)
                if u.path == "/oembed":
                    vid = q["url"][0].rsplit("=", 1)[-1]
                    return self.reply(fake.oembed.get(vid, 200), b"{}")
                vid = q.get("v", [""])[0]
                kind = fake.pages.get(vid, "gone")
                if kind == "429":
                    return self.reply(429)
                if kind == "slow":
                    time.sleep(3)
                    return self.reply(200, page(player(vid, "live")).encode())
                if kind == "consent":
                    return self.reply(200, b"<html><form action='https://consent.youtube.com/save'></form></html>")
                if kind == "truncated":
                    return self.reply(200, page(player(vid, "live")).encode()[:300])
                if kind == "wrong-id":
                    return self.reply(200, page(player(OTHER_ID, "live")).encode())
                body = page(player(vid, kind)).encode()
                if kind == "live" and "gzip" in self.headers.get("Accept-Encoding", ""):
                    return self.reply(200, gzip.compress(body), [("Content-Encoding", "gzip")])
                return self.reply(200, body)

            def do_POST(self):
                payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                fake.calls.append(payload["action"])
                if payload["action"] == "end":
                    return self.reply(200, json.dumps({"status": "ended"}).encode())
                if fake.lambda_mode == "refuse":  # what the Lambda says when YouTube refuses (23 December)
                    err = ("Invalid JSON or internal error: <HttpError 403 when requesting ... returned \"User has "
                           "too many live or scheduled broadcasts.\">")
                    return self.reply(400, json.dumps({"error": err}).encode())
                if fake.lambda_mode == "error":
                    return self.reply(200, json.dumps({"statusCode": 400, "body": json.dumps({"error": "x"})}).encode())
                fake.made += 1
                vid = f"NewBroadc{fake.made:02d}"
                fake.pages[vid] = "live"
                result = {"video_id": vid, "broadcast_id": vid, "title": "t",
                          "ffmpeg_url": f"rtmp://a.rtmp.youtube.com/live2/key{fake.made}"}
                return self.reply(200, json.dumps({"status": "created", "result": result}).encode())

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.port}"

    def close(self):
        self.server.shutdown()
        self.server.server_close()


class Base(unittest.TestCase):
    def setUp(self):
        self.fake = Fake()
        self.saved = ytlive.WATCH_URL, ytlive.OEMBED_URL
        ytlive.WATCH_URL = self.fake.url + "/watch?v={}"
        ytlive.OEMBED_URL = self.fake.url + "/oembed?url=https%3A%2F%2Fwww.youtube.com%2Fwatch%3Fv%3D{}"
        self.tmp = tempfile.TemporaryDirectory()
        self.logs = []

    def tearDown(self):
        ytlive.WATCH_URL, ytlive.OEMBED_URL = self.saved
        self.fake.close()
        self.tmp.cleanup()

    def log(self, msg):
        self.logs.append(msg)


class Check(Base):
    """ytlive.check(): what each kind of page reads as."""

    def status(self, kind, vid="TestTestTes", **kw):
        self.fake.pages[vid] = kind
        return ytlive.check(vid, **kw)

    def test_live(self):  # also served gzipped, as YouTube does
        self.assertEqual(self.status("live")[0], ytlive.LIVE)

    def test_ended(self):
        s, d = self.status("ended", ENDED_ID)
        self.assertEqual(s, ytlive.ENDED)
        self.assertIn("2026-12-23T08:22:19", d)

    def test_waiting(self):
        self.assertEqual(self.status("waiting")[0], ytlive.WAITING)

    def test_unclear_answers_are_unknown(self):
        for kind in ("bot", "private", "consent", "truncated", "wrong-id", "429", "vod"):
            with self.subTest(kind=kind):
                self.assertEqual(self.status(kind)[0], ytlive.UNKNOWN)

    def test_timeout_is_unknown(self):
        s, d = self.status("slow", timeout=0.5)
        self.assertEqual(s, ytlive.UNKNOWN)
        self.assertIn("TimeoutError", d)

    def test_no_network_is_unknown(self):
        ytlive.WATCH_URL = "http://127.0.0.1:9/watch?v={}"  # nothing listens on port 9
        self.assertEqual(ytlive.check(LIVE_ID)[0], ytlive.UNKNOWN)

    def test_gone_only_if_oembed_agrees(self):
        self.fake.oembed["TestTestTes"] = 404
        self.assertEqual(self.status("gone")[0], ytlive.ENDED)
        self.fake.oembed["TestTestTes"] = 200  # the video exists after all: don't believe "unavailable"
        self.assertEqual(self.status("gone")[0], ytlive.UNKNOWN)
        self.fake.oembed["TestTestTes"] = 500
        self.assertEqual(self.status("gone")[0], ytlive.UNKNOWN)

    def test_bad_video_ids(self):
        for vid in (None, "", "short", "has spaces!", "../../etc/pa"):
            self.assertEqual(ytlive.check(vid)[0], ytlive.UNKNOWN)


class WatchTest(Base):
    """ytlive.Watch: two "ended" answers in a row end a broadcast; nothing else does."""

    def run_watch(self, answers, seconds=1.5):
        answers = list(answers)

        def check(vid):
            return answers.pop(0) if answers else (ytlive.LIVE, "live")
        w = ytlive.Watch("TestTestTes", every=0.05, first=0.01, confirm=0.05, log=self.log, check=check).start()
        w.ended.wait(seconds)
        w.stop()
        return w

    def test_live_stays(self):
        self.assertFalse(self.run_watch([(ytlive.LIVE, "live")] * 10, 0.6).ended.is_set())

    def test_one_ended_answer_is_not_enough(self):
        w = self.run_watch([(ytlive.ENDED, "ended"), (ytlive.LIVE, "live")], 0.6)
        self.assertFalse(w.ended.is_set())
        self.assertTrue(any("not ended; keeping it" in m for m in self.logs))

    def test_two_ended_answers_end_it(self):
        w = self.run_watch([(ytlive.LIVE, "live"), (ytlive.ENDED, "ended"), (ytlive.ENDED, "ended")])
        self.assertTrue(w.ended.is_set())

    def test_failed_checks_never_end_it(self):
        u = (ytlive.UNKNOWN, "no answer (URLError)")
        w = self.run_watch([u, (ytlive.ENDED, "ended"), u, (ytlive.ENDED, "ended"), u] + [u] * 20, 0.8)
        self.assertFalse(w.ended.is_set())

    def test_real_pages(self):  # through HTTP: an ended broadcast is found, a live one isn't touched
        self.fake.pages.update({LIVE_ID: "live", ENDED_ID: "ended"})
        live = ytlive.Watch(LIVE_ID, every=0.05, first=0.01, confirm=0.05, log=self.log).start()
        ended = ytlive.Watch(ENDED_ID, every=0.05, first=0.01, confirm=0.05, log=self.log).start()
        self.assertTrue(ended.ended.wait(3))
        time.sleep(0.3)
        self.assertFalse(live.ended.is_set())
        live.stop()


class PacerTest(Base):
    def pacer(self, **kw):
        return ytlive.Pacer(Path(self.tmp.name) / "pacer.json", log=self.log, **kw)

    def test_backoff_doubles_to_the_cap_and_survives_a_restart(self):
        p = self.pacer(base=600, cap=7200)
        self.assertEqual(p.wait(), 0)
        gaps = []
        for _ in range(6):
            p.refused()
            gaps.append(round(p.wait()))
        self.assertEqual(gaps, [600, 1200, 2400, 4800, 7200, 7200])
        self.assertEqual(round(self.pacer(base=600, cap=7200).wait()), 7200)  # read back from the file

    def test_lasting_broadcast_resets_short_one_counts(self):
        p = self.pacer(base=600, cap=7200, ok_after=3600)
        p.refused()
        p.refused()
        p.created()
        p.lasted(time.time() - 5 * 3600)  # lasted 5 h: fine
        self.assertEqual((p.fails, p.wait()), (0, 0))
        p.created()
        p.lasted(time.time() - 120)  # ended 2 min after it was made: counts
        self.assertEqual(p.fails, 1)
        self.assertGreater(p.wait(), 0)

    def test_clock_jump_never_waits_longer_than_the_gap(self):
        p = self.pacer(base=600, cap=7200)
        p.refused()
        p.last = time.time() + 10 ** 6
        self.assertLessEqual(p.wait(), 600)


try:
    import numpy as np  # noqa: F401
    import cv2  # noqa: F401
    import requests  # noqa: F401
    import ytstream
except ImportError as e:
    ytstream = None
    WHY = str(e)


@unittest.skipIf(ytstream is None, "ytstream.py needs numpy, OpenCV and requests")
class Stream(Base):
    """ytstream.py's create_broadcast() and run_stream(), against the fake Lambda and the fake YouTube."""

    def setUp(self):
        super().setUp()
        d = Path(self.tmp.name)
        self.settings = d / "s.toml"
        self.settings.write_text(f"""
[[camera]]
name = "hq"
[youtube]
lambda_url = "{self.fake.url}/lambda"
privacy = "unlisted"
live_check_sec = 0.2
live_confirm_sec = 0.1
create_retry_sec = 1
create_retry_max_sec = 2
[[youtube.stream]]
camera = "hq"
title = "test stream hq"
cam_name = "hq"
""")
        os.environ["STATE_DIRECTORY"] = str(d / "state")
        ytstream.CLOCK_SYNCED = d  # exists: the clock counts as synchronized
        ytstream._local.s = ytstream.Settings(str(self.settings), "hq")
        self.out = []
        ytstream.print = lambda *a, **k: self.out.append(" ".join(map(str, a)))

    def tearDown(self):
        del ytstream.print
        super().tearDown()

    def save(self, vid, age=60):
        S = ytstream.S
        S.state_path.parent.mkdir(parents=True, exist_ok=True)
        ytstream.save_broadcast({"ffmpeg_url": "rtmp://a.rtmp.youtube.com/live2/old", "video_id": vid,
                                 "workflow_name": S.title, "privacy_status": S.privacy,
                                 "created": time.time() - 86400, "last_sent": time.time() - age})

    def pacer(self):
        return ytlive.Pacer(ytstream.S.pacer_path, 1, 2, log=self.log)

    def test_saved_live_broadcast_is_gone_back_to(self):
        self.save(LIVE_ID)
        self.fake.pages[LIVE_ID] = "live"
        state = ytstream.create_broadcast(self.pacer())
        self.assertEqual((state["video_id"], state["reused"]), (LIVE_ID, True))
        self.assertEqual(self.fake.calls, [])  # nothing asked of the Lambda

    def test_saved_ended_broadcast_is_replaced(self):  # 23 December: "last frame sent 463 s ago", but ended
        self.save(ENDED_ID, age=463)
        self.fake.pages[ENDED_ID] = "ended"
        state = ytstream.create_broadcast(self.pacer())
        self.assertEqual(state["video_id"], "NewBroadc01")
        self.assertFalse(state["reused"])
        self.assertEqual(self.fake.calls, ["end", "create"])
        self.assertTrue(ytstream.S.state_path.with_name("broadcast-hq.json.ended").exists())
        self.assertEqual(json.loads(ytstream.S.state_path.read_text())["video_id"], "NewBroadc01")
        self.assertTrue(any("has ended on YouTube" in m for m in self.out))

    def test_failed_check_keeps_the_saved_broadcast(self):
        self.save(LIVE_ID)
        for kind in ("bot", "429", "consent", "truncated"):
            with self.subTest(kind=kind):
                self.fake.pages[LIVE_ID] = kind
                state = ytstream.create_broadcast(self.pacer())
                self.assertEqual((state["video_id"], state["reused"]), (LIVE_ID, True))
        ytlive.WATCH_URL = "http://127.0.0.1:9/watch?v={}"  # no network
        self.assertTrue(ytstream.create_broadcast(self.pacer())["reused"])
        self.assertEqual(self.fake.calls, [])

    def test_private_broadcast_is_not_checked(self):  # its page needs a login: never a reason to replace it
        ytstream._local.s.privacy = "private"
        self.save(T_ENDED := ENDED_ID)
        ytstream.save_broadcast({**json.loads(ytstream.S.state_path.read_text()), "privacy_status": "private"})
        self.fake.pages[T_ENDED] = "ended"
        state = ytstream.create_broadcast(self.pacer())
        self.assertEqual((state["video_id"], state["reused"], self.fake.calls), (ENDED_ID, True, []))
        self.assertFalse(ytstream.checkable())

    def test_refused_requests_are_spaced_out(self):
        self.fake.lambda_mode = "refuse"
        pacer, t0, tries = self.pacer(), time.monotonic(), 0
        while time.monotonic() - t0 < 5:
            with self.assertRaises(ytstream.Refused):
                ytstream.create_broadcast(pacer)
            tries += 1
        # Waits of 0, 1, 2, 2 s: four tries in 5 s, where a loop without the pacer would make hundreds.
        self.assertLessEqual(tries, 4)
        self.assertEqual(self.fake.calls.count("create"), tries)
        self.assertGreaterEqual(json.loads(ytstream.S.pacer_path.read_text())["fails"], 3)
        self.fake.lambda_mode = "error"  # an error inside a 200 answer counts too
        with self.assertRaises(ytstream.Refused):
            ytstream.create_broadcast(pacer)

    def test_unreachable_lambda_does_not_count(self):
        ytstream._local.s.lambda_url = "http://127.0.0.1:9/lambda"
        pacer = self.pacer()
        with self.assertRaises(ytstream.Unreachable):
            ytstream.create_broadcast(pacer)
        self.assertEqual(pacer.fails, 0)

    def test_broadcast_that_ends_while_streaming_is_replaced(self):
        """run_stream with everything but the broadcast handling faked: the first broadcast ends on YouTube
        after a while, the watch finds it, the stream stops sending to it and a new broadcast takes over."""
        sent_to = []
        stop = threading.Event()

        def stream_once(state, view, blur, reader, ended):
            sent_to.append(state["video_id"])
            while not ended.is_set() and not stop.is_set():
                time.sleep(0.02)
            if stop.is_set():
                raise SystemExit
        fakes = {"stream_once": stream_once, "wait_for_frames": lambda r: None,
                 "FaceBlur": lambda w, h: types.SimpleNamespace(describe=lambda: "fake")}
        saved = {k: getattr(ytstream, k) for k in fakes}
        reader = types.SimpleNamespace(meta={"width": 1280, "height": 720})
        saved_reader = ytstream.frameshare.Reader
        try:
            for k, v in fakes.items():
                setattr(ytstream, k, v)
            ytstream.frameshare.Reader = lambda name: reader
            th = threading.Thread(target=self.run_quietly, args=(str(self.settings),), daemon=True)
            th.start()
            deadline = time.monotonic() + 10
            while len(sent_to) < 1 and time.monotonic() < deadline:
                time.sleep(0.05)
            time.sleep(0.5)  # streaming to it, checked as live a few times
            self.assertEqual(sent_to, ["NewBroadc01"])
            self.fake.pages["NewBroadc01"] = "ended"  # YouTube ends it
            while len(sent_to) < 2 and time.monotonic() < deadline:
                time.sleep(0.05)
            time.sleep(0.5)
            stop.set()
            th.join(3)
        finally:
            for k, v in saved.items():
                setattr(ytstream, k, v)
            ytstream.frameshare.Reader = saved_reader
        self.assertEqual(sent_to, ["NewBroadc01", "NewBroadc02"])
        self.assertEqual(self.fake.calls, ["end", "create", "end", "create"])
        self.assertTrue(any("Replaced broadcast NewBroadc01, which had ended, with broadcast NewBroadc02" in m
                            for m in self.out))

    def run_quietly(self, settings):
        try:
            ytstream.run_stream(settings, "hq")
        except SystemExit:
            pass


if __name__ == "__main__":
    if ytstream is None:
        print(f"(skipping the ytstream.py cases: {WHY})")
    unittest.main(verbosity=2)
