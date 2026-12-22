# local grid router: connects isolated GND pad clusters to the main GND copper
import pcbnew,sys,math,heapq
exec(open('/home/user/work/t/fixgnd.py').read().split("edge=b.GetBoardEdgesBoundingBox()")[0].replace("b=pcbnew.LoadBoard(sys.argv[1])","b=pcbnew.LoadBoard(sys.argv[1])"))
import os
G=float(os.environ.get("G","0.1")); TW=float(os.environ.get("TW","0.25")); CLR=float(os.environ.get("CLR","0.21")); VR=0.3
Ls=(pcbnew.F_Cu,pcbnew.B_Cu)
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
MASKSH={pcbnew.B_Cu:[d.GetEffectiveShape() for d in b.GetDrawings() if d.GetLayer()==pcbnew.B_Mask],pcbnew.F_Cu:[d.GetEffectiveShape() for d in b.GetDrawings() if d.GetLayer()==pcbnew.F_Mask]}
def obs_in(L,box):
    out=list(MASKSH[L])
    for t in b.GetTracks():
        if t.GetNetname()!=NET and t.IsOnLayer(L) and t.GetBoundingBox().Intersects(box): out.append(t.GetEffectiveShape(L))
    for fp in b.GetFootprints():
        if not fp.GetBoundingBox().Intersects(box): continue
        for p in fp.Pads():
            if p.GetNetname()!=NET and p.IsOnLayer(L): out.append(p.GetEffectiveShape(L))
            if p.HasHole() and p.GetNetname()!=NET: out.append(p.GetEffectiveHoleShape())
    return out
