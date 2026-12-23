"""Edison ANALYSIS task on market/cross-field/part_volumes.csv (issue 636): check the arithmetic and rank the parts.

    python run_analysis.py submit   # upload the CSVs, create the task, write _analysis_task_id.json
    python run_analysis.py wait     # block until it finishes (run in the foreground only)
    python run_analysis.py fetch    # save the answer, metadata, trajectory and the index of output files
    python run_analysis.py files    # download every output file (notebook, tables, code, figure)

Set EDISON_ANALYSIS_RUN=v2 to run the shorter re-audit of the final CSV (files go to analysis_v2/).
Copied from the aerospace wave's market/edison/run_analysis.py (issue 570, PR 591) with the queries rewritten for the
six parts outside aerospace.

The API key is read from EDISON_PLATFORM_API_KEY and never printed. E-mail addresses and phone
numbers are scrubbed from everything saved (scripts/edison_redact.py).
"""

import json
import os
import sys
import time
from pathlib import Path

from edison_client import EdisonClient, JobNames, TaskRequest

HERE = Path(__file__).resolve().parent
MARKET = HERE.parent
RUN = os.environ.get("EDISON_ANALYSIS_RUN", "")  # "" = first audit; "v2" = the audit of the final CSV
IDS_FILE = HERE / f"_analysis{('_' + RUN) if RUN else ''}_task_id.json"
OUT_DIR = HERE / f"analysis{('_' + RUN) if RUN else ''}"
TERMINAL = {"success", "fail", "failed", "cancelled", "error"}
sys.path.insert(0, str(next(p / "scripts" for p in HERE.parents if (p / "scripts" / "edison_redact.py").is_file())))
from edison_redact import scrub  # noqa: E402

QUERY = """\
The attached part_volumes.csv is a draft market table for six metal additive manufacturing (AM)
anchor parts outside aerospace (E1-h2-burner, I1-interbody-cage, E2-cooled-vane, N2-irradiation-capsule,
I3-patient-specific, N1-debris-filter), one row per part and customer type, plus one row per part
whose customer_type is "all (total)". sources.csv lists the source keys. Each row's "method" column
states how its numbers were set; "est." marks estimates.

Please do the following with code, and report results as tables:
1. Recompute every derived column from the typed-in columns and report any mismatch beyond rounding:
   annual_spend_usd_{low,mid,high} = units x price_am_usd at the same level (every row with both);
   am_savings_vs_conv_usd_per_yr_mid = units_mid x (price_conv_usd_mid - price_am_usd_mid);
   on total rows, price_am_usd_* and price_conv_usd_* are the unit-weighted means of the rows with
   counts_in_total = 1 at the same level (skipping rows with no conventional price);
   value_per_month_earlier_usd_mid = benefit_usd_per_yr_mid / 12; faster_qual_value_usd_mid =
   0.40 x t_mid x benefit/12 + 0.20 x c_mid, where t_mid and c_mid are the mid qualification time
   (months) and cost stated in faster_qual_value_method (taken from a qualification thread's file).
2. Check that, for each part, the units of rows with counts_in_total = 1 sum to the total
   row's units at each level (low, mid, high); list the differences.
3. Read each total row's "method", "benefit_method" and "faster_qual_value_method" text and check that the
   arithmetic written there reproduces the number in the corresponding column. List every case where the
   text and the column disagree beyond rounding to 3 significant figures.
4. Uncertainty: treat units, printed price and benefit as independent triangular distributions
   (low, mid, high; for benefit use 0.5x mid, mid, 2x mid) and run a Monte Carlo (10,000 draws) of
   annual spend and of faster_qual_value for each part. Report the 10th, 50th and 90th percentiles
   and the probability that each part ranks first by faster_qual_value. Plot both as a figure.
5. Say which inputs drive each part's faster_qual_value most (a simple one-at-a-time sensitivity,
   low vs high), and which single assumption, if wrong, would most change the ranking of the parts.
6. Check that every key in each row's "sources" column exists in sources.csv.
Keep the answer factual and short; do not invent new market data.
"""

QUERY_V2 = """\
The attached part_volumes.csv is the corrected version of a market table you audited earlier today (six metal
additive manufacturing anchor parts outside aerospace; one row per part and customer type plus one "all (total)"
row per part; sources.csv lists the source keys). Please repeat the same checks with code and report them as tables:
1. Recompute every derived column (annual_spend_usd_* = units x price_am_usd at each level;
   am_savings_vs_conv_usd_per_yr_mid = units_mid x (price_conv_usd_mid - price_am_usd_mid); total-row prices as
   unit-weighted means of the counted rows; value_per_month_earlier_usd_mid = benefit_usd_per_yr_mid / 12;
   faster_qual_value_usd_mid = 0.40 x t_mid x benefit / 12 + 0.20 x c_mid with the mids stated in
   faster_qual_value_method) and list any mismatch beyond rounding.
2. Check that rows with counts_in_total = 1 sum to the total row's units at each level.
3. Re-evaluate every arithmetic expression written in the method, benefit_method and faster_qual_value_method
   text of the total rows and list any case where the text and the columns disagree beyond rounding to 3
   significant figures.
4. Check that every key in each row's "sources" column exists in sources.csv.
Keep the answer short: say plainly if everything matches, and list only the problems otherwise.
"""


