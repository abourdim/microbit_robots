"""dump one net and its obstacles as polygons (KiCad python): route_dump.py board net width clearance out.json"""
import pcbnew, sys, json
b = pcbnew.LoadBoard(sys.argv[1]); net = sys.argv[2]; w = float(sys.argv[3]); c = float(sys.argv[4]); F = pcbnew.FromMM; M = pcbnew.ToMM
Ls = (pcbnew.F_Cu, pcbnew.B_Cu); VD = 0.6
def polys(it, L, g):
    s = pcbnew.SHAPE_POLY_SET(); it.TransformShapeToPolygon(s, L, F(g), F(0.01), pcbnew.ERROR_OUTSIDE)
    return [[(M(s.Outline(i).CPoint(k).x), M(s.Outline(i).CPoint(k).y)) for k in range(s.Outline(i).PointCount())] for i in range(s.OutlineCount())]
o = {'obs': [[], []], 'vobs': [], 'own': [], 'edge': [], 'holes': [], 'w': w, 'c': c}
for it in list(b.GetTracks()) + list(b.GetPads()):
    pad = it.GetClass() == 'PAD'
    for i, L in enumerate(Ls):
        if it.IsOnLayer(L):
            if it.GetNetname() == net: o['own'].append({'l': i, 'p': polys(it, L, -0.05), 'id': it.m_Uuid.AsString(), 'pad': pad, 'pts': [(M(q.x), M(q.y)) for q in ([it.GetPosition()] if it.GetClass() != 'PCB_TRACK' else [it.GetStart(), it.GetEnd()])]})
            else: o['obs'][i] += polys(it, L, c + w / 2); o['vobs'] += polys(it, L, c + VD / 2)
    if pad and it.HasHole(): q = it.GetPosition(); o['holes'].append((M(q.x), M(q.y), M(max(it.GetDrillSize().x, it.GetDrillSize().y)) / 2))
    elif it.GetClass() == 'PCB_VIA': q = it.GetPosition(); o['holes'].append((M(q.x), M(q.y), M(it.GetDrillValue()) / 2))
for z in b.Zones():
    if z.GetNetname() == net:
        for i, L in enumerate(Ls):
            if z.IsOnLayer(L):
                s = z.GetFilledPolysList(L)
                for k in range(s.OutlineCount()):
                    ch = s.Outline(k); o['own'].append({'l': i, 'p': [[(M(ch.CPoint(j).x), M(ch.CPoint(j).y)) for j in range(ch.PointCount())]], 'id': f'z{i}-{k}', 'pad': False, 'pts': []})
for d in b.GetDrawings():
    if d.GetLayer() == pcbnew.Edge_Cuts:
        if d.GetShapeStr() == 'Polygon':
            s = d.GetPolyShape(); ch = s.Outline(0); o['edge'].append([(M(ch.CPoint(k).x), M(ch.CPoint(k).y)) for k in range(ch.PointCount())])
        else: o['edge'].append([(M(d.GetStart().x), M(d.GetStart().y)), (M(d.GetEnd().x), M(d.GetEnd().y))])
    elif d.GetLayer() in (pcbnew.F_Mask, pcbnew.B_Mask) and d.GetClass() == 'PCB_SHAPE':
        i = 0 if d.GetLayer() == pcbnew.F_Mask else 1; q = polys(d, d.GetLayer(), w / 2 + .1); o['obs'][i] += q; o['vobs'] += polys(d, d.GetLayer(), VD / 2 + .1)
for f in b.GetFootprints():                                    # slots and holes drawn inside a footprint
    for d in f.GraphicalItems():
        if d.GetLayer() == pcbnew.Edge_Cuts:
            q = pcbnew.SHAPE_POLY_SET(); d.TransformShapeToPolygon(q, pcbnew.Edge_Cuts, 0, F(0.01), pcbnew.ERROR_OUTSIDE)
            for i in range(q.OutlineCount()): ch = q.Outline(i); o['edge'].append([(M(ch.CPoint(k).x), M(ch.CPoint(k).y)) for k in range(ch.PointCount())])
json.dump(o, open(sys.argv[5], 'w'))
