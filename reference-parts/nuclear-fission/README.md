# Nuclear fission: metal AM reference parts

A catalog of real metal parts made by additive manufacturing (AM) for nuclear fission: light-water reactor fuel
hardware, plant pumps, valves and spares, and advanced-reactor and national-lab parts. Each part has its sources,
its role in the larger system, its requirements and qualification route, the regulator and code route, and a
graded CadQuery reconstruction with an FT-1 fit. Issue [576](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/576),
one of seven fields under issue [569](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/569); the method and
tools are those of [aerospace-am-reference-parts](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts).

<!-- status:begin -->
**Status (2026-12-18):** 64 cataloged parts, all reconstructed (grade B 7, C 22, D 35). Of the 64, 13 are in
service, 2 are in production (Westinghouse's VVER-440 flow plates, made in series since 2023, and KSB's one-off
impeller for a nuclear plant), 20 have been tested and 29 are in development. FT-1 print pieces are cut for 16
parts ([`PRINT_FIRST.md`](PRINT_FIRST.md)), three candidate anchor parts are in [`ANCHORS.md`](ANCHORS.md), the
context view is a still and a turntable GIF, and five Edison literature searches are in `edison/`. Counts by system,
process, material, status and regulator are at the top of [`catalog.md`](catalog.md).
<!-- status:end -->

![17x17 fuel assembly with the printed bottom nozzle and thimble-plugging device](context/fuel_assembly_context.png)

*Context view ([`context/`](context/README.md)): a Westinghouse-type 17x17 PWR fuel assembly to scale, with the
printed debris-filtering bottom nozzle (Farley) and thimble-plugging device (Byron 1) in place. The rods, grids and
top nozzle are ghosted.*

## Layout

| Path | What |
|---|---|
| [`catalog.md`](catalog.md), `catalog.csv` | one row per part. The CSV has the aerospace catalog's columns exactly, in the same order, plus `field` and `regulator`, so the fields' catalogs merge |
| `catalog_source.jsonl` | the catalog's source data, one JSON object per part; `build_catalog.py` writes both catalog files from it and each part's `part.yaml` |
| [`gallery.md`](gallery.md) | every render, grouped by system, with grade, FT-1 fit and linked sources (`build_gallery.py`) |
| [`qualification.md`](qualification.md) | how printed parts get into reactors: NRC routes and guidance, ASME Section III code cases (PM-HIP, LPBF, wire DED, Division 5), and irradiation data on AM 316L, 316H, 718, Grade 91 and ODS steels |
| [`PRINT_FIRST.md`](PRINT_FIRST.md) | the parts to print first on FT-1, with the reasons and links to the cut pieces |
| [`ANCHORS.md`](ANCHORS.md) | three candidate anchor parts for the market, letter-of-intent and twin-campaign wave |
| `context/` | the field's context view: a 17x17 PWR fuel assembly with its printed parts, the rest ghosted (a still and a turntable GIF) |
| `<slug>/` | one folder per part: `build.py` (parametric CadQuery), `part.yaml` (every dimension with its source and uncertainty, model extents, FT-1 fit), `RECONSTRUCTION.md` (what is known, what was assumed, grade) and `render.png` (isometric view and half section, with a scale bar) |
| `<slug>/print/` | where present: FT-1-sized pieces cut from the reconstruction (`.png` preview and `.json`; their `.step`/`.stl` are in the release zip) |
| `nf_common.py`, `nf_shapes.py` | field helpers: the 17x17 lattice and extra alloy densities; parametric builders for impellers, perforated plates and flanged elbows |
| `build_catalog.py`, `build_gallery.py`, `make_print_sections.py`, `rank_print_candidates.py` | the aerospace repo's scripts at commit `561a5fa`, adapted for this field (each says what changed in its header) |
| `edison/` | the Edison literature searches behind the catalog (queries, answers, references, full trajectories) and `run_edison.py` |
| `_research/recon_hints.jsonl` | the dimension notes gathered for each reconstruction, before modeling |
| [`_research/search_trail.md`](_research/search_trail.md) | how the parts were found, what was left out and why (naval, marine, space, fusion, non-metal), sources that could not be read, and leads for a follow-up search |

The shared library is `../_lib/refpart.py` and `../_lib/runbuild.py`: byte-for-byte copies of the aerospace repo's
files at commit [`561a5fa`](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts/tree/561a5fa56a93718f6a9e7147e54f46e1080f60ee/_lib),
kept unchanged so every field's copy is identical. Field additions live in this folder.

