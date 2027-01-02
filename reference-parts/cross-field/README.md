# Reference parts across fields: one catalog, four views and six anchors for the next wave

The seven field threads of [issue 569](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/569)
(maritime, defense and land, nuclear fission, fusion, energy, medical implants, medical instruments) each built a
catalog of real metal AM parts. This folder merges them with the aerospace catalog into one table of **968 parts**:
972 rows came in, and 4 parts cataloged by both maritime and energy were merged. Medical implants is the largest
catalog (275 parts), then aerospace (174) and maritime (134). Titanium is the most common alloy family (364 parts,
260 of them implants), ahead of steel (178) and nickel (103). Laser powder bed fusion makes 537 of the 968 (55 %).
The wire-arc, directed-energy, cold spray and cladding parts sit mostly in maritime and defense, where they are 72
of 134 and 37 of 96 parts. Every column of the aerospace catalog lines up: no field renamed or dropped one, and each
added the two it was asked for, `field` and `regulator`.

For the lab, 214 parts print whole at full size on the FT-1 and 289 more have a full-size piece cut for it, so 503
of the 968 (52 %) have a full-size print. Medical implants account for 146 of the 214 whole parts. No
reconstruction reached grade A. 193 are grade B, 243 grade C and 494 grade D, and 38 defense entries (munitions,
weapon parts and programs) were cataloged without a model. Of the 21 candidate anchors the field threads proposed,
one stated rule picks six for the next wave: `E1-h2-burner`, `I1-interbody-cage`, `E2-cooled-vane`,
`N2-irradiation-capsule`, `I3-patient-specific` and `N1-debris-filter`. The first five hold when any weight is
halved or raised by half, when any judged input moves one step, when any value moves to either end of its range,
and when any anchor gains a regional buyer. The sixth is a close call against `T3-vet-tta-cage`.
[`ANCHORS_NEXT.md`](ANCHORS_NEXT.md) gives the reasons, what each next-wave thread needs, and a five-thread
hand-off plan ready to post. It has not been posted.

## What's here

| File | What it is |
|---|---|
| [`cross_field_catalog.csv`](cross_field_catalog.csv) | the merged catalog: one row per part, the aerospace catalog's 42 columns, `field` and `regulator`, and 20 added columns (below) |
| [`column_check.md`](column_check.md) | how each field's columns line up with aerospace's: renamed, added, blank, and columns whose meaning shifts by field |
| [`duplicates_reviewed.csv`](duplicates_reviewed.csv), [`duplicate_candidates.csv`](duplicate_candidates.csv) | parts that might be cataloged in two fields, and the decision on each |
| [`views/`](views/) | four summary views, each a CSV and a PNG |
| [`gallery/anchors_gallery.png`](gallery/anchors_gallery.png) | one isometric render for each of the 21 candidate anchors, one scale bar per size class |
| [`anchors/`](anchors/) | the scoring of the 21: inputs with sources, scores, and the weight, judged-input, value and buyer checks, with a chart |
| [`ANCHORS_NEXT.md`](ANCHORS_NEXT.md) | the six picks, the rule and its checks, the gaps for the next wave, and the hand-off plan |
| [`sources.json`](sources.json) | the branch and commit each catalog was read at |
| `normalize.py`, `build_cross_field.py`, `views.py`, `anchor_inputs.py`, `score_anchors.py`, `gallery.py` | the scripts that make all of the above |

Renders for the gallery (one PNG per anchor) are on the draft release
[`reference-parts-cross-field`](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases) as
`reference-parts-cross-field-renders.zip`.

## Summary views

Counting rule for all four: a part cataloged in two fields counts once in each field's row, so a field's row
matches its own catalog. The bottom row counts every part once.

**Material family by field** ([CSV](views/field_x_material_family.csv)). Each part's family comes from its field's
own `material_class`. Where the named alloys all disagree with that class, the text decides: two aluminum bronze parts
classed as aluminum (DEF-P045, FUS-P004) count as copper. The aerospace catalog has no steel class. Its NASA HR-1 and
Invar parts (iron-nickel) count as "other", with the precious-metal parts. "Not stated" means the field's sources
name no alloy.

