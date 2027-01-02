# Sulzer SLM stainless-steel condensate pump impeller for an LNG plant (reverse-engineered, replaces cast iron): reconstruction

Impeller of the condensate pump in an LNG plant's closed condensate loop. The cast-iron original wore fast by corrosion and erosion; the printed stainless one has no pattern or mold, so it came in 8 weeks instead of 20 (S1).

Catalog row `sulzer-lng-plant-slm-condensate-pump-impeller` in [`../catalog.md`](../catalog.md). Process LPBF (selective laser melting), heat treatment, finish machining, material Steel (grade not stated). **Fidelity D**: S1 gives the service, the materials, the process chain and the lead times, but no dimensions, vane count or photo of the part. The model is a plausible closed condensate-pump impeller.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`sulzer-lng-plant-slm-condensate-pump-impeller.step`](sulzer-lng-plant-slm-condensate-pump-impeller.step), [`sulzer-lng-plant-slm-condensate-pump-impeller.stl`](sulzer-lng-plant-slm-condensate-pump-impeller.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Reducing critical spare replacement lead time (case study)](https://www.sulzer.com/en/shared/case-studies/reducing-critical-spare-replacement-lead-time) (Sulzer, n.d.) | copyrighted, cited only | condensate pump of Dutch OEM origin in a closed-loop condensate system at a large LNG plant in Southeast Asia; one impeller reverse-engineered (no drawings) and printed by SLM in stainless steel (up to 99.9% relative density) to replace a low-grade cast-iron impeller worn by corrosion and erosion; heat treatment and finish machining; shipped within 8 weeks, 12 weeks faster than casting, turnaround 40% shorter |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the service, the materials and the process chain; no dimension is public.
2. The model uses this folder's closed-impeller generator (`_lib/impeller.py`): a 200 mm back shroud with hub, a conical front shroud with a wear-ring land, six backward-swept vanes and a keyed bore.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 200 mm | est.: impeller of a condensate pump of its class (S1 gives no size) | +-50 |
| `eye` | 90 mm | est. | +-18 |
| `hub` | 60 mm | est. | +-10 |
| `bore` | 40 mm | est. | +-8 |
| `hub_len` | 50 mm | est. | +-12 |
| `b2` | 14 mm | est. | +-5 |
| `b1` | 34 mm | est. | +-8 |
| `shroud_t` | 4.5 mm | est. | +-1.5 |
| `n_vanes` | 6 count | est. | +-2 |
| `vane_t` | 4 mm | est. | +-1.5 |
| `wrap` | 95 deg | est. | +-25 |
| `r_in` | 48 mm | est. | +-8 |
| `ring_od` | 104 mm | est.: front wear-ring land | +-12 |

## What the evidence pins down

- condensate pump impeller (closed-loop condensate system) at a large LNG plant in Southeast Asia (S1)
- reverse-engineered with no drawings and printed by SLM in stainless steel in place of cast iron; heat-treated and finish-machined; 8 weeks, 40% faster turnaround (S1)

## Still guessed

- every dimension
- the vane count and shape
- the stainless grade
- the number of stages in the pump
- **Plausible, not from evidence:** 200 mm closed impeller with a 90 mm eye
- **Plausible, not from evidence:** six backward-swept 4 mm vanes, 95 degrees of wrap, 14 mm outlet width
- **Plausible, not from evidence:** 4.5 mm shrouds, wear-ring land, keyed 40 mm bore

## Model and FT-1

- Bounding box 199.9 × 199.9 × 71.0 mm, volume 460.4 cm³ (3613.8 g in Steel (grade not stated) by handbook density; 1229.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.179x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.155 (up axis z, height 71.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.179 (up axis z, height 71.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.104 (up axis z, height 71.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slab through the hub and one vane passage on T3; or a 0.18x scale model on D40

## Printing it on FT-1

The impeller is about 200 mm across: on FT-1 a 0.18x model on D40, or a full-size slab on T3 through the hub, both shrouds and a vane passage. FT-1's second powder, 316L, is the right family for this part's stainless steel, so the slab is also a material match.
