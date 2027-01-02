# A lattice plate and ten pieces to print first on FT-1

Issue 579. This is what we'd print first on FT-1 from the reconstructions in [`catalog.md`](catalog.md). Every part
piece comes from a metal AM implant with an FDA 510(k) clearance. So does every lattice coupon except one, from a
CE-marked cup. Nine of the ten part pieces are grade B: their geometry comes from stated dimensions or published
measurements. The tibial tray is grade C. Every piece fits an FT-1 bed at full size.

What sets AM implants apart is the porous lattice that bone grows into. So the first build is a **lattice plate**: ten
full-scale coupons, one for each unit cell we solved to a product's published pore size and porosity. They run from
the coarsest, with 1.0 mm pores, to the finest, with 0.30 mm pores and 0.16 mm struts, which is below FT-1's estimated
resolution. After that come ten pieces of the parts themselves: four spinal cages and the sacroiliac implant, two
acetabular shell caps, a tibial tray, a mandible plate and a cranial mesh. The part pieces are the reconstructed
**envelopes**, printed solid; each product's lattice is its coupon on the plate. Together the two show whether FT-1
can make the outer shape and whether it can make the porous structure.

The coupons come from the lattice solver in [`_lib/medlib.py`](_lib/medlib.py). The part pieces are cut out of the
models by [`make_print_sections.py`](make_print_sections.py). Each part's `print/` folder holds a preview PNG and a JSON
record of the fit. The STL and STEP files are in the zip on the draft release `reference-parts-medical-implants`, under
the same paths: for example `stryker-tritanium-pl-cage/print/whole-part.stl`. Cut faces are flat, and they open any
window or bore they cross.

**Materials.** FT-1's first powder is AlSi10Mg and its second is 316L. The implants are Ti-6Al-4V (most of them ELI)
or CP titanium. Printed in AlSi10Mg or 316L, the pieces test geometry:

- whether FT-1 resolves the struts and pores;
- whether the powder comes out of the pores;
- how thin plates and meshes distort;
- how flat a 74 mm tray comes out.

They say nothing about strength, fatigue, corrosion or biocompatibility, and none of them is an implant.

**Beds.** These come from [`_lib/refpart.py`](_lib/refpart.py), with a 2 mm margin at each edge:

- the T3 plate is 112 x 51 mm, with builds up to 11 mm tall;
- the D40 plate is 39.8 mm across, with builds up to 15 mm tall.

**FT-1 thresholds.** These are our estimates from the 76 um spot and common LPBF practice, not FT-1 measurements:

- a strut or wall under 0.4 mm is near the limit, and under 0.2 mm is below it;
- a pore or channel under 0.8 mm is near the limit, and under 0.4 mm is below it.

## Plate 1: ten implant lattices on one T3 plate

