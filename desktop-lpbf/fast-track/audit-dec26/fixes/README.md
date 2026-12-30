# FT-1 audits of Dec 26 (issues 660 to 667): the fixes

The eight audits of FT-1 each ended "ready after named changes". This folder is where those changes are made:
one corrected order list for Mon Jan 4, one measuring sheet for the parts that have arrived, the first shop part's
folder, the design fixes that need no measurement or decision, and one page of decisions for Sterling.

Started Dec 29, 2026, 20:33 UTC. State at the end of the run (Dec 30, about 02:00 UTC):

| piece | file | state |
|---|---|---|
| the Jan 4 order list, by vendor, read live | [`../../shop/out/jan4-carts.md`](../../shop/out/jan4-carts.md) | ready to fill carts; 349 lines to buy now, about $19,300 |
| the $35,000 cap and a menu of cuts | [`../../shop/out/jan4-cap.md`](../../shop/out/jan4-cap.md) | over by $5,000 to $6,500 all in; the recommended cuts leave it $1,700 to $3,400 over; decision 1 |
| the measuring sheet | [`measuring-sheet.md`](measuring-sheet.md) ([PDF](measuring-sheet.pdf)) | ready; one page |
| MK-22b, the first shop part, redrawn on Sterling's follow-up | [`../../shop/mk-22b/`](../../shop/mk-22b/README.md) | drawing, STEP, setups, collar and torque (corrected Dec 30 after an [independent check](../../shop/mk-22b/independent-check.md)); two blanks open; Michael Keyes's look-over before cutting |
| what 117 EB can cut next, in order | [`../../shop/cut-order.md`](../../shop/cut-order.md) | ready |
| design fixes | [`fixes.md`](fixes.md), [`patches/`](patches/README.md) | the ones that need no measurement or decision are done; the rest are listed there |
| is every audit must-fix accounted for? | [`coverage-check.md`](coverage-check.md) | an independent check on Dec 30 found 15 of 131 items on no list and 16 partly covered; each now has its place (order list, section 4, the measuring sheet or the messages) |
| decisions for Sterling | [`decisions.md`](decisions.md) ([PDF](decisions.pdf)) | 20 rows, five of them asked for; row 20 came out of checking C-38 against PR 510 |
| draft messages (Facilities, EHS, Laser Safety Officer) | [`messages.md`](messages.md) | drafts; Sterling sends them |
| what the every-step video needs for v2.2 | [`../../video/every-step/v2.2-changes.md`](../../video/every-step/v2.2-changes.md) | change list; the render is its own run |

The audit reports themselves are on the branches `claude/audit-ft1-dec26-*`, under
`desktop-lpbf/fast-track/audit-dec26/<area>/`.
