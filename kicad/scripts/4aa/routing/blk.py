import pcbnew,sys
M=pcbnew.ToMM; FM=pcbnew.FromMM
s=pcbnew.LoadBoard(sys.argv[2]); net=sys.argv[3]; ymin=float(sys.argv[4])
segs=[(t.GetLayer(),pcbnew.SHAPE_SEGMENT(t.GetStart(),t.GetEnd(),t.GetWidth()),t) for t in s.GetTracks() if t.GetNetname()==net and t.GetClass()=='PCB_TRACK' and max(M(t.GetStart().y),M(t.GetEnd().y))>ymin]
vias=[(t.GetPosition()) for t in s.GetTracks() if t.GetNetname()==net and t.GetClass()=='PCB_VIA' and M(t.GetPosition().y)>ymin]
b=pcbnew.LoadBoard(sys.argv[1])
obs=[]
for t in b.GetTracks():
    if t.GetNetname()==net: continue
    for L in (pcbnew.F_Cu,pcbnew.B_Cu):
        if t.IsOnLayer(L): obs.append((L,t.GetEffectiveShape(L),'%s %s %s'%(t.GetClass()[4:],t.GetNetname(),[round(M(v),2) for v in (t.GetStart().x,t.GetStart().y,t.GetEnd().x,t.GetEnd().y)])))
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetNetname()==net: continue
        for L in (pcbnew.F_Cu,pcbnew.B_Cu):
            if p.IsOnLayer(L): obs.append((L,p.GetEffectiveShape(L),'pad %s.%s %s'%(f.GetReference(),p.GetNumber(),p.GetNetname())))
for L,sh,t in segs:
    hits=[d for l,o,d in obs if l==L and o.Collide(sh,FM(0.2))]
    if hits: print(pcbnew.LayerName(L) if hasattr(pcbnew,'LayerName') else L,[round(M(v),2) for v in (t.GetStart().x,t.GetStart().y,t.GetEnd().x,t.GetEnd().y)],'->',hits[:4])
for v in vias:
    c=pcbnew.SHAPE_CIRCLE(v,FM(0.3))
    hits=[d for l,o,d in obs if o.Collide(c,FM(0.2))]
    if hits: print('via',round(M(v.x),2),round(M(v.y),2),'->',hits[:4])
