# 2S only: open the way for four boxed-in GND pin groups (C16.2, U7.21, U10.2, U5.11-13), then give each one a via to the back GND plane
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); V = lambda x, y: pcbnew.VECTOR2I(round(x * 1e6), round(y * 1e6)); M = pcbnew.ToMM
near = lambda q, x, y: abs(M(q.x) - x) < .02 and abs(M(q.y) - y) < .02
def track(net, L, pts, w=0.25):
    for a, c in zip(pts, pts[1:]):
        k = pcbnew.PCB_TRACK(b); k.SetStart(V(*a)); k.SetEnd(V(*c)); k.SetWidth(round(w * 1e6)); k.SetLayer(L); k.SetNet(b.FindNet(net)); b.Add(k)
def cut(net, L, p, q):
    hit = [t for t in b.GetTracks() if t.GetClass() == 'PCB_TRACK' and t.GetNetname() == net and t.GetLayer() == L
           and (near(t.GetStart(), *p) and near(t.GetEnd(), *q) or near(t.GetStart(), *q) and near(t.GetEnd(), *p))]
    assert hit, (net, p, q)
    for t in hit: b.Delete(t)
F, B = pcbnew.F_Cu, pcbnew.B_Cu
cut('/BTN_U1', B, (131.02, 127.05), (144.83, 127.05))
v = [t for t in b.GetTracks() if t.GetClass() == 'PCB_VIA' and t.GetNetname() == '/BTN_U1' and near(t.GetPosition(), 131.02, 127.05)]
assert len(v) == 1; v[0].SetPosition(V(131.02, 127.5))
track('/BTN_U1', B, [(131.02, 127.5), (144.38, 127.5), (144.83, 127.05)])
cut('/BTN_U1', F, (131.02, 127.05), (131.02, 128.38)); track('/BTN_U1', F, [(131.02, 127.5), (131.02, 128.38)])
R = 'Net-(U10-~{RESET})'
cut(R, F, (128.53, 59.92), (131.71, 59.92)); cut(R, F, (131.71, 59.92), (131.98, 59.66))
track(R, F, [(128.53, 59.92), (129.86, 59.92), (130.04, 60.1), (131.54, 60.1), (131.98, 59.66)])
S = '/OLED_R_SCL'
cut(S, B, (127.44, 50.28), (146.67, 50.28))
track(S, B, [(127.44, 50.28), (130.9, 50.28), (131.2, 50.58), (132.7, 50.58), (133.0, 50.28), (146.67, 50.28)])
for x, y in ((131.95, 49.85), (130.15, 126.95), (138.8, 126.85), (130.45, 59.32), (170.45, 111.4)):
    k = pcbnew.PCB_VIA(b); k.SetPosition(V(x, y)); k.SetWidth(600000); k.SetDrill(300000); k.SetNet(b.FindNet('GND')); b.Add(k)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(sys.argv[2], b)
