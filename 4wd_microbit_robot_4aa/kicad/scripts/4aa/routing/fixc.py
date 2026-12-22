import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); FM=pcbnew.FromMM
j3=b.FindFootprintByReference('J3'); n=0
holes=[p.GetEffectiveHoleShape() for p in j3.Pads() if p.HasHole()]
for t in list(b.GetTracks()):
    if t.GetNetname()=='VSYS' and t.GetClass()=='PCB_TRACK' and any(h.Collide(t.GetEffectiveShape(t.GetLayer()),FM(0.6)) for h in holes): b.Delete(t); n+=1
for r,pn in (('J1','2'),('J3','2')):
    for p in b.FindFootprintByReference(r).Pads():
        if p.GetNumber()==pn: p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
print('ripped',n); b.Save(sys.argv[2])
