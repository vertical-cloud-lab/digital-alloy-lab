# What the lab already owns that the desktop LPBF knee BOM would buy (issue 435)

Searched 2026-12-14. Rows and links are in `inventory.csv` (53 rows: 25 owned, 3 ordered, 25 not found). "Owned" needs
a photo, an arrival note, a count or a delivered order; plans, quotes and wish lists count as not found.

## Owned, and it saves money on the knee BOM
- **S3, Class D extinguisher: $920 saved.** An Amerex B570 was ME-ordered 2026-01-28, arrived the next day and went
  down to CB 154 on 2026-02-04 (DAL 126); its wall mount is still open. NFPA 10's 75 ft travel distance covers the
  room. `fast-track/day0/safety-equipment.md` §3.4 still says "Unknown, no record seen": update it.
- **S20, explosion-proof vacuum: $0 if its nameplate lists Group E and Nilfisk approves AlSi10Mg.** A Nilfisk CFM
  118EXP bought used at auction, arrived 2026-04-01 (DAL 128, 139), with a conductive hose, wands, HEPA and main
  filters fitted by June (byu-vcl PR 80). S20 and `safety-equipment.md` call it "the room's air-powered vacuum", but
  it is the electric Nilfisk ("Forgot we got the Nilfisk and not the Prestivac"); the air line was requested before
  anyone noticed it needs none. Nilfisk's spec sheet reads Class II Groups "E \*, F, and G", where "\* Collection of
  commercial alloys is subject to individual approval by our application engineer". So read the nameplate and get that
  approval in writing before counting it at $0.
- **MK-17b, MK-18a: the lab's Bambu H2D** (plus two A1 minis), already priced at $0 in the BOM.

## Owned, counted at $0 only after a check (`owned=checked`)
- G1: a second "very nice" regulator on the shelf is of unknown make (maybe the borrowed unit or an Amazon return).
  It counts if it is a CGA-580 flowmeter regulator to at least 70 scfh; otherwise G1 is bought ($334).
- S13/S14: two full-face P3 masks, both in atomizer use. Full-face P3 exceeds the half mask S13 calls for, so they
  count if each LPBF operator is fit-tested on one and the label shows NIOSH P100; otherwise S13 and S14 are
  bought ($131).

## Owned, but off-spec or tied to the atomizer (keep the BOM line)
- G1/G1b: the atomizer's Harris two-stage CGA-580 regulator, on it since late November, with no rotameter.
- G2/G2b: 5N argon cylinders in the room serve the atomizer. The College industrial hygienist ruled (DAL 143,
  2026-10-10) that no O2 monitor is needed with **at most two cylinders, not manifolded**. G2b's manifold, or a third
  cylinder, breaks that, so clear it with EHS before counting S4/S23 at $0.
- S15: two ESD coats, not flame-resistant. S17: wrist straps and mats, not a bonding cable. S16: boxes of gloves. S24:
  two pairs of leather heat gloves, rating not stated.
- S19: a 1.5 kg bottle of Class D powder (S19 wants a 50 lb pail), a plain broom and pan, and steel pails. S21: cabinets
  and glass jars, no double-wall sealed cabinet.
- L10w: the atomizer's heat exchanger is part of its safety system, so the cooling study (PR 417) tees building water
  upstream and still needs the loop parts. B1: a black work table with 12 outlets and an atomizer workbench are in
  CB 154 (size and leveling not recorded). C2: several Pi 5s, all in use, none recorded as spare.

## Ambiguous or on order
- Ordered, not yet arrived at the 2026-12-01 count: the Klein MM420 multimeter and the DeWalt drill with its bit sets.
  A brass/nylon/stainless wire-brush set is also ordered (it only partly fits S18).
- S22/CYLW: the R4939 renovation included cylinder racks; nothing confirms they're in or have free places ("ordered").
- AlSi10Mg powder: the 2026-12-04 count says about 250 g, while a draft EHS letter says about 2 kg.
- `pareto/safety/README.md` lists SAF-GLOVEBOX-LAB as "have", but no glovebox was bought (DAL 130 ends at a Terra
  Series 100 pick on 2026-09-27). It should be "not found". C1's "lab spare PC" at $0 is an assumption, not a record.

## Not found (buy as priced)
S2 laser eyewear (only general safety glasses), S4, S23, G4, G5, G6, GB1, S18, S26, S27, S28, C1, C3, C4, C5b, C6, E1,
S1, S5, and L1, L3, L4, L5b, L9. No Zaber or Thorlabs stages, extrusion, plate or rails. No oscilloscope, microscope,
laser power meter, thermal camera or lab-owned machine tool; the EB 117 and CTB shops (Haas VF-4, lathes, bandsaw)
belong to BYU, not the lab.

## Where I searched
- byu-vcl `docs/mit-htmaa/inventory/` (all four files) at `dac6b5f`.
- DAL issues 126, 127, 128, 130, 131, 133, 139, 142, 143, 147, 157, 163, 234, 267, 309 and 435. The vacuum issues 128
  and 139 are both in DAL; byu-vcl's 128 and 139 are unrelated. Also the atomizer inventory seed on PR 327 (`558a49e`).
- byu-vcl issues 15, 18, 31, 41, 164, 288 (and its `docs/lab-punch-list.md` at `00ca2f1`), 309 and 378; PR 80; PRs 323
  and 502 (`docs/lab-supplies.md` and `supplies/seed-2026-12-03.json` at `21702ec`).
- DAL files at `327071d`: `fast-track/day0/cb154-facility.md` and `safety-equipment.md`, `fast-track/cooling/README.md`,
  `pareto/safety/README.md` and `reads/gas_powder.csv`, `pareto/controls/README.md`, `pareto/requirements/`,
  `robot-shop-equipment.csv` and the knee BOM; `docs/requirements/atomizer.md` (PR 402, `ceec512b`).
- Issue and PR search in both repos for: safety glasses, eyewear, laser goggles, O2 or oxygen monitor and sensor,
  oscilloscope, microscope, power meter, thermal camera, FLIR, Zaber, Thorlabs, 80/20, chiller, glove bag, AtmosBag,
  first aid, eyewash, lockout, spill kit, Met-L-X, flammable cabinet, respirator, lab coat, grounding bonding,
  non-sparking, multimeter, Mean Well, E-stop, safety relay, workbench, OptiPlex, galvo, beam dump, X1C, P1S, Prusa,
  Formlabs, Carvera, lathe, band saw, drill press, welder, Shapeoko, Mastrex (MX120 purchase on hold, DAL 133).
- Not opened: DAL 309's Google sheet (PR 327's seed has its Atomizer tab only), private repos, other branches.
