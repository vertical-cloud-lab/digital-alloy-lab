# Energy AM reference parts (power generation and other energy)

Issue [578](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/578), one of the seven fields of issue
[569](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/569). A catalog of real metal additive
manufacturing (AM) parts in power generation and other energy: industrial gas and steam turbines, oil and gas,
geothermal, hydrogen, fuel cells and electrolyzers, concentrated solar power and compact heat exchangers. For each
part it records what the part does in its system, what it has to withstand, how it was qualified and through which
code or standards route (`regulator`), and a graded CadQuery reconstruction with its FT-1 fit.

It follows [vertical-cloud-lab/aerospace-am-reference-parts](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts)
(read-only, commit `561a5fa`): the same tools, grades, FT-1 beds and catalog columns, plus two columns, `field` and
`regulator`. Parts already in the aerospace catalog (the Siemens SGT-400 blades, SGT-700/800 burner-tip repair,
SGT-700 IN939 guide vanes and SGT-750 burner swirler) are not repeated here.

<!-- status:begin -->
**Status (2026-12-18 12:15 UTC, end of the 2026-12-18 run):** 68 cataloged parts (counts by system, process, material and status
are at the top of [`catalog.md`](catalog.md)), each with a reconstruction: grade A 0, B 7, C 19, D 42. Thirty-five parts
have FT-1 print pieces in their `print/` folders; [`PRINT_FIRST.md`](PRINT_FIRST.md) lists the ten to print first and
the others that are cut and ready. [`ANCHORS.md`](ANCHORS.md) has the three candidate anchor parts and
[`context/`](context/) the field's context view. The STEP and STL files (206 files, a 130 MB zip, sha256 `3dffb8ee...`, refreshed 12:15 UTC)
are in [`reference-parts-energy.zip`](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases/tag/untagged-49fb49bbe9d41cd4c580)
on the draft release `reference-parts-energy`.
<!-- status:end -->

## Layout

