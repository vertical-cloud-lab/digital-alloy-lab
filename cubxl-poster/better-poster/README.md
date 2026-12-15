# CubXL corrosion poster (#betterposter)

For Jarrett's ME EN 497R HIYER poster (15 Dec 2026) and TMS 2027, from Sterling's request on
[#306](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/306): the lab's better-poster
format, with the title on the left, a small picture at the bottom left, a 2 × 2 grid on the right
and a QR code; the story from 3D-printed copper alloys for Navy ships, to slow corrosion tests, to the
CubXL as it stands (with what Jarrett readied), to what the fast test reads. Draft 4 follows Sterling's
notes of 11 Dec on [PR 365](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/365): real
pictures instead of drawings, a stated gap with two gray references, simulated data for good and bad
alloys, and the footer of robot-arms' poster.

![The poster](poster.png)

| File | What it is |
|---|---|
| [`poster.pdf`](poster.pdf), [`poster.png`](poster.png) | HIYER's 26.7 × 20 in page (printed at 40 × 30 in) |
| [`poster-tms-48x36.pdf`](poster-tms-48x36.pdf), [`.png`](poster-tms-48x36.png) | The same layout at 1:1, 48.06 × 36 in, for TMS (check TMS's board size first) |
| [`poster.html`](poster.html) | Every word, color and position. Edit this, then run `build.py` |
| [`build.py`](build.py) | Renders the PDFs in headless Chrome and checks them: text off the page, out of its box or into other text, any line under 21 pt on the HIYER page, fonts and images loading, and the QR code decoding back to its link |
| [`make_images.py`](make_images.py) | Crops the photos (`--steps` for the top-right pictures, the DED zoom and the simulated plot only), draws the phase-fraction tile, plots the simulated polarization data and the potentiostat check |
| [`ship/`](ship/) | The Navy ship render: `render_ship.py` builds and renders it in Blender, with the anchor points for the labels |
| [`cubxl-ar/`](cubxl-ar/) | The CubXL photo with the parts still to come drawn in: `make_ar.py` matches a camera to the photo and overlays the planned deck |
| [`billboard_options.py`](billboard_options.py) → [`billboard-options.png`](billboard-options.png) | Eight titles set in the column at their real size |
| [`SOURCES.md`](SOURCES.md) | Where every number, claim and picture comes from |
| [`edison/`](edison/) | The Edison literature check and three reviews of the drafts, with every artifact |

```bash
pip install -r requirements.txt && playwright install chromium
python make_images.py      # only when a source picture changes
python build.py            # poster.pdf / .png, checks
python build.py --tms      # poster-tms-48x36.pdf / .png
```

## How it is put together

- **Layout and code:** robot-arms PR 102's HTML poster (`f33242e`), which reuses powder-doser PR 227's
  layout. The page is laid out at 48.06 × 36 in and scaled by 5/9 onto HIYER's page. The font is
  PosterSans (Lato), and every line is at least 38 pt in the layout, which is 21.1 pt on the HIYER page
  and 31.7 pt on the 40 × 30 in board.
- **Color:** a navy column for the Navy and copper as the one accent. Copper marks copper alloys, the
  fast test the CubXL automates and the parts Jarrett readied. Light copper marks the billboard's twist,
  the alloys in the funnel and the question. In the simulated plot, sea blue marks the alloy that resists
  seawater (checked with the dataviz skill's palette validator), and each line is labeled on the plot.
- **Story:** why print copper alloys for ships → the seawater soak is the slowest step → the CubXL as it
  stands, with the parts still to come drawn in, and what Jarrett readied → what the fast test reads, and
  why that's new for printed copper alloys. The column says it in one sentence, then shows the plan as a
  funnel (screen many alloys for an hour each, soak the best few for 30 days, Navy tests, then the ship)
  and asks the open question: does the hour predict the month?
- **No status stickers,** as Sterling asked on powder-doser PR 227, but no claimed results either. The
  billboard says "could help". The CubXL card says "We're setting up", and the parts not built yet are
  drawn see-through. The plot says "Simulated", and the column ends on the question.

## Principles applied

From byu-vcl PR 495 (`principles.md` and the poster skill), Sterling's reviews on powder-doser PR 227 and
robot-arms PR 102, and his request on #306:

- **Message, not topic.** The billboard is one 13-word sentence, and each card's heading is a sentence.
- **Doumont and #betterposter over the HIYER template.** Labels sit on the figures, there are no legends,
  one font and one accent color.
- **No issue numbers on the poster.** The only gray text is the picture credits and the two references
  for the gap, which Sterling asked for in brief gray text. The other sources are in [`SOURCES.md`](SOURCES.md).
- **Real pictures where we have them** (Sterling, 11 Dec): the lab's own atomizer, calculation and CubXL
  photo, openly licensed photos of DED and of a coupon in seawater (credited on the poster, listed in
  the repo's `THIRD_PARTY_ASSETS.md`), and a render instead of a flat drawing of the ship.
- **Labels at least 38 pt** in the layout. The QR code is labeled with what the reader gets.
- **Headshots with names** (student first, PI last), both logos and the HIYER acknowledgment.
- **About 300 words** in total, counting every label, tick, credit and name: the same as draft 3, though
  draft 4 has more pictures.

## Rubber-ducking with Edison

| Task | What it said | What changed |
|---|---|---|
| [`literature-1-corrosion-tests`](edison/literature-1-corrosion-tests/answer.md) | Immersion runs 30–90+ days. Salt fog correlates poorly with seawater service. Electrochemistry takes minutes to hours but is manual. Automated platforms run about 26 min per alloy or 8 specimens in parallel. DED NAB keeps β′. One printed propeller is already on a minehunter. DOIs checked on Crossref | "30 days" is the short end. The other facts went into SOURCES and the talking points |
| [`rubber-duck-1-cold-read`](edison/rubber-duck-1-cold-read/answer.md) (blind) | The story read why → problem → solution → progress. But "By morning" and "8 a night" read as achieved, and "ready" overclaims | Pictograph renamed. "about 8 spots a night". Frames labeled as animation. "readied three pieces". The question moved up into the column |
| [`rubber-duck-2-figures-flow`](edison/rubber-duck-2-figures-flow/answer.md) | Card-by-card figure critique. The ship card needs a hand-off ("but printed alloys need new tests"). Write "copper alloys", not "copper". Fewer jargon labels. Set the fast test apart. Darker gray. Smaller logos. It ranked the titles | All applied, except swapping the bar chart for a table (the same review said the long black bar reads well, and a table would lose the to-scale contrast) and turning the billboard into a question (option 7 on the sheet) |
| [`rubber-duck-3-cold-read-draft2`](edison/rubber-duck-3-cold-read-draft2/answer.md) (blind) | From the title alone it got the message, and it read the cards in order as why → problem → solution → progress. "By morning" still sounded achieved, "each printed alloy" sounded like a rule, and "the robot lifts" sounded demonstrated. It asked for a question as the title again | "By morning" became "Goal: 1 night" (against "30 days"). "But printed alloys need new corrosion tests". "The robot’s magnetic vial caps". The billboard stays as it is (option 7 is the question) |

The image uploader returned HTTP 400 for PNG and JPEG files, so the images went up as base64 text that
the agent decoded. The `.b64.txt` copies are left out of git.

## Before printing

- **Merge the PR first,** so the QR code lands on the `#corrosion` section instead of the top of the page.
- **TMS:** the accepted CubXL abstract (Ben, AI-Enabled Materials Processing) is about aqueous chemistry
  on the CubXL and doesn't mention corrosion. Check that this poster fits that slot, or treat it as a
  different poster.
- **Photos:** the CubXL photo is Ben's of 22 Sep. A new one from the same spot, straight on with the deck
  lit, would show the deck as it is now; [`cubxl-ar/README.md`](cubxl-ar/README.md) says how to redo the
  overlay. The potentiostat inset is the deck camera's view of its case top, the only photo of it we
  have; a photo of its front panel would read better.
- **Check with Jarrett:** the wording of his three labels (Potentiostat, E-stop: 4 of 4 stops, Cap seals),
  and whether he wants a different headshot.
