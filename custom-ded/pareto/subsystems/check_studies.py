"""Check the six subsystem studies for consistency (issue 522).

    python custom-ded/pareto/subsystems/check_studies.py            # all six; writes check_studies.md
    python custom-ded/pareto/subsystems/check_studies.py feeders    # one study, printed only
    python check_studies.py --root /tmp/wt/feeders/custom-ded/pareto/subsystems feeders   # a worktree's copy

For each study folder: the expected files exist; options.csv has the fast track's 18 columns in order; numbers
parse and run low <= expected <= high; function_metrics is JSON; every row has a source URL or repo path, or says
"estimate" in its status; read times are given; fast-track ids keep their area; pick.json names rows that exist,
and its replacements name fast-track rows; and the three prose lints of check_all.py pass on the folder.
Exit status 1 if any study has an error (warnings don't fail).
"""
import csv, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CUSTOM = HERE.parent.parent
STUDIES = ["heat-source", "feeders", "atmosphere", "motion", "monitoring", "controls"]
COLS = ["option_id", "area", "label", "cost_low", "cost_expected", "cost_high", "lead_weeks_low",
        "lead_weeks_expected", "lead_weeks_high", "build_hours", "wall_kw", "compat", "function_metrics",
        "safety_pass", "status", "source_url", "read_utc", "notes"]
FILES = ["README.md", "options.csv", "pick.json", "reads.csv", "front.py", "out/front.csv", "out/front.png"]


def lints(folder):
    sys.path.insert(0, str(HERE / "tools"))
    import importlib.util
    spec = importlib.util.spec_from_file_location("check_all", CUSTOM / "check_all.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.HERE, m.ROOT = folder, CUSTOM.parent
    return m.lint_spelling(), m.lint_prices(), m.lint_contacts()


def check(name):
    err, warn = [], []
    d = HERE / name
    if not d.exists():
        return [f"{name}/ missing"], warn, {}
    for f in FILES:
        if not (d / f).exists():
            (err if f in ("README.md", "options.csv", "pick.json") else warn).append(f"missing {f}")
    ft = {r["option_id"]: r for r in csv.DictReader((CUSTOM / "fast-track" / "options.csv").open())}
    ids, stats = set(), {}
    if (d / "options.csv").exists():
        rd = csv.DictReader((d / "options.csv").open())
        if rd.fieldnames != COLS:
            err.append(f"options.csv columns differ from the fast track's: {rd.fieldnames}")
        rows = list(rd)
        stats = dict(rows=len(rows), live=sum("2026-12-17" in (r.get("read_utc") or "") for r in rows),
                     estimate_only=sum((r.get("status") or "").strip().lower() == "estimate" for r in rows),
                     fast_track_rows=sum(r["option_id"] in ft for r in rows))
        for r in rows:
            oid = r.get("option_id", "?")
            if oid in ids:
                err.append(f"{oid}: duplicate option_id")
            ids.add(oid)
            for trio in (("cost_low", "cost_expected", "cost_high"),
                         ("lead_weeks_low", "lead_weeks_expected", "lead_weeks_high")):
                try:
                    v = [float(r[c]) for c in trio]
                    if not v[0] <= v[1] <= v[2]:
                        err.append(f"{oid}: {trio[0]} <= {trio[1]} <= {trio[2]} fails ({v})")
                except (ValueError, TypeError):
                    err.append(f"{oid}: {trio} not all numbers")
            try:
                float(r["build_hours"])
            except (ValueError, TypeError):
                err.append(f"{oid}: build_hours not a number")
            try:
                json.loads(r["function_metrics"] or "{}")
            except json.JSONDecodeError:
                err.append(f"{oid}: function_metrics is not JSON")
            st, src = (r.get("status") or "").lower(), (r.get("source_url") or "").strip()
            if not src and "estimate" not in st:
                err.append(f"{oid}: no source and status doesn't say estimate")
            if not (r.get("read_utc") or "").strip():
                warn.append(f"{oid}: no read_utc")
            if oid in ft and ft[oid]["area"] != r["area"]:
                err.append(f"{oid}: area {r['area']} differs from the fast track's {ft[oid]['area']}")
    if (d / "pick.json").exists():
        try:
            pk = json.loads((d / "pick.json").read_text())
        except json.JSONDecodeError as e:
            err.append(f"pick.json is not JSON: {e}")
            pk = {}
        for k in ("verdict", "pick", "fast_track_assumption", "bom_changes", "open_questions"):
            if k not in pk:
                err.append(f"pick.json lacks {k}")
        for r in (pk.get("pick") or {}).get("rows", []):
            if r not in ids:
                err.append(f"pick.json pick row {r} not in options.csv")
        for a, b in (pk.get("replaces_fast_track_rows") or {}).items():
            if a not in ft:
                err.append(f"pick.json replaces {a}, which is not a fast-track row")
            for x in (b if isinstance(b, list) else [b]):
                if x not in ids:
                    err.append(f"pick.json replacement {x} not in options.csv")
        for a in pk.get("adds_rows") or []:
            if a not in ids:
                err.append(f"pick.json adds_rows {a} not in options.csv")
        v = (pk.get("verdict") or "").lower()
        if v and v not in ("confirmed", "partly confirmed", "refuted"):
            warn.append(f"verdict {pk.get('verdict')!r} is not one of confirmed / partly confirmed / refuted")
    s, p, c = lints(d)
    err += [f"spelling: {h}" for h in s] + [f"prose price: {h}" for h in p] + [f"contact: {h}" for h in c]
    return err, warn, stats


def main():
    global HERE, CUSTOM
    args = sys.argv[1:]
    if "--root" in args:      # check another checkout's studies (a worktree), print only
        i = args.index("--root")
        HERE = Path(args[i + 1]).resolve()
        CUSTOM = HERE.parent.parent
        args = args[:i] + args[i + 2:] or STUDIES
        args = args if args else STUDIES
        sys.argv = [sys.argv[0]] + args + ["--print-only"]
    names = [a for a in sys.argv[1:] if a != "--print-only"] or STUDIES
    out = ["# Subsystem studies: consistency check (generated by check_studies.py)", "",
           "| Study | Rows | Read live 2026-12-17 | Status only \"estimate\" | Fast-track rows re-read | Errors | Warnings |",
           "|---|---|---|---|---|---|---|"]
    detail, bad = [], False
    for n in names:
        e, w, st = check(n)
        bad |= bool(e)
        out.append(f"| {n} | {st.get('rows', 0)} | {st.get('live', 0)} | {st.get('estimate_only', 0)} | "
                   f"{st.get('fast_track_rows', 0)} | {len(e)} | {len(w)} |")
        if e or w:
            detail += [f"## {n}", ""] + [f"- error: {x}" for x in e] + [f"- warning: {x}" for x in w] + [""]
    text = "\n".join(out + [""] + detail)
    print(text)
    if not sys.argv[1:]:
        (HERE / "check_studies.md").write_text(text + "\n")   # only for the full run in this checkout
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
