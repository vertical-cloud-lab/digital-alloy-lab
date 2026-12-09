# FEA summary (CalculiX 2.21, C3D10, from cad/lpbf_low.py)

Peak stresses at sharp re-entrant edges of the CAD (pocket floors, box-cut slots) are mesh-dependent; the 99.5th-percentile value is given where it matters. Machined parts get corner radii, which lower those peaks.

| Case | Material | Load | Max σ_vM (MPa), where | Max displacement | Criterion | Result |
|---|---|---|---|---|---|---|
| 1 Chamber: frame + floor plate (bonded across the floor joint), open top, full vacuum, as built in lpbf_low.py | 6061-T6 aluminium | 1 atm net + lid 5.9 kN + door 2.4 kN + module/plenum/overflow bin 1.4 kN under the floor | 54.4 at (-107, -95, 99); 99.5 %: 21.1 | 208.0 µm; door land Δy 194.3 µm, lid land Δz 82.7 µm; floor-joint σz -15.45..0.39 MPa | SF ≥ 2 yield, Goodman ≥ 2 | SF 5.1 yield, 2.0 vs welded HAZ (110 MPa), Goodman 2.7: pass |
| 1b Chamber: frame + floor plate + lid bonded, full vacuum, as built in lpbf_low.py | 6061-T6 aluminium | as 1, lid included | 32.9 at (-14, 95, 113); 99.5 %: 12.7 | 64.8 µm at (3, -3, -4); door land Δy 4.1 µm; window seat 51.2 µm | SF ≥ 2 yield, Goodman ≥ 2 | SF 8.4 yield, 3.3 vs HAZ, Goodman 4.5: pass |
| 1b′ Same body at +20 mbar (argon working pressure) | 6061-T6 aluminium | the vacuum loads reversed × 0.002/0.1013 | 0.65 at (-14, 95, 113) | 1.28 µm; door land Δy 0.08 µm | SF ≥ 2 | SF 426: pass |
| 2 Lid, vacuum, as built in lpbf_low.py | 6061-T6 aluminium | 1 atm on top + window/dose/camera loads | 45.1 at (57, -107, 120) | 131.0 µm; window seat sag 130.5 µm, tilt 620 µrad; camera port 43.3 µm | SF ≥ 2; sag ≪ ±3.7 mm Rayleigh range | SF 6: pass |
| 3 Door, vacuum, as built in lpbf_low.py | 6061-T6 aluminium | 1 atm inside the O-ring | 9.9 at (-47, -126, 64) | 5.2 µm | SF ≥ 2; latches at +50 mbar | SF 28; latch load 60 N each vs 3.6 kN rating: pass |
| 4 Recoater block + arm + blade holder (first layout) | 6061-T6 | 10 N up + 10 N drag; 50 N hit | spread 13.0; hit 75.5 at (-112, 33, 14) | blade |uz| 28.2 µm (tip 28.2), |ux| 23.5 µm; over the plate Δuz 15.7 µm; hit |uz| 0 µm | < 5 µm spreading, no yield in a hit | FAIL (hit SF 3.7) |
| 4 Recoater block + arm + blade holder (as built in lpbf_low.py) | 6061-T6 | 10 N up + 10 N drag; 50 N hit | spread 2.1; hit 11.7 at (-97, 53, 33) | blade |uz| 5.1 µm (tip 5.1), |ux| 3.0 µm; over the plate Δuz 2.4 µm; hit |uz| 0 µm | < 5 µm spreading, no yield in a hit | FAIL (hit SF 23.6) |
| 5 Z lift arm, as built in lpbf_low.py | 6061-T6 | 50 N down + 10 N side | 2.9 at (-24, 55, -141) | rod (0.1, 0.5, -5.5) µm | plate tilt < 10 µm over Ø50 | tilt 7.0 µm: pass |
| 6 Optics bridge + posts (first layout: 15 mm plate, 40x40x4 posts) | 6061-T6 | gravity + 6.9 kg of optics | 2.1 | lens bore sag 15.7 µm; f1–f6 = 74, 80, 130, 146, 314, 414 Hz | f1 > 100 Hz | FAIL |
| 6 Optics bridge + posts (as built in lpbf_low.py) | 6061-T6 | gravity + 6.9 kg of optics | 1.3 | lens bore sag 4.9 µm; f1–f6 = 128, 141, 226, 241, 487, 537 Hz | f1 > 100 Hz | pass |
| 7 Window Ø100 × 5 | UV fused silica | 1 atm, simply supported Ø92 | max principal 6.88 (Roark 10.20) | 24.68 µm | SF ≥ 6 vs 52.4 MPa | SF 4.9 (formula 4.9; FEA 7.6 inside the support, whose ring of fixed nodes partly clamps the plate); 4.5 mm would do at SF 4, 5.6 mm at SF 6: marginal: SF 4-6 |

