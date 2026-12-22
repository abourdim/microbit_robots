import pcbnew,sys,json
SRC,DST,PL=sys.argv[1],sys.argv[2],sys.argv[3]
P=json.load(open(PL)); b=pcbnew.LoadBoard(SRC); FM=pcbnew.FromMM; M=pcbnew.ToMM
fps={f.GetReference():f for f in b.GetFootprints()}
hx0,hy0,hx1,hy1=P['holder_box']
movers=[r for r in P['place'] if r!='BT1']+[r for r in P['new'] if r!='BT1']
movers=list(dict.fromkeys(movers))
# hide extra fields on new parts
for r in P['new']:
    f=fps[r]
    for fl in f.GetFields():
        if not fl.IsReference(): fl.SetVisible(False) if r!='BT1' else None
        if fl.GetName()=='LCSC': fl.SetVisible(False); fl.SetLayer(pcbnew.F_Fab)
def rect_of(item):
    bb=item.GetBoundingBox(); return [M(bb.GetLeft()),M(bb.GetTop()),M(bb.GetRight()),M(bb.GetBottom())]
def ov(a,c,m=0.15): return a[0]<c[2]+m and c[0]<a[2]+m and a[1]<c[3]+m and c[1]<a[3]+m
# delete stray board texts inside holder (not group labels)
labels=set(g[0] for g in P.get('groups',[]))
for d in list(b.GetDrawings()):
    if isinstance(d,pcbnew.PCB_TEXT) and d.GetLayer()==pcbnew.F_SilkS and d.GetText() not in labels:
        x,y=M(d.GetPosition().x),M(d.GetPosition().y)
        if hx0<x<hx1 and hy0<y<hy1: b.Delete(d)
obst=[]
for f in b.GetFootprints():
    if f.IsFlipped(): continue
    for p in f.Pads(): obst.append(rect_of(p))
    if f.GetReference() not in movers:
        for t in [f.Reference()]+[x for x in f.GraphicalItems() if isinstance(x,pcbnew.PCB_TEXT)]+list(f.GetFields()):
            if t.GetLayer()==pcbnew.F_SilkS and t.IsVisible(): obst.append(rect_of(t))
lines=[]
for d in b.GetDrawings():
    if d.GetLayer()==pcbnew.F_SilkS:
        if isinstance(d,pcbnew.PCB_TEXT):
            if d.GetText() not in labels: obst.append(rect_of(d))
        else: lines.append(d)
    if d.GetLayer()==pcbnew.Edge_Cuts: lines.append(d)
def seg_rects(d):
    if d.GetShape()==pcbnew.SHAPE_T_RECT:
        s,e=d.GetStart(),d.GetEnd(); x0,y0,x1,y1=M(min(s.x,e.x)),M(min(s.y,e.y)),M(max(s.x,e.x)),M(max(s.y,e.y)); w=0.1
        return [[x0-w,y0-w,x1+w,y0+w],[x0-w,y1-w,x1+w,y1+w],[x0-w,y0-w,x0+w,y1+w],[x1-w,y0-w,x1+w,y1+w]]
    return [rect_of(d)] if d.GetShape()==pcbnew.SHAPE_T_SEGMENT else []
for d in lines: obst+=seg_rects(d)
obst.append([hx0,hy0,hx1,hy1])

