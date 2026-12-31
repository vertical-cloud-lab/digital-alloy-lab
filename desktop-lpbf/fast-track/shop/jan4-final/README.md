# The corrected Jan 4 order list: how it is built

`shop/jan4_final.py` builds the list. Nothing is edited by hand in `shop/out/`.

| step | file | what it is |
|---|---|---|
| 1 | `shop/out/jan4.csv` | the list as committed on PR 294 (414 lines), never edited; a line's id is `L` + its line number in that file |
| 2 | `in/audit8-changes.csv`, `in/audit8-line-check.csv` | audit 8's change file and its page reads of Dec 28 and 29, copied unchanged from `claude/audit-ft1-dec26-buying-schedule` |
| 3 | `ops.csv` | every change after audit 8, one a row, applied in order: the drops and holds Sterling asked for, the order changes from audits 1 to 7, the open PRs' rows, the round 6 board's parts, swaps for parts out of stock, and Sterling's Dec 30 choices on decisions 1, 2, 3, 6, 8, 11 and 14 (rows 406 to 451). Each row names its source |
| 4 | `reads/*.csv` | today's reads of price, stock and lead: `dk-mouser.csv` (Digi-Key's and Mouser's APIs), `pages.csv` (AutomationDirect's products API and sellers' pages), `rig.csv` (sellers that only answer a browser, read through the lab's rig), `dec30-small.csv` (six small lines read from the sellers' own pages on Dec 30, two of them through the rig; lines whose pages refused both got a note in `ops.csv` instead, rows 186 to 194, and the heater plate's probe moved to its in-stock equal, row 193), and the Dec 30 re-check's `dec30-lead.csv` and `dec30-picks-a.csv` to `-c.csv`. Reads are applied oldest first by `read_utc`, so the newest read of a line's part wins. A read of a part the line no longer names is skipped, and the builder prints each one |
| 5 | `cap.json` | the cap check's inputs: what is paid, the shipping, tax and tariff model, the menu of cuts |

Outputs, all in `shop/out/`:

- `jan4-carts.md`: **the page to order from**, one section a vendor: part number, link, quantity, rounded price, order-by date and what the line holds up. `jan4-carts.csv` is the same as a table.
- `jan4-cap.md`: the list against the $35,000 cap with shipping, tax and tariffs, and the menu of cuts.
- `jan4-final.csv`: every line with its status, its reads and the changes made to it.

Statuses: **BUY** (in a cart), **HOLD** (needed, waits on a measurement, a drawing or a decision named in
`waits_on`), **PICK** (needed, but no orderable part is named yet; its price is an estimate), **ONLY IF**
(conditional; in no total unless `cap.json` says so), **DROP** and **STOCK** (from PSC stock, no cost).

To change the list, add a row to `ops.csv` and run `python3 shop/jan4_final.py`. To re-read prices and stock:
`python3 shop/jan4-final/reads/read_dk_mouser.py` (needs the distributors' API keys) and
`python3 shop/jan4-final/reads/read_pages.py`, then run the builder again.
