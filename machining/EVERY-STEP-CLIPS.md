# Every-step video: machining clips to replace

These are the clips and stills in chapter 2 of the every-step video, version 2.1 (https://youtu.be/OXjTpXVOhdg)
that show machining as flat top views or backplots. Times are from `out/v2.1/every-step-beats.csv` on
`claude/every-step-v2-20261218`. Each one gets replaced with a 3-D clip from `machining/render.py`. Don't
re-render the video until PR 669's parts are in.

**Ready** means the renderer handles the machine and the cuts already, so the job only needs its `job.json`
(stock, setups, vise or chuck positions). **Needs** lists what the renderer is missing. Use PR 504's posts in
`shop/programs/` (the files the shop will run, with their tools listed). The old clips used FreeCAD's posts in
`fab/gcode/`, which have no tool list. All the programs named here parse. The reader flags what it doesn't
simulate: G55-G57 in the brackets' programs and the A words in the rotary and port programs.

| Time | Beat | Now | Replace with | Status |
|---|---|---|---|---|
| 0:48:56 | 2.0007 How to read a toolpath clip | a list of the flat clip's colors and the orange ring | how to read the 3-D clips: the tool and G-code line, the cyan path, the checks panel, amber leftover and red gouges | text only |
| 0:53:43 | 2.0021 four brackets in one vise | backplot (`brackets4.png`) | the four MK-09c brackets in one vise (O10936, O10937) | needs G54-G57 (one work offset per bracket) |
| 0:55:21 | 2.0025 MK-02a on the ST-25Y | backplot | OP1 and OP2 on the ST-25Y | ready |
| 0:56:11 | 2.0028 MK-04 on the ST-25Y | backplot | OP1 and OP2 on the ST-25Y | ready; `jobs/MK-04-lathe` has OP1 |
| 0:57:44 | 2.0032 MK-03 setup A | flat clip (`gcode_anim.py`) | setup A on the DM-1 (O10301) | ready |
| 0:58:02 | 2.0033 MK-03 setup B | flat clip | setups B and C (O10302, O10303); the video never showed C | ready |
| 0:59:31 | 2.0038 MK-22b setup A | flat clip | setup A | test clip made here; redo with PR 669's part |
| 0:59:43 | 2.0039 MK-22b setup B | flat clip | setup B, with the jaw and parallel warnings | test clip made here; redo with PR 669's part |
| 1:00:02 | 2.0040 MK-22b setup C | flat clip; the narration says the slot is cut at the bench | setup C with its holder hit, then however PR 669 makes the slot, and the findings | test clips made here (C, saw slot); redo with PR 669's part |
| 1:00:30 | 2.0042 MK-10c setup A | flat clip | setup A (O11031) | ready |
| 1:00:47 | 2.0043 MK-10c setup B | flat clip | setups B and C (O11032, O11033); the video never showed C | ready |
| 1:01:06 | 2.0044 MK-10c on the rotary | backplot | the radial holes on the VF-4's rotary | needs indexed A (the program only indexes: `G00 A..`, no cuts while A moves) |
| 1:01:27 | 2.0045 MK-10a, both ends turned | backplot | OP1 and OP2 on the ST-25Y | ready |
| 1:01:42 | 2.0046 MK-10a on the rotary | backplot | the M3 holes, then the seams with the slitting saw, in FX-2 | needs indexed A and a model of FX-2 |
| 1:01:55 | 2.0047 MK-06a rod | backplot | OP1 and OP2 on the ST-25Y | ready |
| 1:02:37 | 2.0049 MK-19b and MK-21a port blocks | backplot | OP1 and OP2 in their soft jaws on the VF-4 | needs indexed A (one position per OP1) and the soft jaws (O31900, O32100) |
| 1:02:57 | 2.0050 the box's holes on the VF-4 | backplot | the panels' holes | needs a sheet-on-board hold (each panel lies on 3/4 in. MDF) |
| 1:03:24 | 2.0051 the door | backplot | the window bore and camera port | needs the sheet-on-board hold |
| 1:03:52 | 2.0052 the floor | backplot | the floor's holes | needs the sheet-on-board hold; the program predates the floor port |

The fixture drawings (2.0015 FX-1, 2.0016 FX-2 and FX-3) can stay as drawings. FX-1's own programs (O41001-O41003)
can be rendered once it has a job file.
