#!/usr/bin/env python3
"""Video v4 (#363): upload the finished video to the lab's YouTube channel, public without notifying subscribers.

Uses the repository's `youtube/yt_service.py` (on main; set YT_SERVICE to its folder if this branch doesn't have it) with
YOUTUBE_UPLOAD_TOKEN_PICKLE_B64, which can upload and read but not edit or delete. The title and description come from
out/youtube.json (describe4.py); the result is recorded in out/youtube_upload.json.

  python upload4.py $FT_VIDEO/v4.mp4
"""
import datetime as dt
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUTD = os.path.join(HERE, "out")


def yt_module():
    for d in (os.environ.get("YT_SERVICE", ""), os.path.join(HERE, "..", "..", "..", "..", "youtube"), "/tmp/yt"):
        if d and os.path.exists(os.path.join(d, "yt_service.py")):
            sys.path.insert(0, os.path.abspath(d))
            import yt_service
            return yt_service
    raise SystemExit("yt_service.py not found: set YT_SERVICE to the folder holding main's youtube/yt_service.py")


def main(path):
    meta = json.load(open(os.path.join(OUTD, "youtube.json")))
    title, desc = meta["title"], meta["description"]
    assert len(title) <= 100, len(title)
    assert "<" not in desc and ">" not in desc, "YouTube refuses < and > in a description"
    assert len(desc.encode()) <= 4800, f"description is {len(desc.encode())} bytes; the run's link is appended, limit 5000"
    rec_p = os.path.join(OUTD, "youtube_upload.json")
    if os.path.exists(rec_p):
        raise SystemExit(f"already uploaded: {json.load(open(rec_p))['url']} (delete {rec_p} only to upload a new video)")
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    yt = yt_module()
    vid = yt.upload_video(path, title, desc, privacy="public", notify=False)
    rec = dict(video_id=vid, url=f"https://youtu.be/{vid}", title=title, privacy="public", notify_subscribers=False,
               uploaded_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
               file=os.path.basename(path), bytes=os.path.getsize(path), sha256=h.hexdigest(),
               supersedes="https://youtu.be/FVzxie8CCY8")
    json.dump(rec, open(rec_p, "w"), indent=1)
    print(rec["url"])


if __name__ == "__main__":
    main(sys.argv[1])
