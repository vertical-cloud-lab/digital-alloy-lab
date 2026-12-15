#!/usr/bin/env python3
"""The atomizer's consumables, spares and feedstock, kept in MongoDB instead of a spreadsheet.

Runs, deliveries and hand counts are reported in many issues and PRs, so the inventory lives in a
database rather than in a file that every thread edits on its own branch. Each item is one
document in `<db>.atomizer-inventory`. Every change is one entry in `<db>.atomizer-inventory-log`,
with the GitHub login of whoever reported it, the time, and a link to their comment.

An item's `qty` is everything counted, including any `in_use` (installed, open, holding powder, or
kept for one alloy); `qty - in_use` is what's spare. `qty` changes only through `use` (a run or a
repair used it up), `receive` (a delivery, or leftovers put back) and `count` (a hand count), so
the log always adds up to the current numbers, and `check` proves it.

    pip install pymongo
    python atomizer-inventory/inventory.py show                      # everything, by category
    python atomizer-inventory/inventory.py show --category Plates    # one category
    python atomizer-inventory/inventory.py show --match tungsten     # search ids, names and aliases
    python atomizer-inventory/inventory.py show plate-cf-w           # every field of one item
    python atomizer-inventory/inventory.py show --low                # spares at or below reorder_at
    python atomizer-inventory/inventory.py show --format csv > atomizer-inventory.csv
    python atomizer-inventory/inventory.py use --kit copper stock-630-bronze=816.3 \\
        --run "2026-11-10" --by gage-erickson --source <URL of the run comment>
    python atomizer-inventory/inventory.py use filter-back=1 --note "Changed the back filter" --by ... --source ...
    python atomizer-inventory/inventory.py use crucible-graphite=1 --in-use --note "Cracked" --by ... --source ...
    python atomizer-inventory/inventory.py receive plate-cf-w=10 --by ... --source ...
    python atomizer-inventory/inventory.py install crucible-graphite=1 --by ... --source ...
    python atomizer-inventory/inventory.py count plate-cf-w=3 nozzle-hbn=31 --by ... --source ...
    python atomizer-inventory/inventory.py set plate-cf-w reorder_at=2 "location=Cabinet, shelf 2" --by ... --source ...
    python atomizer-inventory/inventory.py set plate-cf-w "aliases+=W plate" --by ... --source ...
    python atomizer-inventory/inventory.py add plate-cf-w-plasma --item "..." --category Plates --qty 0 --by ... --source ...
    python atomizer-inventory/inventory.py undo <entry or batch id from log> --by ... --source ...
    python atomizer-inventory/inventory.py log [ITEM] [--run LABEL]   # changes, newest first
    python atomizer-inventory/inventory.py kits                      # runs left for each standard kit
    python atomizer-inventory/inventory.py check                     # the log adds up to every qty
    python atomizer-inventory/inventory.py ping                      # connect and count

`use`, `receive`, `install` and `count` take id=amount pairs; amounts can be decimals (grams).
`use` takes from the spares; with --in-use it takes from the ones in use instead (a crucible that
cracked, a plate retired). `install` moves spares into use without using them up. `set` changes
any field except qty and counted_on: field=value (an empty value clears it), or, for the list
fields aliases and notes, field+=value to add one entry. Every write needs --by (the GitHub login
of the person who reported it, not the bot's) and --source (the URL of their comment).

The connection string is read from $MONGODB_URI and never printed. The database is $INVENTORY_DB,
else $MONGODB_DATABASE, else digital-alloy-lab. Error messages have the cluster's host names
removed, since an Action's log is public.
"""

import argparse
import csv
import json
import math
import os
import re
import secrets
import sys
import traceback
from datetime import date, datetime, timezone
from pathlib import Path

ITEMS = "atomizer-inventory"
LOG = "atomizer-inventory-log"
DEFAULT_DB = "digital-alloy-lab"
KITS = Path(__file__).with_name("kits.json")

# Field name -> kind. Kinds: text, number (>= 0), date (YYYY-MM-DD), list (of strings).
FIELDS = {
    "item": "text",          # short name, e.g. "Unused boron nitride nozzles (white)"
    "category": "text",      # e.g. "Plates", "Stock"; `show` groups by it
    "qty": "number",         # everything counted, including any in use
    "in_use": "number",      # how many of qty are in service: installed, open, holding powder, kept for one alloy
    "unit": "text",          # each, g, pair, box, ...
    "location": "text",      # where the spares are kept
    "reorder_at": "number",  # flag the item once its spares (qty - in_use) are down to this
    "counted_on": "date",    # when qty was last counted by hand
    "aliases": "list",       # other names people use, for matching a run's "Used:" line
    "notes": "list",         # one entry per note
}
REQUIRED = ("item", "category", "unit")
META = ("_id", "updated_at", "updated_by", "source", "actions_run")
# Shown first: the plates, as asked in #309, then feedstock, then the sheet's order.
CATEGORY_ORDER = ["Plates", "Stock", "Nozzles & Sealing Rods", "Melt Chamber & Crucibles", "Ultrasonic System",
                  "Filters", "Clamps, Seals & Collection", "Gas & Air Lines", "Safety & PPE", "Tools & Supplies",
                  "Sieving", "Powder Storage & SEM"]
