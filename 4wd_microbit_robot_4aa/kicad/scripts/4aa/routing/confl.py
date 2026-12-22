import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); FM=pcbnew.FromMM; M=pcbnew.ToMM
R=set(open(sys.argv[3]).read().split('\n'))
TR=list(b.GetTracks())
obs={L:[] for L in (pcbnew.F_Cu,pcbnew.B_Cu)}
for L in obs:
    for t in TR:
        if t.IsOnLayer(L): obs[L].append((t.GetNetname(),t.GetEffectiveShape(L),id(t)))
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.IsOnLayer(L): obs[L].append((p.GetNetname(),p.GetEffectiveShape(L),0))
            if p.HasHole(): obs[L].append((p.GetNetname(),p.GetEffectiveHoleShape(),0))
bad=[]; nets=set()
for t in TR:
    n=t.GetNetname()
    if n not in R: continue
    for L in obs:
        if not t.IsOnLayer(L): continue
        sh=t.GetEffectiveShape(L)
        if any(on!=n and o.Collide(sh,FM(0.2)) for on,o,_ in obs[L]):
            bad.append(t); nets.add(n); break
for z in b.Zones(): z.UnFill()
for t in bad: b.Remove(t)
print('removed',len(bad),'nets',' '.join(sorted(nets)))
open('confl_nets.txt','w').write('\n'.join(sorted(nets)))
b.Save(sys.argv[2])
