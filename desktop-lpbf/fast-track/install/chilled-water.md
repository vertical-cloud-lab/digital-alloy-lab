# The chilled-water loop: bypass range, flow-switch trip point, bleeds and the tank vent (#494)

This note closes three checks that chapter 5 of the every-step video leaves open. The loop itself is #411's design,
in [`../cooling/README.md`](../cooling/README.md) and [`../cooling/parts-loop.csv`](../cooling/parts-loop.csv).

| Beat | The open check |
|---|---|
| 5.0048 | the bypass valve's range (it must reach down to 30 psi) |
| 5.0050 | whether the 1.0 gpm flow switch opens above 3.5 L/min on falling flow |
| 5.0053 | a bleed valve at the high points, and a vent on the closed tank |

Out of scope here, because they belong to other runs: the chiller circuit, the heat exchanger's plate grade, the ASCO
fallback pressure, the pressure test's criterion, and the relay and `ftctl` code for the trip string.

## Short answer

- **Bypass: the Procon 10820 as listed probably doesn't reach 30 psi. Order Procon's 30–59 psi spring instead.**
  - **What the listing says.** The seller's page (read 2026-12-17) gives "Pressure relief valve rated for 225 PSI",
    100 GPH, brass, $87.32, and no setting range.
  - **Procon's ranges.** Procon's model-number matrix lists four relief springs: A (151–250 psi), B (100–150 psi),
    C (60–99 psi) and **D (30–59 psi, 2–4 bar, default 50 psi)**. "Rated for 225 PSI" reads like the A spring (our
    reading), which can't be set below 151 psi.
  - **The pump has no relief of its own.** The same matrix decodes our pump, 115B190F31**XX**: no relief valve, no
    setting. So the external bypass sets the manifold pressure, and the Watts 530C relief (W6) is the only backstop.
  - **What to order.** The D-spring version of the external bypass. A third-party listing shows Procon's BPV011035FBD
    at 30–59 psi (unverified), but get the spring range from the seller in writing.
  - **Fallbacks with stated ranges:**
    - Plast-O-Matic RVD050V-PV, 5–100 psi, $318–398 in search snippets;
    - Watts LFBP30 10-50 1/2 (0121399), 10–50 psi, factory set at 25 psi, sold for positive-displacement pumps,
      $592–895 in search snippets;
    - a $20 needle valve, workable with the relief as the backstop (§1).
- **Flow switch: no, the 1.0 gpm FS-150 can't promise to open above 3.5 L/min.** Gems' catalog gives:
  - a set-point accuracy of ±15 %, calibrated on increasing flow;
  - a set-point differential of up to 20 %.

  So the switch closes on rising flow somewhere between 3.2 and 4.35 L/min. On falling flow it opens anywhere between
  **2.6 and 4.35 L/min**. At today's 4.5 L/min branch flow, a unit at the top of its band also closes with only 3 % to
  spare. The fix:
  - raise the laser branch to 5.5 L/min;
  - fit Gems' adjustable FS-200 (26615: 1.0–6.0 gpm, ±10 %, 15 % differential at most, 1 % repeatability) on the laser
    branch;
  - set it in place to open at 3.8 L/min on falling flow, read on the branch's rotameter.

  A cheaper route is to keep the FS-150, measure its falling point on the loop, and keep it only if it opens at
  3.6 L/min or more. This only matters when a water-cooled laser is on the loop: FT-1's YLR-300-AC is air-cooled,
  and its switch position is jumpered.
- **Bleeds and vent: three bleed valves and a vented tank, about $70–110 (estimate).** The bleeds go at the loop's
  three high points: the scan head's return, the laser's water block return, and the heat exchanger's upper
  loop-side port. The tank gets a third bulkhead on top, with a screened breather vent. The returns already drop into
  the tank's headspace, so the tank is where air leaves the loop; the bleeds are for the first fill and after
  service.

## 1. The bypass valve (beat 5.0048)

The design needs about 33 psi (2.28 bar) at the pump's outlet, which gives 2.06 bar at the manifold and 2.0 bar at the
laser's inlet ([`../cooling/out/sizing.md`](../cooling/out/sizing.md)). The rotary-vane pump is positive-displacement:
it delivers about 12.2 L/min whatever the pressure. So the bypass is what sets the pressure.

