import pcbnew,json,sys,math
SRC,DST,PL=sys.argv[1],sys.argv[2],sys.argv[3]
P=json.load(open(PL))
b=pcbnew.LoadBoard(SRC)
FM=pcbnew.FromMM; M=pcbnew.ToMM
STD='/usr/share/kicad/footprints/'; LOC='/w/4wd_microbit_robot_4aa/kicad/kicad_parts/footprints/4wd_camera_robot.pretty'
fps={f.GetReference():f for f in b.GetFootprints()}
orig={r:(M(f.GetPosition().x),M(f.GetPosition().y)) for r,f in fps.items()}
orig_rot={r:f.GetOrientationDegrees() for r,f in fps.items()}
# 1. remove tracks, vias
for t in list(b.GetTracks()): b.Delete(t)
for z in list(b.Zones()):
    z.UnFill(); z.SetIsFilled(False)
# 2. remove parts
for r in P['remove']:
    if r in fps: b.Delete(fps[r]); del fps[r]
# remove old 18650 strap slots in board Edge.Cuts inside holder area
hx0,hy0,hx1,hy1=P['holder_box']
for d in list(b.GetDrawings()):
    if d.GetLayer()==pcbnew.Edge_Cuts:
        bb=d.GetBoundingBox()
        if M(bb.GetLeft())>hx0 and M(bb.GetRight())<hx1 and M(bb.GetTop())>hy0 and M(bb.GetBottom())<hy1+2.5: b.Delete(d)
def net(n):
    if n in ('',None): return None
    ni=b.FindNet(n)
    if ni is None:
        ni=pcbnew.NETINFO_ITEM(b,n); b.Add(ni)
    return ni
# 3. renames of nets on existing pads
for r,pads in P.get('repin',{}).items():
    f=fps[r]
    for p in f.Pads():
        if p.GetNumber() in pads:
            n=pads[p.GetNumber()]
            if n is None: p.SetNetCode(0)
            else: p.SetNet(net(n))
for r,v in P.get('revalue',{}).items():
    fps[r].SetValue(v[0]); fps[r].SetField('LCSC',v[1]) if len(v)>1 else None
# 3b. swap footprints keeping nets
for r,(fpid,lc) in P.get('swap_fp',{}).items():
    old=fps[r]; lib,name=fpid.split(':')
    nf=pcbnew.FootprintLoad(STD+lib+'.pretty',name); nf.SetFPID(pcbnew.LIB_ID(lib,name))
    nf.SetReference(r); nf.SetValue(old.GetValue()); nf.SetField('LCSC',lc)
    nets={p.GetNumber():p.GetNetname() for p in old.Pads()}
    b.Add(nf)
    for p in nf.Pads():
        n=nets.get(p.GetNumber())
        if n: p.SetNet(b.FindNet(n))
    b.Delete(old); fps[r]=nf
# 4. add new
for r,d in P['new'].items():
    lib,name=d['fp'].split(':')
    path=LOC if lib=='4wd_camera_robot' else STD+lib+'.pretty'
    f=pcbnew.FootprintLoad(path,name)
    f.SetFPIDAsString(d['fp']) if hasattr(f,'SetFPIDAsString') else None
    lid=pcbnew.LIB_ID(lib,name); f.SetFPID(lid)
    f.SetReference(r); f.SetValue(d['value'])
    for k in ('LCSC','Note'):
        if k in d: f.SetField(k,d[k])
    b.Add(f)
    for p in f.Pads():
        n=d['pins'].get(p.GetNumber())
        if n: p.SetNet(net(n))
    fps[r]=f
