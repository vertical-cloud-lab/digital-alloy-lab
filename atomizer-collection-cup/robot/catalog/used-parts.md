# Used, surplus and low-cost parts for the catalog cup

Checked 2026-12-29 (UTC), for PR 647. Pages were read in a browser whose traffic went out through the CubXL Pi, which
exits on BYU's network. Nothing was bought, bid on, offered on or messaged about, and no site was signed in to.

- Prices are before tax.
- "Shipping to 84602" is what the store's own cart estimator showed for Provo, UT 84602. I emptied each guest cart
  afterward and went no further than that.
- Anything a listing doesn't state says **ask the seller**.
- The prices to beat are the request's, with McMaster for the cap and clamps.
  [`BOM.md`](BOM.md) (written in parallel, read 2026-12-28) now prices those at MRO Supply and adds toggle clamps.
  The finds below beat both.

## The short answer

- **Surplus pays off for the cap and the clamps.** Austin Surplus, a surplus dealer in Texas, sells 3 in end caps
  and 3 in single-pin clamps as "New-No Box" (new and unused, no factory packaging) for $2.53–6.18 each. One cap and
  two clamps come to $9.34, plus $12.58 UPS Ground to 84602: **$21.92 delivered against McMaster's $56.96.**
- **The spool is worth buying elsewhere new.** Dernord's 3 × 4 in spool is $19.99, plus $55.00 FedEx to 84602:
  **$74.99 delivered against Zoro's $129.99.** Dernord doesn't say whether its "Tube Length: 4"" is face to face, or
  give the wall. The stack has 17 mm to spare under the cap, so get both in writing first.
- **The cone, the over-pressure ring, the puck bar and the liner tube: buy new from the sources already chosen.**
  - Nothing cheaper turned up for the cone or the bar.
  - The ring saves under $15 anywhere else.
  - A 1 ft liner tube is $24.33 cheaper at Stainless Headers before shipping, which isn't shown. McMaster's rides
    in the box that carries the gaskets anyway.
- **Together that saves $90.04 delivered** (the baskets are at the end).
- **The main used market, eBay, turned the Pi away** on every search and item page, so I couldn't check it today.
  `BOM.md`'s eBay read on 2026-12-28 found a new 3 in × 100 mm spool at $31.31 with free shipping, the last one. I
  couldn't recheck it. Search links for a person are at the end.

## Where I couldn't look

| Site | What happened |
|---|---|
| eBay | The home page loaded. Every search page and every item page returned eBay's "Sorry, something went wrong on our end" page with a reference code, whether the search was typed into eBay's own search box or opened as a link. I stopped there. |
| Amazon | One search page loaded. The next showed a notice that continued access by an unauthorized AI agent violates Amazon's Conditions of Use. I stopped, and I haven't used anything from that page. |
| Zoro | "Access is temporarily restricted: we detected unusual activity from your device or network." I stopped. Zoro's spool price below is from the request. |
| Glacier Tanks | One category page loaded (its 316 spools). The site's search then showed a Cloudflare "Just a moment..." check. I stopped. |

## What I found

New unless marked. "Rating" is a seller or product rating shown on the page; none of these stores shows a seller
rating. All checked 2026-12-29.

### Cone (KF-50 to 3 in tri-clamp)

