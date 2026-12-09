# Draft: question to BYU's funding office about the laser (decisions.md item 3)

**Status: draft only, written 2026-12-09. Not sent.** Sterling (or whoever he names) fills in the account and sends it from
a BYU address. It answers [`decisions.md`](../decisions.md) item 3, which gates item 2 (a used laser) and the fast track's
FT-1 (item 1). Nothing has been bought or ordered.

---

**To:** BYU's sponsored-research or funding office (the office that approves purchases on the account below)

**Subject:** Is a PRC-made laser, or a used laser, allowable on [account / award number]?

Hello,

Our lab is building a small laser powder-bed fusion (metal 3D printing) research machine, and we need to buy its laser
before we commit to a design. We'd like to know what the funds allow before we choose between three ways to buy it:

1. **A new laser made in the People's Republic of China** (for example a Raycus RFL-C500 or MAX MFSC-500 single-mode fiber
   laser, from a US reseller). The laser has its own firmware and is driven by our machine's controller. It would not be
   connected to the internet.
2. **A used laser made by a US company** (a used IPG Photonics YLR-400 single-mode fiber laser, about $2,000, listed by a US
   seller on eBay with a 30-day return). We would test it inside the return window and return it if it fails.
3. **A new laser from a US company** (IPG quoted a new 500 W unit in November 2026, with a 10-12 week lead time).

Our questions:

1. Is option 1 allowable on [account / award]? Does any sponsor term, award condition or BYU policy restrict equipment made
   in, or bought from a company based in, the PRC? (We are aware that DOE's Transparency of Foreign Connections form asks
   about "coded equipment where the source code is written in a foreign country of risk"; does anything like that apply to
   this account?)
2. Is option 2 allowable: buying used equipment from a private seller or an eBay store, on a purchase order or a P-card?
   Does a used item need a written price justification, a minimum warranty, or a seller who can invoice BYU?
3. If option 2 is allowed, can the 30-day return be used if the laser fails our acceptance test, and how should the return be
   handled on the purchase?
4. Is there a dollar limit above which any of these needs extra approval or a quote comparison?

Thank you,
[name, lab, contact]

---

**Background for the sender (not part of the message):**
- The machine's laser is BOM line L1 ([`bom.csv`](../bom.csv)); the used listings are in
  [`cost-scenarios.md`](../cost-scenarios.md) §1 and [`sourcing/`](../sourcing/README.md); IPG's quote is in
  [`quotes/`](../quotes/ipg-ylr-500-u3-sm-ac.md).
- The blank DOE disclosure form the question cites is in this repo:
  [`foreign-connections/`](../../foreign-connections/DOE%20Transparency%20of%20Foreign%20Connections%20Disclosures%20and%20Certification.md),
  item 14.
- A used US laser meets the design's spec and costs less than a new PRC one, so the PRC question matters only if used
  equipment is not allowed ([`decisions.md`](../decisions.md) item 3).
