import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); M=pcbnew.ToMM; FM=pcbnew.FromMM; V=pcbnew.VECTOR2I
for z in b.Zones(): z.UnFill()
def inb(t,x0,y0,x1,y1): return all(x0<=M(p.x)<=x1 and y0<=M(p.y)<=y1 for p in (t.GetStart(),t.GetEnd()))
A=(106.75,147.537); B=(138.1,147.787)
n=0; ripped=set()
for t in list(b.GetTracks()):
    net=t.GetNetname(); isv=t.GetClass()=='PCB_VIA'
    if isv:
        p=(round(M(t.GetPosition().x),3),round(M(t.GetPosition().y),3))
        if net=='/BAT_RAW' and p in (A,B): continue
        if net in ('/BAT_RAW','/PWR_G') and inb(t,106.6,146.9,138.9,151.9): b.Remove(t); n+=1; ripped.add(net)
        continue
    if t.GetLayerName()=='B.Cu' and net in ('/BAT_RAW','GND','/PWR_G') and inb(t,106.6,146.9,143.0,151.9): b.Remove(t); n+=1; ripped.add(net)
print('removed',n,ripped)
N=b.FindNet('/BAT_RAW')
pts=[A,(107.8,148.587),(107.8,150.6),(108.6,151.4),(137.3,151.4),(138.1,150.6),B]
for a,c in zip(pts,pts[1:]):
    t=pcbnew.PCB_TRACK(b); t.SetStart(V(FM(a[0]),FM(a[1]))); t.SetEnd(V(FM(c[0]),FM(c[1]))); t.SetWidth(FM(0.8)); t.SetLayer(pcbnew.B_Cu); t.SetNet(N); b.Add(t)
b.Save(sys.argv[2])
