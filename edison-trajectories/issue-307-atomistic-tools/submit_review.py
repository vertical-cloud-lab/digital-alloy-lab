"""Submit an ANALYSIS review task with its files attached, and record its ID.

Usage: EDISON_PLATFORM_API_KEY=... python submit_review.py [review_of_results | review_of_revision | review_of_dft_addition]
"""
import json
import os
import pathlib
import sys

from edison_client import EdisonClient, JobNames, TaskRequest

from queries import DFT_ADDITION_FILES, QUERIES, REVIEW_FILES, REVISION_FILES

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
TASKS = HERE / "edison-tasks.json"
KEY = sys.argv[1] if len(sys.argv) > 1 else "review_of_results"
FILES = {"review_of_results": REVIEW_FILES, "review_of_revision": REVISION_FILES, "review_of_dft_addition": DFT_ADDITION_FILES}[KEY]


def main() -> None:
    client = EdisonClient(api_key=os.environ["EDISON_PLATFORM_API_KEY"])
    tasks = json.loads(TASKS.read_text())
    if KEY in tasks:
        print("already submitted")
        return
    file_ids = []
    for rel in FILES:
        file_ids.append(client.upload_file(str(ROOT / rel)))
        print("uploaded", rel)
    job, query = QUERIES[KEY]
    task_id = client.create_task(task_data=TaskRequest(name=getattr(JobNames, job), query=query), files=file_ids)
    tasks[KEY] = str(task_id)
    TASKS.write_text(json.dumps(tasks, indent=2) + "\n")
    print("submitted", KEY)


if __name__ == "__main__":
    main()