# regenerate pin labels for parts whose old labels did not survive the move
for r,cfg in P.get('pin_labels',{}).items():
    f=fps[r]; names=cfg['names']; kill=set(names)|set(cfg.get('kill',[]))
    c=f.GetBoundingBox(False); bx0,by0,bx1,by1=M(c.GetLeft())-6,M(c.GetTop())-3,M(c.GetRight())+6,M(c.GetBottom())+3
    for d in list(b.GetDrawings()):
        if isinstance(d,pcbnew.PCB_TEXT) and d.GetLayer()==pcbnew.F_SilkS and d.GetText() in kill:
            x,y=M(d.GetPosition().x),M(d.GetPosition().y)
            if bx0<x<bx1 and by0<y<by1: b.Delete(d)
    for p in f.Pads():
        n=int(p.GetNumber()) if p.GetNumber().isdigit() else None
        if not n or n>len(names): continue
        t=pcbnew.PCB_TEXT(b); t.SetText(names[n-1]); t.SetLayer(pcbnew.F_SilkS)
        t.SetTextSize(pcbnew.VECTOR2I(FM(0.7),FM(0.7))); t.SetTextThickness(FM(0.12))
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
        t.SetPosition(pcbnew.VECTOR2I(p.GetPosition().x+FM(cfg.get('dx',1.3)),p.GetPosition().y)); b.Add(t)
        obst.append(rect_of(t))
    if cfg.get('title'):
        t=pcbnew.PCB_TEXT(b); t.SetText(cfg['title']); t.SetLayer(pcbnew.F_SilkS)
        t.SetTextSize(pcbnew.VECTOR2I(FM(0.8),FM(0.8))); t.SetTextThickness(FM(0.14)); t.SetTextAngleDegrees(90)
        t.SetPosition(pcbnew.VECTOR2I(FM(cfg['title_xy'][0]),FM(cfg['title_xy'][1]))); b.Add(t); obst.append(rect_of(t))
placed=[]; fails=[]
def fits(r):
    return not any(ov(r,o) for o in obst+placed)
def try_text(t,cx,cy,bb,horiz_first=True):
    l,tp,rr,bo=bb; g=0.25
    order=[8,0,1,2,3,4,5,6,7] if horiz_first=='center' else range(9)
    for pos in order:
      for sz in (0.8,0.65):
        t.SetTextSize(pcbnew.VECTOR2I(FM(sz),FM(sz))); t.SetTextThickness(FM(sz*0.15))
        for ang in (0,90):
            t.SetTextAngleDegrees(ang); t.SetPosition(pcbnew.VECTOR2I(FM(cx),FM(cy)))
            w=M(t.GetBoundingBox().GetWidth()); h=M(t.GetBoundingBox().GetHeight())
            x,y=[(cx,tp-g-h/2),(cx,bo+g+h/2),(l-g-w/2,cy),(rr+g+w/2,cy),(l-g-w/2,tp-g-h/2),(rr+g+w/2,tp-g-h/2),(l-g-w/2,bo+g+h/2),(rr+g+w/2,bo+g+h/2),(cx,cy)][pos]
            if pos in (0,1) and ang==90: continue
            if pos in (2,3) and ang==0 and w>h*2.2 and sz==0.8: pass
            t.SetPosition(pcbnew.VECTOR2I(FM(x),FM(y)))
            R=rect_of(t)
            if fits(R): placed.append(R); return True
    return False
for r in movers:
    if fps[r].IsFlipped(): continue
    f=fps[r]; t=f.Reference(); t.SetLayer(pcbnew.F_SilkS); t.SetVisible(True)
    t.SetKeepUpright(True)
    cy_=f.GetCourtyard(pcbnew.F_CrtYd)
    c=cy_.BBox() if cy_.OutlineCount() else f.GetBoundingBox(False)
    bb=[M(c.GetLeft()),M(c.GetTop()),M(c.GetRight()),M(c.GetBottom())]
    ok=try_text(t,(bb[0]+bb[2])/2,(bb[1]+bb[3])/2,bb,'center' if r[0]=='U' and r!='U1' else True)
    if not ok: fails.append(r); t.SetTextSize(pcbnew.VECTOR2I(FM(0.6),FM(0.6))); t.SetPosition(f.GetPosition())
    # values to fab
    v=f.Value(); 
    if v.GetLayer()==pcbnew.F_SilkS: v.SetLayer(pcbnew.F_Fab)
# frames
frames=[]
for gname,refs,lab in P.get('groups',[]):
    xs=[]
    for r in refs:
        f=fps[r]; cy_=f.GetCourtyard(pcbnew.F_CrtYd)
        c=cy_.BBox() if cy_.OutlineCount() else f.GetBoundingBox(False)
        xs.append([M(c.GetLeft()),M(c.GetTop()),M(c.GetRight()),M(c.GetBottom())])
        if f.Reference().IsVisible(): xs.append(rect_of(f.Reference()))
    m=0.3
    x0,y0,x1,y1=min(a[0] for a in xs)-m,min(a[1] for a in xs)-m,max(a[2] for a in xs)+m,max(a[3] for a in xs)+m
    frames.append((gname,[x0,y0,x1,y1]))
