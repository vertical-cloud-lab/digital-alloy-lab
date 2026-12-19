# Fast-track cooling: building chilled water instead of a chiller (issue 411)

**Question (Sterling, 2026-12-12):** "We have building chilled water for the atomizer and might be able to divert
some of that instead of buying a chiller." Can the fast-track machine use CB 154's building chilled water, which
already feeds the atomizer, instead of buying a chiller?

Everything here assumes typical campus chilled water: 5.5–10 °C supply and a 0.3–1.5 bar differential at the tap,
from other universities' design standards. BYU's own figures aren't public (pf.byu.edu refused the runner), so the
first job is to send Facilities [`../day0/chilled-water-questions.md`](../day0/chilled-water-questions.md).
Prices are rounded to the nearest $500 in the text. [`parts-loop.csv`](parts-loop.csv) keeps the prices as read on
2026-12-12, with links.

> **Update, Dec 19 (PR 294):** the $35,000 plan now buys a chiller, with the loop moved to later. The chiller is not
> the CW-6000DN below, which draws up to 16.3 A (over a 20 A circuit's 16 A continuous) and isn't in stock. It is a
> CW-5300DH with a Procon booster pump, about $2,000, whose pump curve is checked against the laser, head and dump in
> series in [`series.md`](series.md). The sections below are the issue 411 study as written on Dec 12-16.
>
> **Changed by the Dec 19 rubber-duck ([`rubber-duck-dec18.md`](../shop/rubber-duck-dec18.md) §5).** Boss Laser's shop
> lists no CW-5300: its $747 item is the CW-5200 110 V (SKU 400018), rated 1.43 kW (vendor, read Dec 19). The pick is
> Boss's CW-6000 ($1,395) if Boss confirms a 110 V DH or DI and Sterling accepts about $400 over the cap, else the
> CW-5200. Either way the booster stays, with its relief at 35 psi (2.4 bar), on loop R: the laser alone on the
> chiller line, the head on a needle-valved branch and the dump on tap water ([`layouts.py`](layouts.py)).

## Short answer

- **It can, through a closed loop of its own.** A brazed-plate heat exchanger takes the heat out of a small loop of
  distilled water with inhibitor. Building water stays on its own side of the plates and never reaches the laser or
  the optics. The tie-in is a tee upstream of the atomizer's chilled-water valves, so the atomizer's own valves and
  the closed loop inside its heat-exchanger cabinet are left alone. A control valve holds the loop at 22 °C, inside
  IPG's 21–25 °C window and above the room's dew point. Two flow switches, a low-level switch, the controller's high
  and low alarms and a leak sensor are wired in series into the laser's hardware interlock.
- **Every configuration as `parts.csv` lists it needs water.** FT-0, FT-1, FT-1T3 and FT-1V all carry L1, the
  water-cooled YLR-400-SM-EOS (issue 493: this README had sized FT-1 to FT-1V for the air-cooled 300 W laser, the
  120 V option L1v1, which `parts.csv` doesn't count). L1 and the 400–500 W water-cooled spares (L1d, L1f–L1j) need
  1.1–1.8 kW of cooling, or 2.3 kW with the dump running.
  - **Use building water, if Facilities agrees.** This is the plan: Sterling dropped the chiller (L10) for the loop
    (L10w) on 2026-12-16 ([`../shop/order-now.md`](../shop/order-now.md) §4), and `parts.csv` counts L10w. The loop
    needs about 3 L/min of 7 °C water (7 L/min if the heat exchanger does only half as well as the correlation
    predicts), and Facilities must agree to a tie-in within the schedule.
  - **If Facilities says no, buy a TEYU CW-6000DN on a new dedicated 120 V 20 A circuit** (up to 17.4 A at 110 V;
    circuit C in [`../control/power-budget.csv`](../control/power-budget.csv)).
    - **Cost:** the loop is about $1,500 more ($4,000–5,500 against $2,000–4,500; both include the Facilities work
      each needs).
    - **What the extra buys:** about 1.6–2.2 kW of heat and a compressor kept out of the room, no new circuit, and
      room to grow.
  - **The air-cooled 300 W laser (YLR-300-AC, the 120 V option L1v1) would need only a small recirculator.** Only
    the scan head needs water then, 60–190 W, or 0.7 kW while the dump takes the beam during a power check. A TEYU
    CW-5000DI (about $500, ships in days, plugs into any outlet with 6 A to spare) covers it; the building loop would
    cost $4,000–5,500 to move 0.2 kW.
- **Either water-cooled route needs Facilities:** a plumbing tie-in for the loop, or a new circuit for the chiller,
  which `day0/README.md` counts as a third circuit. So send the questions now.

| | Water-cooled: L1 in FT-0 to FT-1V (and L1d, L1f–L1j) | Air-cooled 300 W (the 120 V option L1v1, not counted) |
|---|---|---|
| Water load (typical / with the dump) | 1.1–1.8 / 1.9–2.3 kW | 0.06–0.19 / 0.69 kW |
| **Recommendation** | **Building loop (L10w) if Facilities agrees; else CW-6000DN** | **CW-5000DI recirculator** |
| Cost, with the Facilities work it needs | loop $4,000–5,500; CW-6000DN $2,000–4,500 | $500 (loop: $4,000–5,500) |
| New circuit | loop: none; chiller: a dedicated 20 A circuit | none (a receptacle with 6 A to spare) |
| Heat into the room | loop 0.3 kW; chiller 1.9–2.5 kW (2.6–3.2 kW peak) | about 1.0 kW either way (0.7 kW is the laser's own) |
| Lead time | loop: parts in days (one valve made to order) plus Facilities; chiller: days, plus Facilities for the circuit | 3–5 days |

## 1. What needs water, by configuration

None of the configurations' beds or chambers need water. FT-1T3's bed holds 200 °C on 108.5 W of heaters, and the box
air is handled by a fan ([README §3.5](../README.md#35-heat)). A water-cooled deck is only the fallback there, at
about 0.15–0.2 kW. FT-1V's rotary-vane pump is air-cooled. The water loads are the laser (if it's water-cooled), the
scan head, and the beam dump during power checks.

| Configuration | Laser | Heat to water, W (typical / high) | Peak with the dump, W | Flow, L/min (with the dump) | Tightest inlet window, °C | Pressure limit, bar | Laser heat to the room, W |
|---|---|---|---|---|---|---|---|
| FT-0, FT-1, FT-1T3, FT-1V, as `parts.csv` lists them | IPG YLR-400-SM-EOS (L1), water-cooled | 1,060 / 1,790 | 2,290 | 8.5 (10.5) | 21–25 | 1.5–3.5 | 0 |
| The 120 V option in any of them (not counted) | IPG YLR-300-AC (L1v1), air-cooled | 60 / 190 (scan head) | 690 | 5 (7) | 15–35 | under 4 | about 700 |
| 400–500 W water-cooled | IPG YLR-500-WC (L1g; the YLR-400-WC, L1h and L1i, plan the same) | 1,260 / 1,390 | 1,890 | 8.5 (10.5) | 21–25 | 1.5–3.5 | 0 |

Each device, from its maker's documents where they could be read (the full quotes are in `cooling.py`'s `DEVICES`):

| Device | Heat to water, W | Flow, L/min | Inlet, °C | Pressure, bar | Water quality | Source |
|---|---|---|---|---|---|---|
| IPG YLR-500-WC (L1g) | 1,200 (IPG's "chiller cooling capacity") | 3.5 min | 21 / 22 / 25, "always above dew point" | 1.5–3.5 | "Tap or DI-water" | [IPG spec G22-15681 rev. 05, p. 2](https://sbgysfw.sysc.tsinghua.edu.cn/tsinghua.war/tsinghua.api/file/d88d332569db465e91cdf90bfba95fd5) |
| IPG YLR-400-WC (L1h, L1i) | 1,200 (estimate) | 3.5 | 21–25 | 1.5–3.5 | as the 500 W | no sheet of its own found; [YLR-1000-K spec](https://chelyabinsk.rustan.ru/sites/default/files/instructions/ylr-1000-k-specification-g22-29704-rev01.pdf) gives the same water rules |
| IPG YLR-400-SM-EOS (L1, L1d) | 1,000–1,600 (estimate: input less the beam) | 3.5 (plan) | 20–30 in IPG's YLR-SM brochure; plan 21–25 | 3.5 on L1d's label | plan as the 500 W | [IPG YLR-SM brochure](https://www.laser-concierge.com/productsearch/welding/IPG/img/YLR_SM/IPG_YLR_SM.pdf); IPG's YLR user guide: never below the dew point ([PDF p. 20](http://docshare04.docshare.tips/files/25907/259076862.pdf)) |
| SPI redPOWER 400 W (L1f, L1j) | 1,300–1,600 (estimate) | 4 (estimate) | 15–35 (unverified) | 1–4 (estimate) | DI water reportedly not permitted (unverified): use distilled water with inhibitor | [SPI R4/HS sheet](https://www.spilasers.com/wp-content/uploads/2015/03/redPOWER_R4_HS.pdf) not readable from the runner |
| Raycus RFL-C500 (PRC, for scale) | over 2,000 | 8 min | 25 ± 0.5 winter, 29 ± 0.5 summer | 7 max | purified water with about 10 % alcohol; its QBH head: DI water, 0.5 L/min, under 2 bar | [Raycus RFL-C user guide, p. 18](https://lenlasers.ru/upload/iblock/044/100W_750W-CW-fiber-laser-User-Guide.pdf) |
| IPG YLR-300-AC (L1v1) | none (about 700 W to the room) | – | – | – | – | [IPG YLR data sheet](https://cdn.ipgphotonics.com/6f98cba1-ae50-4feb-8635-b10901309bcd/IPG_YLR-Series_DS_EN_LTR.pdf); [GoPhotonics: 1,000 W input](https://www.gophotonics.com/products/lasers/ipg-photonics/29-218-ylr-300-ac) |
| SCANLAB hurrySCAN 25 (L3): aperture, electronics, galvos | 60 typical, 190 upper bound (estimate from its 6 A × 33 V supply) | 5 ("typical", at Δp under 0.1 bar) | 15–35 (its operating range, 25 ± 10) | under 4 | not published | [SCANLAB hurrySCAN datasheet, pp. 2 and 4](https://photonics.laser2000.co.uk/wp-content/uploads/2021/08/06_hurrySCAN_scan-head-series.pdf) |
| Beam dump (L9: EKSMA 990-0820 = Standa 10BDWC01-2), power checks only | 400–500 | 2 (L9's plan: 1.43 for a 4 K rise) | 5–35 (estimate) | under 4 (estimate) | not published | [EKSMA](https://eksmaoptics.com/optical-systems/beam-dumps/water-cooled-beam-dump-990-0820/), [Standa](https://standa.lt/products/catalog/lasers_laser_accessories?item=372): "best suited for beams of up to 1 kW"; flow and pressure not published |

So the loop is sized for 2.5 kW at 11.5 L/min, held at 22 °C and run at 2 bar at the laser's inlet. That covers every
water-cooled laser here, the scan head and the dump together. Only the Raycus would need more: 8 L/min for the laser alone and a 25 °C set point,
so it would take the 240 gph Procon (115B240F31XX, 15 L/min).

## 2. The loop

```mermaid
flowchart LR
  subgraph BLD["Building chilled water (Facilities)"]
    BS["Supply"] --> AV["Atomizer's chilled-water valves<br/>(hand-set, 20-30° open)"]
    BR["Return"]
  end
  AV --> AHX["Atomizer's heat-exchanger cabinet<br/>(its own closed loop: untouched)"] --> BR
  BS -->|"tee + ball valves upstream of the atomizer's valves<br/>(Facilities' tie-in)"| PEX["3/4 in. PEX in 13 mm insulation<br/>8.7 m each way (layout assumed)"]
  subgraph SKID["Skid on a drip tray under the laser"]
    PEX --> STR["Y-strainer"] --> SOL["NC solenoid, 24 V<br/>shuts when stopped or on a leak"] --> GLB["Globe valve<br/>caps the draw at 8 L/min"] --> CV["Belimo B209 + CQB24-SR-R<br/>driven by the SOLO PID"] --> HXB["Brazed-plate HX, 40 plates<br/>(building side)"] --> ROT["Rotameter"] --> CHK["Check valve"]
    TANK["Reservoir 5 gal<br/>low-level switch"] --> PUMP["Procon 190 gph pump<br/>bypass; relief 3.1 bar"] --> FIL["5 µm filter"] --> HXL["HX (loop side)"] --> RTD["Pt100 → SOLO PID<br/>22 °C; trips 20.5 / 25.5 °C"] --> MAN["Manifold, 2 bar"]
  end
  CHK -->|"insulated return"| BR
  HXL -. heat .-> HXB
  MAN --> FS1["Flow switch 1"] --> LASER["Laser<br/>(water-cooled lasers only)"] --> TANK
  MAN --> FS2["Flow switch 2"] --> HEAD["Scan head"] --> TANK
  MAN --> NV["Needle valve"] --> DUMP["Beam dump<br/>(power checks)"] --> TANK
```

The CAD ([`../cad/ft_cooling.py`](../cad/ft_cooling.py)) draws the skid and its route. The room's layout is assumed:
CB 154's public floor plan places no equipment, so the atomizer's position is a parameter. The route's length goes
into the sizing, which is insensitive to it: the line loses 0.02 bar over 17 m.

![The route from the atomizer's chilled-water valves](../img/cad-cooling.png)

![The skid](../img/cad-cooling-skid.png)

### 2.1 Why a loop of its own, and not the atomizer's heat exchanger

The atomizer already has a building-water-to-closed-loop heat exchanger: the cabinet with the "plant" hoses in its
SOP's figure 6. Teeing the laser into that cabinet's closed loop would save a heat exchanger and a pump, but it isn't
a good idea:

- **It runs only while the atomizer runs.** Its SOP turns the heat exchanger off at about 100 °C and then closes the
  chilled water. Its training notes say not to start it until heating, because it's loud.
- **It's part of the atomizer's safety system.** The atomizer's loop has a low-level sensor that shuts the whole
  atomizer down, and a flow sensor (over 2 L/min, about 3 L/min at commissioning). A leak or a draw on the laser side
  would trip it mid-run.
- **It's the atomizer maker's system.** Changing it is a question for the maker and the warranty, and its water
  temperature is set for the atomizer, not for IPG's 21–25 °C.

So the fast track takes building water from a tee **upstream** of the atomizer's valves, with its own isolation
valves. Then closing the atomizer's valves after a run doesn't cut the laser's water, and the atomizer's hand-set
valves aren't disturbed.

### 2.2 Parts (`parts-loop.csv`: 34 lines, about $3,500)

| Function | Part | Price as read |
|---|---|---|
| Heat exchanger | Duda Energy B3-12A, 40 plates, 0.48 m², 3/4 in. NPT ([HX1240](https://www.dudadiesel.com/choose_item.php?id=HX1240)) | $109 |
| Pump | Procon 115B190F31XX rotary-vane, 190 gph, on a Procon 803 1/4 hp 115 V motor (5.0 A), V-band clamp | $219 + $156 + $2 |
| Pressure | Procon 10820 bypass valve; Watts 530C relief at 3.1 bar (estimate); two Winters 0–100 psi gauges | $92 + $90 + $70 |
| Temperature control | Belimo B209 characterized valve (Cv 0.8) + CQB24-SR-R actuator (24 V, 0–10 V); AutomationDirect SOLO SL4848-LR PID with Pt100 (estimate) | $73 + $206 + $143 + $45 |
| Building side | Watts LF777SI strainer; Burkert 6213 NC solenoid, 24 V DC; globe valve (estimate); Dwyer VFB rotameter; check valve (estimate); ten 3/4 in. ball valves | $49 + $204 + $30 + $95 + $20 + $88 |
| Loop side | Peabody 5 gal closed tank; Madison M5600 low-level switch; iSpring 10 in. housing with 5 µm cartridge; two Gems FS-150 flow switches (1.0 gpm); three needle valves (estimate); two Dwyer VFB rotameters | $143 + $95 + $40 + $274 + $60 + $190 |
| Leak and safety | UltraTech 1034 drip tray, 24 × 36 in.; Dwyer WD3-LP-D2 leak detector; Omron G7SA force-guided relay (K5, estimate); SHT45 room sensor (estimate) | $100 + $57 + $65 + $13 |
| Lines | 3/4 in. PEX and fittings (estimate); 60 ft of 13 mm Armaflex; 30 ft of 1/2 in. EPDM hose; fittings allowance | $150 + $90 + $66 + $250 |
| Water | OptiShield II inhibitor (estimate); distilled water; skid board | $120 + $10 + $60 |

Not counted: the Danfoss AVTA 10 self-acting valve (W11, about $400, an unpowered alternative to the Belimo valve and
SOLO that droops 1–2 K with load), and a mixed-bed DI side stream (W21, $43), which IPG doesn't need.

### 2.3 Sizing ([`out/sizing.md`](out/sizing.md); `python cooling.py`)

- **Heat exchanger: 40 plates.** At 2.5 kW with the loop at 11.5 L/min it takes **2.8 L/min of 7 °C building water**,
  or 2.5 L/min at 5.5 °C and 3.8 L/min at 10 °C. That holds 22 °C, and the building water goes back at about 20 °C.
  With the heat-transfer coefficient halved (a check on the correlations), it takes 7.3 L/min at 7 °C. Twenty plates
  would need 19 L/min in that case, so 40 is the size that holds up. Over a steady 1.4 kW build it takes 1.4 L/min.
- **The warmest building supply that still holds 22 °C** with 4 L/min allowed: 10.5 °C at 2.5 kW, 15.7 °C at 1.4 kW.
- **Building side:** route 8.7 m each way (17 m of line, 0.02 bar). The B209 sits at 20–47 % of its Kv for a
  0.3–1.5 bar tap differential. The loop works with as little as 0.09 bar at the tap. With half the heat transfer it
  needs 0.57 bar, or the next larger body on the same actuator.
- **The atomizer:** at full duty the fast track takes 2.8 L/min, 19 % of the atomizer's 15 L/min. It also adds 25 %
  of the atomizer's 10 kW to the plant. If both run off one branch, that branch's friction loss rises about 41 % while
  both run. The globe valve, set once against the rotameter, caps the fast track's draw. The return comes back at about
  20–23 °C, 10–17 K above the supply, which suits a chilled-water plant.
- **Loop side:** laser 4.5 L/min at 2.0 bar (IPG: 1.5–3.5), head 5 L/min, dump 2 L/min. The pump makes 2.3 bar and
  12.2 L/min. The bypass returns the rest to the tank, and the relief at 3.1 bar sits under IPG's 3.5 bar and
  SCANLAB's 4 bar. A 24 V D5 pump can't push the head and the dump together (0.32 bar against 0.63), so the Procon
  is used in every configuration.
- **Ride-through:** the 16.6 L loop warms 2.2 K/min at 2.5 kW. If the building water stops, the controller's high
  trip stops the laser after 1.6 minutes at full load, or 2.9 minutes at 1.4 kW. That is a safe stop, not damage.
- **Insulation:** a bare 3/4 in. line at 5.5 °C sweats in any room above about 30 % RH. 10 mm of elastomeric foam
  keeps its surface (18.9 °C) above the dew point at 24 °C and 70 % RH, and 13 mm is specified for margin. The heat
  exchanger and the building-side valves are wrapped too.

### 2.4 Holding the loop above the dew point

IPG: "Water Temperature *always above dew point" (21 / 22 / 25 °C), and its user guide forbids running below the
ambient dew point. The loop's set point is 22 °C, with a low trip at 20.5 °C.

| Room | 50 % RH | 60 % RH | 70 % RH (the atomizer maker's limit) |
|---|---|---|---|
| 22 °C | 11.1 °C | 13.9 °C | 16.3 °C |
| 24 °C | 12.9 °C | 15.8 °C | 18.2 °C |
| 26 °C | 14.8 °C | 17.6 °C | 20.1 °C |

At up to 24 °C and 70 % RH the loop is at least 3.8 K above the dew point, and 2.3 K at its low trip. At 26 °C and
70 % RH the margin at the low trip is only 0.4 K. So an SHT45 on the Pi reads the room, and `ftctl` refuses to arm
when the dew point is within 2 K of the loop's supply. CB 154's enclosure dehumidifier normally keeps the room well
under 70 %.

### 2.5 Interlocks: what stops the laser

The fast track's safety chain is the Omron G9SE-201 ([`../control/README.md`](../control/README.md) §1). The
cooling string goes in series with the chain's other contacts through one force-guided relay, K5:

1. **In series, holding K5's coil (24 V):** flow switch 1 (laser branch; set at 1.0 gpm, 3.8 L/min, rising: check at
   commissioning that it opens above IPG's 3.5 L/min on falling flow, or use the 1.5 gpm model), flow switch 2 (scan head), the tank's low-level switch, the SOLO's alarm 1 (low, 20.5 °C) and
   alarm 2 (high, 25.5 °C), both set fail-safe, and the leak detector's first contact.
2. **K5's two NO contacts** are in the G9SE's two input channels. Any break in the string opens both of the laser's
   interlock loops in hardware.
3. **K5's NC contact** goes to the Pi's WATER_OK input (pin 2) and raises COOLING_FAULT. The control README already
   has that fault, but with no hardware action ("–"); with K5 it gets one.
4. **The leak detector's second contact** drops the building-side solenoid and the pump's contactor. The solenoid
   also closes whenever the loop isn't running, so a burst hose can't drain the building loop into the room.
5. **Soft checks in `ftctl`:** the SHT45's dew point (above), and the SOLO's supply temperature over Modbus, logged
   with the build.

For an air-cooled laser, flow switch 1 is left out and its position jumpered at the terminal block.

### 2.6 Water quality

- **Fill:** distilled water with a low-conductivity inhibitor (OptiShield II), filtered to 5 µm. IPG accepts "tap or
  DI-water". SPI reportedly forbids DI water (unverified), and distilled water with inhibitor suits both. Raycus asks
  for about 10 % alcohol in the laser loop and DI water for its QBH head. That's another reason not to buy a PRC laser
  for this loop without its manual.
- **Change it yearly**, the cartridge every six months. Cover the clear filter housing, because light grows algae.
  Keep a DI cartridge on the shelf (W21) in case a laser's manual asks for DI.
- **Building water** sees only the heat exchanger's 304 stainless plates and copper braze (Duda's page for HX1240;
  Duda makes 316 plates only in its double-wall and nickel-brazed units), the brass valves and the PEX, all ordinary
  chilled-water materials. Facilities may require copper instead of PEX, or a backflow preventer (question 8), or set
  a limit on what the water may touch (question 9).

### 2.7 Commissioning

1. Facilities makes the tie-in and pressure-tests their side. Pressure-test the skid with water in two parts, 30 min
   each (issue 493: one 5 bar test of the whole skid would lift the loop's 3.1 bar relief):
   - **The building side** (strainer to check valve, and the PEX run) at 5 bar, the top of the building's 4–5 bar
     (the atomizer's sheet), unless Facilities sets its own test (question 8, open). Nothing on that side is rated
     under 6.9 bar: the rotameter with its valve (100 psig, Dwyer), the heat exchanger and the solenoid 10 bar.
   - **The loop side**, with the laser's and the head's ball valves shut, at 2.8 bar (40 psi): under the relief's
     3.1 bar, so it stays shut, and under IPG's 3.5 bar and SCANLAB's 4 bar. Never test above 3.1 bar with the
     laser or the head connected.
   - **Pass:** no fall you can read on the 0–100 psi gauge over the 30 min, and dry paper at every joint. If it
     falls, find the joint, remake it and start the 30 min again.
2. Fill and run the loop on the bypass with the laser and head disconnected. Flush, and change the cartridge.
3. Connect the loads. Set the needle valves for laser 4.5, head 5 and dump 2 L/min on the rotameters. Set the
   bypass for 2.0 bar at the laser.
4. With the dump taking full power, open the globe valve until the SOLO holds 22 °C, plus a turn. Note the
   building flow on its rotameter; it should be under 8 L/min.
5. **Run it with the atomizer heating**, and watch the atomizer's coolant temperature on its controller. If it's
   higher than without the fast track, tell Facilities.
6. Trip test each contact in the string (close each branch's needle valve until its flow switch opens, and read the
   flow it opens at; lift the float; wet the leak probe; set each alarm across the reading), and check that the G9SE
   drops both loops each time.

## 3. Against buying a chiller

The chiller candidates and their fit to each configuration are in [`out/sizing.md`](out/sizing.md) §8 and
[`out/compare.csv`](out/compare.csv). The ones that matter:

| Chiller | Cooling | Pump | Power | Price as read | Fits |
|---|---|---|---|---|---|
| [TEYU CW-3000DG](https://www.sign-in-global.com/products/1925/s) (radiator, no compressor) | 50 W/K above the room | 1 bar, 6 L/min | 0.4–0.9 A, 110 V | $169 | the air-cooled laser's scan head (water 1–4 K above the room); not a water-cooled laser |
| [TEYU CW-5000DI](https://www.sign-in-global.com/products/17563/s) | 0.75–0.89 kW | 2.5 bar, 10 L/min | 0.4–5.6 A, 110 V | $550 | **the air-cooled 120 V option (L1v1)**, with the dump |
| [TEYU CW-5200DHTY](https://www.sign-in-global.com/products/21643/s) | 1.43 kW | 1.2 bar, 8 L/min | 0.5–8.9 A, 110 V | $699 | air-cooled only: its 1.2 bar is under IPG's 1.5 bar minimum, and 1.43 kW is under 1.8 kW |
| [TEYU CW-6000DN](https://www.teyuchiller.com/industrial-chiller-system-cw-6000-3kw-cooling-capacity_in1) | 3.14 kW | up to 4 bar in the family (set a bypass under 3.5) | 7.5–17.4 A, 110 V: a dedicated 20 A circuit | $1,700–2,333 (eBay snippets) | **the water-cooled lasers**, with the dump |
| [TEYU CWFL-500BN](https://www.sign-in-global.com/products/26126/s) | 1.8 kW (page title) | two loops | 3.9–12 A at 220–240 V | $1,380 | water-cooled lasers, but CB 154's panel 1PA is most likely 208 V, under its range |
| [TEYU CWFL-500DN](https://www.teyuchiller.com/dual-channel-closed-loop-chiller-system-cwfl-500-for-fiber-laser_fl3) | 1.8 kW | two loops | 8.8–25.1 A at 110 V: a 30 A circuit | not read (L10p1: $1,269–1,380) | no: 25.1 A |
| [ThermoFlex 1400, used](https://surplusrecord.com/listing/thermo-neslab-thermoflex-1400-recirculating-chiller-1138189/) | 1.4 kW at 20 °C | P1: 4.1 bar (set its relief under 3.5) | 14.6 A, 115 V: a dedicated 20 A circuit | $1,535–2,000 | under the water-cooled lasers' 1.8 kW |

### 3.1 Water-cooled 400–500 W lasers (L1 in FT-0 to FT-1V, as listed; L1d, L1f–L1j in place of it)

| | Building loop | CW-6000DN |
|---|---|---|
| Cost | $3,500 of parts + tie-in $500–2,000 (estimate) = **$4,000–5,500** | $1,700–2,333 + a new circuit $500–2,000 (estimate) = **$2,000–4,500** |
| Lead time | parts in stock, days, except the Burkert solenoid (made to order: weeks; the in-stock ASCO 8210G002 works if the tap gives 0.5 bar or more: it needs 5 psi, 0.34 bar, across itself on top of what the rest of the building side takes, 0.43 bar in all in `out/sizing.md`, 0.9 bar with half the heat transfer). Plus Facilities' approval and tie-in: unknown | days (eBay; the 220 V unit is stocked in the US), plus Facilities for the circuit: unknown |
| 120 V circuit | **none new**: the 5 A pump plugs into any receptacle with room (not circuit B, at 15.2 of 16 A); the valve, solenoid and controller run on the 24 V supply. The dual-voltage Procon 828 motor (2.8 A at 230 V) could go on circuit A instead if it is 20 A | **a dedicated 120 V 20 A circuit**: the third circuit `day0/README.md` counts |
| Heat into the room | **0.3 kW** (the pump) | **1.9–2.5 kW**, 2.6–3.2 kW at peak (the load plus the compressor's work, COP 2.5 estimate) |
| Noise | a pump and a 1/4 hp motor, no compressor or fan (not published) | a compressor and condenser fan (TEYU publishes no figure) |
| Condensation | building side below the dew point: insulated, on a tray with a leak sensor; the loop at 22 °C with dew-point arming | none from building water; the chiller's set point must also stay above the dew point |
| Water quality | closed loop as a chiller's; building water only in the heat exchanger | the same |
| Outage or shutdown | the laser trips 1.6–2.9 min after the building water stops; a build in progress is lost. Depends on the plant's shutdown schedule and winter operation (question 5) | depends only on the room's power |
| The atomizer | takes 2.8 L/min (19 %) from its branch; capped by the globe valve; commissioning checks the atomizer's coolant temperature | no effect |
| Facilities | a plumbing tie-in to the chilled-water system: approval and work order (question 7) | an electrical work order, a revision to R4939 |
| Headroom | the 40-plate exchanger holds 22 °C at 2.5 kW up to a 14.7 °C supply with 8 L/min, and covers 3 kW (3.6 L/min at 7 °C; 11 L/min with half the heat transfer). A 1 kW laser (about 4 kW) would need a larger exchanger and pump | 3.14 kW |

### 3.2 Air-cooled 300 W laser (the 120 V option L1v1 in place of L1; not counted)

| | Building loop | CW-5000DI |
|---|---|---|
| Cost | the same $4,000–5,500: it needs the same pump, controls and interlocks | **$500** (CW-3000DG: under $500) |
| Lead time | as above | 3–5 days |
| 120 V circuit | none new | **none new**: any receptacle with 6 A to spare (inrush 10–15 A), not circuit B |
| Heat into the room | 1.0 kW: the laser's 0.7 kW and the pump's 0.3 kW | 1.0 kW: the laser's 0.7 kW, the head's 0.06–0.19 kW and the compressor's work |
| Noise | pump | a small compressor and fan |
| Risks | as above, for 0.2 kW of cooling | none beyond keeping its set point above the dew point (22 °C) |

## 4. Recommendation

| Configuration | Laser | Recommendation | Cost, $ (with Facilities work) | What decides it |
|---|---|---|---|---|
| FT-0, FT-1, FT-1T3, FT-1V, as `parts.csv` lists them (the T3 bed, the box and FT-1V's vacuum pump need no water) | YLR-400-SM-EOS (L1), water-cooled | **Building loop (L10w, counted in `parts.csv`)** if Facilities confirms questions 1–7; else **CW-6000DN** (L10, at 0) on a dedicated 20 A circuit | 4,000–5,500 (or 2,000–4,500) | spare flow at the atomizer's branch, its supply temperature, and how soon Facilities can make the tie-in |
| A 400–500 W water-cooled laser in place of L1 (L1d, L1f–L1j) | water-cooled | **Building loop** if Facilities agrees; else **CW-6000DN** | 4,000–5,500 (or 2,000–4,500) | as L1. Check SPI's water rules first (L1f, L1j) |
| The 120 V option in place of L1 (L1v1, not counted) | YLR-300-AC, air-cooled | **CW-5000DI** for the scan head and the dump; no building water | 500 | nothing: buy it with the laser |

The skid also cools the scan head and the dump, so an air-cooled laser fitted later needs no chiller.

## 5. Questions for Facilities

[`../day0/chilled-water-questions.md`](../day0/chilled-water-questions.md) has the questions ready to send, citing
R4939: spare capacity at the atomizer's branch, supply and return temperatures, pressure at the tap, water
treatment, the tap point, who makes the tie-in and how long it takes, materials and backflow rules, shutdowns, and the
room's heat and humidity.

## 6. Files

| File | What |
|---|---|
| [`cooling.py`](cooling.py) → [`out/sizing.md`](out/sizing.md), [`out/sizing.json`](out/sizing.json), [`out/heat-loads.csv`](out/heat-loads.csv), [`out/bphe.csv`](out/bphe.csv), [`out/compare.csv`](out/compare.csv) | the sizing (standard library only): heat loads with every source, dew point, the heat exchanger (Kumar's chevron correlations, ε-NTU), the building side, the pump, ride-through, insulation, heat into the room, the chillers |
| [`parts-loop.csv`](parts-loop.csv) | the loop's bought parts with links and prices as read (2026-12-12) |
| [`../cad/ft_cooling.py`](../cad/ft_cooling.py) → `../cad/out/ft-cooling.step`, [`../cad/out/cooling-route.json`](../cad/out/cooling-route.json), [`../img/cad-cooling.png`](../img/cad-cooling.png), [`../img/cad-cooling-skid.png`](../img/cad-cooling-skid.png) | the skid, the route from the atomizer's valves (layout assumed), the loop's hoses |
| [`../day0/chilled-water-questions.md`](../day0/chilled-water-questions.md) | the questions for Facilities |

```bash
python desktop-lpbf/fast-track/cad/ft_cooling.py          # the route's length -> cad/out/cooling-route.json
python desktop-lpbf/fast-track/cooling/cooling.py         # out/sizing.md and the CSVs
xvfb-run -a -s "-screen 0 1920x1080x24" python desktop-lpbf/fast-track/cad/ft_cooling.py render   # img/cad-cooling*.png
```

## 7. Done and not done

**Done**
- Heat loads for FT-0, FT-1, FT-1T3, FT-1V and the 400–500 W water-cooled options, from IPG's and SCANLAB's sheets
  and the Raycus guide, with each source linked.
- Issue 493: FT-1, FT-1T3 and FT-1V sized for L1, as `parts.csv` lists them (they had been sized for the air-cooled
  YLR-300-AC, now the 120 V option), and `parts.csv` counts the loop L10w in place of the chiller L10.
- The loop: parts with links and prices, sizing (heat exchanger, valve, lines, pump, relief, ride-through,
  insulation, dew point), interlock wiring into the G9SE through K5, water quality, commissioning.
- CAD of the skid and its route from the atomizer's chilled-water valves; a STEP file and two renders.
- The comparison with seven chillers, and a recommendation for each configuration.
- The questions for Facilities, in `day0/`.

**Not done**
- **BYU's chilled-water figures** (supply temperature, differential pressure, spare capacity) aren't public:
  pf.byu.edu refused the runner. Every building-side number is an assumption until Facilities answers.
- **The private facility record** (digital-alloy-lab-private, `facility/cb154`, PR 127) wasn't readable from this run
  (404), so nothing from it is used.
- **The room layout is assumed.** The public floor plan places no equipment, and the atomizer's real position and
  the chilled-water valves' height will change the route (8.7 m each way here).
- **Not read:** SPI's and Maxphotonics' water specs (SPI's pages refused the runner), the beam dump's flow and
  pressure (not published), the YLR-400-SM-EOS's own water sheet, and the hurrySCAN 25's heat load (not published;
  bounded from its supply).
- **Estimates and snippets, not read prices:** the relief valve, RTD, globe, check and needle valves, K5, PEX,
  fittings and OptiShield II; and the strainer, tray, filter, flow switches, rotameters, gauges and leak detector
  (search snippets). The CW-6000DN's price is from eBay snippets. The Facilities tie-in and a new circuit
  ($500–2,000 each) are allowances.
- **The Procon 10820 bypass valve's range** wasn't read: it must reach down to 30 psi, or a needle valve replaces it.
- No vendor quotes were requested, and nothing was ordered.