![Parts by field and material family](views/field_x_material_family.png)

**Process by field** ([CSV](views/field_x_process.csv)). From each field's `process_class`. A directed-energy or
wire-arc row whose process text says cladding, overlay, hardfacing, rebuild or repair counts as cladding repair. Of
the 195 "other / not stated" parts, 100 are implants whose sources (mostly FDA 510(k) summaries) say additively
manufactured without naming the process.

![Parts by field and process](views/field_x_process.png)

**Reconstruction grade by field** ([CSV](views/grades_by_field.csv)). The fidelity grade each field thread gave its
CAD reconstruction, from A (best) to D. Medical implants have the most grade B models (138 of their 275 parts, about
half), and fusion the next highest share (13 of 51).

![Reconstruction grades by field](views/grades_by_field.png)

**FT-1 fit by field** ([CSV](views/ft1_fit_by_field.csv)). From each part's `print/` folder on its field's branch.
A piece named `...-<scale>x` is a scaled copy of the whole part; any other piece is full size. "Whole part at full
size" means one full-size piece is the whole part. Medical implants have a full-size print for all 275 parts and
fusion for 47 of 51; aerospace (160 of 174) and maritime (103 of 134) mostly print scaled copies only.

![FT-1 fit by field](views/ft1_fit_by_field.png)

## The 21 candidate anchors

![The 21 candidate anchors, grouped by size class](gallery/anchors_gallery.png)

Each field thread proposed three anchors and named a lead part for each. The gallery shows that part from the
field's own reconstruction, read from its draft release (asset, entry and STL sha256 in
[`gallery_sources.csv`](gallery/gallery_sources.csv)). Parts in the same size class share one scale.

## The six picks

| ID | Field | Score | Holds in weight changes |
|---|---|---:|:-:|
| `E1-h2-burner` | energy | 0.770 | 10/10 |
| `I1-interbody-cage` | medical implants | 0.733 | 10/10 |
| `E2-cooled-vane` | energy | 0.699 | 10/10 |
| `N2-irradiation-capsule` | nuclear fission | 0.667 | 10/10 |
| `I3-patient-specific` | medical implants | 0.658 | 10/10 |
| `N1-debris-filter` | nuclear fission | 0.603 | 7/10 |

The rule weighs annual value (0.25), the leverage of a new alloy or faster qualification (0.20), lab fit (0.25),
qualification ease (0.15) and Intermountain West buyers (0.15), and takes at most two picks per field. The full
table, the checks and the reasons for each pick are in [`ANCHORS_NEXT.md`](ANCHORS_NEXT.md).

![Weighted scores of the 21 anchors](anchors/anchor_scores.png)

## The merged catalog

**Columns.** All 42 aerospace columns are kept as written, original text included (`material`, `process` and
`status` stay as each field wrote them). Then come `field` and `regulator`, and these added columns:

| Column | Meaning |
|---|---|
| `xf_id` | a cross-field ID: the field prefix (AER, MAR, DEF, NUC, FUS, ENE, IMP, INS) and the field's own `id` |
| `fields_all`, `duplicate_of` | every field that cataloged the part, and the ID of the row merged into this one |
| `material_norm` | the alloys named, in one vocabulary (for example 316L, IN718, Ti-6Al-4V, CuCrZr), in order of first mention |
| `material_family`, `material_families_all`, `material_family_basis` | aluminum, steel, nickel, titanium, copper, refractory, cobalt, other or not stated; every family named; and whether the family came from the field's class or from the text |
| `process_family` | LPBF, EB-PBF, DED, WAAM, binder jet, cold spray, cladding repair, or other / not stated |
| `status_norm` | in service, production or approved, tested, development, or not stated |
| `grade` | the reconstruction grade, A to D, or not reconstructed |
| `ft1_class`, `ft1_best_scale`, `ft1_print_pieces`, `ft1_full_size_pieces` | FT-1 fit, from the part's `print/` folder |
| `regulator_class` | the regulator in one vocabulary (for aerospace, derived from `certification` and `standards`) |
| `source_repo`, `source_branch`, `source_commit`, `source_path`, `source_url` | where the row was read, pinned to a commit |

