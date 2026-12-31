# Questions to send, from the Dec 19 rubber-duck of the Dec 18 buys

Every question that [`../rubber-duck-dec18.md`](../rubber-duck-dec18.md) raised, grouped by who answers it. The short
list at the end of that file names the ones to send first. Nobody has been contacted. Each question says why it
matters and which section it comes from.

## BYU offices (Mon Dec 21, the first working day)

1. **ME office:** does 350 EB take in parcels on Dec 21-23 and Dec 28-30? If not, where do UPS and FedEx leave 350
   EB's parcels? *Why:* a missed parcel goes back to its seller after three attempts. About $6,100 of used one-offs
   (about $7,000 with the new parts) are due Dec 22-30 (section 9).
2. **BYU Mail Services:** will it hold carrier parcels for the ME department over the break? *Why:* the fallback
   if 350 EB is closed (section 9).
3. **ME Orders office:** if the Jan 4 list is approved in the system before the break ends, will it be placed Mon
   Jan 4? Is the last day to approve for that Wed Dec 23, or any day through Sun Jan 3 (a second request follows
   the laser's unboxing, read the working day after it lands, Dec 29 to Jan 5)? Can a line be taken off a request
   after it is approved, if it is bought on the card first? How big a queue is expected that morning? *Why:* each office day is a working day on every state. Placed
   Jan 4, first tracks are Jan 27; Jan 5, Jan 28; Jan 6, Jan 29 (model, section 1).
4. **ME Finance Business Partner (to Card Management):**
   - On what day does the card's monthly cycle close?
   - Can the monthly limit go up for Dec 21-31?
   - Or can the department custodian's card (a higher monthly limit) place about $7,000 of S1 orders Dec 22-30 (by Dec 28 for the full gain), and
     about $1,300-2,100 more for the chiller and booster?
   - A vendor with S1 lines and later lines would then get two orders, one on the card and one from the office, each
     under $3,500: is that fine?

   *Why:* the card is nearly used up this cycle. The S1 batch bought Dec 22-28 moves first tracks from Jan 28 to
   Jan 22 (model, section 1).
5. **Physical Facilities (the work order of Dec 17-18):**
   - When will the 208 V two-pole circuit for the laser be live?
   - Which receptacle goes on it, and is it GFCI-protected? The laser takes a C13 cord, which is rated 15 A at most,
     and its label reads 10 A. Could the circuit be a 15 A two-pole breaker with an L6-15R? If it stays 20 A
     (L6-20R), will the electrician accept a listed 14 AWG L6-20P to C13 cord set on it?
   - The chiller's 120 V 20 A circuit now feeds at most about 10.2 A, not the CW-6000DN's 17.4 A. Does that settle
     it at 20 A?

   *Why:* the laser can't boot or show its guide beam without the circuit, and OCO's 30 days end Jan 27-30. The
   receptacle and breaker set the cord: PR 500 books 12/3 cord so the 20 A breaker protects it, and no C13 cord is
   that heavy (sections 1, 5 and 8).
6. **RMS (the Laser Safety Officer) and EHS:**
   - If the laser registration and the aluminum powder review are sent Dec 21, each with PR 505's procedure drafts and
     their questions (`questions-ehs-lso.md`, one message per office), and
     S2's procedure follows by Wed Dec 30 (section 6), as a revision of PR 505's alignment tasks A7 and A8, which will
     change, when can each answer come? How long does an SOP review take?
   - Does anyone review over the break?

   *Why:* nothing in `day0/` has been sent. The float is 3-9 working days, and −1 to 5 if the S1 batch comes early;
   S2's procedure's review sets the low end (sections 1 and 6).

## Boss Laser (the chiller seller), Dec 21-23

1. Which exact S&A model and suffix ships as SKU 400019 (CW-6000) to a 120 V 60 Hz customer: DH, DI or DN? What
   are its rated current and its pump's lift or curve? Is it in stock in Sanford, FL, and does it ship by freight or
   parcel? *Why:* a DH or DI draws about 10.2 A at most and fits the chiller circuit. A DN draws up to 17.4 A, over
   the 20 A circuit's 16 A continuous (section 5).
2. The same for SKU 400018 (the CW-5200, 110 V): DH or DI, and in stock? *Why:* it is the fallback. The plan's A06
   ("CW-5300DH, $747") was priced from it, and Boss lists no CW-5300 (section 5).
3. Does it arrive charged with refrigerant, ready to run? *Why:* one dealer's page says refrigerant can't travel by
   express (section 5).
4. Does it have TEYU's alarm output? Which contact is closed while it runs without an alarm, does that contact open
   on power loss, and what are its rating and connector? *Why:* it goes in series with the laser's flow switch and
   stops the booster (section 5).
5. Are the water connections Rp 1/2 threads or barbs? *Why:* the chiller-side adapters go with A41 on the Jan 4 list (section 5).
6. If the unit arrives damaged or isn't the model ordered, who pays the return freight, and how fast? *Why:* 125
   lb back to Florida is about $150-300 (estimate) (section 5).

## IPG Photonics (with the serial number, read the working day after the laser lands, Dec 29 to Jan 5)

1. For YLR-400-SM-EOS serial ___: is the back-reflection sensor fitted and enabled? At what returned power does it
   switch emission off? Does it see the cladding, or only the core? *Why:* the model puts 0.9-4.3 W into the core
   and 7-18 W into the cladding from a melt pool at 400 W. Our 1 W limit is our own estimate (sections 2 and 6).
2. How much returned power are the collimator and its housing rated for? What are the collimated beam's diameter
   (1/e²) and the fiber's length? *Why:* 5 or 7.5 mm decides the dump's diverging lens (section 6).
3. Please send this serial's SPECIFICATION document, with the cooling limits:
   - the pressure drop at 3.5 L/min;
   - whether 1.5-3.5 bar is the gauge pressure at the inlet or the drop across the laser;
   - any filtration or water-quality rule;
   - the fitting threads.

   *Why:* the loop and its relief are sized from the YLR-500-WC sheet, not this unit's (section 5).
4. Must water flow whenever the laser is powered (guide beam on, emission off)? May it run 30-60 minutes of
   diagnostics dry? *Why:* if water must always flow, S1's guide-beam checks need the chiller too (sections 1, 5
   and 8).