**What we read:**

- **Fresh Water Systems' page for the 10820** (SKU 10820, read with curl on 2026-12-17) describes it as "NSF-certified
  brass construction", "Maximum flow rate of 100 GPH" and "Pressure relief valve rated for 225 PSI", with a
  fluorocarbon seal, at $87.32. It gives no setting range. The seller lists it for "brewing, coffee, or RO systems",
  which run at 100–200 psi.
- **Procon's model-number matrix for its Series 1–6 rotary-vane pumps** (Dwg 2033 Rev EE, read from a copy hosted at
  Caltech) gives:
  - the relief-spring ranges: A 151–250 psi (default 170), B 100–150 psi (default 130), C 60–99 psi (default 99),
    and D 30–59 psi (2–4 bar, default 50);
  - X: no relief valve and no setting.

  Read with that matrix, our pump's model number 115B190F31XX says: Series 5, clamp-on with a 1143 bronze coupling,
  190 GPH, FDA nitrile, and **XX: no relief valve and no setting**.
- **Procon's manuals** say a relief valve is meant only for short periods of overpressure (search summary). So the
  pump has nothing of its own that limits pressure.

**Recommendation:**

1. **Order the external bypass with Procon's D spring (30–59 psi).** Set it for 2.0 bar at the laser, as in
   commissioning step 3. Confirm the spring range with the seller before ordering. If the 10820 comes with the
   A spring, it can't be turned down to 33 psi. The parts row W5 already flagged this.
2. **Keep the Watts 530C relief (W6) at 45 psi (3.1 bar), piped back to the tank.** It is the only device that limits
   the pump's outlet. The pump would otherwise deadhead against whatever closes.