## 1f Floor-plate bolted joint (Shigley) and floor gland (Parker), as built in lpbf_low.py

18 x McMaster 92290A154 (M4 x 16, 316), tapped 6061; proof 210 MPa (A4-50 basis, conservative), preload 1383 N each at 1.11 N·m (K = 0.2); grip 8.1 mm, k_b 168 kN/mm, k_m 304 kN/mm (30° frustum), C = 0.356. Thread engagement 7.9 mm: strip 7.9 kN > screw break 4.2 kN. Total preload 24.9 kN on 30 cm² of lands = 8.3 MPa; head bearing 61 MPa.

| Case | Load on the joint (N) | Per screw (N) | Load factor n_L | Separation factor n_0 |
|---|---|---|---|---|
| nominal O-ring, +20 mbar | 4063 | 226 | 5.7 | 9.5 |
| O-ring at max squeeze, +50 mbar (relief valve +34) | 5366 | 298 | 4.3 | 7.2 |
| Parker 80A bar, +50 mbar | 9402 | 522 | 2.5 | 4.1 |
| Parker 80A bar, +0.5 bar regulator fault | 11952 | 664 | 2.0 | 3.2 |
| nominal O-ring, full vacuum | -1792 | -100 | – (joint pressed shut) | – (joint pressed shut) |

Floor gland: 3.53 mm FKM 75A cord, groove 2.65 deep × 4.6 wide (Parker face gland 2.57–2.72 × 4.5–4.75); squeeze 24.9 % (21.2–28.4 % at ±0.05 mm and cord tolerance); fill 80 % (max 88 % cold); path 947 mm; vulcanized cord, made to length: no stretch. O-ring force 4.0 kN nominal, 5.1 kN at max squeeze, 9.1 kN on Parker's 80A bar. pass.

## How each case was run

Since 2026-11-22 every case records when it ran, on which commit of the model, its mesh and its solver (SPOOLES up to 60,000 nodes, ccx's ITERATIVE CHOLESKY above; the bridge on a coarser mesh so that its modes can use SPOOLES; see the script's docstring). Cases without a record ran earlier, on the model of their day.

| Case | Run (UTC) | Model commit | Nodes | Solver |
|---|---|---|---|---|
| 1 | 2026-12-09 06:01 | 651d489+dirty | 166,463 | ITERATIVE CHOLESKY |
| 1b | 2026-12-09 06:21 | 33e9646+dirty | 291,224 | ITERATIVE CHOLESKY |
| 2 | 2026-12-09 18:15 | 2fe312d2 | 205,645 | ITERATIVE CHOLESKY |
| 3 | 2026-12-05 22:25 | 9a2ae0e | 68,958 | ITERATIVE CHOLESKY |
| 4 (as built in lpbf_low.py) | 2026-12-05 20:39 | 1b2f3ae | 312,613 | ITERATIVE CHOLESKY |
| 4 (first layout) | 2026-12-05 20:27 | f02d983 | 114,733 | ITERATIVE CHOLESKY |
| 5 | 2026-12-05 19:26 | ee39b8f | 16,716 | SPOOLES |
| 6 (as built in lpbf_low.py) | 2026-12-05 19:40 | f02d983 | 150,270, hmax 10 mm | SPOOLES (gravity), SPOOLES (modes) |
| 6 (first layout: 15 mm plate, 40x40x4 posts) | 2026-12-05 19:39 | f02d983 | 64,319, hmax 10 mm | SPOOLES (gravity), SPOOLES (modes) |
| 7 | 2026-12-09 18:15 | 2fe312d2 | 42,173 | SPOOLES |

### Checks of the solver and mesh settings