5. Can the aiming beam be switched on over RS-232 (`ABN`) with the interlock loop open and emission disabled? Does it
   need the 200-240 VAC mains, or only the control supply? *Why:* the lab never jumpers interlocks, and S1 comes
   before the safety chain is wired (sections 1 and 8).
6. What are the pin-outs of ANALOG CONTROL (DA-15), INTERLOCK and RESET (M12) and the RS-232 port (pins, baud)? Is
   the back-reflection fault bit 3 of STA? *Why:* A30's gate and 0-10 V, the G9SE's loops and `ftctl` are wired to
   these (sections 6 and 8).
7. What are its input tolerance below 200 V, its inrush and its earth leakage at 208 V? *Why:* the circuit is 208 V,
   4 % over the label's minimum (section 8).

## OCO Industrial (the laser's seller), now

1. Was the laser's water circuit drained and blown dry before it shipped? *Why:* it crosses cold country in late
   December (section 9).
2. Which carrier and service is it on, and does it need a signature? *Why:* BYU wants every package addressed to a
   full-time employee (section 9).
3. Did it boot and show its red guide beam in your test, and was water connected? Is the mains input an IEC C14
   inlet, and is a cord included? *Why:* the planned cord has the wrong end (section 8).
4. Did it come with IPG's specification sheet or test report? What do its hours meter and alarm log show? *Why:*
   the sheet answers IPG's questions 1-3 (section 6).
5. What mates with its INTERLOCK and RESET connectors (M12: pins and coding)? Do you have the EOS interface manual?
   (section 8)
6. Can the 30-day guarantee run from first power, or end mid-February? *Why:* BYU is closed Dec 24-25 and Dec 31 -
   Jan 1, and the laser can't be cooled before the chiller lands (sections 8 and 9).
7. Can the aiming beam be switched on over RS-232 (`ABN`) with the interlock loop open? *Why:* if it needs the loop
   closed, the M12 mates are needed for S1's guide-beam checks, not only S2 (section 8).

## Edmund Optics

1. #29-606 (Ø100 × 5 mm, NIR II): when can one ship? *Why:* S2's focus ladder and FT-0 need it by about Jan 22. The
   fallback, #29-605, is the last unit (section 2).
2. #29-605 (NIR I): what is its reflectance per face at 1070 nm? *Why:* NIR I's band ends near 1050 nm (section 2).
3. #21-027 (Ø6 × −12 mm, 1064 nm V-coat): is there a CW damage figure at 1064-1070 nm? And #21-029 (Ø9 × −13.5
   mm): what are its clear aperture, US price and stock? *Why:* the lens sees 6.7-18 kW/cm² at 400 W (model). The
   Ø9 lens replaces it if the collimator is 7.5 mm (section 6).
4. Quote only: a Ø100 mm fused-silica window, 5.0 mm at the thin edge, 2° wedge, NIR II both faces, qty 1. *Why:* a
   decision after FT-0, not an order now (section 2).

