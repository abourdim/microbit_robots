import pcbnew,sys,math
b=pcbnew.LoadBoard(sys.argv[1]); M=pcbnew.ToMM; FM=pcbnew.FromMM; V=pcbnew.VECTOR2I
for z in b.Zones(): z.UnFill()
def P(p): return (round(M(p.x),3),round(M(p.y),3))
rm=[]
for t in list(b.GetTracks()):
    if t.GetClass()!='PCB_TRACK': continue
    n=t.GetNetname(); s,e=P(t.GetStart()),P(t.GetEnd())
    if n=='+3V3' and (135.155,137.3) in (s,e) and abs(M(t.GetLength())-1.014)<0.01: t.SetWidth(FM(0.3)); print('narrow')
    if n=='/BAT_RAW' and t.GetLayerName()=='B.Cu':
        if {s,e} in ({(106.75,147.537),(107.8,148.587)},{(107.8,148.587),(107.8,150.6)},{(107.8,150.6),(108.6,151.4)}): rm.append(t)
        elif (108.6,151.4) in (s,e):
            if s==(108.6,151.4): t.SetStart(V(FM(109.1),FM(151.4)))
            else: t.SetEnd(V(FM(109.1),FM(151.4)))
for t in rm: b.Remove(t)
N=b.FindNet('/BAT_RAW')
for a,c,w in (((106.75,147.537),(107.5,147.537),0.6),((107.5,147.537),(108.3,148.337),0.8),((108.3,148.337),(108.3,150.6),0.8),((108.3,150.6),(109.1,151.4),0.8)):
    t=pcbnew.PCB_TRACK(b); t.SetStart(V(FM(a[0]),FM(a[1]))); t.SetEnd(V(FM(c[0]),FM(c[1]))); t.SetWidth(FM(w)); t.SetLayer(pcbnew.B_Cu); t.SetNet(N); b.Add(t)
print('removed',len(rm)); b.Save(sys.argv[2])
