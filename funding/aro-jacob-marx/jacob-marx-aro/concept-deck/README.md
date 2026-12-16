# Concept deck: four ideas, seventeen slides

The research menu Jacob Marx asked for ("three or four ideas on a few slides, each mapped out with an image"). Sterling's
spec (private PR 90, 2026-10-06): for each of the four ideas, three slides before the video slide, one each for the overarching
challenge, prior work and where it stops short, and the question we'd try to answer. No title slide. Second pass
(2026-10-07): far less text on the slides, and every animation full screen, corner to corner, with no title or text.

**Third pass (2026-10-07): the ideas themselves changed.** Sterling asked to "pay attention to what he says and refine
(or even completely change) your ideas accordingly". At the 1:20 PM follow-up Marx said ODS is "not a good fit for the
program right now", metal AM is nearly out of his program, and he wants challenges "so much broader than just a single
material system", with AM "as the tool, but not necessarily the end product". So the two ODS routes and the two LPBF
add-ons became four questions about what happens to a powder, from the liquid to the part, each with a new animation.
[`../refined-ideas/README.md`](../refined-ideas/README.md) says what he said, what changed and why. The ODS and
LPBF-field version of the deck, `ods-lpbf-concept-deck.pptx`, is not in this copy.

**Fourth pass (2026-10-07): theory, simulation and experiment.** Sterling asked for Edison to pick the simulation
methods (CALPHAD especially, CFD, and whatever else fits), for simple open-source runs with the commercial tools
noted, for the preliminary results to go into the videos, and for the deck to say how theory, simulation and
experiment work toward the overarching goal (the simulation notes, not in this copy). So:
- each question slide now has a **theory → simulation → experiment strip** under its three cards, one line per column,
  and its notes carry the tools (open source now, commercial at scale), the preliminary numbers and what the experiment
  adds;
- each animation ends with two or three **"Preliminary" steps** showing the computed results;
- a **closing slide** (17) sets the four ideas side by side: "Theory says where to look, simulation what to expect, and
  the experiment decides". Drop it to get back to 16.

- [`concept-deck.pptx`](concept-deck.pptx): 16:9, native editable text. The concept MP4s (not in this copy;
  H.264, 1280 × 720, 15 fps, the same 16:9 as the slide) fill the
  video slides, with each GIF's still as the poster frame. Each video starts on its own when its slide comes up.
- [`slides/`](slides/): one PNG preview per slide (LibreOffice render; the poster frame stands in for the video), and
  [`contact-sheet.png`](contact-sheet.png), all seventeen at a glance.
- [`make_concept_deck.py`](make_concept_deck.py): builds both. What the slides show is its `ON_SLIDE` dict; the long
  form that goes into the speaker notes is its `IDEAS` list.

## The slides

| Idea | Challenge | Prior work | Question | Animation |
|---|---|---|---|---|
| 1. Capture: what a freezing droplet captures (one law for second-phase capture across metals and particles) | [1](slides/slide-01-capture-challenge.png) | [2](slides/slide-02-capture-prior-work.png) | [3](slides/slide-03-capture-question.png) | [4](slides/slide-04-capture-video.png) `capture_map` |
| 2. Selection: which phase a freezing droplet selects (phase-selection maps from size-sorted droplets) | [5](slides/slide-05-selection-challenge.png) | [6](slides/slide-06-selection-prior-work.png) | [7](slides/slide-07-selection-question.png) | [8](slides/slide-08-selection-video.png) `phase_map` |
| 3. Inheritance: what the powder passes on through consolidation, with and without a 9 T field | [9](slides/slide-09-inheritance-challenge.png) | [10](slides/slide-10-inheritance-prior-work.png) | [11](slides/slide-11-inheritance-question.png) | [12](slides/slide-12-inheritance-video.png) `split_melt` |
| 4. Shape: when a powder's shape stops mattering (fluidized bed as the instrument) | [13](slides/slide-13-shape-challenge.png) | [14](slides/slide-14-shape-prior-work.png) | [15](slides/slide-15-shape-question.png) | [16](slides/slide-16-shape-video.png) `shape_memory` |
| All four: theory, simulation, experiment | | | | [17](slides/slide-17-approach.png) (closing slide, no video) |

