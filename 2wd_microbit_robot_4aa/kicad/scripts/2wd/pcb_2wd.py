"""Make a 2WD board from a 4WD one: remove the front motors, drivers and LED rings, trim the front side arms.
usage: pcb_2wd.py in.kicad_pcb netlist.net out.kicad_pcb title      (KiCad 9 python)"""
import pcbnew, sys, re, math
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from sexp_min import parse, kids
src, net, dst, title = sys.argv[1:5]
b = pcbnew.LoadBoard(src); M = pcbnew.ToMM; F = pcbnew.FromMM; V = lambda x, y: pcbnew.VECTOR2I(F(x), F(y))
XL, XR, YT, YB = 90.5, 174.4, 27.0, 59.4      # the arms outside XL..XR between YT and YB go
E = pcbnew.Edge_Cuts

# 1. netlist = truth for refs, nets and symbol links
nl = parse(open(net, encoding='utf8').read())
comps = {}
for c in kids(kids(nl, 'components')[0], 'comp'):
    path = (kids(kids(c, 'sheetpath')[0], 'tstamps')[0][1] + kids(c, 'tstamps')[0][1]) if kids(c, 'sheetpath') else '/' + kids(c, 'tstamps')[0][1]
    comps[kids(c, 'ref')[0][1]] = path
padnet = {}
for n in kids(kids(nl, 'nets')[0], 'net'):
    for q in kids(n, 'node'): padnet[(kids(q, 'ref')[0][1], kids(q, 'pin')[0][1])] = kids(n, 'name')[0][1]

# 2. footprints
gone = []; removed = []
# group outlines on the silkscreen: note what each frame holds before anything is removed
frames = []
for d in b.GetDrawings():
    if d.GetLayer() == pcbnew.F_SilkS and d.GetClass() == 'PCB_SHAPE' and d.GetShapeStr() == 'Rect':
        frames.append((d, {fp.GetReference() for fp in b.GetFootprints() if d.GetBoundingBox().Contains(fp.GetPosition())}))
for fp in list(b.GetFootprints()):
    r = fp.GetReference()
    linked = fp.GetPath().AsString() not in ('', '/')
    if r in ('M3', 'M4') or (linked and r not in comps):
        gone.append((r, fp.GetPosition())); removed.append(r); b.Delete(fp)
left = {fp.GetReference() for fp in b.GetFootprints()}
print('removed', len(removed), ' '.join(sorted(removed)))
print('in schematic, not on board:', sorted(set(comps) - left))
for d, refs in frames:
    if refs & {'U8', 'U9'}: b.Delete(d)                                         # frames of the front motor drivers
    elif refs & {'R29', 'R30', 'R31', 'R32'}:                                   # pull-downs: refit to the four that stay
        k = pcbnew.BOX2I()
        for i, r in enumerate(sorted(refs & left)):
            f = b.FindFootprintByReference(r); q = f.GetBoundingBox(False)
            k = q if i == 0 else k; k.Merge(q)
        k.Inflate(F(0.3)); d.SetStart(k.GetOrigin()); d.SetEnd(k.GetEnd())
        for t in b.GetDrawings():
            if t.GetClass() == 'PCB_TEXT' and t.GetText() == 'PWM PULL-DOWNS':  # keep the label centred beside its frame
                c = t.GetBoundingBox().GetCenter(); side = c.x < k.GetLeft() or c.x > k.GetRight()
                t.Move(pcbnew.VECTOR2I(0, k.GetCenter().y - c.y) if side else pcbnew.VECTOR2I(k.GetCenter().x - c.x, 0))
for d in list(b.GetDrawings()):
    if d.GetClass() == 'PCB_TEXT' and d.GetText() in ('MOTOR FL', 'MOTOR FR'): b.Delete(d)
info = b.GetNetInfo()
for t in b.GetTracks():
    if t.GetNetname() == '/NEO_D4': t.SetNet(b.FindNet('/NEO_DIN'))
