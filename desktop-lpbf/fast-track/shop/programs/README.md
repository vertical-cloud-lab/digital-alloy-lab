# FT-1 shop programs (issue 486)

These are the programs that chapter 2 of the every-step video
([`../../video/every-step/GAPS.md`](../../video/every-step/GAPS.md)) showed as missing, for the shop plan in
[`../README.md`](../README.md). Every program here is **proven only in simulation**: each was checked on a voxel
model (mill programs) or a lathe simulation (ST-25Y), but none has been run on a machine. The order to prove them
out at the control is in [`prove-out.md`](prove-out.md).

| Script | Machine | Programs | What they make | Check |
|---|---|---|---|---|
| [`haas_post.py`](haas_post.py) | DM-1 or VF-4 | [`haas/`](haas/): 139 posted mill programs from [`../../fab/gcode/`](../../fab/gcode/) | Every mill setup in the fab plan, rewritten for the Haas NGC control: `%`, an O number, a header, a safe start, `T.. M06`, `G43 H..`, and the G53 end | Every cutting move is compared with the voxel-checked original, canned cycles expanded: 139 of 139 match ([`out/haas-post.md`](out/haas-post.md)) |
| [`brackets4.py`](brackets4.py) | DM-1 or VF-4 | `haas/O10936`, `O10937` | Four MK-09c angle brackets in one vise, under G54-G57 (G55-G57 = G54 + Y30, 60, 90) | Each bracket's moves are the same as the single-bracket program, shifted ([`out/brackets4.json`](out/brackets4.json)) |
| [`st25y.py`](st25y.py), [`lathe_sim.py`](lathe_sim.py) | ST-25Y | [`st25y/`](st25y/): 30 programs, 14 pieces | Window ring and flange (MK-02a/b), heater plate MK-04, discs MK-05 and MK-29b, rods MK-06a-d, rod gland MK-07, tube ends MK-10a/b, and the port blocks' turned bodies MK-19b and MK-21a | Lathe simulation of each piece against its CAD solid ([`out/st25y-sim.json`](out/st25y-sim.json), backplots in [`out/st25y-backplot/`](out/st25y-backplot/)) |
| [`rotary.py`](rotary.py) | VF-4 with the rotary | [`rotary/`](rotary/): O31011, O31021, O31031, O31041 | The beam tubes MK-10a/b (8 x M3, then both seams slit on FX-2) and the lens collars MK-10c/d (radial M3 and M4) | Voxel check of the whole piece, plus fine boxes round each hole and seam ([`out/rotary.json`](out/rotary.json)) |
| [`fixtures.py`](fixtures.py) | VF-4 or DM-1 | [`fixtures/`](fixtures/): O41001-O41003 (FX-1), `haas/O10506` (ten MK-05 discs in FX-1) | FX-1, the ten-pocket plate; FX-2, the tube slitting fixture (model and sheet) | Voxel check of FX-1's plate and of the ten discs; the ten-disc program repeats the single one exactly ([`out/fixtures.json`](out/fixtures.json)) |
| [`box_holes.py`](box_holes.py) | VF-4 | [`box/`](box/): O51001-O51006 | The enclosure's 41 holes: the door, the floor, and the four walls, in 304 stainless | Voxel check of each face, with fine boxes per hole and the slugs dropped ([`out/box.md`](out/box.md)) |
| [`ports.py`](ports.py) | VF-4 with the rotary, then a vise | [`ports/`](ports/): O31921-O31924, O32111-O32114; the soft jaws O31900, O32100 | The port blocks' tilted flange planes: MK-19b at 33.9° and 24.8°, MK-21a at 15° and 30°. Op 1 is on FX-3 (new) at A = −tilt, op 2 in soft jaws that O31900 (MK-19b) and O32100 (MK-21a) cut in place | Voxel check of both ops from the turned body to the CAD block, at 0.5 mm, and at 0.15 mm round a hole and on the boss's leaning side. Op 2's fixture is the jaws as their programs cut them. The faces' last passes are read off the programs ([`out/ports.md`](out/ports.md)) |
| [`mill4.py`](mill4.py) | | | The mill program writer and the voxel check: tools with their holders, rapids checked against the stock as cut, fixtures, and the A axis. Used by `rotary.py`, `fixtures.py`, `box_holes.py` and `ports.py` | [`test_mill4.py`](test_mill4.py) |

Run any script with the repo's CAD venv (`/tmp/venv/bin/python`, with CadQuery, numpy, scipy, matplotlib, shapely
and contourpy). `rotary.py` and `st25y.py` read the pieces from `/tmp/ft-fab/pieces.json`, written by
`../../fab/parts.py`. Each script's docstring says what it writes.

## Fixtures

- **FX-1** ([sheet](fixtures/FX-1.png), [STEP](fixtures/FX-1.step)) is a 1/2 in. plate, 260 x 120, with ten Ø39.85
  pockets. It holds the MK-05 discs while their M2 holes are drilled ten at a time.
- **FX-2** ([sheet](fixtures/FX-2.png), [STEP](fixtures/FX-2.step)) holds the beam tubes while their seams are slit.
  It is a 1 in. mandrel on the rotary and tailstock, with a pair of flanges per tube.
