# Round 2 (figure A's satellite precedent check): refused by Edison

`EDISON_ROUND=2 python run_edison.py submit` asks Edison's precedent job whether satellite capture has been
measured against particle size across alloy families in atomized powder (`Q_PRECEDENT_SATELLITES` in
`run_edison.py`). Edison refused the task both times it was submitted on 2026-12-15, so no task was created
and `_task_ids_round2.json` does not exist:

| Submitted (UTC) | Result |
|---|---|
| about 19:23 | `HTTP 402 Payment Required` from the task endpoint |
| 19:53 | `httpx.HTTPStatusError: Client error '402 Payment Required' for url 'https://api.platform.edisonscientific.com/v0.1/crows'` |

The claim stays marked "not checked" in the README until the query is run.
