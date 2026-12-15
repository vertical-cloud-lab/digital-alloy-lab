"""Tests for inventory.py against an in-memory MongoDB (mongomock), so they need no server.

    pip install pymongo mongomock pytest
    pytest atomizer-inventory
"""

import json
import sys
from pathlib import Path

import mongomock
import pytest

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import inventory  # noqa: E402

SRC = "https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/309"
WHO = ["--by", "gage-erickson", "--source", SRC]


@pytest.fixture
def db():
    d = mongomock.MongoClient().db
    inventory.main(["seed", str(HERE / "seed-2026-12-04.json"), *WHO], db=d)
    return d


def run(db, *argv):
    inventory.main(list(argv), db=db)


def item(db, _id):
    return db[inventory.ITEMS].find_one({"_id": _id})


def refused(db, *argv):
    with pytest.raises(SystemExit) as e:
        run(db, *argv)
    return str(e.value.code)


def test_seed_file_is_valid():
    seed = json.loads((HERE / "seed-2026-12-04.json").read_text(encoding="utf-8"))
    ids = [d["_id"] for d in seed["items"]]
    assert len(ids) == len(set(ids)) == 119
    for d in seed["items"]:
        inventory.check(d)
    kits = inventory.load_kits(inventory.KITS)
    for k in kits.values():
        assert set(k["items"]) | set(k.get("per_run") or {}) <= set(ids)


def test_seed_loads_once_and_checks(db, capsys):
    assert db[inventory.ITEMS].count_documents({}) == 119
    assert db[inventory.LOG].count_documents({"action": "seed"}) == 119
    assert "already has items" in refused(db, "seed", str(HERE / "seed-2026-12-04.json"), *WHO)
    run(db, "check")
    assert "all 119 items match" in capsys.readouterr().out


def test_copper_kit_run(db, capsys):
    assert "needs the charge" in refused(db, "use", "--kit", "copper", *WHO)
    run(db, "use", "--kit", "copper", "stock-630-bronze=816.3", "--run", "2026-12-05", *WHO)
    assert item(db, "stock-630-bronze")["qty"] == 339.7  # not 339.70000000000005
    assert item(db, "plate-cf-w")["qty"] == 3
    assert item(db, "nozzle-hbn")["qty"] == 31
    logged = list(db[inventory.LOG].find({"atomizer_run": "2026-12-05"}))
    assert {e["item"] for e in logged} == {"stock-630-bronze", "plate-cf-w", "nozzle-hbn"}
    assert all(e["kit"] == "copper" and e["by"] == "gage-erickson" for e in logged)
    assert len({e["batch"] for e in logged}) == 1


def test_a_bad_amount_changes_nothing(db):
    msg = refused(db, "use", "nozzle-hbn=1", "stock-630-bronze=5000", *WHO)
    assert "only 1,156 spare" in msg and "Nothing was changed" in msg
    assert item(db, "nozzle-hbn")["qty"] == 32
    assert "no item plate-xyz" in refused(db, "use", "nozzle-hbn=1", "plate-xyz=1", *WHO)
    assert item(db, "nozzle-hbn")["qty"] == 32
    assert db[inventory.LOG].count_documents({"action": "use"}) == 0


def test_in_use_parts(db):
    # The BN spray can is open (in use), so it isn't a spare.
    assert "only 0 spare" in refused(db, "use", "misc-bn-spray=1", *WHO)
    run(db, "use", "misc-bn-spray=1", "--in-use", *WHO)
    assert (item(db, "misc-bn-spray")["qty"], item(db, "misc-bn-spray")["in_use"]) == (0, 0)
    run(db, "install", "crucible-graphite=1", *WHO)
    assert (item(db, "crucible-graphite")["qty"], item(db, "crucible-graphite")["in_use"]) == (21, 3)
    assert "in_use can't be more than qty" in refused(db, "set", "plate-cf-w", "in_use=5", *WHO)


