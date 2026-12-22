import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); M=pcbnew.ToMM; FM=pcbnew.FromMM; V=pcbnew.VECTOR2I
for z in b.Zones(): z.UnFill()
def inb(t,x0,y0,x1,y1): return all(x0<=M(p.x)<=x1 and y0<=M(p.y)<=y1 for p in (t.GetStart(),t.GetEnd()))
f=b.FindFootprintByReference('C4'); p=f.GetPosition(); f.SetPosition(V(p.x-FM(0.12),p.y))
TR=list(b.GetTracks()); rm=[]
for t in TR:
    n=t.GetNetname()
    if n=='/PWR_G' and t.GetClass()=='PCB_TRACK' and t.GetLayerName()=='B.Cu' and inb(t,142.6,149.45,144.6,149.95) and not (abs(M(t.GetStart().x)-140.85)<0.01 or abs(M(t.GetEnd().x)-140.85)<0.01): rm.append(t)
    elif n=='GND' and t.GetClass()=='PCB_TRACK' and t.GetLayerName()=='B.Cu' and (lambda bb: M(bb.GetRight())>105.5 and M(bb.GetLeft())<106.8 and M(bb.GetBottom())>146.2 and M(bb.GetTop())<147.6)(t.GetBoundingBox()): rm.append(t)
for t in rm: b.Remove(t)
N=b.FindNet('/PWR_G')
for a,c in (((142.7,149.5),(143.15,149.5)),((143.15,149.5),(143.55,149.9)),((143.55,149.9),(144.55,149.9))):
    t=pcbnew.PCB_TRACK(b); t.SetStart(V(FM(a[0]),FM(a[1]))); t.SetEnd(V(FM(c[0]),FM(c[1]))); t.SetWidth(FM(0.2)); t.SetLayer(pcbnew.B_Cu); t.SetNet(N); b.Add(t)
print('removed',len(rm)); b.Save(sys.argv[2])
