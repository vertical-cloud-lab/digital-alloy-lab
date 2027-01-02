# FT-1: the Jan 4 list against the $35,000 cap

Written by `shop/jan4_cap.py` from `shop/out/jan4-final.csv` and `shop/jan4-final/cap.json`. Prices are rounded. Nothing here has been ordered, and the cuts are for Sterling to choose.

## Where the plan stands

| | amount | running total |
|---|---:|---|
| paid, or due on delivery, through Dec 22 (`budget-35k/bought.csv`) | $8,498 | $8,498 (under by $26,502) |
| the Wiegmann box, ordered Dec 23 (public listings, estimate (audit 8)) | $850 | $9,348 (under by $25,652) |
| to buy now: 401 lines in the carts (`jan4-carts.md`) | $21,270 | $30,618 (under by $4,382) |
| on hold, bought when each hold clears: 91 lines | $10,194 | $40,812 (over by $5,812) |
| needed, no part named yet: 8 lines at their estimates | $361 | $41,173 (over by $6,173) |
| one chiller (CW-5200) with its freight, and one chamber window | $0 | $41,173 (over by $6,173) |
| **the plan, before shipping, tax and tariffs** | | **$41,173 (over by $6,173)** |
| shipping on 53 vendor orders | $810 to $1,620 | |
| sales tax on local and card purchases (7.45 %) | $0 to $104 | |
| tariffs: an allowance on $2,501 of flagged goods | $250 to $625 | |
| **the plan, all in** | | **$42,233 to $43,522 (over by $7,233 to $8,522)** |

- Shipping: Audit 8's classes and assumed charges (its shipping_estimate.py). Free: AutomationDirect over $49, Amazon, SendCutSend, OSH Cut's will-call, things made or bought locally; the chiller's and the powder's freight are their own lines; JLCPCB's shipping is inside its estimate. One order per seller is counted: 14 of the sellers that charge shipping have both Jan 4 lines and held lines, so a second order at each would add about $210 to $435 (Dec 31 check).
- Tax: Orders the department office places are tax-exempt; a card or local purchase pays 7.45 %. Low case: none of these carts is taxed; high case: all are.
- Tariffs: Digi-Key marks these lines 'tariff charge added at checkout' and shows the amount only there; StepperOnline ships from China and adds duties at checkout. 10 % to 25 % of those lines' goods is an assumed allowance, not a quote. JLCPCB's line is left out (Dec 31 check): its $580 is the ledger's figure for the canceled order, which already holds about $190 of delivered-duty-paid shipping, duties and fees (bought.csv, row A30).
- Held lines left out because each is the alternative to another line: `L019` (the alternative to line 267: one dump lens is bought, not both).
- Of the plan, $4,147 is powder, gas and safety supplies (not machine hardware): the powder and its freight, the argon cylinder, glove bags, the Class D agent, coats, glasses and gloves, non-sparking tools, lockout parts, signs, greases and sealants. **Whether those count as hardware under the cap is the first thing to settle**: without them the plan is $38,085 to $39,375.

## A menu of cuts

Each saving is the goods' price; where a cut removes a whole vendor order its shipping is shown with it. **Recommended** marks the set Sterling took on Dec 30 (decision 1). The bench is applied to the list (`L102` dropped by decision 3), so it saves only its freight here; the rest of the set is held on the list (bought later, or only if EHS or a supplier can't help), so it still counts in the plan above and comes off here.

