"""Submit the ANALYSIS review task with its files attached, and record its ID.

Usage: EDISON_PLATFORM_API_KEY=... python submit_review.py
"""
import json
import os
import pathlib

from edison_client import EdisonClient, JobNames, TaskRequest

from queries import QUERIES, REVIEW_FILES

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
TASKS = HERE / "edison-tasks.json"
KEY = "review_of_results"


def main() -> None:
    client = EdisonClient(api_key=os.environ["EDISON_PLATFORM_API_KEY"])
    tasks = json.loads(TASKS.read_text())
    if KEY in tasks:
        print("already submitted")
        return
    file_ids = []
    for rel in REVIEW_FILES:
        file_ids.append(client.upload_file(str(ROOT / rel)))
        print("uploaded", rel)
    job, query = QUERIES[KEY]
    task_id = client.create_task(task_data=TaskRequest(name=getattr(JobNames, job), query=query), files=file_ids)
    tasks[KEY] = str(task_id)
    TASKS.write_text(json.dumps(tasks, indent=2) + "\n")
    print("submitted", KEY)


if __name__ == "__main__":
    main()
