"""switch_place.py in.kicad_pcb schematic.kicad_sch netlist ids.json out.kicad_pcb : slide switch and its circuit instead of the power button (KiCad 9 python)
Removes the tracks of the changed nets; route again with rio.py, router.cpp and gnd.py afterwards."""
import pcbnew, sys, json, re, os
src, sch, nl, ids, dst = sys.argv[1:6]
F = pcbnew.FromMM; M = pcbnew.ToMM; V = lambda x, y: pcbnew.VECTOR2I(F(x), F(y)); FS, BS = pcbnew.F_SilkS, pcbnew.B_SilkS
b = pcbnew.LoadBoard(src); ID = json.load(open(ids)); s = open(sch).read(); N = open(nl).read(); pn = {}
fp = lambda r: b.FindFootprintByReference(r)
for k in re.split(r'\(net\s+\(', N[N.index('(nets'):])[1:]:
    for r, p in re.findall(r'\(ref "([^"]*)"\)\s*\(pin "([^"]*)"', k): pn[r, p] = re.search(r'name "([^"]*)"', k)[1]
def net(n):
    q = b.FindNet(n)
    if not q: q = pcbnew.NETINFO_ITEM(b, n); b.Add(q)
    return q
def props(r): i = s.index('"Reference" "%s"' % r); return dict(re.findall(r'\(property "([^"]*)" "([^"]*)"', s[i - 12:s.index('\n\t)', i)]))
def setup(f, r):
    p = props(r); f.SetReference(r); f.SetValue(p['Value']); f.SetPath(pcbnew.KIID_PATH('/' + ID[r]))
    for k in ('LCSC', 'LCSC_status', 'MPN', 'Description'):
        if k in p: f.SetField(k, p[k])
    for q in f.GetFields():
        if q.GetName() != 'Reference': q.SetVisible(False)
o = fp('SW1'); old = o.GetPosition(); sheet = (o.GetSheetname(), o.GetSheetfile()); n = pcbnew.FootprintLoad(os.path.join(os.path.dirname(os.path.abspath(sch)), 'kicad_parts/footprints/4wd_camera_robot.pretty'), 'SK12D07VG4')
n.SetFPID(pcbnew.LIB_ID('4wd_camera_robot', 'SK12D07VG4')); b.Delete(o); b.Add(n); setup(n, 'SW1'); n.SetSheetname(sheet[0]); n.SetSheetfile(sheet[1])
for r, c in dict(Q9='Q1', Q10='Q3', Q11='Q3', R51='R8', R52='R50', R53='R8', R54='R49', R55='R49', R56='R49', C79='C77', C80='C77').items():
    f = fp(c).Duplicate().Cast(); b.Add(f); setup(f, r)
rip = {'/PWR_BTN', 'VSYS', '/IP_KEY'}
for f in b.GetFootprints():
    for q in f.Pads():
        w = pn.get((f.GetReference(), q.GetNumber()))
        if w and w != q.GetNetname(): q.SetNet(net(w)); rip.add(w)
for t in list(b.GetTracks()):
    if t.GetNetname() in rip - {'GND'}: b.Delete(t)
X, Y = .85, 150.88
P = {'SW1': (153.3 + X, Y, 0), 'C22': None}
for r, x in (('Q9', 149.745), ('Q10', 153.395), ('Q11', 157.045)): P[r] = (x + X, Y - 8.745, 90)
for r, x in (('R51', 148.995), ('R52', 151.045), ('C80', 153.125), ('R53', 155.145), ('C79', 157.225)): P[r] = (x + X, Y - 4.08, 90)
for r, x in (('R54', 160.3), ('R55', 162.35), ('R56', 164.4)): P[r] = (x, 137.5, 90)
for r, p in P.items():
    if p: f = fp(r); f.SetOrientationDegrees(p[2]); f.SetPosition(V(p[0], p[1]))
fp('C22').Move(V(.8, 0))
def ref(r, x, y, h, a=0):
    t = fp(r).Reference(); t.SetVisible(True); t.SetLayer(FS); t.SetTextSize(V(h, h)); t.SetTextThickness(F(h * .17)); t.SetKeepUpright(False); t.SetTextAngleDegrees(a); t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER); t.SetPosition(V(x, y))
