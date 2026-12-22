import pcbnew,sys,math
b=pcbnew.LoadBoard(sys.argv[1]); o=pcbnew.LoadBoard('/home/user/work/orig_board.kicad_pcb')
FM=pcbnew.FromMM; M=pcbnew.ToMM; V=pcbnew.VECTOR2I
X0,X1,YT,YB,R=100.43,164.43,150.0,164.2,1.5
# 1) outline tab
big=max([d for d in b.GetDrawings() if d.GetLayerName()=='Edge.Cuts' and d.GetShapeStr()=='Polygon'],key=lambda d:d.GetPolyShape().Outline(0).PointCount())
tab=pcbnew.SHAPE_LINE_CHAIN()
pts=[(X0,YT)]
for cx,cy,a0 in ((X0+R,YB-R,180),(X1-R,YB-R,90)):
    for k in range(0,10):
        a=math.radians(a0-k*10); pts.append((cx+R*math.cos(a),cy+R*math.sin(a)))
pts=[(X0,YT)]+[(X0,YB-R)]+[(X0+R-R*math.cos(math.radians(t)),YB-R+R*math.sin(math.radians(t))) for t in range(10,91,10)]+[(X1-R+R*math.sin(math.radians(t)),YB-R+R*math.cos(math.radians(t))) for t in range(0,91,10)]+[(X1,YT)]
for x,y in pts: tab.Append(FM(x),FM(y))
tab.SetClosed(True)
ts=pcbnew.SHAPE_POLY_SET(); ts.AddOutline(tab)
ps=big.GetPolyShape(); ps.BooleanAdd(ts); big.SetPolyShape(ps)
print('outline pts',ps.Outline(0).PointCount(),'outlines',ps.OutlineCount())
# 2) swap J1 to the original horizontal JST
old=b.FindFootprintByReference('J1')
nj=o.FindFootprintByReference('J1').Duplicate(); nj.SetParent(b)
nj.SetPath(old.GetPath()); nj.SetValue(old.GetValue())
for fl in old.GetFields():
    if fl.GetName() not in ('Reference','Value','Footprint'):
        nj.SetField(fl.GetName(),fl.GetText())
nets={p.GetNumber():p.GetNet() for p in old.Pads()}
b.Remove(old); b.Add(nj)
for p in nj.Pads(): p.SetNet(nets.get(p.GetNumber(),b.FindNet('')))
# 3) place
place={'J3':(108.0,160.3,0),'J1':(116.5,157.4,0),'SW1':(129.0,160.4,0)}
for r,(x,y,a) in place.items():
    f=b.FindFootprintByReference(r)
    if f.IsFlipped(): f.Flip(f.GetPosition(),False)
    f.SetOrientationDegrees(a); f.SetPosition(V(FM(x),FM(y)))
    f.Reference().SetVisible(False)
    c=f.GetCourtyard(pcbnew.F_CrtYd).BBox()
    print(r,'crt',round(M(c.GetLeft()),2),round(M(c.GetTop()),2),round(M(c.GetRight()),2),round(M(c.GetBottom()),2),[(p.GetNumber(),round(M(p.GetPosition().x),2),round(M(p.GetPosition().y),2)) for p in f.Pads()])
# 4) silk
def find(txt,layer,x,y):
    for d in b.GetDrawings():
        if isinstance(d,pcbnew.PCB_TEXT) and d.GetText()==txt and d.GetLayer()==layer and abs(M(d.GetPosition().x)-x)<0.1 and abs(M(d.GetPosition().y)-y)<0.1: return d
F,B=pcbnew.F_SilkS,pcbnew.B_SilkS
movesF=[('+',95.9,107.1,116.5,155.85),('-',97.9,107.1,118.5,155.85),('+',97.95,96.4,108.0,155.85),('-',97.95,98.94,110.54,155.85)]
for t,x,y,nx,ny in movesF:
    d=find(t,F,x,y); d.SetTextAngleDegrees(0); d.SetTextSize(V(FM(0.8),FM(0.8))); d.SetPosition(V(FM(nx),FM(ny)))
for t,x,y in (('BAT+',95.9,101.7),('-',97.9,101.7),('+',96.33,108.09)):
    d=find(t,B,x,y); b.Remove(d)
d=find('J1 4xAA',B,96.9,96.3); d.SetTextAngleDegrees(0); d.SetPosition(V(FM(113.0),FM(162.6)))
for d in b.GetDrawings():
    if d.GetLayer()==F and isinstance(d,pcbnew.PCB_SHAPE) and d.GetShape()==pcbnew.SHAPE_T_RECT and abs(M(d.GetStart().x)-91.7)<0.2:
        d.SetStart(V(FM(103.3),FM(155.15))); d.SetEnd(V(FM(141.0),FM(163.75)))
    if isinstance(d,pcbnew.PCB_TEXT) and d.GetText()=='BATTERY IN':
        d.SetTextAngleDegrees(90); d.SetPosition(V(FM(138.0),FM(159.45))); d.SetTextSize(V(FM(1.0),FM(1.0)))
# 5) rip BAT_RAW / PWR_G tracks
n=0
for t in list(b.GetTracks()):
    if t.GetNetname() in ('/BAT_RAW','/PWR_G'): b.Remove(t); n+=1
print('ripped',n)
b.Save(sys.argv[2])
