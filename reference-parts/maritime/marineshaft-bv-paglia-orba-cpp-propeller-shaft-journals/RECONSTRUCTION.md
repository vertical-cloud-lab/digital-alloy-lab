# Controllable-pitch propeller shaft (Ø1058/421 x 18,875 mm) of the ferry M/F Paglia Orba, cold straightened, bearing journals restored by laser cladding (Bureau Veritas survey): reconstruction

Propeller (tail) shaft of a ferry's controllable-pitch propeller: it carries the propeller hub on its aft flange and, inside its bore, the twin tube that feeds the hub's pitch-control oil (S1 names the twin tube and Kongsberg, the propeller's maker).

Catalog row `marineshaft-bv-paglia-orba-cpp-propeller-shaft-journals` in [`../catalog.md`](../catalog.md). Process Powder laser cladding (DED) of the bearing journals after cold straightening; machined after cladding, material HSLA steel. **Fidelity D**: S1 states the two diameters and the length (the shaft's envelope) but not the flange's thickness, the bore or the journals, so a typical controllable-pitch propeller shaft of that envelope is drawn (a stated envelope and a plausible shape).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `marineshaft-bv-paglia-orba-cpp-propeller-shaft-journals.step` and `marineshaft-bv-paglia-orba-cpp-propeller-shaft-journals.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Class-Approved Cold Straightening: A Proven Alternative to Replacement](https://fineeng.eu/?p=41903) (FineEngineering Magazine (written in MarineShaft's voice), 2026-04-24) | copyrighted, cited only | 'The case involved the ferry M/F Paglia Orba, operated by Corsica Linea SAS', 'which sustained damage during port entry in Bastia in January 2021'; drydocked at CMR Tunisia Ship Repairs; 'severe damage to both the propeller shaft and the intermediate shaft'; 'a deflection of 7.7 degrees' on the nearly 19 m propeller shaft; 'Cold straightening and repair of one intermediate shaft (Ø390 x 7,450 mm)'; 'Cold straightening and repair of one propeller shaft (Ø1058/421 x 18,875 mm), including twin tube'; 'Restoration of bearing journals using laser cladding'; NDT in Denmark 'by an independent third party' 'under supervision of a Bureau Veritas (BV) surveyor'; 'a pressure test of the twin tube was carried out' 'witnessed by the original equipment manufacturer, Kongsberg'; 'both shafts were successfully restored to full class-approved condition' |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

One profile revolved with marine_shapes.propeller_shaft(): a 421 mm shaft 18,875 mm long with a 1,058 mm aft flange and a 150 mm central bore. The clad journals were machined back to size, so they lie inside the drawn surface and are not marked.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D` | 421 mm | S1 stated: Ø1058/421, read as the shaft body's 421 mm | stated |
| `flange_od` | 1058 mm | S1 stated: Ø1058/421, read as the 1,058 mm flange for the controllable-pitch hub | stated |
| `L` | 18875 mm | S1 stated: 18,875 mm long | stated |
| `flange_t` | 200 mm | est.: hub flange thickness, about 0.2 of its diameter | +-40 % |
| `bore` | 150 mm | est.: central bore for the twin (oil distribution) tube of a controllable-pitch propeller; S1 names the twin tube | +-30 % |

## What the evidence pins down

- the propeller shaft of Corsica Linea's ferry M/F Paglia Orba, Ø1058/421 x 18,875 mm, with a twin tube (S1)
- bent in January 2021 at Bastia (S1 gives 'a deflection of 7.7 degrees'); cold straightened, and its bearing journals restored by laser cladding (S1)
- NDT by an independent third party under a Bureau Veritas surveyor; the twin tube pressure-tested with Kongsberg as witness; restored 'to full class-approved condition' (S1)

## Still guessed

- the flange thickness and the bore
- the journals' positions
- the cladding alloy and layers
- the shaft's steel
- **Plausible, not from evidence:** Ø1058/421 read as an aft hub flange of 1,058 mm on a 421 mm shaft; S1 gives the two numbers without labels
- **Plausible, not from evidence:** a 200 mm flange and a 150 mm central bore for the twin tube (not stated)
- **Plausible, not from evidence:** a plain forward end (the coupling to the intermediate shaft is not described)
- **Plausible, not from evidence:** journals drawn at the body diameter; their positions and sizes are not stated
- **Plausible, not from evidence:** forged steel drawn as HSLA steel (7.85 g/cm3); not stated

## Model and FT-1

- Bounding box 18875.0 × 1058.0 × 1055.0 mm, volume 2441676.3 cm³ (19167159.1 g in HSLA steel by handbook density; 6519275.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0061x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0061 (up axis y, height 1058.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0019 (up axis y, height 1058.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0011 (up axis y, height 1058.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slab through a clad journal (cladding over the shaft steel, about 100 x 40 x 11 mm) fits T3

## Printing it on FT-1

Far above FT-1 at any scale. A full-size coupon of a clad journal (cladding over steel, up to 110 x 49 x 11 mm) fits T3; the part itself is a laser-cladding repair.

## Notes

The same job cold straightened the intermediate shaft (Ø390 x 7,450 mm, S1); S1 does not say that it was clad, so it is not cataloged. S1 is written in MarineShaft's voice in a trade magazine and gives no repair duration. A 7.7 degree deflection is S1's figure.
