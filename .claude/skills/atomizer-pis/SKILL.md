---
name: atomizer-pis
description: "SSH to the atomizer camera Raspberry Pis (control panel, HMI, full-room livestream) over Tailscale: PANEL_CAM_/HMI_CAM_/ROOM_CAM_ variables, rpicam-still stills, how CI joins the tailnet, what the tailscale-policy allows, the Tailscale check workflow, and adding a Pi. Use for any task touching these Pis."
---

# The atomizer camera Pis (`rpi-5-3ray`, `rpi-5-6ktj`, `rpi-zero2w-ex3f`) over Tailscale

The rules in the root `CLAUDE.md` section of the same name always apply; this file has the full procedure.

Three Raspberry Pis are on the lab tailnet, and their variables are named for what each one
watches:

| Role | Hostname / login / sudo password | Tag |
|---|---|---|
| Atomizer control panel | `PANEL_CAM_HOSTNAME` / `PANEL_CAM_USERNAME` / `PANEL_CAM_PASSWORD` | `tag:rpi-5-3ray` |
| Atomizer HMI | `HMI_CAM_HOSTNAME` / `HMI_CAM_USERNAME` / `HMI_CAM_PASSWORD` | `tag:rpi-5-6ktj` |
| Full-room livestream (formerly the OT-2 stream cam) | `ROOM_CAM_HOSTNAME` / `ROOM_CAM_USERNAME` / `ROOM_CAM_PASSWORD` | `tag:rpi-zero2w-ex3f` |

Hostnames and usernames are repo variables, passwords are secrets. If a Pi is repurposed, rename
its variables; its hostname and tag stay. The panel and HMI Pis are for grabbing a still on
demand (`rpicam-still` over SSH) to read the panel or HMI; **do not attach those images to
issues or PRs unless asked**, since this repo is public. The room camera also carries
`tag:ot2-stream-cam`, which tensegrity-optimization CI still uses to reach it. **This repo is public: never print a hostname, username, password, or a Pi's IP or MAC
addresses in comments, commits, or logs.** Treat them as shared lab hardware.
Inspect read-only first (`systemctl status`, `journalctl`, `crontab -l`) before changing
anything, and restart services only when necessary. Changes made on the Pi (packages, systemd
units, udev rules, cron, config) do not live in this repo, so record them in this repo's docs so they can be
reproduced.

**How CI gets on the tailnet.** `claude.yml`'s `Connect to Tailscale` step joins every session
as an ephemeral node carrying `tag:rpi-5-3ray`, `tag:rpi-5-6ktj` and `tag:rpi-zero2w-ex3f`, so
you are already on the tailnet; run
`tailscale status` to confirm, and do not run `tailscale up` or mint keys yourself. The step
uses a Tailscale **federated identity** (GitHub OIDC), so no Tailscale secret is stored:
Tailscale checks the job's OIDC subject against
`repo:vertical-cloud-lab@228975003/digital-alloy-lab@1421253647:*` (GitHub's immutable subject
format, with org and repo IDs) and issues a key carrying exactly `tag:rpi-5-3ray`,
`tag:rpi-5-6ktj` and `tag:rpi-zero2w-ex3f`. **The identity issues keys only for its exact tag
set**, so every workflow's `tags:` must list all three; adding a Pi means a tailscale-policy PR for its tag, tagging the device,
then, back to back, adding the tag to the trust credential and to `tags:` in both workflows.
`TS_OAUTH_CLIENT_ID` and `TS_AUDIENCE` are stored as secrets, though Tailscale says neither is
secret. The step has `continue-on-error`, so if `tailscale status` fails, check that step's log
before anything else. The manual **Tailscale check** workflow (`tailscale-check.yml`) is the
read-only proof of the whole path: it joins, prints the runner's tags, checks each Pi's
`tcp:22`, and logs in over SSH to each Pi whose `*_USERNAME` is set.

**What the policy allows.** The policy lives in
[`vertical-cloud-lab/tailscale-policy`](https://github.com/vertical-cloud-lab/tailscale-policy)
(`policy.hujson`, edited by PR). CI may reach each Pi on `tcp:22` only, and Tailscale SSH
accepts it as a non-root user; use `sudo` on the Pi for root. The Pis cannot reach each other. A service on a Pi (a web UI, a stream) is unreachable from a runner until a port is added
to its tag's grant, so bind new services to `127.0.0.1` and reach them over SSH. Keep
`tag:tailscale-ssh` off these Pis: its `check` rule would give every tailnet member root.

**Connecting.** Tailscale SSH is authorized by the policy, not by keys:

```bash
ssh -o BatchMode=yes -o StrictHostKeyChecking=accept-new "$PANEL_CAM_USERNAME@$PANEL_CAM_HOSTNAME" 'hostname >/dev/null && uptime -p && id -un'
ssh -o BatchMode=yes -o StrictHostKeyChecking=accept-new "$HMI_CAM_USERNAME@$HMI_CAM_HOSTNAME" 'hostname >/dev/null && uptime -p && id -un'
ssh -o BatchMode=yes -o StrictHostKeyChecking=accept-new "$ROOM_CAM_USERNAME@$ROOM_CAM_HOSTNAME" 'hostname >/dev/null && uptime -p && id -un'
```

If SSH is refused (`tailnet policy does not permit you to SSH to this node`), the fix is a
policy or tag change only the tailnet admin can make; report it and stop. sudo is
password-gated: feed the password over stdin, and always pass `-k`, as in
`ssh … "sudo -S -k -p '' <cmd>" <<< "$PANEL_CAM_PASSWORD"`. Without `-k`, a credential cached by any
recent `sudo` (Raspberry Pi OS caches it globally for 15 minutes) lets sudo skip reading stdin,
and the password is then read by whatever runs next, for example as a shell command whose
"command not found" error echoes it back.
