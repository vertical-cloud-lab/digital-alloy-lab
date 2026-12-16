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


## Counts by status (generated)

| Status | Before (bom.csv at the start of this audit) | Now, bom.csv | Now, bom.csv + electrical-bom.csv, optics-bom.csv, monitoring-bom.csv |
|---|---|---|---|
| real part priced | 87 | 128 | 128 |
| real part unpriced | 2 | 4 | 4 |
| generic | 7 | 76 | 76 |
| custom | 26 | 104 | 106 |
| missing from BOM | 71 | 2 | 2 |
| inconsistent | 29 | 8 | 8 |
| excluded | 1 | 1 | 1 |
| **total** | 223 | 325 | 325 |

Model tags with no bom.csv line: RA1, RA2, RA3, RA4, RA5, RA6, RA7. BOM total now $123,548 - $196,280. Extra purchase lists read: electrical-bom.csv, optics-bom.csv, monitoring-bom.csv.


## BOM lines this audit changed (generated from [`analysis/out/audit/bom_before.csv`](analysis/out/audit/bom_before.csv), the BOM at the start)

| Line | Item now | Was (USD, qty x unit) | Now (USD) | Candidate now |
|---|---|---|---|---|
| L1 | Fiber laser source | 3,300 – 23,000 | 23,000 – 23,000 | IPG YLR-500-U3-SM-AC (quoted 2026-11-18, approx. $23k, 10-12 weeks ARO; see quotes/ipg-ylr-500-u3-sm-ac.md) |
| L3 | Collimator / beam expander | 0 – 512 | 0 – 790 | IPG affixed 2.5 mm collimator, ordered with the laser (price: ask with the laser order): drawn |
| L4 | Safety shutter + beam dump | 508 – 2,000 | 2,008 – 2,508 | Industrial fiber-laser shutter, >= 500 W CW at 1070 nm, normally closed and monitored (quote; estimate $1,500-2,000) + Thorlabs LB2L liquid-cooled 500 W beam... |
| L5 | 2-axis galvo scan head | 419 – 12,000 | 6,494 – 12,000 | SCANLAB basiCube 20 (1000 W at 1064 nm without cooling) |
| L6 | F-theta lens | 486 – 2,500 | 1,256 – 2,500 | Thorlabs FTH160-1064 ($1,011.78) + 2 x FTHW75-1064 spare protective windows ($122.03 each) |
| L7 | Chamber laser window | 254 – 800 | 635 – 635 | Edmund Optics 29-631 |
| C1 | Scan + laser controller | 60 – 6,000 | 125 – 6,065 | SCANLAB RTC6 (quote); adds the RTC6 laser-connector breakout (ZL-RTB-DB15 + ZL-DB15-CBL-2) |
| C3 | Motion controller and stepper drive | 150 – 400 | 337 – 400 | Teknic ClearCore CLCR-4-13 + DIN-MNT + 2 ClearPath cable sets + Geckodrive G201X |
| C4 | DC supplies (UPS-backed) and 24 V branch protection | 151 – 151 | 405 – 553 | Mean Well SDR-240-24 + SDR-240-48 + HDR-100-24 + DDR-30G-5 + Phoenix CBMC E4 (high: Teknic IPC-5 for the servo bus) |
| C5 | Process I/O PLC and thermocouple inputs | 35 – 35 | 1,092 – 1,092 | AutomationDirect Productivity1000: P1-540 + 2 P1-16ND3 + 4 P1-08TD2 + P1-04THM + P1-08ADL-1 + P1-04ADL-2 + P1-04DAL-2 + terminal blocks (replaces 2 MAX31856 ... |
| C6 | 4U control drawer, PB2 box and DIN hardware | 275 – 275 | 795 – 795 | 4U rack drawer (Middle Atlantic UD class) + PB2 box (Hammond 1554JGY, 160 x 90 x 60.5 mm, on the optics bridge) + 80 mm fan + DIN terminals, rail, duct, ferr... |
| M1 | Recoater axis (less servo) | 881 – 2,481 | 1,326 – 2,346 | McMaster 4566N101 M12 x 10 mm lead screw (cut) + 4566N401 nut, 6709K33 rail + 6709K12 carriage, 6446K781 coupling; Ferrotec SFL-006-NN magnetic-fluid feedthr... |
| M2 | Servo motors | 530 – 972 | 530 – 586 | Teknic ClearPath-SD CPM-SDSK-2311S-RLN (recoater and Z; vendor-parts.csv) |
| M3 | Z stage (less servo): integrated actuator under the floor | 752 – 852 | 919 – 1,155 | THK KR2602A-0160-0-01A0 KR26 actuator, 2 mm lead, 160 mm stroke, 250 mm rail (Oriental Motor, a THK reseller: web price $879-925 in search results, 2026-12-0... |
| M4 | Metering base, roller drive and overflow | 282 – 682 | 1,050 – 2,782 | McMaster 6627T91 NEMA 17 stepper; Ferrotec SSL-005-NN feedthrough (5 mm shaft; drawn); 5-to-5 mm coupling; custom metering base and roller; two overflow bins... |
| M5 | Recoater blade cartridges | 127 – 527 | 435 – 1,135 | McMaster 2634T15 HSS flat stock (hard blade, the model's default) + 1187N14 3 mm silicone cord (compliant); custom quick-swap holders, each located in the ar... |
| M6 | Layer camera + lighting | 100 – 300 | 234 – 254 | Raspberry Pi HQ camera (Adafruit 4561, $55) + Thorlabs FESH0950 short-pass filter ($169.26) behind a plain window + 2.2 deg Scheimpflug wedge (in-house). Its... |
| G1 | Process chamber: through-frame, floor plate, lid, door and their small parts | 2,435 – 6,435 | 1,403 – 1,823 | Midwest Steel & Aluminum 6061-T651 plate 5-1/2 in. cut to 9.5 x 15 in. (frame blank; McMaster stops at 4 in.), McMaster 89155K165 1 in. plate (floor), 89155K... |
| G2 | Vacuum pump | 2,079 – 5,491 | 5,470 – 7,469 | Edwards nXDS6i dry scroll (A73501983; 0.02 mbar, 6.2 m3/h pumping speed (6.8 displacement), 26.2 kg) + McMaster 3394N12 KF-25 inlet filter + 2 x 3497N23 KF-2... |
| G4 | Recirculation blower | 300 – 1,500 | 450 – 1,950 | Sealed regenerative blower (quote) |
| G7 | Valves / fittings / gauges | 3,281 – 3,781 | 3,831 – 4,131 | McMaster: 3861N11 0-15 psia + 5539N26 0-10 inH2O transmitters, 2 x 8077K237 24 V NC solenoids, 4123K45 KF-25 ball valve, 7833K76 needle valve, KF-25 aluminum... |
| G8 | Chamber, module and port seals | 16 – 16 | 231 – 291 | McMaster 96515K127 0.139 in. cord (10 ft), 96515K123 0.070 in. cord (3 ft), 16 packs of 9464K AS568 rings and 5267T786 port rings (seal-parts.csv), 9262N11 s... |
| G9 | Dew-point / moisture sensor | 1,000 – 2,500 | 1,868 – 2,282 | Vaisala DMT143 (Selectum, a Vaisala distributor: $2,281.70) |
| S1 | Safety controller and final elements | 275 – 275 | 2,376 – 2,376 | Banner XS26-2 + XS16si + XS2so + SC-USB2 + 4 WEG CWBS9-33-30C03 (K3A, K3B, K4, K5) |
| S2 | Guard lock and guard-position switch | 803 – 803 | 389 – 389 | IDEC HS5L-VC44M-G spring lock + HS9Z-A51 actuator + IDEC HS6B-12B05 guard-position switch (replaces Omron D4JL) |
| S3 | E-stops (rack, guard front, gas module, spare) | 153 – 153 | 277 – 277 | IDEC XA1E-BV3U02-R; qty 2 -> 4: two more E-stops IDEC XW1E-BV402M-R with enclosures (guard front, gas module); line total shown |
| S4 | Key switch + emission indicator + manual reset + HOT lamp | 367 – 467 | 373 – 473 | McMaster 6749K3 key switch, 7545K316 + 7545K7 red emission light, 6749K201 illuminated reset, 1577T43 LED stack light; adds an amber HOT lamp ECX2053-24L |
| S7 | Room O2-deficiency monitor | 459 – 459 | 663 – 1,275 | Macurco OX-6 fixed O2 monitor (0-25 % O2, 4-20 mA, 2 relays, LED): $663 (Kele, search extract; list $1,275) |
| S9 | Rack, guard frame, guard panels and sliding guard door | 2,009 – 2,309 | 1,685 – 2,845 | 12U 4-post open-frame rack, ~580 mm tall (StarTech 4POSTRACK12U class: price not shown, not chosen); McMaster 20 mm T-slot 5537T101 x 4 (8 ft), corner bracke... |
| F3 | Levelling mounts (process and gas modules) | new line | 61 – 61 | McMaster 5537T983 |
| F4 | Module base plates (process and gas) | new line | 1,349 – 1,499 | McMaster 86825K49 5/8 in. MIC-6, 24 x 72 in. (one sheet nests both plates) |
| F5 | Optics bridge, posts and beam-path mounts | new line | 973 – 1,256 | McMaster 89155K86 (bridge), 6546K31 (posts); 3/8 in. 6061 offcuts for the riser, ring and aperture; McMaster 95055K25 / 95055K19 / 95055K13 shim stock |
| P2 | Powder transfer kit: atomizer pot to reservoir, and back from the overflow bin | new line | 510 – 1,820 | Not chosen: no part numbers and no quotes |
| P3 | Powder station, robotic (lab equipment shared with the atomizer; an option, not in the printer's total) | new line | 0 – 0 | Not chosen: no part numbers and no quotes |
| P4 | Powder lot checks (the lab's; an option, not in the printer's total) | new line | 0 – 0 | Not chosen: no part numbers and no quotes |
| T1 | Laser power sensor (calibration head on the plate) | 1,691 – 4,000 | 2,785 – 2,785 | Gentec-EO UP55M-500W-H12-D0 500 W water-cooled head, 89 x 89 x 43 mm ($1,969) + U-LINK USB interface ($816) |
| T2 | Melt-pool photodiode and its optics | 400 – 400 | 1,682 – 2,032 | Thorlabs PDA36A2 ($400.01) + DMSP1000 dichroic ($331.76) + NB1-K14 fold mirror ($172.87) + BTC30 beam trap on the dichroic cube's far port ($258.03) + FESH10... |
| T3 | Calibration tools | new line | 811 – 891 | McMaster anodised sheet (not chosen) + Edmund 57-983 ($670) + Thorlabs VRC2 ($100.63) |
| T4 | In-situ monitoring, steps 0-6 (monitoring.md §9) | new line | 9,618 – 13,652 | PicoScope 4444 ($1,645) + MISTRAS PICO in a 316L cartridge, Solid Sealing FA40102 weld-in, preamp and decoupler (sensor and preamp quote-only) + Thorlabs DMS... |
| T5 | In-situ monitoring, steps 7-8 (option, not in the total) | new line | 0 – 0 | Kron Chronos 2.1-HD ($6,800) + lens + Thorlabs M850D3 LED and ACL25416U-B asphere on a custom heat sink, pulsed by a DC2200 ($3,059-3,159 for the light) + ho... |
| T6 | Closed-loop control hardware (option, not in the total) | new line | 0 – 0 | Red Pitaya STEMlab 125-14 (Zynq, 2 x 14-bit in and out at 125 MS/s; $470 at DigiKey) with a 0-10 V output stage, input buffers and a case, plus the key switc... |
| H1 | Heater stacks for four build modules (S25, M50, L75, B3; the M50C takes the M50's), rod-end feedthroughs and thermocouple wiring | 2,241 – 4,100 | 4,754 – 5,774 | McMaster 3714N36 x10, 3871K606 x9 + 3869K35/34 plugs, 8489K75 Macor, 2317K275 shim; Molex 1205020022/1205000300 M12 x3; rod-end weld-in feedthroughs (per mod... |
| H2 | Heater power, switching, independent limit and the plate < 50 C channel | 325 – 770 | 750 – 750 | Mean Well LRS-350-24 + Crydom D1D20 + HS151 + 2 WEG CWBS12-33-30C03 (K1, K2) + DwyerOmega CN708 + AutomationDirect SOLO SL4824-RR-D |
| H3 | Module cooling fan under the floor | new line | 44 – 74 | McMaster 1939K12 |
| B1 | Five build modules: S25, M50, L75 (Ø25 / Ø50 / Ø75, 40 mm stroke), M50C (Ø50, 110 mm stroke) and B3 (112 x 51 mm, three flat E8 bars); the port insert | 2,300 – 4,800 | 4,800 – 11,800 | McMaster 89495K18, 11119N55, 89495K4 tube; 9260K5 4 in. 316 bar; 11119N35 rod; 316 plate for the flanges (not fetched); B3: a 316L block about 140 x 80 x 110... |
| B2 | Module seals, clamping and Z coupling | 81 – 218 | 211 – 618 | McMaster 9464K982, 95966A705 + 91065A610, 91732A782, 5679K95, 89095K23, 6435K35; 2-238 FKM (same family as 9464K367, not fetched); port screws 4 x 93395A254 ... |
| B3 | Zero-point module clamps (round 6) | new line | 6,020 – 7,000 | 2 x SCHUNK VERO-S NSE-HT mini 88-20 V1 (ID 1460874, Ø88 x Ø73 x 20, 1.0 kg, opens at 6 bar); 10 x SCHUNK SPC-HT mini 20 clamping pins (ID 1393006, with mount... |
| B4 | Zero-point release air (round 6) | new line | 205 – 260 | SMC VT307-5DZ1-01N (3-port poppet, 24 V DC, 1/8 NPT); SMC KQ2U04-00A union Y; 2 x SMC KQ2L04-M5A elbow; SMC KQ2H04-01NS / KQ2H06-01NS on the valve; SMC TH042... |
| R1 | Reservoirs S / M / L (38 / 97 / 233 cm3) with shutters | 473 – 1,273 | 513 – 1,363 | McMaster 8983K56 sheet, 8969T3 springs, 85015A47 plungers |
| R2 | Side reservoir with an auger, about 500 cm3, on the reserved KF-16 side port (the M50C's full-height builds) | new line | 1,000 – 2,500 | not designed; the model draws the side port blanked |
| A1 | Step-confirm sensors, reservoir ID and weighing | 1,132 – 1,600 | 1,568 – 2,056 | AutomationDirect PAM-AP-1H x5; Omron E32-T61-S + E3NX-FA41; NTAG213 on-metal x6 + Adafruit 364; Laumas ALLUE3 + SparkFun SEN-15242; adds 12 Murrelektronik M1... |
| A2 | Cleaning and consumables | 3,857 – 5,117 | 8,093 – 8,309 | McMaster 2317K278 sheet; Edmund 36-299 x12; McMaster 5572N116 (Class II Div 1/2, Groups E-G, NFPA 484; needs 35 scfm air); Edmund 29-621 x6 (B3's slides) |
| A3 | Pneumatic door drive and latch actuators, valves and air prep; robot handles and tags | new line | 1,139 – 1,289 | SMC CDRQ2BS20-180 rotary actuator, 2 x CDQ2B20-15DZ-F7PS cylinders, SS5Y3-45FD-05U-N7 manifold + 2 x SY3140-5LOZ valves, 4 x AS2201F-01-06S speed controllers... |
| D1 | Tray dock (tray half) and umbilicals | new line | 539 – 5,628 | HARTING Han-Modular docking frame 09140161701 + carrier 09140161711 + float washers, Han C power and Han DD signal modules, RJ45 and pneumatic modules (elect... |
| D2 | UPS (2U, in the rack) | new line | 1,138 – 2,707 | Eaton 5PX1500RTG2 (1440 VA / 1440 W, line-interactive; CDW $1,137.99) |
| FX | Screws, helical inserts, dowels, set screws, retainers and disc springs | 319 – 319 | 369 – 369 | McMaster-Carr, 28 part numbers, 354 pieces for one machine with all five build modules: see fasteners.csv |
| E1 | Power box PB1: main disconnect, branch protection, contactors | new line | 914 – 914 | Power box PB1: Socomec 22013003 UL 98 disconnect + 147E1111 handle + shaft, 6 Eaton FAZ UL 489 MCBs (Q3 2P D10 for the nXDS6i at 208 V), 3 WEG CWB9-11-30C03 ... |
| E2 | Ethernet switch | new line | 124 – 124 | AutomationDirect STRIDE SE3-SW8U Ethernet switch |
| E3 | Axis home sensors and chamber-at-ambient switch | new line | 517 – 517 | 2 AutomationDirect KSE-AP-3F (Z home, lower limit) + 2 Turck BIM-M12E-AP4X-H1141 with DMR20-10-4 magnets (recoater home, over-travel, through the back wall) ... |
| E4 | Bulk wire, bonding straps, ESD | new line | 190 – 190 | bulk wire, braided bonding straps, ESD wrist strap |
| E5 | Optional: milliohm meter, UPS network card | new line | 0 – 1,463 | FLIR Extech 380580 milliohm meter, Eaton NETWORK-M3 card |
| X1 | Machining and fabrication of the custom parts not costed elsewhere | new line | 8,080 – 21,700 | BYU ME Prototyping Lab (Haas VF-4 + HRT210) or a job shop |

BOM total: $39,440 – $112,978 before, $123,548 – $196,280 now.


## Every model part (generated; also in [`analysis/out/audit/model_vs_bom.csv`](analysis/out/audit/model_vs_bom.csv))

Fasteners (tag `fastener`, all McMaster and all in `fasteners.csv` / line FX) are counted above but listed only in the CSV.

| Status | Part | Kind | BOM line | Part numbers | Note |
|---|---|---|---|---|---|
| inconsistent | Load cell (single-point, 2 kg, carries the dock rails: reservoir inventory) | bought | A1 | ALLUE3 | model label 2 kg; A1 lists a 3 kg Laumas ALLUE3 |
| inconsistent | Chilled-water supply + return to the laser | bought | D1 | – | model runs chilled water to the laser; the quoted IPG YLR-500-U3-SM-AC is air-cooled (L2), and heat.md says decide water vs air first |
| inconsistent | UPS (Eaton 5PX1500RTG2, 2U) | bought | D2 | 5PX1500RTG2 | model tag is C6 (controls enclosure), which has no UPS; model draws an Eaton 5PX1500RTG2; analysis/out/tray/tray_budget.md sizes the UPS as a Vertiv GXT5LI-1500 |
| inconsistent | Door hinge knuckles on the chamber (304 SS, shimmed at assembly so the shut door's land just... | custom (machined) | G1 | 1151A87 | not in machining/hours.csv; model labels the hinge McMaster 1151A87 but draws custom 304 knuckles; the real 1151A87 is a 3 x 3 in. two-leaf lift-off hinge (real-parts.md) |
| inconsistent | Door hinge leaves + knuckles (304 SS, round pin holes: the hinge holds the door's bottom edg... | custom (machined) | G1 | 1151A87 | not in machining/hours.csv; model labels the hinge McMaster 1151A87 but draws custom 304 knuckles; the real 1151A87 is a 3 x 3 in. two-leaf lift-off hinge (real-parts.md) |
| inconsistent | Radiation shields M50 (2 x 0.3 mm polished 316, clamped between the Macor rings) | custom (sheet) | H1 | 2317K275 | model's shields are 0.3 mm; H1's 2317K275 shim is 0.005 in. (0.13 mm) |
| inconsistent | Rod end M50 feedthroughs, welded in (3 x Solid Sealing FA11631 Chromel + 3 x FA11632 Alumel ... | bought | H1 | FA10443 FA11631 FA11631/FA11632/FA10443 FA11632 | 3 x FA11631 + 3 x FA11632 single-lead type K and 1 x FA10443 4-pin power per module: electrical-bom.csv E6-01..03; bom.csv H1's spec still says 'potted cable exit'; its candidate column and the model have the weld-in rod end (electrical.md 13.3) |
| inconsistent | HSS recoater blade (1.5 mm, wide nose) | bought | M5 | 2634T15 9011K104 | cut from M2 HSS sheet; the model's part-number tag is still 9011K104, the 18-8 shim, though the part is named HSS |
| missing from BOM | Recoater sensor posts (2 x 20 mm T-slot, McMaster 47065T101 class, on the process base plate) | bought | – | 47065T101 | model tag E3 does not cover it |
| missing from BOM | Scan + laser controller PC (2U) | bought | – | – | C1 is the RTC6 card; no 2U PC is chosen; model tag C1 does not cover it |
| generic | Module-present sensor, B3 (inductive M12, under the floor, sees B3's body; reads nothing wit... | bought | A1 | – |  |
| generic | Bore seal M50 (aramid felt + carbon-filled PTFE scraper) | bought | B2 | – | carbon-filled PTFE / aramid felt: no stock part number chosen |
| generic | Plate rim wiper M50 (carbon-filled PTFE split ring; keeps powder out of the hot gap) | bought | B2 | – | carbon-filled PTFE / aramid felt: no stock part number chosen |
| generic | Port O-ring, port insert (FKM 75A, 3.53 mm cord, vulcanized splice, 452 mm; face seal on the... | bought | B2 | – |  |
| generic | Zero-point clamping pins M50 (2 x SCHUNK VERO-S SPC mini 20 class, Ø20, 14 mm into the modul... | bought | B3 | – |  |
| generic | Zero-point push-in fittings (2 x M5 elbow on the modules' release ports) | bought | B4 | – |  |
| generic | Zero-point release valve (3/2 NC, 24 V DC, on a single-station sub-base; envelope) | bought | B4 | – |  |
| generic | Zero-point release-air line (Ø4 tube, valve to a union Y to each module) | bought | B4 | – |  |
| generic | DIN-rail drawer: 24 V supply, safety relay, ClearCore, Pi 5 (4U: the safety controller stand... | bought | C6 | – | contents in C3, C4, S1, C2 |
| generic | PB2 process-module box: Raspberry Pi 5, PN532 NFC, NAU7802 load-cell ADC, DDR-30G-5, E3NX am... | bought | C6 | – |  |
| generic | Argon supply from the dock | bought | D1 | – |  |
| generic | Dock PE contacts (2 x leading protective-earth contacts on the dock's face, 10 AWG each to P... | bought | D1 | – |  |
| generic | Pump exhaust to the dock | bought | D1 | – |  |
| generic | Tray dock (CombiTac-type, mates sideways) | bought | D1 | – |  |
| generic | PB1 disconnect handle Q0 (Socomec 147E1111, red/yellow, padlockable in OFF; 22013003 UL 98 s... | bought | E1 | – |  |
| generic | PB1 filter fan Fandis FF12D24UN (27 CFM, 24 V DC) and exhaust grille on the door | bought | E1 | – |  |
| generic | Power box PB1: main disconnect Q0, branch breakers Q1-Q4, KM0-KM2, K1/K2, SSR and the DC sup... | bought | E1 | – |  |
| generic | Recoater home and over-travel sensors (2 x Turck BIM-M12E-AP4X-H1141 magnetic-field sensor M... | bought | E3 | – |  |
| generic | Recoater position magnet (NdFeB Ø12 x 3, bonded into a pocket in the carriage block's back f... | bought | E3 | – |  |
| generic | Z home and lower-limit sensors (2 x AutomationDirect KSE-AP-3F inductive M8, PNP NO, 3 mm fl... | bought | E3 | – |  |
| generic | Z sensor flag (2 mm steel tab on the carriage's -x side) | bought | E3 | – |  |
| generic | Door balance shaft, right (303 SS: Ø23 arbor in the spring, Ø12 through the housing, M12 x 1... | bought | G1 | – |  |
| generic | Door balance spring covers (2 x 1 mm 304 SS tube on the fixed side: fingers stay off the coi... | bought | G1 | – |  |
| generic | Door balance springs (2 x torsion spring, 302 SS wire Ø2.5, mean Ø30, 7.75 turns, axial ends... | bought | G1 | – |  |
| generic | Door friction facings (2 x slip-clutch facing, Ø22 x Ø12.2 x 1.4, keyed to the housing, one ... | bought | G1 | – |  |
| generic | Door friction pack: steel washer, 2 disc springs (Ø25 x Ø12.2) and an M12 x 1 lock nut on th... | bought | G1 | – |  |
| generic | Drawer latch receptacles in the lid (2 x quarter-turn latch) | bought | G1 | – | seals.md: no catalogue quarter-turn latch fits the 20 mm plate |
| generic | Drawer latches: 2 x quarter-turn latch studs (envelope) | bought | G1 | – | seals.md: no catalogue quarter-turn latch fits the 20 mm plate |
| generic | Sealed side-channel blower (gas-tight, 240 L/min at 2.5-4 kPa: the bed slot, the upper slot ... | bought | G4 | – | no gas-tight blower of this size found (real-parts.md) |
| generic | Upper-slot throttling valve (1/2 in. face-seal ends, 316, Cv >= 4, set and locked at commiss... | bought | G4 | – | 1/2 in. 316 tube-end valve, Cv >= 4: not chosen (estimate $50-150 in G4) |
| generic | Blower inlet (KF-25) | bought | G7 | – | adapters to the filter's 1/2 NPSC ports / the blower not chosen |
| generic | Blower outlet (KF-25) | bought | G7 | – | adapters to the filter's 1/2 NPSC ports / the blower not chosen |
| generic | Filter inlet (KF-25) | bought | G7 | – | adapters to the filter's 1/2 NPSC ports / the blower not chosen |
| generic | Filter outlet (KF-25) | bought | G7 | – | adapters to the filter's 1/2 NPSC ports / the blower not chosen |
| generic | O2 sample line (1/8 in. 316L) | bought | G7 | – |  |
| generic | Overpressure relief valve (316 SS, FKM seat, +34 mbar; SAE-4 O-ring-boss port) | bought | G7 | – |  |
| generic | Pirani transmitter Vacuum Research 902377 on the vacuum line (NW-16, 0-10 V; envelope Ø35 x ... | bought | G7 | – |  |
| generic | Vacuum line Pirani reducer (KF-25 to KF-16, 304 SS) | bought | G7 | – |  |
| generic | Vacuum line Pirani tee (KF-25 304 SS tee on the isolation valve's pump-side flange) | bought | G7 | – |  |
| generic | Camera window flat ring (FKM 75A sheet, 1.0 mm, squeezed to 0.75) | bought | G8 | – | FKM sheet: part number not confirmed (seal-parts.csv) |
| generic | Rail-hole bonded seal washers (4 x M4, 316 ring + FKM lip, Dowty type; seal the through-tapp... | bought | G8 | – | Dowty-type M4 washer: no part number chosen |
| generic | Upper-slot plenum O-ring (FKM 75A 2-039, face seal on the back wall) | bought | G8 | 2-039 | AS568-039 FKM 75A: no part number chosen |
| generic | Window clamp ring, upper (FKM 75A sheet, 1.0 mm, squeezed to 0.75) | bought | G8 | – | FKM sheet: part number not confirmed (seal-parts.csv) |
| generic | Collimator (IPG affixed, 2.5 mm beam: 96 µm at f = 160; housing drawn as the 5 mm unit, 128 ... | bought | L3 | – | custom-diameter IPG collimator: not priced by IPG yet |
| generic | Safety shutter + beam dump | bought | L4 | – | no shutter chosen (L4: quote) |
| generic | Ø100 x 8 mm fused-silica window, YAG-BBAR coat (500-1100 nm), 90 mm clear (Edmund #29-631) | bought | L7 | – |  |
| generic | Recoater shaft coupling (clamp type, 6 to 8 mm, in the wall bore) | bought | M1 | – |  |
| generic | Overflow bin O-ring (FKM 75A 2-047, face seal on the floor's underside) | bought | M4 | 2-047 | AS568-047 FKM 75A: no part number chosen |
| generic | Overflow bin shaft retaining rings (2 x E-style, DIN 6799-4, behind the rails' back ends: th... | bought | M4 | – | E-style rings (DIN 6799) for a Ø5 shaft: no part number chosen |
| generic | Roller drive coupling (5 mm to 5 mm) | bought | M4 | – |  |
| generic | Camera window (Ø1 in. x 3 mm fused silica; FESH0950 short-pass filter behind it in the lens) | bought | M6 | FESH0900 FESH0950 | no BOM line has a Ø1 in. window with a 1070 nm blocking coating (optics-bom.csv O21 proposes a plain window + a Thorlabs short-pass filter) |
| generic | Camera window gasket, under the window (FKM 75A sheet, 1.0 mm, squeezed to 0.75; ID 21) | bought | M6 | – |  |
| generic | Side reservoir port (KF-16 flange machined in the 6061 base, blanked; reserved for a >= 500 ... | bought | R1 | – | KF-16 blank: no part number |
| generic | Guard-position switch IDEC HS6B-12B05 (2NC + 1NO, tongue actuator on the door; separate from... | bought | S2 | – |  |
| generic | E-stop enclosure, front of the gas module's O2 box (1-hole yellow, 70 x 70 x 70 mm class) | bought | S3 | – |  |
| generic | E-stop enclosure, guard right side, near the front (1-hole yellow, 70 x 70 x 70 mm class) | bought | S3 | – |  |
| generic | E-stops IDEC XW1E-BV402M-R, front of the gas module's O2 box (40 mm mushroom, 2 NC) | bought | S3 | – |  |
| generic | E-stops IDEC XW1E-BV402M-R, guard right side, near the front (40 mm mushroom, 2 NC) | bought | S3 | – |  |
| generic | 19 in. rack frame (12U, 580 mm tall) | bought | S9 | – | 12U open frame, 580 mm tall since 2026-11-27 (was 560): not chosen (StarTech 4POSTRACK12U class, price not shown) |
| generic | Coaxial photodiode chain (SM1 tube: FESH1000 short-pass, NF1064-44 notch, AC254-050-B lens; ... | bought | T2 | – |  |
| generic | Coaxial-monitoring dichroic (Thorlabs DMSP1000, 45 deg: reflects 1070 nm into the galvo, pas... | bought | T2 | – |  |
| generic | Fold mirror (Thorlabs NB1-K14, Ø1 in. Nd:YAG laser-line mirror, 45 deg) in a 30 mm cage cube | bought | T2 | – |  |
| generic | BW window gasket and flat ring (2 x FKM 75A sheet, 1.0 mm squeezed to 0.75) | bought | T4 | – | monitoring-bom.csv M0-06, step 0 |
| generic | LP adapter O-ring (FKM 75A 2-026, in the lid's face groove) | bought | T4 | 2-026 | monitoring-bom.csv M0-07, step 0 |
| generic | LW purge fitting (SAE-4 7/16-20 O-ring boss x 1/8 in. tube, 316, bored through with an O-rin... | bought | T4 | – | monitoring-bom.csv M0-12, step 0 |
| generic | LW purge lever (316, made: 3 mm plate, 31 mm from its pin to a fork on the tube's key sleeve... | bought | T4 | – | monitoring-bom.csv M0-12, step 0 |
| generic | LW purge stop bracket (316, made: a split collar clamped on the fitting's hex with an M3 pin... | bought | T4 | – | monitoring-bom.csv M0-12, step 0 |
| generic | LW purge tube (1/8 in. x 0.028 in. 316, straight through the fitting, the wall's Ø4 passage,... | bought | T4 | – | monitoring-bom.csv M0-12, step 0 |
| generic | LW purge tube's key sleeve (1/4 in. 316 tube, 20 mm, silver-brazed on the riser just above t... | bought | T4 | – | monitoring-bom.csv M0-12, step 0 |
| generic | LW viewport gasket and flat ring (2 x FKM 75A sheet, 1.0 mm squeezed to 0.75; ID = the Ø31 b... | bought | T4 | – | monitoring-bom.csv M0-06, step 0 |
| generic | Layer light LED (white, 24 V driver, on a Ø22 x 1.6 metal-core board like the M850D3's; not ... | bought | T4 | – | monitoring-bom.csv M3-02, step 3 |
| generic | Layer light bracket (custom 6061 1/4 in. L: flange on the back wall above the BW clamp frame... | custom (machined) | T4 | – | monitoring-bom.csv M3-02, step 3 |
| generic | Layer light clamp (custom 6061 split block on the heat sink's collar, 8 mm wide; envelope) | custom (machined) | T4 | – | monitoring-bom.csv M3-02, step 3 |
| generic | Layer light diffuser (Ø25.4 x 2 mm, about 40 deg, behind the tube's front ring; not chosen: ... | bought | T4 | – | monitoring-bom.csv M3-02, step 3 |
| generic | Layer light heat sink (custom 6061, black anodised, Ø36 x 40, SM1 internal thread, five fins... | custom (machined) | T4 | – | monitoring-bom.csv M3-02, step 3 |
| generic | Layer light lens tube (Thorlabs SM1L05, Ø30.5 x 16.5, with an SM1RR ring holding the diffuse... | custom (machined) | T4 | – | monitoring-bom.csv M3-02, step 3 |
| real part unpriced | Roller feedthrough O-ring (FKM 75A 2-012, under the housing's shoulder) | bought | G8 | 2-012 |  |
| real part unpriced | Window O-ring, lower (FKM 75A 2-043, under the window) | bought | G8 | 2-043 |  |
| real part unpriced | Recoater fixed bearing: magnetic-fluid rotary feedthrough Ferrotec SFL-006-NN on the left wa... | bought | M1 | SFL-006-NN |  |
| real part unpriced | Roller shaft: magnetic-fluid rotary feedthrough Ferrotec SSL-005-NN in the metering base (M8... | bought | M4 | SSL-005-NN |  |
| real part priced | Drawer-closed sensor (inductive M12, on the lid's front face, sees the plate's end) | bought | A1 | PAM-AP-1H |  |
| real part priced | Module-present sensor (inductive M12, on a bracket under the port insert, sees the module fl... | bought | A1 | PAM-AP-1H |  |
| real part priced | NFC reader antenna (in the dock's side face, reads the tag on the reservoir plate's edge) | bought | A1 | 364 |  |
| real part priced | Overflow-bin present sensor (inductive M12, PNP) | bought | A1 | PAM-AP-1H |  |
| real part priced | Plate-height through-beam (M6 threaded fibre heads in the side walls, z +5 mm) | bought | A1 | E32-T61-S |  |
| real part priced | Reservoir-docked sensor (inductive M12, at the back of the dock) | bought | A1 | PAM-AP-1H |  |
| real part priced | Cover slide (Ø100 x 2 mm fused silica, NIR II coat, Edmund #29-621; consumable) | bought | A2 | 36-299 | Edmund 36-299, Ø50 x 2 mm (optics-bom.csv O12) |
| real part priced | Door drive: pneumatic rotary actuator on the hinge axis, SMC CRQ2 size 20 class (1.8 N m at ... | bought | A3 | CDRQ2BS20-180 |  |
| real part priced | Draw-latch actuators: 2 x Ø20 compact air cylinders (SMC CJ2/CQ2 class, 157 N at 0.5 MPa) th... | bought | A3 | CDQ2B20-15DZ-F7PS |  |
| real part priced | Pot magnet (NdFeB in a steel cup, Ø25 x 7, 44 lbf, holds the rod's striker) | bought | B2 | 5679K95 | heat.md: swap the NdFeB cup for SmCo |
| real part priced | Zero-point clamping modules (2 x SCHUNK NSE-HT mini 88-20 V1, ID 1460874: Ø88 x 20, 0.5 kN p... | bought | B3 | 1460874 SCHUNK 1460874 | SCHUNK NSE-HT mini 88-20 V1 (round 6, B3) |
| real part priced | Leveling mounts, gas module (McMaster 5537T983: Ø25 base, M8 stem threaded up through the pl... | bought | F3 | 5537T983 |  |
| real part priced | Leveling mounts, process module (McMaster 5537T983: Ø25 base, M8 stem threaded up through th... | bought | F3 | 5537T983 |  |
| real part priced | f-theta focus shims (85.5 x 105 rings cut from McMaster 95055K25 / K19 / K13 18-8 shim stock... | bought | F5 | 95055K25 |  |
| real part priced | Draw latches on the door's latch brackets, pointing forward (2 x McMaster 1807A61, 304 SS, 3... | bought | G1 | 1807A61 |  |
| real part priced | Draw-latch strikes on the chamber's side faces (1807A61 strike plates) | bought | G1 | 1807A61 |  |
| real part priced | Dry scroll pump (Edwards nXDS6i, A73501983: 432 x 282 x 302 mm, NW25 inlet and exhaust) | bought | G2 | A73501983 |  |
| real part priced | Pump inlet (KF-25) | bought | G2 | 4518K49 | the nXDS6i inlet is NW25; only the 4396K21 alternative needs a flare-to-NPT adapter + 4518K49 |
| real part priced | Argon pressure regulator + flowmeter | bought | G3 | 78595A5 |  |
| real part priced | Sealed cyclone + HEPA housing (McMaster 5169K72 + 9179K14 HEPA element on KF-25 adapters and... | bought | G5 | 5169K72 9179K14 | cyclone stage not chosen |
| real part priced | Trace O2 analyzer + dew-point transmitter (panel box) | bought | G6 | Microx | dew-point transmitter is line G9 |
| real part priced | Argon line (1/4 in. 316L) | bought | G7 | 89785K824 |  |
| real part priced | Argon solenoid manifold (purge / make-up / vent) | bought | G7 | 8077K237 | custom manifold block not costed |
| real part priced | Gas-loop + vacuum hoses (KF-25 SS bellows) | bought | G7 | 3497N23 | real-parts.md: routed lengths not matched to the 24 in. hose |
| real part priced | Inlet plenum port (KF-25) | bought | G7 | 5786N23 |  |
| real part priced | Outlet plenum port (KF-25) | bought | G7 | 5786N23 |  |
| real part priced | Pressure transducer (7/16-20 SAE-4 O-ring-boss port; McMaster 3861N11 on an SAE-4 x 1/4 NPT ... | bought | G7 | 3861N11 |  |
| real part priced | Vacuum isolation valve (McMaster 4123K45 KF-25 manual ball valve) | bought | G7 | 4123K45 |  |
| real part priced | Vacuum line Pirani tee clamp (KF-25 wing-nut clamp, McMaster 4518K72) | bought | G7 | 4518K72 |  |
| real part priced | Vacuum port (KF-25, stub welded into the adapter plate) | bought | G7 | 5786N23 |  |
| real part priced | Camera adapter O-ring (FKM 75A 2-030, face seal on the lid) | bought | G8 | 2-030 |  |
| real part priced | Door O-ring (FKM 75A 1.78 mm cord, vulcanized splice, in a half-dovetail groove) | bought | G8 | 96515K123 |  |
| real part priced | Drawer O-ring (FKM 75A 2-040 in a half-dovetail groove, seals on the lid's front face) | bought | G8 | 2-040 |  |
| real part priced | Fibre-head O-rings (2 x FKM 75A 2-010, face seals) | bought | G8 | 2-010 |  |
| real part priced | Floor O-ring (FKM 75A, 3.53 mm cord, vulcanized splice, 25 % squeeze; face seal in the floor... | bought | G8 | 96515K127 |  |
| real part priced | Inlet plenum O-ring (FKM 75A 2-044, face seal on the back wall) | bought | G8 | 2-044 |  |
| real part priced | Lid O-ring (FKM 75A, 3.53 mm cord, 25 % squeeze) | bought | G8 | 96515K127 |  |
| real part priced | Metering-base O-ring on the lid (FKM 75A 2-040, round the dose slot) | bought | G8 | 2-040 |  |
| real part priced | Metering-base dock-face O-ring (FKM 75A 2-040, seals the reservoir's base plate) | bought | G8 | 2-040 |  |
| real part priced | Module M50 gland-plate O-ring (FKM 75A 2-034, face seal on the tube end and collar) | bought | G8 | 2-034 |  |
| real part priced | Outlet plenum O-ring (FKM 75A 2-044, face seal under the floor) | bought | G8 | 2-044 |  |
| real part priced | Recoater bearing-cap O-ring (FKM 75A 2-019) | bought | G8 | 2-019 |  |
| real part priced | Recoater feedthrough O-rings (2 x FKM 75A 2-024, spacer to wall and to flange) | bought | G8 | 2-024 |  |
| real part priced | Reservoir M lid O-ring (FKM 75A 2-030) | bought | G8 | 2-030 |  |
| real part priced | Rod O-rings M50 in the bottom flange (2 x FKM 75A 2-114, dynamic rod glands) | bought | G8 | 2-114 |  |
| real part priced | Spigot O-ring (FKM 75A 2-238, radial seal in the floor port; groove root Ø90.5 x 4.8) | bought | G8 | 2-238 |  |
| real part priced | Vacuum port adapter O-ring (FKM 75A 2-024) | bought | G8 | 2-024 |  |
| real part priced | Window-flange O-ring (FKM 75A 2-044, face seal on the lid) | bought | G8 | 2-044 |  |
| real part priced | Cartridge heaters M50 (3 x 50 W, 24 V, Ø6 x 22) | bought | H1 | 3714N36 |  |
| real part priced | Type K thermocouples M50 (control, edge, limit; 0.04 in. ungrounded, 316 sheath) | bought | H1 | 3871K606 |  |
| real part priced | Fiber laser source, 500 W single-mode, IPG YLR-500-U3-SM-AC (4U) | bought | L1 | YLR-500-U3-SM-AC |  |
| real part priced | Process fiber (armoured, ≥ 70 mm bend radius, drawn at 75-77 mm) | bought | L1 | YLR-500-U3-SM-AC | comes fitted to the laser |
| real part priced | 2-axis galvo scan head (SCANLAB basiCube 20) | bought | L5 | basiCube 20 |  |
| real part priced | f-theta lens, f = 160 mm (Thorlabs FTH160-1064) | bought | L6 | FTH160-1064 |  |
| real part priced | Recoater ball nut (flange on the +x face) | bought | M1 | 4566N401 |  |
| real part priced | Recoater ball screw (M12, 10 mm lead) | bought | M1 | 4566N101 |  |
| real part priced | Recoater carriage (15 mm rail) | bought | M1 | 6709K12 |  |
| real part priced | Recoater guide rail (15 mm, 260 mm) | bought | M1 | 6709K33 |  |
| real part priced | Recoater servo (ClearPath-SD, NEMA 23) | bought | M2 | CPM-SDSK-2311S-RLN |  |
| real part priced | Z servo (ClearPath-SD, NEMA 23, folded) | bought | M2 | CPM-SDSK-2311S-RLN |  |
| real part priced | Z actuator body (THK KR2602A-0160: KR26 U-rail, 2 mm lead, 160 mm stroke, 250 mm rail) | bought | M3 | KR2602A-0110-0-01A0 | the carriage is part of the actuator |
| real part priced | Z carriage (the KR26's long block, ~65 mm) | bought | M3 | KR2602A-0110-0-01A0 | the carriage is part of the actuator |
| real part priced | Dosing stepper (NEMA 17) | bought | M4 | 6627T91 |  |
| real part priced | Layer camera (Pi HQ + C-mount lens) | bought | M6 | 4561 |  |
| real part priced | Guard-locking door switch (Omron D4JL) | bought | S2 | D4JL-4NFA-C5-NPT |  |
| real part priced | E-stop | bought | S3 | XA1E-BV3U02-R |  |
| real part priced | Emission indicator | bought | S4 | 7545K316 |  |
| real part priced | Key switch | bought | S4 | 6749K3 |  |
| real part priced | Reset button | bought | S4 | 6749K201 |  |
| real part priced | OD 7+ viewing window (1070 nm, polycarbonate) | bought | S5 | LW1P1/M |  |
| real part priced | Guard door rail (top + bottom) | bought | S9 | 5537T353 | rails are the frame's own 20 mm T-slot, no longer than the guard (2026-12-16); McMaster 5537T353 rollers |
| real part priced | Guard frame (20 mm T-slot) | bought | S9 | 5537T101 |  |
| real part priced | LW cover slide (Ø30 x 1.5 mm fused silica, laser-head protective glass; consumable) | bought | T4 | – | monitoring-bom.csv M0-02, step 0 |
| real part priced | LW purge needle valve (1/8 in. tube, 316, metering; envelope), on the tube's riser: it rides... | bought | T4 | – | monitoring-bom.csv M0-08, step 0 |
| real part priced | LW viewport window (Edmund 36-983, Ø40 x 4 mm UV fused silica, NIR I AR; flat on the wall's ... | bought | T4 | – | monitoring-bom.csv M0-01, step 0 |
| custom | Overflow-bin sensor bracket (6061, 6 mm, on the front-right leg) | custom (machined) | A1 | – |  |
| custom | Lift-out wall liner, back lower left (starts at x -90.8, clear of the BW opening; 0.5 mm 316... | custom (machined) | A2 | 2317K278 | not in machining/hours.csv |
| custom | Lift-out wall liner, back lower right (0.5 mm 316L, behind the ball screw, spring clips) | custom (machined) | A2 | 2317K278 | not in machining/hours.csv |
| custom | Lift-out wall liner, back upper left (0.5 mm 316L, behind the ball screw, spring clips) | custom (machined) | A2 | 2317K278 | not in machining/hours.csv |
| custom | Lift-out wall liner, back upper right (0.5 mm 316L, behind the ball screw, spring clips) | custom (machined) | A2 | 2317K278 | not in machining/hours.csv |
| custom | Lift-out wall liner, left (0.5 mm 316L, screw hole slotted to the back edge, spring clips) | custom (machined) | A2 | 2317K278 | not in machining/hours.csv |
| custom | Lift-out wall liner, right (0.5 mm 316L, screw hole slotted to the back edge, spring clips) | custom (machined) | A2 | 2317K278 | not in machining/hours.csv |
| custom | AprilTag plates (2 x tag36h11, 56 mm, on the guard's front-left post: wrist-camera re-regist... | custom (machined) | A3 | – |  |
| custom | Blade-cartridge grip fin (6061, 4 mm, on the holder's front end) | custom (machined) | A3 | – |  |
| custom | Door drive bracket (6061, 4 mm, flanged onto the chamber's left side face) | custom (machined) | A3 | – |  |
| custom | Door drive shaft (Ø6 D-shaft keyed into the left balance crank's hub) | custom (machined) | A3 | – | not in machining/hours.csv |
| custom | Drawer latch wing head, left (26 mm wing on the quarter-turn stud: the robot turns it 90 deg) | custom (machined) | A3 | – | not in machining/hours.csv |
| custom | Drawer latch wing head, right (26 mm wing on the quarter-turn stud: the robot turns it 90 deg) | custom (machined) | A3 | – | not in machining/hours.csv |
| custom | Guard-door handle for the robot (Ø12 x 130 bar on two Ø10 standoffs, 6061) | custom (machined) | A3 | – |  |
| custom | Liner pull tab, left (316L, 2 mm hanger: a web from the left side liner in to a grip plate 4... | custom (machined) | A3 | – | not in machining/hours.csv |
| custom | Liner pull tab, right (316L, 2 mm hanger: a web from the right side liner in to a grip plate... | custom (machined) | A3 | – | not in machining/hours.csv |
| custom | Build module M50: spigot, flange, honed 316L cylinder (Ø50.8 bore, 3 mm wall) and bottom col... | custom (machined) | B1 | – |  |
| custom | Build plate M50 (Ø50.5 x 10, 6061-T6; bayonet spigot, gripper groove) | custom (machined) | B1 | – |  |
| custom | Hollow piston rod M50 (5/8 in. x 0.065 in. seamless 316, polished Ra <= 0.2 um where it runs... | custom (machined) | B1 | – |  |
| custom | Module M50 bottom flange: gland plate (316L, bolted to the welded collar; two FKM 2-114 rod ... | custom (machined) | B1 | 2-114 |  |
| custom | Module M50 handle (6061, screwed under the gland plate; riser, arm and I-section robot grip ... | custom (machined) | B1 | – |  |
| custom | Piston head M50 (6061-T6, cool side of the break; Tier B: 316L with a water channel) | custom (machined) | B1 | – |  |
| custom | Port insert (6061: plug flush with the floor and a 6 mm flange in the rebate; the Ø96 H7 spi... | custom (machined) | B1 | – |  |
| custom | Rod end M50: 316L feedthrough block, rod welded into its top, 81 x 16 mm face to the front | custom (machined) | B1 | – |  |
| custom | Striker disc M50 (416 stainless, on the pot magnet) | custom (machined) | B2 | 89095K23 |  |
| custom | Zero-point arms M50 (2 x 6061: 12 x 16 hanger under a flange ear at 50 / 135 deg, 8 mm plate... | custom (machined) | B3 | – |  |
| custom | Zero-point module plates (2 x 6061, 10 mm, each on two posts) | custom (machined) | B3 | – |  |
| custom | Zero-point posts (4 x 6061, 16 x 16, M6 studs into floor inserts) | custom (machined) | B3 | – |  |
| custom | Zero-point valve bracket (6061 angle, 5 mm, on the back-left leg's inner face) | custom (machined) | B4 | – |  |
| custom | Umbilical duct along the back edge | custom (sheet) | D1 | – |  |
| custom | PB1 stand (2 x 30 x 15 mm 6061 rails, bolted to the tray) | custom (machined) | E1 | – |  |
| custom | Recoater sensor clamps (6061, split clamp on each post) | custom (machined) | E3 | – |  |
| custom | Z sensor bracket (6061, clamped to the actuator body's -x side) | custom (machined) | E3 | – |  |
| custom | Base plate, gas module (MIC-6, 15 mm) | custom (machined) | F4 | – |  |
| custom | Base plate, process module (MIC-6, 15 mm) | custom (machined) | F4 | – |  |
| custom | Enclosed beam tubes (6061, Ø18 x 2: dichroic to galvo, fold leg) | custom (machined) | F5 | – |  |
| custom | Field-stop aperture, M50 insert (Ø41, passive beam limit; swapped with the module) | custom (machined) | F5 | – |  |
| custom | Galvo riser plate (6061, 5 mm, Ø56 bore: clears the f-theta's Ø53 nose over the shim range a... | custom (machined) | F5 | – |  |
| custom | Optics bridge (6061, 25 mm) | custom (machined) | F5 | – |  |
| custom | Optics bridge posts (60 x 60 x 5 square 6061 tube, 10 mm end caps TIG-welded in) | custom (machined) | F5 | – |  |
| custom | f-theta adapter ring (6061, 13 mm, M85x1 internal thread, bolted under the bridge) | custom (machined) | F5 | – |  |
| custom | Camera viewport adapter + boss (6061; Ø30 bore on the line of sight, Ø20 aperture, Ø1 in. wi... | custom (machined) | G1 | – |  |
| custom | Camera window retaining ring (bottoms metal-to-metal on the boss) | custom (machined) | G1 | – |  |
| custom | Chamber door (6061-T6, 15 mm, drops down; half-dovetail seal groove, latch ears) | custom (machined) | G1 | – |  |
| custom | Chamber floor plate (6061-T6, 20 mm, bolted under the frame; floor O-ring gland, module port... | custom (machined) | G1 | – |  |
| custom | Chamber legs (6061, 30 x 30; the right-hand one 28 x 30, at the side) | custom (machined) | G1 | – |  |
| custom | Chamber lid (6061-T6, 16 mm, cover-slide drawer slot) | custom (machined) | G1 | – |  |
| custom | Cover-slide drawer (6061, robot pull tab, half-dovetail seal groove) | custom (machined) | G1 | – |  |
| custom | Cross-flow inlet plenum + nozzle (316L, bolted flange) | custom (sheet) | G1 | – | model tag G4 (blower), which does not cost them |
| custom | Cross-flow outlet plenum under the floor (316L, flat over the module path, bolted flange) | custom (sheet) | G1 | – | model tag G4 (blower), which does not cost them |
| custom | Door balance cranks (2 x 6061, 6 mm, screwed to the door's end faces with 2 x M4; the spring... | custom (machined) | G1 | – |  |
| custom | Door balance housing, right (6061; the spring's fixed end in it, flanged onto the chamber's ... | custom (machined) | G1 | – |  |
| custom | Door balance spring seat, left (6061, 2.8 mm plate screwed to the door drive's face; the lef... | custom (machined) | G1 | – |  |
| custom | Door handle | custom (machined) | G1 | – |  |
| custom | Draw-latch brackets on the door's ears (2 x 6061, 6 mm plate on a foot bolted to each ear's ... | custom (machined) | G1 | – | two 6061 brackets that carry the latches on the door (2026-11-23) |
| custom | Gas knife (cover-slide purge, 316L) | custom (sheet) | G1 | – |  |
| custom | Hinge pins (Ø5, 17-4 PH) | custom (machined) | G1 | – | not in machining/hours.csv |
| custom | Process chamber body (6061-T6 through-frame from 5.5 in. plate, R10 inside corners; floor pl... | custom (machined) | G1 | – |  |
| custom | Upper-slot plenum (316L, bolted flange; FKM face O-ring round the slot; decisions.md item 8) | custom (machined) | G1 | – | 316L, made like the inlet plenum; model tag G4 (blower), which does not cost them; not in machining/hours.csv |
| custom | Upper-slot riser, lower stub (1/2 in. x 0.035 in. 316 tube, welded into the inlet plenum's t... | custom (machined) | G1 | – | 316L, made like the inlet plenum; model tag G4 (blower), which does not cost them; not in machining/hours.csv |
| custom | Upper-slot riser, upper stub (1/2 in. x 0.035 in. 316 tube, welded into the upper-slot plenu... | custom (machined) | G1 | – | 316L, made like the inlet plenum; model tag G4 (blower), which does not cost them; not in machining/hours.csv |
| custom | Vacuum port adapter plate (304, 8 mm, FKM face O-ring) | custom (machined) | G1 | – | machined 304; not in analysis/out/machining/hours.csv |
| custom | Window flange (6061, Ø107 with six screw lugs, Ø85 bore, two FKM O-ring grooves) | custom (machined) | G1 | – |  |
| custom | Window retaining ring (Ø80 opening; spigot bottoms metal-to-metal: squeeze set by geometry) | custom (machined) | G1 | – |  |
| custom | Heater block M50 (6061-T6, bayonet socket) | custom (machined) | H1 | – |  |
| custom | Macor standoff rings M50 (3 standoffs x 3 rings, Ø8, cut from 8489K75 rod; thermal break) | custom (machined) | H1 | 8489K75 | cut from 8489K75 rod |
| custom | Recoater arm (6061, 40 x 14 web) | custom (machined) | M1 | – |  |
| custom | Recoater carriage block (6061) | custom (machined) | M1 | – |  |
| custom | Recoater feedthrough spacer ring (6061, 9 mm, FKM face O-rings both sides) | custom (machined) | M1 | – |  |
| custom | Recoater floating bearing housing (blind cap, FKM face O-ring) | custom (machined) | M1 | – |  |
| custom | Recoater motor bracket | custom (machined) | M1 | – |  |
| custom | Recoater motor standoff | custom (machined) | M1 | – |  |
| custom | Z bracket + fold-back belt housing (2:1) | custom (machined) | M3 | – |  |
| custom | Z lift arm (6061, 12 mm, pot-magnet coupling) | custom (machined) | M3 | – |  |
| custom | Z mounting flange (bolted under the floor) | custom (machined) | M3 | – |  |
| custom | Dose chute (316L) | custom (sheet) | M4 | – |  |
| custom | Metering base (6061, fluted roller over a 100 mm dose line, two FKM face O-rings) | custom (machined) | M4 | – |  |
| custom | Overflow bin (316L, 1.5 mm, welded: 27 x 148 mm mouth under the slot, 52 mm deep, 85 mm in f... | custom (sheet) | M4 | – | welded from 1.5 mm 316L sheet with a machined flange and Nitronic 60 rails; one per alloy |
| custom | Overflow bin cam brackets (4 x 6061: a 7 mm (left) or 9 mm (right) leg under the floor, a fo... | custom (machined) | M4 | – | 6061 shop parts; X1 carries their hours under the old funnel block's 5.0 h |
| custom | Overflow bin cam crank, left (17-4 PH, Ø5: a 15 mm arm and a 16 mm pin welded to the left sh... | custom (machined) | M4 | – | 17-4 PH H1025: turned, the cranks welded on |
| custom | Overflow bin cam crank, right (17-4 PH, Ø5: a 15 mm arm and a 16 mm pin welded to the right ... | custom (machined) | M4 | – | 17-4 PH H1025: turned, the cranks welded on |
| custom | Overflow bin cam lobes, back (2 x 17-4 PH, Ø10 x 8, 1.5 mm off center, an M3 set screw on a ... | custom (machined) | M4 | – | 17-4 PH H1025: turned, the cranks welded on |
| custom | Overflow bin cam lobes, front (2 x 17-4 PH, Ø10 x 8, 1.5 mm off center, an M3 set screw on a... | custom (machined) | M4 | – | 17-4 PH H1025: turned, the cranks welded on |
| custom | Overflow bin cam shafts (2 x 17-4 PH H1025, Ø5: the left one 193 long, the right one 232; th... | custom (machined) | M4 | – | 17-4 PH H1025: turned, the cranks welded on |
| custom | Overflow bin crank grip, left (acetal, Ø8 x 14, turns on the crank's pin; kept by a push-on ... | custom (machined) | M4 | – | acetal, turned |
| custom | Overflow bin crank grip, right (acetal, Ø8 x 14, turns on the crank's pin; kept by a push-on... | custom (machined) | M4 | – | acetal, turned |
| custom | Overflow bin grip fin (6061: a 12 x 12 stub from the bin's front wall to an I-section grip b... | custom (machined) | M4 | – |  |
| custom | Overflow bin shaft front support (6061, 6 mm plate on the front-right leg's front face; a C-... | custom (machined) | M4 | – | 6061 shop parts; X1 carries their hours under the old funnel block's 5.0 h |
| custom | Blade holder (6061, 18 x 31, quick-swap) | custom (machined) | M5 | – |  |
| custom | Dovetail rails for the reservoirs (lips pull the plate onto the dock O-ring) | custom (machined) | R1 | – | machined 316L; not in hours.csv |
| custom | Reservoir M (97 cm3, 304 SS wedge hopper, 70 mm outlet for the M50 module; same 30 x 112 mm ... | custom (sheet) | R1 | – |  |
| custom | Reservoir M lid with robot handle (grip plane z = 258 for every size; FKM O-ring face seal o... | custom (machined) | R1 | – |  |
| custom | Reservoir M pull tab (6061, 8 mm fin, the lid's handle carried 70 mm forward, in front of th... | custom (machined) | R1 | – | 6061 fin, extends the lid handle (2026-11-23) |
| custom | Reservoir M shutter (shown open, as docked; in a slot closed at both ends, springs shut when... | custom (sheet) | R1 | – |  |
| custom | Operator panel box (on the rack's front post) | custom (sheet) | S4 | – |  |
| custom | Guard door carriages (2 x 6061 plates at the door's left end, 4 roller wheels each in the ra... | custom (machined) | S9 | – | two 6061 plates at the door's left end carry its 8 roller wheels (guard-door/README.md); not in machining/hours.csv |
| custom | Guard door stiffeners (2 x 5/8 in. square aluminum tube, 1/16 in. wall, along the door's lon... | custom (machined) | S9 | – | cut from 5/8 in. square aluminum tube; open, the door hangs from one end (guard-door/README.md); not in machining/hours.csv |
| custom | Laser guard panels (1.5 mm aluminium) | custom (sheet) | S9 | 88895K51 | cut from 5052 sheet |
| custom | Rack side panels (vented) | custom (sheet) | S9 | – | vented sheet panels |
| custom | Sliding guard door (aluminium) | custom (sheet) | S9 | – |  |
| custom | BW light window (57.7 x 26.7 x 3 mm UV fused silica, corners chamfered 3 mm to clear the sea... | custom (machined) | T4 | – | monitoring-bom.csv M0-03, step 0 |
| custom | BW window clamp frame (6061, 3/16 in. plate, 3 x M4; trimmed to the wall's flat face and bot... | custom (machined) | T4 | – | monitoring-bom.csv M0-14, step 0 |
| custom | LP blanking cap (6061 1/4 in. plate: the adapter boss's Ø41.1 outline with four lugs for 4 x... | custom (machined) | T4 | – | monitoring-bom.csv M0-04, step 0 |
| custom | LW cover-slide clip (0.5 mm 316, folded sheet on the left liner; Ø27 opening) | custom (machined) | T4 | – | monitoring-bom.csv M0-15, step 0 |
| custom | LW purge channel (0.5 mm 316, folded and spot-welded onto the slide's clip, rides with the l... | custom (machined) | T4 | – | monitoring-bom.csv M0-15, step 0 |
| custom | LW window clamp ring (6061, 1/4 in. plate, Ø58 x Ø31, 4 x M4 on Ø49.5, a flat clear of the t... | custom (machined) | T4 | – | monitoring-bom.csv M0-13, step 0 |
| excluded | Reservoir M powder | excluded | – | – | powder feedstock, not a machine part; model tag R1 does not cover it |

## bom.csv lines and the model (generated)

| Line | Item | Model parts mapped | Why none |
|---|---|---|---|
| L1 | Fiber laser source | 2 |  |
| L2 | Laser chiller | **none** | no chiller for the air-cooled IPG unit |
| L3 | Collimator / beam expander | 1 |  |
| L4 | Safety shutter + beam dump | 1 |  |
| L5 | 2-axis galvo scan head | 1 |  |
| L6 | F-theta lens | 1 |  |
| L7 | Chamber laser window | 1 |  |
| C1 | Scan + laser controller | **none** | the model draws no scan PC (C1 is a card) |
| C2 | Supervisor computer | **none** | inside the drawn DIN-rail drawer |
| C3 | Motion controller and stepper drive | **none** | inside the drawn DIN-rail drawer |
| C4 | DC supplies (UPS-backed) and 24 V branch protection | **none** | inside the drawn DIN-rail drawer |
| C5 | Process I/O PLC and thermocouple inputs | **none** | inside the drawn DIN-rail drawer |
| C6 | 4U control drawer, PB2 box and DIN hardware | 2 |  |
| M1 | Recoater axis (less servo) | 12 |  |
| M2 | Servo motors | 2 |  |
| M3 | Z stage (less servo): integrated actuator under the floor | 5 |  |
| M4 | Metering base, roller drive and overflow | 18 |  |
| M5 | Recoater blade cartridges | 4 |  |
| M6 | Layer camera + lighting | 3 |  |
| G1 | Process chamber: through-frame, floor plate, lid, door and their small parts | 34 |  |
| G2 | Vacuum pump | 2 |  |
| G3 | Argon supply | 1 |  |
| G4 | Recirculation blower | 2 |  |
| G5 | Filter train | 1 |  |
| G6 | O2 analyzer | 1 |  |
| G7 | Valves / fittings / gauges | 18 |  |
| G8 | Chamber, module and port seals | 24 |  |
| G9 | Dew-point / moisture sensor | **none** | inside the drawn O2 / dew-point panel box (G6) |
| S1 | Safety controller and final elements | **none** | inside the drawn DIN-rail drawer |
| S2 | Guard lock and guard-position switch | 2 |  |
| S3 | E-stops (rack, guard front, gas module, spare) | 5 |  |
| S4 | Key switch + emission indicator + manual reset + HOT lamp | 4 |  |
| S5 | Laser-safe viewing window | 1 |  |
| S6 | Laser safety eyewear (service/alignment) | **none** | PPE |
| S7 | Room O2-deficiency monitor | **none** | room safety |
| S8 | Class D extinguisher | **none** | room safety |
| S9 | Rack, guard frame, guard panels and sliding guard door | 8 |  |
| F3 | Levelling mounts (process and gas modules) | 2 |  |
| F4 | Module base plates (process and gas) | 2 |  |
| F5 | Optics bridge, posts and beam-path mounts | 7 |  |
| P1 | Glovebox | **none** | off the tray |
| P2 | Powder transfer kit: atomizer pot to reservoir, and back from the overflow bin | **none** |  |
| P3 | Powder station, robotic (lab equipment shared with the atomizer; an option, not in the printer's total) | **none** |  |
| P4 | Powder lot checks (the lab's; an option, not in the printer's total) | **none** |  |
| T1 | Laser power sensor (calibration head on the plate) | **none** | commissioning tool |
| T2 | Melt-pool photodiode and its optics | 3 |  |
| T3 | Calibration tools | **none** |  |
| T4 | In-situ monitoring, steps 0-6 (monitoring.md §9) | 23 |  |
| T5 | In-situ monitoring, steps 7-8 (option, not in the total) | **none** |  |
| T6 | Closed-loop control hardware (option, not in the total) | **none** |  |
| H1 | Heater stacks for four build modules (S25, M50, L75, B3; the M50C takes the M50's), rod-end feedthroughs and t | 6 |  |
| H2 | Heater power, switching, independent limit and the plate < 50 C channel | **none** | inside the drawn DIN-rail drawer |
| H3 | Module cooling fan under the floor | **none** | not drawn yet (heat.md) |
| B1 | Five build modules: S25, M50, L75 (Ø25 / Ø50 / Ø75, 40 mm stroke), M50C (Ø50, 110 mm stroke) and B3 (112 x 51  | 8 |  |
| B2 | Module seals, clamping and Z coupling | 5 |  |
| B3 | Zero-point module clamps (round 6) | 5 |  |
| B4 | Zero-point release air (round 6) | 4 |  |
| R1 | Reservoirs S / M / L (38 / 97 / 233 cm3) with shutters | 6 |  |
| R2 | Side reservoir with an auger, about 500 cm3, on the reserved KF-16 side port (the M50C's full-height builds) | **none** |  |
| A1 | Step-confirm sensors, reservoir ID and weighing | 9 |  |
| A2 | Cleaning and consumables | 7 |  |
| A3 | Pneumatic door drive and latch actuators, valves and air prep; robot handles and tags | 11 |  |
| D1 | Tray dock (tray half) and umbilicals | 6 |  |
| D2 | UPS (2U, in the rack) | 1 |  |
| FX | Screws, helical inserts, dowels, set screws, retainers and disc springs | 51 |  |
| E1 | Power box PB1: main disconnect, branch protection, contactors | 4 |  |
| E2 | Ethernet switch | **none** |  |
| E3 | Axis home sensors and chamber-at-ambient switch | 6 |  |
| E4 | Bulk wire, bonding straps, ESD | **none** |  |
| E5 | Optional: milliohm meter, UPS network card | **none** |  |
| X1 | Machining and fabrication of the custom parts not costed elsewhere | **none** | labour |

## Purchase-list rows that no model part uses (generated; full list in [`analysis/out/audit/purchase_vs_model.csv`](analysis/out/audit/purchase_vs_model.csv))

Most of these are expected: stock for the custom parts (a plate or bar has no part in the model to carry its part number), tools and fixtures (`assembly-tooling.csv`), the robot cell (`robot-tooling.csv`), room safety and PPE (`safety-parts.csv`), alternatives with qty 0, sizes for the S25 and L75 modules (the model draws M50), and the lab's other plate materials. The stale ones are the tall model's rows in `mcmaster-parts.csv` named above.

| File | Rows with no model part | By reason (a guess from the file, qty and the line's text) |
|---|---|---|
| assembly-tooling.csv | 33 | tool or fixture 33 |
| audit-prices.csv | 27 | alternative (qty 0) 5; other 12; stock for custom parts 10 |
| electrical-bom.csv | 97 | alternative (qty 0) 19; other 62; stale: line C5's notes retire it 7; stale: line S2's notes retire it 3; stock for custom parts 6 |
| fasteners.csv | 3 | other 3 |
| mcmaster-parts.csv | 43 | alternative (qty 0) 4; alternative in line G2 1; other 4; stale: line C6 no longer cites mcmaster-parts.csv 4; stale: line G1 no longer cites mcmaster-parts.csv 3; stale: line G7's notes retire it 1; stale: line G8's notes retire it 1; stale: line M1's notes retire it 2; stale: line M3 no longer cites mcmaster-parts.csv 6; stale: line M4's notes retire it 3; stale: line S4 no longer cites mcmaster-parts.csv 2; stale: line S9's notes retire it 6; stock for custom parts 6 |
| monitoring-bom.csv | 125 | alternative (qty 0) 3; other 104; stock for custom parts 18 |
| optics-bom.csv | 39 | alternative (qty 0) 17; other 17; stale: line L7's notes retire it 1; stock for custom parts 4 |
| options-mcmaster.csv | 20 | other 8; stale: line H1 no longer cites options-mcmaster.csv 5; stock for custom parts 7 |
| options-vendors.csv | 23 | alternative (qty 0) 6; stale: line A1 no longer cites options-vendors.csv 3; stale: line A2 no longer cites options-vendors.csv 3; stale: line H1 no longer cites options-vendors.csv 8; stale: line H2 no longer cites options-vendors.csv 3 |
| plate-materials.csv | 11 | plate-material options (study) 11 |
| robot-tooling.csv | 34 | robot cell 34 |
| safety-parts.csv | 28 | room safety, PPE or option 28 |
| seal-parts.csv | 17 | alternative (qty 0) 2; other 7; stock for custom parts 8 |
| vendor-lookups.csv | 30 | other 30 |
| vendor-parts.csv | 3 | other 3 |

Rows their own BOM line has retired (the tall model's parts, and parts moved to other lines):

| File | Line | Part numbers | Item |
|---|---|---|---|
| mcmaster-parts.csv | S9 | 5537T97 | T-Slotted Framing, Single 4-Slot Rail, Silver, 30 mm Square, Hollow |
| mcmaster-parts.csv | S9 | 5537T536 | T-Slotted Framing, Gusset Bracket for 30 mm High Rail, 1-3/16" Long |
| mcmaster-parts.csv | S9 | 5278N47 | Self-Aligning T-Slotted Framing Nuts with Spring Tab, Drop-in, for 30 mm Rail, M6 Thread Size |
| mcmaster-parts.csv | S9 | 5537T847 | T-Slotted Framing, Rail-to-Rail Hinge for 30 mm High Rail, Silver |
| mcmaster-parts.csv | S9 | 5537T419 | T-Slotted Framing, Black Plastic Pull Handle for 30 mm High Rail, 5-3/16" Long |
| mcmaster-parts.csv | S9 | 89155K135 | Oversized Multipurpose 6061 Aluminum Sheet, 1/2" Thick, 12" x 24" |
| mcmaster-parts.csv | G1 | 89155K135 | Oversized Multipurpose 6061 Aluminum Sheet, 1/2" Thick, 12" x 24" |
| mcmaster-parts.csv | G1 | 91292A137 | 18-8 Stainless Steel Socket Head Screw, M6 x 1 mm Thread Size, 20 mm Long, Fully Threaded |
| mcmaster-parts.csv | G1 | 91292A126 | 18-8 Stainless Steel Socket Head Screw, M5 x 0.8 mm Thread Size, 16 mm Long, Fully Threaded |
| mcmaster-parts.csv | G8 | 1165N11 | Viton O-ring cord, 0.070 in., 90A |
| mcmaster-parts.csv | M3 | 6638K11 | Ball Screw with Flange Ball Nut, M12 Thread Size, 300 mm Long Ball Screw |
| mcmaster-parts.csv | M3 | 6446K781 | High-Speed Precision Flexible Shaft Coupling for 3/8" x 8 mm Shaft Diameter, 1-11/32" Overall Length |
| mcmaster-parts.csv | M3 | 89895K623 | Smooth-Bore Seamless 304 Stainless Steel Tubing, 2-1/4" OD, 0.065" Wall Thickness |
| mcmaster-parts.csv | M3 | 1490N11 | Fluoroelastomer Rod Wiper for 1/2" Rod Diameter, MS28776-1 |
| mcmaster-parts.csv | M3 | 1240K129 | Tapped Linear Motion Shaft, Tapped on Both Ends, 440C Stainless Steel, 1/2" Diameter, 12" Long |
| mcmaster-parts.csv | M3 | 1465N1 | Wear Ring Stock for 0.250" Groove Width, 0.250" Wide x 0.063" Thick Seal |
| mcmaster-parts.csv | M1 | 9572K33 | V-Ring for 3/8" ID x 3/4" OD PTFE Stackable V-Ring Packing Seal |
| mcmaster-parts.csv | M1 | 9572K63 | One Male and One Female Adapter for 3/8" ID x 3/4" OD PTFE Stackable V-Ring Packing Seal |
| mcmaster-parts.csv | M4 | 8989K418 | Welded 304 Stainless Steel Tubing, 2" OD, 0.065" Wall Thickness |
| mcmaster-parts.csv | M4 | 4518K43 | Quick-Clamp High-Vacuum Fitting for Stainless Steel Tubing, for 2" Tube x Butt-Weld, 1-9/16" Long |
| mcmaster-parts.csv | M4 | 3487N257 | Force Sensor for Tension and Compression, S-Shape, 25-lb. Capacity |
| mcmaster-parts.csv | G7 | 4277T52 | Compact Nylon Pressure-Relief Valve for Air, 1/4 NPT Male |
| mcmaster-parts.csv | S4 | 7545K7 | Lens Cap for 22 mm Panel Cutout Diameter Oil-Resistant Panel Light with Screw Terminals |
| mcmaster-parts.csv | S4 | 1577T43 | Surface-Mount LED Stack Light, 3 Lights, 6-3/8" High |
| mcmaster-parts.csv | C6 | 7812K14 | Powder-Coated Steel Watertight Enclosure, Hinged Cover with Slotted Latch, 10" x 12" x 6", Gray |
| mcmaster-parts.csv | C6 | 7812K54 | 11" x 9" Steel Panel for Powder-Coated Steel Watertight Enclosure |
| mcmaster-parts.csv | C6 | 8961K15 | Steel DIN 3 Rail, 7.5mm Deep, 1m Long |
| mcmaster-parts.csv | C6 | 69915K54 | Liquid-Tight Plastic Cord Grip, Straight, for 0.2"-0.35" Cord OD, 1/2 NPT Thread, Nylon |
| options-mcmaster.csv | H1 | 6455N24 | Insertion Heater with Standard Wire Lead Covering for 1/4" Hole, 120V AC, 1-1/2" Long Heating Element, 50W |
| options-mcmaster.csv | H1 | 3618K422 | Insertion Heater with Standard Wire Lead Covering for 1/4" Hole, 120V AC, 1-1/2" Long Heating Element, 100W |
| options-mcmaster.csv | H1 | 5586N19 | Dual-Output Thermocouple Probe for Liquids and Gases, Type K/K, 6" Long x 1/8" Diameter Probe |
| options-mcmaster.csv | H1 | 3869K35 | Thermocouple Connector, Flat-Pin Mini, Male Connection, Type K, 400 Degree F Maximum |
| options-mcmaster.csv | H1 | 3869K34 | Thermocouple Connector, Flat-Pin Mini, Female Connection, Type K, 400 Degree F Maximum |
| options-vendors.csv | H1 | P-IH5-0069-24V | Industrial Heater (50W 24V), Bare Leads |
| options-vendors.csv | H1 | 24V option Standard Heater Cartridge 40W | Standard Heater Cartridge 40W |
| options-vendors.csv | H1 | RT240 | TCO FUSE 250 15A 240C AXIAL |
| options-vendors.csv | H1 | 100801 | 2 Pairs of Thermocouple pins and two Power Pins Feedthrough - KF50 |
| options-vendors.csv | H1 | 1205020022 | CIRC CBL 5POS RCPT TO WIRE 1.64' (Brad M12 Power L-Code; receptacle, male pins, panel mount, wire leads) |
| options-vendors.csv | H1 | 1205000300 | CIRC CBL 5POS PLUG TO WIRE 3.28' (Brad M12 Power L-Code; plug, female sockets, free-hanging, wire leads) |
| options-vendors.csv | H1 | SMPW-K-M | Miniature Thermocouple Connectors Flat Pin with Write-on Window (Type K, ANSI, male) |
| options-vendors.csv | H1 | SMPW-K-F | Miniature Thermocouple Connectors Flat Pin with Write-on Window (Type K, ANSI, female) |
| options-vendors.csv | H2 | CN708 | Temperature Limit Controller with Audible Buzzer and 15 Amp Relay (°C display, 24 Vac/Vdc supply) |
| options-vendors.csv | H2 | D1D12 | SSR RELAY SPST-NO 12A 0-100V |
| options-vendors.csv | H2 | LRS-350-24 | 24Vdc 14.6A, Power Supply, 24 Volts DC, 350 Watts |
| options-vendors.csv | A1 | E3NX-FA41 E3NX-FA41 2M | FIBER AMP 1-OUT PNP PW |
| options-vendors.csv | A1 | 3001300 | Beontag Ironside Micro NFC Tag | NXP NTAG213 |
| options-vendors.csv | A1 | SEN-15242 | SparkFun Qwiic Scale - NAU7802 |
| options-vendors.csv | A2 | 25-250 | 50.8mm Dia. 3mm Thick Uncoated, 1λ Fused Silica Window |
| options-vendors.csv | A2 | MX200 MX200 Series | MX200 Series: Compact C2D2, Universities and Labs (listed under Group E Metals, Immersion Separators) |
| options-vendors.csv | A2 | FSD75-AP-6H | ProSense liquid flow switch, spring-supported piston, 3/4in female NPT process connection, 0.26 to 6.6 GPM, Ou |
| electrical-bom.csv | C5 | P1-540 | Productivity1000 CPU, Ethernet, Modbus TCP |
| electrical-bom.csv | C5 | P1-16ND3 | 16-point 12-24 VDC input module |
| electrical-bom.csv | C5 | P1-08TD2 | 8-point 12-24 VDC sourcing output module, 1 A/pt |
| electrical-bom.csv | C5 | P1-04THM | 4-channel thermocouple module, 16-bit |
| electrical-bom.csv | C5 | P1-08ADL-1 | 8-channel 4-20 mA input module |
| electrical-bom.csv | C5 | P1-04ADL-2 | 4-channel 0-10 V input module (Pirani) |
| electrical-bom.csv | C5 | P1-04DAL-2 | 4-channel 0-10 V output module (blower speed) |
| electrical-bom.csv | S2 | HS5L-VC44M-G | Guard lock, spring lock / power to unlock, 1,400 N, 24 VDC |
| electrical-bom.csv | S2 | HS9Z-A51 | Straight actuator key for HS5L |
| electrical-bom.csv | S2 | HS6B-12B05 | Guard-position interlock, separate from the lock (2NC + 1NO) |
| optics-bom.csv | L7 | 29-631 | Chamber window, fused silica (Corning 7980), Ø100 x 8 mm, 1λ, YAG-BBAR coat (Rabs <= 0.25 % at 532 and 1064 nm |

