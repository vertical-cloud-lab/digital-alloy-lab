# Quote requests for the argon loop's blower and moisture transmitter (issue 426): drafted, not sent

The issue asks for quotes where a data sheet is silent. These requests are written and ready, but **none has been
sent**. Each vendor's form or address needs a reply address and a person's name, and this run can't put a lab
member's name or e-mail into an outside service. A person should send them from a lab address. Quotes only: nothing
was ordered, and no cart or checkout was opened.

| # | Vendor | What it settles | Route (published) | Full text |
|---|---|---|---|---|
| 1 | Becker Pumps (US arm of Gebr. Becker) | Price, US lead time, argon curves, inlet-temperature limit and speed input of the **gas-tight VASF 2.50/2-1.AC115** (and /1-1), the only blower found with a published helium leak rate that fits both beds on 115 V | "Request a Quote" on the VASF page, or the inside-sales address on beckerpumps.com/contact | [`research/side_channel_blowers.md`](research/side_channel_blowers.md), "Quote requests", 1 |
| 2 | Senior Aerospace Metal Bellows | Flow and current of the **MB-602** at +3-8 kPa, a 24 V DC brushless build, helium certification, price and lead time | metalbellows.com/contact (Pump/Compressor Design Data Sheet, Form 03.09) | [`research/sealed_movers.md`](research/sealed_movers.md), "Quote requests", 1 |
| 3 | AMETEK Bison (Rotron) | Helium leak rate of the **MD 101** magnetic-drive blower and of the SL "hermetically sealed models designed for glovebox use"; the 24 VDC MD101AE23M's curve | the "start a project" form on bisonametek.com | [`research/side_channel_blowers.md`](research/side_channel_blowers.md), 2 |
| 4 | Air Squared | A semi-hermetic scroll for 100-120 L/min of argon at 3-8 kPa (P13H032A / P16H034C class) | the Application Assistant on airsquared.com | [`research/sealed_movers.md`](research/sealed_movers.md), 2 |
| 5 | Busch Vacuum Solutions | Supply voltage, low-speed duty, gearbox isolation and price of the **MINK MH 0018 A** claw blower | "Get free quote" on its product page | [`research/sealed_movers.md`](research/sealed_movers.md), 3 |
| 6 | EagleBurgmann | Leak rate, small-flow curve and drive options of the **MagBlower 128** | the info address on its data sheets | [`research/side_channel_blowers.md`](research/side_channel_blowers.md), 3 |
| 7 | KNF, Fox Venturi, Anver | Leak rate of the 24 V N 838.1.2 diaphragm pump; a low-lift argon ejector | their contact forms | [`research/diaphragm_bellows.md`](research/diaphragm_bellows.md), [`research/ejectors.md`](research/ejectors.md) |
| 8 | Vaisala, or Michell (Process Sensing Technologies) | Price and lead time of a **trace-moisture transmitter** for the loop's dryer (`parts.csv` G11l, an estimate today) | their "contact sales" forms | below |

Every request states the same duty, so the answers compare directly:

- argon, 100-120 L/min (6-7.2 m³/h) at a 3-8 kPa rise for the T3 bed, and 43-47 L/min at 1.5-3 kPa for the Ø40;
- the loop's design point from [`loop.py`](loop.py): 110 L/min at about 3.2 kPa, with the blower's inlet at about
  +5 mbar and its outlet at +35-40 mbar over the room;
- gas into the blower at 30-45 °C (after the cooler), continuous runs of 8-24 h;
- 120 V single phase or 24 V DC;
- an O₂ target of 100-500 ppm, so the request asks for a helium leak rate and its test method.

The dryer added after Edison's review (README §3.3) puts the design point at 3.4-3.8 kPa, inside the 3-8 kPa asked.

Send 1 and 2 first. Becker's gas-tight VASF is the bought blower the option table assumes for steady use
([`../out/argon/options.md`](../out/argon/options.md)); the MB-602 is the hermetic alternative. The canned 24 V
blower drawn in the gas module needs no quote: its parts have catalog prices.

## 8. The trace-moisture transmitter (Vaisala or Michell)

> We are building a small recirculating argon loop for a laser powder bed fusion research machine. A 3A
> molecular-sieve column dries the loop's gas, and we need a transmitter to show the water it leaves. Could you quote
> a transmitter, with its price and lead time, for:
>
> - argon at 2-10 ppm(v) H₂O, a frost point of about -80 to -60 °C at about 870 mbar absolute (Provo, Utah, plus
>   5-45 mbar);
> - a sample line at 0.5-1 L/min from the blower's outlet, returned to its inlet, at 25-50 °C;
> - a 4-20 mA output and a 24 VDC supply;
> - a 1/4 in. or 1/8 in. tube connection, with a sampling cell if it needs one.
>
> Please include the accuracy at -70 °C frost point, the response time from -40 to -70 °C, and the calibration
> interval.

Candidates: Vaisala's DMT152 or DMT143 class, and Michell's Easidew class. The run couldn't read either maker's
range or price (its web search budget ran out), so G11l carries $1,000-3,500 as an estimate.
