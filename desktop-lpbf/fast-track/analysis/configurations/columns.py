"""The headline columns of configurations.csv (see build_table.py).

Each column is (name with unit, kinds of row it applies to, meaning, getter). A getter gets the row under construction
and returns (value, status, source) or None. `rec(...)` builds a getter that reads one record of an area's results.json.
Laser rows take machine-level results at the laser's own power or head load; the rule is spelled out in the meaning.
"""
from __future__ import annotations

COLS: list[dict] = []
_FIND = None
_RECS = None


def col(name, unit, applies_to, meaning, fn, status="", source=""):
    COLS.append(dict(column=name, unit=unit, applies_to=applies_to, meaning=meaning, fn=fn, status=status, source=source))


def rec(area, metric, config=None, **flt):
    """Getter: the record (area, config or the row's own id, metric, filters). A filter value may be a function of the row."""
    def g(row):
        cfg = config(row) if callable(config) else (config or row["config_id"])
        f = {k: (v(row) if callable(v) else v) for k, v in flt.items()}
        if cfg is None or any(v is None for v in f.values()):
            return None
        r = _FIND(_RECS, area, cfg, metric, **f)
        if r is None or r.get("value") in (None, ""):
            return None
        return r["value"], r.get("status", ""), r.get("source", "")
    return g


def const(key, status="from repo", source="analysis/configurations/lasers.py"):
    return lambda row: (row["_laser"].get(key), status, source) if row.get("_laser") and row["_laser"].get(key) not in ("", None) else None


def build(recs, lasers, machines, made, find):
    global _FIND, _RECS
    _FIND, _RECS = find, recs
    rows = []
    for cid, name in machines:
        rows.append(dict(config_id=cid, kind="machine", name=name, _laser=None))
    for cid, name in made:
        rows.append(dict(config_id=cid, kind="made parts", name=name, _laser=None))
    for la in lasers:
        rows.append(dict(config_id=la["laser_id"], kind="laser", name=la["name"], _laser=la))

    meta = [dict(column="config_id", unit="", applies_to="machine|made parts|laser", status="", source="",
                 meaning="the configuration's id: a machine, a made-parts variant, or a laser (parts.csv id) on FT-1"),
            dict(column="kind", unit="", applies_to="machine|made parts|laser", status="", source="", meaning="machine, made parts or laser"),
            dict(column="name", unit="", applies_to="machine|made parts|laser", status="", source="", meaning="what it is")]
    for c in COLS:
        kinds = c["applies_to"].split("|")
        stats, srcs = set(), set()
        for row in rows:
            if row["kind"] not in kinds:
                row[c["column"]] = ""
                continue
            try:
                got = c["fn"](row)
            except Exception:
                got = None
            if got is None:
                row[c["column"]] = ""
            else:
                v, st, src = got
                if isinstance(v, float):
                    v = float(f"{v:.4g}")
                row[c["column"]] = v
                if st:
                    stats.add(st)
                if src:
                    srcs.add(src.split(":")[0])
        meta.append(dict(column=c["column"], unit=c["unit"], applies_to=c["applies_to"],
                         status=c["status"] or "; ".join(sorted(stats)), source=c["source"] or "; ".join(sorted(srcs)),
                         meaning=c["meaning"]))
    return rows, meta


# ----------------------------------------------------------------------------------------------------------------------
# Laser rows: what each candidate is (analysis/configurations/lasers.py, from the three sourcing reports of 2026-12-11)
# ----------------------------------------------------------------------------------------------------------------------
LSRC = "analysis/configurations/lasers.py"
col("laser_group", "", "laser", "planned, backup, used 400-500 W (PR 375), PRC-made (PR 374) or 120 V (the 120 V run)", const("group"))
col("laser_power_W", "W", "laser", "rated CW output", const("power_W"))
col("laser_wavelength_nm", "nm", "laser", "center wavelength (the optics are coated for 1064-1070 nm; 1080 nm needs a coating check)", const("wavelength_nm"))
col("laser_M2", "", "laser", "beam quality used for the spot; see laser_M2_basis", const("M2"))
col("laser_M2_basis", "", "laser", "where M2 comes from: a maker's figure, or assumed (then the process numbers are estimates)", const("M2_basis"))
col("laser_beam_at_head_mm", "mm", "laser", "collimated 1/e2 beam diameter at the scan head; laser_beam_basis says what it assumes", const("beam_mm", "hand calculation"))
col("laser_beam_basis", "", "laser", "affixed (the maker's 5 mm collimator), fit 5 mm (a collimator chosen for 5 mm), or f50 QBH (a standard f = 50 mm QBH collimator)", const("beam_basis"))
col("spot_um", "um", "laser", "1/e2 spot diameter at the bed through the f = 254.4 mm lens: 4 M2 lambda f / (pi D)", const("spot_um", "hand calculation"))
col("rayleigh_mm", "mm", "laser", "Rayleigh range at the bed (depth of focus is about twice this)", const("rayleigh_mm", "hand calculation"))
col("laser_cooling", "", "laser", "air or water, as the maker or the listing says", const("cooling"))
col("laser_needs_chiller", "", "laser", "yes, no, or probably (the model is usually water-cooled; the listing doesn't say)", const("chiller"))
col("laser_mains", "", "laser", "supply as on the label or the maker's sheet", const("mains"))
col("laser_input_W", "W", "laser", "electrical input at full output (label, sheet, or an estimate at about 30 % wall-plug efficiency)", const("input_W", "estimate"))
col("laser_amps_at_120V", "A", "laser", "current at 120 V and power factor 0.95; empty if the laser can't run on 120 V", const("amps_120V", "hand calculation"))
col("laser_amps_at_208V", "A", "laser", "current at 208 V and power factor 0.95", const("amps_208V", "hand calculation"))
col("laser_circuit", "", "laser", "the circuit the laser needs in CB 154", const("circuit", "hand calculation"))
col("laser_price_usd", "USD", "laser", "asking price as read on 2026-12-11, nearest $500; empty = sold by quote", const("price_usd"))
col("laser_price_note", "", "laser", "what the price includes and its terms", const("price_note"))
col("laser_time_to_working_unit", "", "laser", "estimate of the time from order to a bench-tested unit", const("time_to_working_unit", "estimate"))
col("laser_head_load", "", "laser", "what hangs on the scan head's entrance: light (affixed collimator), medium, or heavy (QBH collimator and armored cable)", const("head_load", "estimate"))
col("laser_control_change", "", "laser", "what changes in the control wiring and ftctl", const("control_change"))
col("laser_source", "", "laser", "which sourcing report the row comes from, and its rank there", const("source"))

# Area columns are appended by columns_areas.py once the areas' metric names are known.
try:
    import columns_areas  # noqa: F401,E402
except ImportError:
    pass
