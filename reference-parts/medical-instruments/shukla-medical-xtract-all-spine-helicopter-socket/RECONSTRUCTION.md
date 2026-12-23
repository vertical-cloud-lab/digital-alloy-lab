# Helicopter socket for the Xtract-All Spine implant removal system (17-4PH prototype, generic reconstruction): reconstruction

A revision-spine extraction instrument: the socket seats over the head of a pedicle screw and its rod so the whole construct can be turned out together and bone is preserved. Shukla used metal-printed copies so surgeons could judge the form and fit before production tooling.

Catalog row `shukla-medical-xtract-all-spine-helicopter-socket` in [`../catalog.md`](../catalog.md). Process bound-metal extrusion + sinter (Markforged Metal X; not powder bed), material 17-4PH. **Fidelity D**: No dimension of the socket is published: the only source is a magazine article whose photo is not dimensioned and whose page text names the part and its material and process. The shape and every number are estimated from the class of revision-spine extraction instruments (a socket that closes over the pedicle-screw head and rod, a quick-connect stem and wings to turn it), so this is a plausible stand-in, not a reconstruction of the Shukla design.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`shukla-medical-xtract-all-spine-helicopter-socket.step`](shukla-medical-xtract-all-spine-helicopter-socket.step), [`shukla-medical-xtract-all-spine-helicopter-socket.stl`](shukla-medical-xtract-all-spine-helicopter-socket.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Surgical Tool Prototypes Developed With Additive Manufacturing](https://www.assemblymag.com/articles/95436-surgical-tool-prototypes-developed-with-additive-manufacturing) (Leduc Z, Assembly Magazine, 2020) | copyrighted, cited only | text: Shukla Medical prototypes the Xtract-All Spine removal system sockets (helicopter sockets that allow total screw construct removal) in 17-4 PH on a Markforged Metal X; the photo is not dimensioned and was not reproduced |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The article says only that these are helicopter sockets with quick connections in 17-4 PH. No size is given, so
   the numbers are those of the class: a 12 mm tulip head and 5.5 mm rod (typical polyaxial screw).
2. A 20 mm round body is bored 12.6 mm x 14 mm to take the head, with a 6.2 mm slot through the wall for the rod.
3. A 10 mm quick-connect stem (groove and 6 mm square recess) goes on top, and a 44 mm wing bar across the body
   gives the 'helicopter' grip.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `head_dia` | 12 mm | est.: typical polyaxial tulip head 11-13 mm across (general class knowledge, no source cited) | +-1.5 mm |
| `rod_dia` | 5.5 mm | est.: standard spinal rod 5.5 mm (general class knowledge, no source cited) | +-0.5 mm |
| `bore_dia` | 12.6 mm | est.: head diameter plus 0.3 mm clearance per side | +-0.5 mm |
| `bore_depth` | 14 mm | est.: socket depth over the tulip | +-3 mm |
| `body_dia` | 20 mm | est.: body diameter for a 3.5 mm wall around the bore | +-3 mm |
| `body_len` | 26 mm | est.: socket body length | +-6 mm |
| `rod_slot_w` | 6.2 mm | est.: 5.5 mm rod plus clearance, slot through the side wall for the connecting rod | +-0.5 mm |
| `rod_slot_depth` | 10 mm | est.: slot depth from the open end | +-3 mm |
| `stem_dia` | 10 mm | est.: quick-connect stem diameter | +-2 mm |
| `stem_len` | 18 mm | est.: quick-connect stem length | +-4 mm |
| `wing_w` | 5 mm | est.: helicopter wing (handle lug) width | +-1 mm |
| `wing_span` | 44 mm | est.: tip-to-tip span of the two wings, for a finger grip | +-8 mm |

## What the evidence pins down

- the instrument is a 17-4PH socket with a quick connection used to extract a screw construct (S1)
- it was made as a bound-metal prototype, sintered, not powder-bed (S1)

## Still guessed

- all dimensions
- the engagement geometry and the quick-connect form
- wing shape
- the sinter shrinkage compensation
- **Plausible, not from evidence:** every dimension
- **Plausible, not from evidence:** the wing lugs as a through-bar, the rod slot, the ring groove and the square recess
- **Plausible, not from evidence:** that the socket is a plain round bore (the real one probably has engaging internal features)

## Model and FT-1

- Bounding box 44.0 × 20.0 × 44.0 mm, volume 7.8 cm³ (60.6 g in 17-4PH by handbook density; 20.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.75x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.55 (up axis y, height 19.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.75 (up axis y, height 19.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.447 (up axis y, height 19.99 mm)
- Fine features: none flagged
- Full-size section that fits: the bore end of the socket, a 14 mm tall slice of the 20 mm body with its 6.2 mm rod slot, at full size on the D25 sleeve

## Printing it on FT-1

As modeled the socket is 44 mm across the wings and 44 mm tall, taller than any FT-1 stack (15 mm) and wider than D40, so
print the bore end only: the lower 14 mm of the 20 mm body (12.6 mm bore, 6.2 mm rod slot) fits the D25 sleeve's 20.8 mm
circle at full size. A whole socket needs a scale of about 0.33x. The 3.5 mm wall and 6 mm slot are well above FT-1's
limits. Print the bore up. 17-4PH matches the prototypes (sintered after bound-metal printing); on FT-1 it is simply an
LPBF stand-in. Dimensions are estimates, so treat it as a sizing coupon in the shape of a socket.