| cut | saves | what it costs us | recommended |
|---|---:|---|---|
| A lab bench, not a bought one (decision 3) (`L102`) | $0 and $150 to $300 of freight | Taken (Sterling, Dec 30, decisions 1 and 3): no bench is bought, so `L102` is dropped and its $769 is already out of the plan ($0 here). Its freight stays in this row: the coats (`L339`, held until EHS answers) keep a Global Industrial order in the plan. Which bench: (1) beside the robot arm enclosure, wheels off; (2) across from the atomizer in CB 154; (3) a stable one from Facilities (measuring sheet, row W1). With no free bench the plan is about $900 to $1,100 higher. | **yes** |
| Two-cylinder header later (`L322`, `L329`, `L330`, `L331`, `L332`, `L333`) | $474 | A three-bar T3 build uses about 1.6 cylinders, so it needs a cylinder change mid-build until the header is bought; the first builds on the Ø40 bed do not. It needs the industrial hygienist's OK in any case. The sellers' pages today show the header and station valve about $320 above the list's prices, so buying it later costs about $720, not $400. | **yes** |
| Tall Ø40 module's own parts later (`M-TALL-HEATERS`, `A8-A50-PR-562`, `A8-A51-PR-562`, `A8-A52-PR-562`, `A8-A53-PR-562`, `M-TALL-SQ`, `M-TALL-RD`, `M-TALL-TUBE`, `M-TALL-PROBES`) | $531 | Builds stay at the first bed's height until the tall module is drawn and bought (its drawings are not done, so these could not be ordered on Jan 4 anyway). | **yes** |
| A plumbing supplier's offcut in place of McMaster-Carr's 2 ft of 12 in. PVC pipe (`L028`) | $150 | A call or a visit. The reel needs one 50 mm ring, so any offcut of 12 in. Schedule 40 pipe 60 mm or longer does. If none turns up by Jan 8, buy McMaster-Carr's 2 ft length (about $200, next day). | **yes** |
| First builds without the monitoring thermocouples (`MON6-TC`) | $158 | The supervisor stops in its first second without them (TC_OPEN), and they are its only readings of a fouled cover slide (the window ring), a stray beam on the beam tube and box air over the stages' 50 °C rating. Cutting them means a software switch that turns those three protections off. Audits 4 (H-2) and 7 (C-01) put them first under the cap. | no |
| Ask EHS and the atomizer lab before buying the Class D agent, the flame-resistant coats and the non-sparking scoop and dustpan (`L342`, `L339`, `L369`, `L360`) | $1,203 | Nothing if they can supply or share them (the lab already handles aluminum powder at the atomizer); all ship in days if not (the dustpan is now McMaster-Carr's 6535A2, next day, in place of the sold-out Ampco D-50). If EHS has not answered by about Jan 8, buy them: the saving is only real if EHS says yes. The ask is in the EHS message. | **yes** |
| Door switches from Sager instead of Digi-Key | $0 | Taken (Jan 1): Sager showed 4 in stock, so the three D4NS-4CF (L249 and S5-SHELL-SW) are on its cart at $69.78, $81 less than Digi-Key's $96.91. That saving is in the plan, so $0 here; Sager's shipping ($9 to $15) and a tariff allowance are counted with the carts. | **yes** |
| Plain polyimide tape, vacuum grease and thread sealant in place of the named brands | $200 | Lines 172, 95 and 335 name 3M, Molykote and Swagelok products at about $290; plain equals cost about $90. Each has to be picked and checked against its use (the grease is on the rod gland's O-rings at temperature). | no |
| Three padlocks, a hasp and tags in place of the boxed lockout kit | $150 | Someone has to pick the loose parts; the kit is one line. Small. | no |
| Two pairs of laser glasses, not three | $217 | Two people at most in the room whenever a cover is open. The Laser Safety Officer's call, not a budget one. | no |
| One glove bag now, more when the first is used | $260 | The bag is single use and five procedures need one (audit 4 D-1); a late bag stops powder handling. | no |
| Eight of the ten 45 degree frame supports (PR 564's ablation study) | $218 | A softer frame, where audit 2 M-14 already finds the portal's first mode low and asks for more bracing, not less. | no |
| Uncoated chamber window (#17-561) in place of the coated one | $325 | About 3.4 % of the beam reflected at each face: 27 W of 400 W thrown back toward the head and less at the bed. Saves $325 against #29-608 (W-29608, $920, decision 21). Eleven in stock on Dec 29. | no |

**With the recommended set** ($2,508 to $2,658): $39,575 to $41,014 all in, over by $4,575 to $6,014. So the recommended set alone does not reach the cap once shipping, tax and tariffs are in.

Two ways to close the rest. **Sterling took the first on Dec 30 (decision 1)**, accepting what is still over:

1. **Count the powder, gas and safety supplies outside the hardware cap.** Then the plan with the recommended set is $36,631 to $38,070 (over by $1,631 to over by $3,070); the supplies in the recommended cuts are counted once.
2. **Take the cuts marked no as well** (about $1,528 more): $38,046 to $39,486 (over by $3,046 to over by $4,486). I would not: each of them gives up something the audits asked for, as its row says.

The decision sheet (`audit-dec26/fixes/decisions.md`) carries the cuts as one decision with a date.

## Outside the plan: each needs its own yes

| buy | about | note |
|---|---:|---|
| Percent-range oxygen transmitter for the box (a second OX-6) | $554 | Decision sheet: the oxygen sensor. |
| Sample pump for the trace analyzer | $791 | Only if the analyzer's flow at the box's pressure is too low when measured (measuring sheet, row O2). |
| Shop gauges and a bead-blast cabinet | $1,285 | Only what 117 EB turns out not to have. |
| Balance, 0.001 g | $784 | Only if none can be borrowed. |
| Guard-locking switches for the two half-shells | $260 | Only if the laser safety officer does not accept the slow-release knob (decision 4, Dec 31). Net of the two plain switches they replace, now $69.78 each at Sager. |
| Facilities' 208 V circuit | $1,000 | About $1,000 by the Dec 19 review; whether it counts toward the cap is Sterling's call. |

