# Group B: motion, controls, heater, torch cooler, gas (ping 11, issue 523)

Reads 2026-12-17 04:07-04:33 UTC by plain fetch, unless a row says "audit" (the 2026-12-16 price audit,
custom-ded/design/audit/) or "search snippet". 39 rows in `B_motion_controls_heat_gas.csv`.

## Not pinned down, and why

| Row | Gap | Why |
|---|---|---|
| M-LINKIT X/Y and Z modules (FUYU FSL120) | No price, no confirmed order code, no moment ratings | fuyumotion.com shows no prices or order codes; FUYU's eBay store (ebay.com/str/cdfuyu) 403; AliExpress redirects to a login page; directindustry.com (the FSL120E...C7 code pages) 403; the Alibaba FSL120 listing renders by script. $600 each is an estimate. The code FSL120E30010C7 is inferred from FUYU's FSL120E20010C7 / FSL120E60010C7 listings: unconfirmed. Re-read FUYU's eBay store and AliExpress through the Pi |
| M-LINKIT stepper kits and Z brake motor (StepperOnline) | Prices are the audit's headed read, not today's | omc-stepperonline.com 403 to every plain fetch. The Z code 23HS30-5004D-E1000-B280 does not appear in any search index (only 23HS22-4004D-E1000-B280 does): unconfirmed until re-read |
| M-LINKIT LRS-350-48, X-CONTROLS NDR-240-24 (TRC) | Today's TRC price | TRC 429 three times; audit prices kept. Digi-Key has NDR-240-24 ($55.50) but not LRS-350-48; Mouser timed out |
| M-LINKIT bellows | No price | McMaster renders prices by script. FSL120 is fully enclosed, so bellows are probably not needed |
| M-LINKIT drag chain | Brackets and bend radius | Digi-Key lists the chain only; igus brackets not read |
| X-CONTROLS mini PC (GMKtec NucBox G3) | Today's price and NIC chipset | gmktec.com 429 twice; audit's $299.99 kept |
| X-CONTROLS contactor alt, ferrules, PWM-module alt | Snippet prices | Crescent page did not render its price; AutomationDirect ferrule pack and PCBoard.ca module from search results only. Wire not pinned (estimate $150-250) |
| P-HEAT400 cartridge heaters (McMaster) | Today's price | McMaster pages render by script; audit's headed read kept. Omega (dwyeromega.com) 403, Zoro 403 for the Tempco 6 in. alternative |
| P-HEAT400 insulation board | Price unconfirmed | Zoro 403 (price from search snippet); Blackhawk Supply 429 |
| P-HEAT400 steel plate | Cut charge | Speedy Metals shows $7.98 per inch by-the-inch but no cut fee |
| C-RAD adapters (Western AW-15), push-in fittings | Snippet price; push-in code unconfirmed | Cyberweld 429, Arc-Zone 403; smcpneumatics.com 403 (SMC KQ2F06-N02 / KQ2H06-N02S / KQ2H06-N03S codes unconfirmed) |
| C-RAD Coolmate 1S pump pressure | Not stated for the 1S | Miller brochure gives 55 psi relief only for the 1.3 and 3 |
| X-GAS Victor GT350 0781-4264 | Today's price | Cyberweld 429 three times; audit $474.10 kept (snippets show $463.45) |
| X-GAS Alicat BASIS | Full order suffix; supply voltage; cable price | Alicat lists BC-010L and BC-050L as model numbers, but the store shows variant titles and prices only (no SKUs), so the audit's full code BC-010L-N2V25A-00LV05 is unconfirmed; supply voltage not in the extracted spec text; later store reads 429 |
| X-GAS ASCO valves | MOPD with the DC coil; stock | Emerson's pages give orifice, Cv and price but no MOPD or stock; Motion and Zoro 403 |
| X-GAS T-92CV tee, PF-92CV-24 pigtails, Harris 200 duplex | Prices | Airgas shows prices only with a delivery zip code or login (stopped there); pigtail prices are snippets (Voomi out of stock; Autumn Supply 403). Whether the pigtail's outlet mates the T-92 is unconfirmed |
| X-GAS O2 analyzer | ppm range of the 'starting at' Microx price | Instrumart's headline range is 0-1 %, lowest output range 0-10 ppm: ask for 0-1,000 ppm in argon at order. AOI Series 3000: 'call for availability'. eBay (used Teledyne 3190, Alpha Omega) 403 |
| X-GAS sample pump alt (KNF NMP 830) | Price unverified | KNF shows no prices; snippet from a printer-parts reseller |

## Spec concerns (most important first)

1. **Mesa 7I96S and 7I84U are both out of stock** on Mesa's store (04:07-04:09Z). The in-stock 7I76EU ($219, 51)
   covers both (5 step/dir, isolated 0-10 V spindle output, 32 in / 16 out), and its smart-serial port takes a
   7I83 ($119, 60 in stock: six isolated +/-10 V outputs), which removes the PWM-to-0-10 V converters. A 7I96S has
   one expansion port, so it can't host both a 7I84U and a 7I83. The 29 digital inputs in architecture.md
   section 10 fill 32 of the 7I76EU's inputs: tight.
2. **Z axis moment and brake.** The FUYU FSL120 is rated 40-50 kg vertical (fine for a 13-17 kg head and arm),
   but the 300 mm arm in parts-for-cad P4 puts about 40 N m on the carriage, and FUYU publishes no moment
   ratings. With a folded motor the brake holds through the belt, so a broken belt drops the head. Shorten
   the arm, ask FUYU, and add a hard stop or gas spring.
3. **Hot plate size and placement.** A 200 x 200 mm substrate fits only the 12 x 12 in. EchoTherm HP61/HP61A
   ($1,966.95/$2,008.80). The order list's $1,320 is the 6 x 6 in. HP60A, which it doesn't fit. The EchoTherm is a
   benchtop instrument whose electronics would sit in the argon chamber on the XY table, and it draws 12.2 A at
   115 V. The DIY plate's 3-1/2 in. McMaster heaters cover under half of a 200 mm plate: drill from both sides,
   or use three 6 in. 500 W (35025K402).
4. **Gas flow ranges.** The RMC-104 tops out near 160 L/min of argon (air scale / 1.17), so it can't show a
   200 L/min purge (RMC-105 can, 9-10 weeks). The BASIS MFCs take 0-5 V or 4-20 mA, not 0-10 V, or Modbus RTU.
   The GT350 (Cv 0.149, flow chart to 2,000 SCFH air) should pass 200 L/min. Check the large ASCO valve's DC MOPD
   against the regulator setting.
5. **Torch coolers have low flow and no refrigeration.** Coolmate 1S: rated 1,140 W at 1 L/min, 40 K rise. W350:
   1.1 L/min, no capacity stated. Check the cladding head's required flow and pressure. The W400 is 240 V. A
   TEYU CW-3000 (50 W/C, 10 L/min or 2 L/min at 70 m lift) suits a laser head better, but no US price was found.
   Put a flow switch in the laser interlock either way.
