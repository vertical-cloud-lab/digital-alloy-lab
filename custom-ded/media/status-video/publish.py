"""After the upload: attach the captions and the thumbnail, and record what YouTube said.

The upload itself goes through the repo's helper, as CLAUDE.md asks:

    python youtube/yt_service.py upload /tmp/cuv/cuded-status.mp4 --title "$(cat title.txt)" \
        --description "$(cat description.md)" --privacy unlisted

Then, with the video id it prints:

    python publish.py record <video-id>      # out/youtube.json: id, link, privacy, the file's size and sha256
    python publish.py captions <video-id>    # captions.en.srt as the English track
    python publish.py thumbnail <video-id>   # the title card, 1280 x 720 JPEG
    python publish.py status <video-id>      # later: privacy, processing, captions, views and comments now

The upload token (YOUTUBE_UPLOAD_TOKEN_PICKLE_B64) has the youtube.upload and youtube.readonly scopes only.
YouTube's captions.insert asks for youtube.force-ssl, so the captions step is expected to be refused with it;
the refusal is recorded, and the captions can be attached later with the full-control token (CLAUDE.md, "YouTube
uploads"), which only the YouTube-admin workflow has:

    python custom-ded/media/status-video/publish.py captions R2FNKfitGIg --full

or by hand in YouTube Studio (Subtitles, then upload captions.en.srt). thumbnails.set accepts youtube.upload. Nothing here prints a token.
"""

import datetime as dt
import hashlib
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OUT = HERE / "out" / "youtube.json"
VIDEO = Path("/tmp/cuv/cuded-status.mp4")
THUMB_SRC = Path("/tmp/cuv/slides/intro.png")
THUMB = Path("/tmp/cuv/thumbnail.jpg")
sys.path.insert(0, str(REPO / "youtube"))


def now():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load():
    return json.loads(OUT.read_text()) if OUT.exists() else {}


def save(rec):
    OUT.write_text(json.dumps(rec, indent=1) + "\n")
    print(f"wrote {OUT.relative_to(HERE)}")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


ACCESS = "upload"   # "full" with --full: the full-control token, which only exists in the YouTube-admin workflow


def service():
    import yt_service
    return yt_service.get_youtube_service(ACCESS)


def http_error(e):
    """Status and YouTube's reason, without the request (which carries no secret, but keep it short)."""
    status = getattr(getattr(e, "resp", None), "status", None)
    reason = None
    try:
        err = json.loads(e.content.decode())["error"]
        reason = (err.get("errors") or [{}])[0].get("reason") or err.get("status")
        message = err.get("message")
    except Exception:  # noqa: BLE001 - any shape of error body
        message = str(e)[:300]
    return {"ok": False, "http_status": status, "reason": reason, "message": message}


def record(video_id):
    rec = load()
    timeline = json.loads((HERE / "out" / "timeline.json").read_text())
    rec.update({
        "video_id": video_id,
        "url": f"https://www.youtube.com/watch?v={video_id}",
        "privacy": "unlisted",
        "notify_subscribers": False,
        "uploaded_utc": rec.get("uploaded_utc") or now(),
        "title": (HERE / "title.txt").read_text().strip(),
        "file": {"name": VIDEO.name, "bytes": VIDEO.stat().st_size, "sha256": sha256(VIDEO),
                 "duration_s": timeline.get("seconds")},
        "channel_check": None,
    })
    try:
        items = service().videos().list(part="status,contentDetails", id=video_id).execute().get("items", [])
        if items:
            st = items[0]["status"]
            rec["channel_check"] = {"checked_utc": now(), "privacyStatus": st.get("privacyStatus"),
                                    "uploadStatus": st.get("uploadStatus"),
                                    "duration": items[0]["contentDetails"].get("duration")}
    except Exception as e:  # noqa: BLE001 - recorded, not fatal
        rec["channel_check"] = {"checked_utc": now(), "error": str(e)[:200]}
    save(rec)
    print(json.dumps(rec["channel_check"]))


def captions(video_id):
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload
    rec = load()
    body = {"snippet": {"videoId": video_id, "language": "en", "name": "English", "isDraft": False}}
    media = MediaFileUpload(str(HERE / "captions.en.srt"), mimetype="application/octet-stream", resumable=False)
    try:
        resp = service().captions().insert(part="snippet", body=body, media_body=media).execute()
        result = {"ok": True, "caption_id": resp.get("id")}
    except HttpError as e:
        result = http_error(e)
    result["tried_utc"] = now()
    rec["captions"] = result
    save(rec)
    print(json.dumps(result))


def thumbnail(video_id):
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload
    from PIL import Image
    Image.open(THUMB_SRC).convert("RGB").resize((1280, 720), Image.LANCZOS).save(THUMB, "JPEG", quality=90)
    rec = load()
    try:
        service().thumbnails().set(videoId=video_id, media_body=MediaFileUpload(str(THUMB), mimetype="image/jpeg")
                                   ).execute()
        result = {"ok": True, "source": "the title card (slides.py, scene intro)"}
    except HttpError as e:
        result = http_error(e)
    result["tried_utc"] = now()
    rec["thumbnail"] = result
    save(rec)
    print(json.dumps(result))


def status(video_id):
    """A later look at the upload, kept apart from the check made right after it (channel_check)."""
    items = service().videos().list(part="status,contentDetails,statistics", id=video_id).execute().get("items", [])
    rec = load()
    if not items:
        result = {"checked_utc": now(), "error": "not found (deleted, or private to another channel)"}
    else:
        st, cd, n = items[0]["status"], items[0]["contentDetails"], items[0].get("statistics", {})
        result = {"checked_utc": now(), "privacyStatus": st.get("privacyStatus"), "uploadStatus": st.get("uploadStatus"),
                  "duration": cd.get("duration"), "definition": cd.get("definition"),
                  "captions_attached": cd.get("caption") == "true",
                  "views": int(n.get("viewCount", 0)), "comments": int(n.get("commentCount", 0))}
    rec["latest_check"] = result
    save(rec)
    print(json.dumps(result))

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--full"]
    if "--full" in sys.argv:
        ACCESS = "full"
    if len(args) != 2 or args[0] not in {"record", "captions", "thumbnail", "status"}:
        raise SystemExit(__doc__)
    var = "YOUTUBE_TOKEN_PICKLE_B64" if ACCESS == "full" else "YOUTUBE_UPLOAD_TOKEN_PICKLE_B64"
    if not os.environ.get(var):
        raise SystemExit(f"{var} is not set")
    {"record": record, "captions": captions, "thumbnail": thumbnail, "status": status}[args[0]](args[1])
