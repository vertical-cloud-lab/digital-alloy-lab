# Chilled water for FT-1: the chiller's hookup now, the building loop's checks for later (#494)

**Under the $35,000 cap ([`../budget-35k/`](../budget-35k/README.md), issue 544), FT-1 cools its water-cooled laser,
the scan head and the beam dump with a TEYU CW-6000DN chiller** (budget-35k `adds.csv` A06). The building loop (L10w,
#411's design in [`../cooling/README.md`](../cooling/README.md) and [`../cooling/parts-loop.csv`](../cooling/parts-loop.csv))
waits until Facilities approves the tie-in and a later budget pays for it. So this note has two parts:

- **§0, now:** the chiller's hookup: its bypass, the fill and the air, the trip string, and commissioning. The
  budget had the chiller but none of this (it had stayed with the loop's later rows). It is now booked within the
  cap: about $84 on top of the chiller. The laser branch's flow switch (the FS-150) waits with the loop's switches,
  so commissioning measures the laser's flow by hand.
- **§1–4, later:** the three checks that chapter 5 of the every-step video leaves open on the loop.

| Beat | The open check |
|---|---|
| 5.0048 | the bypass valve's range (it must reach down to 30 psi) |
| 5.0050 | whether the 1.0 gpm flow switch opens above 3.5 L/min on falling flow |
| 5.0053 | a bleed valve at the high points, and a vent on the closed tank |

The numbers in §0 come from [`chiller_calc.py`](chiller_calc.py) → [`out/chiller.json`](out/chiller.json). Each is
labeled **source**, **model** or **estimate**. Out of scope here, because they belong to other runs: the chiller
circuit (the CW-5200 or the CW-6000DN; issue 493), the heat exchanger's plate grade, the ASCO fallback pressure, the
pressure test's criterion, and the relay and `ftctl` code for the trip string (PR 510).

## Short answer

**Now, on the chiller (§0):**

- **A bypass at the chiller, from its supply back to its return.** TEYU doesn't say which pump the DN carries. Its
  1.69 kW maximum draw is 0.56 kW over the DH's, whose pump is the 0.05 kW one. That fits the family's 0.6 kW pump,
  rated to 4 bar (source: TEYU's page; the match is our inference). Without a bypass, our branches' 9.5–11.5 L/min
  leave that pump near shutoff, at about 3.9 bar (model). That is over IPG's 3.5 bar. A ball valve partly open
  (B0345, one of ten bought now) passes about 36 L/min back to the chiller and holds its front-panel gauge at 2.5 bar
  (model). With the smaller 0.37 kW pump the branches alone give 2.6 bar, and the valve passes only about
  11 L/min (model).
- **The trip string: the head's flow switch (H-03) and the chiller's alarm contact in series** on the Pi's existing
  WATER_OK input. That needs no new input and no new `ftctl` code.
- **The laser branch's FS-150 waits** (B0338, later with the loop's two switches, to fit the $35,000 cap). The
  chiller's own flow alarm can't stand in for it: with the bypass open, the chiller sees about 46 L/min (model)
  whether or not the laser branch is blocked. Until it is bought:
  - commissioning measures the laser's flow with a timed bucket fill (§0.3), and repeats it after any change to the
    hoses or the bypass;
  - a blocked laser branch is caught by the laser's own overheat status (STA bit 1) and its Error/Ready output, on
    which the supervisor already stops (`../control/ftctl/supervisor.py`, `LASER_FAULT`).

  When the FS-150 is bought, it goes in the same string as a third contact (§0.2).
- **The laser branch has no valve.** The bypass sets its pressure, so nothing on the branch can be shut by mistake.
  The needle valves (B0342) wait with the loop. Fit them only if commissioning finds the laser under 4.5 L/min.
- **No separate gauge and no bleed valves.** The CW-6000 has its own water-pressure gauge on its front panel (source:
  its manual's parts list), and the laser's inlet sits 0.2–0.4 bar below it (model). Air leaves the loop through
  the chiller's own tank, which the returns flow into. TEYU's manual expects the first run to empty the air from the
  pipes and the level to drop, and has you top up (source).
- **Keep the head's 6 mm tube short: 2 m or less, in and out together.** Its 4 mm bore loses about 1.4 bar a meter at
  5 L/min (model). With 2 m the head gets about 4.5 L/min; with 4 m, 3.0 L/min (model, against SCANLAB's "typical"
  5 L/min). Run the 3/8 in. Push-Lok to within a meter of the head.
- **When the FS-150 is bought, check it in place.** It can open anywhere from 2.6 to 4.35 L/min on falling flow (§2),
  below IPG's 3.5 L/min minimum at the low end. Measure where the bought unit opens (§0.3, step 6). Keep it if it
  opens at 3.6 L/min or more. If not, run the laser at 4.5 L/min or more, log it, and buy the adjustable FS-200
  (W22b) when the budget allows.

**Later, on the building loop (§1–4):**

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
  3.6 L/min or more. FT-1's laser is the water-cooled YLR-400-SM-EOS (`parts.csv` L1), so this applies to the
  chiller's laser branch too, once its FS-150 is bought (§0), as well as to the loop.
- **Bleeds and vent: three bleed valves and a vented tank, about $70–110 (estimate).** The bleeds go at the loop's
  three high points: the scan head's return, the laser's water block return, and the heat exchanger's upper
  loop-side port. The tank gets a third bulkhead on top, with a screened breather vent. The returns already drop into
  the tank's headspace, so the tank is where air leaves the loop; the bleeds are for the first fill and after
  service.

## 0. Now: the CW-6000DN's hookup

### 0.1 What goes where

```
chiller OUT (Rp1/2) ─ BSPP x NPT adapter ─ tee ─┬─ 3/8 in. Push-Lok, 2 m ─ branch tees ─┬─ laser:  laser (FS-150 later) ────────┐
                                                 │                                       ├─ head:   3/8 in. to ≤ 1 m, then 6 mm ┤
                                     bypass ball valve (B0345)                           └─ dump:   FT-110 (power checks) ──────┤
                                                 │                                                                              │
chiller IN  (Rp1/2) ─ BSPP x NPT adapter ─ tee ─┴─ 3/8 in. Push-Lok, 2 m ─ branch tees ─────────────────────────────────────────┘
```

- **At the chiller:** BSPP-to-NPT adapters in its Rp1/2 ports (don't screw NPT straight into BSPP threads), a tee on
  each, and the bypass ball valve (B0345, 3/4 in. NPT, on 3/4 × 1/2 in. reducing bushings) across the two tees. With the bypass at the chiller, the hoses to the machine carry
  only the branch flow.
- **To the machine:** the 2 m pair of 3/8 in. Push-Lok already in B0313, and branch tees at the machine. At 11.5 L/min
  the pair loses about 0.38 bar (model).
- **The laser branch:** straight to the laser, with no valve and, for now, no flow switch. When the FS-150 (B0338)
  is bought, it goes in the laser's supply line (1/2 in. MNPT, with 1/2 in. × 3/8 in. barb adapters), mounted with
  its terminals up as Gems calibrates it.
- **The head:** 3/8 in. hose to within a meter of the head, then the 6 mm PU tube (B0084) on reducers. Its switch,
  H-03, stays in the return as the I/O list has it.
- **The dump:** as L9 has it, with its FT-110 turbine meter. It flows only during power checks.
- **Parts:** `adds.csv` A494-5 lists the fittings (the adapters, tees, nipples, reducing bushings, barbs, clamps and
  tape; $65, estimate; the FS-150's barb adapters wait with it) and A494-6 the first fill (distilled water, 5 gal,
  $10). The chiller's 12 L tank and the lines take about 14 L (estimate).

### 0.2 Wiring the cooling string

On the Pi's WATER_OK input (GPIO 2, through the opto board; `../control/io-list.csv` H-03), wire in series, all
closed when healthy:

1. **H-03,** the head's flow switch (normally open, closed at flow), as now;
2. **the chiller's alarm contact:** whichever of its NO and NC contacts is closed while the chiller runs without an
   alarm. The manual rates them under 5 A and under 300 V (source, its section 5). Pick the contact with a meter at
   commissioning (§0.3, step 2);
3. later, **the laser branch's FS-150** (SPST normally open, closed at flow), when it is bought.

Any open contact raises `COOLING_FAULT`, the fault the control README already has. With the chiller off, H-03 opens,
so a powered-down chiller can't read as healthy even if its alarm relay drops out to "no alarm".
This adds no Pi input and no `ftctl` code (PR 510 owns the supervisor). The loop's K5, which also takes the string
into the G9SE's channels in hardware (`../cooling/README.md` §2.5), waits with the loop (bom-full B0327). On the
chiller, the laser's own temperature protection is the hardware backstop. This is machine protection, not a
safety function in [`safety-pl.md`](safety-pl.md).

### 0.3 Commissioning (an hour, with the laser off)

1. **Fill.** Distilled water through the chiller's fill port into the level gauge's green band, slowly and without
   overfilling (source: TEYU's manual, Installation, step 2).
2. **Choose the alarm contact, before the machine's hoses go on.** Fit the adapters, tees and bypass valve at the
   chiller, cap the two tee outlets, open the bypass and start the chiller. Then close the bypass: the flow stops and
   the chiller raises its flow alarm. The contact that opens is the one for the string (§0.2). Open the bypass again
   at once: a few seconds at shutoff head is fine for a centrifugal pump, minutes are not (estimate). Doing this with
   the outlets capped keeps the 3.9 bar shutoff head (model) away from the laser.
3. **Connect, run, leaks and air.** Connect the machine's hoses, bypass fully open, and start. Check every joint for
   leaks at once (source: the manual, step 4). Run 10 minutes. The first run "empties the air in the water pipe", the
   level drops, and you top it up; early bubbles can trip the flow alarm now and then (source: the manual, steps 4
   and 5). At about 1 m/s or more in the laser's and the head's lines (model), the flow carries the air back to the
   tank. If the head's flow stays low after that, crack its return push-in for a moment to let air out.
4. **Set the pressure.** Close the bypass slowly until the chiller's front-panel gauge reads 2.5 bar (2.0–3.0 is
   fine). The laser's inlet then sits about 0.2–0.4 bar lower, inside IPG's 1.5–3.5 bar (model). Never close the
   bypass fully with the machine connected: about 3.9 bar with the 0.6 kW pump (model).
5. **Measure the laser's flow.** With the chiller stopped, put the laser's return hose into a graduated bucket. Run
   30 seconds and read the volume: 2.25 L is 4.5 L/min. Put the hose back and top up. Pass: 4.5 L/min or more (IPG's
   minimum is 3.5). If it's under, close the bypass toward 3.0 bar and measure again. Write the flow and the
   gauge reading in the build log, and measure again after any change to the hoses or the bypass: until the FS-150
   is fitted, this is the laser branch's only flow check.
6. **Later, when the FS-150 is fitted: find where it opens.** Open the bypass in steps. At each step, time a fill as
   in step 5 and note when WATER_OK drops. Keep the switch if it opens at 3.6 L/min or more. If it opens lower, run
   the laser at 4.5 L/min or more, note it in the build log, and put the FS-200 (W22b) on the next budget. Then
   reset the bypass as in step 4.
7. **Check the string.** With everything flowing, WATER_OK reads high. Stop the chiller: WATER_OK drops. Unplug the
   chiller's alarm lead: WATER_OK drops.
8. **Temperature.** Set the chiller to constant-temperature mode at 22 °C, inside IPG's 21–25 °C plan window and
   above the room's dew point up to 24 °C and 70 % RH (`../cooling/README.md` §2.4). Its intelligent mode tracks the
   room, which can take the water out of that window (our reading of TEYU's two modes).

### 0.4 Power

The chiller needs its own 120 V 20 A circuit: up to 17.4 A at 110 V (source: TEYU). That is room circuit C in
[`power.md`](power.md), Facilities' work, and is listed there as now. Sterling asked Facilities for it on 2026-12-17,
on the same work order as the laser's 208 V circuit (issue 455). At 87 % of 20 A it is over the 80 % rule for a
general continuous load, so the chiller's nameplate MCA and MOP decide whether 20 A is enough ([`power.md`](power.md)
§2a). The building loop's pump circuit F waits with the loop.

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

**FT-1's laser is water-cooled,** the YLR-400-SM-EOS (`parts.csv` L1, bom-full B0073; the control README and
`io-list.csv` agree). An earlier plan put FT-1 on the air-cooled YLR-300-AC with this switch position jumpered; that
laser is now only the 120 V option L1v1. So the laser branch needs its switch: on the chiller once the FS-150 is
bought (it waits under the cap; §0), and on the loop later.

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

## 4. Parts this changes (in `parts-loop.csv`, `bom-rows.csv` and `budget-35k`)

**Now, on the chiller** (booked in `../budget-35k/`; check.py passes):

| Row | Change | Price |
|---|---|---|
| bom-full B0345 | one of the ten ball valves, for the bypass (qty 1) | $8.75 |
| `adds.csv` A494-5 | the hookup's fittings: BSPP-to-NPT adapters, tees and nipples for the bypass, branch tees, clamps, tape | $65 (estimate) |
| `adds.csv` A494-6 | distilled water, 5 gal: the first fill | $10 (estimate) |
| bom-full B0338 | the two FS-150s stay later with the loop; the laser branch's would be the first to buy back ($136.99, and about $10 of barb adapters) | $0 now |

**Later, with the loop:**

| Row | Change | Price |
|---|---|---|
| W5 | the external bypass with Procon's D spring (30–59 psi), range confirmed in writing; fallbacks as in §1 | $87.32 as listed for the 10820 (2026-12-17); the D version not read |
| W22b (new, quantity 0) | Gems FS-200 adjustable 26615 + two 1 in. × 1/2 in. bushings, set in place, for the laser branch; W22 then drops to 1, and the head branch keeps its FS-150. On the chiller, the upgrade if the FS-150 opens under 3.6 L/min (§0.3) | $200–400 (estimate; not read) |
| W37 (new) | three bleeds: head return, laser block return, HX outlet | $45–65 (estimate) |
| W38 (new) | tank vent: 1/2 in. PP bulkhead + screened breather | $25–45 (estimate) |

The loop's total changes by about $130–370 (estimate: the FS-200 less one FS-150 at $136.99, plus the bleeds and the
vent).

These rows are in [`../cooling/parts-loop.csv`](../cooling/parts-loop.csv) (W5 changed; W22b, W37 and W38 added at
its end) and in [`bom-rows.csv`](bom-rows.csv) for PR 473, with `phase` later. With them, `cooling.py`'s sum of the
rows the loop buys goes from $3,472 (34 lines) to $3,562 (36 lines), still about $3,500. `cooling.py` wasn't rerun
here, because the consistency run is editing it and its outputs now; its next run picks the rows up.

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
- TEYU, CW-6000 series page (pump options, 7.5–17.4 A for the DN, 1.69 kW maximum draw, Rp1/2 ports, 12 L tank; read
  2026-12-17): <https://www.teyuchiller.com/industrial-chiller-system-cw-6000-3kw-cooling-capacity_in1>
- S&A (TEYU) CW-6000 user manual: Installation (filling, first run, air and topping up), page 5; Alarm and output
  terminal, page 10 (read 2026-12-17): <https://www.manualslib.com/manual/1754721/SAnda-Cw-6000.html?page=5>; its
  parts list names the front-panel water pressure gauge (manuals.online copy:
  <https://manuals.online/sanda/chiller/cw-6000/user-manual/1oc9p>)
