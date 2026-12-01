"""Submit the queries in queries.py to Edison Scientific and record the task IDs.

Usage: EDISON_PLATFORM_API_KEY=... python submit.py [key ...]
Keys already present in edison-tasks.json are skipped, so re-running is safe.
"""
import json
import os
import pathlib
import sys

from edison_client import EdisonClient, JobNames, TaskRequest

from queries import QUERIES

HERE = pathlib.Path(__file__).resolve().parent
TASKS = HERE / "edison-tasks.json"


def main() -> None:
    client = EdisonClient(api_key=os.environ["EDISON_PLATFORM_API_KEY"])
    tasks = json.loads(TASKS.read_text()) if TASKS.exists() else {}
    for key in sys.argv[1:] or list(QUERIES):
        if key in tasks:
            print(f"{key}: already submitted")
            continue
        job, query = QUERIES[key]
        task_id = client.create_task(task_data=TaskRequest(name=getattr(JobNames, job), query=query))
        tasks[key] = str(task_id)
        TASKS.write_text(json.dumps(tasks, indent=2) + "\n")
        print(f"{key}: submitted as {job}")


if __name__ == "__main__":
    main()
