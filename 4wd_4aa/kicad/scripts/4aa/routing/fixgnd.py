import pcbnew,sys,math,os
b=pcbnew.LoadBoard(sys.argv[1]); M=pcbnew.ToMM; FM=pcbnew.FromMM; V=pcbnew.VECTOR2I
NET=sys.argv[3] if len(sys.argv)>3 and not sys.argv[3].isdigit() else 'GND'; gnd=b.FindNet(NET)
filler=pcbnew.ZONE_FILLER(b)
zs=[z for z in b.Zones() if z.GetNetname()==NET]
for z in zs:
    z.SetLocalClearance(FM(float(os.environ.get("ZCLR","0.25")))); z.SetMinThickness(FM(0.15))
def analyse():
    isl=[]
    for z in zs:
        L=z.GetLayer(); ps=z.GetFilledPolysList(L)
        for i in range(ps.OutlineCount()): isl.append((L,ps,i))
    global SUB,SBB
    SUB=[ps.Subset(i,i+1) for (l,ps,i) in isl]; SBB=[ps.Outline(i).BBox() for (l,ps,i) in isl]
    par={}
    def f(x):
        par.setdefault(x,x)
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    def u(a,c): par[f(a)]=f(c)
    def islands_at(L,pt): return [k for k,(l,ps,i) in enumerate(isl) if l==L and ps.Contains(pt,i)]
    pads=[p for fp in b.GetFootprints() for p in fp.Pads() if p.GetNetname()==NET]
    for k,p in enumerate(pads):
        n=('P',k); f(n)
        for L in (pcbnew.F_Cu,pcbnew.B_Cu):
            if p.IsOnLayer(L):
                sh=p.GetEffectiveShape(L); pb=p.GetBoundingBox()
                for kk,(l,ps,i) in enumerate(isl):
                    if l!=L or not SBB[kk].Intersects(pb): continue
                    if SUB[kk].Collide(sh,0): u(n,('I',kk))
    items=[]
    for t in b.GetTracks():
        if t.GetNetname()!=NET: continue
        n=('T',t.m_Uuid.AsString()); f(n)
        if t.GetClass()=='PCB_VIA':
            for L in (pcbnew.F_Cu,pcbnew.B_Cu):
                for kk in islands_at(L,t.GetPosition()): u(n,('I',kk))
            ends=[t.GetPosition()]; lays=(pcbnew.F_Cu,pcbnew.B_Cu)
        else:
            ends=[t.GetStart(),t.GetEnd()]; lays=(t.GetLayer(),)
            for e in ends:
                for kk in islands_at(t.GetLayer(),e): u(n,('I',kk))
        items.append((n,ends,lays,t))
    for k,p in enumerate(pads):
        for n,ends,lays,t in items:
            if any(p.IsOnLayer(L) for L in lays) and any(p.HitTest(e) for e in ends): u(('P',k),n)
    for i,(n,ends,lays,t) in enumerate(items):
        for m,ends2,lays2,t2 in items[i+1:]:
            if set(lays)&set(lays2):
                if any((e-e2).EuclideanNorm()<FM(0.05) for e in ends for e2 in ends2) or any(t2.HitTest(e) for e in ends) or any(t.HitTest(e2) for e2 in ends2): u(n,m)
    cl={}
    for k,p in enumerate(pads): cl.setdefault(f(('P',k)),[]).append(p)
    roots=sorted(cl,key=lambda r:len(cl[r]),reverse=True)
    if not roots: return [],[]
    main=roots[0]
    main_isl=[(isl[k][0],isl[k][1],isl[k][2]) for k in range(len(isl)) if f(('I',k))==main]
    global MAINTR, ORPH
    padroots={f(('P',k)) for k in range(len(pads))}
    ORPH={}
    for key in list(par):
        r=f(key)
        if r in padroots: continue
        ORPH.setdefault(r,[]).append(key)
    ORPH=[[ (k, isl[k[1]] if k[0]=='I' else None) for k in v] for v in ORPH.values()]
    MAINTR=[t for n,ends,lays,t in items if f(n)==main]
    return [cl[r] for r in roots[1:]], main_isl
edge=b.GetBoardEdgesBoundingBox()
def obstacles(L):
    obs=[]
    for t in b.GetTracks():
        if t.GetNetname()!=NET and t.IsOnLayer(L): obs.append(t.GetEffectiveShape(L))
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname()!=NET and p.IsOnLayer(L): obs.append(p.GetEffectiveShape(L))
            if p.HasHole(): obs.append(p.GetEffectiveHoleShape())
    return obs
def hits(obs,shape,clr): return any(o.Collide(shape,FM(clr)) for o in obs)
# board edge as segments
edges=[]
for d in b.GetDrawings():
    if d.GetLayer()==pcbnew.Edge_Cuts: edges.append(d.GetEffectiveShape())
for fp in b.GetFootprints():
    for g in fp.GraphicalItems():
        if g.GetLayer()==pcbnew.Edge_Cuts: edges.append(g.GetEffectiveShape())
total=0
for it in range(int(sys.argv[3]) if len(sys.argv)>3 else 3):
    filler.Fill(b.Zones())
    iso,main_isl=analyse()
    print('iter',it,'isolated clusters',len(iso))
    if not iso: break
    OB={L:obstacles(L) for L in (pcbnew.F_Cu,pcbnew.B_Cu)}
    added=0
    for g in iso:
        done=False
        for p in sorted(g,key=lambda p:0 if p.GetAttribute()==pcbnew.PAD_ATTRIB_SMD else 1):
            L=pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu
            other=pcbnew.B_Cu if L==pcbnew.F_Cu else pcbnew.F_Cu
            c=p.GetPosition(); rr=M(max(p.GetSize().x,p.GetSize().y))/2
            for r in [rr+0.55+0.25*k for k in range(20)]:
                for a in range(24):
                    v=V(int(c.x+FM(r)*math.cos(a*math.pi/12)),int(c.y+FM(r)*math.sin(a*math.pi/12)))
                    if not any(ps.Contains(v,i) for l,ps,i in main_isl): continue
                    circ=pcbnew.SHAPE_CIRCLE(v,FM(0.3))
                    if hits(OB[pcbnew.F_Cu],circ,0.21) or hits(OB[pcbnew.B_Cu],circ,0.21) or hits(edges,circ,0.5): continue
                    seg=pcbnew.SHAPE_SEGMENT(c,v,FM(0.25))
                    if hits(OB[L],seg,0.21): continue
                    via=pcbnew.PCB_VIA(b); via.SetPosition(v); via.SetWidth(FM(0.6)); via.SetDrill(FM(0.3)); via.SetNet(gnd); b.Add(via)
                    tk=pcbnew.PCB_TRACK(b); tk.SetStart(c); tk.SetEnd(v); tk.SetWidth(FM(0.25)); tk.SetLayer(L); tk.SetNet(gnd); b.Add(tk)
                    # new copper is an obstacle for nothing else of GND; keep going
                    done=True; added+=1; break
                if done: break
            if done: break
        if not done: print('  no fix for',' '.join('%s.%s'%(q.GetParentFootprint().GetReference(),q.GetNumber()) for q in g))
    total+=added; print('  added',added)
filler.Fill(b.Zones()); b.Save(sys.argv[2]); print('total',total)
