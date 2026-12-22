import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); FM=pcbnew.FromMM
edges=[]
for d in list(b.GetDrawings())+[g for fp in b.GetFootprints() for g in fp.GraphicalItems()]:
    if d.GetLayer()!=pcbnew.Edge_Cuts: continue
    if d.GetShapeStr()=='Polygon':
        ps=d.GetPolyShape()
        for o in range(ps.OutlineCount()):
            ch=ps.Outline(o)
            for k in range(ch.SegmentCount()):
                sg=ch.CSegment(k); edges.append(pcbnew.SHAPE_SEGMENT(sg.A,sg.B,0))
    else: edges.append(d.GetEffectiveShape())
nets=set(); n=0
for t in list(b.GetTracks()):
    if t.GetNetname()=='GND': 
        if t.GetClass()=='PCB_VIA' and any(e.Collide(t.GetEffectiveShape(pcbnew.F_Cu),FM(0.5)) for e in edges): b.Delete(t)
        continue
    L=t.GetLayer() if t.GetClass()!='PCB_VIA' else pcbnew.F_Cu
    if any(e.Collide(t.GetEffectiveShape(L),FM(float(sys.argv[3]) if len(sys.argv)>3 else 0.5)) for e in edges):
        nets.add(t.GetNetname()); b.Delete(t); n+=1
print('ripped',n); print(' '.join(sorted(nets)))
b.Save(sys.argv[2])
