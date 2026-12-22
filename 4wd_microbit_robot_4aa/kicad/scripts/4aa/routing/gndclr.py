import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); s=pcbnew.LoadBoard(sys.argv[3]); FM=pcbnew.FromMM
nets=sys.argv[4].split(',')
segs=[t for t in s.GetTracks() if t.GetNetname() in nets]
TR=list(b.GetTracks()); rm=[]
for t in TR:
    if t.GetNetname()!='GND': continue
    for L in (pcbnew.F_Cu,pcbnew.B_Cu):
        if not t.IsOnLayer(L): continue
        sh=t.GetEffectiveShape(L)
        if any(x.IsOnLayer(L) and x.GetEffectiveShape(L).Collide(sh,FM(0.2)) for x in segs): rm.append(t); break
for z in b.Zones(): z.UnFill()
for t in rm: b.Remove(t)
print('gnd removed',len(rm)); b.Save(sys.argv[2])
