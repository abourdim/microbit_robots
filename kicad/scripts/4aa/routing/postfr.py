import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); o=pcbnew.LoadBoard(sys.argv[3]); M=pcbnew.ToMM; FM=pcbnew.FromMM; V=pcbnew.VECTOR2I
YMAX=152.0
for d in b.GetDrawings():
    if d.GetLayer()==pcbnew.F_SilkS and not isinstance(d,pcbnew.PCB_TEXT) and d.GetShape()==pcbnew.SHAPE_T_RECT:
        s,e=d.GetStart(),d.GetEnd()
        if M(e.y)>YMAX: d.SetEnd(V(e.x,FM(YMAX))); print('clip',round(M(s.x),1))
        if M(s.y)>YMAX: d.SetStart(V(s.x,FM(YMAX)))
        if abs(M(s.x)-98.22)<0.05 and M(s.y)>130: d.SetStart(V(FM(100.8),s.y))
old={d.GetText():d for d in o.GetDrawings() if isinstance(d,pcbnew.PCB_TEXT) and d.GetLayer()==pcbnew.F_SilkS}
for d in b.GetDrawings():
    if isinstance(d,pcbnew.PCB_TEXT) and d.GetText() in sys.argv[4].split(','):
        od=old[d.GetText()]; d.SetPosition(od.GetPosition()); d.SetTextAngle(od.GetTextAngle()); d.SetTextSize(od.GetTextSize()); d.SetTextThickness(od.GetTextThickness()); print('old pos',d.GetText())
b.Save(sys.argv[2])
