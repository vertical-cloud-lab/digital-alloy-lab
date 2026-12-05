# Atomizer inventory

The atomizer's consumables, spares and feedstock are kept in MongoDB, in the same way as byu-vcl's
lab supplies list ([byu-vcl PR 502](https://github.com/vertical-cloud-lab/byu-vcl/pull/502)).
Runs, deliveries and counts get reported in many issues and PRs. A file that each thread edits on
its own branch would keep colliding, and a spreadsheet can't tell which run used what. In the
database, each item is one document that any thread can change without a branch or a merge. Every
change is logged with who reported it, which run it was for, and a link to the comment
([#309](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/309)).

**To see or change the inventory, ask `@claude` in any issue or PR.** For example: "what's left
for copper runs?", "10 W plates arrived", "changed the back filter", or a run comment that ends in
a `Used:` line. Claude runs [`inventory.py`](inventory.py) and posts the result. Don't edit a file
or open a PR to change a number.

## Logging a run: the `Used:` line

End each run's log entry ([SOP, Run Log](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/863a73d/SOP/atomizer-sop.md#run-log),
posted in [#159](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/159)) with one
line saying what the run used up, and tag `@claude` in the same comment:

> Used: copper kit, 816.3 g 630 bronze. Back: 120 g of crucible leftovers to the bronze jar.
> Retired: the Cu crucible (cracked).

Claude logs it as one batch for that run, replies with what's left of each item, and asks about
any part it can't match to exactly one item. "Used: nothing new" is a valid line. If a run comment
has no `Used:` line, Claude asks what the run used instead of guessing.

- **Kits** keep the line short. A kit is the parts one kind of run always uses up, and they're
  defined in [`kits.json`](kits.json). Only the `copper` kit exists so far: a new hBN nozzle and a
  new W-coated carbon-fibre plate, per the SOP. The charge changes every run, so give it in grams.
  The Al runs don't have a fixed set yet; once the SOP says what they use, add an `al` kit.
- **Leftovers:** un-atomized metal is feedstock. Log the full charge as used, then log what goes
  back to the jar.
- **Repairs and swaps** outside a run go in a comment the same way: "changed the back filter",
  "the Cu crucible cracked".
- **Counts:** count everything, including what's in the machine, and post the numbers. Each count
  is logged with its difference from what the log expected, which shows which items people forget
  to log. A few items at the end of each run week keeps the totals honest.

## What the numbers mean

| Column | Field | Meaning |
| --- | --- | --- |
| Count | `qty` | Everything counted, including any in use |
| In use | `in_use` | Installed, open, holding powder, or kept for one alloy (the copper set's crucible) |
| Spare | `qty - in_use` | What the next run can take |

`use` takes from the spares, and `use --in-use` takes from the ones in service (a crucible that
cracked, an empty BN can). `install` moves spares into service without using them up, `receive`
adds, and `count` records a hand count. `qty` changes only through these four commands, so the log
always adds up to the current numbers, and `check` proves it. `set` changes everything else:
name, unit, location, reorder point, aliases and notes.

## Commands

```bash
pip install pymongo     # @claude runs need MONGODB_URI, and MONGODB_DATABASE or INVENTORY_DB
python atomizer-inventory/inventory.py show                       # everything, plates first
python atomizer-inventory/inventory.py show --match tungsten      # search ids, names and aliases
python atomizer-inventory/inventory.py show plate-cf-w            # every field and note of one item
python atomizer-inventory/inventory.py show --low                 # spares at or below reorder_at
python atomizer-inventory/inventory.py kits                       # runs left for each kit
python atomizer-inventory/inventory.py use --kit copper stock-630-bronze=816.3 --run 2026-12-05 \
    --by gage-erickson --source <URL of the run comment>
python atomizer-inventory/inventory.py receive stock-630-bronze=120 --run 2026-12-05 --note "Crucible leftovers" --by ... --source ...
python atomizer-inventory/inventory.py use crucible-graphite=1 --in-use --note "Cu crucible cracked" --by ... --source ...
python atomizer-inventory/inventory.py count plate-cf-w=3 nozzle-hbn=31 --by ... --source ...
python atomizer-inventory/inventory.py set plate-cf-w reorder_at=2 "location=Cabinet, shelf 2" --by ... --source ...
python atomizer-inventory/inventory.py undo <batch id>             # reverse a use, receive or install
python atomizer-inventory/inventory.py log [ITEM] [--run 2026-12-05]
python atomizer-inventory/inventory.py check                      # the log adds up to every count
python atomizer-inventory/inventory.py show --format csv > atomizer-inventory.csv   # for the sheet
```

Every write needs `--by`, the GitHub login of the person who reported it (not the bot's), and
`--source`, the URL of their comment. Each command prints a markdown table with a batch id, and
`undo <batch>` reverses the whole batch. A wrong count is fixed by counting again. Several
threads can write at once: each change re-reads the item and retries if someone else changed it
first, and a command that can't apply all of its changes applies none of them.

Tests: `pip install pymongo mongomock pytest && pytest atomizer-inventory`. They run against an
in-memory database, so they need no server.

## Where it lives

| | |
| --- | --- |
| Items | `atomizer-inventory`: one document per item, keyed by a short id such as `plate-cf-w`, in the database named by `MONGODB_DATABASE` (default `digital-alloy-lab`) |
| History | `atomizer-inventory-log`: one document per change, with the numbers before and after, the run, the time, who reported it and a link to where |
| Tool | [`inventory.py`](inventory.py) |
| Kits | [`kits.json`](kits.json): change it with the SOP |
| First items | [`seed-2026-12-04.json`](seed-2026-12-04.json): the 119 rows of the inventory sheet's Atomizer Inventory tab, as counted on 2026-12-04 ([#309](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/309#issuecomment-7424032921)). It only records where the inventory started, so don't edit it to change a number |

When the seed was made from the sheet:

- Text quantities became numbers ("~24 left" → 24 gloves, "1156 grams" → 1,156 g, a 6 ft rod of
  3/4 in copper → 72 in). Each item keeps the sheet's text in its notes.
- `in_use` was read from the sheet's notes ("1 in use since Sept 29", "3 hold 630 Bronze…").
- Obvious typos were fixed, and the sheet's exact name was kept as the first alias.
- Plates, nozzles and feedstock got aliases from this repo's threads ("W plate", "Mo-dipped CF",
  "NAB"), so a `Used:` line can be matched to an item.
- The sheet's Location column was empty, so `location` is empty everywhere, and no reorder points
  are set yet.

## The sheet

The inventory sheet (linked in #309) keeps its photos, and its Tool Chest and Order Verification
tabs, which belong with byu-vcl's lab supplies list rather than here. Its Atomizer Inventory
quantities stop being kept up to date once the database is live. `show --format csv` prints the
current numbers to paste into a tab, joined to the photos by id.

## Setup

Until all of these are done, `inventory.py` can't reach the database from an `@claude` run:

1. **A database user for this repo.** In Atlas (project `byu-vcl`, cluster `alloy`, the same
   cluster as byu-vcl's supplies list), add a user whose only privilege is `readWrite` on the
   `digital-alloy-lab` database. byu-vcl's user can write only to `digital-wetlab`.
   A quicker option is to reuse byu-vcl's secrets, which puts the inventory in `digital-wetlab`.
   The cost is that this repo's runs could then write to byu-vcl's sensor data and supplies list.
2. **Two repo secrets:** `MONGODB_URI`, the user's `mongodb+srv://` string with the password
   filled in, and `MONGODB_DATABASE` (`digital-alloy-lab`).
3. **Pass them to `@claude` runs.** Add them to the job `env:` in `.github/workflows/claude.yml`.
   The Claude app can't edit workflow files, so a person has to do this:
   ```yaml
         # MongoDB Atlas: the atomizer inventory (atomizer-inventory/README.md).
         MONGODB_URI: ${{ secrets.MONGODB_URI }}
         MONGODB_DATABASE: ${{ secrets.MONGODB_DATABASE }}
   ```
4. **Seed it:** comment `@claude seed the atomizer inventory` on the PR. That runs `ping` and
   `seed`, then `check`, and posts the tables.

**Keep the cluster awake.** Atlas pauses a free cluster after 30 days without a connection, and a
paused cluster fails with `The DNS query name does not exist`. Only someone with access to the
Atlas project can resume it. byu-vcl's weekly keep-alive
([`supplies/mongodb-keepalive.yml`](https://github.com/vertical-cloud-lab/byu-vcl/blob/21702ec/supplies/mongodb-keepalive.yml),
once a person copies it into byu-vcl's `.github/workflows/`) covers the whole cluster, so this
repo doesn't need its own.