def client():
    return EdisonClient(api_key=os.environ["EDISON_PLATFORM_API_KEY"])


def submit():
    c = client()
    file_ids = []
    for name in ("part_volumes.csv", "sources.csv"):
        for attempt in range(8):
            try:
                file_ids.append(c.upload_file(str(MARKET / name)))
                print("uploaded", name, flush=True)
                break
            except Exception as e:
                print("upload", name, "failed:", type(e).__name__, flush=True)
                time.sleep(45)
    for attempt in range(12):
        try:
            query = QUERY_V2 if RUN == "v2" else QUERY
            task_id = str(c.create_task(task_data=TaskRequest(name=JobNames.ANALYSIS, query=query), files=file_ids))
            break
        except Exception as e:
            print("submit attempt", attempt + 1, "failed:", type(e).__name__, flush=True)
            time.sleep(60)
    else:
        raise SystemExit("could not submit")
    IDS_FILE.write_text(json.dumps({"submitted_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                    "task_id": task_id, "uploaded": ["part_volumes.csv", "sources.csv"]}, indent=2) + "\n")
    print("submitted analysis task", flush=True)


def wait(max_minutes=float(os.environ.get("EDISON_WAIT_MINUTES", "40")), poll=120):
    c = client()
    task_id = json.loads(IDS_FILE.read_text())["task_id"]
    t0 = time.time()
    while True:
        status = str(c.get_task(task_id=task_id).status)
        print(time.strftime("%H:%M:%S"), status, flush=True)
        if status in TERMINAL or time.time() - t0 > max_minutes * 60:
            return status
        time.sleep(poll)


def fetch():
    c = client()
    task_id = json.loads(IDS_FILE.read_text())["task_id"]
    OUT_DIR.mkdir(exist_ok=True)
    task = c.get_task(task_id=task_id)
    data = task.model_dump(mode="json") if hasattr(task, "model_dump") else dict(task)
    answer = scrub(data.get("formatted_answer") or data.get("answer") or "")
    meta = scrub({k: data.get(k) for k in ("task_id", "status", "job_name", "created_at", "query",
                                            "has_successful_answer", "total_cost", "total_queries")})
    (OUT_DIR / "analysis.json").write_text(json.dumps(meta, indent=2) + "\n")
    title = "Edison audit of the final part_volumes.csv (outside aerospace)" if RUN else "Edison analysis of part_volumes.csv (outside aerospace)"
    (OUT_DIR / "analysis.md").write_text(f"# {title}\n\nTask `{task_id}`, status {meta.get('status')}.\n\n{answer}\n")
    verbose = scrub(c.get_task(task_id=task_id, verbose=True).model_dump(mode="json"))
    (OUT_DIR / "analysis_trajectory.json").write_text(json.dumps(verbose, indent=1, default=str) + "\n")
    try:
        files = c.list_files(trajectory_id=task_id)
        (OUT_DIR / "files_index.json").write_text(json.dumps(scrub(files), indent=1, default=str) + "\n")
        print("files index saved", flush=True)
    except Exception as e:
        print("list_files failed:", type(e).__name__, str(e)[:200], flush=True)
    print("fetched", meta.get("status"), len(answer), "chars", flush=True)


def fetch_files():
    """Download every file the analysis trajectory wrote (notebook, tables, code, figure) into analysis/files/."""
    import re
    import shutil
    c = client()
    task_id = json.loads(IDS_FILE.read_text())["task_id"]
    dest = OUT_DIR / "files"
    dest.mkdir(parents=True, exist_ok=True)
    index = c.list_files(trajectory_id=task_id)["data"]
    for it in index:
        ds = it["data_storage"]
        if ds.get("is_collection"):
            continue
        name = Path(ds["name"]).name
        got = c.fetch_data_from_storage(data_storage_id=ds["id"])
        if isinstance(got, Path) and got.is_dir():  # the client unpacks zip archives into a folder
            shutil.copytree(got, dest / Path(name).stem, dirs_exist_ok=True)
            print("saved folder", Path(name).stem, flush=True)
            continue
        if isinstance(got, Path):
            shutil.copyfile(got, dest / name)
        elif isinstance(got, list):
            for g in got:
                shutil.copyfile(g, dest / Path(g).name)
        else:
            content = getattr(got, "content", got)
            (dest / name).write_bytes(content if isinstance(content, bytes) else str(content).encode())
        out = dest / name
        if out.suffix in {".csv", ".txt", ".py", ".ipynb", ".jsonl", ".json", ".md"}:
            text = out.read_text(errors="replace")
            text = re.sub(r'"user_id":\s*"[^"]*"', '"user_id": "[removed]"', scrub(text))
            out.write_text(text)
        print("saved", out.name, out.stat().st_size, flush=True)
    idx = OUT_DIR / "files_index.json"
    if idx.exists():
        idx.write_text(re.sub(r'"user_id":\s*"[^"]*"', '"user_id": "[removed]"', idx.read_text()))


if __name__ == "__main__":
    {"submit": submit, "wait": wait, "fetch": fetch, "files": fetch_files}[sys.argv[1]]()