- **FX-3** ([sheet](fixtures/FX-3.png), [STEP](fixtures/FX-3.step)) holds the port blocks for op 1, by their own SM1
  thread. It is a 1 in. plate between the rotary's faceplate and the tailstock, its top face on the A axis, with a
  Ø29 x 20 column that has an SM1 internal thread in its end. A Thorlabs SM1T2 coupler screws into the column, and
  each block screws onto the coupler. It is `later`, like the port blocks. Its own parts have no program yet.
- **Op 2's soft jaws** are a pair of 6 in. aluminum soft jaws per flange shape, cut in place on the vise by
  [`O31900`](ports/O31900_JAWS-MK-19b.nc) (MK-19b: a Ø50 bore on a 6 mm step and two dowel holes) or
  [`O32100`](ports/O32100_JAWS-MK-21a.nc) (MK-21a: a 46 square notch on a 4 mm step). Op 2 keeps the G54 they were
  cut in. A 1/8 in. dowel through one of MK-19b's Ø3.4 holes sets its turn.

## What the checks leave open

- **Every program is proven only in simulation.** Speeds and feeds are the library's estimates
  ([`../../fab/tools.py`](../../fab/tools.py)). The 304 stainless speeds for the box are estimates too.
- **Skins thinner than a voxel.** The voxel check counts what's left only when it is thicker than one voxel. A
  face's last pass can be missing and still pass that test, so `ports.py` also reads its faces' last passes off
  the programs. Before the fix, the 30° MK-21a's face mill stopped 0.25 mm above its sealing face (the jaws' seating
  check caught it), and the 24.8° MK-19b's finishing pass stopped 0.27 mm above its flange's top.
- **The rotary's direction.** `rotary.py`'s patterns cut the same whichever way A turns; `ports.py`'s don't. Each
  of its op 1 headers says what the dry run should show at the index, and to stop if the collar leans the wrong way.
- **The port blocks' wedge.** Under each boss's leaning side, a 0.14-0.28 cm3 wedge stays where the boss overhangs
  the flange's top. No vertical tool reaches it from either side. It is a fillet on no fit or seal: file it or leave
  it. A second index for op 2 with the jaws on the rotary, or an undercut cutter, would take it.
- **The box.** Saginaw's own latch cutout stays in the door, under MK-02a's gasket face, and the stack's M3 hole at
  225° breaks into it ([`out/box.md`](out/box.md)). The key bracket's two door holes, the fan bracket's feet and G9's
  vent aren't programmed, because those parts aren't drawn yet.
- **MK-22b's three programs (O12221 to O12223) are the old piece: don't run them.** MK-22b was redrawn on Dec 29
  (PR 294, `shop/mk-22b/`): a plain sleeve sawn across both walls and a bought collar, programmed in Mastercam from
  that folder's STEP and drawing. Each old program now ends (M30) before any motion, behind a comment saying so, and
  `haas_post.py` (`SUPERSEDED`) writes them that way if it is re-run.
- **Left to others.** The T3 well block MK-24's bore stays with wire EDM (Xometry, per PR 557's plan). The dump stand
  MK-31 belongs to the remaining-gaps run.

## The video's chapter 2 gaps, and what closes them

[`GAPS.md`](../../video/every-step/GAPS.md) is generated from the video's storyboards, so it changes when the video
is cut again. Until then, this table maps each of its chapter 2 banners to the work in issue 486.

| Beat | Gap in the video | Closed by |
|---|---|---|
| 2.0007, 2.0013, 2.0016 | No Haas post, no prove-out | [`haas_post.py`](haas_post.py), [`haas/`](haas/), [`prove-out.md`](prove-out.md) |
| 2.0021 | Four brackets need four work offsets | [`brackets4.py`](brackets4.py): G54-G57 |
| 2.0037, 2.0041, 2.0053, 2.0065, 2.0070, 2.0087, 2.0096, 2.0100 | No ST-25Y programs | [`st25y.py`](st25y.py), [`st25y/`](st25y/) |
| 2.0050 | The collar's radial holes on the 4th axis | [`rotary.py`](rotary.py): O31031, O31041 |
| 2.0055 | No slitting program or fixture for the tube | [`rotary.py`](rotary.py): O31011, O31021; FX-2 in [`fixtures.py`](fixtures.py) |
| 2.0060 | MK-09d's power-in slot and its notch | `fab/parts.py` (commit 6f88028c) |
| 2.0071 | The port blocks' tilted flange planes | [`ports.py`](ports.py), [`ports/`](ports/) (two ops per block, and Op 2's soft jaws O31900 and O32100), FX-3 |
| 2.0075 | The wedge angles disagree | MK-20c settled at the model's 1.42, 2.87 and 2.48°, ±0.2° (commits 7cc6aa68, e4376a73) |
| 2.0078 | MK-02e's height | Settled at the model's 26.6 mm, and MK-02j at 10.9 mm (commit e2869e1b) |
| 2.0097 | The ten-pocket fixture plate FX-1 | [`fixtures.py`](fixtures.py), `haas/O10506` |
| 2.0119 | No program for the box's holes | [`box_holes.py`](box_holes.py), [`box/`](box/) |
| 2.0122 | No 1/4 in. end mill with 1-1/4 in. flutes | T10 in [`../../fab/tools.py`](../../fab/tools.py) (commit d5e2d09d) |
| Still open | 2.0030 (measure the collimator), 2.0072 (an anodizer), 2.0092 (Macor on the ST-25Y: ask the shop), 2.0130 (the feed-piston decision), 2.0132 (the dump stand MK-31) | Not this issue's work, or waiting on a person |
