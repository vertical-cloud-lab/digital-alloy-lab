# Titanium cable guard for a US ground combat vehicle, EBM printed (GDLS with GE Additive, 2019): reconstruction

Guard that protects a cable run where it leaves the hull or a mounting face of a US ground combat vehicle (the vehicle is not named in S1; GE Additive's photo was taken in front of an Abrams display). The OEM guard was an 18-part welded steel box; GDLS and GE Additive redesigned it as one titanium part, printed by electron-beam melting, as the first metal-printed part planned for a US ground combat vehicle, with production on EBM Q20plus machines (S1); a weight reduction of about 85 % was reported (S2).

Catalog row `gdls-titanium-cable-guard-ebm` in [`../catalog.md`](../catalog.md). Process EBM (electron-beam powder bed fusion, GE Additive Arcam Q20plus), material Ti-6Al-4V. **Fidelity C**: shape read from GE Additive's floor photo of the printed guard beside the 18-part steel guard (S1): a four-hole mounting flange with scalloped edges, a hollow tube that leaves it square and turns through about 90 deg, and an open V trough at the end. Size scaled from the hands in GE Additive's hand-held photo (fingers and thumb, about 1.3 mm/px, +-25 %). S1 says titanium; Ti-6Al-4V (the usual EBM alloy) is assumed.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`part.yaml`](part.yaml), [`render.png`](render.png). `gdls-titanium-cable-guard-ebm.step` and `gdls-titanium-cable-guard-ebm.stl` are in the release zip, not in git ([STEP and STL files](../README.md#step-and-stl-files)). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [GE Additive and General Dynamics Land Systems collaborate on 3D printed metal part for US ground combat vehicle](https://3dprint.com/245066/ge-additive-dynamic-land-systems-collaborate-on-3d-printed-metal-part-us-ground-combat-vehicle/) (3DPrint.com, 2019-05-24) | copyrighted, cited only (photos kept out of the repo) | 'a titanium cable guard', printed at GDLS's Pittsburgh production site, to 'replace an older 18-part steel component', production on EBM Q20plus machines; GE Additive photo 'Additive specialists from GDLS demonstrating cable guard evolution' (GEADPR019, 777 x 495 px: the old steel guard and the printed guard held in hands, in front of a vehicle display marked 'M1A...'); a second GE Additive photo (764 x 436 px) of the printed guard beside the steel one on the floor, from which the shape is read |
| S2 | [GE Additive to assist General Dynamics Land Systems with metal Additive Manufacturing incorporation](https://www.metal-am.com/ge-additive-to-assist-general-dynamics-land-systems-with-metal-additive-manufacturing-incorporation/) (Metal AM magazine, 2019-05) | copyrighted, cited only | second account, read from its Internet Archive copy (the site blocks the runner): replaces an 18-piece welded steel component with an 85 % weight saving; built on Arcam EBM Q20plus systems at GE Additive's Pittsburgh facility |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. GE Additive's floor photo (S1) shows the printed guard beside the old steel guard: a four-hole flange with
   scalloped edges, a tube leaving it square and turning about 90 deg, and an open V trough at the far end. The
   steel guard is a welded box channel with a four-hole flange and a sloped end.
2. In the hand-held photo (S1) the fingers and thumb give about 1.3 mm/px: the printed guard's flange is about 82
   mm across and its tube about 34-41 mm.
3. Drawn: an 85 mm flange (holes on a 68 mm square), a 34/24 mm hollow tube rising 25 mm and bending 90 deg on a
   45 mm radius, a 40 mm straight run and a 62 mm wide V trough 45 mm long, plus one gusset.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `flange_w` | 85 mm | S1 hand-held photo, the flange spans about 63 px at about 1.3 mm/px (fingers and thumb for scale) — sets the scale of the rest | +-25 % |
| `flange_t` | 5 mm | est.: thin mounting plate (S1 floor photo, edge seen at low resolution) | +-2 mm |
| `bolt_sq` | 68 mm | S1 floor photo, the four holes sit near the tab ends, about 0.8 of the flange width apart | +-15 % |
| `bolt_hole` | 9 mm | est.: M8 clearance; holes about 0.1 of the flange width in the floor photo | +-2 mm |
| `scallop_r` | 18 mm | S1 floor photo, the flange edges are scalloped between the four bolt tabs | +-40 % |
| `tube_od` | 34 mm | S1 floor photo, the tube is about 0.4 of the flange width across | +-20 % |
| `tube_id` | 24 mm | est.: a hollow tube carrying the cable (wall about 5 mm) | +-30 % |
| `rise` | 25 mm | S1 floor photo, the tube leaves the flange square before bending (straight run est.) | +-50 % |
| `bend_r` | 45 mm | S1 floor photo, the tube turns through about 90 deg on a radius about half the flange width | +-30 % |
| `run` | 40 mm | S1 floor photo, straight run after the bend before the trough | +-40 % |
| `trough_w` | 62 mm | S1 floor photo, the open V trough at the end is about 0.7 of the flange width across | +-25 % |
| `trough_l` | 45 mm | S1 floor photo, trough length about half the flange width | +-30 % |
| `trough_t` | 4 mm | est.: trough wall | +-1.5 mm |

## What the evidence pins down

- one printed titanium part replacing an 18-part welded steel guard (S1)
- flange with four bolt holes, curved tubular arm, open trough at the end (S1 floor photo)
- about 85 mm across the flange and about 170 mm long overall (S1 hand-held photo)
- EBM on GE Additive Q20plus machines (S1)

## Still guessed

- every size to +-25 %
- wall thicknesses and whether the tube is closed
- the alloy grade
- the vehicle (S1 says only 'US ground combat vehicle'; the photo was taken in front of an Abrams-marked display)
- **Plausible, not from evidence:** a hollow tube (the cable is taken to run inside it, as in the steel box guard)
- **Plausible, not from evidence:** the single gusset between flange and tube
- **Plausible, not from evidence:** the trough as a plain 90 deg V
- **Plausible, not from evidence:** the tube path as one 90 deg bend (the photo shows a smoother S)

## Model and FT-1

- Bounding box 172.5 × 85.0 × 92.0 mm, volume 105.5 cm³ (467.5 g in Ti-6Al-4V by handbook density; 281.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.176x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.129 (up axis y, height 85.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.176 (up axis y, height 85.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.113 (up axis z, height 92.0 mm)
- Fine features: none flagged
- Full-size section that fits: the flange with its four holes, scallops and the tube's root: about 85 x 85 mm (too wide for T3), so a 47 mm strip across the flange through two holes and the tube root, 11 mm tall

## Printing it on FT-1

At about 172 x 85 x 92 mm the guard does not fit FT-1's beds at full size; a 0.18x copy fits the D40 plate. The
useful full-size pieces are a 47 mm-wide strip of the flange through two bolt holes and the tube's root (about 85 x
47 mm, 11 mm tall), or the V trough's end (62 mm wide, its 4 mm walls a good thin-wall test). The real part is EBM
titanium; Ti-6Al-4V by LPBF is the close stand-in.
