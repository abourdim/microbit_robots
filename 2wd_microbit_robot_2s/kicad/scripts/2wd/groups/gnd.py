"""tie the ground pour together: gnd.py in.kicad_pcb out.kicad_pcb. Vias where separate F and B islands overlap; prints what is left (KiCad python)"""
import pcbnew, sys, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from layout import SOLID
b = pcbnew.LoadBoard(sys.argv[1]); F = pcbnew.FromMM; M = pcbnew.ToMM; Ls = (pcbnew.F_Cu, pcbnew.B_Cu); g = b.FindNet('GND')
def fill(): pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.BuildConnectivity()
zs = [z for z in b.Zones() if z.GetNetname() == 'GND']
def run():
    fill(); out = []; par = {}
    def f(i):
        while par[i] != i: i = par[i]
        return i
    for i, L in enumerate(Ls):
        for z in zs:
            if z.IsOnLayer(L):
                s = z.GetFilledPolysList(L)
                for k in range(s.OutlineCount()):
                    p = pcbnew.SHAPE_POLY_SET(); p.AddOutline(s.Outline(k))
                    for h in range(s.HoleCount(k)): p.AddHole(s.Hole(k, h))
                    out.append((i, p, p.BBox()))
    par = {i: i for i in range(len(out))}; pts = {}
    items = []
    for t in b.GetTracks():
        if t.GetNetname() == 'GND': items.append(([t.GetPosition()] if t.GetClass() == 'PCB_VIA' else [t.GetStart(), t.GetEnd()], [0, 1] if t.GetClass() == 'PCB_VIA' else [Ls.index(t.GetLayer())], M(t.GetWidth(Ls[0]) if t.GetClass() == 'PCB_VIA' else t.GetWidth()) / 2))
    for p in b.GetPads():
        if p.GetNetname() == 'GND' and p.HasHole(): items.append(([p.GetPosition()], [0, 1], M(max(p.GetSize().x, p.GetSize().y)) / 2 + .35))
    for q, l, r in items:
        hit = [i for i, (a, p, bb) in enumerate(out) if a in l and any(bb.GetInflated(F(1)).Contains(x) and p.Collide(x, F(r)) for x in q)]
        for i in hit[1:]: par[f(i)] = f(hit[0])
    return out, par, f
new = 0
holes = [(M(p.GetPosition().x), M(p.GetPosition().y), M(max(p.GetDrillSize().x, p.GetDrillSize().y)) / 2) for p in b.GetPads() if p.HasHole()] + [(M(t.GetPosition().x), M(t.GetPosition().y), M(t.GetDrillValue()) / 2) for t in b.GetTracks() if t.GetClass() == 'PCB_VIA']
smd = [p for p in b.GetPads() if not p.HasHole()]
for rnd in range(3):
    out, par, f = run(); add = 0
    order = sorted(range(len(out)), key=lambda i: out[i][1].Area())
    for i in order:
        li, p, bb = out[i]
        if f(i) == f(order[-1]): continue
        best = None; x0, y0, x1, y1 = [M(v) for v in (bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom())]
        st = .1 if (x1 - x0) * (y1 - y0) < 60 else .25
        for a in range(int((x1 - x0) / st) + 1):
            for c in range(int((y1 - y0) / st) + 1):
                x, y = x0 + a * st, y0 + c * st; v = pcbnew.VECTOR2I(F(x), F(y))
                if not p.Contains(v) or any(math.hypot(x - h[0], y - h[1]) < h[2] + .41 for h in holes): continue
                if any(q.GetBoundingBox().GetInflated(F(.32)).Contains(v) for q in smd): continue
                o = next((j for j in order[::-1] if out[j][0] != li and f(j) != f(i) and out[j][2].Contains(v) and out[j][1].Contains(v)), None)
                if o is None: continue
                # copper of the via must stay inside both fills (they already keep the clearance)
                if any(not out[k][1].Contains(pcbnew.VECTOR2I(F(x + .27 * math.cos(t)), F(y + .27 * math.sin(t)))) for k in (i, o) for t in [k * math.pi / 6 for k in range(12)]): continue
                w = out[o][1].Area()
                if best is None or w > best[0]: best = (w, x, y, o)
        if best:
            _, x, y, o = best; t = pcbnew.PCB_VIA(b); t.SetPosition(pcbnew.VECTOR2I(F(x), F(y))); t.SetWidth(F(.5)); t.SetDrill(F(.3)); t.SetNet(g); b.Add(t); holes.append((x, y, .15)); par[f(i)] = f(o); add += 1; new += 1
    if not add: break
out, par, f = run(); print('vias added', new)
for r, n in SOLID: next(x for x in b.GetFootprints() if x.GetReference() == r).FindPadByNumber(n).SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
fill(); pcbnew.SaveBoard(sys.argv[2], b)
if len(sys.argv) > 3:  # glue lines for the router: which pads / tracks the pour joins (indexes as in rio.py dump of the saved board)
    b = pcbnew.LoadBoard(sys.argv[2]); zs = [z for z in b.Zones() if z.GetNetname() == 'GND']; o = open(sys.argv[3], 'w'); g = b.FindNet('GND').GetNetCode()
    out, par, f = run(); big = f(max(range(len(out)), key=lambda i: out[i][1].Area())); left = set()
    def grp(q, ls, r):
        for i, (a, p, bb) in enumerate(out):
            if a in ls and bb.GetInflated(F(1)).Contains(q) and p.Collide(q, F(r)): return f(i)
    i = -1
    for p in b.GetPads():
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH: continue
        ls = [k for k, L in enumerate(Ls) if p.IsOnLayer(L)]; pol = set()
        for L in Ls:
            if p.IsOnLayer(L):
                s = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(s, L, 0, F(.005), pcbnew.ERROR_OUTSIDE)
                for k in range(s.OutlineCount()): c = s.Outline(k); pol.add(tuple((c.CPoint(j).x, c.CPoint(j).y) for j in range(c.PointCount())))
        i += len(pol)
        if p.GetNetname() != 'GND' or not ls: continue
        k = None; e = p.GetEffectiveShape(Ls[ls[0]])
        for m, (a, q, bb) in enumerate(out):
            if a in ls and bb.Intersects(p.GetBoundingBox()) and q.Collide(e, F(.01)): k = f(m); break
        if k is not None: o.write('GP %d %d\n' % (i, k))
        if k != big: left.add((p.GetParentFootprint().GetReference(), p.GetNumber()))
    for i, t in enumerate(b.GetTracks()):
        if t.GetNetname() == 'GND':
            k = grp(t.GetPosition(), [0, 1] if t.GetClass() == 'PCB_VIA' else [Ls.index(t.GetLayer())], .1)
            if k is not None: o.write('GT %d %d\n' % (i, k))
    o.write('NET %d 0.25 0.2\n' % g); print('pads still off the ground:', sorted(left))
