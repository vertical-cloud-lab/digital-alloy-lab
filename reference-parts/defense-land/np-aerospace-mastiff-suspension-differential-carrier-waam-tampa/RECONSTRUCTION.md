# Mastiff suspension and differential carrier, wire-arc DED (WAAM) in ER100 steel for NP Aerospace (UK MoD Project TAMPA Spiral 2): reconstruction

Structural carrier between the Mastiff 6x6 protected patrol vehicle's hull and its running gear: it holds the differential in the bay between its arms and carries the suspension brackets bolted to its sides (S1, S4). A safety-critical part that the MoD's Project TAMPA Spiral 2 chose to show that AM can replace a cast, forged or fabricated structure of this size with no redesign (S4).

Catalog row `np-aerospace-mastiff-suspension-differential-carrier-waam-tampa` in [`../catalog.md`](../catalog.md). Process Wire-arc DED (WAAM, ER100 wire, Caracol Vipra XP), heat treated and machined, material HSLA steel. **Fidelity C**: the envelope (540 x 500 x 500 mm) and mass (90 kg delivered, 110 kg in the printer maker's account) are stated (S1, S4); the layout is read from DMC's photo of the bare machined carrier (S4) and Caracol's photo of it with the suspension brackets on (S1), and every feature is a proportion of the envelope. The webs' thickness is not visible and was set so the model weighs about what the sources say. The organic WAAM surfaces are drawn as flat webs and round bends.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`np-aerospace-mastiff-suspension-differential-carrier-waam-tampa.step`](np-aerospace-mastiff-suspension-differential-carrier-waam-tampa.step), [`np-aerospace-mastiff-suspension-differential-carrier-waam-tampa.stl`](np-aerospace-mastiff-suspension-differential-carrier-waam-tampa.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [NP Aerospace produces Mastiff suspension carrier via WAAM, cutting lead times by 50%](https://3dprintingindustry.com/news/np-aerospace-produces-mastiff-suspension-carrier-via-waam-cutting-lead-times-by-50-251756/) (3D Printing Industry, 2026-05-24) | copyrighted, cited only (photos kept out of the repo) | 'a 540 x 500 x 500 mm structure weighing 110 kg', ER100 wire on a Caracol VIPRA XP, 60 h, heat treated and machined, 'extreme overhangs and highly complex organic surfaces'; featured photo (via Caracol, 1200 x 900 px) of the machined carrier with black suspension brackets, a floor plate and a front bar bolted on: two arms with long machined top pads, an open bay between them, a six-bolt front rail |
| S2 | [The additive differential: learnings from the additive manufacture of a safety-critical part via Project TAMPA](https://www.tctmagazine.com/the-additive-differential-learnings-from-the-additive-manufacture-of-a-safety-critical-part-via-project-tampa/) (TCT Magazine, 2026-04-03) | copyrighted, cited only | 'a 90kg suspension & differential carrier', DMC's largest metal AM part; the rest is for subscribers, and its header photo shows Mastiff vehicles, not the part |
| S3 | [Digital Manufacturing Centre delivers 90kg 3D printed military vehicle component](https://3dprinting.com/news/digital-manufacturing-centre-delivers-90kg-3d-printed-military-vehicle-component/) (3DPrinting.com, 2025-09-09) | copyrighted, cited only | second account of the 90 kg and about 500 mm figures (page refused the runner, 403; same text as S4's release) |
| S4 | [Digital Manufacturing Centre (DMC) announces successful delivery of UK's Project TAMPA Spiral 2 component to NP Aerospace (photo captioned 'DMC manufactured Mastiff Suspension & Differential Carrier for NP Aerospace')](https://www.joint-forces.com/?p=84987) (Joint Forces News (DMC release and photo), 2025-09) | copyrighted (photo (c) DMC), cited only | 'a 3D printed 90kg Mastiff suspension and differential carrier', 'each side is approximately 500mm in cube dimensions', wire arc DED, existing performance to be replicated (no redesign); photo (900 x 600 px) of the bare machined carrier from the front right: shape and proportions are read from it |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 and S4 state the envelope, 540 x 500 x 500 mm, and the mass, 110 kg (S1, from the printer maker) or 90 kg
   (S4, DMC's own release); 110 kg is read as the as-printed mass and 90 kg as the machined part (est.).
2. DMC's photo of the bare carrier (S4) shows it from the front right: two arms, each with a long machined top pad
   running front to back, joined at the bottom by a floor that bends up into the arms and by a front rail with six
   holes in its front face. The arms' back edges are concave (an hourglass in side view), so the pads overhang
   them; a lobed bolting flange runs along the lower back edge of each arm. The bay between the arms is open, and the
   concrete floor shows through it behind the bay floor. Caracol's photo (S1) shows the same carrier with black
   suspension brackets on both arms, a black floor plate with two large holes and a black bar held to the front
   rail by six bolts; those bolted-on parts are not modeled.
3. The 540 mm is taken across the arms. Each feature is a proportion of the envelope read from S4. The web
   thickness, which no photo shows, is 18 mm, which brings the model to about the stated mass.
4. The model is a U-shaped web (arms and bay floor, extruded front to back and cut to the hourglass side profile),
   two pads, two front columns, six lugs and the front rail: a few large prisms, so it builds in about a minute.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `width_x` | 540 mm | S1 'a 540 x 500 x 500 mm structure' (stated); the 540 is taken across the two arms (est.: the widest direction in the S1 and S4 photos) | +-2 % (which axis: est.) |
| `depth_y` | 500 mm | S1 (stated); along the arms' top pads (est.) | +-2 % |
| `height_z` | 500 mm | S1 (stated); S4 'each side is approximately 500mm' | +-2 % |
| `mass_delivered` | 90 kg | S4 (DMC's release), S2 'a 90kg ... carrier' (stated) — S1 says 110 kg; read here as the as-printed mass before machining (est.), so the machined model aims at about 90-100 kg | +-10 % |
| `pad_w` | 80 mm | S4 photo: each arm's machined top pad is about 0.15 of the width across the arms | +-20 % |
| `pad_h` | 50 mm | S4 photo: pad depth about 0.1 of the height | +-25 % |
| `pad_notch` | 70 mm | S4 photo: a rectangular notch at the back of each pad's inner edge, about 0.14 of the pad length long and half the pad wide | +-30 % |
| `web_t` | 16 mm | est.: the arm and cradle webs (S4's dark as-deposited faces) are not measurable in the photos; 16 mm, a few WAAM beads, brings the model to about the stated mass | +-40 % |
| `web_inset` | 15 mm | S4 photo: the arm web sits a little inside the pad's outer face | +-10 mm |
| `cradle_r` | 150 mm | S4 photo: the arms' inner faces turn into the floor of the bay through a bend of about 0.3 of the height | +-30 % |
| `back_top` | 110 mm | S4 photo: under the pad the arm web reaches about 0.72 of the pad length from the front; the pad overhangs the rest (the 'extreme overhangs' of S1) — y of the web's back edge just under the pads (front edge at y = -250) | +-30 % |
| `back_waist` | -60 mm | S4 photo: at mid-height the arm narrows to about 0.38 of the pad length (the concave, hourglass back edge) | +-40 mm |
| `back_bottom` | -20 mm | S4 photo: the bay floor stops a short way behind the front rail; the concrete floor shows through the bay behind it | +-40 mm |
| `front_col_w` | 55 mm | S4 photo: machined column down each arm's front edge, with holes in its front face, about 0.1 of the width | +-25 % |
| `front_col_d` | 50 mm | S4 photo: column depth about 0.1 of the depth | +-25 % |
| `rail_d` | 65 mm | S1/S4 photos: the front rail joining the arms' feet, about 0.13 of the depth | +-25 % |
| `rail_h` | 72 mm | S1/S4 photos: rail height about 0.15 of the height | +-25 % |
| `rail_holes` | 6 holes | S1 (six bolts hold a black bar to it) and S4 (six holes in its front face) | exact |
| `bolt_d` | 17 mm | est.: M16 clearance (or tapped M16); the holes read about 0.03 of the rail length | +-4 mm |
| `lug_d` | 56 mm | S4 photo: lobed bolting flange along the lower back edge of each arm, lobes about 0.1 of the height across | +-25 % |
| `lug_n` | 3 lobes | S4 photo: three lobes with a hole each on the left arm (four holes on the right arm's outer face); drawn on the straight part of each arm, at z = 175, 255 and 335 mm (est.) | +-1 |

## What the evidence pins down

- two arms with long machined top pads, joined at the bottom by a floor that bends up into them and by a front rail with six bolt holes; the bay between the arms is open at the top and behind the floor (S4 photo)
- the arms' back edges are concave, so the pads overhang them (S4 photo; S1 'extreme overhangs')
- envelope 540 x 500 x 500 mm (S1) and mass 90-110 kg (S1, S4)
- ER100 wire, WAAM on a Caracol Vipra XP, 60 h, heat treated and machined (S1)

## Still guessed

- the web thickness and every bolt size
- the pads' exact length and the bay's depth
- the hidden faces (the outer faces of the far arm, the underside)
- whether the 90 kg and 110 kg figures are the same part before and after machining
- **Plausible, not from evidence:** flat webs of one thickness for the as-deposited arm and floor surfaces (the real ones are organic and vary)
- **Plausible, not from evidence:** hole sizes and positions, and the pad notch
- **Plausible, not from evidence:** which axis carries the 540 mm
- **Plausible, not from evidence:** the lobed flanges as three plain lugs per arm

## Model and FT-1

- Bounding box 540.0 × 500.0 × 500.0 mm, volume 12119.2 cm³ (95135.5 g in HSLA steel by handbook density; 32358.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.03x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.022 (up axis y, height 500.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.03 (up axis y, height 500.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0283 (up axis y, height 500.0 mm)
- Fine features: smallest channel/hole 0.42 mm at 0.03 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a full-size 46 x 106 x 11 mm slice off the top of one pad with two of its 14 mm holes, on the T3 plate; the whole carrier fits only at about 0.03x

## Printing it on FT-1

At 540 x 500 x 500 mm the carrier is far beyond FT-1: whole, it fits only at about 0.03x, which loses every
feature. Useful full-size pieces are a 46 x 106 x 11 mm slice off the top of one pad (its outer half, two of its
14 mm holes) on the T3 plate, or a 47 mm wide, 11 mm thick slice of the front rail with one of its six bolt holes.
The real part is ER100 steel by wire-arc DED; FT-1's 316L or AlSi10Mg test the geometry only, and a WAAM part's
bead-scale surfaces and residual stresses are not reproduced by LPBF.
