# A custom copper DED instead of, or alongside, the custom aluminum LPBF? (issue 469)

[Issue 469](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/469), 2026-12-16. Sterling asked:
"what if we were to try to build custom DED (targeting copper) instead of custom LPBF (targeting aluminum)? Explore
this in depth." The study was to follow the way the desktop LPBF (issue 260, PRs 266 and 294) and the autonomous
CNT growth instrument were developed ([`process/`](process/README.md)).

**Status: a one-day design study.** Nothing here has been bought, built, quoted by a person, or reviewed by BYU's
Laser Safety Officer, EHS or Facilities. Every number has a source link, comes from a model in this folder, or is
labeled an estimate. Prices over $1,000 are rounded to the nearest $500 in prose; the CSVs keep exact prices with
their URLs and read times. Edison was out of credits (HTTP 402) and the shared web-search quota ran out at about
21:14 UTC, so later sources were read directly.

## The answer

**Don't switch. Build both machines: the aluminum LPBF first, as decided, and the copper DED second. Start the
DED's slow steps now, not after the LPBF runs.**

- **Why the LPBF goes first.**
  - **It is ready.** PR 294's pick prints its first sub-size tensile bars about 6.7 working weeks after the order
    (4.7–15.1). It costs about $75,500 all-in ($85,000 with CB 154 facility work).
  - **It fits the room as it is.** It runs on the existing two-pole outlet 1PA-3,5, if Facilities confirms it is
    free, and EHS has approved the aluminum work (LPBF decisions 1 and 5, 2026-12-09).
  - **It fills the gap the lab has.** The lab has no working LPBF today: Utah's Aconity is down and BYU's M2 is
    broken (PR 294's 200 W study). The lab already uses copper DED at Utah (InssTek MX-Lab, 500 W) and at Mines
    (FormAlloy X2, 1 kW, and a CMT cobot), which is where the ONR YIP proposal plans its DED work.
- **Why the DED is not ready.**
  - **It is a one-day design.** 34 of its 75 BOM lines are still estimates, and 52 of the 82 machine parts in its
    CAD are still envelopes. Its first dense wall is about 21–22 weeks out with one student at 20 hours a week, or
    about 15 weeks with two ([`fast-track/`](fast-track/README.md)). The LPBF has had a month of design; this has
    had a day.
  - **It needs a circuit CB 154 doesn't have.** Its 1 kW laser needs a new 208 V 40 A two-pole circuit, or a panel
    on the atomizer's transformer interlocked so the two never run together ([`design/`](design/architecture.md)).
    PR 294's fast track already claims the one possibly free outlet, 1PA-3,5, for its own laser. So if both machines
    are built, the DED needs the new circuit or the interlocked panel in any case.
- **Why the DED is the better discovery machine, and so comes second rather than never.**
  - **Throughput.** In the campaign twin ([`compare/`](compare/README.md)), with the same 40 hours a week of people,
    it screens about **540 Cu-Ni-Al-Fe-Mn compositions a year against the LPBF's 33**. Each composition costs about
    **$53 against $769** in consumables and **3.5 against 28 people-hours**. The reason: one atomizer run (about
    1 kg) feeds about 15 DED pads (10–20), while every LPBF composition needs its own successful atomizer lot. The
    twin assumes the five feeders that reach the whole box. CuDED-1 is designed for three (the CAD draws two),
    which reach 3–5 % of it. Two more disc feeders cost about $6,500 at the audited listing, plus a fifth splitter
    inlet, carrier mass-flow controller and feeder channel, since the design stops at four
    ([`compare/`](compare/README.md), section 2).
  - **Powder.** In the lab's own C63000 lot, a size model fitted to the SEM particle count puts 69 % of the powder
    in the DED window (45–150 µm), against 23 % in the LPBF window ([`lab-fit/feedstock.md`](lab-fit/feedstock.md)).
  - **Funding.** Navy and other defense money fits copper DED: ONR YIP FY27 (pending), the Navy ManTech BAA,
    America Makes' DED qualification call and DLA's strategic-materials BAA (`funding/leads/`,
    [`compare/`](compare/README.md) section 6).
- **What to do this month, with no regrets.** Each of these is a drafted ping in [`pings/`](pings/README.md):
  - ask Facilities for the new circuit, and for the price of an interlocked panel on the atomizer's transformer;
  - run the Mines and Utah trial with the lab's NAB powder and a bought CuNi lot, to set the window before buying;
  - do the back-reflection study and the six CAD reconstruction children.
- **What would move the DED to first, or start it in parallel** ([`compare/`](compare/README.md), section 5):
  - the ONR YIP being funded;
  - the atomizer failing to make usable aluminum powder, with no blended feed to fall back on;
  - first-year throughput being the only goal: the twin gives 266 compositions in the first year from the order
    with the DED first, against 183 with the LPBF first;
  - the LPBF's used laser chain slipping past its 15-week top.

  A new circuit removes the DED's power blocker but doesn't change the order by itself. A pure-copper requirement
  makes the DED later and dearer (cold-wire TIG or a 2 kW laser), which strengthens LPBF first.

### The leading DED design: CuDED-1

**A 1 kW, 1,080 nm fiber laser on a coaxial 4-jet powder head, over a 300 × 300 mm ball-screw table, inside a
0.38 m³ steel Class 1 enclosure that is also the argon chamber.** Details in
[`design/architecture.md`](design/architecture.md):

| Part | What CuDED-1 uses |
|---|---|
| Laser | Raycus RFL-C1000 class, about $4,000 on eBay, read through the lab Pi |
| Head | Chinese coaxial 4-jet head, vertical as drawn; the safety study asks for a 3–6° tilt against back reflection (not yet in the BOM or CAD) |
| Powder | Two disc feeders plus a lab-built feeder that weighs its hopper, for the atomizer's 0.5 kg lots |
| Motion | 200 mm Z on the chamber roof (bellows); LinuxCNC on a Mesa 7I96S |
| Substrate | 400 °C heater |
| Gas | Flow purge at 100 L/min: 19 min to 500 ppm O₂ if well mixed, 25–40 min to NAB's 100 ppm in practice; 1.0–1.2 size-300 argon cylinders per 4-hour day |
| Cooling | Building chilled water through a brazed-plate heat exchanger at 25 °C (modeled with 60 B3-12A plates; the audit's buyable pick is a 40-plate B3-23A, not yet re-run): no chiller. A typical build takes 2.0 L/min, about 13 % of the atomizer's flow |

- **Cost:** about **$73,500 expected on the same all-in basis as the LPBF's $75,500** (the fast-track model, with
  a Class 1 laser kit at $11,000 against the BOM's $4,500, and facility work and approvals at $16,000 against $5,500).
  - The audited BOM alone is about **$25,000 low / $54,500 expected / $171,500 high** for the machine, with the first
    month of gas and powder and 10 % contingency, or $27,000 / $59,500 / $184,500 with Facilities' work
    ([`design/audit/`](design/audit/README.md)). 34 of the 75 lines were read live on 2026-12-16 and 17, partly
    through the lab Pi; 7 reuse the LPBF's reads, and 34 are still estimates.
  - The audit is not yet folded into `bom.csv`. Not carried yet, all estimates: the return photodiode
    ($500–1,500, in the $73,500), a 3–6° head tilt mount, the rack variant's cabinet and cables, and freight and
    about $4,000 of duty on the Chinese parts. Together they come to about $6,000–8,000
    ([`design/architecture.md`](design/architecture.md), section 12). The design's first pass gave $26,000 / $53,000 / $171,500
    ([`design/out/bom-totals.md`](design/out/bom-totals.md)).
  - The high end is every line at its top at once (a Western head, Powder Motion Labs feeders, Zaber stages).
- **What it prints, per the melt-pool model** ([`sim/meltpool/`](sim/meltpool/README.md)):
  - CuNi 90/10, CuNi 70/30 and NAB walls need about 0.4–0.7 kW of IR.
  - Pads on a cold plate need 1.1–1.6 kW, and 21–27 % less on a 400 °C plate. So 1 kW covers naval-alloy walls,
    and CuNi pads on a 200–400 °C plate. NAB pads need about 1.1 kW at 400 °C and 1.5 kW cold, unless the
    powder's extra absorptance holds; that is one reason to take 1.5 kW if the circuit allows (decision 3).
  - Pure-Cu walls need about 2 kW of IR at room temperature, 1–1.5 kW only with 200–400 °C preheat, or about
    0.5 kW of blue. Pure-Cu pads need 5–7 kW of IR.
- **Power** ([`design/out/power-budget.md`](design/out/power-budget.md)):
  - 1PA-3,5 carries only a 300–400 W laser with the rest of the machine.
  - 1 kW needs a new 208 V 40 A two-pole circuit (about $2,500 in the BOM and $4,000 in the fast-track model,
    both estimates), the interlocked atomizer-transformer panel (up to 2.5 kW), or the 45 kVA transformer (about
    1.9 kW). The Raycus laser's own wall draw has not been read; at its 1.5 kW sibling's ratio, the 40 A circuit
    needs the heater managed, and a Raycus on 208 V needs a buck-boost transformer to 230 V (BOM line C08).
  - The 1.5 kW lasers cost no more than the 1 kW ones, so the circuit sets the laser size, not the price.
- **CAD** ([`cad/`](cad/README.md)):
  - 82 machine parts plus a 19-part robot scene, with 0 clashes in 7 build states. Motion sweeps clear by at
    least 5 mm, and the fiber bends at 150 mm.
  - It measures 1,320 × 871 mm, is 2,142 mm tall (over the 2.0 m target) and weighs about 625 kg (estimate).
  - **A variant meets the height:** with the laser and the controls in a 24U, 19-inch rack beside the machine, the
    lower bay is 150 mm shorter and the machine is 1,992 mm tall. It has 0 clashes and a 200 mm fiber bend. The
    footprint with the rack is 2,460 × 871 mm, and the rack adds about $1,500–2,000 (estimates;
    [`cad/`](cad/README.md#8-variant-rack-the-laser-in-a-19-inch-rack-1992-mm-tall), section 8). The renders and the
    animation show the baseline.
- **Safety** ([`safety/`](safety/README.md)):
  - The direct beam and its mirror off copper stay above the eye limit for 70–118 m, so the enclosure must be
    Class 1.
  - Polished copper square to the beam can return 810–970 W toward the fiber (computed for a 400 µm core; CuDED-1's
    50 µm fiber is not yet run). So the safety study asks for a 3–6° head tilt and a return photodiode that trips
    the laser; neither is in the BOM or CAD yet.
  - Nickel fume needs 97–99.9 % capture at the source.

![CuDED-1, CadQuery model](cad/out/render-machine.png)

[![CuDED-1 printing its test wall: still from the animation](media/poster.png)](media/cuded1-assembly-run.mp4)

The text-free animation of CuDED-1 being assembled and printing its wall (108 s):
[`media/cuded1-assembly-run.mp4`](media/cuded1-assembly-run.mp4), also
[on YouTube](https://www.youtube.com/watch?v=fiUeDxkCFAE) (unlisted).

![Minimum delivered power for a fused bead by alloy and heat source](sim/meltpool/figures/min_power_summary.png)

### The fast track: the cheapest setup that makes a dense copper test wall

From the Pareto study over cost, weeks to first wall, density and risk ([`fast-track/`](fast-track/README.md) and
[`pareto/`](pareto/README.md)). Every configuration passed a safety gate that fails closed, and a power gate against
CB 154's circuits.

| Goal | Pick | Expected cost (range) | First wall | Expected density (model) | Risk |
|---|---|---|---|---|---|
| **Any dense Cu-alloy wall** (NAB or CuNi wire) | Pulsed MIG on a ball-screw XYZ kit, in a welding-curtain booth with a HEPA fume arm; needs a new 208 V 40 A circuit, or about $37,000 on the interlocked atomizer panel | about $36,000 ($15,500–80,500), of which the machine is $23,000 | 11.5 weeks (7.5–24.5); 8.0 on PR 294's basis (two students, power settled) | 99.5 % | 0.23 |
| **Dense pure-Cu wall** | AC/DC pulse TIG with cold 99.99 % Cu wire in a flow-purged argon box with a 400 °C plate (after Cranfield's TIG walls at 102 % IACS, 125–150 A, under 800 ppm O₂; one conference paper, Williams 2019) | about $40,500 ($17,500–88,500) | 15.6 weeks (10.4–30.6) | 99.5 % | 0.30 |
| **Powder-fed, prints gradients from atomizer powder** | 800 W air-cooled IR laser (price an estimate), two Chinese disc feeders, Chinese coaxial head, ball-screw kit, lab-built Class 1 argon box, 400 °C plate, on a new 208 V 40 A circuit. CuDED-1 at 1 kW is about $73,500 in the same model | about $68,000 ($37,500–148,000) | 21.3 weeks (15.0 with two students) | 99.5 % | 0.36 |

- **Fast track, no capital.** Print the first walls on Mines' CMT cobot and FormAlloy X2, or on Utah's MX-Lab, with
  the lab's atomizer powder or ERCuNiAl wire (ping 2).
- **Arc wire is the cheapest dense route, but it can't use the atomizer's powder.** That's why the
  discovery machine is the laser powder design.

### Head to head (from [`compare/README.md`](compare/README.md); every cell sourced in `compare/compare.csv`)

| | Al LPBF (PR 294's pick) | Cu DED (CuDED-1) | Favors |
|---|---|---|---|
| Capital cost, expected | $75,500 all-in; $85,000 with facility work | about $73,500 all-in with approvals and safety controls (fast-track model; its 800 W pick is $68,000); $59,500 for the audited BOM with facility work | DED on expected cost; LPBF on certainty |
| Time to first part | sub-size E8 bars at 6.7 weeks (4.7–15.1) | powder-fed dense wall at about 21 weeks (one student), 15 (two); an arc wall at 8–11.5 weeks | LPBF, about 2–3× |
| Part quality | 30 µm layers; fine features; tensile bars in the process the alloys are meant for | 1–2 mm beads; walls and pads that need machining; 99.5 % expected density | LPBF |
| Compositions a year (twin) | 33 (17–50) | 539 (428–602) | DED, about 16× |
| Consumables and people-hours a composition (twin) | $769; 28 h | $53; 3.5 h | DED |
| Atomizer feedstock | Al melts far below 1,300 °C; 15–63 µm yield is the bottleneck | 69 % of C63000 powder in 45–150 µm; NAB yes, CuNi 90/10 probably, CuNi 70/30 no (60 °C margin) | LPBF on melting, DED on yield |
| Funding | DOE Genesis (FLAIME), NRL Al-alloy BAA, NSF MRI | ONR YIP FY27 (pending), Navy ManTech, America Makes DED call, DLA strategic-materials BAA | both; more Navy money for DED |
| Safety | 400 W in a Class 1 box; Al dust; no Ni | 1–1.5 kW in a Class 1 box; copper back reflection; Ni fume | LPBF |
| Room fit | benchtop; runs on 1PA-3,5 if it is free | 1.3 × 0.9 m floor, 2.1 m tall (2.0 m with the laser in a rack beside it), 625 kg; new circuit; HEPA duct | LPBF |
| Shared if both | atomizer, argon and O₂ monitor, 1070 nm eyewear (OD at 1,080 nm for the LSO to confirm), chilled-water tie-in, glovebox, UR12e powder moves, controls and safety patterns, the LSO program, people | | both |

## What each part of the study found

| Folder | Question | Answer in one line |
|---|---|---|
| [`process/`](process/README.md) | How were the LPBF and the CNT instrument developed? | ask → full design → cheapest machine that works → parallel children owning one subsystem each → integration that re-runs every check |
| [`survey/`](survey/systems.md) | What has printed copper by DED, at what price, and what failed? | 67 published records. About 2 kW of IR covers every target alloy. The laser is now the cheap part. Failures (back reflection, hot nozzle tips, 36 % powder capture, heat build-up, z drift) are known and cheap to design out |
| [`survey/physics.md`](survey/physics.md) | Why is copper hard? | Polished Cu absorbs 2.7 % at IR, 41 % green and 46 % blue. Molten Cu absorbs about 15 % at IR and powder 27–32 %. Aluminum absorbs 5–8 % at all three, so short wavelengths help copper only |
| [`routes/`](routes/README.md) | Laser powder, laser wire, arc wire or something else? | **Pure Cu:** TIG in an argon tent (102 % IACS), then blue, then 2 kW IR. **Naval alloys:** CMT or MIG, then 1 kW IR powder. **Graded libraries:** IR laser powder with two or more feeders. **Cheapest wall:** Mines' CMT cobot |
| [`lab-fit/`](lab-fit/) | Alloy discovery, the atomizer, the robots | Discovery: 15 compositions per kg of atomizer charge (24 per kg of powder) and 32 a day on DED pads, against 2 per kg of charge on LPBF. Five feedstocks span the whole Cu-Ni-Al-Fe-Mn box. Don't feed elemental Ni. **The UR12e on the MiR250 should carry powder, not the head** (4–26 mm docking error at the nozzle) |
| [`design/`](design/architecture.md) | What would we build, and does CB 154 power and cool it? | CuDED-1 (above). Power is the first decision. Building chilled water through a plate exchanger is enough if the supply is near 7 °C with 2–4 L/min to spare (both unconfirmed) |
| [`cad/`](cad/README.md) | Does it fit? | Yes, with 0 clashes and every motion sweep clear. The baseline is 2,142 mm tall against 2.0 m; a variant with the laser and controls in a 19-inch rack beside it is 1,992 mm, with 0 clashes. Fidelity of the 82 machine parts: 3 B, 52 D, 27 made (the robot scene adds 9 B, 6 D) |
| [`sim/meltpool/`](sim/meltpool/README.md) | What power does each alloy need, by wavelength? | See the figure above. The fast analytic model is within −20 % to +13 % of the transient 3D model. Published IR walls ran at about 44–76 % of the model's liquid-pool power, so the IR numbers are conservative |
| [`sim/stream-gas/`](sim/stream-gas/README.md) | Where does the powder go, and is a gas shroud enough? | The 4-jet head's powder waist is about 2.6 mm wide whatever the carrier flow. A 2 mm pool catches at most 68 % at the focus (a geometric bound; measured capture in the literature is 25 % or less) and 34–40 % at ±2 mm of standoff error. In open air the pool sees 1,900–53,000 ppm O₂, so keep the purged chamber (9–130 ppm at 500 ppm, a floor). It purges to 500 ppm in 19 min at 100 L/min if well mixed; allow 25–40 min to 100 ppm |
| [`sim/wall/`](sim/wall/README.md) | How hot and how bent does a small wall get? | A 60 × 40 mm NAB or CuNi wall reaches 480–690 °C at the top by layer 80, with no steady state. It bows 0.06–0.11 mm (NAB up to 0.17 mm in the sensitivities) on a plate that floats on the heater, and 0.11–0.34 mm if clamped hot, so let the plate float. A pure-Cu wall on a cold plate stays below 200 °C for 63 layers, outside the 1.5 kW IR window |
| [`sim/cluster/`](sim/cluster/README.md) | What is too big for the runner? | 26 ORC runs, about 2,400 core-hours (1,060 for priority 1): O₂ at the pool, powder stream, melt pool and a 3D wall. Specified and partly smoke-tested (laserbeamFoam and the Slurm scripts untested); none submitted |
| [`safety/`](safety/README.md) | What makes each route safe in CB 154? | Class 1 for any laser; back-reflection protection; Ni fume capture; argon O₂ monitor. Controls cost $21,000–83,500 for an IR laser gantry, including facility work |
| [`fast-track/`](fast-track/README.md), [`pareto/`](pareto/README.md) | Cheapest dense copper wall; per-subsystem options | the table above |
| [`compare/`](compare/README.md) | Which first? | the answer above; campaign twin in `compare/twin.py` |
| [`media/`](media/README.md) | Show it | A 108 s text-free animation of CuDED-1 being assembled and printing a 40 mm wall: [`cuded1-assembly-run.mp4`](media/cuded1-assembly-run.mp4), also [on YouTube](https://www.youtube.com/watch?v=fiUeDxkCFAE) (unlisted) |
| [`pings/`](pings/README.md) | What next? | 12 drafted children (not posted): facility check, Mines/Utah trial, back reflection, six CAD reconstructions, subsystem Pareto, fast-track build plan, narrated video |
| [`decisions.md`](decisions.md) | What must Sterling decide? | the open decisions in one list |
| [`requirements.csv`](requirements.csv) | Was everything asked for done? | 43 requirements from the request, each with its status and where it is answered |
| [`edison/`](edison/README.md) | Edison | five queries written; all returned 402 (no credits); kept for a later run |

## How to re-run

```bash
python custom-ded/check_all.py            # lints (US spelling, prose prices, contacts) and the quick model checks
python custom-ded/check_all.py --heavy    # also the CAD sweeps of the baseline and the rack variant (about 2 minutes more)
```

Each folder's README gives its own commands and run times. Python 3.12 with `numpy scipy matplotlib pandas cadquery
trimesh manifold3d python-fcl pyvista pyamg` was used.
