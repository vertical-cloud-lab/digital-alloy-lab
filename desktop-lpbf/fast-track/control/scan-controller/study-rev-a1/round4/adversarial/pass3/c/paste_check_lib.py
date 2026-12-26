import re
def parse_flashes(path):
    txt = open(path).read()
    fl = []
    cur = None
    x = y = 0
    for m in re.finditer(r'(%[^%]*%)|([^*%]*)\*', txt):
        tok = m.group(1) or m.group(2)
        if tok is None: continue
        tok = tok.strip()
        if tok.startswith('%'): continue
        md = re.fullmatch(r'D(\d+)', tok)
        if md and int(md.group(1)) >= 10: cur = int(md.group(1)); continue
        mc = re.match(r'(?:G0?1)?(?:X(-?\d+))?(?:Y(-?\d+))?(?:I-?\d+)?(?:J-?\d+)?D0?([123])$', tok)
        if mc:
            if mc.group(1) is not None: x = int(mc.group(1))
            if mc.group(2) is not None: y = int(mc.group(2))
            if mc.group(3) == '3': fl.append((cur, x/1e6, -y/1e6))
    return fl
