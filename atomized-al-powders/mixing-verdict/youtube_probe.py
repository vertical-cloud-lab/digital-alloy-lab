"""Open a lab YouTube video in the rig's headed Chrome and report what the player shows.

    python youtube_probe.py <video_id> <start_seconds> <screenshot.png>

Run it with the CLAUDE.md rig started (`rig.sh start`: Xvfb on :99, a SOCKS tunnel through a lab
Pi, Chrome with DevTools on 127.0.0.1:9222). It loads the watch page, waits, and prints whether the
page shows YouTube's bot check, plus the player's state (video size, qualities offered, any player
error). It takes one screenshot and clicks nothing.

If the player shows "Sign in to confirm you're not a bot", stop: that check asks for a Google
sign-in. Don't click through it, imitate a person's mouse, switch Pis or retry in a loop (CLAUDE.md,
bot checks). Ask for the original recording instead.

Dec 20, 2026 (issue 159), for part 2 of the Oct 2 run (of5-LhkX_VQ at 1410 s), with the tunnel
leaving through the CubXL Pi (AS6510, Brigham Young University), it printed:
    playerError: "Sign in to confirm you're not a bot / This helps protect our community"
    videoWidth 0, readyState 0, qualities []
"""
import json
import sys
import time

from playwright.sync_api import sync_playwright

CHECK_PHRASES = ["confirm you", "not a bot", "Sign in to confirm", "Before you continue",
                 "unusual traffic", "Video unavailable", "This video is private", "captcha"]


def main(vid: str, start: int, shot: str) -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        ctx = browser.contexts[0]
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(f"https://www.youtube.com/watch?v={vid}&t={start}s",
                  wait_until="domcontentloaded", timeout=60000)
        time.sleep(8)
        text = page.inner_text("body")[:4000].lower()
        flags = {k: k.lower() in text for k in CHECK_PHRASES}
        info = page.evaluate("""() => {
            const v = document.querySelector('video');
            const mp = document.getElementById('movie_player');
            const out = {url: location.href, title: document.title};
            if (v) Object.assign(out, {videoWidth: v.videoWidth, videoHeight: v.videoHeight,
                                       currentTime: v.currentTime, paused: v.paused,
                                       readyState: v.readyState});
            if (mp && mp.getAvailableQualityLevels) {
                out.qualities = mp.getAvailableQualityLevels();
                out.quality = mp.getPlaybackQuality();
                out.state = mp.getPlayerState();
                out.duration = mp.getDuration();
            }
            const err = document.querySelector('.ytp-error, yt-playability-error-supported-renderers');
            out.playerError = err ? err.innerText.slice(0, 300) : null;
            return out;
        }""")
        page.screenshot(path=shot)
        print(json.dumps({"flags": flags, "player": info}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), sys.argv[3])
