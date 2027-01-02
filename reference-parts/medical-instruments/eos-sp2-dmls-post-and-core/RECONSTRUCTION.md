# DMLS CoCr custom post-and-core for a mandibular premolar (EOS CobaltChrome SP2, EOSINT M270; in-vitro fracture study): reconstruction

A one-piece custom post-and-core that rebuilds an endodontically treated mandibular premolar so it can carry a crown: the post is cemented 8 mm into the root canal and the core above the root face replaces the lost crown structure. S1 printed it by DMLS from scanned canal impressions; it broke at 689 N, like a cast post-core (609 N) and below a milled one (959 N).

Catalog row `eos-sp2-dmls-post-and-core` in [`../catalog.md`](../catalog.md). Process DMLS (LPBF), material CoCr. **Fidelity B**: the post's length (8 mm) and apical width (drill size 2, '1 mm') and the core's base, which sits on the root face cut at the CEJ (6.5 x 4.7 mm root section, no ferrule), are stated in S1's Methods. Scaled from S1's Fig. 1C photo against the 8 mm post: the core height (about 4 mm, +-1 mm), the post's 1.8 mm coronal width and the funnel into the core. Estimated: the core's 8 deg convergence and edge rounding. The post is drawn round; S1's posts were copied from canal impressions.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`eos-sp2-dmls-post-and-core.step`](eos-sp2-dmls-post-and-core.step), [`eos-sp2-dmls-post-and-core.stl`](eos-sp2-dmls-post-and-core.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Comparison of fracture resistance between cast, CAD/CAM milling, and direct metal laser sintering metal post systems (J Prosthodont Res 60(1):23-28)](https://doi.org/10.1016/j.jpor.2015.08.001) (Bilgin MS, Erdem A, Dilber E, Ersoy I, 2016) | copyrighted, cited only (free to read on J-STAGE) | Methods: mandibular premolar roots cut at the CEJ 12 mm from the apex, 6.5 +- 0.3 mm buccolingual and 4.7 +- 0.2 mm mesiodistal at the CEJ and 4.8 x 3.1 mm 8 mm below it; canals shaped to a no. 50 file; 8 mm of filling removed, leaving 4 mm of gutta percha, with drill size 2 ('1 mm'); post-cores designed in Dental Wings DWOS from scanned canal impressions and built on an EOSINT M270 in EOS CobaltChrome SP2 (20 um layers); loaded 3.0 mm below the occlusal edge of the core at 135 deg to the root axis. Fig. 1B CAD view and Fig. 1C photo of the DMLS post-core (used for the core height and the post's taper) |
| S2 | [EOS CobaltChrome SP2 material data sheet (dental crown and bridge alloy)](https://www.eos.info/en-us/metal-solutions/metal-materials) (EOS GmbH, 2011) | copyrighted, cited only | alloy family (Co-Cr-Mo-W, ISO 22674 type 5, CE marked as a dental alloy) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 cuts the premolar roots at the CEJ, 12 mm from the apex (6.5 x 4.7 mm there), removes 8 mm of root filling
   with a size 2 ('1 mm') drill, and builds the post-cores from scanned canal impressions. The post is 8 mm long
   with a 1.0 mm hemispherical tip.
2. S1 Fig. 1C (the DMLS post-core) shows a straight conical post that widens through a short funnel into a
   flat-topped core block. Against the stated 8 mm post the core is about 4 mm tall and the post about 1.8 mm wide
   below the funnel, which is about 3 mm across and 1 mm deep.
3. The core is an elliptical frustum (dental.prep_stump) on the root's 6.5 x 4.7 mm CEJ section, 4 mm tall, 8 deg
   total convergence, with rounded occlusal edges; S1 loads it 3.0 mm below that edge.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `post_len` | 8 mm | S1 Methods (stated): 8 mm of the root filling removed for the post space | +-0.5 mm |
| `root_len` | 12 mm | S1 Methods (stated): roots cut at the CEJ 12 mm from the apex (not part of the model) | +-0.3 mm |
| `apical_seal` | 4 mm | S1 Methods (stated): 4 mm of gutta percha left (12 - 8 mm) | +-0.5 mm |
| `post_tip_dia` | 1 mm | S1 Methods (stated): post space prepared with drill size 2, '1 mm' — the reading of the drill size is uncertain; the canal was shaped to a no. 50 file first | +-0.2 mm |
| `post_coronal_dia` | 1.8 mm | S1 Fig. 1C, scaled: the post is about 1.8 times as wide below the flare as at its tip | +-0.3 mm |
| `flare_dia` | 3 mm | S1 Fig. 1C, scaled: the funnel where the post widens into the core (canal orifice) | +-0.6 mm |
| `flare_depth` | 1 mm | S1 Fig. 1C, scaled: the funnel runs about 1/8 of the post length | +-0.5 mm |
| `core_bl` | 6.5 mm | S1 Methods (stated): root 6.5 mm buccolingual at the CEJ, where the core's margin sits (no ferrule was prepared) | +-0.3 mm |
| `core_md` | 4.7 mm | S1 Methods (stated): root 4.7 mm mesiodistal at the CEJ | +-0.2 mm |
| `core_h` | 4 mm | S1 Fig. 1C and 1D, scaled from the stated 8 mm post: the core is about half the post's length (consistent with S1's load point 3.0 mm below the core's occlusal edge) | +-1.0 mm |
| `core_taper_deg` | 4 deg | est.: 4 deg per side (8 deg total convergence), a usual core preparation; Fig. 1C shows nearly upright sides | +-2 deg |
| `core_top_round` | 0.8 mm | est.: rounded occlusal line angles of the core (Fig. 1B/1C show rounded edges) | +-0.4 mm |

## What the evidence pins down

- a post 8 mm long in a 12 mm root, ending 4 mm short of the apex, about 1 mm wide at its tip (S1)
- the core's footprint: the 6.5 x 4.7 mm root face at the CEJ (S1)
- the build: EOSINT M270, EOS CobaltChrome SP2, 20 um layers (S1)

## Still guessed

- the core height (4 +- 1 mm, from the photo) and form
- the post's cross-section (the canal impressions of oval premolar canals would give a slightly oval post)
- the build orientation and supports (not stated)
- **Plausible, not from evidence:** the core drawn as an elliptical frustum on the root outline with a flat, rounded-edge top (Fig. 1B shows a crown-preparation form)
- **Plausible, not from evidence:** a round, straight-tapered post with a hemispherical tip
- **Plausible, not from evidence:** the conical funnel where the post meets the core

## Model and FT-1

- Bounding box 4.7 × 6.5 × 12.0 mm, volume 0.1 cm³ (0.9 g in CoCr by handbook density; 0.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 2.34 (up axis x, height 4.7 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 2.84 (up axis x, height 4.7 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.7 (up axis y, height 6.5 mm)
- Fine features: none flagged
- Full-size section that fits: the whole post-and-core at full size: about 6.5 x 4.7 x 12 mm, upright on the D25 sleeve or D40 plate, or lying down on T3

## Printing it on FT-1

At about 6.5 x 4.7 x 12 mm the whole post-and-core fits FT-1 at full size: upright (core down, post up, so the
1 mm post tip is built last and needs no support) on the D25 sleeve or D40 plate within 15 mm, or lying on its side
on the T3 plate (6.5 mm tall), where the post's underside needs supports. The 1.0 mm post tip is a fair test of a
slender pin (well above the 0.40 mm wall line); a tilted build as dental labs use spreads the supports along the
post. CoCr is the real alloy; 316L or 17-4PH are FT-1's stand-ins until a CoCr powder is run.
