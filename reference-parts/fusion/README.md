# Fusion reference parts: metal AM parts in fusion devices, with CAD reconstructions

Issue [577](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/577), one of seven field threads under
issue [569](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/569) that extend the aerospace catalog in
[vertical-cloud-lab/aerospace-am-reference-parts](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts)
to other fields. The sibling threads are
[574](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/574) (maritime and Navy),
[575](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/575) (defense, land and munitions),
[576](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/576) (nuclear fission),
[578](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/578) (power generation and other energy),
[579](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/579) (medical implants) and
[580](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/580) (medical instruments and dental).

This folder catalogs real fusion parts made by metal additive manufacturing: parts installed in a fusion device,
qualified, or in qualification testing (as components or component mock-ups), in any process and any material. For each part it
records what the part does in its system, what it has to withstand (heat flux, neutron dose, coolant temperature and
pressure), how it was tested and where the information comes from. Each part also gets a graded CadQuery
reconstruction with an FT-1 fit, so the lab can print its own test versions.

<!-- status:begin -->
**Status (2026-12-18, draft):** 38 cataloged parts, each with a reconstruction (9 grade B, 11 C, 18 D); 12 of them
were installed or tested in a fusion device. FT-1 pieces are cut for 34 of them, and [`PRINT_FIRST.md`](PRINT_FIRST.md)
picks ten to print first. [`ANCHORS.md`](ANCHORS.md) proposes three anchor part families. Counts by system, process,
material and status are at the top of [`catalog.md`](catalog.md).
<!-- status:end -->