for fp in b.GetFootprints():
    r = fp.GetReference()
    if r in comps: fp.SetPath(pcbnew.KIID_PATH(comps[r]))
    for p in fp.Pads():
        w = padnet.get((r, p.GetNumber()))
        if w and w != p.GetNetname():
            n = b.FindNet(w)
            if not n: n = pcbnew.NETINFO_ITEM(b, w); b.Add(n)
            print('  net', r, p.GetNumber(), p.GetNetname(), '->', w)
            if not w.startswith('unconnected') and w != '/NEO_DIN':
                old = p.GetNetname()
                for t in b.GetTracks():
                    if t.GetNetname() == old: t.SetNet(n)
            p.SetNet(n)
used = {p.GetNetname() for p in b.GetPads()}

# 3. outline
def poly(d):
    s = pcbnew.SHAPE_POLY_SET(d.GetPolyShape()); s.Move(pcbnew.VECTOR2I(0, 0)); return s
main = max((d for d in b.GetDrawings() if d.GetLayer() == E and d.GetShapeStr() == 'Polygon'), key=lambda d: d.GetBoundingBox().GetWidth())
P = poly(main)
def cutter(side):
    s = pcbnew.SHAPE_POLY_SET(); s.NewOutline()
    x = XL if side < 0 else XR; far = 40 if side < 0 else 225; R = 3.0
    # find the arm's top edge at the cut line, so the new corner can be rounded there
    ys = [M(P.Outline(0).CPoint(i).y) for i in range(P.Outline(0).PointCount()) if abs(M(P.Outline(0).CPoint(i).x) - x) < 1.2 and YT < M(P.Outline(0).CPoint(i).y) < 40]
    yt = min(ys) if ys else 31.0
    pts = [(far, YT), (x - side * R, YT), (x - side * R, yt)]
    pts += [(x - side * R + side * R * math.sin(a), yt + R - R * math.cos(a)) for a in [math.radians(k * 6) for k in range(1, 16)]]
    pts += [(x, YB), (far, YB)]
    for q in pts: s.Append(V(*q))
    print('  arm cut x', x, 'top y', round(yt, 2)); return s
for side in (-1, 1):
    k = cutter(side); ear = pcbnew.SHAPE_POLY_SET(); ear.NewOutline(); cx = 88.8 if side < 0 else 176.0     # keep the standoff ear round
    for a in range(0, 360, 5): ear.Append(V(cx + 3.55 * math.cos(math.radians(a)), 59.4 + 3.55 * math.sin(math.radians(a))))
    k.BooleanSubtract(ear); P.BooleanSubtract(k)
best = max(range(P.OutlineCount()), key=lambda i: abs(P.Outline(i).Area()))
print('  outline pieces', P.OutlineCount(), [round(abs(P.Outline(i).Area()) / 1e12, 1) for i in range(P.OutlineCount())])
Q = pcbnew.SHAPE_POLY_SET(); Q.AddOutline(P.Outline(best)); main.SetPolyShape(Q)
def out(pt, m=0.0): return not Q.Contains(pt, -1, F(m) if m else 0)
pod = lambda x, y: (x < XL + .9 or x > XR - .9) and YT < y < 56
for d in list(b.GetDrawings()):
    if d is main or d.m_Uuid.AsString() == main.m_Uuid.AsString(): continue
    c = d.GetBoundingBox().GetCenter(); x, y = M(c.x), M(c.y)
    if d.GetLayer() == E:
        if pod(x, y): b.Delete(d)
        continue