| Find | Price | Shipping to 84602 | Delivered | Condition | What the listing says |
|---|---:|---:|---:|---|---|
| [Ideal Vacuum P109688](https://www.idealvac.com/en-us/Conical-Adapter-KF-50-to-30-inTri-Clamp-Sanitary-Flange-Size-NW-50-to-30-in-304-Stainless-Steel/pp/P109688) (the current choice) | 156.77 | not shown before checkout | 156.77 + shipping | New | KF-50 (NW-50) to 3.0 in tri-clamp, conical, 304; 11 available. Its drawing gives 4.25 in (107.88 mm) face to face (`params_k.py`). |
| [Ideal Spectroscopy P109688](https://idealspectroscopy.com/Conical-Adapter-KF-50-to-30-inTri-Clamp-Sanitary/pp/P109688) (Ideal Vacuum's sister site) | 156.77 | not shown before checkout | 156.77 + shipping | New | The same part and the same 11 in stock. Search engines still show an older $144.77; the page doesn't. |

I also searched NW50, QF50, ISO-KF 50, "sanitary" and "tri-clover". No other one-piece KF-50 to 3 in tri-clamp part
turned up.

- [Ideal Vacuum's own list](https://www.idealvac.com/en-us/Tri-Clamp-to-KF-Adapters/pl/2-90-91-1628-1629) has
  KF-50 to 2.5 in conical ($137.99) and KF-50 to 2 in straight ($81.96), but nothing cheaper in 3 in.
- BVV's [KF x tri-clamp end-cap adapter](https://shopbvv.com/products/kf-flange-x-tri-clamp-end-cap-adapter) comes
  in KF-50 only for 1.5 and 2 in tri-clamp ($46, $52).
- [Lab Liquidators](https://store.labliquidators.com/search?q=KF50&type=product), a surplus dealer, had 32 KF-50
  listings (nipples, elbows, gate valves, blanks) and no tri-clamp adapter. Its one KF to tri-clamp part was KF-40 to
  4 in ($95), the wrong size at both ends.

### Spool (3 in tri-clamp, 4 in face to face)

| Find | Price | Shipping to 84602 | Delivered | Condition | Rating | What the listing says |
|---|---:|---:|---:|---|---|---|
| [Dernord DER2267](https://www.dernord.com/products/3-inch-tri-clamp-sanitary-spool-tube-ss-304-seamless-round-tubing), 3 in, "Tube Length: 4"" | 19.99 | 55.00 (FedEx, 5–8 days) | **74.99** | New (retail; no condition field) | 0 reviews | 304, seamless, polished inside and out; tube OD 3 in; ferrule OD 91 mm. Photos show "3" DERNORD MADE IN CHINA" on the tube. **Ask the seller:** is 4 in the face-to-face length, and what are the wall and bore? |
| [Zoro G8482857](https://www.zoro.com/zoro-select-straight-ss-clamp3-clamp3-spool-0300x400-7-4/i/G8482857/) (the current choice) | 129.99–136.99 (request) | blocked. Zoro's shipping FAQ, as search engines index it, says free at $75 or more for guests | about 130–137 | New | – | (blocked) |
| eBay, a 3 in × 100 mm spool, from [`BOM.md`](BOM.md) (read 2026-12-28, [listing](https://www.ebay.com/itm/306867828560)) | 31.31 | free (as read then) | 31.31 | New | – | Material and wall not stated; the last one. **Not rechecked**: eBay turned the Pi away today. |
| [BVV 3" spools](https://shopbvv.com/products/3-triclamp-spools) | 2 in $29, 6 in $39 | – | – | New | none | 304, 3A, ID 2.87 in, flange OD 3.579 in. **No 4 in length.** |
| [USA Lab 3" spool](https://www.usalab.com/3-tri-clamp-spool/) | $32.00–92.00 | – | – | New | – | 304, 3A; 6, 12, 18, 24 and 36 in. **No 4 in length.** |
| [GW Kent 3" spools](https://www.gwkent.com/catalogsearch/result/?q=3%22+spool) | – | – | – | New | – | 304, in 1, 3, 6, 10, 12, 18, 24, 36 and 48 in. **No 4 in length.** |
| [Glacier Tanks SS316 spools](https://www.glaciertanks.com/fittings/stainless-steel-316-fittings/tri-clamp-fittings/spools.html) | 3 × 6 in $66.11 | – | – | New | – | 316, 3A. **No 3 × 4 in in 316.** |
| [GVC Direct spool pieces](https://www.gvc.net/p/4193/304-ss-sanitary-tri-clamp-spool-pieces), 3 in | 164.48 + 3.61/ft | – | – | New | – | 304, No. 7 finish, cut to any length from 3 in; ships in 5–10 business days. Dearer than Zoro. |

Glacier Tanks also lists a 304 3 × 4 in spool (SP-G300-004) that search engines index at $45.04, with its length
given face to face. I couldn't open the page (see above), so it isn't in the table. It's worth a look by hand
before ordering from Dernord.

### End cap and clamps (3 in tri-clamp)

| Find | Price | Shipping to 84602 | Delivered | Condition | What the listing says |
|---|---:|---:|---:|---|---|
| [Austin Surplus 11P794](https://asisurplus.com/industry-std-11p794-sanitary-solid-end-cap-ss-304-3-clamp/) end cap | 2.90 | (with the clamps below) | | New-No Box | "Sanitary Solid End Cap; SS-304; 3" Clamp"; 6 in stock |
| [Austin Surplus 13MHHM300](https://asisurplus.com/mfg-13mhhm300-single-pin-heavy-duty-clamp-ss-size-3-yfqn/) single-pin clamp, × 2 | 3.22 each | (with the cap) | | New-No Box | "Single Pin Heavy Duty Clamp; SS; Size: 3""; 12 in stock. Grade not stated (ask the seller) |
| **Austin Surplus: the cap + 2 clamps** | **9.34** | **12.58** (UPS Ground; FedEx Ground 13.75) | **21.92** | New-No Box | Ships within one business day of payment; 30-day returns |
| Austin Surplus, other 3 in listings | caps: [5.00 for a lot of 5](https://asisurplus.com/cse-11p794-lot-5-solid-end-caps-ss-304-size-3/) (covers `BOM.md`'s bottom cap and lid, with spares), 6.18 (Tri-Clover 16AMP-3-304); clamps: 2.53, 3.72, 13.06 | – | – | New-No Box | One in stock each, except the $13.06 clamp (4). The search also lists clamps at 5.63, 10.02 (Steel & O'Brien 13MHHM-3) and 14.50, which I didn't open |
| [Craft Kettle 16AMP-G0300](https://craftkettle.com/products/3-0-in-end-cap-3a-304) end cap + 2 × [13MHHM-G0300-EB](https://craftkettle.com/products/3-0-in-single-hinge-heavy-duty-tri-clamp-304) clamps | 40.40 | 13.69 (USPS Ground Advantage) | 54.09 | New | 3A, 304; the clamp has an eye bolt; the cap's page links a dimension drawing |
| [Dernord DER020](https://www.dernord.com/products/stainless-steel-304-sanitary-fitting-heavy-duty-tri-clamp-ferrule-tc) clamp, 3 in | 13.99 | 55.00 for an order, the same as the spool alone | – | New | "304 single pin heavy duty clamp with cross hole wing nut" |
| McMaster 4322K224 + 2 × 4322K155 (the request's) | 56.96 | in the McMaster box | 56.96 + shared box | New | – |

Austin Surplus had no 3 in spool and no KF-50 parts. A search for the robot's toggle clamp (Dixon 13MHLA300,
`BOM.md` K5) found none; it offered the 4 in 13MHLA400 instead.

### Over-pressure ring, puck bar, liner tube

| Find | Price | Shipping to 84602 | Delivered | Condition | What the listing says |
|---|---:|---:|---:|---|---|
| [A&N 4000076](https://ancorp.com/product/4000076/) over-pressure ring (the current choice) | 13.25 | not shown before checkout | 13.25 + shipping | New | QF50-200-OPR, max 50 psig; 94 in stock. Nothing cheaper is worth chasing. |
| [Speedy Metals p-1872](https://www.speedymetals.com/p-1872-3-rd-304-stainless-steel-cold-finished-annealed.aspx) 3 in bar (the current choice) | 18.77/in (1.5 in = 28.16) | not shown before checkout | 28.16 + shipping | New | 304, cold finished, annealed |
| [Stainless Headers 2-3/4" tube](https://www.stainlessheaders.com/275-STAINLESS-STEEL-TUBING), 12 in | 28.55 | not shown before checkout ("standard rate" up to 3 ft; free over $299) | 28.55 + shipping | New | 304, 16 ga (0.065 in) wall, OD 2.75 in, ID 2.62 in, American made, sold by the foot. $24.33 under McMaster's $52.88 before shipping |

## Two that would change the design (not recommended now)

- **A two-piece cone.** BVV's KF-50 to 2 in adapter ($52.00) plus a
  [Dernord 3 × 2 in tri-clamp reducer](https://www.dernord.com/products/sanitary-concentric-reducer-tri-clamp-3-inch-x-2-inch)
  ($26.99, 304), a 2 in clamp and a new 2 in gasket comes to about $90 against $156.77. But:
  - it adds a clamped joint above the pot;
  - neither listing gives a length. The pair could be at most 112 mm long. The 107.88 mm cone leaves the upper 3 in
    clamp 29 mm clear of the cooling couplings' estimated envelope (`out/fit.md`), so a pair much under 80 mm would
    put that clamp into them;
  - no bore may narrow going down.

  Ideal Vacuum's own 2 in adapter ($81.96) leaves too little saving.
- **A welded-bottom pot from a surplus half nipple.**
  [Lab Liquidators' Israel A3 304L 818068](https://store.labliquidators.com/products/israel-a3-304l-818068-3-half-nipple-stainless-steel-tri-clover-fitting-4-long)
  is a 3 in tri-clamp ferrule on a plain 3 in tube, "4" Long", 304L, with the 3-A mark. It costs $39.99, plus $9.90
  standard shipping to 84602 (3–4 days) or $4.90 economy (5–8 days), so $44.89–49.89 delivered.
  - Condition: "Used, see photos". The photos show a clean tube and an unmarked ferrule face at that resolution;
    past use isn't stated (ask the seller).
  - A 304 disc welded on its plain end would make the pot in one piece, with no lower gasket, no lower clamp and no
    cap. The lower gasket is the cup's weak point for shot (`out/thermal/summary.md`).
  - It needs a weld and a leak check, and new drawings and robot steps, so it is an idea for later rather than a
    swap now.

## The two baskets, delivered

These baskets use the request's starting list (McMaster's cap and two wing-nut clamps). `BOM.md` has since moved
the cap and clamps to MRO Supply, as lines K3–K5: two caps (the bottom and the lid), one wing-nut clamp and two
toggles. Against those lines:

- Dernord saves the spool's $55.00.
- Austin Surplus's lot of five caps ($5.00) and one $3.22 clamp would replace K3 and K4 ($36.87). That saves about
  $16 if its shipping is near the $12.58 quoted for a cap and two clamps. I didn't quote that combination, and MRO's
  shipping isn't shown.

The cone, the McMaster box (liner tube, and the gaskets that are bought new either way), the A&N ring and the Speedy
Metals bar are the same four parcels in both baskets. None of those sites shows shipping before checkout, and
McMaster adds it to the invoice, so it cancels out of the comparison.

| | All new (the request's prices) | Cheapest sensible |
|---|---|---|
| Cone | Ideal Vacuum P109688, 156.77 | Ideal Vacuum P109688, 156.77 |
| Spool | Zoro G8482857, 129.99 (free shipping at $75 or more) | Dernord DER2267, 19.99 |
| End cap | McMaster 4322K224, 16.90 | Austin Surplus 11P794, 2.90 |
| Two hand clamps | McMaster 4322K155, 40.06 | Austin Surplus 13MHHM300 × 2, 6.44 |
| Over-pressure ring | A&N 4000076, 13.25 | A&N 4000076, 13.25 |
| Puck bar | Speedy Metals, 28.16 | Speedy Metals, 28.16 |
| Liner tube | McMaster 11116N864, 52.88 | McMaster 11116N864, 52.88 |
| Parts | 438.01 | 280.39 |
| Shipping seen | 0.00 (Zoro) | 67.58 (Dernord 55.00 FedEx; Austin Surplus 12.58 UPS Ground) |
| **Delivered, before the four shared parcels** | **438.01** | **347.97** |

- **Savings: $90.04.** The spool accounts for $55.00 of it, and the cap and clamps for $35.04.
- **Time:** Dernord quotes 5–8 days and Austin Surplus ships the next business day, so the cheap basket adds a few
  days, not a week.
- **Shipping still to add to both totals:** the four shared parcels (Ideal Vacuum, McMaster, A&N, Speedy Metals). I
  didn't see it on any page. My own guess, for small UPS Ground parcels, is $40–70 together.
- **If Dernord can't confirm the spool,** buy Zoro's and the saving is the $35.04 on the cap and clamps.
- **The puck and the liner** are needed only for the shot-tolerant setup. If one of BYU's shops has a 304 drop, that
  takes another $28.16 (bar) or $52.88 (tube) off either basket.

## Recommendation

**Buy the cap and the two hand clamps at Austin Surplus ($21.92 delivered). Buy the spool at Dernord ($74.99
delivered), once Dernord confirms in writing that:**

- the 4 in is face to face (101.6 mm, ±0.5 mm);
- the bore is 2.87 in (72.9 mm) or larger, so no ledge faces up at the upper joint;
- it's 304 all through.

If they won't, buy Zoro's. Buy the rest new as listed.

Before ordering, a person can check two leads in a normal browser:

- Glacier's SP-G300-004 ($45.04 as indexed, length stated face to face);
- the eBay spool in `BOM.md` ($31.31 delivered on 2026-12-28).

Either beats Dernord's $74.99 if it's still there and confirmed. Measure the spool when it arrives, before it goes
on the cone.

## Before buying anything used (for the eBay check)

- **Sealing faces.** On a tri-clamp ferrule, reject any dent or nick in the gasket groove or across the flat land, and
  any ferrule that rocks on a flat plate. On the KF-50 face, reject a radial scratch through the O-ring's track;
  light circular marks are fine.
- **Size.** A 3 in ferrule is 3.579 in (90.9 mm) across. The spool must be 4.00 in face to face, with a bore of
  2.87 in or larger. The cone must be 108 mm face to face, at most 112, with its bore narrowing only at the KF end.
- **Past use.** Ask what it carried. Oil cleans off with work. Avoid chemical pitting, and residue from powders or
  other process material: this cup collects powder that will be analyzed and printed. Clean with an alkaline
  detergent in an ultrasonic bath, rinse, wipe with IPA, dry, and look down the bore with a light. Reject pitting,
  heat tint, cracked welds or rust.
- **Buy new:** gaskets, O-rings and the centering ring.
- **Buy new instead** if the used part saves under about $15 delivered or adds more than a week.

### eBay searches for a person to run

US sellers, sorted by price plus shipping. Set "Ship to" to 84602 in eBay's header first.

- [KF50 to 3" tri-clamp](https://www.ebay.com/sch/i.html?_nkw=KF50+3%22+tri+clamp&LH_PrefLoc=1&_sop=15),
  [NW50 tri-clover 3"](https://www.ebay.com/sch/i.html?_nkw=NW50+tri+clover+3%22&LH_PrefLoc=1&_sop=15)
- [3" tri-clamp spool 4"](https://www.ebay.com/sch/i.html?_nkw=3%22+tri+clamp+spool+4%22&LH_PrefLoc=1&_sop=15)
- [3" tri-clamp end cap 304](https://www.ebay.com/sch/i.html?_nkw=3%22+tri+clamp+end+cap+304&LH_PrefLoc=1&_sop=15)
- [3" tri-clamp single pin clamp](https://www.ebay.com/sch/i.html?_nkw=3%22+tri+clamp+single+pin+clamp&LH_PrefLoc=1&_sop=15)
- [KF50 overpressure ring](https://www.ebay.com/sch/i.html?_nkw=KF50+overpressure+ring&LH_PrefLoc=1&_sop=15)
- [3" 304 round bar](https://www.ebay.com/sch/i.html?_nkw=3%22+304+stainless+round+bar&LH_PrefLoc=1&_sop=15),
  [2.75" x .065 304 tube](https://www.ebay.com/sch/i.html?_nkw=2.75%22+304+stainless+tube+.065&LH_PrefLoc=1&_sop=15)

Austin Surplus says the same stock is on its eBay store, for international orders.
