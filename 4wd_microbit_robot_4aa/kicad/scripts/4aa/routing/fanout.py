import pcbnew,sys,math
b=pcbnew.LoadBoard(sys.argv[1]); M=pcbnew.ToMM; FM=pcbnew.FromMM; V=pcbnew.VECTOR2I
specs=[a.split(':') for a in sys.argv[3:]]
LS=[pcbnew.F_Cu,pcbnew.B_Cu]
def obstacles(net,L):
    out=[]
    for t in b.GetTracks():
        if t.GetNetname()!=net and t.IsOnLayer(L): out.append(t.GetEffectiveShape(L))
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetNetname()!=net:
                if p.IsOnLayer(L): out.append(p.GetEffectiveShape(L))
                if p.HasHole(): out.append(p.GetEffectiveHoleShape())
    return out
for net,ref,pad,ripy in specs:
    P=[p for p in b.FindFootprintByReference(ref).Pads() if p.GetNumber()==pad][0]
    c=P.GetPosition(); cx,cy=M(c.x),M(c.y)
    OF,OB=obstacles(net,pcbnew.F_Cu),obstacles(net,pcbnew.B_Cu)
    best=None
    for i in range(-90,91):
        for j in range(-90,91):
            x,y=cx+i*0.05,cy+j*0.05; d=math.hypot(x-cx,y-cy)
            if d<0.6 or d>float(__import__("os").environ.get("RMAX","2.5")) or (best and d>=best[0]) or y>151.4: continue
            via=pcbnew.SHAPE_CIRCLE(V(FM(x),FM(y)),FM(0.3))
            if any(o.Collide(via,FM(0.2)) for o in OF+OB): continue
            seg=pcbnew.SHAPE_SEGMENT(c,V(FM(x),FM(y)),FM(0.2))
            if any(o.Collide(seg,FM(0.2)) for o in OF): continue
            best=(d,x,y)
    print(net,ref,pad,'pad',round(cx,3),round(cy,3),'via',best)
    if best:
        n=b.FindNet(net); _,x,y=best
        t=pcbnew.PCB_TRACK(b); t.SetStart(c); t.SetEnd(V(FM(x),FM(y))); t.SetWidth(FM(0.2)); t.SetLayer(pcbnew.F_Cu); t.SetNet(n); b.Add(t)
        v=pcbnew.PCB_VIA(b); v.SetPosition(V(FM(x),FM(y))); v.SetWidth(FM(0.6)); v.SetDrill(FM(0.3)); v.SetNet(n); b.Add(v)
b.Save(sys.argv[2])