# split overlapping frames along the axis of smaller overlap, 0.4 mm apart
for _ in range(4):
  for i_,(g1,a) in enumerate(frames):
    for g2,c in frames[i_+1:]:
        if not ov(a,c,0.2): continue
        ox=min(a[2],c[2])-max(a[0],c[0]); oy=min(a[3],c[3])-max(a[1],c[1])
        if ox<=oy:
            L_,R_=(a,c) if a[0]+a[2]<c[0]+c[2] else (c,a); m_=(L_[2]+R_[0])/2; L_[2]=m_-0.2; R_[0]=m_+0.2
        else:
            T_,B_=(a,c) if a[1]+a[3]<c[1]+c[3] else (c,a); m_=(T_[3]+B_[1])/2; T_[3]=m_-0.2; B_[1]=m_+0.2
for gname,(x0,y0,x1,y1) in frames:
    sh=pcbnew.PCB_SHAPE(b); sh.SetShape(pcbnew.SHAPE_T_RECT); sh.SetStart(pcbnew.VECTOR2I(FM(x0),FM(y0))); sh.SetEnd(pcbnew.VECTOR2I(FM(x1),FM(y1)))
    sh.SetLayer(pcbnew.F_SilkS); sh.SetWidth(FM(0.15)); b.Add(sh)
    w=0.1; obst.extend([[x0-w,y0-w,x1+w,y0+w],[x0-w,y1-w,x1+w,y1+w],[x0-w,y0-w,x0+w,y1+w],[x1-w,y0-w,x1+w,y1+w]])
for i_,(g1,a) in enumerate(frames):
    for g2,c in frames[i_+1:]:
        if ov(a,c,-0.05): fails.append('FRAMES %s / %s %.2f %.2f'%(g1,g2,min(a[2],c[2])-max(a[0],c[0]),min(a[3],c[3])-max(a[1],c[1])))
for gname,(x0,y0,x1,y1) in frames:
    d=pcbnew.PCB_TEXT(b); d.SetText(gname); d.SetLayer(pcbnew.F_SilkS); b.Add(d)
    d.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); d.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    done=False
    for sz in (1.0,0.8,0.65,0.5):
        d.SetTextSize(pcbnew.VECTOR2I(FM(sz),FM(sz))); d.SetTextThickness(FM(sz*0.17)); d.SetTextAngleDegrees(0)
        d.SetPosition(pcbnew.VECTOR2I(0,0)); w=M(d.GetBoundingBox().GetWidth()); h=M(d.GetBoundingBox().GetHeight())
        cands=[(x0+w/2,y0-0.3-h/2,0),(x1-w/2,y0-0.3-h/2,0),(x0+w/2,y1+0.3+h/2,0),(x1-w/2,y1+0.3+h/2,0),((x0+x1)/2,y0-0.3-h/2,0),((x0+x1)/2,y1+0.3+h/2,0),
               (x0-0.3-h/2,(y0+y1)/2,90),(x1+0.3+h/2,(y0+y1)/2,90),(x0+0.3+w/2,y0+0.3+h/2,0),(x1-0.3-w/2,y1-0.3-h/2,0),(x1-0.3-w/2,y0+0.3+h/2,0),(x0+0.3+w/2,y1-0.3-h/2,0),(x0+0.3+h/2,(y0+y1)/2,90),(x1-0.3-h/2,(y0+y1)/2,90)]
        for x,y,a in cands:
            d.SetTextAngleDegrees(a); d.SetPosition(pcbnew.VECTOR2I(FM(x),FM(y))); R=rect_of(d)
            if fits(R): placed.append(R); done=True; break
        if done: break
    if not done: fails.append('LABEL '+gname)
b.Save(DST); print('fails',fails); [print('FR',g,[round(v,2) for v in r]) for g,r in frames]
