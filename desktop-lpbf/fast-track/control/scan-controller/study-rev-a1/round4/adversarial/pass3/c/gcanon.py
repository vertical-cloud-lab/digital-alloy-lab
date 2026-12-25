import re, sys, collections
def canon(path):
    txt = open(path).read()
    defs = {}; cur=None; x=y=0; mode='G01'; objs=collections.Counter(); region=None; pol='D'
    for m in re.finditer(r'%([^%]*)%|([^*%\n]*)\*', txt):
        if m.group(1) is not None:
            ext = m.group(1)
            for blk in ext.split('*'):
                blk=blk.strip()
                md = re.match(r'ADD(\d+)(.*)', blk)
                if md: defs[int(md.group(1))]=md.group(2)
                if blk.startswith('LP'): pol=blk[2]
            continue
        tok = m.group(2).strip()
        if not tok or tok.startswith('G04'): continue
        if tok=='G36': region=[]; continue
        if tok=='G37': objs[('REG',pol,tuple(region))]+=1; region=None; continue
        if tok in ('G01','G02','G03'): mode=tok; continue
        if tok=='G75': continue
        md = re.fullmatch(r'D(\d+)', tok)
        if md and int(md.group(1))>=10: cur=int(md.group(1)); continue
        mc = re.match(r'(G0[123])?(?:X(-?\d+))?(?:Y(-?\d+))?(?:I(-?\d+))?(?:J(-?\d+))?D0?([123])$', tok)
        if mc:
            if mc.group(1): mode=mc.group(1)
            nx = int(mc.group(2)) if mc.group(2) else x; ny = int(mc.group(3)) if mc.group(3) else y
            i = mc.group(4); j = mc.group(5); op = mc.group(6)
            if region is not None:
                region.append((mode, op, nx, ny, i, j))
            elif op=='3': objs[('FL',pol,defs.get(cur),nx,ny)]+=1
            elif op=='1':
                a=(x,y); b=(nx,ny)
                key = ('LN',pol,defs.get(cur),mode,x,y,nx,ny,i,j) if mode!='G01' else ('LN',pol,defs.get(cur),mode)+tuple(sorted([a,b]))
                objs[key]+=1
            x,y=nx,ny
    return objs
a = canon(sys.argv[1]); b = canon(sys.argv[2])
print(sys.argv[2].split('/')[-1], 'objects', sum(a.values()), sum(b.values()), 'only old', sum((a-b).values()), 'only new', sum((b-a).values()))
if len(sys.argv)>3:
    for k,v in list((a-b).items())[:30]: print('  old-only', v, k)
    for k,v in list((b-a).items())[:30]: print('  new-only', v, k)
