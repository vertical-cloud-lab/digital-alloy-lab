"""Fill the generated parts of README.md from what the renders wrote to out/ (#262, PR #263).

    python readme_fill.py [--youtube URL]

Each part sits between a pair of markers (``<!-- VIDEOS -->`` ... ``<!-- /VIDEOS -->``), so running this again
replaces it. VIDEOS: one row per SOP (its narrated 720p cut, the step sheet, the preview GIF, sub-steps, length).
WATCH: the long-form. VALIDATION: out/validation.md (validation.py), and the collision audit summed per SOP.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
SOPS = ["sop01", "sop02", "sop03", "sop04", "sop05"]
TITLES = {"sop01": "01 · DSC melting and freezing of atomized powder",
          "sop02": "02 · Single tracks and the heat-source fit",
          "sop03": "03 · Archimedes density, pores and cracks",
          "sop04": "04 · Hardness, eddy-current conductivity and aging",
          "sop05": "05 · Composition (ICP-OES) and O/N/H, sent out"}
DOCS = {"sop01": "01-dsc-solidification.md", "sop02": "02-single-track-melt-pool.md",
        "sop03": "03-density-porosity-cracks.md", "sop04": "04-hardness-conductivity-aging.md",
        "sop05": "05-composition-interstitials.md"}


def mmss(t: float) -> str:
    m, s = divmod(int(round(t)), 60)
    return f"{m}:{s:02d}"


def put(text: str, key: str, body: str) -> str:
    """Replace what is between <!-- KEY --> and <!-- /KEY --> (or after a lone <!-- KEY -->) with body."""
    pair = re.compile(rf"<!-- {key} -->.*?<!-- /{key} -->", re.S)
    block = f"<!-- {key} -->\n{body.rstrip()}\n<!-- /{key} -->"
    if pair.search(text):
        return pair.sub(lambda _: block, text)
    return text.replace(f"<!-- {key} -->", block)


def main() -> None:
    url = sys.argv[sys.argv.index("--youtube") + 1] if "--youtube" in sys.argv else ""
    readme = HERE / "README.md"
    text = readme.read_text()
    lf = json.loads((OUT / "longform.json").read_text()) if (OUT / "longform.json").exists() else {}
    parts, off = lf.get("parts", []), lf.get("offsets_s", {})
    rows = []
    for i, p in enumerate(SOPS):
        mp = OUT / f"{p}.json"
        if not mp.exists():
            rows.append(f"| [{TITLES[p]}](../sops/{DOCS[p]}) | not rendered | | |")
            continue
        meta = json.loads(mp.read_text())
        n = len([s for s in meta["substeps"] if not s.get("card")])
        if p in off:
            k = parts.index(p)
            dur = (off[parts[k + 1]] if k + 1 < len(parts) else lf["total_s"]) - off[p]
        else:
            dur = meta["n_frames"] / meta["fps"]
        links = []
        if (OUT / "720p" / f"{p}.mp4").exists():
            links.append(f"[video, narrated, 720p](out/720p/{p}.mp4)")
        if (OUT / f"{p}_steps.jpg").exists():
            links.append(f"[every step]({'out/' + p + '_steps.jpg'})")
        if (OUT / f"{p}_preview.gif").exists():
            links.append(f"[fast preview](out/{p}_preview.gif)")
        rows.append(f"| [{TITLES[p]}](../sops/{DOCS[p]}) | {' · '.join(links)} | {n} | {mmss(dur)} |")
    text = put(text, "VIDEOS", "\n".join(["| SOP | Video | Steps | Length |", "|---|---|---|---|", *rows]))
    if lf:
        watch = (f"**Watch all five as one narrated video with chapters** ({mmss(lf['total_s'])}, 1920 × 1080, 30 fps)"
                 + (f": [on YouTube]({url}) (unlisted)." if url else ": `python longform.py build` writes it to "
                    "`out/mp4/sop_longform.mp4`.")
                 + " Chapters: [`out/longform_chapters.txt`](out/longform_chapters.txt); subtitles: "
                   "[`out/sop_longform.srt`](out/sop_longform.srt). Each SOP below is cut from it at 720p.")
        text = put(text, "WATCH", watch)
    val = (OUT / "validation.md").read_text() if (OUT / "validation.md").exists() else ""
    if val:
        # the per-chapter audit table, summed per SOP
        aud = {}
        for f in sorted((OUT / "collisions").glob("sop0*_c*.json")):
            d = json.loads(f.read_text())
            a = aud.setdefault(f.stem[:5], dict(ch=0, frames=0, pairs=0))
            a["ch"] += 1
            a["frames"] += d["frames_in_collision"]
            a["pairs"] += len(d["pairs"])
        models = val.split("\n\n| Chapter")[0]
        lines = ["Every instrument model, its maker's published size against the model's own, and its registration "
                 "to reference frames (RMS pixel error of the picked points before and after the fit; a held-out view "
                 "was not used in the fit). `python validation.py` rebuilds it; `gallery.py` draws every model "
                 "([`out/gallery.jpg`](out/gallery.jpg)).", "", models.strip(), "",
                 "The collision audit (`audit.py`: FCL on the drawn meshes, every third frame of the final renders, "
                 "a contact deeper than 1.5 mm counts, intended contacts such as a glove on its tweezers excepted "
                 "by name). Per chapter: [`out/collisions/`](out/collisions/).", "",
                 "| SOP | Chapters audited | Frames with a collision | Pairs |", "|---|---|---|---|"]
        for p in SOPS:
            a = aud.get(p)
            if a:
                lines.append(f"| {p[3:]} | {a['ch']} | {a['frames']} | {a['pairs']} |")
        text = put(text, "VALIDATION", "\n".join(lines))
    readme.write_text(text)
    print("README.md: videos, watch and validation filled" + (f" (YouTube {url})" if url else ""))


if __name__ == "__main__":
    main()
