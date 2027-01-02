# Medical implants and patient-specific devices: metal AM reference parts

Issue [579](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/579), one of seven fields split from issue
[569](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/569). It follows the method of
[vertical-cloud-lab/aerospace-am-reference-parts](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts)
(commit [`561a5fa`](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts/tree/561a5fa56a93718f6a9e7147e54f46e1080f60ee)):
a catalog of real, named metal additively manufactured implants (cleared, approved, implanted under a custom-device
route, or in a clinical trial), with what each one does in the body, what it has to withstand, how it was cleared,
and a graded CadQuery reconstruction that the lab can print test versions of on FT-1.

Sibling fields: [574](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/574) maritime and Navy,
[575](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/575) defense, land and munitions,
[576](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/576) nuclear fission,
[577](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/577) fusion,
[578](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/578) power generation and other energy,
[580](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/580) medical instruments, dental and other devices
(surgical instruments, dental and veterinary devices are covered there, not here).

<!-- status:begin -->
**Status (2026-12-18):**

- **Catalog:** 275 products: 125 spine, 31 knee, 28 foot and ankle, 28 hip, 21 sacroiliac joint, 14 shoulder, 11 cranio-maxillofacial, 5 pelvic reconstruction, and 12 others (cranial, limb salvage, thorax, trauma).
- **Reconstructions:** all 275, graded 138 B, 35 C, 102 D, each with a render, `part.yaml` and `RECONSTRUCTION.md`. No maker
  publishes CAD for these implants, so there are no A grades.
- **Lattices:** 37 products have a solved lattice and a full-scale FT-1 lattice coupon.
- **FT-1:** 146 parts fit a bed whole at full size. Every part that doesn't has at least one full-size piece; there
  are 140 pieces from 138 parts in all.
- **Write-ups:** [`PRINT_FIRST.md`](PRINT_FIRST.md) and [`ANCHORS.md`](ANCHORS.md).
- **STEP and STL files:** in the zip on the draft release [`reference-parts-medical-implants`](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases/tag/untagged-776bff13128d11edb689).
<!-- status:end -->

## Layout

