# Boeing additively manufactured satellite (US 11,827,389): printed base panel with tank interface ring and four thruster-bracket rings: reconstruction

Bottom wall of the primary structure of Boeing's additively manufactured small satellite: the base panel carries the propellant tank and the launch separation system through its central interface ring and the four thruster brackets through its corner rings, and bolts through its side walls to the four printed radiator panels; the top equipment panel closes the box (S1).

Catalog row `boeing-additively-manufactured-satellite-panels` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity C**: skin, wall, rib and ring thicknesses, the cavity depth range and the body width range are stated in S1 (B-level numbers); the plan layout (ring sizes and positions, raised corners, edge depth) is read off the patent's oblique figures 9-10 (C).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`boeing-additively-manufactured-satellite-panels.step`](boeing-additively-manufactured-satellite-panels.step), [`boeing-additively-manufactured-satellite-panels.stl`](boeing-additively-manufactured-satellite-panels.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [US 11,827,389 B2: Additively manufactured satellite](https://patents.google.com/patent/US11827389B2/en) (The Boeing Company (USPTO; Google Patents), 2023-11-28) | US patent (public domain drawings) | body width 10-30 in, preferably 16-20 in; base panel skins, side walls and ribs about 0.08 in (0.05-0.125 in); ring portions 1.5-2x the skins; cavities taper to a maximum depth of 0.5-2 in; four cavities and four ribs; central interface ring and four thruster-bracket rings in raised corners (FIGS. 9-12); radiator and equipment panel numbers for context |

Committed reference images (public domain or openly licensed only):

- [`ref-us11827389-figs9-10.png`](ref-us11827389-figs9-10.png): US 11,827,389 B2 sheet 7: FIGS. 9-10, the base panel from inside and outside (S1; US patent drawing (public domain))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Thicknesses from S1 (stated): skins, side walls and ribs about 0.08 in; ring wall and annular portions 1.5-2x
   (1.75x used); cavities taper to a maximum depth of 0.5-2 in (1.25 in used).
2. Width 450 mm, the midpoint of S1's preferred 16-20 in (400-500 mm) body width.
3. Plan layout read off FIGS. 9-10 (oblique views, scaled by the panel's own width): central opening about 0.40 W,
   annular portion about 0.56 W, corner rings about 0.14 W bore at about 0.36 W from the center, side walls about
   0.04 W tall, about 24 fastener columns round the central ring.
4. The convex cross-shaped outer skin is simplified to a square frustum over the four cavities.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `width` | 450 mm | S1: main body 'between approximately 16-20 inches (400-500 millimeters) in width' (stated range, midpoint) | +-50 |
| `skin` | 2.032 mm | S1: inner skin, outer skin, side walls and ribs 'approximately 0.08 inches thick' (stated) | +-0.3 |
| `ring_wall` | 3.556 mm | S1: annular portions and ring wall 1.5-2x the skin (stated range, 1.75x used) | +-0.6 |
| `cavity_depth_max` | 31.75 mm | S1: cavities taper to a maximum depth of 0.5-2 in (stated range, 1.25 in used) | +-0.75 in |
| `edge_depth` | 12 mm | S1 FIG. 10: the convex outer skin meets the inner skin near the perimeter; edge depth about a third of the maximum (scaled) | +-6 |
| `side_wall_h` | 18 mm | S1 FIGS. 9-10: side walls rise toward the interior about 0.04x the width (scaled) | +-6 |
| `center_ring_id` | 180 mm | S1 FIGS. 9-10: central opening about 0.40x the width (scaled from the oblique views) | +-15 % |
| `center_flange_od` | 252 mm | S1 FIG. 9: annular portion about 0.56x the width (scaled) | +-15 % |
| `center_bolts` | 24 count | S1 FIG. 9: about 24 fastener columns round the ring (counted, about) | +-4 |
| `corner_ring_id` | 63 mm | S1 FIGS. 9-10: thruster-bracket ring opening about 0.14x the width (scaled) | +-20 % |
| `corner_ring_od` | 90 mm | S1 FIG. 9 (scaled) | +-20 % |
| `corner_offset` | 162 mm | S1 FIGS. 9-10: corner ring centers about 0.36x the width from the center along each axis (scaled) | +-10 % |
| `corner_raise` | 10 mm | S1 FIG. 9: raised corner portions 522 (scaled) | +-5 |
| `bolt_hole` | 4.5 mm | est.: fastener holes (M4 clearance) | +-1 |
| `side_holes_pitch` | 45 mm | S1 FIG. 10: side-wall fastener holes about 10 per side (counted, about) | +-10 |

## What the evidence pins down

- base panel: hollow double skin about 0.08 in (2 mm) thick, four interior cavities split by four planar ribs along the arms of a cross-shaped convex outer skin, a central interface ring for the propellant tank and separation system, four thruster-bracket interface rings in raised corners, side walls with fastener holes overlapping the radiator panels (S1, FIGS. 9-12)
- ring wall and annular portions 1.5-2x the skin; cavities taper to 0.5-2 in deep (S1)
- laser-sintered aluminum alloy panels; titanium alloy tank and thruster brackets (S1)

## Still guessed

- the satellite width within 400-500 mm
- ring diameters and positions (scaled from oblique figures)
- cavity shape, fastener columns and holes
- **Plausible, not from evidence:** the convex outer skin drawn as a square frustum
- **Plausible, not from evidence:** raised corners drawn as solid 10 mm pads (the patent's are raised skin)
- **Plausible, not from evidence:** fastener hole size and spacing
- **Plausible, not from evidence:** the exact width (450 mm, the midpoint of the preferred 400-500 mm)

## Model and FT-1

- Bounding box 450.0 × 450.0 × 49.8 mm, volume 1387.4 cm³ (3704.4 g in AlSi10Mg by handbook density; 3704.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.104x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.104 (up axis z, height 49.75 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0563 (up axis z, height 49.75 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0333 (up axis x, height 450.0 mm)
- Fine features: smallest wall 0.212 mm at 0.104 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.47 mm at 0.104 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 100 x 45 mm strip across the panel edge (2 mm skins, a rib and the side wall with two fastener holes), cut 11 mm tall, on the T3 plate

## Printing it on FT-1

The panel is 450 mm square and about 50 mm deep, so whole-part prints are about 0.08x. The patent's own design rules
suit FT-1 well (faces within 45 deg of the build axis, triangular grids so no supports are needed). Print a full-size
edge strip with the 2 mm double skin, one rib and the side wall on the T3 plate, or one thruster-bracket ring (90 mm,
too big for D40; take a 45 mm arc of it) to test the 1.75x reinforced ring wall. AlSi10Mg is an FT-1 alloy.