![Printed parts in a sector of DIII-D's lower divertor: the printed tungsten tile pair in a row of ghosted conventional tiles, and the DiMES port with its seven 6 mm sample buttons](context/context.png)

*Context view ([`context/build_context.py`](context/build_context.py)): DIII-D's lower divertor, schematic, with the
printed tungsten tile pair and the DiMES sample holder in place. Conventional tiles and the floor are ghosted; the
radii, tile pitch, DiMES position and head size are estimates.*

## Layout

| Path | What |
|---|---|
| [`catalog.md`](catalog.md), `catalog.csv` | one row per part, in the aerospace catalog's 42 columns plus `field` and `regulator` (below) |
| `catalog_source.jsonl` | the catalog's source data, one JSON object per part; `build_catalog.py` writes both catalog files from it and from each part's `part.yaml` |
| `gallery.md` | every render, grouped by system, with its grade, FT-1 fit and linked sources (`build_gallery.py`) |
| `PRINT_FIRST.md` | the parts to print first on FT-1, with the reasons and links to the cut pieces |
| `ANCHORS.md` | three candidate anchor part families: buyers, volume and price (sourced or estimated), what a new alloy or faster qualification would change, and the fit to the lab |
| `context/` | the context view above and the script that renders it |
| `<slug>/` | one folder per part: `build.py` (parametric CadQuery), `part.yaml` (every dimension with its source and uncertainty, model extents, FT-1 fit), `RECONSTRUCTION.md` (what is known, what was assumed, grade) and `render.png` (an isometric view and a half section, with a scale bar) |
| `<slug>/print/` | where present: FT-1-sized pieces cut from the reconstruction (preview `.png` and a `.json` with size, bed and fine features) |
| `_lib/refpart.py`, `_lib/runbuild.py` | shared code and the build runner, copied from the aerospace repo |
| `build_catalog.py`, `build_gallery.py`, `make_print_sections.py`, `rank_print_candidates.py` | the aerospace repo's tools, adapted for fusion |
| `edison/` | the Edison literature searches behind the catalog (queries, answers, references, full trajectories) |

### Files

STEP and STL files are not committed (they would push this folder past its size budget). They are in one zip,
`reference-parts-fusion.zip` (with its sha256), on the draft release
[Reference parts: fusion (STEP and STL)](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases/tag/untagged-f8c50cbfb96da18122e2)
of this repository. A draft is visible only to the repository's maintainers; once published, the release moves to
[`releases/tag/reference-parts-fusion`](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases/tag/reference-parts-fusion).
The zip keeps this folder's paths (`<slug>/<slug>.step`, `<slug>/print/<piece>.stl`). Every `build.py` rebuilds them.

## Where the tools came from

`_lib/refpart.py`, `_lib/runbuild.py`, `build_catalog.py`, `build_gallery.py`, `make_print_sections.py` and
`rank_print_candidates.py` are copies from
[aerospace-am-reference-parts at `561a5fa`](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts/tree/561a5fa56a93718f6a9e7147e54f46e1080f60ee)
(2026-12-14). The changes are small and keep the formats compatible: fusion system categories and material keywords,
fusion alloy densities, two catalog columns appended at the end, `RECONSTRUCTION.md` pointing to the release zip for
STEP and STL, and the ranking's status and material scores adapted to fusion. They live in this field's folder
(not a shared `reference-parts/_lib/`) so the seven field threads can't collide.

## Catalog columns

The CSV keeps every aerospace column with the same name and meaning, and adds two at the end:

- **`field`**: `fusion` for every row here.
- **`regulator`**: the licensing route that applies where the part is used (table below).

Fusion requirements go in the aerospace columns as follows (the markdown relabels them; the CSV names are unchanged):

| Requirement | Column |
|---|---|
| surface heat flux (MW/m2), transient loads (ELMs, disruptions), EM loads, neutron dose (dpa) or fluence | `req_loads` (and `req_vibration` for transients where useful) |
| thermal cycles (for example 500 pulses at 20 MW/m2) | `req_fatigue_life` |
| surface, structure or coolant temperature | `req_temperature` |
| coolant pressure | `req_pressure` |
| coolant type, temperature, pressure and velocity; vacuum, plasma, tritium, liquid metal | `fluids` |
| exposure or service in a fusion device | `flight_history` (shown as "In-device history") |
| system | `system_category`: `divertor`, `first-wall`, `blanket`, `vacuum-vessel`, `magnet`, `heating`, `diagnostics`, `fueling`, `inertial` |

## Regulators

| Where the part is used | `regulator` value (short form) | Basis |
|---|---|---|
| Commercial fusion machines in the US (CFS, Type One and others) | NRC byproduct-material framework (10 CFR Part 30), licensed by the Agreement State | The NRC decided in 2023 to regulate fusion machines under its byproduct-material framework; the ADVANCE Act (2024) required it, and the proposed rule "Regulatory Framework for Fusion Machines" was published on 2026-02-26 ([Federal Register 2026-03865](https://www.govinfo.gov/content/pkg/FR-2026-02-26/html/2026-03865.htm); [NRC fusion machine page](https://www.nrc.gov/materials/fusion-machine)) |
| DOE-owned facilities (DIII-D, NSTX-U, national labs) | DOE oversight (est.); NRC framework for commercial use | Our reading: DOE oversees its own facilities under the Atomic Energy Act; not checked against a DOE order, so marked (est.) |
| ITER (France) | ASNR (formerly ASN); ITER is basic nuclear installation INB 174 | [ITER: nuclear safety](https://www.iter.org/node/15915); ASN decision 2013-DC-0379 |
| UK machines (UKAEA, STEP, Tokamak Energy, First Light Fusion) | Environment Agency and HSE; the Energy Act 2023 confirms fusion facilities need no nuclear site licence | [gov.uk: fusion energy environmental regulation](https://www.gov.uk/guidance/fusion-energy-environmental-regulation); [HSE: fusion](https://www.hse.gov.uk/fusion/) |
| Germany (W7-X, ASDEX Upgrade) | Radiation Protection Act (StrlSchG), state authority (est.) | not checked against a primary source |
| Japan (JT-60SA) | NRA, radioisotope (RI Act) licensing (est.) | not checked against a primary source |
| Italy (DTT) | ISIN (est.) | not checked against a primary source |
| Korea (KSTAR) | NSSC, the Nuclear Safety and Security Commission (est.) | not checked against a primary source |
| EU DEMO mock-ups | none yet (design stage); the host country's regulator (est.) | |
| Test devices without fusion neutrons (Magnum-PSI, GLADIS, HADES, JUDITH, KoHLT-EB, Kh-50, EPOS, cryogenic coil tests) | none for the test itself | |

## How sure each reconstruction is

Grades follow the aerospace repo (FT-1's `FIDELITY.md`): **A** the maker's CAD; **B** a dimensioned drawing, a table
of dimensions, or dimensions stated in the text; **C** photos or figures, scaled from a known dimension; **D** the
stated envelope (or a typical part of its class) and a plausible shape. Every dimension in a `part.yaml` names its
source and its uncertainty. Internal channels, lattices and cooling passages are drawn plausibly where no source shows
them, and each `RECONSTRUCTION.md` labels them as such.

## FT-1 fit

The same as the aerospace repo: `ft1_fit()` in `_lib/refpart.py` tries every face down and every 1 degree turn on
FT-1's beds (T3 plate 112 x 51 mm with 11 mm builds; D40 plate with 15 mm builds; D25 sleeve) with a 2 mm margin, and
flags walls under 0.40 mm and holes or channels under 0.80 mm as near FT-1's 76 um spot (our estimates).

## Rebuilding

Python 3.12 with CadQuery 2.8, VTK 9, numpy, scipy, trimesh, PyYAML, Pillow and matplotlib, and a virtual display
(`Xvfb :97 -screen 0 1280x1024x24 &`).

```bash
python _lib/runbuild.py <slug>          # one part (or several); at most 3 at once, 3 GB each
python build_catalog.py                 # catalog.csv and catalog.md
python build_gallery.py                 # gallery.md
python make_print_sections.py <slug>    # that part's print/ pieces
python rank_print_candidates.py         # print-first ranking
python context/build_context.py         # context/context.png (after diii-d-ebpbf-tungsten-divertor-tiles is built)
```

## Sources and copyright

Every number in the catalog carries a source tag (`[S1]`) pointing to the row's own source list, or is marked
`(est.)`; a few say in words where they come from (a search summary) when the page itself refused the runner or sat
behind a browser check. Publisher PDFs are not committed: papers are linked by DOI. No third-party image is committed.
Only public information is used: nothing export-controlled, proprietary or confidential, and no page behind a login
or captcha. People at companies and national labs are not named; organizations are.
