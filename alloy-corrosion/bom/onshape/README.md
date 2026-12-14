# The corrosion setup in Onshape

On [#264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264) (2026-12-02) Ben asked for every
printed part in the lab's Onshape, in a folder called "corrosion setup" inside the CubXL folder. Parts that go
together were to share one document, with an assembly. **They're in the
[corrosion setup](https://cad.onshape.com/documents?nodeId=226ec787c161201bff865f30&resourceType=folder)
folder (Vertical Cloud Lab > vcl-shared > CubXL > corrosion setup): 8 documents, 26 Part Studios and 8
assemblies.** Like the rest of CubXL, they're owned by Vertical Cloud Lab. Sign in to the lab's Onshape to open
them.

| Document | Part Studios (BOM rows) | Assembly |
| --- | --- | --- |
| [Electrode cap](https://cad.onshape.com/documents/bd2489fc953aaaae02a086fe) | P01 cap, P02 carrier, P18 O-ring cap (fallback), the cap for the bent reference | *Electrode cap assembly*: the carrier in the cap. *Electrode cap assembly, bent reference*: the carrier in the bent reference's cap |
| [Coupon tray](https://cad.onshape.com/documents/0ab4379bcd9e8e2a33beb0a6) | P06 tray, P03–P05 well lids v2 (-006, -008, -010), P07 shims (1 and 3 mm), P19 key | four -006 lids on stations S1–S4, and four keys in the tray's pockets |
| [Cup block](https://cad.onshape.com/documents/d341a42efe49d561a7890af9) | P08, P19 key | four keys |
| [Tube rack](https://cad.onshape.com/documents/d1f0ddbac4a15cb7b7ef528e) | P10, P12 tube fit strip, P19 key | two keys |
| [Tip waste cup](https://cad.onshape.com/documents/b12c5c3cf0cedb2a46d15586) | P09, P19 key | one key, under the cup's centre |
| [Tip rack 2 x 15](https://cad.onshape.com/documents/9bf19d7402129154089e77f3) | P11, P12 tip fit strip, P19 key | two keys |
| [Bench cell](https://cad.onshape.com/documents/f76f6ea1c478fe643a264496) | P15 body, P16 clamp, P17 cover | the cell with its clamp and cover on |
| [Deck keys](https://cad.onshape.com/documents/793f71bafe8aa2234876a4d8) | P19 with the 0.05 mm nub, and P19 line to line | none |

[`onshape.json`](onshape.json) links every Part Studio and assembly, with the checks below.

![The assemblies, as Onshape renders them](onshape-assemblies.png)

*Rendered by Onshape's own shaded-view API ([`onshape_views.py`](onshape_views.py)). The cap with the bent
reference isn't shown.*

## What's in a document
- **Each Part Studio is the repo's STEP file, imported.** Its tab is named after the BOM row ("P01 Electrode
  cap"). Its part has the BOM row as its part number and the BOM's note as its description. No material is set.
- **The assembly is the last tab,** at the bottom right, after the Part Studios.
- **Each assembly holds its parts where the repo's CAD puts them.** The base part (the cap, tray, cup block,
  rack, cup or cell body) is fixed, and one Group mate, *Group 1*, holds everything to it. To move a part on
  its own, take it out of the group, or suppress the group and mate the parts properly.
- **The parts keep the repo's frames,** so the assemblies line up with each other and with the deck:
  - the tray, cup block, tube rack, tip waste cup and tip rack are in CubOS deck coordinates. The tray sits at
    deck x 170–275, y 220–275, for example, well away from the origin;
  - the well lids are drawn on the well's axis at the coupon face. The tray assembly puts them at
    (station x, 240, 22), with stations at x 185, 210, 235 and 260;
  - each key is turned with its pocket, its deck-top line on the part's underside, as `deck_keys.py`'s
    `placed_key()` puts it. The key's own Part Studio is in print orientation, latch end down;
  - the electrode cap's origin is the centre of the skirt's underside. Seated on a lid, it sits at
    (station x, 240, 28) on the deck;
  - the bench cell's z 0 is the coupon face, the body's underside.
- **The key is imported into each document that uses it,** so each document stands alone. If the key changes,
  change it in all six documents.

## Not imported
- **P13 vial caps and P14 9-vial holder:** PANDA-BEAR's parts, which the lab already prints. CubXL already has
  `9_vial_holder`.
- **A second rack 1,** the BOM's first choice for P11: Ben's "20uL tip rack" is already in CubXL.
- **The stir modules:** their documents are already in CubXL.
- **Bought parts** (pins, magnets, O-rings, the reference electrode, the coupons). The request was for printed
  parts. `copper/cad` has STEP files for most of them.

## Checks
[`onshape_check.py`](onshape_check.py) read everything back from Onshape and compared it with the repo's STL
files:
- **All 26 Part Studios hold one solid each.** Their volumes are within 0.53 % of the STL's. An STL's flat
  facets cut inside a curve, so a part with round outsides comes out a little larger in Onshape, and one with
  many round holes a little smaller. Every bounding box is within 0.07 mm of the STL's.
- **All 8 assemblies have every planned part (29 instances), at the planned transform.** In each, only the
  base part is fixed, and the Group mate solves (status OK). Each assembly's bounding box matches the STLs
  moved the same way, within 0.07 mm.
- **The bench cell clamp (P16) first came in as a surface.** The STEP holds a closed solid, but Onshape didn't
  accept it as one. Imported again with "join adjacent surfaces", it's a solid of 13,282 mm³, as
  `build_parts.json` has (13.28 cm³). Every import now uses that option.

## How it was made
1. Signed in to the lab's shared account in the browser rig of the root `CLAUDE.md`, with its traffic going
   out through the CubXL Pi.
2. Made the folder with Onshape's own *Create > Folder*: the REST API has no call for folders.
3. [`onshape_import.py`](onshape_import.py) made the documents from [`onshape_plan.py`](onshape_plan.py),
   which lists each document's parts and each assembly's transforms. Each call is the REST API, made by
   `fetch()` inside the signed-in page ([`onshape_session.py`](onshape_session.py)), so it leaves through the
   same browser and network as the sign-in.
4. The first pass fixed every part in each assembly. Onshape then flags each part with "More than one part
   is fixed", so each assembly was redone with only its base part fixed and a Group mate. The script now does
   that from the start.
5. Ran `onshape_check.py`, which wrote [`onshape.json`](onshape.json), and `onshape_views.py`, which drew
   [`onshape-assemblies.png`](onshape-assemblies.png).
6. Signed out, closed the browser and deleted its profile.

To add a part or an assembly, add it to `onshape_plan.py`, sign in as above, and run
`python onshape_import.py <document key>`. It skips what its state file says is already done. Then run
`python onshape_check.py <document key>`.