| Path | What |
|---|---|
| [`catalog.md`](catalog.md), `catalog.csv` | one row per part, the aerospace columns plus `field` and `regulator` |
| `catalog_source.jsonl` | the catalog's source data, one JSON object per part; `build_catalog.py` writes both catalog files from it and from each part's `part.yaml` |
| [`gallery.md`](gallery.md) | every render, grouped by system, with its grade, FT-1 fit and linked sources (`build_gallery.py`) |
| [`PRINT_FIRST.md`](PRINT_FIRST.md) | the parts to print first on FT-1, with the reasons and links to the cut pieces |
| [`ANCHORS.md`](ANCHORS.md) | three candidate anchor parts for the market, letter-of-intent and twin-campaign wave |
| `<slug>/` | one folder per part: `build.py` (parametric CadQuery), `part.yaml` (every dimension with its source and uncertainty, model extents, FT-1 fit), `RECONSTRUCTION.md` and `render.png` (an isometric view and a half section, with a scale bar) |
| `<slug>/print/` | where present: FT-1-sized pieces cut from the reconstruction (`.step`, `.stl`, a preview `.png`, and a `.json` with the size, bed and fine features) |
| `_lib/refpart.py`, `_lib/runbuild.py` | shared code, copied from the aerospace repo at `561a5fa` (densities for energy alloys added; `_section()` cuts a copy so the section boolean can't make `finish()` report a valid solid as invalid) |
| `_lib/impeller.py` | closed pump and semi-open compressor impeller generators, lifted from this folder's Baker Hughes impeller models, used by the five impellers added on 2026-12-18 |
| `build_catalog.py`, `build_gallery.py`, `make_print_sections.py`, `rank_print_candidates.py` | the aerospace repo's scripts, adapted only for the energy categories and the two added columns |
| `edison/` | the Edison literature searches behind the catalog (queries, answers, references, full trajectories) |
| `context/` | `build_context.py`, `context.png` and `context-turntable.gif`: printed DLE burners, the vane-1 ring and the heat-shield ring in an SGT-800-class annular combustor, with the casing, liner, rotor drum and blade row ghosted |

STEP and STL files are not committed (they would push the folder past its size budget); they are in one zip,
`reference-parts-energy.zip` (with its sha256), on the draft release `reference-parts-energy` of this repository
([link](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases/tag/untagged-49fb49bbe9d41cd4c580); a draft
is visible to repository members until it is published, when it moves to `releases/tag/reference-parts-energy`). The
zip keeps the paths of this folder: `<slug>/<slug>.step`, `<slug>/<slug>.stl` and `<slug>/print/<piece>.step|.stl`.

## Grades

Same as the aerospace repo (FT-1's `FIDELITY.md`): **A** the maker's CAD; **B** a dimensioned drawing, a table of
dimensions, or dimensions stated in the text; **C** photos or figures, scaled from a known dimension; **D** the
stated envelope (or a typical part of its class) and a plausible shape. Every dimension in a `part.yaml` names its
source and uncertainty; internal channels and passages are drawn plausibly where no source shows them, and each
`RECONSTRUCTION.md` says so.

## Rebuilding

Python 3.12 with CadQuery 2.8, VTK 9, numpy, scipy, trimesh, PyYAML, Pillow and matplotlib, and a virtual display
(`Xvfb :97 -screen 0 1280x1024x24 &`):

```bash
python _lib/runbuild.py <slug>        # one part (or several), at most three at once, 3 GB each
python build_catalog.py               # catalog.csv and catalog.md
python build_gallery.py               # gallery.md
python make_print_sections.py <slug>  # that part's print/ pieces
python rank_print_candidates.py       # print-first ranking
```

## Sources and copyright

Every number in the catalog carries a source tag (`[S1]`) that points to the row's own source list, or is marked
`(est.)`. Images are committed only if they are public domain or openly licensed; everything else is cited by link
and figure number. Publisher PDFs are linked by DOI, not copied. Only public information was used: nothing marked
export-controlled, CUI, distribution-limited or proprietary, and no page behind a login or captcha. The renders are
our own work.

## How the catalog was built

1. Five Edison literature searches (`edison/`, submitted 2026-12-17, fetched 2026-12-18): industrial gas and steam
   turbines; oil and gas; hydrogen, fuel cells, electrolyzers, concentrated solar and compact heat exchangers;
   geothermal, hydro, wind, grid and plant spares; and qualification routes (API 20S, DNV-ST-B203, ASME, NACE, OEM).
   They gave 29 rows (`_from: edison`).
2. A manual search of company pages, trade press, conference papers and patents for parts Edison missed (`_from:
   manual search`), 39 rows in three passes (the third, on 2026-12-18, added four Vallourec WAAM parts and the Lancaster fuel-cell plate). Pages that refused the runner (Metal AM magazine) were read through the CubXL Pi's network
   tunnel, as CLAUDE.md describes; one (a Weatherford paper) refused that route too and was skipped.
3. Each row names its own sources (`S1`, `S2`...) with what each shows. Where a fact comes only from an Edison answer
   or a search summary, the row says so. On 2026-12-18 the DOI-cited titles were checked against Crossref, and
   Crossref's public abstracts were read where the full paper is not open (the OTC subsea flange, Solar Turbines'
   injector).

Column notes, so the rows merge with the aerospace catalog unchanged: `flight_history` holds the field or engine
operating history (hours, starts, install dates); `certification` and `standards` hold the qualification route in
words, and `regulator` names who accepts the part (ASME, API, DNV, a notified body under the Pressure Equipment
Directive, the plant owner or the OEM's own process).

## Found but not cataloged

| Candidate | Why not |
|---|---|
| Krško nuclear plant fire-protection pump impeller (Siemens, 2017) | a nuclear plant; left to the nuclear-fission thread (#576) |
| Metal parts on the tanker *Polar Endeavor* (ABS, 3D Metalforge) | a ship, and no part named; left to the maritime thread (#574) |
| MAN Energy Solutions printed turbocharger turbine | prototype only; turbochargers belong with the maritime thread |
| LPBF Alloy 718 sour-service blanks (DNV joint industry project) | test blanks, not a part; used in the oil-and-gas anchor's qualification notes |
| Dow Tarragona closed impeller cast in a binder-jet sand mold | indirect AM (the part is cast) |
| STEP 10 MWe sCO2 turbine stop valve (Haynes 282) | a casting, not AM |
| Sandia horizontal bladed solar receiver | AM not established for it |
| EBM titanium liquid/gas diffusion layer (PEM electrolyzer) | no specific part or dimensions; poor test results |
| HiETA integrated recuperator and combustor | a patent; fabrication and testing not verified |
| ADDere stainless wind-blade demonstrator; ORNL/TPI blade mold; Cadens hydro runner | demonstrator, or polymer AM |
| Hitachi Energy GIS aluminum parts | feasibility study; no part made |
| Mitsubishi Power hot-section parts | no specific printed part found in public sources |
| Siemens SGT6-5000F vane inserts, GE Talamona burners, Batu hydrogen valve, Shell/LRQA pressure vessel (2021) | could not be verified from a readable source |
| A printed metal part from Utah FORGE (the DOE geothermal test site named in the brief) | none found in public sources (the Edison geothermal search of 2026-12-17 and a web search on 2026-12-18). The nearest: the University of Oklahoma and Welltec printed small-scale packer prototypes in PLA and TPU, citing packer failures in FORGE well 58-32 ([Stanford Geothermal Workshop 2026](https://pangea.stanford.edu/ERE/db/GeoConf/papers/SGW/2026/Aramendiz.pdf)), which is polymer AM; ORNL, Senvol and Sandia's techno-economic study ([OSTI 1830138](https://www.osti.gov/biblio/1830138)) costs AM routes for downhole tools but names no printed part. The two geothermal parts cataloged are the ORNL/Sandia vane-motor rotor and DET's packer (a Geothermal Manufacturing Prize entry), neither tied to FORGE |

Already in the aerospace catalog, so not repeated: Siemens SGT-400 blades, SGT-700/800 burner-tip repair, SGT-700
IN939 guide vanes GV1/GV2, SGT-750 burner swirler, the GE LEAP fuel nozzle tip and the Conflux heat exchangers.
