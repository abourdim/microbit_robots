import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); FM=pcbnew.FromMM; V=pcbnew.VECTOR2I
for txt,x,y in (('+',97.95,96.4),('-',97.95,98.94)):
    t=pcbnew.PCB_TEXT(b); t.SetText(txt); t.SetLayer(pcbnew.F_SilkS); t.SetTextSize(V(FM(1.0),FM(1.0))); t.SetTextThickness(FM(0.18))
    t.SetPosition(V(FM(x),FM(y))); b.Add(t)
b.Save(sys.argv[2])