def text(L, w, x, y, h, a=0, j=pcbnew.GR_TEXT_H_ALIGN_CENTER):
    t = pcbnew.PCB_TEXT(b); t.SetText(w); t.SetLayer(L); t.SetMirrored(L == BS); t.SetTextSize(V(h, h)); t.SetTextThickness(F(h * .17)); t.SetTextAngleDegrees(a); t.SetHorizJustify(j); t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER); t.SetPosition(V(x, y)); b.Add(t)
def cy(r): f = fp(r); f.BuildCourtyardCaches(); q = f.GetCourtyard(pcbnew.F_CrtYd).BBox(); return [M(v) for v in (q.GetLeft(), q.GetTop(), q.GetRight(), q.GetBottom())]
for r in P:
    if r[0] in 'RC' and r != 'C22': ref(r, P[r][0], P[r][1], .5, 90)
    elif r[0] == 'Q': ref(r, P[r][0], P[r][1], .6)
ref('SW1', 161.9, 147.6, .7)
for t in [t for t in b.GetDrawings() if t.GetClass() == 'PCB_TEXT' and t.GetText() == 'POWER ON/OFF']: b.Delete(t)
def frame(x0, y0, x1, y1): d = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_RECT); d.SetLayer(FS); d.SetStart(V(x0, y0)); d.SetEnd(V(x1, y1)); d.SetWidth(F(.15)); b.Add(d)
for d in list(b.GetDrawings()):  # the button's outline
    if d.GetClass() == 'PCB_SHAPE' and d.GetLayer() == FS and d.GetShapeStr() in ('Rect', 'Polygon') and d.GetBoundingBox().Contains(old) and M(d.GetBoundingBox().GetWidth()) < 20: print('old outline', [round(M(v), 1) for v in (d.GetBoundingBox().GetLeft(), d.GetBoundingBox().GetTop(), d.GetBoundingBox().GetRight(), d.GetBoundingBox().GetBottom())]); b.Delete(d)
new = [r for r in P if r not in ('SW1', 'C22', 'R54', 'R55', 'R56')]; c = [cy(r) for r in new]
frame(min(q[0] for q in c) - .1, min(q[1] for q in c) - .1, max(q[2] for q in c) + .1, 152.0)
c = [cy(r) for r in ('R54', 'R55', 'R56')]; frame(c[0][0] - .15, c[0][1] - .15, c[2][2] + .15, c[0][3] + .15); print('min load box', c[0][0], c[0][1], c[2][2], c[0][3])
text(FS, 'ON/OFF', 154.55, 138.75, .75, 0, pcbnew.GR_TEXT_H_ALIGN_LEFT); text(FS, 'MIN LOAD', c[0][0] - .15, c[0][1] - .75, .65, 0, pcbnew.GR_TEXT_H_ALIGN_LEFT)
text(FS, '< ON', 161.9, 149.2, .8); text(FS, 'OFF >', 161.9, 150.7, .8)
text(BS, 'ON', 151.4 + X, 148.2, .8); text(BS, 'OFF', 155.6 + X, 148.2, .8); text(BS, 'POWER SWITCH', 153.3 + X, 146.8, .8)
A = {f.GetReference(): cy(f.GetReference()) for f in b.GetFootprints() if not f.IsFlipped() and f.GetReference() not in ('U1', 'BT1')}
for r in P:
    for q, a in A.items():
        if q != r and min(a[2], A[r][2]) - max(a[0], A[r][0]) > .02 and min(a[3], A[r][3]) - max(a[1], A[r][1]) > .02: print('OVERLAP', r, q)
print({r: [round(v, 1) for v in A[r]] for r in P})
print('SW1 pads', [(p.GetNumber(), p.GetNetname(), round(M(p.GetPosition().x), 2), round(M(p.GetPosition().y), 2)) for p in fp('SW1').Pads()]); print('ripped', rip)
pcbnew.SaveBoard(dst, b)