![Published implant lattices against FT-1's estimated limits](lattice-limits.png)

Each dot in the chart is a unit cell solved to a product's published pore size and porosity
([`lattice_chart.py`](lattice_chart.py); every point is listed in [`lattice-limits.csv`](lattice-limits.csv)). Most
published implant lattices sit in FT-1's "near the limit" band for both struts and pores. Only Lima's Trabecular
Titanium clears both limits. Medacta's pores clear the pore limit, but the octet cell solved to its pore size and
porosity has 0.38 mm struts, while the published micro-CT measured 0.65 mm. So the real cell is coarser than the
octet guess, and its struts would clear the limit too.

The plate holds the ten labeled cells, coarsest at A1 and finest at B5. Each is an 8 or 10 mm disc: the porous layer at
its published thickness on a dense base. Shell coupons sit on a base as thick as the shell's dense wall. Cage coupons
are fully porous on a 0.8 mm base. Positions are the disc centers in mm from the plate center, with x along the 112 mm
side. That leaves at least 8 mm between discs, and the slicer can place them from the table below. The expected mass
is the model's solid volume (coupon JSON `volume_mm3`) times 2.67 g/cm3 for AlSi10Mg or 7.99 g/cm3 for 316L.

| Pos (x, y) | Lattice, from | Grade | Cell | Strut (mm) | Pore (mm) | Porosity | Coupon dia x height (mm) | Expected mass AlSi10Mg / 316L (g) | FT-1 flags |
|---|---|---|---|---|---|---|---|---|---|
| A1 (-36, +8) | [Medacta Mpact 3D Metal shell](medacta-mpact-3d-metal-acetabular-shell/RECONSTRUCTION.md) (micro-CT table) | B | octet 2.64 mm | 0.38 | 1.00 | 79 % | 10 x 6.3 | 1.09 / 3.26 | struts near |
| A2 (-18, +8) | [Lima Delta TT cup](limacorporate-delta-tt-acetabular-cup/RECONSTRUCTION.md) (micro-CT table) | B | hexagonal 1.30 mm | 0.44 | 0.84 | 71 % | 10 x 6.0 | 1.05 / 3.15 | none |
| A3 (0, +8) | [Adler Fixa Ti-Por cup](adler-ortho-fixa-ti-por-acetabular-cup/RECONSTRUCTION.md) (maker) | D | dodecahedron 1.65 mm | 0.34 | 0.69 | 64 % | 10 x 5.5 | 0.94 / 2.82 | struts near, pores near |
| A4 (+18, +8) | [SpineArt JULIET Ti cage](spineart-juliet-ti/RECONSTRUCTION.md) (maker) | D | dodecahedron 1.37 mm | 0.25 | 0.65 | 73 % | 8 x 4.0 | 0.22 / 0.66 | struts near, pores near |
| A5 (+36, +8) | [Zimmer Biomet OsseoTi sleeve](zimmer-biomet-oss-osseoti-sleeves-and-augments/RECONSTRUCTION.md) (maker) | D | Voronoi 1.85 mm | 0.28 | 0.48 | 70 % | 8 x 2.7 | 0.22 / 0.66 | struts near, pores near |
| B1 (-36, -8) | [Stryker Tritanium PL cage](stryker-tritanium-pl-cage/RECONSTRUCTION.md) (range midpoints) | B | Voronoi 2.01 mm | 0.37 | 0.45 | 60 % | 8 x 4.0 | 0.27 / 0.82 | struts near, pores near |
| B2 (-18, -8) | [Stryker Trident II Tritanium shell](stryker-trident-ii-tritanium-acetabular-shell/RECONSTRUCTION.md) (micro-CT medians) | B | Voronoi 1.69 mm | 0.35 | 0.36 | 54 % | 10 x 4.9 | 0.90 / 2.69 | struts near, pores below |
| B3 (0, -8) | [K2M Cascadia TL cage](k2m-cascadia-tl-3d-interbody/RECONSTRUCTION.md) (range midpoint) | B | cubic 0.46 mm | 0.19 | 0.40 | 70 % | 8 x 4.0 | 0.23 / 0.70 | struts below, pores below |
| B4 (+18, -8) | [Globus HEDRON cage](globus-hedron-t-p-lumbar-spacers/RECONSTRUCTION.md) (design threshold) | B | Voronoi 1.17 mm | 0.18 | 0.30 | 70 % | 8 x 4.0 | 0.23 / 0.70 | struts below, pores below |
| B5 (+36, -8) | [SI-BONE iFuse-3D](si-bone-ifuse-3d/RECONSTRUCTION.md) (maker) | B | dodecahedron 0.68 mm | 0.16 | 0.30 | 58 % | 8 x 2.8 | 0.31 / 0.92 | struts below, pores below |

Notes on the table:

- **Grade** is the part's envelope grade.
- **Pore** is the mean local thickness of the solved cell. "From" says where the pore size and porosity came from.
- Each coupon is at `<slug>/print/lattice-coupon.stl` in the zip. Its record is `lattice-coupon.json` in git, and the
  cell is drawn in `<slug>/lattice.png`.

**What to measure.**

1. **Weigh each coupon after clearing the powder,** and compare it with the expected mass:
   - heavier means powder stuck in the pores, or struts that came out thick;
   - lighter means struts that came out thin or broke.
2. **Check the pores under a stereo microscope or by micro-CT, if one is available.** Look for:
   - whether they are open;
   - how thick the struts are;
   - whether the cell repeats.
3. **Expect the finest three (B3 to B5) to fail.** That is on purpose: where they fail is FT-1's limit for implant
   lattices.

## The ten part pieces

| # | Part | Grade | FDA clearance | Piece (full size) | Bed | What it tests |
|---|---|---|---|---|---|---|
| 1 | [Stryker Tritanium PL cage](stryker-tritanium-pl-cage/RECONSTRUCTION.md) | B | 510(k) K152304, Nov 2015 | [whole cage, 28 x 9 x 9.9 mm](stryker-tritanium-pl-cage/print/whole-part.png) | T3 or D40 | a whole posterior lumbar cage: bullet nose, 6 degree lordosis, graft and side windows, endplate teeth, 4 mm inserter hole |
| 2 | [SI-BONE iFuse-3D](si-bone-ifuse-3d/RECONSTRUCTION.md) | B | 510(k) K162733, Mar 2017 | [whole implant, 10.7 x 9.5 x 45 mm](si-bone-ifuse-3d/print/whole-part.png) | T3 | the triangular rod (7.0 mm inscribed core, 45 mm long), lying on a flat face: its fenestrations and the 2.5 mm cannula along its length |
| 3 | [K2M Cascadia TL cage](k2m-cascadia-tl-3d-interbody/RECONSTRUCTION.md) | B | 510(k) K150481, Aug 2015 | [whole cage, 32 x 12 x 10.9 mm](k2m-cascadia-tl-3d-interbody/print/whole-part.png) | T3 or D40 | a whole lumbar cage: 7 degree lordosis, graft and transverse windows, teeth |
| 4 | [4WEB Anterior Spine Truss System](4web-anterior-spine-truss-system-asts/RECONSTRUCTION.md) | B | 510(k) K170851, Aug 2017 | [whole cage, 32 x 21 x 10.6 mm](4web-anterior-spine-truss-system-asts/print/whole-part.png) | T3 or D40 | an open truss (struts about 1.1 mm, est.) between two thin endplate rims: overhanging struts and nodes |
| 5 | [Stryker Trident II Tritanium shell](stryker-trident-ii-tritanium-acetabular-shell/RECONSTRUCTION.md) | B | 510(k) K161569, Oct 2016 | [polar cap, 35.7 x 13.9 mm](stryker-trident-ii-tritanium-acetabular-shell/print/pole-cap-36mm.png) | D40 | the 54 mm shell's dome at full curvature, 4.95 mm wall, apical hole |
| 6 | [Lima Delta TT cup](limacorporate-delta-tt-acetabular-cup/RECONSTRUCTION.md) | B | 510(k) K112898, Dec 2012 | [polar cap, 35.7 x 14.3 mm](limacorporate-delta-tt-acetabular-cup/print/pole-cap-36mm.png) | D40 | the dome of a 58 mm cup made by EBM, with the same curvature and wall as the full cup |
| 7 | [KLS Martin IPS mandibular plate](kls-martin-ips-implants-mandibular-reconstruction/RECONSTRUCTION.md) | B | 510(k) K163579, Nov 2017 | [whole plate, 89.6 x 29.9 x 2.5 mm](kls-martin-ips-implants-mandibular-reconstruction/print/whole-part.png) | T3 | a long, thin, curved plate: 2.5 mm thick and 8 mm wide on a 120 degree arc, with 2.0 mm screw holes at 8 mm pitch; curl and warp |
| 8 | [Meticuly patient-specific mesh](meticuly-patient-specific-titanium-mesh-implants/RECONSTRUCTION.md) | B | 510(k) K210099, Dec 2021 | [whole mesh, 50 x 40 x 5.4 mm](meticuly-patient-specific-titanium-mesh-implants/print/whole-part.png) | T3 | a 0.6 mm thick domed sheet with 2.0 mm perforations at 5 mm pitch: the thinnest wall in the set, and its distortion |
| 9 | [Stryker Triathlon Tritanium tibial baseplate](stryker-triathlon-tritanium-tibial-baseplate/RECONSTRUCTION.md) | C | 510(k) K123486, May 2013 | [tray with keel and peg roots, 74 x 46.8 x 10.9 mm](stryker-triathlon-tritanium-tibial-baseplate/print/tray-and-keel-root-11mm.png) | T3 | the largest flat area in the set (a 74 mm tray, 3 mm plate and 3 mm rim): flatness and warp, and how the keel meets the plate |
| 10 | [Medacta Mpact 3D Metal shell](medacta-mpact-3d-metal-acetabular-shell/RECONSTRUCTION.md) | B | 510(k) K171966, Mar 2018 | [polar cap, 35.7 x 14.9 mm](medacta-mpact-3d-metal-acetabular-shell/print/pole-cap-36mm.png) | D40 | a second EBM shell (58 mm), for comparison with #6 |

## Why these ten

1. **Stryker Tritanium PL cage.** Porous titanium interbody cages are the largest group in the catalog (122 of its 275
   products), and they are anchor 1 in [`ANCHORS.md`](ANCHORS.md). The PL cage's length, width,
   height and lordosis come from its FDA device-identifier (GUDID) records. It is small enough to print whole on either
   bed.
2. **SI-BONE iFuse-3D.** A whole implant at full size. A published in-vivo study of the implant states its 7.0 mm core
   and 45 mm length. Lying on a flat face, it tests a 45 mm long cannula and windows through every face.
3. **K2M Cascadia TL cage.** A second whole lumbar cage, with length, width and lordosis from the maker's sell sheet.
   Its cubic lattice (B3 on the plate) is one of the finest in the set.
4. **4WEB ASTS.** The truss cage is the one design in the set built from open struts rather than a lattice inside a
   solid envelope. Its struts and nodes test overhangs at full size.
5. **Trident II Tritanium polar cap.** Stryker's laser-built shell is the best-documented cup in the catalog. Two
   published comparisons of AM shells give its wall, the thickness of its porous layer, and its pore size. A 35.7 mm cap carries the
   dome's full curvature, the apical hole, and the edges of the screw holes.
6. **Delta TT polar cap.** Lima's EBM cup, cleared in December 2012. (Exactech's Novation Crown Cup with InteGrip came
   earlier, in November 2010.) Its Trabecular Titanium lattice (A2) is the only one in the catalog that clears both of
   FT-1's estimated limits.
