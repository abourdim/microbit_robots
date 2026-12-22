import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1])
print('ses',pcbnew.ImportSpecctraSES(b,sys.argv[2]))
for t in b.GetTracks(): t.SetLocked(False)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(sys.argv[3])
