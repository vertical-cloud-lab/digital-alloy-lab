# Mast ball (mast step), INEOS TEAM UK T5 test boat: printed by Renishaw, material not stated (typical hollow mast step ball, size est.): reconstruction

Mast step: the ball at the mast's heel that sits in a cup in the hull, letting the mast rotate while it carries the rig's compression into the hull (S1).

Catalog row `ineos-team-uk-t5-mast-ball` in [`../catalog.md`](../catalog.md). Process Metal AM by Renishaw (LPBF, est.); material not stated (S1); modeled in Ti-6Al-4V, the alloy of the team's 2024 Renishaw parts (S2), material Ti-6Al-4V. **Fidelity D**: S1 names the part and its job but gives no dimension, material or part photo; the form is a typical mast step ball for a 28-foot test boat, made hollow because S1 says AM made it lighter.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `ineos-team-uk-t5-mast-ball.step` and `ineos-team-uk-t5-mast-ball.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [INEOS TEAM UK innovates structural components with additive manufacturing (case study video page)](https://www.renishaw.com/en/ineos-team-uk-innovates-structural-components-with-additive-manufacturing--45058) (Renishaw, 2019-2020) | copyrighted, cited only | the T5 mast ball transmits power from the rig into the foiling hull and was built lighter and stronger by Renishaw using its AM technology; Renishaw helped optimize parts such as the mast step, a structural component for the team's test boat |
| S2 | [Renishaw brings AM expertise to INEOS Britannia America's Cup team](https://www.renishaw.com/en/renishaw-brings-am-expertise-to-ineos-britannia-americas-cup-team--49395) (Renishaw, 2024) | copyrighted, cited only | T5 is a 28-foot test boat; the team's 2024 Renishaw parts were Ti6Al4V ELI-406 on the RenAM 500Q |
| S3 | [Applications of AM (Godec et al.), Springer Tracts in Additive Manufacturing](https://doi.org/10.1007/978-3-031-05863-9_6) (Springer, 2022) | copyrighted, cited only | as summarized by Edison (edison/propulsors-pumps-valves/answer.md): Renishaw developed further AM parts, including a mast ball, for INEOS TEAM UK in the 2021 America's Cup |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Only the purpose is published. A hollow ball with internal cross ribs carries a collar and a spigot that plugs into the mast's heel; a cross-bolt fixes the spigot.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ball_d` | 90 mm | est.: ball for the mast heel of a 28-foot foiling test boat (S2 gives the boat's length) | +-30 mm |
| `shell_t` | 6 mm | est.: hollow ball, since S1 says it was made lighter | +-3 mm |
| `spigot_d` | 50 mm | est.: spigot into the mast heel | +-15 mm |
| `spigot_l` | 55 mm | est. | +-20 mm |
| `flange_d` | 80 mm | est.: collar the mast heel sits on | +-20 mm |
| `flange_t` | 8 mm | est. | +-3 mm |
| `rib_t` | 4 mm | est.: internal ribs carrying the load from the spigot into the ball | +-2 mm |
| `bolt_d` | 8.5 mm | est.: cross-bolt through the spigot | +-2 mm |

## What the evidence pins down

- a mast ball that transmits the rig's load into the foiling hull of the T5 test boat, made lighter and stronger by AM (S1)

## Still guessed

- every dimension and the form
- the material
- **Plausible, not from evidence:** a 90 mm hollow ball with 6 mm walls and internal cross ribs
- **Plausible, not from evidence:** a collar and a 50 mm spigot into the mast heel with a cross-bolt
- **Plausible, not from evidence:** Ti-6Al-4V as the material

## Model and FT-1

- Bounding box 90.0 × 90.0 × 143.1 mm, volume 261.6 cm³ (1158.9 g in Ti-6Al-4V by handbook density; 698.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.167x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.122 (up axis x, height 89.98 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.167 (up axis x, height 89.98 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.141 (up axis y, height 89.99 mm)
- Fine features: none flagged
- Full-size section that fits: none cut: a guessed shape (grade D); an 11 mm slab through the hollow ball's center (shell and ribs) would fit T3 at about 0.5x

## Printing it on FT-1

90 x 90 x 143 mm: the whole part fits FT-1 only at 0.17x on D40. A guessed shape (grade D), so no print piece is cut until better geometry turns up.

## Notes

T5 was the team's 28-foot test boat (S2). Renishaw has supported the team since its 2017 challenge; see also the Land Rover BAR hydraulic manifold in this catalog.
