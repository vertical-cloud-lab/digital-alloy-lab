# Video: Desktop LPBF on a $35,000 equipment budget (issue 445)

A narrated walk-through of how the lab could build its desktop LPBF machine on $35,000 of purchases: designs B, K and
C from [PR 436](../../pareto/byu-built/README.md), the laser options, coupons first or E8 bars, what the lab already
owns, make or buy, printed high-temperature parts ([`../../fast-track/printed/high-temp/`](../../fast-track/printed/high-temp/README.md)),
and the questions BYU has to answer. It asks viewers seven numbered questions to answer in the comments.

**Counted:** parts, materials, outside work, tax and shipping, and the one BYU shop that bills by the hour (PF's wire
EDM, in C). **Not counted:** student time and the Prototyping Lab's time, which the video never shows as a cost.
Prices over $1,000 are rounded to the nearest $500 on screen and in the narration.

**On YouTube:** [youtu.be/OiqsvLdS9lY](https://youtu.be/OiqsvLdS9lY), uploaded 2026-12-15, public without notifying
subscribers; 9:54 long, 26 scenes, 9 chapters ([`chapters.txt`](chapters.txt)) and 7 question cards. Playlist
placement, and uploading [`captions.en.srt`](captions.en.srt) in place of YouTube's automatic captions, are left to a
session with the channel's full token: a plain run's token is upload-only.

## Errata

After the upload, a separate read-only agent checked the narration against the sources, and each slip was then checked
again by hand. Item 11 came from a second check, of the Part 1 files, and a third agent then checked these errata. The
upload-only token can't edit the video, and replacing it would lose its link, so the corrections are listed here.
[`scenes.py`](scenes.py) keeps the words as spoken. Each time is where the scene starts.

1. **5:10 and 8:50, owned items.** Said: "If one check fails, B rises to about thirty-eight and a half thousand
   dollars", and "Any one of these pushes B over: … an owned item failing its check".
   - About $38,500 is the case where all three checks fail, $3,655 of lines for the vacuum, the regulator, and the
     respirators and their filters (details.md's "An owned item fails its check" row).
   - One at a time: the vacuum puts B at about $38,000, the spare regulator ($334) puts it $180 over, and the
     respirators and filters ($131) leave it $20 under.
   - Source: B's bill, lines S20, G1, S13 and S14, column `bought_if_not_owned`.
2. **0:36, where the money goes.** Said: "the laser and its cooling are the big blocks".
   - In K they come to about $4,500, fourth of six blocks.
   - The three biggest are the chamber, gas, bed and stages (about $10,000), the scan head, optics and controls (about
     $7,000), and safety (about $7,000).
   - Source: [`out/facts.json`](out/facts.json), `blocks`.
3. **0:36 and 5:41, made parts.** Said: "students and the prototyping lab make most of them", and "Most made pieces
   are cut at BYU".
   - That holds for the machined pieces: 18 of C's 21, 9 of B's and K's 12
     ([details.md](../../pareto/byu-built/details.md), "Answer").
   - By the scene's own count for C, 18 pieces are cut at BYU and 30 go outside (3 to be honed or lapped, 27 flat ones
     to laser cutters).
   - The made-parts slice is thin because the machined pieces count only their stock, and the flat pieces are cheap.
4. **0:00, intro.** Said: "Student time and shop time aren't counted".
   - Student time and the Prototyping Lab's time aren't counted.
   - One BYU shop bills by the hour, and it is counted: C's T3 bore on PF Manufacturing Shop's wire EDM, $370-637
     (C's bill, line F1e).
5. **3:14, the laser.** Said: "as the cheapest whole design with each one"; the slide's note says "Cheapest safe
   design with each laser".
   - The two new-laser bars are the cheapest safe designs, at about $46,500 and $50,500.
   - The two used-laser bars are designs B and K. The cheapest safe designs with those lasers are about $33,500 (the
     used 300 W) and $33,000 (the refurbished 200 W). B and K cost more because they buy more function.
   - Source: [`out/phase1.csv.gz`](../../pareto/byu-built/out/phase1.csv.gz), the lowest `purchases_exp` with `safety`
     true for each `laser`.
6. **2:25, design K.** Said: "if this laser arrives dead, we lose time, not money".
   - The model refunds the price but still counts $400 as lost (an estimate), so a dead laser leaves K with about $550
     of room.
   - Source: details.md's dead-laser row, and [`front/evaluate.py`](../../pareto/front/evaluate.py) line 755.
7. **8:06, printed parts.** Said: "None of the sixty-two made pieces changes".
   - Three of the 62 are bought (MK-17, MK-27e and MK-27f). None of the 62 verdicts changes.
   - Source: [`rescreen.md`](../../fast-track/printed/high-temp/out/rescreen.md).
8. **8:06, printed parts.** Said: "printing them would save almost nothing", then "a few hundred dollars on test
   coupons".
   - Printing inside the box saves little stock: the priced case prints part of the recoater stage's brackets
     ($10-25; line RC-B). The filament, foil tape and inserts cost more than that, so the net is $81-180 more.
   - The coupons add $235-377. Paid from B's bill, they would put it about $150 over.
   - Source: [`bill_changes.md`](../../fast-track/printed/high-temp/out/bill_changes.md).
9. **1:08 and 5:10, owned items.** Said: "plus the five the lab already owns", and "Five things the lab already owns".
   - The bill's five are the regulator, extinguisher, respirators, filters and vacuum.
   - The slide's five put the respirators and filters in one row and add the Bambu H2D, which no bill buys.
10. **9:13, what we need from BYU.** Said: "we need three answers from BYU".
    - [The study's README](../../pareto/byu-built/README.md#before-ordering-settle-with-byu) lists five:
      - the Prototyping Lab's no-fee batch;
      - PF's rate and queue for C's T3 bore;
      - tax-free card orders;
      - the owned items' checks;
      - whether the field evaluation and Facilities' work come out of the $35,000.
    - The video asks the first, third and fifth, and leaves out Facilities' work.
11. **7:08, printable grades.** Said: "One glass-filled P P S, once annealed, holds a light load past two hundred
    degrees, so it's on our list of test coupons".
    - True of PPS-GF20 after a 230 °C anneal: HDT 249 °C at 0.45 MPa and 220 °C at 1.8 MPa (Polymaker's data
      sheet).
    - But Bambu's PPS-CF, named just before, does better without annealing: 264 / 235 °C. PPS-GF20 is on the
      coupon list for its gray color, to see how much less a lighter PPS absorbs.
    - HDT is a short test, a loaded bar heated steadily until it bends a set amount. It isn't a long hold, and the
      creep data stop at 80 °C ([details](../../fast-track/printed/high-temp/details.md#creep-grade-by-grade)).
    - Source: [`filaments-h2d.csv`](../../fast-track/printed/high-temp/sources/filaments-h2d.csv), the Bambu PPS-CF
      and PPS-GF20 rows. Found by a second read-only check, of the Part 1 files.

**Checked and kept:**

- **1:59, "Its big saving is a used three-hundred-watt IPG laser".** The cheapest design with a new YLR-300-AC costs
  about $13,000 more (details.md, answer 6). K's 200 W laser and chiller ($4,542) cost less than B's laser and
  recirculator ($5,041).
- **4:02, "B's purchases rise to about thirty-nine and a half thousand dollars".** This is details.md's dead-laser
  row, $39,363: B's purchases plus the laser's $4,516 again, the cost of a replacement at the same price. B's bill
  keeps its risk allowance apart from purchases.
- **7:08, "we found no report of anyone printing them on an H2D"** (the PEI, PEKK and PPSU grades). True of those.
  A reseller did print small parts in Victrex AM 200, a low-melt PAEK, on a stock H2D, outside Victrex's numbers
  ([details](../../fast-track/printed/high-temp/details.md#what-the-h2d-can-print)).

**Sound:** the whisper check heard "as-is" as "Aziz" (4:02, 4:25), "PPA" as "PP" or "PPO" (7:08, 8:36), and
"Trumpf's" as "Trump's" (3:14). It also heard "recoater" as "recoder" (four times), "seller" as "cellar",
"annealed" as "a kneeled" and "Bambu" as "Bamboo", which are common transcription slips.
[`captions.en.srt`](captions.en.srt) spells every one correctly.

The live description has slip 4 too ("BYU student and shop time is not counted"). It was made by
[`describe.py`](describe.py) and is kept as [`description.md`](description.md), and its links point to a commit from
before these errata. [`description_errata.txt`](description_errata.txt) (about 1,700 characters) is ready to append
to it. A session with the channel's full token can append it with `videos.update` and upload the captions.

## What is here

| File | What it is |
|---|---|
| [`scenes.py`](scenes.py) | the scene list: chapter, on-screen title, visual, narration, question and sources for each of the 26 scenes |
| [`script.md`](script.md) | the script, one paragraph a scene with what is on screen (written by `scenes.py`) |
| [`facts.py`](facts.py) | every number the slides draw, read from the bills, PR 436's README and the CalculiX results; writes `out/facts.json` |
| [`slides.py`](slides.py) | one 1920 × 1080 picture a scene: charts drawn from `facts.json`, the repo's CAD renders (labeled "Render"), question cards |
| [`narrate.py`](narrate.py) | Kokoro-82M narration (voice `af_heart`), cached by text; `check` transcribes it back with whisper |
| [`compose.py`](compose.py) | cuts the video with ffmpeg and normalizes the sound to −16 LUFS; writes `chapters.txt` and `out/timeline.json` |
| [`describe.py`](describe.py) | writes `description.md` (questions with timestamps, chapters, sources pinned to a commit) |
| [`captions.py`](captions.py) | writes `captions.en.srt`: the script as captions, timed by whisper's word times and the narration's pauses |
| [`chapters.txt`](chapters.txt) | the chapter list |
| [`description.md`](description.md) | the YouTube description as uploaded; the upload helper added one last line linking the request in issue 445 |
| [`description_errata.txt`](description_errata.txt) | the corrections, ready to append to the description (see Errata) |
| [`captions.en.srt`](captions.en.srt) | 167 caption cues, two lines of at most 42 characters, acronyms written as on screen |
| `out/` | `facts.json`, `narration.json` (each passage's length), `narration_check.json` (the whisper check), `timeline.json` |

The video and its pictures stay out of git: they are written to `/tmp/35k/`.

## Rebuild

```bash
python3 -m venv /tmp/venv312 && /tmp/venv312/bin/pip install kokoro-onnx soundfile numpy scipy matplotlib pillow faster-whisper
# Kokoro's model files: kokoro-v1.0.onnx and voices-v1.0.bin from the kokoro-onnx releases, in /tmp/kokoro/
# fonts: Inter (Debian/Ubuntu package fonts-inter); ffmpeg and espeak-ng from apt
cd desktop-lpbf/media/35k-options
/tmp/venv312/bin/python scenes.py          # script.md
/tmp/venv312/bin/python narrate.py tts     # narration, about 1 min a changed passage on two cores
/tmp/venv312/bin/python slides.py          # pictures
/tmp/venv312/bin/python compose.py         # /tmp/35k/35k-options.mp4
/tmp/venv312/bin/python narrate.py check   # optional: transcribe it back
/tmp/venv312/bin/python captions.py        # captions.en.srt (about 1 min)
python3 describe.py                        # description.md, after pushing (its links are pinned to HEAD)
```

## Look and sound

- Type: Inter. Titles 64 px; all other text at least 48 px on the 1080p frame (the slide helpers refuse smaller).
- Colors: the dataviz skill's reference palette on white, checked with its `validate_palette.js` (blue #257de0,
  orange #f47230, aqua #00b894; worst color-vision-deficiency ΔE 12.6). Orange and aqua are under 3:1 on white, so
  every mark in them carries a text label in ink.
- One axis a chart, no dual axes; the $35,000 line is drawn on every chart of totals.
- Narration: Kokoro `af_heart` at speed 1.0, about 170 words a minute. Acronyms are spelled out for the voice
  (`narrate.SAY`), and nothing on screen is read aloud word for word.
- Question cards hold 2 s longer than the narration so a viewer can pause.
