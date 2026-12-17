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
- Two parts on nuclear-powered ships are kept because their sources place them outside the propulsion plant or say
  nothing that ties them to it: the CVN 80 valve manifold (HII: a pump-room manifold that distributes one fluid to
  several points on the ship) and the PL114 copper-nickel angle valve for USS *Pennsylvania* (SSBN 735) (Seapower:
  the system is not named). If either turns out to be in the reactor or propulsion plant, it should be dropped.

## Context: who approves a printed part at sea

**US Navy.** NAVSEA (its engineering directorate) approves metal AM parts for ships through a
risk-tiered route: low-criticality parts can be approved at the waterfront or aboard, higher-risk parts need NAVSEA
headquarters review, and some parts are judged unsuitable for AM
([NSWC Philadelphia, 2020](https://www.navsea.navy.mil/Media/News/Article-View/Article/2366654/nswc-philadelphia-division-supports-additive-manufacturing-in-the-fleet/);
[NAVSEA 05T guidance letter, 2018](https://ammo.ncms.org/wp-content/uploads/024-4870-Ser-05T-2018-024-20180817.pdf)).
Technical publications set the process requirements (for laser powder bed fusion, S9074-A2-GIB-010/AM-PBF; a DED
publication was drafted by NSWC Carderock in 2021,
[NSRP briefing](https://www.nsrp.org/wp-content/uploads/2021/06/Carderock_DED-Tech-Pub-Development_Hovanec.pdf)), and
material selection follows T9074-AX-GIB-010/100. NAVSEA approved its first metal AM shipboard component in 2017
([NAVSEA](https://www.navsea.navy.mil/Media/News/Article/1659370/navsea-approves-first-metal-additively-manufactured-component-for-shipboard-use/));
that part is in a carrier's steam system and is left out here (see *Screened out*). For submarines, the Submarine
Industrial Base program office issued Project Peculiar Document (PPD) 802-8436658 on 11 August 2026, a repeatable
pathway to substitute printed metal for cast and wrought parts across submarine design, construction, overhaul and
repair; Level I and SUBSAFE parts stay under the Navy's quality rules with added tracking and NDE. The same release
says printed metal parts already operate aboard USS Washington (SSN 787) and USS Nevada (SSBN 733), and ties the push
to the "1+2" goal (one Columbia-class and two Virginia-class submarines a year)
([navy.mil, 21 Aug 2026](https://www.navy.mil/Press-Office/Press-Releases/display-pressreleases/Article/4580193/navy-removes-bureaucratic-barriers-to-accelerate-3d-printing-and-accelerate-sub/)).
Production for the submarine base is concentrated at the Navy's Additive Manufacturing Center of Excellence in
Danville, Virginia (wire-arc DED and powder bed fusion), with shipyards (Newport News, Electric Boat, the four public
yards) and suppliers.

**Class societies** certify printed parts for commercial ships and offshore units: ABS (Guidance Notes on Additive
Manufacturing, 2018, now *Requirements for Additive Manufacturing*,
[ABS](https://ww2.eagle.org/content/eagle/en/innovation-and-technology/technology-advancements/additive-manufacturing.html)),
DNV ([DNV-ST-B203](https://www.dnv.com/energy/standards-guidelines/dnv-st-b203-additive-manufacturing-of-metallic-parts/),
first issued 2019, latest edition 2025-11), Lloyd's Register
([Guidance Notes for the manufacture, testing and certification of AM metallic parts](https://www.lr.org/en/knowledge/lloyds-register-rules/guidance-notes/guidance-notes-for-the-manufacture-testing-and-certification-of-additive-manufactured-metallic-parts/)),
and Bureau Veritas, which certified the first printed propellers (the WAAMpeller in 2017 and the *Andromède* propeller in 2021). In the catalog, `regulator` names
NAVSEA, the class society, or "none stated".

## Context view

![Printed parts in a generic shipboard pump room](context/pump-room-context.png)

[`context/build.py`](context/build.py) places five reconstructions at full scale in a generic pump room: the CVN 80
valve manifold, the Woodside Okha seawater lift pump inducer (in a ghosted inline pump), the Marotta MV286A
chilled-water valve body, the Seawolf flushing-water PRV body and the SSN 802 deck drain (set in the deck plating).
The pump, motor, valve bonnets and handwheels, piping, deck and supports are ghosted generic shapes drawn for the
picture, not taken from any source, and the layout is illustrative: the parts come from a carrier, a destroyer, two
submarines and an FPSO.

## Screened out

| Part | Why it is not in the catalog | Source |
|---|---|---|
| Steam-system drain strainer orifice, USS *Harry S. Truman* (CVN 75), NAVSEA's first approved metal AM shipboard part (2017) | in a nuclear carrier's propulsion steam plant (naval nuclear propulsion) | [NAVSEA](https://www.navsea.navy.mil/Media/News/Article/1659370/navsea-approves-first-metal-additively-manufactured-component-for-shipboard-use/), [HII](https://hii.com/news/first-transformational-3d-printed-part-delivered) |
| Qualified submarine pump impeller component (Bechtel Plant Machinery, Curtiss-Wright, Sintavia) | naval nuclear propulsion | [3DPrint.com](https://3dprint.com/315024/bechtel-and-sintavia-3d-print-impeller-for-nuclear-sub-with-curtiss-wright/) |
| Large printed propulsion parts made by Lincoln Electric for Bechtel Plant Machinery | naval nuclear propulsion | [Maritime Executive](https://maritime-executive.com/article/u-s-navy-scales-up-additive-manufacturing-for-critical-sub-parts) |
| Printed pressure-boundary strainer for submarine propulsion plants | naval nuclear propulsion (an NRC briefing; not read) | [NRC ML20344A012](https://www.nrc.gov/docs/ML2034/ML20344A012.pdf) |
| Parts printed for HMS *Anson* and pump-jet blades reported in China | system or part not identified well enough to rule out propulsion or to reconstruct | — |
| "Scaled propulsor blade test build" (NAVSEA 05 briefing, January 2023) | a test build, not a part; a submarine propulsor is too close to propulsion to reconstruct | [NAVSEA, SNA 2023 slides](https://www.navsea.navy.mil/Portals/103/Images/Exhibits/SNA%202023/SNA2023_Wed%201500_Additive%20Manufacturing_AUDIO.pdf) |
| AM deck drain on USS *Laboon* (DDG 58), cease-fire alarm horn on a DDG, fuse cover on LHDs (same slide as the SSN bilge strainer) | the photos look polymer and no source says metal | same slides |
| 313 printed deck drain coamings (MARMC, 2022) | material not stated; made to work with composite drain inserts | [DVIDS](https://www.dvidshub.net/news/431713) |
| Overboard discharge scuppers for five destroyers (NSWC Carderock with MARMC) | polymer | [NAVSEA](https://www.navsea.navy.mil/Media/News/Article/3460793/carderock-designs-3d-printed-overboard-discharge-scupper-technology/) |
| Impeller photographed at the Navy's AM Center of Excellence (April 2026) | no ship, system or status given | [USNI News](https://news.usni.org/?p=123296) |
| Polymer and composite parts (scupper plugs, a nylon handwheel, a carbon-fiber lifting tool, a polymer rudder, Markforged parts) | not metal | the research notes in the catalog rows |
| Downhole oil and gas tools | belong to the energy thread (issue 578) | — |

## Search coverage

The web search budget for this run ran out about 30 minutes in. After that, parts were added from pages already
found, from the Edison literature searches in [`edison/`](edison/) and by fetching known pages directly. Areas a
follow-up should search: Military Sealift Command, NUWC Keyport and the other warfare centers, the Bath, Ingalls and
Austal yards, the Royal Navy, Royal Australian Navy and Japan Maritime Self-Defense Force, ClassNK and Korean
Register approvals, and the 2023 Surface Navy Association slides that reportedly show a printed deck drain on USS
*Laboon* and an approved bilge strainer for an attack submarine (the copy found was unreadable).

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
