# The panel Pi's stream: the broadcast liveness check

The panel Pi (`tag:rpi-5-3ray`, `PANEL_CAM_*`) streams the atomizer's control panel to YouTube with robot-arms'
`livestream/device.py`
([vertical-cloud-lab/robot-arms PR 81](https://github.com/vertical-cloud-lab/robot-arms/pull/81), `b45ba0e`),
as `picam-stream@panel.service`, from `~/picam-stream`. Its stream is unlisted and titled `rePowder panel cam`.

[`device-live-check.patch`](device-live-check.patch) gives it the same check as camhub's streams
([camhub's README](../camhub/README.md#is-the-broadcast-still-live)): YouTube can end a broadcast while video
still reaches it, as it did on 23 December, so the stream checks its broadcast's public page and replaces one that
has ended. It uses [`../camhub/ytlive.py`](../camhub/ytlive.py), copied next to `device.py`.

What the patch changes in `device.py`:

- **Before going back to a saved broadcast** after a restart, it checks it. If two checks 30 s apart say it has
  ended, it starts a new one; any other answer, a failed check included, keeps it.
- **While streaming**, a thread checks every 3 minutes (`LIVE_CHECK_SEC`). A broadcast that has ended is replaced
  without the program exiting: it stops sending to it, asks the Lambda for a new one and logs
  `Replaced broadcast <old>, which had ended, with broadcast <new>`.
- **Refused requests are spaced out** in the program (`CREATE_RETRY_SEC`, 10 min, doubling to
  `CREATE_RETRY_MAX_SEC`, 2 h), and the count is kept in `pacer-<instance>.json` next to `device.py`, so a
  restart doesn't reset it. Before, a refused request made `device.py` exit; systemd started it again 30 s later,
  and after 6 tries in an hour it gave up until someone restarted it.
- A request that never reached the Lambda (no network) is tried again in 30 s, then up to 5 min, as before, and
  doesn't count against the pacer.
- A private broadcast isn't checked, since its page needs a login.

All of it can be set in `my_secrets_<instance>.py`: `LIVE_CHECK_SEC` (0 turns the check off), `LIVE_CONFIRM_SEC`,
`CREATE_RETRY_SEC`, `CREATE_RETRY_MAX_SEC` and `PACER_STATE`.

The patch belongs in robot-arms PR 81 too. It applies to `b45ba0e`, which is still that PR's head:

```bash
cd robot-arms && git apply ../digital-alloy-lab/atomizer-viewport-cameras/panel-stream/device-live-check.patch
cp ../digital-alloy-lab/atomizer-viewport-cameras/camhub/ytlive.py livestream/
```

## Testing

[`test_device.py`](test_device.py) runs the patched `device.py` against the fake YouTube and fake Lambda from
`../camhub/test_ytlive.py`: a saved broadcast that is live, one that has ended, failed checks (a bot check, HTTP
429, a consent page, no network), refused requests, and a broadcast that ends while the stream runs. It needs
numpy, OpenCV and requests.

```bash
python3 test_device.py path/to/patched/device.py
```

## On the panel Pi, 25 December

- `~/picam-stream/device.py` is `b45ba0e` with this patch (sha256 starts `ed1545cd`). The original is kept as
  `device.py.bak-2026-12-25` (`9c07c8c0`).
- `~/picam-stream/ytlive.py` is `../camhub/ytlive.py` (`384ef665`).
- `pacer-panel.json` appears there when a request is refused or a broadcast ends, and `broadcast-panel.json.ended`
  when a broadcast is retired.
- `picam-stream@panel.service` was restarted three times. Each time it checked its saved broadcast, found it live,
  and went back to it.

To undo: `cd ~/picam-stream && cp device.py.bak-2026-12-25 device.py && rm ytlive.py`, then
`sudo systemctl restart picam-stream@panel`.

The test on this Pi is in the [viewer README](../viewer/README.md#all-three-pis-25-december-is-the-broadcast-still-live).
