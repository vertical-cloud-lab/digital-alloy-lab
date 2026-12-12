"""Does every chapter's picture move? (#364 second resume, item 6 of 7623186635: 'check that turntables actually move')
Decodes the MP4's 3-D picture (the left 1440 x 1080, without the panel) at 5 frames a second in 160 x 120 gray, and per
chapter (out/qa_chapters.json's exact starts) gives the share of samples that differ from the one before (mean absolute
difference over 0.5 gray levels) and the longest run with no change."""
import json, subprocess, sys
import numpy as np
mp4, chap_json, out = sys.argv[1], sys.argv[2], sys.argv[3]
FPS, W, H, THR = 5, 160, 120, 0.5
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", mp4, "-vf", f"crop=1440:1080:0:0,fps={FPS},scale={W}:{H},format=gray",
                      "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))            # d[i]: change from sample i to i+1
qa = json.loads(open(chap_json).read())                      # compose3.py --concat: frames per chapter, and titles
fps0, cum, starts = qa["fps"], 0, []
for c, yt in zip(qa["chapters"], qa["youtube_chapters"]):
    title = yt if isinstance(yt, str) else (yt.get("title") or str(yt))
    starts.append((title.split(" ", 1)[-1] if title[:1].isdigit() else title, cum / fps0))
    cum += c["frames"]
res = []
for k, (title, s0) in enumerate(starts):
    s1 = starts[k + 1][1] if k + 1 < len(starts) else len(fr) / FPS
    i0, i1 = int(round(s0 * FPS)), max(int(round(s1 * FPS)) - 1, int(round(s0 * FPS)) + 1)
    seg = d[i0:i1]
    mv = seg > THR
    run, best = 0, 0
    for m in mv:
        run = 0 if m else run + 1
        best = max(best, run)
    res.append(dict(chapter=title, start_s=round(s0, 2), seconds=round(s1 - s0, 1), moving_share=round(float(mv.mean()), 3),
                    longest_still_s=round(best / FPS, 1), mean_change=round(float(seg.mean()), 2)))
    print(f"{title[:50]:50s} {s1 - s0:6.1f} s  moving {100 * mv.mean():5.1f} %  longest still {best / FPS:5.1f} s")
json.dump(dict(fps=FPS, size=[W, H], threshold_gray=THR, chapters=res), open(out, "w"), indent=1)
