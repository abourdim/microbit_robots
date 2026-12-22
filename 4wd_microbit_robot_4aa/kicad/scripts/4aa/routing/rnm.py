import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1])
m=dict(a.split('=') for a in sys.argv[3:])
for d in b.GetDrawings():
    if isinstance(d,pcbnew.PCB_TEXT) and d.GetText() in m: d.SetText(m[d.GetText()])
b.Save(sys.argv[2])
