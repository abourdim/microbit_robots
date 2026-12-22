import sys, math, json
import pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
parts = {p['ref']: p for p in json.load(open('parts.json'))}
F = {fp.GetReference(): fp for fp in b.GetFootprints()}
def pads(r): return [(mm(p.GetPosition().x)-100, mm(p.GetPosition().y)-100, p.GetNetname(), p.GetNumber()) for p in F[r].Pads()]
POWER = {'VSYS', '+3V3', 'VBUS'}
ICS = [r for r in parts if r[0] == 'U' and parts[r]['grp'] not in ('bar',) and r in F]
print('-- capacitors: distance from supply pad to the nearest same-net pin of an IC of the same group')
for r, p in sorted(parts.items()):
    if not r.startswith('C') or r not in F: continue
    nets = set(p['pins'].values())
    if 'GND' not in nets: continue
    sup = [n for n in nets if n != 'GND']
    if not sup: continue
    n = sup[0]
    ics = [u for u in F if u[0] in 'UL' and parts.get(u, {}).get('grp') == p['grp']]
    tgt = [(x, y, u) for u in ics for x, y, nn, _ in pads(u) if nn == n]
    if not tgt: continue
    cp = [(x, y) for x, y, nn, _ in pads(r) if nn == n][0]
    d, u = min((math.dist(cp, (x, y)), u) for x, y, u in tgt)
    print('  %-4s %-6s %-8s -> %-4s %5.1f mm %s' % (r, p['value'], n, u, d, '  <-- far' if d > 4 else ''))
def dist(a, b):
    A = [(x, y) for x, y, *_ in pads(a)]; B = [(x, y) for x, y, *_ in pads(b)]
    return min(math.dist(p, q) for p in A for q in B)
print('-- key pairs (closest pad to pad)')
for a, b_, why in [('U6', 'L1', 'buck-boost switch loop'), ('U3', 'J2', 'USB ESD at the connector'), ('U2', 'U3', 'USB D+/D- length'),
                   ('U4', 'J18', 'charger input'), ('U5', 'U4', 'protection'), ('U12', 'J9', 'motor FL'), ('U13', 'J10', 'motor FR'),
                   ('U14', 'J11', 'motor RL'), ('U15', 'J12', 'motor RR'), ('U2', 'U1', 'UART'), ('U21', 'J13', 'mux to bar')]:
    print('  %-4s %-4s %5.1f mm  %s' % (a, b_, dist(a, b_), why))
