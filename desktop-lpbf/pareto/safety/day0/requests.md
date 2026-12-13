# Day-0 requests from the safety gate (written, not sent)

For [issue #386](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/386), 2026-12-12. **Nothing here has
been sent.** A person on the project sends these, after reading them, on the day the route is chosen and before
anything is ordered. That is what lets the approvals run alongside ordering and assembly (README, "What assembling,
rather than buying, changes").

These add to FT-1's own day-0 requests in
[`fast-track/day0/README.md`](../../../fast-track/day0/README.md): §1 LSO, §2 EHS and the Fire Marshal, §3 Facilities,
§4 sellers. Send each one with the matching FT-1 request. What's new here: the numbers are for the 300 W YLR-300-AC,
and the questions come from IFC 2024 §319, which Utah enforces from 2026-07-01. The answers move the gate's estimates,
so record each one in `gate.py`'s `NEED_WEEKS` or in the design passed to `gate.check()`.

Attach to every request: the gate's summary for the chosen design (`python desktop-lpbf/pareto/safety/gate.py`), the
300 W numbers ([`out/nhz-300w.md`](../out/nhz-300w.md)) and the rule list (README, "The rules").

## A. BYU Fire Marshal's office: IFC 2024 §319 for an LPBF printer in CB 154

We plan a small laser powder-bed fusion printer in CB 154. It uses a 300 W fiber laser, argon purge (86 L/min from one
size-300 cylinder at a time) and AlSi10Mg powder (20–63 µm, about 2 kg on hand, in closed, grounded containers). We
read IFC 2024 §319 as making it an industrial additive manufacturing printer, because §319.2.1 item 4 keeps printers
that use inert gas off the nonindustrial path. We'd like your reading before we order:

1. **Occupancy (§319.3.12).** Industrial AM is allowed only "in the occupancy groups associated with manufacturing
   operation". What is CB 154's occupancy, and can this printer run there? If not as it stands, is there a route: an
   incidental use, separation, or an alternative method under IFC 104.2.2?
2. **Listing or field evaluation (§319.3.2).**
   - If we assemble the machine from bought parts, will you accept a field evaluation, and from whom: an NRTL's
     field-evaluation service, or an NFPA 790 field evaluation body?
   - Would you accept a technical report under IFC 104.2.2 instead?
   - Can the evaluator review our documents while the parts are on order, so that the visit comes the week after
     assembly?
   - If we buy a machine instead, does a UL 2011 listing settle §319.3.2? And if the machine has no US listing, does
     it need the same field evaluation?
3. **Operational permit (§319.3.1).** What do you need with the application, and how long does a permit usually take?
4. **Powder data (§319.3.4).** Will you accept published combustibility data for AlSi10Mg (Kst, Pmax, MIE, LOC), or do
   you need our lot tested?
5. **Quantities (§319.3.8).** Does 2 kg of AlSi10Mg in closed, grounded containers raise any maximum allowable
   quantity question?
6. **Inert gas (§319.3.9, §5307.2).** §5307.2 asks for ventilation per §5004.3, or (§5307.2.1) a gas detection system
   or an approved oxygen-depletion alarm, audible and visible in the room. We plan the alarm route:
   - a fixed O₂ monitor with its alarm at 19.5 %, mounted low near the machine and the cylinder;
   - a horn and strobe inside the room at the entry, visible from the door;
   - a relay that closes the argon supply on alarm.

   Do you approve this under §5307.2.1? Or does CB 154's ventilation already meet §5004.3?
7. **Fire response.** We plan a 30 lb sodium chloride Class D extinguisher within 30 ft, labeled for powdered aluminum,
   and a covered pail of dry sand. Is that acceptable?
8. **The containment enclosure in CB 154 (~1,300 ft³).** Our plan keeps the argon cylinders outside it, because one
   size-300 cylinder released inside it would leave 16.1 % O₂. It also keeps the machine outside unless its air
   supply brings in fresh air. Do you agree?

## B. BYU's Laser Safety Officer: registering a 300 W Class 4 laser in a Class 1-by-design enclosure

The laser is an IPG YLR-300-AC: 300 W CW at 1070 nm, M² 1.1, with an affixed 5 mm collimator. It goes through a galvo
scan head and an f = 254 mm f-theta lens into a closed stainless box flushed with argon. Our screening numbers
([`out/nhz-300w.md`](../out/nhz-300w.md); method from FT-1's `lso-numbers.md`):

- NHZ: 199 m for the direct beam from the focus, 1.4 m for diffuse light off the powder. (FT-1's day0/lso_numbers.py gives 140 m: it puts 1/e² beam angles into Z136.1's formula, which takes 1/e angles, so its NHZs are √2 short.)
- Eyewear: OD ≥ 5.2 at 1070 nm for the full beam. We plan Thorlabs LG1 (OD 7+ at 950–1080 nm), three pairs, worn
  for first light until the Class 1 check passes. Since 2026-12-13 nothing fires above the guide laser with a guard
  open: every such step runs in the closed, interlocked box (the fast track's `day0/safety-equipment.md` §2).
- Window: a camera port seeing only diffuse light needs OD ≥ 1.8. We plan OD 7+ (NoIR YAGW125, rated 300 W/cm² for
  100 s at 1070 nm) behind a baffle, because the direct beam would put 6,800 W/cm² on it at 0.17 m.
- Interlocks: two direct-opening tongue switches into an Omron G9SE-201 safety relay, whose two outputs open the
  laser's two hardware interlock loops. We estimate the guard function at PL d (ISO 13849-1, S2-F1-P2). Bimetal
  switches watch the beam tube and the window ring.
- Stalled beam: it can reach 96–105 mm in front of the lens axis at deck level. That is past the deck's edge, onto the
  argon feed tube and the 1.9 mm floor, so a 1/4 in. 6061 beam-catch strip goes there. A steady-state screening
  (PR 266's model at the hot absorptance) has that plate holding to about 2.2 kW as 6061, and about 1.3 kW if it were
  the weakest common aluminum alloy, which is what our gate assumes. The same screening says 3 mm 304 stainless holds
  only to about 140 W, so we don't count the box's own walls. This is a calculation, not a burn test.
- Rated panels and windows: we compare a 100 s rating with the beam's power density times the EN 12254 beam-size
  factor, F(d) = d^1.2233 for a beam d mm wide at 1/e, from a 1 mm test beam (the method of the lab's fast-track
  safety kit, PR 419). On that basis a 4,000 W/cm² hardwall sheet holds a stalled 300 W beam only from 1.16 m past the
  focus, so the design doesn't count on rated sheets near the beam.

Questions:

1. Can you review the enclosure, windows and interlock chain from drawings **before we order**, so that only the
   measurement waits for assembly?
2. Which measurement do you want after assembly to accept Class 1 in operation: which meter, which positions, and at
   what power?
3. Do you accept the chain above at PL d, or do you want PL e (a second lid switch on a separate actuator)?
4. Is OD 7 eyewear for the full beam the right call? The damage rating matters too: LG1 is EN 207 D LB6, which holds
   the collimated 300 W beam only up to 98 W (PR 419), and none of the 1 µm eyewear we read is rated higher. So the
   plan (2026-12-13) keeps the beam in the box. Every step above the guide laser runs with the lid shut and the beam
   tube on, service with a guard open is guide laser only, and there is no barrier. Do you accept that, or do you want
   a hardware power cap, or a barrier for service (a ceiling curtain at the strip doors, or Newport's PLSP-02)?
5. **FDA.** We found no exemption for a university's own build in 21 CFR 1040.10. Does BYU treat an in-house machine as
   outside the FDA's certification and reporting requirements, or should we certify it and file a product report?
6. BYU's laser-safety pages need a BYU login, so we couldn't read them. Please send the requirements that apply to a
   lab-built enclosure with an embedded Class 4 laser.
7. How long does registration usually take for a lab-built enclosure, and for a commercial Class 1 machine?
8. Do you accept the beam-catch plate on that screening, or do you want a burn test (IEC 60825-4 style) or a
   stray-beam sensor in the chain?
9. Do you accept the EN 12254 beam-size factor for rating panels and windows, or do you want each maker's rating at
   our beam size?

## C. BYU EHS: powder, respirators and oxygen

1. **Dust hazard analysis.** Can EHS do the DHA for the powder steps in house (NFPA 660 Ch. 7), and how long does it
   take? The steps are loading in the glovebox, printing, part removal, sieving, vacuuming and the filter change. If
   it has to go outside, who do you use?
2. **Existing approval.** Does BYU's approval for aluminum powder at the atomizer cover this machine's powder steps,
   PPE and storage?
3. **Respirators.** Medical clearance and fit testing for two users, with 3M 6800 full-facepiece respirators and P100
   filters.
4. **O₂ monitoring.** Does CB 154 already have a fixed O₂ monitor, for example for the atomizer's argon? If not, we
   plan a Macurco OX-6 with its alarm at 19.5 %, a horn and strobe at the entry, and its relay closing the argon
   supply. Please confirm:
   - where the sensor goes: low near the machine, and also one at breathing height?
   - a second alarm at 18 %?
   - the calibration interval.
5. **Cylinders.** We plan one size-300 cylinder connected at a time, and no liquid-argon dewar in CB 154: a 180 L
   dewar released into the room would leave 10.4 % O₂. Is that consistent with your practice?

## D. BYU Physical Facilities: CB 154

1. Circuit 1PA-12 is assigned to the Mastrex MX120 on R4939 sheet E1.0, and the MX120 was not bought. Is 1PA-12 free
   for the laser (8.8 A at 120 V)?
2. A new 120 V 20 A circuit for the machine's other loads: what would it cost, and how long would it take?
3. Can you run the building exhaust to the machine's exhaust port and check the flow? It carries 86 L/min of argon
   through a HEPA filter.
4. What is CB 154's ceiling height and fresh-air rate? Our O₂ numbers assume a 9 ft ceiling and no fresh air.
5. Does the containment enclosure's dehumidifier (337–391 CFM) bring in outside air, or does it recirculate?
6. Is there a free place in the cylinder racks that came with the atomizer's work order?

## E. A field-evaluation body, through BYU purchasing (asking for a quote, not placing an order)

Ask an NRTL's field-evaluation service, or an NFPA 790 body the Fire Marshal accepts:

1. Do you evaluate laser powder-bed fusion machines to UL 2011, with the control panel to NFPA 79 / UL 508A?
2. Can you review the documents while the parts are on order? What documents do you need, and in what form?
3. After a request, how soon can you visit, and is the label applied during the visit if the machine passes?
4. What would it cost, including travel, and what does a second visit cost if rework is needed?

## F. Sellers: confirm before buying (through the lab's usual purchasing channel)

- **Laser Safety Industries:** the hardwall sheet (100-SW-001) is rated 4,000 W/cm² for 100 s with a 1 mm beam. Do
  you have test data for a wider beam? A stalled 300 W beam 0.3 m past our lens is 4.2 mm wide at 1/e (about 6 mm at
  1/e²) and peaks at 2,190 W/cm²; with the EN 12254 beam-size factor that counts as 12,586 W/cm². The sheet would pass
  at 0.3 m with a rating that holds for a 2.6 mm (1/e) beam; without one, it counts only from 1.16 m (gate 1.13).
- **Lasermet:** a price and lead time for a Class 1 enclosure (Laser Castle Lite or the Active Lucas table-top) around a
  desktop machine with a 300 W fiber laser.
- **OptoSigma:** the OD of YLC-1Plus film at 1070 nm (the page prints "< 3").
- **AutomationDirect / IDEM:** IDEM's catalogue gives the INCH-3-223001 6 mm of positive-opening travel to
  EN 60947-5-1. If we use it in place of the D4NS, ask for the declaration of conformity.
- **The maker of any machine we might buy:**
  - its UL 2011 listing, if any;
  - its Class 1 certification and FDA accession number;
  - the PL and category of its interlock chain;
  - its window OD at 1070 nm and its window's power rating.
  
  `bought_machine()` fails any of the last three that the maker doesn't state in writing.
