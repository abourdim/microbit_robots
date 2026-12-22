"""what KiCad's Annotate + Update PCB from Schematic do, without a window:
update_pcb.py board.kicad_pcb netlist.net out.kicad_pcb   (netlist: kicad-cli sch export netlist; KiCad python)
References are kept; a missing or double one stops the run. Pads the symbol does not have get no net."""
import pcbnew, sys, os, re
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sexp_min import parse, kids
b = pcbnew.LoadBoard(sys.argv[1]); t = parse(open(sys.argv[2]).read()); t = t[0] if t[0][0] == 'export' else t
comps = {}; refs = Counter()
for c in kids(kids(t, 'components')[0], 'comp'):
    r = kids(c, 'ref')[0][1]; refs[r] += 1; comps[r] = c
bad = [r for r, n in refs.items() if n > 1 or not re.search(r'\d$', r)]
if bad: sys.exit('not annotated or double: %s' % bad)
pin = {}
for n in kids(kids(t, 'nets')[0], 'net'):
    for k in kids(n, 'node'): pin[kids(k, 'ref')[0][1], kids(k, 'pin')[0][1]] = kids(n, 'name')[0][1]
fps = {f.GetReference(): f for f in b.GetFootprints()}; ch = []
for r, c in comps.items():
    f = fps.get(r)
    if not f: ch.append('MISSING on the board: ' + r); continue
    v = kids(c, 'value')[0][1]; fid = (kids(c, 'footprint') or [['', '']])[0][1]
    if f.GetValue() != v: ch.append('%s value %s -> %s' % (r, f.GetValue(), v)); f.SetValue(v)
    if fid and f.GetFPIDAsString() != fid:
        ch.append('%s footprint %s -> %s' % (r, f.GetFPIDAsString(), fid))
        if f.GetFPIDAsString().split(':')[-1] != fid.split(':')[-1]: sys.exit('swap this footprint by hand: ' + ch[-1])
        a, d = fid.split(':'); f.SetFPID(pcbnew.LIB_ID(a, d))
    old = dict(f.GetFieldsText())
    for d in kids((kids(c, 'fields') or [['fields']])[0], 'field'):  # LCSC, MPN and the other part fields
        k = kids(d, 'name')[0][1]; w = d[2] if len(d) > 2 and isinstance(d[2], str) else ''
        if k in ('Reference', 'Value', 'Footprint') or old.get(k, '') == w: continue
        ch.append('%s %s %s -> %s' % (r, k, old.get(k), w)); f.SetField(k, w)
        if k not in old: g = f.GetFieldByName(k); g.SetVisible(False); g.SetLayer(pcbnew.F_Fab)
    for p in f.Pads():
        n = pin.get((r, p.GetNumber()), '') if p.GetNumber() else ''
        if p.GetNetname() != n:
            ch.append('%s.%s net %s -> %s' % (r, p.GetNumber(), p.GetNetname(), n or 'none')); o = b.FindNet(n) if n else None
            if n and not o: o = pcbnew.NETINFO_ITEM(b, n); b.Add(o)
            p.SetNet(o) if n else p.SetNetCode(0)
extra = [r for r, f in fps.items() if r not in comps and any(p.GetNetname() for p in f.Pads())]
print('annotation ok: %d parts, none missing or double' % len(comps)); print('changes: %d' % len(ch)); print('\n'.join(ch)); print('only on the board:', extra)
pcbnew.SaveBoard(sys.argv[3], b)
