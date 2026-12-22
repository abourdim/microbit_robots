import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); o=pcbnew.LoadBoard('/home/user/work/orig_board.kicad_pcb')
FM=pcbnew.FromMM; M=pcbnew.ToMM; V=pcbnew.VECTOR2I
moves={'J1':(95.9,103.55),'SW1':(96.5,112.4)}
# move silk texts that belong to J1/SW1 area (board texts inside their old bbox)
for r,(x,y) in moves.items():
    f=b.FindFootprintByReference(r); bb=f.GetBoundingBox(False); bb.Inflate(FM(1.0))
    d=V(FM(x),FM(y))-f.GetPosition()
    for t in list(b.GetDrawings()):
        if isinstance(t,pcbnew.PCB_TEXT) and t.GetLayer()==pcbnew.F_SilkS and bb.Contains(t.GetPosition()) and t.GetText() not in ('BATTERY IN',):
            t.Move(d)
    f.SetPosition(V(FM(x),FM(y)))
src=o.FindFootprintByReference('J3')
j3=src.Duplicate(); j3.SetParent(b); b.Add(j3)
j3.SetOrientationDegrees(270); j3.SetPosition(V(FM(95.9),FM(96.4)))
for p in j3.Pads():
    if p.GetNumber()=='1': p.SetNet(b.FindNet('/BAT_RAW'))
    elif p.GetNumber()=='2': p.SetNet(b.FindNet('GND'))
    else: p.SetNet(b.FindNet(''))  if b.FindNet('') else None
c=j3.GetCourtyard(pcbnew.F_CrtYd).BBox(); print('J3 crt',M(c.GetLeft()),M(c.GetTop()),M(c.GetRight()),M(c.GetBottom()))
for p in j3.Pads(): print(' pad',p.GetNumber(),M(p.GetPosition().x),M(p.GetPosition().y),p.GetNetname())
j3.Value().SetVisible(False)
for fl in j3.GetFields():
    if fl.GetName()=='LCSC': fl.SetVisible(False)
# frame + label
for d in b.GetDrawings():
    if d.GetLayer()==pcbnew.F_SilkS and isinstance(d,pcbnew.PCB_SHAPE) and d.GetShape()==pcbnew.SHAPE_T_RECT:
        s,e=d.GetStart(),d.GetEnd()
        if abs(M(s.x)-91.94)<0.3 and abs(M(s.y)-94.35)<0.3:
            d.SetStart(V(FM(91.7),FM(94.2))); d.SetEnd(V(FM(100.6),FM(117.9))); print('frame moved')
    if isinstance(d,pcbnew.PCB_TEXT) and d.GetText()=='BATTERY IN':
        d.SetTextAngleDegrees(0); d.SetPosition(V(FM(96.1),FM(118.75))); d.SetTextSize(V(FM(0.8),FM(0.8))); print('label moved')
b.Save(sys.argv[2])