- Solver, 2026-11-22, model 9f45d80, the same mesh solved twice. Door (case 3, 39,950 nodes), SPOOLES / ITERATIVE CHOLESKY: peak von Mises 6.883 / 6.882 MPa (−0.01 %), max displacement 5.278 µm in both. Z lift arm (case 5, 16,887 nodes): peak 2.953 / 2.898 MPa (−1.9 %), max displacement +0.07 %, plate tilt 7.027 / 7.025 µm. Re-meshing moves a peak more than the solver does: the door's peak was 7.18 MPa on the 2026-11-21 mesh (39,920 nodes) of the same part.
- Bridge mesh, case 6a on 9f45d80. Old mesh (hmax 7, 141,517 nodes): f1–f6 = 78.5, 86.8, 140.0, 153.2, 318.7, 395.1 Hz, lens bore sag 13.4 µm. New mesh (hmax 10, 63,484 nodes): 78.7, 87.0, 141.2, 153.6, 320.7, 397.5 Hz (+0.2 to +0.9 %), 13.2 µm. On the old mesh the gravity step took 19 min with ITERATIVE CHOLESKY (the rigid masses slow PCG down); on the new one, 13 s with SPOOLES.
- Memory, peak of the whole run under a 4.5 GB cap: lid 1.5 GB with ITERATIVE CHOLESKY (with SPOOLES it passed 4.2 GB and was killed); bridge 3.5 GB (SPOOLES, 6b's modes on 131,318 nodes); recoater 1.5 GB with ITERATIVE CHOLESKY (SPOOLES on 4a's 115,000 nodes passed 4.4 GB and was killed).

### What changed against the previous results

- The old results for cases 2, 4 and 6 date from 2026-11-17 (78afc86). Since then the chamber has grown 40 mm in y (inner half-width iy 75 → 95 mm, so the lid is 222 mm across, was 182), the dose slot and the blade have grown from ±30 to ±50 mm (dose_y), and joints.py has cut the screw and insert holes. This run (cases 2, 4 and 6) used the model at commit 9f45d80 (9f45d80745b77afb2c7b884fde5d0b435439105d), from a separate worktree, while the model was being edited.
- Lid (case 2): window-seat sag 27.8 → 67.6 µm, peak 15.2 → 47.3 MPa (SF 18 → 5.8), 99.5th percentile 7.2 → 15.7 MPa, seat tilt 8 → 156 µrad, camera port 17.0 → 35.6 µm. Mostly the wider lid: its span between the sealing lands grew from ~164 to ~204 mm in y, and a plate's sag grows as about the fourth power of its short span (×2.4). The cover-slide drawer slot, added after the old run, leaves two 5 mm skins from the front edge to y = +35 mm, past the window bore: it tilts the seat, and the peak sits on the top face at the slot's front corner, beside the drawer-latch receptacle. Still a pass: SF ≥ 2, the sag is far inside the ±3.7 mm Rayleigh range, and tilting an 8 mm window by 156 µrad shifts the beam ~0.4 µm.
- Recoater (case 4), as built: blade |uz| 3.4 → 5.1 µm (tip 4.9), |ux| 1.7 → 2.9 µm, so it is now just over the 5 µm criterion and the table says FAIL. The blade holder is 114 mm long (was 74), because the blade now spans ±50 mm, though 31 mm deep (was 19). Hit peak 14.5 → 11.4 MPa (SF 24). The first layout, rebuilt from today's parameters (a 94 mm holder), went 17.2 → 28.1 µm.
- Bridge (case 6b): modes 1–4 unchanged within 1 % (133 → 134, 148 → 150, 235 → 235, 254 → 253 Hz). Modes 5–6 dropped from 499 to 488 Hz and from 573 to 536 Hz. The posts have gained welded end caps and M6 screw holes since the old run. The coarser mesh raises 6a's modes 5–6 by 0.6 %, so the drop is not the mesh. Lens bore sag 4.3 → 4.4 µm.
- Cases 1 and 1b, re-run 2026-11-23 on the model at 0dbb5a3: the first run of either under the 4.5 GB cap (ITERATIVE CHOLESKY on 138,021 and 280,819 nodes; the cgroup's memory peak was 2.0 GB for the whole run, 1b's two ccx steps 12 min each). The old results predate the run record (before 2026-11-22). Case 1: 139,613 → 138,021 nodes; peak von Mises 54.4 → 53.9 MPa at the same top corner of the door opening (now the +x one; the two corners mirror each other), 99.5th percentile 22.3 → 22.5 MPa, largest displacement 208 → 208 µm, door land Δy 194 → 194 µm, lid land Δz 84 → 83 µm; floor joint σz mean -0.86 → -0.88 MPa, most tension +0.34 → +0.31 MPa; SF yield 5.1 → 5.1, Goodman 2.7 → 2.7, HAZ 2.0 → 2.0.
- Case 1b: 284,108 → 280,819 nodes; peak 28.0 → 28.8 MPa, still at the inlet slot's round end (back wall, x 60, z 8), 99.5th percentile 9.6 → 9.6 MPa, largest displacement 63 → 62 µm, door land Δy 4.3 µm in both, window seat 49 µm in both; floor joint σz mean -0.82 → -0.86 MPa, most tension +0.20 → +0.25 MPa; SF yield 9.9 → 9.6, Goodman 5.3 → 5.1, HAZ 3.9 → 3.8. At +20 mbar: peak 0.55 → 0.57 MPa, joint tension +0.17 → +0.18 MPa. Peaks, displacements and safety factors moved by 3 % or less (re-meshing alone moves a peak about that much; see the checks above); the joint's local tension, though up by a quarter, stays far below the 8.3 MPa of screw preload on the lands. The chamber's structure conclusions stand. 1b's run record names 0dbb5a3 although HEAD had moved to b09e506 by the end of the run: the commits between touch nothing in cad/.

