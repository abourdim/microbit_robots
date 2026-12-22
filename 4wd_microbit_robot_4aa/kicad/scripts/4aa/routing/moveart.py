import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); FM=pcbnew.FromMM; M=pcbnew.ToMM; V=pcbnew.VECTOR2I
art=[d for d in b.GetDrawings() if d.GetLayer()==pcbnew.B_Mask]
bb=art[0].GetBoundingBox()
for d in art[1:]: bb.Merge(d.GetBoundingBox())
print('art',M(bb.GetLeft()),M(bb.GetTop()),M(bb.GetWidth()),M(bb.GetHeight()))
zb=[z for z in b.Zones() if z.GetNetname()=='GND' and z.GetLayer()==pcbnew.B_Cu][0]
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
fill=zb.GetFilledPolysList(pcbnew.B_Cu)
obs=[]
for t in b.GetTracks():
    if t.IsOnLayer(pcbnew.B_Cu) and t.GetNetname()!='GND': obs.append(t.GetBoundingBox())
for f in b.GetFootprints():
    for p in f.Pads():
        if p.IsOnLayer(pcbnew.B_Cu) and p.GetNetname()!='GND': obs.append(p.GetBoundingBox())
W,H=bb.GetWidth(),bb.GetHeight(); best=None
eb=b.GetBoardEdgesBoundingBox()
for dy in range(int(M(eb.GetTop()-bb.GetTop())),int(M(eb.GetBottom()-bb.GetBottom()))+1):
    for dx in range(int(M(eb.GetLeft()-bb.GetLeft())),int(M(eb.GetRight()-bb.GetRight()))+1):
        x0=bb.GetLeft()+FM(dx); y0=bb.GetTop()+FM(dy)
        r=pcbnew.BOX2I(V(x0-FM(0.5),y0-FM(0.5)),V(W+FM(1),H+FM(1)))
        if any(r.Intersects(o) for o in obs): continue
        pts=[V(x0+int(W*i/8),y0+int(H*j/4)) for i in range(9) for j in range(5)]
        if not all(fill.Contains(q) for q in pts): continue
        d2=dx*dx+dy*dy
        if best is None or d2<best[0]: best=(d2,dx,dy)
print('best',best)
if best and len(sys.argv)>2:
    for d in art: d.Move(V(FM(best[1]),FM(best[2])))
    pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(sys.argv[2])