## STEP and STL files

To keep this folder small in git, the full-scale `<slug>.step` and `<slug>.stl` files and the `print/` pieces'
STEP and STL files are not committed (see `.gitignore`). They are published as one zip,
`reference-parts-nuclear-fission.zip` (with its sha256), on the draft release
[**`reference-parts-nuclear-fission`**](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases) of this
repository. Paths inside the zip match this folder. While the release is a draft, only repository members can see it;
once it is published, it is at `releases/tag/reference-parts-nuclear-fission`. Running a part's `build.py`
regenerates its STEP and STL exactly.

## How sure each reconstruction is

Grades follow FT-1's `FIDELITY.md`, as in the aerospace repo:

| Grade | Geometry comes from |
|---|---|
| A | the maker's CAD |
| B | a dimensioned drawing, a table of dimensions, or dimensions stated in the text |
| C | photos or figures, scaled from a known dimension |
| D | the stated envelope (or a typical part of its class) and a plausible shape |

Fuel hardware has a useful anchor: the 17x17 lattice (rod pitch, guide-thimble pattern and tube sizes) is public
in the AP1000 Design Control Document and the MIT BEAVRS benchmark, so a photo of a printed nozzle or plug can be
scaled from the lattice it must fit. Every dimension in a `part.yaml` names its source (a tag such as `S2 fig. 4`, or
`est.` with the reasoning) and its uncertainty. Features drawn without evidence (internal channels, blades,
meshes) are labeled plausible in each `RECONSTRUCTION.md`.

## FT-1 fit

`ft1_fit()` in `_lib/refpart.py` tries each of the part's three axes vertical and every 1 degree turn on each of FT-1's beds with a 2 mm
margin (T3 plate 108 x 47 mm usable and 11 mm tall; D40 plate 35.8 mm and 15 mm; D25 sleeve 20.8 mm and 15 mm). It
flags walls under 0.40 mm and holes under 0.80 mm as near FT-1's resolution (our estimates from the 76 um spot).

## Rebuilding

The builds need Python 3.12 with CadQuery 2.8, VTK 9, numpy, scipy, trimesh, PyYAML and Pillow, and a virtual
display for the renders (`Xvfb :97 -screen 0 1280x1024x24 &`). From `reference-parts/`:

```bash
python _lib/runbuild.py nuclear-fission/<slug>     # one part (at most 3 builds at once, 3 GB each)
cd nuclear-fission
python build_catalog.py                              # catalog.csv and catalog.md
python build_gallery.py                              # gallery.md
python make_print_sections.py <slug>                 # that part's print/ pieces
python rank_print_candidates.py                      # print-first ranking
```

## What is in and out of scope

- **In:** every documented, real metal AM part for fission that is in service, qualified, in qualification
  testing or built as a prototype, in any process and material; PM-HIP appears once, for context, labeled "not AM".
  Two rows are labeled as less than that: Framatome's graded debris filter is a patent-only design (US 12,412,673),
  kept next to Framatome's in-reactor printed filters because no source clearly shows those (Ringhals 4); and no source shows the
  parts Framatome put into Gösgen, so that row's reconstruction is a representative test-rod sample segment.
- **Out:** naval nuclear propulsion entirely, and marine propulsion reactors (the RITM-200 printed impeller and
  terminal box, certified by the maritime register, were left out); fusion (issue 577) and non-nuclear energy
  (issue 578); anything marked CUI, export-controlled or distribution-limited (one set of utility slides marked
  "Confidentiality C2" was not used); a printed heat exchanger from a Chinese institute whose end use is not
  stated and which also designs naval reactors.

## Sources and copyright

Every number in the catalog carries a source tag (`[S1]`) pointing at the row's own source list, or is marked
`(est.)`. Only public information was used. NRC ADAMS documents that refuse automated clients were read through a
normal browser on the lab's network. No third-party image is committed: photos are cited by link and figure, and
the renders are our own work. Publisher papers are linked by DOI, not copied. The catalog names no individuals:
sources are cited by title, organization and date. Some source URLs (conference-paper and slide file names) and the
Edison reference lists carry authors' names as published.

## Sibling fields (issue 569)

Maritime and Navy (#574) · Defense, land and munitions (#575) · **Nuclear fission (#576)** · Fusion (#577) ·
Power generation and other energy (#578) · Medical implants and patient-specific devices (#579) · Medical
instruments, dental and other devices (#580).