Mode shapes (case 6): direction of the galvo's centre of mass in each mode, and where the largest motion is.
- first layout: 15 mm plate, 40x40x4 posts, mode 1: 74 Hz; galvo translates along [1.0, -0.02, 0.07] at 0.95 of the peak motion (tilt x 100 mm: 0.06); peak at [-116.0, -170.0, 236.0]
- first layout: 15 mm plate, 40x40x4 posts, mode 2: 80 Hz; galvo translates along [0.01, 1.0, 0.01] at 0.99 of the peak motion (tilt x 100 mm: 0.02); peak at [215.0, 170.0, 236.0]
- first layout: 15 mm plate, 40x40x4 posts, mode 3: 130 Hz; galvo translates along [0.0, 0.07, 1.0] at 0.59 of the peak motion (tilt x 100 mm: 0.32); peak at [-64.0, -170.0, 236.0]
- first layout: 15 mm plate, 40x40x4 posts, mode 4: 146 Hz; galvo translates along [0.13, 0.91, -0.39] at 0.27 of the peak motion (tilt x 100 mm: 0.08); peak at [-345.0, -170.0, 236.0]
- first layout: 15 mm plate, 40x40x4 posts, mode 5: 314 Hz; galvo translates along [-0.12, -0.24, 0.96] at 0.30 of the peak motion (tilt x 100 mm: 0.47); peak at [-64.0, -170.0, 221.0]
- first layout: 15 mm plate, 40x40x4 posts, mode 6: 414 Hz; galvo translates along [-0.06, -0.88, -0.46] at 0.07 of the peak motion (tilt x 100 mm: 0.32); peak at [-116.0, -170.0, 221.0]
- as built in lpbf_low.py, mode 1: 128 Hz; galvo translates along [1.0, -0.0, 0.09] at 0.91 of the peak motion (tilt x 100 mm: 0.07); peak at [-118.0, -190.0, 236.0]
- as built in lpbf_low.py, mode 2: 141 Hz; galvo translates along [-0.02, 1.0, -0.0] at 0.97 of the peak motion (tilt x 100 mm: 0.02); peak at [-62.0, -190.0, 236.0]
- as built in lpbf_low.py, mode 3: 226 Hz; galvo translates along [-0.03, -0.59, -0.8] at 0.41 of the peak motion (tilt x 100 mm: 0.19); peak at [245.0, -190.0, 236.0]
- as built in lpbf_low.py, mode 4: 241 Hz; galvo translates along [-0.05, 0.19, -0.98] at 0.60 of the peak motion (tilt x 100 mm: 0.31); peak at [-62.0, -190.0, 211.0]
- as built in lpbf_low.py, mode 5: 487 Hz; galvo translates along [-0.4, 0.01, 0.92] at 0.24 of the peak motion (tilt x 100 mm: 0.38); peak at [-62.0, -190.0, 211.0]
- as built in lpbf_low.py, mode 6: 537 Hz; galvo translates along [0.91, -0.42, 0.06] at 0.22 of the peak motion (tilt x 100 mm: 0.26); peak at [-360.0, -190.0, 236.0]