**Columns whose meaning shifts.** The names line up, but some meanings don't. `flight_history` holds service history
in every field: at sea, in reactor, in a device, engine hours or clinical use. For the medical fields
`system_category` is the anatomical site. `req_temperature`, `req_pressure`, `fluids` and `certification` change
meaning for the medical and fusion fields. See [`column_check.md`](column_check.md), which also gives the share of
rows each field left blank, column by column.

**Parts in two fields.** Eleven candidate pairs came up (shared slug words or shared source links). Four are the same
part, all cataloged by maritime and energy: the Elgin wire-arc water bushing, Equinor's Troll A nozzle holder, the
OTC 32364 subsea flange and Aker Solutions' tubing-hanger protector. Each is one row naming both fields. Seven are
different parts. Among them, the aerospace catalog's AER-P029 to P031 are Siemens industrial gas-turbine parts (an
SGT-700/800 burner-tip repair, SGT-700 guide vanes and an SGT-750 swirler), different from the energy catalog's SGT
parts. Each decision and its reason is in [`duplicates_reviewed.csv`](duplicates_reviewed.csv).

## Rebuilding

Python 3.12 with numpy and matplotlib; the gallery also needs trimesh, vtk and a virtual display (Xvfb).

    python build_cross_field.py --aero-repo /path/to/aerospace-am-reference-parts   # catalog, column check
    python views.py                                                                  # the four views
    python score_anchors.py                                                          # scores and checks
    DISPLAY=:97 python gallery.py --zips /path/to/field-zips --scratch /tmp/gallery   # gallery (Xvfb on :97)

`build_cross_field.py` reads each field's files from git at the commits in `sources.json`, so it needs this repo
with those branches fetched, and a clone of the aerospace repo. `gallery.py` reads each field's release zip, saved as
`<field>.zip`.

## Sources

| Field | Issue | Final PR | Branch | Commit |
|---|---|---|---|---|
| aerospace | [aerospace-am-reference-parts](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts) (issue 430) | | `main` | [`561a5fa`](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts/tree/561a5fa56a93718f6a9e7147e54f46e1080f60ee) |
| maritime | #574 | #628 | `claude/retry-issue-574-20261218-1534` | [`217e25e`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/217e25ebf93475f4a38fb80c8b7bca7c68f18660/reference-parts/maritime) |
| defense-land | #575 | #627 | `claude/retry-issue-575-20261218-1534` | [`17d62d0`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/17d62d0ef0a04a166783d4a4455d7fc6c7d3e251/reference-parts/defense-land) |
| nuclear-fission | #576 | #589 | `claude/issue-576-20261217-2132` | [`d9014e4`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/d9014e48389786574d156a84aec4c579cd5c0dcd/reference-parts/nuclear-fission) |
| fusion | #577 | #616 | `claude/issue-577-20261218-0647` | [`37e4490`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/37e449047ebd40d21524ffb236b3745c2776a6fc/reference-parts/fusion) |
| energy | #578 | #618 | `claude/issue-578-20261218-0648` | [`74b8cb1`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/74b8cb1f3d0e4de1631658f0802a3a323307c8c7/reference-parts/energy) |
| medical-implants | #579 | #600 | `claude/retry-issue-579-20261218-0041` | [`d9554d5`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/d9554d51e434476717db1ccb7ba882fe309c0552/reference-parts/medical-implants) |
| medical-instruments | #580 | #619 | `claude/issue-580-20261218-0650` | [`8010483`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/801048395539d02e10562ad190c16172283da169/reference-parts/medical-instruments) |

Each field's commit is its final PR's head when this folder was built. Links into a field's files point at that
commit, so they keep working after the branch is merged or deleted.