3. **If no D-spring bypass can be had, use a valve with a stated range.**
   - The Plast-O-Matic RVD050V-PV (PVC, 1/2 in., 5–100 psi): $318–398 at Zoro and PartsSource, from search snippets
     on 2026-12-17.
   - The Watts LFBP30 10-50 1/2 (ordering code 0121399):
     - range 10–50 psi, factory set at 25 psi;
     - 1/2 in. MNPT in, FNPT out; 180 °F and 50 psi maximum;
     - made "to regulate liquid pressure as supplied by a positive pressure pump" (Watts' page, read 2026-12-17);
     - $592–895 from search snippets, and back-ordered at one seller.
4. **The cheapest route: a 3/8 in. brass needle valve as a fixed bypass** (W23's kind, about $20, estimate). Set it at
   commissioning for 2.0 bar at the laser with the dump open. Close the dump branch and the manifold rises to about
   **2.97 bar** (model below). That is still under the 3.1 bar relief, IPG's 3.5 bar and SCANLAB's 4 bar, and the
   relief starts to weep near its set point. It works, but a spring bypass holds the pressure as the branches change,
   and this doesn't.

   The model: the pump is fixed at 12.2 L/min, and each branch and the bypass pass flow ∝ √Δp. That gives
   9.5·√(P/2.06) + 2·√(P/2.06) + 0.7·√(P/2.28) = 12.2 with the dump open. With the dump closed, solve
   9.5·√(P/2.06) + 0.7·√(P/2.28) = 12.2 for P.

## 2. The 1.0 gpm flow switch (beat 5.0050)

The parts list (W22) has two Gems FS-150 switches, normally open, 1.0 gpm (Gems 129661), one on the laser branch and
one on the head branch, in series into the trip string. IPG's minimum flow for its water-cooled YLR lasers is 3.5 L/min
(source: `../cooling/README.md` §1, IPG spec G22-15681). The laser branch is set to 4.5 L/min.

**What Gems publishes for the FS-150** (catalog page G-4, read 2026-12-17; the instruction bulletin 133690 Rev. K
agrees on the differential):

- set-point accuracy ±15 %;
- set-point differential 20 % maximum;
- calibrated on increasing flow with water at 70 °F, horizontal with the terminals up.

So 1.0 gpm (3.79 L/min) nominal means:

| | Low end | High end |
|---|---:|---:|
| Closes on rising flow (set point ±15 %) | 3.22 L/min | 4.35 L/min |
| Opens on falling flow (up to 20 % below where it closed) | **2.57 L/min** | 4.35 L/min |

**Answer: no.** A unit may hold the trip string closed down to 2.6 L/min, below IPG's 3.5 L/min. A unit at the other
end closes at 4.35 L/min, only 3 % under the 4.5 L/min the branch runs at. No fixed FS-150 setting fits inside the
1 L/min window between 3.5 and 4.5 L/min. To be sure of opening above 3.5 L/min, the nominal setting would have to be
at least 3.5 / (0.85 × 0.8) = 5.15 L/min (1.36 gpm). The next standard setting is 2.0 gpm, which closes only at
8.7 L/min or more, beyond what the pump can spare. (The 1.5 gpm model that the cooling README mentions is in Gems'
FS-4 line, not the FS-150. On the same tolerances it would need about 7 L/min in the branch.)

**The fix:**

1. **Raise the laser branch to 5.5 L/min.**
   - IPG gives a minimum flow, not a maximum. The 3.5 bar limit is on the inlet pressure, which the bypass holds, not
     the needle valve.
   - The pump makes 12.2 L/min. Laser 5.5 plus head 5 is 10.5 L/min. With the dump in for power checks (2 L/min) the
     total is 12.5, so trim the dump to 1.7 L/min during those checks.
2. **On the laser branch, fit Gems' adjustable FS-200 (part 26615).** Its spec: 1 in. NPT, bronze, adjustable
   1.0–6.0 gpm with a screwdriver, ±10 %, 15 % differential at most, 1 % repeatability, at least 5 psi line pressure
   (Gems' FS-200 sheet, read 2026-12-17). It needs 1 in. × 1/2 in. bushings. Price not read; $200–400 (estimate).
3. **Set it in place, not by the catalog.** Close the branch's needle valve slowly, reading the rotameter. Adjust until
   the switch opens at 3.8 L/min. Then check that it closes again below 5.5 L/min: it should, at 4.5 L/min or less
   with its 15 % differential. Record both points. The 1 % repeatability is what makes the in-place setting hold.
4. **The no-cost alternative:** keep the FS-150 and measure where each unit opens on the loop. Commissioning step 6
   already does this. Fit it only if it opens at 3.6 L/min or more with the branch at 5.5 L/min. Buy one spare to
   choose from.
5. **The head branch keeps its FS-150 at 1.0 gpm.** SCANLAB gives 5 L/min as "typical" and no minimum, so that switch
   is a flow-present check. At 5 L/min it closes with at least 13 % to spare.

**This matters only with a water-cooled laser on the loop.** The cooling README plans FT-1, FT-1T3 and FT-1V on the
air-cooled YLR-300-AC, with the laser branch's switch position jumpered (§2.5). The control README and `io-list.csv`
name a YLR-400-SM-EOS. Which laser FT-1 carries is settled elsewhere. With a water-cooled one, do the above.

## 3. Bleeds at the high points and a vent on the tank (beat 5.0053)

The loop's returns drop into the 5 gal tank above the water line, so air leaves the loop in the tank. Flow sweeps
bubbles along at the branch speeds: about 1.2 m/s in the 3/8 in. branch hose at 5 L/min (model: 5 L/min through
9.5 mm bore). What stays behind sits in the loads' own passages at the loop's high points:

| High point | Bleed | Part (estimate) |
|---|---|---|
| The scan head's water passages, the loop's highest point, on top of the machine | a tee in the head's return hose (Ø6 PU), close to the head, with a push-in manual valve on the tee's branch | 6 mm push-in tee and a 6 mm push-in ball valve, $15–25 |
| The laser's rear water block (water-cooled lasers only) | a tee at the block's return fitting with a 1/4 in. mini ball valve | 1/2 in. brass tee, 1/2 × 1/4 in. bushing, 1/4 in. mini ball valve, $15–20 |
| The heat exchanger's loop-side outlet (top left in the CAD, so it drains its own air forward) | a 1/4 in. mini ball valve on a tee at that port, for the first fill | 3/4 in. brass tee, 3/4 × 1/4 in. bushing, 1/4 in. mini ball valve, $15–20 |

**The tank (Peabody 01-30353, closed-top, W18).** It has two 1/2 in. bulkheads, for the pump's suction and the returns
(W33). Add a third on the top for the vent.

- **The vent:** a 1/2 in. NPT polypropylene breather with a screen, so the tank breathes as the level moves while air
  comes out of the loop. It also keeps dust and light out, since algae grows in the light (§2.6). This costs $25–45
  with the bulkhead (estimate).
- **Never run with the tank sealed.** A sealed tank takes the pump's suction below atmospheric as air leaves the
  returns, which starves the pump. It also stops the air separating.
- **Fill** through the tank's cap with the vent open. Open each bleed from the lowest load to the highest, with the
  pump running on the bypass, until clear water runs. Then close them and top up.
- **The low-level switch (W19)** stays where #411 put it. The vent doesn't change it.

**Commissioning:** add to step 2 of the cooling README's §2.7, "fill and run the loop on the bypass": bleed the HX
outlet, the laser block and the head, in that order, until each runs clear. Repeat after any service that opens the
loop.

## 4. Parts this changes (in `parts-loop.csv` and `bom-rows.csv`)

| Row | Change | Price |
|---|---|---|
| W5 | the external bypass with Procon's D spring (30–59 psi), range confirmed in writing; fallbacks as in §1 | $87.32 as listed for the 10820 (2026-12-17); the D version not read |
| W22b (new, quantity 0) | Gems FS-200 adjustable 26615 + two 1 in. × 1/2 in. bushings, set in place, for the laser branch with a water-cooled laser; W22 then drops to 1, and the head branch keeps its FS-150 | $200–400 (estimate; not read) |
| W37 (new) | three bleeds: head return, laser block return, HX outlet | $45–65 (estimate) |
| W38 (new) | tank vent: 1/2 in. PP bulkhead + screened breather | $25–45 (estimate) |

The loop's total changes by about $130–370 with a water-cooled laser (estimate: the FS-200 less one FS-150 at
$136.99, plus the bleeds and the vent), or $70–110 without one (the bleeds and the vent only).

These rows are in [`../cooling/parts-loop.csv`](../cooling/parts-loop.csv) (W5 changed; W22b, W37 and W38 added at
its end) and in [`bom-rows.csv`](bom-rows.csv) for PR 473. With them, `cooling.py`'s sum of the rows the loop buys
goes from $3,472 (34 lines) to $3,562 (36 lines), still about $3,500. `cooling.py` wasn't rerun here, because the
consistency run is editing it and its outputs now; its next run picks the rows up.

## Sources

- Fresh Water Systems, "Procon External Bypass Valve Assembly Pump", SKU 10820 (read 2026-12-17):
  <https://www.freshwatersystems.com/products/procon-external-bypass-valve-assembly-pump>
- Procon, "Series 1–6 Rotary Vane pumps: Model Number Matrix", Dwg 2033 Rev EE (copy at
  <https://mmrc.caltech.edu/Procon/Procon%20Pump%20ID.pdf>)
- Third-party listing of Procon's BPV011035FBD at 30–59 psi (unverified):
  <https://www.environmental-expert.com/products/brass-external-bypass-valve-446119>
- Watts, LFBP30 10-50 1/2 (read 2026-12-17):
  <https://www.watts.com/products/plumbing-flow-control-solutions/relief-valves/by-pass-control-valves/lfbp30/lfbp30-10-50-12>;
  prices from search snippets of SupplyHouse, KSC Direct and Mainline Materials
- Plast-O-Matic RVD050V-PV prices from search snippets of Zoro and PartsSource:
  <https://zoro.com/plast-o-matic-pressure-relief-valve-12in-5-to-100-psi-rvd050v-pv/i/G4188922>
- Gems Sensors, flow switch catalog (FS-150, page G-4; FS-200 adjustable):
  <https://acomee.com.mx/catalogos/catalogosg/GEMS-SENSORS%20FLOW%20SWITCHES.pdf>;
  FS-150 instruction bulletin 133690 Rev. K:
  <https://res.cloudinary.com/iwh/image/upload/q_auto,g_center/assets/1/26/GEMS_Sensors_FS-150_Series_Instruction_Bulletin.pdf>;
  FS-200 sheet: <https://www.farnell.com/datasheets/2552230.pdf>
