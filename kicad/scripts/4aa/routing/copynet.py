import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); s=pcbnew.LoadBoard(sys.argv[3]); FM=pcbnew.FromMM
net=sys.argv[4]; N=b.FindNet(net)
obs={L:[] for L in (pcbnew.F_Cu,pcbnew.B_Cu)}
for L in obs:
    for t in b.GetTracks():
        if t.GetNetname()!=net and t.IsOnLayer(L): obs[L].append(t.GetEffectiveShape(L))
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetNetname()!=net and p.IsOnLayer(L): obs[L].append(p.GetEffectiveShape(L))
            if p.HasHole() and p.GetNetname()!=net: obs[L].append(p.GetEffectiveHoleShape())
add=0; skip=0
for t in s.GetTracks():
    if t.GetNetname()!=net: continue
    Ls=[L for L in obs if t.IsOnLayer(L)]
    if any(t.GetEffectiveShape(L).Collide(o,FM(0.2)) for L in Ls for o in obs[L]): skip+=1; continue
    n=t.Duplicate(); n.SetParent(b); n.SetNet(N); b.Add(n); add+=1
print('added',add,'skipped',skip); b.Save(sys.argv[2])
