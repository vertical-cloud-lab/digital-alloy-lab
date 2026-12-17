# Session tools for the subsystem studies (issue 522)

Copies of the helpers the six parallel studies used on the runner, kept for the record. In the session they lived
in `/tmp/dal-tools/`; the paths inside them are the session's.

| File | What it does |
|---|---|
| [`pi_fetch.py`](pi_fetch.py) | reads one public page through the lab Pi's SOCKS tunnel (CLAUDE.md, the Onshape section's rig, started once on its own display and ports), one page at a time behind a lock, logs every read, and stops at a bot check (one screenshot, exit 4, no retry) |
| [`heavy.py`](heavy.py) | a two-slot queue so that at most two heavy jobs (simulations, the fast-track model) run at once on the 4-vCPU runner |
| [`lint.py`](lint.py) | runs `custom-ded/check_all.py`'s three lints (US spelling, prose prices rounded to $500, contacts) on one folder, without writing `check_all.md` |

The brief every study worked from is [`../BRIEF.md`](../BRIEF.md) (the commit-trailer line is shortened there).