SLUG = re.compile(r"[a-z0-9][a-z0-9-]*")
RETRIES = 5


def die(msg):
    sys.exit(f"inventory.py: {msg}")


def scrub(text):
    text = re.sub(r"mongodb(\+srv)?://\S+", "<connection string>", text)
    return re.sub(r"[\w.-]+\.mongodb\.net", "<atlas host>", text)


def excepthook(kind, err, tb):
    text = scrub("".join(traceback.format_exception(kind, err, tb)))
    if "DNS query name does not exist" in text or "NXDOMAIN" in text:
        text += ("\nThe cluster's name doesn't resolve. Atlas pauses a free cluster after 30 days\n"
                 "with no connections, and a paused cluster looks exactly like this. Someone with\n"
                 "access to the Atlas project has to resume it (Clusters -> Resume).\n")
    sys.stderr.write(text)


sys.excepthook = excepthook


class Refused(Exception):
    """A change that can't be made to an item as it stands (not enough spares, and so on)."""


# ---- values -----------------------------------------------------------------

def num(x):
    """Round to 3 decimals, so 1156 - 816.3 is 339.7; whole numbers become ints."""
    x = round(float(x), 3)
    return int(x) if x == int(x) else x


def fmt(x):
    if x is None:
        return ""
    x = num(x)
    return f"{x:,}" if isinstance(x, int) else f"{x:,.3f}".rstrip("0")


def parse_number(label, raw, positive=False):
    try:
        x = float(str(raw).strip().replace(",", ""))
    except ValueError:
        die(f"{label}: {raw!r} is not a number")
    if not math.isfinite(x) or x < 0 or (positive and x == 0):
        die(f"{label}: {raw!r} must be {'more than' if positive else 'at least'} 0")
    return num(x)


def parse_value(field, raw):
    """Text from the command line -> the stored value for that field."""
    kind = FIELDS[field]
    raw = raw.strip()
    if raw == "":
        if field in REQUIRED or field == "in_use":
            die(f"{field} can't be empty")
        return [] if kind == "list" else None
    if kind == "number":
        return parse_number(field, raw)
    if kind == "date":
        try:
            return date.fromisoformat(raw).isoformat()
        except ValueError:
            die(f"{field}: {raw!r} is not a date (use YYYY-MM-DD)")
    if kind == "list":
        return [raw]
    return raw


def parse_amounts(pairs, positive=True):
    """["nozzle-hbn=1", "stock-630-bronze=816.3"] -> {"nozzle-hbn": 1, "stock-630-bronze": 816.3}"""
    out = {}
    for p in pairs:
        m = re.fullmatch(r"([a-z0-9][a-z0-9-]*)=(.+)", p.strip())
        if not m:
            die(f"expected id=amount, e.g. nozzle-hbn=1, not {p!r}")
        if m.group(1) in out:
            die(f"{m.group(1)} is given twice")
        out[m.group(1)] = parse_number(m.group(1), m.group(2), positive=positive)
    return out


def check(doc):
    """Die if a document about to be stored has an unknown field or a value of the wrong kind."""
    _id = doc.get("_id")
    if not isinstance(_id, str) or not SLUG.fullmatch(_id):
        die(f"item id {_id!r} must be lowercase letters, digits and hyphens")
    for f in REQUIRED:
        if not doc.get(f):
            die(f"{_id}: {f!r} is required")
    for k, v in doc.items():
        if k in META:
            continue
        if k not in FIELDS:
            die(f"{_id}: unknown field {k!r}")
        kind = FIELDS[k]
        ok = (v is None or
              (kind == "list" and isinstance(v, list) and all(isinstance(s, str) for s in v)) or
              (kind == "number" and isinstance(v, (int, float)) and not isinstance(v, bool)
               and math.isfinite(v) and v >= 0) or
              (kind in ("text", "date") and isinstance(v, str)))
        if kind == "date" and ok and v is not None:
            try:
                ok = date.fromisoformat(v).isoformat() == v
            except ValueError:
                ok = False
        if not ok:
            die(f"{_id}: {k} = {v!r} is not a valid {kind}")
    if doc.get("qty") is None:
        die(f"{_id}: 'qty' is required (0 if there are none yet)")
    if (doc.get("in_use") or 0) > doc["qty"]:
        die(f"{_id}: in_use ({doc['in_use']}) is more than qty ({doc['qty']})")


def spare(d):
    return num((d.get("qty") or 0) - (d.get("in_use") or 0))


def low(d):
    return d.get("reorder_at") is not None and spare(d) <= d["reorder_at"]


