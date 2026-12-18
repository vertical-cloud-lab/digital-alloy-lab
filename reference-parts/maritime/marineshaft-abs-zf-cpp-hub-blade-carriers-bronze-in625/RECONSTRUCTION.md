# Controllable-pitch propeller hub and blade carriers (ZF) of a chemical tanker: blade seal areas rebuilt with bronze and carriers with Inconel 625 by laser cladding (ABS surveyor, 2022): reconstruction

Hub of a controllable-pitch propeller, which holds the blades and turns them to change pitch, and the blade carriers that each blade bolts to (S1). The seal areas keep seawater out of the oil-filled hub.

Catalog row `marineshaft-abs-zf-cpp-hub-blade-carriers-bronze-in625` in [`../catalog.md`](../catalog.md). Process Powder laser cladding (DED): two layers of bronze on the hub's blade seal areas and Inconel 625 on the blade carriers; machined, material NAB (C95800). **Fidelity D**: S1 names the parts and the cladding but gives no size for the hub or the carriers; the only stated size, the new coupling's 510 mm bore, sets the shaft diameter, and the hub is drawn with typical proportions (a plausible shape).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `marineshaft-abs-zf-cpp-hub-blade-carriers-bronze-in625.step` and `marineshaft-abs-zf-cpp-hub-blade-carriers-bronze-in625.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [MarineShaft Repaired Propeller Equipment for Chemical Tanker](https://www.ship-technology.com/contractors/bearings/marineshaft/pressreleases/marineshaft-repaired-propeller-equipment/) (Ship Technology (MarineShaft press release), undated (images uploaded 2022-11)) | copyrighted, cited only | a chemical tanker's ZF controllable-pitch propeller: the shaft's hydraulic coupling had rotated and seized; a new coupling in 28Mn6, 'Ø750/510×650 mm'; the shaft cone's damage MAG-welded under ABS rules, heat treated and machined, NDT by FORCE Technology; 'We used laser cladding to rebuild the hub's blade seal areas to their original size. Two layers of bronze cladding was applied.'; 'The blade carriers were welded up by laser cladding and machined to fit the new dimension of the hub. For this, we used Inconel 625 material.'; blade feet and bolt areas machined clean; new sliding blocks from the maker; final measurements witnessed by an ABS surveyor |
| S2 | [A chemical tanker incident required a new coupling and repair of the propeller equipment in a hurry](https://cyprusshippingnews.com/2022/11/10/a-chemical-tanker-incident-required-a-new-coupling-and-repair-of-the-propeller-equipment-in-a-hurry/) (Cyprus Shipping News (MarineShaft's case note), 2022-11-10) | copyrighted, cited only | the same case, dated: an unplanned docking at a Swedish shipyard; the new coupling made in 12 working days; '2 layers of bronze cladding was applied.'; 'For this, we used Inconel 625 material.'; 'LPI test carried out accordingly' |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A hollow hub revolved about the shaft axis, with four blade ports and a machined seat around each (the clad seal areas), and a blade carrier in each port: a disc with eight bolt holes and a crank pin into the cavity. All sizes are estimates scaled from the stated 510 mm shaft (S1). The cladding, two layers of bronze of about 0.8 mm each, was machined back to the original size, so it lies within the drawn surfaces and is not marked. The hub and the four carriers are five separate solids.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `shaft_d` | 510 mm | S1 stated: the new shaft coupling is Ø750/510 x 650 mm, so the shaft is 510 mm where the coupling grips it (used only to size the hub) | +-0 (stated, coupling bore) |
| `hub_d` | 1450 mm | est.: about 2.8 times the shaft diameter, typical of controllable-pitch hubs | +-25 % |
| `hub_len` | 1500 mm | est.: about equal to the hub diameter | +-25 % |
| `Z` | 4 count | est.: four blades, the usual number on a controllable-pitch propeller (not stated) | 3 to 5 |
| `port_d` | 700 mm | est.: blade port, about 0.48 of the hub diameter | +-20 % |
| `seat_d` | 860 mm | est.: machined seat around each port, the blade seal area that was clad | +-20 % |
| `seat_depth` | 35 mm | est.: seat sunk below the hub's crown | +-50 % |
| `wall` | 165 mm | est.: hub wall around the central cavity (cavity radius 560 mm) | +-30 % |
| `fwd_d` | 1040 mm | est.: forward face that bolts to the shaft flange, about 2 shaft diameters | +-20 % |
| `aft_d` | 900 mm | est.: aft end where the hub cap fits | +-25 % |
| `carrier_d` | 690 mm | est.: blade carrier, 5 mm radial clearance in the port | +-20 % |
| `carrier_t` | 130 mm | est.: blade carrier from the seat down to the cavity | +-30 % |
| `n_bolts` | 8 count | est.: blade bolts on each carrier | 6 to 10 |
| `bolt_d` | 56 mm | est.: blade bolt holes (about M52) | +-20 % |
| `bolt_circle` | 560 mm | est. | +-15 % |
| `pin_d` | 130 mm | est.: crank pin that the crosshead's sliding block drives | +-30 % |
| `pin_len` | 120 mm | est. | +-30 % |
| `pin_offset` | 200 mm | est.: crank pin's offset from the blade axis | +-30 % |
| `layer_t` | 0.8 mm | est.: 0.8 mm per layer, MarineShaft's figure in other case notes (two bronze layers on the seal areas) | +-0.3 mm |

## What the evidence pins down

- a ZF controllable-pitch propeller on a chemical tanker (S1)
- the hub's blade seal areas rebuilt with two layers of bronze, and the blade carriers with Inconel 625, by laser cladding (S1)
- the new shaft coupling is Ø750/510 x 650 mm in 28Mn6 (S1); LPI test (S2); final measurements witnessed by an ABS surveyor (S1)

## Still guessed

- every size of the hub and the carriers
- the number of blades
- the hub's and carriers' metals
- where on the carriers the Inconel 625 went (S1 says they were machined to fit the hub's new size)
- **Plausible, not from evidence:** hub 1,450 mm across and 1,500 mm long, about 2.8 times the 510 mm shaft (not stated)
- **Plausible, not from evidence:** four blades (not stated), each port 700 mm with an 860 mm machined seat (the seal area)
- **Plausible, not from evidence:** a hollow hub with a 1,120 mm central cavity; the crosshead, sliding blocks, hub cap and blades are not drawn
- **Plausible, not from evidence:** blade carriers as 690 mm discs with eight bolt holes and a crank pin, set in the ports with 5 mm clearance
- **Plausible, not from evidence:** hub and carriers drawn in nickel-aluminum bronze (7.64 g/cm3); neither metal is stated

## Model and FT-1

- Bounding box 1500.0 × 1450.0 × 1450.0 mm, volume 1018773.1 cm³ (7783426.7 g in NAB (C95800) by handbook density; 2720124.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0103x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0076 (up axis z, height 1449.98 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0103 (up axis z, height 1449.98 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0103 (up axis z, height 1449.98 mm)
- Fine features: smallest wall 0.36 mm at 0.0103 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.577 mm at 0.0103 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the hub is 1.45 m across; a full-size 11 mm slab through a seat's clad rim (bronze over the hub metal, about 100 x 40 x 11 mm) fits T3

## Printing it on FT-1

Far above FT-1 at any scale. A full-size coupon of a clad seal area (two bronze layers on the hub metal) or of a carrier's Inconel 625 layer, up to 110 x 49 x 11 mm, fits T3; the parts themselves are a laser-cladding repair.

## Notes

The same job made a new shaft coupling (28Mn6, machined), MAG-welded the propeller shaft's cone under ABS rules, and fitted new sliding blocks from the maker (S1); none of those is additive, so they are not cataloged.
