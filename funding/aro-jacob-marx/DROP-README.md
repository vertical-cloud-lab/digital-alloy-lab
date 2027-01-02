# Jacob Marx (ARO) and the lab's feedstock work: a copy for DAL (Dec 15, 2026)

> This was the drop's `README.md`, renamed when the drop was added to DAL. The folder's entry point is now
> [`README.md`](README.md).

Sterling asked for this copy so that digital-alloy-lab has the Army Research Office thread behind its
feedstock work. Jacob Marx is the ARO program manager for Synthesis and Processing of Materials
(ARL-BAA-0013), and the feedback here is his. Start with [`FEEDBACK.md`](FEEDBACK.md).

| Path | What it is |
|---|---|
| [`FEEDBACK.md`](FEEDBACK.md) | His Oct 6 feedback (talk, Q&A, one-on-one), his Dec 15 reply declining the STIR, and why pitch A probably missed (inference) |
| [`jacob-marx-aro/menu-2026-12/`](jacob-marx-aro/menu-2026-12/README.md) | The new four-idea research menu: README, the 6-slide deck (PDF, PPTX, PNG previews), its figures and their scripts, the Edison results, and the routes analysis with the ARL topic texts |
| [`jacob-marx-aro/stir-white-papers/`](jacob-marx-aro/stir-white-papers/README.md) | Pitch A (the STIR white paper he declined) and the one-page pitches B and C, rebuilt for this copy (see below) |
| [`jacob-marx-aro/refined-ideas/`](jacob-marx-aro/refined-ideas/README.md) | How the ideas changed after his Oct 6 feedback, with two Edison checks |
| [`jacob-marx-aro/feedstock-challenges/`](jacob-marx-aro/feedstock-challenges/README.md) | The feedstock grand-challenge search (Edison digest and results) and the pitches it produced |
| [`jacob-marx-aro/concept-deck/`](jacob-marx-aro/concept-deck/README.md) | The October concept deck: four ideas in 17 slides, with the lab's animations |
| [`jacob-marx-aro/portfolio/README.md`](jacob-marx-aro/portfolio/README.md) | His 40-award ARO portfolio, award by award |
| [`jacob-marx-aro/ultrasonic-atomization-scope.md`](jacob-marx-aro/ultrasonic-atomization-scope.md) | Who else funds or runs ultrasonic atomization |
| [`aro-arl-jacob-marx-stir-ecp-muri.md`](aro-arl-jacob-marx-stir-ecp-muri.md) | ARO and ARL funding routes (STIR, ECP, MURI) from the BAA |
| [`STAGING-MANIFEST.md`](STAGING-MANIFEST.md) | The sha256, source commit and purpose of every file (the drop's `MANIFEST.md`) |

## What was left out or changed

- **Contact details.** There are no e-mail addresses or phone numbers here, for him or anyone else.
  The ARL topic texts and the routes table give TPOC names only.
- **Left out entirely.** Sterling's e-mails to him are not here: the cover e-mail that sent pitch A, its
  Outlook screenshot, and the draft reply to the Dec 15 e-mail. Neither are the raw transcripts of the
  talk and the one-on-one (`FEEDBACK.md` summarizes them) or the funding-tracker note.
- **Budgets.** Only totals appear, rounded to the nearest $500. Each of the three pitches is $60,000:
  labor only, with F&A included. Salary, wage and rate detail is left out.
- **Journal figures.** Neither source paper is openly licensed (Crossref lists no Creative Commons
  license for either):
  - Yang and Li, *J. Manuf. Sci. Eng.* 129, 497 (2007),
    [doi:10.1115/1.2714583](https://doi.org/10.1115/1.2714583): Fig. 1 (the setup), Fig. 2b (SEM,
    2 wt% SiC) and Fig. 5a (strength);
  - Chen et al., *Nature* 528, 539 (2015),
    [doi:10.1038/nature16445](https://doi.org/10.1038/nature16445): Fig. 1b (SEM, 14 vol% SiC) and
    Fig. 1c (the pair potential).

  Each panel cropped from them was replaced by a captioned placeholder of the same size. The
  original scripts then rebuilt everything that used those panels: the pitch A figure, the three
  white papers (PDF, .docx and previews) and the Li-group background slide (PNG and PPTX).
- **Papers.** The full-text PDFs behind `feedstock-challenges/` aren't here.
  [`papers/README.md`](jacob-marx-aro/feedstock-challenges/papers/README.md) lists them by DOI.
- **Links.** Links into the private source repo were rewritten when the drop was added to DAL: to the
  file's path here where it was sent, and to plain text where it wasn't.

## Rebuilding

- **White papers:** in `jacob-marx-aro/stir-white-papers/`, run
  `python make_li_figure.py && python build_white_papers.py`. This needs matplotlib, python-docx,
  pymupdf and LibreOffice.
- **Li-group slide:** `python jacob-marx-aro/feedstock-challenges/li-group-slide/make_li_slide.py`.
- **Menu deck:** `jacob-marx-aro/menu-2026-12/deck/make_figures.py`, then
  `make_deck.py --jars J --sem S --composite C`. The three inputs are DAL's own images: the k7m2q9
  sieved-jars photo, `sem_2548x_particle.png` and `cu_prelim.pdf`. `deck/figs/README.md` gives the DAL
  commit for each, and the crops the deck uses are already in `deck/figs/`.
