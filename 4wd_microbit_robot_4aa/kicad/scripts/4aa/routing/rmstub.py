import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); FM=pcbnew.FromMM
pts=[(89.1752,41.5111),(121.6267,145.9025)]
for t in list(b.GetTracks()):
    if t.GetClass()=='PCB_TRACK' and t.GetLength()<FM(0.15):
        for x,y in pts:
            if t.HitTest(pcbnew.VECTOR2I(FM(x),FM(y))): print('del',t.GetNetname()); b.Delete(t); break
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(sys.argv[2])
