# STIR white paper for Jacob Marx (pitch A) and one-page versions of pitches B and C

For issue 89 in the private source repo. Sterling asked (2026-10-10) for the two-page ARO
STIR white paper from pitch A in
[`feedstock-challenges/`](../feedstock-challenges/README.md#three-riskier-feedstock-pitches-the-third-and-fourth-slots-of-his-research-menu),
plus one-page versions of pitches B and C so he can pick one or combine
before sending. Pitch A is the white paper Sterling sent Jacob Marx on Oct 13, 2026; he declined it on Dec 15 (see [`../../FEEDBACK.md`](../../FEEDBACK.md)). B and C were not sent.

> **Public copy for DAL (Dec 15, 2026).** The cover e-mail, the itemized budget and the journal figure panels are left out. `figs/` holds captioned placeholders in place of the panels, and the PDFs, .docx files and previews were rebuilt from them, so they differ from what was sent.

| File | What it is | Pages |
|---|---|---|
| [`pitch-a-stir-white-paper.pdf`](pitch-a-stir-white-paper.pdf) / [`.docx`](pitch-a-stir-white-paper.docx) | Pitch A, a designed particle inventory in every powder particle: the STIR white paper, with the month-3 gate, the $60K labor-only budget (total only here), and the Li-group figure (placeholders here) | 2 |
| [`pitch-b-oxide-skin-one-page.pdf`](pitch-b-oxide-skin-one-page.pdf) / [`.docx`](pitch-b-oxide-skin-one-page.docx) | Pitch B, the powder's oxide or nitride skin as a designed reactant | 1 |
| [`pitch-c-scrap-aluminum-one-page.pdf`](pitch-c-scrap-aluminum-one-page.pdf) / [`.docx`](pitch-c-scrap-aluminum-one-page.docx) | Pitch C, tramp iron in scrap aluminum: does droplet size switch the Fe phase, and does the choice survive | 1 |
| [`build_white_papers.py`](build_white_papers.py) | All three texts, the cost total, .docx rendering, PDF conversion (LibreOffice), page-count check, previews | |
| [`make_li_figure.py`](make_li_figure.py) | Figure 1: the Li-group slide's panels re-laid at page width (here, the placeholders) | |
| [`figs/`](figs/) | Captioned placeholders for the four journal panels in Figure 1, the Li-group slide rebuilt from the same placeholders, and `li-group-figure.png` | |
| [`previews/`](previews/) | PNG of every page | |

Rebuild: `python make_li_figure.py && python build_white_papers.py` (needs matplotlib, python-docx, pymupdf, and
LibreOffice's `soffice`). `--slide` puts the original 1920×1080 slide in as Figure 1 instead; the white paper then
runs past two pages, since the slide is twice as tall at page width. The documents use Times
New Roman; LibreOffice renders them with the metric-compatible Liberation Serif, so Word should break the pages in the
same places.

## Format

The BAA (W911NF-23-S-0001, Amendment 4, sec. II.D.2.c) prescribes no format. A white paper is "not expected to exceed
five (5) total pages", and should give the title, the submitter and organization, the research topic name, the topic
ID and the TPOC; the objective and approach, "including how it is innovative, and how it could substantially increase
the scientific state of the art"; "a brief cost estimate to understand a rough order of magnitude"; and biographical
information. It should also identify any restricted data. Each document's header carries the topic (Synthesis and
Processing of Materials, ARL-BAA-0013), the TPOC (Dr. Jacob C. Marx, ARO), and the submitter. Each one ends with a
no-restricted-data line.

The STIR rules that shaped the plan (sec. II.B.3.b): $60,000 or less; research "completed within nine (9) months of
award"; no capital equipment; ARO asks applicants to prioritize labor; and the work must be "'stand alone' and not
predicated on the use of any facilities other than those under the direct control of the applicant." That last rule
is why pitch A stops at the powder. It uses the rePowder and BYU's own microscopy and ICP. Printing on the
University of Utah's Aconity MIDI is in the follow-on (Early Career Program) instead.

## How pitch A changed from the feedstock note

Pitch A is written as the feedstock note had it: a size-resolved inventory of embedded particles, a full mass balance,
in-situ TiB₂ first, and a month-3 gate. But the 1:20 PM follow-up with Marx and his funded portfolio (both on
PR 90 in the private source repo) came after that note, so the white paper also follows those:

- **ODS is not the goal.** He said ODS alloys are "not a good fit for the program right now, for my side", and asked
  for problems "more than just individual" ([refined ideas](../refined-ideas/README.md)).
  So the white paper is about one capture law, with nucleants, reinforcements and dispersoids as cases. That is idea
  1 ("Capture") of the reworked menu on private PR 90.
- **A law across systems.** The transfer test (fit in Al, predict Cu without refitting) answers "so much broader than
  just a single material system".
- **AM is the tool.** Printing appears only in the follow-on, as one test of the law at melt-pool front speeds.
- **His portfolio already has ultrasound plus particles in a melt:** Agarwal, W911NF-19-1-0097
  ([portfolio](../portfolio/README.md)).
  The white paper names it and says what droplets add (front speeds that cross the pushing/engulfment transition, and
  a decade of them in one pour).
- **A falsifiable prediction from the preliminary capture calculation**
  (the capture-theory run, not in this copy).
  Front speeds after recalescence run from 6.3 mm/s (20 µm droplets) to 0.8 mm/s (200 µm). For 0.1 µm alumina
  (radius 50 nm), the Shangguan–Ahuja–Stefanescu model predicts engulfment in the finest sieve class and pushing in
  the coarser ones; the van der Waals force-balance model predicts engulfment everywhere. 2 µm particles are engulfed
  in every class under both.
- **The gate moved to dilute loading.** The feedstock note's gate was ">90% of powder particles keep a sub-micron
  dispersion at 10–20 vol% TiB₂". A commercial Al–5Ti–1B rod used neat carries only about 1.3 vol% TiB₂, so that
  gate would need a concentrated in-situ composite first. The white paper gates on capture at dilute loading: the
  mass balance closes, at least half the charged particles reach the powder, and particle position is resolved per
  sieve bin. The 10–20 vol% question becomes a later arm.
- **Gate tracer.** The gate's mass balance uses boron, not titanium. Al–Ti–B master alloys carry excess Ti as Al₃Ti
  and in solution, so Ti would not track TiB₂.

## Picking or combining

- **A alone** is the cleanest STIR. It needs no new hardware and no new gases. It answers his "through interactions,
  [or] a process-based solution" question with an interaction law, and the gate is checkable with the lab's own
  equipment.
- **A then C.** C uses the same instrument and the same size-bin method, but asks about phase selection instead of
  capture. That is Beese's "mapping phase formation" with thermal history as the axis. It fits better as an ECP aim
  than inside a $60K STIR.
- **B** carries the most prerequisite risk. AMAZEMET hasn't cleared reactive gases for this unit, oxygen would attack
  the Mo plate, and a known patent result says atmosphere barely changes Al powder oxygen. It also needs TEM/XPS, and
  its consolidation step needs a BYU furnace (pressureless sintering in N₂) to stay stand-alone. It reads best as a
  later aim after A's gate.
- Putting two pitches into one STIR would not fit nine months and $60K. The white paper's deliverables already name
  the ECP follow-on; B and C could be named there as its later aims.

## Budget (pitch A; B and C reuse it)

$60,000 for nine months, labor only (the PI and one graduate and one undergraduate research assistant), F&A
included. No equipment, materials, travel or tuition. This copy gives the total only.

**Check before sending:**

- **Tuition.** No tuition is included. Adding a semester would come out of the labor lines, because tuition is
  outside the F&A base but inside the $60K.
- **Consumables.** Master alloys, alumina powders, argon and ICP fees aren't in the budget. A full proposal that says
  they come from lab funds may count as voluntary committed cost share, so ask SPO how to word it.

## Facts to verify before sending

These came from Edison answers or earlier notes and were not re-read in full text this session:

- **Pitch A:** Xie et al. 2020 (4.2 vol% TiB₂); Chen et al. 2017 (7.6 wt%, about 4.8 vol%); Jedynak et al. 2024
  (about 3.5% SiC in induction-run powder sections against 20 vol% in the feed, an estimate from BSE images, not a
  mass balance); the Asthana and Tewari quote; Xu, Chen, Choi and Li 2012 as the van der Waals capture model; Martin
  et al. 2017 as a search for nucleants.
- **Pitch B:** Rieken et al. 2011; what US 9,551,048 and EP 3565681 B1 actually claim; "2–5 nm in flight" is Edison's
  estimate.
- **Pitch C:** Juarez-Islas, Zhou and Lavernia 1999; Monti et al. 2025; Pepi, Zander and Gillan 2018; Hyer et al.
  2021; the 210–300 µm heat-balance estimate (the selection-CALPHAD run on
  private PR 90, not in this copy).
- **Confirmed in this issue:** Li's ARO award W911NF-14-1-0644 (Cao et al. 2019 acknowledgments); Agarwal's
  W911NF-19-1-0097 (portfolio); Lin et al. 2019 quote; the Figure 1 numbers (from the slide, quoted from the papers);
  BYU's rePowder runs at 40 kHz with induction to 1300 °C and a 0–1000 ppm O₂ sensor (from the rePowder manual,
  which is not in this copy).

## Feasibility notes for pitch A

- **Loading.** A commercial Al–5Ti–1B rod used neat gives only about 1.3 vol% TiB₂, so the gate pours are dilute by
  design. The 10–20 vol% arm needs a concentrated in-situ Al–TiB₂ composite or alumina pellets.
- **Ex-situ alumina.** Getting it into the melt as pressed pellets is the known hard step: Li's group found pressed
  master-powder bars cracked and would not melt. The mass balance is built to show where the particles go if that
  happens.
- **Cu transfer test.** It assumes Cu can be run on this rePowder at about 1200 °C, inside the induction module's
  1300 °C limit. It hasn't been run in the lab yet.
- **Figure 1.** It uses the slide's four image panels and its open question, with the numbers moved to the caption.
  The slide as-is shrinks to about 6 pt text at page width. Panels are reproduced from Yang and Li 2007 and Chen et al.
  2015 with credit in the caption, which is fine for a white paper to a program manager but not for publication. In this copy they are captioned placeholders.
