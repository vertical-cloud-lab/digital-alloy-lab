# FT-1 audits of Dec 26 (issues 660 to 667): the fixes

The eight audits of FT-1 each ended "ready after named changes". This folder is where those changes are made:
one corrected order list for Mon Jan 4, one measuring sheet for the parts that have arrived, the first shop part's
folder, the design fixes that need no measurement or decision, and one page of decisions for Sterling.

Started Dec 29, 2026, 20:33 UTC. Re-checked Dec 30 from the sources by a second run ([`../recheck/`](../recheck/)); the table is as of Dec 30, about 20:30 UTC:

| piece | file | state |
|---|---|---|
| the Jan 4 order list, by vendor, read live | [`../../shop/out/jan4-carts.md`](../../shop/out/jan4-carts.md) | Dec 31: 378 lines to buy now, about $20,810, in 56 carts. On Dec 30 the re-check merged 203 rows from the eight audits, a fit check and parts named for the PICK lines (4 left) ([`cap-recheck.md`](../recheck/cap-recheck.md)). The scan board is off the carts: submitted to JLCPCB Dec 29, on hold until it's paid |
| the $35,000 cap and a menu of cuts | [`../../shop/out/jan4-cap.md`](../../shop/out/jan4-cap.md) | Jan 1: $42,349 to $43,638 all in; with the recommended cuts and supplies outside the cap, $1,747 to $3,186 over, past the $1,060 to $2,580 Sterling accepted on Dec 30 (decision 1; a lab bench, decision 3). His Dec 31 choices (decisions 4, 18 and 21) added $424 |
| the measuring sheet | [`measuring-sheet.md`](measuring-sheet.md) ([PDF](measuring-sheet.pdf)) | ready; one page |
| MK-22b, the first shop part, redrawn on Sterling's follow-up | [`../../shop/mk-22b/`](../../shop/mk-22b/README.md) | drawing, STEP, setups, collar and torque, re-derived Dec 30 by hand and with a model of its own: set 1.00 N·m, never over 1.25 ([`recheck-dec30-torque.md`](../../shop/mk-22b/recheck-dec30-torque.md)); ready for Michael Keyes to look over, not to cut past setup A until rows L8 and H1 are measured and the bore's finishing tool is chosen |
| what 117 EB can cut next, in order | [`../../shop/cut-order.md`](../../shop/cut-order.md) | ready |
| design fixes | [`fixes.md`](fixes.md), [`patches/`](patches/README.md) | the ones that need no measurement or decision are done; the rest are listed there |
| is every audit must-fix accounted for? | [`coverage-check.md`](coverage-check.md) | an independent check on Dec 30 found 15 of 131 items on no list and 16 partly covered; each now has its place (order list, section 4, the measuring sheet or the messages) |
| decisions for Sterling | [`decisions.md`](decisions.md) ([PDF](decisions.pdf)) | 22 rows, five of them asked for; rows 21 (the window) and 22 added Dec 30 |
| what's still open, in the order it would delay the first print, and three ready-to-post requests | [`open-items.md`](open-items.md), [`requests/`](requests/README.md) | not posted or started |
| draft messages (Facilities, EHS, Laser Safety Officer) | [`messages.md`](messages.md) | drafts; Sterling sends them |
| what the every-step video needs for v2.2 | [`../../video/every-step/v2.2-changes.md`](../../video/every-step/v2.2-changes.md) | change list (320 of 894 beats); the render is its own run |

The audit reports themselves are on the branches `claude/audit-ft1-dec26-*`, under
`desktop-lpbf/fast-track/audit-dec26/<area>/`.