- **Challenge slides:** the challenge as a headline, three one-line points (the last is usually "why now"), and a
  references line.
- **Prior-work slides:** the gap as the headline, then four rows: what was done, with author and year, and where it
  stops short.
- **Question slides:** the question as the headline, then three cards (what we'd vary, what we'd measure, what would
  falsify it), a theory → simulation → experiment strip, and a references line.
- **Video slides:** the MP4 alone. The YouTube link and the animation's steps with their time ranges (from the
  `out/*.json` files next to the GIFs) are in the notes.
- **Speaker notes** on every text slide: the long form, **what Marx said that the idea answers** (quoted, with times
  from the transcripts), the fit with ARL-BAA-0013, the vary/measure/controls detail, the first step, and full
  citations.

## References on the slides

As Sterling asked (private PR 90, 2026-10-06), the three slides before each video cite articles found by the Edison queries and
by full-text library searches. The slides carry short forms; each slide's notes have the full
citations.

- **Edison:** the overarching-challenge follow-ups, which are not in this copy
  (00 ranks the three challenges behind ideas 1 to 3; 03 is the sphericity answer behind idea 4), the feedstock answers in
  [`../feedstock-challenges/edison/`](../feedstock-challenges/edison/) (09 and p4 on particles and freezing fronts, 07 on
  what survives consolidation), the first set of Edison results, also not in this copy (04 on fields and grain
  boundaries, 05 on cooling-rate cartography, 06 on the fluidized bed), and the two queries for this pass in
  [`../refined-ideas/edison/`](../refined-ideas/README.md).
- **Full texts:** the papers listed in [`../feedstock-challenges/papers/`](../feedstock-challenges/papers/README.md)
  (Asthana and Tewari 1993, Stefanescu 1988, Shangguan 1992, Shi 2019, Chen 2015, Martin 2017,
  Lin 2019, Chen 2017, Lavernia and Srivatsan 2010, Perepezko 2004, Munir 2006, Saptarshi 2022, Anderson 2018), and two
  papers from awards in Marx's own program found in the [portfolio search](../portfolio/README.md): Mohammed 2023
  (Agarwal, ultrasonic cavitation casting) and AlMahri 2023 (Wadley and Deshpande, vibrated granular packings).

## Rebuilding

```bash
pip install python-pptx pillow imageio-ffmpeg   # imageio-ffmpeg only if the MP4s have to be rendered
python funding/aro-jacob-marx/jacob-marx-aro/concept-deck/make_concept_deck.py             # deck only
python funding/aro-jacob-marx/jacob-marx-aro/concept-deck/make_concept_deck.py --previews  # plus slides/*.png (needs soffice, pdftoppm)
```

Install `fonts-crosextra-carlito` (Calibri's metric-compatible twin) before building: the script measures each headline
with it to place the body a fixed distance below it, and LibreOffice uses it for the previews, so their line breaks
match PowerPoint's.

The deck embeds the concept MP4s, the same files that went to YouTube. The MP4s and the GIFs they were rendered from
are not in this copy, so the deck can't be rebuilt from DAL as it stands; the YouTube links are the `YOUTUBE` dict
in the script. If an MP4 is missing, the script renders it from the GIF with
`ffmpeg -i x.gif -movflags +faststart -pix_fmt yuv420p -vf fps=15 -c:v libx264 -crf 23`. After re-rendering a GIF,
re-render its MP4 (and re-upload it) before rebuilding, so the deck and YouTube carry the same version.

Autoplay is PowerPoint's own timing markup for Playback > Start: Automatically (one after-previous media call per video
slide), which python-pptx can't set directly. It was checked by rendering through LibreOffice, not by opening the deck
in PowerPoint. If PowerPoint offers to repair the file, set `AUTOPLAY = False` in the script and rebuild; the videos then
play when clicked.
