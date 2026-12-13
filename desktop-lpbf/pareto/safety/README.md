# Safety gate for the desktop LPBF Pareto study

For [issue #386](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/386), from the planning run on
[PR #294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7644324606), 2026-12-12.
Sterling's first objective for an assemble-only desktop LPBF is safe operation, never traded away: a design that
fails the laser, gas, powder or electrical rules is off the front. This folder turns that into code that the other
eight runs call, and lists the ready-made safety parts with prices and lead times.

**Status (12:09 UTC):** `gate.py` 1.15, which fails closed after eight independent reviews, screens beam-catch plates
at the laser's power, credits a non-reactive powder only by a closed list of names (1.12) and rates panels and windows
with the EN 12254 beam-size factor (1.13, from PR 419), with its stable API, the rule list and tests; `options.csv` v2 with 77 safety options, 63 of them priced from today's vendor reads
([`reads/`](reads)), each one checked by the gate; the 300 W hazard numbers for the box and for bought enclosures
(`nhz.py`); the chamber run's 18 architectures through the gate; what assembling changes, the approval path in weeks,
and the day-0 requests (written, not sent). Nothing here has been seen by BYU's Laser Safety Officer, EHS or Fire
Marshal; it is a design gate, not an approval. What each gate version changed for callers is in
[Version notes](#version-notes-what-each-gate-version-changed-for-callers) at the end.

## Answer first

- **FT-1 as drawn, at 300 W, fails 10 rules, and every one has a cheap fix.** The laser gaps are a floor that a
  stalled beam can reach through the window (Ø90 clear) but nothing watches (LAS-13), a camera port with no stated OD
  (LAS-03), no PL estimate (LAS-07) and no signs (LAS-16). FT-1's LG1 glasses read OD 7+ at 950–1080 nm today, so
  eyewear passes. The argon gap is two size-300 cylinders on one manifold, which can take CB 154 to 19.1 % O₂, with
  no alarm at the entry (GAS-01). The code gaps are IFC 2024 §319's: the printer must be listed to UL 2011 or
  field-evaluated (POW-11), it needs an operational permit (POW-12), and the powder needs combustibility data
  (POW-02). One circuit (1PA-12) is assigned to the Mastrex MX120 on sheet E1.0 (ELE-02), and nothing yet makes the
  assembled machine "acceptable" to OSHA (ELE-08).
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
- **FT-1's safety items with the fixes cost an expected $16,419 (range $11,144–33,904, tax and shipping in).** The
  parts are $8,119 ($7,544–8,904) and all arrive within 14 days of ordering (17 at worst). The longest is the NoIR camera
  window, which is made to order; Kentek's ACR-A5151G has the same rating at 1070 nm, is in stock, and costs $61
  against $203. The rest is the field evaluation (an estimated $2,500–20,000), a new circuit and the exhaust run, all
  estimates ([`out/bundles.json`](out/bundles.json)). As drawn, without the fixes, it is $8,364.
- **Approvals, not parts, set the time to first print.** With a 4-week build, the gate's estimate is 9 weeks to first
  print for the assembled machine (6.5 if the field evaluation is booked during procurement), against 5 for a machine
  listed to UL 2011 and certified Class 1 by its maker. Every one of these numbers is an estimate (see "What
  assembling, rather than buying, changes").
- **CB 154 already has** the LC Technology glovebox, the explosion-proof vacuum on its 35 CFM air line, cylinder
  racks from the atomizer's work order (if a place is free) and the building exhaust close by. The containment
  enclosure's dehumidifier air doesn't count as argon dilution: one size-300 cylinder released into it leaves 16.1 % O₂.
- **Eight ready-made swaps fail the gate:**
  - a fiber-marker cover (no OD, no Class 1, thin walls);
  - Thorlabs fabric panels at 300 W;
  - an enclosure of LSI hardwall sheets 0.3 m from the focus (since 1.13; next bullet);
  - OD 5 glasses (they cover 30 W alignment, not the full beam);
  - a key switch whose key comes out in ON;
  - a window film whose OD at 1070 nm isn't established;
  - a flow orifice after the regulator (at cylinder pressure it passes ~3,600 L/min);
  - a 3 psig line relief used as the box's relief.
- **No seller publishes a price for a Class 1 enclosure rated for 300 W, and LSI's hardwall sheets don't make one at
  desktop size.** The sheets are rated 4,000 W/cm² for 100 s with a 1 mm beam. A stalled 300 W beam 0.3 m past the
  focus is 2,190 W/cm² at its peak but 4.2 mm wide, and with the EN 12254 beam-size factor that PR 419 uses for its
  barriers it counts as 12,586 W/cm² (gate 1.13). The sheets hold from about 1.16 m past the focus, an enclosure about
  2.3 m across, which wasn't priced. Gates 1.2–1.12 passed the $2,756 build at 0.3 m. At 0.3 m it would pass if LSI
  confirms the rating for a beam of 2.6 mm or more, and `day0/requests.md` asks. A maker-certified enclosure
  (Lasermet's panels: 17,000 W/cm² for 100 s) still passes, at an estimated $4,500–30,000.
- **The direct beam's NHZ at 300 W is 199 m, not 140 m** ([`out/nhz-300w.md`](out/nhz-300w.md)). Z136.1's formula
  takes 1/e beam angles; FT-1's `day0/lso_numbers.py` (and this gate before 1.6) gave it 1/e² angles, which puts
  every NHZ √2 short. Either way the whole room is inside it, so the controlled area, eyewear and interlocks don't
  change, but the numbers sent to the LSO should be the corrected ones.
- **Of the chamber run's 18 architectures, 13 pass the gate as described and 4 more pass with FT-1's $39 beam-catch
  plate.** Those four (CH-08, CH-10, CH-12, CH-15) count on 3–4.8 mm 304 stainless walls to stop a stalled beam,
  which by PR 266's own screening hold only to 140–250 W. The acrylic glovebox (CH-11) fails the opaque-wall and
  interlocked-panel rules (LAS-01, LAS-05). See "The chamber run's architectures through the gate".
- **FT-1's calorimetric beam dump (L9, EKSMA 990-0820) is out of stock.** Thorlabs' LB2L ($507.50, 500 W with water)
  ships today.


## How the other runs call it

```python
import sys; sys.path.insert(0, "desktop-lpbf/pareto/safety"); import gate

r = gate.check(gate.with_changes({
    "enclosure": {"type": "commercial_class1", "class1_claim": "maker_certified", "rated_power_w": 500,
                  # 1.6: a new enclosure type restates what depends on it, or LAS-00 fails
                  "wall_material": "steel", "wall_thickness_mm": None, "scan_cone_surfaces": "thick_metal",
                  "scan_cone_material": None, "scan_cone_thickness_mm": None,   # 1.7 (the maker's certification covers it)
                  "beam_path_enclosed": True, "windows": [],
                  "access_panels": [{"name": "door", "tool_free": True, "interlocked": True}]},
    "interlocks": {"devices": [{"part": "maker's door switch", "kind": "coded", "channels": 2, "on": "door"}]}}))
r["pass"], r["failed_rules"], r["approval_weeks"]
```

**The gate fails closed (since 1.6).** A design that leaves out, misspells or contradicts an input fails that area's
-00 rule or the rule that needs it, instead of passing by default; a type change (`enclosure.type`,
`gas.supply.kind`) must restate the fields that depend on it (`gate.TYPE_DEPENDENT`), and a non-reactive powder counts
only by name (`gate.NON_REACTIVE_POWDERS`, 1.12). Eight independent reviews probed it for false passes and crashes, and
their probes are tests. Since 1.13 a panel's or window's rating is compared with the beam's power density times the
EN 12254 beam-size factor (`gate.rating_irradiance_w_cm2`), as PR 419 rates its barriers. [Version notes](#version-notes-what-each-gate-version-changed-for-callers) at the end say what
each version changed and what it did to the other runs' results; 1.12, 1.13 and 1.14 changed none of them.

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
- [`out/option-gate.json`](out/option-gate.json) lists, for each safety option, the `with_changes()` dict that puts it
  into a design and the gate's verdict, e.g. `gate.with_changes(json["options"]["SAF-ENC-LSI-HARDWALL"]["changes"])`.
- 1.3: eyewear must cover the full beam unless `service.alignment_power_hw_limited` is true (a software power cap
  doesn't count), and `gas.supply.max_release_lpm` means the release with the regulator failed open.
- `gate.laser_numbers(power_w=...)`, `gate.beam_irradiance_w_cm2(power_w, distance_m)` (1.2),
  `gate.o2_after_release(...)`, `gate.o2_steady(...)` give the arithmetic. Windows and panels may carry a rating
  (`rated_w_cm2`, `rated_s`; 1.2): one that can see the direct or specular beam passes only if its rating covers the
  beam's irradiance at its distance for 100 s.
- The design schema is at the top of [`gate.py`](gate.py). The API is version 1.x: names and return shapes stay.
- Versions (names and return shapes are the same since 1.0; later versions add keys and change estimates, and 1.6
  rejects input that 1.5 let through):
  - 1.1: `parallel` / `after_assembly` and `first_print_weeks()`.
  - 1.2: `bought_machine()`, window and panel ratings, and a pre-booked field evaluation.
  - 1.3: eyewear covers the full beam, and the meaning of `max_release_lpm` is fixed.
  - 1.4: wider approval estimates after Edison's query, and `LSO_CUSTOM` for a lab-built enclosure.
  - 1.5: `LSO_CUSTOM` is reported under the key `LSO`, with `"variant": "LSO_CUSTOM"`, so callers that group needs by
    key (the optimizer's `gatelink.needs_weeks`) still count it. Need keys are always from `gate.NEED_KEYS`.
  - 1.6: fails closed (schema validation and the -00 rules), the NHZ corrected by √2, and the rule fixes the
    independent review asked for.
  - 1.7: LAS-13 screens the beam-catch plate at the design's power (`guard_screen`, PR 266's steady-state model with
    the hot absorptance) instead of 1.6's flat 300 W limit, which no calculation supported. `thick_metal` needs
    `scan_cone_material` and `scan_cone_thickness_mm`; the baseline states FT-1's 1/4 in. 6061 plate, which held to
    ~2.3 kW in 1.7 (~1.3 kW in 1.8, see below). 3 mm 304 stainless, which 1.0–1.6 counted as thick, holds only to
    ~140 W.
  - 1.8: the second review's 15 findings: the maker's certification only on a bought enclosure, windows,
    optics and other inputs that defaulted to the favorable case, contradictions, more type-dependent fields,
    envelope plate properties, and inputs that crashed.
  - 1.9: the third review's 10 findings: a lockable disconnect for a hardwired circuit, an allow-list for
    non-reactive powders (`known_non_reactive()`), a listing only on a bought machine, named panels and devices,
    more contradictions, and the helpers' overflow and recursion crashes.
  - 1.10: the fourth review's 11 findings: the whole powder name must be known, argon for titanium and
    magnesium, unique panel names, a new circuit's stated assignment, the "none" gas path, and validated helpers.
  - 1.11: the fifth review's 9 findings and one more: argon for every reactive powder, words in parentheses
    checked, look-alike letters, more aluminum names, sizes, and a linear duplicate-name check.
  - 1.12: the sixth review's 27 names: a non-reactive flag counts only on a name from the closed list
    `gate.NON_REACTIVE_POWDERS`, matched whole; the name parser of 1.8–1.11 is gone.
  - 1.13: panel and window ratings with the EN 12254 beam-size factor (`rating_irradiance_w_cm2`,
    `beam_size_factor`; optional `enclosure.panel_rated_beam_mm` and `windows[].rated_beam_mm`), from PR 419.
  - 1.14: the seventh review's 4 findings: "Alloy 718", "Alloy 625" and the generic steel names leave the list, a
    test beam under 1 mm is refused, and `panel_rated_beam_mm` is type-dependent.
  - 1.15: the eighth review's finding: a new panel rating, or a change of scan-cone surface, must restate the panel's
    test beam (and the surface change, the rating), as an `enclosure.type` change already must.
  
  [`out/routes.json`](out/routes.json) has the route comparison below as data.
- From the shell: `python desktop-lpbf/pareto/safety/gate.py` (both reference designs), `--rules`, or a JSON file
  (with `"_merge_onto_baseline": true` to merge it).
- Tests: `python desktop-lpbf/pareto/safety/test_gate.py`.

## The rules

Each rule's source, and how it was read. Public sources were read on 2026-12-12. **Not read:** BYU's laser-safety
program page (BYU login), ANSI Z136.1 and Z136.9, IEC 60825-1 and -4, ISO 13849-1 and 14119, NFPA 660/484/652/77,
NFPA 79, UL 508A and UL 2011 (all paywalled or behind an account), and IFC 2024 §5004.3 (ICC's page returned 403).
IFC 2024 §319 and §5307 were read through the 2025 California Fire Code, which carries the model code's text.
Their working parts come from university manuals, PR 266's source log, makers' data sheets and code summaries, as
the "How it was read" column says.

<!-- BEGIN rules -->
| Rule | Area | Requirement | Source | How it was read |
|---|---|---|---|---|
| LAS-00 | laser | The design states this area's inputs in the gate's schema: booleans are true or false, every choice is one of the listed values, numbers are finite and in range, no key is unknown (a misspelling is not ignored), and nothing is inherited across a change of type. Anything else fails, and so does an input the gate can't evaluate. The laser numbers hold for 1050-1150 nm only. | gate.py design schema (1.6: fail closed, after an independent review found inputs that passed by default) | repo |
| LAS-01 | laser | The beam is inside an opaque enclosure in operation (program rule: Class 1 in operation, Class 4 only for service). A clear polymer box or polymer glovebox is not a laser enclosure. | ANSI Z136.1-2022 (paywalled; working parts read through university manuals: NIU, Stanford) §4.3 engineering controls (enclosed beam path); ANSI Z136.9-2013 (manufacturing environments; paywalled, not read); IEC 60825-4 guards (paywalled); Edison review of Heriot-Watt's polymer box (fast-track README §3.7) | secondary |
| LAS-02 | laser | The design claims Class 1 in operation, either certified by the enclosure's maker for this laser power or by our own construction (then measured at every seam and window before first powder). | [21 CFR 1040.10(f)(1) protective housing; IEC 60825-1:2014 Class 1 (AEL 1.95 mW at 1070 nm, t > 100 s)](https://www.law.cornell.edu/cfr/text/21/1040.10) | read (CFR); IEC paywalled |
| LAS-03 | laser | Every window an eye can reach has OD at 1070 nm >= what it can see: the full beam's Class 1 OD if it can see the direct or specular beam (and a rating for the direct beam), else the diffuse OD at its distance. A window no eye can reach still needs the direct-beam rating if the beam can reach it, since a window that burns through opens the enclosure; one rated only for diffuse light can't see the direct beam. A window that doesn't say what it sees is taken to see the direct beam (1.8), and one an eye can reach that "sees none" is checked for diffuse light (1.9). | ANSI Z136.1-2022 (paywalled; working parts read through university manuals: NIU, Stanford) §4.6 / Appendix optical density; IEC 60825-4 (window rating); OD = log10(H0/MPE) | secondary |
| LAS-04 | laser | The beam path is enclosed from the fiber to the plate, and the fiber ends in an affixed collimator or an interlocked connector (a bare fiber end is a ~28 m hazard). | [21 CFR 1040.10(f)(1); ANSI Z136.1-2022 (paywalled; working parts read through university manuals: NIU, Stanford) enclosed beam path; IPG YLR data sheet (affixed 5 mm collimator up to 400 W)](https://www.law.cornell.edu/cfr/text/21/1040.10) | read (CFR) |
| LAS-05 | laser | Every enclosure panel that opens without tools is interlocked so that opening it stops emission, and so is at least one panel: the chamber is opened every build to load powder and take out the part, and (f)(2) covers a panel removed during operation or maintenance whether or not it needs tools (1.8). Every panel has a name, no two panels share one, and every interlock device names the panel it is on (1.9, 1.10). | [21 CFR 1040.10(f)(2) safety interlocks](https://www.law.cornell.edu/cfr/text/21/1040.10) | read |
| LAS-06 | laser | Interlock devices are safety-rated: direct-opening (IEC 60947-5-1 Annex K), coded (ISO 14119) or guard-locking. Plain reed switches, microswitches and software do not count. | [ISO 14119:2024 and IEC 60947-5-1 Annex K (paywalled; Omron D4NS catalog read); control/README.md §2](https://www.fa.omron.co.jp/data_pdf/cat/d4ns_d4ns-sk_ds_e_9_9_csm1235.pdf) | secondary |
| LAS-07 | laser | Each interlock device has two channels (Category 3), a safety relay or safety controller (PL >= d) takes them, and its outputs open the laser's hardware interlock loops (with a single-loop laser the second output must remove power or close a shutter, which the gate notes but can't see); the guard function reaches PLr d (ISO 13849-1), by the designer's estimate. Software may only request emission. | ISO 13849-1:2023 risk graph (paywalled; PLr estimated S2-F1-P2 = d); Omron G9SE data sheet (PLe/Cat 4); IPG YLR guide (two interlock loops) | secondary |
| LAS-08 | laser | Emission resumes only after a manual reset following an interlock trip or a power loss. | [21 CFR 1040.10(f)(10) manual reset; Omron G9SE-201 manual-reset input](https://www.law.cornell.edu/cfr/text/21/1040.10) | read |
| LAS-09 | laser | A removable key is needed to enable the laser. | [21 CFR 1040.10(f)(4) key control; ANSI Z136.1-2022 (paywalled; working parts read through university manuals: NIU, Stanford) Class 4 controls](https://www.law.cornell.edu/cfr/text/21/1040.10) | read |
| LAS-10 | laser | A visible emission indicator lights before and during emission. | [21 CFR 1040.10(f)(5) emission indicator; ANSI Z136.1-2022 (paywalled; working parts read through university manuals: NIU, Stanford) warning systems](https://www.law.cornell.edu/cfr/text/21/1040.10) | read |
| LAS-11 | laser | The laser has a remote interlock connector (at least one interlock loop), and the chain is wired into it. | [21 CFR 1040.10(f)(3) remote interlock connector](https://www.law.cornell.edu/cfr/text/21/1040.10) | read |
| LAS-12 | laser | An emergency stop removes laser enable, motion and heat. | NFPA 79 §10.7 / ISO 13850 (paywalled, not read); PR 266 safety.md §4.4 | not read (paywalled) |
| LAS-13 | laser | A stalled or misdirected beam can't burn out: every surface reachable through the process window is a metal plate that holds at the laser's power, a rated laser panel far enough from the focus, or watched by a stray-beam sensor in the safety chain. For a plate the gate runs PR 266's steady-state screening at the design's power with the hot absorptance: the plate, heat sunk 0.25 m away, stays below its melting point, and the melt pool under the spot stays within half its thickness (guard_screen; 1/4 in. aluminum, taken as the weakest common alloy, holds to ~1.3 kW, 3 mm 304 stainless only to ~140 W). A maker's Class 1 certification at the laser's power covers a bought machine's own enclosure (type commercial_class1) without the screening. | IEC 60825-4 passive and active guards (paywalled); PR 266 safety_calcs.py §2 burn-through screening; MIT stray-beam thermistors (Griggs et al. 2022, via Edison) | secondary |
| LAS-14 | laser | Service with the guard open is Class 4: eyewear OD at 1070 nm >= the full beam's OD (the alignment power's OD only if a hardware cap holds the laser there), a temporary controlled area and a written SOP (alignment with the guide laser or the lowest stable power). | ANSI Z136.1-2022 (paywalled; working parts read through university manuals: NIU, Stanford) §4.4 (controlled area), §4.6 (PPE), alignment procedures; ANSI Z136.9-2013 (manufacturing environments; paywalled, not read) | secondary |
| LAS-15 | laser | The laser is registered with BYU's laser safety program before first light. | [BYU Risk Management and Safety, Laser Safety program (page needs a BYU login; not read)](https://risk.byu.edu/ehs/shp/laser-safety) | not read (login) |
| LAS-16 | laser | Warning signs and labels are on the machine and at the room or area entry. | [21 CFR 1040.10(g) labels; ANSI Z136.1-2022 (paywalled; working parts read through university manuals: NIU, Stanford) §4.7 signs](https://www.law.cornell.edu/cfr/text/21/1040.10) | read (CFR) |
| GAS-00 | gas | The design states this area's inputs in the gate's schema: booleans are true or false, every choice is one of the listed values, numbers are finite and in range, no key is unknown (a misspelling is not ignored), and nothing is inherited across a change of type. Anything else fails, and so does an input the gate can't evaluate. | gate.py design schema (1.6: fail closed, after an independent review found inputs that passed by default) | repo |
| GAS-01 | gas | Where a release can make the space O2-deficient, a fixed O2 monitor alarms at 19.5 % or higher, audibly and visibly inside and at the entry, and its relay closes the argon supply. | [IFC 2024 §319.3.9 -> §5307.2: ventilation per §5004.3 (not read), or a gas detection system or approved O2-depletion alarm, audible and visible in the room (§5307.2.1); OSHA 29 CFR 1910.134(b) (19.5 %); CGA P-1 / SB-2 practice (paywalled)](https://gocodebook.com/library/us/ca/ca-fire-code/chapter-53-compressed-gases/section-5307-compressed-gases-not-otherwise-regulated) | read (§319.3.9; §5307 via the 2025 California Fire Code) |
| GAS-02 | gas | A full release of every connected cylinder can't take the space below 16 % O2 (below 19.5 % only with GAS-01's detection), and a supply leak at its maximum flow is stopped by the monitor or diluted by confirmed ventilation. With an inert gas, the design says where the supply is and how many cylinders are connected, and the gas it flows comes from them: cylinders that hold something (1.8, 1.9). | OSHA 29 CFR 1910.134(b); IFC 2024 §5307.2 (via the 2025 California Fire Code); program rule from PR 266 safety.md §5 (LBNL effects table) | secondary |
| GAS-03 | gas | Process exhaust goes to the building exhaust or outdoors, unless the room's confirmed fresh air keeps it >= 19.5 % through a whole build. | [IFC 2024 §319.3.9 (ventilation); FT-1 day-0 plan (exhaust to the building exhaust)](https://gocodebook.com/library/us/ca/ca-fire-code/chapter-3-general-requirements/section-319-additive-manufacturing-3d-printing) | read (§319.3.9) |
| GAS-04 | gas | Cylinders are secured against falling, with a regulator rated for the cylinder and the gas (CGA 580 for argon); use the smallest cylinder that does the job. | IFC 2024 §5303.5.3 (not read); BYU chemical hygiene plan (smallest cylinder, strap or chain; read by PR 266) | secondary |
| GAS-05 | gas | The chamber can't be pressurized past its rating: a rated relief, a vent that can't be closed, or a pressure switch in the supply chain. | Design rule (FT-1 README: blocked exhaust takes the box from +10 to +22 mbar in 0.23 s; structural FEA, door opens at +22 mbar) | repo |
| GAS-06 | gas | With reactive metal powder, chamber O2 is measured in ppm and lasing needs it below the set point. Reactive powders need argon: titanium, magnesium, zirconium and lithium react with nitrogen, and the gate doesn't try to tell which aluminum alloys nitrogen could inert. Nitrogen counts only for a powder marked non-reactive that the gate knows to be non-reactive (1.10, 1.11; a conservative program rule). | [IFC 2024 §319.3.6 -> NFPA 484 (AM provisions, paywalled); industry practice (LPBF makers interlock lasing on chamber O2); nitrogen: AIST Safety First, Nov. 2020 (some metals react with nitrogen, so argon; via a search summary), NFPA 484 (not read)](https://gocodebook.com/library/us/ca/ca-fire-code/chapter-3-general-requirements/section-319-additive-manufacturing-3d-printing) | secondary |
| GAS-07 | gas | The exhaust passes a HEPA filter before it leaves the machine (condensate stays in a filter that can be changed under argon). | [IFC 2024 §319.3.7 (ancillary equipment approved for combustible powders); NFPA 484 (not read)](https://gocodebook.com/library/us/ca/ca-fire-code/chapter-3-general-requirements/section-319-additive-manufacturing-3d-printing) | read (§319.3.7) |
| POW-00 | powder | The design states this area's inputs in the gate's schema: booleans are true or false, every choice is one of the listed values, numbers are finite and in range, no key is unknown (a misspelling is not ignored), and nothing is inherited across a change of type. Anything else fails, and so does an input the gate can't evaluate. | gate.py design schema (1.6: fail closed, after an independent review found inputs that passed by default) | repo |
| POW-01 | powder | A dust hazard analysis (DHA) covers the powder, the machine and its filter before first powder. | NFPA 660 (2025) Ch. 7 (DHA) and Ch. 22 (metals, 22.15 AM), which absorbed NFPA 652 and 484 (paywalled; free read needs an NFPA account) | not read (account) |
| POW-02 | powder | The powder's combustibility is tested (or test data accepted by the fire code official). | [IFC 2024 §319.3.4 powder evaluation (NFPA 484 or 652 tests)](https://gocodebook.com/library/us/ca/ca-fire-code/chapter-3-general-requirements/section-319-additive-manufacturing-3d-printing) | read |
| POW-03 | powder | Powder is loaded and unloaded in a glovebox, glove bag or enclosed transfer; never poured open. | NFPA 660 Ch. 22 (not read); FT-1 plan (glovebox); PR 266 safety.md §7 | secondary |
| POW-04 | powder | Every conductive part in the powder path is bonded and grounded. | NFPA 77 and NFPA 660 Ch. 22 (paywalled; values as usually quoted, PR 266 safety.md §7.3) | not read (paywalled) |
| POW-05 | powder | Cleanup uses a vacuum listed for combustible metal dust (Class II Div 1 Group E) or a wet separator; never a shop vacuum. | [IFC 2024 §319.3.7 (vacuuming equipment designed and approved); NFPA 660 Ch. 22 (not read)](https://gocodebook.com/library/us/ca/ca-fire-code/chapter-3-general-requirements/section-319-additive-manufacturing-3d-printing) | read (§319.3.7) |
| POW-06 | powder | A Class D extinguisher is within 75 ft of travel; no water on a metal fire. | NFPA 10 Class D travel distance (paywalled; BYU Fire Marshal: 'an extinguisher within 75 feet', read by PR 266) | secondary |
| POW-07 | powder | Inventory: at 5 lb (2.268 kg) or more, notify the local emergency response agency and keep a written emergency plan; stay within the IFC Chapter 50 maximum allowable quantities. At 5 lb or more the gate needs the Fire Marshal's MAQ for this powder (powder.maq_kg): Chapter 50's limit depends on how the powder is classified. | [NFPA 660 22.10.1.1 (as quoted in FT-1 day0/README.md); IFC 2024 §319.3.8; IFC Chapter 50 tables (not read)](https://gocodebook.com/library/us/ca/ca-fire-code/chapter-3-general-requirements/section-319-additive-manufacturing-3d-printing) | secondary |
| POW-08 | powder | The filter and condensate are changed under argon and bagged out, or passivated by a written controlled procedure. | EOS condensate notice and Sintavia practice (via PR 266 safety.md §7.2); NFPA 660 (not read) | secondary |
| POW-09 | powder | Anyone opening the chamber or handling powder outside the glovebox is in BYU's respiratory protection program. | [OSHA 29 CFR 1910.134](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.134) | read |
| POW-10 | powder | Powder is stored in closed, labeled, grounded containers, away from water. | NFPA 660 Ch. 22 (not read); PR 266 safety.md §7.3 | secondary |
| POW-11 | powder | The printer is listed to UL 2011, or approved after a field evaluation by an approved agency. Only a bought machine (enclosure type commercial_class1) arrives listed; one we build or assemble is field-evaluated (1.9). | [IFC 2024 §319.3.2 (an LPBF on argon is 'industrial': §319.2.1 item 4 excludes inert gas)](https://gocodebook.com/library/us/ca/ca-fire-code/chapter-3-general-requirements/section-319-additive-manufacturing-3d-printing) | read |
| POW-12 | powder | An operational permit from the fire code official before industrial AM begins. | [IFC 2024 §319.3.1](https://gocodebook.com/library/us/ca/ca-fire-code/chapter-3-general-requirements/section-319-additive-manufacturing-3d-printing) | read |
| POW-13 | powder | Industrial AM only in an occupancy associated with manufacturing and within Chapter 50 quantities: the Fire Marshal's reading for a university lab (Group B) is needed for any LPBF, bought or assembled. Advisory: the gate can't evaluate it, so it never fails; it is noted on every design and asked in the permit (POW-12). | [IFC 2024 §319.3.12](https://gocodebook.com/library/us/ca/ca-fire-code/chapter-3-general-requirements/section-319-additive-manufacturing-3d-printing) | read |
| ELE-00 | electrical | The design states this area's inputs in the gate's schema: booleans are true or false, every choice is one of the listed values, numbers are finite and in range, no key is unknown (a misspelling is not ignored), and nothing is inherited across a change of type. Anything else fails, and so does an input the gate can't evaluate. | gate.py design schema (1.6: fail closed, after an independent review found inputs that passed by default) | repo |
| ELE-01 | electrical | Each circuit's continuous load is <= 80 % of its breaker, and each cord-and-plug load <= 80 % of its receptacle (16 A on a 20 A circuit). Each circuit gives its receptacle's rating or says it is hardwired (1.8). | NFPA 70 (NEC 2023) 210.19(A), 210.20(A), 210.21(B)(2) (free read needs an NFPA account; as usually quoted) | secondary |
| ELE-02 | electrical | Every circuit the design uses is free: not assigned to another instrument on R4939's sheet E1.0 unless Facilities confirms it, or new. Each circuit that isn't new or confirmed free says what E1.0 assigns it to (null if nothing; 1.8, 1.9). | CB 154 sheet E1.0 (fast-track day0/cb154-facility.md) | repo |
| ELE-03 | electrical | The control panel is UL 508A listed, or built to UL 508A practice (listed parts, branch protection, SCCR marked) and accepted by field evaluation or OSHA's custom-equipment route. | NEC 409 (industrial control panels; not read); UL 508A (paywalled) | not read (paywalled) |
| ELE-04 | electrical | All exposed metal is bonded to the equipment grounding conductor. | NEC 250.4, 250.110 (not read); NFPA 79 Ch. 8 (not read) | not read (paywalled) |
| ELE-05 | electrical | Energy isolation can be locked out: a lockable disconnect, or a cord and plug under the servicer's exclusive control. A hardwired circuit has no plug to pull, so it needs the lockable disconnect (1.9). | [OSHA 29 CFR 1910.147(a)(2)(iii)(A) (cord and plug under exclusive control); 1910.147(c)(2)(iii) (new equipment: isolating devices designed to accept a lockout device)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.147) | read |
| ELE-06 | electrical | Heaters have an independent, latching over-temperature limit. | PR 266 safety.md §8 design rule (CN708 latching limit and 240 °C cutoff); NFPA 79 (not read) | repo |
| ELE-07 | electrical | The safety circuit runs on a limited-energy 24 VDC supply with the relay maker's fusing. | Omron G9SE data sheet (24 VDC supply, fuse); NEC 725 Class 2 (not read) | secondary |
| ELE-08 | electrical | The assembled machine is 'acceptable' to OSHA: listed, field-evaluated, or custom-made equipment with test data the employer keeps. 'Listed' means the machine itself is listed (UL 2011, powder.listing; 1.8), which only a bought machine can be (1.9). | [OSHA 29 CFR 1910.303(a) and 1910.399 'Acceptable' (c)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.399) | read |
<!-- END rules -->

## FT-1 as drawn against the gate, and the fixes

`python desktop-lpbf/pareto/safety/gate.py`:

<!-- BEGIN asdrawn -->
| Rule | Why FT-1 as drawn fails | Fix in `baseline()` (option id) |
|---|---|---|
| LAS-03 | camera port: OD at 1070 nm not specified | camera-port window with OD >= 6 at 1070 nm (NoIR YAGW125: OD 7+, rated 300 W/cm² for 100 s) behind a baffle so it sees no direct or specular beam, or a camera housing that covers the port with tools [SAF-WIN-CAM] |
| LAS-07 | achieved PL for the guard function not estimated | estimate the achieved PL for the lid function (one D4NS with fault exclusion + G9SE-201 -> PL d) and record it |
| LAS-13 | surfaces reachable through the window are 'unknown': add a thick beam-catch plate or a stray-beam sensor in the chain | run the CAD's beam-hit check over the card's full ±88.9 mm field through the Ø90 window; if the feed tube or the floor in front of the deck is reachable, add a 1/4 in. 6061 beam-catch strip over them [SAF-BEAMCATCH] |
| LAS-16 | no signs or labels (service.signs_labels = False) | Class 4 signs and labels [SAF-SIGNS] |
| GAS-01 | a full release (19.0 m3) takes the space to 19.1 % O2 and the fixed monitor is missing or incomplete (alarm >= 19.5 %, entry alarm, relay closing the supply) | horn/strobe at the entry on the OX-6's relay [SAF-O2-STROBE] |
| POW-02 | no combustibility data planned (powder_tested = 'none') | send published AlSi10Mg combustibility data to the Fire Marshal (test only if asked) |
| POW-11 | not listed and no field evaluation planned (listing = 'none') | plan a field evaluation of the assembled machine [SAF-FIELD-EVAL] |
| POW-12 | no operational permit planned (permit = 'none') | apply for the IFC §319.3.1 operational permit |
| ELE-02 | 1PA-12 is assigned to Mastrex MX120 (planned) on E1.0; Facilities hasn't confirmed it is free | Facilities confirms 1PA-12 is free (the MX120 wasn't bought) and runs a new 20 A circuit for circuit B, or frees a second assigned circuit |
| ELE-08 | no route to OSHA acceptance (acceptance = 'none') | keep a custom-equipment test record (OSHA 1910.399) or use the field evaluation |

`baseline()`: **PASS**. Approvals it still needs (all estimates, weeks low / expected / high):

| Need | Who | Weeks | When |
|---|---|---|---|
| Measure accessible emission at every seam and window at full power (power meter), with the LSO | lab + LSO | 0.2 / 0.5 / 1 | after assembly (in series) |
| Write the Class 4 service/alignment SOP and the operating SOP (template from BYU's metal-AM lab) | lab | 0.5 / 1 / 2 | in parallel with ordering and assembly |
| BYU laser safety program for a lab-built Class 1 enclosure: design review of the enclosure, interlocks and windows, registration, SOP and service rules (the measurement is a separate step after assembly) | BYU RMS (laser safety) | 1 / 3 / 8 | in parallel with ordering and assembly |
| Connect the machine's exhaust to the building exhaust (duct and a flow check) | BYU Physical Facilities | 1 / 3 / 6 | in parallel with ordering and assembly |
| Dust hazard analysis for the powder, the machine and its filter (NFPA 660 Ch. 7) | lab + EHS | 1 / 3 / 6 | in parallel with ordering and assembly |
| EHS confirms its aluminum approval covers this machine's powder steps, PPE and storage | BYU RMS (EHS) | 1 / 2 / 4 | in parallel with ordering and assembly |
| Powder combustibility data for the fire code official (IFC §319.3.4): published AlSi10Mg data if accepted, else a lab test (Kst, MIE) | lab / test lab | 0 / 2 / 8 | in parallel with ordering and assembly |
| Respirator medical clearance and fit test in BYU's respiratory protection program | BYU RMS | 1 / 2 / 4 | in parallel with ordering and assembly |
| Field evaluation of the assembled machine by an approved agency (IFC §319.3.2), requested after assembly: scheduling, the visit, and rework if it fails | an NRTL or NFPA 790 field evaluation body, booked by BYU | 2 / 4 / 12 | after assembly (in series) |
| IFC §319.3.1 operational permit and the §319.3.12 occupancy reading from the fire code official | BYU Fire Marshal Office | 1 / 3 / 8 | in parallel with ordering and assembly |
| Facilities confirms an assigned CB 154 circuit is free | BYU Physical Facilities | 0.5 / 1 / 2 | in parallel with ordering and assembly |
| New branch circuit in CB 154 (revision to work order R4939) | BYU Physical Facilities | 2 / 4 / 8 | in parallel with ordering and assembly |
| OSHA 1910.399 custom-equipment test record: grounding continuity, insulation, interlock proof tests | lab | 0.2 / 0.5 / 1 | after assembly (in series) |

The longest approval track runs 4 weeks (range 2–8) alongside ordering and assembly; after assembly the steps add 5.0 weeks (range 2.4–14).
<!-- END asdrawn -->

## The chamber run's architectures through the gate

In FT-1 the argon chamber is also the laser enclosure, so every chamber the chamber run (issue #387) proposes
changes LAS-01, LAS-03, LAS-05/06, LAS-13 and GAS-05. Its `options.csv` left 14 of 15 rows at `safety_pass = na` at
`fdffba3d`; by `783f1777` it runs gate 1.7 on every row itself and adds CH-16 (CH-04's box under a bolted plate portal)
and CH-17 (a 20x16x10 box standing upright), and by `667c7a5e` CH-18 (the same portal with steel walls). [`siblings.py`](siblings.py) reads each row's description, writes down
what it assumes, and runs the gate on FT-1's baseline with that chamber in place, as a cross-check; its verdicts agree
with the chamber run's on all 18 rows (the chamber run counts SAF-BEAMCATCH in its "yes" where the walls don't hold)
([`out/sibling-chamber-gate.json`](out/sibling-chamber-gate.json), with each row's `changes` dict). **All but the
acrylic glovebox pass, on conditions:**
- FT-1's fixes carry over;
- every door or lid that opens without tools carries a safety switch;
- a chamber whose walls don't hold a stalled 300 W beam keeps a beam catch. Gate 1.7 screens the walls
  (`guard_screen`): 12.7 mm aluminum and 6 mm 304 hold, while 3 mm and 4.8 mm 304 don't, so CH-08, CH-10, CH-12 and
  CH-15 pass only with SAF-BEAMCATCH. CH-09's 6 mm 304 holds to ~330 W, so it would need the catch for a 330 W or
  larger laser;
- any stock glass viewport on a vacuum chamber is blanked or covered.

The chamber run's own notes already say CH-11 fails and CH-12 needs its covers. This is the safety run's reading,
not the chamber run's verdict, and wall thicknesses marked "not read" are assumptions.

<!-- BEGIN chambers -->
| Chamber row | Architecture | Gate | Failed rules, or what it needs to pass |
|---|---|---|---|
| CH-01 | FT-1's Saginaw 16x12x8 box (as drawn) | pass | SAF-BEAMCATCH re-sized for this box (its walls don't hold a stalled beam by themselves); safety switches on: lid, beam tube |
| CH-02 | CH-01 with the braced g4b gantry | pass | SAF-BEAMCATCH re-sized for this box (its walls don't hold a stalled beam by themselves); safety switches on: lid, beam tube |
| CH-03 | CH-01 with a welded g4b gantry | pass | SAF-BEAMCATCH re-sized for this box (its walls don't hold a stalled beam by themselves); safety switches on: lid, beam tube |
| CH-04 | Wiegmann SSN4161208 16x12x8, 4 clamps | pass | SAF-BEAMCATCH re-sized for this box (its walls don't hold a stalled beam by themselves); safety switches on: lid, beam tube |
| CH-05 | Wiegmann SSN4201608 20x16x8, 4 clamps | pass | SAF-BEAMCATCH re-sized for this box (its walls don't hold a stalled beam by themselves); safety switches on: lid, beam tube |
| CH-06 | Saginaw SCE-16148CHNFSS 16x14x8, 2 clamps, 16 ga | pass | SAF-BEAMCATCH re-sized for this box (its walls don't hold a stalled beam by themselves); safety switches on: lid, beam tube |
| CH-07 | Ideal Vacuum 12 in. aluminum cube, head on a closed riser | pass | safety switches on: front door |
| CH-08 | Ideal Vacuum welded 304 chamber 12x12x16 in. | pass with SAF-BEAMCATCH | its own walls: LAS-13: 4.8 mm stainless under a stalled 300 W beam: the plate would reach 1681 °C at hot absorptance (melts at 1400 °C) (PR 266 steady-state screening; this plate holds to 249 W): add a thicker aluminum beam-catch plate, rated panels or a stray-beam sensor (watched). Passes with 1/4 in. 6061 in the stalled beam's reach |
| CH-09 | Lesker BX1616S 16 in. box chamber | pass | safety switches on: front door |
| CH-10 | LACO 18x20 in. top-loading pot, clamped lid | pass with SAF-BEAMCATCH | its own walls: LAS-13: 4.8 mm stainless under a stalled 300 W beam: the plate would reach 1681 °C at hot absorptance (melts at 1400 °C) (PR 266 steady-state screening; this plate holds to 249 W): add a thicker aluminum beam-catch plate, rated panels or a stray-beam sensor (watched). Passes with 1/4 in. 6061 in the stalled beam's reach |
| CH-11 | Cleatech 2500-2-A acrylic glovebox | fail | LAS-01: enclosure type 'clear_polymer' is not an opaque laser enclosure; LAS-05: panel 'glove ports' opens without tools and is not interlocked; LAS-05: panel 'antechamber door' opens without tools and is not interlocked |
| CH-12 | MTI VGB-1 stainless vacuum glovebox, covered window, capped glove ports | pass with SAF-BEAMCATCH | its own walls: LAS-13: 3 mm stainless under a stalled 300 W beam: the plate would reach 2958 °C at hot absorptance (melts at 1400 °C) (PR 266 steady-state screening; this plate holds to 141 W): add a thicker aluminum beam-catch plate, rated panels or a stray-beam sensor (watched). Passes with 1/4 in. 6061 in the stalled beam's reach |
| CH-13 | 80/20 frame with 6.35 mm 6061 panels, front door | pass | safety switches on: front door, beam tube |
| CH-14 | Outsourced 1.9 mm 304 sheet tub, 9.5 mm 6061 lid | pass | SAF-BEAMCATCH re-sized for this box (its walls don't hold a stalled beam by themselves); safety switches on: lid, beam tube |
| CH-15 | Outsourced welded 304 box, 6 mm top, front door, closed riser | pass with SAF-BEAMCATCH | its own walls: LAS-13: 3 mm stainless under a stalled 300 W beam: the plate would reach 2958 °C at hot absorptance (melts at 1400 °C) (PR 266 steady-state screening; this plate holds to 141 W): add a thicker aluminum beam-catch plate, rated panels or a stray-beam sensor (watched). Passes with 1/4 in. 6061 in the stalled beam's reach |
| CH-16 | CH-04's Wiegmann box under a bolted portal, 3/8 in. 6061 walls | pass | SAF-BEAMCATCH re-sized for this box (its walls don't hold a stalled beam by themselves); safety switches on: lid, beam tube |
| CH-17 | Wiegmann 20x16x10 box standing upright, front door, head on a closed riser | pass | SAF-BEAMCATCH re-sized for this box (its walls don't hold a stalled beam by themselves); safety switches on: front door |
| CH-18 | CH-04's Wiegmann box under a bolted portal, 1/4 in. mild steel walls | pass | SAF-BEAMCATCH re-sized for this box (its walls don't hold a stalled beam by themselves); safety switches on: lid, beam tube |
<!-- END chambers -->

## What assembling, rather than buying, changes

**Approval time decides time to first print more than parts do.** The safety parts arrive within 14 days, while the
approvals run 4 weeks alongside ordering and then up to 5 weeks after assembly (gate 1.6, all estimates; no BYU office
publishes a timeline, and Edison's literature query found no published timelines either):

<!-- BEGIN routes -->
| Route | Gate | Approvals alongside ordering and assembly, weeks | After assembly, in series, weeks | First print, weeks, if the build or delivery takes 3 / 4 / 6 weeks |
|---|---|---|---|---|
| Assembled (FT-1 with the fixes); field evaluation requested after assembly | pass | 4 (2–8) | 5 (2.4–14) | 9 (5.4–22) |
| Assembled; field evaluation booked during procurement | pass | 4 (2–8) | 2.5 (0.9–8) | 6.5 (3.9–16) |
| Bought, listed to UL 2011, Class 1 certified by its maker (interlock PL d, window OD 7 documented) | pass | 4 (2–8) | 1 (0.5–2) | 5 (3.5–10) |
| Bought, not listed, maker documents Class 1, PL d and window OD; field evaluation booked during procurement | pass | 4 (2–8) | 2.5 (1–8) | 6.5 (4–16) |
| Bought, not listed, nothing documented | **fail** LAS-03, LAS-07, LAS-13 | 4 (2–8) | 4.5 (2.2–13) | none: fails the gate |
<!-- END routes -->

The parallel track is set by the new CB 154 circuit (2–8 weeks), the LSO's review of a lab-built enclosure and the
fire permit (1–8 weeks each). After assembly come the field evaluation, the Class 1 measurement and the OSHA test
record, one after another. Holidays are not counted. To get near the 3-week goal, the assembled route needs every
parallel request sent on day 0, before ordering ([`day0/requests.md`](day0/requests.md)), and the field evaluation booked
during procurement. Even then the expected first print is 6.5 weeks, past the 6-week threshold, unless the Fire Marshal
accepts something faster than a full field evaluation (for example a technical report under IFC 104.2.2) or answers
sooner than these estimates.

**A ready-made route makes these easier:**

- **Listing (POW-11, ELE-08).** A machine listed to UL 2011 needs only its installation checked, an estimated 0.5–2
  weeks, and OSHA accepts it by its listing (1910.399). An assembled machine needs a field evaluation by an approved
  agency, an estimated $2,500–20,000 and 2–12 weeks after assembly (0.5–6 if booked ahead), and any later change may
  need re-evaluation.
- **Class 1 (LAS-02).** The maker certifies the machine under 21 CFR 1040.10, usually through Laser Notice 56's IEC
  60825-1 route, and files the product report. An assembled machine is Class 1 only by design: the LSO reviews the
  enclosure, then we measure every seam and window at full power after assembly.
- **Interlocks (LAS-05 to LAS-08).** A maker's chain comes validated, but only if the maker states its PL and
  category in writing; `bought_machine()` fails an undocumented chain. We validate our own D4NS + G9SE chain (PL d
  estimate) and keep its proof tests.
- **Windows and walls (LAS-03, LAS-13).** A maker documents the window OD and the enclosure rating. We buy rated
  parts (NoIR window, 6061 beam catch) and show the beam can't reach anything else.

**An assembled route makes these harder:**

- the field evaluation comes after assembly, so it sits on the schedule's critical path;
- the LSO reviews a lab-built enclosure in 1–8 weeks, against 1–4 weeks for a certified one (Edison: 2–8+ against
  1–4, practice-based);
- the OSHA 1910.399 test record and the ISO 13849-2 validation of the safety chain are our work.

**These don't change with the route:**

- **Occupancy (§319.3.12).** IFC 2024 allows industrial AM only in the occupancy groups associated with manufacturing.
  CB 154 is a university lab, so the Fire Marshal's reading of §319.3.12 could block both routes.
- **The rest of the fire code:** the §319.3.1 operational permit, the dust hazard analysis (NFPA 660), and combustibility
  data for the powder (§319.3.4).
- **Gas:** room O₂ monitoring with an entry alarm and supply shutoff. IFC §5307.2 asks for ventilation per §5004.3, or
  an approved O₂-depletion alarm with audible and visible alarms in the room (§5307.2.1).
- **Powder and people:** one argon cylinder connected at a time, Class D extinguishing agent, respirators, and LSO
  registration.

A bought machine without a US listing needs the same field evaluation as an assembled one, and it fails LAS-03, LAS-07
and LAS-13 until its maker documents its window OD, interlock PL and Class 1 rating (last row of the table).

**FDA (21 CFR 1040.10) for an in-house build: not settled.** §1040.10(a) covers laser products "manufactured or
assembled after August 1, 1976" (read on law.cornell.edu). We found no exemption for a university's own builds. DOE's
guidance (Woods et al. 2023, [doi:10.2351/7.0001452](https://doi.org/10.2351/7.0001452), via Edison) records an in-house
provision for DOE facilities only. Edison also said that FDA Laser Notice 50 covers research builds. That is wrong:
Laser Notice 50 was about conformance with IEC 60825-1 and 60601-2-22, and FDA withdrew it on 2024-12-31 in favor of
[Laser Notice 56](https://www.fda.gov/radiation-emitting-products/laser-products-and-instruments/notices-laser-industry).
The question goes to the LSO (day 0).

The full Edison answer, its references and the whole trajectory are in
[`desktop-lpbf/edison/pareto-safety-approval/`](../../edison/pareto-safety-approval). It is useful for the DOE laser
guidance and the NFPA 484 committee record. Its field-evaluation price ($5,000–25,000+) and its timelines are its own
practice-based estimates, with no source.

## Ready-made safety parts (`options.csv`)

Every row of [`options.csv`](options.csv), grouped. **Role**: FT-1 = in FT-1 as drawn; fix = one of the gate's fixes;
**have** = CB 154 or the lab already has it; alt = an alternative in the same group; other area = counted in another
area's BOM. **Gate**: the option merged onto `baseline()` and checked by `gate.py` (the changes and the verdict for each
are in [`out/option-gate.json`](out/option-gate.json), so another run can merge the same option into its design).
Costs include 7.45 % Provo sales tax and shipping (estimated where the seller showed none); lead days run from the order
to the part at BYU. "quote" means the price was read on the seller's page (the date links to it); each row's stock or
lead text is in the CSV's notes.

<!-- BEGIN options -->
| Option | Group | Role | What | Vendor, part | Cost, expected (range) | Lead days, expected (range) | Gate | Price from |
|---|---|---|---|---|---|---|---|---|
| SAF-SW-D4NS | interlock_switch | FT-1 | Direct-opening tongue safety switches, 2NC/1NO, with operation keys: one on the lid, one on the beam tube | Digi-Key: Omron D4NS-2CF + D4DS-K1 (x2) | $248 ($246–$253) | 5 (3–7) | pass | [quote, 2026-12-12](https://www.digikey.com/en/products/detail/omron-automation-and-safety/D4NS-2CF/4077954) |
| SAF-SW-INCH | interlock_switch | alt | Tongue interlock switches, 1NO+2NC, with keys (lid and beam tube) | AutomationDirect: IDEM INCH-3-223001 + 140180 key (x2) | $141 ($131–$146) | 5 (3–7) | pass | [quote, 2026-12-12](https://www.automationdirect.com/adc/shopping/catalog/safety/interlock_safety_switches/tongue_interlock_safety_switches/inch-3-223001) |
| SAF-SW-RFID | interlock_switch | alt | RFID-coded non-contact interlocks with actuators (lid and beam tube) | Digi-Key: Banner SI-RFDT-LP8 + SI-RF-A (x2) | $476 ($474–$481) | 5 (3–7) | pass | [quote, 2026-12-12](https://www.digikey.com/en/products/detail/banner-engineering-corporation/SI-RFDT-LP8/10652893) |
| SAF-SW-LOCK | interlock_switch | alt | Guard-locking switch on the lid (power to unlock) | Digi-Key: Banner SI-LS42DMI | $448 ($446–$453) | 5 (3–7) | pass | [quote, 2026-12-12](https://www.digikey.com/en/products/detail/banner-engineering-corporation/SI-LS42DMI/10654761) |
| SAF-RELAY-G9SE | safety_relay | FT-1 | Safety relay, 2 safety outputs, manual reset, into the YLR's two hardware interlock loops | Digi-Key: Omron G9SE-201 (24 VDC) | $306 ($241–$311) | 5 (3–7) | pass | [quote, 2026-12-12](https://www.digikey.com/en/products/detail/omron-automation-and-safety/G9SE-201/7495167) |
| SAF-RELAY-DOLD | safety_relay | alt | Safety relay, 3 NO safety outputs, 2-channel | AutomationDirect: Dold LG5925-48-61-24 | $164 ($154–$169) | 5 (3–7) | pass | [quote, 2026-12-12](https://www.automationdirect.com/adc/shopping/catalog/safety/safety_relay_modules/2-channel_e-stop_-z-_safety_gate_relays/lg5925-48-61-24) |
| SAF-RELAY-SCR21 | safety_relay | alt | Safety relay, 2 NO safety outputs, 2-channel | AutomationDirect: SCR21-280001 | $200 ($190–$205) | 5 (3–7) | pass | [quote, 2026-12-12](https://www.automationdirect.com/adc/shopping/catalog/safety/safety_relay_modules/2-channel_e-stop_-z-_safety_gate_relays/scr21-280001) |
| SAF-CTRL-SC10 | safety_relay | alt | Small safety controller (10 inputs): lid, beam tube, E-stop, key and the O2 monitor's relay in one unit | Digi-Key: Banner SC10-2ROE | $685 ($683–$690) | 5 (3–7) | pass | [quote, 2026-12-12](https://www.digikey.com/en/products/result?keywords=SC10-2ROE) |
| SAF-INTERLOCK-STATION | interlock_station | FT-1 | Interlock station: 2NC E-stop, master key switch (key out only in OFF), RESET button, amber EMISSION lamp, 3-color stack light, IDEC box and wiring | Digi-Key / AutomationDirect: IDEC XW1E-BV402M-R + Omron A22TK-2LL-02-K01 + Eaton E22HL9X4 + Banner TL50GYRQ + RESET pushbutton + IDEC FB3W box | $799 ($719–$895) | 5 (3–7) | pass | [quote, 2026-12-12](https://www.digikey.com/en/products/detail/idec/XW1E-BV402M-R/8344267) |
| SAF-KEY-GCX1420 | interlock_station | alt | Cheap 22 mm key selector switch | AutomationDirect: GCX1420 | $36 ($26–$41) | 5 (3–7) | **fail** | [quote, 2026-12-12](https://www.automationdirect.com/adc/shopping/catalog/pushbuttons_-z-_switches_-z-_indicators/selector_switches/gcx1420) |
| SAF-BIMETAL | beam_watch | FT-1 | Stray-beam backstop: 4 bimetal NC 75 °C switches on the beam tube and window ring, in the safety chain | Digi-Key: Sensata-Airpax 67L075 x 4 | $40 ($35–$43) | 5 (3–9) | pass | [quote, 2026-12-11](https://www.digikey.com/en/products/detail/sensata-airpax/67L075/1631974) |
| SAF-BEAMCATCH | beam_catch | fix | Beam-catch strip: 1/4 in. 6061 over the box floor and the argon feed tube in front of the deck (y -77.5 to the wall), plus one more 67L075 on it, if the CAD's full-field beam-hit check finds them reachable | Speedy Metals + Digi-Key: Speedy Metals p-2249 (1/4 x 3 in. 6061-T6511, 12 in.) + Sensata-Airpax 67L075 | $39 ($34–$49) | 7 (5–10) | pass | [quote, 2026-12-12](https://www.speedymetals.com/p-2249-14-x-3-6061-t6511-aluminum-extruded.aspx) |
| SAF-WIN-CAM | camera_window | fix | Camera-port window, OD 7+ at 850-1100 nm, rated 300 W/cm² for 100 s at 1070 nm, 12 x 12 in. acrylic cut to the port, behind a baffle so it sees no direct or specular beam | NoIR LaserShields: YAGW125-1 (12 x 12 in., 0.125 in.) | $203 ($198–$213) | 14 (10–17) | pass | [quote, 2026-12-12](https://www.noirinsight.com/yagw125) |
| SAF-WIN-KENTEK | camera_window | alt | Camera-port window, OD 7 at 1064 and 1070 nm, rated 3,000 kW/m² (300 W/cm²) for 100 s at 1070 nm (EN 60825-4 T2), 6 x 6 in. acrylic, 3.2 mm, cut to the port, behind the baffle | Kentek: ACR-A5151G (6 x 6 in.) | $61 ($56–$71) | 10 (9–11) | pass | [quote, 2026-12-12](https://www.kenteklaserstore.com/acr-a5151g-laser-safety-window) |
| SAF-WIN-LS11 | camera_window | alt | Camera-port window, OD > 7 at 1064 and 1070 nm, EN 207 D LB6 at 790-1080 nm (a 5 s test, not 100 s), 100 x 200 mm polymer, 3 mm, behind the baffle | Edmund Optics: LS11 #29-377 | $153 ($148–$163) | 8 (7–10) | pass | [quote, 2026-12-12](https://www.edmundoptics.com/p/laser-safety-window-ls11-ml1-100-x-200mm/53138/) |
| SAF-WIN-LSI438 | camera_window | alt | Laser window, OD 7+ at 1060-1100 nm, 12 x 12 in. acrylic (no power rating: diffuse views only) | Laser Safety Industries: 100-438-001 | $236 ($231–$246) | 8 (5–10) | pass | [quote, 2026-12-12](https://lasersafetyindustries.com/products/laser-safety-window-acrylic-438-diode-ir-fiber) |
| SAF-WIN-KG5 | camera_window | alt | KG-5 laser glass, OD 6+ at 1000-1086 nm, 6.5 x 6.5 in., 3.2 mm | Phillips Safety: POL-KG5-0-165X165 | $664 ($654–$679) | 14 (7–28) | pass | [quote, 2026-12-12](https://phillips-safety.com/shop/laser/laser-safety-windows/glass-laser-window/kg-5-laser-glass-window/) |
| SAF-WIN-FILM | camera_window | alt | 1064 nm window film, 0.5 m x 1 m (water-adhered onto polycarbonate) | OptoSigma: YLC-1Plus(0.5M) | $865 ($855–$880) | 18 (14–21) | **fail** | [quote, 2026-12-12](https://www.optosigma.com/us_en/laser-shield-window-film-266-355nm-808nm-12um.html) |
| SAF-ENC-LSI-HARDWALL | laser_enclosure | alt | Class 1 enclosure built from rated sheets: 5 LSI hardwall sheets (24 x 36 x 0.125 in., 4,000 W/cm² for 100 s at 1064 nm) on a T-slot frame, interlocked door, a NoIR window, every wall >= 0.3 m from the focus | Laser Safety Industries + NoIR + (T-slot supplier): 100-SW-001 24x36 x5 + YAGW125-1 + frame and hinges | $2,756 ($2,458–$3,182) | 9 (5–14) | **fail** | [quote, 2026-12-12](https://lasersafetyindustries.com/products/laser-safety-hardwall-barrier-material-sheets) |
| SAF-ENC-CLASS1-BOUGHT | laser_enclosure | alt | A Class 1 enclosure certified by its maker for >= 300 W (e.g. Lasermet Laser Castle Lite or Active Lucas table-top) | Lasermet (quote only): (quote) | $13,694 ($5,135–$33,735) | 56 (28–84) | pass | [estimate, 2026-12-12](https://www.lasermet.com/us/?p=500) |
| SAF-ENC-ENGRAVER-COVER | laser_enclosure | alt | Fiber-marker protective enclosure with LED light (sheet steel, no stated OD or Class 1 rating) | Cloudray: FM14LPCLFA1-USA | $381 ($381–$381) | 8 (5–10) | **fail** | [quote, 2026-12-12](https://www.cloudraylaser.com/products/cloudray-lasersafe-enclosure-with-led-light-avaliable-for-all-litemarker) |
| SAF-FABRIC-THORLABS | laser_enclosure | alt | Laser-safety fabric panels for rail enclosures, EN 12254 D AB6 at 1050-1400 nm | Thorlabs: LPCE21B + LPCEF fastener kit | $178 ($168–$183) | 5 (3–7) | **fail** | [quote, 2026-12-12](https://www.thorlabs.com/laser-safety-fabric-panels-for-optical-enclosures) |
| SAF-BARRIER-NEWPORT | service_area | alt | Portable laser barrier, 2 folding panels 99 x 83 in., 2,500 W/cm² for 100 s, for the service controlled area | MKS Newport: PLSP-02 | $4,097 ($4,047–$4,197) | 38 (35–42) | pass | [quote, 2026-12-12](https://www.newport.com/f/laser-safety-barriers) |
| SAF-CURTAIN-LSI | service_area | alt | Laser curtain 60 x 84 in., 575 W/cm² for 100 s at 1064 nm, Class 4 sign sewn in (frame extra) | Laser Safety Industries: 100-85-PNL-5'x7'-575w-standard | $764 ($744–$784) | 6 (4–8) | pass | [quote, 2026-12-12](https://lasersafetyindustries.com/products/laser-safety-curtain-575-w-cm2) |
| SAF-DUMP-EKSMA | beam_dump | other area | 1 kW water-cooled beam dump for the calorimetric power check (FT-1's L9) | EKSMA Optics: 990-0820 | $454 ($434–$484) | 42 (28–70) | pass | [quote, 2026-12-12](https://www.eksmaoptics.com/p/water-cooled-beam-dump-990-0820/94) |
| SAF-DUMP-LB2L | beam_dump | other area | Water-cooled beam dump, 500 W at 1 L/min (250 W on the LK220 chiller) | Thorlabs: LB2L | $560 ($545–$570) | 5 (3–7) | pass | [quote, 2026-12-12](https://www.thorlabs.com/beam-blocks-and-traps) |
| SAF-DUMP-OPHIR | beam_dump | other area | Fan-cooled 500 W beam dump, 50 mm aperture (no water) | MKS Ophir: BDFL500A-BB-50 (7Z17200) | $1,045 ($1,025–$1,065) | 60 (56–63) | pass | [quote, 2026-12-12](https://www.ophiropt.com/en/f/bdfl500a-bb-50-beam-dump) |
| SAF-EYEWEAR | eyewear | FT-1 | Laser safety glasses, OD 7+ at 950-1080 nm (2 pairs) | Thorlabs: LG1 x 2 | $467 ($467–$482) | 5 (3–7) | pass | [quote, 2026-12-12](https://www.thorlabs.com/certified-laser-safety-glasses?pn=LG1) |
| SAF-EYEWEAR-NYG3 | eyewear | alt | Laser safety glasses, OD 7+ at 950-1080 nm (2 pairs) | MKS Newport: N-YG3-34 x 2 | $440 ($430–$445) | 5 (3–7) | pass | [quote, 2026-12-12](https://www.newport.com/p/N-YG3-34) |
| SAF-EYEWEAR-MSE | eyewear | alt | Laser safety glasses, OD 8+ at 900-1100 nm (2 pairs) | MSE Supplies: LSADY-3A x 2 | $468 ($458–$473) | 6 (4–8) | pass | [quote, 2026-12-12](https://msesupplies.com/products/mse-pro-laser-safety-glasses-900-1100nm-od-8) |
| SAF-EYEWEAR-IPG | eyewear | alt | IPG laser safety glasses, OD 7 at 1070 nm (2 pairs) | IPG Photonics online store: CMMIXXX0005982PX x 2 | $440 ($430–$445) | 10 (7–12) | pass | [quote, 2026-12-12](https://shop.ipgphotonics.com/laser-safety-glasses-lightweight-universal-fit-cmmixxx0005982px) |
| SAF-EYEWEAR-OD5 | eyewear | alt | YAG glasses rated OD 5+ at 835-1095 nm (2 pairs) | Phillips Safety: LS-YAG-OTG x 2 | $343 ($333–$348) | 10 (5–15) | **fail** | [quote, 2026-12-12](https://phillips-safety.com/shop/laser/laser-safety-glasses/yag/yag-laser-safety-glasses-otg/) |
| SAF-SIGNS | signs | fix | Class 4 danger sign for the area entry (ANSI Z535) and invisible-radiation labels on the machine | Thorlabs + Safetysign.com: LSS10D4 + 3 x 50101 labels | $93 ($91–$98) | 5 (3–7) | pass | [quote, 2026-12-12](https://www.thorlabs.com/illuminated-laser-safety-signs) |
| SAF-SIGN-LIT | signs | alt | Illuminated entry sign box (LED) with an interlock jack, lit while the guard is open for service | Thorlabs: LSS10 (+ LSS10D4 sign) | $511 ($501–$516) | 5 (3–7) | pass | [quote, 2026-12-12](https://www.thorlabs.com/illuminated-laser-safety-signs) |
| SAF-O2-ROOM | o2_room | FT-1 | Fixed room O2-deficiency monitor, 0-25 %, alarm at 19.5 %, two relays (one holds K4, which feeds both argon valves) | JMAC Supply: Macurco OX-6 | $595 ($595–$595) | 5 (3–7) | pass | [quote, 2026-12-12](https://jmac.com/Macurco_OX_6_p/macurco-ox-6.htm) |
| SAF-O2-STROBE | o2_room | fix | Horn/strobe for the OX-6 at the room entry (92 dB) | JMAC Supply: Macurco HS-R | $220 ($216–$228) | 5 (3–7) | pass | [quote, 2026-12-12](https://www.jmac.com/Macurco_HS_R_p/macurco-hs-r.htm) |
| SAF-O2-ROOM-OX12 | o2_room | alt | Fixed room O2 monitor, 0-25 %, two relays (OX-6's in-stock sibling) | JMAC Supply: Macurco OX-12 | $650 ($640–$655) | 5 (3–7) | pass | [quote, 2026-12-12](https://www.jmac.com/Macurco_OX_12_p/macurco-ox-12.htm) |
| SAF-O2-ROOM-ZR | o2_room | alt | Fixed room O2 monitor with a 10-year zirconia sensor, alarms at 19.5 and 18.0 %, built-in 90 dB horn | PureAire: 99016 | $2,453 ($2,443–$2,468) | 5 (3–7) | pass | [quote, 2026-12-12](http://www.pureairemonitoring.com/99016) |
| SAF-O2-TRACE | o2_trace | FT-1 | Trace O2 analyzer (ppm) on the chamber exhaust for the laser's O2 permissive | eBay: Alpha Omega Instruments Series 3000 (used) | $726 ($726–$878) | 8 (5–12) | pass | [quote, 2026-12-11](https://www.ebay.com/itm/327057111430) |
| SAF-O2-TRACE-PUREAIRE | o2_trace | alt | Trace O2 analyzer 0-1000 ppm, zirconia, KF25 mount, 2 relays | PureAire: 99097 | $5,682 ($5,672–$5,697) | 5 (3–7) | pass | [quote, 2026-12-12](https://www.pureairemonitoring.com/oxygen-analyzer-0-1000ppm/) |
| SAF-O2-TRACE-GPR | o2_trace | alt | Trace O2 analyzer, 0-10/100/1000 ppm, galvanic cell | Instrumart: AII GPR-1500 GB | $2,716 ($2,706–$2,731) | 47 (47–47) | pass | [quote, 2026-12-12](https://www.instrumart.com/products/46334/aii-gpr-1500-gb-gpr-2500-gb-oxygen-monitors) |
| SAF-O2-PCT-EXH | o2_pct | FT-1 | Percent-range O2 transmitter on the exhaust: the lid opens only when it reads air | JMAC Supply: Macurco OX-6 (second unit) | $595 ($595–$595) | 5 (3–7) | pass | [quote, 2026-12-12](https://jmac.com/Macurco_OX_6_p/macurco-ox-6.htm) |
| SAF-O2-PCT-SST | o2_pct | alt | Zirconia O2 sensor board, 0.12-25 %, 4-20 mA (24 VDC) | Digi-Key: SST OXY-LC-A25-455 | $368 ($366–$373) | 5 (3–7) | pass | [quote, 2026-12-12](https://www.digikey.com/en/products/detail/sst-sensing-ltd/OXY-LC-A25-455/16720749) |
| SAF-AR-REG | argon_reg | FT-1 | Argon regulator (CGA 580, 0-145 psig) and an 86 L/min rotameter | Baker's Gas + Global Test Supply: Harris 25GX 3000540 + Dwyer RMC-104 | $480 ($429–$532) | 10 (5–16) | pass | [quote, 2026-12-11](https://www.globaltestsupply.com/product/dwyer-rmc-104-10-inch-scale-flow-meter-40-400-scf) |
| SAF-AR-REG-2STAGE | argon_reg | alt | Two-stage argon regulator, CGA 580, 0-50 psi (steady delivery as the cylinder empties; rotameter as above) | DK Hardware: Miller/Smith 35-50-580 | $705 ($700–$715) | 5 (3–7) | pass | [quote, 2026-12-12](https://www.dkhardware.com/miller-smith-35-50-580-580-cga-inlet-connection-female-fitting-50-max-psi-nitrogen-helium-inert-welding-regulator-product-8680963.html) |
| SAF-AR-ORIFICE | argon_reg | alt | 0.070 in. flow-restrictor orifice after the regulator (about 110 L/min of argon at 50 psig) | O'Keefe Controls: B-70-BR | $34 ($32–$39) | 10 (5–20) | **fail** | [quote, 2026-12-12](https://catalog.okeefecontrols.com/item/precision-metal-orifices-npt-connections/precision-metal-orifices-npt-hex-nipple/b-70-br) |
| SAF-AR-STAND | argon_stand | FT-1 | Gas-cylinder process stand, 2 cylinders, strapped | Justrite: 35306 | $641 ($601–$681) | 10 (5–15) | pass | [quote, 2026-12-11](https://www.justrite.com/gas-cylinder-process-stand-2-cylinder-capacity-steel-35306) |
| SAF-CYL-RACKS | argon_stand | **have** | Cylinder racks from the atomizer's work order, if one place is free | (in CB 154): (R4939) | $0 ($0–$0) | 0 (0–0) | pass | datasheet |
| SAF-RELIEF | argon_relief | FT-1 | Passive relief below +20 mbar on the box (relief valve or oil bubbler) and two door toggle clamps | McMaster: (not chosen) | $150 ($64–$235) | 2 (1–4) | pass | estimate |
| SAF-RELIEF-LINE | argon_relief | alt | 3 psig relief valve on the low-pressure line after the regulator | Global Test Supply: Generant VRV-250SS-V-3 | $67 ($63–$73) | 5 (3–7) | **fail** | [quote, 2026-12-12](https://www.globaltestsupply.com/product/generant-vrv-vent-relief-valve-ss-14-port-size-3-psig) |
| SAF-HEPA | exhaust | FT-1 | Exhaust HEPA housing and element | McMaster: 5169K72 + 9179K14 | $204 ($168–$241) | 2 (1–4) | pass | quote, 2026-11-17 |
| SAF-EXHAUST-RUN | exhaust | FT-1 | Facilities runs the building exhaust (already close by in CB 154) to the machine's exhaust port | BYU Physical Facilities: (work order) | $800 ($300–$2,000) | 28 (14–42) | pass | estimate |
| SAF-HEPA-CAP | exhaust | alt | HEPA capsule filter, 99.97 % at 0.3 µm, 1/2 in. barbs | Krackeler Scientific: Whatman HEPA-CAP 75 (6702-7500) | $208 ($203–$218) | 10 (5–15) | pass | [quote, 2026-12-12](https://krackeler.com/catalog/product/3701/Whatman-8482-HEPA-VENT-8482-and-HEPA-CAP-8482-Filters) |
| SAF-GLOVEBOX-LAB | glovebox | **have** | The lab's LC Technology single-user glovebox in CB 154 (inert gas >= 99.995 % at 60 psi) | (in CB 154): LC Technology glovebox | $0 ($0–$0) | 0 (0–0) | pass | datasheet |
| SAF-GLOVEBOX-CLEATECH | glovebox | alt | Static-dissipative PVC glovebox with airlock, argon purge, two 8 in. ports (if the lab's is not free) | Cleatech: 2100 series, static-dissipative PVC + airlock | $3,821 ($3,721–$3,971) | 17 (17–17) | pass | [quote, 2026-12-12](https://www.laboratory-supply.net/?p=39026) |
| SAF-GLOVEBOX-CS | glovebox | alt | Compact purge glovebox, 30 L airlock | ConductScience: CS-USA-GLOVEBOX-S | $1,958 ($1,858–$2,058) | 5 (3–7) | pass | [quote, 2026-12-12](https://conductscience.com/lab/acrylic-inert-atmosphere-glove-box) |
| SAF-GLOVEBAG | glovebox | alt | Polyethylene glove bag, 27 x 17 x 12 in., for occasional transfers | Thermo Fisher Scientific: 092717.LK | $177 ($172–$187) | 10 (5–15) | pass | [quote, 2026-12-12](https://www.thermofisher.com/order/catalog/product/092717.LK) |
| SAF-VAC-LAB | vacuum | **have** | CB 154's explosion-proof vacuum on its own 1PA-4 circuit and a 35 CFM air line | (in CB 154): (installed under R4939) | $0 ($0–$0) | 0 (0–0) | pass | datasheet |
| SAF-AIR-LINE | vacuum | **have** | CB 154's compressed-air line, 35 CFM at 80-100 psi, 1/2 in. | (in CB 154): (R4939) | $0 ($0–$0) | 0 (0–0) | n/a | datasheet |
| SAF-VAC-5572N116 | vacuum | alt | Air-powered vacuum listed Class II Div 1 Groups E, F, G | McMaster: 5572N116 | $3,467 ($3,427–$3,507) | 3 (1–7) | pass | quote, 2026-11-17 |
| SAF-VAC-DYNA-AIR | vacuum | alt | Pneumatic immersion (wet) vacuum for combustible metal dust, HEPA H14 | National Industrial: Dynabrade 61496 | $7,753 ($7,703–$7,803) | 21 (14–35) | pass | [quote, 2026-12-12](https://www.nextind.com/itemdetail/11777-61496) |
| SAF-VAC-DYNA-120V | vacuum | alt | Electric (120 V) immersion vacuum for combustible metal dust | A&M Industrial: Dynabrade 61495 | $14,156 ($14,106–$14,206) | 12 (12–12) | pass | [quote, 2026-12-12](https://www.am-ind.com/product/6050911) |
| SAF-ENCLOSURE-AIR | room | **have** | The ~1,300 ft³ containment enclosure's dehumidifier air, 337-391 CFM through MERV 13 (15-18.5 ACH) | (in CB 154): (R4939) | $0 ($0–$0) | 0 (0–0) | n/a | datasheet |
| SAF-CLASSD | class_d | FT-1 | Class D extinguisher, sodium chloride, 30 lb | McMaster: 6435T23 | $1,019 ($989–$1,049) | 3 (1–5) | pass | [quote, 2026-12-11](https://www.mcmaster.com/6435T23/) |
| SAF-SAND | class_d | FT-1 | Covered steel pail of dry sand by the machine | Uline + Lowe's: Uline S-20030GR pail x 3 (minimum order) + S-21135 lever-lock lid x 3 + 2 x 50 lb dried play sand | $117 ($107–$132) | 5 (3–7) | pass | [quote, 2026-12-12](https://www.uline.com/Product/Detail/S-20030GR/Pails/Steel-Pail-5-Gallon-Open-Top-Unlined-Gray) |
| SAF-CLASSD-ULINE | class_d | alt | Class D extinguisher, sodium chloride, 30 lb | Uline: S-25948 | $1,290 ($1,260–$1,330) | 5 (3–7) | pass | [quote, 2026-12-12](https://www.uline.com/Product/Detail/S-25948/Fire-Protection/Class-D-Fire-Extinguisher-30-lb) |
| SAF-CLASSD-B570 | class_d | alt | Amerex B570 Class D extinguisher, 30 lb (Super D, NaCl) | Safety Emporium: 09590 (Amerex B570) | $1,679 ($1,278–$1,679) | 5 (3–26) | pass | [quote, 2026-12-12](https://www.safetyemporium.com/09590) |
| SAF-CLASSD-PAIL | class_d | alt | Ansul Super D Class D agent, 50 lb pail, applied with a scoop | Safety Emporium: 09530 | $584 ($584–$584) | 8 (5–14) | pass | [quote, 2026-12-12](https://safetyemporium.com/09530) |
| SAF-BOND | bonding | FT-1 | Bonding and grounding: three 10 ft coiled bonding wires with clamps, a bus bar and a continuity tester | Global Industrial + (tester): Justrite 08496 x 3 + 1-ohm continuity tester | $362 ($303–$484) | 12 (12–12) | pass | [quote, 2026-12-12](https://www.globalindustrial.com/p/10-coiled-flexible-antistatic-wire-hand-clamp-with-1-4-terminal) |
| SAF-BAGOUT | bonding | FT-1 | Filter-change bag-out kit: conductive bags, butyl gloves, a non-sparking scoop; the transfer can is a SAF-SAND pail | (several): (kit) | $242 ($161–$322) | 4 (1–7) | pass | estimate |
| SAF-RESP | ppe | FT-1 | Full-facepiece respirator (medium) with a pair of P100 filters | Global Industrial: 3M 6800 + 3M 2091 | $315 ($305–$320) | 5 (3–7) | pass | [quote, 2026-12-12](https://www.globalindustrial.com/p/3m-reusable-respirator-full-facepiece-medium) |
| SAF-FR | ppe | FT-1 | Flame-resistant coveralls and heat-resistant gloves, for two operators | Uline: S-25126 FR coveralls (NFPA 2112) x 2 + Showa 8814 Charguard gloves (500 F) x 2 pairs | $258 ($253–$268) | 5 (3–7) | pass | [quote, 2026-12-12](https://www.uline.com/Product/Detail/S-25126-L/Work-Wear/Flame-Resistant-Coveralls-Large) |
| SAF-FIELD-EVAL | approval | fix | Field evaluation of the assembled machine by an approved agency (IFC 2024 §319.3.2), requested after assembly | (an NRTL's field-evaluation service): (service) | $6,000 ($2,500–$20,000) | 28 (14–84) | pass | estimate |
| SAF-CIRCUIT-NEW | approval | fix | A new 120 V 20 A branch circuit in CB 154 by Facilities (revision to R4939), for the non-laser loads | BYU Physical Facilities: (work order) | $1,500 ($800–$3,000) | 28 (14–56) | pass | estimate |
| SAF-FIELD-EVAL-PREBOOKED | approval | alt | The same field evaluation, with documents sent and the visit booked during procurement for the week after assembly | (an NRTL's field-evaluation service): (service) | $6,000 ($2,500–$20,000) | 11 (4–42) | pass | estimate |
| SAF-DHA-OUTSIDE | approval | alt | Dust hazard analysis by an outside engineering firm, if EHS can't do it in house (NFPA 660) | (process-safety consultant): (service) | $10,000 ($5,000–$30,000) | 42 (14–84) | pass | estimate |
| SAF-POWDER-TEST | approval | alt | Combustibility tests of the AlSi10Mg powder (Kst/Pmax, MIE, LOC) if the Fire Marshal won't accept published data | (dust-testing lab): (service) | $5,000 ($2,000–$15,000) | 42 (21–70) | pass | estimate |
<!-- END options -->

**Cheapest and fastest passing sets** ([`out/bundles.json`](out/bundles.json)). These swap gate-passing alternatives
into FT-1's safety items.

- **Cheapest:** $15,132 expected, against $16,419. The swaps:
  - Kentek's ACR-A5151G camera window for the NoIR one (same OD and 100 s rating; in stock);
  - IDEM INCH switches for the D4NS;
  - a Dold relay for the G9SE;
  - Newport glasses;
  - an SST O₂ board on the exhaust;
  - the atomizer's cylinder racks, if a place is free;
  - the field evaluation booked during procurement.
- **Fastest:** $20,179 expected. It uses Edmund's LS11 window (two in stock) and PureAire's trace analyzer, which is in
  stock. With those, no part is made to order, but the Facilities work still sets the longest lead.

Changing the relay or the switches changes FT-1's wiring drawings, so the controls run should agree first.

**Sites that blocked the reads or showed no price.** These were not bypassed. Several would need an account
(McMaster's prices, Airgas, Swagelok) or a quote request, which this run doesn't make. McMaster also stopped the
lab-Pi browser at its first page ("Access has been restricted"), so its parts keep PR 266's prices, and eBay
returned 403.

<!-- BEGIN blocked -->
| Category | Vendor | Part | Why no price |
|---|---|---|---|
| 1 enclosure | Lasermet | Laser Castle | WebFetch (price hidden) |
| 1 enclosure | Lasermet | Active Lucas Table Top | WebFetch (price hidden) |
| 1 enclosure | eBay sellers (various, incl. Cloudray store) | (search) | blocked: HTTP 403 Forbidden |
| 2 window | Phillips Safety | ALS-BLUEIR-0.125 | page read; no price shown |
| 2 window | Phillips Safety | ALS-1100-0.125 / ALS-1100-0.250 | page read; no price shown |
| 2 window | Edmund Optics | e.g. #53-136 LS14-DBY 100 x 200 mm; #56-595 LS14-DBW 304.8 x 304.8 mm | blocked: HTTP 403 Forbidden (WebFetch and plain request) |
| 2 window | Kentek (kenteklaserstore.com) | (search) | blocked: HTTP 403 Forbidden |
| 2 window | Phillips Safety | LPF-YAGDIO | page read; no price shown |
| 2 window | Lasermet | Glaser Jailer | WebFetch (price hidden) |
| 3 beam dump | Lasermet | BD-HCX-45 | WebFetch (price hidden) |
| 3 beam dump | LASER COMPONENTS (Kentek) | LC-ABD-0.75 / -2 / -2C / -4C | WebFetch (price hidden) |
| interlock switch (design) | Newark (via findchips listing) | D4NS-2CF | aggregator: price range only |
| interlock switch (design) | RS (via findchips listing) | D4NS-2CF (RS D4NS2CF) | aggregator: price range only |
| interlock switch (design) | Heilind Americas (via findchips listing) | D4NS-2CF | aggregator: price range only |
| interlock switch (design) | Newark (via findchips listing) | D4DS-K1 | aggregator: price range only |
| safety relay (design) | Newark (via findchips listing) | G9SE-201 | aggregator: price range only |
| interlock switch (design) | Omron Europe (maker page) | D4NS-2CF | WebFetch (price hidden) |
| interlock switch (design) | RS Americas (formerly Allied Electronics) | D4NS-2CF (RS 70266718) | blocked: HTTP 403 Forbidden (alliedelec.com 301-redirects to us.rs-online.com); price is s |
| alt safety relay | Digi-Key | 440R-S12R2 | WebFetch (not listed) |
| alt safety relay | Zoro | 750103 | blocked: HTTP 403 Forbidden; price is search snippet, unverified |
| alt tongue switch | Newark (via findchips listing) | AZ16-02ZVRK-M20 | aggregator: price range only |
| alt coded non-contact switch | RS (via findchips listing) | RSS16-D-ST8H (RS 103004370) | aggregator: price range only |
| alt guard-locking switch | findchips | AZM161 | WebFetch (not listed) |
| alt tongue switch | Pilz US eshop | 570000 (PSEN me1S / 1AS) | blocked: HTTP 403 Forbidden; price is search snippet, unverified |
| interlock switch (design) | Mouser | D4NS-2CF | blocked: no response within 30 s (timeout) |
| safety relay (design) | Mouser | G9SE-201 | blocked: no response within 30 s (timeout) |
| interlock switch (design) | Newark | D4NS-2CF | blocked: no response within 30 s (timeout) |
| interlock switch (design) | Galco | D4NS-2CF | blocked: HTTP 403 Forbidden |
| interlock switch (design) | Octopart (aggregator) | D4NS-2CF | blocked: HTTP 403 Forbidden |
| interlock switch (design) | MISUMI USA | D4NS-2CF | blocked: HTTP 403 Forbidden |
| interlock switch (design) | Arrow | D4NS-2CF | blocked: no response within 30 s (timeout) |
| safety relay (design) | Avnet | G9SE-201 | blocked: HTTP 400 Bad Request |
| safety relay (design) | e-sonic (Online Components) | G9SE-201 | blocked: no response within 30 s (timeout) |
| alt safety relay | Radwell | 440R-S12R2 | blocked: HTTP 403 Forbidden |
| alt safety relay | Rexel USA | 440R-S12R2 | blocked: HTTP 403 Forbidden |
| alt safety relay | TME (US site) | 750103 | blocked: HTTP 403 Forbidden |
| alt safety relay | Wolf Automation | 750103 | blocked: HTTP 403 Forbidden |
| alt safety relay | Pilz US eshop | 750103 | blocked: HTTP 403 Forbidden |
| alt tongue switch | The Parts Direct (aggregator) | AZ16-02ZVRK | blocked: HTTP 403 Forbidden |
| alt tongue switch | Newark | AZ16-02ZVRK-M20 (Newark 37AH8944) | blocked: no response within 30 s (timeout) |
| alt safety relay | Steiner Electric | ES-UA-5A | WebFetch (price hidden): page returned no product content |
| alt safety relay | Crescent Electric | SCR-21-I (Crescent 688137) | WebFetch (price hidden): only site navigation rendered across 256k characters |
| alt safety relay | Phoenix Contact (maker eshop) | 1009832 | blocked: HTTP 403 Forbidden |
| alt safety relay | Automation24 (ships from Germany) | 750103 | page read; no price shown |
| alt coded non-contact switch | Automation24 (ships from Germany) | 541011 | page read; no price shown |
| O2 deficiency monitor (room) | Zoro | 99016 | blocked: HTTP 403 |
| O2 deficiency monitor (room) | KeepSupply | GG-O2-C15 | blocked: HTTP 403 |
| O2 deficiency monitor (room) | CO2Meter | RAD-0002-ZR-HS2 | blocked: HTTP 429 Too Many Requests (two tries) |
| Trace O2 analyzer (ppm) | eBay | 3000-Y-230-BTP | blocked: HTTP 403 |
| Trace O2 analyzer (ppm) | Cambridge Sensotec | Rapidox 3100 | WebFetch (price hidden) |
| Trace O2 analyzer (ppm) | Cambridge Sensotec | Rapidox 3100 OEM-3 | WebFetch (price hidden) |
| Trace O2 analyzer (ppm) | York Scientific Technology | 3000TA | WebFetch (price hidden) |
| Trace O2 analyzer (ppm) | Advanced Micro Instruments (direct) | 2001RS / Watchdog | WebFetch (price hidden) |
| Argon regulator / relief / flow restrictor | Airgas | HCL3000540 | WebFetch (price hidden) |
| Argon regulator / relief / flow restrictor | Airgas | MIL35-50-580 | WebFetch (price hidden) |
| Argon regulator / relief / flow restrictor | Cyberweld | 0781-4263 (0-30 psig) | blocked: HTTP 429 Too Many Requests (three tries, 06:59-07:10Z) |
| Argon regulator / relief / flow restrictor | McMaster-Carr | 3687N122 | WebFetch (price hidden) |
| Argon regulator / relief / flow restrictor | Swagelok | SS-RL3S4 | WebFetch (price hidden) |
| Argon regulator / relief / flow restrictor | McMaster-Carr | (search) | blocked: JS (category page shows filters only, no product rows or prices) |
| Argon regulator / relief / flow restrictor | The Lee Company | (search) | WebFetch (price hidden) |
| Glove box / glove bag | Krackeler Scientific | Z530220 (45-Z530220-1EA) | WebFetch (price hidden) |
| Glove box / glove bag | MBraun | LABstar | WebFetch (price hidden) |
| Glove box / glove bag | Terra Universal | (search) | blocked: HTTP 403 |
| Glove box / glove bag | MSE Supplies | 818-GB | blocked: HTTP 429 Too Many Requests |
| Class D extinguisher / agent | WebstaurantStore | B570 (MFR 16882; item 62B16882) | WebFetch (price hidden) |
| Class D extinguisher / agent | McMaster-Carr | 6435T23 | WebFetch (price hidden) |
| Combustible metal dust vacuum | Ruwac USA | NA 250 | WebFetch (price hidden) |
| Combustible metal dust vacuum | clean.direct | EX1-5 RCT HEPA IS | blocked: HTTP 429 Too Many Requests (product and collection pages, 2 tries) |
| Combustible metal dust vacuum | McMaster-Carr | 5572N116 | blocked: JS (empty page; category pages /products/explosion-proof-vacuums/ and /products/c |
| Combustible metal dust vacuum | Fisher Scientific | 19-200-108 | blocked: timeout (no data in 30 s) |
| HEPA exhaust filtration | McMaster-Carr | 5169K72 + 9179K14 | WebFetch (price hidden) |
| Grounding/bonding | McMaster-Carr | 6955K5 (also 6955K6, 6955K541, 7610K21, 6997K55, 7223K15) | WebFetch (price hidden) |
| fire suppression | McMaster-Carr | 6435T23 | blocked: bot check - McMaster served 'Access has been restricted. We apologize for the int |
| dust control | McMaster-Carr | 5572N116 | blocked: not opened - McMaster blocked the session on its first page (6435T23) with 'Acces |
| dust control | McMaster-Carr | 5169K72 | blocked: not opened - McMaster blocked the session on its first page (6435T23) with 'Acces |
| dust control | McMaster-Carr | 9179K14 | blocked: not opened - McMaster blocked the session on its first page (6435T23) with 'Acces |
| inert gas venting | McMaster-Carr | (search) | blocked: not opened - McMaster blocked the session on its first page (6435T23) with 'Acces |
| enclosure material | McMaster-Carr | (search) | blocked: not opened - McMaster blocked the session on its first page (6435T23) with 'Acces |
| gas monitoring | eBay | 327057111430 | blocked: HTTP 403 eBay error page 'SORRY / Something went wrong on our end / Please go bac |
| Bag-out kit | International Plastics | SPC2436 | WebFetch: This product has been discontinued. |
| Bag-out kit | WebstaurantStore | 422CLF0508B | WebFetch: (the page served a category listing without the conductive bag) |
| Box relief | Labconco | 5441403 | WebFetch: (no price: 'Request a Quote') |
| Trace O2 analyzer | eBay | 327057111430 | WebFetch: HTTP 403 to the runner (and to the Pi browser in the earlier pass) |
| Field evaluation | (search) | (search) | WebSearch: (none found) |
<!-- END blocked -->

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
| NHZ, collimated 5 mm beam (head off) | 13.0 km | divergence 0.30 mrad full at 1/e²; 1/e² angle ÷ √2 = the 1/e angle Z136.1's formula takes (gate 1.6; 1.0-1.5 and day0/lso_numbers.py used 1/e², √2 short) |
| NHZ, direct beam through the f-theta, from the focus | 199 m | 19.7 mrad full angle at 1/e²; 1/e² angle ÷ √2 = the 1/e angle Z136.1's formula takes (gate 1.6; 1.0-1.5 and day0/lso_numbers.py used 1/e², √2 short) |
| NHZ, specular off a bare Al plate (R 0.9) | 188 m | from the focus, as above |
| NHZ, fiber end if the collimator came off | 28 m | 140 mrad full angle (taken as 1/e²); the YLR-300-AC's collimator is affixed, so this needs a broken fiber |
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

### B2. Beam-catch screening at the laser's power (gate 1.15, guard_screen; Edison task d071c346 in sources.md)

| Quantity | Value | Basis |
|---|---|---|
| 1/4 in. aluminum beam catch, 300 W, 52.7 mm past focus (71 kW/cm², P/d 0.29 kW/mm) | holds (to 1,278 W): plate +107 K, melt pool 0.36 mm | the gate's aluminum envelope (k 117 W/mK as 5083, solidus 477 °C as 7075; FT-1's 6061 bar holds to ~2.2 kW), hot absorptance 0.40; conduction mode (aluminum keyhole needs P/d of about 3-4 kW/mm, Guo et al. 2020) |
| 1/4 in. aluminum beam catch, 400 W, 52.7 mm past focus (94 kW/cm², P/d 0.38 kW/mm) | holds (to 1,278 W): plate +143 K, melt pool 0.48 mm | the gate's aluminum envelope (k 117 W/mK as 5083, solidus 477 °C as 7075; FT-1's 6061 bar holds to ~2.2 kW), hot absorptance 0.40; conduction mode (aluminum keyhole needs P/d of about 3-4 kW/mm, Guo et al. 2020) |
| 1/4 in. aluminum beam catch, 500 W, 52.7 mm past focus (118 kW/cm², P/d 0.48 kW/mm) | holds (to 1,278 W): plate +179 K, melt pool 0.60 mm | the gate's aluminum envelope (k 117 W/mK as 5083, solidus 477 °C as 7075; FT-1's 6061 bar holds to ~2.2 kW), hot absorptance 0.40; conduction mode (aluminum keyhole needs P/d of about 3-4 kW/mm, Guo et al. 2020) |
| 3 mm 304 stainless, 300 W | fails (to 141 W) | hot absorptance 0.60 (PR 266); cold-rolled 304 measures 0.37 and hot-rolled 0.56 (Bergström et al. 2007) |
| 4.8 mm 304 stainless, 300 W | fails (to 249 W) | hot absorptance 0.60 (PR 266); cold-rolled 304 measures 0.37 and hot-rolled 0.56 (Bergström et al. 2007) |
| 6 mm 304 stainless, 300 W | holds (to 328 W) | hot absorptance 0.60 (PR 266); cold-rolled 304 measures 0.37 and hot-rolled 0.56 (Bergström et al. 2007) |
| 3 mm mild steel, 300 W | holds (to 329 W) | hot absorptance 0.86: mild steel with mill scale or oxide (Bergström et al. 2007; cold-rolled 0.52) |
| 3 mm mild steel, 500 W | fails (to 329 W) | hot absorptance 0.86: mild steel with mill scale or oxide (Bergström et al. 2007; cold-rolled 0.52) |
| Steel keyhole threshold vs the stalled beam at 52.7 mm | 71 kW/cm² at 300 W, 118 kW/cm² at 500 W | about 100 kW/cm² for steels at 1 µm (Kleine 2010): a steel catch above ~425 W at this distance is outside the screening's conduction model |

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
| cold-rolled steel 1.2 mm (typical cabinet panel) at 0.3 m (w 3.0 mm, 2190 W/cm²) | t_1D >= 0.5 s; melts at cold absorptance | PR 266 §2 screening |
| 304 stainless 1.9 mm (Saginaw box wall and floor) at 0.3 m (w 3.0 mm, 2190 W/cm²) | t_1D >= 1.1 s; melts at cold absorptance | PR 266 §2 screening |
| cold-rolled steel 1.2 mm (typical cabinet panel) at 0.6 m (w 5.9 mm, 548 W/cm²) | t_1D >= 2 s; melts at cold absorptance | PR 266 §2 screening |
| 304 stainless 1.9 mm (Saginaw box wall and floor) at 0.6 m (w 5.9 mm, 548 W/cm²) | t_1D >= 4.4 s; melts at cold absorptance | PR 266 §2 screening |
| Reading | a cabinet's sheet-steel walls hold a stationary 300 W beam for seconds at most by this screen, so a bought enclosure counts as a passive guard only with the maker's IEC 60825-4 rating at >= 300 W, or with the beam held inside an inner opaque chamber (as in the box) | estimate |

### D2. Rated panels and windows with the EN 12254 beam-size factor (gate 1.15, rating_irradiance_w_cm2; PR 419's method)

| Quantity | Value | Basis |
|---|---|---|
| Stalled 300 W beam at 0.17 m past the focus (1/e diameter 2.4 mm) | 19,562 W/cm² as a 1 mm equivalent (peak 6,818 W/cm², factor 2.9) | power over the 1/e area (the Gaussian's peak) x F(d) = d^1.2233, d held to 1-15 mm (Gappenach et al. 2015, via PR 419); an estimate for panels and windows |
| Stalled 300 W beam at 0.3 m past the focus (1/e diameter 4.2 mm) | 12,586 W/cm² as a 1 mm equivalent (peak 2,190 W/cm², factor 5.7) | power over the 1/e area (the Gaussian's peak) x F(d) = d^1.2233, d held to 1-15 mm (Gappenach et al. 2015, via PR 419); an estimate for panels and windows |
| Stalled 300 W beam at 0.5 m past the focus (1/e diameter 7.0 mm) | 8,464 W/cm² as a 1 mm equivalent (peak 789 W/cm², factor 10.7) | power over the 1/e area (the Gaussian's peak) x F(d) = d^1.2233, d held to 1-15 mm (Gappenach et al. 2015, via PR 419); an estimate for panels and windows |
| Stalled 300 W beam at 0.86 m past the focus (1/e diameter 12.0 mm) | 5,555 W/cm² as a 1 mm equivalent (peak 267 W/cm², factor 20.8) | power over the 1/e area (the Gaussian's peak) x F(d) = d^1.2233, d held to 1-15 mm (Gappenach et al. 2015, via PR 419); an estimate for panels and windows |
| Stalled 300 W beam at 1.16 m past the focus (1/e diameter 16.1 mm) | 4,023 W/cm² as a 1 mm equivalent (peak 147 W/cm², factor 27.5) | power over the 1/e area (the Gaussian's peak) x F(d) = d^1.2233, d held to 1-15 mm (Gappenach et al. 2015, via PR 419); an estimate for panels and windows |
| Stalled 300 W beam at 1.63 m past the focus (1/e diameter 22.7 mm) | 2,038 W/cm² as a 1 mm equivalent (peak 74 W/cm², factor 27.5) | power over the 1/e area (the Gaussian's peak) x F(d) = d^1.2233, d held to 1-15 mm (Gappenach et al. 2015, via PR 419); an estimate for panels and windows |
| Stalled 300 W beam at 2.14 m past the focus (1/e diameter 29.8 mm) | 1,182 W/cm² as a 1 mm equivalent (peak 43 W/cm², factor 27.5) | power over the 1/e area (the Gaussian's peak) x F(d) = d^1.2233, d held to 1-15 mm (Gappenach et al. 2015, via PR 419); an estimate for panels and windows |
| LSI hardwall sheet, 4,000 W/cm² for 100 s (1 mm test beam): holds a stalled 300 W beam from | 1.16 m past the focus | the gate's LAS-13 and LAS-03 check (1.13); a rating tested with a wider beam would hold closer |
| Lasermet Laser Castle panel, 17,000 W/cm² (170 MW/m²) for 100 s (tested on 4 mm², taken as 1 mm): holds a stalled 300 W beam from | 0.20 m past the focus | the gate's LAS-13 and LAS-03 check (1.13); a rating tested with a wider beam would hold closer |
| NoIR YAGW125 or Kentek ACR-A5151G window, 300 W/cm² for 100 s: holds a stalled 300 W beam from | 4.25 m past the focus | the gate's LAS-13 and LAS-03 check (1.13); a rating tested with a wider beam would hold closer |
| EN 12254 D AB6 curtain or panel, 2,500 W/cm² as PR 419 reads it: holds a stalled 300 W beam from | 1.47 m past the focus | the gate's LAS-13 and LAS-03 check (1.13); a rating tested with a wider beam would hold closer |
| LSI hardwall at 0.3 m: the test beam its rating would need | >= 2.55 mm (1/e) | solved with rating_irradiance_w_cm2(300, 0.3, d) = 4,000 W/cm²; day0/requests.md asks LSI |
| Sensitivity: if F(d) kept growing past 15 mm, the same barriers would hold a stalled 300 W beam from | LSI hardwall 4,000 W/cm² 1.31 m; D AB6 2,500 W/cm² (PR 419's reading) 2.40 m; window 300 W/cm² 36.85 m | not the gate's rule: the gate holds F at its 15 mm value, as PR 419 does. In 100 s heat spreads only a few mm in a plastic, so a wider beam plausibly adds little (our reading); nothing at 0.17-0.86 m changes, because the beam there is under 15 mm |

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
cylinder gives 16.1 %, so **cylinders stay outside the containment enclosure**.

## Files

| File | What it is |
|---|---|
| [`gate.py`](gate.py) | the gate: rules, design schema, reference designs, laser and argon arithmetic |
| [`test_gate.py`](test_gate.py) | tests of the API shape and of each area's rules |
| [`options.py`](options.py) → [`options.csv`](options.csv) | every safety option, in the shared format (`area = safety`) |
| [`out/bundles.json`](out/bundles.json) | FT-1's safety items as drawn, with the fixes, and the parts alone |
| [`out/option-gate.json`](out/option-gate.json) | each option's `with_changes()` dict and the gate's verdict |
| [`reads/`](reads) | the vendor reads of 2026-12-12: three web passes (laser, interlocks, gas and powder), Uline and sand (`misc.csv`), the lab-Pi browser's Edmund and Kentek reads (`rig.csv`), and a second pass on the rows still estimated (`second_pass.csv`, 08:20 UTC); price text, stock or lead text, URL, read time, method, and every blocked or hidden read |
| [`siblings.py`](siblings.py) → [`out/sibling-chamber-gate.json`](out/sibling-chamber-gate.json) | the chamber run's 18 architectures through the gate, with each one's assumptions and `changes` dict |
| [`out/routes.json`](out/routes.json) | approval weeks and weeks to first print for the assembled and bought routes |
| [`nhz.py`](nhz.py) → [`out/nhz-300w.md`](out/nhz-300w.md), [`.csv`](out/nhz-300w.csv) | the 300 W hazard numbers for the box and a bought enclosure |
| [`tables.py`](tables.py) | refreshes this README's generated tables |
| [`sources.md`](sources.md) | every code, regulation, institutional page and paper used, how each was read, what wasn't readable, and the spot checks of the vendor reads |
| [`day0/requests.md`](day0/requests.md) | the requests to the Fire Marshal, LSO, EHS, Facilities, a field-evaluation body and sellers (written, not sent) |
| [`../../edison/pareto-safety-approval/`](../../edison/pareto-safety-approval) | Edison's literature answer on the approval path, with references and the whole trajectory |

## Limits

- The gate checks a design description, not hardware. A pass means the design has what the rules ask for; the
  LSO, EHS and the Fire Marshal decide.
- PL d as the required level for the lid function is our ISO 13849-1 risk-graph estimate (S2, F1, P2).
- The burn-through, O₂ and approval-time numbers are estimates, labeled as such in the tables.
- The gate checks that a design is well formed and meets the rules; it can't tell that a well-formed value is wrong
  (a window's OD typed as 7 when it is 5). An independent review of 1.5 (2026-12-12) found inputs that passed by
  default; 1.6 fails them, and the review's probes are tests. It also found the √2 error in the NHZ, which 1.6
  corrects. A second independent review, of 1.7, found 15 more (see "Version notes" at the end); 1.8 fails or
  handles them, and their probes are tests too. A third, of 1.8, found 10 more (see "Version notes"),
  which 1.9 fails or handles, a fourth, of 1.9, found 11 more, which 1.10 fails or handles, a fifth, of 1.10,
  found 9 more, which 1.11 fails or handles, a sixth, of 1.11, found 27 more powder names, which 1.12's closed
  list fails, a seventh, of 1.12 and 1.13, found 4 more, which 1.14 fixes, and an eighth, of 1.14, found 1 more,
  which 1.15 fixes. What remains:
  - a design merged onto the baseline inherits FT-1's optics unless it restates them (f = 420 mm would change the
    LSI panel check); since 1.8 an optic left as `None` fails instead;
  - the powder check reads the name, not a materials database. Since 1.12 a non-reactive flag counts only on one of
    the 69 names in `gate.NON_REACTIVE_POWDERS` (1.14), matched whole, so any other name, or a listed one with a size or lot
    added, is taken as reactive (a false fail that only asks for argon). A name that is simply false ("316L" for an
    aluminum powder) is still believed. The list's line between non-reactive and reactive (at most about 1 %
    aluminum or titanium) is this run's, not a standard's: NFPA 484 wasn't read. A non-reactive powder still gets
    every powder rule (POW-01 to POW-12 apply to any metal powder); the flag only lifts GAS-06's inert chamber and its
    O₂ interlock;
  - the gate takes `tool_free` and the panel names as given, and can't tell which panel is opened every build. A
    design that marks the lid as needing tools, leaves it without an interlock and interlocks only the beam tube
    passes LAS-05. The LSO's review of the drawings has to catch that;
  - `laser.min_stable_power_w` and the alignment power are taken as stated: a hardware cap at 1 mW with a stated
    lowest stable power of 1 mW asks only for OD 0 eyewear;
  - other stated facts are believed too. A cylinder said to hold 1e-9 m³ passes GAS-02's full-release check, and
    an enclosure described as a bought `commercial_class1` machine with a UL 2011 listing is treated as one;
  - with a single-loop laser, the second safety output must remove power or close a shutter; the gate notes this
    but has no field to check it, and `achieved_pl` is the designer's estimate;
  - the beam-size factor (1.13) was fitted on eyewear plastics (Gappenach et al. 2015); using it for panels and
    windows is an estimate, PR 419's and this gate's. The makers' test reports at our beam sizes decide, and a rating
    with no stated test beam is taken as a 1 mm one. The two runs also read EN 12254's AB6 differently (about
    100 W/cm² here, 2,500 W/cm² in PR 419); the Thorlabs fabric fails at 300 W either way;
  - for beams wider than 15 mm (a stalled beam more than about 1.1 m past the focus), the factor is held at its
    15 mm value, as in PR 419. In 100 s heat spreads only a few mm in a plastic, so a wider beam plausibly adds
    little (our reading, not a test). If the factor kept growing, LSI's sheets would hold from 1.31 m rather than
    1.16 m, a 2,500 W/cm² AB6 barrier from 2.40 m rather than 1.47 m, and a 300 W/cm² window from about 37 m rather
    than 4.25 m ([`nhz.py` §D2](out/nhz-300w.md)). Nothing at FT-1's distances changes;
  - eyewear is checked for its OD, not its damage rating. PR 419 found that FT-1's LG1 glasses (EN 207 D LB6) hold the
    collimated 300 W beam only up to 98 W, and that no 1 µm eyewear it read is rated higher, so its rule is to keep
    the laser at 30 W or less with the beam path open. The gate can't check a procedure; `day0/requests.md` asks the
    LSO whether that cap must be in hardware. Since 2026-12-13 the fast track's plan is stricter: with the box open or
    the beam tube off, the guide laser only, and every step above it in the closed, interlocked box
    ([`../../fast-track/day0/safety-equipment.md`](../../fast-track/day0/safety-equipment.md) §1–2). `ft1_as_drawn()`
    still sets `alignment_power_w` to 30 W. That only feeds the reported alignment OD: LAS-14 checks the eyewear
    against the full beam unless a hardware cap is set, so no pass or fail changes;
  - the plate envelopes are conservative for a known alloy (FT-1's 6061 bar holds to ~2.2 kW, the envelope says
    ~1.3 kW), and the screening assumes conduction; nhz.py §B2 checks that for FT-1's geometry (a steel catch above
    ~425 W at deck level would be past the keyhole threshold), but the gate doesn't know a plate's distance from the
    focus;
  - `thick_metal` was a declared category, not a calculation. Since 1.7 it is a calculation (`guard_screen`), and
    Edison's literature check ([`sources.md`](sources.md), task `d071c346`) supports it: 10 mm aluminum held
    1.5 kW with no perforation, and FT-1's stalled beam stays in conduction mode. It is still a screening, though.
    IEC 60825-4 qualifies a guard by test (six samples or more), and published burn-through data at 300–500 W on
    mm-size spots weren't found.

## Version notes: what each gate version changed for callers

Oldest first. The API (names and return shapes) is the same since 1.0; the short list under "How the other runs call it" has one line per version.

**1.6 fails closed, and that can turn a caller's pass into a fail.** An independent review of 1.5 found about 40
inputs that passed and a dozen that crashed: `key_switch: 0`, `secured: "no"`, `listing: "CE_marked"`, a misspelled
key, `inert_gas: "none"`, NaN, a window "rated for direct" with no rating numbers, `thick_metal` at any power, and
more. Now `check()` validates the design first (`gate.SCHEMA`, `gate.validate()`), and each
problem fails the area's new -00 rule (LAS-00, GAS-00, POW-00, ELE-00); an area that raises fails its -00 rule
instead of crashing. All of the review's probes are tests now (`test_fail_closed`). What a caller may notice:
- **Changing `enclosure.type` alone now fails LAS-00.** Restate `wall_material`, `wall_thickness_mm`,
  `scan_cone_surfaces`, `scan_cone_material`, `scan_cone_thickness_mm` (1.7), `access_panels`, `windows` and
  `beam_path_enclosed` (`gate.TYPE_DEPENDENT`; `None` counts as stated). Ready-made `changes` for 17 chamber
  architectures, including the 12 in. cube (CH-07), are in
  [`out/sibling-chamber-gate.json`](out/sibling-chamber-gate.json). The same holds for `gas.supply.kind` and
  `interlocks.logic.part`/`kind`.
- **What this does to the optimizer's front** (branch `claude/pareto-optimizer-20261212`). Every row it evaluates
  (215,462 in `pareto.csv.gz` at `00bcc3ec`) reduces to 132 distinct gate cases. These were re-run in `/tmp` with
  this branch's gate, at `c204d4ef` (which carried gate 1.2) and at `00bcc3ec` (gate 1.5):
  - Under 1.6, 108 of the 132 "pass if confirmed" results turned to fail: every design with a laser above 300 W on
    LAS-13, and every cube on LAS-00.
  - Under 1.7 the 66 box cases come out as before, and the 66 cubes fail only LAS-00, because `gate_design` sets just
    `{"type": "vacuum_chamber"}`. That is the intended result: inheriting FT-1's lid and beam-tube switches for a
    chamber with a front door would be a false pass.
  - Restating the cube as CH-07 does (two lines in `gatelink.gate_design`) brings all 132 back to their earlier
    results, rule for rule:

  ```python
  cube = next(r for r in json.load(open("desktop-lpbf/pareto/safety/out/sibling-chamber-gate.json"))["results"]
              if r["option_id"] == "CH-07")["changes"]
  ch["enclosure"], ch["interlocks"] = cube["enclosure"], cube["interlocks"]   # in place of {"type": "vacuum_chamber"}
  ```

  The controls run (82 options, gate read live from this branch) and the commercial run (44 machines, pinned to 1.3)
  give the same results under 1.7 as before.
- `first_print_weeks()` returns `None` for a design that fails (a failing design drops the needs of the rules it
  fails, so its weeks looked shorter), and it accepts one number for `build_weeks`.
- `check(d, areas=())` raises `ValueError`.
- New optional fields: `room.supply_space_monitor` (cylinders in another space need their own monitor) and
  `powder.maq_kg` (needed at 5 lb or more of powder).
- Stricter rules: POW-03 fails `open_with_lev` as its text says; ELE-07 fails a non-Class 2 safety supply; LAS-07
  fails a single-channel device; a deficiency alarm must be set at 19.5–20.9 % O₂; the hardware-capped eyewear check
  uses `laser.min_stable_power_w` too.
- **The NHZ was √2 short.** Z136.1's formula takes 1/e beam angles and 1.0–1.5 gave it 1/e² ones (as PR 266's
  `safety_calcs.py` and FT-1's `day0/lso_numbers.py` do): at 300 W it is 199 m from the focus, not 140 m; 188 m
  specular; 28 m from a bare fiber; 13 km collimated. No rule used the NHZ, and the ODs and irradiances were
  right.

**1.8 closes 15 more gaps that a second independent review found in 1.7, and changes one result in another run.**
The review's probes are tests now (`test_fail_closed_18`), and its independent recomputation of the NHZ, ODs,
irradiance, O₂ and plate numbers matched the gate's. What a caller may notice:
- **A maker's Class 1 certification counts only on a `commercial_class1` enclosure** rated for the laser's power.
  1.7 accepted `class1_claim: "maker_certified"` on any enclosure, so a box we build could claim it and skip LAS-13's
  plate screening (0.5 mm 304 passed at 2 kW).
- **Windows:** one that doesn't say what it `sees` is taken to see the direct beam (1.7 skipped it); one that no eye
  can reach still needs its burn-through rating if the beam can reach it; `rated_for: "diffuse"` in the beam fails.
- **No more silent defaults.** A missing `laser.wavelength_nm`, `m2`, `beam_diameter_mm` or `focal_length_mm` fails
  LAS-00 instead of taking FT-1's value (the LSI panel check passes at f = 254 mm and fails at 420 mm).
  `laser.interlock_channels` must be 1 or more (LAS-11), `laser.min_stable_power_w` is needed with a hardware
  alignment cap (LAS-14), and `gas.supply.space` is needed (GAS-02).
- **Circuits:** each gives `receptacle_a` or says `"hardwired": true` (ELE-01), and each says what sheet E1.0 assigns
  it to (`assigned_to`, `null` if nothing; ELE-02).
- **Contradictions fail:** `inert_gas: "none"` with cylinders connected (GAS-00); argon flowing with no cylinder
  connected (GAS-02); a powder named for aluminum or titanium marked `reactive_metal: false` (taken as reactive, so
  GAS-06 applies); `acceptance: "listed"` for a machine that isn't listed to UL 2011 (ELE-08); and a design with no
  interlocked panel at all, since the chamber is opened every build (LAS-05).
- **Type changes** must also restate the rated-panel distance and rating (`enclosure.type`) and the supply's
  regulator, restraint and location (`gas.supply.kind`). `class1_claim` and `achieved_pl` are left off on purpose:
  the first is checked against the enclosure type, and LAS-06 and LAS-07 bound the second.
- **Plates are envelopes.** `"aluminum"` takes 5083's conductivity and 7075's solidus, so 1/4 in. holds to ~1.3 kW
  (1.7's 6061 gave ~2.3 kW; FT-1's 6061-T6511 bar itself holds to ~2.2 kW). Mild steel takes the 0.86 absorptance
  of mill scale (3 mm holds to ~330 W, was ~470 W), and copper 0.80 for black oxide. 300–500 W still pass on the
  baseline's plate.
- **No crashes.** A 400-digit integer, malformed `_inherited` or `_replaced`, numpy scalars and tuples are read or
  failed, not raised. `first_print_weeks` raises `ValueError` for `build_weeks` that aren't one finite number or
  three, `guard_screen`, `beam_irradiance_w_cm2` and `od_diffuse` raise `ValueError` on NaN or negative input, and
  `bought_machine(power_w=None)` builds a design that fails instead of raising `TypeError`.
- POW-07's 5 lb is 2.268 kg (was 2.27), POW-13 is marked advisory (it never fails), and LAS-07's text now says what
  the gate checks.
- **Effect on the other runs, re-run in `/tmp` with 1.8.** These give the same results as under 1.7:
  - the optimizer's 132 gate cases, at `00bcc3ec` and at its newest head `2b03991b`;
  - the controls run's options, 82 at `a3cd95f6` and 89 at `d04e0000`;
  - this folder's 77 options and 17 chambers.

  The commercial run's three Mastrex machines (MX100, MX100 PRO, MX120) go from "passes once documented" to "fails"
  (at `9d7b7826` and at its newest head `fcc24a4a`), only on ELE-01, because their new 35 A circuit sets
  `receptacle_a: None` without saying it is hardwired. Adding `"hardwired": True` to that circuit in
  `commercial.py`'s `gate_circuits()` gives results identical to 1.7's. (Under 1.9 that circuit also needs a
  lockable disconnect; see below.)

**1.9 closes 10 more gaps that a third independent review found in 1.8, and asks one more line of the commercial
run.** The review's probes are tests now (`test_fail_closed_19`). What a caller may notice:
- **A hardwired circuit needs a lockable disconnect** (ELE-05). With no plug to pull, `electrical.isolation:
  "cord_and_plug"` doesn't cover it; OSHA 1910.147(c)(2)(iii) asks that isolating devices on new equipment accept a
  lockout device. OSHA's definitions (1910.147(b)) count a manually operated circuit breaker as an isolating device,
  so the circuit's own breaker with a breaker lockout device can be the `"lockable_disconnect"`.
- **`reactive_metal: false` counts only on a powder the gate knows.** The name must be a steel, stainless steel,
  nickel, cobalt, copper, tungsten or molybdenum alloy (`gate.known_non_reactive()`: 316L, 17-4PH, IN718, CoCrMo,
  MS1, CuCrZr, GRCop-42 and the like) and must name no reactive metal anywhere. 1.8's screen missed TiAl, NiTi,
  AZ91D, WE43, Zircaloy-4, 2219 and others. It catches those now, and a name it doesn't know, or no name, is taken as
  reactive, so GAS-06 applies. A lot number or a year after "lot" or "received" doesn't make a steel reactive. Words
  in parentheses still count, so "IN718 (Ni-Cr-Fe-Nb-Mo-Ti-Al)" is taken as reactive: give the name alone.
- **A UL 2011 listing counts only on a bought machine** (`enclosure.type: "commercial_class1"`; POW-11 and ELE-08).
  1.8 let a box we build claim `UL2011_listed` and skip the field evaluation.
- **More contradictions fail.** `inert_gas: "none"` with a house line or a process flow fails GAS-00. Argon flowing
  from cylinders that hold nothing (`gas_m3_each: 0`) fails GAS-02; it had made the full-release check pass at 0 m³.
- **Every access panel needs a name, and every interlock device the panel it is `on`** (LAS-05, LAS-06). In 1.8 an
  unnamed device "guarded" an unnamed panel.
- **A window an eye can reach that `sees: "none"`** is checked for diffuse light, so it needs its OD and distance
  (LAS-03).
- **`laser.min_stable_power_w` must be above 0** (LAS-00). A 0 made the hardware-capped eyewear check pass at OD 0.
- **Circuits:** `assigned_to: ""` fails ELE-02. A new circuit, or one Facilities has confirmed free, no longer needs
  `assigned_to`.
- POW-07 triggers at exactly 5 lb (2.26796185 kg); 1.8's `5 * 0.45359237` rounded just above it.
- **No crashes.**
  - Overflow and underflow in `guard_screen`, `od_diffuse`, `beam_irradiance_w_cm2` and `first_print_weeks` raise
    `ValueError`, and a plate the screening can't compute fails LAS-13.
  - `with_changes` raises `TypeError` for nesting deep enough to recurse, and for a malformed base `_inherited` (0,
    `False`, `""`, `{}`). It takes numpy values and unhashable names.
  - A `_replaced` key that isn't a string fails every area's -00 rule instead of crashing the note.
- **Effect on the other runs, re-run in `/tmp` with 1.9 at their newest heads:**
  - the optimizer's 132 gate cases at `6069ad85`, which now runs 1.8 itself: identical (72 strict passes, all 132
    if confirmed);
  - the controls run's 90 options at `c46b26b8`: identical, apart from one note's wording;
  - this folder's 77 options, 17 chambers, routes and bundles: identical.

  The commercial run (`7f936efb`) now gives the Mastrex 35 A circuit `"hardwired": True`, as asked after 1.8. But its
  designs keep the baseline's cord-and-plug isolation, so under 1.9 the MX100, MX100 PRO and MX120 fail ELE-05 even
  once documented. One more line fixes it. Set `electrical.isolation` to `"lockable_disconnect"` on both of
  `bought_machine()`'s designs for the 120V-35A class (in `/tmp`, all 45 machines then come out as under 1.8). Whether
  the circuit's $1,500–5,000 estimate covers a breaker lockout or a disconnect is for that run to say. (Since 1.10,
  `bought_machine()` sets the lockable disconnect itself for a hardwired circuit, so that run needs no change.)

**1.10 closes 11 more gaps that a fourth independent review found in 1.9.** The review's probes are tests now
(`test_fail_closed_110`; 18 tests pass). What a caller may notice:
- **A powder name counts as non-reactive only if all of it is known.** Outside parentheses, every word must be a
  known steel, nickel, cobalt, copper, tungsten or molybdenum designation, or a plain word: powder, atomized, a lot
  or a date, a size in µm. 1.9 credited a name with one known word in it, so "W.Nr. 3.7165" (Ti-6Al-4V: the bare
  "W" matched), "316L/TC4", "IN718/Grade 5" and "Grade 5 Co." passed. Its stainless grades also matched "319-T6", a
  cast aluminum alloy. The deny screen now catches W.Nr. 3.xxxx light-metal numbers, titanium grades, TC4 and TA15,
  ADC12 and A6061, EN AC-/AW- aluminum, beryllium copper ("Cu-Be", C17200) and "Alu-Bronze". Aluminum numbers in
  parentheses count too ("316L (AA2024)"). "Et al" is no longer stripped, because "Fe et Al" hid the Al.
- **Common names that 1.9 failed now pass:** "IN 718", "IN-718", "17/4 PH", "17–4PH", "316Ti", "316 L",
  "UNS S31603", "Cu-Cr-Zr", "Co-Cr-Mo", "Inconel® 718", "X2CrNiMo17-12-2", "AISI 4140" and the like. Give the alloy's
  name alone, with the supplier or lot in parentheses; a name over 200 characters is taken as reactive.
- **Titanium, magnesium, zirconium and lithium powders need argon** (GAS-06). They react with nitrogen, and 1.9
  passed Ti-6Al-4V and AZ91D under nitrogen. Nitrogen still counts for an aluminum alloy or a known non-reactive
  powder (1.11: only for a known non-reactive powder). This is a conservative program rule: NFPA 484, where such a rule would sit, wasn't read.
- **A circuit marked new that E1.0 assigns to an instrument** still needs Facilities' confirmation (ELE-02); 1.9 let
  `new: true` override it. A circuit can't be both hardwired and on a receptacle (ELE-01).
- **Two panels can't share a name** (LAS-05). With names stripped of spaces in 1.9, panels "lid" and "lid " shared
  one device.
- **`inert_gas: "none"` must state `gas.supply.connected` and `gas.process_flow_lpm`** (as 0; GAS-00).
- **Helpers:** `laser_numbers`, `nohd_m`, `od_needed`, `od_diffuse` (including `rho`), `o2_after_release`,
  `o2_steady` and `o2_after_hours` raise `ValueError` on a non-finite, negative or zero argument where it matters (1.9
  returned 34.5 % O₂ for a negative release). `first_print_weeks` raises `ValueError` for a list that contains
  itself, and `check(areas=...)` raises `ValueError` for any malformed `areas`.
- `bought_machine(circuits=[...])` gives a hardwired circuit `isolation: "lockable_disconnect"`. The lab installs it;
  a breaker lockout can serve.
- **Effect on the other runs, re-run in `/tmp` with 1.10:**
  - the optimizer's 132 gate cases at `6069ad85`: identical to 1.8 (72 strict passes, all 132 if confirmed);
  - the controls run's 90 options at `c46b26b8`: identical, apart from one note's wording;
  - the commercial run's 45 machines at `7f936efb`, as they are: identical to 1.8;
  - this folder's 77 options, 17 chambers, routes and bundles: identical.

**1.11 closes 9 more gaps that a fifth independent review found in 1.10, and one more found while checking them.**
The probes are tests now (`test_fail_closed_111`; 19 tests pass). What a caller may notice:
- **Every reactive powder needs argon** (GAS-06). Nitrogen counts only for a powder marked non-reactive that the
  gate knows to be non-reactive. 1.10 let an aluminum alloy use nitrogen, and its aluminum test read titanium alloys
  named by their aluminum ("6Al-4V ELI", "3Al-2.5V", "48Al-2Cr-2Nb") as aluminum. AlSi10Mg under nitrogen now fails
  too. It is still a conservative program rule (NFPA 484 wasn't read), and no run in the study uses nitrogen.
- **Words in parentheses must be plain or known too.** 1.10 dropped what was in parentheses and left it to the
  reactive-name screen, which doesn't know every reactive alloy, so "IN 625 (Silumin)", "316L (BT6)" and
  "316L (C103)" passed as non-reactive. Inside parentheses a word now has to be a plain one, a known designation
  ("316L (1.4404)") or one of a few powder suppliers (Carpenter, Sandvik Osprey, EOS, Höganäs, Oerlikon and the
  like); an unclosed parenthesis is unknown. Of the review's 127,699 names built from 91 reactive and 35
  non-reactive ones, none that contains a reactive name is known now, and every plain non-reactive name still is.
- **Look-alike letters.** A name with letters outside plain ASCII after normalization (a Cyrillic "Т" in "Тi-6Al-4V",
  a dotless ı) is taken as reactive, and invisible characters (a zero-width space or soft hyphen inside "Ti") are
  dropped before the screens read the name. ™ and ® are dropped before normalization, so "Stellite™ 6" is known
  again and "17-4PH (Ti™)" names titanium.
- **More aluminum names:** "Duralumin", "7075Al", and 4047, 4043, 4032, 2195, 2099, 2050, 2139, 6013 and 7020. The
  allow-list no longer takes a reactive symbol or a run of digits stuck onto a known designation ("Haynes 282Ti",
  "18Ni3002195", "CuZr702", "Hastelloy X2195").
- **Sizes:** digits count as a powder size only as one or two numbers of up to three digits before um, micron or
  mesh ("15-45 µm", "45um"), so "316L/4047 15-45 um" is no longer known. "Maraging 300", "Nickel 200", "17-4PH SS"
  and "316L 15-45µm", which 1.10 failed, are known.
- **LAS-05's duplicate-name check is linear** (16,000 panels took 2 s, now 0.04 s). `laser_numbers` raises
  `ValueError` instead of returning infinity for a wavelength of 1e-150 nm, and `od_needed` doesn't go below 0 (as
  `od_diffuse`).
- **Effect on the other runs, re-run in `/tmp` at their newest heads with 1.10 and with 1.11:**
  - the optimizer's 132 gate cases at `51bb9a7b`, which now runs 1.10 itself: identical (72 strict passes, all 132
    if confirmed);
  - the controls run's 92 options at `4d3939d2`: identical;
  - the commercial run's 49 rows at `3a0c5653`: identical;
  - the chamber run's own check of its 18 options at `667c7a5e` (CH-16 now has 3/8 in. 6061 walls, and CH-18 is a
    steel-walled portal): identical, with 17 passing and CH-11 failing LAS-01;
  - this folder's 77 options, 17 chambers, routes and bundles: identical. `siblings.py` now reads the chamber run at
    `667c7a5e`, which adds CH-18; it passes, like CH-16, with the beam-catch plate.

**1.12 replaces the powder-name parser with a closed list, after a sixth independent review found 27 more names that
1.11 read as non-reactive.** The first attempt at this issue started the review and its retry finished it; the probes
are tests now (`test_fail_closed_112`; 20 tests pass). What a caller may notice:
- **A non-reactive flag counts only on a name from `gate.NON_REACTIVE_POWDERS`:** 74 iron, steel, nickel, cobalt,
  copper, tungsten and molybdenum alloys with at most about 1 % aluminum or titanium, matched whole. Case, spaces,
  hyphens, periods, slashes, ™ and ®, a steel's AISI, SAE, SS, SUS, UNS, W.Nr. or "stainless (steel)" words and a
  trailing "powder" don't matter; any character outside printable ASCII makes the name unknown. 1.8–1.11 parsed the
  name instead (designations, sizes, lots, suppliers, parentheses), and each of five reviews found names the parser
  got wrong. The sixth found:
  - aluminum bronzes ("Alloy 954", "Alloy 958", "Alloy 642"), cast aluminum ("Alloy 712") and zirconium ("Alloy
    702"), all read as nickel alloys;
  - beryllium copper ("Copper Alloy 25 -325 mesh", "Nickel 360"), titanium grade 19 and AM60 magnesium read as the
    first number of a size;
  - 6061 or 7075 split by a combining or variation character (U+034F, U+FE0F, U+2065) that 1.11 didn't drop;
  - symbol letters ("316L (🆃🅸)", regional-indicator letters), "316L + TiN", C15000 (zirconium copper) and C19900
    (titanium copper).
- **A listed name with anything added is unknown, so taken as reactive:** a size ("316L 15-45 µm"), a lot, a supplier
  in parentheses ("316L (Carpenter)"), a purity ("Copper (99.9%)"). This replaces 1.10's advice to put the supplier or
  lot in parentheses: put them in a key of your own that starts with "_" (`powder._lot`), which the gate ignores.
- **Left off on purpose:** gamma-prime nickel alloys with a few percent of aluminum and titanium (Haynes 282, IN738LC,
  IN939, Monel K-500), aluminum bronzes, beryllium, zirconium and titanium coppers, brasses, and names too vague to
  rule those out ("bronze", "copper alloy", "nickel alloy", "maraging steel"). 1.9–1.11 knew Haynes 282, IN738LC and
  Monel K-500. Taken as reactive, they only need GAS-06's argon and O₂ interlock.
- **Of 252,476 names built by joining 71 reactive names and the 74 listed ones** (with separators, parentheses and
  "and"), only "316Ti" is known: "316" and "Ti" written together is the stainless grade 316Ti (Ti ≤ 0.7 %), which the
  list names.
- No rule changed. **Effect on the other runs, re-run in `/tmp` at their newest heads with 1.11 and with 1.12:**
  - the optimizer's 132 gate cases at `a7e53721`: identical (72 strict passes, all 132 if confirmed);
  - the controls run's 93 options at `f5296e7a`: identical;
  - the commercial run's 50 rows at `e193de33`: identical;
  - the chamber run's own check of its 18 options at `3657c765`: identical;
  - this folder's 77 options, 18 chambers, routes, bundles and NHZ tables: identical apart from the version string.

  None of these runs marks its powder non-reactive, so the list can't change their results.

**1.13 rates panels and windows with the EN 12254 beam-size factor, from PR 419's safety kit (issue 412).** EN 12254
tests a laser screen for 100 s with a 1 mm (1/e) beam, and a wider beam is harder on a screen than its irradiance
says. PR 419 (`day0/safety_kit.py` §D) multiplies the beam's power density by F(d) = d^1.2233 (d its 1/e diameter in
mm, held to 1–15 mm; Gappenach et al. 2015, [doi:10.1515/aot-2015-0043](https://doi.org/10.1515/aot-2015-0043)) before
comparing it with a barrier's rating. 1.2–1.12 compared the rating with the peak irradiance alone. The probes are tests
(`test_beam_size_factor_113`; 21 tests pass). What a caller may notice:
- **`gate.rating_irradiance_w_cm2(power_w, distance_m, rated_beam_mm=1.0, **optics)`** is what a rating must cover:
  the power density over the 1/e area (for a Gaussian, the peak irradiance 1.2–1.12 used) times F(d)/F(rated_beam_mm),
  never less than 1. It gives PR 419's numbers to the watt: 5,555, 2,038 and 1,182 W/cm² at 0.86, 1.63 and 2.14 m at
  300 W, and 555 W/cm² at 0.86 m at 30 W.
- **LAS-13 (rated panels) and LAS-03 (windows in the beam) use it.** A rating tested with a beam wider than 1 mm can
  say so with `enclosure.panel_rated_beam_mm` or `windows[].rated_beam_mm` (optional; not type-dependent, so no
  caller has to restate them).
- **One option changes: `SAF-ENC-LSI-HARDWALL` fails LAS-13.** Its sheets' 4,000 W/cm² was tested with a 1 mm beam,
  and the 4.2 mm beam at 0.3 m needs 12,586 W/cm². They hold from 1.16 m past the focus, or at 0.3 m with a rating
  for a 2.6 mm beam. The maker-certified enclosure (17,000 W/cm²) still passes at 0.3 m.
- **Effect on the other runs, re-run in `/tmp` at their newest heads with 1.12 and with 1.13:**
  - the optimizer's 132 gate cases at `a7e53721`: identical (72 strict passes, all 132 if confirmed);
  - the controls run's 93 options at `82049627`: identical;
  - the commercial run's 51 rows at `fef88f78`: identical;
  - the chamber run's own check of its 18 options at `0976fe31`: identical;
  - this folder's 18 chambers, routes, bundles and NHZ tables: identical (`nhz.py` gains a section, D2, with the 1 mm
    equivalents and where each rated barrier holds); of its 77 options only `SAF-ENC-LSI-HARDWALL` changes.

  No run calls the gate with rated panels or windows in the beam. The process run's `options_data.py` copies 1.11's
  panel check (`GATE18_PANEL_M`, `GATE18_PANEL_W_CM2`: the LSI sheets at 0.3 m) as a constraint on its optics. Under
  1.13 that constraint holds only with a rating for a wider beam, so that run (or the synthesis) should recheck it.
  It has since done so (`028fe89c`): its copy now applies the same factor, and gives 1.14's figures exactly (checked
  here at focal lengths of 100–420 mm).

**1.14 closes 4 gaps that a seventh independent review found in 1.12 and 1.13.** It found no crashes, and its
recomputation of the beam-size numbers (12,586 W/cm² at 0.3 m, 1.16 m, 2.6 mm) matched. The probes are tests
(`test_fail_closed_114`; 22 tests pass). What a caller may notice:
- **"Alloy 718" and "Alloy 625" leave `NON_REACTIVE_POWDERS`.** "718" is also the original brazing name of 4047
  (BAlSi-4, aluminum with 12 % silicon; [Airgas](https://www.airgas.com/product/Welding-Products/Filler-Metal/TIG-Rod-%28GTAW%29/TIG-Rod---Aluminum/p/ATC404736062)),
  and "625" the old number of C62500, an aluminum bronze
  ([MakeItFrom](https://www.makeitfrom.com/material-properties/UNS-C62500-Aluminum-Iron-Bronze)). "Inconel 718",
  "IN718", "UNS N07718", "Inconel 625", "IN625" and the W.Nr. numbers stay.
- **So do the generic "Steel", "Stainless" and "Tool steel"** (and with them "stainless steel"). They take in grades
  over the list's 1 % line, such as maraging 350 (about 1.4 % Ti), A-286 (about 2 % Ti), 17-7PH and PH 13-8 Mo (about
  1.1–1.5 % Al) and FeCrAl, while "Maraging steel" was already refused. Give the grade. The list has 69 names now.
- **A rating's test beam under 1 mm is refused** (`rated_beam_mm` and `panel_rated_beam_mm` fail LAS-00, and
  `rating_irradiance_w_cm2` raises `ValueError`). 1.13 held it to 1 mm, which credits a narrower test beam's higher
  rating at our wider beam; the factor isn't fitted below 1 mm.
- **`enclosure.panel_rated_beam_mm` is type-dependent.** A base that states it no longer passes its test beam on to new
  panels after an `enclosure.type` change (the change has to restate it; `None` means a 1 mm test). `baseline()`
  doesn't state it, so callers that build on it are unaffected.
- **Effect on the other runs, re-run in `/tmp` at their newest heads with 1.13 and with 1.14:**
  - the optimizer's 132 gate cases at `a76ab841`: identical (72 strict passes, all 132 if confirmed);
  - the controls run's 94 options at `9384d39a`: identical;
  - the commercial run's 51 rows at `ceb794db`: identical;
  - the chamber run's own check of its 18 options at `bb36672c`: identical;
  - this folder's 77 options, 18 chambers, routes, bundles and NHZ tables: identical apart from the version string.
- **And directly from 1.11 to 1.14, at the heads of 11:47 UTC:** the optimizer's 132 cases at `a76ab841` (72 strict
  passes), the controls run's 94 options at `d965ac41`, the commercial run's 51 rows at `ef60c27f` and the chamber
  run's 18 options at `5851de54` are identical. The chamber run has also re-run its options through 1.14 itself
  (`5851de54`, no verdict changes).

**1.15 closes 1 gap that an eighth independent review, of 1.14, found.** It found no crashes, no reactive powder name
that passes, and no error in the beam-size numbers (it recomputed them at seven points). The probe is a test
(`test_fail_closed_115`; 23 tests pass). What a caller may notice:
- **A new panel rating must restate its test beam.** On a base that states `enclosure.panel_rated_beam_mm`, a change
  of `panel_rated_w_cm2` alone kept the old panel's test beam: a 4,000 W/cm² panel (LSI's, a 1 mm test) then counted
  as tested with the old panel's 3 mm beam and passed LAS-13 at 0.3 m. Going to another scan-cone surface and back
  did the same. `enclosure.panel_rated_w_cm2` (restate `panel_rated_beam_mm`) and `enclosure.scan_cone_surfaces`
  (restate `panel_rated_w_cm2` and `panel_rated_beam_mm`) are now in `TYPE_DEPENDENT`; `None` means a 1 mm test, or
  no panel. `baseline()` states neither, so callers that build on it are unaffected.
- **Effect on the other runs, re-run in `/tmp` at the heads of 12:06 UTC with 1.11, 1.14 and 1.15:** the optimizer's
  132 cases at `65c242a9` (72 strict passes, all 132 if confirmed), the controls run's 94 options at `5d8611a4`, the
  commercial run's 51 rows at `2cf79671` and the chamber run's 18 options at `c4e7d02f` are identical under all three.
  This folder's outputs are identical apart from the version string.