def test_count_records_the_drift(db, capsys):
    run(db, "use", "plate-cf-w=1", *WHO)
    capsys.readouterr()
    run(db, "count", "plate-cf-w=2", *WHO)
    out = capsys.readouterr().out
    assert "`plate-cf-w` −1" in out
    d = item(db, "plate-cf-w")
    assert d["qty"] == 2 and d["counted_on"] == inventory.date.today().isoformat()
    assert "more than the 1 counted" in refused(db, "count", "crucible-graphite=1", *WHO)


def test_receive_and_undo(db):
    run(db, "receive", "plate-cf-w=10", *WHO)
    run(db, "use", "--kit", "copper", "stock-630-bronze=900", *WHO)
    batch = db[inventory.LOG].find_one({"action": "use"})["batch"]
    run(db, "undo", batch[-6:], *WHO)
    assert item(db, "plate-cf-w")["qty"] == 14
    assert item(db, "stock-630-bronze")["qty"] == 1156
    assert "undone already" in refused(db, "undo", batch, *WHO)
    count = db[inventory.LOG].find_one({"action": "seed"})["_id"]
    assert "can't be undone" in refused(db, "undo", str(count), *WHO)
    run(db, "check")


def test_set_and_add(db, capsys):
    assert "only through use, receive and count" in refused(db, "set", "plate-cf-w", "qty=9", *WHO)
    run(db, "set", "plate-cf-w", "reorder_at=4", "location=Cabinet", "aliases+=tungsten plate", "notes+=Low", *WHO)
    d = item(db, "plate-cf-w")
    assert d["reorder_at"] == 4 and d["location"] == "Cabinet"
    assert "tungsten plate" in d["aliases"] and d["notes"][-1] == "Low"
    capsys.readouterr()
    run(db, "show", "--low")
    assert "`plate-cf-w`" in capsys.readouterr().out
    run(db, "add", "plate-cf-w-plasma", "--item", "Carbon fibre, plasma-coated W", "--category", "Plates", *WHO)
    assert item(db, "plate-cf-w-plasma")["qty"] == 0
    assert "already exists" in refused(db, "add", "plate-cf-w-plasma", "--item", "x", "--category", "Plates", *WHO)
    assert "lowercase" in refused(db, "add", "Plate X", "--item", "x", "--category", "Plates", *WHO)
    run(db, "check")


def test_writes_need_who_and_where(db):
    assert "--source must be" in refused(db, "use", "nozzle-hbn=1", "--by", "gage-erickson", "--source", "here")
    assert "--by must be" in refused(db, "use", "nozzle-hbn=1", "--by", "Gage E", "--source", SRC)


def test_check_catches_edits_made_outside(db, capsys):
    db[inventory.ITEMS].update_one({"_id": "plate-ti"}, {"$set": {"qty": 99}})
    with pytest.raises(SystemExit):
        run(db, "check")
    assert "`plate-ti`" in capsys.readouterr().out


def test_reads(db, capsys):
    run(db, "show")
    out = capsys.readouterr().out
    assert out.index("### Plates") < out.index("### Stock") < out.index("### Nozzles & Sealing Rods")
    run(db, "show", "--match", "tungsten")
    out = capsys.readouterr().out
    assert "`plate-cf-w`" in out and "`plate-ti`" not in out
    run(db, "show", "--format", "csv")
    assert capsys.readouterr().out.count("\n") >= 120
    run(db, "kits")
    assert "**1 run left**, limited by `stock-630-bronze`" in capsys.readouterr().out
    run(db, "log", "plate-cf-w")
    assert "seeded with 4" in capsys.readouterr().out


def test_scrub_hides_the_cluster():
    text = inventory.scrub("mongodb+srv://u:p@alloy.ab12c.mongodb.net/?x=1 and alloy-shard-00-01.ab12c.mongodb.net:27017")
    assert "ab12c" not in text and "u:p" not in text