7. **KLS Martin IPS mandibular plate.** The 510(k) gives the plate family's ranges: width, thickness, arc, hole pitch
   and screw size. Patient-specific CMF plates are anchor 3. A flat 89.6 mm plate 2.5 mm thick shows how far FT-1
   curls a long, thin part.
8. **Meticuly mesh.** A 0.6 mm thick perforated dome, inside the 0.4 to 0.9 mm range its 510(k) states. It is the
   thinnest sheet in the set, so it shows whether FT-1 can hold a patient-specific mesh to its curve.
9. **Triathlon Tritanium baseplate.** Stryker reports more than a million cementless Tritanium knees since 2013 (see
   `ANCHORS.md`). The tray is anchor 2's sibling. Its footprint is grade C, from the all-poly tibia size table. The
   piece is the whole tray with the first 7.9 mm of its keel and pegs: the largest flat area in the set.
10. **Mpact 3D Metal polar cap.** Medacta's EBM shell, whose lattice (A1) has a published micro-CT table. Printed
    beside #6, it gives two EBM shells to compare.

## Also cut and ready

Every part that doesn't fit FT-1 whole has a full-size piece in its `print/` folder (140 pieces from 138 parts), and
every part with a sourced lattice has a coupon (37 coupons). Each part's pieces are listed at the end of its
`RECONSTRUCTION.md`; the lists below name the main groups.

