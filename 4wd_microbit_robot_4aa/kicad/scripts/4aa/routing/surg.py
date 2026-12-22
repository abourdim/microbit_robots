import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); M=pcbnew.ToMM; FM=pcbnew.FromMM; V=pcbnew.VECTOR2I
for z in b.Zones(): z.UnFill()
def inb(t,x0,y0,x1,y1): return all(x0<=M(p.x)<=x1 and y0<=M(p.y)<=y1 for p in (t.GetStart(),t.GetEnd()))
rules=[('/BAT_RAW','B.Cu',(106.5,147.3,138.5,148.1)),('GND','B.Cu',(107.5,151.2,134.5,151.4)),('GND','B.Cu',(136.5,148.6,144.4,148.8)),
       ('/XSHUT_C',None,(129.9,149.4,131.4,149.6)),('/MOT_EN','F.Cu',(124.6,146.0,128.3,149.6)),('/MOT_EN','F.Cu',(128.18,145.95,129.65,146.15))]
n=0
for t in list(b.GetTracks()):
    for net,ly,bx in rules:
        if t.GetNetname()==net and (ly is None or (t.GetClass()!='PCB_VIA' and t.GetLayerName()==ly)) and inb(t,*bx): b.Remove(t); n+=1; break
print('removed',n)
def path(net,pts,via=None):
    N=b.FindNet(net)
    for a,c in zip(pts,pts[1:]):
        t=pcbnew.PCB_TRACK(b); t.SetStart(V(FM(a[0]),FM(a[1]))); t.SetEnd(V(FM(c[0]),FM(c[1]))); t.SetWidth(FM(0.2)); t.SetLayer(pcbnew.F_Cu); t.SetNet(N); b.Add(t)
    if via:
        v=pcbnew.PCB_VIA(b); v.SetPosition(V(FM(via[0]),FM(via[1]))); v.SetWidth(FM(0.6)); v.SetDrill(FM(0.3)); v.SetNet(N); b.Add(v)
path('/XSHUT_C',[(131.3125,149.525),(129.6,149.525),(129.0,148.925),(129.0,147.6)],(129.0,147.6))
path('/MOT_EN',[(124.6875,149.525),(127.9,149.525),(127.9,147.737),(129.637,146.0)])
path('/BUZZ',[(124.6875,148.225),(127.0,148.225)],(127.0,148.225))
b.Save(sys.argv[2])
