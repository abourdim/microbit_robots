"""board <-> router text: rio.py dump board.kicad_pcb out.txt | rio.py load board.kicad_pcb in.txt out.kicad_pcb (KiCad python)"""
import pcbnew, sys
from collections import Counter
F = pcbnew.FromMM; M = pcbnew.ToMM; Ls = (pcbnew.F_Cu, pcbnew.B_Cu)
b = pcbnew.LoadBoard(sys.argv[2])
if sys.argv[1] == 'dump':
    o = open(sys.argv[3], 'w'); W = {}
    def poly(s, i): c = s.Outline(i); return '%d %s' % (c.PointCount(), ' '.join('%.4f %.4f' % (M(c.CPoint(k).x), M(c.CPoint(k).y)) for k in range(c.PointCount())))
    pn = Counter()
    for p in b.GetPads():
        n = p.GetNetCode(); q = p.GetPosition(); h = p.HasHole()
        if h: o.write('HOLE %.4f %.4f %.4f %d\n' % (M(q.x), M(q.y), M(max(p.GetDrillSize().x, p.GetDrillSize().y)) / 2, n if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH else -1))
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH: continue
        pn[n] += 1; r = {}
        for i, L in enumerate(Ls):
            if p.IsOnLayer(L):
                s = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(s, L, 0, F(.005), pcbnew.ERROR_OUTSIDE)
                for k in range(s.OutlineCount()): r[poly(s, k)] = r.get(poly(s, k), 0) | 1 << i
        for k, l in r.items(): o.write('PAD %d %d %d %s\n' % (n, l, not h, k))
    for t in b.GetTracks():
        s, e = t.GetStart(), t.GetEnd(); n = t.GetNetCode()
        if t.GetClass() == 'PCB_VIA': o.write('VIA %d %.4f %.4f %.4f %.4f 0\n' % (n, M(s.x), M(s.y), M(t.GetWidth(Ls[0])), M(t.GetDrillValue())))
        else:
            o.write('TRK %d %d %.4f %.4f %.4f %.4f %.4f\n' % (n, Ls.index(t.GetLayer()), M(s.x), M(s.y), M(e.x), M(e.y), M(t.GetWidth())))
            W.setdefault(n, Counter())[round(M(t.GetWidth()), 2)] += M(t.GetLength()) + .01
    for d in b.GetDrawings():
        if d.GetLayer() == pcbnew.Edge_Cuts:
            s = pcbnew.SHAPE_POLY_SET()
            if d.GetShapeStr() == 'Polygon':
                c = d.GetPolyShape().Outline(0); q = [(M(c.CPoint(k).x), M(c.CPoint(k).y)) for k in range(c.PointCount())]; q = list(zip(q, q[1:] + q[:1]))
            elif d.GetShapeStr() == 'Arc':
                c, a0, n = d.GetCenter(), d.GetStart(), 12; q = []
                for k in range(n + 1): v = pcbnew.VECTOR2I(a0); v = d.GetStart() if k == 0 else v; import math; t = math.radians(d.GetArcAngle().AsDegrees() * k / n); dx, dy = a0.x - c.x, a0.y - c.y; q.append((M(c.x + dx * math.cos(t) - dy * math.sin(t)), M(c.y + dx * math.sin(t) + dy * math.cos(t))))
                q = list(zip(q, q[1:]))
            else: q = [((M(d.GetStart().x), M(d.GetStart().y)), (M(d.GetEnd().x), M(d.GetEnd().y)))]
            for x, y in q: o.write('EDGE %.4f %.4f %.4f %.4f\n' % (*x, *y))
        elif d.GetLayer() in (pcbnew.F_Mask, pcbnew.B_Mask) and d.GetClass() == 'PCB_SHAPE':
            s = pcbnew.SHAPE_POLY_SET(); d.TransformShapeToPolygon(s, d.GetLayer(), 0, F(.01), pcbnew.ERROR_OUTSIDE)
            for k in range(s.OutlineCount()): o.write('KEEP %d %s\n' % (1 if d.GetLayer() == pcbnew.F_Mask else 2, poly(s, k)))
    P = (.8, .4); wide = {k: P for k in ('/BAT_RAW', '/BAT-', '/BAT+', 'VBUS', 'VMOT', '/DW_MID', '/DW_MID2', 'Net-(U2-SW)', 'Net-(J14-Pin_1)', 'Net-(J14-Pin_2)', 'Net-(J16-Pin_1)', 'Net-(J16-Pin_2)')}
    wide.update({'VSYS': (.6, .25), '/V5_RAW': (.8, .6), '+3V3': (.4, .2)}); miss = [k for k in wide if not b.FindNet(k)]; print('unknown nets', miss)
    for n, k in pn.items():
        nm = b.FindNet(n).GetNetname() if n else ''
        if k > 1 and n and nm != 'GND':
            w = max(W[n].items(), key=lambda x: x[1])[0] if n in W else .25
            w, m = wide.get(nm, (w, min(w, .4) if w > .3 else .2)); o.write('NET %d %.2f %.2f\n' % (n, w, m))
else:
    for t in list(b.GetTracks()): b.Delete(t)
    for l in open(sys.argv[3]):
        k, *v = l.split(); n = int(v[0]); V = lambda x, y: pcbnew.VECTOR2I(F(float(x)), F(float(y)))
        if k == 'VIA': t = pcbnew.PCB_VIA(b); t.SetPosition(V(v[1], v[2])); t.SetWidth(F(float(v[3]))); t.SetDrill(F(float(v[4])))
        else: t = pcbnew.PCB_TRACK(b); t.SetLayer(Ls[int(v[1])]); t.SetStart(V(v[2], v[3])); t.SetEnd(V(v[4], v[5])); t.SetWidth(F(float(v[6])))
        t.SetNetCode(n); b.Add(t)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(sys.argv[4], b)