def route(g,main_isl,mainpads):
    xs=[M(p.GetPosition().x) for p in g]; ys=[M(p.GetPosition().y) for p in g]
    W=float(sys.argv[4]) if len(sys.argv)>4 else 6.0; x0,x1,y0,y1=min(xs)-W,max(xs)+W,min(ys)-W,max(ys)+W
    if os.environ.get('SPAN'):
        ax=[M(p.GetPosition().x) for p in mainpads]; ay=[M(p.GetPosition().y) for p in mainpads]
        x0,x1,y0,y1=min(xs+ax)-W,max(xs+ax)+W,min(ys+ay)-W,max(ys+ay)+W
    box=pcbnew.BOX2I(V(FM(x0),FM(y0)),V(FM(x1-x0),FM(y1-y0)))
    nx,ny=int((x1-x0)/G)+1,int((y1-y0)/G)+1
    OB0={L:obs_in(L,box) for L in Ls}
    BK=2.0
    def bucketize(lst):
        d={}
        for o in lst:
            bb=o.BBox(); 
            for bi in range(int(M(bb.GetLeft())//BK)-1,int(M(bb.GetRight())//BK)+2):
                for bj in range(int(M(bb.GetTop())//BK)-1,int(M(bb.GetBottom())//BK)+2): d.setdefault((bi,bj),[]).append(o)
        return d
    OBB={L:bucketize(OB0[L]) for L in Ls}; EB=bucketize(edges)
    class _W:
        def __init__(s,x): s.x=x
        def BBox(s): return s.x.GetBoundingBox()
    TB={}
    for x in list(mainpads)+list(MAINTR):
        bb=x.GetBoundingBox()
        for bi in range(int(M(bb.GetLeft())//BK)-1,int(M(bb.GetRight())//BK)+2):
            for bj in range(int(M(bb.GetTop())//BK)-1,int(M(bb.GetBottom())//BK)+2): TB.setdefault((bi,bj),[]).append(x)
    class _O(dict):
        pass
    def near(d,q): return d.get((int(M(q.x)//BK),int(M(q.y)//BK)),[])
    pt=lambda i,j:V(FM(x0+i*G),FM(y0+j*G))
    free={}; 
    def isfree(L,i,j):
        k=(L,i,j)
        if k not in free:
            c=pcbnew.SHAPE_CIRCLE(pt(i,j),FM(TW/2))
            q_=pt(i,j); free[k]=not any(o.Collide(c,FM(CLR)) for o in near(OBB[L],q_)) and not any(e.Collide(c,FM(float(os.environ.get("EC","0.5")))) for e in near(EB,q_))
        return free[k]
    vfree={}
    def isvia(i,j):
        if (i,j) not in vfree:
            c=pcbnew.SHAPE_CIRCLE(pt(i,j),FM(VR))
            q_=pt(i,j); vfree[(i,j)]=all(not any(o.Collide(c,FM(CLR)) for o in near(OBB[L],q_)) for L in Ls) and not any(e.Collide(c,FM(float(os.environ.get("EC","0.5")))) for e in near(EB,q_))
        return vfree[(i,j)]
    def target(L,i,j):
        q=pt(i,j)
        if any(ps.Contains(q,k) for l,ps,k in main_isl if l==L):
            # need margin inside fill
            r=FM(TW/2+0.05)
            return all(any(ps.Contains(V(q.x+dx,q.y+dy),k) for l,ps,k in main_isl if l==L) for dx,dy in ((r,0),(-r,0),(0,r),(0,-r)))
        return any(x.IsOnLayer(L) and x.HitTest(q) for x in near(TB,q))
    start=[]
    mt={id(t) for t in MAINTR}
    for t in b.GetTracks():
        if t.GetNetname()==NET and t.GetClass()=='PCB_TRACK' and t.m_Uuid.AsString() not in MAINIDS:
            for e in (t.GetStart(),t.GetEnd()):
                i0=int(round((M(e.x)-x0)/G)); j0=int(round((M(e.y)-y0)/G))
                if 0<=i0<nx and 0<=j0<ny: start.append((t.GetLayer(),i0,j0))
    for p in g:
        for L in Ls:
            if not p.IsOnLayer(L): continue
            c=p.GetPosition(); i0=int(round((M(c.x)-x0)/G)); j0=int(round((M(c.y)-y0)/G))
            start.append((L,i0,j0))
    h=[(0,s) for s in start]; prev={s:None for s in start}; cost={s:0 for s in start}
    inpad=lambda L,i,j:any(p.IsOnLayer(L) and p.HitTest(pt(i,j)) for p in g)
    if os.environ.get('DBG'):
        for s_ in start:
            print('start',s_, [(d,isfree(s_[0],s_[1]+d,s_[2]),inpad(s_[0],s_[1]+d,s_[2])) for d in range(-60,61,6)], [(d,isfree(s_[0],s_[1],s_[2]+d)) for d in range(-30,31,3)])
    found=None; n=0
    while h:
        cst,(L,i,j)=heapq.heappop(h); n+=1
        if cst>cost[(L,i,j)]: continue
        if n>int(os.environ.get("NMAX","400000")): break
        if (L,i,j) not in start and target(L,i,j): found=(L,i,j); break
        nb=[]
        for di,dj in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            a,c2=i+di,j+dj
            if 0<=a<nx and 0<=c2<ny: nb.append(((L,a,c2),1.414 if di and dj else 1.0))
        if isvia(i,j): nb.append(((Ls[1] if L==Ls[0] else Ls[0],i,j),15.0))
        for k,w in nb:
            if k[0]==L and not (isfree(*k) or inpad(*k)): continue
            nc=cst+w
            if nc<cost.get(k,1e18): cost[k]=nc; prev[k]=(L,i,j); heapq.heappush(h,(nc,k))
    if not found:
        print("   explored",n,"heap",len(h),"nx",nx,ny,"main tracks",len(MAINTR),"mainpads",len(mainpads)); return False
    path=[]; k=found
    while k: path.append(k); k=prev[k]
    path.reverse()
    # emit
    segs=[]; cur=[path[0]]
    for a,c2 in zip(path,path[1:]):
        if a[0]!=c2[0]:
            v=pcbnew.PCB_VIA(b); v.SetPosition(pt(a[1],a[2])); v.SetWidth(FM(2*VR)); v.SetDrill(FM(0.3)); v.SetNet(gnd); b.Add(v)
            segs.append(cur); cur=[c2]
        else: cur.append(c2)
    segs.append(cur)
    for s in segs:
        if len(s)<2: continue
        pts=[s[0]]
        for a,c2,d in zip(s,s[1:],s[2:]):
            if (c2[1]-a[1],c2[2]-a[2])!=(d[1]-c2[1],d[2]-c2[2]): pts.append(c2)
        pts.append(s[-1])
        for a,c2 in zip(pts,pts[1:]):
            t=pcbnew.PCB_TRACK(b); t.SetStart(pt(a[1],a[2])); t.SetEnd(pt(c2[1],c2[2])); t.SetWidth(FM(TW)); t.SetLayer(a[0]); t.SetNet(gnd); b.Add(t)
    return True
for it in range(4):
    filler.Fill(b.Zones())
    iso,main_isl=analyse()
    print('iter',it,'isolated',len(iso)); sys.stdout.flush()
    if not iso: break
    allp=[p for fp in b.GetFootprints() for p in fp.Pads() if p.GetNetname()==NET]
    isop={id(p) for g in iso for p in g}
    isoids={p.m_Uuid.AsString() for g in iso for p in g}
    mainpads=[p for p in allp if p.m_Uuid.AsString() not in isoids]
    MAINIDS={t.m_Uuid.AsString() for t in MAINTR}
    ok=0
    for g in iso:
        r=route(g,main_isl,mainpads)
        ok+=r
        if not r: print('  fail',' '.join('%s.%s'%(q.GetParentFootprint().GetReference(),q.GetNumber()) for q in g))
    print('  routed',ok); sys.stdout.flush()
    if ok==0: break
filler.Fill(b.Zones()); b.Save(sys.argv[2])
