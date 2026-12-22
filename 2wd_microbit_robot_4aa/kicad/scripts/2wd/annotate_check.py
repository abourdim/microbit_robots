"""Annotation and schematic-to-board check, run before every DRC.
usage: annotate_check.py board.kicad_sch netlist.net board.kicad_pcb      (KiCad 9 python)
Lists missing (R?) and duplicate references, parts present on one side only, and pads whose net, or parts whose value, differ."""
import pcbnew, re, sys
from collections import Counter
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from sexp_min import parse, kids
sch, net, pcb = sys.argv[1:4]; bad = 0
def say(*a):
    global bad; bad += 1; print('  ANN', *a)
top = parse(open(sch, encoding='utf8').read()); units = Counter()
for s in kids(top, 'symbol'):
    ref = next(p[2] for p in kids(s, 'property') if p[1] == 'Reference')
    if ref.startswith('#'): continue
    if not re.search(r'\d$', ref): say('not annotated:', ref)
    u = kids(s, 'unit'); units[(ref, u[0][1] if u else '1')] += 1
for (r, u), n in units.items():
    if n > 1: say('duplicate reference:', r, 'unit', u)
nl = parse(open(net, encoding='utf8').read())
comps = {kids(c, 'ref')[0][1]: kids(c, 'value')[0][1] for c in kids(kids(nl, 'components')[0], 'comp')}
want = {(kids(q, 'ref')[0][1], kids(q, 'pin')[0][1]): kids(n, 'name')[0][1] for n in kids(kids(nl, 'nets')[0], 'net') for q in kids(n, 'node')}
b = pcbnew.LoadBoard(pcb); refs = Counter(f.GetReference() for f in b.GetFootprints())
for r in comps:
    if refs[r] != 1: say(r, 'on the board', refs[r], 'times')
for f in b.GetFootprints():
    r = f.GetReference()
    if f.GetPath().AsString() not in ('', '/') and r not in comps: say(r, 'is not in the schematic')
    if r in comps and f.GetValue() != comps[r]: say(r, 'value', f.GetValue(), '-> schematic', comps[r])
    for p in f.Pads():
        w = want.get((r, p.GetNumber()))
        if not w and p.GetNetname() and r in comps: say(r, 'pad', p.GetNumber(), p.GetNetname(), '-> no pin in the schematic, an update would clear it')
        if w and w != p.GetNetname(): say(r, 'pad', p.GetNumber(), p.GetNetname(), '-> schematic', w)
print('annotation and board match the schematic' if not bad else f'{bad} differences')