# 4. silkscreen
info_txt = re.compile(r'^(20\d\d-\d\d-\d\d|powered by|4wd_microbit_robot.*|WORKSHOP-DIY\.ORG)$')
kill = re.compile(r'^(MOT F[LR]|DRIVER F[LR]|MOTOR F[LR]|J[5678] MOT)$')
hdr = [p for r, p in gone if r in ('J5', 'J6', 'J7', 'J8')]
drv = [p for r, p in gone if r in ('U8', 'U9')]
lines = [d for d in b.GetDrawings() if d.GetClass() == 'PCB_SHAPE' and d.GetShapeStr() == 'Line' and d.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS)]
par = list(range(len(lines)))
def root(i):
    while par[i] != i: i = par[i]
    return i
from collections import defaultdict
near = defaultdict(list)
for i, d in enumerate(lines):
    for q in (d.GetStart(), d.GetEnd()): near[(round(M(q.x), 1), round(M(q.y), 1), d.GetLayer())].append(i)
for g in near.values():
    for j in g[1:]: par[root(j)] = root(g[0])
comp = defaultdict(list)
for i, d in enumerate(lines): comp[root(i)].append(d)
shapes = list(comp.values()) + [[d] for d in b.GetDrawings() if d.GetClass() == 'PCB_SHAPE' and d.GetShapeStr() == 'Rect' and d.GetLayer() == pcbnew.F_SilkS]
for g in shapes:
    bb = g[0].GetBoundingBox()
    for d in g[1:]: bb.Merge(d.GetBoundingBox())
    c = bb.GetCenter(); w = M(bb.GetWidth()); h = M(bb.GetHeight())
    if pod(M(c.x), M(c.y)) or (w < 26 and h < 27 and any(bb.Contains(p) for p in drv)):
        for d in g: b.Delete(d)
SHIFT = float(__import__('os').environ.get('INFO_DX', '23.6'))
for d in list(b.GetDrawings()):
    if d.GetClass() == 'PCB_TEXT':
        t = d.GetText(); p = d.GetPosition(); x, y = M(p.x), M(p.y)
        if info_txt.match(t):
            if t.startswith('4wd'): d.SetText(title if y > 60 else title + ' v1')
            if t.startswith('20'): d.SetText('2026-12-21')
            if x < 80: d.SetPosition(V(x + SHIFT, y))
        elif kill.match(t) or (t in ('A', 'B') and any(math.hypot(M(p.x - q.x), M(p.y - q.y)) < 6.5 for q in hdr)): b.Delete(d)
        elif pod(x, y): b.Delete(d)
    elif d.GetClass() == 'PCB_SHAPE' and d.GetLayer() != E:
        c = d.GetBoundingBox().GetCenter()
        if pod(M(c.x), M(c.y)): b.Delete(d)

