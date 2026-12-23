# Exhaust valve cage of a Deutz TBD645 marine engine, seat rebuilt by robotic laser cladding with Inconel 625 on GGG40 cast iron (DES Marine Engineering, 20 of 96 overhauls): reconstruction

Exhaust valve cage of a medium-speed marine diesel engine: a removable insert in the cylinder head that carries the exhaust valve's guide and seat and leads the exhaust gas out sideways (S1).

Catalog row `des-marine-deutz-tbd645-exhaust-valve-cage-in625-seat` in [`../catalog.md`](../catalog.md). Process Robotic laser powder cladding (DED) of Inconel 625 on the valve seat; machined to the nominal 109 mm, material Low-carbon steel. **Fidelity D**: S1 states the seat's nominal diameter (109 mm) and its replacement limit, but no other size, and its photos are about 275 px wide with no scale, so a typical cage of that seat is drawn (a stated feature and a plausible shape).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `des-marine-deutz-tbd645-exhaust-valve-cage-in625-seat.step` and `des-marine-deutz-tbd645-exhaust-valve-cage-in625-seat.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Impact of laser cladding technology on the reduction of marine engine component repair cost (Pusty, Kojro and Kosiuczenko)](https://doi.org/10.17402/677) (Scientific Journals of the Maritime University of Szczecin 85 (157), 16-23, 2026-03-31) | open access; cited only | case study of refurbishing exhaust valve cages for the Deutz TBD645 engine: the cages 'integrate the valve guide, the sealing seat of the exhaust valve face, and cooling channels'; 'DES Marine Engineering carried out 96 overhauls, 20 of which applied laser cladding (using Inconel 625 powder)'; procedure qualified to DIN EN ISO 15614-7 for laser powder cladding on a spheroidal graphite cast iron (GGG40) substrate; 2 kW YAG and mobile IPG fiber lasers, KUKA KR6 and KR5 robots; seat 'restored to the nominal dimensions (ϕ = 109 (+0.1/−0.2) mm)'; dye penetrant crack inspection, hydraulic pressure test, blue-ink contact check; the cage is replaced when the seat exceeds ϕ 111.5 mm; unit repair cost 70-80 % lower and total overhaul cost 40-60 % lower; Figures 1-8 photograph the cages |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A cylindrical cage body with a two-bolt lug plate on top, the seat cone and gas passage revolved and cut from below, a side outlet, and the valve guide bore. Only the 109 mm seat is a stated size; the rest is drawn at proportions read from S1's small photos. The Inconel 625 cladding was machined to the nominal seat, so it is the drawn seat face.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `seat_d` | 109 mm | S1 stated: seat restored to nominal ϕ 109 (+0.1/−0.2) mm | +0.1/-0.2 mm |
| `seat_limit` | 111.5 mm | S1 stated: cage replaced when the seat exceeds ϕ 111.5 mm (not drawn) | stated |
| `od` | 160 mm | est.: cage body, from S1's photos (no scale given) | +-20 % |
| `H` | 330 mm | est.: cage length, about twice its diameter in S1's photos | +-25 % |
| `throat_d` | 95 mm | est.: gas passage above the seat | +-15 % |
| `seat_h` | 8 mm | est.: axial height of the conical seat face | +-50 % |
| `port_d` | 100 mm | est.: side exhaust outlet; drawn 5 mm larger than the throat so the two bores do not meet as equal cylinders | +-20 % |
| `port_z` | 150 mm | est.: outlet center above the seat face | +-25 % |
| `guide_d` | 22 mm | est.: valve guide bore | +-25 % |
| `flange_w` | 240 mm | est.: top lug plate across its two bolt holes, from S1's photo of the assembled cage | +-25 % |
| `flange_b` | 100 mm | est.: lug plate width | +-25 % |
| `flange_t` | 30 mm | est.: lug plate thickness | +-40 % |
| `bolt_d` | 22 mm | est.: lug bolt holes | +-25 % |
| `bolt_pitch` | 180 mm | est.: bolt hole spacing | +-20 % |

## What the evidence pins down

- exhaust valve cages of the Deutz TBD645 engine, with integral guide, seat and cooling channels (S1)
- the seat rebuilt with Inconel 625 by robotic laser powder cladding on GGG40 cast iron and machined to ϕ 109 (+0.1/−0.2) mm; replaced beyond ϕ 111.5 mm (S1)
- 20 of 96 overhauls by DES Marine Engineering used laser cladding; procedure qualified to DIN EN ISO 15614-7; dye penetrant, pressure and blue-ink checks (S1)

## Still guessed

- every size but the seat
- the seat angle
- the clad thickness
- which vessels' engines the cages came from
- **Plausible, not from evidence:** a 160 mm cage body 330 mm long with a side exhaust outlet, a 95 mm gas passage and a 22 mm valve guide bore (not stated)
- **Plausible, not from evidence:** a two-bolt lug plate on top, as in S1's photo of the assembled cage
- **Plausible, not from evidence:** cooling channels not drawn
- **Plausible, not from evidence:** GGG40 cast iron drawn at steel density (7.85 g/cm3; GGG40 is about 7.1)

## Model and FT-1

- Bounding box 240.0 × 160.0 × 330.0 mm, volume 5031.5 cm³ (39497.6 g in Low-carbon steel by handbook density; 13434.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0921x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0688 (up axis y, height 160.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0921 (up axis y, height 160.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0584 (up axis x, height 240.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slab through the clad seat lip (Inconel 625 on cast iron, about 30 x 25 x 11 mm) fits T3

## Printing it on FT-1

The cage (about 240 x 160 x 330 mm) is far above FT-1 at full size. A full-size slab through the seat lip, with the clad seat face, fits T3 easily.

## Notes

S1 names no vessel. Its cost figures: process cost EUR 250-383 per kg of deposit, and EUR 125,000-200,000 a year saved by a fleet refurbishing 50 to 80 valves (S1's estimate).
