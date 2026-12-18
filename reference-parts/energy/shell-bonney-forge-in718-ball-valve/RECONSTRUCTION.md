# Shell / B.F.E. Bonney Forge floating ball valve: printed Inconel 718 body, closure, ball and stem (PEKK seats not modeled): reconstruction

Sour-service isolation valve for oil and gas and chemicals plants: Shell's printed Inconel 718 floating ball valve, with a hollow body and closure about 40% lighter than forged, built with B.F.E. Bonney Forge as a step toward an IOGP specification for printed valves and NACE acceptance of printed 718 (S1).

Catalog row `shell-bonney-forge-in718-ball-valve` in [`../catalog.md`](../catalog.md). Process LPBF (powder bed fusion) for the metal parts; FDM PEKK seats, material IN718. **Fidelity D**: S1 gives the type (floating ball), the printed components, the alloys and the printed and forged masses of the body and closure, and one photo, but no size, class or drawing. The NPS 2 Class 300 size is our estimate from those masses; with it, face-to-face (B16.10) and the flanges (B16.5) are standard values, the hollows are sized to bring the model's body and closure masses toward S1's 6.3 kg and 4.7 kg (the model stays heavier; see the dimension table), and everything else (barrel, joint, neck, hollows' shape, ball and stem) is a typical two-piece floating ball valve.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`shell-bonney-forge-in718-ball-valve.step`](shell-bonney-forge-in718-ball-valve.step), [`shell-bonney-forge-in718-ball-valve.stl`](shell-bonney-forge-in718-ball-valve.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [AM Demand Signals: What a Ball Valve From Shell, Bonney Forge Says About 3DP in Oil and Gas](https://3dprint.com/322157/am-demand-signals-what-a-ball-valve-from-shell-bonney-forge-says-about-3dp-in-the-oil-gas-industry/) (3DPrint.com, 2025-12-02) | copyrighted, cited only | floating ball valve; body, closure, stem and ball PBF in Inconel 718, seats FDM in PEKK; body 11.2 kg forged vs 6.3 kg printed (hollow), closure 7.5 kg forged vs 4.7 kg printed (about 40% lighter); not yet NACE certified; IOGP Joint Industry Sprint 2 writing an AM valve specification; photo only, no size or class |
| S2 | [ASME B16.10, Face-to-Face and End-to-End Dimensions of Valves (as tabulated by Wermac)](https://www.wermac.org/valves/dim_valves_ff.html) (ASME, 2022) | copyrighted, cited only | Class 300 raised-face ball valve, NPS 2: face-to-face 216 mm (8.50 in) |
| S3 | [ASME B16.5, Pipe Flanges and Flanged Fittings (NPS 1/2 through NPS 24)](https://www.asme.org/codes-standards/find-codes-standards/b16-5-pipe-flanges-flanged-fittings-nps-1-2-through-nps-24-metric-inch-standard) (ASME, 2020) | copyrighted, cited only | Class 300 NPS 2 flange: OD 165.1 mm (6.50 in), thickness 22.4 mm (0.88 in, raised face included), bolt circle 127.0 mm (5.00 in), 8 holes of 19.1 mm (3/4 in) for 5/8 in studs, raised face 92.1 mm (3.62 in), 1.6 mm high |
| S4 | [ISO 5211, Industrial valves: part-turn actuator attachments](https://www.iso.org/standard/71119.html) (ISO, 2017) | copyrighted, cited only | F07 top flange: 70 mm bolt circle, 4 x M8 (used for the plausible top pad) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the type (floating ball), the printed parts and alloys, and the masses: body 6.3 kg printed vs 11.2 kg forged, closure 4.7 kg vs 7.5 kg.
2. Size: a flanged two-piece floating ball valve whose body and closure weigh about 18.7 kg forged is an NPS 2 Class 300 valve (our estimate). With that, ASME B16.10 gives 216 mm face-to-face and B16.5 gives the 165.1 mm flanges with eight 19.1 mm holes on 127 mm and a 92.1 mm raised face (S2, S3).
3. The body is revolved (flange, hub, 116 mm barrel, joint collar) with a stem neck and top pad; the closure is the other half of the collar, a hub and flange. Annular hollows with 3-4 mm skins in the barrel, hub and closure walls bring the model's masses toward S1's; the model's body and closure masses in IN718 are in the dimension table (`model_body_mass`, `model_closure_mass`). They stay above S1's 6.3 and 4.7 kg, so the real hollows are larger than ours or the valve is a size smaller.
4. The ball (86 mm, full 50.8 mm bore, open position) and stem are separate solids. The PEKK seats are not modeled.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ff` | 216 mm | S2 (ASME B16.10 Class 300 RF ball valve, NPS 2); NPS 2 Class 300 is our estimate from S1's masses | +-0 (if NPS 2 Class 300) |
| `fl_od` | 165.1 mm | S3 | +-0.5 |
| `fl_t` | 22.4 mm | S3 (minimum, raised face included) | +-1 |
| `bolt_pcd` | 127 mm | S3 | +-0.3 |
| `bolt_n` | 8 count | S3 | 0 |
| `bolt_dia` | 19.1 mm | S3 | +-0.3 |
| `rf_dia` | 92.1 mm | S3 | +-0.3 |
| `rf_h` | 1.6 mm | S3 | +-0.1 |
| `bore` | 50.8 mm | est.: full-port NPS 2 bore | +-2 |
| `ball_d` | 86 mm | est.: about 1.7 x bore for a floating ball | +-6 |
| `barrel_r` | 58 mm | est.: barrel around the ball cavity | +-6 |
| `cavity_r` | 46 mm | est.: ball plus 3 mm clearance | +-3 |
| `cavity_half` | 40 mm | est. | +-4 |
| `hub_r` | 40 mm | est.: flange hub | +-5 |
| `joint_x` | 30 mm | est.: body-closure joint, 30 mm right of the ball center | +-10 |
| `collar_r` | 72 mm | est.: bolted body-closure joint collar | +-6 |
| `collar_w` | 12 mm | est.: collar width on each side of the joint | +-3 |
| `stud_n` | 6 count | est. | +-2 |
| `stud_d` | 11 mm | est.: M10 studs | +-2 |
| `neck_r` | 24 mm | est.: stem neck | +-4 |
| `neck_h` | 88 mm | est.: bore centerline to top pad face | +-12 |
| `pad_d` | 90 mm | S4 (F07 pad, est. size) | +-10 |
| `pad_t` | 12 mm | est. | +-3 |
| `stem_r` | 8.5 mm | est.: 17 mm stem | +-2 |
| `void_t` | 6 mm | est.: radial thickness of the barrel hollow (3 mm skins), chosen to bring the printed masses toward S1's 6.3 kg and 4.7 kg | +-2 |
| `drain_d` | 2 mm | est.: powder-removal hole into each hollow, plugged after build | +-1 |
| `model_body_mass` | 7.26 kg | computed from the model in IN718 (8.19 g/cm3); S1 states 6.3 kg printed |  |
| `model_closure_mass` | 5.03 kg | computed from the model in IN718; S1 states 4.7 kg printed |  |

## What the evidence pins down

- floating ball valve; IN718 body, closure, ball and stem by powder bed fusion; PEKK seats by FDM (S1)
- printed body 6.3 kg (forged 11.2 kg) and printed closure 4.7 kg (forged 7.5 kg) (S1)
- with NPS 2 Class 300: face-to-face 216 mm and the B16.5 flanges (S2, S3)

## Still guessed

- the valve size and class
- the shape and placement of the hollows (S1 says only 'hollow')
- barrel, joint and neck proportions
- seat pockets and the stem seal
- **Plausible, not from evidence:** NPS 2 Class 300 size (from the masses)
- **Plausible, not from evidence:** two-piece body with a bolted joint collar 30 mm from the ball center
- **Plausible, not from evidence:** annular hollows in the barrel, hub and closure walls with 2 mm powder drains
- **Plausible, not from evidence:** 86 mm ball with 3 mm cavity clearance
- **Plausible, not from evidence:** F07-style top pad and a 17 mm stem with a tang in the ball slot

## Model and FT-1

- Bounding box 216.0 × 165.0 × 195.5 mm, volume 1691.0 cm³ (13849.0 g in IN718 by handbook density; 4514.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0909x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0667 (up axis y, height 165.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0909 (up axis y, height 165.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0772 (up axis y, height 165.0 mm)
- Fine features: smallest wall 0.273 mm at 0.0909 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.182 mm at 0.0909 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 104 x 40 mm slab through one flange, the hub hollow and the bore (10 mm thick) on T3 at full size; or the closure's hub hollow and drain on D40

## Printing it on FT-1

The valve is 216 x 165 x 190 mm, far larger than FT-1's beds. A full-size slab through one flange, its hub hollow and the bore
fits T3 and tests the closed internal hollow with its 2 mm powder drain, which is the feature S1 credits for the 40% mass
saving: an enclosed void in a pressure wall has to come out clean of powder and be inspected (CT) before the drain is plugged.
