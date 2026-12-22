import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); FM=pcbnew.FromMM; M=pcbnew.ToMM; V=pcbnew.VECTOR2I
region=pcbnew.BOX2I(V(FM(90.5),FM(93.5)),V(FM(11),FM(26)))
fps=[b.FindFootprintByReference(r) for r in ('J3','J1','SW1')]
padsh=[(p.GetEffectiveShape(L),L) for f in fps for p in f.Pads() for L in (pcbnew.F_Cu,pcbnew.B_Cu) if p.IsOnLayer(L)]
holes=[p.GetEffectiveHoleShape() for f in fps for p in f.Pads() if p.HasHole()]
nets=set(); n=0
for t in list(b.GetTracks()):
    nm=t.GetNetname()
    kill=nm in ('/BAT_RAW','/PWR_G')
    if not kill and t.GetBoundingBox().Intersects(region):
        if nm=='GND': kill=True
        else:
            for sh,L in padsh:
                if t.IsOnLayer(L) and sh.Collide(t.GetEffectiveShape(L),FM(0.2)): kill=True;break
            if not kill and any(h.Collide(t.GetEffectiveShape(t.GetLayer() if t.GetClass()!='PCB_VIA' else pcbnew.F_Cu),FM(0.25)) for h in holes): kill=True
    if kill:
        if nm!='GND': nets.add(nm)
        b.Delete(t); n+=1
print('ripped',n,sorted(nets)); b.Save(sys.argv[2]); open('rip_nets.txt','w').write('\n'.join(sorted(nets-{'/BAT_RAW','VSYS'})))
