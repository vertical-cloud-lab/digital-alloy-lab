# R18 result: layer thickness and recoat speed

## Short answer

| Quantity | Low | Expected | High |
|---|---|---|---|
| Steady-state effective powder layer for a 30 um step | 55 um (phi 0.55) | 60 um (phi 0.50) | 70 um (phi 0.43); experiments up to 4-5.5x nominal (120-165 um) on other machines |
| Layers to reach steady state (within 5%) | 4 | 5 | 6 (about 10 per NIST; slower if the bed is poorly packed) |
| First layer on bare plate | 30 um is fine as a nominal step but the powder will be thin and streaky; a thicker first layer (60-100 um, 2-3x) is advised | | |
| Recoat speed, blade | 26 mm/s is slow: at or below the usual DEM "good" range | | |
| Melt depth needed | about 55-65 um | about 70 um (60 x 1.2) | about 85 um |

1. A 30 um step is feasible mechanically (commercial AlSi10Mg 30 um processes exist, see below) but the powder layer is NOT 30 um: about 60 um. The process window "set for 30 um" is a window for a 60 um effective layer in steady state, and for thinner layers (30 -> 60 um) in the first 4-6 layers.
2. Steady state after about 5 layers; the first layers are thinner than steady state (30, 45, 52, 56, 58, 59 um at phi 0.5).
3. 26 mm/s is slow. Slow spreading favors packing; the cost is time (about 5 s per 132 mm stroke, 10 s for out and back).
4. The melt must reach the effective layer, so the depth requirement roughly doubles versus a 30 um assumption (about 70 um with 20% remelt margin instead of about 36 um).

`recompute.py` prints every number above.

## Assumptions and sources

**Packing of a spread layer is lower than the bulk.** Source opened: arXiv 2507.23422 (https://arxiv.org/html/2507.23422v1), Table 1, AlSi10Mg: unsieved powder (D50 44.2 um) volume packing 0.542, layer 0.432; 40-50 um fraction layer 0.473; >50 um fraction layer 0.508; fine fraction (<20 um sieve, D50 28 um) layer 0.380. The paper itself uses h = h0/f with h0 = 30 um and f about 0.5, giving 60 um, with lack-of-fusion defined as melt depth below h. Our powder (D50 37-45, 20-63 um) sits near the unsieved case, so phi 0.43-0.50 for a measured thin layer; I take 0.55 as the optimistic bound (blade, slow speed), 0.50 expected, 0.43 pessimistic. Could not pin down: phi for this exact powder and a rigid blade at a 30 um gap; bounded by the table. The weak point is that layer packing in the paper was measured in a 120 um deep cavity, not a 30 um step.

**Effective layer model.** Mass balance: H_{n+1} = h + (1 - phi) H_n, fixed point H = h/phi (the KIT paper, https://publikationen.bibliothek.kit.edu/1000136297/149402256, describes the same steady state: melt shrinkage raises the next layer until the melted height equals the nominal). Convergence ratio is (1 - phi), so 4-6 layers to 5%. NIST AMS 100-17 (https://nvlpubs.nist.gov/nistpubs/ams/NIST.AMS.100-17.pdf) says the shrinkage effect typically stabilizes after about ten layers. Experimental contrast: Wischeropp et al. reported steady-state effective layers of 4-5.5x nominal (as quoted by the KIT paper; I did not open Wischeropp itself, so "from memory/secondary, unverified"). Another study quoted effective thickness above 100 um for 20 um nominal in 17-4PH. So the model is a lower bound for steady-state thickness; treat 60 um as the expected, not the maximum.

**Another published check.** A study (MDPI Metals 11, 418, https://www.doi.org/10.3390/MET11030418, found in search, not opened) and a Polito paper put a 60 um nominal AlSi10Mg layer at about 110 um effective (1.8x), consistent with the model. Summary seen in search only.

**Commercial practice.** EOS publishes an AlSi10Mg process on the M 290 with 30 um layers, HSS blade, 90 um sieve, 35 C platform (https://www.eos.info/metal-solutions/data-sheets/aluminium/pds-eos-aluminium-alsi10mg-eos-m-290-30um, opened). Its powder PSD is not on that page. Renishaw also lists a 30 um AlSi10Mg RenAM 500Q datasheet (found, not opened). Typical commercial powder is 20-63 um (or up to 45 um) with 30-60 um layers; 30 um with D90 about 55-60 um is common, so the layer being thinner than D90 is not a blocker by itself. Peak particles larger than the effective layer (63 vs 60 um) will drag, so check streaks.

**First layers and bare plate.** Not a quantity I found a primary number for. By the model, layer 1 receives only the nominal 30 um with no deficit, below D50 for the coarse side (30/45 = 0.67), so the blade can jam or streak, and a bare bead-blasted plate (roughness Ra of a few um, below the layer) gives poor anchoring. Recommendation (judgment, not sourced): raise the first layer to about 2x (60 um) so that the first-layer powder reaches the steady state at once, and anchor with a slightly deeper melt. The second effect: layers 2-5 are thinner than steady state, so the process window must not over-melt them (keyhole risk at the bottom) or it should be run as steady-state parameters with a first layer of 60 um.

**Recoat speed.** From search summaries (the Springer paper s10035-019-0971-x and an arXiv paper 2402.15271 could not be read, redirected/binary; "from memory/secondary, unverified"): DEM studies (Parteli and Poschel; Haeri et al.) find packing density falls and layer roughness rises as blade speed rises; an X-ray plus DEM study states a blade speed below about 80 mm/s is needed for one powder. 26 mm/s is therefore slow and on the safe side for layer quality. Commercial machines recoat at roughly 100-300 mm/s (from memory, unverified). Time: about 5 s per 132 mm pass (112 mm plate plus an assumed 20 mm run), 10 s out and back; at 80 mm/s it would be 1.6-3.3 s. The saving is a few seconds a layer, so do not raise speed without a packing test; note that low speed is not always better for a fine, cohesive powder (arrested flow), a point I could not verify.

**Melt depth.** Lack of fusion is when depth < effective layer (the arXiv paper's criterion D about h). With h_eff = 60 um, depth of at least 60 um plus a remelt margin (20% assumed, so about 70 um); a 30 um assumption would ask for only about 36 um. In a 75 um spot, 400 W keyhole depth of 70 um is attainable in conduction/transition mode, but the margin shrinks. Thresholds: if phi > 0.7 the effective layer is under 43 um and the old window stands; if phi < 0.43 depth must exceed about 85 um.

## Decision thresholds

- 30 um layer: keep the step, but name it "30 um step, 60 um effective" and re-set the window on 55-70 um. Change if a measured layer (weigh powder on the plate) gives phi < 0.4 (H > 75 um) or if streaks show.
- Lack-of-fusion margin: recompute with depth target 65-85 um; the 30 um-based margin is too optimistic by about a factor of two.
- Recoat time: 26 mm/s costs 5-10 s per layer; going to 80 mm/s saves about 3-7 s per layer, worthwhile only if packing holds.
