import pcbnew,sys,math
b=pcbnew.LoadBoard(sys.argv[1]); M=pcbnew.ToMM; FM=pcbnew.FromMM; V=pcbnew.VECTOR2I
names=sys.argv[3].split(',')
outl=pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(outl)
def R(it): bb=it.GetBoundingBox(); return [M(bb.GetLeft()),M(bb.GetTop()),M(bb.GetRight()),M(bb.GetBottom())]
def ov(a,c,m=0.15): return a[0]<c[2]+m and c[0]<a[2]+m and a[1]<c[3]+m and c[1]<a[3]+m
obst=[]; frames={}
for f in b.GetFootprints():
    if f.IsFlipped(): continue
    for p in f.Pads(): obst.append(R(p))
    for t in [f.Reference()]+list(f.GetFields())+[x for x in f.GraphicalItems() if isinstance(x,pcbnew.PCB_TEXT)]:
        if t.GetLayer()==pcbnew.F_SilkS and t.IsVisible(): obst.append(R(t))
    for g in f.GraphicalItems():
        if g.GetLayer()==pcbnew.F_SilkS and not isinstance(g,pcbnew.PCB_TEXT):
            r=R(g)
            if (r[2]-r[0])<0.4 or (r[3]-r[1])<0.4: obst.append(r)
            else:
                w=0.1; obst+=[[r[0],r[1],r[2],r[1]+w],[r[0],r[3]-w,r[2],r[3]],[r[0],r[1],r[0]+w,r[3]],[r[2]-w,r[1],r[2],r[3]]]
lab={}
for d in b.GetDrawings():
    if d.GetLayer()!=pcbnew.F_SilkS: continue
    if isinstance(d,pcbnew.PCB_TEXT):
        if d.GetText() in names: lab[d.GetText()]=d
        else: obst.append(R(d))
    elif d.GetShape()==pcbnew.SHAPE_T_RECT:
        x0,y0,x1,y1=R(d); frames[len(frames)]=[x0,y0,x1,y1]; w=0.1; obst+= [[x0,y0,x1,y0+w],[x0,y1-w,x1,y1],[x0,y0,x0+w,y1],[x1-w,y0,x1,y1]]
for i,nm in enumerate(names):
    d=lab[nm]; o0=(d.GetPosition(),d.GetTextSize(),d.GetTextThickness(),d.GetTextAngle()); c=[float(v) for v in sys.argv[4+i].split(',')]  # search box x0,y0,x1,y1
    best=None
    for sz in (1.0,0.8,0.65):
        d.SetTextSize(V(FM(sz),FM(sz))); d.SetTextThickness(FM(sz*0.17))
        for ang in (0,90):
            d.SetTextAngleDegrees(ang)
            x=c[0]
            while x<=c[2]:
                y=c[1]
                while y<=c[3]:
                    d.SetPosition(V(FM(x),FM(y))); r=R(d)
                    pts=[V(FM(px),FM(py)) for px in (r[0]-0.3,r[2]+0.3) for py in (r[1]-0.3,r[3]+0.3)]
                    own=[fr for fr in frames.values() if ov(r,fr,-0.01)]
                    cc=((c[0]+c[2])/2,(c[1]+c[3])/2)
                    if len(own)>1 or (own and not (own[0][0]<cc[0]<own[0][2] and own[0][1]<cc[1]<own[0][3])): y+=0.1; continue
                    if all(outl.Contains(p) for p in pts) and not any(ov(r,o) for o in obst):
                        cx,cy=(c[0]+c[2])/2,(c[1]+c[3])/2; k=(-sz,math.hypot(x-cx,y-cy))
                        if best is None or k<best[0]: best=(k,sz,ang,x,y)
                    y+=0.1
                x+=0.1
        if best: break
    if best:
        _,sz,ang,x,y=best; d.SetTextSize(V(FM(sz),FM(sz))); d.SetTextThickness(FM(sz*0.17)); d.SetTextAngleDegrees(ang); d.SetPosition(V(FM(x),FM(y))); obst.append(R(d))
        print(nm,sz,ang,round(x,2),round(y,2))
    else:
        d.SetPosition(o0[0]); d.SetTextSize(o0[1]); d.SetTextThickness(o0[2]); d.SetTextAngle(o0[3]); obst.append(R(d)); print(nm,'NONE kept')
b.Save(sys.argv[2])
