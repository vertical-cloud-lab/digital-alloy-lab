# Medical instruments, dental and other devices made by metal AM: reference parts

A catalog of real metal parts made by additive manufacturing (laser powder bed fusion first, also electron beam
melting, binder jetting and others) for **dental prosthetics, orthodontic appliances, surgical instruments, imaging
and radiotherapy hardware, hearing aids, prosthetic and orthotic parts, and veterinary implants and devices**. For
each part it records what the part does in its system, what it has to withstand, how it was qualified and which
regulator route applies. Each part also has a CAD reconstruction, so the lab can print its own test versions on FT-1
([`desktop-lpbf/fast-track/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/desktop-lpbf-fast-track/desktop-lpbf/fast-track), PR 294).

This is one of seven fields split out of issue [569](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/569)
(issue [580](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/580) for this one). It follows the method,
tools and catalog columns of the aerospace catalog,
[vertical-cloud-lab/aerospace-am-reference-parts](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts)
(commit `561a5fa`), so the catalogs can be merged. Sibling fields: maritime and Navy
([574](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/574)), defense, land and munitions
([575](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/575)), nuclear fission
([576](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/576)), fusion
([577](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/577)), power generation and other energy
([578](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/578)), and medical implants and patient-specific
devices ([579](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/579)).

<!-- status:begin -->
**Status (2026-12-18):** 110 parts cataloged, each with a reconstruction (grade B 18, C 20, D 72), a render, a `part.yaml` and a `RECONSTRUCTION.md`; 28 FT-1 print pieces, the first twelve ranked in [`PRINT_FIRST.md`](PRINT_FIRST.md); three candidate anchors in [`ANCHORS.md`](ANCHORS.md); STEP and STL on the draft release. Seven Edison searches (in `edison/`) plus manual search. Issue 580, PR 619.

**Source check (2026-12-18):** all 169 source URLs were opened. Dead links now point to the page's new address or an archived copy where one exists; GE's endoCupcut blog post and the Dunlee white paper have none, and their rows say so. Every quote from a web page or an open PDF that would load (directly or in the Wayback Machine) was checked word for word, and paraphrases were replaced by the source's own words. 5 of the 576 quotes in `catalog_source.jsonl` stay marked: four as `(search snippet)` (two because their pages are gone, two because the TTA RAPID listing that loads lacks them) and one as not found on its page. Pages that refuse the runner were read in the Wayback Machine where it has a copy. Reading the pages behind the snippets also corrected rows where a snippet said more than its page (Wolfmet's collimator, Sonova's acrylic shells) and traced the turtle jaw's 18 bolts to the article that states them, and One Click Metal's archived photos let its two instruments be redrawn and a third part, MDE's core drill, be added. Quotes from open-access papers reached through a DOI were checked where the full text loaded, and paraphrases there were corrected too; quotes from closed papers were not rechecked.
<!-- status:end -->

![Context view: printed CoCr dental frameworks in the mouth](context/context.png)

*Context view ([`context/build_context.py`](context/build_context.py)): a printed CoCr partial-denture framework on a
lower jaw, and a printed three-unit bridge framework and a single coping on an upper jaw. Gums and natural teeth are
ghosted. The jaw is an illustration built from mean tooth sizes; the parts use the same helpers and sizes as their
reconstructions.*

## Scope

| In this field | Left to the medical-implants thread (579) |
|---|---|
| crowns, copings, bridges, removable partial denture frameworks and clasps, implant-supported bars and suprastructures, abutments, posts and cores, obturator frameworks | dental implant fixtures, subperiosteal implants and every other human implant (the Edison searches also turned up printed titanium middle-ear prostheses and a steel chest-wall bar bracket; those are implants too) |
| orthodontic expanders, Herbst and other functional appliances, distalizers, brackets, bands, retainers | patient-specific surgical guides and cutting guides (human) |
| surgical instruments and their parts, generic (not patient-specific) orthopedic instruments and trials, robotic and steerable instrument parts | patient-specific human implants (cranial, maxillofacial, spinal, joint) |
| imaging and radiotherapy hardware (collimators, anti-scatter grids, range modulators, brachytherapy shields, cyclotron target parts for medical radionuclides), hearing-aid shells, prosthetic-limb and orthotic parts, other device parts | |
| veterinary implants and devices, including patient-specific ones | |

## Layout

| Path | What |
|---|---|
| [`catalog.md`](catalog.md), `catalog.csv` | one row per part. The columns are the aerospace catalog's, in the same order, plus `field` (always `medical-instruments`) and `regulator` (the regulatory route). Some aerospace column names carry a medical meaning: `flight_history` holds the clinical or service history, `req_temperature` sterilization or porcelain-firing temperatures, `req_pressure` autoclave pressure, and `fluids` the body fluids and sterilants the part meets |
| `catalog_source.jsonl` | the catalog's source data, one JSON object per part; `build_catalog.py` writes both catalog files from it and from each part's `part.yaml`. The `_dims` and `_grade_hint` keys are the research notes the reconstructions started from |
| [`gallery.md`](gallery.md) | every render, grouped by system, with its grade, FT-1 fit, regulator route and linked sources (`build_gallery.py`) |
| [`PRINT_FIRST.md`](PRINT_FIRST.md) | the parts to print first on FT-1, with the reasons and links to the cut pieces |
| [`ANCHORS.md`](ANCHORS.md) | three candidate anchor parts for the later market, letter-of-intent and twin-campaign work |
| `<slug>/` | one folder per part: `build.py` (parametric CadQuery), `part.yaml` (every dimension with its source and uncertainty, model extents, FT-1 fit), `RECONSTRUCTION.md` (what is known, what was assumed, grade) and `render.png` (an isometric view and a half section, with a scale bar) |
| `<slug>/print/` | where present: FT-1-sized pieces cut from the reconstruction (a preview `.png` and a `.json` with the size, bed and fine features) |
| `make_print_sections.py` | cuts the `print/` pieces; its `SECTIONS` table says which box, cylinder or whole part each piece keeps, and at what scale |
| `rank_print_candidates.py` | scores every reconstruction for printing first (grade, status, FT-1 fit, material, fine features) |
| `_lib/refpart.py`, `_lib/runbuild.py` | copied from the aerospace repo (`561a5fa`); `refpart.py` only adds a few medical alloys to its density table |
| `_lib/dental.py` | new here: parametric dies, copings, crowns, pontics, connectors, arches, lingual bars, clasps and retention mesh |
| `context/` | the context view and the script that draws it |
| `edison/` | the Edison literature searches behind the catalog (queries, answers, references, full trajectories; e-mail addresses and phone numbers redacted with `scripts/edison_redact.py`) |

**STEP and STL files are not in git** (the folder stays well under 100 MB). Every part's `<slug>.step` and
`<slug>.stl`, and every print piece's, are in one zip on the draft release
[`reference-parts-medical-instruments`](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases/tag/reference-parts-medical-instruments).
Running a part's `build.py` also writes them.

## How sure each reconstruction is

Grades follow FT-1's `FIDELITY.md`, as in the aerospace catalog:

| Grade | Geometry comes from |
|---|---|
| A | the maker's CAD |
| B | a dimensioned drawing, a table of dimensions, or dimensions stated in the text |
| C | photos or figures, scaled from a known dimension |
| D | the stated envelope (or a typical part of its class) and a plausible shape |

Every dimension in a `part.yaml` names its source (a tag such as `S2 fig. 4`, or `est.` with the reasoning) and its
uncertainty. Dental and orthodontic parts are patient-specific by nature: where a study printed its part on a
standard die or model, the reconstruction uses that die's stated dimensions; where it printed for a patient, the
reconstruction uses the study's stated design values (wall, connector and clasp sizes) on a jaw built from mean tooth
sizes, and the grade says so. Lattices are drawn as a parametric unit cell over the stated region.

## FT-1 fit

`ft1_fit()` in `_lib/refpart.py` tries every face down and every 1 degree turn about the vertical on each of FT-1's
beds, keeping a 2 mm margin to each edge (our estimate):

| Bed | Usable area | Build height |
|---|---|---|
| T3 plate, 112 x 51 mm | 108 x 47 mm | 11 mm |
| D40 plate, 39.8 mm | 35.8 mm circle | 15 mm |
| D25 sleeve, 24.8 mm | 20.8 mm circle | 15 mm |

It records the largest scale that fits on each bed and flags fine features against the 76 um spot: walls under
0.40 mm are near FT-1's resolution and under 0.20 mm below it; holes and channels under 0.80 mm are near and under
0.40 mm below. Most dental parts fit FT-1 whole at full size, which makes this field a good source of real test
pieces: copings and crowns are about 10 mm across with 0.3-0.5 mm walls.

## Regulator routes

The `regulator` column records the route each part took or would take: the FDA device class, regulation and product
code, and the 510(k) number where one exists; the EU MDR class or CE mark; and the dental-alloy standard (ISO 22674)
or other standards cited. Two patterns run through the field:

- **Dental alloys and prosthetics.** Base-metal dental alloys are FDA class II (21 CFR 872.3710, product code EJH).
  Laser-melting powders reach the US market mostly as 510(k)-exempt or under one powder clearance (BEGO's BegoPal+,
  K123929, names selective laser melting); the crowns, bridges and frameworks themselves are custom devices made by
  dental laboratories on a prescription. ISO 22674 sets the alloy types and ISO 9693 the metal-ceramic bond.
- **Veterinary devices.** In the US they have no FDA premarket review, and the EU MDR covers only human devices, so a
  patient-specific titanium implant for a dog can go from CT scan to surgery in two or three weeks.

Most hand-held surgical instruments are FDA class I, exempt from 510(k) (21 CFR 878.4800 for general surgery,
888.4540 for orthopedic manual instruments), and the row says so where a source does.

## Rebuilding

The builds need Python 3.12 with CadQuery 2.8, VTK 9, numpy, scipy, trimesh, PyYAML, Pillow and shapely, and a
virtual display for the renders (`Xvfb :97 -screen 0 1280x1024x24 &`).

```bash
python _lib/runbuild.py <slug>          # one part (or several); set REFPART_PYTHON to the CadQuery env's python
python build_catalog.py                 # catalog.csv and catalog.md
python build_gallery.py                 # gallery.md
python make_print_sections.py <slug>    # that part's print/ pieces
python rank_print_candidates.py         # print-first ranking
python context/build_context.py         # context/context.png
```

## Sources and copyright

Every number in the catalog carries a source tag (`[S1]`) that points to the row's own source list, or is marked
`(est.)`; a few say in words where they come from (a search snippet, a press report) when the page itself could not
be read. Papers are cited by DOI. No third-party image, publisher PDF or clinical image is committed: sources are
cited by link and figure number. The renders are our own work. Only public information was used: nothing
export-controlled, proprietary or confidential, and no page behind a login or captcha. Clinical cases are
published, de-identified reports; animal patients are named as their own published reports name them.
