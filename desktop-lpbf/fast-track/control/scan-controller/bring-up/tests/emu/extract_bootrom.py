#!/usr/bin/env python3
"""Read rp2040js's demo/bootrom.ts (the RP2040 B1 bootrom as a Uint32Array literal) as data and write a 16 KB binary.
usage: python3 -I extract_bootrom.py path/to/bootrom.ts out.bin"""
import hashlib, re, struct, sys
text = open(sys.argv[1]).read()
body = text[text.index("new Uint32Array([") + len("new Uint32Array(["):text.index("]);")]
words = [int(w, 16) for w in re.findall(r"0x[0-9a-fA-F]+", body)]
assert len(words) == 4096, len(words)
data = struct.pack("<4096I", *words)
open(sys.argv[2], "wb").write(data)
print(len(data), hashlib.sha256(data).hexdigest())
