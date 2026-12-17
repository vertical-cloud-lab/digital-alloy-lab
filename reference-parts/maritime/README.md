# Maritime and naval AM reference parts

Issue [574](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/574) (parent
[569](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/569)). A catalog of real metal parts made by additive
manufacturing for surface ships, the non-nuclear systems of submarines, offshore platforms and commercial shipping,
each with a graded CadQuery reconstruction and its fit on the lab's desktop LPBF machine, FT-1. It follows the
method, tools and columns of
[vertical-cloud-lab/aerospace-am-reference-parts](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts)
(read only, commit `561a5fa`), so the two catalogs merge.

<!-- status:begin -->
**Status:** work in progress (catalog draft and reconstructions being added in batches).
<!-- status:end -->

## Layout

| Path | What |
|---|---|
| [`catalog.md`](catalog.md), `catalog.csv` | one row per part, with the aerospace catalog's columns plus `field` and `regulator` (NAVSEA or the class society) |
| `catalog_source.jsonl` | the catalog's source data, one JSON object per part; `build_catalog.py` writes both catalog files from it and from each part's `part.yaml` |
| [`gallery.md`](gallery.md) | every render, grouped by system, with its grade, FT-1 fit and sources (`build_gallery.py`) |
| [`PRINT_FIRST.md`](PRINT_FIRST.md) | the parts to print first on FT-1 |
| [`ANCHORS.md`](ANCHORS.md) | three candidate anchor parts for the market, letter-of-intent and twin campaigns |
| `context/` | the field's context view: key parts in their shipboard system, with occluders ghosted |
| `<slug>/` | one folder per part: `build.py` (parametric CadQuery), `part.yaml` (every dimension with its source and uncertainty, model extents, FT-1 fit), `RECONSTRUCTION.md` and `render.png` (isometric view and half section, with a scale bar) |
| `_lib/` | `refpart.py` and `runbuild.py` from the aerospace repo, plus `marine_shapes.py` (propellers, impellers, flanged valve bodies, handwheels, drains); see [`_lib/SOURCE.md`](_lib/SOURCE.md) |
| `edison/` | the Edison literature searches behind the catalog (queries, answers, references, full trajectories) |

## CAD files (STEP and STL)

The STEP and STL files are not kept in git, to keep this folder small. They are in one zip on the draft release
`reference-parts-maritime` of this repository (link added when the release is made), and every `build.py`
regenerates its own.

## Grades and FT-1 fit

The same rules as the aerospace catalog. Grades: **A** the maker's CAD; **B** a dimensioned drawing, a table of
dimensions, or dimensions stated in the text; **C** photos or figures scaled from a known dimension; **D** the
stated envelope (or a typical part of its class) and a plausible shape. FT-1's beds: the T3 plate (112 × 51 mm,
11 mm builds), the Ø40 plate (15 mm builds) and the Ø25 sleeve, each with a 2 mm margin (our estimate).

## Scope and screening

- In scope: surface ships, the non-nuclear systems of submarines, offshore platforms and FPSOs (topside and subsea
  production equipment), commercial shipping and its spare-part programs. Downhole oil and gas tools belong to the
  energy thread (issue 578); aircraft parts flown from ships belong to the aerospace catalog.
- Public sources only. Nothing marked CUI, distribution-limited, ITAR or export-controlled was used.
- Naval nuclear propulsion is off-limits: parts in a reactor plant or its propulsion steam plant are not cataloged
  or reconstructed (see *Screened out* below).
- Weapons: parts are cataloged, but only support and sustainment parts are reconstructed.

## Rebuilding

Python 3.12 with CadQuery 2.8, VTK 9, numpy, scipy, trimesh, PyYAML, matplotlib and Pillow, and a virtual display
for the renders (`Xvfb :97 -screen 0 1280x1024x24 &`).

```bash
python _lib/runbuild.py <slug>     # one part (or several), at most 3 at once, each capped at 3 GB
python build_catalog.py            # catalog.csv and catalog.md
python build_gallery.py            # gallery.md
python make_print_sections.py <slug>
python rank_print_candidates.py
```
