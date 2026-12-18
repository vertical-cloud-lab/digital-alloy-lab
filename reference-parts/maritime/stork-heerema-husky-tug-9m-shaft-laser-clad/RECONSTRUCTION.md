# 9 m shaft of Heerema's anchor-handling tug Husky, laser clad by Stork Gears & Services during a 43-day overhaul at Damen Shipyard Rotterdam: reconstruction

Taken here as one of the anchor-handling tug's two propeller (tail) shafts: it carries a controllable-pitch propeller hub on its aft flange and the pitch-control oil tube in its bore. S1 does not say which shaft was clad.

Catalog row `stork-heerema-husky-tug-9m-shaft-laser-clad` in [`../catalog.md`](../catalog.md). Process Laser cladding (DED) in Stork's workshop; machined after cladding (the alloy and layers are not stated), material HSLA steel. **Fidelity D**: S1 states the length (9 m) and the process but not which shaft it was, its diameter or its ends, so a controllable-pitch propeller shaft sized from the tug's power (S2) and the class-rule formula (S4) is drawn (a stated length and a plausible shape).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `stork-heerema-husky-tug-9m-shaft-laser-clad.step` and `stork-heerema-husky-tug-9m-shaft-laser-clad.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Overhaul project of Husky tugboat (reference page)](https://web.archive.org/web/20250322194157/https://www.stork.com/en/industries/references/overhaul-project-of-husky-tugboat) (Stork (Stork Gears & Services), undated (archived 2025-03-22)) | copyrighted, cited only (the live page now returns 404; read from the Internet Archive's copy) | Client 'Heerema Shipping', region 'Europe; Damen Shipyard Rotterdam', capability 'Gearboxes'; 'Heerema Shipping contacted Stork Gears & Services for preventive maintenance of the Balders' tugboat, called "Husky MV". The Balder had to set sail for Africa for a one year project, fast overhaul was neccessary in order to set sail in time.'; 'Lasercladding of the 9 metres shaft took place in our own workshop. We worked 24 hours a day, in order to complete the whole overhaul project within the fixed timeline of 43 days!'; scope: 'Overhaul of towing winches; Overhaul of level winders; Gearbox repair and replacement of bearings and Shaft repair through lasercladding' |
| S2 | [Husky - IMO 7708974](https://scheepvaartwest.be/CMS/index.php/tugs/4131-husky-imo-7708974) (Scheepvaartwest, 2014-04-08) | copyrighted, cited only | anchor-handling tug launched as Triton by Niestern Sander, Delfzijl (yard 497), 18 March 1978, completed 17 May 1978; owner Heerema Marine Contractors; 60.46 m overall, 15.32 m breadth, 6.27 m draught; two MaK 16M453AK diesels of 12,000 bhp (8,826 kW) in all at 600 rpm; two controllable-pitch propellers in nozzles; 160 t bollard pull |
| S3 | [Heerema names second newbuild tug](https://www.offshore-mag.com/vessels/article/16772281/heerema-names-second-newbuild-tug) (Offshore magazine, 2013-12-05) | copyrighted, cited only | the newbuild tugs Kolga and Bylgia: 'Both were commissioned to replace Heerema's Husky and Retriever tugs, which had been in service for more than 30 years.' (bounds the overhaul's date) |
| S4 | [Unified Requirements, machinery (UR M68: dimensions of propulsion shafts)](https://iacs.org.uk/resolutions/unified-requirements/ur-m) (IACS, current) | IACS, cited only | the class-rule minimum diameter of a propulsion shaft, d = F k [(P/n0) (560/(UTS + 160))]^(1/3) mm for a solid shaft, with F = 100 for diesel installations and k = 1.22 for a propeller shaft with a flange-mounted propeller; used only for this model's estimated diameter |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

One profile revolved with marine_shapes.propeller_shaft(): a 320 mm shaft 9,000 mm long with a 700 mm aft flange and a 110 mm central bore. The diameter is computed in build.py from the class-rule formula. The clad surfaces were machined back to size, so they lie inside the drawn surface and are not marked.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 9000 mm | S1 stated: 'the 9 metres shaft' | stated |
| `D` | 320 mm | est.: the class-rule shaft formula (S4) for one engine's 4,413 kW (S2) at an assumed 180 rpm propeller speed and 600 MPa forged steel gives about 320 mm; the real shaft may be larger (class margins, ice class, or the rule for a keyed or tapered end) | +-25 % |
| `flange_od` | 700 mm | est.: an aft flange for the controllable-pitch hub, about 2.2 times the shaft (the Paglia Orba shaft's flange is 2.5 times) | +-25 % |
| `flange_t` | 130 mm | est.: flange thickness, about 0.19 of its diameter | +-40 % |
| `bore` | 110 mm | est.: central bore for a controllable-pitch propeller's oil tube | +-30 % |

## What the evidence pins down

- a 9 m shaft of Heerema's tug Husky, laser clad in Stork Gears & Services' workshop as part of the tug's overhaul at Damen Shipyard Rotterdam, done in 43 days so that Balder could sail for a one-year project in Africa (S1)
- Husky: a 60.46 m anchor-handling tug of 1978, two MaK 16M453AK engines (12,000 bhp in all), two controllable-pitch propellers in nozzles, 160 t bollard pull (S2)
- the overhaul came before Heerema replaced Husky and Retriever with two newbuild tugs, named in 2013 (S3)

## Still guessed

- which shaft it was
- its diameter, flange and bore
- the cladding alloy and the clad surfaces
- the year
- whether a class surveyor was involved (S1 names none)
- **Plausible, not from evidence:** drawn as a controllable-pitch propeller shaft: S1 says only 'the 9 metres shaft', and Husky has two controllable-pitch propellers (S2); its towing winches and gearbox were overhauled in the same job (S1)
- **Plausible, not from evidence:** Ø320 mm from the class-rule formula (S4) for one engine's 4,413 kW at an assumed 180 rpm and 600 MPa steel
- **Plausible, not from evidence:** a 700 x 130 mm aft hub flange, a 110 mm oil-tube bore and a plain forward end (none stated)
- **Plausible, not from evidence:** journals drawn at the body diameter; which surfaces were clad is not stated
- **Plausible, not from evidence:** forged steel drawn as HSLA steel (7.85 g/cm3); not stated

## Model and FT-1

- Bounding box 9000.0 × 700.0 × 700.0 mm, volume 677797.5 cm³ (5320710.4 g in HSLA steel by handbook density; 1809719.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0126x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0126 (up axis y, height 700.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.004 (up axis y, height 700.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0023 (up axis y, height 700.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slab through a clad journal (cladding over the shaft steel, about 100 x 40 x 11 mm) fits T3

## Printing it on FT-1

Far above FT-1 at any scale. A full-size coupon of a clad journal (cladding over steel, up to 110 x 49 x 11 mm) fits T3; the part itself is a laser-cladding repair.

## Notes

Stork's reference page is undated and now returns 404 on stork.com (its certificate names another company); the Internet Archive copy of March 2025 was read. A second Stork reference, a fast pinion shaft repair for a Renk reduction gearbox, could not be read (the archive was offline), so whether it was marine or laser clad is unknown. The shaft's mass in the model (about 5.3 t) follows from the estimated diameter.
