"""Delete dead copper: prune.py board net ... (KiCad 9 python). Removes, again and again, track pieces that touch at most one other piece of their net."""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); LL = (pcbnew.F_Cu, pcbnew.B_Cu)
ends = lambda t: [t.GetPosition()] if t.GetClass() != 'PCB_TRACK' else [t.GetStart(), t.GetEnd()]
ends_ = lambda x: [x.GetPosition()] if x.GetClass() == 'PAD' else ends(x)
for net in sys.argv[2:]:
    T = [t for t in b.GetTracks() if t.GetNetname() == net]; N = T + [p for p in b.GetPads() if p.GetNetname() == net]
    adj = [set() for _ in N]; bb = [x.GetBoundingBox() for x in N]
    for i in range(len(T)):
        for j in range(len(N)):
            if i == j or not bb[i].Intersects(bb[j]): continue
            for L in LL:
                if N[i].IsOnLayer(L) and N[j].IsOnLayer(L) and any(N[j].GetEffectiveShape(L).Collide(q, 1000) for q in ends(N[i])): adj[i].add(j); adj[j].add(i); break
    live = set(range(len(N)))
    while True:
        leaf = [i for i in live if i < len(T) and len(adj[i] & live) <= 1]
        if not leaf: break
        live -= set(leaf)
    dead = [T[i] for i in range(len(T)) if i not in live]
    for t in dead: b.Delete(t)
    keep = [N[i] for i in range(len(N)) if i in live]; short = 0
    for t in [x for x in keep if x.GetClass() == 'PCB_TRACK']:         # a bare end running past its last joint: cut back to the joint
        L = t.GetLayer(); o = [x for x in keep if x is not t and x.IsOnLayer(L) and x.GetBoundingBox().Intersects(t.GetBoundingBox())]
        a, c = t.GetStart(), t.GetEnd(); L2 = (c.x - a.x) ** 2 + (c.y - a.y) ** 2
        bare = [not any(x.GetEffectiveShape(L).Collide(q, 1000) for x in o) for q in (a, c)]
        if not L2 or sum(bare) != 1: continue
        f = [((q.x - a.x) * (c.x - a.x) + (q.y - a.y) * (c.y - a.y)) / L2 for x in o for q in ends_(x) if t.GetEffectiveShape(L).Collide(q, 1000)]
        if not f: continue
        k = max(0, min(f)) if bare[0] else min(1, max(f)); q = pcbnew.VECTOR2I(round(a.x + k * (c.x - a.x)), round(a.y + k * (c.y - a.y)))
        (t.SetStart if bare[0] else t.SetEnd)(q); short += 1
    print(net, 'pruned', len(dead), 'shortened', short)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(sys.argv[1], b)