def now():
    t = datetime.now(timezone.utc)
    return t.replace(microsecond=t.microsecond // 1000 * 1000)  # MongoDB keeps milliseconds


def stamp(args):
    """Who and where, stored on the item and on its log entries."""
    if not re.fullmatch(r"https?://\S+", args.source or ""):
        die("--source must be the URL of the comment or issue that reported this")
    if not re.fullmatch(r"[A-Za-z0-9-]+", args.by or ""):
        die("--by must be a GitHub login: the person who reported it, not the bot")
    run = None
    if os.environ.get("GITHUB_RUN_ID"):
        run = "{}/{}/actions/runs/{}".format(os.environ.get("GITHUB_SERVER_URL", "https://github.com"),
                                             os.environ.get("GITHUB_REPOSITORY", ""), os.environ["GITHUB_RUN_ID"])
    return {"updated_at": now(), "updated_by": args.by, "source": args.source, "actions_run": run}


def connect():
    uri = os.environ.get("MONGODB_URI")
    if not uri:
        die("MONGODB_URI is not set. @claude runs get it from the repo secret of that name; "
            "see atomizer-inventory/README.md")
    try:
        from pymongo import MongoClient
    except ImportError:
        die("needs pymongo: pip install pymongo")
    client = MongoClient(uri, serverSelectionTimeoutMS=20000, appname="atomizer-inventory")
    return client[os.environ.get("INVENTORY_DB") or os.environ.get("MONGODB_DATABASE") or DEFAULT_DB]


# ---- quantity changes ---------------------------------------------------------

def _cas(db, _id, change, meta):
    """Apply change(doc) -> {field: new value} to one item by compare-and-set, re-reading and
    retrying if someone else changed qty or in_use in between. Returns (before, after)."""
    for _ in range(RETRIES):
        doc = db[ITEMS].find_one({"_id": _id})
        if doc is None:
            raise Refused("the item is gone")
        new = change(doc)
        cond = {"_id": _id, "qty": doc.get("qty"), "in_use": doc.get("in_use")}
        if db[ITEMS].update_one(cond, {"$set": {**new, **meta}}).matched_count:
            return {f: doc.get(f) for f in new}, new
    raise Refused("it kept changing while this was being written; try again")


def _restore(db, _id, before, after, meta):
    def back(doc):
        return {f: num((doc.get(f) or 0) - (after[f] or 0) + (before[f] or 0)) if f in ("qty", "in_use")
                else before[f] for f in after}
    try:
        _cas(db, _id, back, meta)
    except Refused:
        sys.stderr.write(f"inventory.py: couldn't put {_id} back as it was; count it\n")


def apply_all(db, changes, meta):
    """changes: [(id, change)]. Check every change against the current numbers first, so a bad
    amount changes nothing; then apply them one by one. If one can no longer be applied because
    someone changed the item in between, put back the ones already applied."""
    ids = [i for i, _ in changes]
    docs = {d["_id"]: d for d in db[ITEMS].find({"_id": {"$in": ids}})}
    missing = [i for i in ids if i not in docs]
    if missing:
        die(f"no item {', '.join(missing)}; `show --match <word>` finds ids. Nothing was changed")
    for i, change in changes:
        try:
            change(docs[i])
        except Refused as e:
            die(f"{i}: {e}. Nothing was changed")
    done = []
    for i, change in changes:
        try:
            before, after = _cas(db, i, change, meta)
        except Refused as e:
            for j, b, a in reversed(done):
                _restore(db, j, b, a, meta)
            die(f"{i}: {e}. Nothing was changed")
        done.append((i, before, after))
    return done


def entry(meta, batch, action, _id, old, new, **extra):
    """One log document. old and new hold the item's qty and in_use before and after, if they changed."""
    e = {"at": meta["updated_at"], "item": _id, "action": action, "batch": batch}
    if "qty" in new:
        e.update(qty_before=old.get("qty"), qty_after=new["qty"],
                 delta=num((new["qty"] or 0) - (old.get("qty") or 0)))
    if "in_use" in new:
        e.update(in_use_before=old.get("in_use"), in_use_after=new["in_use"],
                 in_use_delta=num((new["in_use"] or 0) - (old.get("in_use") or 0)))
    e.update({k: v for k, v in extra.items() if v not in (None, "", [], {})})
    e.update(by=meta["updated_by"], source=meta["source"], actions_run=meta["actions_run"])
    return e


def report(db, title, done, batch):
    docs = {d["_id"]: d for d in db[ITEMS].find({"_id": {"$in": [i for i, _, _ in done]}})}
    rows = []
    for i, b, a in done:
        d = docs[i]
        change = []
        if "qty" in a:
            change.append(f"{fmt(b.get('qty'))} → {fmt(a['qty'])}")
        if "in_use" in a:
            change.append(f"in use {fmt(b.get('in_use') or 0)} → {fmt(a['in_use'])}")
        rows.append([f"`{i}`", cell(d["item"]), ", ".join(change), fmt(spare(d)) + (" ⚠️" if low(d) else ""),
                     cell(d.get("unit"))])
    print(f"{title} (batch `{batch}`)\n\n" + table(["ID", "Item", "Count", "Spare", "Unit"], rows))


def load_kits(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)["kits"]


def cmd_use(db, args):
    amounts = parse_amounts(args.amounts)
    kit = None
    if args.kit:
        kits = load_kits(args.kits)
        if args.kit not in kits:
            die(f"no kit {args.kit!r}; the kits are: {', '.join(kits)}")
        kit = kits[args.kit]
        for i, n in kit["items"].items():
            if i in amounts:
                die(f"{i} is in the {args.kit} kit already: leave it out, or list the kit's parts one by one")
            amounts[i] = n
        charge = list(kit.get("per_run") or {})
        if charge and not args.no_stock and not any(c in amounts for c in charge):
            die(f"the {args.kit} kit needs the charge as well, e.g. {charge[0]}=<grams>. "
                "Pass --no-stock if the charge didn't come from the inventory")
    if not amounts:
        die("nothing to use: give id=amount pairs, or --kit")

    def taking(n):
        def change(doc):
            qty, in_use = doc.get("qty") or 0, doc.get("in_use") or 0
            if args.in_use:
                if n > in_use:
                    raise Refused(f"only {fmt(in_use)} in use")
                return {"qty": num(qty - n), "in_use": num(in_use - n)}
            if n > spare(doc):
                raise Refused(f"only {fmt(spare(doc))} spare ({fmt(qty)} in all, {fmt(in_use)} in use). If it was "
                              "one in use that got used up, add --in-use; if the count is wrong, `count` it")
            return {"qty": num(qty - n)}
        return change

    meta, batch = stamp(args), secrets.token_hex(6)
    done = apply_all(db, [(i, taking(n)) for i, n in amounts.items()], meta)
    db[LOG].insert_many([entry(meta, batch, "use", i, b, a, atomizer_run=args.run, kit=args.kit, note=args.note)
                         for i, b, a in done])
    report(db, f"Used{' for run ' + args.run if args.run else ''}", done, batch)


def cmd_receive(db, args):
    amounts = parse_amounts(args.amounts)
    meta, batch = stamp(args), secrets.token_hex(6)
    done = apply_all(db, [(i, lambda doc, n=n: {"qty": num((doc.get("qty") or 0) + n)})
                          for i, n in amounts.items()], meta)
    db[LOG].insert_many([entry(meta, batch, "receive", i, b, a, atomizer_run=args.run, note=args.note)
                         for i, b, a in done])
    report(db, "Received", done, batch)


def cmd_install(db, args):
    amounts = parse_amounts(args.amounts)

    def installing(n):
        def change(doc):
            if n > spare(doc):
                raise Refused(f"only {fmt(spare(doc))} spare")
            return {"in_use": num((doc.get("in_use") or 0) + n)}
        return change

    meta, batch = stamp(args), secrets.token_hex(6)
    done = apply_all(db, [(i, installing(n)) for i, n in amounts.items()], meta)
    db[LOG].insert_many([entry(meta, batch, "install", i, b, a, atomizer_run=args.run, note=args.note)
                         for i, b, a in done])
    report(db, "Put into use", done, batch)


def cmd_count(db, args):
    amounts = parse_amounts(args.amounts, positive=False)
    today = date.today().isoformat()

    def counted(n):
        def change(doc):
            if n < (doc.get("in_use") or 0):
                raise Refused(f"{fmt(doc.get('in_use'))} are marked in use, more than the {fmt(n)} counted. "
                              "Count includes what's in use; if fewer are in use now, `set` in_use first")
            return {"qty": n, "counted_on": today}
        return change

    meta, batch = stamp(args), secrets.token_hex(6)
    done = apply_all(db, [(i, counted(n)) for i, n in amounts.items()], meta)
    db[LOG].insert_many([entry(meta, batch, "count", i, b, a, note=args.note) for i, b, a in done])
    report(db, "Counted", done, batch)
    drift = [(i, num(a["qty"] - (b.get("qty") or 0))) for i, b, a in done if a["qty"] != b.get("qty")]
    if drift:
        print("\nDifferences from what the log said: "
              + ", ".join(f"`{i}` {'+' if d > 0 else '−'}{fmt(abs(d))}" for i, d in drift))


def cmd_undo(db, args):
    ref = args.entry.lower()
    if not re.fullmatch(r"[0-9a-f]{6,24}", ref):
        die("give an entry or batch id from `log` (at least its last 6 characters)")
    recent = list(db[LOG].find({}).sort([("at", -1), ("_id", -1)]).limit(2000))
    entries = [e for e in recent if str(e["_id"]).endswith(ref)]
    if len(entries) > 1:
        die("more than one entry ends in that; give more of its id")
    if not entries:
        entries = [e for e in recent if str(e.get("batch") or "").endswith(ref)]
        if not entries:
            die(f"no entry or batch ending in {ref!r} among the last 2000 changes")
        if len({e["batch"] for e in entries}) > 1:
            die("more than one batch ends in that; give more of its id")
    for e in entries:
        if e["action"] not in ("use", "receive", "install"):
            die(f"a {e['action']} can't be undone; fix it with `count` or `set`")
        if e.get("undone_by"):
            die(f"entry {str(e['_id'])[-8:]} ({e['item']}) was undone already, in batch {e['undone_by']}")
    meta, batch = stamp(args), secrets.token_hex(6)
    ids = [e["_id"] for e in entries]
    # Claim the entries first, so that two people undoing the same thing can't both apply it.
    if db[LOG].update_many({"_id": {"$in": ids}, "undone_by": {"$exists": False}},
                           {"$set": {"undone_by": batch}}).modified_count != len(ids):
        db[LOG].update_many({"_id": {"$in": ids}, "undone_by": batch}, {"$unset": {"undone_by": ""}})
        die("someone else is undoing these right now")

    def reverse(e):
        dq, du = e.get("delta") or 0, e.get("in_use_delta") or 0

        def change(doc):
            qty, in_use = num((doc.get("qty") or 0) - dq), num((doc.get("in_use") or 0) - du)
            if qty < 0 or in_use < 0 or in_use > qty:
                raise Refused("undoing it would leave an impossible count; `count` the item instead")
            out = {"qty": qty} if dq else {}
            if du:
                out["in_use"] = in_use
            return out
        return change

    try:
        done = apply_all(db, [(e["item"], reverse(e)) for e in entries], meta)
    except SystemExit:
        db[LOG].update_many({"_id": {"$in": ids}, "undone_by": batch}, {"$unset": {"undone_by": ""}})
        raise
    by_item = {e["item"]: e for e in entries}
    db[LOG].insert_many([entry(meta, batch, "undo", i, b, a, undoes=str(by_item[i]["_id"]), note=args.note)
                         for i, b, a in done])
    report(db, "Undone", done, batch)


# ---- other writes -------------------------------------------------------------

def cmd_add(db, args):
    doc = {"_id": args.id}
    for f in FIELDS:
        raw = getattr(args, f)
        if raw is None:
            continue
        doc[f] = [s.strip() for s in raw if s.strip()] if FIELDS[f] == "list" else parse_value(f, raw)
    doc.setdefault("qty", 0)
    doc.setdefault("in_use", 0)
    doc.setdefault("unit", "each")
    if args.qty is not None:
        doc.setdefault("counted_on", date.today().isoformat())
    check(doc)
    meta, batch = stamp(args), secrets.token_hex(6)
    log = entry(meta, batch, "add", args.id, {}, {"qty": doc["qty"], "in_use": doc["in_use"]},
                after={k: v for k, v in doc.items() if k != "_id"})
    from pymongo.errors import DuplicateKeyError
    try:
        db[ITEMS].insert_one({**doc, **meta})
    except DuplicateKeyError:
        die(f"{args.id!r} already exists; change it with `set`, or pick another id")
    db[LOG].insert_one(log)
    print(f"added {args.id} (batch `{batch}`)")


def cmd_set(db, args):
    sets, adds = {}, {}
    for change in args.changes:
        m = re.fullmatch(r"([a-z_]+)(\+?=)(.*)", change, re.S)
        if not m:
            die(f"expected field=value or field+=value, not {change!r}")
        field, op, raw = m.groups()
        if field not in FIELDS:
            die(f"unknown field {field!r}; the fields are: {', '.join(FIELDS)}")
        if field in ("qty", "counted_on"):
            die("qty changes only through use, receive and count, so that the log adds up "
                "(count sets counted_on)")
        if field in sets or field in adds:
            die(f"{field} is given twice")
        if op == "+=":
            if FIELDS[field] != "list":
                die("+= only adds to the list fields (aliases, notes)")
            if not raw.strip():
                die(f"nothing to add to {field}")
            adds[field] = raw.strip()
        else:
            sets[field] = parse_value(field, raw)
    if not sets and not adds:
        die("nothing to change")
    meta = stamp(args)
    update = {"$set": {**sets, **meta}}
    if "notes" in adds:
        update["$push"] = {"notes": adds["notes"]}
    if "aliases" in adds:
        update["$addToSet"] = {"aliases": adds["aliases"]}
    cond = {"_id": args.id}
    if "in_use" in sets:
        cond["qty"] = {"$gte": sets["in_use"]}
    from pymongo import ReturnDocument
    before = db[ITEMS].find_one_and_update(cond, update, return_document=ReturnDocument.BEFORE)
    if before is None:
        if db[ITEMS].find_one({"_id": args.id}) is None:
            die(f"no item {args.id!r}; `show --match <word>` finds ids")
        die("in_use can't be more than qty; `count` the item if qty is wrong")
    batch = secrets.token_hex(6)
    db[LOG].insert_one(entry(meta, batch, "set", args.id, {}, {},
                             before={f: before.get(f) for f in [*sets, *adds]}, set=sets, added=adds,
                             note=args.note))
    print(f"updated {args.id}: " + ", ".join([*sets, *(f + "+=" for f in adds)]) + f" (batch `{batch}`)")


def cmd_seed(db, args):
    with open(args.file, encoding="utf-8") as fh:
        seed = json.load(fh)
    docs = seed["items"]
    ids = [d.get("_id") for d in docs]
    if len(set(ids)) != len(ids):
        die("the seed file repeats an id")
    for d in docs:
        check(d)
    if db[ITEMS].estimated_document_count():
        die(f"{ITEMS} already has items, so nothing was written. Seeding is for an empty collection")
    meta, batch = stamp(args), secrets.token_hex(6)
    log = [entry(meta, batch, "seed", d["_id"], {}, {"qty": d["qty"], "in_use": d.get("in_use") or 0},
                 after={k: v for k, v in d.items() if k != "_id"}, seed_file=os.path.basename(args.file))
           for d in docs]
    db[ITEMS].insert_many([{**d, **meta} for d in docs])
    db[LOG].insert_many(log)
    db[LOG].create_index([("item", 1), ("at", -1)])
    db[LOG].create_index([("batch", 1)])
    print(f"seeded {len(docs)} items from {os.path.basename(args.file)} (batch `{batch}`)")


# ---- reads --------------------------------------------------------------------

def cell(v):
    if v is None or v == []:
        return ""
    if isinstance(v, list):
        v = ", ".join(v)
    return str(v).replace("|", "\\|").replace("\n", " ")


def table(header, rows):
    right = ("Count", "In use", "Spare", "Per run", "Runs left")
    out = ["| " + " | ".join(header) + " |",
           "| " + " | ".join("---:" if h in right else "---" for h in header) + " |"]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(out)


def category_key(c):
    return (CATEGORY_ORDER.index(c) if c in CATEGORY_ORDER else len(CATEGORY_ORDER), (c or "").lower())


def show_markdown(docs, with_notes):
    parts = []
    for c in sorted({d.get("category") or "" for d in docs}, key=category_key):
        rows = [[f"`{d['_id']}`", cell(d["item"]), fmt(d.get("qty")), fmt(d.get("in_use") or 0),
                 fmt(spare(d)) + (" ⚠️" if low(d) else ""), cell(d.get("unit")), cell(d.get("location")),
                 cell(d.get("counted_on"))]
                for d in docs if (d.get("category") or "") == c]
        parts.append(f"### {c or 'No category'}\n\n" + table(
            ["ID", "Item", "Count", "In use", "Spare", "Unit", "Where", "Counted"], rows))
    if with_notes and any(d.get("notes") for d in docs):
        parts.append("### Notes\n\n" + "\n".join(f"- `{d['_id']}`: {cell(n)}"
                                                 for d in docs for n in d.get("notes") or []))
    if any(low(d) for d in docs):
        parts.append("⚠️ spares at or below the item's reorder point.")
    return "\n\n".join(parts) or "No items match."


def show_item(d):
    rows = [[f, cell(fmt(d[f]) if FIELDS[f] == "number" else d[f])]
            for f in FIELDS if f != "notes" and d.get(f) not in (None, [])]
    after = next(i for i, r in enumerate(rows) if r[0] == ("in_use" if d.get("in_use") is not None else "qty"))
    rows.insert(after + 1, ["spare", fmt(spare(d))])
    text = f"### {cell(d['item'])} (`{d['_id']}`)\n\n" + table(["Field", "Value"], rows)
    if d.get("notes"):
        text += "\n\n" + "\n".join(f"- {cell(n)}" for n in d["notes"])
    if d.get("updated_at"):
        text += f"\n\nLast changed {d['updated_at']:%Y-%m-%d %H:%M} UTC for {d.get('updated_by')} ({d.get('source')})"
    return text


def cmd_show(db, args):
    q = {}
    if args.ids:
        q["_id"] = {"$in": args.ids}
    if args.category:
        q["category"] = {"$regex": f"^{re.escape(args.category)}$", "$options": "i"}
    docs = sorted(db[ITEMS].find(q), key=lambda d: d["_id"])
    if args.ids:
        missing = set(args.ids) - {d["_id"] for d in docs}
        if missing:
            die(f"no item {', '.join(sorted(missing))}; `show --match <word>` finds ids")
    if args.match:
        words = args.match.lower().split()
        docs = [d for d in docs if all(w in " ".join([d["_id"], d.get("item") or "", *(d.get("aliases") or [])]).lower()
                                       for w in words)]
    if args.low:
        docs = [d for d in docs if low(d)]
    if args.format == "json":
        print(json.dumps(docs, indent=1, ensure_ascii=False, default=str))
    elif args.format == "csv":
        w = csv.writer(sys.stdout)
        w.writerow(["id", "category", "item", "qty", "in_use", "spare", "unit", "location", "reorder_at",
                    "counted_on", "aliases", "notes", "updated_at", "updated_by", "source"])
        for d in sorted(docs, key=lambda d: (category_key(d.get("category") or ""), d["_id"])):
            w.writerow([d["_id"], d.get("category"), d.get("item"), d.get("qty"), d.get("in_use") or 0, spare(d),
                        d.get("unit"), d.get("location"), d.get("reorder_at"), d.get("counted_on"),
                        "; ".join(d.get("aliases") or []), "\n".join(d.get("notes") or []),
                        d.get("updated_at"), d.get("updated_by"), d.get("source")])
    elif args.ids:
        print("\n\n".join(show_item(d) for d in docs))
    else:
        print(show_markdown(docs, args.notes))


def summary(e):
    a = e["action"]
    if a in ("seed", "add"):
        return f"{'seeded' if a == 'seed' else 'added'} with {fmt(e.get('qty_after'))}" + (
            f", {fmt(e['in_use_after'])} in use" if e.get("in_use_after") else "")
    if a == "set":
        parts = [f"{f}: {cell(e['before'].get(f)) or '—'} → {cell(v) or '—'}" for f, v in e.get("set", {}).items()]
        parts += [f"{f} += {cell(v)}" for f, v in e.get("added", {}).items()]
        return "; ".join(parts) + (f". {cell(e['note'])}" if e.get("note") else "")
    verb ={"use": "used", "receive": "received", "count": "counted", "install": "put into use",
            "undo": f"undid entry {str(e.get('undoes', ''))[-8:]}"}.get(a, a)
    parts = []
    if "qty_after" in e:
        parts.append(f"{fmt(e.get('qty_before'))} → {fmt(e['qty_after'])}")
    if "in_use_after" in e:
        parts.append(f"in use {fmt(e.get('in_use_before') or 0)} → {fmt(e['in_use_after'])}")
    text = f"{verb}: " + ", ".join(parts)
    if e.get("kit"):
        text += f" ({e['kit']} kit)"
    if e.get("note"):
        text += f". {cell(e['note'])}"
    if e.get("undone_by"):
        text = f"~~{text}~~ (undone)"
    return text


def cmd_log(db, args):
    q = {}
    if args.id:
        q["item"] = args.id
    if args.run:
        q["atomizer_run"] = args.run
    rows = [[f"{e['at']:%Y-%m-%d %H:%M}", f"`{str(e['_id'])[-8:]}`", f"`{e.get('batch', '')}`", f"`{e['item']}`",
             summary(e), cell(e.get("atomizer_run")), cell(e.get("by")),
             f"[link]({e['source']})" if e.get("source") else ""]
            for e in db[LOG].find(q).sort([("at", -1), ("_id", -1)]).limit(args.limit)]
    print(table(["UTC", "Entry", "Batch", "Item", "Change", "Run", "For", "Asked in"], rows)
          if rows else "No changes logged.")


def cmd_check(db, args):
    """Replay the log: the last seed, add or count of each item, plus every use, receive and undo
    after it, must come to the item's qty. A difference means someone changed the number in Atlas."""
    expect = {}
    for e in db[LOG].find({}).sort([("at", 1), ("_id", 1)]):
        if e["action"] in ("seed", "add", "count"):
            expect[e["item"]] = e.get("qty_after")
        elif "delta" in e and e["item"] in expect:
            expect[e["item"]] = num(expect[e["item"]] + e["delta"])
    bad = []
    docs = list(db[ITEMS].find())
    for d in sorted(docs, key=lambda d: d["_id"]):
        qty, in_use = d.get("qty"), d.get("in_use") or 0
        if d["_id"] not in expect:
            bad.append([f"`{d['_id']}`", fmt(qty), "nothing logged", "added outside inventory.py"])
        elif abs((qty or 0) - expect[d["_id"]]) > 1e-6:
            bad.append([f"`{d['_id']}`", fmt(qty), fmt(expect[d["_id"]]), "qty changed outside inventory.py"])
        elif not 0 <= in_use <= (qty or 0):
            bad.append([f"`{d['_id']}`", fmt(qty), fmt(expect[d["_id"]]), f"in_use is {fmt(in_use)}"])
    if bad:
        print(table(["ID", "qty", "The log says", "Problem"], bad[:30]))
        if len(bad) > 30:
            print(f"\n... and {len(bad) - 30} more.")
        print("\nFix each with `count` after counting it by hand.")
        sys.exit(1)
    print(f"ok: all {len(docs)} items match the log")


def cmd_kits(db, args):
    kits = load_kits(args.kits)
    ids = sorted({i for k in kits.values() for i in [*k["items"], *(k.get("per_run") or {})]})
    docs = {d["_id"]: d for d in db[ITEMS].find({"_id": {"$in": ids}})}
    out = []
    for name, k in kits.items():
        rows, lefts = [], []
        for i, n in k["items"].items():
            d = docs.get(i)
            if d is None:
                rows.append([f"`{i}`", "**not in the inventory**", fmt(n), "", "0"])
                lefts.append((0, i))
                continue
            left = int(spare(d) // n)
            lefts.append((left, i))
            rows.append([f"`{i}`", cell(d["item"]), fmt(n), f"{fmt(spare(d))} {cell(d.get('unit'))}", str(left)])
        for i, typical in (k.get("per_run") or {}).items():
            d = docs.get(i)
            charges = [abs(e["delta"]) for e in db[LOG].find(
                {"item": i, "action": "use", "undone_by": {"$exists": False}}).sort([("at", -1), ("_id", -1)]).limit(5)]
            per = sum(charges) / len(charges) if charges else typical
            basis = (f"mean of the last {len(charges)} logged" if charges else "typical, from kits.json")
            if d is None:
                rows.append([f"`{i}`", "**not in the inventory**", f"~{fmt(per)} ({basis})", "", "0"])
                lefts.append((0, i))
                continue
            left = int(spare(d) // per) if per else None
            if left is not None:
                lefts.append((left, i))
            rows.append([f"`{i}`", cell(d["item"]), f"~{fmt(per)} {cell(d.get('unit'))} ({basis})" if per else "the charge",
                         f"{fmt(spare(d))} {cell(d.get('unit'))}", "" if left is None else str(left)])
        text = f"### `{name}` kit\n\n{k.get('for', '')}\n\n" + table(["ID", "Item", "Per run", "Spare", "Runs left"], rows)
        if lefts:
            n_left = min(lefts)[0]
            text += f"\n\n**{n_left} run{'' if n_left == 1 else 's'} left**, limited by " + ", ".join(
                f"`{i}`" for left, i in lefts if left == n_left) + "."
        out.append(text)
    print("\n\n".join(out) or "No kits defined.")


def cmd_ping(db, args):
    db.command("ping")
    n = db[ITEMS].count_documents({})
    last = db[LOG].find_one(sort=[("at", -1)])
    print(f"ok: {n} items" + (f", last change {last['at']:%Y-%m-%d %H:%M} UTC" if last else ""))


# ---- command line ---------------------------------------------------------------

def parser():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def writer(p, run=True):
        p.add_argument("--by", required=True, help="GitHub login of the person who reported this")
        p.add_argument("--source", required=True, help="URL of the comment or issue that reported it")
        p.add_argument("--note", help="a few words on why, stored on the log entry")
        if run:
            p.add_argument("--run", help="the atomizer run, e.g. 2026-12-05 or its powder code")

    p = sub.add_parser("show", help="print items")
    p.add_argument("ids", nargs="*", help="item ids; print every field of these")
    p.add_argument("--category")
    p.add_argument("--match", help="words that must all appear in the id, name or an alias")
    p.add_argument("--low", action="store_true", help="only items whose spares are at or below reorder_at")
    p.add_argument("--notes", action="store_true", help="also print every item's notes")
    p.add_argument("--format", choices=("md", "csv", "json"), default="md")

    p = sub.add_parser("use", help="take parts or feedstock out: a run or a repair used them up")
    p.add_argument("amounts", nargs="*", metavar="id=amount")
    p.add_argument("--kit", help="add a standard kit from kits.json, e.g. copper")
    p.add_argument("--kits", default=KITS, help=argparse.SUPPRESS)
    p.add_argument("--no-stock", action="store_true", help="the kit's charge didn't come from the inventory")
    p.add_argument("--in-use", action="store_true", help="these were in use (installed, open), not spares")
    writer(p)

    for name, text in (("receive", "add parts or feedstock: a delivery, or leftovers put back"),
                       ("install", "move spares into use without using them up")):
        p = sub.add_parser(name, help=text)
        p.add_argument("amounts", nargs="+", metavar="id=amount")
        writer(p)

    p = sub.add_parser("count", help="record a hand count (everything, including what's in use)")
    p.add_argument("amounts", nargs="+", metavar="id=count")
    writer(p, run=False)

    p = sub.add_parser("undo", help="reverse a use, receive or install (one entry, or a whole batch)")
    p.add_argument("entry", help="entry or batch id from `log` (at least its last 6 characters)")
    writer(p, run=False)

    p = sub.add_parser("set", help="change other fields of one item")
    p.add_argument("id")
    p.add_argument("changes", nargs="+", metavar="field=value")
    writer(p, run=False)

    p = sub.add_parser("add", help="add a new item")
    p.add_argument("id", help="short id, e.g. plate-cf-w")
    for f in FIELDS:
        p.add_argument("--" + ("alias" if f == "aliases" else "note" if f == "notes" else f.replace("_", "-")),
                       dest=f, action="append" if FIELDS[f] == "list" else "store",
                       help="repeat to add several" if FIELDS[f] == "list" else None)
    p.add_argument("--by", required=True)
    p.add_argument("--source", required=True)

    p = sub.add_parser("log", help="change history, newest first")
    p.add_argument("id", nargs="?")
    p.add_argument("--run")
    p.add_argument("--limit", type=int, default=50)

    sub.add_parser("check", help="check that the log adds up to every item's qty")

    p = sub.add_parser("kits", help="what each standard kit takes, and how many runs are left")
    p.add_argument("--kits", default=KITS, help=argparse.SUPPRESS)

    p = sub.add_parser("seed", help="load the first items into an empty collection")
    p.add_argument("file")
    p.add_argument("--by", required=True)
    p.add_argument("--source", required=True)

    sub.add_parser("ping", help="connect and count the items")
    return ap


def main(argv=None, db=None):
    args = parser().parse_args(argv)
    if args.cmd == "add" and not SLUG.fullmatch(args.id):
        die(f"item id {args.id!r} must be lowercase letters, digits and hyphens")
    if db is None:
        db = connect()
    {"show": cmd_show, "use": cmd_use, "receive": cmd_receive, "install": cmd_install, "count": cmd_count,
     "undo": cmd_undo, "set": cmd_set, "add": cmd_add, "log": cmd_log, "check": cmd_check, "kits": cmd_kits,
     "seed": cmd_seed, "ping": cmd_ping}[args.cmd](db, args)


if __name__ == "__main__":
    main()
