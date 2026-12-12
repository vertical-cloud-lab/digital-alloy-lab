# Safety gate for the desktop LPBF Pareto study

For [issue #386](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/386), from the planning run on
[PR #294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7644324606), 2026-12-12.
Sterling's first objective for an assemble-only desktop LPBF is safe operation, never traded away: a design that
fails the laser, gas, powder or electrical rules is off the front. This folder turns that into code that the other
eight runs call, and lists the ready-made safety parts with prices and lead times.

**Status (07:20 UTC):** `gate.py` 1.2 with its stable API, the rule list, tests, a first `options.csv` built from
prices already in the repo (each row keeps its own read time), and the 300 W hazard numbers for the box and for
bought enclosures (`nhz.py`). Live vendor reads and the approval path come in the next pushes. Nothing here has been
seen by BYU's Laser Safety Officer, EHS or Fire Marshal; it is a design gate, not an approval.

## Answer first

- **FT-1 as drawn, at 300 W, fails 11 rules, and every one has a cheap fix.** The laser gaps are a floor that a
  stalled beam can reach through the Ø100 window but nothing watches (LAS-13), a camera port with no stated OD
  (LAS-03), no PL estimate (LAS-07), no eyewear OD at 1070 nm (LAS-14) and no signs (LAS-16). The argon gap is two
  size-300 cylinders on one manifold, which can take CB 154 to 19.1 % O₂, with no alarm at the entry (GAS-01). The
  code gaps are IFC 2024 §319's: the printer must be listed to UL 2011 or field-evaluated (POW-11), it needs an
  operational permit (POW-12), and the powder needs combustibility data (POW-02). One circuit (1PA-12) is assigned to
  the Mastrex MX120 on sheet E1.0 (ELE-02), and nothing yet makes the assembled machine "acceptable" to OSHA (ELE-08).
- **`baseline()` is FT-1 with those fixes, and it passes.** Area runs describe only what their option changes and
  merge it onto the baseline with `with_changes()`.
- **Utah enforces the 2024 IFC since July 1, 2026** (HB 45, 2026). Its §319 makes any LPBF on argon "industrial"
  additive manufacturing (§319.2.1 item 4 excludes inert gas from the nonindustrial path). So a machine BYU assembles
  needs a **field evaluation by an approved agency** before powder (§319.3.2), where a UL 2011-listed machine
  needs only its installation checked. That is the biggest schedule cost of the assemble-only route: an estimated
  2–8 weeks after assembly.
- **§319.3.12 limits industrial AM to occupancies "associated with manufacturing operation".** CB 154 is a
  university lab. This applies to every LPBF, bought or assembled, so it doesn't move a design off the front, but it
  is the first question for the Fire Marshal.

## How the other runs call it

```python
import sys; sys.path.insert(0, "desktop-lpbf/pareto/safety"); import gate

r = gate.check(gate.with_changes({"enclosure": {"type": "commercial_class1", "class1_claim": "maker_certified",
                                                "rated_power_w": 500}}))
r["pass"], r["failed_rules"], r["approval_weeks"]
```

- `gate.check(design)` returns `pass`, the failed rules per area with the reason and the source, the approvals the
  design still needs (with week estimates), `approval_weeks` (`parallel`: the longest approval track, which runs
  alongside ordering and assembly and must end before first light; `after_assembly`: the steps that can only start
  once the machine is built, in series), and the laser and argon numbers it used.
- `gate.first_print_weeks(design, build_weeks)` turns your build time into weeks to first print:
  max(build, parallel approvals) + after-assembly steps. (Gate 1.1; 1.0's `before_order` key is kept as an alias.)
- `gate.baseline()` passes; `gate.ft1_as_drawn()` doesn't. `gate.with_changes(changes)` deep-merges onto the
  baseline. Missing keys fail closed ("not specified").
- `gate.bought_machine(name, listed_ul2011=..., class1_certified=..., interlock_pl=..., window_od_1070=...)` (1.2)
  describes a commercial machine from what its maker documents; anything left as `None` fails closed. An unlisted
  machine with no documents fails LAS-03, LAS-07 and LAS-13 and still needs a field evaluation.
- `gate.laser_numbers(power_w=...)`, `gate.beam_irradiance_w_cm2(power_w, distance_m)` (1.2),
  `gate.o2_after_release(...)`, `gate.o2_steady(...)` give the arithmetic. Windows and panels may carry a rating
  (`rated_w_cm2`, `rated_s`; 1.2): one that can see the direct or specular beam passes only if its rating covers the
  beam's irradiance at its distance for 100 s.
- The design schema is at the top of [`gate.py`](gate.py). The API is version 1.x: names and return shapes stay.
- From the shell: `python desktop-lpbf/pareto/safety/gate.py` (both reference designs), `--rules`, or a JSON file
  (with `"_merge_onto_baseline": true` to merge it).
- Tests: `python desktop-lpbf/pareto/safety/test_gate.py`.

## The rules

Each rule's source, and how it was read. Public sources were read on 2026-12-12. **Not read:** BYU's laser-safety
program page (BYU login), ANSI Z136.1 and Z136.9, IEC 60825-1 and -4, ISO 13849-1 and 14119, NFPA 660/484/652/77,
NFPA 79, UL 508A and UL 2011 (all paywalled or behind an account), and IFC 2024 §5307 (ICC's page returned 403).
Their working parts come from university manuals, PR 266's source log, makers' data sheets and code summaries, as
the "How it was read" column says.

<!-- BEGIN rules -->
| Rule | Area | Requirement | Source | How it was read |
|---|---|---|---|---|
| LAS-01 | laser | The beam is inside an opaque enclosure in operation (program rule: Class 1 in operation, Class 4 only for service). A clear polymer box or polymer glovebox is not a laser enclosure. | ANSI Z136.1-2022 (paywalled; working parts read through university manuals: NIU, Stanford) §4.3 engineering controls (enclosed beam path); ANSI Z136.9-2013 (manufacturing environments; paywalled, not read); IEC 60825-4 guards (paywalled); Edison review of Heriot-Watt's polymer box (fast-track README §3.7) | secondary |
| LAS-02 | laser | The design claims Class 1 in operation, either certified by the enclosure's maker for this laser power or by our own construction (then measured at every seam and window before first powder). | [21 CFR 1040.10(f)(1) protective housing; IEC 60825-1:2014 Class 1 (AEL 1.95 mW at 1070 nm, t > 100 s)](https://www.law.cornell.edu/cfr/text/21/1040.10) | read (CFR); IEC paywalled |
| LAS-03 | laser | Every window an eye can reach has OD at 1070 nm >= what it can see: the full beam's Class 1 OD if it can see the direct or specular beam (and a rating for the direct beam), else the diffuse OD at its distance. | ANSI Z136.1-2022 (paywalled; working parts read through university manuals: NIU, Stanford) §4.6 / Appendix optical density; IEC 60825-4 (window rating); OD = log10(H0/MPE) | secondary |
| LAS-04 | laser | The beam path is enclosed from the fiber to the plate, and the fiber ends in an affixed collimator or an interlocked connector (a bare fiber end is a ~20 m hazard). | [21 CFR 1040.10(f)(1); ANSI Z136.1-2022 (paywalled; working parts read through university manuals: NIU, Stanford) enclosed beam path; IPG YLR data sheet (affixed 5 mm collimator up to 400 W)](https://www.law.cornell.edu/cfr/text/21/1040.10) | read (CFR) |
| LAS-05 | laser | Every enclosure panel that opens without tools is interlocked so that opening it stops emission. | [21 CFR 1040.10(f)(2) safety interlocks](https://www.law.cornell.edu/cfr/text/21/1040.10) | read |
| LAS-06 | laser | Interlock devices are safety-rated: direct-opening (IEC 60947-5-1 Annex K), coded (ISO 14119) or guard-locking. Plain reed switches, microswitches and software do not count. | [ISO 14119:2024 and IEC 60947-5-1 Annex K (paywalled; Omron D4NS catalog read); control/README.md §2](https://www.fa.omron.co.jp/data_pdf/cat/d4ns_d4ns-sk_ds_e_9_9_csm1235.pdf) | secondary |
| LAS-07 | laser | A safety relay or safety controller (PL >= d) takes both channels and its outputs open the laser's hardware interlock loops; the guard function reaches PLr d (ISO 13849-1). Software may only request emission. | ISO 13849-1:2023 risk graph (paywalled; PLr estimated S2-F1-P2 = d); Omron G9SE data sheet (PLe/Cat 4); IPG YLR guide (two interlock loops) | secondary |
| LAS-08 | laser | Emission resumes only after a manual reset following an interlock trip or a power loss. | [21 CFR 1040.10(f)(10) manual reset; Omron G9SE-201 manual-reset input](https://www.law.cornell.edu/cfr/text/21/1040.10) | read |
| LAS-09 | laser | A removable key is needed to enable the laser. | [21 CFR 1040.10(f)(4) key control; ANSI Z136.1-2022 (paywalled; working parts read through university manuals: NIU, Stanford) Class 4 controls](https://www.law.cornell.edu/cfr/text/21/1040.10) | read |
| LAS-10 | laser | A visible emission indicator lights before and during emission. | [21 CFR 1040.10(f)(5) emission indicator; ANSI Z136.1-2022 (paywalled; working parts read through university manuals: NIU, Stanford) warning systems](https://www.law.cornell.edu/cfr/text/21/1040.10) | read |
| LAS-11 | laser | The laser has a remote interlock connector, and the chain is wired into it. | [21 CFR 1040.10(f)(3) remote interlock connector](https://www.law.cornell.edu/cfr/text/21/1040.10) | read |
| LAS-12 | laser | An emergency stop removes laser enable, motion and heat. | NFPA 79 §10.7 / ISO 13850 (paywalled, not read); PR 266 safety.md §4.4 | not read (paywalled) |
| LAS-13 | laser | A stalled or misdirected beam can't burn out: every surface reachable through the process window is thick metal (>= 6 mm Al, >= 3 mm steel or Cu) or watched by a stray-beam sensor in the safety chain. | IEC 60825-4 passive and active guards (paywalled); PR 266 safety_calcs.py §2 burn-through screening; MIT stray-beam thermistors (Griggs et al. 2022, via Edison) | secondary |
| LAS-14 | laser | Service with the guard open is Class 4: eyewear OD at 1070 nm >= the alignment power's OD, a temporary controlled area and a written SOP (alignment with the guide laser or the lowest stable power). | ANSI Z136.1-2022 (paywalled; working parts read through university manuals: NIU, Stanford) §4.4 (controlled area), §4.6 (PPE), alignment procedures; ANSI Z136.9-2013 (manufacturing environments; paywalled, not read) | secondary |
| LAS-15 | laser | The laser is registered with BYU's laser safety program before first light. | [BYU Risk Management and Safety, Laser Safety program (page needs a BYU login; not read)](https://risk.byu.edu/ehs/shp/laser-safety) | not read (login) |
| LAS-16 | laser | Warning signs and labels are on the machine and at the room or area entry. | [21 CFR 1040.10(g) labels; ANSI Z136.1-2022 (paywalled; working parts read through university manuals: NIU, Stanford) §4.7 signs](https://www.law.cornell.edu/cfr/text/21/1040.10) | read (CFR) |
| GAS-01 | gas | Where a release can make the space O2-deficient, a fixed O2 monitor alarms at 19.5 % or higher, audibly and visibly inside and at the entry, and its relay closes the argon supply. | [IFC 2024 §319.3.9 -> §5307 (ventilation or gas detection for asphyxiant gases; §5307 text not read, ICC page 403); OSHA 29 CFR 1910.134(b) (19.5 %); CGA P-1 / SB-2 practice (paywalled)](https://gocodebook.com/library/us/ca/ca-fire-code/chapter-3-general-requirements/section-319-additive-manufacturing-3d-printing) | read (§319.3.9); §5307 not read |
| GAS-02 | gas | A full release of every connected cylinder can't take the space below 16 % O2 (below 19.5 % only with GAS-01's detection), and a supply leak at its maximum flow is stopped by the monitor or diluted by confirmed ventilation. | OSHA 29 CFR 1910.134(b); IFC 2024 §5307 (not read); program rule from PR 266 safety.md §5 (LBNL effects table) | secondary |
| GAS-03 | gas | Process exhaust goes to the building exhaust or outdoors, unless the room's confirmed fresh air keeps it >= 19.5 % through a whole build. | [IFC 2024 §319.3.9 (ventilation); FT-1 day-0 plan (exhaust to the building exhaust)](https://gocodebook.com/library/us/ca/ca-fire-code/chapter-3-general-requirements/section-319-additive-manufacturing-3d-printing) | read (§319.3.9) |
| GAS-04 | gas | Cylinders are secured against falling, with a regulator rated for the cylinder and the gas (CGA 580 for argon); use the smallest cylinder that does the job. | IFC 2024 §5303.5.3 (not read); BYU chemical hygiene plan (smallest cylinder, strap or chain; read by PR 266) | secondary |
| GAS-05 | gas | The chamber can't be pressurized past its rating: a rated relief, a vent that can't be closed, or a pressure switch in the supply chain. | Design rule (FT-1 README: blocked exhaust takes the box from +10 to +22 mbar in 0.23 s; structural FEA, door opens at +22 mbar) | repo |
| GAS-06 | gas | With reactive metal powder, chamber O2 is measured in ppm and lasing needs it below the set point. | [IFC 2024 §319.3.6 -> NFPA 484 (AM provisions, paywalled); industry practice (LPBF makers interlock lasing on chamber O2)](https://gocodebook.com/library/us/ca/ca-fire-code/chapter-3-general-requirements/section-319-additive-manufacturing-3d-printing) | secondary |
| GAS-07 | gas | The exhaust passes a HEPA filter before it leaves the machine (condensate stays in a filter that can be changed under argon). | [IFC 2024 §319.3.7 (ancillary equipment approved for combustible powders); NFPA 484 (not read)](https://gocodebook.com/library/us/ca/ca-fire-code/chapter-3-general-requirements/section-319-additive-manufacturing-3d-printing) | read (§319.3.7) |
| POW-01 | powder | A dust hazard analysis (DHA) covers the powder, the machine and its filter before first powder. | NFPA 660 (2025) Ch. 7 (DHA) and Ch. 22 (metals, 22.15 AM), which absorbed NFPA 652 and 484 (paywalled; free read needs an NFPA account) | not read (account) |
| POW-02 | powder | The powder's combustibility is tested (or test data accepted by the fire code official). | [IFC 2024 §319.3.4 powder evaluation (NFPA 484 or 652 tests)](https://gocodebook.com/library/us/ca/ca-fire-code/chapter-3-general-requirements/section-319-additive-manufacturing-3d-printing) | read |
| POW-03 | powder | Powder is loaded and unloaded in a glovebox, glove bag or enclosed transfer; never poured open. | NFPA 660 Ch. 22 (not read); FT-1 plan (glovebox); PR 266 safety.md §7 | secondary |
| POW-04 | powder | Every conductive part in the powder path is bonded and grounded. | NFPA 77 and NFPA 660 Ch. 22 (paywalled; values as usually quoted, PR 266 safety.md §7.3) | not read (paywalled) |
| POW-05 | powder | Cleanup uses a vacuum listed for combustible metal dust (Class II Div 1 Group E) or a wet separator; never a shop vacuum. | [IFC 2024 §319.3.7 (vacuuming equipment designed and approved); NFPA 660 Ch. 22 (not read)](https://gocodebook.com/library/us/ca/ca-fire-code/chapter-3-general-requirements/section-319-additive-manufacturing-3d-printing) | read (§319.3.7) |
| POW-06 | powder | A Class D extinguisher is within 75 ft of travel; no water on a metal fire. | NFPA 10 Class D travel distance (paywalled; BYU Fire Marshal: 'an extinguisher within 75 feet', read by PR 266) | secondary |
| POW-07 | powder | Inventory: at 5 lb (2.27 kg) or more, notify the local emergency response agency and keep a written emergency plan; stay within the IFC Chapter 50 maximum allowable quantities. | [NFPA 660 22.10.1.1 (as quoted in FT-1 day0/README.md); IFC 2024 §319.3.8](https://gocodebook.com/library/us/ca/ca-fire-code/chapter-3-general-requirements/section-319-additive-manufacturing-3d-printing) | secondary |
| POW-08 | powder | The filter and condensate are changed under argon and bagged out, or passivated by a written controlled procedure. | EOS condensate notice and Sintavia practice (via PR 266 safety.md §7.2); NFPA 660 (not read) | secondary |
| POW-09 | powder | Anyone opening the chamber or handling powder outside the glovebox is in BYU's respiratory protection program. | [OSHA 29 CFR 1910.134](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.134) | read |
| POW-10 | powder | Powder is stored in closed, labeled, grounded containers, away from water. | NFPA 660 Ch. 22 (not read); PR 266 safety.md §7.3 | secondary |
| POW-11 | powder | The printer is listed to UL 2011, or approved after a field evaluation by an approved agency. | [IFC 2024 §319.3.2 (an LPBF on argon is 'industrial': §319.2.1 item 4 excludes inert gas)](https://gocodebook.com/library/us/ca/ca-fire-code/chapter-3-general-requirements/section-319-additive-manufacturing-3d-printing) | read |
| POW-12 | powder | An operational permit from the fire code official before industrial AM begins. | [IFC 2024 §319.3.1](https://gocodebook.com/library/us/ca/ca-fire-code/chapter-3-general-requirements/section-319-additive-manufacturing-3d-printing) | read |
| POW-13 | powder | Industrial AM only in an occupancy associated with manufacturing and within Chapter 50 quantities: the Fire Marshal's reading for a university lab (Group B) is needed for any LPBF, bought or assembled. | [IFC 2024 §319.3.12](https://gocodebook.com/library/us/ca/ca-fire-code/chapter-3-general-requirements/section-319-additive-manufacturing-3d-printing) | read |
| ELE-01 | electrical | Each circuit's continuous load is <= 80 % of its breaker, and each cord-and-plug load <= 80 % of its receptacle (16 A on a 20 A circuit). | NFPA 70 (NEC 2023) 210.19(A), 210.20(A), 210.21(B)(2) (free read needs an NFPA account; as usually quoted) | secondary |
| ELE-02 | electrical | Every circuit the design uses is free: not assigned to another instrument on R4939's sheet E1.0 unless Facilities confirms it, or new. | CB 154 sheet E1.0 (fast-track day0/cb154-facility.md) | repo |
| ELE-03 | electrical | The control panel is UL 508A listed, or built to UL 508A practice (listed parts, branch protection, SCCR marked) and accepted by field evaluation or OSHA's custom-equipment route. | NEC 409 (industrial control panels; not read); UL 508A (paywalled) | not read (paywalled) |
| ELE-04 | electrical | All exposed metal is bonded to the equipment grounding conductor. | NEC 250.4, 250.110 (not read); NFPA 79 Ch. 8 (not read) | not read (paywalled) |
| ELE-05 | electrical | Energy isolation can be locked out: a lockable disconnect, or a cord and plug under the servicer's exclusive control. | [OSHA 29 CFR 1910.147(a)(2)(iii)(A)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.147) | read |
| ELE-06 | electrical | Heaters have an independent, latching over-temperature limit. | PR 266 safety.md §8 design rule (CN708 latching limit and 240 °C cutoff); NFPA 79 (not read) | repo |
| ELE-07 | electrical | The safety circuit runs on a limited-energy 24 VDC supply with the relay maker's fusing. | Omron G9SE data sheet (24 VDC supply, fuse); NEC 725 Class 2 (not read) | secondary |
| ELE-08 | electrical | The assembled machine is 'acceptable' to OSHA: listed, field-evaluated, or custom-made equipment with test data the employer keeps. | [OSHA 29 CFR 1910.303(a) and 1910.399 'Acceptable' (c)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.399) | read |
<!-- END rules -->

## FT-1 as drawn against the gate, and the fixes

`python desktop-lpbf/pareto/safety/gate.py`:

<!-- BEGIN asdrawn -->
| Rule | Why FT-1 as drawn fails | Fix in `baseline()` (option id) |
|---|---|---|
| LAS-03 | camera port: OD at 1070 nm not specified | camera port window with OD >= 6 at 1070 nm behind a baffle so it sees no specular beam, or a camera housing that covers the port with tools [SAF-WIN-CAM] |
| LAS-07 | achieved PL for the guard function not estimated | estimate the achieved PL for the lid function (one D4NS with fault exclusion + G9SE-201 -> PL d) and record it |
| LAS-13 | surfaces reachable through the window are 'unknown': add a thick beam-catch plate or a stray-beam sensor in the chain | run the CAD's beam-hit check over the card's full ±88.9 mm field through the Ø90 window; if the feed tube or the floor in front of the deck is reachable, add a 1/4 in. 6061 beam-catch strip over them [SAF-BEAMCATCH] |
| LAS-14 | eyewear OD at 1070 nm or the alignment power not specified | eyewear with OD >= 5 at 1070 nm (the LG1's OD checked, or OD 7+ eyewear) [SAF-EYEWEAR] |
| LAS-16 | no signs or labels | Class 4 signs and labels [SAF-SIGNS] |
| GAS-01 | a full release (19.0 m3) takes the space to 19.1 % O2 and the fixed monitor is missing or incomplete (alarm >= 19.5 %, entry alarm, relay closing the supply) | horn/strobe at the entry on the OX-6's relay [SAF-O2-STROBE] |
| POW-02 | no combustibility data planned | send published AlSi10Mg combustibility data to the Fire Marshal (test only if asked) |
| POW-11 | not listed and no field evaluation planned | plan a field evaluation of the assembled machine [SAF-FIELD-EVAL] |
| POW-12 | no operational permit planned | apply for the IFC §319.3.1 operational permit |
| ELE-02 | 1PA-12 is assigned to Mastrex MX120 (planned) on E1.0; Facilities hasn't confirmed it is free | Facilities confirms 1PA-12 is free (the MX120 wasn't bought) and runs a new 20 A circuit for circuit B, or frees a second assigned circuit |
| ELE-08 | no route to OSHA acceptance | keep a custom-equipment test record (OSHA 1910.399) or use the field evaluation |

`baseline()`: **PASS**. Approvals it still needs (all estimates, weeks low / expected / high):

| Need | Who | Weeks | When |
|---|---|---|---|
| Measure accessible emission at every seam and window at full power (power meter), with the LSO | lab + LSO | 0.2 / 0.5 / 1 | after assembly (in series) |
| Write the Class 4 service/alignment SOP and the operating SOP (template from BYU's metal-AM lab) | lab | 0.5 / 1 / 2 | in parallel with ordering and assembly |
| BYU laser safety program: register the laser, approve the SOP and service rules, walk through before first light | BYU RMS (laser safety) | 1 / 2 / 4 | in parallel with ordering and assembly |
| Connect the machine's exhaust to the building exhaust (duct and a flow check) | BYU Physical Facilities | 1 / 3 / 6 | in parallel with ordering and assembly |
| Dust hazard analysis for the powder, the machine and its filter (NFPA 660 Ch. 7) | lab + EHS | 1 / 3 / 6 | in parallel with ordering and assembly |
| EHS confirms its aluminum approval covers this machine's powder steps, PPE and storage | BYU RMS (EHS) | 1 / 2 / 4 | in parallel with ordering and assembly |
| Powder combustibility data for the fire code official (IFC §319.3.4): published AlSi10Mg data if accepted, else a lab test (Kst, MIE) | lab / test lab | 0 / 2 / 8 | in parallel with ordering and assembly |
| Respirator medical clearance and fit test in BYU's respiratory protection program | BYU RMS | 1 / 2 / 4 | in parallel with ordering and assembly |
| Field evaluation of the assembled machine by an approved agency (IFC §319.3.2), requested after assembly: scheduling, the visit, and rework if it fails | an NRTL or NFPA 790 field evaluation body, booked by BYU | 1.5 / 3 / 8 | after assembly (in series) |
| IFC §319.3.1 operational permit and the §319.3.12 occupancy reading from the fire code official | BYU Fire Marshal Office | 1 / 3 / 8 | in parallel with ordering and assembly |
| Facilities confirms an assigned CB 154 circuit is free | BYU Physical Facilities | 0.5 / 1 / 2 | in parallel with ordering and assembly |
| New branch circuit in CB 154 (revision to work order R4939) | BYU Physical Facilities | 2 / 4 / 8 | in parallel with ordering and assembly |
| OSHA 1910.399 custom-equipment test record: grounding continuity, insulation, interlock proof tests | lab | 0.2 / 0.5 / 1 | after assembly (in series) |

The longest approval track runs 4 weeks (range 2–8) alongside ordering and assembly; after assembly the steps add 4.0 weeks (range 1.9–10).
<!-- END asdrawn -->

## Numbers at 300 W, for the box and a bought enclosure

From [`nhz.py`](nhz.py) → [`out/nhz-300w.md`](out/nhz-300w.md) and [`out/nhz-300w.csv`](out/nhz-300w.csv): PR 266's
method (`safety_calcs.py` §1–3) with the YLR-300-AC and FT-1's optics (5 mm beam, f = 254 mm, M² 1.1). All
screening estimates; the LSO's evaluation and a burn test decide.

<!-- BEGIN numbers -->
### A. Hazard numbers at 300 W (for the LSO)

| Quantity | Value | Basis |
|---|---|---|
| MPE, eye, t >= 10 s | 5.0 mW/cm² | Z136.1 via the NIU manual (PR 266) |
| MPE, skin, t >= 10 s | 1.0 W/cm² | same |
| Class 1 accessible emission limit (MPE x 7 mm pupil) | 1.92 mW | derived; IEC 60825-1:2014 gives 1.95 mW at 1070 nm |
| Focused spot (1/e² diameter), Rayleigh range | 76 µm, 3.9 mm | Gaussian, M² 1.1 |
| Peak irradiance at focus | 1.3e+07 W/cm² | same |
| NHZ, collimated 5 mm beam (head off) | 9.2 km | divergence 0.30 mrad full |
| NHZ, direct beam through the f-theta, from the focus | 140 m | 19.7 mrad full angle |
| NHZ, specular off a bare Al plate (R 0.9) | 133 m | from the focus |
| NHZ, fiber end if the collimator came off | 20 m | 140 mrad full angle; the YLR-300-AC's collimator is affixed, so this needs a broken fiber |
| NHZ, diffuse off powder (rho 0.5 / rho 1) | 0.98 / 1.38 m | Lambertian, normal viewing |
| Eyewear OD, direct 300 W / specular 270 W | >= 5.2 / >= 5.1 | OD = log10(H0/MPE), 7 mm pupil |
| Eyewear OD, alignment at 30 W (10 %) | >= 4.2 | same; IPG states no minimum stable power on the sheet read |
| Eyewear OD, alignment at 3 W (1 %) | >= 3.2 | same; IPG states no minimum stable power on the sheet read |
| Energy on a stationary spot before the beam stops: RTC /STOP via K3 and the laser gate | 0.3 J | P x t |
| Energy on a stationary spot before the beam stops: G9SE outputs open (15 ms) | 4.5 J | P x t |
| Energy on a stationary spot before the beam stops: laser removes diode power (IPG guide, 500 ms) | 150.0 J | P x t |

### B. What a stalled beam can reach in the box

| Quantity | Value | Basis |
|---|---|---|
| Reach from the lens axis toward the front (-y), powder plane, k 0.86 | 89 mm | chief ray through the Ø90 window's edge (offset 11 mm to -y), capped by the card's ±88.9 mm |
| Reach toward the front (-y) at the deck/floor, 52.7 mm lower, k 0.86 | 105 mm | same ray, continued |
| Reach from the lens axis toward the front (-y), powder plane, k 0.58 | 86 mm | chief ray through the Ø90 window's edge (offset 11 mm to -y), capped by the card's ±88.9 mm |
| Reach toward the front (-y) at the deck/floor, 52.7 mm lower, k 0.58 | 96 mm | same ray, continued |
| Deck's front edge / argon feed tube / box wall (y) | -77.5 / -88 / -150 mm | cad/README.md; P['box_in'] |
| Reading | the beam can reach past the deck's front edge, onto the feed tube and the 1.9 mm floor, unless the well block, nozzle or hopper shadow it | check with the CAD's beam-hit test over the card's full field |
| 304 stainless 1.9 mm (Saginaw box wall and floor), 52.7 mm past focus (w 0.52 mm, 70605 W/cm²) | t_1D >= 0.034 s; melts at cold absorptance | PR 266 §2 screening: t_1D a lower bound, steady state at cold/hot absorptance |
| 304 tube wall 0.9 mm (3/8 in. argon feed tube), 52.7 mm past focus (w 0.52 mm, 70605 W/cm²) | t_1D >= 0.016 s; melts at cold absorptance | PR 266 §2 screening: t_1D a lower bound, steady state at cold/hot absorptance |
| 6061 9.5 mm (FT-1's deck, MK-01), 52.7 mm past focus (w 0.52 mm, 70605 W/cm²) | t_1D >= 0.084 s; does not melt (steady state) | PR 266 §2 screening: t_1D a lower bound, steady state at cold/hot absorptance |
| 6061 6.35 mm (beam-catch plate), 52.7 mm past focus (w 0.52 mm, 70605 W/cm²) | t_1D >= 0.056 s; does not melt (steady state) | PR 266 §2 screening: t_1D a lower bound, steady state at cold/hot absorptance |
| Lid underside, specular 0.9 x 300 W from a flat plate, 164 mm up (w 1.61 mm, 6609 W/cm²) | t_1D >= 0.37 s; melts at cold absorptance | the specular return goes back up through the window into the watched beam tube; the lid sees it only at the window's edge |
| Box walls, diffuse (rho 0.5) at 150 mm | 212 mW/cm² | harmless to steel; this is what a viewing window sees |

### C. Window OD: the box and a bought enclosure

| Quantity | Value | Basis |
|---|---|---|
| Box camera port, sees the direct or specular beam, 0.17 m | OD >= 5.2 | 7 mm aperture behind the window; Lambertian rho 1 for diffuse |
| Box camera port behind a baffle, diffuse only, 0.17 m | OD >= 1.8 | 7 mm aperture behind the window; Lambertian rho 1 for diffuse |
| Bought enclosure window, direct beam, 0.3 m | OD >= 5.2 | 7 mm aperture behind the window; Lambertian rho 1 for diffuse |
| Bought enclosure window, direct beam, 0.6 m | OD >= 4.9 | 7 mm aperture behind the window; Lambertian rho 1 for diffuse |
| Bought enclosure window, diffuse only, 0.5 m | OD >= 0.9 | 7 mm aperture behind the window; Lambertian rho 1 for diffuse |
| Irradiance on a window in the direct beam at 0.17 m (box) | 6818 W/cm² | peak, Gaussian; a polymer laser window rated for diffuse light burns through at this level, so it must not see the beam |
| ... at 0.3 m (bought enclosure) | 2190 W/cm² | peak, Gaussian; a polymer laser window rated for diffuse light burns through at this level, so it must not see the beam |
| ... at 0.6 m (bought enclosure) | 548 W/cm² | peak, Gaussian; a polymer laser window rated for diffuse light burns through at this level, so it must not see the beam |

### D. A bought enclosure whose walls can see the beam (no window aperture in the way)

| Quantity | Value | Basis |
|---|---|---|
| cold-rolled steel 1.2 mm (typical cabinet panel) at 0.3 m (w 3.0 mm, 2190 W/cm²) | t_1D >= 0.71 s; melts once absorptance rises | PR 266 §2 screening |
| 304 stainless 1.9 mm (Saginaw box wall and floor) at 0.3 m (w 3.0 mm, 2190 W/cm²) | t_1D >= 1.1 s; melts at cold absorptance | PR 266 §2 screening |
| cold-rolled steel 1.2 mm (typical cabinet panel) at 0.6 m (w 5.9 mm, 548 W/cm²) | t_1D >= 2.9 s; melts once absorptance rises | PR 266 §2 screening |
| 304 stainless 1.9 mm (Saginaw box wall and floor) at 0.6 m (w 5.9 mm, 548 W/cm²) | t_1D >= 4.4 s; melts at cold absorptance | PR 266 §2 screening |
| Reading | a cabinet's sheet-steel walls hold a stationary 300 W beam for seconds at most by this screen, so a bought enclosure counts as a passive guard only with the maker's IEC 60825-4 rating at >= 300 W, or with the beam held inside an inner opaque chamber (as in the box) | estimate |

### E. Argon in CB 154 (well mixed, no fresh-air credit)

| Quantity | Value | Basis |
|---|---|---|
| CB 154, 9 ft ceiling (assumed) (206 m³): machine inventory, 24 L | 20.9 % O₂ | 20.9 exp(-V_gas/V_space) |
| CB 154, 9 ft ceiling (assumed) (206 m³): size-80 cylinder, 2.3 m³ | 20.7 % O₂ | 20.9 exp(-V_gas/V_space) |
| CB 154, 9 ft ceiling (assumed) (206 m³): size-300 cylinder, 9.5 m³ | 20.0 % O₂ | 20.9 exp(-V_gas/V_space) |
| CB 154, 9 ft ceiling (assumed) (206 m³): two size-300 on one manifold, 19 m³ | 19.1 % O₂ | 20.9 exp(-V_gas/V_space) |
| CB 154, 9 ft ceiling (assumed) (206 m³): one build's purge vented in, 86 L/min x 4.1 h | 18.9 % O₂ | 20.9 exp(-V_gas/V_space) |
| CB 154, 9 ft ceiling (assumed) (206 m³): 180 L liquid cylinder, ~143 m³ | 10.4 % O₂ | 20.9 exp(-V_gas/V_space) |
| CB 154, 12 ft ceiling (275 m³): machine inventory, 24 L | 20.9 % O₂ | 20.9 exp(-V_gas/V_space) |
| CB 154, 12 ft ceiling (275 m³): size-80 cylinder, 2.3 m³ | 20.7 % O₂ | 20.9 exp(-V_gas/V_space) |
| CB 154, 12 ft ceiling (275 m³): size-300 cylinder, 9.5 m³ | 20.2 % O₂ | 20.9 exp(-V_gas/V_space) |
| CB 154, 12 ft ceiling (275 m³): two size-300 on one manifold, 19 m³ | 19.5 % O₂ | 20.9 exp(-V_gas/V_space) |
| CB 154, 12 ft ceiling (275 m³): one build's purge vented in, 86 L/min x 4.1 h | 19.4 % O₂ | 20.9 exp(-V_gas/V_space) |
| CB 154, 12 ft ceiling (275 m³): 180 L liquid cylinder, ~143 m³ | 12.4 % O₂ | 20.9 exp(-V_gas/V_space) |
| containment enclosure (~1,300 ft³) (37 m³): machine inventory, 24 L | 20.9 % O₂ | 20.9 exp(-V_gas/V_space) |
| containment enclosure (~1,300 ft³) (37 m³): size-80 cylinder, 2.3 m³ | 19.7 % O₂ | 20.9 exp(-V_gas/V_space) |
| containment enclosure (~1,300 ft³) (37 m³): size-300 cylinder, 9.5 m³ | 16.1 % O₂ | 20.9 exp(-V_gas/V_space) |
| containment enclosure (~1,300 ft³) (37 m³): two size-300 on one manifold, 19 m³ | 12.5 % O₂ | 20.9 exp(-V_gas/V_space) |
| containment enclosure (~1,300 ft³) (37 m³): one build's purge vented in, 86 L/min x 4.1 h | 11.8 % O₂ | 20.9 exp(-V_gas/V_space) |
| containment enclosure (~1,300 ft³) (37 m³): 180 L liquid cylinder, ~143 m³ | 0.4 % O₂ | 20.9 exp(-V_gas/V_space) |
| CB 154, 9 ft ceiling (assumed): time to 19.5 % with 86 L/min going into it | 2.8 h | no ventilation |
| CB 154, 12 ft ceiling: time to 19.5 % with 86 L/min going into it | 3.7 h | no ventilation |
| containment enclosure (~1,300 ft³): time to 19.5 % with 86 L/min going into it | 0.5 h | no ventilation |
<!-- END numbers -->

Argon, CB 154 as one 206 m³ space (25.8 × 31.4 ft from the public plan, with an **assumed** 9 ft ceiling) and no
fresh-air credit: one size-300 cylinder (9.5 m³) released takes it to 20.0 % O₂, two to 19.1 %; one build's argon
(86 L/min for 4.1 h, 21 m³) vented into the room would leave 18.9 %. Inside the ~37 m³ containment enclosure, one
cylinder gives 16.2 %, so **cylinders stay outside the containment enclosure**.

## Files

| File | What it is |
|---|---|
| [`gate.py`](gate.py) | the gate: rules, design schema, reference designs, laser and argon arithmetic |
| [`test_gate.py`](test_gate.py) | tests of the API shape and of each area's rules |
| [`options.py`](options.py) → [`options.csv`](options.csv) | every safety option, in the shared format (`area = safety`) |
| [`out/bundles.json`](out/bundles.json) | the baseline's safety parts, as drawn and with the fixes |

## Limits

- The gate checks a design description, not hardware. A pass means the design has what the rules ask for; the
  LSO, EHS and the Fire Marshal decide.
- PL d as the required level for the lid function is our ISO 13849-1 risk-graph estimate (S2, F1, P2).
- The burn-through, O₂ and approval-time numbers are estimates, labeled as such in the tables.
