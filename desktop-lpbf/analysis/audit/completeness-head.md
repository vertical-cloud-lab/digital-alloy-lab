# Completeness audit: every part in the model against the BOM (2026-11-22)

For [PR #266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266) (issue #260), in answer to Sterling's
question: "Have you been thorough in terms of both mechanical and electrical components? And optical of course".
This note covers the mechanical and whole-machine side. The electrical design and the optics audit are separate notes.
Nothing here has been built, quoted by a shop or reviewed by BYU's LSO or EHS.

## 2026-12-09: Sterling's answers to `decisions.md`

**Today's total (2026-12-16): $123,548 – $196,280** in 71 lines, after D8 and the guard door's eight carriage wheels and two stiffener tubes (+$49–59 on 2026-12-16, [`guard-door/README.md`](guard-door/README.md); it was $123,499 – $196,221 after D8, and it was $117,629 – $197,013 before D8's no-PRC swaps, its window and B3's zero-point pins and posts). Four lines are options at qty 0 and outside the total:
T5 (monitoring steps 7–8) and, new, P3 (the robotic powder station of `modules.md` §3.1, about $100,000–200,000), P4
(the powder lot checks of `powder-spec.md` §8, the lab's) and T6 (the closed-loop control hardware of
`monitoring/closed-loop.md` §3, $1,500–18,000). The tables under "Counts by status" are generated from today's
model and today's `bom.csv`.

- **Later still on 2026-12-09, the tensile-bar modules** (`decisions.md` item 4: B3 and the M50C drawn into the model, with
  the frame 140 mm taller): +$9,490 at the low end and +$17,813 at the high end, on A2, B1, R2 (new), H1, S9, L7, B2, X1,
  A1, FX, F5, R1 and M3 (`README.md` §6 lists each; every added amount is an estimate except L7's window and FX). Before
  that the total was $108,138 – $179,200 in 70 lines. **Counts:** 323 audited parts (318): 128 priced, 4 unpriced, 76
  generic, 104 custom, 2 missing, 8 inconsistent and 1 excluded. Every new part maps to a line: the KR2602A-0160 to M3, the
  port insert to B1 and its cord to B2, the zero-point valve's bracket to B4, the second module-present sensor to A1, the
  Ø100 window to L7 and its slide to A2, the window flange and ring to G1, and the screws and inserts to FX. The first run
  found two parts no line named, the window's new 2-043 ring (G8) and the port screws (B2): `seal-parts.csv` now lists the
  2-043 (part number not looked up, so one more unpriced) and the 2-044 in place of the 2-031 and 2-036, and B2 names the
  screws, which FX prices. The 2 missing parts are the same as before. With the monitoring hardware: 373 parts (368), 165
  priced, 6 unpriced, 74 generic, 117 custom, 2 missing, 8 inconsistent, 1 excluded.
- **Later on 2026-12-09, the second set of answers** (`decisions.md`): L1 +$19,700 at the low end, since no PRC-made laser,
  new or used, goes on the funds (item 3), so both ends are IPG's quote; and P4 new at qty 0. No part of the model changed,
  so the counts below stand. Before that the total was $88,438 – $179,200 in 68 lines.
- **How the total got there** from $88,256 – $177,860 on 2026-12-06: T4 −$263 at the low end and +$287 at the high end
  (`monitoring-bom.csv` M3-02, the layer light, is the white LED drawn behind the back-wall window, $250–800, in place of
  the $513 LC300-WHI bar); M6 −$20–60 and E5 −$108 at the high end (the in-chamber LED bar and its feedthrough are gone);
  G4 +$150–450 (the upper slot's throttling valve with face-seal ends, and the face-seal glands on the riser's two stubs);
  FX +$11.17 (regenerated: 28 part numbers, 301 pieces, $327.48); X1 +$304–760 (machining.md's chain re-run on today's
  model: 185.3 h, was 177.7). Everything added is an estimate without a quote.
- **Counts.** The default model now carries the monitoring ports (item 16) and the upper slot (item 8): 318 audited parts
  (288 on 2026-12-06): 129 priced, 3 unpriced, 73 generic, 102 custom, 2 missing, 8 inconsistent and 1 excluded. Every new part maps to a line: the ports' windows, clamps, purge and blank, and the layer light, to
  their `monitoring-bom.csv` rows inside T4; the upper slot's plenum and riser stubs to G1, its O-ring to G8, its valve to
  G4, and their screws, inserts and dowels to FX. The 2 missing parts are the same as before; the inconsistent ones drop
  from 9 to 8, because the blower's label now says 240 L/min, as G4 does. With the monitoring hardware on: 368 parts (361),
  166 priced, 5 unpriced, 71 generic, 115 custom, 2 missing, 8 inconsistent, 1 excluded.

## 2026-12-06: the overflow bin and the brush cartridge

**Total on 2026-12-06: $88,256 – $177,860** in 67 lines. One line, T5 (monitoring steps 7–8), is an option at
qty 0 and is outside the total. The tables under "Counts by status" are generated from today's model and today's
`bom.csv`.

- **How the total got here** from $87,370 – $174,707 in 66 lines on 2026-12-05
  ([`powder-recovery.md`](powder-recovery.md)): M4 +$274–931 (the overflow bin for two alloys, its two cam shafts with
  lobes and cranks, four brackets and a front support in; the jar's fetched parts and its tube out); M5 +$160–460 (a
  brush cartridge for each of two alloys); G7 −$58 (the KF-40 clamp, its centering ring and the toggle clamp); and a new line, P2, the powder
  transfer kit of `modules.md` §3.1, at $510–1,820. Everything added is an estimate without a quote. FX follows the
  regenerated fastener list: 27 part numbers, 295 pieces, still $316.31.
- **Counts.** The default model has 288 audited parts (it had 280): 123 priced, 3 unpriced, 57 generic, 93 custom,
  2 missing and 9 inconsistent, and 1 excluded. Eleven parts went (the funnel block, its O-ring, the port, the jar, the
  toggle clamp, the jar's grip fin, its sensor and bracket under their old names, and three fastener groups) and nineteen
  came (the bin, its O-ring, two shafts' worth of lobes, cranks, grips and retaining rings, four brackets, the front
  support, the grip fin, the sensor and its bracket under their new names, and four fastener groups). Every new part maps
  to a line: M4, A1 or FX. The 2 missing and the 9 inconsistent are the same parts as on 2026-12-05. With the monitoring
  hardware on: 361 parts (353), 163 priced, 5 unpriced, 69 generic, 112 custom, 2 missing, 9 inconsistent, 1 excluded.
- **Not in the audit:** the brush cartridge is drawn only with `LPBF_BRUSH=1`, and the audit's model is the default one,
  with the blade cartridge. Its holder, strips, bristles and four M3 screws are in M5's estimate.

## 2026-12-05: re-run with PR 281's monitoring merged

**Total on 2026-12-05: $87,370 – $174,707** in 66 lines. One line, T5 (monitoring steps 7–8), is an option at
qty 0 and is outside the total. The tables under "Counts by status" are generated from today's model and today's
`bom.csv`. The "Short answer" further down is the audit as it ended on 2026-11-22 and was not rewritten.

- **How the total got here.** $70,478 – $154,119 on 2026-11-22 (62 lines). $76,339 – $161,155 on 2026-11-25, after
  round 6's zero-point clamps (64 lines). $85,843 – $174,142 with PR 281's lines: T4, the monitoring steps 0–6, at
  $9,881 – $13,365, and T2 down by $377.52 (the notch filter out, a beam trap in). $87,290 – $174,507 after three
  corrections: L4 counts the shutter and the dump, M6 hands its lens and second light to T4, and FX follows the
  regenerated fastener list (README §6). $87,370 – $174,707 today, with the door's balance springs and friction pack on G1
  (+$80–200, estimates; decisions.md item 11).
- **One BOM.** [`analysis/audit/bom_reconcile.py`](analysis/audit/bom_reconcile.py) checks the four lists that roll up
  into `bom.csv` (fasteners, monitoring, electrical, optics) against their lines, and every note that quotes the
  total. Its report is [`analysis/out/audit/bom-reconcile.md`](analysis/out/audit/bom-reconcile.md).
- **The default model's counts did not move:** 125 priced, 3 unpriced, 50 generic, 82 custom, 2 missing and
  9 inconsistent, of 272. The merge added no part to the default model. It moved the PB2 box and its screws by 12 mm.
- **With the monitoring hardware on** (`LPBF_MONITORING=1`): 341 parts. The monitoring parts carry their row in
  [`monitoring-bom.csv`](monitoring-bom.csv) as their tag (M0-03, M7-01 and so on), which is not a `bom.csv` line, so
  the first run today counted 70 of them as missing. The audit now maps such a tag to T4 (steps 0–6) or T5 (steps
  7–8) and takes the part's status from its row. Of the 71 parts the switch adds, 45 map to T4, 24 to T5, one is a
  liner (A2) and one is the photodiode T2 already had. The counts are then 165 priced, 5 unpriced, 59 generic,
  100 custom, 2 missing and 9 inconsistent
  ([`model_vs_bom_monitoring.csv`](analysis/out/audit/model_vs_bom_monitoring.csv)). The two missing are the same two as
  in the default model. The bulkhead's plugs and cables had no tag; they now carry M0-B7.
- **Still open.** The 9 inconsistent parts and the 2 missing ones (the scan PC and the recoater sensor posts) are as
  round 6 left them. T4 and T5 show "none" under "bom.csv lines and the model" because that table is the default
  model's.

To re-run:

```bash
python desktop-lpbf/analysis/mass_budget.py
python desktop-lpbf/analysis/audit/completeness.py --dump-tags .
python desktop-lpbf/analysis/audit/completeness.py --tag bomonly
python desktop-lpbf/analysis/audit/completeness.py desktop-lpbf/electrical-bom.csv desktop-lpbf/optics-bom.csv desktop-lpbf/monitoring-bom.csv
LPBF_MONITORING=1 python desktop-lpbf/analysis/audit/completeness.py --tags desktop-lpbf/analysis/out/audit/model_tags_monitoring.json --dump-tags .
python desktop-lpbf/analysis/audit/completeness.py --tags desktop-lpbf/analysis/out/audit/model_tags_monitoring.json --tag monitoring desktop-lpbf/electrical-bom.csv desktop-lpbf/optics-bom.csv desktop-lpbf/monitoring-bom.csv
python desktop-lpbf/analysis/audit/bom_reconcile.py
```

## Round 6 (2026-11-25): stale names, and the model's own part list

The audit was re-run on the merged round-6 model (4e95878, with the zero-point clamps, the refined pump and HEPA housing). The counts table
below is generated; the "Short answer" and the gap list after it are from 2026-11-22 and were not rewritten.
- **The part list is now the model's own.** The audit read its parts from `analysis/out/mass.json`, which lags behind renamed and
  new parts until `mass_budget.py` is re-run. It now takes them from the model's tags, re-dumped from the current model
  (`model_tags.json`, 276 parts; the VLM tray is context and is skipped), with mass and material from `mass.json` where the
  name matches. That is **272 parts, against 223 on 2026-11-22**: rounds 4 to 6 drew the electrical parts (power boxes, sensors,
  E-stops, the Pirani gauge), the six liners, the coaxial monitor's optics, the calibration fixtures and more.
- **Stale names.** Round 5 replaced the rod end's hermetic connector and its O-ring with seven Solid Sealing weld-ins, and dropped
  the thermal cutoff. The audit still mapped the connector, its O-ring and the cutoff, and its B1 entry took the weld-ins as a
  machined part. They now map to H1 as bought parts, priced in `electrical-bom.csv` E6-01..03. They show as **inconsistent**
  only because bom.csv H1's spec column still says "potted cable exit"; its candidate column lists the weld-ins.
- **Overflow jar.** Round 5 renamed the jar, its port and its clamp, so three entries matched nothing. They are fixed: the port
  (5786N25 stub) and the MKS 100318805 toggle clamp are priced, and the jar (a KF-40 flange welded into a 316L cup, 2.5 in. since round 6) is custom.
- **Window and cover slide** (the optics worker's merge): drawn as Edmund 38-990 (Ø50.8 × 9.53 mm, L7) and 36-299 (Ø50 × 2 mm, A2),
  and both are now priced. The window was "generic", and the slide was matched to a part number the model no longer uses.
- **Counts now:** 125 priced, 3 unpriced, 50 generic, 82 custom, 2 missing from the BOM and 9 inconsistent, of 272 (on bbdf626 before
  the merge: 264 parts, 46 generic, 78 custom). The two missing parts are the scan PC (as before) and round 5's recoater sensor posts (tagged E3, which doesn't list them). The zero-point modules map to B3 (priced in robot-tooling.csv RA10); their pins, valve and air line are generic.
- **Not done.** The 2026-11-22 short answer counted 26 generic parts; most of the 24 new ones are round 5's electrical parts (and round 6's zero-point pins, valve and air line), which
  have no entries in the audit's map (their part numbers are in `electrical-bom.csv`). The automation parts' tags (RA1-RA7) are
  robot-tooling lines, not bom.csv lines.

## Short answer (2026-11-22)

**Before this audit, no.** The model's part list (`analysis/out/mass.json`, 223 parts) was checked part by part
against `bom.csv` and the part-number lists. At the start of the audit (bom.csv as committed in `cc1e0a1`):
- **87** parts were real parts with a vendor price and **26** were custom parts costed in a BOM line;
- **71** parts were in no bom.csv line at all, and **29** contradicted their BOM line;
- the BOM still described the tall model's welded box, 30 mm T-slot cabinet and ball-screw piston (G1, S9, M3), and
  the model tagged parts with lines that did not exist (D1, F3, F4, F5).

**Now**, with the electrical and optics workers' rows merged into bom.csv (07:02 UTC): 117 priced, 4 real but unpriced,
26 generic, 65 custom, **1 missing** and **9 inconsistent**. The BOM total goes from **$39,440 – $112,978** to
**$70,478 – $154,119**. $7,708 – $20,770 of the rise is line X1, the machining no line costed before; without X1 the
total is $62,770 – $133,349. Before the merge, this audit's own changes alone gave $58,132 – $144,632.

## How it was checked

[`analysis/audit/completeness.py`](analysis/audit/completeness.py) reads:
- the part list: since 2026-11-25 the model's own (its tags, below), with mass and material from `analysis/out/mass.json`;
- each part's own BOM tag and part number (`bom`, `mcm` in `cad/lpbf_low.py`), dumped to
  [`analysis/out/audit/model_tags.json`](analysis/out/audit/model_tags.json) from the current model (re-dumped 2026-11-25 on bbdf626 plus the door-hinge change; before: a snapshot of `97882b9`, the 12U-rack model).

It maps every part to a bom.csv line and to rows of `mcmaster-parts.csv`, `fasteners.csv`, `seal-parts.csv`,
`vendor-parts.csv`, `safety-parts.csv`, `robot-tooling.csv`, `assembly-tooling.csv`, `options-*.csv`,
`plate-materials.csv`, `vendor-lookups.csv` and this audit's [`analysis/audit/audit-prices.csv`](analysis/audit/audit-prices.csv).
- **By part number** where the name or tag has one (McMaster `\d{4,5}[A-Z]\d{1,4}`, AS568 dash numbers `2-xxx`, vendor
  part numbers).
- **By an explicit table** in the script for the rest. Each entry names the line and a keyword that the line's text must
  contain, so a stale line fails the check.
- **Model-vs-BOM rules** flag a part as inconsistent when the model and its line (or another analysis) disagree.
- **Custom parts** come from `analysis/out/machining/hours.csv` (48 machined parts) and the sheet parts of
  `cad/render_build.kind()`.

Any CSV named on the command line is read as an extra purchase list. That is how `electrical-bom.csv` and
`optics-bom.csv` are folded in when they exist. Re-run:

```bash
python desktop-lpbf/analysis/audit/completeness.py --bom desktop-lpbf/analysis/out/audit/bom_before.csv --no-audit-prices --tag before
python desktop-lpbf/analysis/audit/completeness.py --tag bomonly                 # bom.csv and the repo's part lists only
python desktop-lpbf/analysis/audit/completeness.py desktop-lpbf/electrical-bom.csv desktop-lpbf/optics-bom.csv   # writes this note
python desktop-lpbf/analysis/audit/completeness.py --dump-tags SNAPSHOT_REPO     # re-dump the model's tags (CadQuery, ~25 s)
```

## The gaps that matter most

1. **No gas-tight recirculation blower exists in the BOM (G4).**
   - The CFD needs 140-200 L/min at 1.5-3 kPa through a sealed loop (`gas-flow.md`).
   - G4 is still a $300-1,500 estimate. The model's envelope is labelled ~100 L/min, which is the pre-CFD figure.
   - This is the one purchase the gas loop cannot work without.
2. **Machining was not costed.** Of the 249.5 h in `hours.csv`, 177.7 h belonged to parts that no line costed: the
   chamber group, base plates, optics bridge, recoater and Z parts, and the robot hardware.
   - X1 now carries them, plus 15-30 h for the sheet parts, at an **assumed** $40-100/h. No shop has quoted.
   - The build modules, metering base, blade holder and reservoir lids are left out of X1: their lines already carry
     machining.
3. **The vacuum pump changes price class.**
   - The model draws a 26 kg dry scroll. G2 had priced the $587.53 McMaster 4396K21 rotary-vane pump.
   - G2 is now an Edwards nXDS6i ($5,977.85, Marshall Scientific; 26.2 kg, 0.02 mbar) or an Agilent IDP-3 ($3,979 list,
     search snippet).
   - `analysis/out/tray/tray_budget.md` still uses the 4396K21's 7 A at 115 V.
4. **Three decisions are still open in the model.**
   - **Cooling:** chilled-water lines run to a laser that IPG quotes as air-cooled (`heat.md` says decide first).
   - **UPS:** the model draws an Eaton 5PX1500RTG2 ($1,137.99) but the tray budget sizes a Vertiv GXT5LI-1500
     ($2,706.99). D2 lists both.
   - **Rack:** the model's rack is now 12U and 560 mm tall, for the electrical design's 4U drawer (the XS26 safety
     controller stands 129 mm off its rail). No 12U rack that low was priced: McMaster's 7648K62 cabinet is 10U
     ($609.03), its next size is 30 in. tall and its open racks start at 24U. S9 carries a $250-650 estimate.
5. **Optics (merged from `optics-bom.csv`):**
   - L6 is now the Thorlabs FTH160-1064 the model uses (it said f = 254 mm).
   - L3 now asks IPG for a ~3.2 mm beam: the 5 mm collimator the model still draws gives ~48 µm at f = 160 mm, not 75 µm.
     IPG's 2.5 mm collimator (~96 µm) is the fallback. Not priced.
   - The camera window becomes a plain window with a Thorlabs FESH0950 filter (M6), and the main window an Edmund 38-990
     (Ø50.8 × 9.53 mm, against 8 mm drawn).
6. **Electrical (merged from `analysis/out/electrical/bom_proposed_rows.csv`):**
   - No 2U scan/laser PC is chosen (C1 is the RTC6 card): the one part still in no line.
   - C6 is now the 4U drawer the model draws. The model still tags the UPS C6.
   - A1's load cell is 3 kg; the model's label says 2 kg.
7. **Vacuum feedthroughs and connectors have no price.**
   - The two Ferrotec magnetic-fluid feedthroughs (SFL-006-NN on the recoater, SSL-005-NN on the roller) have no
     published price. They are estimated at $500-1,500 and $400-1,000, against Rigaku's $921.57 alternative.
   - The rod end's LEMO 1B connector, which failed the seal spec, and the thermal cutoff are gone since 2026-11-23: the rod end is a
     316L block with seven Solid Sealing weld-ins (3 × FA11631, 3 × FA11632, 1 × FA10443; $356 per module, priced in
     `electrical-bom.csv` E6-01..03, H1). See the 2026-11-25 note above for what that changed here.
8. **Chamber stock.** McMaster sells no 6061 plate thicker than 4 in. Midwest Steel & Aluminum cuts the 5-1/2 x 9.5 x
   15 in. 6061-T651 frame blank for $590.89 (read 2026-11-22), so G1 now names a distributor for it.
9. **Small parts with no catalogue match:**
   - the drawer's quarter-turn latches (`seals.md`);
   - a 316 SS 0.5 psi relief with an FKM seat (McMaster's stainless reliefs start at 25 psi);
   - an SAE-4 adapter for the 3861N11 transmitter;
   - KF-25 adapters for the HEPA housing's 1/2 NPSC ports and for the blower;
   - two shaft couplings, Dowty-type bonded washers and 1 mm FKM sheet;
   - the CombiTac tray half (no public price; D1 estimates $1,500-5,000).
10. **Smaller fit notes:**
    - The optics posts are drawn 60 × 60 × 5 mm. McMaster's nearest is 2-1/2 × 1/4 in. (6546K31).
    - THK's KR26 rail is nominally 26 mm wide, against the 46 × 28 mm Z envelope.
    - The SMC door actuator weighs 0.60 kg, against the 0.3 kg the model assumes.
    - The hinge is labelled 1151A87 but drawn as custom knuckles, and the HSS blade still carries the 18-8 shim's
      part number (9011K104) in the model.
    - H1's 2317K275 shim is 0.13 mm thick, against the 0.3 mm shields the model draws.

## What changed in bom.csv

- **Rewritten for the low-profile model:**
  - G1 chamber: through-frame stock, floor, lid and door blanks, latches;
  - G2 dry scroll pump;
  - G7 Pirani, 316 relief and SAE-4 adapters; G8 seals from `seal-parts.csv`; G9 Vaisala DMT143;
  - M1 Ferrotec feedthrough; M2 ClearPath part number; M3 THK KR26 Z actuator; M4 roller feedthrough and overflow jar;
    M5 HSS blank; M6 Pi HQ camera (the lens is left to the optics audit, `optics-bom.csv` O20);
  - S9 rack, 20 mm guard frame and sliding door;
  - S7 the fixed Macurco OX-6 room O2 monitor that `safety-parts.csv` SP1 asks for, in place of the portable 18995T81;
  - G4 a note only: still no gas-tight blower;
  - B2 wipers and bore seals; R1 the KF-16 blank (estimate).
- **Added:** F3 levelling mounts, F4 MIC-6 base plates, F5 optics bridge, H3 module fan (`heat.md`), A3 pneumatics,
  D1 dock and umbilicals, D2 UPS, X1 machining.
- **Merged from the electrical design:** C1, C3, C4, C5, C6, S1, S2, S3, S4, H1, H2, A1 and A3, and new lines E1-E5
  (E5 is optional: $0 at the low end).
- **Merged from the optics audit:** L6, L7, A2 (AR-coated slides), T1, T2, M6 (plus the drawn LED bar the optics list
  leaves out, $20-60), F5 (focus shims and field-stop inserts) and a new T3 (calibration tools); text changes in L3, L4
  and L5.
- **Sources:** every fetched price is in [`analysis/audit/audit-prices.csv`](analysis/audit/audit-prices.csv), with its
  URL and UTC time. The prices were read on 2026-11-22 between 05:35 and 06:05 UTC; McMaster's and the plate distributor's through the lab tunnel.
  Estimates are marked "ESTIMATE" there and "estimate" in `price_basis`.
- **Stale rows left in place:** the tall model's rows in `mcmaster-parts.csv` still exist. These are the G1, S9 and M3
  rows, the 9572K33 V-ring, the 1165N11 cord and the 4277T52 nylon relief. Their lines now say they no longer apply.
  They show up in the reverse table below as rows with no model part.

## How the overlaps with the electrical and optics lists were settled (07:02 UTC)

Every item is counted once, in one bom.csv line:
- **UPS:** in D2 only. `electrical-bom.csv` E9-12 is the same Eaton at qty 0; its network card is optional in E5.
- **Pneumatics:** in A3 only, as the electrical worker's A3 row: this audit's SMC parts plus a pressure switch, a lockable
  dump valve and two D-M9B switches. The Mindman/NITRA set in E8 is not added.
- **Dock:** in D1 only. The low end is E7's HARTING Han-Modular frame and modules ($261.26) plus a $50 argon coupling
  estimate; the high end is a Stäubli CombiTac.
- **Vacuum gauge:** in G7 only (Vacuum Research 902377, $455). E9-11's Kurt J. Lesker 275i ($515) is the alternative.
- **Rack:** 12U in S9, as above.
- **Where a proposed row listed only its additions** (C1, S3, S4, H1, A1, A3), the line keeps its earlier candidate text in
  front of them, so the README table still names every part.
