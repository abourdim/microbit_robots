"""clean-up after route_rear.sh: fix_rear.py in.kicad_pcb out.kicad_pcb. Coordinates only fit that result."""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); F = pcbnew.FromMM; M = pcbnew.ToMM; V = lambda p: pcbnew.VECTOR2I(F(p[0]), F(p[1]))
near = lambda p, q: abs(M(p.x) - q[0]) < .006 and abs(M(p.y) - q[1]) < .006
def rm(net, a, c, L):
    h = [t for t in b.GetTracks() if t.GetClass() == 'PCB_TRACK' and t.GetNetname() == net and t.GetLayer() == L and ((near(t.GetStart(), a) and near(t.GetEnd(), c)) or (near(t.GetStart(), c) and near(t.GetEnd(), a)))]
    assert h, (net, a, c)
    for t in h: b.Delete(t)
def path(net, pts, w, L):
    for a, c in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(V(a)); t.SetEnd(V(c)); t.SetWidth(F(w)); t.SetLayer(L); t.SetNet(b.FindNet(net)); b.Add(t)
def via(net, p):
    v = pcbnew.PCB_VIA(b); v.SetPosition(V(p)); v.SetWidth(F(.6)); v.SetDrill(F(.3)); v.SetNet(b.FindNet(net)); b.Add(v)
T, B = pcbnew.F_Cu, pcbnew.B_Cu
# battery feed: more room to F1 pad 2
rm('/BAT_RAW', (163.6, 135.3), (163.6, 138.6), T); rm('/BAT_RAW', (163.6, 138.6), (162.8, 139.4), T); rm('/BAT_RAW', (162.8, 139.4), (162.8, 140.2), T)
path('/BAT_RAW', [(163.6, 135.3), (163.6, 139.9), (162.6, 140.9)], .8, T)
# second via at each layer change of the 4 A feed
for p in ((167.3, 81.5), (165.9, 89.2), (163.03, 134.73)): via('/BAT_RAW', p)
path('/BAT_RAW', [(167.3, 80.7), (167.3, 81.5)], .8, T); path('/BAT_RAW', [(165.9, 88.4), (165.9, 89.2)], .8, B)
path('/BAT_RAW', [(160.9, 131.4)], .8, B); path('/BAT_RAW', [(163.6, 135.3), (163.03, 134.73)], .8, T)
# GND via off NEO_D6
for t in list(b.GetTracks()):
    if t.GetNetname() == 'GND' and t.GetClass() == 'PCB_VIA' and near(t.GetPosition(), (165.8, 129.4)): t.SetPosition(V((165.88, 129.47)))
    elif t.GetNetname() == 'GND' and t.GetClass() == 'PCB_TRACK' and abs(M(t.GetStart().x) - 162.6) < .1 and abs(M(t.GetStart().y) - 91.4) < .1: b.Delete(t)
# BUMP_RL and PWR_G give SW1 its thermal spokes
rm('/BUMP_RL', (104.6, 148.5), (104.6, 148.2), T); path('/BUMP_RL', [(104.53, 148.18), (104.6, 148.25), (104.6, 148.5)], .25, T)
rm('/BUMP_RL', (114.1, 148.5), (104.6, 148.5), B); rm('/BUMP_RL', (116.7, 151.1), (114.1, 148.5), B)
path('/BUMP_RL', [(104.6, 148.5), (104.9, 148.2), (113.8, 148.2), (116.7, 151.1)], .25, B)
for a, c in (((107.0, 150.6), (108.2, 149.4)), ((108.2, 149.4), (111.2, 149.4)), ((111.2, 149.4), (113.5, 151.7))): rm('/PWR_G', a, c, B)
path('/PWR_G', [(106.8, 150.8), (106.8, 150.1), (108.1, 148.8), (111.8, 148.8), (113.5, 150.5), (113.5, 151.7)], .25, B)
# labels
for d in b.GetDrawings():
    if d.GetLayer() == pcbnew.F_SilkS and hasattr(d, 'GetText'):
        if d.GetText() == 'POWER IN': d.SetTextSize(V((.9, .9))); d.SetPosition(V((159.7, 131.75)))
        elif d.GetText() == 'MOTOR SWITCH': d.SetTextSize(V((.9, .9)))
        elif d.GetText() == '+' and near(d.GetPosition(), (156.2, 144.9)): d.SetPosition(V((155.5, 144.9)))
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(sys.argv[2], b)