- **Acetabular polar caps, 35.7 mm (D40):**
  - shells: G7, REDAPT, Fixa Ti-Por, AK Medical 3D ACT, Novation Crown Cup, EPORE, the Dalian tantalum cup, Velora,
    Trinity PLUS, Trinity EVO, LINK MobileLink, the Mpact 3D Metal Foam Cup, the DYNASTY BIOFOAM shell, ONVOY 3D and
    iNSitu;
  - flanged and custom cups: the Delta Revision TT cup-cage, the ProMade custom cup, the DePuy TriFlange, aMace, Onkos
    My3D and the Fan 2015 pelvic cup.
- **Tibial trays with the root of the keel (T3):** Persona OsseoTi, LEGION CONCELOC, ATTUNE Affixium, GMK 3D Metal,
  Truliant, iTotal Identity and EVOLUTION AM BIOFOAM.
- **Femoral component and limb salvage (T3):** the Triathlon Gold and iTotal CR femoral components' distal condyles, the ELEOS
  BIOGRIP proximal tibia's plateau slab and the Pantheon proximal femur's distal ring.
- **Cones and sleeves:**
  - cone half-rings, the bottom 10.9 mm: the Triathlon, Medacta, Lima AMF, Link TrabecuLink and Optetrak cones;
  - ring slices: the OSS and Vanguard 360 sleeves.
- **Spine:**
  - lower 10.9 mm slabs: Tesera, Ventana-A, 4WEB lateral, CONDUIT, HEDRON A, MATRIXX, Anteralign TL and HARRIER-SA;
  - other pieces: the half-length Cascadia lateral cage, the C2 vertebral body, the Hawkeye vertebral body replacement
    end slice, and the 14.8 mm end of the iFuse Bedrock Granite;
  - the generated cage and SI builds that don't fit whole: a lower 10.9 mm slab or the end 14.9 mm of each,
    including the BowTie interarticular implant and the 4WEB SI Joint Truss shell.
- **Foot and ankle:**
  - talus and calcaneus slabs;
  - the ankle truss cage;
  - ankle tibial trays: Kinos Axiom and APEX 3D;
  - the bone-segment ring and the TTC fusion cage slab.
- **Shoulder, hip augment, CMF, cranial and thorax:**
  - the SMR TT glenoid, the ProMade glenoid, the INHANCE stemless humeral implant, the Veritas, LINK Embrace and
    ReUnion AM baseplates, and the mid-plane slab of the MSS 3D Metal stem;
  - the ARTT, Mpact 3D Metal Augments II and TrabecuLink augment slabs;
  - the TRUMATCH plate, the BioArchitects cranial plate strip, and edge pieces of the 3D MAC, EASYMADE-TI and PRIMARY
    cranial plates;
  - the middle 108 mm of the Aragon and Anatomics sternal plates.

Run `python make_print_sections.py <slug>` in the CadQuery environment to re-cut any piece. The SECTIONS table at the
top of the script gives each cut in the model's own coordinates.
