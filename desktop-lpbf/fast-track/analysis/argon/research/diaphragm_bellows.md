# Sealed movers, scope items 2-3: diaphragm pumps and metal-bellows pumps

> Curated from the step 1 search for issue 426. Row ids (D01, B01, ...) are in [`../blowers.csv`](../blowers.csv) with the prefix `SM-`. Quote texts here were drafted, not sent.

Read 2026-12-12, 23:00-23:09 UTC. Every number below is in `diaphragm_bellows.csv` (ids D01-D09, B01-B04) with its URL and a verbatim snippet. Raw notes: `db_notes.txt`.
The WebSearch budget for the session ran out at about 23:07 UTC, so after that only known URLs were opened. eBay item pages, GlobalSpec, Boxer and Parker pages on DirectIndustry/Baldwin, Metoree and the SMC Thomas selection guide all returned 403, so no used prices were read.

## Metal-bellows pumps (Senior Aerospace Metal Bellows, Sharon MA; IBS is the Japanese distributor)

These are the only movers in this scope with a **published helium leak rate**. The gas path is welded AM-350 bellows and 300-series stainless, with static Teflon or Viton valve gaskets and no shaft seal. The motor sits outside the gas.

- **MB-602 (dual head): the best candidate.** It gives 170 L/min free flow at 60 Hz (6.0 scfm), and its maximum discharge is 275 kPaG.
  - IBS lists the He leak rate as 1×10⁻⁸ Pa·m³/s, which is **1×10⁻⁷ mbar·L/s**.
  - Suction temperature is 0-80 °C.
  - The stock motor is 1/2 HP, 115/230 V single phase, 6.6 A max, 3450 rpm, and the pump weighs 30 lb.
  - Senior's brochure says "Every pump is pressure tested to assure leak-tight integrity, with certification to mass spectrometer leak testing available".
  - Its design data sheet offers DC motors at 12/24/28 V, brushed or **brushless**, and **variable speed**. That would let us set 100-120 L/min and reduce power.
  - Price and lead time: **quote only**.
- **MB-601 (dual head, 1725 rpm, 3/4 HP, 48 lb).** IBS gives 140 L/min at 60 Hz; Senior's brochure says "5 SCFM free flow (maximum, MB-601)".
  - It is offered as **double containment**: a second bellows with a leak-detector port, "for specific models leak rate up to 2x10-10 scc/sec He".
  - Choose it only if a second barrier is wanted.
- **MB-302 (single head, 1/2 HP).** It gives 85 L/min at 60 Hz with the same 1×10⁻⁸ Pa·m³/s leak rate. That suits the 43-47 L/min small bed on its own. For the full bed you'd need two, which makes the MB-602 the better buy.
- **MB-21/41/111/118/151/158** are too small: 40 L/min or less (MB-158 is 40 L/min).
- **Performance at our operating point.** These are positive-displacement pumps and the maximum discharge is 275 kPaG, so at a +3-8 kPa lift the flow should be close to free flow. The curves in the brochure are images (only the axes extract as text), so I couldn't read the exact value at 3-8 kPa.
- **Power.** The nameplate is 1/2 HP. The gas work at 8 kPa × 2 L/s is only about 16 W, so actual draw should be well below nameplate. That is my estimate and is unpublished; ask Senior for current at 0.1 bar differential.

## Diaphragm pumps

- **KNF N 838.1.2 KN.29DC-B (MI): two in parallel are the best power and voltage match.**
  - Each gives 12-60 L/min at atmospheric pressure, set by speed through 0.1-5 V or PWM. Maximum pressure is 0.5 bar rel.
  - Each runs on **24 V brushless DC, 101 W P1, 4.2 A max** and weighs 2.9 kg.
  - Two give 120 L/min at about 200 W.
  - Media temperature is +5 to +40 °C, so the cooler has to bring the gas below 40 °C.
  - **Gas-tightness is unknown.** No leak rate appears on the datasheet or the product page. KNF says helium leak testing is an optional extra and detects leakage of 1×10⁻⁶ mbar·L/s or more.
  - A one-pump answer for the 43-47 L/min small bed.
  - Price: "Register to view price" on knf.com, so **quote only** (I did not register).
- **KNF N 0150 and N 0150.3: one pump, published gas-tightness, but big.**
  - N 0150 (50 Hz): 130 L/min. N 0150.3 (60 Hz, US): 150 L/min.
  - Gas-tight variants: **SP.13 / SP.12 at 6×10⁻⁶ mbar·L/s**, ST.13 at 1×10⁻⁵. The standard ".9" is 6×10⁻³.
  - The .12 version adds a safety diaphragm.
  - The cost is **0.9 kW (230 V 50 Hz) or 1.5 kW (115 V 60 Hz)** and 35-64 kg. It is a vacuum pump, far oversized for a 3-8 kPa lift.
  - Media temperature is 5-40 °C.
  - Quote only.
- **KNF N 630** has good gas-tightness (.12/.13 at 5×10⁻⁵ mbar·L/s, media up to 60 °C with water cooling). But it gives only 30-35 L/min, is three-phase only and weighs 36 kg, so no.
- **KNF N 1200** (150 L/min, 6 bar compressor, AC, no leak rate published): no.
- **Thomas.**
  - The 927CA18 is a true diaphragm pump but gives only 35 L/min (191 W) and has no leak rating.
  - The **2750 and 2688 are WOB-L piston pumps**, not diaphragm pumps. Thomas's global catalog lists them in the WOB-L section: 2750CE60 gives 6.20 cfm at 0 psi and 6.05 at 5 psi; the 2688 family gives 89 L/min.
  - Their crankcase is open to room air, so they are not gas-tight: no.