## The used Zaber's eBay seller (Israel), now, in eBay messages

1. The carrier and tracking as soon as it ships. Is the import fee collected before delivery, or on delivery? *Why:*
   unpaid over the break, the box waits while eBay's 30 days run, and eBay's guarantee doesn't cover it (sections
   7 and 9).
2. What firmware does it report, and is its power receptacle green or black? Was it working when removed, and was it
   reset? *Why:* below firmware 7.25 ftctl's move call rejects every move; PR 484's bench program now handles it
   (section 7).
3. Would you extend the return window to 45 days, given BYU's closure? (section 7)

## Zaber (closed Dec 25, Dec 28 and Jan 1)

1. Has the Dec 18 order (PS14S-48V37, and the X-USBDC if it went through) shipped? By which carrier, and will duties
   be billed before delivery? *Why:* Zaber's prices exclude import costs, and Chinese-origin supplies and cables
   carry 25 % (sections 7 and 9).
2. For this X-LSM150A's serial: which firmware, can it go to 7.25 or later, and at what price? Does the PS14S plug
   fit a firmware 6 stage? What thrust does it give at 26 mm/s on 48 V, and how does that scale with
   `driver.current.run`? (section 7)

## Kentek (the beam dump)

1. The ABD-2CNP's dimensioned drawing (base to target face, body height, water ports). *Why:* the dump's stand and
   the lens holder are drawn from it (section 6).
2. Is the 150 W/cm² rating a peak or an average over the spot, and at what flow? What are the minimum flow and
   pressure drop at 400 W, and is tap water fine? *Why:* the peak reading needs a 26 mm spot and the average 19 mm.
   The loop review puts the dump on tap water (sections 5 and 6).
3. What is the target's reflectance at 1070 nm, diffuse or specular? *Why:* it biases the power reading (section 6).

## SCANLAB, or the head's seller (CDN Systems)

1. Does a 2003 hurrySCAN 25 (XY2-100) use the current 20-30 mm pin-out sheet's POWER IN (DE-9 male: −15 V on 1, 2,
   6; GND on 3, 7, 8; +15 V on 4, 5, 9) and DIGITAL IN (DB-25 female)? *Why:* a wrong rail can destroy the servo
   boards, and the return window closes Jan 21-25 (section 8).
2. What does it draw at rest and while marking? May its mirrors run 30-60 minutes with no water and no laser? What
   tube do the WATER push-ins take, and what minimum flow does it need at 400 W? (sections 5 and 8)
3. Which controller and cables drove it before removal, and are the cables still available? (section 8)
4. The Y mirror's height above the objective's mounting face, and the X-to-Y spacing along the beam. *Why:* k for
   each galvo depends on it (section 2).

## Excelitas (the LINOS f-theta)

1. The 4401-288's telecentric error at 1064 nm. Is the 4401-526's "DT 9.8°" taken at the corner or the edge of its
   field? *Why:* it sets k. At the corner the T3 blanks graze MK-02b's bore (section 2).
2. The lens's nose diameter, and its protective window, if any (section 2).

## Others

- **Solutions Direct:** the ship date for the Saginaw SCE-16EL1208SSLP on the Dec 18 order. Is it in stock? *Why:*
  past about Jan 20, S2 slips day for day (section 1).
- **80/20 Inc.:**
  - Is the plant shipping Dec 28-31?
  - The ship date for cut-only 30-3030 and 45-4545 lengths ordered Jan 4.
  - Does one end-tapped line hold up the whole order? (section 1)
- **Mouser:** did the 2 × HDR-150-15 order go through, and when does it ship? *Why:* if not, buy from stock, never
  a 19-week backorder (section 8).
- **TRC Electronics:** the DDR-30G-12 in stock to ship Jan 4? The SDR-240-24 now comes from Mouser's stock (section 1).
- **Global Industrial:** the ship date and carrier for the workbench to BYU's freight dock (section 1).
- **SendCutSend and Speedy Metals:** expedited production on a Jan 4 order, and its cost (section 1).
- **AutomationDirect:** the voltage and current ratings of Murrelektronik 7000-08101-0310500 (it would carry the
  stage's 48 V) (section 7).
- **Thorlabs:** LC4291-1064 (Ø8 × −12 mm): stock, price and CW damage threshold (section 6).
- **OptoSigma**, only if the wedge is pursued after FT-0: WSSQ-100C15-20-1's real lead time, and a 2°, 5-8 mm Ø100
  part with a 1064 nm coating (section 2).
