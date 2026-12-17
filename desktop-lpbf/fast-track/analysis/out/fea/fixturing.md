# How the fast-track machine is held to its table and the room, and whether that is stiff and stable (#409)

Sterling asked on [#409](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/409): "How is it fixtured to
the table? Is that stable?" This note answers both for FT-1 (FT-0 and FT-1V stand on the same bench and fixturing),
2026-12-12. Nothing here has been built, measured or reviewed by BYU's EHS. The calculations are reproducible:

| Script | What it does | Output |
|---|---|---|
| [`cad/vendor/enclosure-frame/ef_fixture.py`](../../../cad/vendor/enclosure-frame/ef_fixture.py) | the bench and the fixturing (B1–B8, B10) for the CAD and the FE; `cad/ft_electrical.py`'s `stand()` draws B9 under the cabinet stand and #408's table | `ft_model.build()` |
| [`analysis/fea/ft_fixture.py`](../../fea/ft_fixture.py) | the gantry on its real fixturing and the bench, CalculiX modal | [`struct-fixture.json`](struct-fixture.json), the plots below |
| [`analysis/fea/ft_mast.py`](../../fea/ft_mast.py) | the process fiber's mast, boom, drop and reel, CalculiX modal | [`struct-mast.json`](struct-mast.json), the plot below |
| [`analysis/fea/ft_stability.py`](../../fea/ft_stability.py) | tip, push, sliding, earthquake anchoring and the cylinder rules, by hand calculation | [`stability.json`](stability.json), the table in §5 |

## The answer in short

- **What it stands on.** CB 154's record names no bench, so the model now stands on a real one: Global Industrial's
  [606987BL](https://www.globalindustrial.com/p/72-l-x-36-w-production-bench-maple-square-edge-blue-2), 72 × 36 in.,
  a 1-3/4 in. maple butcher-block top on 2 in. square 14 ga bolted legs with leveling glides, set at 36 in. (about
  $1,000). The machine, the laser, the control cabinet, the PC and the gas panel all stand on it.
- **How it was held, and how it is now.** As drawn before #409:
  - The front posts stood on 3/8 in. L feet held by #10 wood screws.
  - The base frame, the laser and the bench itself stood loose.
  - The fiber mast stood on two brackets with one wood screw each.
  - The argon stand stood loose, with one strap per cylinder.
  - The control cabinet's stand tipped forward under the cabinet's own weight.

  Ten parts lines, B1–B10, now hold all of this (§2). They are drawn in the CAD, clash-checked and listed in
  [`parts.csv`](../../../parts.csv), and add about **$1,700–2,200** to each option.
- **Stable: yes, with the fixes.** Every tip, push, sliding, earthquake and BYU check that failed as drawn passes once
  fixed (§5). The checks are IEC 61010-1 7.4's 10° tilt and 250 N push (doors and lid open too), ASCE 7-22 chapter 13
  at Provo (USGS: SDS 1.05, seismic design category D) and BYU's rules for cylinders. The thinnest margins:
  - 1.04: the bench's floor anchors, but only if CB 154 were at roof level. At grade the margin is 3.15.
  - 1.70: the argon stand's anchors at that bound. This needs the 3-1/4 in. embedment.
  - The cabinet stand's foot joints, 1.78 at that bound on the uprights alone, are 3.76 since the merge with #408 put
    the cabinet on #408's table, every post on a B9 plate (§2a).
- **Stiff: not to the 60 Hz minimum, on this bench.** Round 3 set the 60 Hz minimum for modes that move the head
  against the bed. On the anchored bench, the design as drawn has its first mode in which the focused spot moves on
  the bed by half the motion or more at **33.7 Hz** (on a finer mesh that mode moves the spot by 0.43, and the next,
  38.8 Hz, by 0.54). That is 36.4 Hz before the merge with #408: the cabinet, now 47.6 kg on its uprights' B9 plates,
  comes down nearer the gantry (§3). Modes at 18, 25 and 30 Hz move the spot by a
  fifth to a third of the motion. Four modes that move the spot (24.8, 29.9, 33.7 and 38.6 Hz) sit in the fans' and
  pump's band, 23–40 Hz.
  Nothing tried on the bench passes. The best is 56.5 Hz, from a welded steel frame on a 2 in. steel plate set into
  the top (53 Hz on a 1 in. plate). On a rigid base a welded steel frame reaches 70 Hz, so the bench sets the ceiling (§3). With MK-09's real 10.37 kg (round 3 hung 7.14 kg) these
  numbers fall to 33.2 Hz on the bench, 42.9 Hz on a rigid base and 66.9 Hz for welded steel, which still clears 60 Hz.
- **The fiber mast:** 2.3–2.4 Hz as drawn. With the base plate, the boom's tie to the wall, a tie from the drop to the
  mast and a 1/4 in. reel disc it reaches **33.6 Hz**, mesh-converged within 1.4 %. Its first mode, the reel flapping,
  is in the fans' band. That matters little: the mast carries the fiber, not the beam (§4).
- **Decision 9** (braced T-slot or a welded or doweled frame) is answered in §6. More brackets, welding the aluminum
  frame or a plate in the bench top don't reach 60 Hz on this bench. A welded steel frame on a rigid stand does. For
  the first coupons, build the T-slot frame as drawn on the anchored bench, tap-test it on arrival, and keep the fans
  and the pump off its measured modes.

## 1. The bench

| | Global Industrial 606987BL, as modeled | Source |
|---|---|---|
| Top | 72 × 36 in. (1828.8 × 914.4 mm), 1-3/4 in. maple butcher block | Global's page (parts.csv B1) |
| Height | legs adjustable 30–42 in. in 2 in. steps; set at 36 in., the floor the gas subsystem draws | Global's page; `gv_model.FLOOR_DROP` |
| Frame | 2 in. square 14 ga steel legs, bolted, with 2 × 1 in. top rails (aprons) and lower rails 6 in. above the floor | Global's page; rail sections est. |
| Feet | leveling glides, 1/2-13 stud, Ø2 in. pad | Global's page (glides); stud and pad est. |
| Rating | 5,000 lb, evenly distributed | Global's page |
| Wood | sugar maple at 12 % moisture: E_L 12.6 GPa, E_R 1.65, E_T 0.82; G_LR 1.40, G_LT 0.80, G_RT 0.27 GPa; 705 kg/m³ | USDA FPL Wood Handbook (FPL-GTR-282, 2021) Tables 5-1, 5-3a |
| In the FE | the top as orthotropic solid tets; the frame as steel bars of the tubes' bending stiffness, bonded to the top (the stiff end of a bolted frame); each glide pinned, 19 kN/mm sideways (the stud's bending), or each leg anchored (B7: 100 kN/mm, 3 kN·m/rad, est.) | `ft_fixture.py` |

The bench was picked over Uline's H-3079 (welded, a fixed 34 in. height) and H-11755-MAP (72 × 30 in.). Of the three,
only the 606987BL's page lists a 72 × 36 in. top in 1-3/4 in. maple, leveling glides and anchoring. Global's
B3781742 full lower shelf is sold as "a structural brace". It isn't drawn or counted: check the floor space under the
bench first. The bench is 124 mm deeper toward the back and 323 mm longer to the right than the generic bench the CAD
drew before, so the laser's rear block, the cabinet and the PC all fit on it.

## 2. The fixturing (B1–B10)

All of it is in the CAD (`ft_model.build()`, every state) and in [`parts.csv`](../../../parts.csv), group "Bench and
fixturing". Costs are parts.csv's ranges. Made plates go to OSH Cut, like the flat-part route.

| ID | What | Why | Cost |
|---|---|---|---|
| B1 | the bench (§1) | what everything stands on | $769 |
| B2 | front-post foot plates: 5/8 in. 6061-T651, 150 × 130, an M12 flat head up into each post, 4 × M8 × 80 through the top with fender washers and nylon-insert nuts, 2 × 30-4302 on each post's sides | round 3's L feet were held by #10 wood screws; the FE needs the posts' feet held stiff | $110–180 |
| B3 | base-frame hold-downs: 6 × M6 × 60 up through the top into T-nuts in the base rails | the base frame stood loose on the top | $15–30 |
| B4 | laser chocks: six 6061 angles, 2 mm off the chassis, screwed into B8's inserts; the chassis lifts straight out | the 50 kg laser slides in the design earthquake | $40–80 |
| B5 | the fiber mast's 1/2 in. base plate (through-bolted, 4 × M8), two more 30-4302; a Unistrut P1000 on the wall and a 2 × 2 × 1/4 in. angle onto the boom's back end (2 × M6 in its slot) | the mast stood on two brackets with one wood screw each: the 250 N push at 2 m pulls 5.4 kN on a screw that holds 1.5 kN; on the plate alone it sways at 5.9 Hz | $150–230 |
| B6 | the argon stand's 4 × Simpson Titen HD THD37400H (3-1/4 in. embedment), a chain with snap hooks as each cylinder's second restraint | BYU: each cylinder secured independently, double fastened; the stand tips under the push | $100–140 |
| B7 | the bench's floor anchors: four 3 × 3 × 3/8 in. angle clips under the bench on the legs' inner faces, a 3/8 in. bolt through each leg, 4 × Titen HD THD37300H | the loaded bench is 614 lb, over ASCE 7's 400 lb exemption, and overturns unanchored in the design earthquake | $90–140 |
| B8 | E-Z Lok threaded inserts for the maple top | the chocks' screws | $15–35 |
| B9 | base plates under the cabinet stand's two uprights and #408's table's two legs: 4 × 1/2 in. 6061-T651, 129 × 90, 12 × M8 × 80 through the top, 7 × 30-4302 and a gusseted 30-4336 at each post (§2a) | the cabinet's center of mass (#408: 41.6 kg with its wiring, at x 513) sits 76 mm in front of the uprights, past the stand's 6 mm plates: it tipped forward on its own. #408's table now carries it on its legs, and every post stands on a B9 plate | $200–340 |
| B10 | eight 80/20 30-2565 knee braces, two at each of the base frame's support posts | the support posts (148 mm, one bracket each) are the frame's softest part | $218 |

Together, about $1,700–2,200 a machine (parts.csv: $1,707–2,162; B9 doubled when the merge with #408 put the
table's legs on B9 plates too). With them parts.csv's totals, summed exactly and rounded to the nearest $500 (with
#412's safety kit, merged on 2026-12-12), are:

| Option | Before | After |
|---|---|---|
| FT-0 | $41,500–69,500 | $43,000–71,500 |
| FT-1 | $55,000–89,500 | $56,500–92,000 |
| FT-1V | $61,500–94,000 | $63,000–96,000 |

`fast_track.py`'s tables in `out/` were not regenerated (the README's §3.7 totals round each line first, so they read
$500 lower at the top).

**Since 2026-12-13** (PR 294) the safety kit is trimmed for a sealed Class 1 machine (no service barrier, three pairs
of eyewear, the lit sign and the dispenser as options;
[`../../../day0/safety-equipment.md`](../../../day0/safety-equipment.md)). With these lines and the trimmed kit,
`out/costs.csv` gave FT-0 $35,000–57,500, FT-1 $48,500–78,000 and FT-1V $54,500–82,000; since 2026-12-17, with
the building-water loop L10w counted in place of the chiller L10 (issue 493), $37,500–60,500, $51,000–81,000 and
$57,000–85,000 ([`../../../README.md`](../../../README.md) §3.8).

**Clash check** ([`cad/ft_fixture_check.py`](../../../cad/ft_fixture_check.py) →
[`cad/out/fixture-clashes.json`](../../../cad/out/fixture-clashes.json)). Every fixturing part, plus the mast's ties
and the reel, was intersected with every part it touches in S1, S2, FT-0, FT-1 and FT-1V: **no clashes**, and 27–30
designed contacts a state (bolts through plates, anchors through clips, brackets on posts; `ef_fixture.JOINTS`). Rerun
after the merge with #408 (2026-12-12), with #408's table on B9 plates and the left rail on its spacer: still no
clashes (197, 287, 507, 599 and 621 parts). The check found these on the way:
- B9's back plate overlapped FT-1V's exhaust HEPA cradle by 357 mm³. A 25 mm corner chamfer on the plate clears it.
- The table's left leg, on a B9 plate turned end for end, put the plate's heel under the PicoScope (x 440–630,
  y −210 to −40) and its bolts through the interlock-station cable, which ran along the old bench's edge at x 635.5.
  The plate is notched 39.5 × 14 mm, has no bracket on its inner face, and clears the PicoScope by 1.7 mm; the cable
  now runs at x 735, past the plates (about 200 mm longer, still inside its 2 m stock).
**`ft_checks.py`, every part against every part** ([`cad/out/checks.md`](../../../cad/out/checks.md)), re-run on
the merged model (2026-12-12) in S1, S2, FT-0, FT-1, FT-1V and FT-1's three variants (the Ø40 and Ø25 beds, the
Thorlabs piston). The first pass found one clash in every state: the cabinet's lower-left foot 1.75 mm into the left
side rail of #408's table (142.5 mm³). It came in with the base branch's merge of #407 and #408: #407 moved the
uprights 5.46 mm back for Saginaw's offset feet, so the rail, which starts at the upright's front face, now ran under
the foot. `checks.json` had last been run in #364. The left rail now starts on a 1/4 in. spacer (§2a). After that:
**0 clashes and 0 beam hits in all eight**, with 49–195 designed contacts a state:

| State | Parts | Clashes | Designed contacts | Beam hits |
|---|---|---|---|---|
| S1 | 197 | 0 | 49 | 0 |
| S2 | 287 | 0 | 77 | 0 |
| FT-0 | 507 | 0 | 134 | 0 |
| FT-1 | 599 | 0 | 167 | 0 |
| FT-1V | 621 | 0 | 195 | 0 |
| FT-1, Ø40 bed | 592 | 0 | 164 | 0 |
| FT-1, Ø25 bed | 594 | 0 | 163 | 0 |
| FT-1, Thorlabs piston | 593 | 0 | 162 | 0 |

The sweeps (`ft_checks.py tail`: the box door's swing, the recoater, the apertures, the sight lines) were not re-run.
They move parts inside the machine, and the merge changed nothing there.

**What the CAD assumes:**
- The wall sits 146 mm behind the bench's back edge (`ef_fixture.WALL_Y`, y 700). Measure it on site. With no wall
  there, a floor-anchored post takes the Unistrut instead.
- The Zaber 48 V cord is drawn lying flat over a chock, the right foot plate and its bolt heads. It is not rerouted.

## 2a. The cabinet stand: #409's plates, #408's table, and the merged stand

#408 (PR 420) and this PR both redesigned the control cabinet's stand, from the same two 30 mm uprights that let the
cabinet tip forward (its center of mass 76 mm in front of the uprights, past their 6 mm plates). The merge on
2026-12-12 keeps one stand that does both jobs ([`cad/ft_electrical.py`](../../../cad/ft_electrical.py) `stand()`,
`STAND_PLATE`, `LEG_PLATE`, `TABLE`):

| | #409 before the merge | #408 (PR 420) | Merged |
|---|---|---|---|
| Bench | 606987BL, 72 × 36 in. | the old bench (x ≤ 630, y ≤ 430) | 606987BL |
| Uprights | two 30-3030 under the cabinet's feet, ties behind it | the same, moved 5.46 mm back for Saginaw's offset feet (#407) | as #408 (#407's position) |
| Under the uprights | B9: 1/2 in. 6061 plate 129 × 90, 3 × M8 × 80 through the top, a gusseted 30-4336 behind, a 30-4302 on each side, an M8 flat head up into the end bore | 60 × 60 × 6 plates, 2 × M6 | B9, as #409 |
| In front | nothing: the cabinet hangs off the uprights and the plates' bolts hold it | a table: two legs (x 600–630, y −243 and 415), a cross-bar under the cabinet's front edge, the cabinet's bottom bolted to it (2 × M6), side rails at z 80–110 | #408's table, unchanged in plan |
| Under the legs | | 60 × 60 × 6 plates, 2 × M6 | B9's plate turned end for end, heel toward +x (the old bench ended at x 630), 3 × M8 × 80 through the top. The left one is notched 39.5 × 14 mm, with no bracket on its inner face, to clear the PicoScope by 1.7 mm |
| Left rail | | from the upright's front face | on a 1/4 in. spacer under the cabinet's foot: at #407's position the foot hung 1.75 mm into the rail (`ft_checks`, 142.5 mm³) |
| Cables | | the mains cord along +y at the gland's x | the mains cord along +y at the gland's x, past the bench's back edge (y 579), then down; the interlock-station cable at x 735, not along the old bench's edge (x 635.5) |
| B9 parts | 2 plates, 6 × M8 × 80, 4 × 30-4302, 2 × 30-4336, $100–170 | | 4 plates, 12 × M8 × 80, 7 × 30-4302, 4 × 30-4336, $200–340 |

**Stability** (§5, hand calculations; the plates' hull and bolt groups read from the CAD):

| Check | As drawn before both | #409 before the merge | Merged |
|---|---|---|---|
| standing on its own, before bolting | 0.66, tips forward | 0.64 (bolt the plates before hanging the cabinet) | **1.29** with the door open (the legs' plates carry it) |
| 86 N push at its top, not bolted | | | 0.77: the bolts are needed |
| 86 N push, bolted: the far bolt | | 365 N (20.3) | **10 N** (748) |
| earthquake at grade: the far bolt | | 495 N (14.9) | **48 N** (153) |
| earthquake at grade: a post's foot joint | | 96 N·m against 345 (3.60) | **33 N·m** against 308 (9.45) |
| earthquake, upper bound: the far bolt | | 1,003 N (7.38) | **144 N** (51.4) |
| earthquake, upper bound: a post's foot joint | | 194 N·m against 345 (1.78) | **82 N·m** against 308 (3.76) |

The left leg's joint, with one side bracket, sets the merged stand's joint capacity: 308 N·m against 345. Each post's
share is the overturning moment over four cantilevers. That is an upper bound, because the table's frame carries
most of the moment as axial load.

**The cabinet's FE** ([`cabinet.md`](cabinet.md) 4.1 and 4.1b; FT-1 in CalculiX), re-run on the merged stand. The
joint classes are the repo's: 80/20's brackets at 1, 3 or 10 kN·m/rad; a foot on a thick plate (B9) at 100, on a
bolted thin plate (#408's 6 mm) at 30.

| Stand | First mode, rigid joints | With 80/20's joints (the middle class) | Sag at 1 g |
|---|---|---|---|
| the uprights alone, on B9's plates (this PR before the merge) | 3.6 Hz | | 4.8 mm |
| #408's table on its 6 mm plates, on the old bench (#408's run) | 10.6 Hz | 7.9–9.4 Hz (8.4) | 0.45 mm rigid, 0.57–0.80 mm |
| merged: #408's table on B9's plates | **10.9 Hz** | **8.3–9.7 Hz (8.9)** | **0.48 mm** rigid, **0.59–0.81 mm** |
| the merged table with #408's 6 mm plate class | | 8.1–9.4 Hz (8.6) | 0.60–0.82 mm |
| the merged table with a strut in each leg's plane (not drawn) | 12.6 Hz | 9.5–11.4 Hz (10.4) | 0.42 mm rigid, 0.52–0.72 mm |

B9's plates give the table about 0.3 Hz over 6 mm plates. The merged geometry gives about 0.2 Hz more: its posts
are 6.7 mm shorter on the thicker plates, and the uprights stand 5.46 mm further back. The sag passes (1 mm), but
the first mode is still under the stand's 10 Hz criterion in every joint class. That is a near-miss on a comfort
criterion, not on strength or tipping. A strut in each leg's plane would bring the middle class to 10.4 Hz, but it
crosses the right rail and two cables, so it is not drawn. A tap test on the built table decides. One model figure
moved for another reason: since #407 the uprights stand 5.46 mm behind the cabinet's back, and the model's 2.7 mm
foot tabs (#408's) take that offset as bending. Their peak at 1 g on the table rose from 15 to 29 MPa (SF 6.1).
Saginaw's real feet are 5.08 mm plates, so this is conservative (`cabinet.md`'s notes).

## 3. Stiffness: the gantry on its bench (CalculiX)

**Model** (`ft_fixture.py`, C3D10 tets, modal). The parts:
- **The gantry:** round 3's bolted-joint model (`ft_joints.py`), variant g4b, meshed from the CAD.
- **Joints:** each is a pair of rigid patches on three translational and three rotational springs. A single 30-4302
  bracket is 3 kN·m/rad and 20 kN/mm. A doubled bracket or a stiffened brace end is 100 kN·m/rad and 100 kN/mm.
  "Welded or doweled" is 1,000 kN·m/rad and 1,000 kN/mm.
- **The base frame** under the box and the back posts. Round 3 left it out and fixed the back posts at the support
  rail.
- **Fasteners:** B2's foot plates, B3's hold-downs and the box (15 kg) on its four M6.
- **The bench**, with the laser (50 kg), the cabinet on its stand and #408's table (47.6 kg, on the uprights' two B9 plates), the PC (10 kg), the gas panel (6 kg) and
  the O2 analyzer (6 kg) as rigid masses on their footprints.
- **The floor:** glides, anchors, or anchors plus two ties from the top's back edge to the wall.
- **The head and lens:** one rigid body with their inertia, 7.14 kg as in round 3. MK-09's real 10.37 kg is run
  separately, below.

**The metric.** Each mode is classified by how far the spot moves on the bed. The head and the box are each followed,
as rigid bodies, to the build plate's center. Their difference, divided by the larger of the two motions, is the
spot's share of the motion:
- 0 means the head and the bed move together. A bench sway carries them both.
- 2 means they move equal and opposite.

The 60 Hz minimum is for modes that move them apart. This note calls a mode "head against bed" when the spot moves on
the bed by half the motion or more. The plot shows every mode's share, because on the bench several modes sit at
0.2–0.3, where any lower line would be fragile. The bench top's 18.3 Hz twist on the design as drawn
([plot](struct-fixture-g4b_anchor_braces-mode3.png), the run before the merge) reads 0.18 on the 12/25 mm mesh and
0.21 on 9/18 (0.27 and 0.30 before the merge).

**The solve.** The eigensolve is shifted to a 1 Hz lower bound. Unshifted, the case with a 3/4 in. plate in the top
returned a spurious negative eigenvalue, with the motion on a few scattered nodes of the top whose elements are sound.
Shifting removed it and moved that case's other modes by up to 2.3 % (1.2 % below 60 Hz). Every case was rerun
shifted. The others moved by up to 0.8 %, the anchored bench's 48.6 → 49.0 Hz; the first head-against-bed mode moved
by 0.2 Hz at most.

![Every mode to 80 Hz, each case](struct-fixture-summary.png)

<!-- gantry-table -->
| Support | Frame and fixturing | Modes 1-4 (Hz) | First mode with the spot moving >= half (share) | Machine modes in 23-40 Hz (share) | Machine modes in 46-72 Hz (share) |
|---|---|---|---|---|---|
| rigid bench top | T-slot g4b, every base joint one bracket | 18.4, 32.1, 48.3, 55.9 | **48.3** (1.39) | 32.1 (0.06) | 48.3 (1.39), 55.9 (1.75), 58.9 (1.28) |
| rigid bench top | T-slot g4b, base and back-post joints doubled | 28.9, 45.1, 69.3, 72.2 | **45.1** (0.69) | 28.9 (0.16) | 69.3 (1.75) |
| rigid bench top | **+ B10 knee braces (as the CAD draws)** | 32.2, 46.5, 59.3, 75.2 | **46.5** (0.78) | 32.2 (0.18) | 46.5 (0.78), 59.3 (1.68) |
| rigid bench top | the same, MK-09 at its real 10.37 kg | 30.0, 42.9, 57.2, 73.4 | **42.9** (0.80) | 30.0 (0.26) | 57.2 (1.57) |
| rigid bench top | + B10, every base and back-post joint doubled, brace ends too | 41.1, 50.1, 75.6, 89.8 | **50.1** (0.83) | none | 50.1 (0.83) |
| rigid bench top | welded or doweled aluminum (every joint 1e9 N mm/rad, 1e6 N/mm) | 48.4, 59.8, 87.1, 103.0 | **59.8** (0.80) | none | 48.4 (0.11), 59.8 (0.80) |
| rigid bench top | welded steel (the same joints, steel members) | 52.1, 70.1, 102.1, 109.5 | **70.1** (0.74) | none | 52.1 (0.12), 70.1 (0.74) |
| rigid bench top | the same, MK-09 at 10.37 kg | 49.9, 66.9, 99.2, 108.3 | **66.9** (0.76) | none | 49.9 (0.16), 66.9 (0.76) |
| Global bench | on its glides, unanchored | 9.2, 10.0, 18.1, 19.5 | **40.4** (0.81) | 24.7 (0.10), 32.9 (0.11), 33.3 (0.38) | 49.0 (1.47), 54.2 (1.80) |
| Global bench | anchored (B7) | 9.4, 10.1, 18.3, 19.5 | **40.4** (0.81) | 24.7 (0.09), 32.9 (0.10), 33.2 (0.32) | 49.0 (1.46), 54.1 (1.80), 55.9 (1.72) |
| Global bench | **anchored, + B10 (the design as drawn)** | 9.4, 10.4, 18.3, 24.8 | **33.7** (0.53) | 24.8 (0.30), 29.9 (0.26), 33.7 (0.53), 38.6 (0.61) | 46.5 (0.80), 59.2 (1.64), 70.9 (1.93) |
| Global bench | **the same, MK-09 at 10.37 kg** | 9.3, 10.3, 18.3, 24.5 | **33.2** (0.86) | 24.5 (0.36), 28.4 (0.34), 33.2 (0.86), 37.0 (0.70) | 57.5 (1.60), 69.6 (1.97) |
| Global bench | anchored, + B10, every base and back-post joint doubled | 9.4, 10.4, 18.3, 25.1 | **35.6** (0.59) | 25.1 (0.31), 32.5 (0.40), 35.6 (0.59) | 48.1 (0.76) |
| Global bench | anchored, the top's back edge tied to the wall (2 ties) | 9.4, 16.2, 24.3, 26.4 | **47.6** (1.30) | 24.3 (0.07), 26.4 (0.08), 32.9 (0.10), 34.2 (0.33), 39.4 (0.42) | 47.6 (1.30), 51.7 (1.86), 54.6 (1.65) |
| Global bench | the same, base and back-post joints doubled | 9.4, 20.8, 25.0, 30.1 | **39.8** (0.81) | 25.0 (0.29), 30.1 (0.20), 34.8 (0.15), 39.8 (0.81) | 60.8 (1.23), 68.2 (1.49) |
| Global bench | the same, + B10, every base joint doubled | 9.4, 22.1, 25.2, 32.1 | **42.0** (0.66) | 25.2 (0.32), 32.1 (0.32), 37.3 (0.27) | 64.4 (0.93) |
| Global bench | anchored, + B10, joints doubled, 3/4 in. aluminum plate in the top | 9.2, 10.3, 18.4, 28.5 | **37.2** (0.57) | 28.5 (0.38), 34.5 (0.39), 37.2 (0.57) | 50.1 (0.70) |
| Global bench | anchored, welded aluminum, 3/4 in. aluminum plate in the top | 9.2, 10.3, 18.4, 28.7 | **49.8** (0.51) | 28.7 (0.30), 34.6 (0.23) | 49.8 (0.51), 53.8 (0.70) |
| Global bench | anchored, welded aluminum, 1 in. steel plate in the top | 8.5, 9.5, 18.2, 28.6 | **51.7** (0.64) | 28.6 (0.37), 34.9 (0.17) | 51.7 (0.64), 54.9 (0.60) |
| Global bench | anchored, welded steel, 1 in. steel plate in the top | 8.1, 9.1, 18.0, 27.2 | **53.2** (0.55) | 27.2 (0.31), 34.6 (0.09), 39.0 (0.30) | 53.2 (0.55), 57.7 (0.25) |
| Global bench | anchored, welded steel, 2 in. steel plate in the top | 7.5, 8.4, 17.8, 27.0 | **56.5** (0.61) | 27.0 (0.33), 37.6 (0.16) | 56.5 (0.61), 64.5 (0.15) |
| pedestal (#494) | T-slot as drawn (B10) | 25.4, 27.6, 36.8, 41.6 | **41.6** (0.61) | 25.4 (0.11), 27.6 (0.14), 36.8 (0.23) | 51.0 (0.75), 59.1 (1.67), 64.7 (1.71) |
| pedestal (#494) | the same, MK-09 at 10.37 kg | 24.5, 27.4, 35.9, 39.0 | **39.0** (0.66) | 24.5 (0.17), 27.4 (0.25), 35.9 (0.41), 39.0 (0.66) | 50.9 (1.05), 56.9 (1.56), 63.4 (1.90), 72.0 (1.38) |
| pedestal (#494) | welded or doweled aluminum | 26.7, 28.8, 45.4, 48.5 | **48.5** (0.54) | 26.7 (0.06), 28.8 (0.04) | 48.5 (0.54), 56.3 (0.29) |
| pedestal (#494) | **welded steel** | 26.1, 28.1, 45.2, 47.9 | **81.9** (0.68) | 26.1 (0.04), 28.1 (0.03) | 47.9 (0.35), 59.4 (0.17) |
| pedestal (#494) | **the same, MK-09 at 10.37 kg** | 25.9, 27.9, 44.6, 46.8 | **80.9** (0.98) | 25.9 (0.04), 28.0 (0.05) | 46.8 (0.38), 58.7 (0.24) |

(`ft_fixture.py tables`; the share in brackets. MK-09 at 7.14 kg unless a row says 10.37.)
<!-- /gantry-table -->

**What the numbers say:**

1. **The bench's own sway (9–10 Hz) is harmless for the spot.** The bench sways on its legs and carries the head and
   the bed together: share 0.02–0.03. Anchoring changes it little, because the legs bend.
2. **On a rigid base the frame's first head-against-bed mode is 48 Hz.** That is 46.5 Hz with B10's braces, which
   don't raise it. The braces lift the upper frame's sway on its base from 18 to 32 Hz and square the base frame
   against a push, but the head-against-bed mode, the posts and beams racking, stays where it was (48.3 → 46.5 Hz).
   Round 3 found 54.5–70.3 Hz because it fixed the back posts at the support rail. The real base frame, four 148 mm
   support posts on one bracket each, is softer than that.
3. **The bench takes about 13 Hz off.** The anchored bench gives 33.7 Hz for the design as drawn, against 46.5 Hz on a
   rigid base. In that mode ([plot](struct-fixture-g4b_anchor_braces-mode6.png), the run before the merge, at 36.4
   Hz) the gantry racks, and the bench top twists with it under the foot plates. So the bench top beside the gantry's
   right posts, where the cabinet stands, is part of the mode (below).
4. **Nothing on this bench passes.** B10 with every base and back-post joint doubled gives 35.6 Hz. A wall tie
   gives 47.6 Hz, though its 39.4 Hz mode moves the spot by 0.42 of the motion; with B10 and the joints doubled too
   it gives 42.0 Hz. A welded aluminum frame on a 3/4 in. aluminum plate in the top gives 49.8 Hz, just over the half
   line (0.51); before the merge a 37.9 Hz mode crossed it first. A 1 in. steel plate in the top gives 52–53 Hz,
   aluminum or steel frame alike, and a 2 in. steel plate 56.5 Hz. The bench's legs and aprons set the ceiling. The
   first half-motion mode can jump when a mode near 0.5 crosses the line, so read these runs with their 23–40 Hz
   modes (table).
5. **Only a welded steel frame on a rigid base passes: 70.1 Hz.** A welded or doweled aluminum frame on a rigid base
   reaches 59.8 Hz, at the line.

**The cabinet's stand on the bench (the merge with #408, 2026-12-12).** The bench runs model the cabinet as a
rigid mass on its footprint. Before the merge it was 43.6 kg on a strip under #408's 6 mm plates (x 377–467). Now it
is 47.6 kg with #408's table, on the uprights' two B9 plates (x 310–439, `ft_fixture.EQUIP`): 57 mm nearer the
gantry's right posts, its center of mass 47 mm lower. That moves the design as drawn's half-motion mode from 36.4 to
33.7 Hz. A control run on the merged model with the old entry (`g4b_anchor_braces_cabpre`) gives 36.4 Hz again, so
nothing else in the merge moves the gantry. A rigid mass over all four of the stand's plates
(`g4b_anchor_braces_cab4`) gives 41.2 Hz (0.71), but it locks 0.4 × 0.75 m of the top together, which a bolted
T-slot table doesn't. The two runs bracket how the stand might tie into the top, and both stay well under 60 Hz. The rows above use
the uprights' plates, which put the cabinet's whole weight nearest the gantry. Where the cabinet's weight comes down
beside the machine is worth a tap test too.

**MK-09's real mass.** Round 3 hung 7.14 kg on MK-09: the head and the lens. As reconstructed
([laser-optics `FIDELITY.md`](../../../cad/vendor/laser-optics/FIDELITY.md#what-the-head-plate-carries-for-350)),
MK-09 carries 10.37 kg in FT-1. Its center of gravity is 56 mm toward −x, 5 mm forward and 8 mm lower. The model puts
the extra 3.23 kg in a 60 mm box placed to shift the center by that much (`mk09=True`). With that mass:
- the design as drawn on the anchored bench gives **33.2 Hz** (33.7 at 7.14 kg), and its 24.5 and 28.4 Hz modes now
  move the spot by 0.36 and 0.34 of the motion;
- the same frame on a rigid base gives 42.9 Hz (46.5);
- welded steel on a rigid base gives 66.9 Hz (70.1), still over 60 Hz.

The bench, not the head's mass, sets the number. This answers the README's still-open item for the frame as drawn.
#362's pivoted braces are still not modeled.

**Mesh check.** The design as drawn and its frame on a rigid base were rerun on a finer mesh, 9 mm on the frame and
18 mm on the bench against 12 and 25. Modes are compared one by one:

<!-- mesh-table -->
| Run | Mesh (frame / bench, mm) | Nodes | Modes to 50 Hz (Hz, share) |
|---|---|---|---|
| g4b_rigid_bench_braces | 12 / 25 | 239142 | 32.2 (0.18), 46.5 (0.78) |
| g4b_rigid_bench_braces | 9 / 18 | 405270 | 31.4 (0.12), 47.8 (0.70) |
| g4b_anchor_braces | 12 / 25 | 258385 | 9.4 (0.03), 10.4 (0.02), 18.3 (0.18), 24.8 (0.30), 29.9 (0.26), 33.7 (0.53), 38.6 (0.61), 46.5 (0.80) |
| g4b_anchor_braces | 9 / 18 | 446869 | 9.3 (0.02), 10.4 (0.01), 18.3 (0.21), 24.7 (0.27), 29.9 (0.19), 33.7 (0.43), 38.8 (0.54), 47.1 (0.76) |

(Machine modes only; the share in brackets.)
<!-- /mesh-table -->

The frequencies agree within 2.8 % (1.2 % on the bench). The spot's share agrees within about 0.1, so the modes at
0.2–0.3 stay there. That is enough to move the design as drawn's 33.7 Hz mode across the half line, though: it reads
0.53 on the 12/25 mm mesh and 0.43 on 9/18, where the first mode past half is the next one, 38.8 Hz (0.54). So the
design as drawn has two modes in the fans' and pump's band that move the spot by about half the motion, at 33.7 and
38.6 Hz, and which of them is first past 0.5 is within the mesh's error. Before the merge the half-motion mode was the
same mode on both meshes (36.4 → 36.3 Hz). The finer bench run is the merged model's (2026-12-12); the rigid-base
pair didn't change.

**Against the forcing** (the brief's sources, each ±20 %):

| Source | Frequency | Band |
|---|---|---|
| the E3 pump's motor, 1,725 rpm | 28.75 Hz | 23–40 Hz, with the fans |
| the Noctua NF-F12 industrialPPC-24V-2000 fans at full speed | 33.3 Hz | 23–40 Hz, with the pump |
| the chiller's and the pump's 3,450 rpm motors | 57.5 Hz | 46–72 Hz, with the mains |
| the mains | 60 Hz | 46–72 Hz, with the motors |
| twice the mains (transformer and supply hum) | 120 Hz | 96–144 Hz |

The cabinet's fan, an ebm-papst 4414 F, has no speed in the repo, so it isn't placed. On the bench the 12 modes
computed reach only 70–80 Hz, so the gantry's modes near 120 Hz weren't looked for. The hum there is weak.

- **The fans' and pump's band (23–40 Hz).** In the design as drawn, the 24.8, 29.9, 33.7 and 38.6 Hz modes are all in
  it, moving the spot by 0.30, 0.26, 0.53 and 0.61 of the motion.
- **The 46–72 Hz band.** Three machine modes are in it (46.5, 59.2 and 70.9 Hz, spot 0.8–1.9). So are two modes of
  the bench and its equipment alone, 52.3 and 56.0 Hz, in which the machine moves under 20 % of the peak.

Every configuration on the bench has head-against-bed modes in at least one band.

What this means for printing depends on the forcing's amplitude, which nothing in the repo gives:
- The fans are PWM-controlled, so their speed can be set away from a measured mode.
- The pump and the chiller stand on the floor, not on the bench.

**Not modeled:**
- #362's pivoted braces (80/20 14014 pivots at the side diagonals' and back knee braces' ends). They are softer than
  the stiffened ends modeled here.
- The fiber mast and the argon stand's coupling to the bench.
- Damping and forced response.

## 4. Stiffness: the fiber mast with its reel (CalculiX)

**Model** (`ft_mast.py`). The mast, boom and drop are 30-3030 equivalent tubes meshed as C3D10, joined by spring
joints as in `ft_joints`. The reel (a 12 in. PVC ring on a 5052 disc, the spare fiber's mass spread into the ring) is
meshed solid and held to the mast by M6 patches. The foot sits on springs:
- as drawn: two brackets, each with one #10 wood screw into the maple;
- B5's plate: an M8 end screw, a bracket on each face, the plate through-bolted;
- rigid.

The wall tie holds the boom's back end at 2 kN/mm in each horizontal direction. Its yaw is held by the angle's two M6
in the boom's slot: 2 × 20 kN/mm × (18 mm)².

<!-- mast-table -->
| Case | Mesh (members / disc, mm) | Modes 1-4 (Hz) | Mode 1: where it moves most |
|---|---|---|---|
| as drawn before #409: two brackets, one #10 wood screw each, the reel on a 3 mm disc | 8 / 6 | 2.3, 2.4, 12.4, 18.5 | boom |
| on B5's 1/2 in. base plate | 8 / 6 | 5.9, 6.0, 14.6, 18.7 | boom |
| the foot rigid (the bound) | 8 / 6 | 6.1, 6.2, 14.7, 18.8 | boom |
| plate, a 30-3030 kicker from the bench top | 8 / 6 | 6.7, 12.9, 15.1, 19.2 | boom |
| plate, the mast's top tied to the wall | 8 / 6 | 14.1, 18.4, 25.0, 45.1 | drop |
| as drawn, the mast's top tied to the wall | 8 / 6 | 11.8, 17.7, 21.1, 38.4 | drop |
| plate, top tied, the drop tied to the mast | 8 / 6 | 21.5, 46.2, 50.3, 57.3 | reel |
| the same, the reel's disc 1/4 in. on four M6 | 8 / 6 | 22.4, 50.8, 54.6, 69.9 | boom |
| plate, drop tie, 1/4 in. disc, no wall tie | 8 / 6 | 6.0, 6.0, 23.6, 58.3 | boom |
| **as drawn after #409: plate, the boom's end tied to the wall (two M6: yaw held), drop tie, 1/4 in. disc** | 8 / 6 | 33.6, 42.4, 47.1, 67.2 | reel |
| **as drawn after #409: plate, the boom's end tied to the wall (two M6: yaw held), drop tie, 1/4 in. disc** | 5 / 4 | 33.5, 42.1, 46.9, 66.3 | reel |
| as drawn before #409: two brackets, one #10 wood screw each, the reel on a 3 mm disc | 5 / 4 | 2.3, 2.4, 12.3, 18.5 | boom |
| the same, the tie without yaw (one M6) | 8 / 6 | 16.1, 41.8, 46.0, 60.8 | boom |
| **the reel moved to the wall (#494): the mast as drawn after #409 without it** | 8 / 6 | 53.8, 68.2, 78.0, 117.1 | drop |
| **the reel on its own on the wall (#494): the 1/4 in. disc on four 1/4-20 at a 200 mm square, the wall rigid** | 8 / 6 | 293.7, 454.0, 454.1, 513.7 | reel |

(`ft_mast.py tables`.)
<!-- /mast-table -->

![The fixed mast's first four modes](struct-mast-fixed409-modes.png)

**What the mast's numbers say:**
- **The mast as drawn was a 2.3–2.4 Hz pendulum.** Its foot held by two wood screws can't hold a 1.1 m mast with a
  boom, a drop and a reel.
- **Each fix on its own helps a little.** The plate gives 5.9 Hz, a kicker brace 6.7 Hz and a wall tie at the mast's
  top 14.1 Hz.
- **It takes all four parts together:**
  - the base plate;
  - the boom's back end tied to the wall, with its yaw held (two M6);
  - the drop tied to the mast, which closes the frame;
  - the reel's disc at 1/4 in. on four M6 instead of 3 mm.

  With all four, the first mode is 33.6 Hz.
- **The yaw restraint is worth 17.5 Hz.** With one M6 at the tie the first mode drops to 16.1 Hz.
- **Mesh check.** 5 mm members and a 4 mm disc against 8 and 6 change the first four modes by 0.3–1.4 %.

**Against the forcing**, the mast fails on separation:
- Mode 1 (33.6 Hz, the reel flapping on the mast's side) is in the fans' and pump's band.
- Modes 3 and 4 (47.1 and 67.2 Hz) are in the 46–72 Hz band.

The consequence is small. The mast carries the process fiber to the collimator, not the beam, and the fiber from the
reel to the head is slack and compliant. A reel ringing at 34 Hz shakes the fiber's jacket, not the spot.

**The reel moved to the wall (#494, [`../../install/bench-stiffness.md`](../../install/bench-stiffness.md) §3).** Without
the reel the mast's first mode is the drop at 53.8 Hz, out of the fans' and pump's band. Its first two modes (53.8 and
68.2 Hz) sit in the 46–72 Hz band, as 47.1 and 67.2 Hz did with the reel. The reel on its own on the wall (two
Unistrut channels, four 1/4-20 at a 200 mm square) is at 294 Hz. Damping the reel in place (a sorbothane pad) wasn't
modeled: a modal model has no damping.

## 5. Stability: tip, push, sliding, earthquake and the cylinder rules

**Rules** (read 2026-12-12; sources in `ft_stability.py`):

- **IEC 61010-1:2010+A1:2016 clause 7.4.**
  - (a) A 10° tilt in any direction.
  - (b) 250 N or 20 % of the weight, whichever is less, pushed at the top, or at 2 m if the equipment is taller. This
    applies to equipment at least 1 m tall and 25 kg, or floor-standing.

  Doors and lids are tested closed; Sterling asked for them open too, so both are run. There is no "50 N or 10 %" test
  in 61010-1.
- **ASCE 7-22 chapter 13, at the Clyde Building.**
  - [USGS](https://earthquake.usgs.gov/ws/building-codes/asce7-22/calculate?latitude=40.2470&longitude=-111.6480&riskCategory=III&siteClass=Default&title=x),
    risk category III, site class default (read 2026-12-12): **Ss 1.50 g and S1 0.56 g**, so SMS 1.58 and SM1 1.16,
    and **SDS 1.05, SD1 0.77, seismic design category D**.
  - Fp = 0.4 SDS Ip Wp (Hf/Rμ)(CAR/Rpo), at least 0.3 SDS Ip Wp. At grade that is **0.315 W**.
  - CB 154 is taken to be on the ground floor, which the record suggests but doesn't say. The upper bound, Hf 3.5 and
    Rμ 1.3 as at a roof, is **0.754 W**, and is run too.
  - 13.1.4 exempts positively attached components of 400 lb or less with their center of mass 4 ft or less up. The
    loaded bench is 614 lb with its center of mass at 3.3 ft, so it must be anchored.
  - Friction may not resist seismic forces (13.4).
  - Anchors take Ω0p 2.0 and ASD (2.4.5); Simpson's ESR-2713 gives the allowable values.
- **BYU and the fire code.**
  - BYU's Laboratory and Chemical Safety Program, p. 62: each cylinder secured independently to a solid part of the
    lab.
  - BYU's chemical storage sheet: cylinders double fastened, to the wall or to a cabinet bolted to the floor.
  - IFC 2024 5303.5.3 (Utah's code from 2026-07-01): secured against falling from contact, vibration or seismic
    activity.

<!-- stability-table -->
| Item | Check | Value | Limit | Margin | Verdict |
|---|---|---|---|---:|---|
| machine on its bench | 10 deg tilt, doors closed | CoM 1005 mm high, 392 mm in from the nearest leg line | stays inside | 2.21 | **pass** |
| machine on its bench | 10 deg tilt, doors and lid open | 382 mm in | stays inside | 2.16 | **pass** |
| machine on its bench | push 250 N at 2.0 m (7.4 b), doors open, unanchored | 500 N m against 1059 N m | does not overbalance | 2.12 | **pass** |
| machine on its bench | sliding under the 250 N push, unanchored | 250 N against mu W = 831 N | does not slide (mu 0.3 (est.)) | 3.32 | **pass** |
| machine on its bench | ASCE 7 13.1.4 exemption | 622 lb, CoM 3.3 ft | <= 400 lb and <= 4 ft (so it must be anchored) | 0.64 | **not exempt** |
| machine on its bench | earthquake, unanchored: overturning | Fp 872 N (0.315 W) at 1005 mm | (1 - 0.2 SDS) W d = 858 N m (and friction may not count (13.4)) | 0.98 | **fail** |
| machine on its bench | earthquake, 4 x 3/8 in. Titen HD (2-1/2 in.) through clips on the legs | T 467 N, V 305 N an anchor | T 1868 N, V 1868 N (ESR-2713, seismic) (B7) | 3.15 | **pass** |
| machine on its bench | the same anchors if CB 154 were at roof level (Hf 3.5, Rmu 1.3) | T 1553 N, V 731 N | T 1868 N, V 1868 N (Fp 0.754 W) | 1.04 | **pass** |
| machine on its bench | the clips (B7) at the upper bound: the floor leg's bending | 61 MPa | 0.6 Fy = 149 MPa (A36, ASD) | 2.43 | **pass** |
| machine on its bench | the clip's bolt bearing on the leg's walls, upper bound | 1716 N | 13465 N (2 x 2.4 d t Fu / 2.0) | 7.84 | **pass** |
| IPG laser on the bench | 10 deg tilt | CoM 133 mm, 224 mm in | stays inside | 9.55 | **pass** |
| IPG laser on the bench | push 98 N at its top (7.4 b does not require it: < 1 m tall) | 26.1 N m against 110 N m | does not overbalance | 4.21 | **pass** |
| IPG laser on the bench | sliding under 98 N, no chocks | 98 N against 147 N | does not slide | 1.50 | **pass** |
| IPG laser on the bench | earthquake, no chocks: sliding | Fp 155 N | (1 - 0.2 SDS) mu W = 116 N (and friction may not count (13.4)) | 0.75 | **fail** |
| IPG laser on the bench | earthquake, the six chocks (B4), at the upper bound | 129 N a screw (two chocks, four screws) | E-Z Lok 400-4 pull-out 700 lb in mahogany / 4 = 778 N (lateral taken as a quarter of the published pull-out (est.)) | 6.01 | **pass** |
| fiber mast, as drawn (2 brackets, one #10 wood screw each) | 250 N push at 2 m (61010's cap; the mast is part of the bench's assembly) | screw 5430 N | withdrawal 1530 N (NDS, C_D 1.6) | 0.28 | **fail** |
| fiber mast on its base plate (B5) | the same push | bolt 1234 N | washer bearing 7563 N (Fc_perp 10.1 MPa) | 6.13 | **pass** |
| fiber mast on its base plate (B5) | the same push: the mast's bending at its foot | 148 MPa | 241 MPa (6105-T5 yield) | 1.63 | **pass** |
| fiber mast, as drawn | earthquake at the upper bound | screw 679 N | 1530 N | 2.25 | **pass** |
| argon cylinder stand, loose | 10 deg tilt | CoM 678 mm, 89 mm in | stays inside | 0.75 | **fail** |
| argon cylinder stand, loose | push 250 N at its top (floor-standing: 7.4 b applies) | 457 N m against 154 N m | does not overbalance | 0.34 | **fail** |
| argon cylinder stand, 4 x 3/8 in. Titen HD (B6) | the same push | 627 N an anchor | 2558 N (static, 2-1/2 in.) | 4.08 | **pass** |
| argon cylinder stand, 4 x 3/8 in. Titen HD (B6) | earthquake, at grade | 923 N an anchor | 1868 N (seismic, 2-1/2 in.) | 2.02 | **pass** |
| argon cylinder stand, 4 x 3/8 in. Titen HD (B6) | earthquake, upper bound, 2-1/2 in. embedment | 2410 N an anchor | 1868 N | 0.78 | **fail** |
| argon cylinder stand, 4 x 3/8 in. Titen HD (B6) | earthquake, upper bound, 3-1/4 in. embedment (specified) | 2410 N an anchor | 4092 N (THD37400H; drill the stand's 0.406 in. base holes out to 1/2 in.) | 1.70 | **pass** |
| argon cylinders | BYU: each secured independently, double fastened | as drawn: one strap each, stand loose | two restraints each, stand bolted (BYU program p. 62; BYU storage sheet) | 0.50 | **fail** |
| argon cylinders | BYU, fixed (B6) | strap + a chain each, stand anchored | two restraints each | 1.00 | **pass** |
| argon cylinders, fixed (B6) | a cylinder's strap at the upper bound | 404 N | 5062 N (Justrite's strap rating) | 12.54 | **pass** |
| control cabinet stand, as drawn before #408 and #409 (6 mm plates, no fasteners) | standing on its own | CoM x 513, plates end at x 467 | CoM over the plates (it tips forward under its own weight) | 0.66 | **fail** |
| control cabinet on its stand and table (#408 x #409: B9 plates under the uprights and the legs) | standing on its own, before bolting: 10 deg tilt, door open | CoM (565, 54), 157 mm in from the plates' hull (203 with the door shut) | stays inside (the legs' plates carry its weight forward of the uprights) | 1.29 | **pass** |
| control cabinet on its stand and table (#408 x #409: B9 plates under the uprights and the legs) | push 86 N at its top, door open, not bolted | 88 N m against 67 N m | does not overbalance (so the plates are bolted down (B9)) | 0.77 | **bolts needed** |
| control cabinet on its stand and table (#408 x #409: B9 plates under the uprights and the legs) | push 86 N at its top, door open, bolted (12 x M8) | 10 N the far bolt | M8 8.8 through the top: 22 kN proof; washer 7.4 kN | 748.26 | **pass** |
| control cabinet on its stand and table (#408 x #409: B9 plates under the uprights and the legs) | earthquake, at grade (Hf 1), door open: the far bolt | 48 N | 7.4 kN (washer on maple) | 152.94 | **pass** |
| control cabinet on its stand and table (#408 x #409: B9 plates under the uprights and the legs) | earthquake, at grade (Hf 1): each post's foot joint, the four sharing the overturning moment as cantilevers (the table's frame carries most of it as axial load, so this is an upper bound) | 33 N m | 308 N m (the left leg's joint, one side bracket; slip of the brackets' T-nuts, est.) | 9.45 | **pass** |
| control cabinet on its stand and table (#408 x #409: B9 plates under the uprights and the legs) | earthquake, upper bound (Hf 3.5, Rmu 1.3), door open: the far bolt | 144 N | 7.4 kN (washer on maple) | 51.43 | **pass** |
| control cabinet on its stand and table (#408 x #409: B9 plates under the uprights and the legs) | earthquake, upper bound (Hf 3.5, Rmu 1.3): each post's foot joint, the four sharing the overturning moment as cantilevers (the table's frame carries most of it as axial load, so this is an upper bound) | 82 N m | 308 N m (the left leg's joint, one side bracket; slip of the brackets' T-nuts, est.) | 3.76 | **pass** |

(`ft_stability.py`. The margin is capacity over demand; for a tilt, the tangent of the tipping angle over tan 10°.)
<!-- /stability-table -->

**The assembly** is 282 kg: the bench, the machine and everything on the top. Its center of mass is at (−7, 95) mm,
1,005 mm above the floor. Fp is 872 N at grade and 2,088 N at the upper bound.

**Order of work.** Bolt the four B9 plates down and build the table before the cabinet is hung. Standing on the
table unbolted, the cabinet passes the 10° tilt with its door open (1.29), but IEC 61010-1's push at its top with the
door open would tip it (0.77); bolted, the far bolt carries 10 N.

## 6. Decision 9: the braced T-slot frame, or a welded or doweled one?

Round 3 asked: "the T-slot frame needs a low front diagonal, a back diagonal, a second bracket at each brace end and
thick foot plates to reach 62 Hz, with little margin over the 60 Hz minimum. Build that and tap-test it, or go to a
welded or doweled frame?" With the base frame and the real bench in the model, that 62 Hz doesn't hold.

| Frame | Rigid base | On the anchored Global bench |
|---|---|---|
| T-slot as drawn, B10 braces | 46.5 Hz | **33.7 Hz** |
| T-slot, B10 and every base and back-post joint doubled | 50.1 Hz | 35.6 Hz |
| welded or doweled aluminum | 59.8 Hz | 49.8 Hz (3/4 in. Al plate in the top), 51.7 Hz (1 in. steel plate) |
| welded steel | **70.1 Hz** | 53.2 Hz (1 in. steel plate), 56.5 Hz (2 in.) |

(The first mode in which the spot moves on the bed by half the motion or more, with MK-09 at 7.14 kg. With its real
10.37 kg: the T-slot as drawn gives 42.9 Hz on a rigid base and 33.2 Hz on the bench, and welded steel on a rigid base
gives 66.9 Hz.)

**What the FE says.** The frame isn't the limit on this bench; the bench is. Neither welding nor doweling the aluminum
frame reaches 60 Hz on it, and a welded steel frame gets 53–57 Hz on a steel plate in the top. 60 Hz needs both a welded
steel frame and a rigid stand: a welded steel machine stand with a thick steel top, or a pedestal, in place of the
bench. That route wasn't priced here.

**Priced and modeled in #494** ([`../../install/bench-stiffness.md`](../../install/bench-stiffness.md)): a welded
steel pedestal from the slab up under the bench top, under the machine's footprint (case `pedestal` in §3's table).
On it the welded steel frame reaches **81.9 Hz** (80.9 Hz with MK-09 at 10.37 kg), welded or doweled aluminum
48.5 Hz, and the T-slot frame as drawn 41.6 Hz. So the pedestal is the rigid stand, and the frame must still be
welded steel.

**Recommendation.** Build the T-slot frame as drawn, with B10's braces, on the anchored bench for the first coupons.
That is what the schedule supports, and nothing cheaper reaches 60 Hz. On arrival:

1. Tap-test it on the bench ([`struct.md`](struct.md) 4c has the procedure), with the head mounted.
2. Run the fans and the pump with an accelerometer on the head.
3. Set the fans' PWM speeds away from the measured modes.
4. Keep the pump and the chiller off the bench.

If the tap test or the first tracks show the spot ringing, the fix that works is a welded steel frame on a rigid
stand. More brackets, welding the aluminum or a plate in the bench top don't do it.

## 7. Done and not done

**Done:**

- The bench, B1–B10 and the mast's drop tie and 1/4 in. disc are drawn in every state, listed in `parts.csv` and
  clash-checked.
- The gantry's FE on the real bench: 18 configurations, a mesh check, the forcing bands, and three runs with MK-09's
  real 10.37 kg.
- The mast's FE: 11 configurations and a mesh check.
- Stability by IEC 61010-1 7.4, ASCE 7-22 chapter 13 with USGS's values, and BYU's and the fire code's cylinder rules.
  Everything that failed as drawn is fixed and passes.
- The merge with #408 (2026-12-12): one cabinet stand, #408's table on B9 plates (§2a); its clash checks, stability,
  the cabinet's FE and all 13 of the gantry's bench runs re-run on it, with two more that bracket how the stand's
  weight comes down on the top (`g4b_anchor_braces_cab4` and `_cabpre`, §3).

**Not done:**

- **Measure on site:**
  - the wall's position behind the bench;
  - the slab's thickness, against ESR-2713's minimum member thickness for the Titen HD anchors;
  - whether CB 154 is at grade, which sets Hf.
- **Ask BYU's EHS** to confirm the anchoring and the cylinder restraint.
- **Model what is still missing:**
  - #362's pivoted braces;
  - damping and forced response, which need the forcing's amplitudes;
  - the welded steel stand, which is only bounded here by a rigid base.
- **The mast's first mode is in the fans' band.** Damping the reel or moving it to the wall is not done.
- **Rerun outputs:** `fast_track.py`'s tables and the shop-hour estimate for B2's, B5's and B9's plates (four of B9's
  now) are not regenerated. The gantry's two mode plots (`struct-fixture-g4b_anchor_braces-mode3.png` and `-mode6`)
  are from the run before the merge, and so are two of the cabinet FE's plots, which failed to render in this run
  (`cabinet/ft1_drawn_h8_20_1g.png` and `cabinet/ft1_table2_h8_20_shock_disp.png`); `cabinet.md`'s numbers are
  current.
- **Check the 30-4336's gusseted joint (B9):** its 345 N·m slip capacity is an estimate. Check it against 80/20's data.