# 5. move
def place(r,x,y,rot,side='F'):
    f=fps[r]
    if (side=='B')!=f.IsFlipped(): f.Flip(f.GetPosition(),pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    f.SetOrientationDegrees(rot); f.SetPosition(pcbnew.VECTOR2I(FM(x),FM(y)))
for r,v in P['place'].items(): place(r,*v)
# 6. move/delete silk labels attached to moved/removed parts
moved={r:(P['place'][r][0]-orig[r][0],P['place'][r][1]-orig[r][1]) for r in P['place'] if r in orig}
for d in list(b.GetDrawings()):
    if not isinstance(d,pcbnew.PCB_TEXT) or d.GetLayer() not in (pcbnew.F_SilkS,pcbnew.B_SilkS): continue
    x,y=M(d.GetPosition().x),M(d.GetPosition().y)
    best=None
    for r,(ox,oy) in orig.items():
        dd=math.hypot(ox-x,oy-y)
        if r in ('U1','CST1','BT1','G1','G2','H1') or r.startswith('M'): continue
        if best is None or dd<best[0]: best=(dd,r)
    if best and best[0]<7:
        r=best[1]
        if r in P['remove'] or d.GetText() in P.get('drop_texts',[]): b.Delete(d)
        elif r in moved:
            dx,dy=moved[r]; d.Move(pcbnew.VECTOR2I(FM(dx),FM(dy)))
for d in list(b.GetDrawings()):
    if isinstance(d,pcbnew.PCB_TEXT) and d.GetText() in P.get('drop_texts',[]): b.Delete(d)

# texts that follow a part over a region, and renames
for r,(x0,y0,x1,y1) in P.get('text_follow',{}).items():
    if r not in moved: continue
    dx,dy=moved[r]
    for d in list(b.GetDrawings()):
        if isinstance(d,pcbnew.PCB_TEXT):
            x,y=M(d.GetPosition().x),M(d.GetPosition().y)
            if x0<x<x1 and y0<y<y1:
                ox,oy=orig[r]; dr=P['place'][r][2]-orig_rot[r]
                if dr: d.Rotate(pcbnew.VECTOR2I(FM(ox),FM(oy)),pcbnew.EDA_ANGLE(dr,pcbnew.DEGREES_T))
                d.Move(pcbnew.VECTOR2I(FM(dx),FM(dy)))
for d in list(b.GetDrawings()):
    if isinstance(d,pcbnew.PCB_TEXT) and d.GetText() in P.get('text_rename',{}):
        d.SetText(P['text_rename'][d.GetText()])
# 7. group frames + labels on F.SilkS (tagged via a dedicated group name)
for gname,refs,lab in P.get('groups_place',[]):
    xs0=[];ys0=[];xs1=[];ys1=[]
    for r in refs:
        f=fps[r]; cy=f.GetCourtyard(pcbnew.F_CrtYd)
        if cy.OutlineCount():
            c=cy.BBox(); l,t,rr,bo=c.GetLeft(),c.GetTop(),c.GetRight(),c.GetBottom()
        else:
            c=f.GetBoundingBox(False); l,t,rr,bo=c.GetLeft(),c.GetTop(),c.GetRight(),c.GetBottom()
        xs0.append(l);ys0.append(t);xs1.append(rr);ys1.append(bo)
    m=FM(0.5)
    x0,y0,x1,y1=min(xs0)-m,min(ys0)-m,max(xs1)+m,max(ys1)+m
    s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_RECT); s.SetStart(pcbnew.VECTOR2I(x0,y0)); s.SetEnd(pcbnew.VECTOR2I(x1,y1))
    s.SetLayer(pcbnew.F_SilkS); s.SetWidth(FM(0.15)); b.Add(s)
    t=pcbnew.PCB_TEXT(b); t.SetText(gname); t.SetLayer(pcbnew.F_SilkS)
    t.SetTextSize(pcbnew.VECTOR2I(FM(1.0),FM(1.0))); t.SetTextThickness(FM(0.18))
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT); t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_BOTTOM)
    lx,ly=(x0,y0-FM(0.3)) if lab=='top' else (x0,y1+FM(1.3))
    t.SetPosition(pcbnew.VECTOR2I(lx,ly)); b.Add(t)
for tx in P.get('texts',[]):
    t=pcbnew.PCB_TEXT(b); t.SetText(tx['t']); t.SetLayer(pcbnew.F_SilkS)
    s_=tx.get('s',1.0); t.SetTextSize(pcbnew.VECTOR2I(FM(s_),FM(s_))); t.SetTextThickness(FM(s_*0.18))
    t.SetPosition(pcbnew.VECTOR2I(FM(tx['x']),FM(tx['y']))); t.SetTextAngleDegrees(tx.get('rot',0)); b.Add(t)
b.Save(DST); print('saved',len(b.GetFootprints()))
