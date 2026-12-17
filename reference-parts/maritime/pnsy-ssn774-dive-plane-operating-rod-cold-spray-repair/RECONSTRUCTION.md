# Port dive plane operating rod, USS Virginia (SSN 774): typical clevis-end rod with a cold-spray repair band (repair, not a new part): reconstruction

Operating rod that moves the port dive plane of a Virginia-class submarine (est. from the name); an existing part kept in service by cold spray (S1).

Catalog row `pnsy-ssn774-dive-plane-operating-rod-cold-spray-repair` in [`../catalog.md`](../catalog.md). Process Cold spray additive repair of an existing rod, SUBSAFE certified (S1), material 17-4PH. **Fidelity D**: S1 says only that a port dive plane operating rod was restored by cold spray; every dimension, the alloy and the repaired zone are estimates, and the model is a typical operating rod.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `pnsy-ssn774-dive-plane-operating-rod-cold-spray-repair.step` and `pnsy-ssn774-dive-plane-operating-rod-cold-spray-repair.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Navy's MIB Program celebrates year of focused effort to strengthen maritime industrial capability and capacity](https://www.dvidshub.net/news/549872/navys-mib-program-celebrates-year-focused-effort-strengthen-maritime-industrial-capability-and-capacity) (Maritime Industrial Base Program via DVIDS, 2025-10-02) | US-gov public domain | the first SUBSAFE-certified cold spray repair, on the port dive plane operating rod of USS Virginia; saved 30 to 45 days; no geometry |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Nothing about the shape is published. A typical operating rod stands in: a round rod with an axial bore, a clevis head with a pin hole, and a cold-sprayed band 1.5 mm proud of the surface (the as-sprayed state; the repair is machined back).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `rod_d` | 65 mm | est.: operating rod of a dive plane actuator | +-20 mm |
| `rod_len` | 600 mm | est.: stroke plus ends | +-200 mm |
| `bore` | 20 mm | est.: axial lubrication or sensor bore | +-8 mm |
| `clevis_w` | 90 mm | est.: clevis head width | +-20 mm |
| `clevis_len` | 90 mm | est.: clevis head length | +-20 mm |
| `pin_d` | 32 mm | est.: clevis pin hole | +-8 mm |
| `slot_w` | 34 mm | est.: clevis slot width | +-8 mm |
| `repair_len` | 110 mm | est.: worn or corroded zone restored by cold spray (S1 does not say where) | +-50 mm |
| `repair_t` | 1.5 mm | est.: build-up before the repair is machined back to size | +-1 mm |
| `repair_at` | 250 mm | est.: position of the repair zone from the clevis end | +-150 mm |

## What the evidence pins down

- the part is the port dive plane operating rod of USS Virginia, in the non-nuclear ship control system
- restored by cold spray, the first SUBSAFE-certified cold spray repair, saving 30 to 45 days (S1)

## Still guessed

- every dimension and the rod's form
- alloy
- where on the rod the damage and repair were
- **Plausible, not from evidence:** 65 mm x 600 mm rod with a clevis head and a pin hole
- **Plausible, not from evidence:** a 110 mm repair band with a 1.5 mm build-up (drawn proud; the real repair is machined flush)
- **Plausible, not from evidence:** an axial bore
- **Plausible, not from evidence:** 17-4PH as a stand-in (not stated)

## Model and FT-1

- Bounding box 90.0 × 76.5 × 690.0 mm, volume 2228.4 cm³ (17381.3 g in 17-4PH by handbook density; 5949.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.144x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.144 (up axis y, height 76.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0516 (up axis x, height 90.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.03 (up axis x, height 90.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole rod (65 x 90 x 690 mm) is far too long for FT-1; a full-size 40 mm-diameter ring cut from the repair zone, 11 mm long, with the 1.5 mm sprayed layer, fits D40

## Printing it on FT-1

65 x 85 x 690 mm: no. A cold spray repair is not an LPBF process, so the useful FT-1 piece is a full-size 39 mm ring-sector coupon of rod wall with a 1.5 mm layer on it (the interface the repair relies on), or a clevis head at 0.4x.

## Notes

An additive repair of an existing part. The model draws the repair band as a separate layer fused to the rod.
