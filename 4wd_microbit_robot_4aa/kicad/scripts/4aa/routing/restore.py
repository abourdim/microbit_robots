import pcbnew,sys
a=pcbnew.LoadBoard(sys.argv[1]); b=pcbnew.LoadBoard(sys.argv[2]); net=sys.argv[4]
have={t.m_Uuid.AsString() for t in b.GetTracks()}
n=b.FindNet(net); k=0
for t in a.GetTracks():
    if t.GetNetname()==net and t.m_Uuid.AsString() not in have:
        c=t.Duplicate(); 
        if c is None: continue
        c.SetParent(b); c.SetNet(n); b.Add(c); k+=1
print('restored',k)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(sys.argv[3])