# 5. copper: dead nets, copper on the removed arms, then the stubs this leaves
def dangling():
    T = list(b.GetTracks()); by = defaultdict(list); pads = defaultdict(list); BK = 3e6
    for p in b.GetPads(): pads[p.GetNetCode()].append(p)
    for t in T:
        bb = t.GetBoundingBox()
        for i in range(int(bb.GetLeft() // BK), int(bb.GetRight() // BK) + 1):
            for j in range(int(bb.GetTop() // BK), int(bb.GetBottom() // BK) + 1): by[(t.GetNetCode(), i, j)].append(t)
    dead = []
    for t in T:
        if t.GetNetname() == 'GND': continue
        me = t.m_Uuid.AsString(); r = (t.GetWidth(pcbnew.F_Cu) if t.GetClass() == 'PCB_VIA' else t.GetWidth()) // 2
        def touch(q, L):
            for p in pads[t.GetNetCode()]:
                if p.IsOnLayer(L) and p.GetEffectiveShape(L).Collide(q, r): return True
            for o in by[(t.GetNetCode(), int(q.x // BK), int(q.y // BK))]:
                if o.IsOnLayer(L) and o.GetEffectiveShape(L).Collide(q, r) and o.m_Uuid.AsString() != me: return True
            return False
        if t.GetClass() == 'PCB_VIA': ok = all(touch(t.GetPosition(), L) for L in (pcbnew.F_Cu, pcbnew.B_Cu))
        else: ok = touch(t.GetStart(), t.GetLayer()) and touch(t.GetEnd(), t.GetLayer())
        if not ok: dead.append(t)
    return dead
old = {t.m_Uuid.AsString() for t in dangling()}
n = k = 0
def bad(t):
    pts = [t.GetStart(), t.GetEnd()] if t.GetClass() != 'PCB_VIA' else [t.GetPosition()]
    r = t.GetWidth(pcbnew.F_Cu) / 2 if t.GetClass() == 'PCB_VIA' else t.GetWidth() / 2
    return t.GetNetname() not in used or any((M(q.x) < XL + .4 + M(r) or M(q.x) > XR - .4 - M(r)) and YT < M(q.y) < 56.2 for q in pts)
for t in list(b.GetTracks()):
    if bad(t): b.Delete(t); n += 1
while True:
    dead = [t for t in dangling() if t.m_Uuid.AsString() not in old]
    if not dead: break
    for t in dead: b.Delete(t); k += 1
# copper islands of a net that no longer reach any pad
from copy import copy
def islands():
    T = [t for t in b.GetTracks() if t.GetNetname() in ('/NEO_DIN', 'VSYS')]; par = list(range(len(T)))
    def rt(i):
        while par[i] != i: i = par[i]
        return i
    def pts(t): return [t.GetPosition()] if t.GetClass() == 'PCB_VIA' else [t.GetStart(), t.GetEnd()]
    def join(a, c):
        for L in (pcbnew.F_Cu, pcbnew.B_Cu):
            if a.IsOnLayer(L) and c.IsOnLayer(L):
                r = c.GetWidth(L) // 2 if c.GetClass() == 'PCB_VIA' else c.GetWidth() // 2
                if any(a.GetEffectiveShape(L).Collide(q, r) for q in pts(c)): return True
        return False
    bx = [t.GetBoundingBox() for t in T]
    for i in range(len(T)):
        for j in range(len(T)):
            if i != j and T[i].GetNetCode() == T[j].GetNetCode() and bx[i].Intersects(bx[j]) and rt(i) != rt(j) and join(T[i], T[j]): par[rt(i)] = rt(j)
    ok = set()
    for i, t in enumerate(T):
        for p in b.GetPads():
            if p.GetNetCode() == t.GetNetCode() and p.GetBoundingBox().Intersects(bx[i]):
                for L in (pcbnew.F_Cu, pcbnew.B_Cu):
                    if p.IsOnLayer(L) and t.IsOnLayer(L) and any(p.GetEffectiveShape(L).Collide(q, 50000) for q in pts(t)): ok.add(rt(i))
    return [t for i, t in enumerate(T) if rt(i) not in ok]
isl = islands()
for t in isl: b.Delete(t)
print('orphan copper removed', len(isl))
while True:
    dead = [t for t in dangling() if t.m_Uuid.AsString() not in old]
    if not dead: break
    for t in dead: b.Delete(t); k += 1
print('tracks removed', n, 'then stubs', k, 'already dangling in the source', len(old))
# power branches to the front corners that no longer feed any pad
def trim(net):
    code = b.FindNet(net).GetNetCode(); T = [t for t in b.GetTracks() if t.GetNetCode() == code]; P_ = [p for p in b.GetPads() if p.GetNetCode() == code]
    N = T + P_; LL = (pcbnew.F_Cu, pcbnew.B_Cu); bb = [x.GetBoundingBox() for x in N]; adj = defaultdict(set)
    ends = lambda t: [t.GetPosition()] if t.GetClass() != 'PCB_TRACK' else [t.GetStart(), t.GetEnd()]
    wid = lambda t, L: 1000 if t.GetClass() == 'PAD' else (t.GetWidth(L) if t.GetClass() == 'PCB_VIA' else t.GetWidth()) // 2
    for i in range(len(T)):
        for j in range(len(N)):
            if i != j and bb[i].Intersects(bb[j]):
                for L in LL:
                    if N[i].IsOnLayer(L) and N[j].IsOnLayer(L) and any(N[j].GetEffectiveShape(L).Collide(q, 1000) for q in ends(N[i])): adj[i].add(j); adj[j].add(i); break
    live = set(range(len(N))); pads_ = range(len(T), len(N))
    def ncomp():
        seen = set(); c = 0
        for s0 in pads_:
            if s0 in seen: continue
            c += 1; st = [s0]; seen.add(s0)
            while st:
                for v in adj[st.pop()]:
                    if v in live and v not in seen: seen.add(v); st.append(v)
        return c
    base = ncomp(); cut = 0
    front_ = lambda i: all(M(q.y) < 62.5 and (M(q.x) < 104 or M(q.x) > 160) for q in ends(T[i]))
    for i in sorted((i for i in range(len(T)) if front_(i)), key=lambda i: M(ends(T[i])[0].y)):
        live.discard(i)
        if ncomp() > base: live.add(i)
        else: b.Delete(T[i]); cut += 1
    while True:                                   # leaves: copper touching at most one other piece of the net
        leaf = [i for i in live if i < len(T) and len(adj[i] & live) <= 1 and (net != '/NEO_DIN' or front_(i))]
        if not leaf: break
        for i in leaf: live.discard(i); b.Delete(T[i]); cut += 1
    seen = set(pads_); st = list(pads_)
    while st:
        for v in adj[st.pop()]:
            if v in live and v not in seen: seen.add(v); st.append(v)
    for i in range(len(T)):
        if i in live and i not in seen: b.Delete(T[i]); cut += 1
    print('  ', net, 'dead front branches cut', cut, 'pad islands', base)
def heal(net):
    # a track end whose round cap overlaps another track, but whose centre misses it: add the short link KiCad needs
    T = [t for t in b.GetTracks() if t.GetNetname() == net and t.GetClass() == 'PCB_TRACK']; n = 0
    for t in T:
        for q in (t.GetStart(), t.GetEnd()):
            for o in T:
                if o.m_Uuid.AsString() == t.m_Uuid.AsString() or o.GetLayer() != t.GetLayer() or not o.GetBoundingBox().Intersects(t.GetBoundingBox()): continue
                if o.GetEffectiveShape().Collide(q, 1000) or not o.GetEffectiveShape().Collide(q, t.GetWidth() // 2): continue
                a, c = o.GetStart(), o.GetEnd(); L2 = (c.x - a.x) ** 2 + (c.y - a.y) ** 2
                f = 0 if not L2 else max(0, min(1, ((q.x - a.x) * (c.x - a.x) + (q.y - a.y) * (c.y - a.y)) / L2))
                k = pcbnew.PCB_TRACK(b); k.SetStart(q); k.SetEnd(pcbnew.VECTOR2I(int(a.x + f * (c.x - a.x)), int(a.y + f * (c.y - a.y))))
                k.SetWidth(t.GetWidth()); k.SetLayer(t.GetLayer()); k.SetNet(t.GetNet()); b.Add(k); n += 1
    print('  ', net, 'near-miss joins closed', n)
for q in ('VSYS', 'VMOT'): heal(q)
for q in ('VSYS', 'VMOT', '/NEO_DIN'): trim(q)
KEEP = ('VSYS', 'VMOT', '/NEO_DIN')               # trim() already cleaned these; a bare end may still feed a mid-track joint
while True:
    dead = [t for t in dangling() if t.m_Uuid.AsString() not in old and t.GetNetname() not in KEEP]
    if not dead: break
    for t in dead: b.Delete(t)
tb = b.GetTitleBlock(); tb.SetTitle(title); tb.SetDate('2026-12-21'); tb.SetRevision('v1'); b.SetTitleBlock(tb)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.BuildConnectivity(); print('unconnected', b.GetConnectivity().GetUnconnectedCount(False))
pcbnew.SaveBoard(dst, b)
