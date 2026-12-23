# Vallourec WAAM on-stream leak-sealing clamp for a pipe elbow (refineries, petrochemical plants), 700 x 400 mm: reconstruction

On-stream leak-sealing clamp: boxed around a leaking pipe elbow while the line stays in service, then filled with sealant through its injection valves (S1 names the use; the method is the usual one for such clamps). Made by wire-arc AM in carbon steel so a custom clamp can be supplied quickly (S1).

Catalog row `vallourec-waam-refinery-leak-sealing-clamp` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED), machined, material Steel (grade not stated). **Fidelity D**: S1 states the use, the 700 x 400 mm size, the 40 kg mass and the carbon steel, and its photo shows the layout: a block around a pipe elbow, split into two halves, studs along both edges and sealant-injection valves on top. Its view is too oblique to scale, so the stated size is taken as the plan envelope and everything inside it is plausible. A solid block of that envelope weighs far more than the stated 40 kg, which is not used.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`vallourec-waam-refinery-leak-sealing-clamp.step`](vallourec-waam-refinery-leak-sealing-clamp.step), [`vallourec-waam-refinery-leak-sealing-clamp.stl`](vallourec-waam-refinery-leak-sealing-clamp.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacturing solutions (WAAM part examples: repair clamp)](https://solutions.vallourec.com/oil-gas/octg/products/additive-manufacturing-solutions) (Vallourec, c. 2024) | copyrighted, cited only | 'On-stream leak sealing clamp for refineries and petrochemical plants', dimensions 700 x 400 mm, weight 40 kg, carbon steel (grade B), made by WAAM; one shop photo (2560 x 1920 px): the clamp boxed around a pipe elbow, painted, split into an upper and a lower half, two heavy studs and nuts along the inner edge and several along the outer edge, about eight sealant-injection valves and some small holes on top, and a seal weld where the pipe enters |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states 700 x 400 mm, 40 kg and carbon steel grade B. Its photo shows the clamp around a pipe elbow: an upper and a
   lower half, two studs on the inner edge, several on the outer edge and about eight injection valves on top.
2. The block is a quarter annulus about the bend center, sized so its plan is 700 x 400 mm, 250 mm tall, around an NPS 6
   elbow on the block's mean radius.
3. A 6 mm sealant cavity runs between 25 mm end lands; M30 stud holes and 10 mm injection ports are drilled; a 1 mm kerf
   at mid-height splits the halves.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `env_x` | 700 mm | S1 (stated: 700 x 400 mm), taken as the plan envelope across the bend | +-20 |
| `env_y` | 400 mm | S1 (stated), taken as the plan envelope from the inner edge to the outer arc | +-20 |
| `pipe_od` | 168.3 mm | plausible: NPS 6 (the pipe looks about half the block's height in the photo) | +-40 |
| `block_h` | 250 mm | plausible: the photo shows the block about 1.5 pipe diameters tall | +-50 |
| `gap` | 6 mm | plausible: sealant cavity around the pipe | +-3 |
| `end_seal_w` | 25 mm | plausible: close-fitting lands at each end | +-10 |
| `stud_d` | 30 mm | plausible: M30 studs (heavy nuts in the photo) | +-6 |
| `inner_studs` | 2 count | S1 photo: two studs along the inner edge | +-0 |
| `outer_studs` | 5 count | S1 photo: several along the outer edge (count partly hidden) | +-2 |
| `valves` | 8 count | S1 photo: about eight injection valves on top | +-2 |
| `valve_bore` | 10 mm | plausible: injection port | +-4 |
| `mass_kg` | 40 kg | S1 (stated); this model weighs about 240 kg, and any solid block filling the stated envelope weighs several times 40 kg, so the stated mass is not used | unknown |

## What the evidence pins down

- an on-stream leak-sealing clamp for refineries and petrochemical plants, 700 x 400 mm, 40 kg, carbon steel (grade B), made by WAAM (S1)
- the layout: a block around a pipe elbow, upper and lower halves, studs along both edges, injection valves on top (S1 photo)

## Still guessed

- the pipe size and bend radius
- every section size
- the cavity and the end seals
- the stud and valve counts and positions
- how the stated 40 kg fits this envelope
- **Plausible, not from evidence:** NPS 6 pipe on a 90 deg bend at the block's mean radius
- **Plausible, not from evidence:** a 250 mm tall block of quarter-annulus plan (radii 134 and 495 mm), sized to the 700 x 400 mm envelope
- **Plausible, not from evidence:** a 6 mm sealant cavity between 25 mm end lands
- **Plausible, not from evidence:** M30 stud holes (2 inner, 5 outer) and eight 10 mm injection ports
- **Plausible, not from evidence:** no studs, nuts, valves or seal welds modeled

## Model and FT-1

- Bounding box 400.0 × 700.0 × 250.0 mm, volume 30453.4 cm³ (239059.1 g in Steel (grade not stated) by handbook density; 81310.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0511x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.044 (up axis z, height 250.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0511 (up axis z, height 250.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0297 (up axis z, height 250.0 mm)
- Fine features: smallest channel/hole 0.511 mm at 0.0511 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: an 11 mm slab across the block at the bend (two halves, the sealant cavity and a stud hole), at 0.25x on T3

## Printing it on FT-1

The clamp is 700 x 400 x 250 mm, a WAAM part with no fine features; FT-1 can print only a scale model or a scaled slab
through the cavity. Not a useful FT-1 print.
