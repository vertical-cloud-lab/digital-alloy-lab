#!/bin/sh
# systemd-shutdown runs this just before the kernel's reboot (PR 258, digital-alloy-lab, 2026-12-23).
# Everything is stopped and unmounted by now, so only the console and ramoops (pstore) can record what follows.
# 1. Log each device's shutdown (initcall_debug) and print every kernel message to the console, so the console
#    log that ramoops keeps shows where a hung reboot stopped.
# 2. A dead man's switch: if the kernel hasn't reset the Pi within 60 s, reset it with sysrq b, which skips the
#    rest of the kernel's device shutdown. watchdog.stop_on_reboot=0 in cmdline.txt also keeps the hardware
#    watchdog (RebootWatchdogSec, 2 min) running through this step.
[ "$1" = reboot ] || exit 0
echo "reboot-guard: $(cut -d' ' -f1 /proc/uptime) s up, remaining processes: $(ls /proc | grep -c '^[0-9]')" > /dev/kmsg
echo 1 > /sys/module/kernel/parameters/initcall_debug
echo 8 > /proc/sys/kernel/printk
setsid sh -c 'sleep 60; echo "reboot-guard: no reset 60 s after reboot(), forcing one (sysrq b)" > /dev/kmsg; echo b > /proc/sysrq-trigger' </dev/null >/dev/null 2>&1 &
exit 0
