# Stainless steel propeller shaft (one of two, over 20 m) of the Danish frigate HDMS Peter Willemoes, worn aft bearing journals repaired by laser cladding (2020): reconstruction

Port or starboard propeller shaft of an Iver Huitfeldt-class frigate (S1, S2).

Catalog row `marineshaft-hdms-peter-willemoes-propeller-shafts` in [`../catalog.md`](../catalog.md). Process Cold straightening (one shaft), then laser cladding (DED) of the worn aft bearing journals; machined, material 316L. **Fidelity D**: S1 gives the material and a length of more than 20 m, nothing else, so a flanged hollow shaft of typical proportions is drawn (part of an envelope and a plausible shape).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `marineshaft-hdms-peter-willemoes-propeller-shafts.step` and `marineshaft-hdms-peter-willemoes-propeller-shafts.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [MarineShaft Carries Out Navy Repairs](https://maritime-executive.com/corporate/marineshaft-carries-out-navy-repairs) (The Maritime Executive (MarineShaft corporate news), 2020-11-06) | copyrighted, cited only | Danish Navy, 'HDMS Peter Willemoes F363' (as written; see S2): 'Repair of two stainless steel propeller shafts measuring each more than 20 meters.'; one shaft showed deflection after run-out measurement and was cold straightened; 'Both propeller shafts had suffered from wear on the aft bearing journals.'; 'These damages we repaired fast and efficiently using the laser cladding equipment.' The same item describes micro welding on HMS Protector's propeller shaft coupling end (not additive) |
| S2 | [Iver Huitfeldt-class frigate](https://en.wikipedia.org/wiki/Iver_Huitfeldt-class_frigate) (Wikipedia, accessed 2026-12-18) | CC BY-SA 4.0 (text) | infobox: four MTU 8000 20V M70 diesels, 8.2 MW each, two shafts (CODAD); the ships are Iver Huitfeldt (F361), Peter Willemoes (F362) and Niels Juel (F363), so S1's 'F363' does not match the name; the name is taken as right |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A hollow shaft with flanges at both ends, 20.5 m long (S1 says more than 20 m), at an estimated 450 mm diameter sized from the power per shaft. The laser-clad aft bearing journals were machined back to size and are not marked. One shaft is drawn.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 20500 mm | S1 stated: each shaft 'more than 20 meters'; drawn at 20.5 m | +0 to +20 % |
| `D` | 450 mm | est.: 16.4 MW per shaft (two of the four 8.2 MW diesels, S2) at about 200 rpm (not stated) needs roughly 450 mm in stainless steel | +-25 % |
| `bore` | 180 mm | est.: a hollow shaft, as for a controllable-pitch propeller's oil tube (the propeller type is not stated) | 0 to 250 mm |
| `aft_fl_od` | 850 mm | est.: aft flange for the propeller hub | +-25 % |
| `aft_fl_t` | 110 mm | est. | +-30 % |
| `fwd_fl_od` | 800 mm | est.: forward coupling flange | +-25 % |
| `fwd_fl_t` | 100 mm | est. | +-30 % |

## What the evidence pins down

- two stainless steel propeller shafts of HDMS Peter Willemoes, each more than 20 m (S1)
- worn aft bearing journals repaired with laser cladding; one shaft cold straightened (S1)
- the class has two shafts driven by four 8.2 MW diesels (S2)

## Still guessed

- the diameter, bore, flanges and journals
- the cladding alloy and the number of layers (S1 names neither)
- the propeller type (fixed or controllable pitch)
- **Plausible, not from evidence:** 450 mm across with a 180 mm bore, flanged at both ends (not stated)
- **Plausible, not from evidence:** 20.5 m long (S1: more than 20 m)
- **Plausible, not from evidence:** the journals not marked (their position and length are not stated)
- **Plausible, not from evidence:** stainless steel drawn at 316L's density (7.95 g/cm3); the grade is not stated

## Model and FT-1

- Bounding box 20500.0 × 850.0 × 847.6 mm, volume 2817716.6 cm³ (22400847.3 g in 316L by handbook density; 7523303.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0056x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0056 (up axis y, height 850.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0017 (up axis y, height 850.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.001 (up axis y, height 850.0 mm)
- Fine features: none flagged
- Full-size section that fits: the shaft is about 450 mm across; a full-size 11 mm radial slab through the clad aft journal (cladding over stainless steel, about 100 x 30 x 11 mm) fits T3

## Printing it on FT-1

Far above FT-1 at any scale. A full-size coupon of a clad journal (up to 110 x 49 x 11 mm) fits T3; the part itself is a laser-cladding repair.

## Notes

A naval surface combatant's propulsion part, but not a weapon and not nuclear. The same item reports micro welding on HMS Protector's shaft coupling end and machining of its blades' sealing surfaces, which are not additive. S1 gives the pennant number F363, which belongs to Niels Juel (S2); the ship is identified by name.
