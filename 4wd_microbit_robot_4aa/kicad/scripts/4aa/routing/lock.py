import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1])
for r in ('J9','J10','J12','J13','J22'): b.FindFootprintByReference(r).SetLocked(True)
pcbnew.SaveBoard(sys.argv[2],b)
