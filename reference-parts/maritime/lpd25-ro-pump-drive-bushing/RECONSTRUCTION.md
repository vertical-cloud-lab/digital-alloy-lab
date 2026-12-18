# Reverse osmosis pump sprocket bushing, USS Somerset (LPD 25): stainless steel, printed and machined aboard on a hybrid wire DED machine: reconstruction

Split taper bushing that locks the large toothed sprocket of the reverse osmosis pump drive to its shaft; the pump makes the crew's drinking water (S1, S3).

Catalog row `lpd25-ro-pump-drive-bushing` in [`../catalog.md`](../catalog.md). Process laser-wire DED on Snowbird Technologies' SAMM Tech (Meltio head with a CNC), cut from its baseplate and machined aboard (S1-S4), material 316L. **Fidelity D**: the form (a split taper bushing with three screw holes and a keyed bore, in a toothed sprocket) is read from public-domain photos (S2, S3), but the only scale is a hand in an 800 px photo (+-25 %); the taper, length, bore and key are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `lpd25-ro-pump-drive-bushing.step` and `lpd25-ro-pump-drive-bushing.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D printer solves engineering challenges onboard USS Somerset](https://www.dvidshub.net/news/476635/3d-printer-solves-engineering-challenges-onboard-uss-somerset) (US Navy via DVIDS, 2024-07-19) | US-gov public domain | a critical component of the reverse osmosis pump shattered; metal hybrid machine; no dimensions |
| S2 | [Sailor and Marine adjust final fitting of 3D printed component aboard USS Somerset (DVIDS image 8537212)](https://www.dvidshub.net/image/8537212/sailor-and-marine-adjust-final-fitting-3d-printed-component-aboard-uss-somerset) (US Navy via DVIDS, 2024-07-16) | US-gov public domain | the printed part fitted into the center of a large toothed sprocket; also images 8537198 (cutting the baseplate) and 8537207 |
| S3 | [Impact at RIMPAC: NPS students enhance fleet readiness with 3D printing technology](https://nps.edu/-/impact-at-rimpac-nps-students-enhance-fleet-readiness-with-3d-printing-technology) (Naval Postgraduate School, 2024-08-16) | US-gov public domain | caption of photo 240718-M-M0302-1003: a 3D-printed stainless steel reverse osmosis pump sprocket bushing being installed; the Snowbird hybrid wire DED machine embarked on Somerset in a 10 ft container |
| S4 | [USS Somerset employs Meltio's metal 3D printing to overcome mission challenge](https://3dprint.com/315190/uss-somerset-employs-meltios-metal-3d-printing-to-overcome-mission-challenge/) (3DPrint.com, 2024-12-12) | copyrighted, cited only | SAMM Tech combines Meltio's wire-laser deposition with a CNC platform for post-processing; photo of the new part installed |
| S5 | [Edison literature search: dimensions of valves, piping and repairs (wave 9)](../edison/dimensions-valves-piping-repairs/answer.md) (Edison Scientific (this repo), 2026-12-18) | search output | no published dimension; a 2026 NPS symposium paper places the part on SAMM Tech (Meltio wire-DED head, FANUC-controlled CNC) |

Committed reference images (public domain or openly licensed only):

- [`ref-installed.jpg`](ref-installed.jpg): the installed bushing's face in the sprocket hub: the split, the screw holes and the bore, with fingers for scale (S3; US-gov public domain (US Marine Corps photo 240718-M-M0302-1003, cropped to the bushing))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

S3's photo of the installed part shows a round face set in the hub of a large spoked sprocket, with a radial split line, three screw holes and a central bore, which is the face of a split taper bushing. The face is about 63 px across and the fingers turning a screw in it about 11 px wide (17 mm), so about 100 mm. S2's photos show the printed cylinder about as tall as it is wide on its baseplate. A standard 8 deg taper, a keyed bore and three through holes are drawn.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `d_face` | 100 mm | S3 photo: face about 63 px across beside fingers about 11 px wide (17 mm) | +-25 % |
| `taper` | 8 deg | est.: included angle of a standard split taper bushing (Taper-Lock type) | +-2 |
| `len` | 76 mm | S2 (8537198): the printed cylinder stands about as tall as it is wide; est. after machining | +-20 mm |
| `bore` | 32 mm | S3 photo: the central bore is about 0.3 of the face | +-8 mm |
| `key_w` | 10 mm | est.: ISO key for a 30-38 mm shaft | +-2 mm |
| `key_d` | 3.3 mm | est.: hub keyway depth for a 10 mm key | +-1 mm |
| `split` | 1.5 mm | S3 photo: a radial split line through the face (saw cut); width est. | +-1 mm |
| `holes` | 3 - | S3 photo: three screw holes in the face | +-1 |
| `hole_d` | 9 mm | est.: about a tenth of the face | +-3 mm |
| `hole_pcd` | 68 mm | S3 photo: holes at about two thirds of the face diameter | +-10 mm |

## What the evidence pins down

- a stainless steel sprocket bushing for the RO pump drive, printed and machined aboard during RIMPAC 2024 (S1, S3)
- a split face with three screw holes and a central bore, set in the hub of a large toothed sprocket (S3 photo)
- made on a hybrid wire DED machine (Snowbird Technologies' SAMM Tech, a Meltio wire-laser head with a CNC) (S3, S4)

## Still guessed

- face diameter (+-25 %)
- taper, length, bore and key
- hole size and positions
- alloy grade
- **Plausible, not from evidence:** 8 deg included taper (Taper-Lock type) and a 76 mm length
- **Plausible, not from evidence:** 32 mm bore with a 10 mm key
- **Plausible, not from evidence:** three 9 mm through holes on a 68 mm circle
- **Plausible, not from evidence:** 316L as the density key: S3 says stainless steel, and 316L is the usual stainless wire for wire-laser DED

## Model and FT-1

- Bounding box 100.0 × 100.0 × 76.0 mm, volume 453.6 cm³ (3606.2 g in 316L by handbook density; 1211.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.197x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.145 (up axis z, height 76.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.197 (up axis z, height 76.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.197 (up axis z, height 76.0 mm)
- Fine features: smallest channel/hole 0.296 mm at 0.197 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the bushing (100 x 100 x 76 mm) is too big for FT-1; an 11 mm slice of the face end, with the split, the keyway and the holes, fits D40 at 0.4x or T3 as a half

## Printing it on FT-1

100 x 100 x 76 mm: no. Print an 11 mm slice of the large end at about 0.4x on D40, or half of it at full size on T3.

## Notes

Earlier versions drew a flanged insert of estimated size in an unstated metal; the NPS article (S3) names it a stainless steel sprocket bushing. Individuals named in the captions are omitted.
