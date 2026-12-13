# Argon prices for a BYU (Provo, Utah) lab: what public sources say

> Curated from the step 4 search for issue 426. The bracketed ids are rows in [`../argon_prices.csv`](../argon_prices.csv), each with its URL, read time, page date and a verbatim snippet.

Read 2026-12-12, 23:00-23:13 UTC. Every number below is a row in `argon_prices.csv` (its id is in brackets), with the URL, the read time, the page date and a verbatim snippet. Read times are approximate, to within about 2 minutes.

**Conversions used.** 1 cu ft = 0.0283168 std m3, at the US gas industry's own reference conditions. Gas contents come from Airgas's product pages: size 300 holds 336 cu ft (9.51 m3) [UT-07]; size 200 holds 250 cu ft (7.08 m3) [UT-11]; a 180 L, 230 psi liquid cylinder holds 4,884 cu ft (138.3 m3) [UT-10]. One liter of liquid argon gives 0.842 std m3 of gas, from Stoody's figure of 112.5 cu ft per gallon [NAT-ST-04].

## 1. Size-300 cylinders (refill or exchange, and rental) in Utah

- **No public Utah price for a size-300 cylinder was found.**
  - Airgas shows a price only after you enter a ZIP code or log in, which I did not do [UT-07, UT-08].
  - Norco's industrial site blocks automated reads (HTTP 453), and its storefront shows no gas prices [UT-06].
  - I found no published prices from Matheson or Linde in Salt Lake City, though I did not check their sites page by page.
- **The best Utah number is the University of Utah's.** Its Physics stockroom form, supplied by Airgas, lists:
  - argon, size 200, industrial grade: **$71.07** per cylinder, or **$10.04/std m3** [UT-01];
  - argon UHP 99.999%, size 200: **$104.63**, or **$14.78/std m3** [UT-02].

  These are gas-only prices.
- **Rental in Utah (U of U General Stores, June 2025 billing report):**
  - high-pressure argon cylinders are most often **$6.48 per cylinder per month** (range $3.84-$8.88) [UT-04];
  - liquid argon cylinders are **$50.40 per month** [UT-05].

  The report doesn't print the rate basis, so I read each report as one month.
- **Stoody, the repo's current low, is in San Diego, not Utah.** Its "Refill Only AR-330CF $109.99" is for a cylinder you own, holding 300-350 cu ft, which comes to $11.10-$12.95/m3 ($11.77 at 330 cu ft). Its argon is printed as 99.985% industrial grade [NAT-ST-01]. Stoody's UHP refill is $359.20, or $36-$42/m3 [NAT-ST-02].

## 2. Liquid argon (dewars and liquid cylinders) and microbulk

- **No Utah price for liquid argon was found.** U of U does keep liquid argon cylinders on site; their $50.40/month demurrage is the row above [UT-05].
- **A warning sign for Utah delivery costs (one data point):** U of U's Airgas 180 L liquid nitrogen costs $261.75 [UT-03]. The same item is $61.20 on the University of Maryland's Airgas list [NAT-UMD-06].
- **E&I's national contract with Airgas (CR001268, 2024-2029), industrial liquid argon:**
  - 180 L cylinder: **$598.41 at Tier 1, $688.17 at Tier 2**, or $4.33/$4.98 per std m3. Rental is $2.50/$3.13 per day [NAT-EI-07, NAT-EI-08].
  - 230 L cylinder: $780.51/$897.59 [NAT-EI-09, NAT-EI-10].
  - UHP liquid, 180 L: $1,007.80 at Tier 2, or $7.29/m3 [NAT-EI-11].
- **Other liquid argon prices:**

| Source | Price | Per std m3 | Rental |
|---|---|---|---|
| UMD, Airgas, 230 L UHP [NAT-UMD-05] | $393.43 | $2.29 | $0 |
| Oklahoma State, Airgas, 180 L [NAT-OSU-04] | $387.00 | $2.80 | not stated |
| Washington, Airgas, 2025 [NAT-WA-03] | $261 per 4,320 cu ft | $2.13 | $35.26/month |
| Washington, Linde, 2025 [NAT-WA-07] | $462 per 4,320 cu ft | $3.78 | $37.50/month |
| Arizona, 2017 [NAT-AZ-03] | $1.90 per liter | $2.26 | not stated |

- **Other dewar rental rates:** ASU charges $19.00 per month [NAT-ASU-01]. Matheson bid $1.40 per day in Nebraska in 2024 [NAT-NE-02].
- **Microbulk:** $0.068-$0.071 per cu ft in Washington in 2025, or $2.40-$2.49/m3 [NAT-WA-04, NAT-WA-08]. Airgas's bulk argon was $5.85 per 100 cu ft in Nebraska in 2024, or $2.07/m3 [NAT-NE-01]. Tank rental for these is not on the same lines.

## 3. BYU's contract and supplier

