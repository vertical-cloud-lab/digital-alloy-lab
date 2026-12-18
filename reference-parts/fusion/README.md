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
**Status (2026-12-18, draft):** 51 cataloged parts, each with a reconstruction (13 grade B, 23 C, 15 D); 14 of them
were installed or exposed in a fusion device, and 28 more were tested as components. FT-1 pieces are cut for 47 of
them, and [`PRINT_FIRST.md`](PRINT_FIRST.md) picks ten to print first. [`ANCHORS.md`](ANCHORS.md) proposes three
anchor part families. Counts by system, process, material and status are at the top of [`catalog.md`](catalog.md);
candidates that were searched but left out are listed [below](#searched-not-cataloged).
<!-- status:end -->

**The brief's materials.** Tungsten is the printed material in 14 parts, from the DiMES buttons and the DIII-D tiles to
the JT-60SA production order; in three more (the W7-X target heat sink, the AMAZE element and the WEST probe) it is armor
or a coating on printed copper or a copper alloy. CuCrZr is printed in five: the W7-X and JT-60SA heat sinks, the W7-X gyroid
specimen, the DTT mirror and the DTT grid. RAFM steel is in four: KIT's flow-channel insert and stiffening plate in
Eurofer97 composition, plus two parts in conventional 9Cr steels standing in for Eurofer97 (KIT's cold-sprayed first
wall in P92, STEP's cassette section in grade 91). No printed ODS steel or vanadium-alloy part has a published component
test: ODS work is still at feedstock and coupons, and UKAEA's LPBF vanadium channel element was printed but not tested
(both are listed [below](#searched-not-cataloged)).

![Printed parts in a sector of DIII-D's lower divertor: the printed tungsten tile pair in a row of ghosted conventional tiles, and the DiMES port with its seven 6 mm sample buttons](context/context.png)

*Context view ([`context/build_context.py`](context/build_context.py)): DIII-D's lower divertor, schematic, with the
printed tungsten tile pair and the DiMES sample holder in place. Conventional tiles and the floor are ghosted; the
radii, tile pitch, DiMES position and head size are estimates.*

![DIII-D poloidal cross-section, schematic, marking the nine printed parts: the tungsten tile pair and the DiMES sample head in the lower divertor, the GRCop-84 lower-hybrid launcher and reflectometer horns on the center post, the Inconel helicon striplines on the outer wall above the midplane and the Inconel LLAMA head below it](context/diii-d-map.png)

*Where DIII-D's nine printed parts sit ([`context/build_diiid_map.py`](context/build_diiid_map.py)), colored by the
printed alloy. DIII-D holds 9 of the 14 parts that went into a fusion device. The positions the sources state are the
launcher's top at the midplane, the horns in a center-post tile, the helicon antenna on the outer wall just above the
midplane, and LLAMA's views 77 cm below it. The vessel outline, the plasma shape and the other positions are
estimates, and the parts sit at different toroidal angles.*

## Layout

| Path | What |
|---|---|
| [`catalog.md`](catalog.md), `catalog.csv` | one row per part, in the aerospace catalog's 42 columns plus `field` and `regulator` (below) |
| `catalog_source.jsonl` | the catalog's source data, one JSON object per part; `build_catalog.py` writes both catalog files from it and from each part's `part.yaml` |
| `gallery.md` | every render, grouped by system, with its grade, FT-1 fit and linked sources (`build_gallery.py`) |
| `PRINT_FIRST.md` | the parts to print first on FT-1, with the reasons and links to the cut pieces |
| `ANCHORS.md` | three candidate anchor part families: buyers, volume and price (sourced or estimated), what a new alloy or faster qualification would change, and the fit to the lab |
| `context/` | the two context views above and the scripts that render them |
| `<slug>/` | one folder per part: `build.py` (parametric CadQuery), `part.yaml` (every dimension with its source and uncertainty, model extents, FT-1 fit), `RECONSTRUCTION.md` (what is known, what was assumed, grade) and `render.png` (an isometric view and a half section, with a scale bar) |
| `<slug>/print/` | where present: FT-1-sized pieces cut from the reconstruction (preview `.png` and a `.json` with size, bed and fine features) |
| `_lib/refpart.py`, `_lib/runbuild.py` | shared code and the build runner, copied from the aerospace repo |
| `_lib/tpms.py` | layered gyroid (TPMS) generator written for this field: slices the sheet gyroid into layers, traces each layer with contourpy and extrudes it (polygons, or B-splines with straight box edges for far fewer faces); takes a wall thickness or volume fraction and keep-out circles |
| `<slug>/pieces.py` | where present (the two gyroid parts): builds that part's FT-1 pieces directly, because cutting them out of a full layered model runs out of memory |
| `build_catalog.py`, `build_gallery.py`, `make_print_sections.py`, `rank_print_candidates.py` | the aerospace repo's tools, adapted for fusion |
| `edison/` | the Edison literature searches behind the catalog (queries, answers, references, full trajectories) |

### Files

STEP and STL files are not committed (they would push this folder past its size budget). They are in one zip,
`reference-parts-fusion.zip` (with its sha256), on the draft release
[Reference parts: fusion (STEP and STL)](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases/tag/untagged-3a6c47ce7ee1e400ed55)
of this repository (tag `reference-parts-fusion`; a draft's link changes when it is edited, so look on the
[releases page](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases) if it fails). A draft is visible only to the repository's maintainers; once published, the release moves to
[`releases/tag/reference-parts-fusion`](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases/tag/reference-parts-fusion).
The zip keeps this folder's paths (`<slug>/<slug>.step`, `<slug>/print/<piece>.stl`). Every `build.py` rebuilds them.
The current zip (2026-12-18, after the upgrades of the DTT grid, the DIII-D lithium CPS and tungsten tiles, the ITER
beam, the KAERI mock-up, Sandia's cathode and both EPOS frames, the redrawn TU/e - DIFFER target, the new APOLLO
flow plate and the new ITER ICRF strap) holds all 51 parts and the 52 pieces cut from 47 of them: 206 files, 109 MB
zipped, sha256 `7ecefa5a4b43e3c2f5d69064523cc2264a1d60966c26ecf7bd8e69a7b83e98f1`.

## Where the tools came from

`_lib/refpart.py`, `_lib/runbuild.py`, `build_catalog.py`, `build_gallery.py`, `make_print_sections.py` and
`rank_print_candidates.py` are copies from
[aerospace-am-reference-parts at `561a5fa`](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts/tree/561a5fa56a93718f6a9e7147e54f46e1080f60ee)
(2026-12-14). The changes are small and keep the formats compatible: fusion system categories and material keywords,
fusion alloy densities, two catalog columns appended at the end, `RECONSTRUCTION.md` pointing to the release zip for
STEP and STL, the ranking's status and material scores adapted to fusion, and the `certification` column shown as
the qualification route. Three changes came with the gyroid parts:
`refpart._section` drops the STL triangulation before its boolean cut (which kept large lofted parts under the 3 GB
build cap), and `make_print_sections.py` takes a `hook` piece kind that calls the part's `pieces.py`, glues pieces
made of touching solids into one watertight solid, and reads an `angtol` per piece for coarser STL meshes.
`_lib/tpms.py` is new here, not from the aerospace repo. They live in this field's folder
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
| qualification route: a formal certification where one exists, otherwise the tests that accepted the part | `certification` (shown as "Certification / qualification route") |
| system | `system_category`: `divertor`, `first-wall`, `blanket`, `vacuum-vessel`, `magnet`, `heating`, `diagnostics`, `fueling`, `inertial` |

## Regulators

| Where the part is used | `regulator` value (short form) | Basis |
|---|---|---|
| Commercial fusion machines in the US (CFS, Type One and others) | NRC byproduct-material framework (10 CFR Part 30), licensed by the Agreement State | The NRC decided in 2023 to regulate fusion machines under its byproduct-material framework; the ADVANCE Act (2024) required it, and the proposed rule "Regulatory Framework for Fusion Machines" was published on 2026-02-26 ([Federal Register 2026-03865](https://www.govinfo.gov/content/pkg/FR-2026-02-26/html/2026-03865.htm); [NRC fusion machine page](https://www.nrc.gov/materials/fusion-machine)) |
| DOE-owned facilities (DIII-D, NSTX-U, national labs) | DOE oversight (est.); NRC framework for commercial use | Our reading: DOE oversees its own facilities under the Atomic Energy Act; not checked against a DOE order, so marked (est.) |
| ITER (France) | ASNR (formerly ASN); ITER is basic nuclear installation INB 174 | [ITER: nuclear safety](https://www.iter.org/node/15915); ASN decision 2013-DC-0379 |
| UK machines (UKAEA, STEP, Tokamak Energy, First Light Fusion) | Environment Agency and HSE; the Energy Act 2023 confirms fusion facilities need no nuclear site license | [gov.uk: fusion energy environmental regulation](https://www.gov.uk/guidance/fusion-energy-environmental-regulation); [HSE: fusion](https://www.hse.gov.uk/fusion/) |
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
python context/build_diiid_map.py       # context/diii-d-map.png (matplotlib only)
```

## Searched, not cataloged

The catalog lists parts that were installed in a fusion device, qualified, or tested as components. The candidates
below came up in the Edison searches ([`edison/`](edison/)) and the manual sweeps but were left out after reading the
sources. Each line says why, so a later wave can pick them up if a test is published. The manual sweeps on
2026-12-18 searched every abstract of the 27th PSI conference (2026) for printed metal parts. They also searched
the synopses and slides of the hardware and materials contributions (picked by title) at the IAEA Fusion Energy
Conferences of 2020 (held 2021), 2023 and 2025 and at eight IAEA technical meetings from 2022 to 2025 (Divertor
Concepts 2022 and 2025, fission-fusion synergies, the 8th and 9th DEMO workshops, coolants and materials, breeding
blankets, and codes and standards).

**Built, but no component test is published** (fabrication or geometry demonstrators)

- UKAEA's LPBF tungsten pin-fin and gyroid heat-exchanger trials, the LPBF tantalum manifold with many small pipes,
  the LPBF tantalum pressure thimbles and thin-wall trials, an LPBF vanadium parallel-channel element, and an LPBF
  molybdenum HIVE test plate (cracking kept it from being leak-tight, so it never went into HIVE). An EBM copper / LPBF
  tungsten actively cooled prototype failed its vacuum leak test. Source: the AMAZE and HIVE work in Hancock,
  *Employing additive manufacturing for fusion high heat flux structures* (thesis, 2018), as summarized in
  [`edison/blanket-structural-steels/answer.md`](edison/blanket-structural-steels/answer.md) (entries 16-19). The
  copper-tungsten HIVE comparator that was tested is the AMAZE element in the catalog.
- Forschungszentrum Jülich E-PBF tungsten monoblocks: demonstrators only.
- DTT ECRH: a second LPBF CuCrZr transmission-line mirror with TPMS cooling, made to study printability and powder
  removal, and an AM AISI 316 launcher mirror (M2) with a TPMS layer that was analyzed but not heat-tested; the team
  chose the spiral channel instead, which is the cataloged DTT mirror
  ([`edison/heatsinks-copper-cooling/answer.md`](edison/heatsinks-copper-cooling/answer.md), entries 9-10).
- PolarOnyx AM tungsten buttons for DiMES: proposed for exposure; no exposure found
  ([`edison/pfc-tungsten/answer.md`](edison/pfc-tungsten/answer.md), entry 11).
- CFETR blanket: an SLM RAFM-steel first-wall mock-up; only coupon tests of the printed steel are published
  ([Nucl. Fusion 65, 2025](https://doi.org/10.1088/1741-4326/adef67)). ASIPP's 2025 slides add a small-scale blanket
  box printed in LA-IPS, a low-activation 9Cr RAFM steel it designed for AM, with a U-shaped first wall and
  serpentine cooling channels; large LA-IPS parts printed crack-free after substrate heating and heat treatment, and
  the steel has tensile, creep and helium-irradiation data, but no test of the mock-up is reported
  ([IAEA blanket meeting, 2025](https://conferences.iaea.org/event/406/contributions/37069/), slides 27-29).
- Calabazas Creek Research and NC State: a 1.5 MW CW gyrotron RF load whose miter-mirror assembly has CuCrZr printed
  onto its stainless support plate; only analysis of the printed part is published
  ([EPJ Web Conf. 277, 04008, 2023](https://doi.org/10.1051/epjconf/202327704008)).
- An LPBF Eurofer97 part from the University of Cambridge and UKAEA: printed, not tested.
- University of Lorraine and CEA: AM tungsten lattices for liquid-metal infiltration, not plasma exposed (27th PSI,
  poster 3.094). PPPL's printed molybdenum lattices: lithium wetting tests only.

**In fabrication when last reported**

- Kyoto Fusioneering UK's breeder-blanket segment demonstrator for UKIFS, in LPBF Grade 91 steel with welding and
  inspection partners, in manufacture in 2025-26
  ([news release, 2026-02-24](https://kyotofusioneering.com/en/news/2026/02/24/3774)).

**Design or analysis only**

- EAST: a conceptual 3D-printed liquid-lithium divertor test module
  ([Fusion Eng. Des. 202, 2024](https://doi.org/10.1016/j.fusengdes.2024.114376)).
- ORNL: an integrated additively manufactured test article for plasma-facing components, designed and analyzed
  ([Fusion Sci. Technol. 81, 2025](https://doi.org/10.1080/15361055.2025.2476850)).
- MIT and Bridge12 (ARPA-E): AM GRCop-84 and GRCop-42 gyrotron collectors, analysis only.
- W7-X compact bolometer cameras: three of four are installed with inertially cooled steel housings; the housing "is
  intended to be replaced with an actively cooled, 3D-printed structure" for steady-state operation, a plan only
  ([Rev. Sci. Instrum. 95, 103503, 2024](https://doi.org/10.1063/5.0207762), CC BY;
  [KIT repository copy](https://publikationen.bibliothek.kit.edu/1000175577)).

**Covered by an existing row**

- MIT's monolithic GRCop-42 LHCD launcher for DIII-D (EOS M400, with integrated cooling and polishing access holes):
  printed in one piece, chemically polished and RF-validated on the bench against COMSOL in 2025, but not installed and
  with no published geometry; noted in the row of the segmented GRCop-84 launcher it would replace
  ([APS DPP 2025, NO05.3](https://archive.aps.org/dpp/2025/no05/3), read via search summary;
  [`edison/heatsinks-copper-cooling/answer.md`](edison/heatsinks-copper-cooling/answer.md), entry 12).
- JT-60SA "HV Diagonal" CuCrZr mock-up: the sister of the cataloged HV Chevron, in the same row.
- DTT NBI single- and double-channel extraction-grid specimens (pure Cu and CuCrZr, pressure-drop tested): noted under
  the DTT acceleration-grid row; no dimensions are published.
- JET: Hancock (2018) says two AM components were installed in JET without naming them; one is likely the first-mirror
  aperture cones, which are cataloged.
- CIEMAT OLMAT's tin-filled printed-W CPS target (58 MW/m2, 2022): a mock-up of the ASDEX Upgrade tin module's surface,
  added to that row. ORNL's second-generation rectangular LPBF helium channels for the HFLE visualization upgrade:
  noted in the ORNL ribbed-channel row. The cold-spray Ta coatings exposed in DiMES: noted in the DiMES W row.

**Process demonstrations, not parts**

- ORNL's Maintainable Fusion Pilot Plant work: robotic wire-arc (GTAW and plasma-arc) deposition of 410 stainless
  steel to fill slots and pockets in a first-wall test tile, and tungsten wire trials, to show in-situ repair
  ([`edison/companies-labs-programs/answer.md`](edison/companies-labs-programs/answer.md)).
- ARPA-E-funded ODS steel made by gas-atomization reaction synthesis and friction consolidation: stock for coupons, not
  a printed part.
- Coupons: cold-sprayed W and Ta coatings on steel taken to 4 MW/m2 steady state and about 40 MW/m2 transients, and
  IPP's cold-sprayed W (with 3 wt% 316L) for ITER's temporary first wall, 100-200 um thick on 80 x 80 mm samples
  tested in GLADIS ([27th PSI, poster 3.091](https://plan.events.mpg.de/event/187/contributions/2462/)); Plasma
  Processes' AM IN625 ICRF electrodes with a Mo coating, sent for breakdown tests with no results published (OSTI
  1508337); UIUC's AM tungsten samples exposed in the HIDRA stellarator (up to 10,000 s; 27th PSI, poster 2.117), whose
  process and shape are not stated; the University of Birmingham's L-PBF and electron-beam W samples exposed in the
  PSI-2 linear plasma device ([27th PSI, poster 2.112](https://plan.events.mpg.de/event/187/contributions/2962/)).

**Organizations with no public metal AM fusion part found** (beyond what is cataloged)

- Private companies: Commonwealth Fusion Systems' SPARC (its cataloged parts are ORNL's WAAM demonstrators for ARC),
  Tokamak Energy, TAE Technologies (an EOS case study shows an unnamed 2 kg printed "research reactor
  component" with no material, test or installation stated), General Fusion, Helion, Zap Energy (a thesis mentions a "3D printed periscope",
  not shown to be metal), Pacific Fusion, Focused Energy, Proxima Fusion, Thea Energy, Realta Fusion, Gauss Fusion,
  Renaissance Fusion, Novatron and Avalanche Energy. Thea Energy's Canis magnet array is conventionally made. Kyoto
  Fusioneering's printed blanket demonstrator is listed above as in fabrication.
- ITER and Fusion for Energy: nothing printed is installed on ITER. The cataloged items are ITER's printed ICRF
  antenna strap prototype, F4E's first-wall beam mock-ups and the tungsten parts F4E ordered for JT-60SA; SPIDER and
  MITICA grids, cryopumps, in-vessel coils, blanket modules and port plugs are conventionally made.
- China (EAST, CFETR, HL-3, BEST, CRAFT, Energy Singularity, Startorus), Japan beyond JT-60SA and NIFS, Korea beyond
  KSTAR's ECH mirror and KAERI's mock-ups, India (SST-1, IPR) and Russia (T-15MD): no metal AM part with a published
  test in the sources we could read. China's tested W/Cu and W/ODS-Cu/RAFM mock-ups are not described as printed,
  SWIP's printed hypervapotron has no open source, ASIPP's printed blanket mock-ups are listed above, and EAST's
  flowing-lithium team showed printed lithium module and wall concepts and planned a printed tungsten lithium divertor
  module ([IAEA Divertor Concepts meeting, 2022](https://conferences.iaea.org/event/286/)), with no test published.
- Pulsed and inertial fusion: Sandia's Z (MagLIF liners are not described as printed; the printed power-flow cathode
  tested on Mykonos is cataloged), NIF and OMEGA (printed targets are polymer). Elsewhere: NSTX-U (polymer stand-ins
  only) and RFX-mod2 (a printing partner is named, but no parts).

These are negative findings from the sources we could read, not proof that no such part exists: company work is often
unpublished, and some papers sit behind paywalls or browser checks that we did not get past.

## Sources and copyright

Every number in the catalog carries a source tag (`[S1]`) pointing to the row's own source list, or is marked
`(est.)`; a few say in words where they come from (a search summary) when the page itself refused the runner or sat
behind a browser check. Publisher PDFs are not committed: papers are linked by DOI. No third-party image is committed.
Only public information is used: nothing export-controlled, proprietary or confidential, and no page behind a login
or captcha. People at companies and national labs are not named; organizations are.
