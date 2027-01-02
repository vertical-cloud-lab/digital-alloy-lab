# Vallourec WAAM riser lifting plug, VAM TTR HW connection, 100 t, 175 kg, 50 cm (Timor Sea workover, 2021-22): reconstruction

Handling tool for a workover riser string: lifting plugs join the rig elevator and the pipe so long tubulars can be lifted and moved (S3); this one screws into a VAM TTR HW riser box and carries about 100 t. Printed by WAAM so a non-standard, 15% larger size could be delivered in under two months (S1, S3).

Catalog row `vallourec-weatherford-viv-ttr-hw-lifting-plug` in [`../catalog.md`](../catalog.md). Process WAAM, then machining, testing and VAM threading, material Steel (grade not stated). **Fidelity C**: The outer profile, a 500 mm flange and a threaded pin, is measured from the photo of the finished plug in Vallourec's success story (S3) and scaled to its stated 50 cm diameter, taken as the flange. The bore is not visible: a through bore of 343 mm puts the model's mass in steel at the stated 175 kg. The VAM TTR thread form is proprietary and drawn as annular saw-teeth at the photo's pitch.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`vallourec-weatherford-viv-ttr-hw-lifting-plug.step`](vallourec-weatherford-viv-ttr-hw-lifting-plug.step), [`vallourec-weatherford-viv-ttr-hw-lifting-plug.stl`](vallourec-weatherford-viv-ttr-hw-lifting-plug.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Vallourec delivers 3D-printed plugs for offshore Australia intervention](https://www.offshore-mag.com/regional-reports/australia-new-zealand/article/14223264/vallourec-delivers-3dprinted-plugs-for-offshore-australia-intervention) (Offshore Magazine, 2022-01-07) | copyrighted, cited only | VAM TTR HW riser lifting plugs, 100 metric ton lift capacity; WAAM (welding source on a robot arm) in Singapore, then machined, tested and VAM threaded; special non-standard diameters (15% higher) to fit Weatherford's existing equipment; delivered in under two months instead of three to four; Timor Sea workover |
| S2 | [Vallourec 3D prints WAAM downhole part to American Petroleum Institute standards](https://3dprint.com/313061/vallourec-3d-prints-waam-downhole-part-to-american-petroleum-institute-standards/) (3DPrint.com, 2024) | copyrighted, cited only | the 100 t lifting plug among Vallourec's WAAM parts, made in one-third the time of a forged part; carbon steel in general (catalog row) |
| S3 | [Vallourec 3D-printed lifting plug deployed in Timor Sea (success story)](https://www.vallourec.com/app/uploads/sites/2/2023/11/Weatherford-Vallourec-AM-success_story.pdf) (Vallourec, 2021-11) | copyrighted, cited only | two VAM TTR HW riser lifting plugs made by WAAM on Vallourec's robot in Singapore for Weatherford, 175 kg each, a tailor-made diameter of 50 cm, about 100 t load; OD increased by 15% at the customer's request to fit existing equipment, redesigned to avoid a weight increase; under 2 months instead of 3 to 4; lifting plugs join the rig elevator and the pipe and are usually made from forged thick-wall bar. Photo on p. 2 (323 x 245 px) of the machined plug standing on its flange, read here for its proportions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S3's photo shows the finished plug standing on its flange: a wide flange with one radial hole on its side, and a pin
   above it, threaded over its top part with a plain band below. Widths and heights were read in pixels at the
   silhouette edges and scaled so the flange is the stated 50 cm (2.18 mm per px).
2. The revolved profile: a 500 mm flange 153 mm tall and a 395 mm pin 225 mm tall, threaded over its top 179 mm at the
   photo's crest spacing (7.9 mm), with 5 mm chamfers and two 26 mm radial holes at the flange's mid-height.
3. The bore is not visible: a 343 mm through bore puts the model's mass in steel at about the stated 175 kg.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `flange_od` | 500 mm | S3 (stated: a tailor-made diameter of 50 cm, taken as the flange, the plug's largest diameter; 229 px in the photo) | +-2 |
| `flange_h` | 153 mm | S3 photo: 69 to 72 px at the flange's silhouette edges | +-8 % |
| `pin_od` | 395 mm | S3 photo: 181 px (thread crests) | +-5 % |
| `pin_h` | 225 mm | S3 photo: 103 px at the pin's silhouette edges, flange top to pin top | +-8 % |
| `thread_len` | 179 mm | S3 photo: threaded zone 82 px from the pin top; the rest down to the flange is a plain band | +-10 % |
| `thread_pitch` | 7.9 mm | S3 photo: crests every 3.6 px along eight columns, near the photo's resolution limit | +-1.5 |
| `thread_depth` | 2 mm | plausible: VAM TTR thread form is proprietary | +-0.7 |
| `hole_dia` | 26 mm | S3 photo: one radial hole on the flange's side at mid-height, about 12 px | +-6 |
| `hole_count` | 2 count | plausible: one is visible; a second opposite is assumed | +-1 |
| `mass_kg` | 175 kg | S3 (stated: 175 kg each) | +-2 |
| `bore` | 343 mm | est.: not visible; a through bore set so the model's mass in steel (7.85 g/cm3) is the stated 175 kg | +-15 |

## What the evidence pins down

- VAM TTR HW riser connection, about 100 t lift (S1, S3)
- two plugs, 175 kg each, a tailor-made 50 cm diameter, the OD 15% larger than standard at the customer's request (S3)
- the shape: a 500 mm flange about 153 mm tall under a 395 mm pin about 225 mm tall, threaded over its top 180 mm (S3 photo)
- WAAM in Singapore, then machined, tested and VAM threaded; under two months instead of three to four (S1, S3)

## Still guessed

- the bore and any internal pockets
- the thread form, taper and seal
- the riser size (not stated)
- the steel grade
- **Plausible, not from evidence:** a plain 343 mm through bore, set so the mass is the stated 175 kg (the real plug may be hollowed differently)
- **Plausible, not from evidence:** annular saw-teeth 2 mm deep for the VAM TTR thread (not helical, no seal or taper)
- **Plausible, not from evidence:** two radial holes in the flange (one is visible)
- **Plausible, not from evidence:** 5 mm chamfers

## Model and FT-1

- Bounding box 500.0 × 499.8 × 378.0 mm, volume 22262.9 cm³ (174763.4 g in Steel (grade not stated) by handbook density; 59441.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0397x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0291 (up axis z, height 378.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0397 (up axis z, height 378.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0397 (up axis z, height 378.0 mm)
- Fine features: none flagged
- Full-size section that fits: not a resolution piece: print/pin-wall-slab-11mm, a full-size 26 x 11 x 108 mm slab through the pin wall and threads (26 mm wall, 2 mm teeth) on T3, or a 0.04x scale model on D40

## Printing it on FT-1

The plug is 500 mm across and 378 mm tall, a WAAM part. On FT-1 it is only useful as a scale model (0.04x fits the D40
bed) or a full-size slab through the threaded pin wall; its point is the WAAM near-net shape plus machining route,
which FT-1's LPBF does not test.
