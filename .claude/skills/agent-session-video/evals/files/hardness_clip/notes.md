# Newsletter clip: agent-run hardness map (Thu Nov 19)

Run: FSW 6061 cross-section (sample FSW-6061-07), one row of 25 Vickers indents across the weld, run by Codex through hvlab. P09 failed the auto-measure (pore) and the agent re-indented it as P09b on its own. That's the bit I want people to see.

Where it goes: department newsletter + the lab YouTube channel (both public).
What I want: 60-90 s, 1920x1080, 30 fps. Codex terminal on the left, phone video of the tester on the right, a strip along the bottom with the tester log lines as they happen. P09 failing and the agent re-indenting it in real time, everything else sped up. No sound needed (comms will put music under it).

Files
- 2026-11-19 13-58-40.mkv: OBS, MacBook screen. I paused OBS for a few minutes while I put the tester token in place in another terminal, so the token wouldn't be on video. Didn't note the times.
- IMG_4472.MOV: iPhone 15 Pro on a clamp on the tester table, pointed at the stage and turret; the HVLink monitor is at the left edge of the frame. I only started filming partway through the run.
- tester_log.txt: exported from HVLink on the tester PC. That PC isn't on the network, but I think its clock is fine.
- rollout-2026-11-19T13-59-02-....jsonl: the Codex session, from ~/.codex/sessions/2026/11/19/
- screen_frame_reads.csv, phone_frame_reads.csv: things I read off frames (frame numbers and pts from ffmpeg showinfo).
- phone_motion.csv: per-second motion energy of the phone video (mean absolute frame difference of luma, 8-bit scale) and the number of frames in each second.
- ffprobe_*.json: ffprobe -show_format -show_streams for both videos.

My first idea for syncing: screen time = clock time - 13:58:40 (from the OBS file name), phone time = clock time - 14:07:41 (creation time), and the log times are clock times.

Don't render anything. I want the plan and the commands; I'll run them on the lab iMac (Homebrew ffmpeg 7.1, built with libzimg and libass).
Make sure nothing private ends up in the clip.
