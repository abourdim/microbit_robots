import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); M=pcbnew.ToMM
net=sys.argv[3]; x0,y0,x1,y1=map(float,sys.argv[4].split(','))
for z in b.Zones(): z.UnFill()
n=0
for t in list(b.GetTracks()):
    if t.GetNetname()!=net: continue
    pts=[t.GetStart(),t.GetEnd()]
    if all(x0<=M(p.x)<=x1 and y0<=M(p.y)<=y1 for p in pts): b.Remove(t); n+=1
print('ripped',n); b.Save(sys.argv[2])
