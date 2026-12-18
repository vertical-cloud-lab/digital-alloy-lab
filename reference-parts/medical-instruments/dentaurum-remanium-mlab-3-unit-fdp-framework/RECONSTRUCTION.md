# SLM CoCrW three-unit posterior bridge framework, maxillary first premolar to first molar (Dentaurum remanium star, Concept Laser Mlab; in-vitro fit study): reconstruction

The metal substructure of a three-unit porcelain-fused-to-metal bridge that replaces a missing maxillary second premolar: two copings cemented on the prepared first premolar and first molar carry a pontic through two connectors, and veneering porcelain is fired over all of it. S1 built it by SLM on a Concept Laser Mlab in Dentaurum's Co-Cr-W remanium star, from the same design as its DMLS group, and measured 59-68 um marginal gaps (DMLS 37-61 um, cast 85-116 um).

Catalog row `dentaurum-remanium-mlab-3-unit-fdp-framework` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material CoCrW. **Fidelity B**: the framework design is stated in S1's Methods: 0.5 mm copings, a 70 um cement space sparing the 0.5 mm marginal band, 7 mm2 connectors, and chamfer preparations of the first premolar and first molar with 1-1.5 mm axial and 1.5-2 mm occlusal reduction and about 6 deg convergence. The tooth sizes are not in S1: the dies are those reductions applied to mean crown sizes from a standard dental-anatomy table (S2), so the overall size is good to about +-1 mm. Estimated: the connector's height-to-width ratio and height, the pontic core's cut-back and form, the 1 mm cusp relief and the rounding of the dies. S1 built this group from the same design as its DMLS group.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`dentaurum-remanium-mlab-3-unit-fdp-framework.step`](dentaurum-remanium-mlab-3-unit-fdp-framework.step), [`dentaurum-remanium-mlab-3-unit-fdp-framework.stl`](dentaurum-remanium-mlab-3-unit-fdp-framework.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Comparison of the overall fit of three-unit posterior fixed dental prostheses fabricated with laser sintering and conventional casting methods (Clin Oral Investig 29(3):153)](https://doi.org/10.1007/s00784-025-06221-8) (Pekkan G, Degirmenci K, Tuna SH, Hekimoglu C, Saridag S, 2025-02-24) | CC BY 4.0 (cited only; no figure reproduced) | Methods: maxillary master model (PA12, EOS Formiga P 110) with the right first premolar and first molar prepared (1.5-2 mm occlusal, 1-1.5 mm axial reduction, chamfer, about 6 deg convergence); copings 0.5 mm; 70 um cement space on the whole inner surface except the 0.5 mm marginal band; connectors 7 mm2; the SLM group followed 'the same design procedure as in the DMLS group' and was built on a ConceptLaser Mlab. Fig. 1 master model, Fig. 2 the frameworks of all five groups |
| S2 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed., tooth-measurement tables (mean crown sizes of the permanent maxillary teeth)](https://shop.elsevier.com/books/wheelers-dental-anatomy-physiology-and-occlusion/nelson/978-0-323-26323-2) (Nelson SJ (Elsevier), 2015) | copyrighted, cited only | mean crown mesiodistal and buccolingual widths and cervico-occlusal heights of the maxillary first and second premolar and first molar (also in _lib/dental.py MAX_TEETH) |
| S3 | [GUDID device record: remanium star CL (Dentaurum)](https://accessgudid.nlm.nih.gov/devices/J011102403890) (US NLM AccessGUDID, 2019-11-20) | US-gov public domain | record read on 2026-12-18: remanium star CL, model 102-403-89, product code EJH, exempt from premarket submission; remanium star is Dentaurum's Co-Cr-W crown and bridge alloy (S1) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

0. S1's SLM frameworks use the same design as its DMLS group; this build repeats that geometry.
1. S1 prepares the maxillary right first premolar and first molar with chamfer finish lines, 1-1.5 mm axial and
   1.5-2 mm occlusal reduction and about 6 deg convergence, but gives no tooth sizes. Each die is an elliptical
   frustum (dental.prep_stump): its base is the mean crown width from S2 less twice the 1.25 mm axial reduction
   (premolar 4.5 x 6.5 mm, molar 7.5 x 8.5 mm), its height the mean crown height less the 1.75 mm occlusal
   reduction and a 1 mm cusp relief (premolar 5.75 mm, molar 4.75 mm), with 3 deg taper per side.
2. Each coping is the die grown by S1's 70 um cement space (none in the 0.5 mm band at the margin) inside and by
   S1's 0.5 mm wall outside.
3. The teeth sit side by side along a straight line by their S2 widths (centers at 0, 7.0 and 15.5 mm). The pontic
   is a reduced second premolar (an ovoid core 5.6 x 6.0 x 5.0 mm, the S2 tooth less a 1.5 mm porcelain cut-back,
   with a rounded underside 0.5 mm above the margin plane) and the connectors are
   elliptical rods of S1's 7 mm2 (2.7 mm wide, 3.3 mm tall) at 3.2 mm above the margin plane.
4. The copings, connectors and pontic are united and the two dies (with their cement space) cut out.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `pm1_md` | 7 mm | S2 table (mean): maxillary first premolar crown, mesiodistal | +-0.5 mm |
| `pm1_bl` | 9 mm | S2 table (mean): maxillary first premolar crown, buccolingual | +-0.5 mm |
| `pm1_h` | 8.5 mm | S2 table (mean): maxillary first premolar crown height (cervical line to buccal cusp) | +-0.7 mm |
| `pm2_md` | 7 mm | S2 table (mean): maxillary second premolar (the pontic) crown, mesiodistal | +-0.7 mm |
| `pm2_bl` | 9 mm | S2 table (mean): maxillary second premolar crown, buccolingual | +-0.5 mm |
| `pm2_h` | 8.5 mm | S2 table (mean): maxillary second premolar crown height | +-0.7 mm |
| `m1_md` | 10 mm | S2 table (mean): maxillary first molar crown, mesiodistal | +-0.5 mm |
| `m1_bl` | 11 mm | S2 table (mean): maxillary first molar crown, buccolingual | +-0.5 mm |
| `m1_h` | 7.5 mm | S2 table (mean): maxillary first molar crown height | +-0.7 mm |
| `axial_red` | 1.25 mm | S1 Methods (stated range 1-1.5 mm axial reduction; midpoint) | +-0.25 mm |
| `occlusal_red` | 1.75 mm | S1 Methods (stated range 1.5-2 mm occlusal reduction; midpoint) | +-0.25 mm |
| `convergence_total_deg` | 6 deg | S1 Methods (stated): approximately 6 deg convergence | +-2 deg |
| `cusp_relief` | 1 mm | est.: the die is drawn flat-topped; its top sits 1 mm below the reduced cusp tips, half a premolar or molar cusp height, so it stands for an occlusal surface that follows the cusps (S1 Fig. 1 shows the premolar die taller than the molar die) | +-0.5 mm |
| `die_top_round` | 1 mm | est.: rounded occlusal line angles of the prepared dies (not stated) | +-0.5 mm |
| `wall` | 0.5 mm | S1 Methods (stated): copings 0.5 mm thick | +-0.02 mm |
| `cement_gap` | 0.07 mm | S1 Methods (stated): 70 um cement space on the inner surface | +-0.01 mm |
| `gap_starts_above` | 0.5 mm | S1 Methods (stated): the cement space spares the 0.5 mm marginal band | +-0.1 mm |
| `connector_area` | 7 mm2 | S1 Methods (stated): connector areas set to 7 mm2 | exact |
| `connector_h_over_w` | 1.2 ratio | est.: posterior connectors are drawn a little taller (occluso-gingival) than wide (buccolingual); S1 states only the area | +-0.3 |
| `connector_z` | 3.2 mm | est.: connector center 3.2 mm above the margin plane, in the middle third of the abutments, clear of the gingival embrasure | +-0.8 mm |
| `pontic_cutback` | 1.5 mm | est.: the pontic is a reduced core that leaves about 1.5 mm for veneering porcelain on each side and on top (S1 Fig. 2 shows a pontic smaller than both copings) | +-0.5 mm |
| `pontic_md` | 5.6 mm | est.: pontic core length between the copings (S2's 7 mm tooth width less the contact areas taken by the connectors) | +-0.7 mm |
| `pontic_lift` | 0.5 mm | est.: the pontic core's lowest point 0.5 mm above the abutment margin plane, leaving room for ridge-lap porcelain | +-0.5 mm |

## What the evidence pins down

- copings 0.5 mm thick over a 70 um cement space that starts 0.5 mm above the margin (S1)
- 7 mm2 connectors between two abutment copings and a pontic: a premolar-pontic-molar framework (S1)
- the preparations: chamfer, about 6 deg convergence, 1-1.5 mm axial and 1.5-2 mm occlusal reduction (S1)
- the build: Concept Laser Mlab with Dentaurum remanium star (S1)

## Still guessed

- the actual die sizes of S1's PA12 master model (the paper gives none), so the overall length (about 22.6 mm) is good to +-1.5 mm
- the connector's shape, height and position (only the 7 mm2 area is stated)
- the Mlab's layer thickness and parameters (S1 gives none for this group)
- the pontic core's size and form
- the build orientation and supports (not stated)
- **Plausible, not from evidence:** the dies drawn as flat-topped elliptical frustums (real preparations follow the cusps)
- **Plausible, not from evidence:** the pontic core drawn as a smooth ovoid with a small flat occlusal table (no cusps)
- **Plausible, not from evidence:** elliptical connectors 1.2 times taller than wide, centered 3.2 mm above the margin plane
- **Plausible, not from evidence:** the three units on a straight line (the posterior arch curves slightly) with the margins in one plane
- **Plausible, not from evidence:** a flat 0.57 mm margin ring on the finish-line plane rather than a metal edge following the chamfer

## Model and FT-1

- Bounding box 22.6 × 9.7 × 6.4 mm, volume 0.3 cm³ (2.5 g in CoCrW by handbook density; 0.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.72 (up axis z, height 6.38 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.58 (up axis z, height 6.38 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.919 (up axis z, height 6.38 mm)
- Fine features: none flagged
- Full-size section that fits: the whole framework at full size: about 22.6 x 9.6 x 6.3 mm, on the D25 sleeve, D40 or T3 plate

## Printing it on FT-1

The framework is about 22.6 x 9.6 x 6.3 mm, so it fits FT-1 whole at full size on all three beds (on the D25
sleeve's 20.8 mm circle only stood on end or tilted; flat on the D40 or T3 plate). Dental labs build bridge
frameworks tilted about 45 deg with the copings' open margins facing up or sideways so that the coping roofs and
the pontic underside get supports; flat with the margins on the plate, the coping roofs bridge 4.5-7.5 mm over the
cavities and need internal supports. The 0.5 mm coping wall is above FT-1's 0.40 mm 'near the limit' line and
the 7 mm2 connectors are solid, so it is a fair test of a real dental framework. CoCr is the real alloy; 316L or
17-4PH are FT-1's stand-ins until a CoCr powder is run. The Mlab that built S1's frameworks is itself a
small-platform machine, close in scale to FT-1.
