"""line the parts up by function, one frame and label per group: place_groups.py in.kicad_pcb out.kicad_pcb (KiCad python)"""
import pcbnew, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from layout import PLACE, GROUPS, OLD, SMALL
b = pcbnew.LoadBoard(sys.argv[1]); F = pcbnew.FromMM; M = pcbnew.ToMM; V = lambda x, y: pcbnew.VECTOR2I(F(x), F(y)); S = pcbnew.F_SilkS
fp = {f.GetReference(): f for f in b.GetFootprints()}
for r, (x, y, a) in PLACE.items():
    if a is not None: fp[r].SetOrientationDegrees(a)
    fp[r].SetPosition(V(x, y))
bb = lambda d: [M(v) for v in (lambda x: (x.GetLeft(), x.GetTop(), x.GetRight(), x.GetBottom()))(d.GetEffectiveShape().BBox() if isinstance(d, (pcbnew.PCB_TEXT, pcbnew.PCB_FIELD)) else d.GetBoundingBox())]
for d in list(b.GetDrawings()):
    if d.GetLayer() != S: continue
    x0, y0, x1, y1 = bb(d)
    if d.GetClass() == 'PCB_SHAPE' and d.GetShapeStr() in ('Line', 'Rect') and 100 < x0 and x1 < 164 and (37 < y0 < 65.3 or y0 > 117): b.Delete(d)
    elif hasattr(d, 'GetText') and d.GetText() in OLD and x0 > 98: b.Delete(d)
fp['D21'].Reference().SetTextAngleDegrees(0); fp['D21'].Reference().SetPosition(V(164.6, 134.8))
obst = []
def ov(a, c, m=.1): return a[0] < c[2] + m and c[0] < a[2] + m and a[1] < c[3] + m and c[1] < a[3] + m
def frame(r):
    x0, y0, x1, y1 = r; s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_RECT); s.SetStart(V(x0, y0)); s.SetEnd(V(x1, y1)); s.SetLayer(S); s.SetWidth(F(.15)); s.SetFilled(False); b.Add(s)
def text(t, x, y, h, a=0):
    s = pcbnew.PCB_TEXT(b); s.SetText(t); s.SetPosition(V(x, y)); s.SetLayer(S); s.SetTextSize(V(h, h)); s.SetTextThickness(F(h * .17)); s.SetTextAngleDegrees(a); b.Add(s); return s
for n, (r, l, _) in GROUPS.items():
    frame(r); t = text(n, *l); q = bb(t); obst.append(q)
    for m, (f, _, _) in GROUPS.items():
        if ov(q, f, 0) and not (f[0] < q[0] and q[2] < f[2] and f[1] < q[1] and q[3] < f[3]): print('LABEL', n, 'touches frame', m, [round(v, 2) for v in q])
G = list(GROUPS.items())
for i, (n, (a, _, _)) in enumerate(G):
    for m, (c, _, _) in G[:i]:
        if ov(a, c, .38): print('FRAMES', n, m)
mem = {r: n for n, (_, _, p) in GROUPS.items() for r in p.split()}
for f in b.GetFootprints():
    if f.IsFlipped(): continue
    for p in f.Pads(): obst.append(bb(p))
    if f.GetReference() == 'U1': continue
    for g in f.GraphicalItems():
        if g.GetLayer() == S:
            x = bb(g); big = g.GetClass() == 'PCB_SHAPE' and g.GetShapeStr() in ('Rect', 'Circle')
            if not big: obst.append(x)
        elif g.GetLayer() == pcbnew.F_CrtYd and f.GetReference() in mem:
            x = bb(g); r = GROUPS[mem[f.GetReference()]][0]
            if x[0] < r[0] or x[1] < r[1] or x[2] > r[2] + .05 or (x[3] > r[3] and x[3] < 152): print('OUTSIDE', f.GetReference(), mem[f.GetReference()], [round(v, 2) for v in x])
    if f.GetReference() not in mem and f.Reference().IsVisible() and f.Reference().GetLayer() == S: obst.append(bb(f.Reference()))
for d in b.GetDrawings():
    if d.GetLayer() == S and hasattr(d, 'GetText') and d.GetText() not in GROUPS: obst.append(bb(d))
for r, n in sorted(mem.items(), key=lambda k: -fp[k[0]].GetPadCount()):
    f = fp[r]; t = f.Reference(); t.SetVisible(True); t.SetLayer(S); t.SetKeepUpright(True); R = GROUPS[n][0]
    c = [bb(g) for g in f.GraphicalItems() if g.GetLayer() == pcbnew.F_CrtYd] + [bb(p) for p in f.Pads()]
    x0, y0, x1, y1 = min(q[0] for q in c), min(q[1] for q in c), max(q[2] for q in c), max(q[3] for q in c); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; ok = False
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    for sz in (1.0, .8, .65, .6):
        if (sz == 1.0 and f.GetPadCount() < 5) or (sz > .65 and r in SMALL): continue
        for a in (0, 90):
            t.SetTextSize(V(sz, sz)); t.SetTextThickness(F(sz * .15)); t.SetTextAngleDegrees(a); t.SetPosition(V(cx, cy)); q = bb(t); w, h = q[2] - q[0], q[3] - q[1]
            C = [(cx, cy)] if f.GetPadCount() > 4 else []
            C += [(cx, y0 - h / 2 - .02), (cx, y1 + h / 2 + .02), (x1 + w / 2 + .02, cy), (x0 - w / 2 - .02, cy)]
            C += [(cx + i * .25, cy + j * .25) for j in range(-9, 10) for i in range(-9, 10) if x0 < cx + i * .25 < x1 and y0 < cy + j * .25 < y1] if f.GetPadCount() > 2 or r in ('L1', 'C11', 'BZ1') else []
            for x, y in C:
                q = [x - w / 2, y - h / 2, x + w / 2, y + h / 2]
                if q[0] > R[0] + .12 and q[1] > R[1] + .12 and q[2] < R[2] - .12 and q[3] < R[3] - .12 and not any(ov(q, o, .03) for o in obst): t.SetPosition(V(x, y)); obst.append(q); ok = True; break
            if ok: break
        if ok: break
    if not ok: print('REF not placed', r, n)
pcbnew.SaveBoard(sys.argv[2], b)