- **No public BYU gas contract, price list or named gas vendor was found.**
- BYU Chemistry's Chem Stores stocks compressed gases and liquid nitrogen. For specialty gases it doesn't stock, it adds a special-order fee of "$20/order or 20% gas cost (whichever sum is least)" [BYU-01].
- BYU Purchasing & Travel files "Lab Gasses" under commodity category SS, which is handled by a buyer. The live page returned 403, so I read the archived copy from 2026-08-16 [BYU-02].
- **Is BYU an E&I member, and so on the Airgas national contract?** Not verified.
- **Utah's state cooperative contract for gases:** not verified. The contract directory is a JavaScript-only portal, and searches found no statewide gas contract [UT-09].
- **For comparison, the University of Utah uses Airgas** [UT-01].

## 4. National cross-checks for the size-300 cylinder

| Source | Grade | Price per cylinder | Per std m3 | Rental and fees |
|---|---|---|---|---|
| E&I/Airgas, national, 2024 [NAT-EI-01/02] | industrial | $69.92 (T1), $80.41 (T2) | $7.35, $8.45 | $0.45 or $0.56/day; hazmat $25 or $45 and delivery $50 or $65 per delivery |
| E&I/Airgas [NAT-EI-03/04] | UHP 5.0 | $137.52, $158.15 | $14.45, $16.62 | $0.50 or $0.63/day |
| Penn State (Praxair), 2025 [NAT-PSU-01/02] | 99.997% / 99.999% | $67.71 (333 cu ft), $162.65 (278 cu ft) | $7.18, $20.66 | $0.25/day (first year) |
| UMD/Airgas, 2024 [NAT-UMD-01/02] | industrial / UHP | $39.99, $115.00 | $4.20, $12.09 | $2.60/month; hazmat and delivery $0 |
| Washington state, Airgas / Linde, 2025 [NAT-WA-01/05] | industrial | $17.08, $39.77 | $1.78, $4.14 | $2.87 or $4.25/month |
| Oklahoma State / Airgas, ~2020 [NAT-OSU-01/03] | industrial / UHP | $25.80, $96.00 | $2.71, $10.09 | one-time cylinder fee $13.83 |

The E&I list labels Tier 1 (T1) "Airgas(>$150K)" and Tier 2 (T2) "Airgas(<$150K)"; I read these as the institution's yearly spend with Airgas, which the list does not spell out.

Gas-only prices on large state contracts are far below the other lists. The E&I prices are the closest public match to a university account.

## 5. Recommended $/std m3 for a BYU lab using cylinders

| Case | $/std m3 | How it was derived |
|---|---|---|
| **Low** | **10** | U of U's Airgas price for industrial argon in Utah, gas only: $71.07 / 7.08 m3 = $10.04 [UT-01]. E&I Tier 2 size 300 with 30 days' rental and self pickup gives about the same: ($80.41 + 30 × $0.56) / 9.51 m3 = $10.22 [NAT-EI-02]. |
| **Typical** | **16** | E&I Tier 2 industrial size 300, plus 30 days' rental, plus delivery and hazmat ($65 + $45) shared by two cylinders: ($80.41 + $16.80 + $55) / 9.51 = $16.00 [NAT-EI-02]. Cross-check: U of U's UHP size 200 plus $6.48 demurrage, ($104.63 + $6.48) / 7.08 = $15.70 [UT-02, UT-04]. |
| **High** | **30** | E&I Tier 2 UHP size 300, plus 30 days' rental, plus delivery and hazmat for a single cylinder: ($158.15 + $18.90 + $110) / 9.51 = $30.17 [NAT-EI-04]. Stoody's UHP refill, at $36-$42, sits above this but is San Diego mail-order [NAT-ST-02]. |

What this means for the repo:

- **The guessed high of $32 is close to the sourced $30.**
- **The low of $11.8 holds roughly**, but it should cite a Utah source (U of U, $10/m3) rather than Stoody.
- **Liquid argon would cost about $5-6.5/std m3 delivered**, if the lab empties about one 180 L cylinder a month. That figure is E&I Tier 1/Tier 2 with one month's rental and one delivery: $748.41 or $892.07 over 138.3 m3 [NAT-EI-07, NAT-EI-08]. It is worth it only at that usage, because a liquid cylinder vents when idle; that loss is not included here.

## Not verified, or not reached

- Norco's prices and lease terms. The site is blocked, and no prices are public.
- Airgas retail prices for Provo, Orem and Salt Lake City, which need a ZIP code or login.
- Matheson and Linde in Salt Lake City.
- Utah State University, Utah Valley University and Snow College gas bids, and the Utah state contract.

The web-search budget for this session ran out partway through. Further searches (Utah state contract number, USU/UVU stockrooms, BYU's E&I membership) need a follow-up session. Never fetched or verified, so not used: a search-result summary of a Utah forum post about a fill and tank price, and older lease figures from forums or county bids.
