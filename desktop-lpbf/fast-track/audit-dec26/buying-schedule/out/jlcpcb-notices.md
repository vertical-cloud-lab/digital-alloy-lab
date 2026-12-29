# JLCPCB's notices that bear on the round 6 order (read Dec 29, 2026, about 00:48 UTC)

Read from the runner with the fetch tool, which returns the page's text through a small model: the quoted lines
are as it extracted them. The news list is `https://jlcpcb.com/news` (page 1 of 9).

| date on the page | title | address |
|---|---|---|
| Dec 24, 2026 | Notice on the Suspension of Epoxy Filled & Capped Service for 2-Layer and 4-Layer PCBs | `jlcpcb.com/news/poxy-filled-capped-service-suspension-2026` |
| Dec 22, 2026 | 2026 Christmas and 2027 New Year Holiday Notice | `jlcpcb.com/news/christmas-2026-new-year-2027-holiday-notice` |
| Dec 18, 2026 | Notice on Lead Time Adjustments for Multilayer and HDI PCB Orders | `jlcpcb.com/news/multilayer-hdi-pcb-lead-time-delay` |
| Jan 27, 2026 | Service Availability during the Annual Spring Festival (the 2026 holiday) | `jlcpcb.com/news/service-availability-during-the-annual-spring-festival` |

No notice for the 2027 Spring Festival was on the first news page.

## Dec 18, 2026: lead times

- "Due to current production schedule adjustments, the lead times for certain PCB orders have been extended."
- "4-32 Layer Multilayer PCB Bulk Orders: The standard lead time (without expedited service) will be extended by
  2 additional days."
- "HDI PCB Bulk Orders: The standard lead time (without expedited service) will be extended by 3 additional days."
- "These adjustments apply only to standard, non-expedited bulk orders." "Expedited orders are not affected by
  this notice."
- It gives no start or end date, and does not say what counts as a bulk order.

## Dec 24, 2026: filled vias

- "Due to current capacity constraints, the Epoxy Filled & Capped service is temporarily unavailable for 2-layer
  and 4-layer PCBs until further notice."
- "If your design includes via-in-pad, you may choose the Copper Paste Filled & Capped service for 4-layer PCBs
  as an alternative to help ensure good soldering quality."

## Dec 22, 2026: Christmas and New Year

- "PCB, SMT, and Stencil production lines will operate as usual."
- "Our online ordering system and customer support will remain available as usual throughout the holiday period."
- "Due to the holidays, logistics services may be affected." The schedule that follows is an image and was not
  read.

## Jan 27, 2026: the 2026 Spring Festival (New Year's Day was Feb 17, 2026)

- "our factory production line will be on holiday from February 16 to February 19." "Production will resume on
  February 20."
- "Build times may be extended by around 2 days during the Spring Festival holiday."
- JLCPCB In-stock Parts: "No impact on order processing." JLCPCB Pre-order Parts and Global Sourcing Parts:
  "Unavailable from February 15 to February 23."
- After-sales service: "February 16 to February 19: Service unavailable".
- "Orders scheduled for production from February 2 to February 23 cannot be combined with orders scheduled for
  production after the holiday."

## What the audit takes from them

- New Year's Day 2027 is Feb 6. By analogy with 2026 (an assumption until the 2027 notice is posted): the lines
  stop about Feb 5 to 8, builds near those days run about 2 days longer, and parts on pre-order are unavailable
  from about Feb 4 to 12.
- Until the independent review's corrections on Dec 29 (after the fourth pass) the schedule model used the
  2025 holiday's longer dates (Jan 23 to Feb 4, 2025, which
  would be Jan 31 to Feb 12 in 2027) for everything. The 2026 notice is newer and shorter, and the model now
  follows it.
- `out/vendor-reads-c.csv` item 19 (a helper's read of the news list on Dec 28) has the dates of the two newest
  notices one item off: it gives Dec 24 for the holiday notice and Dec 22 for the lead-time notice, and misses
  the via notice. The list above is the audit's own read.
