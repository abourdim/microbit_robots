import sys, math, collections, json
import pcbnew
sys.path.insert(0, '.')
from place_opt import mst_edges, crossings
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
nets = collections.defaultdict(list)
for fp in b.GetFootprints():
    for pad in fp.Pads():
        n = pad.GetNetname()
        if not n or n == 'GND' or n.startswith('unconnected-'): continue
        q = pad.GetPosition(); nets[n].append((mm(q.x)-100, mm(q.y)-100, fp.GetReference()))
edges = []
for n, pts in nets.items():
    P = list(dict.fromkeys((x, y) for x, y, _ in pts)); who = {(x, y): r for x, y, r in pts}
    for a, c in mst_edges(P):
        edges.append((math.dist(a, c), n, who[a], who[c], a, c))
tot = sum(e[0] for e in edges)
print('total %.0f mm, %d edges' % (tot, len(edges)))
bynet = collections.Counter()
for e in edges: bynet[e[1]] += e[0]
print('top nets:', [(n, round(v)) for n, v in bynet.most_common(25)])
pair = collections.Counter()
for d, n, a, c, *_ in edges:
    if a != c: pair[tuple(sorted((a, c)))] += d
print('top part pairs:', [(k, round(v)) for k, v in pair.most_common(30)])
byref = collections.Counter()
for d, n, a, c, *_ in edges:
    byref[a] += d / 2; byref[c] += d / 2
print('top parts:', [(k, round(v)) for k, v in byref.most_common(30)])
# crossings per part pair group
segs = [(e[1], (e[4], e[5])) for e in edges]
print('crossings', crossings(segs))
