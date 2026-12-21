import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); g=pcbnew.LoadBoard('b_g.kicad_pcb'); M=pcbnew.ToMM; FM=pcbnew.FromMM; V=pcbnew.VECTOR2I
def big(bd): return max([d for d in bd.GetDrawings() if d.GetLayerName()=='Edge.Cuts' and d.GetShapeStr()=='Polygon'],key=lambda d:d.GetPolyShape().Outline(0).PointCount())
big(b).SetPolyShape(big(g).GetPolyShape())
def mv(r,x,y,a=None,bottom=None):
    f=b.FindFootprintByReference(r)
    if bottom is not None and f.IsFlipped()!=bottom: f.Flip(f.GetPosition(),False)
    if a is not None: f.SetOrientationDegrees(a)
    f.SetPosition(V(FM(x),FM(y))); return f
mv('F1',104.5,142.4)
mv('C16',139.2,150.3,90)
FP={}
for r,(x,y) in {'J3':(106.0,149.0),'J1':(159.0,145.95),'SW1':(146.5,150.4)}.items():
    f=mv(r,x,y,180,True); FP[r]=[(p.GetNumber(),M(p.GetPosition().x),M(p.GetPosition().y)) for p in f.Pads()]; f.Reference().SetVisible(False)
    print(r,[(p.GetNumber(),round(M(p.GetPosition().x),2),round(M(p.GetPosition().y),2)) for p in f.Pads()])
# silk
F,B=pcbnew.F_SilkS,pcbnew.B_SilkS
for d in list(b.GetDrawings()):
    if d.GetLayer()==F and isinstance(d,pcbnew.PCB_SHAPE) and d.GetShape()==pcbnew.SHAPE_T_RECT and abs(M(d.GetStart().y)-155.15)<0.2: b.Remove(d); continue
    if isinstance(d,pcbnew.PCB_TEXT):
        t=d.GetText(); x,y=M(d.GetPosition().x),M(d.GetPosition().y)
        if t in('+','-') and abs(y-155.85)<0.1 and d.GetLayer()==F: b.Remove(d)
        elif t=='BATTERY IN': b.Remove(d)
        elif t=='J1 4xAA' and d.GetLayer()==B: b.Remove(d)
def txt(s,x,y,layer,sz=0.8,ang=0):
    t=pcbnew.PCB_TEXT(b); t.SetText(s); t.SetLayer(layer); t.SetTextSize(V(FM(sz),FM(sz))); t.SetTextThickness(FM(sz*0.15))
    if layer==B: t.SetMirrored(True)
    t.SetTextAngleDegrees(ang); t.SetPosition(V(FM(x),FM(y))); b.Add(t)
J3=FP['J3']; J1=FP['J1']
for k in ('J3','J1'):
    for n,px,py in FP[k]:
        if n in('1','2'): txt('+' if n=='1' else '-',px,py-(1.9 if k=='J3' else 1.5),B,0.9)
txt('BATTERY IN',125.0,151.4,B,1.0)
txt('screw',106.0,151.5,B,0.7); txt('JST',159.0,151.6,B,0.7); txt('ON/OFF',146.5,148.0,B,0.7)
b.Save(sys.argv[2])
