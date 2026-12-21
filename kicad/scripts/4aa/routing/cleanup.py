import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); FM=pcbnew.FromMM; M=pcbnew.ToMM
vias=[t for t in b.GetTracks() if t.GetClass()=='PCB_VIA']
tracks=[t for t in b.GetTracks() if t.GetClass()=='PCB_TRACK']
gone=set(); n=0
for i,v in enumerate(vias):
    if id(v) in gone: continue
    for w in vias[i+1:]:
        if id(w) in gone or w.GetNetCode()!=v.GetNetCode(): continue
        if (w.GetPosition()-v.GetPosition()).EuclideanNorm()<FM(0.9):
            for t in tracks:
                if t.GetNetCode()!=v.GetNetCode(): continue
                if (t.GetStart()-w.GetPosition()).EuclideanNorm()<FM(0.01): t.SetStart(v.GetPosition())
                if (t.GetEnd()-w.GetPosition()).EuclideanNorm()<FM(0.01): t.SetEnd(v.GetPosition())
            gone.add(id(w)); b.Delete(w); n+=1
print('merged vias',n)
# dangling stubs
for it in range(10):
    tracks=[t for t in b.GetTracks() if t.GetClass()=='PCB_TRACK']
    vias=[t for t in b.GetTracks() if t.GetClass()=='PCB_VIA']
    pads=[p for f in b.GetFootprints() for p in f.Pads()]
    rm=[]
    for t in tracks:
        if t.GetLength()<FM(0.001): rm.append(t); continue
        for e in (t.GetStart(),t.GetEnd()):
            ok=any(p.GetNetCode()==t.GetNetCode() and p.IsOnLayer(t.GetLayer()) and p.HitTest(e) for p in pads) or \
               any(v.GetNetCode()==t.GetNetCode() and v.HitTest(e) for v in vias) or \
               any(o is not t and o.GetNetCode()==t.GetNetCode() and o.GetLayer()==t.GetLayer() and o.HitTest(e) for o in tracks)
            if not ok and t.GetNetname()!='GND': rm.append(t); break
    for t in rm: b.Delete(t)
    print('removed stubs',len(rm))
    if not rm: break
f=b.FindFootprintByReference('SW1')
for p in f.Pads():
    if p.GetNumber()=='2':
        ni=b.FindNet('unconnected-(SW1-Pad2)')
        if not ni: ni=pcbnew.NETINFO_ITEM(b,'unconnected-(SW1-Pad2)'); b.Add(ni)
        p.SetNet(ni)
n=b.FindNet('Net-(U5-REFin/REFout)')
if n: n.SetNetname('Net-(U5-REFin{slash}REFout)')
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(sys.argv[2])
