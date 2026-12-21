import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); M=pcbnew.ToMM; FM=pcbnew.FromMM; V=pcbnew.VECTOR2I
for d in b.GetDrawings():
    if d.GetLayer()!=pcbnew.F_SilkS: continue
    if isinstance(d,pcbnew.PCB_TEXT):
        pos={'REVERSE + ON/OFF':(114.9,151.75),'I/O EXPANDER':(128.0,151.85),'3V3 LDO':(148.6,151.6)}.get(d.GetText())
        if pos: d.SetTextSize(V(FM(0.7),FM(0.7))); d.SetTextThickness(FM(0.12)); d.SetPosition(V(FM(pos[0]),FM(pos[1]))); print('moved',d.GetText())
    elif isinstance(d,pcbnew.PCB_SHAPE) and d.GetShape()==pcbnew.SHAPE_T_RECT:
        s,e=d.GetStart(),d.GetEnd()
        if M(max(s.y,e.y))>152.2 and M(min(s.y,e.y))<152 and 99<M(min(s.x,e.x))<165:
            if s.y>e.y: d.SetStart(V(s.x,FM(152.2)))
            else: d.SetEnd(V(e.x,FM(152.2)))
            print('clipped frame',M(s.x),M(s.y))
b.Save(sys.argv[2])
