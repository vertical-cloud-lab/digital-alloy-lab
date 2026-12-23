import json, sys, xml.etree.ElementTree as ET
t = ET.parse(sys.argv[1]).getroot()
comps = {}
for c in t.find('components'):
    ref = c.get('ref')
    d = {'value': (c.findtext('value') or ''), 'footprint': (c.findtext('footprint') or ''), 'fields': {}}
    f = c.find('fields')
    if f is not None:
        for fl in f:
            d['fields'][fl.get('name')] = fl.text or ''
    for p in c.findall('property'):
        d['fields'].setdefault(p.get('name'), p.get('value'))
    ls = c.find('libsource')
    d['lib'] = (ls.get('lib') + ':' + ls.get('part')) if ls is not None else ''
    d['sheet'] = (c.find('sheetpath').get('names') if c.find('sheetpath') is not None else '')
    d['pins'] = {}
    comps[ref] = d
nets = {}
for n in t.find('nets'):
    name = n.get('name')
    nodes = []
    for nd in n.findall('node'):
        ref, pin = nd.get('ref'), nd.get('pin')
        nodes.append([ref, pin])
        if ref in comps:
            comps[ref]['pins'][pin] = {'net': name, 'function': nd.get('pinfunction') or '', 'type': nd.get('pintype') or ''}
    nets[name] = nodes
json.dump({'components': comps, 'nets': nets}, open(sys.argv[2], 'w'), indent=1, sort_keys=True)
print(len(comps), 'components;', len(nets), 'nets')
