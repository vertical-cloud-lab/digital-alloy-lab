"""Minimal HTTP CONNECT proxy that forwards every tunnel through a local SOCKS5 proxy.

Usage: python connect2socks.py LISTEN_PORT SOCKS_PORT RATE_BYTES_PER_S

Used so that ffmpeg (which speaks HTTP proxies, not SOCKS) and yt-dlp both leave
through the same SSH SOCKS tunnel. The downstream rate is capped across all
tunnels so a small Pi relaying the traffic keeps bandwidth for its own work.
"""
import asyncio
import struct
import sys
import time

LISTEN_PORT, SOCKS_PORT, RATE = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])


class Bucket:
    def __init__(self, rate):
        self.rate, self.tokens, self.t = rate, rate, time.monotonic()

    async def take(self, n):
        if self.rate <= 0:
            return
        now = time.monotonic()
        self.tokens = min(self.rate, self.tokens + (now - self.t) * self.rate)
        self.t = now
        self.tokens -= n
        if self.tokens < 0:
            await asyncio.sleep(-self.tokens / self.rate)


BUCKET = Bucket(RATE)
STATS = {"tunnels": 0, "down": 0, "up": 0}


async def socks_open(host, port):
    r, w = await asyncio.open_connection("127.0.0.1", SOCKS_PORT)
    w.write(b"\x05\x01\x00")
    await w.drain()
    if await r.readexactly(2) != b"\x05\x00":
        raise OSError("SOCKS auth refused")
    h = host.encode()
    w.write(b"\x05\x01\x00\x03" + bytes([len(h)]) + h + struct.pack(">H", port))
    await w.drain()
    rep = await r.readexactly(4)
    if rep[1] != 0:
        raise OSError(f"SOCKS connect failed, code {rep[1]}")
    atyp = rep[3]
    n = 4 if atyp == 1 else 16 if atyp == 4 else (await r.readexactly(1))[0]
    await r.readexactly(n + 2)
    return r, w


async def pipe(r, w, limited, key):
    try:
        while True:
            data = await r.read(65536)
            if not data:
                break
            if limited:
                await BUCKET.take(len(data))
            STATS[key] += len(data)
            w.write(data)
            await w.drain()
    except Exception:
        pass
    finally:
        try:
            w.close()
        except Exception:
            pass


async def handle(cr, cw):
    try:
        head = await cr.readuntil(b"\r\n\r\n")
        method, target, _ = head.split(b"\r\n", 1)[0].decode().split(" ", 2)
        if method.upper() != "CONNECT":
            cw.write(b"HTTP/1.1 405 Method Not Allowed\r\nContent-Length: 0\r\n\r\n")
            await cw.drain()
            cw.close()
            return
        host, port = target.rsplit(":", 1)
        sr, sw = await socks_open(host.strip("[]"), int(port))
        cw.write(b"HTTP/1.1 200 Connection established\r\n\r\n")
        await cw.drain()
        STATS["tunnels"] += 1
        await asyncio.gather(pipe(cr, sw, False, "up"), pipe(sr, cw, True, "down"))
    except Exception:
        try:
            cw.write(b"HTTP/1.1 502 Bad Gateway\r\nContent-Length: 0\r\n\r\n")
            await cw.drain()
            cw.close()
        except Exception:
            pass


async def report():
    while True:
        await asyncio.sleep(30)
        print(f"tunnels={STATS['tunnels']} down={STATS['down']/1e6:.1f}MB up={STATS['up']/1e6:.2f}MB", flush=True)


async def main():
    server = await asyncio.start_server(handle, "127.0.0.1", LISTEN_PORT)
    print(f"listening on 127.0.0.1:{LISTEN_PORT}, via SOCKS 127.0.0.1:{SOCKS_PORT}, cap {RATE/1e6:.2f} MB/s", flush=True)
    asyncio.create_task(report())
    async with server:
        await server.serve_forever()


asyncio.run(main())