| Path | What |
|---|---|
| [`catalog.md`](catalog.md), `catalog.csv` | one row per product: maker, anatomical site, role in the body, process, machine, material, post-processing, sizes, the porous structure, requirements, regulatory record, clinical history, status, sources, FT-1 fit |
| `catalog_source.jsonl` | the catalog's source data, one JSON object per product; `build_catalog.py` writes both catalog files from it and from each part's `part.yaml` |
| `gallery.md` | every render, grouped by anatomical site, with its grade, FT-1 fit and linked sources (`build_gallery.py`) |
| `PRINT_FIRST.md` | the parts to print first on FT-1, with the reasons and links to the cut pieces and lattice coupons |
| `ANCHORS.md` | three candidate anchor parts for the market, letter-of-intent and twin-campaign wave |
| `lattice-limits.png`, `lattice-limits.csv` | every solved lattice's strut and pore size against FT-1's estimated limits (`lattice_chart.py`) |
| `context/` | the field's context view: a total hip with its printed cup in place, and an L4-L5 segment with two printed cages, bone ghosted (`hip-and-spine.png`, `hip-turntable.gif`) |
| `<slug>/` | one folder per product: `build.py` (parametric CadQuery), `part.yaml` (every dimension with its source and uncertainty, model extents, FT-1 fit, the lattice), `RECONSTRUCTION.md`, `render.png` (isometric view and half section, with a scale bar) and, where the product is porous, `lattice.png` |
| `<slug>/lattice/`, `<slug>/print/` | the representative unit cell and the FT-1 pieces (lattice coupon, full-size sections); their STEP and STL files are in the release zip |
| `_lib/refpart.py`, `_lib/runbuild.py` | copied from the aerospace repository (`_lib/` at `561a5fa`). `runbuild.py` is unchanged. `refpart.py` has one change, marked in the code: the render fits its zoom to the part's projected size, because the fixed 0.92 zoom clipped long screws and rods |
| `_lib/medlib.py` | this field's additions: implant envelopes (acetabular shell, interbody cage, tibial baseplate, cone, SI implant, wedge, plates) and the lattice solver |
| `build_catalog.py`, `build_gallery.py`, `make_print_sections.py`, `rank_print_candidates.py` | copied from the aerospace repository at `561a5fa`, with the changes listed in each file's docstring |
| `lattice_chart.py`, `note_print_pieces.py`, `check_print_notes.py` | this field's: the lattice-limits chart; the list of cut FT-1 pieces at the end of each `RECONSTRUCTION.md`; and a check that no part's print note contradicts its computed FT-1 fit |
| `_research/` | how the rows were checked: `merge_rows.py`, `merge_part_sources.py` (sources a build adds, copied into its row), `check_fda.py` (every FDA number looked up in openFDA or FDA's HDE database: `fda_check.json`), `add_later_clearances.py` (later clearances for products already listed), `recon_hints.jsonl` (the dimensions and lattice values each search pass found, with sources), and `am_wording_scan.md` (the 510(k) summaries since 2014 whose text says printed or names a printed-alloy standard, each marked as in the catalog, covered, a lead, or not printed metal). `gen_wave3_builds.py` wrote the `build.py` of the 95 spine and SI products added in the third search wave, from each product's own stated sizes (see [Generated builds](#generated-builds)) |
| `edison/` | the Edison literature searches behind the catalog (queries, answers, references, full trajectories) |

STEP and STL files are not in git (see `.gitignore`); they are in one zip on the draft release
[`reference-parts-medical-implants`](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases/tag/untagged-776bff13128d11edb689)
of this repository, with a `MANIFEST.csv` of every file's size and sha256. A draft release is visible to the
repository's members only, and its link changes when it is published; then it is the release tagged
`reference-parts-medical-implants`.

## Catalog columns

The CSV keeps the aerospace catalog's columns in the same order, so the seven fields merge with it later, and adds
two at the end: `field` (always `medical-implants`) and `regulator` (the route and number: `FDA 510(k) K162733
(2017-03)`, `FDA HDE H200001`, `CE`, `NMPA`, or a custom-made device route). Aerospace column names are kept even where
the medical meaning differs; `catalog.md` labels them for this field:

| Column | Holds here |
|---|---|
| `system_category` | anatomical site: hip, knee, shoulder, spine, sacroiliac, foot-ankle, cmf, cranial, thorax, pelvis-oncology, limb-salvage |
| `flight_history` | clinical or in-service history: patients, follow-up, fusion rates, survivorship, registry data |
| `certification` | the regulatory record in words (route, number, decision date, predicate, notified body) |
| `req_temperature` | body temperature and sterilization |
| `fluids` | the body environment (blood, synovial fluid, bone marrow) and corrosion notes |
| `test_history` | bench and animal tests (ASTM F2077, F2267, F1717, F2346, ISO 7206 and others) |

Every FDA number in the catalog was looked up in openFDA (510(k)) or FDA's HDE database by `_research/check_fda.py`;
the applicant, device name and decision date it found are in `_research/fda_check.json`.

The last search pass was mechanical. Every 510(k) summary since 2014 under the spine, SI, joint, CMF, cranial and
bone plate and screw product codes that the catalog did not already cite (3,728 summaries) was searched for printing
wording and the printed-alloy standards (ASTM F3001, F2924, F3302). The hits, and what became of each, are in
[`_research/am_wording_scan.md`](_research/am_wording_scan.md). The 26 printed products it found that the catalog
lacked now have rows, and a later clearance was added to one existing row. The five left as leads there are hybrids or
plate families whose summaries don't say which part is printed.

## How sure each reconstruction is

Grades follow the aerospace repository's rules (FT-1's `FIDELITY.md`):

| Grade | Geometry comes from |
|---|---|
| A | the maker's CAD |
| B | a dimensioned drawing, a table of dimensions, or dimensions stated in the text |
| C | photos or figures, scaled from a known dimension |
| D | the stated envelope (or a typical part of its class) and a plausible shape |

Every dimension in a `part.yaml` names its source (`S2 table 3`, or `est.` with the reasoning) and its uncertainty.
Medical device makers rarely publish drawings, so most grades come from size tables in FDA summaries, technique guides
and micro-CT papers.

**Lattices.** The outer envelope is reconstructed; the porous structure is represented by one parametric unit cell
(`medlib.Lattice`) whose cell size and strut diameter are solved so that its computed porosity and pore size match the
sourced values. Pore size is computed as the mean local thickness of the void (the sphere-fitting measure micro-CT
software reports as trabecular separation); the largest inscribed sphere and the mean void intercept (the idea behind
ASTM F1854) are reported too, because makers measure pore size in different ways. The cell type (dodecahedral,
diamond, hexagonal, octet, or a stochastic Voronoi foam) follows the maker's description where there is one, and is
labeled as an estimate where there is not. Each porous product gets a full-scale FT-1 lattice coupon
(`print/lattice-coupon.stl`): the porous layer at its published thickness on a dense base. Apart from Onkos My3D's
typical values, the solved struts run from 0.16 to 0.44 mm and the pores from 0.30 to 1.0 mm. Most sit at or below FT-1's estimated limits
([`lattice-limits.png`](lattice-limits.png)), which is what makes them good test pieces. A cell with 60 or fewer struts
also gets a STEP file (`lattice/cell.step`). Stochastic Voronoi cells are meshes only (`lattice/cell.stl`), because
the boolean union of hundreds of struts is too slow.

## Generated builds

The third search wave added 95 spine and SI products, most of them cages from small makers documented only by a 510(k) summary and their GUDID records. Rather than hand-write 95 near-identical builds, [`_research/gen_wave3_builds.py`](_research/gen_wave3_builds.py) writes one short `build.py` per product. Each calls `medlib.cage_from_dims` (eight outline kinds: ALIF, cervical, lateral, bullet, banana, expandable, corpectomy column, flat) or `medlib.threaded_si_screw` with the product's own stated length, width, height and lordosis. Where a value is not stated, it uses a typical size for the kind, marked `est.`. The grade follows: B when the footprint, height and lordosis are all stated, C when some are, D when none are.

These builds are templates. They get the envelope, the class of shape, the graft windows, the teeth and any integrated screw holes right, but not each maker's own window pattern or surface texture. A `build.py` that already exists is left alone unless `--force` is given, so hand edits survive.

Since they were generated, many have been edited by hand: a size from one GUDID record added as a source (each such build cites the record's model number), and, in a few, a different kind or product of the same row where only that one has a stated size (Innovasis TxTi, Medussa-PL, SABER-C). The BowTie build no longer uses the generator's screw: its 510(k) summary says only the interarticular implant is printed, so that is what it draws.

## FT-1 fit

`ft1_fit()` in `_lib/refpart.py` (unchanged) tries every face down and every 1 degree turn on each of FT-1's beds,
keeping a 2 mm margin: the T3 plate (112 x 51 mm, 11 mm tall builds), the D40 plate (15 mm builds) and the D25 sleeve.
It records the largest scale that fits and flags walls under 0.40 mm and holes under 0.80 mm as near FT-1's
resolution (our estimates, not FT-1 measurements).

## Rebuilding

Python 3.12 with CadQuery 2.8, VTK 9, numpy, scipy, trimesh, scikit-image, PyYAML, Pillow and matplotlib, and a
virtual display for the renders (`Xvfb :97 -screen 0 1280x1024x24 &`).

```bash
python _lib/runbuild.py <slug>        # one part (or several): at most three at once, each capped at 3 GB
python build_catalog.py               # catalog.csv and catalog.md
python build_gallery.py               # gallery.md
python make_print_sections.py <slug>  # that part's full-size print/ sections
python note_print_pieces.py           # list the cut pieces in each RECONSTRUCTION.md (rerun after any rebuild)
python rank_print_candidates.py       # print-first ranking
python lattice_chart.py               # lattice-limits.png and .csv
python check_print_notes.py           # no print note may contradict its part's computed FT-1 fit
```

## Sources, images and privacy

Only public information is used: FDA 510(k) summaries and HDE records, makers' product pages and technique guides,
peer-reviewed papers (linked by DOI), patents, and press. Nothing behind a login or captcha. Medical images are cited
by link and figure number only, from published, de-identified sources; none is committed. The renders are our own
work. No names of company staff appear; papers are cited by their authors as published.
