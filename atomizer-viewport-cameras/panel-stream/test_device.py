#!/usr/bin/env python3
"""Tests for robot-arms' livestream/device.py with device-live-check.patch applied: the same fake YouTube and fake
Lambda as ../camhub/test_ytlive.py, so the real HTTP fetches, page parsing and decisions run. No camera, no ffmpeg,
no face models. Needs numpy, OpenCV and requests, as device.py does.

    python3 test_device.py path/to/patched/device.py
"""
import importlib
import json
import os
import shutil
import sys
import tempfile
import threading
import time
import types
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "camhub"))
import test_ytlive as T  # noqa: E402  the fakes
import ytlive  # noqa: E402

DEVICE = None  # the patched device.py, from the command line


class Device(T.Base):
    def setUp(self):
        super().setUp()
        d = Path(self.tmp.name)
        shutil.copy(DEVICE, d / "device.py")
        (d / "my_secrets_test.py").write_text(f"""
LAMBDA_FUNCTION_URL = "{self.fake.url}/lambda"
CAM_NAME = "panel"
WORKFLOW_NAME = "test stream panel"
PRIVACY_STATUS = "unlisted"
LIVE_CHECK_SEC = 0.2
LIVE_CONFIRM_SEC = 0.1
CREATE_RETRY_SEC = 1
CREATE_RETRY_MAX_SEC = 2
""")
        os.environ["PICAM_INSTANCE"] = "test"
        sys.path.insert(0, str(d))
        sys.modules.pop("device", None)
        sys.modules.pop("my_secrets_test", None)
        self.dev = importlib.import_module("device")  # its "import ytlive" is the module the fakes point
        self.assertIs(self.dev.ytlive, ytlive)
        self.dev.CLOCK_SYNCED = d
        self.out = []
        self.dev.print = lambda *a, **k: self.out.append(" ".join(map(str, a)))

    def tearDown(self):
        sys.path.remove(self.tmp.name)
        super().tearDown()

    def save(self, vid, age=60):
        self.dev.save_broadcast({"ffmpeg_url": "rtmp://a.rtmp.youtube.com/live2/old", "video_id": vid,
                                 "workflow_name": self.dev.WORKFLOW_NAME, "privacy_status": "unlisted",
                                 "created": time.time() - 86400, "last_sent": time.time() - age})

    def pacer(self):
        return ytlive.Pacer(self.dev.PACER_STATE, 1, 2, log=self.log)

    def test_live(self):
        self.save(T.LIVE_ID)
        self.fake.pages[T.LIVE_ID] = "live"
        state = self.dev.create_broadcast(self.pacer())
        self.assertEqual((state["video_id"], state["reused"], self.fake.calls), (T.LIVE_ID, True, []))

    def test_ended(self):  # the panel's 23 December case: "last frame sent 463 s ago", but ended at 08:22
        self.save(T.ENDED_ID, age=463)
        self.fake.pages[T.ENDED_ID] = "ended"
        state = self.dev.create_broadcast(self.pacer())
        self.assertEqual((state["video_id"], state["reused"]), ("NewBroadc01", False))
        self.assertEqual(self.fake.calls, ["end", "create"])
        self.assertTrue(self.dev.BROADCAST_STATE.with_name(self.dev.BROADCAST_STATE.name + ".ended").exists())

    def test_check_failed(self):
        self.save(T.LIVE_ID)
        for kind in ("bot", "429", "consent"):
            self.fake.pages[T.LIVE_ID] = kind
            self.assertTrue(self.dev.create_broadcast(self.pacer())["reused"])
        ytlive.WATCH_URL = "http://127.0.0.1:9/watch?v={}"
        self.assertTrue(self.dev.create_broadcast(self.pacer())["reused"])
        self.assertEqual(self.fake.calls, [])

    def test_refused(self):
        self.fake.lambda_mode = "refuse"
        pacer, t0, tries = self.pacer(), time.monotonic(), 0
        while time.monotonic() - t0 < 5:
            with self.assertRaises(self.dev.Refused):
                self.dev.create_broadcast(pacer)
            tries += 1
        self.assertLessEqual(tries, 4)
        self.assertGreaterEqual(json.loads(self.dev.PACER_STATE.read_text())["fails"], 3)

    def test_ends_while_streaming(self):
        """main(), with the camera, ffmpeg and face blurring faked: YouTube ends the first broadcast while the
        stream runs, and a new one takes over without the program exiting."""
        sent_to = []

        class Stop(Exception):
            pass

        def stream_once(state, view, blur, index=None, ended=None):
            sent_to.append(state["video_id"])
            if len(sent_to) == 1:  # YouTube ends it half a second in
                threading.Timer(0.5, lambda: self.fake.pages.update({state["video_id"]: "ended"})).start()
            if len(sent_to) == 2:
                raise Stop
            while not ended.is_set():
                time.sleep(0.02)
        self.dev.stream_once = stream_once
        self.dev.wait_for_camera = lambda: 0
        self.dev.FaceBlur = lambda w, h: types.SimpleNamespace(describe=lambda: "fake")
        with self.assertRaises(Stop):
            self.dev.main()
        self.assertEqual(sent_to, ["NewBroadc01", "NewBroadc02"])
        self.assertEqual(self.fake.calls, ["end", "create", "end", "create"])
        self.assertTrue(any("Replaced broadcast NewBroadc01, which had ended, with broadcast NewBroadc02" in m
                            for m in self.out), self.out)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    DEVICE = os.path.abspath(sys.argv.pop(1))
    unittest.main(verbosity=2)
