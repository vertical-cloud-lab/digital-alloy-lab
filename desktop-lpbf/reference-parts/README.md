# Aerospace reference parts made by metal AM (issue 430)

A catalog of real aerospace parts made by laser powder bed fusion (LPBF) and other metal additive
manufacturing processes. For each part it records what the part does in its system, what it has to withstand
and how it was qualified. Each part also has a CAD reconstruction, so the lab can print its own test versions
on FT-1 (`desktop-lpbf/fast-track/` on the `claude/desktop-lpbf-fast-track` branch, PR 294).

<!-- status:begin -->
**Status (2026-12-13):** 174 cataloged parts, each with a reconstruction: grade A 0, B 2, C 69, D 103. Fourteen
parts have ready-to-print FT-1 pieces in their `print/` folders, and [`PRINT_FIRST.md`](PRINT_FIRST.md) lists
the ten to print first. Counts by system, process, material and status are at the top of
[`catalog.md`](catalog.md).
<!-- status:end -->

## Layout

| Path | What |
|---|---|
| [`catalog.md`](catalog.md), `catalog.csv` | one row per part: maker, system role, process, machine, material, post-processing, size, mass, orientation, parts replaced, savings, requirements, qualification, status, sources (links, dates, figures), FT-1 fit |
| `catalog_source.jsonl` | the catalog's source data, one JSON object per part; `build_catalog.py` writes both catalog files from it and from each part's `part.yaml` |
| [`gallery.md`](gallery.md) | every render, grouped by system, with its grade, FT-1 fit and linked sources (`build_gallery.py`) |
| [`PRINT_FIRST.md`](PRINT_FIRST.md) | the ten parts to print first on FT-1, with the reasons and links to the cut pieces |
| `<slug>/` | one folder per part: `build.py` (parametric CadQuery), `<slug>.step` and `<slug>.stl` (full scale, mm), `part.yaml` (every dimension with its source and uncertainty, model extents, FT-1 fit), `RECONSTRUCTION.md` (what is known, what was assumed, grade) and `render.png` (an isometric view and a half section, with a scale bar) |
| `<slug>/print/` | where present: FT-1-sized pieces cut from the reconstruction (`.step`, `.stl`, a preview `.png`, and a `.json` with the size, bed and fine features) |
| `make_print_sections.py` | cuts the `print/` pieces; the `SECTIONS` table near its top says which box, cylinder or whole part each piece keeps, and at what scale |
| `rank_print_candidates.py` | scores every reconstruction for printing first (grade, flight or production status, FT-1 fit, material, fine features) |
| `_lib/refpart.py` | shared code: `Dim` records, FT-1 beds and thresholds, the fit search, export, render and `part.yaml` writer |
| `_lib/runbuild.py` | runs `build.py` files at most three at a time, each capped at 3 GB |
| `edison/` | the Edison literature searches behind the catalog (queries, answers, references, full trajectories) |

## How sure each reconstruction is

Grades follow FT-1's `FIDELITY.md`:

| Grade | Geometry comes from |
|---|---|
| A | the maker's CAD |
| B | a dimensioned drawing, a table of dimensions, or dimensions stated in the text |
| C | photos or figures, scaled from a known dimension |
| D | the stated envelope (or a typical part of its class) and a plausible shape |

Every dimension in a `part.yaml` names its source (a source tag such as `S2 fig. 4`, or `est.` with the reasoning)
and its uncertainty. Internal channels, lattices and cooling passages are drawn plausibly where no source shows
them, and each `RECONSTRUCTION.md` labels them as such. A grade D part is useful for its size, mass and print
behavior, not as a copy of the real part.

## FT-1 fit

`ft1_fit()` in `_lib/refpart.py` tries every face down and every 1 degree turn about the vertical on each of FT-1's
beds, keeping a 2 mm margin to each edge (our estimate):

| Bed | Usable area | Build height |
|---|---|---|
| T3 plate, 112 x 51 mm | 108 x 47 mm | 11 mm |
| D40 plate, 39.8 mm | 35.8 mm circle | 15 mm |
| D25 sleeve, 24.8 mm | 20.8 mm circle | 15 mm |

It records the largest scale that fits on each bed and flags fine features against the 76 um spot: walls under
0.40 mm are near FT-1's resolution and under 0.20 mm below it; holes and channels under 0.80 mm are near (hard to
clear of powder) and under 0.40 mm below. These thresholds are our estimates, not FT-1 measurements. A part that
doesn't fit at full size gets a scale that does and, where it helps, a full-size section in `print/`.

## Rebuilding

The builds need Python 3.12 with CadQuery 2.8, VTK 9, numpy, scipy, trimesh, PyYAML and Pillow, and a virtual
display for the renders (`Xvfb :97 -screen 0 1280x1024x24 &`).

```bash
python desktop-lpbf/reference-parts/_lib/runbuild.py desktop-lpbf/reference-parts/<slug>   # one part (or several)
python desktop-lpbf/reference-parts/build_catalog.py                                      # catalog.csv and catalog.md
python desktop-lpbf/reference-parts/build_gallery.py                                      # gallery.md
python desktop-lpbf/reference-parts/make_print_sections.py <slug>                         # that part's print/ pieces
python desktop-lpbf/reference-parts/rank_print_candidates.py                              # print-first ranking
```

`runbuild.py` keeps at most three builds running at once and stops each at 3 GB (set `REFPART_PYTHON` if CadQuery
lives in a different environment). Running a `build.py` directly also works but has no limits.

## Sources and copyright

Every number in the catalog carries a source tag (`[S1]`) that points to the row's own source list, or is marked
`(est.)`; a few say in words where they come from (a press report, a search summary) when the page itself could not
be read. Images are committed only if they are public domain (US government works, US patent drawings) or openly
licensed (CC BY, CC BY-SA, CC0), with the license recorded; the two MOXIE photos are JPL images, under JPL's image use policy
(any use, with credit). Everything else is cited by link and figure number, and copies kept for reference live in
the lab's private vendor cache under `reference/aerospace-am/<slug>/`. The
renders are our own work. Only public information was used: nothing export-controlled, proprietary or
confidential, and no page behind a login or captcha.