- **Air Dimensions Dia-Vac** R221 gives 27 SLPM, and the largest R model about 38. **Boxer, Parker and Schwarzer** gas pumps are all about 32 L/min or less, and **Gast DOA** about 1.1 cfm. None publishes a leak rate: no. The Boxer, Parker and Gast figures come from search-result text only, because the pages returned 403 or 404.

## Notes that apply to both categories

- **Pulsation.** Both types deliver pulsed flow.
  - The MB-602 moves about 25 mL per head stroke (170 L/min ÷ 3450 rpm ÷ 2 heads), with pulses at about 115 Hz.
  - A 5 L buffer on the discharge, with the check valve and nozzle as the restriction, forms an RC filter. My estimate: with R ≈ 30 mbar/(2 L/s), τ = V·R/p ≈ 0.07 s, which attenuates the ripple about 50×.
  - The same applies to two KNF heads in parallel. Unpublished estimate; size it on the rig.
- **Leak rate versus O₂ (my arithmetic, not from a source).** An air inleak L (mbar·L/s) equals L/1013×60 std L/min. With 3 L/min of make-up argon, O₂ ≈ 0.209 × that / 3.
  - 6×10⁻³ (KNF .9) gives about 25 ppm.
  - 6×10⁻⁶ (KNF .13) gives about 0.03 ppm.
  - 1×10⁻⁷ (MB pumps) is negligible.
  - These ratings are at about 1 bar differential. The pump inlet will sit only tens of mbar below the room, so real inleak should be lower still.
- **Permeation.** Oxygen permeating through an EPDM diaphragm is a second, unrated path. KNF's PTFE-coated (SP/ST) diaphragms reduce it. Metal bellows avoid it.

## Best candidates

| Rank | Model | Flow | Leak (published) | Supply / power | Price / lead |
|---|---|---|---|---|---|
| 1 | Senior MB-602 (ask for 24 V BLDC or variable-speed motor) | 170 L/min free (60 Hz) | 1e-7 mbar·L/s He (IBS) | 115/230 V, 1/2 HP stock; DC brushless offered | quote only |
| 2 | 2 × KNF N 838.1.2 KN.29DC-B | 2 × 60 L/min | not published | 24 V BLDC, 2 × 101 W | quote only |
| 3 | KNF N 0150.3 SP.13 E (or SP.12 E) | 150 L/min | 6e-6 mbar·L/s | 115 V, 1.5 kW, 41.5-63.5 kg (datasheet range) | quote only |
| small bed | Senior MB-302, or 1 × KNF N 838.1.2 | 85 / 60 L/min | 1e-7 / not published | 1/2 HP / 101 W | quote only |

## Unknowns

- Prices and lead times for every unit (none public).
- MB-602 flow and current at +3-8 kPa, and the price of a 24 V brushless build.
- Whether the N 838.1.2 is offered in a gas-tight (.9/.13-level, He-tested) version.
- Whether a cooler can hold argon at or below 40 °C for KNF pumps. Senior's limit is 80 °C.
- Used prices: eBay pages were blocked.

## Ready-to-send quote requests

**1. Senior Aerospace Metal Bellows** (contact route: https://www.metalbellows.com/contact/; their Pump/Compressor Design Data Sheet, Form 03.09, is at https://www.metalbellows.com/assets/Form-No-03.09-Pump-Compressor-Design-Data-Sheet-Rev-E.pdf)

> Subject: Quote request: MB-602 (or MB-601) for closed-loop argon recirculation
>
> Hello. We are a university lab building a small laser powder-bed fusion machine and want to recirculate its argon through a sealed loop. Please quote the following:
> (a) a standard MB-602, 115 V 60 Hz;
> (b) an MB-602 with a 24 V DC brushless, variable-speed motor (your design data sheet lists 12/24/28 V brushed or brushless DC).
>
> Duty:
> - argon, 100-120 SLPM at a 3-8 kPa (30-80 mbar) pressure rise, with inlet near atmospheric pressure (about -2 to +2 kPa gauge);
> - gas temperature up to 60 °C; continuous operation 8-24 h per run.
>
> Please include:
> - flow and motor current at those conditions;
> - helium leak-rate certification (we need 1×10⁻⁶ mbar·L/s or better) and its price;
> - VCR or Cajon port option;
> - price and lead time for quantity 1, and whether refurbished units are available.
>
> Please also tell us whether a double-containment MB-601 would be recommended instead.
>
> Thank you, [name], [institution], [email]

**2. KNF Neuberger (US)** (contact route: the "Contact Us" link on https://knf.com/en/us/solutions/pumps/series/diaphragm-gas-pump-n-83812)

> Subject: Quote request: N 838.1.2 KN.29DC-B (qty 2) and N 0150.3 SP.13 E, argon recirculation
>
> Hello. We need to recirculate argon at 100-120 SLPM against a 3-8 kPa (30-80 mbar) pressure rise in a sealed loop, with gas up to 40 °C after a cooler, and air in-leakage kept very low. Please quote:
> (a) 2 × N 838.1.2 KN.29DC-B (MI), 24 V BLDC.
>   - Can this model be supplied at your .9 or .13 gas-tightness level, and with a helium leak-test certificate?
>   - What is the leak rate of the standard build?
> (b) 1 × N 0150.3 SP.13 E (or SP.12 E), 115 V 60 Hz.
>   - Please include its power draw at 0.1 bar overpressure.
>
> For each, please give price, lead time, and flow at 3 kPa and 8 kPa overpressure.
>
> Thank you, [name], [institution], [email]
