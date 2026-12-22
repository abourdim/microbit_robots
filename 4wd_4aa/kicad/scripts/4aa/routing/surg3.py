import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); M=pcbnew.ToMM; FM=pcbnew.FromMM; V=pcbnew.VECTOR2I
for z in b.Zones(): z.UnFill()
def inb(t,x0,y0,x1,y1): return all(x0<=M(p.x)<=x1 and y0<=M(p.y)<=y1 for p in (t.GetStart(),t.GetEnd()))
R=[('/BUZZ',(100,140,140,152)),('/XSHUT_C',(100,20,140,152)),('VSYS',(116.5,133,123,142.5)),('/BUMP_RL',(124,150.4,136,151.2))]
n=0
for t in list(b.GetTracks()):
    for net,bx in R:
        if t.GetNetname()==net and inb(t,*bx): b.Remove(t); n+=1; break
print('removed',n)
b.Save(sys.argv[2])
